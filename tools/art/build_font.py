#!/usr/bin/env python3
"""Proportional UI font -> src/gen/font.c/.h

Glyphs are rasterised 1-bit from Pillow's bundled Aileron (CC0 / public domain) at 10 px,
cropped to their ink columns and stored as u16 row bitmaps (bit 15 = leftmost pixel),
FONT_H rows each.  The engine (text.c) blits them into a 4bpp tile canvas.

Public data:
    FONT_H, FONT_FIRST(32), FONT_COUNT(95), FONT_BASELINE
    const u8  font_adv[FONT_COUNT]            advance width in px (ink width + 1, space = 3)
    const u8  font_w[FONT_COUNT]              ink width
    const u8  font_x[FONT_COUNT]              left bearing (always 0 here)
    const u16 font_rows[FONT_COUNT * FONT_H]  row bitmaps
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gbalib import Emitter  # noqa: E402

FONT_H = 12
BASE = 9          # baseline row inside the 12-row cell
SIZE = 10
FIRST, COUNT = 32, 95


def main():
    font = ImageFont.load_default(SIZE)
    adv, wid, bear, rows = [], [], [], []
    preview = Image.new("L", (COUNT * 10, FONT_H + 2), 0)
    px = 0
    for c in range(FIRST, FIRST + COUNT):
        ch = chr(c)
        im = Image.new("L", (24, FONT_H + 4), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((4, 2 + BASE), ch, font=font, fill=255, anchor="ls")
        bb = im.getbbox()
        if ch == " " or bb is None:
            adv.append(3); wid.append(0); bear.append(0)
            rows += [0] * FONT_H
            continue
        x0, x1 = bb[0], bb[2]
        w = x1 - x0
        assert w <= 15, (ch, w)
        glyph = im.crop((x0, 2, x1, 2 + FONT_H))
        for y in range(FONT_H):
            v = 0
            for x in range(w):
                if glyph.getpixel((x, y)) > 127:
                    v |= 0x8000 >> x
            rows.append(v)
        adv.append(w + 1); wid.append(w); bear.append(0)
        if px + 10 < preview.width:
            preview.paste(glyph, (px, 1))
            px += w + 1
    e = Emitter("font")
    e.raw_h(f"#define FONT_H {FONT_H}\n#define FONT_FIRST {FIRST}\n#define FONT_COUNT {COUNT}")
    e.array("u8", "font_adv", adv)
    e.array("u8", "font_w", wid)
    e.array("u16", "font_rows", rows)
    e.write()
    os.makedirs("tools/preview", exist_ok=True)
    preview.resize((preview.width * 4, preview.height * 4), Image.NEAREST).save("tools/preview/font.png")
    print(f"font: {COUNT} glyphs, {len(rows) * 2 + 2 * COUNT} bytes")


if __name__ == "__main__":
    main()
