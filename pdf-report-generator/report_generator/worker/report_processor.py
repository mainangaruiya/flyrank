"""Processor for jobs.job_type = 'pdf_report'."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from report_generator.db import get_conn
from report_generator.reports.queries import collect_report_data
from report_generator.reports.renderer import render_pdf
from report_generator.reports.storage import artifact_reference, artifacts_dir


class ReportProcessingError(Exception):
    """Raised when PDF report generation fails."""

    def __init__(self, message: str, retryable: bool = True):
        self.retryable = retryable
        super().__init__(message)


def process_pdf_report_job(input_data: dict) -> dict:
    """Build the FlyRank activity PDF and return artifact metadata."""
    report_type = input_data.get("report_type", "flyrank_activity")
    if report_type != "flyrank_activity":
        raise ReportProcessingError(f"Unknown report type: {report_type}", retryable=False)

    period_days = input_data.get("period_days", 7)
    if period_days is not None:
        try:
            period_days = int(period_days)
        except (TypeError, ValueError) as exc:
            raise ReportProcessingError("period_days must be an integer or null", retryable=False) from exc
        if period_days <= 0:
            raise ReportProcessingError("period_days must be greater than zero", retryable=False)

    generated_slug = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path: Path = artifacts_dir() / f"flyrank-activity-{generated_slug}.pdf"

    conn = get_conn()
    try:
        data = collect_report_data(conn, period_days=period_days)
        render_pdf(data, output_path)
    finally:
        conn.close()

    artifact = artifact_reference(output_path)
    return {
        "report_type": report_type,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "period_days": period_days,
        "artifact": artifact,
        "summary": {
            "total_items": data["item_summary"]["total_items"],
            "total_jobs": data["job_summary"]["total_jobs"],
        },
    }

