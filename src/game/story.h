/* Story / quest layer: quest table + state, NPC table, in-world cutscene triggers.  Data lives in storydata.c;
 * the roam loop (world.c) spawns NPCs, runs triggers and talks.  Quest state is the story state: main quests are
 * chained with `pre`, so "how far you are" is simply which quests are done. */
#ifndef STORY_H
#define STORY_H
#include "gba.h"
#include "script.h"

enum { QS_NONE, QS_ACTIVE, QS_READY, QS_DONE };
enum { QK_TALK, QK_KILL, QK_SCENE };        /* talk: turn-in NPC; kill: count enemies; scene: finished by a trigger */

#define Q_NONE   255
#define NPC_NONE 255
#define ANY      255

typedef struct {
    const char *title;
    const char *obj;            /* one-line objective shown in the log */
    u8 act, main, kind;
    u8 target, count, map;      /* kill: enemy index (ANY) x count, in map (ANY) */
    u8 pre, giver;              /* prerequisite quest; offering NPC (NPC_NONE: starts when `pre` completes) */
    u16 gold;
} QuestDef;

typedef struct {
    u8 map; s8 dx, dy;          /* spawn near the map's landmark respawn tile; nearest free tile is used */
    u8 dir, sheet, ch;
    u8 gone;                    /* quest that removes this NPC once done (Q_NONE: always there) */
    const char *name;
    const char *hello;
    u8 give;  const char *offer, *active;       /* quest offered here */
    u8 turn;  const char *done;                  /* quest turned in here (text) ... */
    const Cmd *scene;                            /* ... or this scene plays instead */
} NpcDef;

typedef struct {
    u8 map, x0, y0, x1, y1;     /* tile rect, entering it while `quest` is active plays the scene */
    u8 quest;
    const Cmd *scene;
} Trigger;

/* game-hook commands for S_GAME (see world_game_hook) */
enum { GC_BATTLE, GC_MAPMUSIC, GC_GOLD };

#include "story_ids.h"

extern const QuestDef g_quests[QUEST_COUNT];
extern const NpcDef g_npcs[];
extern const int g_npc_count;
extern const Trigger g_triggers[];
extern const int g_trigger_count;

extern u8  g_qstate[QMAX], g_qprog[QMAX];
extern u32 g_gold, g_xp;

#define LV_MAX 50
int  story_level(void);                         /* shared party level: XP curve, floored by main-quest progress */
void story_xp_for(int lv, u32 *cur, u32 *next);
void story_reset(void);
void story_begin(void);                         /* new game, after the Act I prologue */
bool story_available(int q);
void story_start(int q);
void story_complete(int q);
void story_on_kill(int enemy, int map);
int  story_active_list(u8 *out);                /* quest ids to show in the log, main quests first */

/* banner queue for NEW QUEST / QUEST COMPLETE */
typedef struct { const char *title; u8 kind; u16 gold; } Notice;
bool story_pop_notice(Notice *n);

/* party shown in the field (besides Shulk): fills out[3] with CH_* ids, 0 for empty */
void story_party(u8 *out);
int  story_party_mask(void);                    /* battle party bitmask (Shulk 1, Reyn 2, Fiora 4, Dunban 8, Melia 16, Tess 32, Pip 64) */

/* save packing: 1 byte per quest = state | prog << 2 */
void story_pack(u8 *q);
void story_unpack(const u8 *q);

#endif
