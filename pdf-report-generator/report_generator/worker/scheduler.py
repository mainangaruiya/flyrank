"""Lightweight scheduler for recurring PDF report jobs."""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import date

import psycopg2
import psycopg2.extras


def _idempotency_key(payload: dict) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def enqueue_due_report_schedules(conn) -> int:
    """Create pending report jobs for due schedules."""
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT *
                FROM report_schedules
                WHERE enabled = true AND next_run_at <= now()
                ORDER BY next_run_at
                FOR UPDATE SKIP LOCKED
                """
            )
            schedules = cur.fetchall()

            created = 0
            for schedule in schedules:
                input_data = {
                    "report_type": "flyrank_activity",
                    "period_days": schedule["period_days"],
                    "report_date": date.today().isoformat(),
                    "schedule_id": str(schedule["id"]),
                }
                input_data["idempotency_key"] = _idempotency_key(input_data)

                job_id = str(uuid.uuid4())
                cur.execute(
                    """
                    INSERT INTO jobs (id, job_type, input, status)
                    VALUES (%s, 'pdf_report', %s, 'pending')
                    ON CONFLICT ((input->>'idempotency_key')) WHERE job_type = 'pdf_report'
                    DO NOTHING
                    """,
                    (job_id, psycopg2.extras.Json(input_data)),
                )
                if cur.rowcount == 0:
                    cur.execute(
                        """
                        SELECT id
                        FROM jobs
                        WHERE job_type = 'pdf_report'
                          AND input->>'idempotency_key' = %s
                        ORDER BY created_at DESC
                        LIMIT 1
                        """,
                        (input_data["idempotency_key"],),
                    )
                    existing = cur.fetchone()
                    job_id = str(existing["id"])

                interval = "7 days" if schedule["cadence"] == "weekly" else "1 day"
                cur.execute(
                    """
                    UPDATE report_schedules
                    SET last_job_id = %s,
                        last_run_at = now(),
                        next_run_at = now() + %s::interval,
                        updated_at = now()
                    WHERE id = %s
                    """,
                    (job_id, interval, schedule["id"]),
                )
                created += 1

        conn.commit()
        return created
    except psycopg2.errors.UndefinedTable:
        conn.rollback()
        return 0
