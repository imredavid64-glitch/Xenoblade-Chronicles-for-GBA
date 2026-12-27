/* Field menus on the 240x64 text canvas: list widget, ITEMS / EQUIP / GEMS / SKILLS / STATUS, town shop + training. */
#include "fieldmenu.h"
#include "gfx.h"
#include "text.h"
#include "audio.h"
#include "inv.h"
#include "story.h"
#include "battle.h"
#include "mapdefs.h"
#include "world_data.h"
#include "world.h"

static void (*s_tick)(void);
void fm_init(void (*tick)(void)) { s_tick = tick; }

static void present(void)
{
    if (s_tick) s_tick();
    else { oam_begin(); gfx_flush(); }
}

static void close_ui(void)
{
    cv_clear();
    text_show(false);
}

static char s_hdr[32];
static char s_info[72];
static char s_title[28];
static char s_slotbuf[40];    /* slot row text (kept apart from the list title in s_title) */

static const char *gold_hdr(void)
{
    char *p = put_s(s_hdr, "GOLD ");
    p = put_n(p, (int)g_gold);
    *p = 0;
    return s_hdr;
}

/* ---- list widget -------------------------------------------------------------------------- */
#define ROWS 3
#define ROW_X 18
#define NUM_X 216

static void list_draw(const char *title, const char *right, int n, RowFn row, InfoFn info, int cur, int top)
{
    cv_clear();
    cv_frame(2, 0, 236, 64);
    cv_text(10, 3, title, CV_GOLD, CV_SHADOW);
    if (right) cv_text(230 - cv_width(right), 3, right, CV_CYAN, CV_SHADOW);
    if (!n) cv_text(ROW_X, 26, "(nothing here)", CV_GREY, CV_SHADOW);
    for (int r = 0; r < ROWS && top + r < n; r++) {
        int i = top + r, y = 15 + r * 11;
        bool sel = i == cur;
        if (sel) cv_text(8, y, ">", CV_GOLD, CV_SHADOW);
        row(i, ROW_X, y, sel ? CV_WHITE : CV_PALE);
    }
    if (top > 0) cv_text(228, 15, "^", CV_GOLD, CV_SHADOW);
    if (top + ROWS < n) cv_text(228, 37, "v", CV_GOLD, CV_SHADOW);
    if (info && n) {
        const char *s = info(cur);
        if (s) cv_text(10, 50, s, CV_GREY, CV_SHADOW);
    }
    text_show(true);
}

/* Returns the chosen index (A) or -1 (B).  The panel stays up until the caller clears it. */
int fm_list(const char *title, const char *right, int n, RowFn row, InfoFn info, int start)
{
    int cur = start < 0 ? 0 : start, top = 0, hold = 0;
    if (cur >= n) cur = n ? n - 1 : 0;
    if (cur >= ROWS) top = cur - ROWS + 1;
    bool dirty = true;
    for (;;) {
        gfx_frame_begin();
        int mv = 0;
        u16 d = KEY_DOWN_NOW(KEY_UP) ? KEY_UP : KEY_DOWN_NOW(KEY_DOWN) ? KEY_DOWN : 0;
        if (d) {
            hold++;
            if (hold == 1 || (hold > 16 && (hold & 3) == 0)) mv = d == KEY_UP ? -1 : 1;
        } else hold = 0;
        if (KEY_PRESSED(KEY_L)) mv = -ROWS;
        if (KEY_PRESSED(KEY_R)) mv = ROWS;
        if (mv && n > 0) {
            int nc = cur + mv;
            if (mv == 1 || mv == -1) nc = nc < 0 ? n - 1 : nc >= n ? 0 : nc;
            else nc = nc < 0 ? 0 : nc >= n ? n - 1 : nc;
            if (nc != cur) { cur = nc; sfx_play(SFX_CURSOR); dirty = true; }
            if (cur < top) top = cur;
            if (cur >= top + ROWS) top = cur - ROWS + 1;
        }
        if (KEY_PRESSED(KEY_A) && n > 0) { sfx_play(SFX_SELECT); return cur; }
        if (KEY_PRESSED(KEY_B)) { sfx_play(SFX_CANCEL); return -1; }
        if (dirty) { list_draw(title, right, n, row, info, cur, top); dirty = false; }
        present();
    }
}

static void toast(const char *msg)
{
    cv_clear();
    cv_frame(20, 16, 200, 32);
    cv_text(20 + ((200 - cv_width(msg)) >> 1), 28, msg, CV_WHITE, CV_SHADOW);
    text_show(true);
    for (;;) {
        gfx_frame_begin();
        if (KEY_PRESSED(KEY_A) || KEY_PRESSED(KEY_B)) break;
        present();
    }
}

static const char *const *s_strs;
static void row_str(int i, int x, int y, int col) { cv_text(x, y, s_strs[i], col, CV_SHADOW); }

int fm_menu(const char *title, const char *const *items, int n, int start)
{
    s_strs = items;
    return fm_list(title, 0, n, row_str, 0, start);
}

/* ---- party helpers ------------------------------------------------------------------------ */
static const char *const k_names[5] = { "SHULK", "REYN", "FIORA", "DUNBAN", "MELIA" };
static const char *const k_slots[3] = { "WEAPON", "ARMOR", "ACCESSORY" };
static const char *const k_gtype[9] = { "ATK", "ETH", "AGI", "HP", "TALENT", "DEF", "CRIT", "BLOCK", "HEAL" };

static int s_pc[5], s_npc;
static int s_ch;

static void party_build(void)
{
    int m = story_party_mask();
    s_npc = 0;
    for (int c = 0; c < 5; c++) if (m & (1 << c)) s_pc[s_npc++] = c;
}

static const char *eq_name(int ch, int slot)
{
    int e = eq_current(ch, slot);
    return e < 0 ? "-" : g_equip_defs[e].name;
}

static void row_char(int i, int x, int y, int col)
{
    int c = s_pc[i];
    cv_text(x, y, k_names[c], col, CV_SHADOW);
    cv_text(x + 62, y, eq_name(c, 0), CV_GREY, CV_SHADOW);
}

static int pick_char(const char *title, int start)
{
    party_build();
    return fm_list(title, 0, s_npc, row_char, 0, start);
}

static const char *title_for(const char *what, int ch)
{
    char *p = put_s(s_title, what);
    p = put_s(p, k_names[ch]);
    *p = 0;
    return s_title;
}

/* final stats of ch at the shared party level, as the battle will see them */
static const char *stats_hdr(int ch)
{
    int hp, atk, def, eth, agi;
    battle_hero_stats(ch, story_level(), &hp, &atk, &def, &eth, &agi);
    char *p = put_s(s_hdr, "ATK ");
    p = put_n(p, atk);
    p = put_s(p, " DEF ");
    p = put_n(p, def);
    p = put_s(p, " ETH ");
    p = put_n(p, eth);
    *p = 0;
    return s_hdr;
}

/* ---- ITEMS -------------------------------------------------------------------------------- */
static u8 s_ids[NITEMS + 1];

static void row_item(int i, int x, int y, int col)
{
    int id = s_ids[i];
    cv_text(x, y, inv_item(id)->name, col, CV_SHADOW);
    cv_num(NUM_X, y, g_items[id], col);
}

static const char *info_item(int i) { return inv_item(s_ids[i])->desc; }

void fm_items(void)
{
    int n = inv_list(s_ids, NITEMS, 3), sel = 0;
    if (!n) { toast("Your pack is empty."); close_ui(); return; }
    for (;;) {
        sel = fm_list("ITEMS", gold_hdr(), n, row_item, info_item, sel);
        if (sel < 0) break;
    }
    close_ui();
}

/* ---- EQUIP -------------------------------------------------------------------------------- */
static int s_slot;
static int s_eql[64];
static bool s_has_remove;

static char *add_stat(char *p, char *start, const char *name, int v)
{
    if (!v) return p;
    if (p != start) *p++ = ' ';
    p = put_s(p, name);
    *p++ = ' ';
    if (v > 0) *p++ = '+';
    return put_n(p, v);
}

static const char *equip_str(int e)
{
    const EquipDef *d = &g_equip_defs[e];
    char *st = s_info, *p = s_info;
    p = add_stat(p, st, "ATK", d->atk);
    p = add_stat(p, st, "DEF", d->def);
    p = add_stat(p, st, "ETH", d->ether);
    p = add_stat(p, st, "AGI", d->agi);
    p = add_stat(p, st, "HP", d->hp_bonus);
    p = add_stat(p, st, "TAL", d->talent_bonus);
    if (d->gem_slots) {
        if (p != st) *p++ = ' ';
        p = put_s(p, "GEM ");
        p = put_n(p, d->gem_slots);
    }
    if (p == st) p = put_s(p, "No bonuses");
    *p = 0;
    return s_info;
}

static void row_slot(int i, int x, int y, int col)
{
    cv_text(x, y, k_slots[i], col, CV_SHADOW);
    cv_text(x + 66, y, eq_name(s_ch, i), CV_WHITE, CV_SHADOW);
}

static const char *info_slot(int i)
{
    int e = eq_current(s_ch, i);
    return e < 0 ? "Nothing equipped" : equip_str(e);
}

static void row_gear(int i, int x, int y, int col)
{
    if (s_has_remove && i == 0) { cv_text(x, y, "(TAKE OFF)", col, CV_SHADOW); return; }
    int e = s_eql[i];
    cv_text(x, y, g_equip_defs[e].name, col, CV_SHADOW);
    if (e == eq_current(s_ch, s_slot)) cv_text(NUM_X - 6, y, "E", CV_GREEN, CV_SHADOW);
}

static const char *info_gear(int i)
{
    if (s_has_remove && i == 0) return "Unequip this slot";
    return equip_str(s_eql[i]);
}

static void gear_pick(int ch, int slot)
{
    int sel = 0;
    for (;;) {
        int cur = eq_current(ch, slot), n = 0;
        s_has_remove = cur >= 0;
        if (s_has_remove) s_eql[n++] = -1;
        n += eq_list(ch, slot, s_eql + n, 60);
        if (!n) { toast("Nothing to equip."); return; }
        s_ch = ch; s_slot = slot;
        if (sel >= n) sel = n - 1;
        sel = fm_list(k_slots[slot], stats_hdr(ch), n, row_gear, info_gear, sel);
        if (sel < 0) return;
        if (s_has_remove && sel == 0) eq_unequip(ch, slot);
        else eq_equip(ch, s_eql[sel]);
        return;
    }
}

void fm_equip(void)
{
    int ci = 0;
    for (;;) {
        ci = pick_char("EQUIP - WHO?", ci);
        if (ci < 0) break;
        int ch = s_pc[ci], si = 0;
        for (;;) {
            s_ch = ch;
            const char *t = title_for("EQUIP ", ch);
            si = fm_list(t, stats_hdr(ch), 3, row_slot, info_slot, si);
            if (si < 0) break;
            gear_pick(ch, si);
        }
    }
    close_ui();
}

/* ---- GEMS --------------------------------------------------------------------------------- */
static u8 s_gl[GEM_COUNT + 1];
static bool s_gem_remove;

static const char *gem_str(int g)
{
    const GemDef *d = &g_gem_defs[g];
    char *p = put_s(s_info, k_gtype[d->type < 9 ? d->type : 0]);
    p = put_s(p, " +");
    p = put_n(p, d->value);
    *p = 0;
    return s_info;
}

static int sockets_used(int ch, int slot)
{
    int u = 0;
    for (int k = 0; k < 3; k++) if (g_socket[ch][slot][k]) u++;
    return u;
}

static void row_gslot(int i, int x, int y, int col)
{
    cv_text(x, y, k_slots[i], col, CV_SHADOW);
    cv_text(x + 66, y, eq_name(s_ch, i), CV_GREY, CV_SHADOW);
    char b[8], *p = b;
    p = put_n(p, sockets_used(s_ch, i));
    *p++ = '/';
    p = put_n(p, gem_slots(s_ch, i));
    *p = 0;
    cv_text(NUM_X - cv_width(b) + 6, y, b, gem_slots(s_ch, i) ? CV_GOLD : CV_GREY, CV_SHADOW);
}

static const char *info_gslot(int i)
{
    return gem_slots(s_ch, i) ? "Choose to edit its sockets" : "No sockets on this piece";
}

static void row_socket(int i, int x, int y, int col)
{
    int g = g_socket[s_ch][s_slot][i];
    char b[12], *p = put_s(b, "Socket ");
    p = put_n(p, i + 1);
    *p = 0;
    cv_text(x, y, b, col, CV_SHADOW);
    if (g) cv_text(x + 58, y, g_gem_defs[g - 1].name, CV_WHITE, CV_SHADOW);
    else cv_text(x + 58, y, "empty", CV_GREY, CV_SHADOW);
}

static const char *info_socket(int i)
{
    int g = g_socket[s_ch][s_slot][i];
    return g ? gem_str(g - 1) : "Free socket";
}

static void row_gem(int i, int x, int y, int col)
{
    if (s_gem_remove && i == 0) { cv_text(x, y, "(REMOVE GEM)", col, CV_SHADOW); return; }
    int g = s_gl[i];
    cv_text(x, y, g_gem_defs[g].name, col, CV_SHADOW);
    cv_num(NUM_X, y, g_gem_n[g], col);
}

static const char *info_gem(int i)
{
    if (s_gem_remove && i == 0) return "Return it to the pouch";
    return gem_str(s_gl[i]);
}

static void gem_pick(int ch, int slot, int k)
{
    int n = 0;
    s_gem_remove = g_socket[ch][slot][k] != 0;
    if (s_gem_remove) s_gl[n++] = 0;
    for (int g = 0; g < GEM_COUNT; g++) if (g_gem_n[g]) s_gl[n++] = (u8)g;
    if (!n) { toast("No gems to socket."); return; }
    s_ch = ch; s_slot = slot;
    int sel = fm_list("GEMS", stats_hdr(ch), n, row_gem, info_gem, 0);
    if (sel < 0) return;
    if (s_gem_remove && sel == 0) gem_remove(ch, slot, k);
    else gem_socket(ch, slot, k, s_gl[sel]);
}

void fm_gems(void)
{
    int ci = 0;
    for (;;) {
        ci = pick_char("GEMS - WHO?", ci);
        if (ci < 0) break;
        int ch = s_pc[ci], si = 0;
        for (;;) {
            s_ch = ch;
            si = fm_list(title_for("GEMS ", ch), stats_hdr(ch), 3, row_gslot, info_gslot, si);
            if (si < 0) break;
            int total = gem_slots(ch, si);
            if (!total) { toast("No sockets on this piece."); continue; }
            int ki = 0;
            for (;;) {
                s_ch = ch; s_slot = si;
                ki = fm_list(k_slots[si], stats_hdr(ch), total, row_socket, info_socket, ki);
                if (ki < 0) break;
                gem_pick(ch, si, ki);
            }
        }
    }
    close_ui();
}

/* ---- SKILLS ------------------------------------------------------------------------------- */
static u8 s_sk[SKILL_COUNT];
static int s_skn;

static void row_skill(int i, int x, int y, int col)
{
    int s = s_sk[i];
    bool eq = sk_equipped(s_ch, s);
    cv_text(x, y, g_skill_defs[s].name, eq ? CV_GREEN : col, CV_SHADOW);
    if (sk_known(s_ch, s)) cv_text(NUM_X - cv_width(eq ? "SET" : "OWNED") + 6, y, eq ? "SET" : "OWNED", eq ? CV_GREEN : CV_GREY, CV_SHADOW);
    else cv_num(NUM_X, y, sk_cost(s), (u32)sk_cost(s) <= g_sp ? CV_GOLD : CV_RED);
}

static const char *info_skill(int i) { return g_skill_defs[s_sk[i]].desc; }

static const char *skill_hdr(int ch)
{
    int used = 0;
    for (int k = 0; k < SKILL_SLOTS; k++) if (g_skill_eq[ch][k]) used++;
    char *p = put_s(s_hdr, "SP ");
    p = put_n(p, (int)g_sp);
    p = put_s(p, "  SLOTS ");
    p = put_n(p, used);
    *p++ = '/';
    p = put_n(p, sk_slots(ch));
    *p = 0;
    return s_hdr;
}

void fm_skills(void)
{
    int ci = 0;
    for (;;) {
        ci = pick_char("SKILLS - WHO?", ci);
        if (ci < 0) break;
        int ch = s_pc[ci], sel = 0;
        s_skn = 0;
        for (int s = 0; s < SKILL_COUNT; s++) if (sk_allowed(ch, s)) s_sk[s_skn++] = (u8)s;
        for (;;) {
            s_ch = ch;
            sel = fm_list(title_for("SKILLS ", ch), skill_hdr(ch), s_skn, row_skill, info_skill, sel);
            if (sel < 0) break;
            int s = s_sk[sel];
            if (!sk_known(ch, s)) {
                if (sk_learn(ch, s)) sfx_play(SFX_LEVELUP);
                else toast("Not enough SP.");
            } else if (sk_equipped(ch, s)) {
                sk_toggle(ch, s);
            } else {
                int used = 0;
                for (int k = 0; k < SKILL_SLOTS; k++) if (g_skill_eq[ch][k]) used++;
                if (used >= sk_slots(ch)) toast("No free skill slot.");
                else sk_toggle(ch, s);
            }
        }
    }
    close_ui();
}

/* ---- STATUS ------------------------------------------------------------------------------- */
/* h:mm:ss from the frame counter (59.7 fps) */
static char s_pt[12];
const char *fm_playtime(u32 frames)
{
    u32 sec = (u32)bios_div((int)frames, 60);
    int h = bios_div((int)sec, 3600), m = bios_div(bios_mod((int)sec, 3600), 60), s = bios_mod((int)sec, 60);
    if (h > 99) h = 99;
    char *p = put_n(s_pt, h);
    *p++ = ':'; *p++ = (char)('0' + m / 10); *p++ = (char)('0' + m % 10);
    *p++ = ':'; *p++ = (char)('0' + s / 10); *p++ = (char)('0' + s % 10);
    *p = 0;
    return s_pt;
}

static void status_draw(int c)
{
    int lv = story_level(), hp, atk, def, eth, agi;
    u32 cur, next;
    battle_hero_stats(c, lv, &hp, &atk, &def, &eth, &agi);
    story_xp_for(lv, &cur, &next);
    cv_clear();
    cv_frame(2, 0, 236, 64);
    cv_text(10, 3, k_names[c], CV_GOLD, CV_SHADOW);
    cv_text(72, 3, "LV", CV_PALE, CV_SHADOW);
    cv_num(104, 3, lv, CV_CYAN);
    cv_text(132, 3, "GOLD", CV_PALE, CV_SHADOW);
    cv_num(228, 3, (int)g_gold, CV_GOLD);
    cv_text(10, 16, "HP", CV_WHITE, CV_SHADOW);   cv_num(70, 16, hp, CV_WHITE);
    cv_text(84, 16, "ATK", CV_WHITE, CV_SHADOW);  cv_num(146, 16, atk, CV_WHITE);
    cv_text(158, 16, "DEF", CV_WHITE, CV_SHADOW); cv_num(226, 16, def, CV_WHITE);
    cv_text(10, 28, "ETH", CV_WHITE, CV_SHADOW);  cv_num(70, 28, eth, CV_WHITE);
    cv_text(84, 28, "AGI", CV_WHITE, CV_SHADOW);  cv_num(146, 28, agi, CV_WHITE);
    cv_text(158, 28, "SP", CV_WHITE, CV_SHADOW);  cv_num(226, 28, (int)g_sp, CV_CYAN);
    cv_text(10, 40, "EXP", CV_WHITE, CV_SHADOW);  cv_num(70, 40, (int)g_xp, CV_WHITE);
    if (lv < LV_MAX) {
        cv_text(84, 40, "NEXT", CV_PALE, CV_SHADOW);
        cv_num(146, 40, (int)next, CV_WHITE);
    }
    cv_text(10, 51, "< > CHANGE    B BACK", CV_GREY, CV_SHADOW);
    { const char *pt = fm_playtime(g_playtime); cv_text(230 - cv_width(pt), 51, pt, CV_CYAN, CV_SHADOW); }
    text_show(true);
}

void fm_status(void)
{
    party_build();
    int ci = 0;
    bool dirty = true;
    for (;;) {
        gfx_frame_begin();
        int mv = 0;
        if (KEY_PRESSED(KEY_LEFT) || KEY_PRESSED(KEY_L)) mv = -1;
        if (KEY_PRESSED(KEY_RIGHT) || KEY_PRESSED(KEY_R)) mv = 1;
        if (mv) {
            ci += mv;
            if (ci < 0) ci = s_npc - 1;
            if (ci >= s_npc) ci = 0;
            sfx_play(SFX_CURSOR);
            dirty = true;
        }
        if (KEY_PRESSED(KEY_B) || KEY_PRESSED(KEY_A)) { sfx_play(SFX_CANCEL); break; }
        if (dirty) { status_draw(s_pc[ci]); dirty = false; }
        present();
    }
    close_ui();
}

/* ---- SHOP --------------------------------------------------------------------------------- */
static int worn(int e)
{
    for (int c = 0; c < 5; c++)
        for (int s = 0; s < 3; s++) if (g_equipped[c][s] == e + 1) return 1;
    return 0;
}

static void row_price(const char *name, int have, int price, int x, int y, int col)
{
    cv_text(x, y, name, col, CV_SHADOW);
    if (have >= 0) cv_num(150, y, have, CV_GREY);
    cv_num(NUM_X, y, price, (u32)price <= g_gold ? CV_GOLD : CV_RED);
}

static const char *info_buy_item(int i)
{
    const ItemDef *d = inv_item(s_ids[i]);
    return d->desc;
}

static void row_buy_item(int i, int x, int y, int col)
{
    const ItemDef *d = inv_item(s_ids[i]);
    row_price(d->name, g_items[s_ids[i]], d->price, x, y, col);
}

static void shop_items(void)
{
    int sel = 0;
    for (;;) {
        int n = shop_item_list(s_ids, NITEMS);
        sel = fm_list("BUY ITEMS", gold_hdr(), n, row_buy_item, info_buy_item, sel);
        if (sel < 0) return;
        int id = s_ids[sel], price = inv_item(id)->price;
        if (g_items[id] >= 99) toast("You can't carry more.");
        else if ((u32)price > g_gold) toast("Not enough gold.");
        else { g_gold -= (u32)price; inv_add(id, 1); }
    }
}

static void row_buy_gear(int i, int x, int y, int col)
{
    row_price(g_equip_defs[s_eql[i]].name, -1, g_equip_defs[s_eql[i]].buy_price, x, y, col);
}

static const char *info_buy_gear(int i) { return equip_str(s_eql[i]); }

static void shop_gear(void)
{
    int ci = 0;
    for (;;) {
        ci = pick_char("BUY GEAR - WHO?", ci);
        if (ci < 0) return;
        int ch = s_pc[ci], sel = 0;
        for (;;) {
            int n = shop_gear_list(ch, s_eql, 64);
            if (!n) { toast("Nothing new for sale."); break; }
            if (sel >= n) sel = n - 1;
            sel = fm_list(title_for("GEAR ", ch), gold_hdr(), n, row_buy_gear, info_buy_gear, sel);
            if (sel < 0) break;
            int e = s_eql[sel], price = g_equip_defs[e].buy_price;
            if ((u32)price > g_gold) { toast("Not enough gold."); continue; }
            g_gold -= (u32)price;
            eq_give(e);
            if (eq_current(ch, g_equip_defs[e].slot) < 0) eq_equip(ch, e);
        }
    }
}

static void row_buy_gem(int i, int x, int y, int col)
{
    int g = s_gl[i];
    row_price(g_gem_defs[g].name, g_gem_n[g], g_gem_defs[g].price, x, y, col);
}

static const char *info_buy_gem(int i) { return gem_str(s_gl[i]); }

static void shop_gems(void)
{
    int sel = 0;
    for (;;) {
        int n = shop_gem_list(s_gl, GEM_COUNT);
        sel = fm_list("BUY GEMS", gold_hdr(), n, row_buy_gem, info_buy_gem, sel);
        if (sel < 0) return;
        int g = s_gl[sel], price = g_gem_defs[g].price;
        if (g_gem_n[g] >= 99) toast("You can't carry more.");
        else if ((u32)price > g_gold) toast("Not enough gold.");
        else { g_gold -= (u32)price; g_gem_n[g]++; }
    }
}

static void row_sell_item(int i, int x, int y, int col)
{
    int id = s_ids[i];
    cv_text(x, y, inv_item(id)->name, col, CV_SHADOW);
    cv_num(150, y, g_items[id], CV_GREY);
    cv_num(NUM_X, y, item_sell_value(id), CV_GOLD);
}

static void sell_items(void)
{
    int sel = 0;
    for (;;) {
        u8 all[NITEMS + 1];
        int n = 0, m = inv_list(all, NITEMS, 3);
        for (int i = 0; i < m; i++) if (item_sell_value(all[i]) > 0) s_ids[n++] = all[i];
        if (sel >= n) sel = n ? n - 1 : 0;
        sel = fm_list("SELL ITEMS", gold_hdr(), n, row_sell_item, info_item, sel);
        if (sel < 0) return;
        int id = s_ids[sel];
        if (inv_take(id, 1)) g_gold += (u32)item_sell_value(id);
    }
}

static void row_sell_gear(int i, int x, int y, int col)
{
    cv_text(x, y, g_equip_defs[s_eql[i]].name, col, CV_SHADOW);
    cv_num(NUM_X, y, g_equip_defs[s_eql[i]].sell_price, CV_GOLD);
}

static void sell_gear(void)
{
    int sel = 0;
    for (;;) {
        int n = 0;
        for (int e = 0; e < EQUIP_COUNT && n < 64; e++)
            if (eq_owned(e) && !worn(e) && g_equip_defs[e].sell_price > 0) s_eql[n++] = e;
        if (sel >= n) sel = n ? n - 1 : 0;
        sel = fm_list("SELL GEAR", gold_hdr(), n, row_sell_gear, info_buy_gear, sel);
        if (sel < 0) return;
        eq_sell(s_eql[sel]);
    }
}

static void shop_sell(void)
{
    static const char *const k_sell[2] = { "SELL ITEMS", "SELL GEAR" };
    int i = 0;
    for (;;) {
        s_strs = k_sell;
        i = fm_list("SELL", gold_hdr(), 2, row_str, 0, i);
        if (i < 0) return;
        if (i == 0) sell_items(); else sell_gear();
    }
}

/* timing bar: A in the middle of the sweep gives the best session (quality 0..3) */
static int train_game(void)
{
    int x = 0, dir = 3;
    for (;;) {
        gfx_frame_begin();
        x += dir;
        if (x >= 160) { x = 160; dir = -dir; }
        if (x <= 0) { x = 0; dir = -dir; }
        if (KEY_PRESSED(KEY_A)) break;
        cv_clear();
        cv_frame(2, 0, 236, 64);
        cv_text(10, 3, "TRAINING", CV_GOLD, CV_SHADOW);
        cv_text(10, 50, "Press A in the middle!", CV_GREY, CV_SHADOW);
        cv_rect(40, 24, 160, 12, CV_DARK);
        cv_rect(40 + 40, 24, 80, 12, CV_ORANGE);
        cv_rect(40 + 60, 24, 40, 12, CV_GREEN);
        cv_rect(40 + 74, 24, 12, 12, CV_GOLD);
        cv_rect(40 + x - 1, 20, 3, 20, CV_WHITE);
        text_show(true);
        present();
    }
    int d = x > 80 ? x - 80 : 80 - x;
    return d <= 6 ? 3 : d <= 20 ? 2 : d <= 40 ? 1 : 0;
}

static const char *const k_stats[5] = { "ATTACK", "DEFENCE", "ETHER", "AGILITY", "VITALITY" };
static const char *const k_stat_abbr[5] = { "ATK", "DEF", "ETH", "AGI", "HP" };

static void row_train(int i, int x, int y, int col)
{
    char b[12], *p = put_s(b, "RANK ");
    p = put_n(p, g_train[s_ch][i]);
    *p++ = '/';
    p = put_n(p, TRAIN_MAX);
    *p = 0;
    cv_text(x, y, k_stats[i], col, CV_SHADOW);
    cv_text(x + 56, y, b, CV_WHITE, CV_SHADOW);
    int c = train_cost(s_ch, i);
    if (!c) cv_text(NUM_X - cv_width("MAX") + 6, y, "MAX", CV_GREY, CV_SHADOW);
    else cv_num(NUM_X, y, c, (u32)c <= g_gold ? CV_GOLD : CV_RED);
}

static const char *info_train(int i)
{
    char *p = put_s(s_info, "Per rank +");
    p = put_n(p, train_bonus(i, 1));
    *p++ = ' ';
    p = put_s(p, k_stat_abbr[i]);
    p = put_s(p, "  (now +");
    p = put_n(p, train_bonus(i, g_train[s_ch][i]));
    *p++ = ')';
    *p = 0;
    return s_info;
}

static void shop_train(void)
{
    int ci = 0;
    for (;;) {
        ci = pick_char("TRAIN - WHO?", ci);
        if (ci < 0) return;
        int ch = s_pc[ci], si = 0;
        for (;;) {
            s_ch = ch;
            si = fm_list(title_for("TRAIN ", ch), gold_hdr(), 5, row_train, info_train, si);
            if (si < 0) break;
            int cost = train_cost(ch, si);
            if (!cost) { toast("Already at the top rank."); continue; }
            if ((u32)cost > g_gold) { toast("Not enough gold."); continue; }
            g_gold -= (u32)cost;
            int q = train_game();
            bool up = train_session(ch, si, q);
            sfx_play(up ? SFX_LEVELUP : SFX_BLIP);
            toast(up ? "RANK UP!" : q >= 2 ? "Good session. Progress made." : "Progress made.");
        }
    }
}

/* ---- barter: swap stockpiled goods for rarer ones, and collect reputation rank rewards ---------- */
typedef struct { u8 give, gqty, get, tqty; } Trade;
static const Trade k_trades[] = {
    { COL_FLOWER_1,          3, GIFT_FLOWER_CROWN,        1 },
    { COL_FLOWER_2,          3, GIFT_HERBAL_TEA,          1 },
    { COL_INSECT_1,          3, GIFT_WIND_CHIME,          1 },
    { COL_MINERAL_1,         3, GIFT_SHINY_GEAR,          1 },
    { COL_MINERAL_2,         4, GIFT_ETHER_CRYSTAL,       1 },
    { ITEM_SCRAP_METAL,     10, ITEM_QUALITY_PART,        1 },
    { ITEM_FOG_ESSENCE,      4, ITEM_TALENT_LARGE,        1 },
    { ITEM_ADVANCED_CIRCUIT, 5, ITEM_REVIVE,              2 },
    { GIFT_ENERGY_DRINK,     3, ARTBOOK_ANGER,            1 },
};
/* the inventory only stores item ids below NITEMS; keep every barter entry inside that range */
_Static_assert(ARTBOOK_ANGER < NITEMS && ITEM_QUALITY_PART < NITEMS && GIFT_FLOWER_CROWN < NITEMS, "trade ids");
#define NTRADES ((int)(sizeof k_trades / sizeof k_trades[0]))
#define REP_PER_RANK 100
#define REP_RANKS 7

static int rep_rank(void)
{
    int r = bios_div(world_reputation(), REP_PER_RANK);
    return r > REP_RANKS ? REP_RANKS : r;
}

static int rep_unclaimed(void)
{
    int n = 0;
    for (int r = 1; r <= rep_rank(); r++) if (!world_rep_rank_claimed(r)) n++;
    return n;
}

static void row_trade(int i, int x, int y, int col)
{
    if (i >= NTRADES) {
        cv_text(x, y, "CLAIM REWARDS", col, CV_SHADOW);
        cv_num(NUM_X, y, rep_unclaimed(), rep_unclaimed() ? CV_GOLD : CV_GREY);
        return;
    }
    const Trade *t = &k_trades[i];
    const ItemDef *d = inv_item(t->get);
    cv_text(x, y, d ? d->name : "?", col, CV_SHADOW);
    cv_num(NUM_X, y, inv_count(t->give), inv_count(t->give) >= t->gqty ? CV_GREEN : CV_RED);
}

static const char *info_trade(int i)
{
    char *p;
    if (i >= NTRADES) {
        p = put_s(s_info, "Reputation rank ");
        p = put_n(p, rep_rank());
        p = put_s(p, "/");
        p = put_n(p, REP_RANKS);
    } else {
        const Trade *t = &k_trades[i];
        p = put_s(s_info, "Give ");
        p = put_n(p, t->gqty);
        *p++ = 'x';
        const ItemDef *d = inv_item(t->give);
        p = put_s(p, d ? d->name : "?");
    }
    *p = 0;
    return s_info;
}

/* rank r pays gold, and every other rank also an item */
static void rep_claim_all(void)
{
    int claimed = 0, gold = 0;
    for (int r = 1; r <= rep_rank(); r++) {
        if (world_rep_rank_claimed(r)) continue;
        world_rep_rank_claim(r);
        claimed++;
        gold += 200 * r;
        switch (r) {
        case 2: inv_add(ITEM_HEAL_LARGE, 3); break;
        case 4: inv_add(ITEM_TALENT_LARGE, 2); break;
        case 6: inv_add(ITEM_REVIVE, 3); break;
        case 7: inv_add(GIFT_ETHER_CONDUCTOR, 1); break;
        default: break;
        }
    }
    if (!claimed) { toast("No rewards waiting. Explore to raise reputation."); return; }
    g_gold += (u32)gold;
    sfx_play(SFX_LEVELUP);
    char *p = put_s(s_info, "Rewards claimed! +");
    p = put_n(p, gold);
    p = put_s(p, " gold");
    *p = 0;
    toast(s_info);
}

static void fm_trade(void)
{
    int sel = 0;
    for (;;) {
        sel = fm_list("TRADE", gold_hdr(), NTRADES + 1, row_trade, info_trade, sel);
        if (sel < 0) return;
        if (sel >= NTRADES) { rep_claim_all(); continue; }
        const Trade *t = &k_trades[sel];
        if (inv_count(t->give) < t->gqty) { toast("You don't have enough to trade."); continue; }
        if (inv_count(t->get) + t->tqty > 99) { toast("You can't carry more."); continue; }
        inv_take(t->give, t->gqty);
        inv_add(t->get, t->tqty);
        sfx_play(SFX_SELECT);
        toast("Trade complete!");
    }
}

void fm_shop(void)
{
    static const char *const k_shop[6] = { "BUY ITEMS", "BUY GEAR", "BUY GEMS", "SELL", "TRAINING", "TRADE" };
    int i = 0;
    for (;;) {
        s_strs = k_shop;
        i = fm_list("SHOP", gold_hdr(), 6, row_str, 0, i);
        if (i < 0) break;
        switch (i) {
        case 0: shop_items(); break;
        case 1: shop_gear(); break;
        case 2: shop_gems(); break;
        case 3: shop_sell(); break;
        case 4: shop_train(); break;
        default: fm_trade(); break;
        }
    }
    close_ui();
}

/* ---- OPTIONS ------------------------------------------------------------------------------ */
static const char *const k_speed[3] = { "SLOW", "NORMAL", "FAST" };

static void options_draw(int cur)
{
    static const char *const lab[OPT_COUNT] = { "MUSIC", "SOUND FX", "TEXT SPEED" };
    cv_clear();
    cv_frame(2, 0, 236, 64);
    cv_text(10, 3, "OPTIONS", CV_GOLD, CV_SHADOW);
    for (int i = 0; i < OPT_COUNT; i++) {
        int y = 15 + i * 11, col = i == cur ? CV_WHITE : CV_PALE;
        if (i == cur) cv_text(8, y, ">", CV_GOLD, CV_SHADOW);
        cv_text(ROW_X, y, lab[i], col, CV_SHADOW);
        if (i < OPT_TEXT) {
            cv_hbar(110, y + 1, 80, 6, g_opt[i], 10, CV_CYAN, CV_DARK);
            cv_num(228, y, g_opt[i], col);
        } else {
            cv_text(228 - cv_width(k_speed[g_opt[i]]), y, k_speed[g_opt[i]], col, CV_SHADOW);
        }
    }
    cv_text(10, 51, "< > ADJUST    B BACK", CV_GREY, CV_SHADOW);
    text_show(true);
}

void fm_options(void)
{
    int cur = 0;
    bool dirty = true;
    for (;;) {
        gfx_frame_begin();
        if (KEY_PRESSED(KEY_UP))   { cur = cur ? cur - 1 : OPT_COUNT - 1; sfx_play(SFX_CURSOR); dirty = true; }
        if (KEY_PRESSED(KEY_DOWN)) { cur = cur < OPT_COUNT - 1 ? cur + 1 : 0; sfx_play(SFX_CURSOR); dirty = true; }
        int d = KEY_PRESSED(KEY_LEFT) ? -1 : KEY_PRESSED(KEY_RIGHT) ? 1 : 0;
        if (d) {
            int max = cur == OPT_TEXT ? 2 : 10, v = g_opt[cur] + d;
            if (v < 0) v = 0;
            if (v > max) v = max;
            if (v != g_opt[cur]) {
                g_opt[cur] = (u8)v;
                opt_apply();
                sfx_play(cur == OPT_MUSIC ? SFX_CURSOR : SFX_SELECT);
                dirty = true;
            }
        }
        if (KEY_PRESSED(KEY_B) || KEY_PRESSED(KEY_START)) { sfx_play(SFX_CANCEL); break; }
        if (dirty) { options_draw(cur); dirty = false; }
        present();
    }
    close_ui();
}

/* ---- BESTIARY ----------------------------------------------------------------------------- */
static void row_beast(int i, int x, int y, int col)
{
    if (!g_kills[i]) { cv_text(x, y, "???", CV_GREY, CV_SHADOW); return; }
    cv_text(x, y, g_enemy_defs[i].name, col, CV_SHADOW);
    cv_num(NUM_X, y, g_kills[i], CV_CYAN);
    cv_text(NUM_X + 3, y, "x", CV_GREY, CV_SHADOW);
}

static const char *info_beast(int i)
{
    if (!g_kills[i]) return "Defeat it to record its data.";
    const EnemyDef *e = &g_enemy_defs[i];
    char *p = put_s(s_info, "HP ");
    p = put_n(p, e->hp);
    p = put_s(p, "  EXP ");
    p = put_n(p, e->exp);
    p = put_s(p, "  GOLD ");
    p = put_n(p, e->gold);
    *p = 0;
    return s_info;
}

void fm_bestiary(void)
{
    int seen = 0;
    for (int i = 0; i < ENEMY_COUNT; i++) if (g_kills[i]) seen++;
    char *p = put_n(s_hdr, seen);
    *p++ = '/';
    p = put_n(p, ENEMY_COUNT);
    *p = 0;
    int last = 0;
    for (;;) {
        int r = fm_list("BESTIARY", s_hdr, ENEMY_COUNT, row_beast, info_beast, last);
        if (r < 0) break;
        last = r;
    }
    close_ui();
}

/* ---- COLLECTION LOG ----------------------------------------------------------------------- */
#define COL_N 26
#define SETS  3
static const char *const k_area[11] = {
    "Colony 9", "Tephra Cave", "Leg Valley", "Gaur Plain", "Makna Forest", "Satorl Marsh",
    "Eryth Sea", "Alcamoth", "Mechonis", "Prison Island", "Memory Field"
};
static const char *const k_set[SETS] = { "FLOWER SET", "INSECT SET", "MINERAL SET" };
static const u8 k_set_lo[SETS] = { 0, 8, 16 };
static const u8 k_set_n[SETS]  = { 8, 8, 10 };
static const u16 k_set_gold[SETS] = { 1500, 1500, 3000 };
static const u16 k_set_sp[SETS]   = { 600, 600, 1200 };

static int set_have(int s)
{
    int n = 0;
    for (int i = 0; i < k_set_n[s]; i++) if ((g_collected >> (k_set_lo[s] + i)) & 1) n++;
    return n;
}

static void row_col(int i, int x, int y, int col)
{
    if (i >= COL_N) {
        int s = i - COL_N, have = set_have(s);
        bool claimed = (g_collected >> (26 + s)) & 1;
        cv_text(x, y, k_set[s], have == k_set_n[s] && !claimed ? CV_GOLD : col, CV_SHADOW);
        if (claimed) cv_text(NUM_X - cv_width("CLAIMED") + 14, y, "CLAIMED", CV_GREEN, CV_SHADOW);
        else {
            cv_num(NUM_X, y, k_set_n[s], CV_GREY);
            cv_text(NUM_X - 12, y, "/", CV_GREY, CV_SHADOW);
            cv_num(NUM_X - 18, y, have, have == k_set_n[s] ? CV_GOLD : CV_WHITE);
        }
        return;
    }
    if ((g_collected >> i) & 1) cv_text(x, y, inv_item(COL_FLOWER_1 + i)->name, col, CV_SHADOW);
    else cv_text(x, y, "? ? ?", CV_GREY, CV_SHADOW);
}

static const char *info_col(int i)
{
    if (i >= COL_N) {
        int s = i - COL_N;
        if ((g_collected >> (26 + s)) & 1) return "Reward collected.";
        if (set_have(s) == k_set_n[s]) return "Complete!  Press A to claim.";
        char *p = put_s(s_info, "Reward: ");
        p = put_n(p, k_set_gold[s]);
        p = put_s(p, " G + ");
        p = put_n(p, k_set_sp[s]);
        p = put_s(p, " SP");
        *p = 0;
        return s_info;
    }
    const ItemDef *d = inv_item(COL_FLOWER_1 + i);
    if ((g_collected >> i) & 1) return d->desc;
    char *p = put_s(s_info, "Found around ");
    p = put_s(p, k_area[d->area > 10 ? 10 : d->area]);
    *p = 0;
    return s_info;
}

void fm_collection(void)
{
    int last = 0;
    for (;;) {
        char *p = put_n(s_hdr, inv_collected_count());
        *p++ = '/';
        p = put_n(p, COL_N);
        *p = 0;
        int r = fm_list("COLLECTION", s_hdr, COL_N + SETS, row_col, info_col, last);
        if (r < 0) break;
        last = r;
        if (r >= COL_N) {
            int s = r - COL_N;
            if ((g_collected >> (26 + s)) & 1) continue;
            if (set_have(s) < k_set_n[s]) { toast("The set isn't complete yet."); continue; }
            g_collected |= 1u << (26 + s);
            g_gold += k_set_gold[s];
            g_sp += k_set_sp[s];
            sfx_play(SFX_LEVELUP);
            toast("Set complete!  Reward received.");
        }
    }
    close_ui();
}

/* ---- SAVE SLOTS ----------------------------------------------------------------------------- */
static void slot_row(int slot, int x, int y, int col)
{
    SaveData d;
    if (save_load(slot, &d)) {
        char *p = put_s(s_slotbuf, "SLOT ");
        p = put_n(p, slot + 1);
        p = put_s(p, "  ");
        p = put_s(p, g_maps[d.map < MAP_COUNT ? d.map : 0].name);
        p = put_s(p, "  ");
        p = put_s(p, fm_playtime(inv_blob_playtime(d.blob)));
        *p = 0;
        cv_text(x, y, s_slotbuf, col, CV_SHADOW);
    } else {
        char *p = put_s(s_slotbuf, "SLOT ");
        p = put_n(p, slot + 1);
        p = put_s(p, "  - EMPTY -");
        *p = 0;
        cv_text(x, y, s_slotbuf, CV_GREY, CV_SHADOW);
    }
}

static const char *slot_info(int slot)
{
    static char buf[72];
    SaveData d;
    if (save_load(slot, &d)) {
        char *p = put_s(buf, "NG+ ");
        p = put_n(p, inv_blob_ngp(d.blob));
        p = put_s(p, "  Chk: ");
        p = put_n(p, d.checkpoint);
        *p = 0;
        return buf;
    }
    return "No data.";
}

/* returns slot index (0..SAVE_SLOTS-1) or -1 */
int fm_slots(bool saving, int cur_slot)
{
    char *p = put_s(s_title, saving ? "SAVE TO SLOT" : "LOAD SLOT");
    *p = 0;
    int last = cur_slot < 0 ? 0 : cur_slot;
    for (;;) {
        int r = fm_list(s_title, 0, SAVE_SLOTS, slot_row, slot_info, last);
        if (r < 0) break;
        last = r;
        /* if saving, ask before overwriting a different slot */
        if (saving && r != cur_slot) {
            static const char *const yn[2] = { "YES", "NO" };
            if (fm_menu("Overwrite this slot?", yn, 2, 1) == 1) continue;
        }
        return r;
    }
    close_ui();
    return -1;
}

/* slot pick for the title screen - just shows occupied slots */
int fm_title_slots(void)
{
    char *p = put_s(s_title, "SELECT SAVE SLOT");
    *p = 0;
    int last = 0;
    for (;;) {
        int r = fm_list(s_title, 0, SAVE_SLOTS, slot_row, slot_info, last);
        if (r < 0) break;
        last = r;
        return r;
    }
    close_ui();
    return -1;
}
