"""
POST /enrich endpoint.

Accepts one scraped record (matching records.jsonl), validates input via
Pydantic (400 + field name on bad input), and returns structured enrichment.

Supports:
  LLM_STUB=1       — skip the model, return a hard-coded valid response
  LLM_ENABLED=false — kill switch, return 503 immediately
"""

from __future__ import annotations

import os

from fastapi import APIRouter, HTTPException

from llm.schema import Category, EnrichRequest, EnrichResponse, QualityFlag

router = APIRouter(tags=["enrich"])


def _stub_response() -> EnrichResponse:
    """Return a deterministic, schema-valid stub (for LLM_STUB=1)."""
    return EnrichResponse(
        category=Category.other,
        summary="Stub enrichment response — no model was called.",
        quality_flags=[],
        confidence=0.0,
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

    # ── Real LLM call (wired in Stage 4) ────────────────────────────────
    # Placeholder — will be replaced when client.py and parse.py are ready
    return _stub_response()
