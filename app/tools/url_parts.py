"""Sixteenth AgentForge tool: the parts of a web address.

Argument format: a full URL, for example `https://example.com/page?x=1`.
Only `urllib.parse` is used: the tool reads the address as text and never
opens a connection, so nothing is fetched and nothing is evaluated.
"""
from urllib.parse import parse_qsl, urlsplit

_MAX_CHARS = 500


def url_parts(argument=None):
    """Return the scheme, host, port, path, query keys and fragment of a URL."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot read that: give a URL like https://example.com/page"
    if not argument or not argument.strip():
        return ("Nothing to read. Give a full URL, for example: "
                "https://example.com/page?x=1")
    text = argument.strip()
    if len(text) > _MAX_CHARS:
        return f"URL too long (limit {_MAX_CHARS} characters)"
    if " " in text:
        return "A URL cannot contain spaces. Copy the address without any."
    parts = urlsplit(text)
    if not parts.scheme or not parts.netloc:
        return ("That is not a full URL. Include http:// or https://, "
                "for example: https://example.com/page?x=1")
    try:
        port = parts.port
    except ValueError:
        return "That URL has a port that is not a number."
    lines = [f"Scheme: {parts.scheme}", f"Host: {parts.hostname or ''}"]
    if port is not None:
        lines.append(f"Port: {port}")
    lines.append(f"Path: {parts.path or '/'}")
    keys = list(dict.fromkeys(key for key, _ in parse_qsl(parts.query,
                                                         keep_blank_values=True)))
    lines.append("Query keys: " + (", ".join(keys) if keys else "none"))
    lines.append("Fragment: " + (parts.fragment or "none"))
    return "\n".join(lines)
