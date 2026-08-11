"""
Alerting mechanism for terminal job failures.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger("background_job.worker.alerts")

_LOGS_DIR = Path(__file__).resolve().parent.parent / "logs"
_ALERTS_FILE = _LOGS_DIR / "alerts.jsonl"


def alert_on_terminal_failure(job_id: str, job_type: str, attempts: int, error: str) -> None:
    """
    Trigger an alert when a job reaches a terminal 'failed' state.
    Writes to stdout at ERROR level and appends a structured JSON line to alerts.jsonl.
    """
    # 1. Log to stdout at ERROR level
    logger.error(
        "TERMINAL FAILURE | Job ID: %s | Type: %s | Attempts: %d | Error: %s",
        job_id, job_type, attempts, error,
    )

    # 2. Append to alerts.jsonl
    _LOGS_DIR.mkdir(parents=True, exist_ok=True)
    alert_payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "job_id": job_id,
        "job_type": job_type,
        "attempts": attempts,
        "error": error,
    }

    try:
        with open(_ALERTS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(alert_payload, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.exception("Failed to write to alerts.jsonl: %s", exc)
