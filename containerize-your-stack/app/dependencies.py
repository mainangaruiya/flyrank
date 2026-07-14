"""
Dependency injection wiring.

THIS IS THE ONE PLACE MODIFIED by BE-04.

Before BE-04 (in-memory):
    _repo: AbstractItemRepository = InMemoryItemRepository()

After BE-04 (Postgres):
    _repo: AbstractItemRepository = PostgresItemRepository()

Service and routes are unchanged — they only ever receive an AbstractItemRepository.
"""

from .postgres_repository import PostgresItemRepository
from .repository import AbstractItemRepository
from .service import ItemService

# ── THE ONLY CHANGED LINE ─────────────────────────────────────────────────
# Was: _repo: AbstractItemRepository = InMemoryItemRepository()
_repo: AbstractItemRepository = PostgresItemRepository()
# ─────────────────────────────────────────────────────────────────────────

_service = ItemService(_repo)


def get_service() -> ItemService:
    """FastAPI dependency — returns the application-scoped service."""
    return _service
