/* PROG state persistence interface */
#ifndef X_PROG_H
#define X_PROG_H

#include "gba.h"

#define XS_PROG_OFF 320
#define XS_PROG_LEN 128

/* Global state for PROG persistence (defined in prog.c) */
extern u8  g_furnace_level;                /* 0..5 */
extern u16 g_furnace_xp;                   /* 0..511 */
extern bool g_tree_unlocked[7][3][6];      /* character, branch, node */

void xs_prog(u8 *x, int mode);  /* XS_PROG_LEN bytes at x */

#endif