# BE-02 · Connecting CRUD to the Database

This project implements a persistent, SQLite-backed task management CRUD API using **Express.js** and **`better-sqlite3`**. It replaces the previous in-memory array storage while maintaining identical endpoint signatures.

## Why SQLite was Chosen

1. **Serverless & Zero-Configuration**: SQLite runs in-process with the application. There is no separate database server process to install, configure, start, or maintain.
2. **Single-File Portability**: The entire database is stored in a single cross-platform file on disk (`tasks.db`). This makes backup, sharing, and deployment extremely simple.
3. **High Performance**: `better-sqlite3` offers highly optimized synchronous execution for SQLite operations in Node.js, proving much faster than asynchronous SQLite wrappers.
4. **Developer-Friendly**: It's ideal for prototyping, testing, local development, and small-to-medium scale production applications.

---




## Database Details

- **Database File**: `API-endpoint/tasks.db`
- **Table Name**: `tasks`
- **Schema**:
  | Column Name | Data Type | Key Type | Description |
  |-------------|-----------|----------|-------------|
  | `id`        | `INTEGER` | Primary Key (Autoincrement) | Unique identifier for each task |
  | `title`     | `TEXT`    | Not Null | Task title description |
  | `done`      | `INTEGER` | Default `0` | Boolean state (0 = false, 1 = true) |
  | `created_at`| `TEXT`    | Default `CURRENT_TIMESTAMP` | Task creation timestamp |
  | `updated_at`| `TEXT`    | Default `CURRENT_TIMESTAMP` | Last updated timestamp |

---

## Getting Started

### Prerequisites

Make sure you have Node.js (v18+) installed.

### Installation

Clone the repository and install the dependencies inside the `API-endpoint` directory:

```bash
npm install
```

### Running the App

Start the server locally:

```bash
npm start
```
The first time you start the app, it will automatically create `tasks.db` and insert three example tasks if the database is empty.

---

## API Documentation

### Endpoints

| Method | Path | Description | Query Parameters |
|--------|------|-------------|------------------|
| **GET** | `/` | Welcoming message | None |
| **GET** | `/health` | Health Check and uptime info | None |
| **GET** | `/tasks` | List all tasks | `search` (filter by title), `done` (`true`/`false`), `sort` (`title` to sort alphabetically) |
| **GET** | `/tasks/:id` | Get a single task by ID | None |
| **POST** | `/tasks` | Create a new task | None |
| **PUT** | `/tasks/:id` | Update an existing task | None |
| **DELETE** | `/tasks/:id`| Delete a task | None |
| **GET** | `/stats` | View task count statistics | None |

### Example Payloads

#### Create Task (`POST /tasks`)
**Request Body**:
```json
{
  "title": "Learn SQLite",
  "done": false
}
```
**Response (201 Created)**:
```json
{
  "id": 4,
  "title": "Learn SQLite",
  "done": false,
  "created_at": "2026-07-21 16:58:32",
  "updated_at": "2026-07-21 16:58:32"
}
```

#### Get Statistics (`GET /stats`)
**Response (200 OK)**:
```json
{
  "total_tasks": 4,
  "completed_tasks": 1,
  "pending_tasks": 3
}
```

---

## Database Viewer Screenshot

Here is the database file opened in **DB Browser for SQLite**:

![DB Browser for SQLite Screenshot](./database_viewer_screenshot.png)

---

## Example SQL Query

Below is an example of an aggregation query executed inside the database to count completed and pending tasks separately:

```sql
-- Count total, completed, and pending tasks
SELECT 
  COUNT(*) AS total_tasks,
  SUM(CASE WHEN done = 1 THEN 1 ELSE 0 END) AS completed_tasks,
  SUM(CASE WHEN done = 0 THEN 1 ELSE 0 END) AS pending_tasks
FROM tasks;
```

---

## AI vs Me: The Rematch (Stage 6)

We prompted an AI coding assistant to implement the same CRUD API migration using `better-sqlite3`. The prompt specified:
- Use of SQLite (`better-sqlite3` library).
- Schema structure (id, title, done) and automatic table initialization.
- Seeding 3 tasks when empty without duplicates on restart.
- Standard endpoints (GET, POST, PUT, DELETE) with error status handling (400, 404).

### Key Comparisons & Findings

#### 1. What the AI Did Better / Cleanly
- **Implicit simplicity**: The AI used concise arrow functions (e.g. `formatTask = row => (...)`) and cleaner route syntax for standard handlers, making the file shorter and easier to scan.
- **Strict adherence to REST guidelines**: For the `DELETE` endpoint, it correctly returned `204 No Content` as requested in our prompt, rather than the JSON message we hand-wrote.

#### 2. What the AI Got Wrong or Silently Ignored
- **Lack of Transaction Atomicity**: The AI seeded tasks using multiple separate `insert.run()` statements. In a production environment, if one of these inserts fails, the seeding would end up in a partially seeded state. Our hand-written code wraps all seeding statements inside a single ACID transaction (`db.transaction`).
- **Missing Database Optimization (Indexes)**: The AI did not create index tables on lookup/sorting columns (`title` and `done`). In a larger dataset, lookup and sorting queries on the AI's database would result in slow table scans.
- **Missing Schema Detail**: The AI did not define `created_at` and `updated_at` columns on the `tasks` table, which are crucial for auditing changes.

#### 3. Silently Decided / Forgotten Specs
- **Optional Extras**: The prompt forgot to specify the stretch goals such as `/stats`, `search` filtering, done state filtering, and sorting. The AI silently ignored these and did not implement them.
- **Uptime/Welcome endpoints**: The AI version did not implement `/` or `/health` check endpoints since they were not explicitly mentioned in the migration prompt.