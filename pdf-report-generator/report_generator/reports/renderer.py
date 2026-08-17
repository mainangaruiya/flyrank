"""PDF rendering with ReportLab."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _text(value: object) -> str:
    if value is None:
        return ""
    return str(value)


def _table(rows: list[list[object]], col_widths: list[float] | None = None) -> Table:
    table = Table([[ _text(cell) for cell in row] for row in rows], colWidths=col_widths)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#d1d5db")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fafb")]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def render_pdf(data: dict, output_path: Path) -> None:
    """Render collected report data into a PDF file."""
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
    )

    item_summary = data["item_summary"]
    job_summary = data["job_summary"]
    period = f"Last {data['period_days']} days" if data["period_days"] else "All time"

    story = [
        Paragraph("FlyRank Activity Report", styles["Title"]),
        Paragraph(f"Generated at: {data['generated_at'].isoformat()} | Job period: {period}", styles["Normal"]),
        Spacer(1, 0.18 * inch),
        Paragraph("Executive Summary", styles["Heading2"]),
        _table(
            [
                ["Metric", "Value"],
                ["Total items", item_summary["total_items"]],
                ["Average item score", item_summary["average_score"]],
                ["Highest item score", item_summary["highest_score"]],
                ["Total jobs", job_summary["total_jobs"]],
                ["Average job attempts", job_summary["average_attempts"]],
                ["Max job attempts", job_summary["max_attempts"]],
            ],
            [2.4 * inch, 3.4 * inch],
        ),
        Spacer(1, 0.18 * inch),
        Paragraph("Item Score Distribution", styles["Heading2"]),
    ]

    max_bucket = max([row["count"] for row in data["score_buckets"]] or [1])
    bucket_rows = [["Bucket", "Count", "Bar"]]
    for row in data["score_buckets"]:
        bar = "#" * max(1, round((row["count"] / max_bucket) * 24)) if row["count"] else ""
        bucket_rows.append([row["bucket"], row["count"], bar])
    story.extend([_table(bucket_rows, [1.2 * inch, 0.8 * inch, 3.8 * inch]), Spacer(1, 0.18 * inch)])

    top_rows = [["Title", "Score", "URL", "Created"]]
    for item in data["top_items"]:
        top_rows.append([
            item["title"][:70],
            item["score"],
            item["url"][:80],
            item["created_at"].strftime("%Y-%m-%d"),
        ])
    story.extend([
        Paragraph("Top Ranked Items", styles["Heading2"]),
        _table(top_rows, [2.0 * inch, 0.55 * inch, 2.8 * inch, 0.85 * inch]),
        Spacer(1, 0.18 * inch),
    ])

    status_rows = [["Status", "Count"]] + [[row["status"], row["count"]] for row in data["jobs_by_status"]]
    story.extend([
        Paragraph("Recent Job Health", styles["Heading2"]),
        _table(status_rows, [2.2 * inch, 1.0 * inch]),
        Spacer(1, 0.18 * inch),
    ])

    failed_rows = [["Job ID", "Type", "Attempts", "Updated", "Error"]]
    for job in data["failed_jobs"]:
        failed_rows.append([
            str(job["id"])[:8],
            job["job_type"],
            job["attempts"],
            job["updated_at"].strftime("%Y-%m-%d %H:%M"),
            (job["error"] or "")[:95],
        ])
    if len(failed_rows) == 1:
        failed_rows.append(["-", "-", "-", "-", "No failed jobs in this period"])
    story.extend([
        Paragraph("Latest Failures", styles["Heading2"]),
        _table(failed_rows, [0.65 * inch, 0.9 * inch, 0.55 * inch, 1.1 * inch, 3.0 * inch]),
    ])

    doc.build(story)

