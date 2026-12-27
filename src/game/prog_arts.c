/* Art definitions for PROG menus: names, base damage, cooldown, kind for all 7 characters × 8 arts.
 * This mirrors the data in battle_data.c but is local to PROG so the arts screen works independently. */
#include "prog_arts.h"
#include "battle_int.h"
#include "party.h"

/* Art kind enum matches battle_int.h: K_PHYS, K_ETHER, K_HEAL, K_BUFF */
const ArtInfo g_art_info[7][8] = {
    /* SHULK */
    {
        { "BACK SLASH",   50, 360, K_PHYS },
        { "SLIT EDGE",    30, 240, K_PHYS },
        { "STREAM EDGE",  56, 480, K_ETHER },
        { "WIDE SWING",   32, 360, K_PHYS },
        { "ANGER",        46, 420, K_PHYS },
        { "BONE UPPER",   36, 540, K_PHYS },
        { "DOUBLE WIND",  40, 300, K_PHYS },
        { "EDGE THUNDER", 56, 480, K_ETHER },
    },
    /* REYN */
    {
        { "STONE SUNDER",  34, 240, K_PHYS },
        { "WIDE SLASH",    32, 360, K_PHYS },
        { "WILD DOWN",     46, 420, K_PHYS },
        { "ULT. SMASH",    64, 600, K_PHYS },
        { "MAD TAUNT",      0, 600, K_BUFF },
        { "GUARDIAN",       0, 720, K_BUFF },
        { "HEAVY BLOW",    58, 420, K_PHYS },
        { "ROCK SLAM",     40, 480, K_PHYS },
    },
    /* FIORA */
    {
        { "EDGE THRUST",   28, 240, K_PHYS },
        { "DOUBLE EDGE",   40, 300, K_PHYS },
        { "DAZING STAB",   36, 540, K_PHYS },
        { "FINAL CROSS",   60, 480, K_PHYS },
        { "SKY HEAL",      36, 600, K_HEAL },
        { "WIND DEVOUR",   44, 360, K_ETHER },
        { "EDGE BURST",    38, 420, K_PHYS },
        { "SPEED UP",       0, 720, K_BUFF },
    },
    /* DUNBAN */
    {
        { "BLOSSOM",       32, 300, K_PHYS },
        { "WORLDLY SLASH", 46, 360, K_PHYS },
        { "TEMPEST",       44, 420, K_PHYS },
        { "PEERLESS",       0, 720, K_BUFF },
        { "THUNDER",       40, 300, K_ETHER },
        { "CYCLONE",       36, 420, K_ETHER },
        { "AXIS STRIKE",   54, 420, K_PHYS },
        { "SCARLET BLADE", 58, 480, K_PHYS },
    },
    /* MELIA */
    {
        { "SUMMON BOLT",   34, 240, K_ETHER },
        { "FLARE",         30, 420, K_ETHER },
        { "ICE",           28, 420, K_ETHER },
        { "MIND BLAST",    36, 480, K_ETHER },
        { "STARLIGHT",     60, 600, K_HEAL },
        { "RELEASE",        0, 720, K_BUFF },
        { "SUMMON EARTH",  40, 540, K_ETHER },
        { "ECLIPSE",       56, 480, K_ETHER },
    },
    /* TESS */
    {
        { "MARKSMAN",      38, 240, K_PHYS },
        { "HEAL BOLT",     36, 600, K_HEAL },
        { "TRICK SHOT",    42, 360, K_PHYS },
        { "WRENCH SWING",  48, 420, K_PHYS },
        { "GEAR TOSS",     44, 480, K_PHYS },
        { "TURBO CHARGE",   0, 720, K_BUFF },
        { "SERVO STRIKE",  52, 420, K_PHYS },
        { "OVERCLOCK",      0, 600, K_BUFF },
    },
    /* PIP */
    {
        { "SPARK SHOT",    30, 240, K_ETHER },
        { "TINKER",         0, 600, K_BUFF },
        { "WIRE GRAPPLE",  36, 360, K_PHYS },
        { "OIL SLICK",      0, 480, K_BUFF },
        { "FIX-IT",        40, 600, K_HEAL },
        { "SCRAP SHIELD",   0, 720, K_BUFF },
        { "JUNK LAUNCHER", 50, 420, K_PHYS },
        { "RECYCLE",        0, 480, K_BUFF },
    },
};

/* Returns pointer to ArtInfo for a character's art, or NULL if invalid */
const ArtInfo *prog_art_info(int ch, int art)
{
    if (ch < 0 || ch >= 7 || art < 0 || art >= 8) return 0;
    return &g_art_info[ch][art];
}

/* Get art name */
const char *prog_art_name(int ch, int art)
{
    const ArtInfo *ai = prog_art_info(ch, art);
    return ai ? ai->name : "?";
}

/* Get art base damage */
int prog_art_dmg(int ch, int art)
{
    const ArtInfo *ai = prog_art_info(ch, art);
    return ai ? ai->dmg : 0;
}

/* Get art cooldown (frames) */
int prog_art_cd(int ch, int art)
{
    const ArtInfo *ai = prog_art_info(ch, art);
    return ai ? ai->cd : 0;
}

/* Get art kind */
int prog_art_kind(int ch, int art)
{
    const ArtInfo *ai = prog_art_info(ch, art);
    return ai ? ai->kind : 0;
}