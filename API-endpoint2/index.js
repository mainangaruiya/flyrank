require("dotenv").config();
const express = require("express");
const supabase = require("./supabaseClient");

const app = express();
app.use(express.json());

// In-memory mock user store when running in offline/placeholder mode
const mockUsers = new Map();
const mockTokens = new Map();

// Helper to check if placeholder credentials are used
function isPlaceholderMode() {
  const url = process.env.SUPABASE_URL || "";
  const key = process.env.SUPABASE_KEY || "";
  return url.includes("placeholder") || key.includes("placeholder") || !process.env.SUPABASE_URL;
}

// 1. POST /auth/signup - Register a new user
app.post("/auth/signup", async (req, res) => {
  try {
    const { email, password } = req.body;

    if (!email || !password || typeof email !== "string" || typeof password !== "string") {
      return res.status(400).json({ error: "Email and password are required" });
    }

    if (isPlaceholderMode()) {
      if (mockUsers.has(email)) {
        return res.status(400).json({ error: "User already registered" });
      }
      const newUser = {
        id: "usr_" + Math.random().toString(36).substring(2, 9),
        email,
        created_at: new Date().toISOString()
      };
      mockUsers.set(email, { user: newUser, password });
      return res.status(201).json({
        user: newUser,
        session: null
      });
    }

    const { data, error } = await supabase.auth.signUp({
      email,
      password
    });

    if (error) {
      return res.status(400).json({ error: error.message });
    }

    return res.status(201).json(data);
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
});

// 2. POST /auth/login - Authenticate user & return JWT access_token
app.post("/auth/login", async (req, res) => {
  try {
    const { email, password } = req.body;

    if (!email || !password || typeof email !== "string" || typeof password !== "string") {
      return res.status(400).json({ error: "Email and password are required" });
    }

    if (isPlaceholderMode()) {
      const record = mockUsers.get(email);
      if (!record || record.password !== password) {
        return res.status(401).json({ error: "Invalid login credentials" });
      }
      const mockAccessToken = `mock_access_token_${record.user.id}_${Date.now()}`;
      const mockRefreshToken = `mock_refresh_token_${record.user.id}_${Date.now()}`;
      mockTokens.set(mockAccessToken, record.user);
      return res.status(200).json({
        access_token: mockAccessToken,
        refresh_token: mockRefreshToken,
        token_type: "bearer",
        expires_in: 3600,
        user: record.user
      });
    }

    const { data, error } = await supabase.auth.signInWithPassword({
      email,
      password
    });

    if (error) {
      return res.status(401).json({ error: "Invalid login credentials" });
    }

    return res.status(200).json({
      access_token: data.session.access_token,
      refresh_token: data.session.refresh_token,
      token_type: data.session.token_type,
      expires_in: data.session.expires_in,
      user: data.user
    });
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
});

// 3. GET /public/info - Public endpoint
app.get("/public/info", (req, res) => {
  res.status(200).json({
    message: "Welcome stranger! This info is public."
  });
});

// 4. GET /protected/profile (Stage 3: Token verification via supabase.auth.getUser)
app.get("/protected/profile", async (req, res) => {
  try {
    const authHeader = req.headers.authorization;
    if (!authHeader || !authHeader.startsWith("Bearer ")) {
      return res.status(401).json({ error: "Access token required" });
    }

    const token = authHeader.split(" ")[1];
    if (!token) {
      return res.status(401).json({ error: "Access token required" });
    }

    if (isPlaceholderMode()) {
      const user = mockTokens.get(token);
      if (!user) {
        return res.status(401).json({ error: "Invalid or expired token" });
      }
      return res.status(200).json({
        id: user.id,
        email: user.email,
        created_at: user.created_at
      });
    }

    const { data, error } = await supabase.auth.getUser(token);
    if (error || !data.user) {
      return res.status(401).json({ error: "Invalid or expired token" });
    }

    return res.status(200).json({
      id: data.user.id,
      email: data.user.email,
      created_at: data.user.created_at,
      user_metadata: data.user.user_metadata
    });
  } catch (err) {
    return res.status(401).json({ error: "Invalid or expired token" });
  }
});

const PORT = process.env.PORT || 3000;

if (require.main === module) {
  app.listen(PORT, () => {
    console.log(`Server running on port ${PORT} and connected to Supabase`);
  });
}

module.exports = app;
