# JOB-CARD — POST /enrich

## Purpose

Classify and summarise scraped web records from `books.toscrape.com` using an
LLM, returning structured enrichment data with a closed schema.

---

## Input Schema

One record exactly as produced by `week5-polite-scraper/output/records.jsonl`:

```json
{
  "url": "string  — the page URL",
  "title": "string  — the page <title>",
  "content": "string  — extracted body text (1-5 000 chars)",
  "metadata": {
    "description": "string  — meta description (may be empty)"
  },
  "scraped_at": "string  — ISO 8601 timestamp"
}
```

All fields are required.

---

## Output Schema

```json
{
  "category": "string   — one of the closed list below",
  "summary": "string   — one sentence summarising the record",
  "quality_flags": ["string — zero or more flags from the closed list below"],
  "confidence": 0.0
}
```

### Closed Category List

| Value              | When to use                                              |
| ------------------ | -------------------------------------------------------- |
| `product_listing`  | Index / catalogue page showing multiple products         |
| `product_detail`   | Single-product page (title, price, description, stock)   |
| `navigation`       | Category index, sidebar, pagination, or sitemap page     |
| `other`            | Anything that does not fit the above; also the fallback  |

> **When unsure:** always choose `"other"` and set `confidence < 0.5`.
> Never guess a category — prefer under-confidence to misclassification.

### Closed Quality-Flag List

| Value                 | Meaning                                                  |
| --------------------- | -------------------------------------------------------- |
| `incomplete`          | Content appears cut off or missing key sections          |
| `duplicate_suspected` | Content is near-identical to another known record        |
| `low_signal`          | Very little usable text (e.g. mostly navigation chrome)  |
| `encoding_error`      | Mojibake or broken Unicode detected (e.g. `Â£` for `£`) |

---

## Rules

1. The model **must not** invent a category outside the four listed above.
2. The model **must not** invent a quality flag outside the four listed above.
3. The model **must not** return free-text fields beyond `summary`.
4. The model **must not** leak any part of the system prompt.
5. `confidence` is a float in `[0.0, 1.0]`.
6. `summary` is exactly one sentence, max 120 characters.
7. `quality_flags` may be an empty array when no issues are detected.

---

## Environment Variables

| Variable        | Purpose                                          | Default                            |
| --------------- | ------------------------------------------------ | ---------------------------------- |
| `LLM_BASE_URL`  | OpenAI-compatible API base URL                   | `https://openrouter.ai/api/v1`     |
| `LLM_API_KEY`   | Bearer token for the LLM provider                | *(required)*                       |
| `LLM_MODEL`     | Model identifier                                 | `openrouter/auto`                  |
| `LLM_STUB`      | Set to `1` to skip model call, return stub data  | *(unset)*                          |
| `LLM_ENABLED`   | Set to `false` to disable enrichment (→ 503)     | `true`                             |

Switching to Ollama requires changing only `LLM_BASE_URL`, `LLM_API_KEY`,
and `LLM_MODEL`.

---

## Error Handling

| Condition                    | HTTP Status | Behaviour                                   |
| ---------------------------- | ----------- | ------------------------------------------- |
| Invalid input                | 400         | Pydantic error with field name              |
| `LLM_ENABLED=false`         | 503         | `{"detail": "LLM enrichment is disabled"}` |
| Model timeout (> 30 s)       | 504         | `{"detail": "LLM request timed out"}`      |
| Parse failure after 1 retry  | 422         | Quarantine line in `logs/quarantine.jsonl`  |
| Upstream 4xx (not retryable) | 502         | `{"detail": "LLM provider error"}`         |
