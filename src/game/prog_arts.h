/* Art info for PROG menus */
#ifndef PROG_ARTS_H
#define PROG_ARTS_H

#include "gba.h"
#include "battle_int.h"

typedef struct {
    const char *name;
    u16 dmg;
    u16 cd;
    u8 kind;
} ArtInfo;

extern const ArtInfo g_art_info[7][8];

const ArtInfo *prog_art_info(int ch, int art);
const char *prog_art_name(int ch, int art);
int prog_art_dmg(int ch, int art);
int prog_art_cd(int ch, int art);
int prog_art_kind(int ch, int art);

#endif