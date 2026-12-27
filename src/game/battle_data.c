/* Battle tables: party roster with 8 Arts each, and display names for enemy Arts. */
#include "battle_int.h"

/*            name            dmg  cd   kind     fx          brk st        sp         aoe  pos st2 */
#define PHY(n,d,c,f,b,s,a,aoe,pos,st2) { n, d, c, K_PHYS,  f, b, s, a, aoe, pos, st2 }
#define ETH(n,d,c,f,b,s,a,aoe,pos,st2) { n, d, c, K_ETHER, f, b, s, a, aoe, pos, st2 }
#define HEA(n,d,c,f,b,s,a,aoe,pos,st2) { n, d, c, K_HEAL,   f, b, s, a, aoe, pos, st2 }
#define BUF(n,d,c,f,b,s,a,aoe,pos,st2) { n, d, c, K_BUFF,   f, b, s, a, aoe, pos, st2 }

const CharDef g_chars[NCHAR] = {
    { "SHULK", &spr_b_shulk, 150, 14, 8, 12, 10, "Monado Surge", {
        PHY("Back Slash",    50, 360, FX_SLASH,  1, 0,        SP_NONE,   0, POS_BACK, 0),
        BUF("Speed",          0, 480, FX_SPEED,   0, ST_HASTE,  SP_NONE,   1, 0, ST_EVADE),
        ETH("Cyclone",       36, 420, FX_MONADO, 0, ST_DAZE,   SP_NONE,   1, 0, 0),
        BUF("Enchant",        0, 600, FX_MONADO, 0, ST_ENCHANT,SP_NONE,   1, 0, 0),
        BUF("Armor",          0, 720, FX_SHIELD,  0, ST_ARMOUR, SP_NONE,   1, 0, 0),
        PHY("Buster",        70, 540, FX_MONADO,  5, 0,         SP_BUSTER, 0, 0, 0),
        ETH("Purge",         40, 540, FX_MONADO, 0, 0,         SP_PURGE,  0, 0, 0),
        BUF("Shield",         0, 720, FX_SHIELD,  0, ST_SHIELD, SP_NONE,   1, 0, 0) } },
    { "REYN", &spr_b_reyn, 200, 16, 14, 6, 6, "Rage Smash", {
        PHY("Stone Sunder", 34, 240, FX_SLASH, 1, 0,        SP_NONE, 0, 0, 0),
        PHY("Wide Slash",   32, 360, FX_SLASH, 0, 0,        SP_NONE, 1, 0, 0),
        PHY("Wild Down",    46, 420, FX_BOOM,  2, 0,        SP_NONE, 0, 0, 0),
        PHY("Ult. Smash",   64, 600, FX_BOOM,  3, 0,        SP_NONE, 0, 0, 0),
        BUF("Mad Taunt",     0, 600, FX_SHIELD,  0, ST_TAUNT,  SP_NONE, 0, 0, 0),
        BUF("Guardian",       0, 720, FX_SHIELD,  0, ST_ARMOUR, SP_NONE, 0, 0, 0),
        PHY("Heavy Blow",   58, 420, FX_BOOM,  4, 0,        SP_NONE, 0, 0, 0),
        PHY("Rock Slam",    40, 480, FX_SLASH, 5, ST_SLOW,  SP_NONE, 0, 0, 0) } },
    { "FIORA", &spr_b_fiora, 120, 10, 6, 14, 14, "Spiral Gale", {
        PHY("Edge Thrust",  28, 240, FX_SLASH, 0, 0,        SP_NONE, 0, 0, 0),
        PHY("Double Edge",  40, 300, FX_SLASH, 0, 0,        SP_NONE, 0, 0, 0),
        PHY("Dazing Stab",  36, 540, FX_SLASH, 3, 0,        SP_NONE, 0, 0, 0),
        PHY("Final Cross",  60, 480, FX_SLASH, 4, 0,        SP_NONE, 0, 0, 0),
        HEA("Sky Heal",      36, 600, FX_HEAL,    0, 0,        SP_NONE, 1, 0, 0),
        ETH("Wind Devour",   44, 360, FX_MONADO, 0, 0,       SP_NONE, 0, 0, 0),
        PHY("Edge Burst",    38, 420, FX_SLASH, 1, 0,        SP_NONE, 0, 0, 0),
        BUF("Speed Up",       0, 720, FX_SPEED,   0, ST_HASTE,  SP_NONE, 1, 0, ST_EVADE) } },
    { "DUNBAN", &spr_b_dunban, 160, 18, 6, 8, 18, "Ghost Blade", {
        PHY("Blossom",       32, 300, FX_SLASH, 0, 0,        SP_NONE, 1, 0, 0),
        PHY("Worldly Slash", 46, 360, FX_SLASH, 1, 0,        SP_NONE, 0, 0, 0),
        PHY("Tempest",       44, 420, FX_SLASH, 2, 0,        SP_NONE, 0, 0, 0),
        BUF("Peerless",       0, 720, FX_SPEED,   0, ST_EVADE,  SP_NONE, 0, 0, 0),
        ETH("Thunder",       40, 300, FX_MONADO, 0, 0,       SP_NONE, 0, 0, 0),
        ETH("Cyclone",       36, 420, FX_MONADO, 0, 0,       SP_NONE, 1, 0, 0),
        PHY("Axis Strike",   54, 420, FX_SLASH, 4, 0,        SP_NONE, 0, 0, 0),
        PHY("Scarlet Blade", 58, 480, FX_SLASH, 5, ST_BLEED, SP_NONE, 0, 0, 0) } },
    { "MELIA", &spr_b_melia, 100, 6, 4, 22, 12, "Starfall", {
        ETH("Summon Bolt",   34, 240, FX_MONADO, 0, 0,       SP_NONE, 0, 0, 0),
        ETH("Flare",         30, 420, FX_BOOM,   0, ST_BURN, SP_NONE, 1, 0, 0),
        ETH("Ice",           28, 420, FX_MONADO, 0, ST_SLOW, SP_NONE, 1, 0, 0),
        ETH("Mind Blast",    36, 480, FX_MONADO, 0, ST_SEAL, SP_NONE, 0, 0, 0),
        HEA("Starlight",     60, 600, FX_HEAL,    0, 0,       SP_NONE, 0, 0, 0),
        BUF("Release",        0, 720, FX_SPEED,   0, ST_HASTE, SP_NONE, 1, 0, ST_EVADE),
        ETH("Summon Earth",  40, 540, FX_BOOM,   2, 0,       SP_NONE, 0, 0, 0),
        ETH("Eclipse",       56, 480, FX_MONADO, 4, 0,       SP_NONE, 0, 0, 0) } },
    { "TESS", &spr_b_tess, 130, 10, 6, 16, 12, "Field Medic", {
        PHY("Snap Shot",     30, 240, FX_SLASH, 0, 0,        SP_NONE, 0, 0, 0),
        PHY("Piercing Shot", 42, 360, FX_SLASH, 0, ST_BLEED, SP_NONE, 0, 0, 0),
        PHY("Headshot",      55, 480, FX_SLASH, 3, 0,        SP_NONE, 0, POS_BACK, 0),
        PHY("Tranq Round",   28, 420, FX_SLASH, 0, ST_SLEEP, SP_NONE, 0, 0, 0),
        HEA("Combat Heal",   45, 480, FX_HEAL,    0, 0,       SP_NONE, 0, 0, 0),
        HEA("Triage",        30, 600, FX_HEAL,    0, 0,       SP_NONE, 1, 0, 0),
        BUF("Debuff Shot",    0, 540, FX_SLASH,  0, ST_SEAL,  SP_NONE, 1, 0, 0),
        ETH("Ether Bullet",  48, 420, FX_MONADO, 0, ST_MARK,  SP_NONE, 0, 0, 0) } },
    { "PIP", &spr_b_pip, 110, 14, 16, 8, 10, "Tinker Trap", {
        PHY("Wrench Swing",  28, 240, FX_SLASH, 0, 0,        SP_NONE, 0, 0, 0),
        PHY("Gear Grinder",  38, 360, FX_BOOM,   2, 0,        SP_NONE, 0, 0, 0),
        PHY("Hammer Toss",   45, 420, FX_BOOM,   1, ST_BLEED, SP_NONE, 1, 0, 0),
        PHY("Cog Strike",    52, 480, FX_BOOM,   3, 0,        SP_NONE, 0, POS_BACK, 0),
        BUF("Oil Slick",      0, 420, FX_SLASH,  0, ST_SLOW,  SP_NONE, 1, 0, 0),
        BUF("Overclock",      0, 600, FX_SPEED,   0, ST_HASTE, SP_NONE, 1, 0, ST_REGEN),
        BUF("Spring Trap",    0, 540, FX_SLASH,  0, ST_MARK,  SP_NONE, 1, 0, 0),
        ETH("Nano Cloud",    35, 480, FX_MONADO, 0, ST_POISON, SP_NONE, 1, 0, 0) } },
};

const char *const g_art_names[ART_ENEMY_COUNT] = {
    "", "Slash", "Charge", "Spike Aura", "Ether Blast", "Shield", "Tackle", "Kick", "Bite", "Poison Spray",
    "Web", "Venom Bite", "Call", "Stomp", "Tail Sweep", "Roar", "Fire Breath", "Claw", "Spore Cloud", "Sleep",
    "Ether Drain", "Fog Veil", "Life Drain", "Missile", "Overdrive", "Barrier", "Ether Cannon", "Spear", "Ether Spear", "Holy Light",
    "Teleport", "End Bringer", "Abs. Barrier", "Erase", "Hammer Smash", "Ground Quake", "Berserk", "Claw Slash", "Missile Salvo", "Ether Wave",
    "Spike Aura", "Judgment", "Monado Buster", "Monado Purge", "Mechonis Gaze", "Abs. Zero", "Divine Slash", "Erase All", "World Rebirth", "Monado Seal",
    "Infinite Edge",
};
