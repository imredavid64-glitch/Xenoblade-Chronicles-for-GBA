/* Party roster: who has joined, who fights.  Owned by PARTY (x_party.c).  Character ids are bit positions. */
#ifndef PARTY_H
#define PARTY_H
#include "gba.h"

#define NCHAR 7
enum { P_SHULK, P_REYN, P_FIORA, P_DUNBAN, P_MELIA, P_TESS, P_PIP };   /* char id; battle mask bit = 1 << id */
#define PM_ALL ((1 << NCHAR) - 1)

extern u8 g_recruited;                  /* bit per char id; new game: SHULK|REYN|FIORA only; saved in xs_party */
extern u8 g_party[3];                   /* active battle party, leader first (char ids; 0xFF = empty slot) */
extern u32 g_unique_dead;               /* bit per unique-monster index (see enemy_flags.h UNQ_*) defeated; saved */

void party_recruit(int ch);             /* set bit; also fills a free active slot if the party has room */
bool party_has(int ch);                 /* recruited? */
void party_set_active(const u8 *ids, int n);   /* validates (recruited, unique, <=3); empty list keeps old party */
int  party_battle_mask(void);           /* bitmask (1<<id) of g_party; the leader is always present. Feed to battle_set_party() */
void party_reset(void);                 /* new game defaults */

#endif
