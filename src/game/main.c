#include "gfx.h"
#include "text.h"
#include "audio.h"
#include "map.h"
#include "actor.h"
#include "script.h"
#include "chars.h"
#include "env.h"
#include "marks.h"
#include "battle.h"
#include "save.h"
#include "world.h"
#include "story.h"
#include "inv.h"
#include "fieldmenu.h"

static const Cmd *s_current_script = 0;
static u8 s_checkpoint = CP_TITLE;

#define FLAG_ATTACK_TRIGGERED  0
#define FLAG_MONADO_AWAKENED   1
#define FLAG_BATTLE_DONE       2
#define FLAG_WAVE2_DONE        3

/* ---- script scenes ---------------------------------------------------- */
static const Cmd script_title[] = {
    S_FADEINW(16), S_WAIT(30), S_CAPTION("Press Start", 60),
    S_END()
};

static const Cmd script_intro[] = {
    S_MUSIC(MUS_INTRO),
    S_STILL(&still_titans), S_FADEIN(24), S_WAIT(120),
    S_SAY(CH_SHULK, 0, "This world... Bionis and Mechonis..."),
    S_SAY(CH_SHULK, 2, "Two colossal titans, locked in battle."),
    S_SAY(CH_SHULK, 2, "They fought until the very last moment..."),
    S_SAY(CH_SHULK, 0, "...and then, as one, they both stood still."),
    S_SAY(CH_SHULK, 0, "The Bionis became the land we live on."),
    S_SAY(CH_SHULK, 2, "The Mechonis became the home of the Mechon."),
    S_SAY(CH_SHULK, 0, "Colony 9 sits on the Bionis' leg, and we are safe."),
    S_SAY(CH_SHULK, 2, "Or so everyone says. Then the Mechon came."),
    S_SAY(CH_SHULK, 3, "Only one blade ever hurt them. The Monado."),
    S_SAY(CH_SHULK, 0, "My name is Shulk. I study that sword."),
    S_SAY(CH_SHULK, 2, "Today is the day I understand it. I can feel it."),
    S_STILLOFF(), S_FADEOUT(16), S_WAIT(16), S_MUSIC(MUS_COLONY9),
    S_MAP(&map_lab), S_CAMSNAP(LAB_START_X, LAB_START_Y),
    S_SPAWN(A_SHULK, SH_SHULK, LAB_START_X, LAB_START_Y, DIR_DOWN),
    S_SPAWN(A_REYN, SH_REYN, LAB_REYN_X, LAB_REYN_Y, DIR_UP),
    S_SPAWN(A_FIORA, SH_FIORA, LAB_FIORA_X, LAB_FIORA_Y, DIR_LEFT),
    S_CAMFOLLOW(A_SHULK), S_FADEIN(16),
    S_END()
};

static const Cmd script_lab[] = {
    S_SFX(SFX_DOOR),
    S_SAY(CH_REYN, 0, "Hey, Shulk! The data from the Monado..."),
    S_SAY(CH_REYN, 1, "It's off the charts again!"),
    S_SAY(CH_SHULK, 0, "The ether readings... They're resonating."),
    S_SAY(CH_FIORA, 1, "Shulk, don't overdo it. Dad'll worry."),
    S_SAY(CH_SHULK, 2, "Just a little more. If I can understand..."),
    S_SAY(CH_REYN, 0, "Alright, alright. But lunch is on you!"),
    S_SAY(CH_SHULK, 0, "The Monado reacts to ether, not to a hand."),
    S_SAY(CH_REYN, 1, "In plain words, Shulk! Plain words!"),
    S_SAY(CH_SHULK, 1, "It was made for something. Not for a museum."),
    S_SAY(CH_FIORA, 2, "Dunban fought with it, once. Do you remember?"),
    S_SAY(CH_SHULK, 3, "Before his arm. Before the battle at Sword Valley."),
    S_SAY(CH_REYN, 2, "We won that day. The Mechon ran. Not for long."),
    S_SAY(CH_FIORA, 0, "I made sandwiches. Come on."),
    S_MOVEW(A_SHULK, LAB_EXIT_X, LAB_EXIT_Y),
    S_WAITMOVE(),
    S_FADEOUT(16), S_WAIT(16),
    S_MAP(&map_square), S_CAMSNAP(SQ_FROM_LAB_X, SQ_FROM_LAB_Y),
    S_SPAWN(A_SHULK, SH_SHULK, SQ_FROM_LAB_X, SQ_FROM_LAB_Y, DIR_RIGHT),
    S_SPAWN(A_REYN, SH_REYN, SQ_FROM_LAB_X + 1, SQ_FROM_LAB_Y + 1, DIR_RIGHT),
    S_SPAWN(A_FIORA, SH_FIORA, SQ_FROM_LAB_X + 1, SQ_FROM_LAB_Y - 1, DIR_RIGHT),
    S_CAMFOLLOW(A_SHULK), S_FADEIN(16),
    S_END()
};

static const Cmd script_square[] = {
    S_SPAWN(A_N1, SH_NPC_A, SQ_NPC1_X, SQ_NPC1_Y, DIR_UP),
    S_SPAWN(A_N2, SH_NPC_B, SQ_NPC2_X, SQ_NPC2_Y, DIR_RIGHT),
    S_SPAWN(A_N3, SH_NPC_C, SQ_NPC3_X, SQ_NPC3_Y, DIR_LEFT),
    S_SPAWN(A_N4, SH_NPC_D, SQ_NPC4_X, SQ_NPC4_Y, DIR_DOWN),
    S_SAY(CH_NPC, 0, "Morning! Fine day for the market."),
    S_SAY(CH_SHULK, 0, "Good morning. Unusual to see you up early."),
    S_SAY(CH_NPC, 1, "Got to set up the stall before the rush."),
    S_SAY(CH_REYN, 0, "Smells like fried Sylo fruit!"),
    S_SAY(CH_FIORA, 1, "Reyn, you just ate breakfast."),
    S_MOVEW(A_SHULK, SQ_CENTER_X, SQ_CENTER_Y),
    S_WAITMOVE(),
    S_SAY(CH_SHULK, 0, "This view... The Bionis shoulder stretches forever."),
    S_SAY(CH_REYN, 1, "One day we'll see the whole world."),
    S_SAY(CH_FIORA, 1, "The Bionis is so big. Is there an end to it?"),
    S_SAY(CH_SHULK, 1, "Hands first, then shoulders, then the head."),
    S_SAY(CH_REYN, 0, "I'll punch my way across every inch of it!"),
    S_SAY(CH_FIORA, 0, "Together. All three of us."),
    S_SFX(SFX_AFFINITY),
    S_MOVEW(A_SHULK, SQ_GATE_X, SQ_GATE_Y),
    S_WAITMOVE(),
    S_SAY(CH_NPC, 2, "Hey! The colony gate's locked."),
    S_SAY(CH_NPC, 2, "Military orders. Something about 'movement'."),
    S_SAY(CH_REYN, 2, "Movement? Mechon movement??"),
    S_SAY(CH_SHULK, 2, "The ether... It's spiking. Something's coming."),
    S_SETFLAG(FLAG_ATTACK_TRIGGERED),
    S_END()
};

static const Cmd script_attack[] = {
    S_MUSIC(MUS_NONE), S_SFX(SFX_ALARM), S_SHAKE(4, 30),
    S_CAPTION("MECHON ATTACK!", 60),
    S_STILL(&still_attack), S_FADEIN(16), S_MUSIC(MUS_TENSION), S_SFX(SFX_EXPLODE), S_WAIT(90),
    S_SAY(CH_NPC, 3, "Mechon! The Mechon are in the colony!"),
    S_SAY(CH_NPC, 3, "Run! Get to the shelters!"),
    S_SAY(CH_SHULK, 3, "Fiora! The mobile artillery—she's still out there!"),
    S_SAY(CH_REYN, 2, "We have to go! Now!"),
    S_STILLOFF(), S_FADEOUT(16), S_WAIT(16),
    S_MAP(&map_square), S_CAMSNAP(SQ_CAM_ATTACK_X, SQ_CAM_ATTACK_Y),
    S_SPAWN(A_SHULK, SH_SHULK, SQ_CAM_ATTACK_X - 2, SQ_CAM_ATTACK_Y, DIR_UP),
    S_SPAWN(A_REYN, SH_REYN, SQ_CAM_ATTACK_X, SQ_CAM_ATTACK_Y + 1, DIR_UP),
    S_SPAWN(A_M1, SH_M71, SQ_MECHON1_X, SQ_MECHON1_Y, DIR_DOWN),
    S_SPAWN(A_M2, SH_M71, SQ_MECHON2_X, SQ_MECHON2_Y, DIR_DOWN),
    S_SPAWN(A_M3, SH_M71, SQ_MECHON3_X, SQ_MECHON3_Y, DIR_DOWN),
    S_CAMFOLLOW(A_SHULK), S_FADEIN(16),
    S_SAY(CH_SHULK, 2, "Reyn, get everyone to shelter!"),
    S_SAY(CH_REYN, 2, "What about you?!"),
    S_SAY(CH_SHULK, 2, "I'm going after Fiora!"),
    S_MOVEW(A_SHULK, SQ_FIORA_X, SQ_FIORA_Y),
    S_WAITMOVE(),
    S_MUSIC(MUS_VISION), S_STILL(&still_vision), S_FADEIN(16),
    S_SFX(SFX_FLASH), S_SFX(SFX_VISION), S_WAIT(60),
    S_SAY(CH_SHULK, 3, "I see... Fiora! She's fighting a Faced Mechon!"),
    S_SAY(CH_SHULK, 3, "The Monado... It shows me the future!"),
    S_SFX(SFX_MONADO), S_SETFLAG(FLAG_MONADO_AWAKENED),
    S_STILLOFF(), S_FADEOUT(16), S_WAIT(16),
    S_END()
};

static const Cmd script_aftermath[] = {
    S_STILL(&still_aftermath), S_FADEIN(24),
    S_MUSIC(MUS_SAD), S_WAIT(80),
    S_SAY(CH_SHULK, 3, "Fiora... I was too late."),
    S_SAY(CH_REYN, 3, "We did everything we could."),
    S_SAY(CH_DUNBAN, 2, "The Monado chose you, Shulk."),
    S_SAY(CH_DUNBAN, 0, "Now you must decide what to do with that power."),
    S_SAY(CH_SHULK, 3, "The Monado showed me this. I saw it. And I..."),
    S_SAY(CH_DUNBAN, 2, "You saw it, and you acted. That is all it asks."),
    S_SAY(CH_REYN, 3, "Fiora would've kicked our butts for moping."),
    S_SAY(CH_SHULK, 2, "The Mechon came from the Mechonis. I'll find them."),
    S_SAY(CH_DUNBAN, 0, "Then you are not going alone."),
    S_SETFLAG(FLAG_BATTLE_DONE),
    S_END()
};

/* ---- save / load ------------------------------------------------------ */
static void checkpoint_save(void)
{
    SaveData d;
    d.checkpoint = s_checkpoint;
    d.map = g_cur_map; d.tx = g_cur_tx; d.ty = g_cur_ty; d.dir = g_cur_dir;
    d.visited = g_visited;
    d.flags = g_flags;
    d.gold = g_gold; d.xp = g_xp;
    story_pack(d.q);
    inv_pack(d.blob);
    xsave_pack(d.x);
    save_store(g_slot, &d);
}

/* ---- main loop -------------------------------------------------------- */
static void gfx_full_init(void)
{
    gfx_init();
    text_init(); text_show(false);
    ui_init();
    audio_init();
}

static SaveData s_save;
static bool s_resume;

static bool title_continue(void)
{
    static const char *const k_items[2] = { "CONTINUE", "NEW GAME" };
    int r;
    int slot = fm_title_slots();
    if (slot < 0) return false;
    g_slot = (u8)slot;
    if (!save_load(g_slot, &s_save)) return false;
    dlg_choice_begin("A saved journey was found.", k_items, 2);
    do { gfx_frame_begin(); r = dlg_choice_update(); oam_begin(); dlg_draw_oam(); gfx_flush(); } while (r == -1);
    dlg_close();
    return r != 1;
}

static void title_screen(void)
{
    s_checkpoint = CP_TITLE;
    gfx_full_init();
    still_show(&still_title);
    text_show(true); cv_clear();
    gfx_fade_set(16, 1); gfx_fade_to(0, 32, 1);
    music_play(MUS_TITLE);
    script_run(script_title);
    while (script_running()) {
        gfx_frame_begin();
        script_update();
        gfx_flush();
    }
    s_resume = title_continue();
    text_show(false);
    still_hide();
    music_fade(16);
}

static void free_roam(const Cmd *script, u8 checkpoint)
{
    s_checkpoint = checkpoint;
    if (checkpoint == CP_LAB || checkpoint == CP_SQUARE) music_play(MUS_COLONY9);
    s_current_script = script;
    script_run(script);
    while (script_running()) {
        gfx_frame_begin();
        script_update();
        actors_update();
        if (!script_in_still()) cam_update();   /* cam streaming would overwrite the still's BG1 */
        oam_begin();
        if (!script_in_still()) actors_draw();
        dlg_draw_oam();
        gfx_flush();
        if (KEY_PRESSED(KEY_START)) {
            checkpoint_save();
        }
    }
}

static void battle_scene(void)
{
    s_checkpoint = CP_BATTLE;
    battle_set_party(3);
    battle_begin(ENC_M71_PAIR);
    battle_autopilot(false);
    while (!battle_poll()) {
        gfx_frame_begin();
        gfx_flush();
    }
    if (battle_won()) {
        FLAG_SET(FLAG_WAVE2_DONE);
    } else {
        FLAG_CLR(FLAG_WAVE2_DONE);
    }
}

int main(void)
{
    /* Hardware init done by crt0 (IWRAM stack, BIOS handoff) */
    irq_init();  /* enable VBlank + Timer0 + DMA + keypad */

#ifdef DEBUG_BATTLE
    gfx_full_init();
    for (;;) {
#ifdef DEBUG_BATTLE_AUTO
        battle_autopilot(true);
#endif
        battle_set_party(DEBUG_PARTY);
#ifdef DEBUG_PACK
        battle_begin_pack(DEBUG_BATTLE, DEBUG_BATTLE, DEBUG_PACK);
#else
        battle_begin_field(DEBUG_BATTLE);
#endif
        while (!battle_poll()) { gfx_frame_begin(); gfx_flush(); }
    }
#endif
#ifdef DEBUG_EXITS
    gfx_full_init();
    world_reset_state();
    for (int m = 0; m < MAP_COUNT; m++)
        for (int i = 0; i < g_maps[m].nexits; i++) {
            const MapExit *e = &g_maps[m].exits[i];
            world_enter(e->to_map, e->to_x, e->to_y, e->to_dir, false);
            for (int f = 0; f < 60; f++) { gfx_frame_begin(); gfx_flush(); }
        }
    for (;;) { gfx_frame_begin(); gfx_flush(); }
#endif
    /* Power-on: title screen; a valid save offers CONTINUE */
    title_screen();
    world_reset_state();
    if (s_resume) {
        s_checkpoint = s_save.checkpoint;
        g_flags = s_save.flags;
        g_visited = s_save.visited;
        g_cur_map = s_save.map; g_cur_tx = s_save.tx; g_cur_ty = s_save.ty; g_cur_dir = s_save.dir;
        story_unpack(s_save.q);
        g_gold = s_save.gold; g_xp = s_save.xp;
        inv_unpack(s_save.blob);
        xsave_unpack(s_save.x);
    } else {
        s_checkpoint = CP_INTRO;
        g_flags = 0;
        inv_start_kit();
        xsave_reset(XS_RESET);
    }
    opt_apply();  /* ensure options take effect on every boot */

#ifdef DEBUG_WORLD
    s_checkpoint = CP_ROAM;
    if (!s_resume) story_begin();
#ifdef DEBUG_QUEST
    /* jump straight to a quest: finish every main quest before it, then stand in its map */
    if (!s_resume) {
        for (int q = 0; q < DEBUG_QUEST; q++)
            if (g_quests[q].main) { g_qstate[q] = QS_DONE; g_gold += g_quests[q].gold; }
        story_begin();
        g_visited = 0x1FFFFF;
        int m = g_quests[DEBUG_QUEST].map;
        for (int i = 0; i < g_trigger_count; i++) if (g_triggers[i].quest == DEBUG_QUEST) m = g_triggers[i].map;
        if (m == ANY) m = MAP_SQUARE;
#ifdef DEBUG_MAP
        m = DEBUG_MAP;
#endif
        g_cur_map = m; g_cur_tx = g_maps[m].start_x; g_cur_ty = g_maps[m].start_y; g_cur_dir = DIR_DOWN;
#ifdef DEBUG_QACTIVE
        g_qstate[DEBUG_QACTIVE] = QS_ACTIVE;
#endif
#ifdef DEBUG_TRADE
        inv_add(COL_FLOWER_1, 3); inv_add(ITEM_SCRAP_METAL, 10); inv_add(GIFT_ENERGY_DRINK, 3); world_reputation_add(250);
#endif
#ifdef DEBUG_TX
        g_cur_tx = DEBUG_TX; g_cur_ty = DEBUG_TY; g_cur_dir = DEBUG_DIR;
#endif
    }
#endif
#endif

    /* Intro -> Lab -> Square -> Attack -> Battle -> Aftermath -> free roam */
    if (s_checkpoint <= CP_INTRO) { free_roam(script_intro, CP_INTRO); s_checkpoint = CP_LAB; checkpoint_save(); }
    if (s_checkpoint <= CP_LAB) { free_roam(script_lab, CP_LAB); s_checkpoint = CP_SQUARE; checkpoint_save(); }
    if (s_checkpoint <= CP_SQUARE) { free_roam(script_square, CP_SQUARE); s_checkpoint = CP_ATTACK; checkpoint_save(); }
    if (s_checkpoint <= CP_ATTACK) { free_roam(script_attack, CP_ATTACK); s_checkpoint = CP_BATTLE; checkpoint_save(); }
    if (s_checkpoint <= CP_BATTLE) { battle_scene(); s_checkpoint = CP_AFTERMATH; checkpoint_save(); }
    if (s_checkpoint <= CP_AFTERMATH) {
        free_roam(script_aftermath, CP_AFTERMATH);
        s_checkpoint = CP_ROAM;
        g_cur_map = MAP_SQUARE; g_cur_tx = 31; g_cur_ty = 33; g_cur_dir = DIR_UP;
        story_begin();
        checkpoint_save();
    }

    s_checkpoint = CP_ROAM;
    world_enter(g_cur_map, g_cur_tx, g_cur_ty, g_cur_dir, false);
    world_roam();
}

/* ---- autotest hook (make test): extra key presses OR'd into the pad each frame ------------- */
#ifdef AUTOTEST
u16 autotest_keys(u32 frame)
{
#ifdef AUTOWALK
    /* wander the field on a pseudo-random d-pad walk; tap A/B to clear dialogue and menus */
    static const u16 k_dirs[4] = { KEY_RIGHT, KEY_DOWN, KEY_LEFT, KEY_UP };
    u16 k = 0;
    u32 h = (frame / 48) * 2654435761u;
    if (frame > 120) battle_autopilot(true);
    if (frame > 300) {
        k = k_dirs[(h >> 20) & 3];
        if (((h >> 12) & 7) == 0) k = 0;                  /* occasional pause */
        if ((frame % 60) < 2) k |= KEY_A;
        if ((frame % 60) >= 30 && (frame % 60) < 32) k |= KEY_B;
    }
    return k;
#else
    if (frame > 2000) battle_autopilot(true);
    return 0;
#endif
}
#endif
