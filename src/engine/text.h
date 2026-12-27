/* Text canvas (BG0, 240x64 px at screen y=96) + proportional font + Golden-Sun-style dialogue box.
 *
 * The canvas is an EWRAM 4bpp bitmap shown through a static BG0 tilemap; drawing marks it dirty and the
 * upload happens through the gfx deferred-copy queue.  Colours are indices into palette bank 14.
 */
#ifndef TEXT_H
#define TEXT_H
#include "gfx.h"

/* canvas colour indices (PAL_BG_TEXT) */
enum {
    CV_CLEAR = 0, CV_FILL_A, CV_GOLD, CV_DARK, CV_WHITE, CV_SHADOW, CV_NAME, CV_FILL_C, CV_CYAN,
    CV_RED, CV_GREEN, CV_GREY, CV_ORANGE, CV_PALE, CV_FILL_B, CV_BLACK, CV_BLUE
};
#define CV_W 240
#define CV_H 64

void text_init(void);                       /* palette + BG0 map; hides the canvas */
void text_show(bool on);                    /* BG0 on/off */
void cv_clear(void);
void cv_rect(int x, int y, int w, int h, int col);
void cv_frame(int x, int y, int w, int h);  /* GS style panel: dark/gold/dark border, 3 band gradient fill */
void cv_hbar(int x, int y, int w, int h, int val, int max, int col, int bg);
int  cv_text(int x, int y, const char *s, int col, int shadow);   /* returns end x; shadow<0 = none */
int  cv_text_n(int x, int y, const char *s, int n, int col, int shadow);
int  cv_width(const char *s);
int  cv_width_n(const char *s, int n);
void cv_num(int x, int y, int v, int col);   /* right-aligned decimal ending at x */
void cv_dirty(void);

/* string helpers - append to buffer, return new end pointer */
char *put_s(char *d, const char *s);        /* copy s to d, return d+len */
char *put_n(char *d, int v);                /* write signed decimal v to d, return new end */

/* ---- dialogue.  Lifecycle:  dlg_say(...) then loop { dlg_update() } until !dlg_busy(). */
void dlg_say(const char *name, const Portrait *por, int expr, const char *text);
void dlg_update(void);                      /* advance typewriter / handle A */
bool dlg_busy(void);
bool dlg_is_open(void);
void dlg_reset(void);                       /* call on scene change (drops cached portrait) */
void dlg_close(void);                       /* hide box + portrait */
void dlg_draw_oam(void);                    /* adds the portrait sprite to OAM (call between oam_begin and flush) */
void dlg_set_speed(int chars_per_frame_x2); /* 1 = 0.5 char/frame, 2 = 1 char/frame (default), 4 = 2 ... */

/* ---- choice menu inside the dialogue box: returns index when A pressed, -1 while pending; B cancels = -2 */
void dlg_choice_begin(const char *prompt, const char *const *items, int n);
int  dlg_choice_update(void);

#endif
