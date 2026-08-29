# Web Scraper Pipeline

Modular Python package implementing the complete scraping pipeline: Fetch → Parse → Extract → Clean → Structure.

## Overview

This package provides a clean, composable pipeline for respectfully scraping web content. Each stage of the pipeline is a separate module with a single responsibility:

```
Fetcher (HTTP requests, robots.txt, rate limiting)
  ↓
Parser (BeautifulSoup HTML parsing)
  ↓
Extractor (CSS selectors, field extraction)
  ↓
Cleaner (Whitespace normalization, boilerplate removal)
  ↓
Structurer (JSONL record formatting)
```

## Directory Structure

```
scraper/
├── __init__.py          # Package marker
├── config.py            # Configuration (timeouts, headers, delays)
├── fetcher.py           # HTTP requests, robots.txt checking, retries
├── parser.py            # HTML parsing with BeautifulSoup
├── extractor.py         # CSS selectors, data field extraction
├── cleaner.py           # Text normalization, boilerplate removal
├── structurer.py        # JSONL record formatting
└── README.md            # This file
```

## Pipeline Stages

### 1. `fetcher.py` — HTTP Layer with Politeness

Handles respectful HTTP requests with built-in politeness features:

**Features:**
- **robots.txt Checking**: Parses `robots.txt` via `urllib.robotparser` before fetching
- **Rate Limiting**: Enforces configurable delay between requests to same domain (default: 1.5s)
- **User-Agent**: Clear identification string linking to point of contact
- **Retries with Exponential Backoff**: Automatic retry on timeout or server errors (5xx)
- **Timeout Handling**: 10-second default timeout to prevent hanging

**Example:**
```python
from scraper.fetcher import Fetcher

fetcher = Fetcher(rate_limit_delay=1.5)
html = fetcher.fetch("http://books.toscrape.com/")
```

### 2. `parser.py` — HTML Parsing

Converts raw HTML to BeautifulSoup DOM for easy traversal:

**Features:**
- **Robust Parsing**: Handles malformed HTML gracefully
- **Charset Detection**: Auto-detects HTML encoding
- **Error Handling**: Returns None on parse failures

**Example:**
```python
from scraper.parser import Parser

parser = Parser()
soup = parser.parse(html)
```

### 3. `extractor.py` — Data Extraction

Pulls target fields using CSS selectors:

**Features:**
- **Flexible Selectors**: CSS or XPath expressions
- **Default Values**: Handles missing elements gracefully
- **Attribute Extraction**: Extracts href, data-*, custom attributes
- **Nested Extraction**: Recursively extracts from sub-elements

**Example:**
```python
from scraper.extractor import Extractor

extractor = Extractor(selector_map={
    'title': 'h1.book-title',
    'url': 'a.book-link::attr(href)',
    'price': 'span.price',
    'description': 'p.description'
})

data = extractor.extract(soup)
```

### 4. `cleaner.py` — Text Normalization

Cleans and normalizes extracted text:

**Features:**
- **Whitespace Normalization**: Collapses multiple spaces/newlines
- **HTML Entity Decoding**: Converts `&nbsp;` to space, etc.
- **Boilerplate Removal**: Strips navigation, footer, ads
- **Special Character Handling**: Preserves unicode, removes control chars

**Example:**
```python
from scraper.cleaner import Cleaner

cleaner = Cleaner()
cleaned = cleaner.clean("  Hello   World  \n\n")  # "Hello World"
```

### 5. `structurer.py` — JSONL Output

Formats records as JSONL (one JSON object per line) for downstream processing:

**Features:**
- **JSONL Format**: Line-delimited JSON, compatible with RAG pipelines
- **Metadata**: Includes URL, fetch timestamp, source indicators
- **Streaming**: Writes records as-you-go (memory efficient)
- **Validation**: Ensures all records are valid JSON

**Example:**
```python
from scraper.structurer import Structurer

structurer = Structurer()
record = {
    'url': 'http://example.com',
    'title': 'Example Page',
    'body': 'Lorem ipsum dolor sit amet...',
    'fetched_at': '2026-08-29T10:30:00Z'
}
structurer.write_record(record, 'output.jsonl')
```

## Configuration

### `config.py` — Global Settings

```python
FETCHER_CONFIG = {
    'timeout': 10,                          # seconds
    'rate_limit_delay': 1.5,                # seconds between requests
    'user_agent': 'FlyRank Scraper v1.0',
    'max_retries': 3,
    'backoff_factor': 2.0,                  # exponential backoff multiplier
}

PARSER_CONFIG = {
    'parser': 'html.parser',                # or 'lxml', 'html5lib'
    'encoding': 'utf-8',
}

EXTRACTOR_CONFIG = {
    'selector_type': 'css',                 # or 'xpath'
    'default_value': None,
}

CLEANER_CONFIG = {
    'normalize_whitespace': True,
    'decode_entities': True,
    'remove_boilerplate': True,
}
```

## Usage Examples

### Basic Pipeline

```python
from scraper import Fetcher, Parser, Extractor, Cleaner, Structurer

# Initialize pipeline
fetcher = Fetcher(rate_limit_delay=1.5)
parser = Parser()
extractor = Extractor(selector_map={
    'title': 'h1',
    'price': 'span.price',
})
cleaner = Cleaner()
structurer = Structurer()

# Run pipeline
url = "http://books.toscrape.com/catalogue/page-1.html"
html = fetcher.fetch(url)
soup = parser.parse(html)
data = extractor.extract(soup)
data['title'] = cleaner.clean(data['title'])
structurer.write_record({**data, 'url': url}, 'output.jsonl')
```

### Batch Processing Multiple URLs

```python
urls = [
    "http://books.toscrape.com/catalogue/page-1.html",
    "http://books.toscrape.com/catalogue/page-2.html",
]

for url in urls:
    html = fetcher.fetch(url)
    soup = parser.parse(html)
    data = extractor.extract(soup)
    data['title'] = cleaner.clean(data['title'])
    structurer.write_record({**data, 'url': url}, 'output.jsonl')
```

### Custom Selectors per Page Type

```python
# Different page structures may need different selectors
selector_maps = {
    'book_page': {
        'title': 'h1.book-title',
        'price': 'p.price-tag',
    },
    'category_page': {
        'title': 'h1.category-name',
        'items': 'div.book-item',
    },
}

# Use appropriate map based on page type detection
extractor = Extractor(selector_map=selector_maps['book_page'])
```

## Politeness Guidelines

This scraper follows web scraping best practices:

1. **Identify Yourself**: User-Agent includes scraper name and contact
2. **Respect robots.txt**: Automatically checks and respects crawl restrictions
3. **Rate Limiting**: Enforces 1.5s delay between requests to same domain
4. **Error Handling**: Retries transient failures, doesn't hammer servers on errors
5. **Sensible Timeouts**: Won't wait forever for slow responses
6. **Meaningful Errors**: Logs what went wrong for debugging

## Error Handling

Each module handles errors gracefully:

```python
# Fetcher: returns None on failed fetch
html = fetcher.fetch(url)  # Returns None if fetch fails

# Parser: returns None on parse failure
soup = parser.parse(html)  # Returns None if parsing fails

# Extractor: returns empty dict if extraction fails
data = extractor.extract(soup)  # Returns {} if no matches

# Cleaner: returns input unchanged if cleaning fails
cleaned = cleaner.clean(text)  # Returns text even if cleaning fails
```

### Logging

Enable debug logging to troubleshoot:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('scraper')
```

## Output Format

### JSONL Record Structure

Each line in output.jsonl is a JSON object:

```json
{"url": "http://books.toscrape.com/catalogue/page-1.html", "title": "All Products", "body": "Lorem ipsum...", "fetched_at": "2026-08-29T10:30:00Z"}
{"url": "http://books.toscrape.com/catalogue/page-2.html", "title": "Science Fiction", "body": "Dolor sit amet...", "fetched_at": "2026-08-29T10:31:00Z"}
```

**Fields:**
- `url`: Source URL
- `title`: Page title
- `body`: Main content text
- `fetched_at`: ISO 8601 timestamp
- Any other extracted fields

## Performance Tips

- **Batch Operations**: Process multiple URLs in a loop rather than individually
- **Connection Reuse**: Keep a single Fetcher instance to reuse connection pool
- **Selective Extraction**: Only extract fields you need (fewer selectors = faster)
- **Output Buffering**: Write JSONL records in batches for disk efficiency

## Testing

Mock the Fetcher for unit tests:

```python
from unittest.mock import Mock

mock_fetcher = Mock()
mock_fetcher.fetch.return_value = "<html>...</html>"

# Pass mock_fetcher to pipeline
```

## Downstream Integration

The JSONL output is ready for:

- **RAG Vector Embeddings**: Feed to LLM embedding models
- **LLM Enrichment**: Send to `/enrich` endpoint in `connect-ai-api`
- **Data Warehousing**: Load into PostgreSQL or data lake
- **Full-Text Search**: Index with Elasticsearch or similar

Example piping to LLM enrichment:

```bash
python main.py --url http://books.toscrape.com/ | \
  curl -X POST http://localhost:8000/enrich \
    -H 'Content-Type: application/jsonl' \
    -d @-
```

## Extending the Pipeline

To add a new stage (e.g., image extraction):

1. Create `image_extractor.py` with a class `ImageExtractor`
2. Add it to the pipeline loop
3. Include output in JSONL records

```python
from scraper.image_extractor import ImageExtractor

image_extractor = ImageExtractor(selector='img.book-cover')

for url in urls:
    # ... fetch, parse, extract as above ...
    images = image_extractor.extract(soup)
    structurer.write_record({**data, 'images': images, 'url': url}, 'output.jsonl')
```

---

For more details on the full scraping project, see [week5-polite-scraper/README.md](../README.md).
