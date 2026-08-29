# PDF Report Generation Module

Report generation service for creating FlyRank activity reports as PDF artifacts. Queries PostgreSQL, aggregates metrics, renders PDF, and stores artifacts.

## Overview

This module provides the core report generation functionality including:

- **Report Queries**: Aggregate items and jobs data from PostgreSQL
- **Report Rendering**: Convert data to PDF format
- **Artifact Storage**: Write PDFs to disk with organized directory structure
- **Report Scheduling**: Support for one-time and recurring reports
- **Background Integration**: Integrates with job polling worker

## Directory Structure

```
report_generator/
├── __init__.py          # Package marker
├── db.py                # Database session and models
├── routes/
│   ├── __init__.py
│   └── reports.py       # FastAPI endpoints for report submission/polling
├── reports/
│   ├── __init__.py
│   ├── queries.py       # SQL queries for aggregating metrics
│   ├── renderer.py      # PDF rendering (ReportLab, etc.)
│   └── storage.py       # Artifact storage and retrieval
├── worker/
│   ├── __init__.py
│   ├── report_processor.py  # Background job processing
│   └── scheduler.py     # Report scheduling logic
└── README.md            # This file
```

## Key Modules

### `db.py` — Database Configuration

Database session factory and ORM models:

```python
# Models
class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey("jobs.id"))
    period_days = Column(Integer)
    generated_at = Column(DateTime)
    artifact_path = Column(String)  # Path to PDF
```

Provides `get_db()` dependency for routes.

### `queries.py` — Report Data Aggregation

SQL queries and aggregation logic to gather report metrics:

**Key Queries:**

1. **Item Aggregation**
   ```python
   def get_item_stats(db: Session, period_days: int) -> Dict:
       # Returns:
       # - total_items
       # - average_score
       # - highest_score
       # - score_distribution (buckets)
       # - top_ranked_items
   ```

2. **Job Aggregation**
   ```python
   def get_job_stats(db: Session, period_days: int) -> Dict:
       # Returns:
       # - total_jobs
       # - jobs_by_status (pending, running, success, failed)
       # - retry_attempts_histogram
       # - recent_failures
   ```

3. **Trend Analysis**
   ```python
   def get_trends(db: Session, period_days: int) -> Dict:
       # Returns:
       # - items_created_per_day
       # - jobs_completed_per_day
       # - success_rate_trend
   ```

### `renderer.py` — PDF Generation

Converts report data to PDF:

**Features:**
- **ReportLab Integration**: Generates PDFs from Python (no external dependencies)
- **Charts & Graphs**: Visualizes trends with bar charts, histograms
- **Table Formatting**: Structured data display with borders/shading
- **Branding**: Company logo, headers, footers
- **Multi-page**: Handles large reports with page breaks

**Example:**

```python
from report_generator.reports.renderer import ReportRenderer

renderer = ReportRenderer()
pdf_bytes = renderer.render(
    title="FlyRank Activity Report",
    period_days=7,
    items_stats=item_stats,
    jobs_stats=job_stats,
    trends=trends
)
```

### `storage.py` — Artifact Storage

Manages PDF file storage:

```python
from report_generator.reports.storage import Storage

storage = Storage(artifacts_dir="/path/to/artifacts")

# Store report
artifact_path = storage.store_report(
    report_id=123,
    pdf_bytes=pdf_bytes,
    period_days=7
)  # Returns: "reports/2026-08/report_123.pdf"

# Retrieve report
pdf_bytes = storage.retrieve_report(artifact_path)

# List reports
all_reports = storage.list_reports(date_range="2026-08")
```

**Directory Structure:**

```
artifacts/
├── reports/
│   ├── 2026-08/
│   │   ├── report_123.pdf
│   │   ├── report_124.pdf
│   └── 2026-09/
│       ├── report_125.pdf
└── logs/
    ├── 2026-08.log
```

### `routes/reports.py` — API Endpoints

FastAPI routes for report submission and polling:

```python
# Submit report job
@router.post("/reports/flyrank", status_code=202)
async def submit_flyrank_report(
    request: ReportRequest,
    db: Session = Depends(get_db)
) -> JobResponse:
    """
    Submit a report generation job.
    Returns job ID for polling status.
    
    Request: {"period_days": 7}
    Response: {"job_id": "uuid", "status": "pending"}
    """
```

```python
# Poll report status
@router.get("/reports/jobs/{job_id}")
async def get_report_status(
    job_id: str,
    db: Session = Depends(get_db)
) -> ReportStatusResponse:
    """
    Poll job status and get artifact reference.
    
    Response:
    {
        "job_id": "uuid",
        "status": "success",
        "artifact": "reports/2026-08/report_123.pdf",
        "progress": 100
    }
    """
```

### `worker/report_processor.py` — Background Processing

Handles report generation in background jobs:

```python
class ReportProcessor:
    def process_job(self, job: Job) -> Dict:
        """Process a pdf_report job."""
        # 1. Extract report parameters from job payload
        period_days = job.payload.get("period_days", 7)
        
        # 2. Query metrics from database
        item_stats = queries.get_item_stats(db, period_days)
        job_stats = queries.get_job_stats(db, period_days)
        
        # 3. Render PDF
        pdf_bytes = renderer.render(item_stats, job_stats)
        
        # 4. Store artifact
        artifact_path = storage.store_report(job.id, pdf_bytes, period_days)
        
        # 5. Return success with artifact reference
        return {"artifact": artifact_path}
```

The worker integrates with the shared `background-job` polling system:

```python
# Worker polls jobs table
job = jobs_table.claim_job(job_type='pdf_report')

# Worker processes report
result = processor.process_job(job)

# Worker marks complete
jobs_table.mark_complete(job.id, result)
```

### `worker/scheduler.py` — Report Scheduling

Manages recurring report schedules:

```python
class ReportScheduler:
    def create_schedule(
        self,
        name: str,
        frequency: str,  # 'daily' or 'weekly'
        period_days: int,
        enabled: bool = True
    ) -> Schedule:
        """Create a recurring report schedule."""
```

**Database Schema:**

```sql
CREATE TABLE report_schedules (
    id SERIAL PRIMARY KEY,
    name VARCHAR,
    frequency VARCHAR,  -- 'daily', 'weekly'
    period_days INTEGER,
    enabled BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    last_run TIMESTAMP
);
```

**Usage:**

```python
# Create daily 7-day report
scheduler.create_schedule(
    name="Daily Activity Report",
    frequency="daily",
    period_days=7
)

# Scheduler automatically enqueues jobs at scheduled times
# Background worker picks up and processes them
```

## Usage Examples

### Submitting a Report Job

```bash
curl -X POST http://localhost:8000/reports/flyrank \
  -H 'Content-Type: application/json' \
  -d '{
    "period_days": 7
  }'

# Response
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "created_at": "2026-08-29T10:30:00Z"
}
```

### Polling Report Status

```bash
curl http://localhost:8000/reports/jobs/550e8400-e29b-41d4-a716-446655440000

# Response (while generating)
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "running",
  "progress": 45
}

# Response (when complete)
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "success",
  "artifact": "reports/2026-08/report_550e8400.pdf",
  "progress": 100
}
```

### Accessing Generated PDF

```bash
# Download PDF
wget http://localhost:8000/reports/download/reports/2026-08/report_550e8400.pdf

# Or read from disk
cat artifacts/reports/2026-08/report_550e8400.pdf
```

## Configuration

### Environment Variables

```env
# Database
DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/flyrank

# Report generation
ARTIFACTS_DIR=/path/to/artifacts
PDF_PAGE_SIZE=A4
PDF_ORIENTATION=portrait

# Scheduling
SCHEDULER_ENABLED=true
SCHEDULE_CHECK_INTERVAL=300  # seconds
```

### Report Parameters

```python
REPORT_CONFIG = {
    'title': 'FlyRank Activity Report',
    'include_charts': True,
    'include_tables': True,
    'include_trends': True,
    'max_items_per_table': 20,
    'date_format': '%Y-%m-%d',
}
```

## Integration with Job Queue

Reports are processed as background jobs. The workflow:

```
1. User submits report via POST /reports/flyrank
   ↓
2. Job created in jobs table with job_type='pdf_report'
   ↓
3. Background worker polls jobs table
   ↓
4. Worker claims job (atomic)
   ↓
5. ReportProcessor generates PDF
   ↓
6. Worker marks job complete with artifact path
   ↓
7. User polls GET /reports/jobs/{job_id}
   ↓
8. Response includes artifact path for download
```

## Error Handling

### Failed Report Generation

If PDF generation fails:

1. Worker marks job as `failed` with error message
2. Retry logic automatically re-enqueues on transient errors
3. Terminal errors (bad params) marked as `terminal_failed`
4. User can retrieve error details from job status

### Storage Failures

- Ensures artifacts directory exists before writing
- Falls back to in-memory PDF if storage fails (for testing)
- Logs storage errors for debugging

## Performance Considerations

- **Lazy Queries**: Uses database indexes for fast aggregation
- **Caching**: Consider caching item/job stats for repeated queries
- **Pagination**: Large result sets paginated to prevent memory bloat
- **Streaming**: PDF rendered to disk rather than held in memory

## Extending the Module

### Adding a New Report Type

1. **Create New Query Set**
   ```python
   def get_custom_stats(db: Session, **filters) -> Dict:
       # New custom metrics
   ```

2. **Create New Renderer**
   ```python
   class CustomReportRenderer(ReportRenderer):
       def render_custom_section(self, data):
           # Custom rendering
   ```

3. **Add Route**
   ```python
   @router.post("/reports/custom")
   async def submit_custom_report(request, db):
       # Handle custom report submission
   ```

4. **Add Processor**
   ```python
   class CustomReportProcessor:
       def process_job(self, job):
           # Process custom report
   ```

## Testing

Mock the database and storage:

```python
from unittest.mock import Mock

mock_db = Mock()
mock_storage = Mock()
mock_storage.store_report.return_value = "reports/test.pdf"

# Test processor with mocks
processor = ReportProcessor(db=mock_db, storage=mock_storage)
result = processor.process_job(test_job)
```

---

For full project details, see [pdf-report-generator/README.md](../README.md).
