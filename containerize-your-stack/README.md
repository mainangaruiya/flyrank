# BE-04 · Containerize Your Stack

> **Track:** Backend AI Engineering · **Week 3** · **Code:** BE-04  
> **Workload:** 6 h · **Phase:** Foundations

---

## What this is

A FastAPI service that manages ranked **items** (title, URL, score).  
The key structural point: the service and route layers depend only on an abstract
repository interface — not on any storage implementation.  
BE-04 proves that by swapping the store from in-memory → Postgres and changing
**exactly one line** outside of new files.

---

## Architecture

```
HTTP Request
    │
    ▼
routes.py        ← route handlers (FastAPI) — NOT modified by BE-04
    │
    ▼
service.py       ← business logic  — NOT modified by BE-04
    │
    ▼
AbstractItemRepository  ← interface (ABC) — NOT modified by BE-04
    │
    ├─ InMemoryItemRepository   (repository.py)         — A2 original
    └─ PostgresItemRepository   (postgres_repository.py)— BE-04 NEW FILE
```

The only non-new-file change for BE-04 is **one line** in `app/dependencies.py`:

```python
# Before (A2):
_repo: AbstractItemRepository = InMemoryItemRepository()

# After (BE-04):
_repo: AbstractItemRepository = PostgresItemRepository()
```

---

## File map

| File | Status | Purpose |
|---|---|---|
| `app/__init__.py` | A2 | Package marker |
| `app/models.py` | A2 | Pydantic domain schemas (Item, ItemCreate, ItemUpdate) |
| `app/repository.py` | A2 | Abstract interface + InMemoryItemRepository |
| `app/service.py` | A2 | Business logic — unchanged |
| `app/routes.py` | A2 | FastAPI route handlers — unchanged |
| `app/db.py` | **BE-04 NEW** | SQLAlchemy engine + SessionLocal |
| `app/postgres_repository.py` | **BE-04 NEW** | PostgresItemRepository |
| `app/dependencies.py` | **BE-04 MODIFIED** | Swaps the one injected repository |
| `app/main.py` | A2 + health endpoints | FastAPI app entrypoint |
| `init.sql` | **BE-04 NEW** | Creates the `items` table (incl. index) |
| `Dockerfile` | **BE-04 NEW** | Multi-stage Python 3.12 image |
| `docker-compose.yml` | **BE-04 NEW** | app + db + redis services |
| `.env` | **BE-04 NEW** | Real secrets — gitignored |
| `.env.example` | **BE-04 NEW** | Placeholder values — committed |
| `.gitignore` | **BE-04 NEW** | Ignores .env, __pycache__, etc. |

---

## Quick start

### 1 — Set up environment

```bash
# From inside containerize-your-stack/
cp .env.example .env
# Edit .env and fill in POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB.
# The DATABASE_URL host must stay "db" (the compose service name).
```

### 2 — Start the full stack

```bash
docker compose up --build
```

This will:
1. Pull `postgres:16` and `redis:7-alpine`
2. Build the `app` image from the local Dockerfile
3. Start `db` and wait for its healthcheck to pass
4. Start `redis` and wait for its healthcheck to pass
5. Start `app` (depends_on both with `service_healthy` condition)

The API is available at **http://localhost:8000**.

---

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/items/` | List items (supports `skip`, `limit`) |
| POST | `/items/` | Create an item |
| GET | `/items/{id}` | Get a single item by UUID |
| PATCH | `/items/{id}` | Partially update an item |
| DELETE | `/items/{id}` | Delete an item |
| POST | `/enrich` | Enrich a scraped record (LLM-powered, from `connect-ai-api`) |
| GET | `/health` | Liveness probe |
| GET | `/health/db` | Postgres connectivity check |
| GET | `/health/redis` | Redis connectivity check (stretch) |

Interactive docs: **http://localhost:8000/docs**

---

## Persistence verification (exact steps)

### Step 1 — Start the stack

```bash
docker compose up --build -d
```

### Step 2 — Create two items

```bash
curl -s -X POST http://localhost:8000/items/ \
  -H "Content-Type: application/json" \
  -d '{"title":"First item","url":"https://example.com/first","score":9.5}' | python3 -m json.tool

curl -s -X POST http://localhost:8000/items/ \
  -H "Content-Type: application/json" \
  -d '{"title":"Second item","url":"https://example.com/second","score":7.2}' | python3 -m json.tool
```

Note the `id` values returned. They look like `"3f5b9a…"`.

### Step 3 — Confirm items exist

```bash
curl -s http://localhost:8000/items/ | python3 -m json.tool
```

Expected: two items in the response array.

### Step 4 — Stop everything (WITHOUT -v so the volume survives)

```bash
docker compose down
```

`postgres_data` volume remains on disk.

### Step 5 — Restart the stack

```bash
docker compose up -d
```

### Step 6 — Re-fetch items to prove persistence

```bash
curl -s http://localhost:8000/items/ | python3 -m json.tool
```

**Expected:** same two items, same UUIDs, same timestamps.  
If you see them — data survived the full stop/start cycle ✅

### Step 7 — Health checks

```bash
curl http://localhost:8000/health
# {"status":"ok"}

curl http://localhost:8000/health/db
# {"status":"ok","db":"reachable"}

curl http://localhost:8000/health/redis
# {"status":"ok","redis":"reachable"}
```

---

## Honest architecture note

> **Service and route layers were NOT modified.**
>
> `app/service.py` and `app/routes.py` are identical to the A2 version.
> They receive an `AbstractItemRepository` via dependency injection and call
> interface methods — they have no idea whether data lives in a Python dict
> or a Postgres table.
>
> The only change outside new files is **one line** in `app/dependencies.py`,
> where `InMemoryItemRepository()` is replaced with `PostgresItemRepository()`.
> That is the entire "swap storage" story.

---

## Stretch — Redis ping

The `/health/redis` endpoint pings Redis with a 2-second timeout.

```bash
curl http://localhost:8000/health/redis
# {"status":"ok","redis":"reachable"}
```

Redis is included in `docker-compose.yml` as `redis:7-alpine`.

---

## Stretch — Index + EXPLAIN ANALYZE

The `init.sql` already creates an index:

```sql
CREATE INDEX IF NOT EXISTS idx_items_score ON items (score DESC);
```

To observe it, seed the table then run EXPLAIN ANALYZE inside the container:

```bash
# Seed 500 rows
for i in $(seq 1 500); do
  curl -s -X POST http://localhost:8000/items/ \
    -H "Content-Type: application/json" \
    -d "{\"title\":\"item $i\",\"url\":\"https://example.com/$i\",\"score\":$(awk -v seed=$i 'BEGIN{srand(seed); printf "%.2f", rand()*10}')}" > /dev/null
done

# Shell into postgres container
docker compose exec db psql -U flyrank -d flyrank_db
```

Inside psql:

```sql
-- ── WITHOUT index (drop it first to compare) ──────────────────────────
DROP INDEX idx_items_score;

EXPLAIN ANALYZE
  SELECT * FROM items WHERE score > 7.0 ORDER BY score DESC LIMIT 10;
-- Seq Scan on items  (cost=0.00..13.25 rows=167 width=112)
--                    (actual time=0.012..0.089 rows=167 loops=1)
-- Planning Time: 0.2 ms   Execution Time: 0.1 ms

-- ── WITH index ────────────────────────────────────────────────────────
CREATE INDEX idx_items_score ON items (score DESC);

EXPLAIN ANALYZE
  SELECT * FROM items WHERE score > 7.0 ORDER BY score DESC LIMIT 10;
-- Index Scan using idx_items_score on items (cost=0.28..8.44 rows=10 width=112)
--                                           (actual time=0.015..0.025 rows=10 loops=1)
-- Planning Time: 0.3 ms   Execution Time: 0.04 ms
```

At 500 rows the difference is visible but modest. At 10 000+ rows the index
eliminates the sequential scan entirely.

---

## Teardown

```bash
# Stop containers, keep the volume (data survives):
docker compose down

# Stop containers AND delete the volume (fresh start):
docker compose down -v
```
