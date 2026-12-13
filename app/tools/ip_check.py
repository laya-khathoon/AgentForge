"""Nineteenth AgentForge tool: say whether a text is a valid IP address.

Argument is one IPv4 or IPv6 address. It answers with the normalised address,
the version, and whether the address is loopback, link-local, private,
multicast or public. Only `ipaddress` is used, nothing is looked up on the
network.
"""

from __future__ import annotations

import ipaddress

_MAX_CHARS = 100


def _labels(address) -> list[str]:
    """Return the plain words that describe the address."""
    labels = []
    if address.is_loopback:
        labels.append("loopback")
    if address.is_link_local:
        labels.append("link-local")
    if address.is_private and not address.is_loopback:
        labels.append("private")
    if address.is_multicast:
        labels.append("multicast")
    if address.is_global:
        labels.append("public")
    return labels


def ip_check(argument: str | None = None) -> str:
    """Return a description of the address in `argument` as text."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot check: give an IP address as text"
    if not argument or not argument.strip():
        return "Nothing to check. Give an address like: 192.168.1.1"
    text = argument.strip()
    if len(text) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    try:
        address = ipaddress.ip_address(text)
    except ValueError:
        return f"{text} is not a valid IPv4 or IPv6 address"
    labels = _labels(address)
    kind = ", ".join(labels) if labels else "not public"
    return (f"{address.compressed} is a valid IPv{address.version} address "
            f"({kind})")
