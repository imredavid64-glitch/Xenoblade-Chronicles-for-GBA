/* Battle internals shared between battle.c (logic), battle_ui.c (HUD, sprites, FX) and battle_data.c (tables). */
#ifndef BATTLE_INT_H
#define BATTLE_INT_H
#include "battle.h"
#include "gfx.h"
#include "text.h"
#include "audio.h"
#include "chars.h"
#include "env.h"
#include "font.h"
#include "enemy_data.h"
#include "enemy_flags.h"

#include "party.h"
#define MAXA   4
#define MAXE   3
#define NART   8
#define NPOP   6
#define NFX    12
#define ENEMY_Y 94
#define FX_TOTAL 256

enum { ST_NONE, ST_BREAK, ST_TOPPLE, ST_DAZE, ST_BLEED, ST_BURN, ST_POISON, ST_SLOW, ST_HASTE,
       ST_SHIELD, ST_EVADE, ST_SEAL, ST_SLEEP, ST_TAUNT, ST_ARMOUR,
       ST_ENCHANT, ST_REGEN, ST_MARK, ST_LAUNCH, ST_COUNT };
#define LAUNCH_LIFT 26   /* pixels an enemy floats up while launched */
enum { K_PHYS, K_ETHER, K_HEAL, K_BUFF };
enum { SP_NONE, SP_BUSTER, SP_PURGE };
enum { FX_SLASH, FX_HIT, FX_MONADO, FX_HEAL, FX_BOOM, FX_BREAK, FX_TOPPLE, FX_DAZE, FX_SHIELD, FX_SPEED };
enum { AS_IDLE, AS_DASH, AS_STRIKE, AS_BACK, AS_CAST, AS_DOWN, AS_VICTORY };
enum { ES_IDLE, ES_WINDUP, ES_LUNGE, ES_DYING, ES_GONE };
enum { BS_INTRO, BS_FIGHT, BS_VISION, BS_CHAIN, BS_WAVE, BS_ITEM, BS_VICTORY, BS_LOSE, BS_DONE };
enum { CH_INTRO, CH_SEL, CH_EXEC, CH_OUT };
enum { PC_WHITE = 1, PC_DARK, PC_RED, PC_GREEN, PC_GOLD, PC_BLUE, PC_PINK, PC_PURPLE, PC_CYAN, PC_ORANGE };
enum { POS_FRONT = 0, POS_SIDE = 1, POS_BACK = 2 };
enum { FACE_LEFT = 0, FACE_RIGHT = 1 };

typedef struct {
    const char *name;
    u16 dmg, cd;
    u8 kind, fx, brk, st, sp, aoe;
    u8 pos;     /* 0=any, 1=front, 2=side, 3=back - positional bonus */
    u8 st2;     /* secondary status for complex arts */
} ArtDef;

typedef struct {
    const char *name;
    const SpriteSheet *sh;
    u16 hp, atk, def, eth, agi;
    const char *talent;
    ArtDef arts[NART];
} CharDef;

typedef struct {
    const CharDef *cd;
    SheetRT *rt;
    int tile, id;
    int hp, maxhp, atk, def, eth, agi;
    int talent, atb, atb_need, threat;
    int cdn[NART];
    int stt[ST_COUNT];
    s16 hx, hy, ox, oy;
    u16 t;
    u8 state, last_frame, flash, tgt, pending, hit;
    u8 char_id;  /* 0-6 for character index into g_chars/g_art_lv */
    u8 tension;  /* 0-100 tension meter */
    u8 pos;      /* POS_FRONT/SIDE/BACK */
} Ally;

typedef struct {
    const EnemyDef *d;
    SheetRT *rt;
    int tile, hp, maxhp;
    int atk;                      /* scaled attack (base + NG+) */
    int stt[ST_COUNT];
    int atb, atb_need, cdn[5];
    int aura, aura_t, count, vmod;
    s16 hx, ox, oy;
    u16 t;
    u8 state, last_frame, flash, tgt, art, hit;
    u8 facing;   /* FACE_LEFT/RIGHT for positional bonuses */
    u8 phase;            /* Current phase for multi-phase bosses */
    u8 phase_pending;    /* Phase transition pending */
    u16 phase_timer;     /* Timer for phase transition effects */
} Enemy;

/* ---- shared state */
extern Ally A[MAXA];
extern Enemy E[MAXE];
extern int n_allies, n_enemies;
extern int s_ctrl, s_tgt, s_state, s_t, s_sel, s_monado, s_chain;
extern int s_cstep, s_csub, s_cmult, s_cwho, s_cn, s_vis_t, s_vis_who, s_vis_ans, s_cdmg;
extern int sItemSel, sItemStage, sItemTgt;
extern u8 sItemList[11]; extern int sItemN;
extern bool s_auto, s_hint, s_ui_dirty;
extern int s_fx_tile;
extern int s_tension_gain;  /* tension gain modifier for controlled char */

extern const CharDef g_chars[NCHAR];
extern const char *const g_art_names[ART_ENEMY_COUNT];

/* Enemy phase transition */
void enemy_check_phase(int ei);

/* ---- battle_ui.c */
void ui_begin(void);
void fx_spawn(int kind, int x, int y);
void popup(int x, int y, const char *s, int col);
void popup_num(int x, int y, int value, int col);
void ui_draw(void);
void draw_sprites(void);
void ui_reset_effects(void);

/* ---- battle.c (combat core) */
#define TK_RAW    1   /* no multipliers / flash (damage over time) */
#define TK_CRIT   2
#define TK_PIERCE 4   /* ignore shield / armour / evade */
extern int s_vis_cd;
void ally_pos(const Ally *a, int *x, int *y);
void enemy_pos(const Enemy *e, int *x, int *y);
void ally_status(int ai, int st);
void set_state(int s);
int  rnd(int n);
int  enemy_level(const EnemyDef *d);
int  enemy_lvdiff(const Enemy *e);   /* enemy level - party level, -10..10 (0 for bosses) */
int  enemy_take(int ei, int dmg, int who, int flags);
int  ally_take(int ai, int dmg, int flags);
void ally_start(Ally *a, int pending);        /* pending: art 0..7, 255 auto-attack, 254 talent */
void ally_anim(Ally *a, int idx);
void ally_think(Ally *a, int idx);
bool ai_pick(const Ally *a, int *out);
void enemy_update(Enemy *e, int ei);
void enemy_anim(Enemy *e);
void statuses_tick(void);
int  first_alive_enemy(void);
int  lowest_ally(void);

#define CHAIN_STOCKS 3
#define CHAIN_MAX (CHAIN_STOCKS * 100)   /* party gauge holds up to three stocks; each extra stock adds a round of links */
#define REVIVE_COST 34  /* party gauge spent to revive one ally (gauge is 0..100) */
int  downed_ally(void);
bool ally_revive(int ai);
void heal_ally(int ti, int amt);
void battle_item_update(void);
void open_item_menu(void);
void tension_gain(int ai, int amount);
void tension_lose(int ai, int amount);
int tension_mod_damage(int base, int tension);
int tension_mod_crit(int base, int tension);
void reposition_ally(int ai, int new_pos);
void enemy_set_facing(int ei, int facing);

/* ---- battle_flow.c */
void set_state(int s);

/* ---- battle_flow.c */
void vision_check(int ei);

/* ---- party interaction (defined in prog.c, declared in prog.h) */

#endif
