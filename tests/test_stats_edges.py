"""Edge cases for the stats tool: single values, negatives and bad numbers."""
from app.tools.stats import stats


def test_four_numbers_report_every_figure():
    assert stats("1, 2, 3, 4") == "count 4, sum 10, mean 2.5, median 2.5, min 1, max 4"


def test_one_number_is_its_own_mean_and_median():
    assert stats("5") == "count 1, sum 5, mean 5, median 5, min 5, max 5"


def test_negative_numbers_are_averaged_correctly():
    assert stats("-3 -1") == "count 2, sum -4, mean -2, median -2, min -3, max -1"


def test_nan_is_refused():
    expected = "All values must be ordinary numbers, for example: 4, 8, 15, 16"
    assert stats("1, nan") == expected


def test_infinity_is_refused():
    expected = "All values must be ordinary numbers, for example: 4, 8, 15, 16"
    assert stats("inf") == expected


def test_more_than_a_hundred_numbers_is_refused():
    assert stats(" ".join(["1"] * 101)) == "Too many numbers (limit 100)"


def test_non_text_input_is_refused():
    assert stats(12) == "Cannot compute: give text like '4, 8, 15, 16'"
