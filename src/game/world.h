/* Free-roam world: 21 connected maps, warps, landmarks (save points), random field encounters,
 * world-map screen with fast travel to discovered landmarks.
 * Day/night cycle, weather, field enemies, interactables, quest board, reputation, Colony 6 hub. */
#ifndef WORLD_H
#define WORLD_H
#include "mapdefs.h"
#include "world_data.h"

extern u8  g_cur_map, g_cur_tx, g_cur_ty, g_cur_dir;    /* last known position (saved) */
extern u32 g_visited;                                   /* bit per map: landmark discovered */
extern u8  g_slot;                                      /* active save slot (0..SAVE_SLOTS-1) */

void world_reset_state(void);                           /* new game */
void world_enter(int map, int tx, int ty, int dir, bool fade_out_first);
void world_roam(void) __attribute__((noreturn));        /* never returns */
void world_save(void);                                  /* saves to g_slot, checkpoint CP_ROAM */

/* --- Time & weather ---------------------------------------------------------- */
int  world_time_of_day(void);          /* 0=dawn, 1=day, 2=dusk, 3=night */
int  world_weather(void);              /* 0=clear, 1=rain, 2=fog, 3=storm */
u32  world_clock(void);                /* global frame counter */
void world_clock_tick(void);           /* call once per frame in roam loop */
void world_time_set_phase(int phase);  /* 0..3, used at landmarks to rest */

/* --- Persistent bitmaps (perm/daily) ---------------------------------------- */
bool world_perm_get(int bit);          /* chest/gate/lever/secret/vista opened/solved */
void world_perm_set(int bit);
bool world_daily_get(int bit);         /* dig/herb/fish used today */
void world_daily_set(int bit);

/* --- Reputation & Colony 6 --------------------------------------------------- */
u16 world_reputation(void);
void world_reputation_add(int n);
u8  world_colony_state(void);
void world_colony_advance(void);
u16 world_colony_donated(int stage);   /* 0..4 */
void world_colony_donate(int stage, int amount);

/* --- Unique monsters --------------------------------------------------------- */
bool world_unique_defeated(int idx);
void world_unique_defeat(int idx);

/* --- Quest board ------------------------------------------------------------- */
u8  world_quest_board_slot(int i);     /* 0..4 */
void world_quest_board_set(int i, u8 q);
u16 world_quest_board_day(void);
bool world_quest_board_accepted(int i);
void world_quest_board_accept(int i);

/* --- Reputation rank rewards ------------------------------------------------- */
bool world_rep_rank_claimed(int rank);
void world_rep_rank_claim(int rank);

/* --- Scene/event flags ------------------------------------------------------- */
bool world_scene_flag(int bit);
void world_scene_flag_set(int bit);

/* --- Map exploration rewards ------------------------------------------------- */
u16 world_day(void);
u32 world_map_rewards(void);
void world_map_reward_set(int bit);
bool world_map_reward_get(int bit);

/* --- External functions from world.c (used by explore.c) --- */
int choose(const char *prompt, const char *const *items, int n);
void say(const char *text);

/* --- External functions from explore.c (used by world.c) --- */
void explore_map_enter(int map);

/* --- External functions from map.c (used by world.c) --- */
void map_tint(int phase);

#endif