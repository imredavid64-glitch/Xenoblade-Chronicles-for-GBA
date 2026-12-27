#include "script.h"
#include "map.h"
#include "text.h"
#include "audio.h"
#include "chars.h"
#include "env.h"

u32 g_flags;
int (*g_game_hook)(int cmd, int b, int c);

static Actor *s_cast[A_COUNT];
static const Cmd *s_pc;
static bool s_running;
static bool s_still;
static int s_speed = 6;
static int s_wait;
static enum { B_NONE, B_FRAMES, B_SAY, B_MOVE_ONE, B_MOVE_ALL, B_FADE, B_PAN, B_CALL, B_MUSIC } s_block;
static Actor *s_block_actor;
static bool (*s_call)(void);
static bool s_caption_up;

static const SpriteSheet *const k_sheets[SH_COUNT] = {
    &spr_shulk, &spr_reyn, &spr_fiora, &spr_dunban, &spr_dickson, &spr_npc_a, &spr_npc_b, &spr_npc_c, &spr_npc_d,
    &spr_melia, &spr_sharla, &spr_egil,
    &spr_e_m71, &spr_e_m71_elite, &spr_e_faced,
};
static const Portrait *const k_por[CH_COUNT] = {
    0, &por_shulk, &por_reyn, &por_fiora, &por_dunban, &por_dickson, &por_npc, &por_melia, &por_sharla, &por_egil, &por_zanza, &por_npc, &por_npc,
};
static const char *const k_name[CH_COUNT] = { 0, "Shulk", "Reyn", "Fiora", "Dunban", "Dickson", "", "Melia", "Sharla", "Egil", "Zanza", "Tess", "Pip" };

const SpriteSheet *script_sheet(int sh) { return k_sheets[sh]; }
const Portrait *script_portrait(int who) { return k_por[who]; }
const char *script_name(int who) { return k_name[who]; }
Actor *script_actor(int slot) { return s_cast[slot]; }
void script_set_actor(int slot, Actor *a) { s_cast[slot] = a; }
void script_clear_actors(void) { for (int i = 0; i < A_COUNT; i++) s_cast[i] = 0; }
bool script_running(void) { return s_running; }
bool script_in_still(void) { return s_still; }

void script_scene_reset(void)
{
    pool_reset();
    obj_reset();
    actors_reset();
    script_clear_actors();
    dlg_reset();
    s_still = false;
}

void script_abort(void) { s_running = false; s_block = B_NONE; }

void script_run(const Cmd *c)
{
    s_pc = c;
    s_running = true;
    s_block = B_NONE;
    s_wait = 0;
}

static void caption_clear(void)
{
    if (!s_caption_up) return;
    s_caption_up = false;
    cv_clear();
}

static bool block_done(void)
{
    switch (s_block) {
    case B_NONE: return true;
    case B_FRAMES: return --s_wait <= 0;
    case B_SAY:
        dlg_update();
        return !dlg_busy();
    case B_MOVE_ONE: return !s_block_actor || !actor_busy(s_block_actor);
    case B_MOVE_ALL: return !actors_any_moving();
    case B_FADE: return !gfx_fading();
    case B_PAN: return !cam_panning();
    case B_CALL: return s_call();
    case B_MUSIC: return music_finished();
    }
    return true;
}

static void spawn(const Cmd *c)
{
    int slot = c->a;
    Actor *a = actor_spawn(k_sheets[c->b], c->c, c->d, (int)(u32)(uintptr_t)c->p);
    if (a && a->prop) { a->anim_idle = 1; }
    s_cast[slot] = a;
}

static void exec(const Cmd *c)
{
    Actor *a = (c->op >= OP_PLACE && c->op <= OP_MOVEW) || c->op == OP_EMOTE || c->op == OP_SHADOW || c->op == OP_ANIM ||
               c->op == OP_CAMFOLLOW ? s_cast[c->a] : 0;
    switch (c->op) {
    case OP_END: s_running = false; break;
    case OP_SAY:
        dlg_say(k_name[c->a], k_por[c->a], c->b, c->s);
        s_block = B_SAY;
        break;
    case OP_SAYN:
        dlg_say((const char *)c->p, k_por[c->a], c->b, c->s);
        s_block = B_SAY;
        break;
    case OP_WAIT: s_wait = c->b; s_block = B_FRAMES; break;
    case OP_MAP:
        script_scene_reset();
        map_load((const TileMap *)c->p);
        break;
    case OP_SPAWN: spawn(c); break;
    case OP_PLACE: if (a) actor_place_tile(a, c->b, c->c); break;
    case OP_REMOVE: if (a) { actor_remove(a); s_cast[c->a] = 0; } break;
    case OP_FACE: if (a) a->dir = (u8)c->b; break;
    case OP_POSE: if (a) a->pose = (u8)c->b; break;
    case OP_VIS: if (a) a->visible = (u8)c->b; break;
    case OP_SHADOW: if (a) a->shadow = (u8)c->b; break;
    case OP_ANIM: if (a) a->anim_idle = (u8)c->b; break;
    case OP_MOVE:
        if (a) actor_goto_tile(a, c->b, c->c, s_speed, c->d == 0);
        break;
    case OP_MOVEW:
        if (a) { actor_goto_tile(a, c->b, c->c, s_speed, c->d == 0); s_block = B_MOVE_ONE; s_block_actor = a; }
        break;
    case OP_WAITMOVE: s_block = B_MOVE_ALL; break;
    case OP_SPEED: s_speed = c->b; break;
    case OP_CAMSNAP: cam_snap_to(c->b * 16 + 8, c->c * 16 + 8); break;
    case OP_CAMTO:
        cam_pan_to(c->b * 16 + 8, c->c * 16 + 8, c->d);
        if (c->d > 0) s_block = B_PAN;
        break;
    case OP_CAMFOLLOW: cam_follow(a); break;
    case OP_FADE:
        gfx_fade_to(c->b, c->c, c->d);
        if (c->c > 0) s_block = B_FADE;
        break;
    case OP_FLASH:
        gfx_fade_set(16, 1);
        gfx_fade_to(0, c->b, 1);
        s_block = B_FADE;
        break;
    case OP_MUSIC: music_play(c->b); break;
    case OP_MFADE: music_fade(c->b); break;
    case OP_SFX: sfx_play(c->b); break;
    case OP_STILL:
        still_show((const Still *)c->p);
        s_still = true;
        break;
    case OP_STILLOFF:
        s_still = false;
        map_restore();
        break;
    case OP_HIDEMAP: map_hide(); break;
    case OP_SHAKE: gfx_shake(c->b, c->c); break;
    case OP_EMOTE: if (a) actor_emote(a, c->b); break;
    case OP_CAPTION: {
        cv_clear();
        int w = cv_width(c->s);
        int x = (CV_W - w) >> 1;
        cv_text(x, 24, c->s, CV_NAME, CV_SHADOW);
        text_show(true);
        s_caption_up = true;
        s_wait = c->b;
        s_block = B_FRAMES;
        break;
    }
    case OP_CALL:
        s_call = (bool (*)(void))c->p;
        s_block = B_CALL;
        break;
    case OP_SETFLAG: FLAG_SET(c->a); break;
    case OP_SKIPIF: if (FLAG_GET(c->a)) s_pc += c->b; break;
    case OP_PALALT: map_set_alt_palette(c->b != 0); break;
    case OP_WAITMUSIC: s_block = B_MUSIC; break;
    case OP_GAME: if (g_game_hook && g_game_hook(c->a, c->b, c->c)) s_running = false; break;
    }
}

bool script_update(void)
{
    if (!s_running) return false;
    if (s_block != B_NONE) {
        if (!block_done()) return true;
        if (s_block == B_FRAMES) caption_clear();
        s_block = B_NONE;
    }
    for (int guard = 0; guard < 64 && s_running && s_block == B_NONE; guard++) {
        const Cmd *c = s_pc++;
        if (c->op != OP_SAY && c->op != OP_SAYN && dlg_is_open()) dlg_close();
        exec(c);
    }
    return s_running;
}
