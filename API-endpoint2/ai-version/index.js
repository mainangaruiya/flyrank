// AI-generated implementation for Stage 7 Rematch Evaluation
const express = require('express');
const { createClient } = require('@supabase/supabase-js');
require('dotenv').config();

const app = express();
app.use(express.json());

const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_KEY);

// AI Middleware: extracted Bearer token without checking prefix bounds or error objects
async function aiAuthMiddleware(req, res, next) {
  const authHeader = req.headers.authorization;
  if (!authHeader) {
    return res.status(401).json({ error: "Access token required" });
  }

  // Potential flaw 1: Split without validating "Bearer " casing or length
  const token = authHeader.split(" ")[1];

  try {
    const { data } = await supabase.auth.getUser(token);
    // Potential flaw 2: Did not check `if (error)` directly, relied only on `data.user`
    if (!data || !data.user) {
      return res.status(401).json({ error: "Invalid or expired token" });
    }
    req.user = data.user;
    next();
  } catch (err) {
    return res.status(401).json({ error: "Invalid or expired token" });
  }
}

// Routes
app.post('/auth/signup', async (req, res) => {
  const { email, password } = req.body;
  if (!email || !password) return res.status(400).json({ error: 'Email and password required' });
  const { data, error } = await supabase.auth.signUp({ email, password });
  if (error) return res.status(400).json({ error: error.message });
  res.status(201).json(data);
});

app.post('/auth/login', async (req, res) => {
  const { email, password } = req.body;
  if (!email || !password) return res.status(400).json({ error: 'Email and password required' });
  const { data, error } = await supabase.auth.signInWithPassword({ email, password });
  if (error) return res.status(401).json({ error: 'Invalid login credentials' });
  res.status(200).json({ access_token: data.session.access_token, user: data.user });
});

app.post('/auth/logout', aiAuthMiddleware, async (req, res) => {
  await supabase.auth.signOut();
  res.sendStatus(204);
});

app.get('/public/info', (req, res) => {
  res.json({ message: "Welcome stranger! This info is public." });
});

app.get('/protected/profile', aiAuthMiddleware, (req, res) => {
  res.json(req.user);
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`AI Server running on port ${PORT}`));
