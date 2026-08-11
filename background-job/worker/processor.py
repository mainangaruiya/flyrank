"""
Job processor — executes enrichment work using connect-ai-api's LLM logic.

Imports the existing parse → validate → repair-once flow from
connect-ai-api/llm/ directly (no duplication).
"""

from __future__ import annotations

import logging
import os
import sys

# ── Make connect-ai-api importable ──────────────────────────────────────────
_CONNECT_AI_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "connect-ai-api")
)
if _CONNECT_AI_PATH not in sys.path:
    sys.path.insert(0, _CONNECT_AI_PATH)

from llm.client import (  # noqa: E402
    LLMProviderError,
    LLMTimeoutError,
    call_llm,
    call_llm_repair,
)
from llm.parse import parse_and_validate, write_quarantine  # noqa: E402
from llm.schema import EnrichRequest  # noqa: E402

logger = logging.getLogger("background_job.worker.processor")


class ProcessingError(Exception):
    """Raised when a job fails processing (retryable or terminal)."""

    def __init__(self, message: str, retryable: bool = True):
        self.retryable = retryable
        super().__init__(message)


def _format_user_content(input_data: dict) -> str:
    """Build the user-message string from the job's input payload."""
    return (
        f"title: {input_data.get('title', '')}\n"
        f"url: {input_data.get('url', '')}\n"
        f"content: {input_data.get('content', '')}\n"
        f"metadata.description: {input_data.get('metadata', {}).get('description', '')}\n"
        f"scraped_at: {input_data.get('scraped_at', '')}"
    )


def process_enrich_job(input_data: dict) -> dict:
    """
    Run the full enrich flow: LLM call → parse → validate → repair once.

    Returns the validated result as a dict on success.
    Raises ProcessingError on failure.
    """
    user_content = _format_user_content(input_data)

    # ── First LLM call ──────────────────────────────────────────────────
    try:
        result = call_llm(user_content)
    except LLMTimeoutError as exc:
        raise ProcessingError(f"LLM timeout: {exc}", retryable=True)
    except LLMProviderError as exc:
        raise ProcessingError(
            f"LLM provider error ({exc.status_code}): {exc.detail[:200]}",
            retryable=False,
        )

    response, error = parse_and_validate(result.content)
    if response is not None:
        return response.model_dump(mode="json")

    # ── Repair retry (one attempt) ──────────────────────────────────────
    logger.info("Attempting repair retry for validation error: %s", error)
    try:
        repair_result = call_llm_repair(user_content, error)  # type: ignore[arg-type]
    except LLMTimeoutError as exc:
        raise ProcessingError(f"LLM repair timeout: {exc}", retryable=True)
    except LLMProviderError as exc:
        raise ProcessingError(
            f"LLM repair provider error ({exc.status_code}): {exc.detail[:200]}",
            retryable=False,
        )

    response, repair_error = parse_and_validate(repair_result.content)
    if response is not None:
        return response.model_dump(mode="json")

    # ── Quarantine on second failure ────────────────────────────────────
    write_quarantine(
        raw_output=repair_result.content,
        error=repair_error or "Unknown validation error",
        user_content=user_content,
    )
    raise ProcessingError(
        f"Validation failed after repair: {repair_error}",
        retryable=True,
    )
