# Flyrank Repository

A comprehensive backend engineering learning program repository containing production-grade projects, AI integrations, containerized systems, and capstone work. Built as part of the Backend AI Engineering track.

## 📑 Table of Contents

- [Repository Structure](#repository-structure)
- [Quick Start Guide](#quick-start-guide)
- [Project Descriptions](#project-descriptions)
- [Architecture Overview](#architecture-overview)
- [Key Technologies](#key-technologies)
- [Running Projects](#running-projects)

---

## Repository Structure

```
flyrank/
├── README.md                          # This file (repo overview)
├── AI-endpoint/                       # CRUD API with SQLite
├── API-endpoint2/                     # Auth API with Supabase  
├── background-job/                    # Database polling worker
├── connect-ai-api/                    # LLM enrichment service
├── containerize-your-stack/           # FastAPI + PostgreSQL (Docker)
├── pdf-report-generator/              # PDF report generation service
├── week5-polite-scraper/              # Respectful web scraper
├── ai-fluency-capstone/               # Personal brand + AI agent
└── paulngaruiya-site/                 # Personal portfolio website
```

---

## Quick Start Guide

### Prerequisites
- **Node.js** (v18+) — for JavaScript/Express projects
- **Python** (3.9+) — for FastAPI and AI services
- **PostgreSQL** (13+) — for database-backed services
- **Docker & Docker Compose** — for containerized services
- **Git** — for version control

### Running All Services (Docker Compose)

The easiest way to run the entire stack:

```bash
cd containerize-your-stack
docker compose up -d
```

This starts:
- **FastAPI** service on `http://localhost:8000`
- **PostgreSQL** database on `localhost:5433`
- **Background worker** for job processing

### Running Individual Projects

Each project directory contains its own README with setup instructions. See [Project Descriptions](#project-descriptions) below.

---

## Project Descriptions

### 🚀 Core Assignments (Weeks 1–7)

#### [API-endpoint](./API-endpoint/) — BE-02 · Week 2
**Connecting CRUD to the Database**

Express.js task management API backed by SQLite. Demonstrates persistent storage, transaction handling, and CRUD operations without a separate database server.

- **Key Features**: Better-sqlite3, transactions, seeding, query parameters
- **Startup**: `npm install && npm start`
- **Database**: SQLite (`tasks.db`)
- **Docs**: [Full README](./API-endpoint/README.md)

---

#### [API-endpoint2](./API-endpoint2/) — BE-03 · Week 3 Stage A4
**Login & Protect · Supabase Auth Integration**

Secure Node.js + Express REST API with JWT authentication via Supabase Auth. Features role-based authorization, rate limiting, interactive Swagger UI, and session management.

- **Key Features**: Supabase Auth, JWT tokens, 401/403 handling, rate limiting
- **Startup**: `npm install && npm start`
- **API Docs**: Swagger UI at `http://localhost:3000/docs`
- **Docs**: [Full README](./API-endpoint2/README.md)

---

#### [containerize-your-stack](./containerize-your-stack/) — BE-04 · Week 3
**Containerize Your Stack · Architecture Separation**

FastAPI service managing ranked items with clean architecture: routes → service → abstract repository interface. PostgreSQL backend with full Docker Compose setup.

- **Key Features**: Dependency injection, abstract interfaces, Docker Compose, migrations
- **Startup**: `docker compose up -d`
- **API**: `http://localhost:8000/docs` (auto-generated OpenAPI)
- **Architecture**: [Full README](./containerize-your-stack/README.md)

---

#### [week5-polite-scraper](./week5-polite-scraper/) — Week 5
**Polite Web Scraper Pipeline**

Modular Python scraper for `books.toscrape.com`. Fully respects `robots.txt`, enforces rate limits, handles errors gracefully, and outputs structured JSONL for downstream AI processing.

- **Key Features**: robots.txt checking, rate limiting, exponential backoff, JSONL output
- **Startup**: 
  ```bash
  python -m venv venv && source venv/bin/activate
  pip install -r requirements.txt
  python main.py --url http://books.toscrape.com/
  ```
- **Output**: `output/records.jsonl`
- **Docs**: [Full README](./week5-polite-scraper/README.md)

---

#### [connect-ai-api](./connect-ai-api/) — BE-05 · Weeks 5–6
**LLM Enrichment Service with Validation Pipeline**

Self-contained LLM-powered enrichment service for classifying and summarizing web scrapes using OpenRouter/Ollama. Features Pydantic validation, auto-repair on LLM errors, quarantine logging, and comprehensive evals.

- **Key Features**: LLM integration, Pydantic validation, auto-repair, cost logging, evals framework
- **Startup**: Set `.env` and mount into FastAPI via `containerize-your-stack`
- **Evals**: 8 hand-labeled test cases in `evals/cases.json`
- **Docs**: [Full README](./connect-ai-api/README.md)

---

#### [background-job](./background-job/) — BE-06 · Week 6
**Database Polling Background Worker**

Moves LLM enrichment into background jobs. Polls PostgreSQL `jobs` table, claims jobs atomically, processes them with `connect-ai-api`, and writes results back—preventing concurrent processing.

- **Key Features**: Atomic job claiming, retry logic, job status tracking, Docker integration
- **Startup**: 
  ```bash
  DATABASE_URL="postgresql+psycopg2://test:test@localhost:5433/test" \
    python -m background-job.worker.run_worker
  ```
- **Docker**: Auto-starts with `docker compose up` as `background-worker` service
- **Docs**: [Full README](./background-job/README.md)

---

#### [pdf-report-generator](./pdf-report-generator/) — BE-07 · Week 7
**Background PDF Report Generation Service**

Week 7 Build+ service for generating FlyRank activity reports as background jobs. Queries database for items and jobs metrics, generates PDF artifacts, and supports recurring schedules.

- **Key Features**: PDF rendering, report scheduling, artifact storage, job polling
- **Startup**: Runs as part of `docker compose up`
- **Output**: `pdf-report-generator/artifacts/`
- **Example**: 
  ```bash
  curl -X POST http://localhost:8000/reports/flyrank \
    -H 'Content-Type: application/json' \
    -d '{"period_days": 7}'
  ```
- **Docs**: [Full README](./pdf-report-generator/README.md)

---

### 🎓 Capstone & Portfolio Projects

#### [ai-fluency-capstone](./ai-fluency-capstone/) — Final Project
**Personal Brand Website + AI Content Assistant**

Demonstrates AI fluency through two interconnected components:

1. **Website** (`ai-fluency-capstone/website/`) — Modern, responsive personal portfolio showcasing skills and projects.
2. **AI Agent** (`ai-fluency-capstone/agent/`) — CLI tool that generates on-brand professional content using LLM APIs.

- **Key Features**: Prompt engineering, API integration, brand consistency, full-stack thinking
- **Agent Startup**: 
  ```bash
  cd ai-fluency-capstone/agent
  python -m venv venv && source venv/bin/activate
  pip install -r requirements.txt
  python agent.py
  ```
- **Website**: Static HTML/CSS/JS, deployable to any static host
- **Docs**: [Project BRIEF](./ai-fluency-capstone/BRIEF.md) | [Full README](./ai-fluency-capstone/README.md)

---

#### [paulngaruiya-site](./paulngaruiya-site/) — Personal Portfolio
**Professional Brand Website**

Clean, minimalist personal portfolio site showcasing work, skills, and contact information. Static HTML/CSS with smooth scrolling interactions.

- **Key Features**: Responsive design, modern styling, profile showcase, contact links
- **Deployment**: Static hosting (GitHub Pages, Netlify, Vercel)
- **Docs**: [Full README](./paulngaruiya-site/README.md)

---

## Architecture Overview

### Data Flow

```
Web Scraper (week5-polite-scraper)
    ↓ (JSONL records)
LLM Enrichment (connect-ai-api)
    ↓ (classification + summary)
Background Worker (background-job)
    ↓ (async job processing)
PDF Reports (pdf-report-generator)
    ↓
Database (PostgreSQL)
    ↓
API Endpoints (FastAPI / Express)
    ↓
Frontend (Portfolio / Dashboard)
```

### Layered Architecture

```
HTTP Layer (Routes)
    ↓
Business Logic (Services)
    ↓
Data Access (Repository Pattern)
    ↓
Database (PostgreSQL / SQLite)
```

### Key Architectural Patterns

- **Dependency Injection**: Routes and services depend on abstract interfaces, not implementations
- **Repository Pattern**: Clean separation between business logic and data access
- **Atomic Job Processing**: Prevents race conditions via database-level job claiming
- **Pydantic Validation**: Strict type checking on API boundaries
- **Error Quarantine**: Failed LLM outputs logged separately to avoid downstream issues

---

## Key Technologies

| Category | Technologies |
|----------|---------------|
| **Backend** | Python (FastAPI, SQLAlchemy), Node.js (Express) |
| **Databases** | PostgreSQL, SQLite |
| **LLM Integration** | OpenRouter, Ollama, OpenAI, Anthropic |
| **Authentication** | Supabase Auth, JWT |
| **Containerization** | Docker, Docker Compose |
| **Frontend** | HTML5, CSS3, JavaScript |
| **Data Processing** | BeautifulSoup, Pydantic, JSONL |
| **Utilities** | robots.txt parsing, exponential backoff, rate limiting |

---

## Running Projects

### Using Docker Compose (Recommended)

Start the entire stack with database, API, and background worker:

```bash
cd containerize-your-stack
docker compose up -d

# Verify services are running
docker compose ps

# View logs
docker compose logs -f api
docker compose logs -f background-worker
```

### Running Specific Projects

#### API-endpoint (SQLite CRUD)
```bash
cd API-endpoint
npm install
npm start
# Visit http://localhost:3000
```

#### API-endpoint2 (Supabase Auth)
```bash
cd API-endpoint2
npm install
cp .env.example .env  # Add Supabase credentials
npm start
# Visit http://localhost:3000/docs
```

#### week5-polite-scraper
```bash
cd week5-polite-scraper
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py --url http://books.toscrape.com/
# Output: output/records.jsonl
```

#### ai-fluency-capstone/agent
```bash
cd ai-fluency-capstone/agent
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Add LLM API credentials
python agent.py
```

---

## Configuration

Each project uses environment variables for sensitive configuration. Check each directory's `README.md` or `.env.example` for required setup.

### Common Environment Variables

| Variable | Used By | Example |
|----------|---------|---------|
| `DATABASE_URL` | FastAPI, background-job | `postgresql://user:pass@localhost/db` |
| `LLM_BASE_URL` | connect-ai-api, capstone-agent | `https://openrouter.ai/api/v1` |
| `LLM_API_KEY` | connect-ai-api, capstone-agent | (secret) |
| `SUPABASE_URL` | API-endpoint2 | `https://xxx.supabase.co` |
| `SUPABASE_KEY` | API-endpoint2 | (secret) |

---

## Development Workflow

### Adding a New Feature to an Existing Project

1. Navigate to the project directory
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Follow the project's code structure (routes → service → repository)
4. Add tests if applicable
5. Update the project's README if behavior changes
6. Commit: `git commit -m "feat: my feature"`
7. Push: `git push origin feature/my-feature`

### Running Tests

Each project may have its own test suite:

```bash
# Python projects
pytest

# Node.js projects
npm test
```

### Database Migrations

For PostgreSQL-backed projects:

```bash
# containerize-your-stack / pdf-report-generator
# Migrations auto-run on Docker startup via init.sql / migrations/
```

---

## Deployment

### Docker Containers

All services are containerized and ready for deployment:

```bash
docker build -t flyrank-api containerize-your-stack/
docker run -p 8000:8000 --env-file .env flyrank-api
```

### Static Sites

Portfolio sites are fully static:

```bash
# paulngaruiya-site / ai-fluency-capstone/website
# Deploy to GitHub Pages, Netlify, Vercel, or any static host
```

---

## Troubleshooting

### PostgreSQL Connection Issues

```bash
# Verify PostgreSQL is running (Docker Compose)
docker compose ps

# Check logs
docker compose logs postgres

# Retry connection
docker compose restart postgres
```

### LLM API Errors

- Verify API key is correct in `.env`
- Check rate limits on OpenRouter/Ollama
- Review `connect-ai-api/logs/quarantine.jsonl` for failed requests

### Background Worker Not Processing Jobs

```bash
# Verify worker is running
docker compose ps background-worker

# Check worker logs
docker compose logs -f background-worker

# Ensure DATABASE_URL points to correct PostgreSQL instance
```

---

## Contributing

Contributions follow the existing code structure and patterns:

1. Keep routes, services, and repositories separate
2. Use Pydantic for validation
3. Write docstrings for all functions
4. Keep endpoints RESTful
5. Log important operations (cost, timing, errors)

---

## License

ISC

---

## Author

Paul Ngaruiya

---

## Additional Resources

- **Project Tracking**: Each directory contains a `README.md` with specific details
- **Capstone Brief**: [ai-fluency-capstone/BRIEF.md](./ai-fluency-capstone/BRIEF.md)
- **GitHub Issues**: Report bugs or request features via GitHub Issues
- **Swagger/OpenAPI**: Auto-generated API docs at `/docs` endpoints in FastAPI/Express services
