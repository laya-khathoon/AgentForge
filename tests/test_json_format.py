"""json_format: layout, minify, shape labels and every refusal."""
from app.tools.json_format import json_format
from app.tools.registry import TOOLS, run_tool


def test_pretty_print_uses_two_spaces():
    assert json_format('{"a":1,"b":[2,3]}') == (
        'Pretty-printed JSON (39 characters, an object with 2 keys):\n'
        '{\n  "a": 1,\n  "b": [\n    2,\n    3\n  ]\n}'
    )


def test_minify_squeezes_onto_one_line():
    assert json_format('minify { "a" : 1 , "b" : [ 2 ] }') == (
        'Minified JSON (15 characters, an object with 2 keys):\n{"a":1,"b":[2]}'
    )


def test_shape_is_named_for_every_top_level_kind():
    assert "a list of 3 items" in json_format("[1, 2, 3]")
    assert "a list of 1 item" in json_format("[1]")
    assert "an object with 1 key" in json_format('{"a": 1}')
    assert "a string" in json_format('"hello"')
    assert "a number" in json_format("42")
    assert "true" in json_format("true")
    assert "null" in json_format("null")


def test_invalid_json_reports_the_position():
    message = json_format('{"a": }')
    assert message.startswith("That is not valid JSON: ")
    assert "line 1, column 7" in message


def test_refusals_are_plain_sentences():
    assert json_format(42) == "Cannot format JSON: paste the JSON text"
    assert json_format("   ") == 'No JSON given. Try something like: {"a": 1}'
    assert json_format("minify   ") == 'Nothing to minify. Try: minify { "a": 1 }'
    assert json_format("x" * 20001) == "Input too long (limit 20000 characters)"


def test_long_output_is_cut_at_the_limit():
    big = "[" + ", ".join(str(n) for n in range(3000)) + "]"
    message = json_format(big)
    assert "... (cut at the output limit)" in message
    assert len(message.split("\n", 1)[1]) < 4100


def test_tool_is_registered_and_runs_through_the_registry():
    assert "json_format" in TOOLS
    assert run_tool("json_format", 'minify [1, 2]') == (
        'Minified JSON (5 characters, a list of 2 items):\n[1,2]'
    )
