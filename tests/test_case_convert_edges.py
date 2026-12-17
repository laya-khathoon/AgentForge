"""Edge cases for case_convert: punctuation, digits, accents and long text."""
import unittest

from app.tools.case_convert import case_convert


class CaseConvertEdgeTests(unittest.TestCase):
    def test_runs_of_punctuation_become_one_separator(self):
        self.assertEqual(case_convert("snake: a  b -- c__d"),
                         "snake: a_b_c_d")

    def test_digits_are_kept(self):
        self.assertEqual(case_convert("kebab: Top 10 Tips for 2026"),
                         "kebab: top-10-tips-for-2026")

    def test_accents_are_folded_to_plain_letters(self):
        self.assertEqual(case_convert("snake: Café Résumé"),
                         "snake: cafe_resume")

    def test_a_word_that_is_already_one_word_stays_put(self):
        self.assertEqual(case_convert("camel: hello"), "camel: hello")

    def test_text_at_the_length_limit_is_still_converted(self):
        text = "a" * 180
        result = case_convert(f"snake: {text}")
        self.assertEqual(result, f"snake: {text}")


if __name__ == "__main__":
    unittest.main()
