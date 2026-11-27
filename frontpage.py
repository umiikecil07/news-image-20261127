"""Compose the front page: one 1024x1024 newspaper image.

Layout, top to bottom: masthead, lead story with a market-moves chart,
a markets strip, six story cards in two rows of three, a red ticker,
and a footer line. All geometry is fixed; every text block is wrapped
to its column so nothing overflows.
"""

import os

from PIL import Image, ImageDraw

import stories
from toolkit import draw_bar_chart, draw_wrapped, font, rule, text_width, wrap

_HERE = os.path.dirname(os.path.abspath(__file__))

SIZE = 1024
MARGIN = 36
CONTENT = SIZE - 2 * MARGIN  # 952

PAPER = (246, 239, 220)
INK = (26, 26, 26)
RED = (164, 31, 31)
GREY = (96, 90, 78)


def render():
    img = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(img)
    _masthead(draw)
    lead_bottom = _lead(draw)
    strip_bottom = _markets_strip(draw, lead_bottom + 12)
    cards_bottom = _cards(draw, strip_bottom + 12)
    ticker_bottom = _ticker(draw, cards_bottom + 10)
    _footer(draw, ticker_bottom + 6)
    return img


def _masthead(draw):
    title_font = font("serif_bold", 84)
    title = stories.MASTHEAD_TITLE
    tw = text_width(draw, title, title_font)
    draw.text(((SIZE - tw) / 2, 20), title, font=title_font, fill=INK)

    rule(draw, MARGIN, 126, SIZE - MARGIN, INK, width=2)
    date_font = font("sans_bold", 17)
    date = stories.MASTHEAD_DATE
    dw = text_width(draw, date, date_font)
    draw.text(((SIZE - dw) / 2, 134), date, font=date_font, fill=RED)

    tag_font = font("sans", 14)
    tag = stories.MASTHEAD_TAG
    gw = text_width(draw, tag, tag_font)
    draw.text(((SIZE - gw) / 2, 158), tag, font=tag_font, fill=INK)

    rule(draw, MARGIN, 180, SIZE - MARGIN, INK, width=3)
    rule(draw, MARGIN, 186, SIZE - MARGIN, INK, width=1)


def _lead(draw):
    lead = stories.LEAD
    top = 198
    left_w = 596
    chart_x = MARGIN + left_w + 20
    chart_w = SIZE - MARGIN - chart_x

    # Left column: kicker, headline, deck, source.
    kicker_font = font("sans_bold", 15)
    draw.text((MARGIN, top), lead["kicker"], font=kicker_font, fill=RED)
    head_font = font("serif_bold", 50)
    head_lines = wrap(draw, lead["headline"], head_font, left_w)
    y = draw_wrapped(draw, MARGIN, top + 26, head_lines, head_font, INK, 58)
    rule(draw, MARGIN, y + 8, MARGIN + 120, RED, width=3)
    deck_font = font("sans", 16)
    deck_lines = wrap(draw, lead["deck"], deck_font, left_w)
    y = draw_wrapped(draw, MARGIN, y + 20, deck_lines, deck_font, INK, 23)
    source_font = font("sans", 11)
    y = draw_wrapped(
        draw, MARGIN, y + 10, ["Source: " + lead["source"]],
        source_font, GREY, 15,
    )

    # Divider and right column: Friday-morning market moves chart.
    rule_y0 = top
    rule_y1 = y
    draw.line(
        [(chart_x - 10, rule_y0), (chart_x - 10, rule_y1)], fill=GREY, width=1
    )
    chart_head = font("sans_bold", 15)
    draw.text((chart_x, top), "FRIDAY MORNING MOVES", font=chart_head, fill=INK)
    chart_end = draw_bar_chart(
        draw, chart_x, top + 28, chart_w,
        stories.MARKET_MOVES, font("sans", 13), font("sans_bold", 13),
    )
    note_font = font("sans", 11)
    draw_wrapped(
        draw, chart_x, chart_end + 6,
        wrap(draw, "Asia open, Friday 27 Nov. US shut for Thanksgiving.",
             note_font, chart_w),
        note_font, GREY, 15,
    )
    return max(y, chart_end + 40)


def _markets_strip(draw, top):
    strip_font = font("sans_bold", 13)
    lines = wrap(draw, stories.MARKETS_STRIP, strip_font, CONTENT - 24)
    height = 12 + len(lines) * 19 + 12
    draw.rectangle(
        [MARGIN, top, SIZE - MARGIN, top + height], fill=INK
    )
    y = top + 12
    for line in lines:
        lw = text_width(draw, line, strip_font)
        draw.text(((SIZE - lw) / 2, y), line, font=strip_font, fill=PAPER)
        y += 19
    return top + height


def _cards(draw, top):
    gap = 18
    card_w = (CONTENT - 2 * gap) // 3
    row_h = 170
    y = top
    for row in range(2):
        for col in range(3):
            card = stories.CARDS[row * 3 + col]
            x = MARGIN + col * (card_w + gap)
            _card(draw, x, y, card_w, row_h, card)
        y += row_h + 12
    return y - 12


def _card(draw, x, y, width, height, card):
    rule(draw, x, y, x + width, INK, width=2)
    kicker_font = font("sans_bold", 12)
    draw.text((x, y + 8), card["kicker"], font=kicker_font, fill=RED)
    head_font = font("sans_bold", 20)
    head_lines = wrap(draw, card["headline"], head_font, width)
    hy = draw_wrapped(draw, x, y + 30, head_lines, head_font, INK, 24)
    body_font = font("sans", 14)
    body_lines = wrap(draw, card["body"], body_font, width)
    draw_wrapped(draw, x, hy + 6, body_lines, body_font, INK, 19)


def _ticker(draw, top):
    ticker_font = font("sans_bold", 13)
    lines = wrap(draw, stories.TICKER, ticker_font, CONTENT - 24)
    height = 9 + len(lines) * 19 + 9
    draw.rectangle([MARGIN, top, SIZE - MARGIN, top + height], fill=RED)
    y = top + 9
    for line in lines:
        draw.text((MARGIN + 12, y), line, font=ticker_font, fill=(255, 255, 255))
        y += 19
    return top + height


def _footer(draw, top):
    footer_font = font("sans", 12)
    line = stories.FOOTER
    lw = text_width(draw, line, footer_font)
    draw.text(((SIZE - lw) / 2, top), line, font=footer_font, fill=GREY)
