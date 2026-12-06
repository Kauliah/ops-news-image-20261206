#!/usr/bin/env python3
"""Render the front page for Sunday 6 December 2026 as one 1024x1024 PNG.

Composition: a navy masthead naming the day, one full-width lead story,
four story cards in a two-by-two grid, one full-width strip story, and a
footer line. Every card shows a region/field tag, a small geometric mark, a
headline and a factual sub-line, so a reader who missed the day can tell
what happened from the picture alone. Flat colours throughout, keeping the
file small and the words readable when the picture is shrunk to about 300
pixels wide.

The six stories were all reported on 6 December 2026, each checked against
at least two independent sources before drawing. Claims that could not be
independently verified are worded as claims ("Iran says ...").
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
PALETTE = {
    "paper": (246, 241, 231),
    "navy": (20, 38, 62),
    "navy_soft": (168, 192, 220),
    "ink": (20, 38, 62),
    "grey": (74, 85, 104),
    "card": (255, 255, 255),
    "edge": (216, 210, 196),
}
DEJAVU_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD_TTF = os.path.join(DEJAVU_DIR, "DejaVuSans-Bold.ttf")
PLAIN_TTF = os.path.join(DEJAVU_DIR, "DejaVuSans.ttf")

MARGIN = 16
GAP = 12


def load_font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, font, width, limit):
    """Greedy word wrap, keeping at most `limit` lines.

    Returns fewer than `limit` lines only when the whole text fits; a caller
    that needs the full text must check " ".join(lines) == text.
    """
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines[:limit]


def fit_font(draw, text, path, start_size, width, min_size=12):
    """Step the size down until the text fits inside `width`."""
    for size in range(start_size, min_size - 1, -2):
        candidate = load_font(path, size)
        if draw.textlength(text, font=candidate) <= width:
            return candidate
    return load_font(path, min_size)


def draw_burst(draw, cx, cy, r, color):
    """Eight-point star burst."""
    pts = []
    for i in range(16):
        ang = math.pi * i / 8 - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=color)
    draw.ellipse([cx - r * 0.22, cy - r * 0.22, cx + r * 0.22, cy + r * 0.22],
                 fill=(255, 255, 255))


def draw_tanker(draw, x, y, w, h, color):
    """Simple oil tanker: hull, deck boxes, funnel, waves."""
    draw.polygon([(x, y + h * 0.55), (x + w, y + h * 0.55),
                  (x + w * 0.88, y + h * 0.95), (x + w * 0.12, y + h * 0.95)],
                 fill=color)
    draw.rectangle([x + w * 0.18, y + h * 0.18, x + w * 0.38, y + h * 0.55],
                   fill=color)
    draw.rectangle([x + w * 0.44, y + h * 0.18, x + w * 0.64, y + h * 0.55],
                   fill=color)
    draw.rectangle([x + w * 0.70, y + h * 0.05, x + w * 0.82, y + h * 0.55],
                   fill=color)
    for i, wx in enumerate([0.05, 0.45]):
        yy = y + h * 0.98 + i * 0
        draw.arc([x + w * wx, yy - 6, x + w * (wx + 0.5), yy + 6],
                 start=180, end=360, fill=color, width=4)


def draw_gem(draw, cx, cy, r, color):
    """Faceted ore gem: hexagon with inner facets."""
    pts = [(cx, cy - r), (cx + r * 0.87, cy - r * 0.5),
           (cx + r * 0.87, cy + r * 0.5), (cx, cy + r),
           (cx - r * 0.87, cy + r * 0.5), (cx - r * 0.87, cy - r * 0.5)]
    draw.polygon(pts, fill=color)
    draw.polygon([(cx, cy - r), (cx + r * 0.87, cy - r * 0.5),
                  (cx, cy + r * 0.35)], outline=(255, 255, 255), width=3)
    draw.polygon([(cx, cy - r), (cx - r * 0.87, cy - r * 0.5),
                  (cx, cy + r * 0.35)], outline=(255, 255, 255), width=3)
    draw.line([(cx - r * 0.87, cy - r * 0.5), (cx + r * 0.87, cy - r * 0.5)],
              fill=(255, 255, 255), width=3)


def draw_scales(draw, cx, cy, r, color):
    """Scales of justice: post, beam, two pans."""
    draw.line([(cx, cy - r), (cx, cy + r)], fill=color, width=5)
    draw.line([(cx - r * 0.85, cy - r * 0.55), (cx + r * 0.85, cy - r * 0.55)],
              fill=color, width=5)
    draw.line([(cx - r * 0.85, cy - r * 0.55), (cx - r * 0.85, cy + r * 0.15)],
              fill=color, width=3)
    draw.line([(cx + r * 0.85, cy - r * 0.55), (cx + r * 0.85, cy + r * 0.15)],
              fill=color, width=3)
    draw.polygon([(cx - r * 1.15, cy + r * 0.15), (cx - r * 0.55, cy + r * 0.15),
                  (cx - r * 0.85, cy + r * 0.55)], fill=color)
    draw.polygon([(cx + r * 0.55, cy + r * 0.15), (cx + r * 1.15, cy + r * 0.15),
                  (cx + r * 0.85, cy + r * 0.55)], fill=color)
    draw.rectangle([cx - r * 0.55, cy + r * 0.85, cx + r * 0.55, cy + r],
                   fill=color)


def draw_ballot(draw, x, y, w, h, color):
    """Ballot box with a ticked paper."""
    draw.rectangle([x, y + h * 0.35, x + w, y + h], fill=color)
    draw.rectangle([x + w * 0.3, y + h * 0.52, x + w * 0.7, y + h * 0.62],
                   fill=(255, 255, 255))
    draw.polygon([(x + w * 0.25, y), (x + w * 0.65, y),
                  (x + w * 0.6, y + h * 0.4), (x + w * 0.2, y + h * 0.4)],
                 fill=(255, 255, 255), outline=color)
    draw.line([(x + w * 0.28, y + h * 0.2), (x + w * 0.38, y + h * 0.32),
               (x + w * 0.58, y + h * 0.08)], fill=color, width=5)


def draw_phone_ban(draw, x, y, w, h, color):
    """Phone handset outline with a ban circle."""
    draw.rounded_rectangle([x + w * 0.2, y, x + w * 0.8, y + h], radius=8,
                           outline=color, width=5)
    draw.line([(x + w * 0.35, y + h * 0.14), (x + w * 0.65, y + h * 0.14)],
              fill=color, width=4)
    draw.ellipse([x, y + h * 0.55, x + w * 0.55, y + h * 1.1],
                 outline=color, width=5)
    draw.line([(x + w * 0.08, y + h * 1.02), (x + w * 0.47, y + h * 0.63)],
              fill=color, width=5)


ICONS = {
    "burst": draw_burst,
    "tanker": draw_tanker,
    "gem": draw_gem,
    "scales": draw_scales,
    "ballot": draw_ballot,
    "phone": draw_phone_ban,
}

LEAD = {
    "tag": "MIDDLE EAST · WAR",
    "color": (179, 38, 30),
    "icon": "burst",
    "headline": "ISRAEL KILLS HAMAS MILITARY CHIEF IN GAZA",
    "subline": ("Nafiz Sobaih, head of Hamas's armed wing, dies in an overnight "
                "strike on a Gaza City apartment. Hamas confirms his death as a "
                "ceasefire holds."),
    "source": "6 Dec 2026 · Reuters / Xinhua",
}

CARDS = [
    {
        "tag": "MIDDLE EAST · ENERGY",
        "color": (156, 74, 0),
        "icon": "tanker",
        "headline": "IRAN SAYS FIVE TANKERS ABLAZE IN HORMUZ",
        "subline": ("Iran's Revolutionary Guard says five tankers caught fire "
                    "after explosions in the Strait of Hormuz. The claim is "
                    "unverified."),
        "source": "6 Dec 2026 · Reuters / AP",
    },
    {
        "tag": "ASIA · MINING",
        "color": (29, 78, 158),
        "icon": "gem",
        "headline": "BARRICK HALTS PAKISTAN MINE AFTER 8 HOSTAGES KILLED",
        "subline": ("Gunmen seize workers at the Reko Diq mine in Balochistan; "
                    "eight hostages are killed, one Australian and two "
                    "South Africans."),
        "source": "6 Dec 2026 · AP / Xinhua",
    },
    {
        "tag": "AMERICAS · JUSTICE",
        "color": (30, 107, 58),
        "icon": "scales",
        "headline": "FIRST US MILITARY EXECUTION IN 65 YEARS",
        "subline": ("A firing squad puts Fort Hood gunman Nidal Hasan to death in "
                    "Texas for the 2009 shooting that killed 13. First since 1961."),
        "source": "6 Dec 2026 · AP",
    },
    {
        "tag": "AFRICA · ELECTION",
        "color": (107, 63, 160),
        "icon": "ballot",
        "headline": "BARROW LEADS GAMBIA COUNT; NO WINNER YET",
        "subline": ("President Adama Barrow leads with about half the votes counted "
                    "in Saturday's election; no winner has been declared yet."),
        "source": "6 Dec 2026 · Reuters / IEC results",
    },
]

STRIP = {
    "tag": "PACIFIC · TECHNOLOGY",
    "color": (14, 110, 110),
    "icon": "phone",
    "headline": "META BLOCKED 1.5 MILLION TEEN ACCOUNTS IN AUSTRALIA",
    "subline": ("In the ban's first year, Meta says it "
                "barred 1,536,000 accounts."),
    "source": "6 Dec 2026 · Reuters",
}

FOOTER = "Every story on this page was reported on Sunday 6 December 2026."


def fit_headline(draw, text, path, start_size, width, limit=2):
    """Largest size at which the whole headline wraps into `limit` lines."""
    for size in range(start_size, 17, -2):
        font = load_font(path, size)
        lines = wrap_text(draw, text, font, width, limit)
        if " ".join(lines) == text:
            return font, lines
    font = load_font(path, 18)
    return font, wrap_text(draw, text, font, width, limit)


def fit_subline(draw, text, path, start_size, width, limit=3):
    """Largest size at which the whole sub-line wraps into `limit` lines."""
    for size in range(start_size, 14, -1):
        font = load_font(path, size)
        lines = wrap_text(draw, text, font, width, limit)
        if " ".join(lines) == text:
            return font, lines
    font = load_font(path, 15)
    return font, wrap_text(draw, text, font, width, limit)


def draw_card(draw, x, y, w, h, story, headline_size, sub_size, tag_size):
    """One story card: coloured top bar, icon beside tag, headline, sub-line, source."""
    color = story["color"]
    draw.rectangle([x, y, x + w, y + h], fill=PALETTE["card"],
                   outline=PALETTE["edge"], width=2)
    draw.rectangle([x, y, x + w, y + 8], fill=color)
    pad = 20
    # Icon at the left of the tag row, so it never collides with headlines.
    icon_r = tag_size + 8
    ix, iy = x + pad, y + 14
    icon = ICONS[story["icon"]]
    if story["icon"] in ("burst", "gem", "scales"):
        icon(draw, ix + icon_r // 2, iy + icon_r // 2, icon_r // 2, color)
    else:
        icon(draw, ix, iy, icon_r, icon_r, color)
    tag_font = load_font(BOLD_TTF, tag_size)
    draw.text((x + pad + icon_r + 10, y + 18 + (icon_r - tag_size) // 2),
              story["tag"], font=tag_font, fill=color)
    # Headline, whole text wrapped to at most 2 lines (font shrinks to fit).
    text_w = w - 2 * pad
    head_font, lines = fit_headline(draw, story["headline"], BOLD_TTF,
                                    headline_size, text_w, 2)
    assert " ".join(lines) == story["headline"], story["tag"]
    line_h = head_font.size + 6
    ly = y + 18 + icon_r + 12
    for line in lines:
        draw.text((x + pad, ly), line, font=head_font, fill=PALETTE["ink"])
        ly += line_h
    # Sub-line, whole text wrapped to at most 3 lines (font shrinks to fit).
    sub_font, sub_lines = fit_subline(draw, story["subline"], PLAIN_TTF,
                                      sub_size, text_w, 3)
    assert " ".join(sub_lines) == story["subline"], story["tag"]
    ly += 4
    for line in sub_lines:
        draw.text((x + pad, ly), line, font=sub_font, fill=PALETTE["grey"])
        ly += sub_font.size + 5
    # Source line pinned to the card bottom.
    src_font = load_font(BOLD_TTF, 16)
    draw.text((x + pad, y + h - 30), story["source"], font=src_font,
              fill=color)


def main():
    img = Image.new("RGB", (PAGE, PAGE), PALETTE["paper"])
    draw = ImageDraw.Draw(img)

    # Masthead.
    draw.rectangle([0, 0, PAGE, 116], fill=PALETTE["navy"])
    date_font = load_font(BOLD_TTF, 62)
    draw.text((PAGE // 2, 14), "6 DECEMBER 2026", font=date_font,
              fill=(255, 255, 255), anchor="ma")
    sub_font = load_font(BOLD_TTF, 21)
    sub = "S U N D A Y   ·   T H E   W O R L D   I N   O N E   I M A G E"
    draw.text((PAGE // 2, 82), sub, font=sub_font,
              fill=PALETTE["navy_soft"], anchor="ma")

    # Lead story, full width.
    draw_card(draw, MARGIN, 128, PAGE - 2 * MARGIN, 256, LEAD, 40, 22, 20)

    # Four cards in a two-by-two grid.
    card_w = (PAGE - 2 * MARGIN - GAP) // 2
    card_h = 228
    positions = [
        (MARGIN, 396),
        (MARGIN + card_w + GAP, 396),
        (MARGIN, 396 + card_h + GAP),
        (MARGIN + card_w + GAP, 396 + card_h + GAP),
    ]
    for story, (cx, cy) in zip(CARDS, positions):
        draw_card(draw, cx, cy, card_w, card_h, story, 29, 19, 17)

    # Strip story, full width.
    strip_y = 396 + 2 * card_h + 2 * GAP
    strip_h = 96
    draw.rectangle([MARGIN, strip_y, PAGE - MARGIN, strip_y + strip_h],
                   fill=PALETTE["card"], outline=PALETTE["edge"], width=2)
    draw.rectangle([MARGIN, strip_y, PAGE - MARGIN, strip_y + 8],
                   fill=STRIP["color"])
    pad = 20
    tag_font = load_font(BOLD_TTF, 17)
    draw.text((MARGIN + 110, strip_y + 14), STRIP["tag"], font=tag_font,
              fill=STRIP["color"])
    text_x = MARGIN + 110
    text_w = PAGE - MARGIN - pad - text_x
    head_font = fit_font(draw, STRIP["headline"], BOLD_TTF, 27, text_w)
    draw.text((text_x, strip_y + 38), STRIP["headline"], font=head_font,
              fill=PALETTE["ink"])
    sub_font = fit_font(draw, STRIP["subline"], PLAIN_TTF, 19, text_w)
    draw.text((text_x, strip_y + 70), STRIP["subline"], font=sub_font,
              fill=PALETTE["grey"])
    src_font = load_font(BOLD_TTF, 15)
    src_w = draw.textlength(STRIP["source"], font=src_font)
    draw.text((PAGE - MARGIN - pad - src_w, strip_y + 14), STRIP["source"],
              font=src_font, fill=STRIP["color"])
    draw_phone_ban(draw, MARGIN + 24, strip_y + 22, 64, 64, STRIP["color"])

    # Footer.
    foot_font = load_font(PLAIN_TTF, 19)
    draw.text((PAGE // 2, 984), FOOTER, font=foot_font, fill=PALETTE["grey"],
              anchor="ma")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
