"""
FastAPI route handlers.

These are NOT modified by BE-04. Routes receive an ItemService via FastAPI
dependency injection and call methods on it. They have no knowledge of how
data is stored.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from .dependencies import get_service
from .models import Item, ItemCreate, ItemUpdate
from .service import ItemService

router = APIRouter(prefix="/items", tags=["items"])


@router.get("/", response_model=list[Item], summary="List all items")
def list_items(
    skip: int = 0,
    limit: int = 100,
    service: ItemService = Depends(get_service),
) -> list[Item]:
    return service.list_items(skip=skip, limit=limit)


@router.post("/", response_model=Item, status_code=status.HTTP_201_CREATED, summary="Create an item")
def create_item(
    payload: ItemCreate,
    service: ItemService = Depends(get_service),
) -> Item:
    return service.create_item(payload)


@router.get("/{item_id}", response_model=Item, summary="Get a single item")
def get_item(
    item_id: UUID,
    service: ItemService = Depends(get_service),
) -> Item:
    item = service.get_item(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.patch("/{item_id}", response_model=Item, summary="Partially update an item")
def update_item(
    item_id: UUID,
    payload: ItemUpdate,
    service: ItemService = Depends(get_service),
) -> Item:
    item = service.update_item(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete an item")
def delete_item(
    item_id: UUID,
    service: ItemService = Depends(get_service),
) -> None:
    deleted = service.delete_item(item_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Item not found")
