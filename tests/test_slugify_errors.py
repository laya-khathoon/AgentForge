"""Refusals from the slugify tool."""
import unittest

from app.tools.slugify import slugify


class SlugifyErrorTests(unittest.TestCase):
    def test_empty_and_blank_input(self):
        for value in (None, "", "   \n"):
            with self.subTest(value=value):
                self.assertTrue(slugify(value).startswith("No text given"))

    def test_non_text_input(self):
        self.assertIn("give some text", slugify(42))

    def test_too_long_input(self):
        self.assertIn("too long", slugify("a" * 201))

    def test_exactly_200_characters_is_allowed(self):
        self.assertTrue(slugify("a" * 200).startswith("Slug: "))

    def test_symbols_only(self):
        self.assertIn("only symbols", slugify("?!*&"))


if __name__ == "__main__":
    unittest.main()
