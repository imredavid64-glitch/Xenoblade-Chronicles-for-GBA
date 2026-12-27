/* Party inventory: consumables, equipment, gems, skills (SP), training ranks, collectibles.
 * Everything is plain bytes so the whole state serialises into one SaveData blob. */
#ifndef INV_H
#define INV_H
#include "gba.h"
#include "item_data.h"
#include "enemy_data.h"
#include "save.h"

#ifndef NCHAR
#define NCHAR 7
#endif

#define NITEMS   83          /* item ids 0..82 (the enum, not the ItemDef index) */
#define NCHARS   7
#define NSTATS   5           /* training: ATK DEF ETH AGI HP */
#define TRAIN_MAX 12
#define SKILL_SLOTS 3
#define NART     8           /* arts per character (3 active + talent + 4 extra) */
#define NPICKUP  64

enum { TR_ATK, TR_DEF, TR_ETH, TR_AGI, TR_HP };
enum { SL_WEAPON, SL_ARMOR, SL_ACC };
enum { IT_HP, IT_TALENT, IT_REVIVE, IT_CURE, IT_ATK, IT_ETH, IT_DEF, IT_SPD, IT_MATERIAL, IT_COLLECT, IT_GIFT, IT_ARTBOOK };

/* skill ids (index into g_skill_defs) that the battle code queries */
enum {
    SK_FIRST_STRIKE, SK_EARLY_BIRD, SK_COUNTER, SK_CRIT_EYE, SK_EVASION, SK_ETHER_UP, SK_STR_UP, SK_HP_UP,
    SK_AGI_UP, SK_TALENT_BOOST, SK_DAZE_RES, SK_TOPPLE_RES, SK_BREAK_RES, SK_POISON_RES, SK_BURN_RES,
    SK_SLOW_RES, SK_SEAL_RES, SK_AUTO_HEAL, SK_MP_SAVER, SK_CHAIN_BOOST, SK_VISION_EXT, SK_SHIELD_MASTER,
    SK_SPEED_MASTER, SK_BUSTER_MASTER, SK_PURGE_MASTER, SK_HEALER, SK_TANK, SK_DPS_FOCUS, SK_SUPPORT,
    SK_MONADO_MASTERY, SK_HEAVY_HITTER, SK_SWIFT_WINGS, SK_PEERLESS, SK_STARLIGHT,
    SK_DEADEYE, SK_TINKER,
    SK_GEM_SLOTS, SK_EXP_BOOST, SK_GOLD_BOOST, SK_DROP_BOOST, SK_CRIT_BOOST, SK_TENSION_GAIN, SK_CHAIN_GAUGE,
    SK_DEF_UP, SK_BLOCK_RATE
};

/* Skill-bonus enum for skill_bonus(ch, which) */
enum {
    SB_HP_PCT,          /* max HP % */
    SB_ATK_PCT,         /* physical attack % */
    SB_ETH_PCT,         /* ether attack % */
    SB_DEF_PCT,         /* defense % */
    SB_AGI_PCT,         /* agility % */
    SB_CRIT_RATE,       /* critical rate % */
    SB_CRIT_DMG,        /* critical damage % */
    SB_AGGRO,           /* threat generation % */
    SB_HEAL_PCT,        /* healing potency % */
    SB_CHAIN_GAUGE,     /* chain attack gauge % */
    SB_TENSION_GAIN,    /* tension gain rate % */
    SB_GEM_SLOTS,       /* extra gem slots (flat) */
    SB_EXP_PCT,         /* EXP gain % */
    SB_GOLD_PCT,        /* gold gain % */
    SB_DROP_PCT,        /* drop rate % */
    SB_AUTO_HEAL,       /* HP regen per turn % */
    SB_ART_CD_PCT,      /* art cooldown reduction % */
    SB_BLOCK_RATE,      /* block rate % */
    SB_EVADE_RATE,      /* evasion rate % */
    SB_COUNT
};

extern u8  g_items[NITEMS];
extern u8  g_equip_own[(EQUIP_COUNT + 7) / 8];
extern u8  g_equipped[NCHARS][3];        /* equip index + 1, 0 = empty */
extern u8  g_gem_n[GEM_COUNT];
extern u8  g_socket[NCHARS][3][3];       /* gem index + 1 (up to 3 sockets per piece) */
extern u32 g_sp;
extern u8  g_learned[NCHARS][5];         /* bitmask over skills (up to 40 skills per 5 bytes) */
extern u8  g_skill_eq[NCHARS][SKILL_SLOTS];   /* skill index + 1 */
extern u8  g_train[NCHARS][NSTATS];
extern u8  g_train_xp[NCHARS][NSTATS];
extern u32 g_collected;                  /* bit per collectible (item id - COL_FLOWER_1) */
extern u32 g_pickups[2];                 /* bit per world pickup already taken */

extern u8  g_kills[ENEMY_COUNT];         /* victories per enemy type (bestiary) */
extern u8  g_ngp;                        /* New Game+ cycle, 0 on the first playthrough */

/* Art levels (1..5) and art points */
extern u8  g_art_lv[NCHARS][NART];
extern u16 g_art_xp[NCHARS][NART];

/* Affinity: symmetric 7x7 matrix, values 0..255. 0-4 stars derived via aff_stars. */
extern u8  g_aff[NCHARS][NCHARS];

/* options (saved; the stored byte is value+1 so an old blob's zero means "use the default") */
enum { OPT_MUSIC, OPT_SFX, OPT_TEXT, OPT_COUNT };
#define OPT_LEVELS 11                    /* volume steps 0..10; text speed uses 0..2 */
extern u8  g_opt[OPT_COUNT];
void opt_apply(void);                    /* push g_opt to the audio mixer and the dialogue typewriter */
void opt_defaults(void);

int  inv_kills_total(void);
void inv_note_kill(int enemy);
int  inv_collected_count(void);

void inv_reset(void);
void inv_start_kit(void);                /* new game: basic gear for the cast */
void inv_pack(u8 *dst);                  /* SAVE_BLOB bytes */
void inv_unpack(const u8 *src);
u32  inv_blob_playtime(const u8 *blob);  /* frames, for the save-slot summary */
u8   inv_blob_ngp(const u8 *blob);

/* items */
const ItemDef *inv_item(int id);
void inv_add(int id, int n);
bool inv_take(int id, int n);
int  inv_count(int id);
bool inv_consumable(int id);             /* usable in battle */
int  inv_list(u8 *ids, int max, int kind);   /* kind: 0 consumables, 1 materials, 2 collectibles, 3 all, 4 gifts, 5 artbooks */

/* equipment */
bool eq_owned(int e);
void eq_give(int e);
bool eq_can_use(int ch, int e);
int  eq_current(int ch, int slot);       /* equip index or -1 */
bool eq_equip(int ch, int e);            /* false when the character cannot use it */
void eq_unequip(int ch, int slot);
int  eq_list(int ch, int slot, int *out, int max);   /* owned and usable by ch, for this slot */
int  eq_sell(int e);                     /* gold gained, 0 if it cannot be sold */
int  eq_idx(int ch, int slot, int tier); /* compute equip array index */

/* gems */
int  gem_slots(int ch, int slot);        /* sockets on the equipped piece */
bool gem_socket(int ch, int slot, int k, int gem);
void gem_remove(int ch, int slot, int k);

/* skills */
int  sk_cost(int s);
bool sk_allowed(int ch, int s);
bool sk_known(int ch, int s);
bool sk_learn(int ch, int s);
bool sk_equipped(int ch, int s);
void sk_toggle(int ch, int s);
int  sk_slots(int ch);                   /* slots unlocked at the current party level */
#define inv_has(ch, s) sk_equipped((ch), (s))

/* training */
int  train_cost(int ch, int stat);
int  train_bonus(int stat, int rank);
bool train_session(int ch, int stat, int quality);   /* quality 0..3; true when the rank rose */

/* stats: base values in, final out */
void hero_stats(int ch, int *hp, int *atk, int *def, int *eth, int *agi, int *talent);

/* sums for the status screen */
void hero_gear_sum(int ch, int *atk, int *def, int *eth, int *agi, int *hp, int *tal);

/* loot */
int  inv_roll_drop(int enemy);             /* grants and returns item id or 0 */
int  inv_boss_gear(int level);           /* grants a high-tier piece, returns equip index or -1 */
int  inv_sp_for(int enemy);
int  item_sell_value(int id);

/* shops */
enum { SHOP_NONE, SHOP_ITEMS, SHOP_GEAR, SHOP_GEMS, SHOP_TRAINER };
int  shop_tier(void);                    /* highest purchasable gear tier for the story progress */
int  shop_gear_list(int ch, int *out, int max);   /* unowned gear for ch within the tier gate */
int  shop_item_list(u8 *out, int max);
int  shop_gem_list(u8 *out, int max);

/* ===== PROG cross-worker API (declared here, implemented in prog.c) ===== */

/* Affinity */
void aff_add(int a, int b, int amount);           /* call from battle/story/world; clamps 0..255; symmetric */
int  aff_stars(int a, int b);                     /* returns 0..4 */

/* Skill-tree aggregated bonuses (called by battle/stats code) */
int  skill_bonus(int ch, int which);              /* which = SB_*; returns value in percent or flat */

/* Art system */
void prog_art_used(int ch, int art);              /* call on every Art use: awards art XP, handles level-ups */
void xp_art_book(int ch, int art);                /* grants AP from art book use (PARTY calls via prog_art_used) */

/* Gift giving */
bool gift_try(int ch, int item_id);               /* returns true if gift accepted; adds affinity */
int  gift_preference(int ch, int item_id);        /* returns 0=dislike 1=neutral 2=like 3=love */

/* Gem crafting */
bool craft_can_combine(int g1, int g2, int g3);   /* g3 = 0 for 2-gem combine */
int  craft_preview(int g1, int g2, int g3);       /* returns result gem index or 0 */
int  craft_success_rate(int g1, int g2, int g3);  /* returns 0..100 */
bool craft_execute(int g1, int g2, int g3);       /* consumes inputs, produces result */

/* Ether furnace (crafting skill) */
int  furnace_level(void);                         /* 0..5 */
int  furnace_xp(void);
void furnace_add_xp(int amount);
bool furnace_can_craft(int tier);                 /* tier 1..6 */

/* Skill tree */
int  tree_sp_total(int ch);                       /* total SP earned (level-up + art points) */
int  tree_sp_spent(int ch);                       /* SP spent on nodes */
bool tree_can_buy(int ch, int branch, int node);  /* prerequisites met? */
bool tree_buy(int ch, int branch, int node);      /* spend SP, unlock node */
int  tree_node_skill(int branch, int node);       /* skill index for this node, or 0 for shared */
bool tree_is_linked(int branch, int node);        /* true if shared with another character */
int  tree_link_partner(int branch, int node);     /* other character id, or -1 */
int  tree_link_bonus(int stars);                  /* bonus multiplier based on affinity stars (0..4) */

#endif
