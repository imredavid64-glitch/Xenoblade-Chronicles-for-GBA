/* World / quest / time / exploration persistent state (extension save area, XS_WORLD_LEN bytes). */
#include "save.h"
#include "world.h"
#include "party.h"
#include "story.h"

#define XS_WORLD_LEN 224

/* offsets within the 224-byte world region
 *  0-3    clock u32
 *  4      weather u8
 *  5-6    weather_timer u16
 *  7      colony_state u8
 *  8-9    reputation u16
 * 10-13   unique_defeated u32
 * 14-18   board[5] u8
 * 19-20   board_day u16
 * 21-30   colony_donated[5] u16
 * 31-62   perm_bits[32] (256 bits)
 * 63-94   daily_bits[32] (256 bits)
 * 95-96   day_counter u16
 * 97-100  map_reward_bits u32
 * 101     board_accepted u8 (bit per slot)
 * 102     rep_rank_claimed u8
 * 103-106 scene_flags u32
 * 107-223 padding
 */
enum {
    XW_CLOCK         = 0,
    XW_WEATHER       = 4,
    XW_WEATHER_TIMER = 5,
    XW_COLONY_STATE  = 7,
    XW_REPUTATION    = 8,
    XW_UNIQ_DEFEATED = 10,
    XW_BOARD         = 14,
    XW_BOARD_DAY     = 19,
    XW_COL_DONATED   = 21,
    XW_PERM_BITS     = 31,
    XW_DAILY_BITS    = 63,
    XW_DAY_COUNTER   = 95,
    XW_MAP_REWARDS   = 97,
    XW_BOARD_ACCEPT  = 101,
    XW_REP_CLAIMED   = 102,
    XW_SCENE_FLAGS   = 103,
};

static u32 s_clock;
static u8 s_weather;
static u16 s_weather_timer;
static u8 s_colony_state;
static u16 s_reputation;
static u32 s_unique_defeated;
static u8 s_quest_board[5];
static u16 s_quest_board_day;
static u16 s_colony_donated[5];
static u32 s_perm_bits[8];     /* 256 bits for permanent interactables (chests, gates, levers, secrets, vistas) */
static u32 s_daily_bits[8];    /* 256 bits for daily interactables (dig, herb, fish) */
static u16 s_day_counter;
static u32 s_map_rewards;
static u8 s_board_accepted;
static u8 s_rep_rank_claimed;
static u32 s_scene_flags;

/* Weather transition table: weights for next weather given current */
static const u8 k_weather_trans[4][4] = {
    /* to: clear  rain  fog  storm */
    { 60,    25,   10,   5    }, /* from clear    */
    { 20,    50,   20,   10   }, /* from rain     */
    { 30,    15,   45,   10   }, /* from fog      */
    { 10,    20,   20,   50   }, /* from ether-storm */
};

void xs_world(u8 *x, int mode)
{
    switch (mode) {
    case XS_RESET:
        s_clock = 0;
        s_weather = 0;
        s_weather_timer = 3600;
        s_colony_state = 0;
        s_reputation = 0;
        s_unique_defeated = 0;
        for (int i = 0; i < 5; i++) s_quest_board[i] = Q_NONE;
        s_quest_board_day = 0xFFFF;
        for (int i = 0; i < 5; i++) s_colony_donated[i] = 0;
        for (int i = 0; i < 8; i++) { s_perm_bits[i] = 0; s_daily_bits[i] = 0; }
        s_day_counter = 0;
        s_map_rewards = 0;
        s_board_accepted = 0;
        s_rep_rank_claimed = 0;
        s_scene_flags = 0;
        break;

    case XS_NGP:
        s_clock = 0;
        s_weather = 0;
        s_weather_timer = 3600;
        for (int i = 0; i < 5; i++) s_quest_board[i] = Q_NONE;
        s_quest_board_day = 0xFFFF;
        for (int i = 0; i < 8; i++) { s_perm_bits[i] = 0; s_daily_bits[i] = 0; }
        s_day_counter = 0;
        s_map_rewards = 0;
        s_board_accepted = 0;
        /* keep: reputation, colony_state, colony_donated, unique_defeated, scene_flags */
        break;

    case XS_PACK: {
        int o = 0;
        x[o++] = (u8)s_clock; x[o++] = (u8)(s_clock >> 8); x[o++] = (u8)(s_clock >> 16); x[o++] = (u8)(s_clock >> 24);
        x[o++] = s_weather;
        x[o++] = (u8)s_weather_timer; x[o++] = (u8)(s_weather_timer >> 8);
        x[o++] = s_colony_state;
        x[o++] = (u8)s_reputation; x[o++] = (u8)(s_reputation >> 8);
        x[o++] = (u8)s_unique_defeated; x[o++] = (u8)(s_unique_defeated >> 8);
        x[o++] = (u8)(s_unique_defeated >> 16); x[o++] = (u8)(s_unique_defeated >> 24);
        for (int i = 0; i < 5; i++) x[o++] = s_quest_board[i];
        x[o++] = (u8)s_quest_board_day; x[o++] = (u8)(s_quest_board_day >> 8);
        for (int i = 0; i < 5; i++) { x[o++] = (u8)s_colony_donated[i]; x[o++] = (u8)(s_colony_donated[i] >> 8); }
        for (int i = 0; i < 8; i++) {
            x[o++] = (u8)s_perm_bits[i]; x[o++] = (u8)(s_perm_bits[i] >> 8);
            x[o++] = (u8)(s_perm_bits[i] >> 16); x[o++] = (u8)(s_perm_bits[i] >> 24);
        }
        for (int i = 0; i < 8; i++) {
            x[o++] = (u8)s_daily_bits[i]; x[o++] = (u8)(s_daily_bits[i] >> 8);
            x[o++] = (u8)(s_daily_bits[i] >> 16); x[o++] = (u8)(s_daily_bits[i] >> 24);
        }
        x[o++] = (u8)s_day_counter; x[o++] = (u8)(s_day_counter >> 8);
        x[o++] = (u8)s_map_rewards; x[o++] = (u8)(s_map_rewards >> 8);
        x[o++] = (u8)(s_map_rewards >> 16); x[o++] = (u8)(s_map_rewards >> 24);
        x[o++] = s_board_accepted;
        x[o++] = s_rep_rank_claimed;
        x[o++] = (u8)s_scene_flags; x[o++] = (u8)(s_scene_flags >> 8);
        x[o++] = (u8)(s_scene_flags >> 16); x[o++] = (u8)(s_scene_flags >> 24);
        while (o < XS_WORLD_LEN) x[o++] = 0;
        break;
    }
    case XS_UNPACK: {
        int o = 0;
        s_clock = x[o] | ((u32)x[o+1] << 8) | ((u32)x[o+2] << 16) | ((u32)x[o+3] << 24); o += 4;
        s_weather = x[o++];
        s_weather_timer = x[o] | ((u16)x[o+1] << 8); o += 2;
        s_colony_state = x[o++];
        s_reputation = x[o] | ((u16)x[o+1] << 8); o += 2;
        s_unique_defeated = x[o] | ((u32)x[o+1] << 8) | ((u32)x[o+2] << 16) | ((u32)x[o+3] << 24); o += 4;
        for (int i = 0; i < 5; i++) s_quest_board[i] = x[o++];
        s_quest_board_day = x[o] | ((u16)x[o+1] << 8); o += 2;
        for (int i = 0; i < 5; i++) { s_colony_donated[i] = x[o] | ((u16)x[o+1] << 8); o += 2; }
        for (int i = 0; i < 8; i++) { s_perm_bits[i] = x[o] | ((u32)x[o+1] << 8) | ((u32)x[o+2] << 16) | ((u32)x[o+3] << 24); o += 4; }
        for (int i = 0; i < 8; i++) { s_daily_bits[i] = x[o] | ((u32)x[o+1] << 8) | ((u32)x[o+2] << 16) | ((u32)x[o+3] << 24); o += 4; }
        s_day_counter = x[o] | ((u16)x[o+1] << 8); o += 2;
        s_map_rewards = x[o] | ((u32)x[o+1] << 8) | ((u32)x[o+2] << 16) | ((u32)x[o+3] << 24); o += 4;
        s_board_accepted = x[o++];
        s_rep_rank_claimed = x[o++];
        s_scene_flags = x[o] | ((u32)x[o+1] << 8) | ((u32)x[o+2] << 16) | ((u32)x[o+3] << 24); o += 4;
        break;
    }
    }
}

/* ---- Public API --------------------------------------------------------------- */

int world_time_of_day(void)
{
    /* segment 0..15: 0-1 dawn, 2-8 day, 9-10 dusk, 11-15 night (cycle = 65536 frames ~ 18 min) */
    u32 t = (s_clock >> 12) & 15;
    if (t < 2) return 0;
    if (t < 9) return 1;
    if (t < 11) return 2;
    return 3;
}

int world_weather(void)
{
    return s_weather;
}

u32 world_clock(void)
{
    return s_clock;
}

void world_clock_tick(void)
{
    s_clock++;

    /* Weather timer */
    if (s_weather_timer > 0) s_weather_timer--;
    if (s_weather_timer == 0) {
        int w = s_weather;
        int r = rand_range(100);
        int acc = 0, next = 0;
        for (int i = 0; i < 4; i++) {
            acc += k_weather_trans[w][i];
            if (r < acc) { next = i; break; }
        }
        s_weather = (u8)next;
        s_weather_timer = 3600 + rand_range(7200); /* 1-3 minutes */
    }

    /* Daily reset: day changes when upper 16 bits of clock increment */
    u16 day = (u16)(s_clock >> 16);
    if (day != s_day_counter) {
        s_day_counter = day;
        for (int i = 0; i < 8; i++) s_daily_bits[i] = 0;
        /* Refresh quest board */
        s_quest_board_day = day;
        for (int i = 0; i < 5; i++) s_quest_board[i] = Q_NONE;
        s_board_accepted = 0;
    }
}

bool world_perm_get(int bit)
{
    if (bit < 0 || bit >= 256) return false;
    return (s_perm_bits[bit >> 5] >> (bit & 31)) & 1;
}

void world_perm_set(int bit)
{
    if (bit >= 0 && bit < 256) s_perm_bits[bit >> 5] |= 1u << (bit & 31);
}

bool world_daily_get(int bit)
{
    if (bit < 0 || bit >= 256) return false;
    return (s_daily_bits[bit >> 5] >> (bit & 31)) & 1;
}

void world_daily_set(int bit)
{
    if (bit >= 0 && bit < 256) s_daily_bits[bit >> 5] |= 1u << (bit & 31);
}

u16 world_reputation(void) { return s_reputation; }
void world_reputation_add(int n) {
    if (s_reputation + n > 65535) s_reputation = 65535;
    else s_reputation += (u16)n;
}

u8 world_colony_state(void) { return s_colony_state; }
void world_colony_advance(void) { if (s_colony_state < 5) s_colony_state++; }
u16 world_colony_donated(int stage) { return (stage >= 0 && stage < 5) ? s_colony_donated[stage] : 0; }
void world_colony_donate(int stage, int amount) {
    if (stage >= 0 && stage < 5) {
        if (s_colony_donated[stage] + amount > 65535) s_colony_donated[stage] = 65535;
        else s_colony_donated[stage] += (u16)amount;
    }
}

bool world_unique_defeated(int idx) { return idx < 32 && ((s_unique_defeated >> idx) & 1); }
void world_unique_defeat(int idx) { if (idx < 32) s_unique_defeated |= 1u << idx; }

u8 world_quest_board_slot(int i) { return (i >= 0 && i < 5) ? s_quest_board[i] : Q_NONE; }
void world_quest_board_set(int i, u8 q) { if (i >= 0 && i < 5) s_quest_board[i] = q; }
u16 world_quest_board_day(void) { return s_quest_board_day; }
bool world_quest_board_accepted(int i) { return i >= 0 && i < 5 && ((s_board_accepted >> i) & 1); }
void world_quest_board_accept(int i) { if (i >= 0 && i < 5) s_board_accepted |= 1u << i; }

bool world_rep_rank_claimed(int rank) { return rank >= 0 && rank < 8 && ((s_rep_rank_claimed >> rank) & 1); }
void world_rep_rank_claim(int rank) { if (rank >= 0 && rank < 8) s_rep_rank_claimed |= 1u << rank; }

bool world_scene_flag(int bit) { return bit >= 0 && bit < 32 && ((s_scene_flags >> bit) & 1); }
void world_scene_flag_set(int bit) { if (bit >= 0 && bit < 32) s_scene_flags |= 1u << bit; }

u16 world_day(void) { return s_day_counter; }
u32 world_map_rewards(void) { return s_map_rewards; }
void world_map_reward_set(int bit) { if (bit >= 0 && bit < 32) s_map_rewards |= 1u << bit; }
bool world_map_reward_get(int bit) { return bit >= 0 && bit < 32 && ((s_map_rewards >> bit) & 1); }

/* Time skip (used at landmarks for rest) */
void world_time_set_phase(int phase)
{
    /* phase: 0=dawn, 1=day, 2=dusk, 3=night */
    u32 base = s_clock & ~0xFFFF;
    static const u16 k_seg[4] = { 0x1000, 0x4000, 0xA000, 0xC000 };
    s_clock = base | k_seg[phase & 3];
}