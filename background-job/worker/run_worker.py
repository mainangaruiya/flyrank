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
import random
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
_PDF_REPORT_DIR = os.path.join(os.path.dirname(_BG_JOB_DIR), "pdf-report-generator")

for p in [_BG_JOB_DIR, _CONNECT_AI_DIR, _PDF_REPORT_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

from worker.alerts import alert_on_terminal_failure  # noqa: E402
from worker.processor import ProcessingError, process_enrich_job  # noqa: E402
from report_generator.worker.report_processor import (  # noqa: E402
    ReportProcessingError,
    process_pdf_report_job,
)
from report_generator.worker.scheduler import enqueue_due_report_schedules  # noqa: E402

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

    if job_type == "enrich":
        try:
            result = process_enrich_job(input_data)
            mark_succeeded(conn, job_id, result)
            logger.info("Job %s succeeded", job_id)
        except ProcessingError as exc:
            logger.warning("Job %s failed: %s", job_id, exc)
            _handle_failure(conn, job, str(exc), retryable=exc.retryable)
        except Exception as exc:
            logger.exception("Job %s unexpected error: %s", job_id, exc)
            _handle_failure(conn, job, f"Unexpected: {exc}", retryable=True)
        return

    if job_type == "pdf_report":
        try:
            result = process_pdf_report_job(input_data)
            mark_succeeded(conn, job_id, result)
            logger.info("Job %s succeeded", job_id)
        except ReportProcessingError as exc:
            logger.warning("Job %s failed: %s", job_id, exc)
            _handle_failure(conn, job, str(exc), retryable=exc.retryable)
        except Exception as exc:
            logger.exception("Job %s unexpected error: %s", job_id, exc)
            _handle_failure(conn, job, f"Unexpected: {exc}", retryable=True)
        return

    if job_type not in {"enrich", "pdf_report"}:
        error_msg = f"Unknown job type: {job_type}"
        mark_failed_terminal(conn, job_id, error_msg)
        alert_on_terminal_failure(job_id, job_type, job["attempts"], error_msg)
        return


def _compute_backoff(attempts: int) -> float:
    """Exponential backoff with jitter: 2^attempts + random(0, 1) seconds."""
    return (2 ** attempts) + random.uniform(0, 1)


def _handle_failure(conn, job: dict, error: str, retryable: bool = True) -> None:
    """Handle a job failure — either retry with backoff or mark terminal."""
    job_id = job["id"]

    if not retryable or job["attempts"] >= job["max_attempts"]:
        mark_failed_terminal(conn, job_id, error)
        alert_on_terminal_failure(job_id, job["job_type"], job["attempts"], error)
    else:
        backoff_seconds = _compute_backoff(job["attempts"])
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE jobs
                SET status = 'pending',
                    error = %s,
                    next_attempt_at = now() + interval '1 second' * %s,
                    updated_at = now()
                WHERE id = %s
                """,
                (error, backoff_seconds, job_id),
            )
        conn.commit()
        logger.info(
            "Job %s set back to pending (retry in %.1fs, attempt %d/%d)",
            job_id, backoff_seconds, job["attempts"], job["max_attempts"],
        )


# ── Stale-job sweep ─────────────────────────────────────────────────────────

def sweep_stale_jobs(conn) -> int:
    """
    Reset jobs stuck in 'running' for longer than STALE_TIMEOUT back to
    'pending' (if they haven't exhausted max_attempts).

    Jobs that have exhausted max_attempts are marked 'failed' terminally.
    Returns the number of jobs swept.
    """
    swept = 0
    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        # Find stale running jobs
        cur.execute(
            """
            SELECT id, job_type, attempts, max_attempts FROM jobs
            WHERE status = 'running'
              AND claimed_at < now() - interval '1 second' * %s
            FOR UPDATE SKIP LOCKED
            """,
            (STALE_TIMEOUT,),
        )
        stale_rows = cur.fetchall()

        for row in stale_rows:
            if row["attempts"] >= row["max_attempts"]:
                error_msg = 'Worker crashed or timed out (stale sweep)'
                cur.execute(
                    """
                    UPDATE jobs
                    SET status = 'failed',
                        error = %s,
                        updated_at = now()
                    WHERE id = %s
                    """,
                    (error_msg, row["id"]),
                )
                alert_on_terminal_failure(row["id"], row["job_type"], row["attempts"], error_msg)
            else:
                backoff_seconds = _compute_backoff(row["attempts"])
                cur.execute(
                    """
                    UPDATE jobs
                    SET status = 'pending',
                        claimed_by = NULL,
                        claimed_at = NULL,
                        next_attempt_at = now() + interval '1 second' * %s,
                        error = 'Reset by stale-job sweep',
                        updated_at = now()
                    WHERE id = %s
                    """,
                    (backoff_seconds, row["id"]),
                )
                logger.warning(
                    "Stale job %s reset to pending (retry in %.1fs)",
                    row["id"], backoff_seconds,
                )
            swept += 1

    conn.commit()
    if swept > 0:
        logger.info("Swept %d stale job(s)", swept)
    return swept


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
                # Sweep stale jobs on every poll cycle
                scheduled = enqueue_due_report_schedules(conn)
                if scheduled:
                    logger.info("Enqueued %d scheduled report job(s)", scheduled)

                sweep_stale_jobs(conn)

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
