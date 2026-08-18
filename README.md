# Flyrank Repository

This repository contains backend projects, AI integrations, and assignments for the FlyRank engineering program.

## Projects

| Project | Description |
|---------|-------------|
| [API-endpoint](./API-endpoint/) | Minimal Express.js API with task management endpoints |
| [API-endpoint2](./API-endpoint2/) | Secure Auth API integrated with Supabase |
| [containerize-your-stack](./containerize-your-stack/) | Containerized FastAPI + PostgreSQL with Docker Compose |
| [week5-polite-scraper](./week5-polite-scraper/) | Modular, polite web scraper pipeline |
| [connect-ai-api](./connect-ai-api/) | LLM-powered enrichment service with validation pipeline |
| [background-job](./background-job/) | Database-polling background worker with atomic job claiming |
| [pdf-report-generator](./pdf-report-generator/) | Background PDF report generation service for FlyRank activity data |
| [ai-fluency-capstone](./ai-fluency-capstone/) | **Capstone**: Personal brand website + AI content assistant |

## Capstone Project

The `ai-fluency-capstone/` directory contains the final capstone submission:
- **Personal Brand Website** — Static site with About, Projects, and Contact sections
- **AI Content Agent** — CLI tool for generating on-brand professional content using LLM APIs

See [ai-fluency-capstone/BRIEF.md](./ai-fluency-capstone/BRIEF.md) for full project documentation.

## PDF Report Generator

The `pdf-report-generator/` directory contains the Week 7 Build+ assignment:
- **Report API** — FastAPI endpoints for submitting FlyRank activity report jobs and polling their status
- **PDF Worker** — Background processing for `pdf_report` jobs using the shared jobs table
- **Report Scheduling** — Daily or weekly report schedules backed by Postgres migrations

Generated PDF artifacts are written to `pdf-report-generator/artifacts/`.
