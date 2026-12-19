"""Thirtieth AgentForge tool: convert a colour and say which text reads on it.

Argument format: a hex colour such as `#1f6feb`, `1f6feb` or `#fff`, or
`rgb(31, 111, 235)`. The answer gives the other form, the HSL values, and the
WCAG contrast of white and of black text so a page's text colour is a decision
rather than a guess.
"""

from __future__ import annotations

import re

_HEX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_RGB = re.compile(r"^rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)$")
_AA_NORMAL = 4.5


def _luminance(colour: tuple[int, int, int]) -> float:
    """Return WCAG relative luminance, 0 for black and 1 for white."""
    def channel(value: int) -> float:
        part = value / 255
        return part / 12.92 if part <= 0.03928 else ((part + 0.055) / 1.055) ** 2.4

    red, green, blue = (channel(value) for value in colour)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def _contrast(first: tuple[int, int, int], second: tuple[int, int, int]) -> float:
    """Return the WCAG contrast ratio between two colours."""
    high, low = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def _hsl(colour: tuple[int, int, int]) -> tuple[int, int, int]:
    """Return hue in degrees, saturation and lightness as percentages."""
    red, green, blue = (value / 255 for value in colour)
    high, low = max(red, green, blue), min(red, green, blue)
    lightness = (high + low) / 2
    if high == low:
        return 0, 0, round(lightness * 100)
    delta = high - low
    saturation = delta / (2 - high - low) if lightness > 0.5 else delta / (high + low)
    if high == red:
        hue = ((green - blue) / delta) % 6
    elif high == green:
        hue = (blue - red) / delta + 2
    else:
        hue = (red - green) / delta + 4
    return round(hue * 60), round(saturation * 100), round(lightness * 100)


def _read(argument: str):
    """Return the colour as red, green and blue, or a sentence explaining why not."""
    text = argument.strip()
    match = _HEX.match(text)
    if match:
        digits = match.group(1)
        if len(digits) == 3:
            digits = "".join(letter * 2 for letter in digits)
        return tuple(int(digits[index:index + 2], 16) for index in (0, 2, 4))
    match = _RGB.match(text.lower())
    if match:
        values = tuple(int(part) for part in match.groups())
        if any(value > 255 for value in values):
            return "RGB values run from 0 to 255"
        return values
    return "Give a colour as #1f6feb, 1f6feb, #fff or rgb(31, 111, 235)"


def color_convert(argument: str | None = None) -> str:
    """Return both colour forms, the HSL values and the text contrast."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot convert a colour: give one like #1f6feb or rgb(31, 111, 235)"
    if not argument or not argument.strip():
        return "No colour given. Try something like: #1f6feb"
    if len(argument) > 40:
        return "Input too long (limit 40 characters)"
    colour = _read(argument)
    if isinstance(colour, str):
        return colour
    red, green, blue = colour
    hue, saturation, lightness = _hsl(colour)
    on_white = _contrast(colour, (255, 255, 255))
    on_black = _contrast(colour, (0, 0, 0))
    better, ratio, worse, other = (
        ("White", on_white, on_black, "black") if on_white >= on_black
        else ("Black", on_black, on_white, "white")
    )
    verdict = (f"passes the {_AA_NORMAL}:1 AA level for normal text"
               if ratio >= _AA_NORMAL else f"is below the {_AA_NORMAL}:1 AA level for normal text")
    return (f"#{red:02X}{green:02X}{blue:02X} is rgb({red}, {green}, {blue}), "
            f"hsl({hue}, {saturation}%, {lightness}%). "
            f"{better} text reads better on it: {ratio:.1f}:1, which {verdict} "
            f"({other} would give {worse:.1f}:1)")
