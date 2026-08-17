"""Database helpers shared by the report API and worker."""

from __future__ import annotations

import os

import psycopg2


def get_raw_dsn() -> str:
    """Return a libpq-compatible DSN from the app's SQLAlchemy DATABASE_URL."""
    url = os.environ["DATABASE_URL"]
    if url.startswith("postgresql+psycopg2://"):
        return "postgresql://" + url[len("postgresql+psycopg2://"):]
    return url


def get_conn():
    conn = psycopg2.connect(get_raw_dsn())
    conn.autocommit = False
    return conn

