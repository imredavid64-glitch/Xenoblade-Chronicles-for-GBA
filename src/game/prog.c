/* PROG: Affinity, Skill Trees, Arts, Gem Crafting, Gift Giving */
#include "prog.h"
#include "inv.h"
#include "party.h"
#include "story.h"
#include "text.h"
#include "audio.h"
#include "save.h"

/* ---- Globals (persisted via xs_prog) ------------------------------------------------------ */
u8  g_furnace_level = 0;         /* 0..5 */
u16 g_furnace_xp = 0;            /* 0..511 */
bool g_tree_unlocked[7][3][6];   /* character, branch, node (0..5) */

/* ---- Affinity ----------------------------------------------------------------------------- */
/* g_aff is defined in inv.c as extern u8 g_aff[7][7]; */

void aff_add(int a, int b, int amount)
{
    if (a < 0 || a >= NCHARS || b < 0 || b >= NCHARS || a == b) return;
    int v = g_aff[a][b] + amount;
    if (v > 255) v = 255;
    g_aff[a][b] = g_aff[b][a] = (u8)v;
}

int aff_stars(int a, int b)
{
    if (a < 0 || a >= NCHARS || b < 0 || b >= NCHARS) return 0;
    if (a == b) return 4;
    u8 v = g_aff[a][b];
    if (v >= 200) return 4;
    if (v >= 140) return 3;
    if (v >= 80) return 2;
    if (v >= 30) return 1;
    return 0;
}

/* every pair in a character bitmask (bit i = character i) gains affinity; true if any pair earned a star */
bool aff_party_gain(int mask, int amount)
{
    bool up = false;
    for (int a = 0; a < NCHARS; a++) {
        if (!((mask >> a) & 1)) continue;
        for (int b = a + 1; b < NCHARS; b++) {
            if (!((mask >> b) & 1)) continue;
            int s0 = aff_stars(a, b);
            aff_add(a, b, amount);
            if (aff_stars(a, b) > s0) up = true;
        }
    }
    return up;
}

/* ---- Skill Bonus (for battle/stats) ------------------------------------------------------- */
int skill_bonus(int ch, int which)
{
    if (ch < 0 || ch >= NCHARS) return 0;

    int stars = 0;
    for (int o = 0; o < NCHARS; o++) {
        if (o != ch) stars += aff_stars(ch, o);
    }

    switch (which) {
    case SB_HP_PCT:        return 2 * stars;    /* +2% per affinity star */
    case SB_ATK_PCT:       return 1 * stars;
    case SB_ETH_PCT:       return 1 * stars;
    case SB_DEF_PCT:       return 1 * stars;
    case SB_AGI_PCT:       return 1 * stars;
    case SB_CRIT_RATE:     return stars;        /* +1% crit per star */
    case SB_CRIT_DMG:      return 5 * stars;    /* +5% crit dmg per star */
    case SB_AGGRO:         return 10 * stars;
    case SB_HEAL_PCT:      return 3 * stars;
    case SB_CHAIN_GAUGE:   return 5 * stars;
    case SB_TENSION_GAIN:  return 4 * stars;
    case SB_GEM_SLOTS:     return stars / 2;    /* +1 slot per 2 stars (flat) */
    case SB_EXP_PCT:       return 2 * stars;
    case SB_GOLD_PCT:      return 3 * stars;
    case SB_DROP_PCT:      return 2 * stars;
    case SB_AUTO_HEAL:     return stars;        /* HP% per turn */
    case SB_ART_CD_PCT:    return 3 * stars;    /* CD reduction % */
    case SB_BLOCK_RATE:    return stars;
    case SB_EVADE_RATE:    return stars;
    }
    return 0;
}

/* ---- Art System --------------------------------------------------------------------------- */
/* g_art_lv[7][8] and g_art_xp[7][8] defined in inv.c */

static const u16 art_xp_table[5] = { 0, 100, 300, 600, 1000 };  /* XP needed for levels 1-5 */

void prog_art_used(int ch, int art)
{
    if (ch < 0 || ch >= NCHARS || art < 0 || art >= NART) return;
    u8 lv = g_art_lv[ch][art];
    if (lv >= 5) return;

    g_art_xp[ch][art] += 10;  /* base AP per use */
    if (g_art_xp[ch][art] >= art_xp_table[lv]) {
        g_art_lv[ch][art] = lv + 1;
        g_art_xp[ch][art] = 0;
        sfx_play(SFX_LEVELUP);
    }
}

void xp_art_book(int ch, int art)
{
    if (ch < 0 || ch >= NCHARS || art < 0 || art >= NART) return;
    u8 lv = g_art_lv[ch][art];
    if (lv >= 5) return;

    g_art_xp[ch][art] += 200;  /* art book grants 200 AP */
    while (g_art_lv[ch][art] < 5 && g_art_xp[ch][art] >= art_xp_table[g_art_lv[ch][art]]) {
        g_art_xp[ch][art] -= art_xp_table[g_art_lv[ch][art]];
        g_art_lv[ch][art]++;
    }
}

/* ---- Gift Giving -------------------------------------------------------------------------- */
/* Gift preferences: 0=dislike, 1=neutral, 2=like, 3=love */
static const u8 gift_pref[7][21] = {
    /* Shulk */   {3,2,1,2,1,2,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1},
    /* Reyn */    {2,3,2,1,1,2,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1},
    /* Fiora */   {1,2,3,1,2,1,1,1,2,1,1,2,1,1,2,1,1,1,1,1,2},
    /* Dunban */  {2,1,2,3,1,1,2,1,1,1,1,2,1,2,1,1,1,1,1,1,2},
    /* Melia */   {2,2,1,1,3,1,2,2,1,1,1,1,2,1,1,1,2,1,1,1,1},
    /* TESS */    {1,1,1,1,1,1,1,1,3,2,1,1,1,2,1,2,1,1,1,1,3},
    /* PIP */     {1,1,1,1,1,2,1,1,1,1,2,2,1,1,3,1,1,2,1,2,1},
};

bool gift_try(int ch, int item_id)
{
    if (ch < 0 || ch >= NCHARS) return false;
    const ItemDef *d = inv_item(item_id);
    if (!d || d->type != IT_GIFT) return false;
    if (!inv_take(item_id, 1)) return false;

    int pref = gift_preference(ch, item_id);
    static const int aff_gain[4] = { 0, 5, 15, 30 };
    int gain = aff_gain[pref];

    /* Boost affinity with all party members */
    for (int o = 0; o < NCHARS; o++) {
        if (party_has(o) && o != ch) aff_add(ch, o, gain);
    }

    sfx_play(pref >= 2 ? SFX_SELECT : SFX_CANCEL);
    return true;
}

int gift_preference(int ch, int item_id)
{
    if (ch < 0 || ch >= NCHARS) return 1;
    const ItemDef *d = inv_item(item_id);
    if (!d || d->type != IT_GIFT) return 1;
    int idx = item_id - GIFT_MECHANICAL_TOY;
    if (idx < 0 || idx >= 21) return 1;
    return gift_pref[ch][idx];
}

/* ---- Gem Crafting ------------------------------------------------------------------------- */
/* Gem types: 0=Atk, 1=Ether, 2=Agi, 3=HP, 4=Talent, 5=Def, 6=Crit, 7=Block, 8=Heal */
/* Tiers: 1..6 */

int gem_type(int gem) { return g_gem_defs[gem].type; }
int gem_tier(int gem) { return g_gem_defs[gem].tier; }

bool craft_can_combine(int g1, int g2, int g3)
{
    if (g1 < 0 || g1 >= GEM_COUNT || g2 < 0 || g2 >= GEM_COUNT) return false;
    if (g3 != 0 && (g3 < 0 || g3 >= GEM_COUNT)) return false;
    if (!g_gem_n[g1] || !g_gem_n[g2]) return false;
    if (g3 && !g_gem_n[g3]) return false;
    if (g1 == g2 && g_gem_n[g1] < 2) return false;
    if (g3 && (g3 == g1 || g3 == g2) && g_gem_n[g3] < 2) return false;
    return true;
}

int craft_preview(int g1, int g2, int g3)
{
    if (!craft_can_combine(g1, g2, g3)) return 0;
    int t1 = gem_type(g1), t2 = gem_type(g2), t3 = g3 ? gem_type(g3) : -1;
    int tier1 = gem_tier(g1), tier2 = gem_tier(g2), tier3 = g3 ? gem_tier(g3) : 0;

    int result_tier = (tier1 + tier2 + tier3) / (g3 ? 3 : 2);
    if (result_tier > 6) result_tier = 6;
    if (result_tier < 1) result_tier = 1;

    /* Result type: majority type, or first if all different */
    int result_type;
    if (t1 == t2 || t1 == t3) result_type = t1;
    else if (t2 == t3) result_type = t2;
    else result_type = t1;

    /* Find gem with matching type and tier */
    for (int i = 0; i < GEM_COUNT; i++) {
        if (gem_type(i) == result_type && gem_tier(i) == result_tier) return i;
    }
    return 0;
}

int craft_success_rate(int g1, int g2, int g3)
{
    if (!craft_can_combine(g1, g2, g3)) return 0;

    int base = 70;
    int tier_avg = (gem_tier(g1) + gem_tier(g2) + (g3 ? gem_tier(g3) : 0)) / (g3 ? 3 : 2);
    base -= tier_avg * 5;  /* higher tier = harder */

    base += g_furnace_level * 8;  /* furnace bonus */

    /* Tinker skill bonus */
    if (inv_has(0, SK_TINKER)) base += 10;  /* simplified: check party leader */

    if (base < 10) base = 10;
    if (base > 100) base = 100;
    return base;
}

bool craft_execute(int g1, int g2, int g3)
{
    if (!craft_can_combine(g1, g2, g3)) return false;
    int result = craft_preview(g1, g2, g3);
    if (!result) return false;

    int rate = craft_success_rate(g1, g2, g3);
    if (rand_range(100) >= rate) {
        /* Failure: consume gems but produce nothing (or produce tier-1?) */
        g_gem_n[g1]--; g_gem_n[g2]--; if (g3) g_gem_n[g3]--;
        sfx_play(SFX_CANCEL);
        return false;
    }

    g_gem_n[g1]--; g_gem_n[g2]--; if (g3) g_gem_n[g3]--;
    g_gem_n[result]++;

    /* Furnace XP */
    furnace_add_xp(10 + gem_tier(result) * 5);
    sfx_play(SFX_SELECT);
    return true;
}

/* ---- Ether Furnace ------------------------------------------------------------------------ */
int furnace_level(void) { return g_furnace_level; }
int furnace_xp(void) { return g_furnace_xp; }

void furnace_add_xp(int amount)
{
    g_furnace_xp += amount;
    static const u16 furnace_xp_table[6] = { 0, 200, 500, 1000, 2000, 4000 };
    while (g_furnace_level < 5 && g_furnace_xp >= furnace_xp_table[g_furnace_level + 1]) {
        g_furnace_level++;
        sfx_play(SFX_LEVELUP);
    }
}

bool furnace_can_craft(int tier) { return tier >= 1 && tier <= g_furnace_level + 1; }

/* ---- Skill Tree --------------------------------------------------------------------------- */
/* 3 branches per character:
 * Branch 0: Offense (Atk, Crit, Ether, Chain, Heavy Hitter, Deadeye)
 * Branch 1: Defense (HP, Def, Block, Auto-heal, Tank, Evasion)
 * Branch 2: Utility (Agi, Talent, Gold, Exp, Drop, Swift Wings) */

static const u8 tree_skill_map[7][3][6] = {
    /* Shulk */
    {{SK_STR_UP, SK_CRIT_EYE, SK_ETHER_UP, SK_CHAIN_BOOST, SK_HEAVY_HITTER, SK_DEADEYE},
     {SK_HP_UP, SB_DEF_PCT, SK_EVASION, SK_AUTO_HEAL, SK_TANK, SK_SHIELD_MASTER},
     {SK_AGI_UP, SK_TALENT_BOOST, SK_GOLD_BOOST, SK_EXP_BOOST, SK_DROP_BOOST, SK_SWIFT_WINGS}},
    /* Reyn */
    {{SK_STR_UP, SK_CRIT_EYE, SK_ETHER_UP, SK_CHAIN_BOOST, SK_HEAVY_HITTER, SK_TINKER},
     {SK_HP_UP, SB_DEF_PCT, SK_EVASION, SK_AUTO_HEAL, SK_TANK, SK_SHIELD_MASTER},
     {SK_AGI_UP, SK_TALENT_BOOST, SK_GOLD_BOOST, SK_EXP_BOOST, SK_DROP_BOOST, SK_SWIFT_WINGS}},
    /* Fiora */
    {{SK_STR_UP, SK_CRIT_EYE, SK_ETHER_UP, SK_CHAIN_BOOST, SK_HEAVY_HITTER, SK_DEADEYE},
     {SK_HP_UP, SB_DEF_PCT, SK_EVASION, SK_AUTO_HEAL, SK_TANK, SK_SHIELD_MASTER},
     {SK_AGI_UP, SK_TALENT_BOOST, SK_GOLD_BOOST, SK_EXP_BOOST, SK_DROP_BOOST, SK_SWIFT_WINGS}},
    /* Dunban */
    {{SK_STR_UP, SK_CRIT_EYE, SK_ETHER_UP, SK_CHAIN_BOOST, SK_HEAVY_HITTER, SK_DEADEYE},
     {SK_HP_UP, SB_DEF_PCT, SK_EVASION, SK_AUTO_HEAL, SK_TANK, SK_SHIELD_MASTER},
     {SK_AGI_UP, SK_TALENT_BOOST, SK_GOLD_BOOST, SK_EXP_BOOST, SK_DROP_BOOST, SK_SWIFT_WINGS}},
    /* Melia */
    {{SK_STR_UP, SK_CRIT_EYE, SK_ETHER_UP, SK_CHAIN_BOOST, SK_HEAVY_HITTER, SK_DEADEYE},
     {SK_HP_UP, SB_DEF_PCT, SK_EVASION, SK_AUTO_HEAL, SK_TANK, SK_SHIELD_MASTER},
     {SK_AGI_UP, SK_TALENT_BOOST, SK_GOLD_BOOST, SK_EXP_BOOST, SK_DROP_BOOST, SK_SWIFT_WINGS}},
    /* TESS */
    {{SK_STR_UP, SK_CRIT_EYE, SK_ETHER_UP, SK_CHAIN_BOOST, SK_HEAVY_HITTER, SK_DEADEYE},
     {SK_HP_UP, SB_DEF_PCT, SK_EVASION, SK_AUTO_HEAL, SK_TANK, SK_SHIELD_MASTER},
     {SK_AGI_UP, SK_TALENT_BOOST, SK_GOLD_BOOST, SK_EXP_BOOST, SK_DROP_BOOST, SK_SWIFT_WINGS}},
    /* PIP */
    {{SK_STR_UP, SK_CRIT_EYE, SK_ETHER_UP, SK_CHAIN_BOOST, SK_HEAVY_HITTER, SK_TINKER},
     {SK_HP_UP, SB_DEF_PCT, SK_EVASION, SK_AUTO_HEAL, SK_TANK, SK_SHIELD_MASTER},
     {SK_AGI_UP, SK_TALENT_BOOST, SK_GOLD_BOOST, SK_EXP_BOOST, SK_DROP_BOOST, SK_SWIFT_WINGS}},
};

const u16 tree_sp_cost[3][6] = {
    {1, 1, 2, 2, 3, 4},
    {1, 1, 2, 2, 3, 4},
    {1, 1, 2, 2, 3, 4},
};

int tree_sp_total(int ch)
{
    if (ch < 0 || ch >= NCHARS) return 0;
    /* 1 SP per level + 1 SP per art level (across all arts) */
    int sp = story_level() - 1;
    for (int a = 0; a < NART; a++) sp += g_art_lv[ch][a] - 1;
    return sp;
}

int tree_sp_spent(int ch)
{
    if (ch < 0 || ch >= NCHARS) return 0;
    int spent = 0;
    for (int b = 0; b < 3; b++)
        for (int n = 0; n < 6; n++)
            if (g_tree_unlocked[ch][b][n]) spent += tree_sp_cost[b][n];
    return spent;
}

bool tree_can_buy(int ch, int branch, int node)
{
    if (ch < 0 || ch >= NCHARS || branch < 0 || branch >= 3 || node < 0 || node >= 6) return false;
    if (g_tree_unlocked[ch][branch][node]) return false;
    if (node > 0 && !g_tree_unlocked[ch][branch][node - 1]) return false;
    int sp = tree_sp_total(ch) - tree_sp_spent(ch);
    return sp >= tree_sp_cost[branch][node];
}

bool tree_buy(int ch, int branch, int node)
{
    if (!tree_can_buy(ch, branch, node)) return false;
    g_tree_unlocked[ch][branch][node] = true;
    sfx_play(SFX_LEVELUP);
    return true;
}

int tree_node_skill(int branch, int node)
{
    if (branch < 0 || branch >= 3 || node < 0 || node >= 6) return 0;
    return tree_skill_map[0][branch][node];  /* base mapping; character variants handled in skill_bonus */
}

bool tree_is_linked(int branch, int node)
{
    /* Nodes 4-5 (indices 3,4,5) in each branch are linked across characters */
    return node >= 3;
}

int tree_link_partner(int branch, int node)
{
    if (!tree_is_linked(branch, node)) return -1;
    /* For simplicity, link to first other character who has it unlocked */
    return -1;  /* Would need party context */
}

int tree_link_bonus(int stars)
{
    if (stars <= 0) return 0;
    if (stars == 1) return 25;  /* 1.25x */
    if (stars == 2) return 50;  /* 1.5x */
    if (stars == 3) return 75;  /* 1.75x */
    return 100;  /* 2.0x at 4 stars */
}

/* ---- Initialization ----------------------------------------------------------------------- */
void prog_init(void)
{
    /* Called on new game after inv_start_kit */
    for (int c = 0; c < NCHARS; c++) {
        for (int a = 0; a < NART; a++) {
            g_art_lv[c][a] = 1;
            g_art_xp[c][a] = 0;
        }
        for (int o = 0; o < NCHARS; o++) {
            g_aff[c][o] = (c == o) ? 255 : (c < 5 && o < 5 ? 30 : 0);  /* base affinity for original cast */
        }
    }
    g_furnace_level = 0;
    g_furnace_xp = 0;
    for (int c = 0; c < NCHARS; c++)
        for (int b = 0; b < 3; b++)
            for (int n = 0; n < 6; n++)
                g_tree_unlocked[c][b][n] = false;
}