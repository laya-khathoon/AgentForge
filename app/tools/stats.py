"""Eleventh AgentForge tool: simple statistics for a list of numbers.

Argument format: numbers separated by commas or spaces, for example
`4, 8, 15, 16`. Only float parsing is used, nothing is evaluated.
"""

_MAX_CHARS = 500
_MAX_NUMBERS = 100


def _parse_numbers(text):
    """Return a list of finite floats from comma or space separated text."""
    values = []
    for piece in text.replace(",", " ").split():
        value = float(piece)
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError("not a finite number")
        values.append(value)
    return values
