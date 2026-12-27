/* Shared asset struct types.  Generated files (src/gen) define const instances of these;
 * the engine (gfx.c / map.c / actor.c ...) consumes them.  See docs/DESIGN.md for the contract. */
#ifndef ASSETS_H
#define ASSETS_H
#include "gba.h"

/* ---- OBJ sprite sheet: nframes frames, each w_tiles x h_tiles, 1D-mapped, 4bpp.
 * gfx_lz = BIOS-LZ77 of (nframes * w_tiles*h_tiles * 32) bytes; frame f starts at tile f*w_tiles*h_tiles,
 * tiles inside a frame are row-major (tile (tx,ty) = ty*w_tiles+tx), i.e. what image_to_tiles4() gives
 * for the frame image.  pal = 16 colours (RGB555), entry 0 transparent. */
typedef struct SpriteSheet {
    const u32 *gfx_lz;
    const u16 *pal;
    u8 w_tiles, h_tiles;   /* 2x4 = 16x32 px, 4x4 = 32x32, 8x8 = 64x64 ... */
    u8 nframes;
    u8 shape_size;         /* gba.h enum: SPR_16x32, SPR_32x32, SPR_64x64 ... */
} SpriteSheet;

/* ---- 8bpp letterboxed still (cutscenes, title, battle backdrops).  240x112 px = 30x14 tiles.
 * tiles_lz: LZ77 of ntiles*64 bytes (deduped, tile 0 = blank).  map_lz: LZ77 of 30*14 u16 tile indices.
 * pal: 240 colours (palette entries 0..239).  Loaded into charblocks 1-2 on BG1 (8bpp). */
typedef struct Still {
    const u32 *tiles_lz;
    const u32 *map_lz;
    const u16 *pal;
    u16 ntiles;
} Still;

/* ---- Tile map (Colony 9 square, lab ...).  Metatile = 16x16 px = 2x2 BG tiles.
 * meta[m*4 + {0:TL,1:TR,2:BL,3:BR}] are BG tilemap entries (tile | hflip<<10 | vflip<<11 | palbank<<12),
 * tile indexes relative to the tileset loaded at charblock 1 (max 1024 tiles).
 * ground: BG1 (below actors), over: BG2 (above actors, id 0 = empty).  Both w*h u16 metatile ids,
 * LZ77-compressed (decompressed to EWRAM at map load).  attr[m] per metatile (see MA_*): a cell is
 * solid if attr[ground] | attr[over] has MA_SOLID.  Metatile 0 is always "empty/blank". */
#define MA_SOLID   0x01
#define MA_WATER   0x02   /* solid for walking, purely cosmetic hint */
#define MA_DOOR    0x04   /* walking onto it may trigger a warp (marked by map script, not by attr) */
#define MA_SHADOW  0x08   /* actors drawn dimmed here (future) */

typedef struct TileMap {
    const u32 *tiles_lz;
    u16 ntiles;
    const u16 *pal;            /* 256 u16: BG banks 0..11 art, banks 12..15 are overwritten by the engine UI */
    const u16 *meta;           /* nmeta*4 */
    const u8  *attr;           /* nmeta */
    u16 nmeta;
    u16 w, h;                  /* in metatiles */
    const u32 *ground_lz;
    const u32 *over_lz;
    const u16 *pal_alt;        /* optional alternative palette (e.g. attack/dusk), same layout, may be 0 */
} TileMap;

/* ---- Portrait: 64x64 4bpp OBJ (SPR_64x64 = 64 tiles).  nexpr expressions, each a 64x64 image. */
typedef struct Portrait {
    const u32 *gfx_lz;     /* nexpr * 64 tiles */
    const u16 *pal;        /* 16 colours */
    u8 nexpr;
} Portrait;

#endif
