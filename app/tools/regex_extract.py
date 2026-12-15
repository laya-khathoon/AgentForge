r"""Twenty-third AgentForge tool: find every match of a pattern in a text.

Argument format: the pattern first, then a space, then the text, for example
`\d{4}-\d{2}-\d{2} paid on 2026-12-15`. The pattern cannot contain a space.

Only a small pattern language is supported, and it is matched in bounded time:
characters, the escapes `\d \D \w \W \s \S \n \t \r`, character classes such
as `[a-z0-9_]` and `[^abc]`, `.`, the anchors `^` and `$`, and one quantifier
per piece (`*`, `+`, `?`, `{2}`, `{2,}`, `{2,5}`). Groups and alternation are
refused on purpose: without them a pattern cannot send the matcher into
runaway backtracking. Matching walks the text once and keeps a set of reachable
positions instead of backtracking, and a step budget stops anything still
expensive. Nothing is fetched and nothing is written.
"""

from __future__ import annotations

_MAX_PATTERN_CHARS = 200
_MAX_INPUT_CHARS = 4000
_MAX_TOKENS = 40
_MAX_REPEAT = 20
_MAX_SHOWN = 20
_MAX_STEPS = 400000

_DIGITS = "0123456789"
_WORD = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
_SPACE = " \t\n\r\f\v"
_CONTROL = {"n": "\n", "r": "\r", "t": "\t"}
_LITERAL_ESCAPES = ".*+?()[]{}|^$\\-"


class _Unsupported(ValueError):
    """The pattern uses something this tool deliberately does not support."""


class _TooExpensive(Exception):
    """The step budget ran out while matching."""


def _escape_matcher(escape: str):
    if escape == "d":
        return lambda ch: ch in _DIGITS
    if escape == "D":
        return lambda ch: ch not in _DIGITS
    if escape == "w":
        return lambda ch: ch in _WORD
    if escape == "W":
        return lambda ch: ch not in _WORD
    if escape == "s":
        return lambda ch: ch in _SPACE
    if escape == "S":
        return lambda ch: ch not in _SPACE
    if escape in _CONTROL:
        return lambda ch, literal=_CONTROL[escape]: ch == literal
    if escape in _LITERAL_ESCAPES:
        return lambda ch, literal=escape: ch == literal
    raise _Unsupported(f"unknown escape \\{escape}")


def _read_class(pattern: str, start: int):
    """Read a [...] class at `start`; return its matcher and the next index."""
    index = start + 1
    negated = index < len(pattern) and pattern[index] == "^"
    if negated:
        index += 1
    singles: set[str] = set()
    ranges: list[tuple[str, str]] = []
    closed = False
    while index < len(pattern):
        char = pattern[index]
        if char == "]" and (singles or ranges):
            closed = True
            index += 1
            break
        if char == "\\":
            index += 1
            if index >= len(pattern):
                raise _Unsupported("a class ends with a backslash")
            escape = pattern[index]
            if escape == "d":
                singles.update(_DIGITS)
            elif escape == "w":
                singles.update(_WORD)
            elif escape == "s":
                singles.update(_SPACE)
            elif escape in _CONTROL:
                singles.add(_CONTROL[escape])
            elif escape in _LITERAL_ESCAPES:
                singles.add(escape)
            else:
                raise _Unsupported(f"unknown escape \\{escape} in a class")
            index += 1
            continue
        if index + 2 < len(pattern) and pattern[index + 1] == "-" and pattern[index + 2] != "]":
            low, high = char, pattern[index + 2]
            if ord(low) > ord(high):
                raise _Unsupported("a class range runs backwards")
            ranges.append((low, high))
            index += 3
            continue
        singles.add(char)
        index += 1
    if not closed:
        raise _Unsupported("a class is missing its closing ]")

    def match(char: str) -> bool:
        inside = char in singles or any(low <= char <= high for low, high in ranges)
        return not inside if negated else inside

    return match, index


def _read_quantifier(pattern: str, index: int):
    """Read the quantifier after a piece; return (min, max, next index)."""
    if index >= len(pattern):
        return 1, 1, index
    char = pattern[index]
    if char == "*":
        return 0, _MAX_REPEAT, index + 1
    if char == "+":
        return 1, _MAX_REPEAT, index + 1
    if char == "?":
        return 0, 1, index + 1
    if char != "{":
        return 1, 1, index
    close = pattern.find("}", index)
    if close < 0:
        raise _Unsupported("a repetition is missing its closing }")
    body = pattern[index + 1:close]
    if "," in body:
        low_text, high_text = body.split(",", 1)
        low = int(low_text) if low_text else 0
        high = int(high_text) if high_text else _MAX_REPEAT
    else:
        low = high = int(body)
    if low < 0 or high < low:
        raise _Unsupported("a repetition range is backwards")
    if high > _MAX_REPEAT:
        raise _Unsupported(f"a repetition above {_MAX_REPEAT} is not supported")
    return low, high, close + 1


def _parse(pattern: str):
    """Turn the pattern into (anchored start, anchored end, pieces)."""
    if not pattern:
        raise _Unsupported("the pattern is empty")
    pieces = []
    index = 0
    length = len(pattern)
    anchored_start = False
    anchored_end = False
    if pattern.startswith("^"):
        anchored_start = True
        index = 1
    while index < length:
        char = pattern[index]
        if char == "$" and index == length - 1:
            anchored_end = True
            index += 1
            continue
        if char == "^":
            raise _Unsupported("^ only works at the start of a pattern")
        if char == "$":
            raise _Unsupported("$ only works at the end of a pattern")
        if char in "()|":
            raise _Unsupported("groups and alternation are not supported")
        if char == "[":
            matcher, index = _read_class(pattern, index)
        elif char == "\\":
            if index + 1 >= length:
                raise _Unsupported("the pattern ends with a backslash")
            matcher = _escape_matcher(pattern[index + 1])
            index += 2
        elif char == ".":
            matcher = lambda ch: ch != "\n"
            index += 1
        else:
            matcher = lambda ch, literal=char: ch == literal
            index += 1
        low, high, index = _read_quantifier(pattern, index)
        if index < length and pattern[index] in "*+?{":
            raise _Unsupported("a piece has more than one quantifier")
        pieces.append((matcher, low, high))
        if len(pieces) > _MAX_TOKENS:
            raise _Unsupported(f"a pattern may have at most {_MAX_TOKENS} pieces")
    if not pieces:
        raise _Unsupported("the pattern is empty")
    return anchored_start, anchored_end, pieces


def _ends(text: str, pieces, start: int, budget: list[int]):
    """Reachable end positions after matching every piece, or None."""
    reachable = [start]
    for matcher, low, high in pieces:
        following: set[int] = set()
        for position in reachable:
            run = 0
            while position + run < len(text) and run < high and matcher(text[position + run]):
                run += 1
                budget[0] -= 1
                if budget[0] <= 0:
                    raise _TooExpensive
            if run >= low:
                following.update(range(position + low, position + run + 1))
        if not following:
            return None
        reachable = sorted(following)
    return reachable


def _unique(values) -> list[str]:
    """Keep the first sighting of each match, in the order they appeared."""
    seen = set()
    kept = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        kept.append(value)
    return kept


def regex_extract(argument: str | None = None) -> str:
    """List the text each match of a pattern covers, once, in order."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot search: give a pattern and some text"
    if not argument or not argument.strip():
        return "No text given. Give a pattern and the text to search."
    parts = argument.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        return "Give a pattern and then the text to search, separated by a space."
    pattern, text = parts[0], parts[1].strip()
    if len(pattern) > _MAX_PATTERN_CHARS:
        return f"Pattern too long (limit {_MAX_PATTERN_CHARS} characters)"
    if len(text) > _MAX_INPUT_CHARS:
        return f"Input too long (limit {_MAX_INPUT_CHARS} characters)"
    try:
        anchored_start, anchored_end, pieces = _parse(pattern)
    except _Unsupported as exc:
        return f"Unsupported pattern: {exc}"
    budget = [_MAX_STEPS]
    found: list[str] = []
    position = 0
    try:
        while position <= len(text):
            ends = _ends(text, pieces, position, budget)
            if ends is not None:
                if anchored_end:
                    ends = [end for end in ends if end == len(text)]
                if ends:
                    end = max(ends)
                    found.append(text[position:end])
                    if end > position:
                        position = end
                        continue
            if anchored_start:
                break
            position += 1
    except _TooExpensive:
        return "Pattern too expensive for this text. Use a simpler pattern."
    matches = _unique(found)
    if not matches:
        return "No matches found."
    shown = ", ".join(matches[:_MAX_SHOWN])
    hidden = len(matches) - _MAX_SHOWN
    if hidden > 0:
        shown = f"{shown} ... and {hidden} more"
    return f"{len(matches)} matches: {shown}"
