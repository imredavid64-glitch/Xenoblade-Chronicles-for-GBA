# Xenoblade GBA - Project Summary

## What Was Built

An **original Xenoblade-inspired Game Boy Advance homebrew game** in top-down pixel art style, featuring:

### Core Engine (`src/engine/`)
- **gba.h** - Hardware definitions for GBA registers, DMA, OAM, palettes
- **graphics.c** - Sprite (OAM) management, palette loading, DMA helpers
- **startup.s** - ARM assembly startup code for memory initialization
- **linker.ld** - GBA memory map (ROM: 16MB, EWRAM: 256KB, IWRAM: 96KB)

### Game Systems (`src/game/`)
- **main.c** - Main game loop with title, overworld, combat, pause states
- **game.h/c** - Core game structures and world management
- **player.c** - Player movement, stats, future-sight mechanic
- **combat.c** - Real-time combat with aggro system and Arts cooldown
- **enemies.h** - 6 enemy types with unique stats and AI
- **world.h** - Four Titan regions, treasure system, item database
- **dialogue.h** - Character dialogue system with portraits
- **save.c** - EEPROM save system with checksums

### Tools (`tools/assets/`)
- **convert_font.py** - Bitmap font atlas → GBA C arrays
- **convert_sprites.py** - Sprite sheet → GBA 4bpp tile format

### Assets (`assets/`)
- **romfs/** - Read-only game asset directory (to be populated)

## Key Xenoblade Mechanics Implemented

1. **Future Sight/Sword Mechanic** - `sword_offset` tracks future vision power
2. **Aggro System** - Enemies target based on threat level
3. **Arts System** - 8 special abilities with cooldown timers
4. **Chain Attack / Party Gauge** - 3-stock gauge (each stock adds a round of links), link multiplier, Chain Finale, A+R revive, Launch/Smash reactions
4b. **Encounters** - level tags + level-difference damage modifiers on field monsters; packs of up to 3 enemies
4c. **Monado Arts** - Shulk's eight art slots are all Monado/support arts (Speed, Cyclone, Enchant, Armor, Buster, Purge, Shield, Back Slash); the Monado gauge and Visions are in `battle_flow.c`
4d. **Trade & Affinity** - affinity now rises from play: `aff_party_gain(mask, n)` (prog.c) is called on battle wins (`world.c`, +1, +3 vs. tough foes) and quest completion (`story.c`, +3 side / +5 main). Colony 6 rubble piles (`explore.c`) take gold or spare materials toward per-stage targets (300/600/1000/1500/2500); completing a stage rebuilds its tiles, adds reputation, and stage 5 awards an Ether Conductor. SHOP gains a TRADE entry (`fieldmenu.c`): 9 barter recipes plus CLAIM REWARDS for reputation ranks. All trade/reward ids must be <= 82 (inventory only stores ids 1..82). No new save fields.
4e. **Visible field enemies (no random encounters)** - `world.c` places 3+2*rate monsters (cap 12) across each field map. They idle/wander near home, notice the party by sight cone (6 tiles, walls block), sound (4 tiles radius) or ether (8 tiles, strong foes), show "!" and chase, and a touch starts the battle. They lose interest after a while ("?"), walk home, and are leashed to their area. Beaten monsters stay down (the layout is cached per map in `s_fe_save`) and respawn out of sight after a delay; Elders (uniques) appear named. After a battle or retreat there is a grace period where nothing aggros. Towns (rate 0) and scripted scenes spawn none. Step-based random encounters were removed.
5. **Treasure Hunting** - Collectible items across 4 regions
6. **Open World** - Non-linear exploration of Titan body sections

## Region Map

| Region | Theme | Notable Features |
|--------|-------|------------------|
| Primus Titan | Forest/Ruins | Sword of Awakening, Guardian Shield |
| Secundus Titan | Desert | Sun Ring, Desert Sandals |
| Tertius Titan | Peaks/Sky | Frost Blade, Ice Crown |
| Quintus Titan | Caverns/Lava | Magma Gauntlets, Lava Sword |

## Build Instructions

```bash
# Install devkitARM (if not available)
# Then:
make        # Build the ROM
make run    # Launch in mGBA
make clean  # Clean build artifacts
```

## Next Steps (When Toolchain Available)

1. Create sample sprite sheets (256x256 for player, enemies)
2. Create tilesets for each region
3. Run asset converters: `python tools/assets/convert_sprites.py ...`
4. Build and test in mGBA emulator

## GBA Technical Details

- **Display Mode**: 0 (Normal BG + OBJ)
- **Resolution**: 240x160
- **Sprites**: Up to 128 hardware sprites
- **Colors**: 16-color palettes (4bpp)
- **Memory**: Optimized for GBA constraints