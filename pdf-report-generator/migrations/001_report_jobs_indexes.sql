-- Speeds up idempotent report-job lookup without changing the generic jobs contract.

CREATE UNIQUE INDEX IF NOT EXISTS idx_jobs_pdf_report_idempotency
    ON jobs ((input->>'idempotency_key'))
    WHERE job_type = 'pdf_report';
