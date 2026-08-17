"""Postgres aggregations used by the FlyRank PDF report."""

from __future__ import annotations

from datetime import datetime, timezone

import psycopg2.extras


SCORE_BUCKET_SQL = """
SELECT bucket, COUNT(*) AS count
FROM (
    SELECT CASE
        WHEN score < 20 THEN '0-19'
        WHEN score < 40 THEN '20-39'
        WHEN score < 60 THEN '40-59'
        WHEN score < 80 THEN '60-79'
        ELSE '80+'
    END AS bucket
    FROM items
) AS buckets
GROUP BY bucket
ORDER BY CASE bucket
    WHEN '0-19' THEN 1
    WHEN '20-39' THEN 2
    WHEN '40-59' THEN 3
    WHEN '60-79' THEN 4
    ELSE 5
END
"""


def collect_report_data(conn, period_days: int | None = 7) -> dict:
    """Collect item ranking and job-health data from the existing database."""
    job_window_sql = ""
    params: list[object] = []
    if period_days is not None:
        job_window_sql = "WHERE created_at >= now() - interval '%s days'"
        params.append(period_days)

    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute(
            """
            SELECT
                COUNT(*)::int AS total_items,
                COALESCE(ROUND(AVG(score)::numeric, 2), 0)::float AS average_score,
                COALESCE(MAX(score), 0)::float AS highest_score
            FROM items
            """
        )
        item_summary = dict(cur.fetchone())

        cur.execute(
            """
            SELECT title, url, score, created_at
            FROM items
            ORDER BY score DESC, created_at DESC
            LIMIT 10
            """
        )
        top_items = [dict(row) for row in cur.fetchall()]

        cur.execute(SCORE_BUCKET_SQL)
        score_buckets = [dict(row) for row in cur.fetchall()]

        cur.execute(
            f"""
            SELECT
                COUNT(*)::int AS total_jobs,
                COALESCE(ROUND(AVG(attempts)::numeric, 2), 0)::float AS average_attempts,
                COALESCE(MAX(attempts), 0)::int AS max_attempts
            FROM jobs
            {job_window_sql}
            """,
            params,
        )
        job_summary = dict(cur.fetchone())

        cur.execute(
            f"""
            SELECT status, COUNT(*)::int AS count
            FROM jobs
            {job_window_sql}
            GROUP BY status
            ORDER BY status
            """,
            params,
        )
        jobs_by_status = [dict(row) for row in cur.fetchall()]

        cur.execute(
            f"""
            SELECT id, job_type, attempts, error, updated_at
            FROM jobs
            {job_window_sql}
            AND status = 'failed'
            ORDER BY updated_at DESC
            LIMIT 5
            """ if job_window_sql else """
            SELECT id, job_type, attempts, error, updated_at
            FROM jobs
            WHERE status = 'failed'
            ORDER BY updated_at DESC
            LIMIT 5
            """,
            params,
        )
        failed_jobs = [dict(row) for row in cur.fetchall()]

    return {
        "generated_at": datetime.now(timezone.utc),
        "period_days": period_days,
        "item_summary": item_summary,
        "top_items": top_items,
        "score_buckets": score_buckets,
        "job_summary": job_summary,
        "jobs_by_status": jobs_by_status,
        "failed_jobs": failed_jobs,
    }

