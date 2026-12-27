/* Exploration interactables: chests, signs, dig/herb/fish, levers, gates, crystals,
 * secret walls, vistas, warp pads, Colony 6 rubble. Hooks into world_roam. */
#ifndef EXPLORE_H
#define EXPLORE_H

#include "world_obj.h"
#include "world.h"

void explore_init(void);
void explore_interact(int mx, int my);      /* A-press on tile (mx,my) */
void explore_step_on(int mx, int my);       /* step onto tile (mx,my) */
void explore_draw_hint(int mx, int my);     /* draw interaction hint on BG0 */
bool explore_is_warp(int mx, int my, int *out_map, int *out_tx, int *out_ty);
void explore_vista_discover(int perm_bit);
void explore_tracker_show(void);            /* pause menu entry */

/* Colony 6 rubble refresh: call after colony state changes */
void explore_colony6_refresh(void);

/* Crystal puzzle state */
void explore_crystal_activate(int perm_bit);
bool explore_crystal_is_lit(int perm_bit);

/* Chest content generation */
int explore_chest_loot(int perm_bit, int map_act);

#endif