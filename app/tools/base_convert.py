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
