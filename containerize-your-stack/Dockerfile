# syntax=docker/dockerfile:1

# ── Build stage ────────────────────────────────────────────────────────────
FROM python:3.12-slim AS build

WORKDIR /app

# Install deps into a prefix so we can copy them cleanly
COPY containerize-your-stack/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ── Runtime stage ──────────────────────────────────────────────────────────
FROM python:3.12-slim

WORKDIR /workspace

# Copy installed packages
COPY --from=build /install /usr/local

# Copy assignment modules mounted by the FastAPI app.
COPY containerize-your-stack/ /workspace/containerize-your-stack/
COPY connect-ai-api/ /workspace/connect-ai-api/
COPY background-job/ /workspace/background-job/
COPY pdf-report-generator/ /workspace/pdf-report-generator/

WORKDIR /workspace/containerize-your-stack

# Expose the Uvicorn port
EXPOSE 8000

# Start the server; DATABASE_URL is injected at runtime via .env / compose
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
