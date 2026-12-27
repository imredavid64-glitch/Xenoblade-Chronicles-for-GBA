/* PROG subsystem public API */
#ifndef PROG_H
#define PROG_H

#include "gba.h"
#include "inv.h"

extern u8  g_furnace_level;
extern u16 g_furnace_xp;
extern bool g_tree_unlocked[7][3][6];

void prog_init(void);  /* called on new game */

/* Affinity */
void aff_add(int a, int b, int amount);
int  aff_stars(int a, int b);
bool aff_party_gain(int mask, int amount);   /* every pair in the bitmask; true if any pair gained a star */

/* Skill bonus for battle/stats */
int  skill_bonus(int ch, int which);

/* Arts */
void prog_art_used(int ch, int art);
void xp_art_book(int ch, int art);

/* Gifts */
bool gift_try(int ch, int item_id);
int  gift_preference(int ch, int item_id);

/* Gem Crafting */
bool craft_can_combine(int g1, int g2, int g3);
int  craft_preview(int g1, int g2, int g3);
int  craft_success_rate(int g1, int g2, int g3);
bool craft_execute(int g1, int g2, int g3);

/* Ether Furnace */
int  furnace_level(void);
int  furnace_xp(void);
void furnace_add_xp(int amount);
bool furnace_can_craft(int tier);

/* Skill Tree */
int  tree_sp_total(int ch);
int  tree_sp_spent(int ch);
bool tree_can_buy(int ch, int branch, int node);
bool tree_buy(int ch, int branch, int node);
int  tree_node_skill(int branch, int node);
bool tree_is_linked(int branch, int node);
int  tree_link_partner(int branch, int node);
int  tree_link_bonus(int stars);
extern const u16 tree_sp_cost[3][6];

#endif