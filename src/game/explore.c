/* Exploration interactables: chests, signs, dig/herb/fish, levers, gates, crystals,
 * secret walls, vistas, warp pads, Colony 6 rubble. Hooks into world_roam. */
#include "explore.h"
#include "world.h"
#include "world_obj.h"
#include "map.h"
#include "save.h"
#include "inv.h"
#include "story.h"
#include "party.h"
#include "script.h"
#include "assets.h"
#include "audio.h"
#include "audio_ids.h"
#include "item_data.h"
#include "text.h"
#include "gba.h"

static const MapObjIdx *s_idx;
static int s_crystal_lit[4];    /* per-map crystal lit state (0/1 per crystal) */

/* -------------------------------------------------------------------------- */

static inline const MapObj *obj_at(int mx, int my)
{
    if (!s_idx || s_idx->n == 0) return 0;
    for (int i = 0; i < s_idx->n; i++) {
        const MapObj *o = &g_mapobjs[s_idx->first + i];
        if (o->x == mx && o->y == my) return o;
    }
    return 0;
}

static inline bool is_solid_wt(int wt)
{
    return wt == WT_CHEST || wt == WT_SIGN || wt == WT_HINT || wt == WT_FISH ||
           wt == WT_VISTA || wt == WT_LEVER || wt == WT_CRYSTAL || wt == WT_SECRET ||
           wt == WT_RUBBLE || wt == WT_GATE;
}

static inline int perm_bit_of(const MapObj *o)
{
    if (o->type == WT_CHEST || o->type == WT_GATE || o->type == WT_LEVER ||
        o->type == WT_SECRET || o->type == WT_VISTA) return o->id;
    return -1;
}

static inline int daily_bit_of(const MapObj *o)
{
    if (o->type == WT_DIG || o->type == WT_HERB || o->type == WT_FISH) return o->id;
    return -1;
}

/* -------------------------------------------------------------------------- */

void explore_init(void)
{
    s_idx = 0;
    for (int i = 0; i < 4; i++) s_crystal_lit[i] = 0;
}

/* Call when entering a map */
void explore_map_enter(int map)
{
    s_idx = &g_mapobj_idx[map];
    /* Restore Colony 6 rubble visibility */
    if (map == MAP_COLONY6) explore_colony6_refresh();
}

void explore_colony6_refresh(void)
{
    if (s_idx->first == 0) return;
    u8 colony = world_colony_state();
    for (int i = 0; i < s_idx->n; i++) {
        const MapObj *o = &g_mapobjs[s_idx->first + i];
        if (o->type != WT_RUBBLE) continue;
        int stage = o->id / 3;
        if (stage < colony) {
            /* Replace rubble with rebuilt tiles */
            int k = o->id % 3;
            u16 ground = WTL_FLOOR;
            if (k == 0) ground = WTL_STALL;
            else if (k == 1) ground = WTL_LAMP;
            else if (k == 2) ground = WTL_FLOWERS;
            map_poke(o->x, o->y, ground, 0);
        }
    }
}

/* -------------------------------------------------------------------------- */
/* Colony 6 reconstruction: donate gold or spare materials to the stage being rebuilt */

static const u16 k_colony_target[5] = { 300, 600, 1000, 1500, 2500 };

static char s_cbuf[40];

/* "<label><a>/<b>" into s_cbuf */
static const char *colony_progress_str(const char *label, int a, int b)
{
    char *p = s_cbuf;
    while (*label) *p++ = *label++;
    for (int pass = 0; pass < 2; pass++) {
        int v = pass ? b : a;
        if (v < 0) break;
        char t[6];
        int n = 0;
        do { t[n++] = (char)('0' + bios_mod(v, 10)); v = bios_div(v, 10); } while (v && n < 5);
        while (n) *p++ = t[--n];
        if (!pass && b >= 0) *p++ = '/';
    }
    *p = 0;
    return s_cbuf;
}

/* credit value toward a stage; on completion rebuild the sites, pay out reputation and the final reward */
static void colony_credit(int stage, int value)
{
    world_colony_donate(stage, value);
    if (world_colony_donated(stage) < k_colony_target[stage]) {
        sfx_play(SFX_BLIP);
        say(colony_progress_str("Donated. ", world_colony_donated(stage), k_colony_target[stage]));
        return;
    }
    world_colony_advance();
    explore_colony6_refresh();
    world_reputation_add(25);
    sfx_play(SFX_AFFINITY);
    say("The site is rebuilt! The colony thrives.");
    if (stage == 4) {
        inv_add(GIFT_ETHER_CONDUCTOR, 1);
        say("The colonists present you with an Ether Conductor.");
    }
}

static void colony_rubble_interact(const MapObj *o)
{
    static const char *const k_opts[4] = { "DONATE GOLD", "DONATE MATERIALS", "PROGRESS", "LEAVE" };
    int stage = o->id / 3;
    if (stage < world_colony_state()) { say("This site has been rebuilt."); return; }
    if (stage > world_colony_state()) { say("Clear the earlier sites first."); return; }
    say("Rebuilding takes gold and materials.");
    for (;;) {
        int c = choose("", k_opts, 4);
        if (c == 0) {
            int amt = g_gold < 100 ? (int)g_gold : 100;
            if (amt <= 0) { say("You have no gold to give."); continue; }
            g_gold -= (u32)amt;
            colony_credit(stage, amt);
        } else if (c == 1) {
            u8 ids[NITEMS];
            int n = inv_list(ids, NITEMS, 1), best = -1, bestv = 0;
            for (int i = 0; i < n; i++) {
                int v = item_sell_value(ids[i]) * inv_count(ids[i]);
                if (v > bestv) { bestv = v; best = ids[i]; }
            }
            if (best < 0) { say("You have no spare materials."); continue; }
            static const char *yn[2] = { "YES", "NO" };
            say(inv_item(best)->name);
            say(colony_progress_str("Donate all? Worth ", bestv, -1));
            if (choose("", yn, 2) != 0) continue;
            int cnt = inv_count(best);
            if (inv_take(best, cnt)) colony_credit(stage, bestv);
        } else if (c == 2) {
            say(colony_progress_str("Progress: ", world_colony_donated(stage), k_colony_target[stage]));
            continue;
        } else break;
        if (stage < world_colony_state()) break;      /* the site was completed */
    }
}

/* -------------------------------------------------------------------------- */
/* Crystal puzzle */

void explore_crystal_activate(int perm_bit)
{
    if (perm_bit < 0 || perm_bit >= 4) return;
    s_crystal_lit[perm_bit] = 1;
    /* Update visual */
    const MapObj *o = 0;
    for (int i = 0; i < s_idx->n; i++) {
        const MapObj *c = &g_mapobjs[s_idx->first + i];
        if (c->type == WT_CRYSTAL && c->id == perm_bit) { o = c; break; }
    }
    if (o) {
        u16 lit = WTL_CRYSTAL_0_LIT + perm_bit * 2;
        map_poke(o->x, o->y, lit, 0);
    }
    /* Check if all 4 are lit -> open the gate/secret */
    if (s_crystal_lit[0] && s_crystal_lit[1] && s_crystal_lit[2] && s_crystal_lit[3]) {
        for (int i = 0; i < s_idx->n; i++) {
            const MapObj *c = &g_mapobjs[s_idx->first + i];
            if (c->type == WT_GATE || c->type == WT_SECRET) {
                u16 open = (c->type == WT_GATE) ? WTL_GATE_OPEN : WTL_SECRET_WALL;
                map_poke(c->x, c->y, open, 0);
                world_perm_set(c->id);  /* mark gate/secret as opened */
                sfx_play(SFX_BLIP);
                break;
            }
        }
    } else {
        sfx_play(SFX_BLIP);
    }
}

bool explore_crystal_is_lit(int perm_bit)
{
    return perm_bit >= 0 && perm_bit < 4 && s_crystal_lit[perm_bit];
}

/* -------------------------------------------------------------------------- */
/* Chest loot */

int explore_chest_loot(int perm_bit, int map_act)
{
    /* Simple deterministic loot based on perm_bit and map act */
    u32 h = (perm_bit * 1664525u + 1013904223u) ^ (map_act * 1103515245u + 12345u);
    int tier = h % 100;
    if (tier < 40) return ITEM_HEAL_SMALL;       /* 40% */
    if (tier < 65) return ITEM_TALENT_SMALL;     /* 25% */
    if (tier < 80) return ITEM_CURE;             /* 15% */
    if (tier < 90) return ITEM_ATK_UP;           /* 10% */
    if (tier < 95) return ITEM_ETH_UP;           /* 5% */
    return ITEM_HEAL_LARGE;                      /* 5% */
}

/* -------------------------------------------------------------------------- */
/* Interaction */

void explore_interact(int mx, int my)
{
    const MapObj *o = obj_at(mx, my);
    if (!o) return;

    switch (o->type) {
    case WT_CHEST: {
        int pbit = perm_bit_of(o);
        if (pbit >= 0 && world_perm_get(pbit)) {
            say("The chest is empty.");
            return;
        }
        int item = explore_chest_loot(pbit, g_maps[g_cur_map].act);
        int before = inv_count(item);
        inv_add(item, 1);
        if (inv_count(item) > before) {
            const ItemDef *d = inv_item(item);
            say(d ? d->name : "Item");
            say(" obtained!");
            if (pbit >= 0) world_perm_set(pbit);
            map_poke(o->x, o->y, WTL_CHEST_OPEN, 0);
            sfx_play(SFX_BLIP);
        } else {
            say("Inventory full!");
        }
        break;
    }
    case WT_SIGN: {
        /* Generic sign - could show map name, hint, etc. */
        say("Welcome to this area. Press A to read signs.");
        break;
    }
    case WT_HINT: {
        /* Hint sign for crystal puzzle - o->id holds the code byte */
        char buf[64];
        int code = o->id;
        int a = code & 3, b = (code >> 2) & 3, c = (code >> 4) & 3, d = (code >> 6) & 3;
        char *p = put_s(buf, "Crystal order: ");
        p = put_n(p, a + 1); *p++ = ' '; p = put_n(p, b + 1); *p++ = ' ';
        p = put_n(p, c + 1); *p++ = ' '; p = put_n(p, d + 1); *p = 0;
        say(buf);
        break;
    }
    case WT_LEVER: {
        int pbit = perm_bit_of(o);
        if (pbit >= 0 && world_perm_get(pbit)) {
            say("The lever is already pulled.");
            return;
        }
        say("You pull the lever. Something clicks in the distance.");
        if (pbit >= 0) world_perm_set(pbit);
        map_poke(o->x, o->y, WTL_LEVER_ON, 0);
        /* Find and open the paired gate/secret */
        for (int i = 0; i < s_idx->n; i++) {
            const MapObj *c = &g_mapobjs[s_idx->first + i];
            if ((c->type == WT_GATE || c->type == WT_SECRET) && c->id == pbit) {
                u16 open = (c->type == WT_GATE) ? WTL_GATE_OPEN : WTL_SECRET_WALL;
                map_poke(c->x, c->y, open, 0);
                break;
            }
        }
        sfx_play(SFX_BLIP);
        break;
    }
    case WT_GATE:
    case WT_SECRET: {
        int pbit = perm_bit_of(o);
        if (pbit >= 0 && world_perm_get(pbit)) {
            /* Already open - can pass through */
            return;
        }
        say("It's sealed. Look for a lever or crystals nearby.");
        break;
    }
    case WT_CRYSTAL: {
        int pbit = perm_bit_of(o);
        if (pbit >= 0 && explore_crystal_is_lit(pbit)) {
            say("The crystal is already resonating.");
            return;
        }
        say("The crystal resonates with ether...");
        explore_crystal_activate(pbit);
        break;
    }
    case WT_DIG: {
        int dbit = daily_bit_of(o);
        if (dbit >= 0 && world_daily_get(dbit)) {
            say("Already dug here today.");
            return;
        }
        if (dbit >= 0) world_daily_set(dbit);
        map_poke(o->x, o->y, WTL_DIG_DUG, 0);
        int item = (rand_range(100) < 30) ? ITEM_SCRAP_METAL : ITEM_HEAL_SMALL;
        int before = inv_count(item);
        inv_add(item, 1);
        if (inv_count(item) > before) {
            const ItemDef *d = inv_item(item);
            say(d ? d->name : "Item");
            say(" found!");
        }
        sfx_play(SFX_BLIP);
        break;
    }
    case WT_HERB: {
        int dbit = daily_bit_of(o);
        if (dbit >= 0 && world_daily_get(dbit)) {
            say("Already gathered today.");
            return;
        }
        if (dbit >= 0) world_daily_set(dbit);
        map_poke(o->x, o->y, WTL_STUMP, 0);
        int item = (rand_range(100) < 40) ? COL_FLOWER_1 : COL_FLOWER_2;
        int before = inv_count(item);
        inv_add(item, 1);
        if (inv_count(item) > before) {
            const ItemDef *d = inv_item(item);
            say(d ? d->name : "Item");
            say(" gathered!");
        }
        sfx_play(SFX_BLIP);
        break;
    }
    case WT_FISH: {
        int dbit = daily_bit_of(o);
        if (dbit >= 0 && world_daily_get(dbit)) {
            say("No bites today.");
            return;
        }
        if (dbit >= 0) world_daily_set(dbit);
        int item = (rand_range(100) < 25) ? COL_INSECT_1 : COL_INSECT_2;
        int before = inv_count(item);
        inv_add(item, 1);
        if (inv_count(item) > before) {
            const ItemDef *d = inv_item(item);
            say(d ? d->name : "Item");
            say(" caught!");
        }
        sfx_play(SFX_BLIP);
        break;
    }
    case WT_VISTA: {
        int pbit = perm_bit_of(o);
        if (pbit >= 0 && world_perm_get(pbit)) {
            say("You've already recorded this vista.");
            return;
        }
        say("A breathtaking view! Discovery recorded.");
        if (pbit >= 0) world_perm_set(pbit);
        world_reputation_add(10);
        world_map_reward_set(g_cur_map);
        /* g_xp is external */
        sfx_play(SFX_BLIP);
        break;
    }
    case WT_RUBBLE:
        colony_rubble_interact(o);
        break;
    case WT_WARP: {
        /* Warp pad - triggered by step_on, not A-press */
        break;
    }
    }
}

void explore_step_on(int mx, int my)
{
    const MapObj *o = obj_at(mx, my);
    if (!o) return;

    if (o->type == WT_WARP) {
        int dest = o->id;  /* partner map enum */
        if (dest >= 0 && dest < MAP_COUNT) {
            static const char *yn[2] = { "YES", "NO" };
            say("Use the warp pad?");
            if (choose("", yn, 2) == 0) {
                world_enter(dest, g_maps[dest].start_x, g_maps[dest].start_y, DIR_UP, true);
            }
        }
    }
}

/* -------------------------------------------------------------------------- */
/* Warp query */

bool explore_is_warp(int mx, int my, int *out_map, int *out_tx, int *out_ty)
{
    const MapObj *o = obj_at(mx, my);
    if (o && o->type == WT_WARP) {
        int dest = o->id;
        if (dest >= 0 && dest < MAP_COUNT) {
            *out_map = dest;
            *out_tx = g_maps[dest].start_x;
            *out_ty = g_maps[dest].start_y;
            return true;
        }
    }
    return false;
}

/* -------------------------------------------------------------------------- */
/* Vista discovery callback */

void explore_vista_discover(int perm_bit)
{
    if (perm_bit >= 0) world_perm_set(perm_bit);
}

/* -------------------------------------------------------------------------- */
/* Exploration tracker (pause menu) */

static __attribute__((unused)) const char *wt_name(int wt)
{
    switch (wt) {
    case WT_CHEST: return "Chest";
    case WT_SIGN: return "Sign";
    case WT_HINT: return "Hint";
    case WT_DIG: return "Dig Spot";
    case WT_HERB: return "Gather Spot";
    case WT_FISH: return "Fish Spot";
    case WT_VISTA: return "Vista";
    case WT_LEVER: return "Lever";
    case WT_GATE: return "Gate";
    case WT_CRYSTAL: return "Crystal";
    case WT_SECRET: return "Secret Wall";
    case WT_RUBBLE: return "Rubble";
    case WT_WARP: return "Warp Pad";
    default: return "Unknown";
    }
}

void explore_tracker_show(void)
{
    text_show(true);

    int total_perm = 0, found_perm = 0;
    int total_daily = 0, found_daily = 0;

    for (int m = 0; m < MAP_COUNT; m++) {
        const MapObjIdx *idx = &g_mapobj_idx[m];
        for (int i = 0; i < idx->n; i++) {
            const MapObj *o = &g_mapobjs[idx->first + i];
            if (o->type == WT_CHEST || o->type == WT_GATE || o->type == WT_LEVER ||
                o->type == WT_SECRET || o->type == WT_VISTA) {
                total_perm++;
                if (world_perm_get(o->id)) found_perm++;
            } else if (o->type == WT_DIG || o->type == WT_HERB || o->type == WT_FISH) {
                total_daily++;
                if (world_daily_get(o->id)) found_daily++;
            }
        }
    }

    cv_clear();
    cv_frame(4, 2, 232, 60);
    cv_text(14, 6, "EXPLORATION TRACKER", CV_GOLD, CV_SHADOW);
    char buf[48];
    char *p = buf;
    p = put_s(p, "Permanent: "); p = put_n(p, found_perm); *p++ = '/'; p = put_n(p, total_perm); *p = 0;
    cv_text(14, 18, buf, CV_WHITE, CV_SHADOW);
    p = buf;
    p = put_s(p, "Daily: "); p = put_n(p, found_daily); *p++ = '/'; p = put_n(p, total_daily); *p = 0;
    cv_text(14, 30, buf, CV_WHITE, CV_SHADOW);
    cv_text(14, 46, "B: BACK", CV_PALE, CV_SHADOW);

    for (;;) {
        gfx_frame_begin();
        if (KEY_PRESSED(KEY_A) || KEY_PRESSED(KEY_B)) { sfx_play(SFX_CANCEL); break; }
        text_show(true);
    }
    cv_clear();
    text_show(false);
}