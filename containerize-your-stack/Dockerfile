# syntax=docker/dockerfile:1

# ── Build stage ────────────────────────────────────────────────────────────
FROM python:3.12-slim AS build

WORKDIR /app

# Install deps into a prefix so we can copy them cleanly
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ── Runtime stage ──────────────────────────────────────────────────────────
FROM python:3.12-slim

WORKDIR /app

# Copy installed packages
COPY --from=build /install /usr/local

# Copy application source
COPY app/ ./app/

# Expose the Uvicorn port
EXPOSE 8000

# Start the server; DATABASE_URL is injected at runtime via .env / compose
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
