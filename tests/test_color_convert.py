"""color_convert: both directions, contrast verdicts and every refusal."""
from app.tools.color_convert import color_convert
from app.tools.registry import TOOLS, run_tool


def test_hex_answers_with_rgb_hsl_and_contrast():
    assert color_convert("#1f6feb") == (
        "#1F6FEB is rgb(31, 111, 235), hsl(216, 84%, 52%). "
        "White text reads better on it: 4.6:1; black would give 4.5:1. "
        "AA for normal text needs 4.5:1"
    )


def test_short_hex_is_expanded():
    assert color_convert("#fff") == (
        "#FFFFFF is rgb(255, 255, 255), hsl(0, 0%, 100%). "
        "Black text reads better on it: 21.0:1; white would give 1.0:1. "
        "AA for normal text needs 4.5:1"
    )


def test_rgb_input_and_a_colour_that_fails_aa():
    assert color_convert("rgb(255, 0, 0)") == (
        "#FF0000 is rgb(255, 0, 0), hsl(0, 100%, 50%). "
        "Black text reads better on it: 5.3:1; white would give 4.0:1. "
        "AA for normal text needs 4.5:1"
    )


def test_a_light_colour_prefers_black_text():
    assert "Black text reads better on it" in color_convert("ffd166")
    assert "White text reads better on it" in color_convert("111827")


def test_the_aa_target_is_named_for_a_mid_grey():
    message = color_convert("#767676")
    assert "Black text reads better on it: 4.6:1; white would give 4.5:1" in message
    assert "AA for normal text needs 4.5:1" in message


def test_refusals_are_plain_sentences():
    assert color_convert(42) == (
        "Cannot convert a colour: give one like #1f6feb or rgb(31, 111, 235)"
    )
    assert color_convert("   ") == "No colour given. Try something like: #1f6feb"
    assert color_convert("x" * 41) == "Input too long (limit 40 characters)"
    assert color_convert("teal") == (
        "Give a colour as #1f6feb, 1f6feb, #fff or rgb(31, 111, 235)"
    )
    assert color_convert("rgb(300, 0, 0)") == "RGB values run from 0 to 255"
    assert color_convert("#12345") == (
        "Give a colour as #1f6feb, 1f6feb, #fff or rgb(31, 111, 235)"
    )


def test_tool_is_registered_and_runs_through_the_registry():
    assert "color_convert" in TOOLS
    assert run_tool("color_convert", "#000").startswith("#000000 is rgb(0, 0, 0)")
