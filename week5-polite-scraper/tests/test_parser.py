import unittest
from scraper.parser import Parser

class TestParser(unittest.TestCase):
    def setUp(self):
        self.parser = Parser()

    def test_parse_valid_html(self):
        html = "<html><head><title>Test</title></head><body><p>Hello</p></body></html>"
        soup = self.parser.parse(html)
        self.assertIsNotNone(soup)
        self.assertEqual(soup.title.string, "Test")

    def test_parse_none(self):
        self.assertIsNone(self.parser.parse(None))

if __name__ == '__main__':
    unittest.main()
