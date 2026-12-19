"""dedupe_lines: order, trimming, counts and every refusal."""
from app.tools.dedupe_lines import dedupe_lines
from app.tools.registry import TOOLS, run_tool


def test_order_of_first_appearance_is_kept():
    assert dedupe_lines("pear\napple\npear\nfig") == (
        "Kept 3 of 4 lines (1 repeat dropped). Repeated: pear x2:\npear\napple\nfig"
    )


def test_repeats_are_listed_most_frequent_first():
    message = dedupe_lines("a\nb\nb\nb\nc\nc")
    assert message.startswith(
        "Kept 3 of 6 lines (3 repeats dropped). Repeated: b x3, c x2:"
    )


def test_blank_lines_are_ignored_and_lines_are_trimmed():
    assert dedupe_lines("  one  \n\n  two\n") == "All 2 lines are different:\none\ntwo"


def test_case_makes_two_different_lines():
    assert dedupe_lines("Tea\ntea") == "All 2 lines are different:\nTea\ntea"


def test_the_ten_name_listing_stops_with_a_count():
    text = "\n".join(f"item{n}\nitem{n}" for n in range(12))
    message = dedupe_lines(text)
    assert message.startswith("Kept 12 of 24 lines (12 repeats dropped). Repeated: ")
    assert ", and 2 more:" in message


def test_refusals_are_plain_sentences():
    assert dedupe_lines(7) == "Cannot drop repeats: give text with one item per line"
    assert dedupe_lines("  \n \n") == "Nothing given. Put one item on each line"
    assert dedupe_lines("x" * 20001) == "Input too long (limit 20000 characters)"
    assert dedupe_lines("\n".join(["a"] * 1001)) == "Too many lines (limit 1000)"


def test_tool_is_registered_and_runs_through_the_registry():
    assert "dedupe_lines" in TOOLS
    assert run_tool("dedupe_lines", "a\na") == (
        "Kept 1 of 2 lines (1 repeat dropped). Repeated: a x2:\na"
    )
