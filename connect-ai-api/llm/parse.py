"""
Parse, validate, and optionally repair LLM output.

1. Strip markdown code fences if present.
2. Parse JSON.
3. Validate against EnrichResponse schema.
4. On failure → one repair retry (feed validation error back to model).
5. On second failure → raise QuarantineError (caller writes log + returns 422).
"""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path

from pydantic import ValidationError

from llm.schema import EnrichResponse

logger = logging.getLogger("connect_ai_api.llm.parse")

# ── Quarantine log ──────────────────────────────────────────────────────────

_QUARANTINE_DIR = Path(__file__).resolve().parent.parent / "logs"
_QUARANTINE_FILE = _QUARANTINE_DIR / "quarantine.jsonl"


class QuarantineError(Exception):
    """Raised when the model output cannot be repaired."""

    def __init__(self, raw_output: str, error: str):
        self.raw_output = raw_output
        self.error = error
        super().__init__(f"Quarantined: {error}")


def write_quarantine(raw_output: str, error: str, user_content: str) -> None:
    """Append a quarantine entry to logs/quarantine.jsonl."""
    _QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "error": error,
        "raw_output": raw_output[:2000],  # truncate for safety
        "user_content_preview": user_content[:500],
    }
    with open(_QUARANTINE_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    logger.warning("Quarantined model output: %s", error)


# ── Helpers ─────────────────────────────────────────────────────────────────

_CODE_FENCE_RE = re.compile(
    r"```(?:json)?\s*\n?(.*?)\n?\s*```",
    re.DOTALL,
)


def strip_code_fences(text: str) -> str:
    """Remove markdown code fences wrapping JSON, if present."""
    match = _CODE_FENCE_RE.search(text)
    if match:
        return match.group(1).strip()
    return text.strip()


def parse_json(raw: str) -> dict:
    """Parse JSON string, stripping code fences first."""
    cleaned = strip_code_fences(raw)
    return json.loads(cleaned)


def validate_response(data: dict) -> EnrichResponse:
    """Validate a parsed dict against the EnrichResponse schema."""
    return EnrichResponse.model_validate(data)


# ── Public API ──────────────────────────────────────────────────────────────

def parse_and_validate(raw_text: str) -> tuple[EnrichResponse, str | None]:
    """
    Attempt to parse and validate raw model output.

    Returns (EnrichResponse, None) on success.
    Returns (None, error_message) on failure — caller should attempt repair.
    """
    try:
        data = parse_json(raw_text)
        response = validate_response(data)
        return response, None
    except (json.JSONDecodeError, ValidationError) as exc:
        error_msg = str(exc)
        logger.info("First parse failed: %s", error_msg)
        return None, error_msg  # type: ignore[return-value]
