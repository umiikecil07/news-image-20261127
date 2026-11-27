"""Small drawing helpers for the front page.

Only Pillow and the standard library. Fonts are loaded from the
``fonts/`` directory shipped beside this file, so the program works
with no network and no system fonts.
"""

import os

from PIL import ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(_HERE, "fonts")

_FACES = {
    "serif": "DejaVuSerif.ttf",
    "serif_bold": "DejaVuSerif-Bold.ttf",
    "sans": "DejaVuSans.ttf",
    "sans_bold": "DejaVuSans-Bold.ttf",
}

_cache = {}


def font(face, size):
    """Return a cached TrueType font for ``face`` at ``size`` points."""
    key = (face, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(
            os.path.join(_FONTS, _FACES[face]), size
        )
    return _cache[key]


def text_width(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit ``max_width``."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=fnt) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, lines, fnt, fill, leading):
    """Draw ``lines`` starting at (x, y); returns the y after the block."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_lines(draw, text, fnt, max_width, max_lines):
    """Wrap ``text``; shrink the font until it fits in ``max_lines``.

    Returns (lines, font). The font only ever shrinks, never grows.
    """
    size = fnt.size
    face = None
    for name, fname in _FACES.items():
        if os.path.join(_FONTS, fname) == getattr(fnt, "path", None):
            face = name
    lines = wrap(draw, text, fnt, max_width)
    while len(lines) > max_lines and size > 10:
        size -= 1
        fnt = font(face or "sans_bold", size)
        lines = wrap(draw, text, fnt, max_width)
    return lines, fnt


def rule(draw, x0, y, x1, fill, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_bar_chart(draw, x, y, width, moves, label_font, value_font):
    """Horizontal bars for (label, percent) pairs, zero line at left.

    Positive bars run right in dark ink, negative bars run right in red
    from the same zero line, with the value printed after each bar.
    Returns the y after the chart.
    """
    ink = (26, 26, 26)
    red = (164, 31, 31)
    top = max(abs(v) for _, v in moves)
    scale = (width - 150) / top if top else 0
    row_h = 26
    for label, value in moves:
        draw.text((x, y + 3), label, font=label_font, fill=ink)
        bar_x = x + 118
        length = int(abs(value) * scale)
        colour = ink if value >= 0 else red
        draw.rectangle(
            [bar_x, y + 5, bar_x + max(length, 3), y + 17], fill=colour
        )
        sign = "+" if value >= 0 else "−"
        draw.text(
            (bar_x + length + 8, y + 3),
            "%s%.1f%%" % (sign, abs(value)),
            font=value_font,
            fill=ink,
        )
        y += row_h
    return y
