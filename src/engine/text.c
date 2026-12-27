#include "text.h"
#include "audio.h"
#include "font.h"

/* ---------------------------------------------------------------- canvas */
static u8 s_cv[TEXT_CANVAS_TILES * 32] ALIGN4 EWRAM_BSS;
static bool s_dirty;

static const u16 s_text_pal[16] = {
    0,
    RGB8(24, 36, 100),    /* CV_FILL_A   top band */
    RGB8(244, 220, 130),  /* CV_GOLD     border */
    RGB8(14, 18, 48),     /* CV_DARK     outline */
    RGB8(255, 255, 255),  /* CV_WHITE    text */
    RGB8(10, 12, 40),     /* CV_SHADOW   text shadow */
    RGB8(255, 218, 96),   /* CV_NAME */
    RGB8(52, 84, 168),    /* CV_FILL_C   bottom band */
    RGB8(110, 200, 255),  /* CV_CYAN */
    RGB8(255, 84, 84),    /* CV_RED */
    RGB8(84, 232, 128),   /* CV_GREEN */
    RGB8(128, 136, 176),  /* CV_GREY */
    RGB8(255, 172, 64),   /* CV_ORANGE */
    RGB8(208, 214, 255),  /* CV_PALE */
    RGB8(38, 60, 136),    /* CV_FILL_B   mid band */
    RGB8(0, 0, 0),
};

void text_init(void)
{
    bg_load_pal(PAL_BG_TEXT * 16, s_text_pal, 16);
    volatile u16 *m = SCREENBLOCK(SBB_TEXT);
    for (int i = 0; i < 1024; i++) m[i] = 0;
    int first_row = TEXT_CANVAS_Y >> 3;
    for (int r = 0; r < TEXT_CANVAS_H; r++)
        for (int c = 0; c < TEXT_CANVAS_W; c++)
            m[(first_row + r) * 32 + c] = TE(TEXT_TILE0 + r * TEXT_CANVAS_W + c, PAL_BG_TEXT);
    g_bgcnt[0] = BG_PRIO(0) | BG_CBB(CBB_TEXT) | BG_SBB(SBB_TEXT) | BG_32x32;
    g_scroll[0].x = g_scroll[0].y = 0;
    cv_clear();
}

void text_show(bool on)
{
    if (on) g_dispcnt |= DCNT_BG0; else g_dispcnt &= (u16)~DCNT_BG0;
}

void cv_dirty(void) { s_dirty = true; }

/* called by gfx_flush(): queue the canvas upload */
void text_flush(void)
{
    if (!s_dirty) return;
    s_dirty = false;
    gfx_queue_copy((u8 *)CHARBLOCK(CBB_TEXT) + TEXT_TILE0 * 32, s_cv, sizeof s_cv);
}

void cv_clear(void)
{
    u32 *p = (u32 *)s_cv;
    for (int i = 0; i < (int)(sizeof s_cv / 4); i++) p[i] = 0;
    s_dirty = true;
}

static inline void cv_px(int x, int y, int c)
{
    if ((unsigned)x >= CV_W || (unsigned)y >= CV_H) return;
    u8 *b = &s_cv[(((y >> 3) * TEXT_CANVAS_W + (x >> 3)) << 5) + ((y & 7) << 2) + ((x & 7) >> 1)];
    if (x & 1) *b = (u8)((*b & 0x0F) | (c << 4));
    else       *b = (u8)((*b & 0xF0) | c);
}

IWRAM_CODE void cv_rect(int x, int y, int w, int h, int col)
{
    if (x < 0) { w += x; x = 0; }
    if (y < 0) { h += y; y = 0; }
    if (x + w > CV_W) w = CV_W - x;
    if (y + h > CV_H) h = CV_H - y;
    if (w <= 0 || h <= 0) return;
    u8 pair = (u8)(col | (col << 4));
    for (int j = 0; j < h; j++) {
        int yy = y + j;
        u8 *row = &s_cv[((yy >> 3) * TEXT_CANVAS_W << 5) + ((yy & 7) << 2)];
        int i = 0, xx = x;
        if (xx & 1) { u8 *b = &row[((xx >> 3) << 5) + ((xx & 7) >> 1)]; *b = (u8)((*b & 0x0F) | (col << 4)); xx++; i++; }
        for (; i + 1 < w; i += 2, xx += 2) row[((xx >> 3) << 5) + ((xx & 7) >> 1)] = pair;
        if (i < w) { u8 *b = &row[((xx >> 3) << 5) + ((xx & 7) >> 1)]; *b = (u8)((*b & 0xF0) | col); }
    }
    s_dirty = true;
}

static void ring(int x, int y, int w, int h, int col, bool corners)
{
    for (int i = corners ? 0 : 1; i < w - (corners ? 0 : 1); i++) { cv_px(x + i, y, col); cv_px(x + i, y + h - 1, col); }
    for (int j = 1; j < h - 1; j++) { cv_px(x, y + j, col); cv_px(x + w - 1, y + j, col); }
}

void cv_frame(int x, int y, int w, int h)
{
    int inner = h - 2;
    for (int j = 1; j < h - 1; j++) {
        int band = ((j - 1) * 3) / inner;
        int col = band == 0 ? CV_FILL_A : band == 1 ? CV_FILL_B : CV_FILL_C;
        for (int i = 1; i < w - 1; i++) cv_px(x + i, y + j, col);
    }
    ring(x, y, w, h, CV_DARK, false);
    ring(x + 1, y + 1, w - 2, h - 2, CV_GOLD, true);
    ring(x + 2, y + 2, w - 4, h - 4, CV_DARK, true);
    cv_px(x + 1, y + 1, CV_DARK);          /* rounded corners */
    cv_px(x + w - 2, y + 1, CV_DARK);
    cv_px(x + 1, y + h - 2, CV_DARK);
    cv_px(x + w - 2, y + h - 2, CV_DARK);
    s_dirty = true;
}

void cv_hbar(int x, int y, int w, int h, int val, int max, int col, int bg)
{
    if (val < 0) val = 0;
    if (val > max) val = max;
    int f = max ? (val * w) / max : 0;
    if (val > 0 && f == 0) f = 1;
    cv_rect(x, y, w, h, bg);
    if (f) cv_rect(x, y, f, h, col);
}

/* --------------------------------------------------------------- glyphs */
static inline int gidx(char c)
{
    int i = (unsigned char)c - FONT_FIRST;
    return (i < 0 || i >= FONT_COUNT) ? ('?' - FONT_FIRST) : i;
}

static IWRAM_CODE void glyph(int x, int y, int gi, int col)
{
    const u16 *r = &font_rows[gi * FONT_H];
    for (int j = 0; j < FONT_H; j++) {
        u16 bits = r[j];
        for (int i = 0; bits; i++, bits <<= 1)
            if (bits & 0x8000) cv_px(x + i, y + j, col);
    }
}

int cv_width_n(const char *s, int n)
{
    int w = 0;
    for (int i = 0; i < n && s[i]; i++) w += font_adv[gidx(s[i])];
    return w;
}
int cv_width(const char *s) { return cv_width_n(s, 1 << 20); }

static int put_char(int x, int y, char c, int col, int shadow)
{
    int g = gidx(c);
    if (shadow >= 0) { glyph(x + 1, y + 1, g, shadow); }
    glyph(x, y, g, col);
    return x + font_adv[g];
}

int cv_text_n(int x, int y, const char *s, int n, int col, int shadow)
{
    for (int i = 0; i < n && s[i]; i++) {
        if (s[i] == ' ') { x += font_adv[0]; continue; }
        x = put_char(x, y, s[i], col, shadow);
    }
    s_dirty = true;
    return x;
}

int cv_text(int x, int y, const char *s, int col, int shadow)
{
    return cv_text_n(x, y, s, 1 << 20, col, shadow);
}

void cv_num(int xr, int y, int v, int col)
{
    char buf[12];
    int n = 0;
    if (v < 0) v = 0;
    do { buf[n++] = (char)('0' + bios_mod(v, 10)); v = bios_div(v, 10); } while (v);
    char s[12];
    for (int i = 0; i < n; i++) s[i] = buf[n - 1 - i];
    s[n] = 0;
    cv_text(xr - cv_width(s), y, s, col, CV_SHADOW);
}

/* string helpers - append to buffer, return new end pointer */
char *put_s(char *d, const char *s)
{
    while (*s) *d++ = *s++;
    return d;
}

char *put_n(char *d, int v)
{
    char t[12];
    int n = 0;
    if (v < 0) { *d++ = '-'; v = -v; }
    if (!v) t[n++] = '0';
    while (v) { t[n++] = (char)('0' + bios_mod(v, 10)); v = bios_div(v, 10); }
    while (n) *d++ = t[--n];
    return d;
}

/* -------------------------------------------------------------- dialogue */
#define BOX_Y   16
#define BOX_H   (CV_H - BOX_Y - 1)
#define TXT_X   10
#define TXT_MAXW 218
#define LINE_H  12

typedef struct { const char *s; u8 n, w; } Line;

static struct {
    bool active, open, typing, show_arrow;
    const char *p;
    Line line[3];
    int nlines, cur_line, cur_char, x;
    int acc, speed;
    int blink;
    const Portrait *por;
    int expr, shown_expr;
    const char *name;
    int blip;
    /* choice */
    const char *const *items;
    int nitems, sel;
    const char *prompt;
    bool choosing;
} D = { .speed = 2 };

void dlg_set_speed(int s) { D.speed = s; }
bool dlg_busy(void) { return D.active; }
bool dlg_is_open(void) { return D.open; }

static void draw_box(void)
{
    cv_clear();
    if (D.name && D.name[0]) {
        int tw = cv_width(D.name) + 18;
        int tx = D.por ? 72 : 8;
        cv_frame(tx, 2, tw, 17);
        cv_text(tx + 9, 4, D.name, CV_NAME, CV_SHADOW);
    }
    cv_frame(1, BOX_Y, CV_W - 2, BOX_H);
}

static void clear_text_area(void)
{
    for (int j = 0; j < 3 * LINE_H + 2; j++) {
        int y = BOX_Y + 4 + j;
        int band = ((y - BOX_Y - 1) * 3) / (BOX_H - 2);
        int col = band == 0 ? CV_FILL_A : band == 1 ? CV_FILL_B : CV_FILL_C;
        for (int x = 5; x < CV_W - 6; x++) cv_px(x, y, col);
    }
    s_dirty = true;
}

static void build_page(void)
{
    D.nlines = 0;
    while (D.nlines < 3 && *D.p) {
        while (*D.p == ' ') D.p++;
        const char *s = D.p;
        int w = 0, lastsp = -1, wsp = 0, i = 0;
        for (;; i++) {
            char c = s[i];
            if (!c || c == '\n') break;
            int a = font_adv[gidx(c)];
            if (w + a > TXT_MAXW) {
                if (lastsp >= 0) { i = lastsp; w = wsp; }
                break;
            }
            if (c == ' ') { lastsp = i; wsp = w; }
            w += a;
        }
        D.line[D.nlines].s = s;
        D.line[D.nlines].n = (u8)i;
        D.line[D.nlines].w = (u8)w;
        D.nlines++;
        D.p = s + i;
        if (*D.p == '\n') D.p++;
    }
    D.cur_line = 0;
    D.cur_char = 0;
    D.x = TXT_X;
    D.typing = D.nlines > 0;
    D.acc = 0;
    D.show_arrow = false;
}

static u8 s_pfull[4 * 64 * 32] ALIGN4 EWRAM_BSS;     /* all expressions of the current portrait */
static const Portrait *s_pcached;

void dlg_reset(void) { s_pcached = 0; D.active = D.open = D.choosing = false; D.por = 0; }

static void load_portrait(void)
{
    if (!D.por) return;
    int e = D.expr < D.por->nexpr ? D.expr : 0;
    obj_load_pal(PAL_OBJ_PORTRAIT * 16, D.por->pal, 16);
    if (s_pcached != D.por) {
        bios_lz77_wram(D.por->gfx_lz, s_pfull);
        s_pcached = D.por;
    }
    gfx_queue_copy(OBJ_TILE(OBJ_TILE_PORTRAIT), s_pfull + e * 64 * 32, 64 * 32);
    D.shown_expr = e;
}

void dlg_say(const char *name, const Portrait *por, int expr, const char *text)
{
    D.active = true;
    D.open = true;
    D.name = name;
    D.por = por;
    D.expr = expr;
    D.p = text;
    D.choosing = false;
    draw_box();
    load_portrait();
    build_page();
    text_show(true);
}

void dlg_close(void)
{
    if (!D.open) return;
    D.active = false;
    D.open = false;
    D.por = 0;
    D.choosing = false;
    cv_clear();
}

static void type_char(void)
{
    Line *l = &D.line[D.cur_line];
    if (D.cur_char >= l->n) {
        D.cur_line++;
        D.cur_char = 0;
        D.x = TXT_X;
        if (D.cur_line >= D.nlines) { D.typing = false; D.show_arrow = true; }
        return;
    }
    char c = l->s[D.cur_char++];
    if (c != ' ') {
        D.x = put_char(D.x, BOX_Y + 5 + D.cur_line * LINE_H, c, CV_WHITE, CV_SHADOW);
        if ((++D.blip & 1) == 0) sfx_play(SFX_BLIP);
    } else {
        D.x += font_adv[0];
    }
    s_dirty = true;
}

static void draw_arrow(bool on)
{
    int ax = CV_W - 18, ay = CV_H - 11;
    for (int j = 0; j < 4; j++)
        for (int i = j; i < 7 - j; i++) cv_px(ax + i, ay + j, on ? CV_NAME : CV_FILL_C);
    s_dirty = true;
}

void dlg_update(void)
{
    if (!D.active || D.choosing) return;
    if (D.typing) {
        if (KEY_PRESSED(KEY_A) || KEY_PRESSED(KEY_B)) {
            while (D.typing) type_char();
            return;
        }
        D.acc += KEY_DOWN_NOW(KEY_B) ? 6 : D.speed;
        while (D.acc >= 2 && D.typing) { D.acc -= 2; type_char(); }
        return;
    }
    D.blink++;
    draw_arrow(((D.blink >> 4) & 1) == 0);
    if (KEY_PRESSED(KEY_A) || KEY_PRESSED(KEY_B)) {
        sfx_play(SFX_SELECT);
        draw_arrow(false);
        if (*D.p) {
            clear_text_area();
            build_page();
        } else {
            D.active = false;
        }
    }
}

void dlg_draw_oam(void)
{
    if (!D.open || !D.por) return;
    oam_add(4, TEXT_CANVAS_Y + BOX_Y - 64 + 3, SPR_64x64, OBJ_TILE_PORTRAIT, PAL_OBJ_PORTRAIT, 0, 0);
}

/* choice menu: prompt on line 0, items listed below (up to 3, or a 2-col grid) */
void dlg_choice_begin(const char *prompt, const char *const *items, int n)
{
    D.choosing = true;
    D.active = true;
    D.open = true;
    D.items = items;
    D.nitems = n;
    D.sel = 0;
    D.prompt = prompt;
    clear_text_area();
    cv_text(TXT_X, BOX_Y + 5, prompt, CV_WHITE, CV_SHADOW);
    for (int i = 0; i < n; i++)
        cv_text(TXT_X + 14 + (i & 1) * 100, BOX_Y + 5 + LINE_H * (1 + (i >> 1)), items[i], CV_WHITE, CV_SHADOW);
    text_show(true);
}

static void draw_sel(void)
{
    for (int i = 0; i < D.nitems; i++) {
        int x = TXT_X + (i & 1) * 100, y = BOX_Y + 5 + LINE_H * (1 + (i >> 1)) + 3;
        int on = (i == D.sel);
        for (int j = 0; j < 5; j++) {
            int band = ((y + j - BOX_Y - 1) * 3) / (BOX_H - 2);
            int bg = band == 0 ? CV_FILL_A : band == 1 ? CV_FILL_B : CV_FILL_C;
            int wd = j <= 2 ? j + 1 : 5 - j;
            for (int k = 0; k < 4; k++) cv_px(x + k, y + j, (on && k < wd) ? CV_NAME : bg);
        }
    }
    s_dirty = true;
}

int dlg_choice_update(void)
{
    if (!D.choosing) return -1;
    if (KEY_PRESSED(KEY_DOWN) || KEY_PRESSED(KEY_RIGHT)) { D.sel = (D.sel + 1) % D.nitems; sfx_play(SFX_CURSOR); }
    if (KEY_PRESSED(KEY_UP) || KEY_PRESSED(KEY_LEFT))    { D.sel = (D.sel + D.nitems - 1) % D.nitems; sfx_play(SFX_CURSOR); }
    draw_sel();
    if (KEY_PRESSED(KEY_A)) {
        sfx_play(SFX_SELECT);
        D.choosing = false;
        D.active = false;
        return D.sel;
    }
    if (KEY_PRESSED(KEY_B)) {
        sfx_play(SFX_CANCEL);
        D.choosing = false;
        D.active = false;
        return -2;
    }
    return -1;
}
