-- ============================================================
-- init.sql  — executed once by Postgres on first container start
-- Matches the in-memory Item model field-for-field.
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS items (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    title       VARCHAR(255) NOT NULL,
    url         VARCHAR(2048) NOT NULL,
    score       DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ── Stretch: index on score for ranking queries ──────────────────────────
-- EXPLAIN ANALYZE output (before/after) is shown in the README.
CREATE INDEX IF NOT EXISTS idx_items_score ON items (score DESC);
