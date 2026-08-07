import os

# Base URL to scrape (should be provided via environment variable or passed in)
BASE_URL = os.getenv("SCRAPER_BASE_URL", "") 

# Polite User-Agent string
USER_AGENT = os.getenv("SCRAPER_USER_AGENT", "PoliteScraperBot/1.0 (+https://github.com/backend-ai-course/week5)")

# Rate limiting
RATE_LIMIT_SECONDS = float(os.getenv("SCRAPER_RATE_LIMIT", "1.5"))

# Retry settings
MAX_RETRIES = int(os.getenv("SCRAPER_MAX_RETRIES", "3"))
RETRY_BACKOFF_FACTOR = float(os.getenv("SCRAPER_RETRY_BACKOFF", "2.0"))
