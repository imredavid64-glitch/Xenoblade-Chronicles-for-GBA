/* Party / battle persistent state (extension save area, XS_PARTY_LEN bytes).
 *   [0] magic  [1] recruited mask  [2..4] active party  [8..11] unique monsters defeated (u32 LE)
 *   [12..95] reserved (zero) */
#include "save.h"
#include "party.h"

#define XP_MAGIC 0xA7
#define PARTY_NONE 0xFF

u8  g_recruited = (1 << P_SHULK) | (1 << P_REYN) | (1 << P_FIORA);
u8  g_party[3]  = { P_SHULK, P_REYN, P_FIORA };
u32 g_unique_dead;

void party_reset(void)
{
    g_recruited = (1 << P_SHULK) | (1 << P_REYN) | (1 << P_FIORA);
    g_party[0] = P_SHULK; g_party[1] = P_REYN; g_party[2] = P_FIORA;
    g_unique_dead = 0;
}

bool party_has(int ch) { return ch >= 0 && ch < NCHAR && (g_recruited >> ch & 1); }

void party_recruit(int ch)
{
    if (ch < 0 || ch >= NCHAR) return;
    g_recruited |= (u8)(1 << ch);
    for (int i = 0; i < 3; i++) if (g_party[i] == ch) return;
    for (int i = 0; i < 3; i++)
        if (g_party[i] == PARTY_NONE || g_party[i] >= NCHAR) { g_party[i] = (u8)ch; return; }
}

void party_set_active(const u8 *ids, int n)
{
    u8 np[3] = { PARTY_NONE, PARTY_NONE, PARTY_NONE };
    int k = 0;
    for (int i = 0; i < n && k < 3; i++) {
        int c = ids[i];
        if (!party_has(c)) continue;
        bool dup = false;
        for (int j = 0; j < k; j++) if (np[j] == c) dup = true;
        if (!dup) np[k++] = (u8)c;
    }
    if (k == 0) return;
    for (int i = 0; i < 3; i++) g_party[i] = np[i];
}

int party_battle_mask(void)
{
    int m = 0;
    for (int i = 0; i < 3; i++) if (g_party[i] < NCHAR && party_has(g_party[i])) m |= 1 << g_party[i];
    if (!m) m = 1 << P_SHULK;
    return m;
}

void xs_party(u8 *x, int mode)
{
    switch (mode) {
    case XS_RESET: party_reset(); break;
    case XS_NGP:   break;                       /* roster is kept in New Game+ */
    case XS_PACK:
        x[0] = XP_MAGIC; x[1] = g_recruited;
        for (int i = 0; i < 3; i++) x[2 + i] = g_party[i];
        for (int i = 0; i < 4; i++) x[8 + i] = (u8)(g_unique_dead >> (8 * i));
        break;
    case XS_UNPACK:
        if (x[0] != XP_MAGIC) { party_reset(); break; }
        g_recruited = x[1] & PM_ALL;
        if (!(g_recruited & 1)) g_recruited |= 1;
        for (int i = 0; i < 3; i++) g_party[i] = x[2 + i] < NCHAR ? x[2 + i] : PARTY_NONE;
        g_unique_dead = 0;
        for (int i = 0; i < 4; i++) g_unique_dead |= (u32)x[8 + i] << (8 * i);
        { u8 ids[3] = { g_party[0], g_party[1], g_party[2] };
          g_party[0] = g_party[1] = g_party[2] = PARTY_NONE;
          party_set_active(ids, 3);
          if (g_party[0] == PARTY_NONE) g_party[0] = P_SHULK; }
        break;
    }
}
