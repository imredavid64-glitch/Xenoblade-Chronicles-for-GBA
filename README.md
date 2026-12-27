# Xenoblade Chronicles GBA - Top-Down Pixel Art Style

**An original Xenoblade-inspired game for Game Boy Advance**
> Built as a homage to Monolith Soft's masterpiece, reimagined with a top-down pixel art aesthetic.

## Overview

This is an original game inspired by Xenoblade Chronicles, designed specifically for the Game Boy Advance hardware. Instead of a direct port, this reimagines the series' core concepts in a top-down, pixel art style:

- **World**: A colossal titan's body serving as the overworld, with four distinct regions
- **Combat**: Real-time with aggro system and cooldown-based Arts
- **Mechanics**: Sword that shows the future, treasure hunting, and character growth

## Features

### World Structure
- **Four Titan Regions** (inspired by Xenoblade's three titans):
  1. **Primus Titan** - Forest regions with ancient ruins
  2. **Secundus Titan** - Desert wastes and buried cities
  3. **Tertius Titan** - Mountain peaks and sky islands
  4. **Quintus Titan** - Underground caverns and lava fields

### Combat System
- Real-time movement on a grid
- **Aggro System**: Enemies target based on threat level
- **Arts System**: 8 special abilities with cooldown timers
- Each Art has different damage, range, and cooldown
- **Reaction chain**: Break → Topple → Daze, plus Launch → Smash (a launched enemy floats and takes 7/4 damage)
- **Party gauge** (A+L = Chain Attack at 100; A+R = revive a downed ally for 34)
- **Chain Attack**: one link per ally pair, multiplier grows per link (+affinity stars, +reaction Arts); chains of 2+ links end with a Chain Finale (25% of total chain damage to every surviving enemy)
- Tension, positional bonuses, status effects, Visions and multi-phase bosses

### Character Progression
- Level-based growth (HP, ATK, DEF)
- Equipment system: Weapons affect Art bonuses
- Skill points to unlock new Arts

## Project Structure

```
XenobladeGBA/
├── Makefile              # Build system for devkitARM
├── src/
│   ├── engine/
│   │   ├── gba.h         # Hardware definitions and utilities
│   │   ├── graphics.c    # OAM, palette, DMA helpers
│   │   └── startup.s     # ARM assembly startup code
│   └── game/
│       ├── game.h        # Game structures and declarations
│       ├── main.c        # Main game loop and state manager
│       └── player.c      # Player movement and combat
├── tools/
│   └── assets/
│       ├── convert_font.py   # Bitmap font converter
│       └── convert_sprites.py # Sprite/tileset converter
└── assets/
    └── romfs/              # Read-only game data
```

## Building

### Requirements

1. **devkitARM** - ARM toolchain for GBA
2. **Python 3.10+** with PIL/Pillow
3. **make**

### Setup

```bash
# Install devkitARM (Linux/macOS)
# See: https://devkitpro.org/wiki/devkitARM_Installation

# Or on Windows via winget:
winget install Arm.ArmGnuToolchain

# Or install mGBA emulator:
winget install JeffreyPfau.mGBA
```

### Build Commands

```bash
# Build the ROM
make

# Run in mGBA emulator
make run

# Debug build with symbols
make debug

# Clean build artifacts
make clean

# Release build
make release
```

## Development Tools

### Asset Pipeline

The project includes Python tools for converting assets:

```bash
# Convert a font atlas (128x128 PNG) to C arrays
python tools/assets/convert_font.py assets/fonts/font_atlas.png src/generated/

# Convert sprites to GBA tile format
python tools/assets/convert_sprites.py assets/sprites/player.png src/generated/ player
```

### Asset Format Guidelines

- **Tiles**: 8x8 pixels, 4bpp (16 colors per tile)
- **Sprites**: 16x16 pixels for player characters
- **Palettes**: 16-color GBA mode (15-bit RGB)

## Hardware Notes

### Memory Map
- **ROM**: 8MB max (0x08000000-0x09FFFFFF)
- **EWRAM**: 256KB (0x02000000-0x0203FFFF)
- **IWRAM**: 96KB (0x03000000-0x03007FFF)
- **VRAM**: 96KB (0x06000000-0x06017FFF)

### Display Modes
- Uses Mode 0: Normal BG Mode 0
- Hardware sprites (OBJ) for player and enemies
- 240x160 resolution

## Xenoblade Inspiration

This project draws inspiration from Xenoblade Chronicles:
- Open overworld exploration
- Real-time combat with tactical elements
- Character relationships and story
- Treasure hunting and crafting

**All characters, story elements, and art are original creations.** No copyrighted material from Monolith Soft or Nintendo is used.

## License

This is a fan project, created for educational purposes. Not for commercial use.

## Credits

- **Design & Code**: Based on Xenoblade Chronicles concepts by Monolith Soft
- **GBA Development**: Built with devkitARM and GCC for ARM
- **Tools**: Python 3 with PIL/Pillow for asset processing

---

*Powered by Claude Code - An AI assistant from Anthropic*