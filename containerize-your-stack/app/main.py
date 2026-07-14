"""
Application entry point.

Mounts the items router and exposes a health endpoint.
Not modified by BE-04.
"""

import os

from fastapi import FastAPI

from .routes import router as items_router

app = FastAPI(
    title="FlyRank Items API",
    description="BE-04 — containerised stack with Postgres repository",
    version="0.4.0",
)

app.include_router(items_router)


@app.get("/health", tags=["health"], summary="Liveness probe")
def health() -> dict:
    return {"status": "ok"}


@app.get("/health/db", tags=["health"], summary="Database connectivity check")
def health_db() -> dict:
    """Verify the Postgres connection is reachable."""
    from sqlalchemy import text
    from .db import engine
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok", "db": "reachable"}


@app.get("/health/redis", tags=["health"], summary="Redis connectivity check")
def health_redis() -> dict:
    """Ping Redis — stretch goal for BE-04."""
    import redis as redis_lib
    redis_url = os.environ.get("REDIS_URL", "redis://redis:6379/0")
    r = redis_lib.from_url(redis_url, socket_connect_timeout=2)
    r.ping()
    return {"status": "ok", "redis": "reachable"}
