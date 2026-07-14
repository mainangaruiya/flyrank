"""
PostgreSQL repository — implements the EXACT same interface as InMemoryItemRepository.

This is the only NEW file that replaces the in-memory store. Service and routes
are untouched.
"""

from datetime import datetime, timezone
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base, SessionLocal
from .models import Item, ItemCreate, ItemUpdate
from .repository import AbstractItemRepository


# ---------------------------------------------------------------------------
# SQLAlchemy ORM model  (mirrors the in-memory Item schema exactly)
# ---------------------------------------------------------------------------

class ItemORM(Base):
    """Maps to the `items` table created by init.sql."""

    __tablename__ = "items"

    id: Mapped[UUID] = mapped_column(
        sa.Uuid, primary_key=True, default=uuid4
    )
    title: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    url: Mapped[str] = mapped_column(sa.String(2048), nullable=False)
    score: Mapped[float] = mapped_column(
        sa.Double, nullable=False, server_default="0.0"
    )
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
    )


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _orm_to_pydantic(row: ItemORM) -> Item:
    return Item.model_validate(row)


# ---------------------------------------------------------------------------
# Postgres repository — same contract as InMemoryItemRepository
# ---------------------------------------------------------------------------

class PostgresItemRepository(AbstractItemRepository):
    """Postgres-backed repository using a synchronous SQLAlchemy Session."""

    # --- reads --

    def get(self, item_id: UUID) -> Item | None:
        with SessionLocal() as session:
            row = session.get(ItemORM, item_id)
            return _orm_to_pydantic(row) if row else None

    def list(self, skip: int = 0, limit: int = 100) -> list[Item]:
        with SessionLocal() as session:
            stmt = (
                sa.select(ItemORM)
                .order_by(ItemORM.created_at)
                .offset(skip)
                .limit(limit)
            )
            rows = session.scalars(stmt).all()
            return [_orm_to_pydantic(r) for r in rows]

    # --- writes --

    def create(self, payload: ItemCreate) -> Item:
        now = datetime.now(timezone.utc)
        row = ItemORM(
            id=uuid4(),
            title=payload.title,
            url=payload.url,
            score=payload.score,
            created_at=now,
            updated_at=now,
        )
        with SessionLocal() as session:
            session.add(row)
            session.commit()
            session.refresh(row)
            return _orm_to_pydantic(row)

    def update(self, item_id: UUID, payload: ItemUpdate) -> Item | None:
        with SessionLocal() as session:
            row = session.get(ItemORM, item_id)
            if row is None:
                return None
            changes = payload.model_dump(exclude_none=True)
            for field, value in changes.items():
                setattr(row, field, value)
            row.updated_at = datetime.now(timezone.utc)
            session.commit()
            session.refresh(row)
            return _orm_to_pydantic(row)

    def delete(self, item_id: UUID) -> bool:
        with SessionLocal() as session:
            row = session.get(ItemORM, item_id)
            if row is None:
                return False
            session.delete(row)
            session.commit()
            return True
