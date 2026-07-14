"""
Business-logic service layer.

Depends ONLY on AbstractItemRepository — has no knowledge of how or where
data is stored. This file is NOT modified as part of BE-04.
"""

from uuid import UUID

from .models import Item, ItemCreate, ItemUpdate
from .repository import AbstractItemRepository


class ItemService:
    def __init__(self, repo: AbstractItemRepository) -> None:
        self._repo = repo

    def get_item(self, item_id: UUID) -> Item | None:
        return self._repo.get(item_id)

    def list_items(self, skip: int = 0, limit: int = 100) -> list[Item]:
        return self._repo.list(skip=skip, limit=limit)

    def create_item(self, payload: ItemCreate) -> Item:
        return self._repo.create(payload)

    def update_item(self, item_id: UUID, payload: ItemUpdate) -> Item | None:
        return self._repo.update(item_id, payload)

    def delete_item(self, item_id: UUID) -> bool:
        return self._repo.delete(item_id)
