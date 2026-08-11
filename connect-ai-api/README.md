# Connect AI API — LLM Enrichment Service

A self-contained LLM-powered enrichment service designed to classify and summarize crawled records from `books.toscrape.com`.

Integrated into the **FastAPI + PostgreSQL** backend via router mounting.

---

## Features

- **Pydantic Validation**: Strict type-checking on input data (matching raw scraper formats) and output classifications (closed category/flag lists).
- **Auto-Repair / Retry**: On validation failure, passes validation error back to the model for one clean repair attempt.
- **Quarantine Logging**: On persistent validation failures, log entries are quarantined to `logs/quarantine.jsonl` to keep bad model text away from downstream systems.
- **Production Resilience**:
  - 30-second client timeouts (raising HTTP 504).
  - Exponential backoff with jitter on timeouts, 429s, and 5xx errors.
  - No retries on 400/401/403 (raises HTTP 502/503).
  - Kill-switch (`LLM_ENABLED=false`) returning HTTP 503.
- **Cost / Usage Logging**: Emits structured JSON metrics to stdout for every LLM invocation, tracking token counts, durations, model versions, and repair counts.
- **Evaluation Framework**: 8 hand-labeled evaluation cases covering product listing, detail pages, navigation pages, low-signal items, and encoding errors to measure classification accuracy.

---

## Configuration (`.env`)

Copy `.env.example` to `.env` and set up the following parameters:

```env
# Provider settings (default OpenRouter; easily swapped to Ollama)
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_API_KEY=your-api-key-here
LLM_MODEL=openrouter/auto

# Testing & Control
# LLM_STUB=1       # Skip LLM requests, return hardcoded schema-valid responses
# LLM_ENABLED=false # Complete feature kill-switch (HTTP 503)
```

---

## API Contract (POST `/enrich`)

### Input Schema
Expects a JSON object matching `week5-polite-scraper` output:
```json
{
  "url": "string (URL)",
  "title": "string (Title)",
  "content": "string (1-5000 characters of page content)",
  "metadata": {
    "description": "string (meta description)"
  },
  "scraped_at": "string (ISO-8601 timestamp)"
}
```

### Output Schema
```json
{
  "category": "product_listing | product_detail | navigation | other",
  "summary": "string (One sentence summarizing the page content)",
  "quality_flags": ["incomplete" | "duplicate_suspected" | "low_signal" | "encoding_error"],
  "confidence": 0.95
}
```

---

## Running Evaluations

To run the test cases against a running instance of the FastAPI endpoint:

```bash
python3 connect-ai-api/evals/run_evals.py --base-url http://localhost:8000
```
