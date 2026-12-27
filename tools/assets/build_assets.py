#!/usr/bin/env python3
"""
Asset build driver for Xenoblade GBA.
Runs all asset converters and generates C headers/sources.
"""

import os
import sys
import subprocess
import json

# Paths
TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(TOOLS_DIR))
ASSETS_DIR = os.path.join(PROJECT_ROOT, 'assets')
GENERATED_DIR = os.path.join(PROJECT_ROOT, 'src', 'generated')

# Asset manifest
MANIFEST = {
    "sprites": [
        {
            "name": "player",
            "source": "sprites/player.png",
            "tile_w": 16,
            "tile_h": 16,
            "frames": 12,
            "cols": 4
        },
        {
            "name": "enemies",
            "source": "sprites/enemies.png",
            "tile_w": 16,
            "tile_h": 16,
            "frames": 24,
            "cols": 6
        },
        {
            "name": "npcs",
            "source": "sprites/npcs.png",
            "tile_w": 16,
            "tile_h": 16,
            "frames": 8,
            "cols": 4
        }
    ],
    "tilesets": [
        {
            "name": "primus_tileset",
            "source": "tilesets/primus_tileset.png",
            "tile_w": 8,
            "tile_h": 8
        },
        {
            "name": "secundus_tileset",
            "source": "tilesets/secundus_tileset.png",
            "tile_w": 8,
            "tile_h": 8
        },
        {
            "name": "tertius_tileset",
            "source": "tilesets/tertius_tileset.png",
            "tile_w": 8,
            "tile_h": 8
        },
        {
            "name": "quintus_tileset",
            "source": "tilesets/quintus_tileset.png",
            "tile_w": 8,
            "tile_h": 8
        }
    ],
    "font": {
        "source": "fonts/font_atlas.png",
        "tile_w": 8,
        "tile_h": 8,
        "chars": 96  # ASCII 32-127
    }
}

def run_converter(script, args):
    """Run a converter script with given arguments."""
    script_path = os.path.join(TOOLS_DIR, script)
    cmd = [sys.executable, script_path] + args
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error running {script}:")
        print(result.stderr)
        return False
    if result.stdout:
        print(result.stdout)
    return True

def convert_sprite(asset):
    """Convert a sprite sheet."""
    src = os.path.join(ASSETS_DIR, asset["source"])
    if not os.path.exists(src):
        print(f"Warning: Source not found: {src}")
        return False

    args = [
        src,
        GENERATED_DIR,
        asset["name"],
        str(asset["tile_w"]),
        str(asset["tile_h"])
    ]
    return run_converter("convert_sprites.py", args)

def convert_tileset(asset):
    """Convert a tileset."""
    src = os.path.join(ASSETS_DIR, asset["source"])
    if not os.path.exists(src):
        print(f"Warning: Source not found: {src}")
        return False

    args = [
        src,
        GENERATED_DIR,
        asset["name"]
    ]
    return run_converter("convert_tileset.py", args)

def convert_font():
    """Convert font atlas."""
    font_info = MANIFEST["font"]
    src = os.path.join(ASSETS_DIR, font_info["source"])
    if not os.path.exists(src):
        print(f"Warning: Font source not found: {src}")
        return False

    args = [
        src,
        GENERATED_DIR,
        "font"
    ]
    return run_converter("convert_font.py", args)

def create_placeholder_assets():
    """Create placeholder PNG files for testing if they don't exist."""
    from PIL import Image

    dirs = [
        os.path.join(ASSETS_DIR, "sprites"),
        os.path.join(ASSETS_DIR, "tilesets"),
        os.path.join(ASSETS_DIR, "fonts")
    ]

    for d in dirs:
        os.makedirs(d, exist_ok=True)

    # Create placeholder player sprite (16x16, 12 frames in 4x3 grid = 64x48)
    player_path = os.path.join(ASSETS_DIR, "sprites", "player.png")
    if not os.path.exists(player_path):
        img = Image.new('RGBA', (64, 48), (0, 0, 0, 0))
        pixels = img.load()
        # Draw simple colored rectangles for each frame
        colors = [
            (255, 100, 100, 255),  # Red - down
            (100, 255, 100, 255),  # Green - up
            (100, 100, 255, 255),  # Blue - right
            (255, 255, 100, 255),  # Yellow - left
        ]
        for frame in range(12):
            fx = (frame % 4) * 16
            fy = (frame // 4) * 16
            color = colors[frame % 4]
            for y in range(16):
                for x in range(16):
                    if x == 0 or x == 15 or y == 0 or y == 15:
                        pixels[fx + x, fy + y] = (0, 0, 0, 255)  # Black outline
                    else:
                        pixels[fx + x, fy + y] = color
        img.save(player_path)
        print(f"Created placeholder: {player_path}")

    # Create placeholder enemies sprite (16x16, 24 frames in 6x4 grid = 96x64)
    enemies_path = os.path.join(ASSETS_DIR, "sprites", "enemies.png")
    if not os.path.exists(enemies_path):
        img = Image.new('RGBA', (96, 64), (0, 0, 0, 0))
        pixels = img.load()
        enemy_colors = [
            (200, 100, 100, 255),  # Wolf
            (100, 100, 200, 255),  # Guard Maiden
            (150, 150, 150, 255),  # Ghost
            (100, 200, 100, 255),  # Lizard
        ]
        for frame in range(24):
            fx = (frame % 6) * 16
            fy = (frame // 6) * 16
            color = enemy_colors[(frame // 6) % 4]
            for y in range(16):
                for x in range(16):
                    if x == 0 or x == 15 or y == 0 or y == 15:
                        pixels[fx + x, fy + y] = (0, 0, 0, 255)
                    else:
                        pixels[fx + x, fy + y] = color
        img.save(enemies_path)
        print(f"Created placeholder: {enemies_path}")

    # Create placeholder NPCs sprite
    npcs_path = os.path.join(ASSETS_DIR, "sprites", "npcs.png")
    if not os.path.exists(npcs_path):
        img = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
        pixels = img.load()
        for frame in range(8):
            fx = (frame % 4) * 16
            fy = (frame // 4) * 16
            color = (200, 200, 100, 255)
            for y in range(16):
                for x in range(16):
                    if x == 0 or x == 15 or y == 0 or y == 15:
                        pixels[fx + x, fy + y] = (0, 0, 0, 255)
                    else:
                        pixels[fx + x, fy + y] = color
        img.save(npcs_path)
        print(f"Created placeholder: {npcs_path}")

    # Create tilesets (128x128 = 16x16 tiles of 8x8)
    for name in ["primus_tileset", "secundus_tileset", "tertius_tileset", "quintus_tileset"]:
        path = os.path.join(ASSETS_DIR, "tilesets", f"{name}.png")
        if not os.path.exists(path):
            img = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
            pixels = img.load()
            # Different base colors for each region
            base_colors = {
                "primus_tileset": (50, 150, 50, 255),    # Green
                "secundus_tileset": (200, 180, 100, 255), # Sand
                "tertius_tileset": (200, 200, 255, 255),  # Ice blue
                "quintus_tileset": (200, 50, 50, 255),    # Red/lava
            }
            base = base_colors[name]
            for ty in range(16):
                for tx in range(16):
                    tile_color = (
                        min(255, base[0] + (tx * 5) - (ty * 3)),
                        min(255, base[1] + (ty * 3)),
                        min(255, base[2] + (tx * 2)),
                        255
                    )
                    for y in range(8):
                        for x in range(8):
                            pixels[tx * 8 + x, ty * 8 + y] = tile_color
            img.save(path)
            print(f"Created placeholder: {path}")

    # Create font atlas (128x128, 16x8 grid of 8x8 chars = 96 printable ASCII)
    font_path = os.path.join(ASSETS_DIR, "fonts", "font_atlas.png")
    if not os.path.exists(font_path):
        img = Image.new('RGBA', (128, 64), (0, 0, 0, 0))
        pixels = img.load()
        # Draw simple block characters
        for cy in range(8):
            for cx in range(16):
                char_idx = cy * 16 + cx
                if 32 <= char_idx < 128:
                    # Draw a simple pattern for each character
                    for y in range(8):
                        for x in range(8):
                            # Simple pattern based on char index
                            if (x + y + char_idx) % 3 == 0:
                                pixels[cx * 8 + x, cy * 8 + y] = (255, 255, 255, 255)
        img.save(font_path)
        print(f"Created placeholder: {font_path}")

def main():
    print("=== Xenoblade GBA Asset Builder ===")
    print(f"Assets dir: {ASSETS_DIR}")
    print(f"Generated dir: {GENERATED_DIR}")

    # Create generated directory
    os.makedirs(GENERATED_DIR, exist_ok=True)

    # Create placeholder assets for testing
    print("\n--- Creating placeholder assets ---")
    create_placeholder_assets()

    # Convert sprites
    print("\n--- Converting sprites ---")
    for asset in MANIFEST["sprites"]:
        print(f"\nConverting sprite: {asset['name']}")
        if not convert_sprite(asset):
            print(f"Failed to convert {asset['name']}")

    # Convert tilesets
    print("\n--- Converting tilesets ---")
    for asset in MANIFEST["tilesets"]:
        print(f"\nConverting tileset: {asset['name']}")
        if not convert_tileset(asset):
            print(f"Failed to convert {asset['name']}")

    # Convert font
    print("\n--- Converting font ---")
    if not convert_font():
        print("Failed to convert font")

    print("\n=== Asset build complete ===")

if __name__ == "__main__":
    main()