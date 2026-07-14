"""
Repository interface (ABC) and the in-memory implementation.

The service layer and route handlers depend ONLY on AbstractItemRepository.
Swapping storage means providing a different concrete class — nothing else changes.
"""

from abc import ABC, abstractmethod
from datetime import datetime, timezone
from uuid import UUID, uuid4

from .models import Item, ItemCreate, ItemUpdate


# ---------------------------------------------------------------------------
# Interface — the contract every repository must honour
# ---------------------------------------------------------------------------

class AbstractItemRepository(ABC):
    """Abstract base class that defines the repository contract."""

    @abstractmethod
    def get(self, item_id: UUID) -> Item | None:
        """Return the item with *item_id*, or None if not found."""

    @abstractmethod
    def list(self, skip: int = 0, limit: int = 100) -> list[Item]:
        """Return a paginated list of all items."""

    @abstractmethod
    def create(self, payload: ItemCreate) -> Item:
        """Persist *payload* and return the created item."""

    @abstractmethod
    def update(self, item_id: UUID, payload: ItemUpdate) -> Item | None:
        """Apply *payload* fields to item *item_id*; return updated item or None."""

    @abstractmethod
    def delete(self, item_id: UUID) -> bool:
        """Delete item *item_id*. Return True if it existed, False otherwise."""


# ---------------------------------------------------------------------------
# In-memory implementation — used for local dev / tests without a database
# ---------------------------------------------------------------------------

class InMemoryItemRepository(AbstractItemRepository):
    """Stores items in a plain dict; does NOT survive process restarts."""

    def __init__(self) -> None:
        self._store: dict[UUID, Item] = {}

    # --- reads --

    def get(self, item_id: UUID) -> Item | None:
        return self._store.get(item_id)

    def list(self, skip: int = 0, limit: int = 100) -> list[Item]:
        items = sorted(self._store.values(), key=lambda i: i.created_at)
        return items[skip : skip + limit]

    # --- writes --

    def create(self, payload: ItemCreate) -> Item:
        now = datetime.now(timezone.utc)
        item = Item(
            id=uuid4(),
            title=payload.title,
            url=payload.url,
            score=payload.score,
            created_at=now,
            updated_at=now,
        )
        self._store[item.id] = item
        return item

    def update(self, item_id: UUID, payload: ItemUpdate) -> Item | None:
        existing = self._store.get(item_id)
        if existing is None:
            return None
        updated = existing.model_copy(
            update={
                **payload.model_dump(exclude_none=True),
                "updated_at": datetime.now(timezone.utc),
            }
        )
        self._store[item_id] = updated
        return updated

    def delete(self, item_id: UUID) -> bool:
        if item_id in self._store:
            del self._store[item_id]
            return True
        return False
