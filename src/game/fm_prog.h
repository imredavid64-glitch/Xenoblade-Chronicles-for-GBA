/* PROG field menu screens */
#ifndef FM_PROG_H
#define FM_PROG_H

#include "gba.h"

void fmp_init(void (*tick)(void));

void fm_party(void);       /* view all 7 chars, recruited state, set active 3, equip, details */
void fm_affinity(void);    /* 7x7 affinity web, gift giving, pair bonuses */
void fm_skill_tree(void);  /* 3 branches x 6 nodes, SP spending, linked skills */
void fm_arts(void);        /* art levels 1-5, AP spending, art books */
void fm_gem_craft(void);   /* combine 2-3 gems, furnace, success rates */

#endif