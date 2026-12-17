"""Basic results of the duration_format tool."""
import unittest

from app.tools.duration_format import duration_format


class DurationFormatTests(unittest.TestCase):
    def test_hours_minutes_and_seconds(self):
        self.assertEqual(duration_format("3725"), "Duration: 1h 2m 5s")

    def test_whole_minutes_leave_the_seconds_out(self):
        self.assertEqual(duration_format("600"), "Duration: 10m")

    def test_whole_hours_leave_the_minutes_out(self):
        self.assertEqual(duration_format("7200"), "Duration: 2h")

    def test_zero_seconds_is_still_a_duration(self):
        self.assertEqual(duration_format("0"), "Duration: 0s")

    def test_thousands_separators_are_allowed(self):
        self.assertEqual(duration_format("1,800"), "Duration: 30m")

    def test_surrounding_spaces_are_ignored(self):
        self.assertEqual(duration_format("  90  "), "Duration: 1m 30s")


if __name__ == "__main__":
    unittest.main()
