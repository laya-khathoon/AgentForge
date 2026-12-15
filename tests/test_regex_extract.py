"""Results of the regex_extract tool."""
import unittest

from app.tools.regex_extract import regex_extract


class RegexExtractTests(unittest.TestCase):
    def test_finds_every_date(self):
        result = regex_extract(r"\d{4}-\d{2}-\d{2} paid on 2026-12-15 and 2027-01-02")
        self.assertEqual(result, "2 matches: 2026-12-15, 2027-01-02")

    def test_a_repeated_match_is_listed_once(self):
        result = regex_extract(r"\bcat\b cat and cat and dog")
        self.assertEqual(result, "1 matches: cat")

    def test_matches_keep_the_order_they_appeared_in(self):
        result = regex_extract(r"[a-z]+@[a-z]+ b@x a@y")
        self.assertEqual(result, "2 matches: b@x, a@y")

    def test_no_match_is_reported(self):
        self.assertEqual(regex_extract(r"\d+ no numbers here"), "No matches found.")

    def test_an_invalid_pattern_is_refused(self):
        self.assertTrue(regex_extract(r"(unclosed some text").startswith("Invalid pattern"))

    def test_the_text_is_required(self):
        self.assertIn("separated by a space", regex_extract(r"\d+"))

    def test_empty_input_is_refused(self):
        self.assertIn("No text given", regex_extract("   "))
        self.assertIn("No text given", regex_extract(None))

    def test_a_non_string_argument_is_refused(self):
        self.assertIn("Cannot search", regex_extract(42))

    def test_a_long_pattern_is_refused(self):
        self.assertIn("Pattern too long", regex_extract("a" * 201 + " text"))

    def test_long_input_is_refused(self):
        self.assertIn("Input too long", regex_extract("a " + "b" * 4001))

    def test_many_matches_are_capped(self):
        result = regex_extract(r"\d+ " + " ".join(str(n) for n in range(30)))
        self.assertTrue(result.startswith("30 matches: "))
        self.assertTrue(result.endswith("... and 10 more"))


if __name__ == "__main__":
    unittest.main()
