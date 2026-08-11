"""
Job management endpoints.

POST /jobs/enrich  — submit an enrichment job, returns 202 + job_id
GET  /jobs/{id}    — poll job status and result
"""

from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

import psycopg2
import psycopg2.extras

# ── Import connect-ai-api's INPUT schema (don't duplicate) ─────────────────
import sys as _sys

_CONNECT_AI_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "connect-ai-api")
)
if _CONNECT_AI_PATH not in _sys.path:
    _sys.path.insert(0, _CONNECT_AI_PATH)

from llm.schema import EnrichRequest  # noqa: E402

# ── Register psycopg2 UUID adapter ─────────────────────────────────────────
psycopg2.extras.register_uuid()

router = APIRouter(prefix="/jobs", tags=["jobs"])


# ── Response models ─────────────────────────────────────────────────────────

class JobSubmittedResponse(BaseModel):
    job_id: str
    status: str
    status_url: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    result: dict | None = None
    error: str | None = None
    attempts: int


# ── Database helper ─────────────────────────────────────────────────────────

def _get_raw_dsn() -> str:
    """
    Convert the SQLAlchemy DATABASE_URL to a plain libpq DSN.
    containerize-your-stack uses 'postgresql+psycopg2://...' — strip the
    driver suffix so plain psycopg2 can connect.
    """
    url = os.environ["DATABASE_URL"]
    if url.startswith("postgresql+psycopg2://"):
        url = "postgresql://" + url[len("postgresql+psycopg2://"):]
    return url


def _get_conn():
    """Return a new psycopg2 connection (autocommit=False)."""
    return psycopg2.connect(_get_raw_dsn())


# ── POST /jobs/enrich ───────────────────────────────────────────────────────

@router.post(
    "/enrich",
    response_model=JobSubmittedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Submit an enrichment job",
)
async def submit_enrich_job(payload: EnrichRequest) -> JobSubmittedResponse:
    """
    Validate the input against connect-ai-api's EnrichRequest schema,
    insert a pending job row, and return 202 immediately.
    """
    job_id = str(uuid.uuid4())
    input_data = payload.model_dump(mode="json")

    conn = _get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO jobs (id, job_type, input, status)
                VALUES (%s, 'enrich', %s, 'pending')
                """,
                (job_id, psycopg2.extras.Json(input_data)),
            )
        conn.commit()
    finally:
        conn.close()

    return JobSubmittedResponse(
        job_id=job_id,
        status="pending",
        status_url=f"/jobs/{job_id}",
    )


# ── GET /jobs/{id} ──────────────────────────────────────────────────────────

@router.get(
    "/{job_id}",
    response_model=JobStatusResponse,
    summary="Get job status and result",
)
async def get_job_status(job_id: str) -> JobStatusResponse:
    """Return the current state of a job. 404 if not found."""

    # Validate UUID format
    try:
        uuid.UUID(job_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Job not found")

    conn = _get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                "SELECT id, status, result, error, attempts FROM jobs WHERE id = %s",
                (job_id,),
            )
            row = cur.fetchone()
    finally:
        conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return JobStatusResponse(
        job_id=str(row["id"]),
        status=row["status"],
        result=row["result"],
        error=row["error"],
        attempts=row["attempts"],
    )
