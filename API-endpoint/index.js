const express = require("express");
const Database = require("better-sqlite3");
const path = require("path");

const app = express();
app.use(express.json());

// Initialize Database
const dbPath = path.join(__dirname, "tasks.db");
const db = new Database(dbPath);

// Create table and indexes if they don't exist
db.exec(`
  CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    done INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
  );
  CREATE INDEX IF NOT EXISTS idx_tasks_title ON tasks(title);
  CREATE INDEX IF NOT EXISTS idx_tasks_done ON tasks(done);
`);

// Seed initial tasks in a transaction if empty
const countStmt = db.prepare("SELECT COUNT(*) as count FROM tasks");
const row = countStmt.get();
if (row.count === 0) {
  const insertStmt = db.prepare("INSERT INTO tasks (title, done) VALUES (?, ?)");
  
  // Transaction wrapper for all-or-nothing task seeding
  const seedTransaction = db.transaction((tasksToSeed) => {
    for (const task of tasksToSeed) {
      insertStmt.run(task.title, task.done);
    }
  });

  seedTransaction([
    { title: "Learn SQL", done: 0 },
    { title: "Connect API to Database", done: 0 },
    { title: "Complete Week 3 Assignment", done: 0 }
  ]);
}

// Format SQLite row to JSON-friendly format (mapping done to boolean)
function formatTask(taskRow) {
  if (!taskRow) return null;
  return {
    id: taskRow.id,
    title: taskRow.title,
    done: Boolean(taskRow.done),
    created_at: taskRow.created_at,
    updated_at: taskRow.updated_at
  };
}

// GET /  → welcome message
app.get("/", (req, res) => {
  res.json({ message: "Hello, world!", status: "ok" });
});

// GET /health → health check
app.get("/health", (req, res) => {
  res.json({ status: "healthy", uptime: process.uptime() });
});

// GET /tasks → retrieve all tasks with optional search, filter, and sorting
app.get("/tasks", (req, res) => {
  try {
    const { search, done, sort } = req.query;
    let query = "SELECT * FROM tasks";
    const conditions = [];
    const params = [];

    if (search) {
      conditions.push("title LIKE ?");
      params.push(`%${search}%`);
    }

    if (done !== undefined) {
      if (done === "true" || done === "1") {
        conditions.push("done = 1");
      } else if (done === "false" || done === "0") {
        conditions.push("done = 0");
      }
    }

    if (conditions.length > 0) {
      query += " WHERE " + conditions.join(" AND ");
    }

    if (sort === "title") {
      query += " ORDER BY title ASC";
    } else {
      query += " ORDER BY id ASC";
    }

    const stmt = db.prepare(query);
    const rows = stmt.all(...params);
    res.json(rows.map(formatTask));
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// GET /tasks/:id → retrieve a single task by ID
app.get("/tasks/:id", (req, res) => {
  try {
    const { id } = req.params;
    const stmt = db.prepare("SELECT * FROM tasks WHERE id = ?");
    const taskRow = stmt.get(id);
    if (!taskRow) {
      return res.status(404).json({ error: "Task not found" });
    }
    res.json(formatTask(taskRow));
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// POST /tasks → create a new task
app.post("/tasks", (req, res) => {
  try {
    const { title, done } = req.body;
    if (!title || typeof title !== "string" || title.trim() === "") {
      return res.status(400).json({ error: "Title is required and must be a non-empty string" });
    }

    const doneValue = (done === true || done === 1 || done === "true") ? 1 : 0;

    const stmt = db.prepare("INSERT INTO tasks (title, done) VALUES (?, ?)");
    const info = stmt.run(title, doneValue);

    const newStmt = db.prepare("SELECT * FROM tasks WHERE id = ?");
    const newRow = newStmt.get(info.lastInsertRowid);

    res.status(201).json(formatTask(newRow));
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// PUT /tasks/:id → update an existing task
app.put("/tasks/:id", (req, res) => {
  try {
    const { id } = req.params;
    const { title, done } = req.body;

    const checkStmt = db.prepare("SELECT * FROM tasks WHERE id = ?");
    const existingTask = checkStmt.get(id);
    if (!existingTask) {
      return res.status(404).json({ error: "Task not found" });
    }

    let newTitle = existingTask.title;
    if (title !== undefined) {
      if (typeof title !== "string" || title.trim() === "") {
        return res.status(400).json({ error: "Title must be a non-empty string" });
      }
      newTitle = title;
    }

    let newDone = existingTask.done;
    if (done !== undefined) {
      newDone = (done === true || done === 1 || done === "true") ? 1 : 0;
    }

    const stmt = db.prepare(`
      UPDATE tasks
      SET title = ?, done = ?, updated_at = CURRENT_TIMESTAMP
      WHERE id = ?
    `);
    stmt.run(newTitle, newDone, id);

    const updatedStmt = db.prepare("SELECT * FROM tasks WHERE id = ?");
    const updatedRow = updatedStmt.get(id);
    res.json(formatTask(updatedRow));
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// DELETE /tasks/:id → delete a task
app.delete("/tasks/:id", (req, res) => {
  try {
    const { id } = req.params;

    const checkStmt = db.prepare("SELECT * FROM tasks WHERE id = ?");
    const existingTask = checkStmt.get(id);
    if (!existingTask) {
      return res.status(404).json({ error: "Task not found" });
    }

    const stmt = db.prepare("DELETE FROM tasks WHERE id = ?");
    stmt.run(id);

    res.json({ message: "Task deleted successfully" });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// GET /stats → retrieve database stats (total, completed, pending tasks)
app.get("/stats", (req, res) => {
  try {
    const totalStmt = db.prepare("SELECT COUNT(*) as count FROM tasks");
    const completedStmt = db.prepare("SELECT COUNT(*) as count FROM tasks WHERE done = 1");
    const pendingStmt = db.prepare("SELECT COUNT(*) as count FROM tasks WHERE done = 0");

    const total = totalStmt.get().count;
    const completed = completedStmt.get().count;
    const pending = pendingStmt.get().count;

    res.json({
      total_tasks: total,
      completed_tasks: completed,
      pending_tasks: pending
    });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Local dev only — Vercel uses the exported app instead
if (require.main === module) {
  const PORT = process.env.PORT || 3000;
  app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
  });
}

module.exports = app;
