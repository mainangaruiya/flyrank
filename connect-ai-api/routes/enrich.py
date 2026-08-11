"""
POST /enrich endpoint.

Accepts one scraped record (matching records.jsonl), validates input via
Pydantic (400 + field name on bad input), and returns structured enrichment.

Supports:
  LLM_STUB=1       — skip the model, return a hard-coded valid response
  LLM_ENABLED=false — kill switch, return 503 immediately

Error handling:
  - Timeout (30s)     → 504
  - Non-retryable 4xx → 502
  - Parse failure x2  → 422 + quarantine log
"""

from __future__ import annotations

import logging
import os

from fastapi import APIRouter, HTTPException

from llm.client import (
    LLMProviderError,
    LLMTimeoutError,
    call_llm,
    call_llm_repair,
)
from llm.parse import parse_and_validate, write_quarantine
from llm.schema import Category, EnrichRequest, EnrichResponse, QualityFlag

logger = logging.getLogger("connect_ai_api.routes.enrich")
router = APIRouter(tags=["enrich"])


def _stub_response() -> EnrichResponse:
    """Return a deterministic, schema-valid stub (for LLM_STUB=1)."""
    return EnrichResponse(
        category=Category.other,
        summary="Stub enrichment response — no model was called.",
        quality_flags=[],
        confidence=0.0,
    )


def _format_user_content(payload: EnrichRequest) -> str:
    """Build the user-message content from the input payload."""
    return (
        f"title: {payload.title}\n"
        f"url: {payload.url}\n"
        f"content: {payload.content}\n"
        f"metadata.description: {payload.metadata.description}\n"
        f"scraped_at: {payload.scraped_at}"
    )


@router.post("/enrich", response_model=EnrichResponse, summary="Enrich a scraped record")
async def enrich(payload: EnrichRequest) -> EnrichResponse:
    """
    Classify and summarise a single scraped record.

    Input validation happens automatically via Pydantic; FastAPI returns a
    422 with field-level errors if the payload is invalid.
    """

    # ── Kill switch ─────────────────────────────────────────────────────
    if os.environ.get("LLM_ENABLED", "true").lower() == "false":
        raise HTTPException(status_code=503, detail="LLM enrichment is disabled")

    # ── Stub mode ───────────────────────────────────────────────────────
    if os.environ.get("LLM_STUB") == "1":
        return _stub_response()

    # ── Build user content ──────────────────────────────────────────────
    user_content = _format_user_content(payload)

    # ── First LLM call ──────────────────────────────────────────────────
    try:
        result = call_llm(user_content)
    except LLMTimeoutError:
        raise HTTPException(status_code=504, detail="LLM request timed out")
    except LLMProviderError as exc:
        raise HTTPException(status_code=502, detail=f"LLM provider error: {exc.detail[:200]}")

    response, error = parse_and_validate(result.content)
    if response is not None:
        return response

    # ── Repair retry (one attempt) ──────────────────────────────────────
    logger.info("Attempting repair retry for validation error: %s", error)
    try:
        repair_result = call_llm_repair(user_content, error)  # type: ignore[arg-type]
    except LLMTimeoutError:
        raise HTTPException(status_code=504, detail="LLM repair request timed out")
    except LLMProviderError as exc:
        raise HTTPException(status_code=502, detail=f"LLM provider error: {exc.detail[:200]}")

    response, repair_error = parse_and_validate(repair_result.content)
    if response is not None:
        return response

    # ── Quarantine on second failure ────────────────────────────────────
    write_quarantine(
        raw_output=repair_result.content,
        error=repair_error or "Unknown validation error",
        user_content=user_content,
    )
    raise HTTPException(
        status_code=422,
        detail="Model output failed validation after repair retry. Entry quarantined.",
    )
