/* Party inventory, gear, gems, skills, training and loot. All state is plain bytes. */
#include "inv.h"
#include "story.h"
#include "enemy_data.h"
#include "text.h"
#include "audio.h"
#include "party.h"

u8  g_items[NITEMS];
u8  g_equip_own[(EQUIP_COUNT + 7) / 8];
u8  g_equipped[NCHARS][3];
u8  g_gem_n[GEM_COUNT];
u8  g_socket[NCHARS][3][3];
u32 g_sp;
u8  g_learned[NCHARS][5];
u8  g_skill_eq[NCHARS][SKILL_SLOTS];
u8  g_train[NCHARS][NSTATS];
u8  g_train_xp[NCHARS][NSTATS];
u32 g_collected;
u32 g_pickups[2];
u8  g_kills[ENEMY_COUNT];
u8  g_ngp;
u8  g_opt[OPT_COUNT] = { 10, 10, 1 };

/* PROG state (persisted via xs_prog) */
u8  g_art_lv[NCHARS][NART];
u16 g_art_xp[NCHARS][NART];
u8  g_aff[NCHARS][NCHARS];

#define NITEMS_DEF 82         /* entries in g_item_defs */

static void zero(void *p, int n)
{
    u8 *b = (u8 *)p;
    for (int i = 0; i < n; i++) b[i] = 0;
}

void inv_reset(void)
{
    zero(g_items, sizeof g_items);
    zero(g_equip_own, sizeof g_equip_own);
    zero(g_equipped, sizeof g_equipped);
    zero(g_gem_n, sizeof g_gem_n);
    zero(g_socket, sizeof g_socket);
    zero(g_learned, sizeof g_learned);
    zero(g_skill_eq, sizeof g_skill_eq);
    zero(g_train, sizeof g_train);
    zero(g_train_xp, sizeof g_train_xp);
    zero(g_kills, sizeof g_kills);
    g_sp = 0; g_collected = 0; g_pickups[0] = g_pickups[1] = 0;
    g_playtime = 0;
    /* DO NOT reset progression state here - NG+ calls inv_reset then restores some fields */
}

void opt_defaults(void) { g_opt[OPT_MUSIC] = 10; g_opt[OPT_SFX] = 10; g_opt[OPT_TEXT] = 1; }

void opt_apply(void)
{
    static const u8 speed[3] = { 1, 2, 4 };
    if (g_opt[OPT_MUSIC] > 10) g_opt[OPT_MUSIC] = 10;
    if (g_opt[OPT_SFX] > 10) g_opt[OPT_SFX] = 10;
    if (g_opt[OPT_TEXT] > 2) g_opt[OPT_TEXT] = 1;
    audio_master(g_opt[OPT_MUSIC] * 256 / 10, g_opt[OPT_SFX] * 256 / 10);
    dlg_set_speed(speed[g_opt[OPT_TEXT]]);
}

int inv_kills_total(void)
{
    int n = 0;
    for (int i = 0; i < ENEMY_COUNT; i++) n += g_kills[i];
    return n;
}

void inv_note_kill(int e)
{
    if (e >= 0 && e < ENEMY_COUNT && g_kills[e] < 255) g_kills[e]++;
}

int inv_collected_count(void)
{
    int n = 0;
    for (int i = 0; i < 26; i++) if ((g_collected >> i) & 1) n++;
    return n;
}

void inv_start_kit(void)
{
    inv_reset();
    for (int c = 0; c < 5; c++) {  /* original 5 chars */
        eq_give(c * 8);          eq_equip(c, c * 8);
        eq_give(40 + c * 8);     eq_equip(c, 40 + c * 8);
    }
    /* TESS (5) and PIP (6) - give basic gear if they have nothing */
    for (int c = 5; c < NCHARS; c++) {
        if (!eq_owned(c * 8)) { eq_give(c * 8); eq_equip(c, c * 8); }
        if (!eq_owned(40 + c * 8)) { eq_give(40 + c * 8); eq_equip(c, 40 + c * 8); }
    }
    inv_add(ITEM_HEAL_SMALL, 5);
    inv_add(ITEM_TALENT_SMALL, 2);
    inv_add(ITEM_CURE, 1);
}

/* ---- save blob ---------------------------------------------------------------------------- */
static u8 *put(u8 *d, const void *s, int n)
{
    const u8 *b = (const u8 *)s;
    for (int i = 0; i < n; i++) *d++ = b[i];
    return d;
}
static const u8 *get(const u8 *s, void *d, int n)
{
    u8 *b = (u8 *)d;
    for (int i = 0; i < n; i++) b[i] = *s++;
    return s;
}

/* Legacy layout constants (kept stable for old save compatibility) */
#define LEGACY_ITEMS      57
#define LEGACY_EQUIP_OWN  12
#define LEGACY_EQUIPPED   15
#define LEGACY_GEM_N      20
#define LEGACY_SOCKET     45
#define LEGACY_LEARNED    25
#define LEGACY_SKILL_EQ   15
#define LEGACY_TRAIN      25
#define LEGACY_TRAIN_XP   25

void inv_pack(u8 *dst)
{
    for (int i = 0; i < SAVE_BLOB; i++) dst[i] = 0;
    u8 *p = dst;
    /* Legacy layout (first 282 bytes) - kept identical for old saves */
    p = put(p, g_items, LEGACY_ITEMS);
    p = put(p, g_equip_own, LEGACY_EQUIP_OWN);
    p = put(p, g_equipped, LEGACY_EQUIPPED);
    p = put(p, g_gem_n, LEGACY_GEM_N);
    p = put(p, g_socket, LEGACY_SOCKET);
    p = put(p, &g_sp, 4);
    p = put(p, g_learned, LEGACY_LEARNED);
    p = put(p, g_skill_eq, LEGACY_SKILL_EQ);
    p = put(p, g_train, LEGACY_TRAIN);
    p = put(p, g_train_xp, LEGACY_TRAIN_XP);
    p = put(p, &g_collected, 4);
    p = put(p, g_pickups, 8);
    p = put(p, &g_playtime, 4);
    p = put(p, g_kills, sizeof g_kills);
    p = put(p, &g_ngp, 1);
    for (int i = 0; i < OPT_COUNT; i++) { u8 v = (u8)(g_opt[i] + 1); p = put(p, &v, 1); }
    /* Extension area (bytes 282-319): bit-packed extra state */
    /* Items 57..82 (26 bytes) */
    for (int i = LEGACY_ITEMS; i < NITEMS; i++) *p++ = g_items[i];
    /* equip_own extra bits (128-96=32 bits = 4 bytes) */
    p = put(p, g_equip_own + LEGACY_EQUIP_OWN, (EQUIP_COUNT + 7) / 8 - LEGACY_EQUIP_OWN);
    /* equipped extra rows (7-5=2 chars * 3 slots = 6 bytes) */
    for (int c = 5; c < NCHARS; c++) for (int s = 0; s < 3; s++) *p++ = g_equipped[c][s];
    /* g_gem_n extra (54-20=34 bytes) */
    p = put(p, g_gem_n + LEGACY_GEM_N, GEM_COUNT - LEGACY_GEM_N);
    /* g_socket extra rows (7-5=2 chars * 3 slots * 3 sockets = 18 bytes) */
    for (int c = 5; c < NCHARS; c++) for (int s = 0; s < 3; s++) for (int k = 0; k < 3; k++) *p++ = g_socket[c][s][k];
    /* g_learned extra rows (2 chars * 5 bytes = 10 bytes) */
    p = put(p, g_learned + 5, (NCHARS - 5) * 5);
    /* g_skill_eq extra rows (2 chars * 3 = 6 bytes) */
    for (int c = 5; c < NCHARS; c++) for (int k = 0; k < SKILL_SLOTS; k++) *p++ = g_skill_eq[c][k];
    /* g_train extra rows (2 chars * 5 = 10 bytes) */
    for (int c = 5; c < NCHARS; c++) for (int t = 0; t < NSTATS; t++) *p++ = g_train[c][t];
    /* g_train_xp extra rows (2 chars * 5 = 10 bytes) */
    for (int c = 5; c < NCHARS; c++) for (int t = 0; t < NSTATS; t++) *p++ = g_train_xp[c][t];
    /* Spare bytes to fill 320: ~38 bytes remaining, left zero */
}

/* offset of g_playtime inside the blob: everything inv_pack writes before it (legacy part) */
#define BLOB_PT_OFF (LEGACY_ITEMS + LEGACY_EQUIP_OWN + LEGACY_EQUIPPED + LEGACY_GEM_N + LEGACY_SOCKET + 4 + \
                     LEGACY_LEARNED + LEGACY_SKILL_EQ + LEGACY_TRAIN + LEGACY_TRAIN_XP + 4 + 8)

u32 inv_blob_playtime(const u8 *src)
{
    u32 t;
    get(src + BLOB_PT_OFF, &t, 4);
    return t;
}

u8 inv_blob_ngp(const u8 *src)
{
    return src[BLOB_PT_OFF + 4 + sizeof g_kills];
}

void inv_unpack(const u8 *src)
{
    const u8 *p = src;
    /* Legacy layout */
    p = get(p, g_items, LEGACY_ITEMS);
    p = get(p, g_equip_own, LEGACY_EQUIP_OWN);
    p = get(p, g_equipped, LEGACY_EQUIPPED);
    p = get(p, g_gem_n, LEGACY_GEM_N);
    p = get(p, g_socket, LEGACY_SOCKET);
    p = get(p, &g_sp, 4);
    p = get(p, g_learned, LEGACY_LEARNED);
    p = get(p, g_skill_eq, LEGACY_SKILL_EQ);
    p = get(p, g_train, LEGACY_TRAIN);
    p = get(p, g_train_xp, LEGACY_TRAIN_XP);
    p = get(p, &g_collected, 4);
    p = get(p, g_pickups, 8);
    p = get(p, &g_playtime, 4);
    p = get(p, g_kills, sizeof g_kills);
    p = get(p, &g_ngp, 1);
    opt_defaults();
    for (int i = 0; i < OPT_COUNT; i++) { u8 v; p = get(p, &v, 1); if (v) g_opt[i] = (u8)(v - 1); }
    opt_apply();
    /* Extension area */
    for (int i = LEGACY_ITEMS; i < NITEMS; i++) p = get(p, &g_items[i], 1);
    p = get(p, g_equip_own + LEGACY_EQUIP_OWN, (EQUIP_COUNT + 7) / 8 - LEGACY_EQUIP_OWN);
    for (int c = 5; c < NCHARS; c++) for (int s = 0; s < 3; s++) p = get(p, &g_equipped[c][s], 1);
    p = get(p, g_gem_n + LEGACY_GEM_N, GEM_COUNT - LEGACY_GEM_N);
    for (int c = 5; c < NCHARS; c++) for (int s = 0; s < 3; s++) for (int k = 0; k < 3; k++) p = get(p, &g_socket[c][s][k], 1);
    p = get(p, g_learned + 5, (NCHARS - 5) * 5);
    for (int c = 5; c < NCHARS; c++) for (int k = 0; k < SKILL_SLOTS; k++) p = get(p, &g_skill_eq[c][k], 1);
    for (int c = 5; c < NCHARS; c++) for (int t = 0; t < NSTATS; t++) p = get(p, &g_train[c][t], 1);
    for (int c = 5; c < NCHARS; c++) for (int t = 0; t < NSTATS; t++) p = get(p, &g_train_xp[c][t], 1);
    /* sanity: a blob from an older build is all zero; clamp anything out of range */
    for (int c = 0; c < NCHARS; c++) {
        for (int s = 0; s < 3; s++) {
            if (g_equipped[c][s] > EQUIP_COUNT) g_equipped[c][s] = 0;
            for (int k = 0; k < 3; k++) if (g_socket[c][s][k] > GEM_COUNT) g_socket[c][s][k] = 0;
        }
        for (int k = 0; k < SKILL_SLOTS; k++) if (g_skill_eq[c][k] > SKILL_COUNT) g_skill_eq[c][k] = 0;
        for (int t = 0; t < NSTATS; t++) if (g_train[c][t] > TRAIN_MAX) g_train[c][t] = TRAIN_MAX;
    }
}

/* ---- items -------------------------------------------------------------------------------- */
const ItemDef *inv_item(int id)
{
    if (id < 1 || id > NITEMS_DEF) return 0;
    return &g_item_defs[id - 1];
}

void inv_add(int id, int n)
{
    if (id < 1 || id >= NITEMS || n <= 0) return;
    int v = g_items[id] + n;
    g_items[id] = v > 99 ? 99 : (u8)v;
    if (id >= COL_FLOWER_1 && id <= COL_MINERAL_10) g_collected |= 1u << (id - COL_FLOWER_1);
}

bool inv_take(int id, int n)
{
    if (id < 1 || id >= NITEMS || g_items[id] < n) return false;
    g_items[id] -= n;
    return true;
}

int inv_count(int id) { return (id >= 1 && id < NITEMS) ? g_items[id] : 0; }

bool inv_consumable(int id)
{
    const ItemDef *d = inv_item(id);
    return d && d->type <= IT_SPD;
}

int inv_list(u8 *ids, int max, int kind)
{
    int n = 0;
    for (int id = 1; id < NITEMS && n < max; id++) {
        if (!g_items[id]) continue;
        const ItemDef *d = inv_item(id);
        if (!d) continue;
        bool ok = kind == 3 || (kind == 0 && d->type <= IT_SPD) || (kind == 1 && d->type == IT_MATERIAL) ||
                  (kind == 2 && d->type == IT_COLLECT) || (kind == 4 && d->type == IT_GIFT) ||
                  (kind == 5 && d->type == IT_ARTBOOK);
        if (ok) ids[n++] = (u8)id;
    }
    return n;
}

int item_sell_value(int id)
{
    const ItemDef *d = inv_item(id);
    if (!d || !d->price) return 0;
    int v = d->type <= IT_SPD ? d->price / 4 : d->price / 2;
    return v < 1 ? 1 : v;
}

/* ---- equipment ---------------------------------------------------------------------------- */
bool eq_owned(int e) { return e >= 0 && e < EQUIP_COUNT && (g_equip_own[e >> 3] >> (e & 7)) & 1; }
void eq_give(int e) { if (e >= 0 && e < EQUIP_COUNT) g_equip_own[e >> 3] |= (u8)(1 << (e & 7)); }

bool eq_can_use(int ch, int e)
{
    if (e < 0 || e >= EQUIP_COUNT) return false;
    return g_equip_defs[e].char_id == 255 || g_equip_defs[e].char_id == ch;
}

int eq_current(int ch, int slot) { return (int)g_equipped[ch][slot] - 1; }

int eq_idx(int ch, int slot, int tier)
{
    if (slot == SL_WEAPON) return ch * 8 + tier;
    if (slot == SL_ARMOR) return 40 + ch * 8 + tier;
    return 80 + tier; /* accessory */
}

static int eq_wearer(int e)       /* character wearing e, or -1 */
{
    for (int c = 0; c < NCHARS; c++)
        for (int s = 0; s < 3; s++) if (g_equipped[c][s] == e + 1) return c;
    return -1;
}

static void return_gems(int ch, int slot, int from)
{
    for (int k = from; k < 3; k++)
        if (g_socket[ch][slot][k]) { g_gem_n[g_socket[ch][slot][k] - 1]++; g_socket[ch][slot][k] = 0; }
}

bool eq_equip(int ch, int e)
{
    if (!eq_owned(e) || !eq_can_use(ch, e)) return false;
    int w = eq_wearer(e);
    if (w >= 0 && w != ch) return false;
    int slot = g_equip_defs[e].slot;
    g_equipped[ch][slot] = (u8)(e + 1);
    return_gems(ch, slot, g_equip_defs[e].gem_slots);
    return true;
}

void eq_unequip(int ch, int slot)
{
    g_equipped[ch][slot] = 0;
    return_gems(ch, slot, 0);
}

int eq_list(int ch, int slot, int *out, int max)
{
    int n = 0;
    for (int e = 0; e < EQUIP_COUNT && n < max; e++) {
        if (!eq_owned(e) || g_equip_defs[e].slot != slot || !eq_can_use(ch, e)) continue;
        int w = eq_wearer(e);
        if (w >= 0 && w != ch) continue;
        out[n++] = e;
    }
    return n;
}

int eq_sell(int e)
{
    if (!eq_owned(e) || eq_wearer(e) >= 0) return 0;
    int v = g_equip_defs[e].sell_price;
    if (v <= 0) return 0;
    g_equip_own[e >> 3] &= (u8)~(1 << (e & 7));
    g_gold += v;
    return v;
}

/* ---- gems --------------------------------------------------------------------------------- */
int gem_slots(int ch, int slot)
{
    int e = eq_current(ch, slot);
    if (e < 0) return 0;
    int n = g_equip_defs[e].gem_slots;
    return n > 3 ? 3 : n;
}

void gem_remove(int ch, int slot, int k)
{
    if (k < 0 || k > 2 || !g_socket[ch][slot][k]) return;
    g_gem_n[g_socket[ch][slot][k] - 1]++;
    g_socket[ch][slot][k] = 0;
}

bool gem_socket(int ch, int slot, int k, int gem)
{
    if (gem < 0 || gem >= GEM_COUNT || k < 0 || k >= gem_slots(ch, slot) || !g_gem_n[gem]) return false;
    gem_remove(ch, slot, k);
    g_gem_n[gem]--;
    g_socket[ch][slot][k] = (u8)(gem + 1);
    return true;
}

/* ---- skills ------------------------------------------------------------------------------- */
int sk_cost(int s) { return g_skill_defs[s].sp_cost; }

bool sk_allowed(int ch, int s)
{
    return s >= 0 && s < SKILL_COUNT && (!g_skill_defs[s].unique || g_skill_defs[s].char_id == ch);
}

bool sk_known(int ch, int s) { return (g_learned[ch][s >> 3] >> (s & 7)) & 1; }

bool sk_learn(int ch, int s)
{
    if (!sk_allowed(ch, s) || sk_known(ch, s) || g_sp < (u32)sk_cost(s)) return false;
    g_sp -= sk_cost(s);
    g_learned[ch][s >> 3] |= (u8)(1 << (s & 7));
    return true;
}

bool sk_equipped(int ch, int s)
{
    for (int k = 0; k < SKILL_SLOTS; k++) if (g_skill_eq[ch][k] == s + 1) return true;
    return false;
}

int sk_slots(int ch)
{
    (void)ch;
    int lv = story_level();
    return lv >= 25 ? 3 : lv >= 10 ? 2 : 1;
}

void sk_toggle(int ch, int s)
{
    for (int k = 0; k < SKILL_SLOTS; k++)
        if (g_skill_eq[ch][k] == s + 1) { g_skill_eq[ch][k] = 0; return; }
    if (!sk_known(ch, s)) return;
    int n = sk_slots(ch);
    for (int k = 0; k < n; k++)
        if (!g_skill_eq[ch][k]) { g_skill_eq[ch][k] = (u8)(s + 1); return; }
}

/* ---- training ----------------------------------------------------------------------------- */
int train_cost(int ch, int stat)
{
    int r = g_train[ch][stat];
    if (r >= TRAIN_MAX) return 0;
    return 60 + r * r * 40;
}

int train_bonus(int stat, int rank)
{
    switch (stat) {
    case TR_ATK: case TR_ETH: return rank * 2;
    case TR_DEF: case TR_AGI: return rank;
    default:                  return rank * 12;
    }
}

bool train_session(int ch, int stat, int quality)
{
    static const u8 gain[4] = { 6, 16, 28, 44 };
    int r = g_train[ch][stat];
    if (r >= TRAIN_MAX) return false;
    int xp = g_train_xp[ch][stat] + gain[quality & 3];
    int need = 40 + r * 8;
    if (xp >= need) { g_train[ch][stat] = (u8)(r + 1); g_train_xp[ch][stat] = (u8)(xp - need > 255 ? 255 : xp - need); return true; }
    g_train_xp[ch][stat] = (u8)xp;
    return false;
}

/* ---- stats -------------------------------------------------------------------------------- */
void hero_gear_sum(int ch, int *atk, int *def, int *eth, int *agi, int *hp, int *tal)
{
    int a = 0, d = 0, e = 0, g = 0, h = 0, t = 0;
    for (int s = 0; s < 3; s++) {
        int q = eq_current(ch, s);
        if (q < 0) continue;
        const EquipDef *ed = &g_equip_defs[q];
        a += ed->atk; d += ed->def; e += ed->ether; g += ed->agi; h += ed->hp_bonus; t += ed->talent_bonus;
        for (int k = 0; k < 3; k++) {
            int gm = g_socket[ch][s][k];
            if (!gm) continue;
            const GemDef *gd = &g_gem_defs[gm - 1];
            switch (gd->type) {
            case 0: a += gd->value; break;          /* Attack */
            case 1: e += gd->value; break;          /* Ether */
            case 2: g += gd->value; break;          /* Agility */
            case 3: h += gd->value; break;          /* HP */
            case 4: t += gd->value; break;          /* Talent */
            case 5: d += gd->value; break;          /* Defense */
            case 6: /* Critical - handled in battle */ break;
            case 7: /* Block - handled in battle */ break;
            case 8: /* Healing - handled in battle */ break;
            }
        }
    }
    if (atk) *atk = a;
    if (def) *def = d;
    if (eth) *eth = e;
    if (agi) *agi = g;
    if (hp)  *hp = h;
    if (tal) *tal = t;
}

static int pct(int v, int p) { return v + bios_div(v * p, 100); }

void hero_stats(int ch, int *hp, int *atk, int *def, int *eth, int *agi, int *talent)
{
    int a, d, e, g, h, t;
    hero_gear_sum(ch, &a, &d, &e, &g, &h, &t);
    a += train_bonus(TR_ATK, g_train[ch][TR_ATK]);
    d += train_bonus(TR_DEF, g_train[ch][TR_DEF]);
    e += train_bonus(TR_ETH, g_train[ch][TR_ETH]);
    g += train_bonus(TR_AGI, g_train[ch][TR_AGI]);
    h += train_bonus(TR_HP, g_train[ch][TR_HP]);
    *atk += a; *def += d; *eth += e; *agi += g; *hp += h; if (talent) *talent += t;

    if (sk_equipped(ch, SK_STR_UP)) *atk = pct(*atk, 10);
    if (sk_equipped(ch, SK_ETHER_UP)) *eth = pct(*eth, 10);
    if (sk_equipped(ch, SK_HP_UP)) *hp = pct(*hp, 10);
    if (sk_equipped(ch, SK_AGI_UP)) *agi = pct(*agi, 10);
    if (sk_equipped(ch, SK_TALENT_BOOST) && talent) *talent += 15;
    if (sk_equipped(ch, SK_TANK)) { *def = pct(*def, 15); *hp = pct(*hp, 10); }
    if (sk_equipped(ch, SK_DPS_FOCUS)) { *atk = pct(*atk, 10); *eth = pct(*eth, 10); }
    if (sk_equipped(ch, SK_MONADO_MASTERY)) { *atk = pct(*atk, 8); *eth = pct(*eth, 8); }
    if (sk_equipped(ch, SK_HEAVY_HITTER)) { *atk = pct(*atk, 12); *hp = pct(*hp, 8); }
    if (sk_equipped(ch, SK_SWIFT_WINGS)) *agi = pct(*agi, 15);
    if (sk_equipped(ch, SK_PEERLESS)) { *atk = pct(*atk, 10); *agi = pct(*agi, 10); }
    if (sk_equipped(ch, SK_STARLIGHT)) *eth = pct(*eth, 15);
    if (sk_equipped(ch, SK_DEADEYE)) { *atk = pct(*atk, 10); *eth = pct(*eth, 10); }
    if (sk_equipped(ch, SK_TINKER)) { *def = pct(*def, 5); }
    if (sk_equipped(ch, SK_GEM_SLOTS)) { /* handled in equip screen */ }
    if (sk_equipped(ch, SK_CRIT_BOOST)) { /* handled in battle */ }
    if (sk_equipped(ch, SK_TENSION_GAIN)) { /* handled in battle */ }
    if (sk_equipped(ch, SK_CHAIN_GAUGE)) { /* handled in battle */ }
    if (sk_equipped(ch, SK_EXP_BOOST)) { /* handled in world/xp */ }
    if (sk_equipped(ch, SK_GOLD_BOOST)) { /* handled in world/gold */ }
    if (sk_equipped(ch, SK_DROP_BOOST)) { /* handled in loot */ }
    if (sk_equipped(ch, SK_AUTO_HEAL)) { /* handled in battle */ }
    if (sk_equipped(ch, SK_MP_SAVER)) { /* handled in battle */ }
}

int skill_bonus(int ch, int which);  /* forward declaration from prog.c */

/* ---- loot --------------------------------------------------------------------------------- */
static bool is_boss(int enemy) { return g_enemy_defs[enemy].exp >= 500; }

int inv_roll_drop(int enemy)
{
    if (enemy < 0 || enemy >= ENEMY_COUNT) return 0;
    const EnemyDef *d = &g_enemy_defs[enemy];
    int id = 0;
    if (d->drop_item && (is_boss(enemy) || rand_range(100) < 38)) id = d->drop_item;
    else if (rand_range(100) < 14) {
        int lv = story_level();
        id = lv >= 25 ? ITEM_HEAL_MED : ITEM_HEAL_SMALL;
        if (rand_range(100) < 30) id = ITEM_TALENT_SMALL;
    }
    if (id) inv_add(id, 1);
    return id;
}

int inv_sp_for(int enemy)
{
    if (enemy < 0 || enemy >= ENEMY_COUNT) return 0;
    int sp = bios_div(g_enemy_defs[enemy].exp, 3);
    return sp < 2 ? 2 : sp;
}

int inv_boss_gear(int level)
{
    int tier = 4 + (level >= 15) + (level >= 30) + (level >= 42);
    for (int tries = 0; tries < 24; tries++) {
        int e;
        if (rand_range(4) == 0) e = 80 + tier;                         /* accessory */
        else e = (rand_range(2) ? 40 : 0) + rand_range(NCHARS) * 8 + tier;
        if (e >= EQUIP_COUNT || eq_owned(e)) continue;
        eq_give(e);
        return e;
    }
    for (int e = 80 + tier; e >= 80; e--) if (!eq_owned(e)) { eq_give(e); return e; }
    return -1;
}

/* ---- shops -------------------------------------------------------------------------------- */
int shop_tier(void)
{
    int lv = story_level();
    return lv >= 30 ? 3 : lv >= 18 ? 2 : lv >= 8 ? 1 : 0;
}

int shop_gear_list(int ch, int *out, int max)
{
    int n = 0, t = shop_tier();
    for (int e = 0; e < EQUIP_COUNT && n < max; e++) {
        const EquipDef *d = &g_equip_defs[e];
        if (!eq_can_use(ch, e) || !d->buy_price || d->tier > t || eq_owned(e)) continue;
        out[n++] = e;
    }
    return n;
}

int shop_item_list(u8 *out, int max)
{
    static const u8 need[11] = { 1, 6, 25, 1, 12, 4, 4, 10, 10, 10, 10 };
    int lv = story_level(), n = 0;
    for (int i = 0; i < 11 && n < max; i++) if (lv >= need[i]) out[n++] = (u8)(ITEM_HEAL_SMALL + i);
    return n;
}

int shop_gem_list(u8 *out, int max)
{
    int n = 0, t = shop_tier();
    for (int i = 0; i < GEM_COUNT && n < max; i++) if (g_gem_defs[i].tier <= t + 1) out[n++] = (u8)i;  /* show up to tier+1 */
    return n;
}
