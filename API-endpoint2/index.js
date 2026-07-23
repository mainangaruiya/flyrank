require("dotenv").config();
const express = require("express");
const rateLimit = require("express-rate-limit");
const swaggerUi = require("swagger-ui-express");
const supabase = require("./supabaseClient");
const { authenticateUser, mockTokens, isPlaceholderMode } = require("./middleware/auth");
const swaggerDocument = require("./swagger.json");

const app = express();
app.use(express.json());

// Serve Swagger UI documentation at /docs
app.use("/docs", swaggerUi.serve, swaggerUi.setup(swaggerDocument));

// Rate limiter for login route to prevent brute-force attacks (Stretch Goal)
const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 5, // Limit each IP to 5 login requests per windowMs
  standardHeaders: true,
  legacyHeaders: false,
  message: { error: "Too many login attempts, please try again later." },
  statusCode: 429
});

// In-memory mock storage for placeholder mode
const mockUsers = new Map();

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
        created_at: new Date().toISOString(),
        role: email.includes("admin") ? "admin" : "user"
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
app.post("/auth/login", loginLimiter, async (req, res) => {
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

// 3. POST /auth/logout - End user session (Protected Endpoint)
app.post("/auth/logout", authenticateUser, async (req, res) => {
  try {
    if (isPlaceholderMode()) {
      mockTokens.delete(req.token);
      return res.status(204).send();
    }

    const { error } = await supabase.auth.signOut();
    if (error) {
      return res.status(500).json({ error: error.message });
    }

    return res.status(204).send();
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
});

// 4. POST /auth/refresh - Refresh access token using refresh_token (Stretch Goal)
app.post("/auth/refresh", async (req, res) => {
  try {
    const { refresh_token } = req.body;
    if (!refresh_token || typeof refresh_token !== "string") {
      return res.status(400).json({ error: "Refresh token is required" });
    }

    if (isPlaceholderMode()) {
      const newAccessToken = `mock_access_token_refreshed_${Date.now()}`;
      const newRefreshToken = `mock_refresh_token_refreshed_${Date.now()}`;
      const mockUser = {
        id: "usr_refreshed",
        email: "refreshed@example.com",
        created_at: new Date().toISOString()
      };
      mockTokens.set(newAccessToken, mockUser);
      return res.status(200).json({
        access_token: newAccessToken,
        refresh_token: newRefreshToken,
        token_type: "bearer",
        expires_in: 3600
      });
    }

    const { data, error } = await supabase.auth.refreshSession({ refresh_token });
    if (error || !data.session) {
      return res.status(401).json({ error: "Invalid or expired refresh token" });
    }

    return res.status(200).json({
      access_token: data.session.access_token,
      refresh_token: data.session.refresh_token,
      token_type: data.session.token_type,
      expires_in: data.session.expires_in
    });
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
});

// 5. GET /public/info - Public endpoint
app.get("/public/info", (req, res) => {
  res.status(200).json({
    message: "Welcome stranger! This info is public."
  });
});

// 6. GET /protected/profile - Protected user profile endpoint
app.get("/protected/profile", authenticateUser, (req, res) => {
  res.status(200).json({
    id: req.user.id,
    email: req.user.email,
    created_at: req.user.created_at,
    user_metadata: req.user.user_metadata || {}
  });
});

// 7. GET /protected/dashboard - Protected user dashboard endpoint (Checkpoint proof of middleware reuse)
app.get("/protected/dashboard", authenticateUser, (req, res) => {
  res.status(200).json({
    message: `Welcome back to your dashboard, ${req.user.email}!`,
    user_id: req.user.id,
    status: "Active member"
  });
});

// 8. GET /protected/admin - Protected admin endpoint (Stretch Goal 403 case)
app.get("/protected/admin", authenticateUser, (req, res) => {
  const isAdmin = req.user.role === "admin" || (req.user.app_metadata && req.user.app_metadata.role === "admin");
  if (!isAdmin) {
    return res.status(403).json({ error: "Forbidden: Admin access required" });
  }

  res.status(200).json({
    message: "Welcome to the secret admin control panel",
    system_status: "All systems operational"
  });
});

const PORT = process.env.PORT || 3000;

if (require.main === module) {
  app.listen(PORT, () => {
    console.log(`Server running on port ${PORT} and connected to Supabase`);
  });
}

module.exports = app;
