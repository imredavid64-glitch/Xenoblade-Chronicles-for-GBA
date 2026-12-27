/* Shared helpers for the long story scenes (story_act*.c) and the scene symbols storydata.c wires up. */
#ifndef STORY_SCENES_H
#define STORY_SCENES_H
#include "story.h"
#include "audio.h"
#include "world_data.h"

/* still-frame cutaways: fade the map out, show the still, and back again */
#define STILL_IN(st)     S_FADEOUTW(14), S_STILL(st), S_FADEINW(14)
#define STILL_OUT()      S_FADEOUTW(14), S_STILLOFF(), S_FADEINW(14)
#define BACKMUSIC()      S_GAME(GC_MAPMUSIC, 0, 0)
#define BOSS(e)          S_FLASH(20), S_GAME(GC_BATTLE, e, 0)
/* unnamed or guest speakers (portrait: the generic npc faces, expressions 0-1) */
#define SAYK(e, t)       S_SAYN("Kallian", CH_NPC, e, t)
#define SAYM(e, t)       S_SAYN("Mumkhar", CH_NPC, e, t)

/* ---- Act III (story_act3.c) */
extern const Cmd sc_dunban[], sc_outlook[], sc_dickson[], sc_tephra1[], sc_tephra2[], sc_leg[], sc_gaur_n[], sc_faced[], sc_frontier[];
extern const Cmd sc_m14_sharla[], sc_m15_makna[], sc_m17_scream[], sc_m19_melia[], sc_m20_marsh[], sc_m22_xord[],
                 sc_m23_edge[];
/* ---- Act IV (story_act4.c) */
extern const Cmd sc_m24_sea[], sc_m26_alcamoth[], sc_m27_audience[], sc_m28_metalface[], sc_m29_arm[], sc_m31_face[],
                 sc_m32_field[], sc_m34_gate[];
/* ---- Act V (story_act5.c) */
extern const Cmd sc_m35_galahad[], sc_m37_egil[], sc_m38_prison[], sc_m40_fiora[], sc_m41_core[], sc_m43_duel[],
                 sc_m44_memory[], sc_m46_zanza[], sc_m47_epilogue[];
/* ---- Act VI - Post-game (story_act6.c) */
extern const Cmd sc_colony6_celebration[], sc_reunion_colony9[], sc_night_sky[], sc_final_message[];
/* ---- Heart-to-Hearts and side-quest scenes (story_h2h.c) */
extern const Cmd sc_h01[], sc_h02[], sc_h03[], sc_h04[], sc_h05[], sc_h06[], sc_h07[];
/* ---- New cutscenes: Tess/Pip recruitment + 6 new Heart-to-Hearts (story_scenes2.c) */
extern const Cmd sc_tess_recruit[], sc_pip_recruit[];
extern const Cmd sc_h08[], sc_h09[], sc_h10[], sc_h11[], sc_h12[], sc_h13[];

#endif
