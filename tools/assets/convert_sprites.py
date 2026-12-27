#!/usr/bin/env python3
"""
Sprite/tileset conversion tool for Xenoblade GBA.
Convert PNG sprite sheets to GBA-compatible C arrays.
"""

from PIL import Image
import sys
import os


def convert_sprite(input_path, output_dir, name, tile_width=16, tile_height=16):
    """Convert a sprite sheet to GBA tile data."""

    img = Image.open(input_path).convert('RGBA')
    pixels = img.load()

    width, height = img.size

    # Create 16-color palette
    colors = {}
    for y in range(height):
        for x in range(width):
            pixel = pixels[x, y]
            if isinstance(pixel, tuple):
                color = pixel[:3] if len(pixel) >= 3 else (0, 0, 0)
            else:
                color = (0, 0, 0)

            if color not in colors:
                colors[color] = len(colors)
                if len(colors) >= 16:
                    break
        if len(colors) >= 16:
            break

    color_list = list(colors.keys())

    os.makedirs(output_dir, exist_ok=True)

    header_file = open(os.path.join(output_dir, f'{name}.h'), 'w')
    c_file = open(os.path.join(output_dir, f'{name}.c'), 'w')

    total_tiles = (width // tile_width) * (height // tile_height)

    header_file.write(f'''/* Auto-generated {name} sprite/tile data for Xenoblade GBA */
#ifndef {name.upper()}_H
#define {name.upper()}_H

#include <stdint.h>

/* Palette for {name} (16-color GBA mode) */
extern const uint16_t {name}_palette[16];

/* Tile data */
extern const uint8_t {name}_tiles[{total_tiles} * {tile_width * tile_height}];

/* Tile dimensions */
#define {name.upper()}_TILE_W {tile_width}
#define {name.upper()}_TILE_H {tile_height}
#define {name.upper()}_TILE_COUNT {total_tiles}

#endif /* {name.upper()}_H */
''')

    c_file.write(f'''/* Auto-generated {name} sprite/tile data for Xenoblade GBA */
#include "{name}.h"

/* GBA 15-bit palette (RRRRRGGGGGBBBBB) */
const uint16_t {name}_palette[16] = {{
''')

    for i in range(16):
        if i < len(color_list):
            r, g, b = color_list[i]
        else:
            r = g = b = 0
        gb_color = ((r >> 3) & 0x1F) | (((g >> 3) & 0x1F) << 5) | (((b >> 3) & 0x1F) << 10)
        c_file.write(f'    0x{gb_color:04X},\n')

    c_file.write(f'''}};

/* Tile data ({total_tiles} tiles, 4bpp) */
const uint8_t {name}_tiles[{total_tiles} * {tile_width * tile_height}] = {{
''')

    tile_idx = 0
    for tile_y in range(0, height, tile_height):
        for tile_x in range(0, width, tile_width):
            c_file.write(f'    /* Tile {tile_idx} */\n')
            for y in range(tile_height):
                row_bytes = []
                for x in range(0, tile_width, 2):
                    px1 = pixels[tile_x + x, tile_y + y]
                    px2 = pixels[tile_x + x + 1, tile_y + y]

                    c1 = 0
                    c2 = 0

                    if isinstance(px1, tuple):
                        c1 = colors.get(px1[:3] if len(px1) >= 3 else (0, 0, 0), 0)
                    if isinstance(px2, tuple):
                        c2 = colors.get(px2[:3] if len(px2) >= 3 else (0, 0, 0), 0)

                    byte_val = (c1 << 4) | c2
                    row_bytes.append(f'0x{byte_val:02X}')

                c_file.write('    ' + ', '.join(row_bytes) + ',\n')
            c_file.write('\n')
            tile_idx += 1

    c_file.write('};\n')

    header_file.close()
    c_file.close()

    print(f'Generated {name}.h/.c with {total_tiles} tiles')

def convert_tileset(input_path, output_dir, name):
    """Convert a tileset to GBA background tile format."""

    img = Image.open(input_path).convert('RGBA')
    pixels = img.load()

    width, height = img.size

    # Expect 8x8 tiles
    tile_w, tile_h = 8, 8
    total_tiles = (width // tile_w) * (height // tile_h)

    # Extract palette
    colors = {}
    for y in range(min(height, 128)):
        for x in range(min(width, 128)):
            pixel = pixels[x, y]
            if isinstance(pixel, tuple):
                color = pixel[:3] if len(pixel) >= 3 else (0, 0, 0)
            else:
                color = (0, 0, 0)

            if color not in colors:
                colors[color] = len(colors)
                if len(colors) >= 16:
                    break
        if len(colors) >= 16:
            break

    color_list = list(colors.keys())

    os.makedirs(output_dir, exist_ok=True)

    header_file = open(os.path.join(output_dir, f'{name}.h'), 'w')
    c_file = open(os.path.join(output_dir, f'{name}.c'), 'w')

    header_file.write(f'''/* Auto-generated {name} tileset for Xenoblade GBA */
#ifndef {name.upper()}_H
#define {name.upper()}_H

#include <stdint.h>

/* Tileset palette (16-color GBA mode) */
extern const uint16_t {name}_palette[16];

/* Tileset tile data (8x8, 4bpp, uncompressed) */
extern const uint8_t {name}_tiles[{total_tiles} * 32];

/* Number of tiles */
#define {name.upper()}_TILE_COUNT {total_tiles}

#endif /* {name.upper()}_H */
''')

    c_file.write(f'''/* Auto-generated {name} tileset for Xenoblade GBA */
#include "{name}.h"

/* GBA 15-bit palette */
const uint16_t {name}_palette[16] = {{
''')

    for i in range(16):
        if i < len(color_list):
            r, g, b = color_list[i]
        else:
            r = g = b = 0
        gb_color = ((r >> 3) & 0x1F) | (((g >> 3) & 0x1F) << 5) | (((b >> 3) & 0x1F) << 10)
        c_file.write(f'    0x{gb_color:04X},\n')

    c_file.write('};\n\n')
    c_file.write(f'/* Tiles: {total_tiles} 8x8 tiles, 4bpp each (32 bytes) */\n')
    c_file.write(f'const uint8_t {name}_tiles[{total_tiles} * 32] = {{\n')

    tile_idx = 0
    for tile_y in range(0, height, 8):
        for tile_x in range(0, width, 8):
            c_file.write(f'    /* Tile {tile_idx} */\n')
            for y in range(8):
                row_bytes = []
                for x in range(0, 8, 2):
                    px1 = pixels[tile_x + x, tile_y + y]
                    px2 = pixels[tile_x + x + 1, tile_y + y]

                    c1 = 0
                    c2 = 0

                    if isinstance(px1, tuple):
                        c1 = colors.get(px1[:3] if len(px1) >= 3 else (0, 0, 0), 0)
                    if isinstance(px2, tuple):
                        c2 = colors.get(px2[:3] if len(px2) >= 3 else (0, 0, 0), 0)

                    byte_val = (c1 << 4) | c2
                    row_bytes.append(f'0x{byte_val:02X}')

                c_file.write('    ' + ', '.join(row_bytes) + ',\n')
            c_file.write('\n')
            tile_idx += 1

    c_file.write('};\n')

    header_file.close()
    c_file.close()

    print(f'Generated {name}.h/.c with {total_tiles} tiles')

if __name__ == '__main__':
    if len(sys.argv) >= 4:
        name = sys.argv[3] if len(sys.argv) > 3 else 'sprites'
        convert_sprite(sys.argv[1], sys.argv[2], name)
    elif len(sys.argv) == 3:
        convert_tileset(sys.argv[1], sys.argv[2], sys.argv[2].split('/')[-1].split('\\')[-1])
    else:
        print('Usage: python convert_sprites.py <input.png> <output_dir> [name]')
        print('       python convert_tileset.py <input.png> <output_dir> [name]')