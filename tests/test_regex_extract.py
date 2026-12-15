"""Results of the regex_extract tool."""
import unittest

from app.tools.regex_extract import regex_extract


class RegexExtractTests(unittest.TestCase):
    def test_finds_every_date(self):
        result = regex_extract(r"\d{4}-\d{2}-\d{2} paid on 2026-12-15 and 2027-01-02")
        self.assertEqual(result, "2 matches: 2026-12-15, 2027-01-02")

    def test_a_repeated_match_is_listed_once(self):
        self.assertEqual(regex_extract("cat cat and dog"), "1 matches: cat")

    def test_matches_keep_the_order_they_appeared_in(self):
        self.assertEqual(regex_extract(r"[a-z]+@[a-z]+ b@x a@y"), "2 matches: b@x, a@y")

    def test_no_match_is_reported(self):
        self.assertEqual(regex_extract(r"\d+ no numbers here"), "No matches found.")

    def test_anchors_hold_the_match_to_the_whole_text(self):
        self.assertEqual(regex_extract(r"^\d+$ 12345"), "1 matches: 12345")
        self.assertEqual(regex_extract(r"^\d+$ 12345x"), "No matches found.")

    def test_classes_take_ranges_and_negation(self):
        self.assertEqual(regex_extract(r"[^0-9]+ ab12cd345"), "2 matches: ab, cd")
        self.assertEqual(regex_extract(r"[a-z0-9_]+ x-9_a"), "2 matches: x, 9_a")

    def test_groups_and_alternation_are_refused(self):
        for pattern in ["(ab)+", "cat|dog", "(a+)+"]:
            with self.subTest(pattern=pattern):
                self.assertTrue(regex_extract(pattern + " text").startswith("Unsupported pattern"))

    def test_a_repetition_above_the_cap_is_refused(self):
        self.assertTrue(regex_extract("a{25} aaaa").startswith("Unsupported pattern"))

    def test_an_invalid_pattern_is_refused(self):
        self.assertTrue(regex_extract("[unclosed text").startswith("Unsupported pattern"))
        self.assertTrue(regex_extract("a{2 text").startswith("Unsupported pattern"))

    def test_the_text_is_required(self):
        self.assertIn("separated by a space", regex_extract(r"\d+"))
        self.assertIn("No text given", regex_extract("   "))
        self.assertIn("No text given", regex_extract(None))
        self.assertIn("Cannot search", regex_extract(42))
        self.assertIn("Pattern too long", regex_extract("a" * 201 + " text"))
        self.assertIn("Input too long", regex_extract("a " + "b" * 4001))

    def test_many_matches_are_capped(self):
        result = regex_extract(r"\d+ " + " ".join(str(n) for n in range(25)))
        self.assertTrue(result.startswith("25 matches: "))
        self.assertTrue(result.endswith("... and 5 more"))


if __name__ == "__main__":
    unittest.main()
