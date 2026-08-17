# PDF Report Generator

Week 7 Build+ assignment service for generating FlyRank activity reports as background jobs.

## Report Source

The report queries the existing Postgres database and aggregates:

- `items`: total items, average/highest score, score buckets, and top ranked items.
- `jobs`: job counts by status, retry attempts, and recent terminal failures.

## API

Submit a report job:

```bash
curl -X POST http://localhost:8000/reports/flyrank \
  -H 'Content-Type: application/json' \
  -d '{"period_days": 7}'
```

Poll status:

```bash
curl http://localhost:8000/reports/jobs/<job_id>
```

The status response returns an artifact reference only. PDF bytes are written to disk under `pdf-report-generator/artifacts/`.

## Background Processing

The existing BE-06 worker polls the shared `jobs` table. Report jobs use `job_type='pdf_report'`, so retries, stale-job recovery, and terminal failure alerts reuse the existing worker pattern.

