from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class Parser:
    def __init__(self):
        pass

    def parse(self, html_content):
        """
        Parses raw HTML content into a BeautifulSoup object.
        """
        if not html_content:
            return None
            
        try:
            soup = BeautifulSoup(html_content, "html.parser")
            return soup
        except Exception as e:
            logger.error(f"Failed to parse HTML: {e}")
            return None
