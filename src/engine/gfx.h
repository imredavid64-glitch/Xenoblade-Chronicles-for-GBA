/* Graphics layer: frame commit, OAM shadow, deferred VRAM uploads, fades, EWRAM pool,
 * sprite-sheet runtime cache, stills.  See docs/DESIGN.md for the VRAM layout.
 *
 * Frame protocol (all VRAM/OAM/register writes for a frame happen in gfx_flush(), right after VBlank):
 *     for (;;) { gfx_frame_begin();   // wait vblank + flush + input
 *                game logic;          // fills OAM shadow, queues uploads, sets scroll shadow
 *     }
 */
#ifndef GFX_H
#define GFX_H
#include "gba.h"
#include "assets.h"

/* VRAM layout (charblock / screenblock numbers) */
#define CBB_TEXT      0      /* BG0 4bpp text canvas + UI tiles */
#define SBB_TEXT      7      /* BG0 32x32 map */
#define CBB_ART       1      /* BG1/BG2 tileset (4bpp, <=1024 tiles spans cb1+cb2) or 8bpp still */
#define SBB_GROUND    24     /* BG1 64x32 -> sbb 24,25 */
#define SBB_OVER      26     /* BG2 64x32 -> sbb 26,27 */
#define SBB_BG3       28     /* BG3 32x32 */

/* fixed BG0 text-canvas tile range */
#define TEXT_TILE0    1      /* tile 0 stays blank */
#define TEXT_CANVAS_W 30     /* tiles */
#define TEXT_CANVAS_H 8
#define TEXT_CANVAS_Y 96     /* screen y of the canvas top (BG0 map rows 12..19) */
#define TEXT_CANVAS_TILES (TEXT_CANVAS_W * TEXT_CANVAS_H)

/* Palette banks */
#define PAL_BG_UI     12     /* UI frame/battle colours (engine) */
#define PAL_BG_TEXT   15     /* entries 240..255: never touched by stills (0..239) or maps (0..191) */
#define PAL_OBJ_UI    0
#define PAL_OBJ_FX    1
#define PAL_OBJ_PORTRAIT 2     /* dialogue portrait; sheets are allocated from bank 3 */

/* OBJ tile map: 0..63 portrait slot, 64..127 UI (cursor, shadow, ...), 128.. dynamic */
#define OBJ_TILE_PORTRAIT 0
#define OBJ_TILE_UI       64
#define OBJ_TILE_DYN      128

/* ---- scroll / register shadows, committed by gfx_flush() */
typedef struct { s16 x, y; } Scroll;
extern Scroll g_scroll[4];
extern u16 g_dispcnt;
extern u16 g_bgcnt[4];

/* ---- frame */
void gfx_init(void);
extern u32 g_playtime;                /* frames elapsed (one per gfx_frame_begin) */
void gfx_frame_begin(void);        /* vblank wait, flush, input_poll */
void gfx_flush(void);

/* ---- fade (hardware BLDY).  mode: 0 black, 1 white */
void gfx_fade_to(int level16, int frames, int white);   /* level 0 = visible .. 16 = fully faded */
bool gfx_fading(void);
void gfx_fade_set(int level16, int white);
void gfx_update(void);                /* advances fades/shake; call once per frame (done in frame_begin) */
void gfx_shake(int amount, int frames);
extern s16 g_shake_x, g_shake_y;

void text_flush(void);                /* text.c: queues the canvas upload when dirty (called by gfx_flush) */

/* ---- deferred VRAM copies (src must stay valid until the next flush) */
void gfx_queue_copy(volatile void *dst_vram, const void *src, u32 bytes);

/* ---- OAM shadow */
void oam_begin(void);
/* position = top-left of the sprite in screen px; returns false when OAM is full */
bool oam_add(int x, int y, int shape_size, int tile, int pal, int prio, int flags);
void oam_dims(int shape_size, int *w, int *h);
#define OAMF_HFLIP 0x1000
#define OAMF_VFLIP 0x2000
#define OAMF_ALPHA 0x0400

/* ---- EWRAM pool (scene lifetime) */
void *pool_alloc(u32 bytes);
void  pool_reset(void);
u32   pool_free_bytes(void);

/* ---- OBJ tile / palette allocation */
void obj_reset(void);
int  obj_tiles_alloc(int ntiles);          /* returns first tile index, -1 if full */
int  obj_pal_alloc(const u16 *pal16);      /* copies pal into a free bank (dedupes by pointer), returns bank */
void gfx_set_fx_pal(const u16 *pal16);     /* registers the shared FX palette (bank 1) */
extern int g_obj_tiles_used;

/* ---- sprite sheet runtime: decompressed into the pool, frames streamed to a VRAM slot */
typedef struct SheetRT {
    const SpriteSheet *sh;
    const u8 *data;        /* decompressed frames */
    u16 frame_bytes;
    u8  pal;               /* obj palette bank */
} SheetRT;
SheetRT *sheet_load(const SpriteSheet *sh);            /* pool-allocated; palette bank assigned */
int  sheet_frame_tiles(const SheetRT *rt);             /* tiles per frame */
void sheet_upload(const SheetRT *rt, int frame, int dst_tile);  /* queue frame -> OBJ tile slot */

/* ---- loaders */
void bg_load_tiles4(const u32 *lz, int cbb, int first_tile);   /* LZ77 -> VRAM */
void bg_load_pal(int first_entry, const u16 *src, int n);
void obj_load_pal(int first_entry, const u16 *src, int n);
void screen_clear_map(int sbb, u16 entry, int nsbb);

/* ---- stills (8bpp letterboxed backdrop on BG1, 240x112, y offset 24) */
void still_show(const Still *s);       /* display is blanked inside; leaves BG1 configured in 8bpp */
void still_hide(void);

#endif
