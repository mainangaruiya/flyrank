import unittest
from scraper.cleaner import Cleaner

class TestCleaner(unittest.TestCase):
    def setUp(self):
        self.cleaner = Cleaner()

    def test_clean_whitespace(self):
        data = {"title": "  Hello \n\t World  ", "number": 42}
        cleaned = self.cleaner.clean(data)
        self.assertEqual(cleaned["title"], "Hello World")
        self.assertEqual(cleaned["number"], 42)

    def test_clean_none(self):
        self.assertIsNone(self.cleaner.clean(None))

if __name__ == '__main__':
    unittest.main()
