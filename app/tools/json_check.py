"""Thirteenth AgentForge tool: check whether text is valid JSON.

Argument format: a JSON text, for example `{"name": "Ada"}`. Only
`json.loads` is used, nothing is evaluated.
"""

from __future__ import annotations
import json

_MAX_CHARS = 2000
_MAX_KEYS_SHOWN = 10


def _reject_constant(name: str) -> None:
    """Python accepts NaN and Infinity, but they are not valid JSON."""
    raise ValueError(f"{name} is not allowed in JSON")


def json_check(argument: str | None = None) -> str:
    """Say whether the text is valid JSON and what kind of value it holds."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot check: give JSON as text, for example {\"a\": 1}"
    if not argument or not argument.strip():
        return "No JSON given. Try something like: {\"a\": 1}"
    if len(argument) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    try:
        value = json.loads(argument, parse_constant=_reject_constant)
    except ValueError as exc:
        return f"Invalid JSON: {exc}"
    return f"Valid JSON: {_describe(value)}"


def _describe(value: object) -> str:
    """Kind of value, plus a short detail for arrays and objects."""
    kind = _kind(value)
    if kind == "array":
        return f"array of {len(value)} {'item' if len(value) == 1 else 'items'}"
    if kind == "object":
        keys = list(value)
        shown = ", ".join(keys[:_MAX_KEYS_SHOWN])
        more = len(keys) - _MAX_KEYS_SHOWN
        if more > 0:
            shown += f" and {more} more"
        if not keys:
            return "object with no keys"
        return f"object with keys: {shown}"
    return kind


def _kind(value: object) -> str:
    """Name the JSON type of a parsed value."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    return "object"
