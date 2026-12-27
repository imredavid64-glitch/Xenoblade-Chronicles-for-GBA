/* Enemy aggro flags and unique monster definitions.
 * This header is shared between PARTY (battle) and WORLD (spawning/behavior).
 * Include from: battle_int.h (PARTY), world.c / story*.c (WORLD)
 */
#ifndef ENEMY_FLAGS_H
#define ENEMY_FLAGS_H

/* Aggro perception flags - bitfield for EnemyDef.aggro_flags */
#define AGGRO_SIGHT    (1 << 0)  /* Reacts to visual range (party entering vision cone) */
#define AGGRO_SOUND    (1 << 1)  /* Reacts to noise (battle, arts, movement) */
#define AGGRO_ETHER    (1 << 2)  /* Reacts to ether arts / high ether stats */
#define AGGRO_MAGIC    (1 << 3)  /* Reacts to Monado arts / talent arts */
#define AGGRO_ALL      (AGGRO_SIGHT | AGGRO_SOUND | AGGRO_ETHER | AGGRO_MAGIC)

/* Unique monster indices - bit positions in g_unique_dead (u32) */
#define UNQ_CRYSTAL_GOLEM      0   /* Glassvein Caves */
#define UNQ_LUMINOUS_DEER      1   /* Halcyon Valley */
#define UNQ_VALLEY_WYRM        2   /* Halcyon Valley */
#define UNQ_HERMIT_CRAB        3   /* Halcyon Valley shore */
#define UNQ_MIRROR_SPIRIT      4   /* Mirror Lake */
#define UNQ_LAKE_SERPENT       5   /* Mirror Lake */
#define UNQ_REFLECTION         6   /* Mirror Lake depths */
#define UNQ_WIND_HAWK          7   /* Windgate Pass */
#define UNQ_STORM_ELEMENTAL    8   /* Windgate Pass high */
#define UNQ_ANCIENT_AUTOMATON  9   /* Skyreach Ruins */
#define UNQ_VOID_SENTINEL     10   /* Skyreach Ruins deep */
#define UNQ_SKYREACH_GUARDIAN 11   /* Skyreach Ruins boss */
#define UNQ_XORD              12   /* Faced Mechon Xord (Act 1) */
#define UNQ_METAL_FACE        13   /* Metal Face (Act 2/3) */
#define UNQ_EGIL              14   /* Egil (Act 4) */
#define UNQ_ZANZA             15   /* Zanza (Final) */
#define UNQ_COUNT             16

/* EnemyDef extension fields for aggro (added to build_enemies.py output) */
#ifndef ENEMYDEF_AGGRO_EXT
#define ENEMYDEF_AGGRO_EXT \
    u8 aggro_flags;       /* AGGRO_* bitfield */ \
    u8 aggro_range;       /* Sight range in tiles (0-255) */ \
    u8 unique_idx;        /* UNQ_* index, or 255 if not unique */ \
    u8 phase;             /* Current phase for multi-phase bosses (0-based) */ \
    u16 phase_hp_pct[3];  /* HP% thresholds for phase transitions (0 = disabled) */ \
    u16 phase_arts[3][5]; /* Replacement arts per phase (0 = keep current) */ \
    u16 rare_drop;        /* Rare drop item (ITEM_*), 0 if none */ \
    u8 rare_pct;          /* Rare drop chance % (0-100) */
#endif

#endif