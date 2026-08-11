"""
Provider-agnostic LLM client.

Reads LLM_BASE_URL, LLM_API_KEY, LLM_MODEL from environment.
Sends the system prompt (from prompts/enrich-v1.md) as the system message
and the user record as the user message — never concatenated.

temperature=0.2 for deterministic-ish output.
"""

from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

import httpx

logger = logging.getLogger("connect_ai_api.llm.client")

# ── Configuration ───────────────────────────────────────────────────────────

_BASE_URL = os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1")
_API_KEY = os.environ.get("LLM_API_KEY", "")
_MODEL = os.environ.get("LLM_MODEL", "openrouter/auto")
_TIMEOUT = 30  # seconds
_PROMPT_VERSION = "enrich-v1"

# ── Load system prompt ──────────────────────────────────────────────────────

_PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "enrich-v1.md"


def _load_system_prompt() -> str:
    return _PROMPT_PATH.read_text(encoding="utf-8")


# ── Public API ──────────────────────────────────────────────────────────────

class LLMCallResult:
    """Container for a single LLM call result and its metadata."""

    __slots__ = (
        "content", "prompt_tokens", "completion_tokens",
        "duration_ms", "model", "prompt_version",
    )

    def __init__(
        self,
        content: str,
        prompt_tokens: int,
        completion_tokens: int,
        duration_ms: float,
        model: str,
        prompt_version: str,
    ):
        self.content = content
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.duration_ms = duration_ms
        self.model = model
        self.prompt_version = prompt_version


def call_llm(user_content: str) -> LLMCallResult:
    """
    Send one chat-completion request.

    Returns an LLMCallResult with the assistant's text and token counts.
    Raises httpx.TimeoutException on timeout or httpx.HTTPStatusError on
    non-2xx responses (caller handles retries).
    """
    system_prompt = _load_system_prompt()

    headers = {
        "Content-Type": "application/json",
    }
    if _API_KEY:
        headers["Authorization"] = f"Bearer {_API_KEY}"

    payload = {
        "model": _MODEL,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
    }

    start = time.monotonic()

    with httpx.Client(base_url=_BASE_URL, timeout=_TIMEOUT) as client:
        resp = client.post("/chat/completions", json=payload, headers=headers)
        resp.raise_for_status()

    elapsed_ms = (time.monotonic() - start) * 1000.0
    body = resp.json()

    choice = body["choices"][0]
    usage = body.get("usage", {})

    return LLMCallResult(
        content=choice["message"]["content"],
        prompt_tokens=usage.get("prompt_tokens", 0),
        completion_tokens=usage.get("completion_tokens", 0),
        duration_ms=round(elapsed_ms, 1),
        model=body.get("model", _MODEL),
        prompt_version=_PROMPT_VERSION,
    )


def call_llm_repair(user_content: str, validation_error: str) -> LLMCallResult:
    """
    Repair call: resend the original content plus the validation error,
    asking the model to fix its output.
    """
    system_prompt = _load_system_prompt()

    repair_user = (
        f"{user_content}\n\n"
        f"---\n"
        f"Your previous response was invalid. Fix the following error and "
        f"return ONLY the corrected JSON:\n{validation_error}"
    )

    headers = {
        "Content-Type": "application/json",
    }
    if _API_KEY:
        headers["Authorization"] = f"Bearer {_API_KEY}"

    payload = {
        "model": _MODEL,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": repair_user},
        ],
    }

    start = time.monotonic()

    with httpx.Client(base_url=_BASE_URL, timeout=_TIMEOUT) as client:
        resp = client.post("/chat/completions", json=payload, headers=headers)
        resp.raise_for_status()

    elapsed_ms = (time.monotonic() - start) * 1000.0
    body = resp.json()

    choice = body["choices"][0]
    usage = body.get("usage", {})

    return LLMCallResult(
        content=choice["message"]["content"],
        prompt_tokens=usage.get("prompt_tokens", 0),
        completion_tokens=usage.get("completion_tokens", 0),
        duration_ms=round(elapsed_ms, 1),
        model=body.get("model", _MODEL),
        prompt_version=_PROMPT_VERSION,
    )
