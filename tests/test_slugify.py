"""Basic results of the slugify tool."""
import unittest

from app.tools.slugify import slugify


class SlugifyTests(unittest.TestCase):
    def test_simple_title(self):
        self.assertEqual(slugify("Hello, World!"), "Slug: hello-world")

    def test_runs_of_spaces_and_symbols_become_one_hyphen(self):
        self.assertEqual(slugify("a   b -- c__d"), "Slug: a-b-c-d")

    def test_edges_are_trimmed(self):
        self.assertEqual(slugify("  --Hi there--  "), "Slug: hi-there")

    def test_digits_are_kept(self):
        self.assertEqual(slugify("Top 10 tips for 2026"), "Slug: top-10-tips-for-2026")


if __name__ == "__main__":
    unittest.main()
