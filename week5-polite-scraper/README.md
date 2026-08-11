# The Polite Scraper

A modular, polite Python scraper built for the Backend AI Engineering course, Week 5 assignment.

## Pipeline
The scraper implements the full pipeline:
1. **Fetch**: Handles HTTP requests, respects `robots.txt`, enforces rate limits, and uses retries with exponential backoff.
2. **Parse**: Uses `BeautifulSoup` to parse raw HTML.
3. **Extract**: Pulls target fields (titles, metadata descriptions, and main text body).
4. **Clean**: Normalizes whitespace and removes boilerplate.
5. **Structure**: Formats the extracted data into clean JSONL records (`output/records.jsonl`), ready to be ingested as a RAG corpus.

## Politeness Features
- **robots.txt**: Automatically checks `robots.txt` using `urllib.robotparser` before fetching.
- **Rate Limiting**: Enforces a configurable delay between requests to the same domain (default: 1.5s).
- **Identification**: Sets a clear `User-Agent` string identifying the scraper and linking to a point of contact.
- **Graceful Failures**: Retries failed requests on timeout or server errors with exponential backoff.

## Setup & Usage

1. Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Run the scraper (defaults to `http://books.toscrape.com/` if no URL is provided):
```bash
python main.py --url http://books.toscrape.com/
```

3. Check the structured output:
```bash
cat output/records.jsonl
```

## Downstream Enrichment

The structured JSONL output records match the input contract expected by the `/enrich` endpoint in **[connect-ai-api](../connect-ai-api/)**. You can pipeline the output records from `records.jsonl` directly into `/enrich` to classify pages and generate metadata.

