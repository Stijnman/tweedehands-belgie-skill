"""Offline URL formatting tests with synthetic queries; never requests a URL."""
from pathlib import Path
import subprocess
import sys
import unittest
from urllib.parse import unquote_plus, urlsplit

from scripts.build_search_url import build_2dehands


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_search_url.py"


class SearchURLTests(unittest.TestCase):
    def test_synthetic_query_preserves_single_encoded_path_segment(self):
        value = build_2dehands("  café + widget / ?#  ")
        parsed = urlsplit(value)
        self.assertEqual(parsed.scheme, "https")
        self.assertEqual(parsed.netloc, "www.2dehands.be")
        self.assertEqual(parsed.path.count("/"), 3)
        self.assertTrue(parsed.path.startswith("/q/"))
        self.assertIn("%C3%A9", parsed.path)
        self.assertTrue(parsed.path.endswith("+%2B+widget+%2F+%3F%23/"))
        self.assertEqual(unquote_plus(parsed.path[3:-1]), "café + widget / ?#")
        self.assertEqual(parsed.query, "")
        self.assertEqual(parsed.fragment, "")

    def test_invalid_queries_are_rejected(self):
        for value in ("", "  ", ".", " .. ", "widget\nfixture", "widget\x00fixture"):
            with self.subTest(value=repr(value)):
                with self.assertRaises(ValueError):
                    build_2dehands(value)
        with self.assertRaises(TypeError):
            build_2dehands(None)

    def test_cli_requires_exactly_one_valid_query(self):
        for arguments in ([], ["  "], ["."], ["fixture", "extra"]):
            with self.subTest(args=arguments):
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), *arguments],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_cli_prints_only_formatted_url_for_valid_synthetic_query(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "fixture widget"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(result.stdout, build_2dehands("fixture widget") + "\n")
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
