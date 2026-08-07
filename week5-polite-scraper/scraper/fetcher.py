import time
import logging
from urllib.parse import urlparse, urljoin
import urllib.robotparser
import requests
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from . import config

logger = logging.getLogger(__name__)

class Fetcher:
    def __init__(self, user_agent=config.USER_AGENT, rate_limit=config.RATE_LIMIT_SECONDS):
        self.user_agent = user_agent
        self.rate_limit = rate_limit
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.user_agent})
        
        # Cache for robot parsers to avoid re-fetching robots.txt for the same domain
        self._robot_parsers = {}
        
        # To track rate limiting per domain
        self._last_request_time = {}

    def _get_robot_parser(self, url):
        parsed_url = urlparse(url)
        domain = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        if domain not in self._robot_parsers:
            robots_url = urljoin(domain, "/robots.txt")
            rp = urllib.robotparser.RobotFileParser()
            rp.set_url(robots_url)
            try:
                # Fetch with our custom user agent
                response = self.session.get(robots_url, timeout=10)
                if response.status_code == 200:
                    rp.parse(response.text.splitlines())
                else:
                    logger.warning(f"robots.txt not found at {robots_url} (status {response.status_code}). Assuming allowed.")
                    rp.parse(["User-agent: *", "Allow: /"])
            except Exception as e:
                logger.error(f"Failed to fetch robots.txt at {robots_url}: {e}. Assuming allowed.")
                rp.parse(["User-agent: *", "Allow: /"])
            
            self._robot_parsers[domain] = rp
            
        return self._robot_parsers[domain]

    def can_fetch(self, url):
        rp = self._get_robot_parser(url)
        # Check if our specific user agent is allowed
        # Fall back to '*' if user-agent specific rules aren't found by the parser
        return rp.can_fetch(self.user_agent, url)

    def _enforce_rate_limit(self, url):
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        
        last_req = self._last_request_time.get(domain, 0)
        elapsed = time.time() - last_req
        if elapsed < self.rate_limit:
            sleep_time = self.rate_limit - elapsed
            logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f}s before fetching {url}")
            time.sleep(sleep_time)
            
        self._last_request_time[domain] = time.time()

    @retry(
        stop=stop_after_attempt(config.MAX_RETRIES),
        wait=wait_exponential(multiplier=config.RETRY_BACKOFF_FACTOR, min=1, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException, requests.exceptions.Timeout)),
        reraise=True
    )
    def _execute_request(self, url):
        logger.info(f"Fetching {url}")
        response = self.session.get(url, timeout=10)
        response.raise_for_status()
        return response.text

    def fetch(self, url):
        """
        Fetches the URL securely, respecting robots.txt, rate limits, and retries.
        """
        if not self.can_fetch(url):
            logger.warning(f"robots.txt forbids fetching {url}. Skipping.")
            return None
            
        self._enforce_rate_limit(url)
        
        try:
            html = self._execute_request(url)
            return html
        except Exception as e:
            logger.error(f"Failed to fetch {url} after retries: {e}")
            return None
