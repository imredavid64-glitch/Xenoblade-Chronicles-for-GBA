# Expansion — shared contract (read first, every worker)

Four workers edit this tree **at the same time**. Stay inside your own files; if you need a hook elsewhere, make a
minimal *additive* `Edit` (never overwrite a whole file you don't own, never reformat). Re-read a file right before
editing it — someone else may have changed it.

## Tooling
* Python: `C:\Users\david\AppData\Local\Python\pythoncore-3.14-64\python.exe` (plain `python` is a broken Store stub).
  The Makefile already uses it (`$(PYTHON)`).
* **Never run `tools/build_assets.py` or `make assets`** (it runs every generator and would race the others).
  Run only *your own* generator scripts directly, e.g. `python tools/audio/build_audio.py`.
* **Build into a private dir** so you don't clobber others:
  `make rom TARGET=<yourname> BUILD=build_<yourname>` (produces `<yourname>.gba`, runs gbafix). Zero warnings expected.
  A transient compile error in a file you don't own = someone mid-edit; wait 30 s and retry, don't "fix" it.
* Headless emulator tests: `python tools/test/run.py "<plan>" --rom <yourname>.gba` (see docs/DESIGN.md §0). Look at
  the PNGs it writes with the Read tool. Prefer testing; the game has never been run end-to-end since the last session's
  options/pickups/bestiary/collection/NG+ work — if you see that crash, report it (or fix it if it's in your area).
* Don't run `make clean`. Don't touch `xenoblade.gba` / `build/` (the integrator builds those).
* Memory: ROM max 32 MB (now 10.6 MB), IWRAM 32 KB (check `make size`), EWRAM 256 KB, OAM 128, static allocation only.
  Freestanding C, no libc, `bios_div`/`bios_mod` for division. Style: match the surrounding code.
* **Originality:** all *new* characters, creatures, places, songs and dialogue must be original creations (new names,
  new designs, new melodies). Do not copy lyrics/melodies/scripts from any existing game. Keep the existing cast as is.

## Save extension area (already wired)
`SaveData.x[448]`, packed by `xsave_pack`/`xsave_unpack`/`xsave_reset` (`src/game/xsave.c`). Each owner implements
`xs_party / xs_world / xs_prog(u8 *region, int mode)` in `x_party.c / x_world.c / x_prog.c` and uses only its slice:
party 96 bytes, world 224 bytes, progression 128 bytes. Modes: `XS_RESET` (new game; `region` is NULL), `XS_NGP`
(new game+: keep progression, `region` NULL), `XS_PACK`, `XS_UNPACK`. Quest table may grow to `QMAX` = 200 (change
`story_ids.h` only if you must exceed; save layout allows 224). Story flags `g_flags` is a u32 and is mostly used —
store new booleans in your own xs region instead.

## Ownership
| Worker | Owns (may freely edit) |
|---|---|
| **MUSIC** | `tools/audio/*`, `src/engine/audio.c/.h`, `src/gen/audio_*` (generated), music hooks in `world.c` (`map music` table only) |
| **PARTY** (party + battle) | `src/game/battle*.c/.h`, `battle_data.c`, `x_party.c`, `tools/art/chars_*.py`, `build_chars.py`, `build_enemies.py`, `src/gen/chars.*`, `src/gen/enemy_data.*` |
| **WORLD** (world, quests, cutscenes, exploration) | `src/game/world.c/.h`, `story*.c/.h`, `storydata.c`, `story_ids.h`, `story_scenes.h`, `mapdefs.h`, `x_world.c`, `tools/art/env_*.py`, `build_env.py`, `src/gen/env.*`, `src/gen/world_data.*`, `src/engine/map.c`, `script.c/.h`, `actor.c/.h` |
| **PROG** (progression / menus / items) | `src/game/inv.c/.h`, `fieldmenu.c/.h`, `x_prog.c`, `tools/art/build_items.py`, `src/gen/item_data.*`, `save.c/.h` |

Shared/integration files — edit only additively and tell the others via the interface below: `main.c`, `Makefile`.

## Cross-worker interfaces (agreed up front — implement your side exactly)

**PARTY provides** (declare in `inv.h`-independent header `src/game/party.h`, created by PARTY first thing):
```c
#define NCHAR 7                       /* 0 SHULK 1 REYN 2 FIORA 3 DUNBAN 4 MELIA 5 TESS 6 PIP  (ids = existing order + 2 new) */
extern u8 g_recruited;                /* bitmask of characters who have joined (bit = char id); saved in xs_party.
                                         new game: SHULK|REYN|FIORA only (see PARTY for current behaviour) */
extern u8 g_party[3];                 /* active battle party (leader first), char ids */
void party_recruit(int ch);           /* set bit; WORLD calls from cutscenes via story hooks */
bool party_has(int ch);
void party_set_active(const u8 *ids, int n);   /* used by the party-switch menu */
```
Two NEW original party members: **TESS** — a calm long-range marksman/field medic (gun-blade rifle, heals + debuffs,
teal/cream travelling coat), and **PIP** — a small, round, fast-talking tinkerer creature with a huge wrench/hammer
(buffs, traps, damage-over-time; not a copy of any existing character design). Existing five keep their identities.
New in battle: leader swap during the fight (L/R shoulder cycles the controlled ally), a **tension** meter that
raises hit/crit & Art damage and affects Chain Attack, Monado Arts Speed/Cyclone/Enchant/Armor (so Shulk has all
8 slots of useful Monado arts incl. Buster/Purge/Shield), **front/side/back positional bonuses**, **aggro**
(sight/sound/ether-aggro flags on `EnemyDef` visible on the field), **art levels** (read from `g_art_lv[NCHAR][NART]`
owned by PROG — see below), per-character **talent arts**, and chain-attack link bonuses per affinity.

**PROG provides** (declared in `inv.h`):
```c
extern u8 g_art_lv[7][8];             /* art level 1..5 */
extern u8 g_aff[7][7];                /* pair affinity 0..255 (0-4 stars derived); symmetrical */
void aff_add(int a, int b, int amount);   /* battle/story/world calls this */
int  aff_stars(int a, int b);         /* 0..4 */
int  skill_bonus(int ch, int which);  /* aggregated skill-tree effect: which = SB_* enum (see inv.h) */
void xp_art_book(int ch, int art);    /* art points: PARTY calls on every Art use via prog_art_used(ch,art) */
void prog_art_used(int ch, int art);
```
PROG also owns the new menus: **Affinity chart**, per-character **skill trees**, **gem crafting**, **art levels /
art-point upgrades**, **party menu** (equip + set active party + view recruited), and the pause-menu wiring for
them in `fieldmenu.c`. `NCHAR`-sized arrays in `inv.c` must grow to 7 (PROG owns that change; use the literal 7 /
`NCHAR` from `party.h`). Until PARTY's `party.h` exists use `#ifndef NCHAR`.

**WORLD uses**: `party_recruit(ch)`, `aff_add(a,b,n)`, `g_recruited`, and exposes to the others:
```c
int  world_time_of_day(void);         /* 0 dawn 1 day 2 dusk 3 night */
int  world_weather(void);             /* 0 clear 1 rain 2 fog 3 ether-storm */
void world_hook_enemy(...)            /* (WORLD defines if needed; not required by others) */
```
Cross-file additions (trade/affinity pass): WORLD calls PROG's `aff_party_gain(mask, n)` from `world.c` (battle wins) and
`story.c` (quest completion); `explore.c` implements the Colony 6 rubble donate menu; the TRADE barter menu and reputation
reward claim live in PROG's `fieldmenu.c`. Inventory ids above 82 are not storable, so never use them in rewards or trades.

WORLD owns: day/night + weather, enemy aggro in the field (sight/sound), new maps/areas and secret areas, lots of
**explorable content** (see its brief), **side-quest volume + a quest board**, **Colony 6 reconstruction** (a hub
that visibly grows as you do tasks/donate items), unique (named) monsters, new **cutscenes** (script engine `Cmd`
macros in `script.h`), landmark discovery bonuses, secret areas, fishing/digging/gathering spots, etc.

**MUSIC** provides new tracks via `src/gen/audio_ids.h` (generated). WORLD maps music with the existing per-map
table in world.c (MUSIC may edit that table; WORLD may only append to it). MUSIC must keep every existing `MUS_*`/`SFX_*`
id name working. Time-of-day variants: MUSIC supplies `MUS_*_NIGHT` where useful; WORLD switches them.
