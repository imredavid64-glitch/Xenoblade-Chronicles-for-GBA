# Xenoblade GBA — design & asset contracts

A Golden-Sun-styled Xenoblade Chronicles vertical slice for the Game Boy Advance.
Freestanding C (arm-none-eabi-gcc 13, no libc), built by `make`. ROM up to 32 MB, IWRAM 32 KB, EWRAM 256 KB.

**Slice story (original dialogue, Xenoblade characters/events):** title → intro cinematic (Bionis & Mechonis)
→ Shulk's lab (Reyn, Fiora) → Colony 9 square (talk to people) → Mechon attack cutscene → Monado vision
→ battle vs. Mechon (Arts, vision warnings) → aftermath → end card.

## 0. Tool contract (everyone)

* Python 3.14 + Pillow + numpy only. ffmpeg is on PATH. Run generators from the repo root.
* Generators live in `tools/art/build_*.py` and `tools/audio/build_audio.py`; `python tools/build_assets.py` runs
  them all. They **write only to `src/gen/`** (plus previews in `tools/preview/`), deterministically, using
  `tools/gbalib.py` (`Emitter`, `lz77`, `image_to_tiles4/8`, `quantize_rgba`, `dedupe_tiles4`, `preview_sheet`).
* Generated C includes `"gba.h"` and `"assets.h"` (struct types in `src/engine/assets.h`). Public names are
  listed per section below — **do not rename them**; the game code is being written against them in parallel.
* Build: `make rom` (needs `src/game/main.c` etc. to exist; use `make rom TARGET=x BUILD=build_x SRC_DIRS="…"`
  to build a private test ROM from other directories without touching the game).
* Headless emulator test (works on a locked desktop): `python tools/test/run.py "<plan>" --rom foo.gba`
  e.g. `"30:SHOT:a;60:KEY:START;120:SHOT:b;200:WAV:snd:240"`. Frames are 60/s; screenshots land in
  `tools/test/out/<name>.png` (2x), audio in `<name>.wav` (32768 Hz stereo, captured from mGBA's Direct Sound
  emulation).  Look at PNGs with the Read tool.  Do NOT use the GUI mGBA or `powershell -ExecutionPolicy Bypass`.
* Do not edit files outside your own area (listed per section).  Don't run `make clean`.

## 1. Visual style guide (characters + environment must match)

Golden Sun (GBA) look: bright, saturated but warm, oblique 3/4 top-down view, soft shading, lots of small
detail (plants, props, roof tiles), characters with large readable heads/hair and tiny hands.
* Light from the **top-left**. Shadows are *hue-shifted* (towards blue/purple), highlights towards warm
  yellow — never pure grey/black shading.
* Sprites: 1px outline in a dark, **colour-matched** tone (e.g. dark brown for skin/hair, dark blue-purple for
  armour), never pure black.  3-tone shading per material (highlight / base / shadow) + a rim light on the
  top-left edge.  Tiles/backgrounds: no outlines, shading by value steps.
* Colony 9 palette: cream/sandstone walls, steel-blue and terracotta roofs, white marble, teal metal trim,
  lush green vegetation, golden sunlight; the Bionis' enormous metallic body is visible in the sky.
  Attack variant: orange/red sky, smoke, firelight.
* Xenoblade identity: Shulk — spiky blond-brown hair, red headband/scarf-less tunic in red/white/blue with
  gold trim (Monado-user look: red tunic, blue gloves optional); Reyn — big, red-brown hair, heavy tan/orange
  armour; Fiora — long dark-brown ponytail, light-blue/teal tunic with white; Dunban — short dark hair, red
  scarf-wrap, dark grey/black tunic, right arm bandaged; Dickson — tan/olive uniform, goatee, moustache;
  Mechon M71 — grey/steel body, yellow-orange single glowing eye, bulky humanoid with sword-arm;
  The Monado — blade of cyan-white light with a pink-magenta energy core.

## 2. Memory & VRAM layout (engine-owned; art must fit)

```
VRAM  0x06000000  CBB0  BG0 4bpp  text/dialogue canvas (engine)            SBB7  BG0 map (32x32)
      0x06004000  CBB1-2  BG1/BG2 tileset (4bpp, ≤1024 tiles)  OR  8bpp Still (30x14 tiles)
                                                                           SBB24-25 BG1 ground 64x32
                                                                           SBB26-27 BG2 over 64x32
      0x0600C000  CBB3 (tiles 0-255 only; SBB28-31 sit at 0xE000..)         SBB28 BG3 (32x32)
      0x06010000  OBJ 1D 1024 tiles = 32 KB, dynamically slotted by the engine
PALRAM BG : banks 0..11 art (tileset/Still uses entries 0..239), 12 = UI frame, 13 = battle UI, 15 = text (entries 240..255)
PALRAM OBJ: bank 0 = UI/cursors, 1 = effects (shared), 2 = portrait, 3..15 dynamic: one bank per loaded SpriteSheet/Portrait
```
Everything ships in ROM LZ77-compressed (BIOS SWI 0x11/0x12, VRAM-safe) and is decompressed on demand.
IWRAM holds only hot code + the ADPCM mix state; EWRAM holds map layers (≤8 KB), the OAM/text shadow and
audio ring buffers. Static allocation only (no malloc).

## 3. Character art contract  (`tools/art/build_chars.py` → `src/gen/chars.{c,h}`)

All 4bpp, one 16-colour palette per sheet (index 0 = transparent), 1D OBJ mapping.  Declared in `chars.h` as
`extern const SpriteSheet spr_<name>;` / `extern const Portrait por_<name>;`.

**Overworld** (16x32 px, `SPR_16x32`, 8 tiles/frame, 12 frames for heroes, 9 for NPCs) — `spr_shulk, spr_reyn,
spr_fiora, spr_dunban` (12 frames) and `spr_dickson, spr_npc_a, spr_npc_b, spr_npc_c, spr_npc_d` (9 frames; the four
`npc_*` are generic Colony 9 townsfolk: older man, woman, kid, soldier).
Frame order (right-facing = h-flip of the left frames, done by the engine):
`0 down_idle,1 down_walk1,2 down_walk2, 3 up_idle,4 up_walk1,5 up_walk2, 6 side_idle,7 side_walk1,8 side_walk2`
(walk cycle = idle,walk1,idle,walk2) and heroes also `9 surprised (down view, arms up), 10 kneel/hurt,
11 attack (side, swing)`.  Sprites stand with feet on the bottom row; hotspot is bottom-centre.

**Battle** (Golden-Sun-style battle view — party seen from behind/three-quarter at the bottom, enemies facing the
camera at the top).  `spr_b_shulk, spr_b_reyn, spr_b_fiora` : 32x32 (`SPR_32x32`, 16 tiles/frame), frames:
`0 idle0, 1 idle1, 2 windup, 3 strike, 4 recover, 5 hurt, 6 art_cast0, 7 art_cast1, 8 victory0, 9 victory1,
10 down`.  Enemies 64x64 (`SPR_64x64`): `spr_e_m71` (frames `0 idle0,1 idle1,2 attack,3 hurt`), `spr_e_m71_elite`
(palette swap/extra armour of the same, same frames), `spr_e_faced` (bigger-looking boss "Faced Mechon" variant,
same frames).

**Effects** (shared palette, OBJ bank 1): `spr_fx_slash` (32x32 ×4 frames), `spr_fx_hit` (16x16 ×4),
`spr_fx_monado` (32x32 ×4, cyan/magenta ring/glow), `spr_fx_heal` (16x16 ×4), `spr_fx_boom` (32x32 ×6),
`spr_fx_warn` (16x16 ×4, red exclamation/"vision" marker), `spr_ui_cursor` (16x16 ×2 pointing hand/arrow),
`spr_shadow` (16x8 ×1, soft oval).  All fx use the **same 16-colour palette** `pal_fx` (declared
`extern const u16 pal_fx[16];`; the `.pal` of each fx sheet points to it).

**Portraits** (64x64, `SPR_64x64`, one 16-colour palette per character, 4 expressions
`0 neutral, 1 happy, 2 serious/angry, 3 sad/shocked`): `por_shulk, por_reyn, por_fiora, por_dunban, por_dickson`
plus `por_npc` (generic townsperson, 2 expressions).  Bust shot, facing 3/4 right (they sit on the left of the
text box), Golden-Sun-like anime shading, readable at 64x64.  Also `por_blank` isn't needed.

Verification: write `tools/preview/chars_*.png` (4x nearest contact sheets, magenta background) and **look at
them**; iterate until they look good.  Also emit the shared helper API for the generator itself as you like.

## 4. Environment art contract  (`tools/art/build_env.py` → `src/gen/env.{c,h}`, `src/gen/marks.h`)

**Tile maps** (`TileMap`, see assets.h): `map_lab` (Shulk's research lab interior, ~20x14 metatiles, cluttered:
Monado display case, workbenches, blueprints, bookshelves, window with Bionis view), `map_square` (Colony 9
residential plaza + market stalls, ~48x36 metatiles, houses with detailed roofs, a fountain, planters, stairs,
a gate/archway, balconies, laundry lines, Bionis in the distance as a *BG3 backdrop is not available* so paint
sky/Bionis into the top rows of the ground layer), both with `pal` (day) and `pal_alt` (attack/dusk variant for
`map_square`; `map_lab` pal_alt may be 0).  Walkable areas must be unambiguous; every building footprint is
solid via `attr`; things the player walks *behind* (roof overhangs, tree canopies, awnings, gate top) go on the
`over` layer.  Use ≤ 12 palette banks, ≤ 1024 unique tiles (dedupe with flips), and keep both LZ77 maps small.

`marks.h` — `#define` metatile coordinates (x,y), these exact names:
```
LAB_W LAB_H  SQ_W SQ_H                          (map sizes in metatiles)
LAB_START_X/Y  LAB_EXIT_X/Y(door tile to step on)  LAB_REYN_X/Y  LAB_FIORA_X/Y  LAB_MONADO_X/Y (stand in front of case)
SQ_FROM_LAB_X/Y (in front of lab door, outside)  SQ_LAB_DOOR_X/Y (door tile)  SQ_CENTER_X/Y
SQ_NPC1_X/Y … SQ_NPC6_X/Y (stand spots)  SQ_GATE_X/Y (gate where the player is blocked until the attack)
SQ_FIORA_X/Y  SQ_DUNBAN_X/Y  SQ_MECHON1_X/Y SQ_MECHON2_X/Y SQ_MECHON3_X/Y (open-ground battle/landing spots)
SQ_CAM_ATTACK_X/Y (nice camera focus point for the attack cutscene)
```
All markers must be on walkable, non-solid cells (except the door tiles).

**Stills** (`Still`, 240x112, 8bpp, ≤240 colours, painted with soft gradients/dither, Golden-Sun-quality
illustrated backdrops): `still_title` (game logo "XENOBLADE" + sub-line "GBA CHRONICLES" over a heroic
Bionis/Mechonis sunrise ocean-plains scene with Shulk's silhouette holding the Monado), `still_titans` (Bionis
and Mechonis locked in battle, vast scale, the sea below), `still_monado` (Monado blade close-up glowing, cyan/
magenta), `still_dawn` (Colony 9 skyline at dawn with Bionis behind), `still_attack` (Mechon dropships over a
burning Colony 9), `still_vision` (red-tinted, distorted vision of Fiora in peril, silhouette of a Mechon blade),
`still_aftermath` (smoky Colony 9, sunrise breaking), `bg_battle_c9` (battle backdrop: Colony 9 street under a
fiery sky, front-facing, big perspective floor — the lower ~40% is the ground where the party stands),
`bg_battle_lab` is NOT needed.

Names: `extern const TileMap map_lab, map_square; extern const Still still_title, …;`
Verification: render `tools/preview/map_square.png` (full map composite incl. over layer, **no engine needed** —
rebuild it from the generated data or the source image) and every still as PNG; **look at them and iterate**.

## 5. Audio contract  (`tools/audio/*`, `src/engine/audio.c`, `src/gen/audio_data.c`, `src/gen/audio_ids.h`)

API: `src/engine/audio.h` (already present — implement exactly it; do not change signatures).  IDs in
`src/gen/audio_ids.h` (regenerated by `build_audio.py`; **keep every existing enum name**, you may add more).
Direct Sound, DMA1+Timer0 for music (channel A), DMA2 for SFX (channel B), 13379 Hz mono, 224 samples/frame
(timer period 1254 cycles = exactly one VBlank), 4-bit IMA-ADPCM streamed from ROM, decoded in the VBlank IRQ
(IWRAM ARM code) into a double buffer — no libc/64-bit math/division.  Music ≤ ~20 s loop each;
the importer (`assets/music_src/*.{mp3,ogg,wav,flac,...}` via ffmpeg → mono 13379 Hz → 4-bit ADPCM, optional
loop points from a `name.loop` sidecar) takes precedence over the synthesized original of the same id name
(e.g. `assets/music_src/colony9.*` replaces `MUS_COLONY9`).  Originals are synthesized offline in Python
(additive/FM/chip instruments, chord progressions, drums, reverb-lite) — evocative of the *role* of each track
(orchestral heroic, tense, battle drive, quiet piano …), **not** transcriptions of copyrighted scores.

## 6. Engine/game API (me)

`src/engine/`: gba.h, startup.s, linker.ld, irq.c, runtime.c, audio.{h,c}, gfx.*, text.*, map.*, actor.*, script.*, save.*;
`src/game/`: scenes, dialogue data, battle.  (Agents: don't edit.)
