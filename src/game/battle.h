/* Golden-Sun-style battle: backdrop still, enemy top, party bottom, Xenoblade-flavoured Arts + Monado Vision. */
#ifndef BATTLE_H
#define BATTLE_H
#include "gba.h"

enum { ENC_M71_PAIR, ENC_COUNT };

void battle_begin(int encounter);
void battle_begin_field(int enemy);   /* single field encounter vs g_enemy_defs[enemy] */
bool battle_update(void);          /* one frame (also draws OAM + panels); true once the fight is over */
bool battle_poll(void);            /* alias for script CALL; same as battle_update */
bool battle_won(void);
extern int g_blevel;               /* party level the fight is scaled to (set by the caller) */
void battle_set_party(int mask);    /* bitmask of char ids (Shulk 1, Reyn 2, Fiora 4, Dunban 8, Melia 16) */
void battle_begin_group(int e1, int e2);
void battle_begin_pack(int e1, int e2, int e3);   /* three-enemy field pack */
void battle_autopilot(bool on);    /* test hook: auto-pick commands and Monado Shield */
void battle_hero_stats(int c, int lv, int *hp, int *atk, int *def, int *eth, int *agi);   /* with gear, gems, training, skills */

#endif
