#include "gfx.h"

Scroll g_scroll[4];
u16 g_dispcnt;
u16 g_bgcnt[4];
s16 g_shake_x, g_shake_y;

/* ------------------------------------------------------------------ pools */
#define POOL_SIZE (104 * 1024)
static u8 s_pool[POOL_SIZE] ALIGN4 EWRAM_BSS;
static u32 s_pool_used;

void *pool_alloc(u32 bytes)
{
    bytes = (bytes + 3) & ~3u;
    if (s_pool_used + bytes > POOL_SIZE) return 0;
    void *p = s_pool + s_pool_used;
    s_pool_used += bytes;
    return p;
}
void pool_reset(void) { s_pool_used = 0; }
u32 pool_free_bytes(void) { return POOL_SIZE - s_pool_used; }

/* ------------------------------------------------------------ OAM shadow */
static ObjAttr s_oam[128] ALIGN4 EWRAM_BSS;
static int s_oam_n, s_oam_prev;

static const u8 s_shape[12] = {0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2};
static const u8 s_size[12]  = {0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3};
static const u8 s_dim_w[12] = {8, 16, 32, 64, 16, 32, 32, 64, 8, 8, 16, 32};
static const u8 s_dim_h[12] = {8, 16, 32, 64, 8, 8, 16, 32, 16, 32, 32, 64};

void oam_dims(int ss, int *w, int *h) { *w = s_dim_w[ss]; *h = s_dim_h[ss]; }

void oam_begin(void) { s_oam_n = 0; }

bool oam_add(int x, int y, int ss, int tile, int pal, int prio, int flags)
{
    if (s_oam_n >= 128) return false;
    int w = s_dim_w[ss], h = s_dim_h[ss];
    if (x <= -w || x >= SCREEN_W || y <= -h || y >= SCREEN_H) return true;   /* culled, not an error */
    ObjAttr *o = &s_oam[s_oam_n++];
    o->a0 = (u16)(OBJ_Y(y) | ((u32)s_shape[ss] << 14) | (flags & OBJ_ALPHA_MODE));
    o->a1 = (u16)(OBJ_X(x) | ((u32)s_size[ss] << 14) | (flags & (OBJ_HFLIP | OBJ_VFLIP)));
    o->a2 = (u16)(OBJ_TILE_ID(tile) | OBJ_PRIO(prio) | OBJ_PAL(pal));
    return true;
}

/* ------------------------------------------------------- deferred copies */
#define QMAX 40
static struct { volatile void *dst; const void *src; u32 words; } s_q[QMAX];
static int s_qn;

void gfx_queue_copy(volatile void *dst, const void *src, u32 bytes)
{
    if (s_qn >= QMAX) {                       /* queue overflow: flush synchronously */
        for (int i = 0; i < s_qn; i++) bios_cpuset32(s_q[i].src, (void *)s_q[i].dst, s_q[i].words);
        s_qn = 0;
    }
    s_q[s_qn].dst = dst;
    s_q[s_qn].src = src;
    s_q[s_qn].words = bytes >> 2;
    s_qn++;
}

/* ------------------------------------------------------------------ fade */
static int s_fade_cur, s_fade_tgt, s_fade_step_q8, s_fade_acc, s_fade_white;
static int s_shake_amt, s_shake_left;

void gfx_fade_set(int lv, int white)
{
    s_fade_cur = s_fade_tgt = lv;
    s_fade_white = white;
}

void gfx_fade_to(int lv, int frames, int white)
{
    if (white != s_fade_white && s_fade_cur == 0) s_fade_white = white;
    if (frames <= 0) { s_fade_cur = s_fade_tgt = lv; s_fade_white = white; return; }
    s_fade_tgt = lv;
    int d = lv - s_fade_cur;
    if (d < 0) d = -d;
    s_fade_step_q8 = (d << 8) / frames;
    if (s_fade_step_q8 < 1) s_fade_step_q8 = 1;
    s_fade_acc = 0;
    if (lv != 0) s_fade_white = white;
}

bool gfx_fading(void) { return s_fade_cur != s_fade_tgt; }

void gfx_shake(int amt, int frames) { s_shake_amt = amt; s_shake_left = frames; }

void gfx_update(void)
{
    if (s_fade_cur != s_fade_tgt) {
        s_fade_acc += s_fade_step_q8;
        int n = s_fade_acc >> 8;
        s_fade_acc &= 255;
        if (s_fade_cur < s_fade_tgt) { s_fade_cur += n; if (s_fade_cur > s_fade_tgt) s_fade_cur = s_fade_tgt; }
        else                          { s_fade_cur -= n; if (s_fade_cur < s_fade_tgt) s_fade_cur = s_fade_tgt; }
    }
    if (s_shake_left > 0) {
        int a = s_shake_amt;
        if (s_shake_left < 8) a = (a * s_shake_left) >> 3;
        g_shake_x = (s16)(a ? rand_range(2 * a + 1) - a : 0);
        g_shake_y = (s16)(a ? rand_range(2 * a + 1) - a : 0);
        s_shake_left--;
    } else {
        g_shake_x = g_shake_y = 0;
    }
}

/* ------------------------------------------------------------------ flush */
void gfx_flush(void)
{
    text_flush();
    for (int i = 0; i < s_qn; i++) bios_cpuset32(s_q[i].src, (void *)s_q[i].dst, s_q[i].words);
    s_qn = 0;

    for (int i = s_oam_n; i < s_oam_prev; i++) s_oam[i].a0 = OBJ_HIDE;
    s_oam_prev = s_oam_n;
    bios_cpuset32(s_oam, (void *)MEM_OAM, 128 * 8 / 4);

    REG_DISPCNT = g_dispcnt;
    for (int i = 0; i < 4; i++) {
        REG_BGCNT(i) = g_bgcnt[i];
        int sx = g_scroll[i].x, sy = g_scroll[i].y;
        if (i != 0) { sx += g_shake_x; sy += g_shake_y; }
        REG_BGHOFS(i) = (u16)sx;
        REG_BGVOFS(i) = (u16)sy;
    }
    if (s_fade_cur > 0) {
        REG_BLDCNT = BLD_ALL | (s_fade_white ? BLD_WHITE : BLD_BLACK);
        REG_BLDY = (u16)s_fade_cur;
    } else {
        REG_BLDCNT = 0;
        REG_BLDY = 0;
    }
}

u32 g_playtime;   /* frames drawn since the journey began; saved by the game */

void gfx_frame_begin(void)
{
    g_playtime++;
    gfx_wait_vblank();
    gfx_flush();
    input_poll();
    gfx_update();
}

/* ------------------------------------------------------------------- init */
void gfx_init(void)
{
    REG_DISPCNT = DCNT_BLANK;
    u32 zero = 0;
    bios_cpufill32(&zero, (void *)0x06000000, 96 * 1024 / 4);
    bios_cpufill32(&zero, (void *)MEM_PAL_BG, 1024 / 4 / 1);
    for (int i = 0; i < 128; i++) s_oam[i].a0 = OBJ_HIDE;
    s_oam_n = s_oam_prev = 128;
    for (int i = 0; i < 4; i++) { g_scroll[i].x = g_scroll[i].y = 0; g_bgcnt[i] = 0; }
    g_dispcnt = DCNT_BLANK;
    s_fade_cur = s_fade_tgt = 16;
    s_fade_white = 0;
    pool_reset();
    obj_reset();
}

/* ------------------------------------------------------- OBJ allocators */
int g_obj_tiles_used;
static const u16 *s_pal_owner[16];
static const u16 *s_fx_pal;

void gfx_set_fx_pal(const u16 *p)
{
    s_fx_pal = p;
    s_pal_owner[1] = p;
    for (int k = 0; k < 16; k++) MEM_PAL_OBJ[16 + k] = p[k];
}

void obj_reset(void)
{
    g_obj_tiles_used = OBJ_TILE_DYN;
    for (int i = 0; i < 16; i++) s_pal_owner[i] = 0;
    s_pal_owner[0] = s_pal_owner[2] = (const u16 *)1;     /* reserved: UI, portrait */
    s_pal_owner[1] = s_fx_pal ? s_fx_pal : (const u16 *)1;
}

int obj_tiles_alloc(int n)
{
    if (g_obj_tiles_used + n > 1024) return -1;
    int t = g_obj_tiles_used;
    g_obj_tiles_used += n;
    return t;
}

int obj_pal_alloc(const u16 *pal)
{
    for (int i = 1; i < 16; i++)
        if (s_pal_owner[i] == pal) return i;
    for (int i = 3; i < 16; i++) {
        if (!s_pal_owner[i]) {
            s_pal_owner[i] = pal;
            for (int k = 0; k < 16; k++) MEM_PAL_OBJ[i * 16 + k] = pal[k];
            return i;
        }
    }
    return -1;
}

void obj_load_pal(int first, const u16 *src, int n)
{
    for (int i = 0; i < n; i++) MEM_PAL_OBJ[first + i] = src[i];
}

void bg_load_pal(int first, const u16 *src, int n)
{
    for (int i = 0; i < n; i++) MEM_PAL_BG[first + i] = src[i];
}

/* ---------------------------------------------------------- sheet runtime */
SheetRT *sheet_load(const SpriteSheet *sh)
{
    SheetRT *rt = pool_alloc(sizeof(SheetRT));
    if (!rt) return 0;
    u32 size = sh->gfx_lz[0] >> 8;
    u8 *d = pool_alloc(size);
    if (!d) return 0;
    bios_lz77_wram(sh->gfx_lz, d);
    rt->sh = sh;
    rt->data = d;
    rt->frame_bytes = (u16)(sh->w_tiles * sh->h_tiles * 32);
    rt->pal = (u8)obj_pal_alloc(sh->pal);
    return rt;
}

int sheet_frame_tiles(const SheetRT *rt) { return rt->sh->w_tiles * rt->sh->h_tiles; }

void sheet_upload(const SheetRT *rt, int frame, int dst_tile)
{
    if (frame >= rt->sh->nframes) frame = 0;
    gfx_queue_copy(OBJ_TILE(dst_tile), rt->data + frame * rt->frame_bytes, rt->frame_bytes);
}

/* ---------------------------------------------------------------- loaders */
void bg_load_tiles4(const u32 *lz, int cbb, int first_tile)
{
    bios_lz77_vram(lz, (void *)((u8 *)CHARBLOCK(cbb) + first_tile * 32));
}

void screen_clear_map(int sbb, u16 entry, int nsbb)
{
    volatile u16 *m = SCREENBLOCK(sbb);
    for (int i = 0; i < nsbb * 1024; i++) m[i] = entry;
}

/* ----------------------------------------------------------------- stills */
static u16 s_stillmap[32 * 16] ALIGN4 EWRAM_BSS;

void still_show(const Still *s)
{
    REG_DISPCNT = DCNT_BLANK;
    screen_clear_map(SBB_GROUND, 0, 2);
    screen_clear_map(SBB_OVER, 0, 2);
    bios_lz77_vram(s->tiles_lz, (void *)CHARBLOCK(CBB_ART));
    u16 *map = s_stillmap;
    bios_lz77_wram(s->map_lz, map);
    volatile u16 *dst = SCREENBLOCK(SBB_GROUND);
    for (int y = 0; y < 14; y++)
        for (int x = 0; x < 30; x++)
            dst[(y + 3) * 32 + x] = map[y * 30 + x];
    for (int i = 0; i < 240; i++) MEM_PAL_BG[i] = s->pal[i];
    MEM_PAL_BG[0] = 0;
    g_scroll[1].x = g_scroll[1].y = 0;
    g_bgcnt[1] = BG_PRIO(1) | BG_CBB(CBB_ART) | BG_8BPP | BG_SBB(SBB_GROUND) | BG_32x32;
    g_dispcnt = DCNT_MODE0 | DCNT_OBJ_1D | DCNT_BG0 | DCNT_BG1 | DCNT_OBJ;
}

void still_hide(void)
{
    g_dispcnt &= (u16)~DCNT_BG1;
}
