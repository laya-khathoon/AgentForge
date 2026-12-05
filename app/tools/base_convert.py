"""Twelfth AgentForge tool: convert a whole number between number bases.

Argument format: `<number> to <base>`, for example `255 to hex` or
`0b1010 to decimal`. The number may start with 0b, 0o or 0x, otherwise it is
read as decimal. Only int() with an explicit base is used, nothing is evaluated.
"""

_MAX_CHARS = 100
_MAX_DIGITS = 40

_BASES = {
    "binary": 2, "bin": 2,
    "octal": 8, "oct": 8,
    "decimal": 10, "dec": 10,
    "hexadecimal": 16, "hex": 16,
}
_PREFIXES = {"0b": 2, "0o": 8, "0x": 16}


def _read_number(text):
    """Return (value, base) for text like 255, 0xff, 0b101 or 0o17."""
    text = text.strip().lower()
    sign = 1
    if text.startswith("-"):
        sign, text = -1, text[1:]
    base = 10
    if text[:2] in _PREFIXES:
        base, text = _PREFIXES[text[:2]], text[2:]
    if not text or len(text) > _MAX_DIGITS:
        raise ValueError("bad length")
    return sign * int(text, base), base


def _write_number(value, base):
    """Write a whole number in base 2, 8, 10 or 16 with its usual prefix."""
    if base == 2:
        return format(value, "#b")
    if base == 8:
        return format(value, "#o")
    if base == 16:
        return format(value, "#x")
    return str(value)


def base_convert(argument=None):
    """Convert a whole number to another base, like `255 to hex`."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot convert: give text like '255 to hex'"
    if not argument or not argument.strip():
        return "Nothing to convert. Try something like: 255 to hex"
    if len(argument) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    parts = argument.lower().split(" to ")
    if len(parts) != 2:
        return "Please use the form: 255 to hex"
    target = _BASES.get(parts[1].strip())
    if target is None:
        return "Unknown base. Use binary, octal, decimal or hex"
    try:
        value, _ = _read_number(parts[0])
    except ValueError:
        return "The number must be a whole number, like 255, 0xff or 0b1010"
    return f"{parts[0].strip()} is {_write_number(value, target)} in base {target}"
