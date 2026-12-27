/* Cutscene script interpreter.  A script is a const array of Cmd built with the macros below, run one command at
 * a time; blocking commands (SAY, WAIT, MOVEW, FADE, CAMTO, CALL ...) hold the script until they finish.
 * The dialogue box is closed automatically before the first non-SAY command after a SAY.
 *
 *   script_run(script);                    // start
 *   each frame:  script_update();  actors_update(); cam_update(); dlg_update() (done inside)
 *   script_running() tells when finished.
 */
#ifndef SCRIPT_H
#define SCRIPT_H
#include "gfx.h"
#include "actor.h"

typedef struct Cmd {
    u8 op, a;
    s16 b, c, d;
    const void *p;
    const char *s;
} Cmd;

/* speakers */
enum { CH_NONE, CH_SHULK, CH_REYN, CH_FIORA, CH_DUNBAN, CH_DICKSON, CH_NPC, CH_MELIA, CH_SHARLA, CH_EGIL, CH_ZANZA, CH_TESS, CH_PIP, CH_COUNT };
/* sprite sheets that scripts can spawn */
enum { SH_SHULK, SH_REYN, SH_FIORA, SH_DUNBAN, SH_DICKSON, SH_NPC_A, SH_NPC_B, SH_NPC_C, SH_NPC_D,
       SH_MELIA, SH_SHARLA, SH_EGIL, SH_M71, SH_M71_ELITE, SH_FACED, SH_COUNT };
/* script actor slots */
enum { A_SHULK, A_REYN, A_FIORA, A_DUNBAN, A_DICKSON, A_N1, A_N2, A_N3, A_N4, A_N5, A_N6, A_M1, A_M2, A_M3, A_MELIA, A_COUNT };
/* party member (CH_*) -> its sprite sheet / script actor slot */
static inline int ch_sheet(int ch) { return ch == CH_MELIA ? SH_MELIA : ch == CH_SHARLA ? SH_SHARLA : (ch == CH_EGIL || ch == CH_ZANZA) ? SH_EGIL : ch - 1; }
static inline int ch_actor(int ch) { return ch == CH_MELIA ? A_MELIA : ch - 1; }

enum {
    OP_END, OP_SAY, OP_SAYN, OP_WAIT, OP_MAP, OP_SPAWN, OP_PLACE, OP_REMOVE, OP_FACE, OP_POSE, OP_VIS, OP_MOVE,
    OP_MOVEW, OP_WAITMOVE, OP_SPEED, OP_CAMSNAP, OP_CAMTO, OP_CAMFOLLOW, OP_FADE, OP_FLASH, OP_MUSIC, OP_MFADE,
    OP_SFX, OP_STILL, OP_STILLOFF, OP_SHAKE, OP_EMOTE, OP_CAPTION, OP_CALL, OP_SETFLAG, OP_SKIPIF, OP_PALALT,
    OP_SHADOW, OP_ANIM, OP_HIDEMAP, OP_WAITMUSIC, OP_GAME
};

#define S_END()                      {OP_END, 0, 0, 0, 0, 0, 0}
#define S_SAY(who, expr, txt)        {OP_SAY, who, expr, 0, 0, 0, txt}
#define S_SAYN(name, who, expr, txt) {OP_SAYN, who, expr, 0, 0, name, txt}
#define S_WAIT(f)                    {OP_WAIT, 0, f, 0, 0, 0, 0}
#define S_MAP(m)                     {OP_MAP, 0, 0, 0, 0, m, 0}
#define S_SPAWN(slot, sh, mx, my, dir) {OP_SPAWN, slot, sh, mx, my, (const void *)(dir), 0}
#define S_PLACE(slot, mx, my)        {OP_PLACE, slot, mx, my, 0, 0, 0}
#define S_REMOVE(slot)               {OP_REMOVE, slot, 0, 0, 0, 0, 0}
#define S_FACE(slot, dir)            {OP_FACE, slot, dir, 0, 0, 0, 0}
#define S_POSE(slot, pose)           {OP_POSE, slot, pose, 0, 0, 0, 0}
#define S_VIS(slot, v)               {OP_VIS, slot, v, 0, 0, 0, 0}
#define S_MOVE(slot, mx, my)         {OP_MOVE, slot, mx, my, 0, 0, 0}          /* x first, async */
#define S_MOVEY(slot, mx, my)        {OP_MOVE, slot, mx, my, 1, 0, 0}          /* y first, async */
#define S_MOVEW(slot, mx, my)        {OP_MOVEW, slot, mx, my, 0, 0, 0}         /* x first, wait */
#define S_MOVEYW(slot, mx, my)       {OP_MOVEW, slot, mx, my, 1, 0, 0}
#define S_WAITMOVE()                 {OP_WAITMOVE, 0, 0, 0, 0, 0, 0}
#define S_SPEED(q)                   {OP_SPEED, 0, q, 0, 0, 0, 0}              /* quarter px/frame */
#define S_CAMSNAP(mx, my)            {OP_CAMSNAP, 0, mx, my, 0, 0, 0}
#define S_CAMTO(mx, my, frames)      {OP_CAMTO, 0, mx, my, frames, 0, 0}       /* blocking pan */
#define S_CAMFOLLOW(slot)            {OP_CAMFOLLOW, slot, 0, 0, 0, 0, 0}
#define S_FADEOUT(f)                 {OP_FADE, 0, 16, f, 0, 0, 0}
#define S_FADEIN(f)                  {OP_FADE, 0, 0, f, 0, 0, 0}
#define S_FADEOUTW(f)                {OP_FADE, 0, 16, f, 1, 0, 0}
#define S_FADEINW(f)                 {OP_FADE, 0, 0, f, 1, 0, 0}
#define S_FLASH(f)                   {OP_FLASH, 0, f, 0, 0, 0, 0}              /* snap white, fade back */
#define S_MUSIC(id)                  {OP_MUSIC, 0, id, 0, 0, 0, 0}
#define S_MFADE(f)                   {OP_MFADE, 0, f, 0, 0, 0, 0}
#define S_SFX(id)                    {OP_SFX, 0, id, 0, 0, 0, 0}
#define S_STILL(st)                  {OP_STILL, 0, 0, 0, 0, st, 0}
#define S_STILLOFF()                 {OP_STILLOFF, 0, 0, 0, 0, 0, 0}           /* back to the map */
#define S_SHAKE(amt, f)              {OP_SHAKE, 0, amt, f, 0, 0, 0}
#define S_EMOTE(slot, e)             {OP_EMOTE, slot, e, 0, 0, 0, 0}
#define S_CAPTION(txt, f)            {OP_CAPTION, 0, f, 0, 0, 0, txt}
#define S_CALL(fn)                   {OP_CALL, 0, 0, 0, 0, (const void *)(fn), 0}   /* bool fn(void): true when done */
#define S_SETFLAG(n)                 {OP_SETFLAG, n, 0, 0, 0, 0, 0}
#define S_SKIPIF(n, count)           {OP_SKIPIF, n, count, 0, 0, 0, 0}
#define S_PALALT(on)                 {OP_PALALT, 0, on, 0, 0, 0, 0}
#define S_SHADOW(slot, on)           {OP_SHADOW, slot, on, 0, 0, 0, 0}
#define S_ANIM(slot, on)             {OP_ANIM, slot, on, 0, 0, 0, 0}           /* props: idle frame toggle */
#define S_HIDEMAP()                  {OP_HIDEMAP, 0, 0, 0, 0, 0, 0}
#define S_WAITMUSIC()                {OP_WAITMUSIC, 0, 0, 0, 0, 0, 0}
#define S_GAME(cmd, b, c)            {OP_GAME, cmd, b, c, 0, 0, 0}             /* game hook; nonzero return aborts the script */

void script_run(const Cmd *c);
bool script_update(void);                 /* true while the script still runs */
bool script_running(void);
bool script_in_still(void);               /* a still is on screen (skip actor drawing) */
Actor *script_actor(int slot);
void script_set_actor(int slot, Actor *a);
void script_clear_actors(void);
const SpriteSheet *script_sheet(int sh);
const Portrait *script_portrait(int who);
const char *script_name(int who);
void script_scene_reset(void);            /* pool/actors/dialogue reset for a new scene */

extern int (*g_game_hook)(int cmd, int b, int c);
void script_abort(void);

extern u32 g_flags;                       /* story flags (bit n) */
#define FLAG_SET(n)   (g_flags |= 1u << (n))
#define FLAG_GET(n)   ((g_flags >> (n)) & 1u)
#define FLAG_CLR(n)   (g_flags &= ~(1u << (n)))

#endif
