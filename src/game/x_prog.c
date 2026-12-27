/* PROG state persistence: bit-packed into XS_PROG_LEN bytes (128) at xsave XS_PROG_OFF (320).
 * Modes: XS_RESET (zero), XS_NGP (preserve long-term, wipe session), XS_PACK (save), XS_UNPACK (load). */
#include "x_prog.h"
#include "inv.h"
#include "save.h"

/* XS_PROG bit layout (128 bytes = 1024 bits):
 * g_art_lv[7][8]      : 7*8*3 = 168 bits (3 bits per level, 0-5 fits)
 * g_art_xp[7][8]      : 7*8*10 = 560 bits (10 bits per XP, 0-1000 fits)
 * g_aff[7][7]         : 49*8 = 392 bits (but we only store upper triangle: 21*8 = 168 bits)
 * g_recruited         : 7 bits (from party.h)
 * g_party[3]          : 3*3 = 9 bits (3 bits per slot, 0-6)
 * furnace_level       : 3 bits (0-5)
 * furnace_xp          : 10 bits (0-1000)
 * tree nodes unlocked : 7*18 = 126 bits (1 bit per node, 3 branches x 6 nodes)
 * Total: 168+560+168+7+9+3+10+126 = 1051 bits -> exceeds 1024 by 27 bits
 *
 * Optimization:
 * - g_art_xp: store as 9 bits (0-511, actual max 400 per level) = 504 bits
 * - g_aff: store 21 bytes (upper triangle only) = 168 bits (already minimal)
 * - furnace_xp: 9 bits (0-511)
 * - tree nodes: pack 7 chars * 18 = 126 bits
 * - g_recruited + g_party: 16 bits
 * - furnace_level: 3 bits
 * New total: 168+504+168+16+3+126 = 985 bits. Fits with 39 bits spare.
 */

#define XS_ART_LV_BITS    3
#define XS_ART_XP_BITS    9
#define XS_AFF_BITS       8
#define XS_RECRUITED_BITS 7
#define XS_PARTY_BITS     3
#define XS_FURNACE_LV_BITS 3
#define XS_FURNACE_XP_BITS 9

static void bit_write(u8 *dst, int *bitpos, u32 val, int bits)
{
    for (int i = 0; i < bits; i++) {
        int bp = *bitpos;
        int byte = bp >> 3;
        int bit = bp & 7;
        if (val & (1u << i)) dst[byte] |= (1 << bit);
        else dst[byte] &= (u8)~(1 << bit);
        (*bitpos)++;
    }
}

static u32 bit_read(const u8 *src, int *bitpos, int bits)
{
    u32 val = 0;
    for (int i = 0; i < bits; i++) {
        int bp = *bitpos;
        int byte = bp >> 3;
        int bit = bp & 7;
        if (src[byte] & (1 << bit)) val |= (1u << i);
        (*bitpos)++;
    }
    return val;
}

void xs_prog(u8 *x, int mode)
{
    int bit = 0;

    if (mode == XS_RESET) {
        if (x) {
            for (int i = 0; i < XS_PROG_LEN; i++) x[i] = 0;
        }
        /* Initialize defaults on full reset */
        for (int c = 0; c < NCHARS; c++) {
            for (int a = 0; a < NART; a++) g_art_lv[c][a] = 1;
            for (int a = 0; a < NART; a++) g_art_xp[c][a] = 0;
            for (int o = 0; o < NCHARS; o++) g_aff[c][o] = (c == o) ? 255 : 0;
        }
        g_furnace_level = 0;
        g_furnace_xp = 0;
        for (int c = 0; c < NCHARS; c++)
            for (int b = 0; b < 3; b++)
                for (int n = 0; n < 6; n++)
                    g_tree_unlocked[c][b][n] = false;
        return;
    }

    if (mode == XS_PACK) {
        for (int i = 0; i < XS_PROG_LEN; i++) x[i] = 0;
        bit = 0;

        /* g_art_lv: 7*8*3 = 168 bits */
        for (int c = 0; c < NCHARS; c++)
            for (int a = 0; a < NART; a++)
                bit_write(x, &bit, g_art_lv[c][a], XS_ART_LV_BITS);

        /* g_art_xp: 7*8*9 = 504 bits */
        for (int c = 0; c < NCHARS; c++)
            for (int a = 0; a < NART; a++)
                bit_write(x, &bit, g_art_xp[c][a], XS_ART_XP_BITS);

        /* g_aff upper triangle (c < o): 21 * 8 = 168 bits */
        for (int c = 0; c < NCHARS; c++)
            for (int o = c + 1; o < NCHARS; o++)
                bit_write(x, &bit, g_aff[c][o], XS_AFF_BITS);

        /* g_recruited: 7 bits */
        extern u8 g_recruited;
        bit_write(x, &bit, g_recruited, XS_RECRUITED_BITS);

        /* g_party[3]: 3*3 = 9 bits */
        extern u8 g_party[3];
        for (int i = 0; i < 3; i++)
            bit_write(x, &bit, g_party[i], XS_PARTY_BITS);

        /* furnace */
        bit_write(x, &bit, g_furnace_level, XS_FURNACE_LV_BITS);
        bit_write(x, &bit, g_furnace_xp, XS_FURNACE_XP_BITS);

        /* tree nodes: 7 chars * 3 branches * 6 nodes = 126 bits */
        for (int c = 0; c < NCHARS; c++)
            for (int b = 0; b < 3; b++)
                for (int n = 0; n < 6; n++)
                    bit_write(x, &bit, g_tree_unlocked[c][b][n], 1);

        return;
    }

    if (mode == XS_UNPACK) {
        bit = 0;

        /* g_art_lv */
        for (int c = 0; c < NCHARS; c++)
            for (int a = 0; a < NART; a++)
                g_art_lv[c][a] = (u8)bit_read(x, &bit, XS_ART_LV_BITS);

        /* g_art_xp */
        for (int c = 0; c < NCHARS; c++)
            for (int a = 0; a < NART; a++)
                g_art_xp[c][a] = (u16)bit_read(x, &bit, XS_ART_XP_BITS);

        /* g_aff upper triangle */
        for (int c = 0; c < NCHARS; c++) {
            g_aff[c][c] = 255;
            for (int o = c + 1; o < NCHARS; o++) {
                u8 v = (u8)bit_read(x, &bit, XS_AFF_BITS);
                g_aff[c][o] = g_aff[o][c] = v;
            }
        }

        /* g_recruited */
        extern u8 g_recruited;
        g_recruited = (u8)bit_read(x, &bit, XS_RECRUITED_BITS);

        /* g_party */
        extern u8 g_party[3];
        for (int i = 0; i < 3; i++)
            g_party[i] = (u8)bit_read(x, &bit, XS_PARTY_BITS);

        /* furnace */
        g_furnace_level = (u8)bit_read(x, &bit, XS_FURNACE_LV_BITS);
        g_furnace_xp = (u16)bit_read(x, &bit, XS_FURNACE_XP_BITS);

        /* tree nodes */
        for (int c = 0; c < NCHARS; c++)
            for (int b = 0; b < 3; b++)
                for (int n = 0; n < 6; n++)
                    g_tree_unlocked[c][b][n] = bit_read(x, &bit, 1) != 0;

        return;
    }

    if (mode == XS_NGP) {
        /* Preserve long-term progression, wipe session state */
        u8 old_art_lv[NCHARS][NART];
        u16 old_art_xp[NCHARS][NART];
        u8 old_aff[NCHARS][NCHARS];
        u8 old_recruited;
        u8 old_party[3];
        u8 old_furnace_level;
        u16 old_furnace_xp;
        bool old_tree[NCHARS][3][6];

        for (int c = 0; c < NCHARS; c++) {
            for (int a = 0; a < NART; a++) { old_art_lv[c][a] = g_art_lv[c][a]; old_art_xp[c][a] = g_art_xp[c][a]; }
            for (int o = 0; o < NCHARS; o++) old_aff[c][o] = g_aff[c][o];
            for (int b = 0; b < 3; b++) for (int n = 0; n < 6; n++) old_tree[c][b][n] = g_tree_unlocked[c][b][n];
        }
        extern u8 g_recruited;
        extern u8 g_party[3];
        old_recruited = g_recruited;
        for (int i = 0; i < 3; i++) old_party[i] = g_party[i];
        old_furnace_level = g_furnace_level;
        old_furnace_xp = g_furnace_xp;

        xs_prog(x, XS_RESET);  /* zero everything */

        /* Restore long-term */
        for (int c = 0; c < NCHARS; c++) {
            for (int a = 0; a < NART; a++) { g_art_lv[c][a] = old_art_lv[c][a]; g_art_xp[c][a] = old_art_xp[c][a]; }
            for (int o = 0; o < NCHARS; o++) g_aff[c][o] = old_aff[c][o];
            for (int b = 0; b < 3; b++) for (int n = 0; n < 6; n++) g_tree_unlocked[c][b][n] = old_tree[c][b][n];
        }
        g_recruited = old_recruited;
        for (int i = 0; i < 3; i++) g_party[i] = old_party[i];
        g_furnace_level = old_furnace_level;
        g_furnace_xp = old_furnace_xp;
        return;
    }
}