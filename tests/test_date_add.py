"""Offline tests for the date_add tool."""
import unittest

from app.tools.date_add import date_add


class DateAddTests(unittest.TestCase):
    def test_adding_days_crosses_a_year(self):
        self.assertEqual(
            date_add("2026-12-13 plus 30"),
            "2026-12-13 plus 30 days is 2027-01-12, a Tuesday",
        )

    def test_subtracting_days_goes_backwards(self):
        self.assertEqual(
            date_add("2026-12-13 minus 30"),
            "2026-12-13 minus 30 days is 2026-11-13, a Friday",
        )

    def test_one_day_is_singular(self):
        self.assertEqual(
            date_add("2026-01-01 plus 1"),
            "2026-01-01 plus 1 day is 2026-01-02, a Friday",
        )

    def test_zero_days_keeps_the_date(self):
        self.assertIn("is 2026-01-01", date_add("2026-01-01 plus 0"))

    def test_leap_day_is_handled(self):
        self.assertIn("2028-02-29", date_add("2028-02-28 plus 1"))

    def test_upper_case_operator_is_accepted(self):
        self.assertIn("2027-01-12", date_add("2026-12-13 PLUS 30"))

    def test_the_word_days_after_the_number_is_ignored(self):
        self.assertIn("2027-01-12", date_add("2026-12-13 plus 30 days"))

    def test_missing_operator_asks_for_the_form(self):
        self.assertEqual(date_add("2026-12-13 30"), "Please use the form: 2026-12-13 plus 30")

    def test_impossible_date_is_refused(self):
        self.assertIn("real calendar dates", date_add("2026-02-30 plus 1"))

    def test_non_number_of_days_is_refused(self):
        self.assertIn("whole number", date_add("2026-12-13 plus soon"))

    def test_negative_day_count_is_refused(self):
        self.assertIn("without a sign", date_add("2026-12-13 plus -5"))

    def test_huge_day_count_is_refused(self):
        self.assertIn("limit", date_add("2026-12-13 plus 40000"))

    def test_empty_input_is_explained(self):
        self.assertIn("Nothing to add", date_add(""))
        self.assertIn("Nothing to add", date_add(None))

    def test_non_text_is_refused(self):
        self.assertIn("give text", date_add(42))

    def test_long_input_is_refused(self):
        self.assertIn("too long", date_add("2026-12-13 plus " + "1" * 120))


if __name__ == "__main__":
    unittest.main()
