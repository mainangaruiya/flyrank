import logging
import sys
import argparse
from scraper.config import BASE_URL
from scraper.fetcher import Fetcher
from scraper.parser import Parser
from scraper.extractor import Extractor
from scraper.cleaner import Cleaner
from scraper.structurer import Structurer

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="The Polite Scraper")
    parser.add_argument("--url", help="Target URL to scrape", default=BASE_URL or "http://books.toscrape.com/")
    args = parser.parse_args()
    
    target_url = args.url
    logger.info(f"Starting Polite Scraper for target: {target_url}")
    
    # Initialize pipeline components
    fetcher = Fetcher()
    html_parser = Parser()
    extractor = Extractor()
    cleaner = Cleaner()
    structurer = Structurer("output/records.jsonl")
    
    # 1. Fetch
    html = fetcher.fetch(target_url)
    if not html:
        logger.error("Failed to fetch HTML. Exiting.")
        sys.exit(1)
        
    # 2. Parse
    soup = html_parser.parse(html)
    if not soup:
        logger.error("Failed to parse HTML. Exiting.")
        sys.exit(1)
        
    # 3. Extract
    raw_data = extractor.extract(soup, target_url)
    
    # 4. Clean
    clean_data = cleaner.clean(raw_data)
    
    # 5. Structure
    success = structurer.write_record(clean_data)
    
    if success:
        logger.info(f"Successfully completed scraping pipeline and saved record to {structurer.output_path}")
    else:
        logger.error("Failed to save structured record.")

if __name__ == "__main__":
    main()
