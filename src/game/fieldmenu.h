/* Field menus: scrolling list widget plus the ITEMS / EQUIP / GEMS / SKILLS / STATUS screens and the town shop.
 * Everything draws on the 240x64 text canvas.  The caller supplies a per-frame draw callback (the world's
 * frame_draw: actors, camera, OAM, flush) so the map keeps animating behind the panel. */
#ifndef FIELDMENU_H
#define FIELDMENU_H
#include "gba.h"

void fm_init(void (*tick)(void));

/* generic string menu with scrolling; returns the index, or -1 when B is pressed */
int  fm_menu(const char *title, const char *const *items, int n, int start);

/* generic scrolling list widget; returns chosen index (A) or -1 (B) */
typedef void (*RowFn)(int i, int x, int y, int col);
typedef const char *(*InfoFn)(int i);
int fm_list(const char *title, const char *right, int n, RowFn row, InfoFn info, int start);

void fm_items(void);
void fm_equip(void);
void fm_gems(void);
void fm_skills(void);
void fm_status(void);
void fm_options(void);
void fm_bestiary(void);
void fm_collection(void);
const char *fm_playtime(u32 frames);   /* "h:mm:ss" in a static buffer */
void fm_shop(void);
int  fm_slots(bool saving, int cur_slot);
int  fm_title_slots(void);

#endif
