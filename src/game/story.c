#include "story.h"
#include "audio.h"
#include "party.h"
#include "prog.h"

u8  g_qstate[QMAX], g_qprog[QMAX];
u32 g_gold, g_xp;

#define NQ 6
static void roster_new_game(void);
static void roster_on_complete(int q);
static Notice s_notice[NQ];
static int s_nhead, s_ntail;

static void notify(const char *title, int kind, int gold)
{
    int next = (s_ntail + 1) % NQ;
    if (next == s_nhead) return;                    /* queue full: drop */
    s_notice[s_ntail].title = title; s_notice[s_ntail].kind = (u8)kind; s_notice[s_ntail].gold = (u16)gold;
    s_ntail = next;
}

bool story_pop_notice(Notice *n)
{
    if (s_nhead == s_ntail) return false;
    *n = s_notice[s_nhead];
    s_nhead = (s_nhead + 1) % NQ;
    return true;
}

/* level L needs 20*(L-1)^2 XP in total; finishing main quests also raises a floor so the story never outruns the party */
int story_level(void)
{
    int lv = 1, done = 0;
    while (lv < LV_MAX && g_xp >= 20u * (u32)lv * (u32)lv) lv++;
    for (int q = 0; q < QUEST_COUNT; q++) if (g_quests[q].main && g_qstate[q] == QS_DONE) done++;
    int fl = 1 + (done * 4) / 5;
    if (fl > LV_MAX) fl = LV_MAX;
    return lv > fl ? lv : fl;
}

void story_xp_for(int lv, u32 *cur, u32 *next)
{
    *cur = 20u * (u32)(lv - 1) * (u32)(lv - 1);
    *next = lv >= LV_MAX ? *cur : 20u * (u32)lv * (u32)lv;
}

void story_reset(void)
{
    for (int i = 0; i < QMAX; i++) g_qstate[i] = g_qprog[i] = 0;
    g_gold = 0; g_xp = 0;
    s_nhead = s_ntail = 0;
}

bool story_available(int q)
{
    const QuestDef *d = &g_quests[q];
    return g_qstate[q] == QS_NONE && (d->pre == Q_NONE || g_qstate[d->pre] == QS_DONE);
}

void story_start(int q)
{
    if (g_qstate[q] != QS_NONE) return;
    g_qstate[q] = QS_ACTIVE;
    g_qprog[q] = 0;
    notify(g_quests[q].title, 0, 0);
}

/* quests that begin by themselves once their prerequisite is done */
static void autostart_after(void)
{
    for (int q = 0; q < QUEST_COUNT; q++)
        if (g_quests[q].giver == NPC_NONE && story_available(q)) story_start(q);
}

void story_begin(void)
{
    roster_new_game();
    autostart_after();
}

void story_complete(int q)
{
    if (g_qstate[q] == QS_DONE) return;
    g_qstate[q] = QS_DONE;
    g_gold += g_quests[q].gold;
    g_xp += (u32)g_quests[q].gold * 2;
    notify(g_quests[q].title, 1, g_quests[q].gold);
    aff_party_gain(party_battle_mask(), g_quests[q].main ? 5 : 3);   /* shared accomplishments bring the party closer */
    roster_on_complete(q);
    autostart_after();
}

void story_on_kill(int enemy, int map)
{
    for (int q = 0; q < QUEST_COUNT; q++) {
        const QuestDef *d = &g_quests[q];
        if (g_qstate[q] != QS_ACTIVE || d->kind != QK_KILL) continue;
        if (d->target != ANY && d->target != enemy) continue;
        if (d->map != ANY && d->map != map) continue;
        if (g_qprog[q] < d->count) g_qprog[q]++;
        if (g_qprog[q] >= d->count) {
            if (d->giver == NPC_NONE) story_complete(q);        /* main quests need no turn-in */
            else { g_qstate[q] = QS_READY; notify(d->title, 2, 0); }
        }
    }
}

int story_active_list(u8 *out)
{
    int n = 0;
    for (int pass = 0; pass < 2; pass++)
        for (int q = 0; q < QUEST_COUNT; q++)
            if ((g_qstate[q] == QS_ACTIVE || g_qstate[q] == QS_READY) && g_quests[q].main == (pass == 0)) out[n++] = (u8)q;
    return n;
}

/* Roster hooks: the active party (g_party) is the truth; story events recruit / release members. */
static void roster_drop(int ch)
{
    g_recruited &= (u8)~(1 << ch);
    u8 np[3] = { 0xFF, 0xFF, 0xFF };
    int k = 0;
    for (int i = 0; i < 3; i++) if (g_party[i] < NCHAR && g_party[i] != ch) np[k++] = g_party[i];
    for (int i = 0; i < 3; i++) g_party[i] = np[i];
    if (g_party[0] == 0xFF) g_party[0] = P_SHULK;
}

/* enforce the story's roster for a fresh game: Shulk + Reyn; everyone else joins through events */
static void roster_new_game(void)
{
    if (g_qstate[Q_M40_FIORA] != QS_DONE) roster_drop(P_FIORA);
    if (g_qstate[Q_M01_DUNBAN] == QS_DONE && g_qstate[Q_M37_EGIL] != QS_DONE) party_recruit(P_DUNBAN);
    if (g_qstate[Q_M19_MELIA] == QS_DONE) party_recruit(P_MELIA);
    if (g_qstate[Q_M40_FIORA] == QS_DONE) party_recruit(P_FIORA);
}

static void roster_on_complete(int q)
{
    if (q == Q_M01_DUNBAN) party_recruit(P_DUNBAN);
    else if (q == Q_M19_MELIA) party_recruit(P_MELIA);
    else if (q == Q_M37_EGIL && party_has(P_DUNBAN)) roster_drop(P_DUNBAN);
    else if (q == Q_M40_FIORA) party_recruit(P_FIORA);
    else if (q == Q_M53_COLONY6_COMPLETE) { party_recruit(P_TESS); party_recruit(P_PIP); }
}

/* followers shown in the field (besides Shulk): CH_* ids of g_party in order, 0 for empty.  Tess and Pip borrow the
 * generic NPC sheet until their own sheets exist (only one of them is drawn). */
void story_party(u8 *out)
{
    int k = 0;
    bool npc_used = false;
    for (int i = 0; i < 3; i++) out[i] = 0;
    for (int i = 0; i < 3 && k < 3; i++) {
        int c = 0;
        switch (g_party[i]) {
        case P_REYN:   c = CH_REYN; break;
        case P_FIORA:  c = CH_FIORA; break;
        case P_DUNBAN: c = CH_DUNBAN; break;
        case P_MELIA:  c = CH_MELIA; break;
        case P_TESS: case P_PIP: if (!npc_used) { c = CH_NPC; npc_used = true; } break;
        default: break;
        }
        if (c) out[k++] = (u8)c;
    }
}

int story_party_mask(void)
{
    return party_battle_mask();
}

void story_pack(u8 *q)
{
    for (int i = 0; i < QMAX; i++) q[i] = (u8)(g_qstate[i] | (g_qprog[i] << 2));
}

void story_unpack(const u8 *q)
{
    for (int i = 0; i < QMAX; i++) { g_qstate[i] = q[i] & 3; g_qprog[i] = q[i] >> 2; }
    s_nhead = s_ntail = 0;
}
