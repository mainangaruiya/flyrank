"""PDF report job endpoints."""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import date, datetime, timezone

import psycopg2.extras
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from report_generator.db import get_conn

psycopg2.extras.register_uuid()

router = APIRouter(prefix="/reports", tags=["reports"])


class ReportRequest(BaseModel):
    report_type: str = Field(default="flyrank_activity")
    period_days: int | None = Field(default=7, ge=1)
    report_date: date | None = Field(default=None)


class ReportSubmittedResponse(BaseModel):
    job_id: str
    status: str
    status_url: str
    reused_existing: bool = False


class ReportJobStatusResponse(BaseModel):
    job_id: str
    status: str
    artifact: dict | None = None
    result: dict | None = None
    error: str | None = None
    attempts: int


class ReportScheduleRequest(BaseModel):
    cadence: str = Field(pattern="^(daily|weekly)$")
    period_days: int = Field(default=7, ge=1)
    next_run_at: datetime | None = None


class ReportScheduleResponse(BaseModel):
    schedule_id: str
    cadence: str
    period_days: int
    next_run_at: datetime
    enabled: bool


def _idempotency_key(payload: dict) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


@router.post(
    "/flyrank",
    response_model=ReportSubmittedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Submit a FlyRank PDF report job",
)
async def submit_flyrank_report(payload: ReportRequest) -> ReportSubmittedResponse:
    input_data = payload.model_dump(mode="json")
    input_data["report_date"] = input_data["report_date"] or date.today().isoformat()
    input_data["idempotency_key"] = _idempotency_key(input_data)

    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, status
                FROM jobs
                WHERE job_type = 'pdf_report'
                  AND input->>'idempotency_key' = %s
                  AND status IN ('pending', 'running', 'succeeded')
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (input_data["idempotency_key"],),
            )
            existing = cur.fetchone()
            if existing is not None:
                conn.rollback()
                return ReportSubmittedResponse(
                    job_id=str(existing["id"]),
                    status=existing["status"],
                    status_url=f"/reports/jobs/{existing['id']}",
                    reused_existing=True,
                )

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
                    SELECT id, status
                    FROM jobs
                    WHERE job_type = 'pdf_report'
                      AND input->>'idempotency_key' = %s
                    ORDER BY created_at DESC
                    LIMIT 1
                    """,
                    (input_data["idempotency_key"],),
                )
                existing = cur.fetchone()
                conn.commit()
                return ReportSubmittedResponse(
                    job_id=str(existing["id"]),
                    status=existing["status"],
                    status_url=f"/reports/jobs/{existing['id']}",
                    reused_existing=True,
                )
        conn.commit()
    finally:
        conn.close()

    return ReportSubmittedResponse(
        job_id=job_id,
        status="pending",
        status_url=f"/reports/jobs/{job_id}",
    )


@router.get(
    "/jobs/{job_id}",
    response_model=ReportJobStatusResponse,
    summary="Get PDF report job status",
)
async def get_report_job_status(job_id: str) -> ReportJobStatusResponse:
    try:
        uuid.UUID(job_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Report job not found")

    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, status, result, error, attempts
                FROM jobs
                WHERE id = %s AND job_type = 'pdf_report'
                """,
                (job_id,),
            )
            row = cur.fetchone()
    finally:
        conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Report job not found")

    result = row["result"]
    return ReportJobStatusResponse(
        job_id=str(row["id"]),
        status=row["status"],
        artifact=(result or {}).get("artifact"),
        result=result,
        error=row["error"],
        attempts=row["attempts"],
    )


@router.post(
    "/schedules",
    response_model=ReportScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Schedule recurring FlyRank PDF reports",
)
async def create_report_schedule(payload: ReportScheduleRequest) -> ReportScheduleResponse:
    next_run_at = payload.next_run_at or datetime.now(timezone.utc)

    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO report_schedules (cadence, period_days, next_run_at)
                VALUES (%s, %s, %s)
                RETURNING id, cadence, period_days, next_run_at, enabled
                """,
                (payload.cadence, payload.period_days, next_run_at),
            )
            row = cur.fetchone()
        conn.commit()
    finally:
        conn.close()

    return ReportScheduleResponse(
        schedule_id=str(row["id"]),
        cadence=row["cadence"],
        period_days=row["period_days"],
        next_run_at=row["next_run_at"],
        enabled=row["enabled"],
    )
