"""Seventh AgentForge tool: percentage change between two numbers.

Argument format: `<old> to <new>`, for example `80 to 100`. Only float
parsing is used, nothing is evaluated.
"""

_MAX_CHARS = 100


def _parse_number(text):
    """Return a finite float for the text, or raise ValueError."""
    value = float(text.strip())
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError("not a finite number")
    return value


def _change(old, new):
    """Percentage change from old to new. The old value must not be zero."""
    return (new - old) / abs(old) * 100


def _format_number(value):
    """Show whole numbers without a trailing .0."""
    if value == int(value):
        return str(int(value))
    return f"{value:g}"
