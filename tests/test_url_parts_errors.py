"""Refusals of the url_parts tool."""
import unittest

from app.tools.url_parts import url_parts


class UrlPartsErrorTests(unittest.TestCase):
    def test_empty_input_is_refused(self):
        self.assertIn("Nothing to read", url_parts(""))
        self.assertIn("Nothing to read", url_parts("   "))

    def test_missing_scheme_is_refused(self):
        self.assertIn("not a full URL", url_parts("example.com/page"))

    def test_spaces_are_refused(self):
        self.assertIn("cannot contain spaces",
                      url_parts("https://example.com/a b"))

    def test_bad_port_is_refused(self):
        self.assertIn("port that is not a number",
                      url_parts("https://example.com:notaport/"))

    def test_overlong_input_is_refused(self):
        self.assertIn("URL too long", url_parts("https://example.com/" + "a" * 600))

    def test_non_text_argument_is_refused(self):
        self.assertIn("Cannot read that", url_parts(42))


if __name__ == "__main__":
    unittest.main()
