#!/usr/bin/env python3
"""
Background job worker — polls the jobs table and processes pending work.

Uses SELECT ... FOR UPDATE SKIP LOCKED for atomic, multi-worker-safe claiming.

Usage:
    DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5433/db python3 -m worker.run_worker

Environment:
    DATABASE_URL                     — Postgres connection string (required)
    WORKER_POLL_INTERVAL_SECONDS     — seconds between poll cycles (default 5)
    WORKER_STALE_TIMEOUT_SECONDS     — max seconds a job stays "running" (default 120)
    WORKER_INSTANCE_ID               — unique id for this worker (default: hostname-pid)
"""

from __future__ import annotations

import json
import logging
import os
import platform
import signal
import sys
import time
import uuid
from datetime import datetime, timezone

import psycopg2
import psycopg2.extras

# ── Make this package and connect-ai-api importable ─────────────────────────
_WORKER_DIR = os.path.dirname(os.path.abspath(__file__))
_BG_JOB_DIR = os.path.dirname(_WORKER_DIR)
_CONNECT_AI_DIR = os.path.join(os.path.dirname(_BG_JOB_DIR), "connect-ai-api")

for p in [_BG_JOB_DIR, _CONNECT_AI_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

from worker.processor import ProcessingError, process_enrich_job  # noqa: E402

# ── Register psycopg2 UUID adapter ─────────────────────────────────────────
psycopg2.extras.register_uuid()

# ── Logging setup ───────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger("background_job.worker")

# ── Configuration ───────────────────────────────────────────────────────────
POLL_INTERVAL = int(os.environ.get("WORKER_POLL_INTERVAL_SECONDS", "5"))
STALE_TIMEOUT = int(os.environ.get("WORKER_STALE_TIMEOUT_SECONDS", "120"))
INSTANCE_ID = os.environ.get(
    "WORKER_INSTANCE_ID",
    f"{platform.node()}-{os.getpid()}",
)

_running = True


def _handle_signal(signum, frame):
    global _running
    logger.info("Received signal %s, shutting down gracefully …", signum)
    _running = False


signal.signal(signal.SIGINT, _handle_signal)
signal.signal(signal.SIGTERM, _handle_signal)


# ── Database helper ─────────────────────────────────────────────────────────

def _get_raw_dsn() -> str:
    url = os.environ["DATABASE_URL"]
    if url.startswith("postgresql+psycopg2://"):
        url = "postgresql://" + url[len("postgresql+psycopg2://"):]
    return url


def _get_conn():
    conn = psycopg2.connect(_get_raw_dsn())
    conn.autocommit = False
    return conn


# ── Atomic claim ────────────────────────────────────────────────────────────

def claim_job(conn) -> dict | None:
    """
    Atomically claim one pending job using FOR UPDATE SKIP LOCKED.

    Returns the full job row as a dict, or None if no work available.
    The row is updated to status='running' within the same transaction.
    """
    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute(
            """
            SELECT * FROM jobs
            WHERE status = 'pending' AND next_attempt_at <= now()
            ORDER BY created_at
            LIMIT 1
            FOR UPDATE SKIP LOCKED
            """,
        )
        row = cur.fetchone()

        if row is None:
            conn.rollback()
            return None

        cur.execute(
            """
            UPDATE jobs
            SET status = 'running',
                claimed_by = %s,
                claimed_at = now(),
                attempts = attempts + 1,
                updated_at = now()
            WHERE id = %s
            """,
            (INSTANCE_ID, row["id"]),
        )
        conn.commit()

    # Re-read to get the updated row
    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute("SELECT * FROM jobs WHERE id = %s", (row["id"],))
        return cur.fetchone()


# ── Job completion ──────────────────────────────────────────────────────────

def mark_succeeded(conn, job_id, result: dict) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE jobs
            SET status = 'succeeded',
                result = %s,
                updated_at = now()
            WHERE id = %s
            """,
            (psycopg2.extras.Json(result), job_id),
        )
    conn.commit()


def mark_failed_terminal(conn, job_id, error: str) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE jobs
            SET status = 'failed',
                error = %s,
                updated_at = now()
            WHERE id = %s
            """,
            (error, job_id),
        )
    conn.commit()


# ── Process one job ─────────────────────────────────────────────────────────

def process_job(conn, job: dict) -> None:
    """Run the enrichment processor and write the result."""
    job_id = job["id"]
    job_type = job["job_type"]
    input_data = job["input"]

    logger.info(
        "Processing job %s (type=%s, attempt=%d/%d)",
        job_id, job_type, job["attempts"], job["max_attempts"],
    )

    if job_type != "enrich":
        mark_failed_terminal(conn, job_id, f"Unknown job type: {job_type}")
        logger.error("Unknown job type %s for job %s", job_type, job_id)
        return

    try:
        result = process_enrich_job(input_data)
        mark_succeeded(conn, job_id, result)
        logger.info("Job %s succeeded", job_id)

    except ProcessingError as exc:
        logger.warning("Job %s failed: %s", job_id, exc)
        _handle_failure(conn, job, str(exc))

    except Exception as exc:
        logger.exception("Job %s unexpected error: %s", job_id, exc)
        _handle_failure(conn, job, f"Unexpected: {exc}")


def _handle_failure(conn, job: dict, error: str) -> None:
    """Handle a job failure — either retry or mark terminal."""
    job_id = job["id"]

    if job["attempts"] >= job["max_attempts"]:
        mark_failed_terminal(conn, job_id, error)
        logger.error("Job %s reached max attempts — terminal failure", job_id)
    else:
        # Retry: set back to pending with backoff (placeholder — Stage 4)
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE jobs
                SET status = 'pending',
                    error = %s,
                    updated_at = now()
                WHERE id = %s
                """,
                (error, job_id),
            )
        conn.commit()
        logger.info("Job %s set back to pending for retry", job_id)


# ── Main loop ───────────────────────────────────────────────────────────────

def main() -> None:
    logger.info(
        "Worker starting (instance=%s, poll=%ds, stale_timeout=%ds)",
        INSTANCE_ID, POLL_INTERVAL, STALE_TIMEOUT,
    )

    conn = _get_conn()

    try:
        while _running:
            try:
                job = claim_job(conn)
                if job is not None:
                    process_job(conn, job)
                else:
                    time.sleep(POLL_INTERVAL)
            except psycopg2.OperationalError:
                logger.warning("Database connection lost, reconnecting …")
                try:
                    conn.close()
                except Exception:
                    pass
                time.sleep(2)
                conn = _get_conn()
    finally:
        conn.close()
        logger.info("Worker shut down.")


if __name__ == "__main__":
    main()
