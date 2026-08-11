"""
Provider-agnostic LLM client with production features.

- 30s timeout → 504
- Retry on timeout/429/5xx with exponential backoff + jitter
- Never retry on 400/401/403
- Structured cost log per call
- LLM_ENABLED=false kill switch
"""

from __future__ import annotations

import json
import logging
import os
import random
import time
from pathlib import Path

import httpx

logger = logging.getLogger("connect_ai_api.llm.client")
cost_logger = logging.getLogger("connect_ai_api.llm.cost")

# Ensure cost logger outputs even if root isn't configured
if not cost_logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(message)s"))
    cost_logger.addHandler(_handler)
    cost_logger.setLevel(logging.INFO)

# ── Configuration ───────────────────────────────────────────────────────────

_BASE_URL = os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1")
_API_KEY = os.environ.get("LLM_API_KEY", "")
_MODEL = os.environ.get("LLM_MODEL", "openrouter/auto")
_TIMEOUT = 30  # seconds
_PROMPT_VERSION = "enrich-v1"

# Retry config
_MAX_RETRIES = 3
_RETRY_BASE_DELAY = 1.0  # seconds
_RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
_NON_RETRYABLE_STATUS_CODES = {400, 401, 403}

# ── Load system prompt ──────────────────────────────────────────────────────

_PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "enrich-v1.md"


def _load_system_prompt() -> str:
    return _PROMPT_PATH.read_text(encoding="utf-8")


# ── Result container ────────────────────────────────────────────────────────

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


# ── Retry and timeout errors ───────────────────────────────────────────────

class LLMTimeoutError(Exception):
    """Raised when all retries are exhausted due to timeouts."""
    pass


class LLMProviderError(Exception):
    """Raised on non-retryable upstream errors (400/401/403)."""

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"LLM provider error {status_code}: {detail}")


# ── Cost logging ────────────────────────────────────────────────────────────

def _log_cost(result: LLMCallResult, repair_count: int) -> None:
    """Emit a structured JSON cost log line."""
    entry = {
        "event": "llm_call",
        "prompt_version": result.prompt_version,
        "model": result.model,
        "prompt_tokens": result.prompt_tokens,
        "completion_tokens": result.completion_tokens,
        "total_tokens": result.prompt_tokens + result.completion_tokens,
        "duration_ms": result.duration_ms,
        "repair_count": repair_count,
    }
    cost_logger.info(json.dumps(entry, ensure_ascii=False))


# ── Core HTTP call with retry ───────────────────────────────────────────────

def _make_request(messages: list[dict]) -> LLMCallResult:
    """
    Make an OpenAI-compatible chat/completions request with retries.

    Retries on timeout, 429, and 5xx with exponential backoff + jitter.
    Never retries on 400, 401, 403.
    """
    headers: dict[str, str] = {
        "Content-Type": "application/json",
    }
    if _API_KEY:
        headers["Authorization"] = f"Bearer {_API_KEY}"

    payload = {
        "model": _MODEL,
        "temperature": 0.2,
        "messages": messages,
    }

    last_exception: Exception | None = None

    for attempt in range(_MAX_RETRIES + 1):
        start = time.monotonic()
        try:
            with httpx.Client(base_url=_BASE_URL, timeout=_TIMEOUT) as client:
                resp = client.post("/chat/completions", json=payload, headers=headers)

                # Non-retryable client errors
                if resp.status_code in _NON_RETRYABLE_STATUS_CODES:
                    raise LLMProviderError(
                        status_code=resp.status_code,
                        detail=resp.text[:500],
                    )

                # Retryable server errors
                if resp.status_code in _RETRYABLE_STATUS_CODES:
                    last_exception = httpx.HTTPStatusError(
                        message=f"HTTP {resp.status_code}",
                        request=resp.request,
                        response=resp,
                    )
                    if attempt < _MAX_RETRIES:
                        _backoff(attempt)
                        continue
                    raise last_exception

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

        except httpx.TimeoutException as exc:
            last_exception = exc
            logger.warning("LLM request timeout (attempt %d/%d)", attempt + 1, _MAX_RETRIES + 1)
            if attempt < _MAX_RETRIES:
                _backoff(attempt)
                continue
            raise LLMTimeoutError("LLM request timed out after all retries") from exc

        except LLMProviderError:
            raise  # never retry 400/401/403

        except httpx.HTTPStatusError:
            if attempt >= _MAX_RETRIES:
                raise
            _backoff(attempt)

    # Should not reach here, but just in case
    raise LLMTimeoutError("LLM request failed after all retries")


def _backoff(attempt: int) -> None:
    """Exponential backoff with jitter."""
    delay = _RETRY_BASE_DELAY * (2 ** attempt) + random.uniform(0, 1)
    logger.info("Backing off %.1fs before retry (attempt %d)", delay, attempt + 2)
    time.sleep(delay)


# ── Public API ──────────────────────────────────────────────────────────────

def call_llm(user_content: str) -> LLMCallResult:
    """
    Send one chat-completion request with the system prompt and user content.
    Handles retries and timeout internally.
    """
    system_prompt = _load_system_prompt()
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]
    result = _make_request(messages)
    _log_cost(result, repair_count=0)
    return result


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
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": repair_user},
    ]
    result = _make_request(messages)
    _log_cost(result, repair_count=1)
    return result
