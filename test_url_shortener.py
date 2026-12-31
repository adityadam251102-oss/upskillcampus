import tempfile
import unittest
from pathlib import Path

from url_shortener import get_original_url, initialize_database, shorten_url, validate_url


class URLShortenerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = Path(self.temp_dir.name) / "links.db"
        initialize_database(self.db)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_accepts_http_and_https(self):
        self.assertEqual(validate_url(" https://example.com/a?b=1 "), "https://example.com/a?b=1")
        self.assertEqual(validate_url("http://example.org"), "http://example.org")

    def test_rejects_unsupported_or_incomplete_urls(self):
        for candidate in ("", "example.com", "ftp://example.com", "https:///missing-host", "https://user:pass@example.com"):
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                validate_url(candidate)

    def test_short_code_resolves_to_original(self):
        code = shorten_url("https://example.com/research", self.db)
        self.assertTrue(code)
        self.assertEqual(get_original_url(code, self.db), "https://example.com/research")
        self.assertIsNone(get_original_url("not a code", self.db))


if __name__ == "__main__":
    unittest.main()
