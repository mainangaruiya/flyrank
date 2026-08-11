"""
Pydantic models for the /enrich endpoint.

INPUT  — mirrors records.jsonl exactly (url, title, content, metadata, scraped_at).
OUTPUT — closed enums for category and quality_flags, confidence float 0.0-1.0.
"""

from __future__ import annotations

from enum import Enum
from typing import List

from pydantic import BaseModel, Field, field_validator


# ── Closed enums ────────────────────────────────────────────────────────────

class Category(str, Enum):
    """Closed list of allowed content categories."""
    product_listing = "product_listing"
    product_detail = "product_detail"
    navigation = "navigation"
    other = "other"


class QualityFlag(str, Enum):
    """Closed list of quality-flag values."""
    incomplete = "incomplete"
    duplicate_suspected = "duplicate_suspected"
    low_signal = "low_signal"
    encoding_error = "encoding_error"


# ── Input schema (matches records.jsonl) ────────────────────────────────────

class RecordMetadata(BaseModel):
    """Nested metadata block from the scraper output."""
    description: str = Field(
        ...,
        description="Meta description extracted by the scraper (may be empty string)",
    )


class EnrichRequest(BaseModel):
    """
    One scraped record, exactly as found in week5-polite-scraper/output/records.jsonl.
    """
    url: str = Field(
        ...,
        min_length=1,
        description="The page URL that was scraped",
    )
    title: str = Field(
        ...,
        min_length=1,
        description="The page <title> text",
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Extracted body text (1-5 000 characters)",
    )
    metadata: RecordMetadata = Field(
        ...,
        description="Metadata block with at least a description field",
    )
    scraped_at: str = Field(
        ...,
        min_length=1,
        description="ISO 8601 timestamp of when the page was scraped",
    )


# ── Output schema ───────────────────────────────────────────────────────────

class EnrichResponse(BaseModel):
    """Structured enrichment result returned by the endpoint."""
    category: Category = Field(
        ...,
        description="Content category from the closed list",
    )
    summary: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="One-sentence summary of the record",
    )
    quality_flags: List[QualityFlag] = Field(
        default_factory=list,
        description="Zero or more quality flags from the closed list",
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Model confidence in the classification (0.0 to 1.0)",
    )

    @field_validator("confidence")
    @classmethod
    def round_confidence(cls, v: float) -> float:
        """Round to two decimal places for deterministic output."""
        return round(v, 2)
