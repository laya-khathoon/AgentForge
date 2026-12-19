"""weekday_of_date: weekdays, ISO weeks, year ends and every refusal."""
from app.tools.registry import TOOLS, run_tool
from app.tools.weekday_of_date import weekday_of_date


def test_a_known_date_names_its_weekday_and_position():
    assert weekday_of_date("2026-12-19") == (
        "2026-12-19 is a Saturday: day 353 of 2026, week 51 of 2026, "
        "and 12 days left in the year. The next day is a Sunday"
    )


def test_the_first_day_of_a_year():
    assert weekday_of_date("2026-01-01") == (
        "2026-01-01 is a Thursday: day 1 of 2026, week 1 of 2026, "
        "and 364 days left in the year. The next day is a Friday"
    )


def test_the_last_day_of_a_year_has_no_days_left():
    message = weekday_of_date("2026-12-31")
    assert "week 53 of 2026" in message
    assert "0 days left in the year" in message
    assert "The next day is a Friday" in message


def test_a_leap_year_has_366_days():
    assert "day 366 of 2028" in weekday_of_date("2028-12-31")


def test_a_single_day_left_is_written_in_the_singular():
    assert "and 1 day left in the year" in weekday_of_date("2026-12-30")


def test_today_is_accepted_and_matches_the_system_date():
    from datetime import date
    today = date.today().isoformat()
    assert weekday_of_date("today").startswith(f"{today} is a ")


def test_refusals_are_plain_sentences():
    assert weekday_of_date(20261219) == "Cannot read a date: give one like 2026-12-19"
    assert weekday_of_date("  ") == "No date given. Try something like: 2026-12-19"
    assert weekday_of_date("d" * 41) == "Input too long (limit 40 characters)"
    assert weekday_of_date("19-12-2026") == (
        "Give the date as YYYY-MM-DD, for example 2026-12-19, or say today"
    )
    assert weekday_of_date("2026-02-30") == (
        "Give the date as YYYY-MM-DD, for example 2026-12-19, or say today"
    )


def test_tool_is_registered_and_runs_through_the_registry():
    assert "weekday_of_date" in TOOLS
    assert run_tool("weekday_of_date", "2000-01-01").startswith("2000-01-01 is a Saturday")
