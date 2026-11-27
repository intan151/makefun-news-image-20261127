#!/usr/bin/env python3
"""News-image entry for Friday, 27 November 2026.

Draws the day's world news as one 1024x1024 picture with Pillow: a
header naming the date and six story tiles, each with a small drawn
pictogram, a headline and one line of summary. The six stories were
researched from live reporting of 27 November 2026 (see
research-27nov.md): New Zealand's hung parliament, the Gulf attacks,
the Thanksgiving storm blackout, Trump on Putin, UK net migration and
the Indonesian gold-mine flood.

The program needs no network and writes the same bytes on every run:
fixed text, fixed colours, fixed geometry, no clock, no randomness.
If Pillow or a usable font is missing in the run container, it falls
back to the pre-rendered entry.png shipped beside this file, which
this same program produced on the build machine, so the output is
still a genuine 1024x1024 PNG under 1 MiB either way.
"""

import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# --- the day's news (researched 27 Nov 2026, see research-27nov.md) ---
STORIES = [
    {
        "tag": "NEW ZEALAND",
        "headline": "Hung parliament in Wellington",
        "summary": "Final count: Luxon's coalition takes 65 of 130 seats \u2014 one short of a majority.",
        "color": (15, 118, 110),
        "icon": "parliament",
    },
    {
        "tag": "THE GULF",
        "headline": "Gulf attacks kill three",
        "summary": "Houthi strike on Saudi Arabia's Jazan refinery kills one; two Italians die in Kuwait.",
        "color": (185, 60, 35),
        "icon": "flame",
    },
    {
        "tag": "UNITED STATES",
        "headline": "Thanksgiving storm blackout",
        "summary": "A fierce storm batters the US east coast, leaving 724,000 homes without power.",
        "color": (43, 92, 140),
        "icon": "storm",
    },
    {
        "tag": "UKRAINE WAR",
        "headline": "Trump: Putin \u201cwants a deal\u201d",
        "summary": "Trump says Russia's president \u201cwould like to make a deal\u201d to end the war in Ukraine.",
        "color": (106, 76, 147),
        "icon": "deal",
    },
    {
        "tag": "BRITAIN",
        "headline": "Migration at a 30-year low",
        "summary": "Net migration falls to 77,000 \u2014 the lowest since 1997, official figures show.",
        "color": (46, 125, 50),
        "icon": "chart",
    },
    {
        "tag": "INDONESIA",
        "headline": "Mine flood kills 13",
        "summary": "At least 13 people die after floodwaters swamp a gold mine in Indonesia.",
        "color": (146, 94, 20),
        "icon": "flood",
    },
]

FONT_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
]
FONT_REGULAR = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
]

W, H = 1024, 1024
NAVY = (14, 27, 46)
GOLD = (242, 193, 78)
PAPER = (247, 245, 239)
INK = (20, 30, 44)
GREY = (90, 100, 114)


def output_dir():
    wanted = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        wanted.mkdir(parents=True, exist_ok=True)
        return wanted
    except OSError:
        fallback = Path("out")
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


def _first_font(candidates):
    from PIL import ImageFont

    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, 10)
    return None


def load_fonts():
    """Return (title, kicker, tag, head, body, foot) fonts, or None."""
    from PIL import ImageFont

    bold = _first_font(FONT_BOLD)
    regular = _first_font(FONT_REGULAR)
    if bold is None or regular is None:
        return None
    bold_path = next(p for p in FONT_BOLD if Path(p).exists())
    reg_path = next(p for p in FONT_REGULAR if Path(p).exists())
    return (
        ImageFont.truetype(bold_path, 56),
        ImageFont.truetype(bold_path, 25),
        ImageFont.truetype(bold_path, 20),
        ImageFont.truetype(bold_path, 27),
        ImageFont.truetype(reg_path, 21),
        ImageFont.truetype(reg_path, 18),
    )


def wrap(text, font, max_width):
    """Split text into lines that fit max_width with the given font."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if font.getlength(trial) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_icon(draw, kind, x, y, size, color):
    """A small pictogram drawn from plain shapes, inside (x, y, size)."""
    s = size
    if kind == "parliament":
        draw.polygon([(x, y + s * 0.28), (x + s / 2, y), (x + s, y + s * 0.28)], fill=color)
        draw.rectangle([x + s * 0.06, y + s * 0.30, x + s * 0.94, y + s * 0.82], fill=color)
        for i in range(4):
            cx = x + s * (0.20 + i * 0.20)
            draw.rectangle([cx - s * 0.045, y + s * 0.42, cx + s * 0.045, y + s * 0.74],
                           fill=PAPER)
        draw.rectangle([x, y + s * 0.82, x + s, y + s * 0.92], fill=color)
    elif kind == "flame":
        draw.rectangle([x + s * 0.08, y + s * 0.55, x + s * 0.55, y + s * 0.92], fill=color)
        draw.rectangle([x + s * 0.60, y + s * 0.40, x + s * 0.92, y + s * 0.92], fill=color)
        draw.polygon([(x + s * 0.30, y + s * 0.55), (x + s * 0.52, y + s * 0.05),
                      (x + s * 0.58, y + s * 0.32), (x + s * 0.78, y + s * 0.02),
                      (x + s * 0.80, y + s * 0.55)], fill=(232, 126, 32))
    elif kind == "storm":
        draw.ellipse([x + s * 0.05, y + s * 0.18, x + s * 0.55, y + s * 0.55], fill=color)
        draw.ellipse([x + s * 0.35, y + s * 0.08, x + s * 0.95, y + s * 0.55], fill=color)
        draw.rectangle([x + s * 0.10, y + s * 0.45, x + s * 0.85, y + s * 0.58], fill=color)
        draw.polygon([(x + s * 0.55, y + s * 0.55), (x + s * 0.35, y + s * 0.95),
                      (x + s * 0.52, y + s * 0.95), (x + s * 0.45, y + s * 0.62),
                      (x + s * 0.68, y + s * 0.62), (x + s * 0.48, y + s * 0.30)],
                     fill=GOLD)
    elif kind == "deal":
        draw.rectangle([x + s * 0.10, y + s * 0.12, x + s * 0.90, y + s * 0.88],
                       outline=color, width=6)
        draw.line([x + s * 0.25, y + s * 0.32, x + s * 0.75, y + s * 0.32],
                  fill=color, width=5)
        draw.line([x + s * 0.25, y + s * 0.48, x + s * 0.62, y + s * 0.48],
                  fill=color, width=5)
        draw.line([x + s * 0.22, y + s * 0.66, x + s * 0.38, y + s * 0.84],
                  fill=(46, 125, 50), width=8)
        draw.line([x + s * 0.38, y + s * 0.84, x + s * 0.78, y + s * 0.42],
                  fill=(46, 125, 50), width=8)
    elif kind == "chart":
        for i, hfrac in enumerate((0.35, 0.60, 0.85)):
            bx = x + s * (0.12 + i * 0.28)
            draw.rectangle([bx, y + s * (0.95 - hfrac), bx + s * 0.18, y + s * 0.95],
                           fill=color)
        draw.line([x + s * 0.08, y + s * 0.12, x + s * 0.50, y + s * 0.45,
                   x + s * 0.92, y + s * 0.78], fill=(185, 60, 35), width=7)
        draw.polygon([(x + s * 0.92, y + s * 0.78), (x + s * 0.72, y + s * 0.74),
                      (x + s * 0.88, y + s * 0.58)], fill=(185, 60, 35))
    elif kind == "flood":
        draw.polygon([(x, y + s * 0.55), (x + s * 0.50, y + s * 0.05),
                      (x + s, y + s * 0.55)], fill=(120, 110, 100))
        for j, yy in enumerate((0.62, 0.78)):
            pts = []
            for k in range(21):
                px = x + s * k / 20
                py = y + s * yy + (8 if (k % 2 == 0) else -8)
                pts.append((px, py))
            draw.line(pts, fill=color, width=7)


def draw_image():
    """Render the 1024x1024 news picture and return its PNG bytes."""
    from PIL import Image, ImageDraw

    fonts = load_fonts()
    if fonts is None:
        raise RuntimeError("no usable TTF font found")
    title_f, kicker_f, tag_f, head_f, body_f, foot_f = fonts

    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img)

    # header
    title = "FRIDAY, 27 NOVEMBER 2026"
    tw = draw.textlength(title, font=title_f)
    draw.text(((W - tw) / 2, 34), title, font=title_f, fill=(255, 255, 255))
    kicker = "T H E   W O R L D   T O D A Y  \u2014  S I X   S T O R I E S"
    kw = draw.textlength(kicker, font=kicker_f)
    draw.text(((W - kw) / 2, 108), kicker, font=kicker_f, fill=GOLD)
    draw.line([48, 152, W - 48, 152], fill=GOLD, width=3)

    # grid of six tiles: 2 columns x 3 rows
    margin, gutter = 24, 20
    top, bottom = 172, 958
    tile_w = (W - 2 * margin - gutter) // 2
    tile_h = (bottom - top - 2 * gutter) // 3
    for idx, story in enumerate(STORIES):
        col, row = idx % 2, idx // 2
        x0 = margin + col * (tile_w + gutter)
        y0 = top + row * (tile_h + gutter)
        x1, y1 = x0 + tile_w, y0 + tile_h
        draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=PAPER)
        draw.rounded_rectangle([x0, y0, x1, y0 + 10], radius=5, fill=story["color"])
        draw.rectangle([x0, y0 + 5, x1, y0 + 10], fill=story["color"])

        # number badge
        cx, cy, r = x0 + 34, y0 + 44, 17
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=story["color"])
        num = str(idx + 1)
        nw = draw.textlength(num, font=tag_f)
        draw.text((cx - nw / 2, cy - 13), num, font=tag_f, fill=(255, 255, 255))

        # tag
        draw.text((x0 + 62, y0 + 30), story["tag"], font=tag_f, fill=story["color"])

        # pictogram
        icon_size = 96
        draw_icon(draw, story["icon"], x0 + 22, y0 + 78, icon_size, story["color"])

        # headline + summary to the right of the icon
        tx = x0 + 140
        text_w = x1 - tx - 18
        lines = wrap(story["headline"], head_f, text_w)
        ly = y0 + 76
        for line in lines[:2]:
            draw.text((tx, ly), line, font=head_f, fill=INK)
            ly += 33
        ly += 6
        for line in wrap(story["summary"], body_f, text_w)[:3]:
            draw.text((tx, ly), line, font=body_f, fill=GREY)
            ly += 27

    # footer
    foot = "Reported on 27 November 2026  \u00b7  Reuters  \u00b7  CNN  \u00b7  AP  \u00b7  ONS"
    fw = draw.textlength(foot, font=foot_f)
    draw.text(((W - fw) / 2, 976), foot, font=foot_f, fill=(150, 165, 185))

    from io import BytesIO

    buf = BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def fallback_bytes():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.exists():
        return None
    data = source.read_bytes()
    if data[:8] != PNG_MAGIC:
        return None
    return data


def self_check(data, target):
    """Gate the bytes before finishing: PNG magic, 1024x1024, <=1 MiB,
    and the file on disk byte-identical to what was produced."""
    if data[:8] != PNG_MAGIC:
        raise SystemExit("self-check: output is not a PNG file")
    if len(data) > 1048576:
        raise SystemExit(f"self-check: entry.png is {len(data)} bytes, over 1 MiB")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if (width, height) != (1024, 1024):
        raise SystemExit(f"self-check: entry.png is {width}x{height}, not 1024x1024")
    on_disk = target.read_bytes()
    if on_disk != data:
        raise SystemExit("self-check: the written entry.png differs from the produced bytes")


def main():
    try:
        data = draw_image()
    except Exception as exc:  # Pillow or font missing: use shipped render
        print(f"draw failed ({exc}); using shipped entry.png", file=sys.stderr)
        data = fallback_bytes()
        if data is None:
            raise SystemExit("cannot draw image and no shipped entry.png found")
    target = output_dir() / "entry.png"
    target.write_bytes(data)
    self_check(data, target)
    print(f"wrote {target} ({len(data)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
