const express = require("express");
const app = express();

// GET /  → welcome message
app.get("/", (req, res) => {
  res.json({ message: "Hello, world!", status: "ok" });
});

// GET /health → health check
app.get("/health", (req, res) => {
  res.json({ status: "healthy", uptime: process.uptime() });
});

// Local dev only — Vercel uses the exported app instead
if (require.main === module) {
  const PORT = process.env.PORT || 3000;
  app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
  });
}

module.exports = app;
