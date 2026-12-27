#include "map.h"
#include "world.h"

static const TileMap *s_tm;
static u16 s_ground[MAP_MAXW * MAP_MAXH] ALIGN4 EWRAM_BSS;
static u16 s_over[MAP_MAXW * MAP_MAXH] ALIGN4 EWRAM_BSS;
static int s_w, s_h;
static int s_cx, s_cy;
static int s_wx0, s_wy0;           /* streamed window origin (metatile coords), may be negative */
static bool s_have_window, s_alt;

/* Day/night palette tinting */
static inline u16 tint_color(u16 c, int phase)
{
    int r = c & 0x1F;
    int g = (c >> 5) & 0x1F;
    int b = (c >> 10) & 0x1F;
    switch (phase) {
    case 0: /* dawn - warm */
        r = (r * 31 + 8) >> 5; g = (g * 24 + 4) >> 5; b = (b * 16 + 2) >> 5; break;
    case 1: /* day - normal */
        break;
    case 2: /* dusk - orange */
        r = (r * 31 + 10) >> 5; g = (g * 20 + 3) >> 5; b = (b * 12 + 1) >> 5; break;
    case 3: /* night - blue/dark */
        r = (r * 12 + 1) >> 5; g = (g * 16 + 2) >> 5; b = (b * 28 + 4) >> 5; break;
    }
    if (r > 31) r = 31;
    if (g > 31) g = 31;
    if (b > 31) b = 31;
    return (u16)(r | (g << 5) | (b << 10));
}

static void map_apply_tint(int phase)
{
    if (!s_tm) return;
    const u16 *src = (s_alt && s_tm->pal_alt) ? s_tm->pal_alt : s_tm->pal;
    u16 dst[12 * 16];
    for (int i = 0; i < 12 * 16; i++) dst[i] = tint_color(src[i], phase);
    bg_load_pal(0, dst, 12 * 16);
}

const TileMap *map_current(void) { return s_tm; }
int map_w_px(void) { return s_w * 16; }
int map_h_px(void) { return s_h * 16; }
int map_cam_x(void) { return s_cx; }
int map_cam_y(void) { return s_cy; }

#define WIN_COLS 18
#define WIN_ROWS 13

static inline u16 cell(const u16 *layer, int mx, int my)
{
    if ((unsigned)mx >= (unsigned)s_w || (unsigned)my >= (unsigned)s_h) return 0;
    return layer[my * s_w + mx];
}

static void put_meta(int sbb, int mx, int my, u16 id)
{
    const u16 *m = &s_tm->meta[id * 4];
    int tx = (mx & 31) * 2, ty = (my & 15) * 2;
    volatile u16 *base = SCREENBLOCK(sbb + (tx >> 5));
    int o = ty * 32 + (tx & 31);
    base[o] = m[0];
    base[o + 1] = m[1];
    base[o + 32] = m[2];
    base[o + 33] = m[3];
}

static void write_col(int mx)
{
    for (int r = 0; r < WIN_ROWS; r++) {
        int my = s_wy0 + r;
        put_meta(SBB_GROUND, mx, my, cell(s_ground, mx, my));
        put_meta(SBB_OVER, mx, my, cell(s_over, mx, my));
    }
}

static void write_row(int my)
{
    for (int c = 0; c < WIN_COLS; c++) {
        int mx = s_wx0 + c;
        put_meta(SBB_GROUND, mx, my, cell(s_ground, mx, my));
        put_meta(SBB_OVER, mx, my, cell(s_over, mx, my));
    }
}

static void stream(void)
{
    int nx = (s_cx >> 4) - 1, ny = (s_cy >> 4) - 1;
    if (!s_have_window) {
        s_wx0 = nx; s_wy0 = ny;
        for (int c = 0; c < WIN_COLS; c++) write_col(s_wx0 + c);
        s_have_window = true;
        return;
    }
    int dx = nx - s_wx0, dy = ny - s_wy0;
    if (!dx && !dy) return;
    if (dx > 1 || dx < -1 || dy > 1 || dy < -1) {
        s_wx0 = nx; s_wy0 = ny;
        for (int c = 0; c < WIN_COLS; c++) write_col(s_wx0 + c);
        return;
    }
    s_wx0 = nx; s_wy0 = ny;
    if (dx > 0) write_col(s_wx0 + WIN_COLS - 1);
    else if (dx < 0) write_col(s_wx0);
    if (dy > 0) write_row(s_wy0 + WIN_ROWS - 1);
    else if (dy < 0) write_row(s_wy0);
}

static void set_scroll(void)
{
    g_scroll[1].x = (s16)(s_cx & 511);
    g_scroll[1].y = (s16)(s_cy & 255);
    g_scroll[2] = g_scroll[1];
}

void map_camera_noclamp(int x, int y)
{
    s_cx = x; s_cy = y;
    if (!s_tm) return;                  /* no map on screen (title / still-only scene): leave BG1 alone */
    stream();
    set_scroll();
}

void map_camera(int x, int y)
{
    int maxx = s_w * 16 - SCREEN_W, maxy = s_h * 16 - SCREEN_H;
    if (maxx < 0) maxx = 0;
    if (maxy < 0) maxy = 0;
    if (x > maxx) x = maxx;
    if (y > maxy) y = maxy;
    if (x < 0) x = 0;
    if (y < 0) y = 0;
    map_camera_noclamp(x, y);
}

static void map_setup_gfx(void)
{
    REG_DISPCNT = DCNT_BLANK;
    screen_clear_map(SBB_GROUND, 0, 2);
    screen_clear_map(SBB_OVER, 0, 2);
    bios_lz77_vram(s_tm->tiles_lz, (void *)CHARBLOCK(CBB_ART));
    bg_load_pal(0, (s_alt && s_tm->pal_alt) ? s_tm->pal_alt : s_tm->pal, 12 * 16);
    g_bgcnt[1] = BG_PRIO(2) | BG_CBB(CBB_ART) | BG_SBB(SBB_GROUND) | BG_64x32;
    g_bgcnt[2] = BG_PRIO(0) | BG_CBB(CBB_ART) | BG_SBB(SBB_OVER) | BG_64x32;
    g_dispcnt = DCNT_MODE0 | DCNT_OBJ_1D | DCNT_BG0 | DCNT_BG1 | DCNT_BG2 | DCNT_OBJ;
    s_have_window = false;
    stream();
    set_scroll();
}

void map_load(const TileMap *tm)
{
    s_tm = tm;
    s_w = tm->w;
    s_h = tm->h;
    s_alt = false;
    bios_lz77_wram(tm->ground_lz, s_ground);
    bios_lz77_wram(tm->over_lz, s_over);
    s_cx = s_cy = 0;
    map_setup_gfx();
}

/* re-establish the map on screen after a still / other BG use (keeps camera + layers) */
void map_restore(void)
{
    if (s_tm) map_setup_gfx();
}

void map_set_alt_palette(bool alt)
{
    s_alt = alt;
    if (!s_tm) return;
    bg_load_pal(0, (alt && s_tm->pal_alt) ? s_tm->pal_alt : s_tm->pal, 12 * 16);
}

void map_hide(void)
{
    g_dispcnt &= (u16)~(DCNT_BG1 | DCNT_BG2);
}

/* Call this when time of day changes to update palette */
void map_tint(int phase)
{
    map_apply_tint(phase);
}

u8 map_attr(int mx, int my)
{
    if (!s_tm) return MA_SOLID;
    if ((unsigned)mx >= (unsigned)s_w || (unsigned)my >= (unsigned)s_h) return MA_SOLID;
    int i = my * s_w + mx;
    return (u8)(s_tm->attr[s_ground[i]] | s_tm->attr[s_over[i]]);
}

bool map_solid_px(int px, int py)
{
    if (px < 0 || py < 0) return true;
    return (map_attr(px >> 4, py >> 4) & (MA_SOLID | MA_WATER)) != 0;
}

/* Update a single metatile at runtime and stream if in the visible window */
void map_poke(int mx, int my, u16 ground_id, u16 over_id)
{
    if (!s_tm) return;
    if ((unsigned)mx >= (unsigned)s_w || (unsigned)my >= (unsigned)s_h) return;
    int idx = my * s_w + mx;
    s_ground[idx] = ground_id;
    s_over[idx] = over_id;
    /* If inside the currently streamed window, push to VRAM immediately */
    if (s_have_window && mx >= s_wx0 && mx < s_wx0 + WIN_COLS && my >= s_wy0 && my < s_wy0 + WIN_ROWS) {
        put_meta(SBB_GROUND, mx, my, ground_id);
        put_meta(SBB_OVER, mx, my, over_id);
    }
}
