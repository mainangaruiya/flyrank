"""
Pydantic schemas shared by routes and the service layer.
These are NOT SQLAlchemy models — they are the domain objects
the repository interface operates on.
"""

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ItemCreate(BaseModel):
    """Payload for creating a new item."""

    title: str = Field(..., min_length=1, max_length=255)
    url: str = Field(..., min_length=1, max_length=2048)
    score: float = Field(default=0.0)


class ItemUpdate(BaseModel):
    """Payload for a partial update."""

    title: str | None = Field(default=None, max_length=255)
    url: str | None = Field(default=None, max_length=2048)
    score: float | None = None


class Item(BaseModel):
    """Full item representation returned by the API."""

    id: UUID
    title: str
    url: str
    score: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
