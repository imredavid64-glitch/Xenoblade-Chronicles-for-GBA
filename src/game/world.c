#include "world.h"
#include "gfx.h"
#include "text.h"
#include "audio.h"
#include "map.h"
#include "actor.h"
#include "script.h"
#include "chars.h"
#include "env.h"
#include "battle.h"
#include "save.h"
#include "story.h"
#include "inv.h"
#include "fieldmenu.h"
#include "fm_prog.h"
#include "enemy_data.h"
#include "item_data.h"
#include "world_data.h"
#include "party.h"
#include "prog.h"
#include "explore.h"
#include "world_obj.h"
#include "map_music_night.h"

static char s_title[40];

extern const Still still_worldmap;

/* ---- PICKUPS -------------------------------------------------------------------------------- */
/* pickup entry: (map, dx, dy, item_id, pickup_bit) -- bit index is item_id - COL_FLOWER_1 (0..25) */
typedef struct { u8 map; s8 dx, dy; u8 item; u8 bit; } PickupDef;

static const PickupDef k_pickups[26] = {
    /* Flowers (area: Colony=0, Gaur=3, Makna=4, Satorl=5, Eryth=6, Alcamoth=7, Mechonis=8, Memory=10) */
    { MAP_SQUARE,      5,  3, COL_FLOWER_1,  0 },  /* Colony 9 - Bionis Blossom (area 0) */
    { MAP_OUTLOOK,    -2,  4, COL_FLOWER_2,  1 },  /* Gaur Plain - Gaur Lily (area 3) */
    { MAP_MAKNA1,      3, -2, COL_FLOWER_3,  2 },  /* Makna Forest - Makna Orchid (area 4) */
    { MAP_SATORL,      4,  2, COL_FLOWER_4,  3 },  /* Satorl Marsh - Satorl Glowcap (area 5) */
    { MAP_ERYTH,      -3,  1, COL_FLOWER_5,  4 },  /* Eryth Sea - Eryth Sea Rose (area 6) */
    { MAP_ALCAMOTH,    2, -3, COL_FLOWER_6,  5 },  /* Alcamoth - Alcamoth Iris (area 7) */
    { MAP_MECH_FIELD, -4,  2, COL_FLOWER_7,  6 },  /* Mechonis Field - Mechonis Gear Flower (area 8) */
    { MAP_MEMORY,      1,  4, COL_FLOWER_8,  7 },  /* Memory Space - Memory Space Bloom (area 10) */
    /* Insects */
    { MAP_SQUARE,     -3, -2, COL_INSECT_1,  8 },  /* Colony 9 - Colony Beetle (area 0) */
    { MAP_OUTLOOK,     4, -3, COL_INSECT_2,  9 },  /* Gaur Plain - Gaur Butterfly (area 3) */
    { MAP_MAKNA1,     -2,  5, COL_INSECT_3, 10 },  /* Makna Forest - Makna Mantis (area 4) */
    { MAP_SATORL,      1, -4, COL_INSECT_4, 11 },  /* Satorl Marsh - Satorl Water Strider (area 5) */
    { MAP_ERYTH,       3,  2, COL_INSECT_5, 12 },  /* Eryth Sea - Eryth Skyfish (area 6) */
    { MAP_ALCAMOTH,   -3, -1, COL_INSECT_6, 13 },  /* Alcamoth - Alcamoth Moth (area 7) */
    { MAP_FALLEN_ARM,  2,  4, COL_INSECT_7, 14 },  /* Fallen Arm - Mechonis Drone Bee (area 8) */
    { MAP_MEMORY,     -4, -2, COL_INSECT_8, 15 },  /* Memory Space - Memory Butterfly (area 10) */
    /* Minerals */
    { MAP_SQUARE,      2, -4, COL_MINERAL_1, 16 },  /* Colony 9 - Colony Iron (area 0) */
    { MAP_TEPHRA1,    -3,  3, COL_MINERAL_2, 17 },  /* Tephra Cave - Tephra Crystal (area 1) */
    { MAP_LEG,         4, -1, COL_MINERAL_3, 18 },  /* Bionis Leg - Bionis Leg Quartz (area 2) */
    { MAP_GAUR_N,     -2, -3, COL_MINERAL_4, 19 },  /* Gaur Plain - Gaur Gold (area 3) */
    { MAP_MAKNA2,      1,  4, COL_MINERAL_5, 20 },  /* Makna Forest - Makna Emerald (area 4) */
    { MAP_SATORL,     -4,  1, COL_MINERAL_6, 21 },  /* Satorl Marsh - Satorl Moonstone (area 5) */
    { MAP_ERYTH,       2, -2, COL_MINERAL_7, 22 },  /* Eryth Sea - Eryth Coral (area 6) */
    { MAP_MECH_FIELD, -1, -4, COL_MINERAL_8, 23 },  /* Mechonis Field - Mechonis Alloy (area 8) */
    { MAP_PRISON,      3,  1, COL_MINERAL_9, 24 },  /* Prison Island - Prison Island Steel (area 9) */
    { MAP_CORE,       -3,  2, COL_MINERAL_10,25 },  /* Mechonis Core - Monado Crystal (area 10) */
};

/* runtime */
static u8 s_pickup_pal;
#define PICKUP_TILE (OBJ_TILE_UI + 28)   /* 2 tiles for 8x8 sparkle frames */

/* For simplicity, track pickups with a static array of world positions */
#define MAX_PICKUPS_ON_MAP 16
static struct { int tx, ty; u8 bit; u8 item; } s_pickups[MAX_PICKUPS_ON_MAP];
static int s_npickups;

static int abs_i(int v) { return v < 0 ? -v : v; }

/* forward declarations */
static bool tile_free(const MapDef *md, int tx, int ty, int ptx, int pty);
void say(const char *text);
static void fade_wait(int level, int n, bool draw);
void banner_off(void);
static void setup_scene(int m, int px, int py, int dir, bool fade_out_first);
static bool run_battle(int e);
void world_unique_defeat(int idx);

static void pickups_spawn(int m, int ptx, int pty)
{
    const MapDef *md = &g_maps[m];
    s_npickups = 0;
    for (int i = 0; i < 26 && s_npickups < MAX_PICKUPS_ON_MAP; i++) {
        const PickupDef *p = &k_pickups[i];
        if (p->map != m) continue;
        if ((g_pickups[p->bit >> 5] >> (p->bit & 31)) & 1) continue;
        int bx = md->start_x + p->dx, by = md->start_y + p->dy, tx = -1, ty = -1;
        for (int r = 0; r < 9 && tx < 0; r++)
            for (int oy = -r; oy <= r && tx < 0; oy++)
                for (int ox = -r; ox <= r; ox++) {
                    if (abs_i(ox) != r && abs_i(oy) != r) continue;
                    if (tile_free(md, bx + ox, by + oy, ptx, pty)) { tx = bx + ox; ty = by + oy; break; }
                }
        if (tx < 0) continue;
        s_pickups[s_npickups].tx = tx;
        s_pickups[s_npickups].ty = ty;
        s_pickups[s_npickups].bit = p->bit;
        s_pickups[s_npickups].item = p->item;
        s_npickups++;
    }
}

static void pickups_draw(void)
{
    int cx = cam_x(), cy = cam_y();
    static int s_frame;
    s_frame++;
    int f = (s_frame >> 3) & 1;  /* alternate between 2 tiles */
    for (int i = 0; i < s_npickups; i++) {
        int sx = s_pickups[i].tx * 16 + 8 - cx;
        int sy = s_pickups[i].ty * 16 + 15 - cy;
        oam_add(sx, sy, SPR_8x8, PICKUP_TILE + f, s_pickup_pal, 2, 0);
    }
}

static void pickups_check(int tx, int ty)
{
    for (int i = 0; i < s_npickups; i++) {
        if (s_pickups[i].tx == tx && s_pickups[i].ty == ty) {
            u8 bit = s_pickups[i].bit;
            g_pickups[bit >> 5] |= 1u << (bit & 31);
            inv_add(s_pickups[i].item, 1);
            sfx_play(SFX_LEVELUP);
            say("Found "); /* append item name */
            const ItemDef *d = inv_item(s_pickups[i].item);
            char *p = s_title;
            p = put_s(p, "Found ");
            p = put_s(p, d->name);
            p = put_s(p, "!");
            *p = 0;
            say(s_title);
            /* remove from active list by swapping with last */
            s_pickups[i] = s_pickups[--s_npickups];
            return;
        }
    }
}


u8  g_cur_map = MAP_SQUARE, g_cur_tx = 31, g_cur_ty = 33, g_cur_dir = DIR_UP;
u32 g_visited;
u8  g_slot = 0;

#define MAX_NPCS 8
static Actor *s_pl, *s_fol[3];
static u8 s_fol_ch[3];              /* CH_* of each follower (0 = none) */
static Actor *s_npc_act[MAX_NPCS];
static const NpcDef *s_npc_def[MAX_NPCS];
static int s_nnpc;
static int s_talker = -1;           /* npc index bound to script slot A_N1 */
static bool s_quiet;                /* scene rebuilds inside scripts: no landmark banner */
static bool s_scene_lost;           /* a scripted battle was lost */
static int  s_trig_cd;              /* frames before scene triggers may fire again */
static bool s_live;                 /* a map is on screen with actors drawn */
static bool s_lock;                 /* standing in the exit we just arrived through */
static int  s_enc_cd;               /* walking frames until encounters may start */
static int  s_banner;

/* ======================================================================== FIELD ENEMIES */
/* Visible roaming enemies with aggro mechanics (sight/sound/ether) */
/* Uses the actor system (MAX_ACTORS=24 supports this) */

#define MAX_FIELD_ENEMIES 12

typedef struct {
    Actor *actor;
    u8 enemy_id;         /* index into g_enemy_defs */
    u8 state;            /* 0=idle, 1=alert, 2=chase, 3=loses_interest, 4=returning */
    u8 aggro_type;       /* bit 0=sight, 1=sound, 2=ether */
    s16 home_x, home_y;  /* home position in world px */
    u16 chase_timer;     /* frames chasing */
    u16 lose_timer;      /* frames until loses interest */
    u8 unique;           /* 1 = unique named monster */
    u8 unique_idx;       /* index into unique monster bitmask */
    u8 sidx;             /* slot in s_fe_save */
    const char *unique_name;
} FieldEnemy;

static FieldEnemy s_field_enemies[MAX_FIELD_ENEMIES];
static int s_nfield_enemies;

/* What lives on the current map.  Survives battles (the map is rebuilt around them) so beaten enemies stay gone
 * and the rest keep their posts; reset on every map entry, and dead slots refill over time. */
static struct {
    u8 map;                          /* 255 = nothing stored */
    u8 n;
    u8 id[MAX_FIELD_ENEMIES];        /* base enemy id (night variants are applied when the actor spawns) */
    u8 tx[MAX_FIELD_ENEMIES], ty[MAX_FIELD_ENEMIES];
    u8 alive[MAX_FIELD_ENEMIES];
    u8 unique[MAX_FIELD_ENEMIES];
} s_fe_save = { .map = 255 };
static int s_fe_respawn;             /* frames until a beaten enemy wanders back */

/* Detection radii (in pixels) */
#define AGGRO_SIGHT_RANGE  (6 * 16)   /* 6 tiles ahead, in a cone */
#define AGGRO_SOUND_RANGE  (4 * 16)   /* 4 tiles all round */
#define AGGRO_ETHER_RANGE  (8 * 16)   /* 8 tiles all round (ether-sensitive monsters) */
#define ALERT_TIME         30         /* "!" pause before the charge */
#define CHASE_GIVEUP_TIME  420        /* frames of chasing before it loses interest */
#define CHASE_SPEED_Q      5          /* quarter px/frame: faster than a walk, slower than a run */
#define RETURN_SPEED_Q     3
#define FE_LEASH           (13 * 16)  /* player this far away = give up */
#define FE_GRACE_AFTER     240        /* frames of peace after a battle / on arrival is shorter */

/* Forward declarations for functions used by field enemies */
static void fade_wait(int level, int n, bool draw);
static bool run_battle(int e);
static void setup_scene(int m, int px, int py, int dir, bool fade_out_first);

static char s_fe_uname[MAX_FIELD_ENEMIES][24];

/* Enemy-specific aggro flags - derived from enemy index */
static u8 enemy_aggro_flags(int enemy_id)
{
    u8 flags = 0x03;  /* sight | sound */
    switch (enemy_id) {
        case 19: case 20: case 21: case 24: case 26: case 27: case 28: case 29: case 30:
            flags |= 0x04; break;   /* ether-sensitive */
    }
    return flags;
}

static int fe_d2(int ax, int ay, int bx, int by)
{
    int dx = ax - bx, dy = ay - by;
    return dx * dx + dy * dy;
}

static bool fe_walkable(int tx, int ty)
{
    if (tx < 2 || ty < 2 || tx >= (map_w_px() >> 4) - 2 || ty >= (map_h_px() >> 4) - 2) return false;
    return !map_solid_px(tx * 16 + 8, ty * 16 + 8);
}

/* nothing solid between the two world points (sight is blocked by walls and water) */
static bool fe_line_clear(int x0, int y0, int x1, int y1)
{
    int dx = x1 - x0, dy = y1 - y0;
    int n = (abs_i(dx) > abs_i(dy) ? abs_i(dx) : abs_i(dy)) >> 3;
    for (int i = 1; i < n; i++) {
        int x = x0 + bios_div(dx * i, n), y = y0 + bios_div(dy * i, n);
        if (map_solid_px(x, y - 6)) return false;
    }
    return true;
}

/* Check if enemy can detect player */
static bool field_enemy_detects(const FieldEnemy *fe, int pl_x, int pl_y)
{
    u8 flags = fe->aggro_type ? fe->aggro_type : enemy_aggro_flags(fe->enemy_id);

    int dx = pl_x - fe->actor->x;
    int dy = pl_y - fe->actor->y;
    int dist_sq = dx * dx + dy * dy;

    /* Sound/ether: radial check */
    if ((flags & 0x02) && dist_sq <= AGGRO_SOUND_RANGE * AGGRO_SOUND_RANGE) return true;
    if ((flags & 0x04) && dist_sq <= AGGRO_ETHER_RANGE * AGGRO_ETHER_RANGE) return true;

    /* Sight: cone in front of enemy, needs a clear line */
    if (flags & 0x01) {
        int fx = 0, fy = 0;
        switch (fe->actor->dir) {
            case DIR_UP:    fy = -1; break;
            case DIR_DOWN:  fy = 1; break;
            case DIR_LEFT:  fx = -1; break;
            case DIR_RIGHT: fx = 1; break;
        }
        int dot = dx * fx + dy * fy;
        if (dot > 0 && dot <= AGGRO_SIGHT_RANGE) {
            int perp = dx * fy - dy * fx;
            if (perp < 0) perp = -perp;
            if (perp <= (dot >> 1) + 12 && fe_line_clear(fe->actor->x, fe->actor->y, pl_x, pl_y)) return true;
        }
    }
    return false;
}

static const SpriteSheet *fe_sheet(int id)
{
    switch (id) {
        case 0: return &spr_e_bunnit;
        case 1: return &spr_e_plant;
        case 2: return &spr_e_arachno;
        case 3: return &spr_e_antol;
        case 4: return &spr_e_spore;
        case 5: return &spr_e_dino;
        case 6: return &spr_e_fog;
        case 7: return &spr_e_m71;
        case 8: return &spr_e_m71_elite;
        case 9: return &spr_e_faced;
        case 10: return &spr_e_tele;
        case 11: return &spr_e_xord;
        case 12: return &spr_e_metal;
        case 13: return &spr_e_egil;
        case 14: return &spr_e_zanza;
        case 19: return &spr_e_bunnit;   /* the night / deep-zone kinds borrow a sheet */
        case 20: return &spr_e_dino;
        case 21: return &spr_e_arachno;
        case 22: return &spr_e_plant;
        case 23: return &spr_e_fog;
        case 24: return &spr_e_tele;
        case 25: return &spr_e_fog;
        case 26: return &spr_e_arachno;
        case 27: return &spr_e_tele;
        case 28: return &spr_e_m71;
        case 29: return &spr_e_faced;
        case 30: return &spr_e_egil;
    }
    return &spr_e_bunnit;
}

/* Put the actor for a stored slot on the map */
static bool fe_spawn_actor(int si)
{
    if (s_nfield_enemies >= MAX_FIELD_ENEMIES) return false;
    int id = s_fe_save.id[si];
    if (id <= 6 && world_time_of_day() == 3) id += 19;   /* night variants */
    int tx = s_fe_save.tx[si], ty = s_fe_save.ty[si];
    Actor *a = actor_spawn_px(fe_sheet(id), tx * 16 + 8, ty * 16 + 15, rand_range(4));
    if (!a) return false;
    FieldEnemy *fe = &s_field_enemies[s_nfield_enemies];
    fe->actor = a;
    fe->enemy_id = (u8)id;
    fe->state = 0;
    fe->aggro_type = enemy_aggro_flags(id);
    fe->home_x = (s16)(tx * 16 + 8);
    fe->home_y = (s16)(ty * 16 + 15);
    fe->chase_timer = 0;
    fe->lose_timer = 0;
    fe->unique = s_fe_save.unique[si];
    fe->unique_idx = fe->unique ? (u8)g_cur_map : 255;
    fe->sidx = (u8)si;
    fe->unique_name = 0;
    if (fe->unique) {
        char *nm = s_fe_uname[s_nfield_enemies];
        char *p = put_s(nm, "Elder ");
        const char *src = g_enemy_defs[id].name;
        int n = 0;
        while (src[n] && n < 16) { *p++ = src[n]; n++; }
        *p = 0;
        fe->unique_name = nm;
    }
    s_nfield_enemies++;
    return true;
}

/* Decide where this map's enemies stand: spread over the whole map, away from the player, the start tile,
 * exits, landmarks, NPCs and each other. */
static void fe_generate(int m, int ptx, int pty)
{
    const MapDef *md = &g_maps[m];
    int mw = map_w_px() >> 4, mh = map_h_px() >> 4;
    int want = 3 + md->rate * 2;
    if (want > MAX_FIELD_ENEMIES) want = MAX_FIELD_ENEMIES;
    s_fe_save.map = (u8)m;
    s_fe_save.n = 0;
    s_fe_respawn = 1500;
    if (mw < 10 || mh < 10) return;

    for (int k = 0; k < want; k++) {
        int tx = -1, ty = -1;
        for (int t = 0; t < 150 && tx < 0; t++) {
            int cx = 3 + rand_range(mw - 6), cy = 3 + rand_range(mh - 6);
            int rel = bios_div(t, 50);              /* 0,1,2: constraints loosen if the map is cramped */
            if (!fe_walkable(cx, cy)) continue;
            if (rel == 0 && !(fe_walkable(cx + 1, cy) && fe_walkable(cx - 1, cy) &&
                              fe_walkable(cx, cy + 1) && fe_walkable(cx, cy - 1))) continue;
            int pmin = 9 - 2 * rel;
            if (fe_d2(cx, cy, ptx, pty) < pmin * pmin) continue;
            if (fe_d2(cx, cy, md->start_x, md->start_y) < 36) continue;
            if (md->land_x != 255 && fe_d2(cx, cy, md->land_x, md->land_y) < 9) continue;
            bool bad = false;
            for (int i = 0; i < md->nexits && !bad; i++) {
                const MapExit *e = &md->exits[i];
                if (cx >= e->x0 - 3 && cx <= e->x1 + 3 && cy >= e->y0 - 3 && cy <= e->y1 + 3) bad = true;
            }
            for (int i = 0; i < s_nnpc && !bad; i++)
                if (fe_d2(cx, cy, s_npc_act[i]->x >> 4, s_npc_act[i]->y >> 4) < 4) bad = true;
            for (int i = 0; i < s_npickups && !bad; i++)
                if (fe_d2(cx, cy, s_pickups[i].tx, s_pickups[i].ty) < 2) bad = true;
            int sep = 3 - rel;
            for (int i = 0; i < s_fe_save.n && !bad; i++)
                if (fe_d2(cx, cy, s_fe_save.tx[i], s_fe_save.ty[i]) < sep * sep) bad = true;
            if (bad) continue;
            tx = cx; ty = cy;
        }
        if (tx < 0) continue;
        int si = s_fe_save.n++;
        s_fe_save.id[si] = md->enemies[rand_range(md->n_enemies)];
        s_fe_save.tx[si] = (u8)tx; s_fe_save.ty[si] = (u8)ty;
        s_fe_save.alive[si] = 1;
        s_fe_save.unique[si] = 0;
    }
    /* now and then one of them is an Elder (a named, richer monster), once per area */
    if (s_fe_save.n && m < 32 && !world_unique_defeated(m) && rand_range(3) == 0)
        s_fe_save.unique[rand_range(s_fe_save.n)] = 1;
}

/* Spawn field enemies for the current map: only on wild maps, never inside scripted scenes */
static void field_enemies_spawn(int m, int ptx, int pty)
{
    const MapDef *md = &g_maps[m];
    s_nfield_enemies = 0;
    if (s_quiet || !md->rate || !md->n_enemies) return;
    if (s_fe_save.map != m) fe_generate(m, ptx, pty);
    for (int i = 0; i < s_fe_save.n; i++)
        if (s_fe_save.alive[i]) fe_spawn_actor(i);
}

/* one tile step toward (mx,my); false if that tile is blocked */
static bool fe_step(Actor *a, int mx, int my, int sp)
{
    int tx = (a->x >> 4) + mx, ty = (a->y >> 4) + my;
    if (!fe_walkable(tx, ty)) return false;
    actor_goto_tile(a, tx, ty, sp, true);
    return true;
}

/* head for a world point: main axis first, then the other, then slide round whatever is in the way */
static void fe_walk_toward(Actor *a, int gx, int gy, int sp)
{
    int ax = (gx >> 4) - (a->x >> 4), ay = (gy >> 4) - (a->y >> 4);
    if (!ax && !ay) { actor_goto_px(a, gx, gy, sp, true); return; }
    int sx = ax > 0 ? 1 : -1, sy = ay > 0 ? 1 : -1;
    bool horiz = abs_i(ax) >= abs_i(ay);
    if (horiz) {
        if (ax && fe_step(a, sx, 0, sp)) return;
        if (ay && fe_step(a, 0, sy, sp)) return;
    } else {
        if (ay && fe_step(a, 0, sy, sp)) return;
        if (ax && fe_step(a, sx, 0, sp)) return;
    }
    int r = rand_range(2) ? 1 : -1;
    if (horiz) { if (fe_step(a, 0, r, sp) || fe_step(a, 0, -r, sp)) return; }
    else       { if (fe_step(a, r, 0, sp) || fe_step(a, -r, 0, sp)) return; }
}

static void fe_face(Actor *a, int dx, int dy)
{
    if (abs_i(dx) > abs_i(dy)) a->dir = dx < 0 ? DIR_LEFT : DIR_RIGHT;
    else                       a->dir = dy < 0 ? DIR_UP : DIR_DOWN;
}

/* The player ran into this enemy (or it caught them): fight it.  Beaten enemies stay gone for a while. */
static void field_battle(FieldEnemy *fe)
{
    const MapDef *md = &g_maps[g_cur_map];
    int e = fe->enemy_id, si = fe->sidx;
    bool uniq = fe->unique;
    banner_off();
    sfx_play(SFX_ALARM);
    fade_wait(16, 14, true);
    int px = s_pl->x, py = s_pl->y, dir = s_pl->dir;
    s_live = false;
    if (run_battle(e)) {
        s_fe_save.alive[si] = 0;
        s_fe_respawn = 1500;
        if (uniq) {                                  /* an Elder is worth double */
            world_unique_defeat(g_cur_map);
            g_gold += g_enemy_defs[e].gold;
        }
        setup_scene(g_cur_map, px, py, dir, false);
    } else {
        setup_scene(g_cur_map, md->start_x * 16 + 8, md->start_y * 16 + 15, DIR_UP, false);
        banner_off();
        say("The party retreated to safety.");
        /* small defeat penalty: lose 10% of gold (min 1, max 500) */
        if (g_gold > 0) {
            u32 loss = g_gold / 10;
            if (loss < 1) loss = 1;
            if (loss > 500) loss = 500;
            g_gold -= loss;
            char *p = s_title;
            p = put_s(p, "Lost ");
            p = put_n(p, loss);
            p = put_s(p, " G.");
            *p = 0;
            say(s_title);
        }
    }
    s_enc_cd = FE_GRACE_AFTER;
}

/* Update all field enemies - sight/sound detection, chase, contact, return, respawn */
static void field_enemies_update(void)
{
    if (!s_pl) return;
    if (s_enc_cd > 0) s_enc_cd--;
    bool calm = s_enc_cd > 0;           /* just arrived / just fought: nothing notices you yet */
    int pl_x = s_pl->x, pl_y = s_pl->y;

    for (int i = 0; i < s_nfield_enemies; i++) {
        FieldEnemy *fe = &s_field_enemies[i];
        Actor *a = fe->actor;
        if (!a || !a->visible) continue;

        int dx = pl_x - a->x;
        int dy = pl_y - a->y;
        int dist_sq = dx * dx + dy * dy;

        /* touching it starts the fight, whatever it is doing */
        if (!calm && abs_i(dx) < 14 && abs_i(dy) < 10) {
            field_battle(fe);
            return;
        }

        switch (fe->state) {
            case 0: /* idle - watch, wander near home */
                if (!calm && field_enemy_detects(fe, pl_x, pl_y)) {
                    fe->state = 1;
                    fe->chase_timer = ALERT_TIME;
                    a->moving = 0;
                    a->tx = a->x; a->ty = a->y;
                    fe_face(a, dx, dy);
                    actor_emote(a, EMOTE_ALERT);
                    sfx_play(SFX_ALARM);
                } else if (!a->moving && rand_range(90) == 0) {
                    int d = rand_range(4);
                    int mx = d == DIR_LEFT ? -1 : d == DIR_RIGHT ? 1 : 0;
                    int my = d == DIR_UP ? -1 : d == DIR_DOWN ? 1 : 0;
                    int ntx = (a->x >> 4) + mx, nty = (a->y >> 4) + my;
                    if (abs_i(ntx - (fe->home_x >> 4)) <= 3 && abs_i(nty - (fe->home_y >> 4)) <= 3)
                        fe_step(a, mx, my, 2);
                    else
                        a->dir = (u8)d;
                }
                break;

            case 1: /* alert - brief "!" then charge */
                fe_face(a, dx, dy);
                if (fe->chase_timer > 0) fe->chase_timer--;
                if (fe->chase_timer == 0) {
                    fe->state = 2;
                    fe->lose_timer = CHASE_GIVEUP_TIME;
                }
                break;

            case 2: /* chase */
                if (fe->lose_timer > 0) fe->lose_timer--;
                if (dist_sq > FE_LEASH * FE_LEASH || fe->lose_timer == 0) {
                    fe->state = 3;
                    fe->lose_timer = 40;
                    actor_emote(a, EMOTE_QUESTION);
                    break;
                }
                if (!a->moving) fe_walk_toward(a, pl_x, pl_y, CHASE_SPEED_Q);
                break;

            case 3: /* lost you - look around a moment, then head home */
                if (!calm && field_enemy_detects(fe, pl_x, pl_y)) {
                    fe->state = 2;
                    fe->lose_timer = CHASE_GIVEUP_TIME;
                    actor_emote(a, EMOTE_ALERT);
                    break;
                }
                if (fe->lose_timer > 0) fe->lose_timer--;
                if (fe->lose_timer == 0) fe->state = 4;
                break;

            case 4: /* returning home */
            {
                if (!calm && field_enemy_detects(fe, pl_x, pl_y)) {
                    fe->state = 1;
                    fe->chase_timer = ALERT_TIME;
                    fe_face(a, dx, dy);
                    actor_emote(a, EMOTE_ALERT);
                    sfx_play(SFX_ALARM);
                    break;
                }
                if (a->moving) break;
                int hdx = fe->home_x - a->x, hdy = fe->home_y - a->y;
                if (abs_i(hdx) < 4 && abs_i(hdy) < 4) {
                    fe->state = 0;
                    actor_place(a, fe->home_x, fe->home_y);
                } else {
                    fe_walk_toward(a, fe->home_x, fe->home_y, RETURN_SPEED_Q);
                }
                break;
            }
        }
    }

    /* beaten enemies wander back in after a while, out of the player's sight */
    bool dead = false;
    for (int i = 0; i < s_fe_save.n; i++) if (!s_fe_save.alive[i]) dead = true;
    if (dead && s_fe_save.map == g_cur_map) {
        if (s_fe_respawn > 0) { s_fe_respawn--; }
        else {
            for (int i = 0; i < s_fe_save.n; i++) {
                if (s_fe_save.alive[i]) continue;
                if (fe_d2(pl_x >> 4, pl_y >> 4, s_fe_save.tx[i], s_fe_save.ty[i]) < 100) continue;
                if (fe_spawn_actor(i)) { s_fe_save.alive[i] = 1; s_fe_respawn = 900; }
                break;
            }
        }
    }
}

/* Draw field enemy nameplates for unique monsters */
static void field_enemies_draw_nameplates(void)
{
    int cx = cam_x(), cy = cam_y();
    for (int i = 0; i < s_nfield_enemies; i++) {
        FieldEnemy *fe = &s_field_enemies[i];
        if (!fe->actor || !fe->actor->visible || !fe->unique || !fe->unique_name) continue;

        int sx = fe->actor->x - cx;
        int sy = fe->actor->y - cy - 24;
        if (sx > -80 && sx < 240 && sy > -40 && sy < 160) {
            /* Draw name above unique monster */
            cv_text(sx + 8 - cv_width(fe->unique_name) / 2, sy, fe->unique_name, CV_GOLD, CV_SHADOW);
        }
    }
}

static bool tile_free(const MapDef *md, int tx, int ty, int ptx, int pty)
{
    if (tx < 2 || ty < 2 || map_solid_px(tx * 16 + 8, ty * 16 + 8)) return false;
    if (tx == md->start_x && ty == md->start_y) return false;
    if (tx == ptx && ty == pty) return false;
    for (int i = 0; i < s_nnpc; i++)
        if ((s_npc_act[i]->x >> 4) == tx && (s_npc_act[i]->y >> 4) == ty) return false;
    return true;
}

#define TRAIL 36
typedef struct { s16 x, y; u8 dir; } TrailPt;
static TrailPt s_trail[TRAIL];
static int s_head;

static int world_game_hook(int cmd, int b, int c);

void world_reset_state(void)
{
    story_reset();
    inv_reset();
    g_game_hook = world_game_hook;
    g_visited = 0;
    g_cur_map = MAP_SQUARE; g_cur_tx = 31; g_cur_ty = 33; g_cur_dir = DIR_UP;
    explore_init();
}

/* ------------------------------------------------------------------ frame helpers */
static void frame_draw(void)
{
    actors_update();
    cam_update();
    oam_begin();
    actors_draw();
    pickups_draw();
    field_enemies_draw_nameplates();
    dlg_draw_oam();
    gfx_flush();
}

static void fade_wait(int level, int n, bool draw)
{
    gfx_fade_to(level, n, 0);
    while (gfx_fading()) {
        gfx_frame_begin();
        if (draw) frame_draw(); else { oam_begin(); gfx_flush(); }
    }
}

static void say_as(const char *name, const Portrait *por, const char *text)
{
    dlg_say(name, por, 0, text);
    do { gfx_frame_begin(); dlg_update(); frame_draw(); } while (dlg_busy());
    dlg_close();
    text_show(false);
}

void say(const char *text) { say_as(0, 0, text); }

int choose(const char *prompt, const char *const *items, int n)
{
    int r;
    dlg_choice_begin(prompt, items, n);
    do { gfx_frame_begin(); r = dlg_choice_update(); frame_draw(); } while (r == -1);
    dlg_close();
    text_show(false);
    return r;
}

/* ------------------------------------------------------------------ banner */
void banner_off(void)
{
    if (!s_banner) return;
    s_banner = 0;
    cv_clear();
    text_show(false);
}

static void banner_show(const char *name, bool discovered)
{
    static const char k_msg[] = "LANDMARK DISCOVERED";
    int h = discovered ? 32 : 20;
    int y = (CV_H - h) >> 1;
    cv_clear();
    cv_frame(40, y, 160, h);
    cv_text(40 + ((160 - cv_width(name)) >> 1), y + 5, name, CV_WHITE, CV_SHADOW);
    if (discovered) cv_text(40 + ((160 - cv_width(k_msg)) >> 1), y + 18, k_msg, CV_GOLD, CV_SHADOW);
    text_show(true);
    if (discovered) sfx_play(SFX_LANDMARK);
    s_banner = 110;
}

/* ------------------------------------------------------------------ scene setup */
static void trail_fill(void)
{
    for (int i = 0; i < TRAIL; i++) { s_trail[i].x = s_pl->x; s_trail[i].y = s_pl->y; s_trail[i].dir = s_pl->dir; }
    s_head = 0;
}

static void followers_update(bool moved)
{
    for (int k = 0; k < 3; k++) {
        if (!s_fol[k]) continue;
        const TrailPt *t = &s_trail[(s_head + TRAIL - 10 * (k + 1)) % TRAIL];
        actor_place(s_fol[k], t->x, t->y);
        s_fol[k]->dir = t->dir;
        s_fol[k]->walk_t = moved ? s_pl->walk_t : 0;
    }
}

/* ------------------------------------------------------------------ party and npcs */
static void follower_set(int k, int ch)
{
    if (s_fol[k]) { actor_remove(s_fol[k]); s_fol[k] = 0; }
    s_fol_ch[k] = (u8)ch;
    if (!ch) return;
    s_fol[k] = actor_spawn_px(script_sheet(ch_sheet(ch)), s_pl->x, s_pl->y, s_pl->dir);
    if (s_fol[k]) s_fol[k]->ghost = 1;
}

/* followers follow the story: whoever story_party() lists, in order */
static void party_sync(void)
{
    u8 p[3];
    story_party(p);
    for (int k = 0; k < 3; k++) if (p[k] != s_fol_ch[k]) follower_set(k, p[k]);
}

/* script cast: Shulk, party members in their own slots, the talked-to npc in A_N1 */
static void bind_cast(void)
{
    script_set_actor(A_SHULK, s_pl);
    for (int k = 0; k < 3; k++) if (s_fol_ch[k] && s_fol[k]) script_set_actor(ch_actor(s_fol_ch[k]), s_fol[k]);
    if (s_talker >= 0 && s_talker < s_nnpc) script_set_actor(A_N1, s_npc_act[s_talker]);
}

static void npcs_spawn(int m, int ptx, int pty)
{
    const MapDef *md = &g_maps[m];
    s_nnpc = 0;
    for (int i = 0; i < g_npc_count && s_nnpc < MAX_NPCS; i++) {
        const NpcDef *n = &g_npcs[i];
        if (n->map != m) continue;
        if (n->gone != Q_NONE && g_qstate[n->gone] == QS_DONE) continue;
        int bx = md->start_x + n->dx, by = md->start_y + n->dy, tx = -1, ty = -1;
        for (int r = 0; r < 9 && tx < 0; r++)
            for (int oy = -r; oy <= r && tx < 0; oy++)
                for (int ox = -r; ox <= r; ox++) {
                    if (abs_i(ox) != r && abs_i(oy) != r) continue;
                    if (tile_free(md, bx + ox, by + oy, ptx, pty)) { tx = bx + ox; ty = by + oy; break; }
                }
        if (tx < 0) continue;
        Actor *a = actor_spawn_px(script_sheet(n->sheet), tx * 16 + 8, ty * 16 + 15, n->dir);
        if (!a) continue;
        s_npc_act[s_nnpc] = a; s_npc_def[s_nnpc] = n; s_nnpc++;
    }
}

/* drop npcs whose `gone` quest just finished (Dunban leaves the street to join the party) */
static void npcs_sync(void)
{
    for (int i = 0; i < s_nnpc; i++) {
        const NpcDef *n = s_npc_def[i];
        if (!s_npc_act[i] || n->gone == Q_NONE || g_qstate[n->gone] != QS_DONE) continue;
        actor_remove(s_npc_act[i]);
        s_npc_act[i] = 0;
        if (s_talker == i) s_talker = -1;
    }
}

static int npc_index(const Actor *a)
{
    for (int i = 0; i < s_nnpc; i++) if (s_npc_act[i] && s_npc_act[i] == a) return i;
    return -1;
}

static void setup_scene(int m, int px, int py, int dir, bool fade_out_first)
{
    const MapDef *md = &g_maps[m];
    if (fade_out_first) fade_wait(16, 12, s_live);
    s_live = false;

    /* Play day/night appropriate music */
    int tod = world_time_of_day();
    u8 music = (tod == 3 && g_map_music_night[m]) ? g_map_music_night[m] : md->music;
    music_play(music);

    script_scene_reset();
    map_load(md->map);
    explore_map_enter(m);
    cv_clear();
    text_show(false);
    s_banner = 0;

    s_pl = actor_spawn_px(script_sheet(SH_SHULK), px, py, dir);
    s_fol[0] = s_fol[1] = s_fol[2] = 0;
    s_fol_ch[0] = s_fol_ch[1] = s_fol_ch[2] = 0;
    party_sync();
    npcs_spawn(m, px >> 4, py >> 4);
    pickups_spawn(m, px >> 4, py >> 4);
    field_enemies_spawn(m, px >> 4, py >> 4);
    bind_cast();
    trail_fill();
    cam_follow(s_pl);

    g_cur_map = (u8)m;
    g_cur_tx = (u8)(px >> 4); g_cur_ty = (u8)(py >> 4); g_cur_dir = (u8)dir;
    s_lock = true;
    s_enc_cd = 150;

    bool is_new = md->land_x != 255 && !(g_visited & (1u << m));
    if (md->land_x != 255) g_visited |= 1u << m;

    /* pickup palette and tiles - must be done after obj_reset() from map_load */
    s_pickup_pal = (u8)obj_pal_alloc((const u16[]){0, 0x7FFF, 0x7FE0, 0x7BDE, 0x739C, 0x6B5A, 0x5EF7, 0x4E73, 0x3DEB, 0x2D67, 0x1CE3, 0x0C5F, 0x041C, 0x020E, 0x0107, 0});
    gfx_queue_copy(OBJ_TILE(PICKUP_TILE), (const u32[]){0x00011110, 0x00011110, 0x01111110, 0x01111110, 0x11111111, 0x11111111, 0x11111111, 0x11111111}, 32);
    gfx_queue_copy(OBJ_TILE(PICKUP_TILE + 1), (const u32[]){0x11111111, 0x11111111, 0x11111111, 0x11111111, 0x01111110, 0x01111110, 0x00011110, 0x00011110}, 32);

    /* Apply day/night tint */
    map_tint(tod);

    gfx_fade_set(16, 0);
    oam_begin(); actors_draw(); gfx_flush();
    gfx_fade_to(0, 14, 0);
    s_live = true;
    while (gfx_fading()) { gfx_frame_begin(); frame_draw(); }
    if (!s_quiet) banner_show(md->name, is_new);
}

void world_enter(int map, int tx, int ty, int dir, bool fade_out_first)
{
    s_fe_save.map = 255;                /* a fresh visit: the area's monsters are laid out anew */
    setup_scene(map, tx * 16 + 8, ty * 16 + 15, dir, fade_out_first);
}

/* ------------------------------------------------------------------ save */
void world_save(void)
{
    SaveData d;
    d.checkpoint = CP_ROAM;
    d.map = g_cur_map; d.tx = g_cur_tx; d.ty = g_cur_ty; d.dir = g_cur_dir;
    d.visited = g_visited;
    d.flags = g_flags;
    d.gold = g_gold; d.xp = g_xp;
    story_pack(d.q);
    inv_pack(d.blob);
    xsave_pack(d.x);
    banner_off();
    say(save_store(g_slot, &d) ? "Game saved." : "No save memory found.");
}

/* ------------------------------------------------------------------ world map screen */
static const u16 k_dot_pal[16] = { 0, 0x2480, 0x1B7F, 0x7FFF, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 };
/* two 8x8 4bpp tiles: gold node, white "you are here" node */
static u32 s_dot_gfx[16];
static int s_dot_pal;
#define DOT_TILE (OBJ_TILE_UI + 26)

static void dots_build(void)
{
    static const char *const k_rows[8] = {
        "00000000", "00111100", "01122110", "01222210", "01222210", "01122110", "00111100", "00000000"
    };
    for (int t = 0; t < 2; t++)
        for (int y = 0; y < 8; y++) {
            u32 v = 0;
            for (int x = 0; x < 8; x++) {
                int c = k_rows[y][x] - '0';
                if (c == 2 && t == 1) c = 3;
                v |= (u32)c << (x * 4);
            }
            s_dot_gfx[t * 8 + y] = v;
        }
    gfx_queue_copy(OBJ_TILE(DOT_TILE), s_dot_gfx, sizeof s_dot_gfx);
    s_dot_pal = obj_pal_alloc(k_dot_pal);
}

static bool node_ok(int m)
{
    return g_maps[m].wx != 255 && g_maps[m].land_x != 255 && (g_visited & (1u << m));
}

static int node_move(int cur, int ddx, int ddy)
{
    int best = -1, bs = 0x7FFFFFFF;
    for (int m = 0; m < MAP_COUNT; m++) {
        if (m == cur || !node_ok(m)) continue;
        int rx = g_maps[m].wx - g_maps[cur].wx, ry = g_maps[m].wy - g_maps[cur].wy;
        int along = rx * ddx + ry * ddy;
        if (along <= 0) continue;
        int perp = ddx ? (ry < 0 ? -ry : ry) : (rx < 0 ? -rx : rx);
        int s = along + perp * 2;
        if (s < bs) { bs = s; best = m; }
    }
    return best < 0 ? cur : best;
}

static void map_panel(int sel)
{
    static const char k_lv[] = "RECOMMENDED LV";
    const MapDef *md = &g_maps[sel];
    cv_clear();
    cv_frame(6, 4, 228, 54);
    cv_text(16, 10, md->name, CV_GOLD, CV_SHADOW);
    char act[6] = { 'A', 'C', 'T', ' ', (char)('0' + md->act), 0 };
    cv_text(224 - cv_width(act), 10, act, CV_CYAN, CV_SHADOW);
    cv_text(16, 24, k_lv, CV_WHITE, CV_SHADOW);
    cv_num(16 + cv_width(k_lv) + 24, 24, md->lvl, CV_WHITE);
    cv_text(16, 40, "A: TRAVEL    B: BACK", CV_PALE, CV_SHADOW);
}

/* returns the chosen destination, or -1 for cancel */
static int world_map_screen(int here)
{
    fade_wait(16, 10, true);
    s_live = false;
    still_show(&still_worldmap);
    text_show(true);
    dots_build();
    int sel = node_ok(here) ? here : -1;
    if (sel < 0) for (int m = 0; m < MAP_COUNT; m++) if (node_ok(m)) { sel = m; break; }
    if (sel < 0) sel = here;            /* nothing discovered yet: cursor on the current map */
    map_panel(sel);
    gfx_fade_set(16, 0);
    gfx_flush();
    gfx_fade_to(0, 10, 0);

    int result = -2, t = 0;
    while (result == -2) {
        gfx_frame_begin();
        t++;
        int ns = sel;
        if (KEY_PRESSED(KEY_LEFT))  ns = node_move(sel, -1, 0);
        if (KEY_PRESSED(KEY_RIGHT)) ns = node_move(sel, 1, 0);
        if (KEY_PRESSED(KEY_UP))    ns = node_move(sel, 0, -1);
        if (KEY_PRESSED(KEY_DOWN))  ns = node_move(sel, 0, 1);
        if (ns != sel) { sel = ns; map_panel(sel); sfx_play(SFX_CURSOR); }
        if (KEY_PRESSED(KEY_B)) { sfx_play(SFX_CANCEL); result = -1; }
        if (KEY_PRESSED(KEY_A)) {
            if (sel == here) { sfx_play(SFX_CANCEL); result = -1; }
            else if (node_ok(sel)) { sfx_play(SFX_WARP); result = sel; }
            else sfx_play(SFX_CANCEL);
        }
        oam_begin();
        for (int m = 0; m < MAP_COUNT; m++) {
            if (g_maps[m].wx == 255 || (!node_ok(m) && m != here)) continue;
            oam_add(g_maps[m].wx - 4, g_maps[m].wy + 24 - 4, SPR_8x8, DOT_TILE + (m == here ? 1 : 0), s_dot_pal, 1, 0);
        }
        if (g_maps[sel].wx != 255) {
            int bob = (t >> 3) & 1;
            oam_add(g_maps[sel].wx - 8, g_maps[sel].wy + 24 - 22 + bob, SPR_16x16,
                    UI_TILE_CURSOR + ((t >> 4) & 1) * 4, PAL_OBJ_FX, 0, 0);
        }
        gfx_flush();
    }
    fade_wait(16, 10, false);
    cv_clear();
    text_show(false);
    return result;
}

/* shows the world map from the roam loop; travels if a destination was picked */
static void open_world_map(void)
{
    banner_off();
    int dest = world_map_screen(g_cur_map);
    if (dest >= 0) {
        world_enter(dest, g_maps[dest].start_x, g_maps[dest].start_y, DIR_UP, false);
    } else {
        map_restore();
        gfx_fade_set(16, 0);
        oam_begin(); actors_draw(); gfx_flush();
        s_live = true;
        fade_wait(0, 10, true);
    }
}

/* ------------------------------------------------------------------ battles */
/* one field battle against g_enemy_defs[e]; rewards and quest progress are applied on a win */
static const char *s_levelup;       /* set by a won battle, announced back in the roam loop */
static char s_loot[64];             /* "Got X!  +N SP" line for the last won battle */
static int s_loot_n;

static void loot_cat(const char *t)
{
    while (*t && s_loot_n < 62) s_loot[s_loot_n++] = *t++;
    s_loot[s_loot_n] = 0;
}
static void loot_num(int v)
{
    char d[6]; int n = 0;
    if (v <= 0) { loot_cat("0"); return; }
    while (v && n < 5) { d[n++] = (char)('0' + bios_mod(v, 10)); v = bios_div(v, 10); }
    char o[6]; for (int i = 0; i < n; i++) o[i] = d[n - 1 - i]; o[n] = 0;
    loot_cat(o);
}
static void loot_roll(int e)
{
    int id = inv_roll_drop(e);
    g_sp += (u32)inv_sp_for(e);
    if (id) {
        const ItemDef *d = inv_item(id);
        if (d) { if (s_loot_n) loot_cat("  "); loot_cat("Got "); loot_cat(d->name); loot_cat("!"); }
    }
    if (g_enemy_defs[e].exp >= 500) {
        int q = inv_boss_gear(story_level());
        if (q >= 0) { if (s_loot_n) loot_cat("  "); loot_cat("Got "); loot_cat(g_equip_defs[q].name); loot_cat("!"); }
    }
}
static bool run_battle(int e)
{
#ifdef DEBUG_LOSE
    e = DEBUG_LOSE;
#endif
    battle_set_party(story_party_mask());
    int lv0 = story_level();
    g_blevel = lv0;
    int e2 = -1, e3 = -1;
    if (g_enemy_defs[e].hp < 400 && rand_range(100) < 35) {   /* sometimes a second enemy joins */
        const MapDef *md = &g_maps[g_cur_map];
        e2 = md->enemies[rand_range(md->n_enemies)];
        if (g_enemy_defs[e2].hp >= 400) e2 = -1;
        if (e2 >= 0 && lv0 >= 6 && rand_range(100) < 30) {   /* ...and occasionally a third (a pack) */
            e3 = md->enemies[rand_range(md->n_enemies)];
            if (g_enemy_defs[e3].hp >= 400) e3 = -1;
        }
    }
    if (e3 >= 0) battle_begin_pack(e, e2, e3);
    else if (e2 >= 0) battle_begin_group(e, e2);
    else battle_begin_field(e);
#if defined(DEBUG_WORLD) && !defined(DEBUG_NOAUTO)
    battle_autopilot(true);
#else
    battle_autopilot(false);
#endif
    while (!battle_poll()) { gfx_frame_begin(); gfx_flush(); }
    bool won = battle_won();
    if (won) {
        g_gold += g_enemy_defs[e].gold;
        g_xp += g_enemy_defs[e].exp;
        story_on_kill(e, g_cur_map);
        inv_note_kill(e);
        aff_party_gain(story_party_mask(), g_enemy_defs[e].exp >= 500 ? 3 : 1);   /* fighting side by side */
        if (e2 >= 0) { g_gold += g_enemy_defs[e2].gold; g_xp += g_enemy_defs[e2].exp; story_on_kill(e2, g_cur_map); inv_note_kill(e2); }
        if (e3 >= 0) { g_gold += g_enemy_defs[e3].gold; g_xp += g_enemy_defs[e3].exp; story_on_kill(e3, g_cur_map); inv_note_kill(e3); }
        s_loot_n = 0; s_loot[0] = 0;
        int sp0 = (int)g_sp;
        loot_roll(e);
        if (e2 >= 0) loot_roll(e2);
        if (e3 >= 0) loot_roll(e3);
        { int t = s_loot_n; char keep[64]; for (int i = 0; i <= t; i++) keep[i] = s_loot[i];
          s_loot_n = 0; loot_cat("+"); loot_num((int)g_sp - sp0); loot_cat(" SP");
          if (t) { loot_cat("  "); loot_cat(keep); } }
        int lv1 = story_level();
        if (lv1 > lv0) {
            static char b[32];
            const char *p = "LEVEL UP!  Party Lv ";
            int n = 0;
            while (p[n]) { b[n] = p[n]; n++; }
            if (lv1 >= 10) b[n++] = (char)('0' + lv1 / 10);
            b[n++] = (char)('0' + lv1 % 10); b[n] = 0;
            s_levelup = b;
        }
    }
    return won;
}

/* ------------------------------------------------------------------ story: scenes, talk, quest banners */
static void scene_frame(void)
{
    gfx_frame_begin();
    script_update();
    actors_update();
    if (!script_in_still()) cam_update();       /* cam streaming would overwrite a still's BG1 */
    oam_begin();
    if (!script_in_still()) actors_draw();
    dlg_draw_oam();
    gfx_flush();
}

/* plays an in-world cutscene; false when it was cut short by a lost battle */
static bool run_scene(const Cmd *sc, int talker)
{
    banner_off();
    s_pl->walk_t = 0;
    s_talker = talker;
    s_scene_lost = false;
    bind_cast();
    script_run(sc);
    while (script_running()) scene_frame();
    dlg_close();
    text_show(false);
    s_talker = -1;
    if (s_scene_lost) { s_trig_cd = 900; return false; }
    trail_fill();
    return true;
}

static int world_game_hook(int cmd, int b, int c)
{
    switch (cmd) {
    case GC_BATTLE: {
        fade_wait(16, 14, true);
        int px = s_pl->x, py = s_pl->y, dir = s_pl->dir;
        const MapDef *md = &g_maps[g_cur_map];
        s_live = false;
        if (run_battle(b)) {
            s_quiet = true;
            setup_scene(g_cur_map, px, py, dir, false);
            s_quiet = false;
            return 0;
        }
        s_scene_lost = true;
        s_quiet = true;
        setup_scene(g_cur_map, md->start_x * 16 + 8, md->start_y * 16 + 15, DIR_UP, false);
        s_quiet = false;
        say("The party retreated to safety.");
        return 1;
    }
    case GC_MAPMUSIC: music_play(g_maps[g_cur_map].music); break;
    case GC_GOLD: g_gold += (u32)b; break;
    }
    return 0;
}

static void npc_say(const NpcDef *n, const char *text)
{
    say_as(n->ch == CH_NPC ? n->name : script_name(n->ch), script_portrait(n->ch), text);
}

static void npc_talk(int idx)
{
    static const char *const k_yn[2] = { "ACCEPT", "DECLINE" };
    const NpcDef *n = s_npc_def[idx];
    banner_off();
    s_pl->walk_t = 0;
    s_npc_act[idx]->dir = (u8)(s_pl->dir ^ 1);          /* look back at the player */

    if (n->turn != Q_NONE) {
        int q = n->turn, st = g_qstate[q];
        if ((st == QS_ACTIVE && g_quests[q].kind == QK_TALK) || st == QS_READY) {
            bool ok = true;
            if (n->scene) ok = run_scene(n->scene, idx); else npc_say(n, n->done);
            if (ok) story_complete(q);
            npcs_sync();
            party_sync();
            return;
        }
    }
    if (n->give != Q_NONE) {
        int q = n->give, st = g_qstate[q];
        if (st == QS_ACTIVE || st == QS_READY) { npc_say(n, n->active); return; }
        if (story_available(q)) {
            npc_say(n, n->offer);
            if (choose(g_quests[q].title, k_yn, 2) == 0) story_start(q);
            return;
        }
    }
    npc_say(n, n->hello);
}

/* a trigger scene plays once its quest is the active one and the player is inside its rect */
static bool triggers_check(int tx, int ty)
{
    for (int i = 0; i < g_trigger_count; i++) {
        const Trigger *t = &g_triggers[i];
        if (t->map != g_cur_map || g_qstate[t->quest] != QS_ACTIVE) continue;
        if (tx < t->x0 || tx > t->x1 || ty < t->y0 || ty > t->y1) continue;
        if (run_scene(t->scene, -1)) story_complete(t->quest);
        party_sync();
        return true;
    }
    return false;
}

static void quest_banner_poll(void)
{
    static const char *const k_lab[3] = { "NEW QUEST", "QUEST COMPLETE", "READY TO REPORT" };
    Notice nt;
    if (s_banner || !story_pop_notice(&nt)) return;
    cv_clear();
    cv_frame(24, 12, 192, 36);
    cv_text(34, 17, k_lab[nt.kind], nt.kind == 0 ? CV_GOLD : CV_CYAN, CV_SHADOW);
    if (nt.gold) {
        cv_num(196, 17, nt.gold, CV_WHITE);
        cv_text(198, 17, "G", CV_GOLD, CV_SHADOW);
    }
    cv_text(34, 31, nt.title, CV_WHITE, CV_SHADOW);
    text_show(true);
    sfx_play(nt.kind == 0 ? SFX_QUEST : nt.kind == 1 ? SFX_QUEST_DONE : SFX_BLIP);
    s_banner = 120;
}

static int wrap_len(const char *s, int maxw)
{
    int n = 0;
    while (s[n]) n++;
    if (cv_width(s) <= maxw) return n;
    int best = 0;
    for (int i = 1; i < n; i++) if (s[i] == ' ' && cv_width_n(s, i) <= maxw) best = i;
    return best ? best : n;
}

static void quest_page(const u8 *list, int n, int pg)
{
    cv_clear();
    cv_frame(4, 2, 232, 60);
    if (!n) {
        cv_text(16, 14, "NO ACTIVE QUESTS", CV_WHITE, CV_SHADOW);
        cv_text(16, 40, "B: BACK", CV_PALE, CV_SHADOW);
        return;
    }
    int q = list[pg];
    const QuestDef *d = &g_quests[q];
    const char *tag = d->main ? "MAIN" : "SIDE";
    cv_text(14, 6, d->title, CV_GOLD, CV_SHADOW);
    cv_text(226 - cv_width(tag), 6, tag, d->main ? CV_CYAN : CV_WHITE, CV_SHADOW);
    int len = wrap_len(d->obj, 206);
    cv_text_n(14, 19, d->obj, len, CV_WHITE, CV_SHADOW);
    const char *rest = d->obj + len;
    if (*rest == ' ') rest++;
    if (*rest) cv_text(14, 31, rest, CV_WHITE, CV_SHADOW);
    if (g_qstate[q] == QS_READY) {
        cv_text(14, 46, "REPORT TO THE CLIENT", CV_GOLD, CV_SHADOW);
    } else if (d->kind == QK_KILL) {
        cv_text(14, 46, "DEFEATED", CV_PALE, CV_SHADOW);
        cv_num(96, 46, g_qprog[q], CV_WHITE);
        cv_text(98, 46, "/", CV_PALE, CV_SHADOW);
        cv_num(112, 46, d->count, CV_WHITE);
    }
    /* Multi-digit page counter */
    char pgs[8];
    int pgn = pg + 1;
    int pgn_tens = pgn / 10;
    if (pgn_tens) pgs[0] = '0' + pgn_tens, pgs[1] = '0' + (pgn % 10);
    else pgs[0] = '0' + pgn, pgs[1] = 0;
    int pgs_len = pgn_tens ? 2 : 1;
    pgs[pgs_len++] = '/';
    int nn = n;
    int nn_tens = nn / 10;
    if (nn_tens) pgs[pgs_len++] = '0' + nn_tens, pgs[pgs_len++] = '0' + (nn % 10);
    else pgs[pgs_len++] = '0' + nn;
    pgs[pgs_len] = 0;
    cv_text(226 - cv_width(pgs), 46, pgs, CV_PALE, CV_SHADOW);
}

static void quest_log(void)
{
    u8 list[QMAX];
    int n = story_active_list(list), pg = 0;
    banner_off();
    s_pl->walk_t = 0;
    quest_page(list, n, pg);
    text_show(true);
    for (;;) {
        gfx_frame_begin();
        int np = pg;
        if (KEY_PRESSED(KEY_DOWN) || KEY_PRESSED(KEY_RIGHT)) np = pg + 1 < n ? pg + 1 : 0;
        if (KEY_PRESSED(KEY_UP) || KEY_PRESSED(KEY_LEFT)) np = pg > 0 ? pg - 1 : (n ? n - 1 : 0);
        if (np != pg) { pg = np; quest_page(list, n, pg); sfx_play(SFX_CURSOR); }
        if (KEY_PRESSED(KEY_B) || KEY_PRESSED(KEY_A)) { sfx_play(SFX_CANCEL); break; }
        frame_draw();
    }
    cv_clear();
    text_show(false);
}

/* ------------------------------------------------------------------ menus */
static void ng_plus_start(void)
{
    static const char *const yn[2] = { "YES", "NO" };
    if (choose("Begin a new journey with your current power?", yn, 2) == 1) return;

    /* Keep: items, equipment, gems, skills, training, gold, xp, collectibles, pickups, kills, options, ngp */
    u8 keep_ngp = g_ngp + 1;
    u32 keep_collected = g_collected;
    u32 keep_pickups0 = g_pickups[0];
    u32 keep_pickups1 = g_pickups[1];
    u8 keep_kills[ENEMY_COUNT];
    for (int i = 0; i < ENEMY_COUNT; i++) keep_kills[i] = g_kills[i];
    u8 keep_opt[OPT_COUNT];
    for (int i = 0; i < OPT_COUNT; i++) keep_opt[i] = g_opt[i];
    u32 keep_gold = g_gold;
    u32 keep_xp = g_xp;

    /* Reset story state */
    story_reset();  /* clears g_qstate, g_qprog, g_flags */
    inv_reset();    /* clears inventory, but we'll restore kept stuff */

    /* Restore kept data */
    g_ngp = keep_ngp;
    g_collected = keep_collected;
    g_pickups[0] = keep_pickups0;
    g_pickups[1] = keep_pickups1;
    for (int i = 0; i < ENEMY_COUNT; i++) g_kills[i] = keep_kills[i];
    for (int i = 0; i < OPT_COUNT; i++) g_opt[i] = keep_opt[i];
    g_gold = keep_gold;
    g_xp = keep_xp;

    /* Reset world position to Colony 9 Square */
    g_cur_map = MAP_SQUARE;
    g_cur_tx = 31; g_cur_ty = 33; g_cur_dir = DIR_UP;
    g_visited = 0;  /* rediscover landmarks */

    xsave_reset(XS_NGP);

    /* Re-apply options */
    opt_apply();

    /* Save immediately to lock in the NG+ state */
    SaveData d;
    d.checkpoint = CP_ROAM;
    d.map = g_cur_map; d.tx = g_cur_tx; d.ty = g_cur_ty; d.dir = g_cur_dir;
    d.visited = g_visited;
    d.flags = g_flags;
    d.gold = g_gold; d.xp = g_xp;
    story_pack(d.q);
    inv_pack(d.blob);
    xsave_pack(d.x);
    save_store(g_slot, &d);

    say("A new journey begins... with the power of the Monado!");
    sfx_play(SFX_MONADO);

    /* Re-enter the world at the new starting point */
    world_enter(g_cur_map, g_cur_tx, g_cur_ty, g_cur_dir, true);
}

static void landmark_menu(void)
{
    static const char *const k_items[3] = { "SAVE", "WORLD MAP", "CANCEL" };
    static const char *const k_town[5] = { "SAVE", "SHOP", "WORLD MAP", "NEW GAME+", "CANCEL" };
    banner_off();
    s_pl->walk_t = 0;
    bool epilogue_done = g_qstate[Q_M47_EPILOGUE] == QS_DONE;
    if (g_maps[g_cur_map].rate == 0) {   /* towns: shop + training */
        int n = epilogue_done ? 5 : 4;
        switch (choose("The landmark hums with ether.", k_town, n)) {
        case 0: { int s = fm_slots(true, g_slot); if (s >= 0) { g_slot = (u8)s; world_save(); sfx_play(SFX_SAVE); } } break;
        case 1: fm_shop(); break;
        case 2: open_world_map(); break;
        case 3: if (epilogue_done) { ng_plus_start(); } break;
        default: break;
        }
        return;
    }
    switch (choose("The landmark hums with ether.", k_items, 3)) {
    case 0: { int s = fm_slots(true, g_slot); if (s >= 0) { g_slot = (u8)s; world_save(); sfx_play(SFX_SAVE); } } break;
    case 1: open_world_map(); break;
    default: break;
    }
}

static void pause_menu(void)
{
    static const char *const k_items[17] = { "ITEMS", "EQUIP", "GEMS", "SKILLS", "QUESTS", "WORLD MAP", "STATUS", "COLLECTION", "BESTIARY", "OPTIONS", "SAVE", "PARTY", "AFFINITY", "SKILL TREE", "ARTS", "GEM CRAFT", "EXPLORE" };
    static int last;
    banner_off();
    s_pl->walk_t = 0;
    for (;;) {
        int r = fm_menu("PAUSE", k_items, 17, last);
        if (r < 0) break;
        last = r;
        switch (r) {
        case 0: fm_items(); continue;
        case 1: fm_equip(); continue;
        case 2: fm_gems(); continue;
        case 3: fm_skills(); continue;
        case 4: cv_clear(); text_show(false); quest_log(); break;
        case 5: cv_clear(); text_show(false); open_world_map(); break;
        case 6: fm_status(); continue;
        case 7: fm_collection(); continue;
        case 8: fm_bestiary(); continue;
        case 9: fm_options(); continue;
        case 10: cv_clear(); text_show(false); world_save(); sfx_play(SFX_SAVE); break;
        case 11: fm_party(); continue;
        case 12: fm_affinity(); continue;
        case 13: fm_skill_tree(); continue;
        case 14: fm_arts(); continue;
        case 15: fm_gem_craft(); continue;
        case 16: cv_clear(); text_show(false); explore_tracker_show(); break;
        }
        return;
    }
    cv_clear();
    text_show(false);
}

/* ------------------------------------------------------------------ roam */

static int s_last_tod = -1;

void world_roam(void)
{
    g_game_hook = world_game_hook;
    fm_init(frame_draw);
    fmp_init(frame_draw);
    for (;;) {
        gfx_frame_begin();
        const MapDef *md = &g_maps[g_cur_map];

        /* Tick world clock and check day/night transition */
        world_clock_tick();
        int tod = world_time_of_day();
        if (tod != s_last_tod) {
            s_last_tod = tod;
            map_tint(tod);
            /* Switch music if entering/leaving night */
            u8 music = (tod == 3 && g_map_music_night[g_cur_map]) ? g_map_music_night[g_cur_map] : md->music;
            music_play(music);
        }

        if (s_banner && --s_banner == 0) { cv_clear(); text_show(false); }
        quest_banner_poll();
        if (s_levelup) { sfx_play(SFX_LEVELUP); banner_off(); say(s_levelup); s_levelup = 0; }
        if (s_loot_n) { banner_off(); say(s_loot); s_loot_n = 0; }
        if (s_trig_cd > 0) s_trig_cd--;

        int dx = 0, dy = 0;
        if (KEY_DOWN_NOW(KEY_LEFT)) dx = -1; else if (KEY_DOWN_NOW(KEY_RIGHT)) dx = 1;
        if (KEY_DOWN_NOW(KEY_UP)) dy = -1; else if (KEY_DOWN_NOW(KEY_DOWN)) dy = 1;
        bool moved = false;
        if (dx || dy) {
            int sp = KEY_DOWN_NOW(KEY_B) ? 2 : 1;
            for (int i = 0; i < sp; i++) moved |= actor_step(s_pl, dx, dy);
        } else {
            s_pl->walk_t = 0;
        }
        if (moved) {
            s_head = (s_head + 1) % TRAIL;
            s_trail[s_head].x = s_pl->x; s_trail[s_head].y = s_pl->y; s_trail[s_head].dir = s_pl->dir;
        }
        followers_update(moved);

        int tx = s_pl->x >> 4, ty = s_pl->y >> 4;
        g_cur_tx = (u8)tx; g_cur_ty = (u8)ty; g_cur_dir = s_pl->dir;

        pickups_check(tx, ty);

        /* Explore: check for step-on interactables (warp pads) */
        if (moved) explore_step_on(tx, ty);

        /* warps */
        int ex = -1;
        for (int i = 0; i < md->nexits; i++) {
            const MapExit *e = &md->exits[i];
            if (tx >= e->x0 && tx <= e->x1 && ty >= e->y0 && ty <= e->y1) ex = i;
        }
        if (ex < 0) s_lock = false;
        else if (!s_lock) {
            const MapExit *e = &md->exits[ex];
            if (e->to_map == MAP_LAB || g_cur_map == MAP_LAB) sfx_play(SFX_DOOR);
            frame_draw();
            world_enter(e->to_map, e->to_x, e->to_y, e->to_dir, true);
            continue;
        }

        /* story scenes */
        if (s_trig_cd == 0 && triggers_check(tx, ty)) continue;

        /* talk / landmark / interactables / menus */
        int ni = -1;
        if (KEY_PRESSED(KEY_A)) ni = npc_index(actor_in_front(s_pl, 16));
        if (ni >= 0) {
            npc_talk(ni);
            continue;
        }
        if (KEY_PRESSED(KEY_A)) {
            /* landmark check first (adjacent to landmark) */
            if (md->land_x != 255 && abs_i(tx - md->land_x) <= 1 && abs_i(ty - md->land_y) <= 1) {
                landmark_menu();
            } else {
                /* check for interactable in front, then pickup */
                int ftx = tx, fty = ty;
                switch (s_pl->dir) {
                case DIR_UP:    fty--; break;
                case DIR_DOWN:  fty++; break;
                case DIR_LEFT:  ftx--; break;
                case DIR_RIGHT: ftx++; break;
                }
                explore_interact(ftx, fty);
                pickups_check(ftx, fty);
            }
            continue;
        } else if (KEY_PRESSED(KEY_START)) {
            pause_menu();
        }

        /* Update field enemies ONLY in the roam loop (not during scenes/dialogue) */
        field_enemies_update();

        frame_draw();
    }
}
