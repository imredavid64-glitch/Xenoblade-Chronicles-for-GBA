#include "assets.h"
extern const TileMap map_lab, map_square;
extern const Still still_title, still_titans, still_monado, still_dawn, still_attack, still_vision, still_aftermath, bg_battle_c9;

/* markers from marks.h - use enum for constant expressions in static initializers */
enum {
    LAB_W = 20, LAB_H = 14, SQ_W = 48, SQ_H = 36,
    LAB_START_X = 3, LAB_START_Y = 3,
    LAB_EXIT_X = 10, LAB_EXIT_Y = 12,
    LAB_REYN_X = 5, LAB_REYN_Y = 5,
    LAB_FIORA_X = 15, LAB_FIORA_Y = 5,
    LAB_MONADO_X = 10, LAB_MONADO_Y = 7,
    SQ_FROM_LAB_X = 20, SQ_FROM_LAB_Y = 30,
    SQ_LAB_DOOR_X = 20, SQ_LAB_DOOR_Y = 29,
    SQ_CENTER_X = 24, SQ_CENTER_Y = 18,
    SQ_NPC1_X = 10, SQ_NPC1_Y = 10,
    SQ_NPC2_X = 30, SQ_NPC2_Y = 10,
    SQ_NPC3_X = 10, SQ_NPC3_Y = 25,
    SQ_NPC4_X = 30, SQ_NPC4_Y = 25,
    SQ_NPC5_X = 15, SQ_NPC5_Y = 15,
    SQ_NPC6_X = 25, SQ_NPC6_Y = 20,
    SQ_GATE_X = 24, SQ_GATE_Y = 2,
    SQ_FIORA_X = 40, SQ_FIORA_Y = 20,
    SQ_DUNBAN_X = 8, SQ_DUNBAN_Y = 8,
    SQ_MECHON1_X = 20, SQ_MECHON1_Y = 15,
    SQ_MECHON2_X = 28, SQ_MECHON2_Y = 15,
    SQ_MECHON3_X = 12, SQ_MECHON3_Y = 15,
    SQ_CAM_ATTACK_X = 24, SQ_CAM_ATTACK_Y = 15
};
