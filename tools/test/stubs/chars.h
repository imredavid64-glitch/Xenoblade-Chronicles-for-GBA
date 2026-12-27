#include "assets.h"
#define X(n) extern const SpriteSheet n;
X(spr_shulk) X(spr_reyn) X(spr_fiora) X(spr_dunban) X(spr_dickson) X(spr_npc_a) X(spr_npc_b) X(spr_npc_c) X(spr_npc_d)
X(spr_b_shulk) X(spr_b_reyn) X(spr_b_fiora) X(spr_e_m71) X(spr_e_m71_elite) X(spr_e_faced)
X(spr_fx_slash) X(spr_fx_hit) X(spr_fx_monado) X(spr_fx_heal) X(spr_fx_boom) X(spr_fx_warn) X(spr_ui_cursor) X(spr_shadow)
#undef X
extern const u16 pal_fx[16];
extern const Portrait por_shulk, por_reyn, por_fiora, por_dunban, por_dickson, por_npc;
