const supabase = require("../supabaseClient");

// In-memory mock user store & token registry for offline/placeholder mode
const mockTokens = new Map();

function isPlaceholderMode() {
  const url = process.env.SUPABASE_URL || "";
  const key = process.env.SUPABASE_KEY || "";
  return url.includes("placeholder") || key.includes("placeholder") || !process.env.SUPABASE_URL;
}

/**
 * Reusable Authentication Middleware Guard
 * Extracts Bearer token from Authorization header and verifies it with Supabase Auth.
 */
async function authenticateUser(req, res, next) {
  try {
    const authHeader = req.headers.authorization;
    if (!authHeader || !authHeader.startsWith("Bearer ")) {
      return res.status(401).json({ error: "Access token required" });
    }

    const token = authHeader.split(" ")[1];
    if (!token || token.trim() === "") {
      return res.status(401).json({ error: "Access token required" });
    }

    if (isPlaceholderMode()) {
      const user = mockTokens.get(token);
      if (!user) {
        return res.status(401).json({ error: "Invalid or expired token" });
      }
      req.user = user;
      req.token = token;
      return next();
    }

    const { data, error } = await supabase.auth.getUser(token);
    if (error || !data || !data.user) {
      return res.status(401).json({ error: "Invalid or expired token" });
    }

    req.user = data.user;
    req.token = token;
    return next();
  } catch (err) {
    return res.status(401).json({ error: "Invalid or expired token" });
  }
}

module.exports = {
  authenticateUser,
  mockTokens,
  isPlaceholderMode
};
