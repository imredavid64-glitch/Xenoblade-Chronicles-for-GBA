/* PROG field menu screens: PARTY, AFFINITY, SKILL TREE, ARTS, GEM CRAFT */
#include "fm_prog.h"
#include "fieldmenu.h"
#include "gfx.h"
#include "text.h"
#include "audio.h"
#include "inv.h"
#include "prog.h"
#include "prog_arts.h"
#include "party.h"
#include "story.h"
#include "battle.h"

#define NUM_X 216
#define ROWS 3
#define ROW_X 18

static void (*s_tick)(void);
void fmp_init(void (*tick)(void)) { s_tick = tick; }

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

/* string buffers */
static char s_hdr[32];
static char s_info[80];
static char s_title[32];

static char s_hdr[32];
static char s_info[80];
static char s_title[32];

static const char *const k_names[7] = { "SHULK", "REYN", "FIORA", "DUNBAN", "MELIA", "TESS", "PIP" };
static const char *const k_branch[3] = { "OFFENSE", "DEFENSE", "UTILITY" };
static const char *const k_slots[3] = { "WEAPON", "ARMOR", "ACCESSORY" };

static const char *eq_name(int ch, int slot)
{
    int e = eq_current(ch, slot);
    return e < 0 ? "-" : g_equip_defs[e].name;
}

static const char *gold_hdr(void)
{
    char *p = put_s(s_hdr, "SP ");
    p = put_n(p, (int)g_sp);
    *p = 0;
    return s_hdr;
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

/* ===== Helpers (shared with fieldmenu.c) =================================================== */

static int s_ch, s_slot;
static bool s_has_remove;
static int s_eql[64];
static u8 s_ids[NITEMS + 1];
static int s_pc[7];

static char *title_for(const char *what, int ch)
{
    char *p = put_s(s_title, what);
    p = put_s(p, k_names[ch]);
    *p = 0;
    return s_title;
}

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
    int eq_idx = eq_current(s_ch, i);
    cv_text(x + 66, y, eq_idx < 0 ? "-" : g_equip_defs[eq_idx].name, CV_WHITE, CV_SHADOW);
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

static const char *gem_str(int g)
{
    const GemDef *d = &g_gem_defs[g];
    static const char *const k_gt[9] = { "ATK", "ETH", "AGI", "HP", "TAL", "DEF", "CRT", "BLK", "HEA" };
    char *p = put_s(s_info, k_gt[d->type < 9 ? d->type : 0]);
    *p++ = ' ';
    *p++ = '+';
    p = put_n(p, d->value);
    *p = 0;
    return s_info;
}

static void row_item(int i, int x, int y, int col)
{
    int id = s_ids[i];
    cv_text(x, y, inv_item(id)->name, col, CV_SHADOW);
    cv_num(NUM_X, y, g_items[id], col);
}

static const char *info_item(int i) { return inv_item(s_ids[i])->desc; }

static void row_char(int i, int x, int y, int col)
{
    int c = s_pc[i];
    cv_text(x, y, k_names[c], col, CV_SHADOW);
    cv_text(x + 62, y, eq_name(c, 0), CV_GREY, CV_SHADOW);
}

static const char *info_party(int i);
static const char *info_who(int i) { return info_party(s_pc[i]); }

/* ===== PARTY MENU ========================================================================= */

static int s_party_ch = -1;

static void row_party(int i, int x, int y, int col)
{
    bool recruited = party_has(i);
    bool active = false;
    for (int p = 0; p < 3; p++) if (g_party[p] == i) { active = true; break; }
    if (!recruited) {
        cv_text(x, y, k_names[i], CV_GREY, CV_SHADOW);
        cv_text(x + 56, y, "LOCKED", CV_GREY, CV_SHADOW);
    } else {
        cv_text(x, y, k_names[i], active ? CV_GREEN : col, CV_SHADOW);
        if (active) cv_text(x + 56, y, "ACTIVE", CV_GREEN, CV_SHADOW);
    }
}

static const char *info_party(int i)
{
    if (!party_has(i)) return "Recruit through story progress.";
    int hp, atk, def, eth, agi;
    battle_hero_stats(i, story_level(), &hp, &atk, &def, &eth, &agi);
    char *p = put_s(s_info, "HP "); p = put_n(p, hp);
    p = put_s(p, "  ATK "); p = put_n(p, atk);
    p = put_s(p, "  DEF "); p = put_n(p, def);
    p = put_s(p, "  ETH "); p = put_n(p, eth);
    *p = 0;
    return s_info;
}

static void party_action_menu(int ch)
{
    static const char *const k_act[3] = { "VIEW DETAILS", "SET ACTIVE", "EQUIP" };
    s_party_ch = ch;
    for (;;) {
        char *p = put_s(s_title, k_names[ch]);
        *p = 0;
        int r = fm_menu(s_title, k_act, 3, 0);
        if (r < 0) return;
        switch (r) {
        case 0: fm_status(); break;
        case 1: {
            int free = -1;
            for (int p = 0; p < 3; p++) if (g_party[p] == 255) { free = p; break; }
            if (free >= 0) {
                u8 ids[3] = { (u8)ch, g_party[1], g_party[2] };
                party_set_active(ids, 3);
            } else {
                static const char *const k_slot[3] = { "SLOT 1", "SLOT 2", "SLOT 3" };
                int s = fm_menu("REPLACE WHICH?", k_slot, 3, 0);
                if (s >= 0) {
                    u8 ids[3] = { g_party[0], g_party[1], g_party[2] };
                    ids[s] = (u8)ch;
                    party_set_active(ids, 3);
                }
            }
            break;
        }
        case 2: {
            s_ch = ch;
            int si = 0;
            for (;;) {
                si = fm_list(title_for("EQUIP ", ch), stats_hdr(ch), 3, row_slot, info_slot, si);
                if (si < 0) break;
                gear_pick(ch, si);
            }
            break;
        }
        }
    }
}

void fm_party(void)
{
    int last = 0;
    for (;;) {
        int r = fm_list("PARTY", gold_hdr(), NCHARS, row_party, info_party, last);
        if (r < 0) break;
        last = r;
        if (party_has(r)) party_action_menu(r);
    }
    close_ui();
}

/* ===== AFFINITY MENU ======================================================================= */

static u8 s_pa[NCHARS * NCHARS], s_pb[NCHARS * NCHARS];

static int aff_build_pairs(void)
{
    int n = 0;
    for (int a = 0; a < NCHARS; a++)
        for (int b = a + 1; b < NCHARS; b++)
            if (party_has(a) && party_has(b)) { s_pa[n] = (u8)a; s_pb[n] = (u8)b; n++; }
    return n;
}

static void row_aff(int i, int x, int y, int col)
{
    int a = s_pa[i];
    int b = s_pb[i];
    int stars = aff_stars(a, b);
    char *p = put_s(s_title, k_names[a]);
    p = put_s(p, " - ");
    p = put_s(p, k_names[b]);
    *p = 0;
    cv_text(x, y, s_title, col, CV_SHADOW);
    cv_text(NUM_X - 20, y, stars ? "*****" : "-----", stars ? CV_GOLD : CV_GREY, CV_SHADOW);
}

static const char *info_aff(int i)
{
    int a = s_pa[i];
    int b = s_pb[i];
    int stars = aff_stars(a, b);
    char *p = put_s(s_info, "Affinity: ");
    p = put_n(p, stars);
    p = put_s(p, "/4 stars  (");
    p = put_n(p, g_aff[a][b]);
    p = put_s(p, "/255)");
    if (stars > 0) {
        int bonus = tree_link_bonus(stars);
        p = put_s(p, "  Link bonus: +");
        p = put_n(p, bonus);
        *p++ = '%';
    }
    *p = 0;
    return s_info;
}

void fm_affinity(void)
{
    int last = 0;
    for (;;) {
        int np = aff_build_pairs();
        if (!np) { toast("Not enough party members."); break; }
        if (last >= np) last = 0;
        int r = fm_list("AFFINITY", gold_hdr(), np, row_aff, info_aff, last);
        if (r < 0) break;
        last = r;
        int pa = s_pa[r], pb = s_pb[r];

        static const char *const k_act[2] = { "GIVE GIFT", "VIEW PAIR BONUSES" };
        int a = fm_menu(k_names[pa], k_act, 2, 0);
        if (a < 0) continue;
        if (a == 0) {
            u8 gifts[NITEMS];
            int n = inv_list(gifts, NITEMS, 4);
            if (!n) { toast("No gifts in inventory."); continue; }
            int gi = fm_list("SELECT GIFT", gold_hdr(), n, row_item, info_item, 0);
            if (gi >= 0) {
                int item = gifts[gi];
                int pref = gift_preference(pa, item);
                int gain = pref == 3 ? 30 : pref == 2 ? 15 : pref == 1 ? 5 : 0;
                aff_add(pa, pb, gain);
                inv_take(item, 1);
                toast(pref >= 2 ? "They loved it!" : pref == 1 ? "They accepted it." : "They didn't care for it.");
            }
        } else {
            cv_clear();
            cv_frame(2, 0, 236, 64);
            cv_text(10, 3, "LINK BONUSES", CV_GOLD, CV_SHADOW);
            int y = 15;
            for (int b = 0; b < 3; b++) {
                for (int n = 3; n < 6; n++) {
                    if (tree_is_linked(b, n)) {
                        int sk = tree_node_skill(b, n);
                        if (sk > 0) {
                            int stars = aff_stars(pa, pb);
                            int bonus = tree_link_bonus(stars);
                            char *p = put_s(s_title, g_skill_defs[sk - 1].name);
                            *p = 0;
                            cv_text(10, y, s_title, CV_WHITE, CV_SHADOW);
                            char b2[16]; p = put_s(b2, "+"); p = put_n(p, bonus); *p++ = '%'; *p = 0;
                            cv_text(NUM_X - cv_width(b2) + 6, y, b2, CV_GREEN, CV_SHADOW);
                            y += 11;
                            if (y > 50) break;
                        }
                    }
                }
            }
            text_show(true);
            for (;;) { gfx_frame_begin(); if (KEY_PRESSED(KEY_A) || KEY_PRESSED(KEY_B)) break; present(); }
        }
    }
    close_ui();
}

/* ===== SKILL TREE MENU ===================================================================== */

static int s_tree_ch = 0;
static int s_tree_branch = 0;

static void row_tree_branch(int i, int x, int y, int col)
{
    cv_text(x, y, k_branch[i], col, CV_SHADOW);
    int unlocked = 0;
    for (int n = 0; n < 6; n++) if (g_tree_unlocked[s_tree_ch][i][n]) unlocked++;
    char b[8]; *put_s(put_n(b, unlocked), "/6") = 0;
    cv_text(NUM_X - cv_width(b) + 6, y, b, unlocked ? CV_GREEN : CV_GREY, CV_SHADOW);
}

static const char *info_tree_branch(int i)
{
    int unlocked = 0;
    for (int n = 0; n < 6; n++) if (g_tree_unlocked[s_tree_ch][i][n]) unlocked++;
    char *p = put_s(s_info, "Nodes: ");
    p = put_n(p, unlocked);
    p = put_s(p, "/6  SP cost: 1/1/2/2/3/4");
    *p = 0;
    return s_info;
}

static void row_tree_node(int i, int x, int y, int col)
{
    bool unlocked = g_tree_unlocked[s_tree_ch][s_tree_branch][i];
    int sk = tree_node_skill(s_tree_branch, i);
    const char *name = sk ? g_skill_defs[sk - 1].name : "EMPTY";
    bool linked = tree_is_linked(s_tree_branch, i);
    cv_text(x, y, name, unlocked ? CV_GREEN : (tree_can_buy(s_tree_ch, s_tree_branch, i) ? CV_GOLD : CV_GREY), CV_SHADOW);
    if (linked) cv_text(NUM_X - 20, y, "LINK", CV_CYAN, CV_SHADOW);
    char b[8]; *put_s(put_n(b, tree_sp_cost[s_tree_branch][i]), "SP") = 0;
    cv_text(NUM_X - cv_width(b) - 10, y, b, CV_PALE, CV_SHADOW);
}

static const char *info_tree_node(int i)
{
    int sk = tree_node_skill(s_tree_branch, i);
    if (!sk) return "No skill assigned to this node.";
    if (g_tree_unlocked[s_tree_ch][s_tree_branch][i]) return "Unlocked. Press A to view details.";
    if (tree_can_buy(s_tree_ch, s_tree_branch, i)) return "Can unlock. Press A to spend SP.";
    return "Previous node required.";
}

void fm_skill_tree(void)
{
    int ci = 0;
    for (;;) {
        int npc = 0;
        for (int c = 0; c < NCHARS; c++) if (party_has(c)) s_pc[npc++] = c;
        int r = fm_list("SKILL TREE - WHO?", gold_hdr(), npc, row_char, info_who, ci);
        if (r < 0) break;
        ci = r;
        s_tree_ch = s_pc[r];

        int bi = 0;
        for (;;) {
            char *p = put_s(s_title, k_names[s_tree_ch]);
            *p = 0;
            bi = fm_list(s_title, gold_hdr(), 3, row_tree_branch, info_tree_branch, bi);
            if (bi < 0) break;
            s_tree_branch = bi;

            int ni = 0;
            for (;;) {
                char *p = put_s(s_title, k_names[s_tree_ch]);
                p = put_s(p, " - ");
                p = put_s(p, k_branch[s_tree_branch]);
                *p = 0;
                int sp = tree_sp_total(s_tree_ch) - tree_sp_spent(s_tree_ch);
                char spbuf[16]; *put_n(put_s(spbuf, "SP "), sp) = 0;
                ni = fm_list(s_title, spbuf, 6, row_tree_node, info_tree_node, ni);
                if (ni < 0) break;
                if (!g_tree_unlocked[s_tree_ch][s_tree_branch][ni]) {
                    if (tree_can_buy(s_tree_ch, s_tree_branch, ni)) {
                        if (fm_menu("UNLOCK NODE?", (const char*[]){"YES","NO"}, 2, 1) == 0) {
                            tree_buy(s_tree_ch, s_tree_branch, ni);
                        }
                    } else {
                        toast("Prerequisite not met.");
                    }
                }
            }
        }
    }
    close_ui();
}

/* ===== ARTS MENU =========================================================================== */

static int s_art_ch = 0;

static void row_art(int i, int x, int y, int col)
{
    u8 lv = g_art_lv[s_art_ch][i];
    cv_text(x, y, prog_art_name(s_art_ch, i), lv >= 2 ? CV_GREEN : (lv == 1 ? CV_WHITE : CV_GREY), CV_SHADOW);
    if (lv > 1) { char b[8]; *put_n(put_s(b, "Lv"), lv) = 0; cv_text(NUM_X - cv_width(b) + 6, y, b, CV_CYAN, CV_SHADOW); }
    int xp = g_art_xp[s_art_ch][i];
    if (lv < 5) { char b2[16]; *put_n(put_s(b2, "AP "), xp) = 0; cv_text(NUM_X - 60, y, b2, CV_PALE, CV_SHADOW); }
}

static const char *info_art(int i)
{
    u8 lv = g_art_lv[s_art_ch][i];
    if (lv >= 5) return "MAX LEVEL";
    char *p = put_s(s_info, "Level ");
    p = put_n(p, lv);
    p = put_s(p, "  AP ");
    p = put_n(p, g_art_xp[s_art_ch][i]);
    p = put_s(p, " / ");
    p = put_n(p, lv == 1 ? 100 : lv == 2 ? 200 : lv == 3 ? 300 : 400);
    *p = 0;
    return s_info;
}

void fm_arts(void)
{
    int ci = 0;
    for (;;) {
        int npc = 0;
        for (int c = 0; c < NCHARS; c++) if (party_has(c)) s_pc[npc++] = c;
        int r = fm_list("ARTS - WHO?", gold_hdr(), npc, row_char, info_who, ci);
        if (r < 0) break;
        ci = r;
        s_art_ch = s_pc[r];

        int ai = 0;
        for (;;) {
            char *p = put_s(s_title, k_names[s_art_ch]);
            p = put_s(p, " ARTS");
            *p = 0;
            ai = fm_list(s_title, gold_hdr(), NART, row_art, info_art, ai);
            if (ai < 0) break;
            if (g_art_lv[s_art_ch][ai] < 5) {
                static const char *const k_act[2] = { "USE ART BOOK", "VIEW DETAILS" };
                int a = fm_menu(prog_art_name(s_art_ch, ai), k_act, 2, 0);
                if (a < 0) continue;
                if (a == 0) {
                    u8 books[NITEMS];
                    int n = inv_list(books, NITEMS, 5);
                    if (!n) { toast("No art books."); continue; }
                    int bi = fm_list("SELECT ART BOOK", gold_hdr(), n, row_item, info_item, 0);
                    if (bi >= 0) {
                        xp_art_book(s_art_ch, ai);
                        inv_take(books[bi], 1);
                        toast("Art level increased!");
                    }
                }
            }
        }
    }
    close_ui();
}

/* ===== GEM CRAFT MENU ====================================================================== */

static int s_craft_g1 = -1, s_craft_g2 = -1, s_craft_g3 = -1;

static void row_craft_gem(int i, int x, int y, int col)
{
    if (i == 0) { cv_text(x, y, "(CLEAR)", col, CV_SHADOW); return; }
    cv_text(x, y, g_gem_defs[i - 1].name, col, CV_SHADOW);
    cv_num(NUM_X, y, g_gem_n[i - 1], col);
}

static const char *info_craft_gem(int i)
{
    if (i == 0) return "Clear this slot";
    return gem_str(i - 1);
}

static void craft_pick(int slot)
{
    u8 gems[GEM_COUNT + 1];
    int n = 1;
    for (int g = 0; g < GEM_COUNT; g++) if (g_gem_n[g]) gems[n++] = (u8)(g + 1);
    int sel = fm_list("SELECT GEM", gold_hdr(), n, row_craft_gem, info_craft_gem, 0);
    if (sel < 0) return;
    if (sel == 0) {
        if (slot == 1) s_craft_g1 = -1;
        else if (slot == 2) s_craft_g2 = -1;
        else s_craft_g3 = -1;
    } else {
        int g = gems[sel] - 1;
        if (slot == 1) s_craft_g1 = g;
        else if (slot == 2) s_craft_g2 = g;
        else s_craft_g3 = g;
    }
}

void fm_gem_craft(void)
{
    s_craft_g1 = s_craft_g2 = s_craft_g3 = -1;
    for (;;) {
        cv_clear();
        cv_frame(2, 0, 236, 64);
        cv_text(10, 3, "GEM CRAFTING", CV_GOLD, CV_SHADOW);
        cv_text(10, 15, "GEM 1:", CV_WHITE, CV_SHADOW);
        cv_text(10, 26, "GEM 2:", CV_WHITE, CV_SHADOW);
        cv_text(10, 37, "GEM 3:", CV_WHITE, CV_SHADOW);

        if (s_craft_g1 >= 0) cv_text(70, 15, g_gem_defs[s_craft_g1].name, CV_GREEN, CV_SHADOW);
        else cv_text(70, 15, "empty", CV_GREY, CV_SHADOW);
        if (s_craft_g2 >= 0) cv_text(70, 26, g_gem_defs[s_craft_g2].name, CV_GREEN, CV_SHADOW);
        else cv_text(70, 26, "empty", CV_GREY, CV_SHADOW);
        if (s_craft_g3 >= 0) cv_text(70, 37, g_gem_defs[s_craft_g3].name, CV_GREEN, CV_SHADOW);
        else cv_text(70, 37, "empty", CV_GREY, CV_SHADOW);

        if (s_craft_g1 >= 0 && s_craft_g2 >= 0) {
            int res = craft_preview(s_craft_g1, s_craft_g2, s_craft_g3);
            int rate = craft_success_rate(s_craft_g1, s_craft_g2, s_craft_g3);
            cv_text(10, 48, "RESULT:", CV_CYAN, CV_SHADOW);
            if (res) {
                cv_text(70, 48, g_gem_defs[res].name, CV_GOLD, CV_SHADOW);
                char b[16]; *put_s(put_n(b, rate), "%") = 0;
                cv_text(NUM_X - cv_width(b) + 6, 48, b, rate >= 70 ? CV_GREEN : CV_ORANGE, CV_SHADOW);
            } else {
                cv_text(70, 48, "incompatible", CV_RED, CV_SHADOW);
            }
        }

        text_show(true);
        gfx_frame_begin();

        if (KEY_PRESSED(KEY_A)) {
            if (s_craft_g1 >= 0 && s_craft_g2 >= 0) {
                if (craft_execute(s_craft_g1, s_craft_g2, s_craft_g3)) {
                    toast("Crafting successful!");
                } else {
                    toast("Crafting failed!");
                }
                s_craft_g1 = s_craft_g2 = s_craft_g3 = -1;
            } else {
                int slot = (s_craft_g1 < 0) ? 1 : (s_craft_g2 < 0) ? 2 : 3;
                craft_pick(slot);
            }
        } else if (KEY_PRESSED(KEY_B)) {
            if (s_craft_g1 >= 0 || s_craft_g2 >= 0 || s_craft_g3 >= 0) {
                s_craft_g1 = s_craft_g2 = s_craft_g3 = -1;
            } else {
                break;
            }
        } else if (KEY_PRESSED(KEY_L)) {
            cv_clear();
            cv_frame(2, 0, 236, 64);
            cv_text(10, 3, "ETHER FURNACE", CV_GOLD, CV_SHADOW);
            char b[32]; char *p = put_s(b, "LV "); p = put_n(p, g_furnace_level); p = put_s(p, "  XP "); p = put_n(p, g_furnace_xp); *p = 0;
            cv_text(10, 15, b, CV_WHITE, CV_SHADOW);
            cv_text(10, 26, "Unlocks tier up to ", CV_WHITE, CV_SHADOW);
            cv_num(200, 26, g_furnace_level + 1, CV_CYAN);
            cv_text(10, 37, "Success bonus: ", CV_WHITE, CV_SHADOW);
            cv_num(150, 37, g_furnace_level * 8, CV_CYAN);
            cv_text(10, 48, "Press B to return", CV_GREY, CV_SHADOW);
            text_show(true);
            for (;;) { gfx_frame_begin(); if (KEY_PRESSED(KEY_B)) break; present(); }
        }
        present();
    }
    close_ui();
}