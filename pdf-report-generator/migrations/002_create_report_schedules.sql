CREATE TABLE IF NOT EXISTS report_schedules (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    cadence     TEXT        NOT NULL CHECK (cadence IN ('daily', 'weekly')),
    period_days INTEGER     NOT NULL DEFAULT 7 CHECK (period_days > 0),
    enabled     BOOLEAN     NOT NULL DEFAULT true,
    next_run_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_run_at TIMESTAMPTZ,
    last_job_id UUID,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_report_schedules_due
    ON report_schedules (next_run_at)
    WHERE enabled = true;
