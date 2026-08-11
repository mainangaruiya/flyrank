# Background Job Worker

This module moves the `connect-ai-api` LLM enrichment process into a background job. It polls the `jobs` table in PostgreSQL for pending tasks, claims them atomically to prevent concurrent processing, and writes the results back to the database.

## Running Locally

1. Set your `DATABASE_URL` to point to your running PostgreSQL instance.
2. Run the worker directly using Python from the repository root:
   ```bash
   DATABASE_URL="postgresql+psycopg2://test:test@localhost:5433/test" python3 -m background-job.worker.run_worker
   ```

## Running via Docker Compose

The worker has been added as a new service to `containerize-your-stack/docker-compose.yml`. When you run:
```bash
cd containerize-your-stack
docker compose up -d
```
A container named `background-worker` will automatically start and run the worker script alongside the web API.

## Demonstrating Job Statuses

### Success Flow

1. Submit a valid enrichment job via the API:
   ```bash
   curl -X POST http://localhost:8000/jobs/enrich \
        -H 'Content-Type: application/json' \
        -d '{
            "url": "https://example.com/book",
            "title": "A Great Book",
            "content": "This is a book about things.",
            "metadata": {"description": "A book summary"},
            "scraped_at": "2026-08-01T12:00:00Z"
        }'
   ```
2. The API instantly returns a `202 Accepted` response:
   ```json
   {
       "job_id": "c1f8a...",
       "status": "pending",
       "status_url": "/jobs/c1f8a..."
   }
   ```
3. Poll the status URL until it succeeds:
   ```bash
   curl http://localhost:8000/jobs/c1f8a...
   ```
   *Watch the status transition from `pending` -> `running` -> `succeeded`. The `result` field will populate with the validated JSON from the LLM.*

### Terminal Failure Flow

1. Submit a job with a deliberately broken or confusing prompt that the LLM cannot recover from, or manually insert a row pointing to a bad model, forcing it to exhaust its 3 repair retries.
2. Poll the status URL. You will see:
   - `pending`
   - `running` (First attempt fails)
   - `pending` (Retries after exponential backoff)
   - `running` (Second attempt fails)
   - ... (Until max attempts reached)
   - `failed` (Terminal state)
3. Check the alert log to confirm the failure was recorded:
   ```bash
   cat background-job/logs/alerts.jsonl
   ```
   *You'll find a structured JSON line containing the `job_id` and the final `error` message.*
