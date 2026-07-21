const express = require("express");
const Database = require("better-sqlite3");
const path = require("path");

const app = express();
app.use(express.json());

const dbPath = path.join(__dirname, "tasks.db");
const db = new Database(dbPath);

// Initialize DB schema
db.exec(`
  CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    done INTEGER DEFAULT 0
  );
`);

// Seed initial tasks if empty
const count = db.prepare("SELECT COUNT(*) as count FROM tasks").get().count;
if (count === 0) {
  const insert = db.prepare("INSERT INTO tasks (title, done) VALUES (?, 0)");
  insert.run("Learn SQL");
  insert.run("Connect API to Database");
  insert.run("Complete Week 3 Assignment");
}

// Convert DB format to API format
const formatTask = (row) => {
  if (!row) return null;
  return {
    id: row.id,
    title: row.title,
    done: row.done === 1
  };
};

app.get("/tasks", (req, res) => {
  try {
    const stmt = db.prepare("SELECT * FROM tasks");
    const tasks = stmt.all();
    res.json(tasks.map(formatTask));
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.get("/tasks/:id", (req, res) => {
  try {
    const task = db.prepare("SELECT * FROM tasks WHERE id = ?").get(req.params.id);
    if (!task) {
      return res.status(404).json({ error: "Task not found" });
    }
    res.json(formatTask(task));
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.post("/tasks", (req, res) => {
  try {
    const { title } = req.body;
    if (!title || typeof title !== "string" || title.trim() === "") {
      return res.status(400).json({ error: "Title is required" });
    }
    const info = db.prepare("INSERT INTO tasks (title, done) VALUES (?, 0)").run(title);
    const task = db.prepare("SELECT * FROM tasks WHERE id = ?").get(info.lastInsertRowid);
    res.status(201).json(formatTask(task));
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.put("/tasks/:id", (req, res) => {
  try {
    const { title, done } = req.body;
    const task = db.prepare("SELECT * FROM tasks WHERE id = ?").get(req.params.id);
    if (!task) {
      return res.status(404).json({ error: "Task not found" });
    }

    let updatedTitle = task.title;
    if (title !== undefined) {
      if (typeof title !== "string" || title.trim() === "") {
        return res.status(400).json({ error: "Title must be a non-empty string" });
      }
      updatedTitle = title;
    }

    let updatedDone = task.done;
    if (done !== undefined) {
      updatedDone = done ? 1 : 0;
    }

    db.prepare("UPDATE tasks SET title = ?, done = ? WHERE id = ?").run(updatedTitle, updatedDone, req.params.id);
    const updatedTask = db.prepare("SELECT * FROM tasks WHERE id = ?").get(req.params.id);
    res.json(formatTask(updatedTask));
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.delete("/tasks/:id", (req, res) => {
  try {
    const task = db.prepare("SELECT * FROM tasks WHERE id = ?").get(req.params.id);
    if (!task) {
      return res.status(404).json({ error: "Task not found" });
    }
    db.prepare("DELETE FROM tasks WHERE id = ?").run(req.params.id);
    res.status(204).end(); // return 204 No Content as specified in stage 3
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

if (require.main === module) {
  const PORT = process.env.PORT || 3000;
  app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
  });
}

module.exports = app;
