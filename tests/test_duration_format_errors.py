"""What duration_format refuses, and the plain message it gives instead."""
import unittest

from app.tools.duration_format import duration_format


class DurationFormatErrorTests(unittest.TestCase):
    def test_text_that_is_not_a_number_is_named(self):
        self.assertEqual(duration_format("soon"),
                         "Not a whole number of seconds: soon")

    def test_a_decimal_is_refused_rather_than_rounded(self):
        self.assertIn("Not a whole number of seconds", duration_format("1.5"))

    def test_a_negative_number_is_refused(self):
        self.assertEqual(duration_format("-5"),
                         "Give a number of seconds that is zero or more")

    def test_no_argument_asks_for_an_example(self):
        self.assertEqual(duration_format(None),
                         "No number given. Try something like: 3725")

    def test_more_than_a_billion_seconds_is_refused(self):
        self.assertEqual(duration_format("1000000001"),
                         "Too long (limit 1000000000 seconds)")

    def test_a_non_string_argument_is_refused(self):
        self.assertIn("Cannot read a duration", duration_format([1, 2]))


if __name__ == "__main__":
    unittest.main()
