/* Battle presentation: FX sprites, damage popups, target markers, canvas HUD and the OAM pass. */
#include "inv.h"
#include "prog_arts.h"
#include "battle_int.h"
#include "text.h"

typedef struct { u8 on, kind, t; s16 x, y; } Fx;
typedef struct { u8 on; u16 t; s16 x, y; } Pop;

static Fx s_fx[NFX];
static Pop s_pop[NPOP];
static u8 s_pop_gfx[NPOP][1024] ALIGN4 EWRAM_BSS;
static u8 s_mark_gfx[128] ALIGN4;
static int s_pop_tile, s_pop_pal, s_mark_tile;
int s_fx_tile;

static const u16 k_pop_pal[16] = {
    0, RGB8(255,255,255), RGB8(24,20,60), RGB8(255,90,90), RGB8(110,255,140), RGB8(255,220,90),
    RGB8(120,220,255), RGB8(255,100,200), RGB8(180,120,255), RGB8(100,255,255),
    RGB8(255,150,80), 0, 0, 0, 0, 0
};
static const u8  k_fx_frames[10] = {4,4,4,4,6,4,4,4,4,4};
static const u8  k_fx_speed[10]  = {3,3,5,5,4,4,4,4,3,3};
static const u16 k_fx_off[10]    = {0,64,80,144,160,160,160,160,80,80};

/* ---------------------------------------------------------------- setup */
void ui_reset_effects(void)
{
    for (int i = 0; i < NFX; i++) s_fx[i].on = 0;
    for (int i = 0; i < NPOP; i++) s_pop[i].on = 0;
}

void ui_begin(void)
{
    s_fx_tile = obj_tiles_alloc(FX_TOTAL);
    bios_lz77_vram(spr_fx_slash.gfx_lz,  (void *)OBJ_TILE(s_fx_tile + 0));
    bios_lz77_vram(spr_fx_hit.gfx_lz,    (void *)OBJ_TILE(s_fx_tile + 64));
    bios_lz77_vram(spr_fx_monado.gfx_lz, (void *)OBJ_TILE(s_fx_tile + 80));
    bios_lz77_vram(spr_fx_heal.gfx_lz,   (void *)OBJ_TILE(s_fx_tile + 144));
    bios_lz77_vram(spr_fx_boom.gfx_lz,   (void *)OBJ_TILE(s_fx_tile + 160));
    s_pop_tile  = obj_tiles_alloc(NPOP * 32);
    s_pop_pal   = obj_pal_alloc(k_pop_pal);
    s_mark_tile = obj_tiles_alloc(4);
    /* down-pointing 8x8 triangles in palette colours gold(5) / cyan(9) / red(3) */
    static const u8 k_col[3] = { PC_GOLD, PC_CYAN, PC_RED };
    for (int i = 0; i < 128; i++) s_mark_gfx[i] = 0;
    for (int k = 0; k < 3; k++)
        for (int y = 0; y < 4; y++)
            for (int x = y; x < 8 - y; x++) {
                u8 *p = &s_mark_gfx[k * 32 + (y << 2) + (x >> 1)];
                int c = (y == 0 || x == y || x == 7 - y) ? PC_DARK : k_col[k];
                if (x & 1) *p = (u8)((*p & 15) | (c << 4)); else *p = (u8)((*p & 0xF0) | c);
            }
    gfx_queue_copy(OBJ_TILE(s_mark_tile), s_mark_gfx, 128);
    ui_reset_effects();
}

/* ---------------------------------------------------------------- fx + popups */
void fx_spawn(int kind, int x, int y)
{
    for (int i = 0; i < NFX; i++) if (!s_fx[i].on) {
        s_fx[i].on = 1; s_fx[i].kind = (u8)kind; s_fx[i].t = 0;
        s_fx[i].x = (s16)x; s_fx[i].y = (s16)y;
        return;
    }
}

static void pop_px(u8 *g, int x, int y, int c)
{
    if ((unsigned)x >= 64 || (unsigned)y >= 32) return;
    u8 *p = &g[(((y >> 3) * 8 + (x >> 3)) << 5) + ((y & 7) << 2) + ((x & 7) >> 1)];
    if (x & 1) *p = (u8)((*p & 15) | (c << 4)); else *p = (u8)((*p & 0xF0) | c);
}

static void pop_glyph(u8 *g, int x, int y, int gi, int col)
{
    const u16 *rows = &font_rows[gi * FONT_H];
    for (int j = 0; j < FONT_H; j++) {
        u16 bits = rows[j];
        for (int i = 0; bits; i++, bits <<= 1)
            if (bits & 0x8000) pop_px(g, x + i, y + j, col);
    }
}

void popup(int x, int y, const char *s, int col)
{
    int slot = 0, best = -1;
    for (int i = 0; i < NPOP; i++) {
        if (!s_pop[i].on) { slot = i; best = 9999; break; }
        if ((int)s_pop[i].t > best) { best = s_pop[i].t; slot = i; }
    }
    u8 *g = s_pop_gfx[slot];
    for (int i = 0; i < 1024; i++) g[i] = 0;
    int base = (64 - cv_width(s)) >> 1;
    if (base < 0) base = 0;
    for (int pass = 0; pass < 2; pass++) {
        int px = base + (pass ? 0 : 1), py = 10 + (pass ? 0 : 1);
        for (const char *p = s; *p; p++) {
            int gi = (unsigned char)*p - FONT_FIRST;
            if (gi < 0 || gi >= FONT_COUNT) gi = '?' - FONT_FIRST;
            if (*p != ' ') pop_glyph(g, px, py, gi, pass ? col : PC_DARK);
            px += font_adv[gi];
        }
    }
    gfx_queue_copy(OBJ_TILE(s_pop_tile + slot * 32), g, 1024);
    s_pop[slot].on = 1; s_pop[slot].t = 0;
    if (x < 32) x = 32;
    if (x > 208) x = 208;
    s_pop[slot].x = (s16)x; s_pop[slot].y = (s16)y;
}

void popup_num(int x, int y, int value, int col)
{
    char rev[8], out[8];
    int n = 0;
    if (value < 0) value = 0;
    do { rev[n++] = (char)('0' + bios_mod(value, 10)); value = bios_div(value, 10); } while (value && n < 7);
    for (int i = 0; i < n; i++) out[i] = rev[n - 1 - i];
    out[n] = 0;
    popup(x, y, out, col);
}

/* ---------------------------------------------------------------- HUD */
static void panel(int x, int y, int w, int h)
{
    cv_rect(x, y, w, h, CV_DARK);
    for (int j = 1; j < h - 1; j++) {
        int c = j * 3 / (h - 2);
        cv_rect(x + 1, y + j, w - 2, 1, c == 0 ? CV_FILL_A : c == 1 ? CV_FILL_B : CV_FILL_C);
    }
    cv_rect(x + 1, y, w - 2, 1, CV_GOLD); cv_rect(x + 1, y + h - 1, w - 2, 1, CV_GOLD);
}

static const char *const k_stname[ST_COUNT] = {
    0, "BRK", "TPL", "DZE", "BLD", "BRN", "PSN", "SLW", "HST", "SHD", "EVD", "SEL", "SLP", "TNT", "ARM", "ENC", "RGN", "MRK", "LCH"
};
static const u8 k_stcol[ST_COUNT] = {
    0, CV_RED, CV_GOLD, CV_ORANGE, CV_RED, CV_ORANGE, CV_GREEN, CV_CYAN, CV_GREEN, CV_CYAN, CV_PALE, CV_RED, CV_GREY, CV_ORANGE, CV_PALE, CV_GREEN, CV_GREEN, CV_ORANGE, CV_RED
};

static int enemy_col_x(int ei, int *w)
{
    if (n_enemies == 1) { *w = 150; return 2; }
    *w = 74;
    return 2 + ei * 79;
}

static void hud_enemies(void)
{
    for (int ei = 0; ei < n_enemies; ei++) {
        const Enemy *e = &E[ei];
        if (e->state == ES_GONE) continue;
        int w, x0 = enemy_col_x(ei, &w);
        if (ei == s_tgt) cv_text(x0 - 1, 0, ">", CV_GOLD, CV_SHADOW);
        /* level tag, coloured by how far the foe outlevels the party: red strong, orange tough, cyan weak */
        int ld = enemy_lvdiff(e);
        char lvb[6]; *put_n(put_s(lvb, "L"), enemy_level(e->d)) = 0;
        int lx = cv_text(x0 + 6, 0, lvb, ld >= 5 ? CV_RED : ld >= 2 ? CV_ORANGE : ld <= -5 ? CV_CYAN : CV_GOLD, CV_SHADOW);
        const char *nm = e->d->name;
    if (n_enemies > 1 && nm[0] == 'M' && nm[1] == 'E' && nm[2] == 'C' && nm[3] == 'H' && nm[4] == 'O' && nm[5] == 'N' && nm[6] == ' ')
        nm += 7;   /* "MECHON M71" -> "M71" so packs of the same kind stay legible */
    int ex = cv_text_n(lx + 3, 0, nm, n_enemies == 1 ? 13 : 8, CV_NAME, CV_SHADOW);
        const char *tag = 0; int tc = CV_WHITE;
        if (e->stt[ST_LAUNCH])      { tag = "LAUNCH"; tc = CV_RED; }
        else if (e->stt[ST_DAZE])   { tag = "DAZE";   tc = CV_ORANGE; }
        else if (e->stt[ST_TOPPLE]) { tag = "TOPPLE"; tc = CV_GOLD; }
        else if (e->stt[ST_BREAK])  { tag = "BREAK";  tc = CV_RED; }
        else if (e->aura == 1)      { tag = "SPIKE";  tc = CV_RED; }
        else if (e->aura == 2)      { tag = "SHIELD"; tc = CV_CYAN; }
        else if (e->stt[ST_SLEEP])  { tag = "ZZZ";    tc = CV_GREY; }
        if (tag && ex + 4 + cv_width(tag) < x0 + w + 4) cv_text(ex + 4, 0, tag, tc, CV_SHADOW);
        cv_hbar(x0 + 2, 11, w, 3, e->hp > 0 ? e->hp : 0, e->maxhp, CV_RED, CV_DARK);
    }
}

static void hud_party(void)
{
    panel(152, 14, 88, 58);
    int pitch = 11;   /* a row is 11px tall: name + HP bar, then thin talent and tension bars */
    for (int i = 0; i < n_allies; i++) {
        const Ally *a = &A[i];
        int y = 15 + i * pitch;
        int col = a->hp <= 0 ? CV_GREY : a->hp * 4 < a->maxhp ? CV_RED : CV_NAME;
        if (i == s_ctrl) cv_text(154, y, ">", CV_CYAN, CV_SHADOW);
        cv_text(160, y, a->cd->name, col, CV_SHADOW);
        cv_hbar(192, y + 5, 22, 3, a->hp > 0 ? a->hp : 0, a->maxhp, CV_GREEN, CV_DARK);
        cv_num(237, y, a->hp > 0 ? a->hp : 0, col);
        cv_hbar(192, y + 8, 22, 1, a->talent, 100, a->talent >= 100 ? CV_GOLD : CV_ORANGE, CV_DARK);
        /* Tension gauge */
        cv_hbar(192, y + 10, 22, 1, a->tension, 100, a->tension >= 50 ? CV_ORANGE : CV_RED, CV_DARK);
        /* Position indicator */
        static const char *pos_names[3] = { "F", "S", "B" };
        if (a->pos <= POS_BACK) {
            cv_text(215, y, pos_names[a->pos], a->pos == POS_BACK ? CV_GOLD : CV_WHITE, CV_SHADOW);
        }
    }
    cv_text(156, 51, "CHN", CV_GOLD, CV_SHADOW);
    for (int i = 0; i < CHAIN_STOCKS; i++) {   /* one segment per stock */
        int v = s_chain - 100 * i; v = v < 0 ? 0 : v > 100 ? 100 : v;
        cv_hbar(173 + i * 8, 55, 7, 3, v, 100, v >= 100 ? CV_GOLD : CV_ORANGE, CV_DARK);
    }
    cv_text(200, 51, "MON", CV_CYAN, CV_SHADOW);
    cv_hbar(217, 55, 20, 3, s_monado, 100, CV_CYAN, CV_DARK);
}

static void hud_palette(void)
{
    const Ally *a = s_state == BS_CHAIN ? &A[s_cwho] : &A[s_ctrl];
    panel(0, 14, 150, 50);

    /* header line */
    int hx = cv_text(6, 13, a->cd->name, CV_NAME, CV_SHADOW) + 5;
    if (s_state == BS_CHAIN) {
        cv_text(hx, 13, "CHAIN", CV_GOLD, CV_SHADOW);
        char b[8]; int m = s_cmult, n = 0;
        b[n++] = 'x'; b[n++] = (char)('0' + bios_div(m, 100)); b[n++] = '.';
        b[n++] = (char)('0' + bios_div(bios_mod(m, 100), 10)); b[n] = 0;
        cv_text(hx + 34, 13, b, CV_WHITE, CV_SHADOW);
        cv_text(104, 13, "B:END", CV_GREY, CV_SHADOW);
    } else if (s_hint) {
        cv_text(hx, 13, "A:ART B:SWAP", CV_PALE, CV_SHADOW);
    } else {
        int sx = hx, shown = 0;
        for (int s = ST_BLEED; s < ST_COUNT && shown < 3; s++)
            if (a->stt[s]) { sx = cv_text(sx, 13, k_stname[s], k_stcol[s], CV_SHADOW) + 3; shown++; }
        if (!shown) {
            if (a->talent >= 100) sx = cv_text(hx, 13, "L:TALENT!", CV_GOLD, CV_SHADOW) + 4;
            if (s_chain >= 100 && ((s_t >> 3) & 1)) cv_text(a->talent >= 100 ? 108 : hx, 13, "R:CHAIN!", CV_CYAN, CV_SHADOW);
            else if (s_chain >= 100 && a->talent < 100) cv_text(hx, 13, "R:CHAIN!", CV_PALE, CV_SHADOW);
            else if (s_chain >= REVIVE_COST && a->talent < 100 && downed_ally() >= 0)
                cv_text(hx, 13, "A+R:REVIVE", CV_GREEN, CV_SHADOW);
        }
    }

    /* 2 x 4 art grid: arts[0..3] left column, arts[4..7] right */
    for (int idx = 0; idx < NART; idx++) {
        const ArtDef *ad = &a->cd->arts[idx];
        int x = (idx >> 2) ? 82 : 10, y = 22 + 9 * (idx & 3);
        bool chain = s_state == BS_CHAIN;
        bool ready = chain ? (ad->kind <= K_ETHER) : (a->cdn[idx] == 0 && !a->stt[ST_SEAL]);
        int col = !ready ? CV_GREY : ad->kind == K_HEAL ? CV_GREEN : ad->kind == K_BUFF ? CV_PALE : CV_WHITE;

        /* Show art level on HUD */
        u8 art_lv = 1;
        if (a->char_id < 7) art_lv = g_art_lv[a->char_id][idx];
        char namebuf[24];
        char *p = put_s(namebuf, ad->name);
        if (art_lv > 1) { p = put_s(p, " Lv"); p = put_n(p, art_lv); }
        *p = 0;

        cv_text(x, y, namebuf, col, CV_SHADOW);
        if (idx == s_sel) cv_text(x - 6, y, ">", CV_GOLD, CV_SHADOW);
        if (!chain && a->cdn[idx] > 0)
            cv_hbar(x, y + 10, 58, 1, ad->cd - a->cdn[idx], ad->cd, CV_ORANGE, CV_DARK);
    }
}

static void hud_vision(void)
{
    panel(0, 14, 150, 50);
    const Enemy *e = &E[s_vis_who];
    cv_text(6, 15, "VISION!", CV_RED, CV_SHADOW);
    cv_text(46, 15, e->d->name, CV_NAME, CV_SHADOW);
    cv_text(6, 26, g_art_names[e->art], CV_ORANGE, CV_SHADOW);
    cv_text(6, 38, "L: SHIELD", CV_CYAN, CV_SHADOW);
    cv_text(70, 38, "R: SPEED UP", CV_GREEN, CV_SHADOW);
    cv_hbar(6, 52, 138, 3, s_vis_t, 100, CV_RED, CV_DARK);
}

/* ---- BS_ITEM menu ------------------------------------------------------------- */
static void hud_item(void)
{
    panel(0, 14, 240, 50);
    if (sItemStage == 0) {
        /* pick an item */
        int n = sItemN;
        if (n == 0) {
            cv_text(6, 18, "No items!", CV_GREY, CV_SHADOW);
            return;
        }
        for (int i = 0; i < n; i++) {
            int id = sItemList[i];
            const ItemDef *d = inv_item(id);
            int y = 18 + i * 9;
            int col = (i == sItemSel) ? CV_GOLD : CV_WHITE;
            if (i == sItemSel) cv_text(6, y, ">", CV_CYAN, CV_SHADOW);
            cv_text(14, y, d->name, col, CV_SHADOW);
            cv_num(130, y, g_items[id], col);
            cv_text(150, y, d->desc, CV_PALE, CV_SHADOW);
        }
    } else {
        /* pick a target ally */
        cv_text(6, 18, "Use on who?", CV_CYAN, CV_SHADOW);
        for (int i = 0; i < n_allies; i++) {
            const Ally *a = &A[i];
            int y = 28 + i * 9;
            int col = (i == sItemTgt) ? CV_GOLD : (a->hp <= 0 ? CV_GREY : CV_NAME);
            if (i == sItemTgt) cv_text(6, y, ">", CV_CYAN, CV_SHADOW);
            cv_text(14, y, a->cd->name, col, CV_SHADOW);
            cv_hbar(60, y + 4, 40, 3, a->hp > 0 ? a->hp : 0, a->maxhp, CV_GREEN, CV_DARK);
            cv_num(110, y, a->hp > 0 ? a->hp : 0, col);
        }
    }
}

/* ---- BS_ITEM input -------------------------------------------------------------- */
void battle_item_update(void)
{
    if (sItemStage == 0) {
        if (KEY_PRESSED(KEY_UP) && sItemSel > 0) { sItemSel--; sfx_play(SFX_CURSOR); s_ui_dirty = true; }
        if (KEY_PRESSED(KEY_DOWN) && sItemSel + 1 < sItemN) { sItemSel++; sfx_play(SFX_CURSOR); s_ui_dirty = true; }
        if (KEY_PRESSED(KEY_A)) { sItemStage = 1; sItemTgt = 0; s_ui_dirty = true; }
        if (KEY_PRESSED(KEY_B)) { set_state(BS_FIGHT); }
    } else {
        int alive = 0;
        for (int i = 0; i < n_allies; i++) if (A[i].hp > 0) alive++;
        if (KEY_PRESSED(KEY_UP) && sItemTgt > 0) { sItemTgt--; sfx_play(SFX_CURSOR); s_ui_dirty = true; }
        if (KEY_PRESSED(KEY_DOWN) && sItemTgt + 1 < alive) { sItemTgt++; sfx_play(SFX_CURSOR); s_ui_dirty = true; }
        if (KEY_PRESSED(KEY_A)) {
            int id = sItemList[sItemSel];
            const ItemDef *d = inv_item(id);
            if (!inv_take(id, 1)) { set_state(BS_FIGHT); return; }
            Ally *t = &A[sItemTgt];
            int amt = 0;
            if (d->type == IT_HP) amt = d->value;
            else if (d->type == IT_TALENT) amt = d->value;
            else if (d->type == IT_REVIVE) { if (t->hp <= 0) { t->hp = t->maxhp / 2; t->state = AS_IDLE; } }
            else if (d->type == IT_CURE) { for (int s = 1; s < ST_COUNT; s++) t->stt[s] = 0; }
            else if (d->type == IT_ATK || d->type == IT_ETH || d->type == IT_DEF || d->type == IT_SPD) {
                /* simple buff: apply a status for a short time */
                int st = d->type == IT_ATK ? ST_SHIELD : d->type == IT_ETH ? ST_SHIELD : d->type == IT_DEF ? ST_ARMOUR : ST_HASTE;
                ally_status(sItemTgt, st);
                t->stt[st] = 180;
            }
            if (amt) {
                if (d->type == IT_HP) heal_ally(sItemTgt, amt);
                else if (d->type == IT_TALENT) { t->talent += amt; if (t->talent > 100) t->talent = 100; }
            }
            s_ui_dirty = true;
            sItemStage = 0; sItemSel = 0; sItemTgt = 0;
            set_state(BS_FIGHT);
        }
        if (KEY_PRESSED(KEY_B)) { sItemStage = 0; s_ui_dirty = true; }
    }
}

void ui_draw(void)
{
    if (!s_ui_dirty && (s_t & 1)) return;
    s_ui_dirty = false;
    cv_clear();
    hud_enemies();
    hud_party();
    if (s_state == BS_VISION) hud_vision();
    else if (s_state == BS_CHAIN && s_csub == CH_INTRO) {
        panel(0, 14, 150, 50);
        cv_text(34, 30, "CHAIN ATTACK!", CV_GOLD, CV_SHADOW);
    } else if (s_state == BS_ITEM) hud_item();
    else hud_palette();
}

/* ---------------------------------------------------------------- OAM pass */
static void mark(int kind, int x, int y)
{
    oam_add(x - 4, y + (((s_t >> 3) & 1) ? 1 : 0), SPR_8x8, s_mark_tile + kind, s_pop_pal, 0, 0);
}

void draw_sprites(void)
{
    oam_begin();
    for (int i = 0; i < n_allies; i++) {
        Ally *a = &A[i];
        int x, y; ally_pos(a, &x, &y);
        int fr;
        switch (a->state) {
            case AS_DOWN:    fr = 10; break;
            case AS_VICTORY: fr = 8 + ((s_t >> 4) & 1); break;
            case AS_STRIKE:  fr = 3; break;
            case AS_DASH: case AS_BACK: fr = 2; break;
            case AS_CAST:    fr = 6 + ((s_t >> 3) & 1); break;
            default:         fr = a->flash ? 5 : (s_state == BS_CHAIN ? 7 : ((s_t >> 4) & 1)); break;
        }
        if (fr != a->last_frame) { sheet_upload(a->rt, fr, a->tile); a->last_frame = (u8)fr; }
        oam_add(x - 16, y - 32, SPR_32x32, a->tile, a->rt->pal, 1, 0);
        if (a->hp > 0 && i == s_ctrl && s_state != BS_VICTORY) mark(1, x, y - 40);
    }
    for (int ei = 0; ei < n_enemies; ei++) {
        Enemy *e = &E[ei];
        if (e->state == ES_GONE) continue;
        if (e->state == ES_DYING && (s_t & 2)) continue;
        int fr = (e->state == ES_WINDUP || e->state == ES_LUNGE) ? 2 :
                 (e->flash || e->stt[ST_TOPPLE] || e->stt[ST_DAZE] || e->stt[ST_LAUNCH] || e->state == ES_DYING) ? 3 : ((s_t >> 4) & 1);
        if (fr != e->last_frame) { sheet_upload(e->rt, fr, e->tile); e->last_frame = (u8)fr; }
        int x, y; enemy_pos(e, &x, &y);
        oam_add(x - 32, y - 64, SPR_64x64, e->tile, e->rt->pal, 1, 0);
        if (e->hp > 0 && s_state != BS_VICTORY) {
            if (s_state == BS_VISION && ei == s_vis_who) mark(2, x, y - 70);
            else if (ei == s_tgt) mark(0, x, y - 70);
        }
    }
    for (int i = 0; i < NFX; i++) if (s_fx[i].on) {
        Fx *f = &s_fx[i];
        int frame = bios_div(f->t, k_fx_speed[f->kind]);
        if (frame >= k_fx_frames[f->kind]) { f->on = 0; continue; }
        f->t++;
        int big = f->kind != FX_HIT && f->kind != FX_HEAL;
        int tile = s_fx_tile + k_fx_off[f->kind] + frame * (big ? 16 : 4);
        oam_add(f->x - (big ? 16 : 8), f->y - (big ? 16 : 8), big ? SPR_32x32 : SPR_16x16, tile, PAL_OBJ_FX, 0, 0);
    }
    for (int i = 0; i < NPOP; i++) if (s_pop[i].on) {
        Pop *p = &s_pop[i];
        if (++p->t > 44) { p->on = 0; continue; }
        if (p->t <= 36 || !(p->t & 1))
            oam_add(p->x - 32, p->y - 16 - (p->t < 16 ? p->t : 16), SPR_64x32, s_pop_tile + i * 32, s_pop_pal, 0, 0);
    }
}
