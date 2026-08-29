# FastAPI Application Layer

Core application module for the FlyRank Items API with clean architecture separation.

## Overview

This module contains the FastAPI application with full dependency injection, repository pattern, and database integration. Following **BE-04 Architecture**, the code layers are strictly separated:

```
Routes (HTTP handlers)
  ↓
Service (Business logic)
  ↓
Repository (Data access abstraction)
  ↓
Database (PostgreSQL)
```

## Directory Structure

```
app/
├── __init__.py          # Package marker
├── main.py              # FastAPI app entry point, router mounting
├── db.py                # SQLAlchemy engine, session management
├── models.py            # SQLAlchemy ORM models (Item, etc.)
├── routes.py            # HTTP route handlers (@app.get, @app.post)
├── service.py           # Business logic layer (Item CRUD operations)
├── repository.py        # Abstract base class (ItemRepository ABC)
├── postgres_repository.py # Concrete PostgreSQL implementation
├── dependencies.py      # Dependency injection (get_repository, get_db)
└── README.md            # This file
```

## Architecture Principle

**Dependency Inversion**: Routes and service layers depend on the `ItemRepository` abstract interface, NOT on concrete database implementations. This allows swapping PostgreSQL for SQLite, MongoDB, or a REST API client **without changing routes or service code**.

### Key Design

1. **Repository (ABC)**
   ```python
   class ItemRepository(ABC):
       @abstractmethod
       async def get_by_id(self, id: int) -> Optional[Item]:
           pass
   ```

2. **Implementation** (PostgreSQL)
   ```python
   class PostgresItemRepository(ItemRepository):
       def __init__(self, db: Session):
           self.db = db
       
       async def get_by_id(self, id: int) -> Optional[Item]:
           return self.db.query(Item).filter(Item.id == id).first()
   ```

3. **Service** (Uses abstraction)
   ```python
   class ItemService:
       def __init__(self, repo: ItemRepository):  # ← Depends on ABC, not impl
           self.repo = repo
   ```

4. **Routes** (Uses service)
   ```python
   @app.get("/items/{id}")
   async def get_item(id: int, repo: ItemRepository = Depends(get_repository)):
       return await repo.get_by_id(id)
   ```

## Key Files

### `main.py` — Entry Point

- Creates FastAPI instance with metadata (title, description, version)
- Mounts routers: `items_router`, `enrich_router`, `jobs_router`, `reports_router`
- Exposes health endpoints (`/health`, `/health/db`, `/health/redis`)
- **Not modified by BE-04** — demonstrates separation of concerns

### `db.py` — Database Configuration

- Initializes SQLAlchemy engine from `DATABASE_URL`
- Creates session factory for dependency injection
- Provides `get_db()` generator for route dependencies

### `models.py` — ORM Models

Defines SQLAlchemy models that map to PostgreSQL tables:

- **Item**: `id` (PK), `title`, `url`, `score`, `created_at`, `updated_at`
- **Job**: `id` (PK), `job_type`, `status`, `retry_count`, etc.
- **Report**: Report metadata and artifact references

### `repository.py` — Abstract Interface

```python
from abc import ABC, abstractmethod

class ItemRepository(ABC):
    @abstractmethod
    async def get_all(self) -> List[Item]:
        pass
    
    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[Item]:
        pass
    
    @abstractmethod
    async def create(self, title: str, url: str, score: float) -> Item:
        pass
    
    @abstractmethod
    async def update(self, id: int, **kwargs) -> Item:
        pass
    
    @abstractmethod
    async def delete(self, id: int) -> bool:
        pass
```

### `postgres_repository.py` — Concrete Implementation

Implements `ItemRepository` using SQLAlchemy + PostgreSQL:

```python
class PostgresItemRepository(ItemRepository):
    def __init__(self, db: Session):
        self.db = db
    
    async def get_by_id(self, id: int) -> Optional[Item]:
        return self.db.query(Item).filter(Item.id == id).first()
```

### `service.py` — Business Logic

```python
class ItemService:
    def __init__(self, repo: ItemRepository):
        self.repo = repo
    
    async def fetch_item(self, id: int) -> Item:
        return await self.repo.get_by_id(id)
    
    async def rank_items(self, items: List[Item]) -> List[Item]:
        # Business logic: ranking algorithm
        return sorted(items, key=lambda x: x.score, reverse=True)
```

### `routes.py` — HTTP Handlers

```python
router = APIRouter(prefix="/items", tags=["items"])

@router.get("/", summary="List all items")
async def list_items(repo: ItemRepository = Depends(get_repository)):
    return await repo.get_all()

@router.get("/{id}", summary="Get single item")
async def get_item(id: int, repo: ItemRepository = Depends(get_repository)):
    return await repo.get_by_id(id)
```

### `dependencies.py` — Dependency Injection

```python
async def get_db() -> AsyncGenerator[Session, None]:
    """Provide database session."""
    async with AsyncSessionLocal() as session:
        yield session

async def get_repository(db: Session = Depends(get_db)) -> ItemRepository:
    """Inject PostgreSQL repository (or any impl of ItemRepository)."""
    return PostgresItemRepository(db)
```

## Usage

### Starting the Application

From `containerize-your-stack/` directory:

```bash
# Direct Python
python -m app.main

# Via Docker Compose
docker compose up api
```

### API Endpoints

All endpoints are documented at `/docs` (Swagger UI) or `/redoc` (ReDoc).

**Items Endpoints:**
- `GET /items/` — List all items
- `GET /items/{id}` — Get item by ID
- `POST /items/` — Create new item
- `PUT /items/{id}` — Update item
- `DELETE /items/{id}` — Delete item

**Health Checks:**
- `GET /health` — Liveness probe (ok if app running)
- `GET /health/db` — Database connectivity check

## Extending the Application

### Adding a New Entity

1. **Define Model** in `models.py`:
   ```python
   class Tag(Base):
       __tablename__ = "tags"
       id = Column(Integer, primary_key=True)
       name = Column(String, unique=True)
   ```

2. **Create Abstract Repository** in `repository.py`:
   ```python
   class TagRepository(ABC):
       @abstractmethod
       async def get_by_name(self, name: str) -> Optional[Tag]:
           pass
   ```

3. **Implement Concrete Repository** in `postgres_repository.py`:
   ```python
   class PostgresTagRepository(TagRepository):
       # Implementation here
   ```

4. **Create Service** in `service.py`:
   ```python
   class TagService:
       def __init__(self, repo: TagRepository):
           self.repo = repo
   ```

5. **Add Routes** in `routes.py`:
   ```python
   @router.get("/tags/")
   async def list_tags(repo: TagRepository = Depends(get_tag_repository)):
       return await repo.get_all()
   ```

6. **Register Dependency** in `dependencies.py`:
   ```python
   async def get_tag_repository(db: Session = Depends(get_db)):
       return PostgresTagRepository(db)
   ```

## Testing

Mock the repository interface:

```python
from unittest.mock import AsyncMock
from app.repository import ItemRepository

mock_repo = AsyncMock(spec=ItemRepository)
mock_repo.get_by_id.return_value = Item(id=1, title="Test", score=5.0)

# Pass mock to route or service for testing
```

## Environment Variables

Configured via `../.env`:

```env
DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/flyrank
SQLALCHEMY_ECHO=false
```

## Performance Considerations

- **Connection Pooling**: SQLAlchemy manages a pool of PostgreSQL connections
- **Lazy Loading**: ORM relations are lazy-loaded by default to avoid N+1 queries
- **Indexing**: Database migration files create indexes on frequently queried columns

## Migration to New Storage

To swap PostgreSQL for SQLite:

1. Create `sqlite_repository.py`
2. Implement `ItemRepository` using SQLite
3. Update `dependencies.py` one line:
   ```python
   # from postgres_repository import PostgresItemRepository
   from sqlite_repository import SqliteItemRepository as PostgresItemRepository  # ← 1 line change
   ```

**Routes and service code: UNCHANGED**

This is the power of dependency inversion!

---

For more details on the full project, see the [main repository README](../../README.md).
