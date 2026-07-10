# BE-01 · First API Endpoint

A minimal Express server with two JSON endpoints.

## Endpoints

| Method | Path      | Response                              |
|--------|-----------|---------------------------------------|
| GET    | `/`       | `{ message: "Hello, world!", status: "ok" }` |
| GET    | `/health` | `{ status: "healthy", uptime: <seconds> }` |

## Run locally

```bash
npm install
npm start
# → Server running on http://localhost:3000
```

## Call it

```bash
curl http://localhost:3000/
curl http://localhost:3000/health
```