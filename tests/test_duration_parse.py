"""duration_parse: written durations in, seconds out, and the refusals."""
from app.tools.duration_parse import duration_parse


def test_hours_and_minutes():
    assert duration_parse("1h30m") == "1h 30m is 5400 seconds"


def test_days_and_hours():
    assert duration_parse("2d 4h") == "2d 4h is 187200 seconds"


def test_seconds_alone():
    assert duration_parse("45s") == "45s is 45 seconds"


def test_a_zero_duration_says_so():
    assert duration_parse("0s") == "That duration is zero seconds"


def test_a_repeated_unit_is_refused():
    assert duration_parse("1h 1h") == (
        "A unit appears twice; write each unit once, like 1h30m"
    )


def test_a_bare_number_points_at_the_other_tool():
    assert duration_parse("120") == (
        "That is already a number of seconds. Write units instead, for example 1h30m"
    )


def test_a_bad_unit_is_named():
    assert duration_parse("10x") == (
        "Could not read '10x'; the units are d, h, m and s"
    )


def test_words_without_units_ask_for_a_duration():
    assert duration_parse("soon") == "No duration found in 'soon'; write it like 1h30m"


def test_no_argument_asks_for_a_duration():
    assert duration_parse("") == "No duration given. Try something like: 1h30m"


def test_a_non_string_argument_is_refused():
    assert duration_parse(90) == "Cannot read a duration: write it like 1h30m"


def test_units_may_be_written_in_any_order():
    assert duration_parse("30m1h") == "1h 30m is 5400 seconds"


def test_capitals_are_accepted():
    assert duration_parse("1H30M") == "1h 30m is 5400 seconds"
