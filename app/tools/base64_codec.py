"""Twenty-fourth AgentForge tool: encode text to base64 or decode it back.

Argument format: the direction first, then the text, for example
`encode hello` or `decode aGVsbG8=`. Only the standard library is used and
nothing leaves the machine.
"""

from __future__ import annotations
import base64
import binascii

_MAX_CHARS = 20000


def base64_codec(argument: str | None = None) -> str:
    """Encode text to base64, or decode base64 back to text."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot convert: give 'encode' or 'decode' and then the text"
    if not argument or not argument.strip():
        return "No text given. Try: encode hello, or: decode aGVsbG8="
    parts = argument.strip().split(maxsplit=1)
    direction = parts[0].lower()
    if direction not in ("encode", "decode"):
        return "Start with 'encode' or 'decode', then the text."
    if len(parts) < 2 or not parts[1].strip():
        return "Give the text after 'encode' or 'decode'."
    text = parts[1]
    if len(text) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    if direction == "encode":
        encoded = base64.b64encode(text.encode("utf-8")).decode("ascii")
        return f"Base64: {encoded}"
    try:
        raw = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError):
        return "That is not valid base64."
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError:
        return f"Decoded {len(raw)} bytes, which are not text: {raw.hex()}"
    return f"Text: {decoded}"
