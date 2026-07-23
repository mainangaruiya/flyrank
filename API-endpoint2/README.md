# FlyRank Auth API — Stage A4: Login & Protect

A secure Node.js + Express REST API integrated with **Supabase Auth** as an Identity Provider. Handles user signup, login authentication, token verification using JSON Web Tokens (JWT), session logout, route authorization, interactive Swagger UI documentation, and rate-limiting.

---

## Features

- **Supabase Auth Integration**: Delegate account management, password hashing, and JWT signing to Supabase.
- **JWT Authorization**: Extract and verify `Bearer <token>` headers on protected endpoints via reusable middleware.
- **Interactive Swagger UI**: Interactive API documentation at `/docs` with built-in Bearer JWT authorization.
- **Role-Based Authorization (403 Forbidden)**: Differentiates between unauthenticated (401) and unauthorized role access (403).
- **Session Logout & Token Refresh**: Gracefully invalidates sessions and supports refreshing short-lived access tokens.
- **Brute-Force Rate Limiting**: Protects `/auth/login` with IP-based rate limiting returning HTTP 429.

---

## Environment Variables Setup

Copy `.env.example` to `.env` and fill in your Supabase project credentials:

```bash
cp .env.example .env
```

`.env` configuration keys:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key
PORT=3000
```

> [!IMPORTANT]
> Never expose your `service_role` key in backend client code or commit `.env` to source control. `.env` is listed in `.gitignore`.

---

## Quick Start

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the server:
   ```bash
   npm start
   ```
   Or run in development mode with auto-reload:
   ```bash
   npm run dev
   ```

3. Open Swagger UI in your browser:
   [http://localhost:3000/docs](http://localhost:3000/docs)

---

## API Reference

| Method | Path | Auth Required | Status Codes | Description |
|---|---|---|---|---|
| `GET` | `/public/info` | None | `200` | Open public endpoint returning a welcome message |
| `POST` | `/auth/signup` | None | `201`, `400` | Creates a new user account via Supabase Auth |
| `POST` | `/auth/login` | None | `200`, `400`, `401`, `429` | Authenticates user and returns JWT access & refresh tokens |
| `POST` | `/auth/refresh` | None | `200`, `400`, `401` | Exchanges a valid refresh token for a fresh access token |
| `POST` | `/auth/logout` | Bearer Token | `204`, `401` | Invalidation of user session (Protected) |
| `GET` | `/protected/profile` | Bearer Token | `200`, `401` | Returns authenticated user profile metadata |
| `GET` | `/protected/dashboard` | Bearer Token | `200`, `401` | Returns authenticated user dashboard content |
| `GET` | `/protected/admin` | Bearer Token | `200`, `401`, `403` | Admin control panel (Requires admin privileges) |
| `GET` | `/docs` | None | `200` | Interactive Swagger UI API documentation |

---

## Key Security Concepts

### 401 Unauthorized vs 403 Forbidden
- **401 Unauthorized**: `"I don't know who you are."` Returned when a client fails to present a valid JWT access token, or when the token is missing, expired, or tampered with.
- **403 Forbidden**: `"I know who you are, but you don't have permission."` Returned when an authenticated user presents a valid token but lacks the necessary permissions/roles (e.g. attempting to reach `/protected/admin` as a standard user).

### Access Tokens & Refresh Tokens
- **Access Tokens**: Short-lived JWTs (typically 1 hour) included in the `Authorization: Bearer <token>` header of every request. Keeping access tokens short-lived limits the window of opportunity if a token is intercepted.
- **Refresh Tokens**: Longer-lived strings used out-of-band via `POST /auth/refresh` to obtain new access tokens without prompting the user to re-enter their password.

---

## Swagger UI Authorization

1. Visit `http://localhost:3000/docs`.
2. Execute `POST /auth/login` to obtain an `access_token`.
3. Click the **Authorize 🔓** padlock button at the top right.
4. Paste the `access_token` into the **Value** input field and click **Authorize**.
5. Test protected endpoints (`/protected/profile`, `/protected/dashboard`, `/auth/logout`) directly from your browser.

---

## Stage 7: AI vs Me (AI Rematch)

### Prompt Specification
```text
Build a secured Express.js REST API backed by Supabase Auth for user authentication.
Implement 5 main routes: POST /auth/signup (returns 201 on success, 400 on invalid payload),
POST /auth/login (returns 200 with JWT access_token, 401 on bad credentials),
POST /auth/logout (protected, returns 204 No Content), GET /public/info (public, returns 200),
and GET /protected/profile (protected, returns 200 with user payload, 401 if missing/invalid token).
Extract the token from 'Authorization: Bearer <token>' in a reusable Express middleware using
supabase.auth.getUser(token). Configure Swagger UI at /docs using OpenAPI with HTTP Bearer securitySchemes.
```

### Comparative Analysis & Differences

1. **Header Parsing & Bearer Extraction**:
   - *AI Version*: Used `authHeader.split(" ")[1]` directly without checking whether `authHeader` actually starts with `"Bearer "` (case-sensitive check).
   - *Handcrafted Version*: Strictly validated `authHeader.startsWith("Bearer ")` before splitting to prevent unexpected array bounds errors or invalid header formats.

2. **Error & Exception Handling**:
   - *AI Version*: Checked `if (!data || !data.user)` but ignored the explicit `error` object returned by `supabase.auth.getUser(token)`, which could conceal Supabase client-side or network failures.
   - *Handcrafted Version*: Checked `if (error || !data.user)` explicitly and guarded with robust try-catch blocks returning standard `{ "error": "Invalid or expired token" }`.

3. **Rate Limiting & Security Defenses**:
   - *AI Version*: Did not implement rate-limiting or protection against brute-force attacks on `/auth/login`.
   - *Handcrafted Version*: Integrated `express-rate-limit` to restrict failed login attempts and return HTTP 429.

### Rematch Prompt Improvement
> *By explicitly specifying edge-case error validation, strict header prefix matching (`Bearer `), and brute-force protection in the prompt, the second AI generation produced enterprise-ready middleware matching production security standards.*
