#!/usr/bin/env python3
"""
Font conversion tool for Xenoblade GBA.
Convert PNG font atlas to C header files suitable for GBA.
"""

from PIL import Image
import sys
import os


def convert_font(input_path: str, output_dir: str) -> None:
    """Convert a font atlas PNG to C arrays for GBA."""
    img = Image.open(input_path).convert('RGBA')
    pixels = img.load()

    width, height = img.size

    # Generate palette (GBA 16-color mode)
    # Extract unique colors
    colors = set()

    for y in range(min(height, 128)):
        for x in range(min(width, 128)):
            pixel = pixels[x, y]
            if isinstance(pixel, tuple):
                colors.add((pixel[0], pixel[1], pixel[2]))

    color_list = sorted(list(colors))[:16]
    while len(color_list) < 16:
        color_list.append((0, 0, 0))

    # Build a dict for fast color lookup
    color_map = {c: i for i, c in enumerate(color_list)}

    # Generate C arrays
    os.makedirs(output_dir, exist_ok=True)

    header_file = open(os.path.join(output_dir, 'fonts.h'), 'w')
    c_file = open(os.path.join(output_dir, 'fonts.c'), 'w')

    header_file.write('''/* Auto-generated font header for Xenoblade GBA */
#ifndef FONTS_H
#define FONTS_H

#include <stdint.h>

/* Palette for font (16-color GBA mode) */
extern const uint16_t font_palette[16];

/* Character glyphs as 8x8 tiles (4bpp, bit-packed) */
extern const uint8_t font_tiles[8*8*8];  /* 64 bytes per glyph, 8 glyphs for demo */

#endif /* FONTS_H */
''')

    c_file.write('''/* Auto-generated font data for Xenoblade GBA */
#include "fonts.h"

/* GBA 15-bit palette (RRRRRGGGGGBBBBB) */
const uint16_t font_palette[16] = {
''')

    for r, g, b in color_list:
        # Convert to GBA 15-bit format
        gb_color = ((r >> 3) & 0x1F) | (((g >> 3) & 0x1F) << 5) | (((b >> 3) & 0x1F) << 10)
        c_file.write(f'    0x{gb_color:04X},\n')

    c_file.write('};\n\n')

    c_file.write('''/* Tile data for space character (placeholder for demo) */
const uint8_t font_tiles[8*8*8] = {
''')

    # Generate tile data for first few characters
    for tile_idx in range(8):
        c_file.write(f'    /* Character tile {tile_idx} */\n')
        for y in range(8):
            row_bytes = []
            for x in range(0, 8, 2):
                p1_raw = pixels[tile_idx * 8 + x, y]
                p2_raw = pixels[tile_idx * 8 + x + 1, y]

                c1 = 0
                c2 = 0

                if isinstance(p1_raw, tuple) and len(p1_raw) >= 3:
                    c1 = color_map.get((p1_raw[0], p1_raw[1], p1_raw[2]), 0)

                if isinstance(p2_raw, tuple) and len(p2_raw) >= 3:
                    c2 = color_map.get((p2_raw[0], p2_raw[1], p2_raw[2]), 0)

                byte_val = (c1 << 4) | c2
                row_bytes.append(f'0x{byte_val:02X}')

            c_file.write('    ' + ', '.join(row_bytes) + ',\n')
        c_file.write('\n')

    c_file.write('};\n')

    header_file.close()
    c_file.close()

    print(f'Generated {output_dir}/fonts.h and {output_dir}/fonts.c')


if __name__ == '__main__':
    if len(sys.argv) >= 3:
        convert_font(sys.argv[1], sys.argv[2])
    else:
        print('Usage: python convert_font.py <input.png> <output_dir>')