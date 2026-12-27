/* Overworld actors: 16x32 character sheets (4 dirs, walk cycle) and free-standing "props" (any other sheet,
 * e.g. the 64x64 Mechon).  Positions are world pixels of the feet (bottom-centre).  Drawn y-sorted with soft
 * shadows; the current frame of each actor is streamed into its own VRAM slot. */
#ifndef ACTOR_H
#define ACTOR_H
#include "gfx.h"

#define MAX_ACTORS 24
enum { DIR_DOWN, DIR_UP, DIR_LEFT, DIR_RIGHT };
#define POSE_AUTO 0xFF

enum { EMOTE_NONE, EMOTE_ALERT, EMOTE_QUESTION };

typedef struct Actor {
    SheetRT *rt;
    s16 x, y;               /* feet, world px */
    s16 tx, ty;             /* walk target */
    u8  dir, pose;
    u8  used, visible, shadow, prop;
    u8  moving, speed_q;    /* quarter px per frame (4 = 1 px/frame) */
    u8  xfirst, anim_idle;  /* anim_idle: props alternate frame 0/1 */
    u8  walk_t, sub;
    s8  zoff;
    u8  emote, emote_t;
    u8  prio;
    u8  ghost;              /* followers: never block actor_step */
    int tile;
    int last_frame;
} Actor;

void   actors_reset(void);                                  /* drop all (call with pool_reset/obj_reset) */
Actor *actor_spawn(const SpriteSheet *sh, int mx, int my, int dir);       /* tile coords, centred */
Actor *actor_spawn_px(const SpriteSheet *sh, int x, int y, int dir);
void   actor_remove(Actor *a);
void   actor_place(Actor *a, int x, int y);
void   actor_place_tile(Actor *a, int mx, int my);
void   actor_goto_px(Actor *a, int x, int y, int speed_q, bool xfirst);
void   actor_goto_tile(Actor *a, int mx, int my, int speed_q, bool xfirst);
bool   actor_busy(const Actor *a);                          /* still walking to target */
bool   actors_any_moving(void);
void   actor_emote(Actor *a, int emote);
void   actors_update(void);                                 /* scripted walking + animation clocks */
void   actors_draw(void);                                   /* adds to the OAM shadow (call after oam_begin) */
void   actors_set_all_visible(bool v);

/* free movement with collision against the map and other solid actors.  Returns true if moved. */
bool   actor_step(Actor *a, int dx, int dy);
Actor *actor_in_front(const Actor *a, int reach);           /* nearest actor within reach px in facing dir */
Actor *actor_by_index(int i);

/* ---- camera */
void cam_snap_to(int cx, int cy);                           /* centre of view on world px */
void cam_follow(Actor *a);                                  /* NULL = stop following */
void cam_pan_to(int cx, int cy, int frames);                /* centre of view; 0 frames = instant */
bool cam_panning(void);
void cam_update(void);                                      /* applies to map scroll; call once per frame */
int  cam_x(void);                                           /* top-left in world px */
int  cam_y(void);

/* ---- shared UI/FX tiles in OBJ VRAM (loaded once by ui_init) */
#define UI_TILE_SHADOW  (OBJ_TILE_UI + 0)      /* 16x8:  2 tiles */
#define UI_TILE_WARN    (OBJ_TILE_UI + 2)      /* 16x16 x4 frames: 16 tiles */
#define UI_TILE_CURSOR  (OBJ_TILE_UI + 18)     /* 16x16 x2 frames: 8 tiles */
void ui_init(void);

#endif
