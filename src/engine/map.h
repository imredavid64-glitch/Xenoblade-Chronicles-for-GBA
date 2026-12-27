/* Tile map engine: 16x16 metatiles on two 64x32-tile toroidal BG layers (ground = BG1, overhead = BG2).
 * Only entering columns/rows are written when the camera crosses a metatile boundary. */
#ifndef MAP_H
#define MAP_H
#include "gfx.h"

#define MAP_MAXW 64
#define MAP_MAXH 40

void map_load(const TileMap *tm);            /* blanks screen, loads tileset/palette/layers, resets camera to 0,0 */
void map_restore(void);                      /* re-show current map after a still (camera kept) */
void map_set_alt_palette(bool alt);          /* switch to tm->pal_alt (e.g. fire sky) when available */
const TileMap *map_current(void);
int  map_w_px(void);
int  map_h_px(void);
void map_camera(int x, int y);               /* top-left in world px; clamped + streamed + BG scroll set */
void map_camera_noclamp(int x, int y);
int  map_cam_x(void);
int  map_cam_y(void);
u8   map_attr(int mx, int my);               /* MA_* bits; out of bounds = MA_SOLID */
bool map_solid_px(int px, int py);           /* world pixel position */
void map_hide(void);                         /* turn BG1/BG2 off */
/* Runtime tile update (for puzzles, colony reconstruction, etc.) */
void map_poke(int mx, int my, u16 ground_id, u16 over_id);

#endif
