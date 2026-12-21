"""cron_explain: the daily shortcut, the five field readings and the refusals."""
from app.tools.cron_explain import cron_explain


def test_a_plain_daily_line_is_read_as_a_time():
    assert cron_explain("30 3 * * *") == "Every day at 03:30"


def test_a_weekday_line_names_the_weekday():
    assert cron_explain("30 3 * * 1") == (
        "This cron line runs: minute 30; hour 3; every day of the month; "
        "every month; Monday"
    )


def test_a_weekday_range_is_read_as_a_range():
    assert cron_explain("0 9 * * 1-5") == (
        "This cron line runs: minute 0; hour 9; every day of the month; "
        "every month; weekdays Monday to Friday"
    )


def test_a_step_is_read_as_a_step():
    assert cron_explain("*/15 * * * *") == (
        "This cron line runs: every 15 minutes; every hour; "
        "every day of the month; every month; every day of the week"
    )


def test_a_month_number_becomes_a_month_name():
    assert "June" in cron_explain("0 6 * 6 0")


def test_a_list_is_read_item_by_item():
    assert "Monday and Friday" in cron_explain("0 8 * * 1,5")


def test_sunday_may_be_written_as_seven():
    assert "Sunday" in cron_explain("0 8 * * 7")


def test_the_wrong_field_count_is_counted():
    assert cron_explain("30 3 * *") == (
        "A cron line has five fields, and this one has 4; for example 30 3 * * 1"
    )


def test_no_argument_asks_for_a_line():
    assert cron_explain("") == "No cron line given. Try something like: 30 3 * * 1"


def test_a_non_string_argument_is_refused():
    assert cron_explain(30) == "Cannot read a cron line: give the five fields as text"
