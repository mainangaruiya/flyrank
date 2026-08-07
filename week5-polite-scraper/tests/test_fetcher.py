import unittest
from unittest.mock import patch, MagicMock
from scraper.fetcher import Fetcher
import requests

class TestFetcher(unittest.TestCase):
    def setUp(self):
        self.fetcher = Fetcher(rate_limit=0) # Disable rate limit for faster tests
        
    @patch('urllib.robotparser.RobotFileParser.can_fetch')
    def test_robots_txt_respect(self, mock_can_fetch):
        mock_can_fetch.return_value = False
        html = self.fetcher.fetch("http://example.com/forbidden")
        self.assertIsNone(html)
        
    @patch('requests.Session.get')
    @patch('urllib.robotparser.RobotFileParser.can_fetch')
    def test_fetch_success(self, mock_can_fetch, mock_get):
        mock_can_fetch.return_value = True
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "<html>Success</html>"
        mock_get.return_value = mock_response
        
        html = self.fetcher.fetch("http://example.com/success")
        self.assertEqual(html, "<html>Success</html>")

if __name__ == '__main__':
    unittest.main()
