-- 001_create_jobs.sql
-- Creates the "jobs" table in the existing Postgres database.
--
-- Run against the containerize-your-stack Postgres container:
--   docker compose exec db psql -U <POSTGRES_USER> -d <POSTGRES_DB> -f /tmp/001_create_jobs.sql
-- Or from the host (port 5433 is mapped):
--   psql postgresql://<user>:<password>@localhost:5433/<dbname> -f background-job/migrations/001_create_jobs.sql

CREATE TABLE IF NOT EXISTS jobs (
    id              UUID            PRIMARY KEY DEFAULT gen_random_uuid(),
    job_type        TEXT            NOT NULL DEFAULT 'enrich',
    input           JSONB           NOT NULL,
    status          TEXT            NOT NULL DEFAULT 'pending'
                                    CHECK (status IN ('pending', 'running', 'succeeded', 'failed')),
    result          JSONB,
    error           TEXT,
    attempts        INTEGER         NOT NULL DEFAULT 0,
    max_attempts    INTEGER         NOT NULL DEFAULT 3,
    next_attempt_at TIMESTAMPTZ     NOT NULL DEFAULT now(),
    claimed_by      TEXT,
    claimed_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ     NOT NULL DEFAULT now()
);

-- Index for the worker's polling query: pending jobs ordered by created_at
CREATE INDEX IF NOT EXISTS idx_jobs_pending_poll
    ON jobs (created_at)
    WHERE status = 'pending';

-- Index for stale-job sweep: running jobs by claimed_at
CREATE INDEX IF NOT EXISTS idx_jobs_running_stale
    ON jobs (claimed_at)
    WHERE status = 'running';
