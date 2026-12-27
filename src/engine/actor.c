#include "actor.h"
#include "map.h"
#include "chars.h"
#include "text.h"

static Actor s_act[MAX_ACTORS];

void actors_reset(void)
{
    for (int i = 0; i < MAX_ACTORS; i++) s_act[i].used = 0;
}

Actor *actor_by_index(int i) { return (i >= 0 && i < MAX_ACTORS && s_act[i].used) ? &s_act[i] : 0; }

Actor *actor_spawn_px(const SpriteSheet *sh, int x, int y, int dir)
{
    Actor *a = 0;
    for (int i = 0; i < MAX_ACTORS; i++) if (!s_act[i].used) { a = &s_act[i]; break; }
    if (!a) return 0;
    SheetRT *rt = sheet_load(sh);
    if (!rt) return 0;
    int t = obj_tiles_alloc(sh->w_tiles * sh->h_tiles);
    if (t < 0) return 0;
    u8 *p = (u8 *)a;
    for (u32 i = 0; i < sizeof *a; i++) p[i] = 0;
    a->rt = rt;
    a->tile = t;
    a->used = 1;
    a->visible = 1;
    a->prop = sh->shape_size != SPR_16x32;
    a->shadow = 1;
    a->dir = (u8)dir;
    a->pose = POSE_AUTO;
    a->x = a->tx = (s16)x;
    a->y = a->ty = (s16)y;
    a->speed_q = 6;
    a->prio = 1;
    a->last_frame = -1;
    return a;
}

Actor *actor_spawn(const SpriteSheet *sh, int mx, int my, int dir)
{
    return actor_spawn_px(sh, mx * 16 + 8, my * 16 + 15, dir);
}

void actor_remove(Actor *a) { if (a) a->used = 0; }
void actor_place(Actor *a, int x, int y) { a->x = a->tx = (s16)x; a->y = a->ty = (s16)y; a->moving = 0; }
void actor_place_tile(Actor *a, int mx, int my) { actor_place(a, mx * 16 + 8, my * 16 + 15); }

void actor_goto_px(Actor *a, int x, int y, int speed_q, bool xfirst)
{
    a->tx = (s16)x; a->ty = (s16)y;
    a->speed_q = (u8)speed_q;
    a->xfirst = xfirst;
    a->moving = (a->x != x || a->y != y);
}
void actor_goto_tile(Actor *a, int mx, int my, int speed_q, bool xfirst)
{
    actor_goto_px(a, mx * 16 + 8, my * 16 + 15, speed_q, xfirst);
}
bool actor_busy(const Actor *a) { return a->moving; }

bool actors_any_moving(void)
{
    for (int i = 0; i < MAX_ACTORS; i++) if (s_act[i].used && s_act[i].moving) return true;
    return false;
}

void actor_emote(Actor *a, int e) { a->emote = (u8)e; a->emote_t = 0; }
void actors_set_all_visible(bool v) { for (int i = 0; i < MAX_ACTORS; i++) if (s_act[i].used) s_act[i].visible = v; }

static void walk_axis(Actor *a, bool horiz, int steps)
{
    if (horiz) {
        int d = a->tx - a->x;
        if (!d) return;
        a->dir = d < 0 ? DIR_LEFT : DIR_RIGHT;
        if (steps > (d < 0 ? -d : d)) steps = d < 0 ? -d : d;
        a->x += (s16)(d < 0 ? -steps : steps);
    } else {
        int d = a->ty - a->y;
        if (!d) return;
        a->dir = d < 0 ? DIR_UP : DIR_DOWN;
        if (steps > (d < 0 ? -d : d)) steps = d < 0 ? -d : d;
        a->y += (s16)(d < 0 ? -steps : steps);
    }
}

void actors_update(void)
{
    for (int i = 0; i < MAX_ACTORS; i++) {
        Actor *a = &s_act[i];
        if (!a->used) continue;
        if (a->moving) {
            int q = a->sub + a->speed_q;
            int steps = q >> 2;
            a->sub = (u8)(q & 3);
            if (steps) {
                bool hx = a->x != a->tx, hy = a->y != a->ty;
                if (hx && hy) walk_axis(a, a->xfirst, steps);
                else if (hx) walk_axis(a, true, steps);
                else if (hy) walk_axis(a, false, steps);
            }
            a->walk_t++;
            if (a->x == a->tx && a->y == a->ty) { a->moving = 0; a->walk_t = 0; }
        }
        if (a->emote) { if (++a->emote_t > 54) a->emote = 0; }
        if (a->anim_idle) a->walk_t++;
    }
}

bool actor_step(Actor *a, int dx, int dy)
{
    if (dx) a->dir = dx < 0 ? DIR_LEFT : DIR_RIGHT;
    else if (dy) a->dir = dy < 0 ? DIR_UP : DIR_DOWN;
    bool moved = false;
    for (int axis = 0; axis < 2; axis++) {
        int nx = a->x + (axis == 0 ? dx : 0), ny = a->y + (axis == 1 ? dy : 0);
        if (nx == a->x && ny == a->y) continue;
        if (map_solid_px(nx - 5, ny) || map_solid_px(nx + 5, ny) ||
            map_solid_px(nx - 5, ny - 3) || map_solid_px(nx + 5, ny - 3)) continue;
        bool hit = false;
        for (int i = 0; i < MAX_ACTORS; i++) {
            Actor *o = &s_act[i];
            if (!o->used || o == a || o->prop || !o->visible || o->ghost) continue;
            int ddx = nx - o->x, ddy = ny - o->y;
            if (ddx < 0) ddx = -ddx;
            if (ddy < 0) ddy = -ddy;
            if (ddx < 11 && ddy < 7) { hit = true; break; }
        }
        if (hit) continue;
        a->x = (s16)nx; a->y = (s16)ny;
        moved = true;
    }
    if (moved) a->walk_t++; else a->walk_t = 0;
    return moved;
}

Actor *actor_in_front(const Actor *a, int reach)
{
    int fx = a->x, fy = a->y - 6;
    switch (a->dir) {
    case DIR_UP: fy -= reach; break;
    case DIR_DOWN: fy += reach; break;
    case DIR_LEFT: fx -= reach; break;
    default: fx += reach; break;
    }
    Actor *best = 0;
    int bd = 9999;
    for (int i = 0; i < MAX_ACTORS; i++) {
        Actor *o = &s_act[i];
        if (!o->used || o == a || o->prop || !o->visible) continue;
        int dx = fx - o->x, dy = fy - (o->y - 8);
        if (dx < 0) dx = -dx;
        if (dy < 0) dy = -dy;
        if (dx < 13 && dy < 14 && dx + dy < bd) { bd = dx + dy; best = o; }
    }
    return best;
}

/* ------------------------------------------------------------------ draw */
static int frame_for(const Actor *a, bool *flip)
{
    *flip = false;
    if (a->prop) {
        if (a->pose != POSE_AUTO) return a->pose;
        if (a->anim_idle) return (a->walk_t >> 5) & 1;
        return 0;
    }
    if (a->pose != POSE_AUTO) {
        if (a->pose >= 6 && a->pose < 9 && a->dir == DIR_RIGHT) *flip = true;
        return a->pose;
    }
    static const u8 cyc[4] = {0, 1, 0, 2};
    int step = (a->moving || a->walk_t) ? cyc[(a->walk_t >> 3) & 3] : 0;
    int base;
    switch (a->dir) {
    case DIR_UP: base = 3; break;
    case DIR_LEFT: base = 6; break;
    case DIR_RIGHT: base = 6; *flip = true; break;
    default: base = 0; break;
    }
    return base + step;
}

void actors_draw(void)
{
    int camx = map_cam_x(), camy = map_cam_y();
    u8 order[MAX_ACTORS];
    int n = 0;
    for (int i = 0; i < MAX_ACTORS; i++) {
        if (!s_act[i].used || !s_act[i].visible) continue;
        int j = n++;
        while (j > 0 && s_act[order[j - 1]].y < s_act[i].y) { order[j] = order[j - 1]; j--; }   /* front-most (largest y) first */
        order[j] = (u8)i;
    }
    for (int k = 0; k < n; k++) {
        Actor *a = &s_act[order[k]];
        bool flip;
        int f = frame_for(a, &flip);
        if (f != a->last_frame) {
            sheet_upload(a->rt, f, a->tile);
            a->last_frame = f;
        }
        const SpriteSheet *sh = a->rt->sh;
        int w, h;
        oam_dims(sh->shape_size, &w, &h);
        int sx = a->x - camx - (w >> 1);
        int sy = a->y - camy - h + 1 - a->zoff;
        oam_add(sx, sy, sh->shape_size, a->tile, a->rt->pal, a->prio, flip ? OAMF_HFLIP : 0);
        if (a->emote) {
            int t = a->emote_t;
            int bob = t < 6 ? (6 - t) : 0;
            int fr = a->emote == EMOTE_QUESTION ? 3 : ((t >> 3) & 1);
            oam_add(a->x - camx - 8, sy - 14 - bob, SPR_16x16, UI_TILE_WARN + fr * 4, PAL_OBJ_FX, 0, 0);
        }
    }
    for (int k = 0; k < n; k++) {
        Actor *a = &s_act[order[k]];
        if (!a->shadow) continue;
        int w, h;
        oam_dims(a->rt->sh->shape_size, &w, &h);
        int sx = a->x - camx - 8, sy = a->y - camy - 5 + (a->prop ? 1 : 0);
        oam_add(sx, sy, SPR_16x8, UI_TILE_SHADOW, PAL_OBJ_FX, 1, 0);
        if (w > 32) {
            oam_add(sx - 16, sy, SPR_16x8, UI_TILE_SHADOW, PAL_OBJ_FX, 1, 0);
            oam_add(sx + 16, sy, SPR_16x8, UI_TILE_SHADOW, PAL_OBJ_FX, 1, 0);
        }
    }
}

/* ---------------------------------------------------------------- camera */
static Actor *s_follow;
static int s_cx, s_cy;                      /* top-left world px */
static int s_pan_tx, s_pan_ty, s_pan_left;
static int s_pan_sx, s_pan_sy, s_pan_total;

int cam_x(void) { return s_cx; }
int cam_y(void) { return s_cy; }

/* the 64px text canvas covers the bottom of the screen during dialogue, so the camera focuses on the
 * upper part of the view and may scroll CAM_BOTTOM_PAD px past the map's bottom edge (blank tiles) */
#define CAM_FOCUS_Y 60
#define CAM_BOTTOM_PAD 64

static void clampcam_pad(int *x, int *y, int pad)
{
    int mx = map_w_px() - SCREEN_W, my = map_h_px() - SCREEN_H + pad;
    if (mx < 0) mx = 0;
    if (my < 0) my = 0;
    if (*x > mx) *x = mx;
    if (*y > my) *y = my;
    if (*x < 0) *x = 0;
    if (*y < 0) *y = 0;
}

/* the blank strip only appears while the dialogue canvas is up; otherwise the view stops at the map edge */
static void clampcam(int *x, int *y) { clampcam_pad(x, y, dlg_is_open() ? CAM_BOTTOM_PAD : 0); }

void cam_snap_to(int cx, int cy)
{
    s_follow = 0;
    s_pan_left = 0;
    s_cx = cx - SCREEN_W / 2;
    s_cy = cy - CAM_FOCUS_Y;
    clampcam(&s_cx, &s_cy);
    map_camera_noclamp(s_cx, s_cy);
}

void cam_follow(Actor *a)
{
    s_follow = a;
    s_pan_left = 0;
    if (a) {
        s_cx = a->x - SCREEN_W / 2;
        s_cy = a->y - 16 - CAM_FOCUS_Y;
        clampcam(&s_cx, &s_cy);
        map_camera_noclamp(s_cx, s_cy);
    }
}

void cam_pan_to(int cx, int cy, int frames)
{
    s_follow = 0;
    if (frames <= 0) { cam_snap_to(cx, cy); return; }
    s_pan_sx = s_cx; s_pan_sy = s_cy;
    s_pan_tx = cx - SCREEN_W / 2;
    s_pan_ty = cy - CAM_FOCUS_Y;
    clampcam(&s_pan_tx, &s_pan_ty);
    s_pan_left = s_pan_total = frames;
}

bool cam_panning(void) { return s_pan_left > 0; }

void cam_update(void)
{
    if (s_pan_left > 0) {
        s_pan_left--;
        int t = s_pan_total - s_pan_left;               /* 1..total */
        int e = bios_div(t << 8, s_pan_total);          /* smoothstep ease in-out */
        e = (e * e * (3 * 256 - 2 * e)) >> 16;
        s_cx = s_pan_sx + (((s_pan_tx - s_pan_sx) * e) >> 8);
        s_cy = s_pan_sy + (((s_pan_ty - s_pan_sy) * e) >> 8);
        if (!s_pan_left) { s_cx = s_pan_tx; s_cy = s_pan_ty; }
    } else if (s_follow) {
        int tx = s_follow->x - SCREEN_W / 2, ty = s_follow->y - 16 - CAM_FOCUS_Y;
        clampcam(&tx, &ty);
        int dx = tx - s_cx, dy = ty - s_cy;
        s_cx += (dx > 0) ? ((dx + 5) >> 3) : -((-dx + 5) >> 3);
        s_cy += (dy > 0) ? ((dy + 5) >> 3) : -((-dy + 5) >> 3);
    }
    clampcam_pad(&s_cx, &s_cy, CAM_BOTTOM_PAD);
    map_camera_noclamp(s_cx, s_cy);
}

/* ------------------------------------------------------------------- ui */
void ui_init(void)
{
    gfx_set_fx_pal(pal_fx);
    bios_lz77_vram(spr_shadow.gfx_lz, (void *)OBJ_TILE(UI_TILE_SHADOW));
    bios_lz77_vram(spr_fx_warn.gfx_lz, (void *)OBJ_TILE(UI_TILE_WARN));
    bios_lz77_vram(spr_ui_cursor.gfx_lz, (void *)OBJ_TILE(UI_TILE_CURSOR));
}
