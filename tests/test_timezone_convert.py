"""timezone_convert: offsets, day changes, now, and every refusal."""
from app.tools.registry import TOOLS, run_tool
from app.tools.timezone_convert import timezone_convert


def test_india_to_utc_names_both_offsets():
    assert timezone_convert("2026-12-19 21:57 in Asia/Kolkata to UTC") == (
        "2026-12-19 21:57 Asia/Kolkata is 2026-12-19 16:27 UTC, a Saturday. "
        "Asia/Kolkata is UTC+05:30, UTC is UTC+00:00"
    )


def test_winter_offsets_use_standard_time():
    message = timezone_convert("2026-12-19 23:30 in Asia/Kolkata to America/New_York")
    assert "2026-12-19 13:00 America/New_York" in message
    assert "America/New_York is UTC-05:00" in message


def test_summer_offsets_follow_daylight_saving():
    message = timezone_convert("2026-07-01 12:00 in UTC to America/New_York")
    assert "2026-07-01 08:00 America/New_York" in message
    assert "America/New_York is UTC-04:00" in message


def test_a_later_day_is_announced():
    message = timezone_convert("2026-12-19 22:00 in UTC to Asia/Kolkata")
    assert "2026-12-20 03:30 Asia/Kolkata (the next day)" in message


def test_an_earlier_day_is_announced():
    message = timezone_convert("2026-12-20 02:00 in Asia/Kolkata to UTC")
    assert "2026-12-19 20:30 UTC (the previous day)" in message


def test_bare_date_means_midnight_and_gmt_is_utc():
    assert timezone_convert("2026-12-19 in GMT to UTC").startswith(
        "2026-12-19 00:00 GMT is 2026-12-19 00:00 UTC"
    )


def test_now_is_accepted():
    message = timezone_convert("now in UTC to Asia/Kolkata")
    assert "UTC is 20" in message and "Asia/Kolkata is UTC+05:30" in message


def test_refusals_are_plain_sentences():
    assert timezone_convert(42) == (
        "Cannot convert times: give text like '2026-12-19 21:57 in Asia/Kolkata to UTC'"
    )
    assert timezone_convert("  ") == (
        "Nothing to convert. Give something like: 2026-12-19 21:57 in Asia/Kolkata to UTC"
    )
    assert timezone_convert("x" * 121) == "Input too long (limit 120 characters)"
    assert timezone_convert("2026-12-19 21:57 UTC") == (
        "Please use the form: 2026-12-19 21:57 in Asia/Kolkata to UTC"
    )
    assert timezone_convert("2026-12-19 21:57 to UTC") == (
        "Please name the starting zone: 2026-12-19 21:57 in Asia/Kolkata to UTC"
    )
    assert timezone_convert("2026-12-19 21:57 in Mars/Base to UTC") == (
        "Unknown time zone 'Mars/Base'. Use names like Asia/Kolkata or UTC"
    )
    assert timezone_convert("2026-12-19 21:57 in UTC to Mars/Base") == (
        "Unknown time zone 'Mars/Base'. Use names like America/New_York or UTC"
    )
    assert timezone_convert("tomorrow in UTC to UTC").startswith(
        "Give the moment as YYYY-MM-DD HH:MM"
    )


def test_tool_is_registered_and_runs_through_the_registry():
    assert "timezone_convert" in TOOLS
    assert run_tool("timezone_convert", "2026-12-19 00:00 in UTC to UTC").startswith(
        "2026-12-19 00:00 UTC is 2026-12-19 00:00 UTC"
    )
