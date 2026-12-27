/* Battle combat core: statuses, damage, Arts, ally state machine + AI, enemy AI. Flow/input lives in battle_flow.c. */
#include "battle_int.h"
#include "inv.h"

Ally A[MAXA];
Enemy E[MAXE];
int n_allies, n_enemies;
int s_ctrl, s_tgt, s_state, s_t, s_sel, s_monado, s_chain;
int s_cstep, s_csub, s_cmult, s_cwho, s_cn, s_vis_t, s_vis_who, s_vis_ans;
int s_cdmg;   /* damage dealt so far in the current Chain Attack */
bool s_auto, s_hint, s_ui_dirty;
int sItemSel, sItemStage, sItemTgt;
u8 sItemList[11];
int sItemN;
int s_vis_cd;

static const u16 k_dur[ST_COUNT] = { 0, 270, 300, 360, 300, 240, 360, 300, 420, 480, 420, 300, 240, 480, 480, 480, 360, 300, 150 };
static const char *const k_stlong[ST_COUNT] = {
    0, "BREAK", "TOPPLE", "DAZE", "BLEED", "BURN", "POISON", "SLOW", "HASTE", "SHIELD", "EVADE", "SEAL", "SLEEP", "TAUNT", "ARMOUR", "ENCHANT", "REGEN", "MARK", "LAUNCH"
};

int rnd(int n) { return n <= 1 ? 0 : rand_range(n); }

void ally_pos(const Ally *a, int *x, int *y) { *x = a->hx + a->ox; *y = a->hy + a->oy; }
void enemy_pos(const Enemy *e, int *x, int *y) { *x = e->hx + e->ox; *y = ENEMY_Y + e->oy; }

static int step_to(int v, int target, int amt)
{
    if (v < target) { v += amt; if (v > target) v = target; }
    else if (v > target) { v -= amt; if (v < target) v = target; }
    return v;
}

/* effective ticks this frame: haste doubles, slow halves */
static int spd(const int *stt)
{
    int s = 1;
    if (stt[ST_HASTE]) s++;
    if (stt[ST_SLOW] && (s_t & 1)) s--;
    return s;
}

int first_alive_enemy(void)
{
    for (int i = 0; i < n_enemies; i++) if (E[i].state < ES_DYING) return i;
    return -1;
}

int lowest_ally(void)
{
    int best = -1, bp = 1000;
    for (int i = 0; i < n_allies; i++) {
        if (A[i].hp <= 0) continue;
        int p = bios_div(A[i].hp * 100, A[i].maxhp);
        if (p < bp) { bp = p; best = i; }
    }
    return best;
}

static int cur_target(const Ally *a)
{
    int t = a->tgt;
    if (t < 0 || t >= n_enemies || E[t].state >= ES_DYING) t = first_alive_enemy();
    return t;
}

/* ---------------------------------------------------------------- statuses */
static bool party_skill(int sk)
{
    for (int i = 0; i < n_allies; i++) if (inv_has(A[i].id, sk)) return true;
    return false;
}

void ally_status(int ai, int st)
{
    Ally *a = &A[ai];
    int x, y; ally_pos(a, &x, &y);
    int dur = k_dur[st];
    bool buff = st >= ST_HASTE && st != ST_SEAL && st != ST_SLEEP;
    if (!buff) {
        int sk = st == ST_BURN ? SK_BURN_RES : st == ST_POISON ? SK_POISON_RES : st == ST_SLOW ? SK_SLOW_RES :
                 st == ST_SEAL ? SK_SEAL_RES : st == ST_SLEEP ? SK_DAZE_RES : st == ST_BLEED ? SK_BREAK_RES : SK_TOPPLE_RES;
        if (inv_has(a->id, sk) && rnd(100) < 50) { popup(x, y - 56, "RESIST", PC_CYAN); return; }
    } else {
        if ((st == ST_SHIELD || st == ST_ARMOUR) && party_skill(SK_SHIELD_MASTER)) dur += dur >> 1;
        if ((st == ST_HASTE || st == ST_EVADE) && party_skill(SK_SPEED_MASTER)) dur += dur >> 1;
        if (party_skill(SK_SUPPORT)) dur += dur >> 2;
    }
    a->stt[st] = dur;
    popup(x, y - 56, k_stlong[st], (st >= ST_HASTE && st != ST_SEAL && st != ST_SLEEP) ? PC_BLUE : PC_PURPLE);
}

void open_item_menu(void)
{
    sItemN = inv_list(sItemList, 11, 0);   /* consumables only */
    if (sItemN == 0) { popup(120, 56, "No items!", PC_WHITE); return; }
    sItemSel = 0; sItemStage = 0; sItemTgt = 0;
    set_state(BS_ITEM);
}

static void enemy_status(Enemy *e, int st)
{
    int x, y; enemy_pos(e, &x, &y);
    if (e->stt[st]) { e->stt[st] = k_dur[st]; return; }
    e->stt[st] = k_dur[st];
    popup(x, y - 66, k_stlong[st], PC_PURPLE);
}

static void enemy_brk(Enemy *e, int lvl)
{
    int x, y; enemy_pos(e, &x, &y);
    int res, st, fx;
    const char *txt;
    if (lvl == 1) {
        if (e->stt[ST_BREAK] || e->stt[ST_TOPPLE] || e->stt[ST_DAZE] || e->stt[ST_LAUNCH]) return;
        res = e->d->break_resist; st = ST_BREAK; fx = FX_BREAK; txt = "BREAK!";
    } else if (lvl == 2) {
        if (!e->stt[ST_BREAK]) return;
        res = e->d->topple_resist; st = ST_TOPPLE; fx = FX_TOPPLE; txt = "TOPPLE!";
    } else if (lvl == 3) {
        if (!e->stt[ST_TOPPLE]) return;
        res = e->d->daze_resist; st = ST_DAZE; fx = FX_DAZE; txt = "DAZE!";
    } else if (lvl == 4) {
        /* Launch: lifts a toppled enemy into the air, ready for a Smash */
        if (!e->stt[ST_TOPPLE]) return;
        res = e->d->daze_resist; st = ST_LAUNCH; fx = FX_TOPPLE; txt = "LAUNCH!";
    } else {
        /* Smash: slams a launched enemy back down for a flat bonus; it lands toppled */
        if (!e->stt[ST_LAUNCH]) return;
        e->stt[ST_LAUNCH] = 0;
        e->stt[ST_TOPPLE] = 120;
        popup(x, y - 76, "SMASH!", PC_RED);
        fx_spawn(FX_BOOM, x, y - 20);
        sfx_play(SFX_EXPLODE);
        gfx_shake(4, 10);
        enemy_take((int)(e - E), 8 + e->maxhp / 16, -1, TK_RAW);
        return;
    }
    if (rnd(100) < (res >> 1)) { popup(x, y - 66, "RESIST", PC_WHITE); return; }
    e->stt[ST_BREAK] = e->stt[ST_TOPPLE] = e->stt[ST_DAZE] = e->stt[ST_LAUNCH] = 0;
    e->stt[st] = k_dur[st];
    if (e->state == ES_WINDUP || e->state == ES_LUNGE) { e->state = ES_IDLE; e->ox = 0; e->atb = 0; e->vmod = 100; }
    popup(x, y - 76, txt, lvl == 1 ? PC_ORANGE : lvl == 2 ? PC_GOLD : PC_RED);
    fx_spawn(fx, x, y - 32);
    sfx_play(lvl == 1 ? SFX_BREAK : SFX_ELEMENT);
    gfx_shake(2, 6);
}

static int map_st(int s)
{
    switch (s) {
        case 4: return ST_BLEED;  case 5: return ST_BURN;  case 6: return ST_POISON;
        case 7: return ST_SLOW;   case 14: return ST_SLEEP; case 15: return ST_SEAL;
    }
    return 0;
}

/* ---------------------------------------------------------------- enemy level */
/* Enemies carry no level in the data; derive one from their stats (Bunnit ~6 ... final bosses 60+). */
int enemy_level(const EnemyDef *d)
{
    int lv = ((d->hp >> 3) + d->atk * 2 + d->def * 2) / 8 + 1;
    return lv > 80 ? 80 : lv;
}

/* enemy level minus party level, -10..10; field monsters only - bosses are tuned by the story, so no modifier */
int enemy_lvdiff(const Enemy *e)
{
    if (e->d->exp >= 500) return 0;
    int d = enemy_level(e->d) - g_blevel;
    return d > 10 ? 10 : d < -10 ? -10 : d;
}

/* ---------------------------------------------------------------- damage */
int enemy_take(int ei, int dmg, int who, int flags)
{
    Enemy *e = &E[ei];
    int x, y; enemy_pos(e, &x, &y);
    if (e->state >= ES_DYING) return 0;
    if (!(flags & TK_RAW)) {
        if (e->stt[ST_EVADE] && rnd(3) == 0) { popup(x, y - 58, "MISS", PC_WHITE); sfx_play(SFX_MISS); return 0; }
        if (e->stt[ST_DAZE]) dmg *= 2;
        else if (e->stt[ST_LAUNCH]) dmg = dmg * 7 / 4;
        else if (e->stt[ST_TOPPLE]) dmg = dmg * 3 / 2;
        else if (e->stt[ST_BREAK]) dmg = dmg * 6 / 5;
        if (e->aura == 2) dmg = dmg * 2 / 5;
        if (who >= 0) dmg = bios_div(dmg * (100 - 3 * enemy_lvdiff(e)), 100);   /* outlevelled foes shrug off hits */
    }
    if (dmg < 1) dmg = 1;
    e->hp -= dmg;
    e->stt[ST_SLEEP] = 0;
    if (!(flags & TK_RAW)) { e->flash = 8; sfx_play((flags & TK_CRIT) ? SFX_CRIT : SFX_HIT); }
    popup_num(x + rnd(13) - 6, y - 58, dmg, (flags & TK_CRIT) ? PC_GOLD : PC_WHITE);
    if (who >= 0 && who < n_allies) {
        A[who].threat += (dmg >> 2) + 1;
        tension_gain(who, 5); /* Tension gain on dealing damage */
    }
    if (e->hp <= 0) {
        e->hp = 0; e->state = ES_DYING; e->t = 0; e->ox = 0; e->oy = 0;
        sfx_play(SFX_EXPLODE);
        fx_spawn(FX_BOOM, x, y - 32);
        /* Tension gain on kill */
        if (who >= 0 && who < n_allies) tension_gain(who, 15);
    }
    s_ui_dirty = true;
    return dmg;
}

int ally_take(int ai, int dmg, int flags)
{
    Ally *a = &A[ai];
    int x, y; ally_pos(a, &x, &y);
    if (a->hp <= 0) return 0;
    if (!(flags & TK_PIERCE)) {
        if (a->stt[ST_EVADE] && rnd(3) == 0) { popup(x, y - 48, "DODGE", PC_CYAN); sfx_play(SFX_MISS); return 0; }
        if (inv_has(a->id, SK_EVASION) && rnd(100) < 10) { popup(x, y - 48, "DODGE", PC_CYAN); sfx_play(SFX_MISS); return 0; }
        if (a->stt[ST_SHIELD]) dmg = dmg * 2 / 5;
        if (a->stt[ST_ARMOUR]) dmg >>= 1;
    }
    if (dmg < 1) dmg = 1;
    a->hp -= dmg;
    a->flash = 10;
    a->stt[ST_SLEEP] = 0;
    a->talent += 5; if (a->talent > 100) a->talent = 100;
    s_chain += 5;   if (s_chain > CHAIN_MAX) s_chain = CHAIN_MAX;
    if (a->id == 0) { s_monado += 3; if (s_monado > 100) s_monado = 100; }

    /* Tension loss on being hit */
    tension_lose(ai, 10);
    if (a->hp <= 0) tension_lose(ai, 20); /* Extra loss on KO */

    popup_num(x + rnd(13) - 6, y - 46, dmg, PC_RED);
    fx_spawn(FX_HIT, x, y - 18);
    sfx_play(SFX_HIT);
    if (a->hp <= 0) {
        a->hp = 0; a->state = AS_DOWN; a->ox = a->oy = 0;
        for (int s = 0; s < ST_COUNT; s++) a->stt[s] = 0;
    }
    s_ui_dirty = true;
    return dmg;
}

void heal_ally(int ti, int amt)
{
    Ally *t = &A[ti];
    if (t->hp <= 0) return;
    int x, y; ally_pos(t, &x, &y);
    t->hp += amt; if (t->hp > t->maxhp) t->hp = t->maxhp;
    popup_num(x, y - 46, amt, PC_GREEN);
    fx_spawn(FX_HEAL, x, y - 20);
    sfx_play(SFX_HEAL);
    s_ui_dirty = true;
}

/* Party-gauge revive: spends a third of the gauge to stand a downed ally back up. */
int downed_ally(void)
{
    for (int i = 0; i < n_allies; i++) if (A[i].hp <= 0) return i;
    return -1;
}

bool ally_revive(int ai)
{
    Ally *a = &A[ai];
    if (a->hp > 0 || s_chain < REVIVE_COST) return false;
    int x, y; ally_pos(a, &x, &y);
    s_chain -= REVIVE_COST;
    a->hp = a->maxhp / 3; if (a->hp < 1) a->hp = 1;
    a->state = AS_IDLE; a->t = 0; a->hit = 0; a->atb = 0; a->threat = 0;
    a->ox = a->oy = 0;
    for (int s = 0; s < ST_COUNT; s++) a->stt[s] = 0;
    popup(x, y - 58, "REVIVE", PC_GREEN);
    popup_num(x, y - 46, a->hp, PC_GREEN);
    fx_spawn(FX_HEAL, x, y - 20);
    sfx_play(SFX_HEAL);
    s_ui_dirty = true;
    return true;
}

/* ---------------------------------------------------------------- ally Arts */
static void goal(const Ally *a, int *gx, int *gy)
{
    int t = cur_target(a);
    int ex = t >= 0 ? E[t].hx : 168;
    int idx = (int)(a - A);
    *gx = ex - 40 - (idx & 1) * 10;
    *gy = ENEMY_Y - 2 + (idx & 1) * 4;
}

static int art_level_mod(int ch, int art_idx)
{
    if (ch < 0 || ch >= NCHAR || art_idx < 0 || art_idx >= NART) return 100;
    int lv = g_art_lv[ch][art_idx];
    return 100 + lv * 15; /* +15% per level, max 175% at Lv5 */
}

static int positional_bonus(const Ally *a, const Enemy *e, const ArtDef *ad)
{
    if (!ad || ad->pos == 0) return 100; /* no positional requirement */
    /* Check if we're in the right position relative to enemy facing */
    int bonus = 100;
    if (ad->pos == POS_BACK) {
        /* Back attack: bonus when attacking from behind */
        if (e->facing == FACE_LEFT && a->hx < e->hx) bonus = 150;
        else if (e->facing == FACE_RIGHT && a->hx > e->hx) bonus = 150;
    } else if (ad->pos == POS_SIDE) {
        /* Side attack: bonus when attacking from side */
        if (e->facing == FACE_LEFT && a->hx > e->hx) bonus = 125;
        else if (e->facing == FACE_RIGHT && a->hx < e->hx) bonus = 125;
    }
    return bonus;
}

static void hit_enemy(Ally *a, int ai, int ei, int base, int fx, const ArtDef *ad, int art_idx)
{
    Enemy *e = &E[ei];
    if (e->state >= ES_DYING) return;
    int x, y; enemy_pos(e, &x, &y);
    int dmg = base < 1 ? 1 : base, fl = 0;
    int crit_chance = 8 + (a->agi >> 1) + (inv_has(a->id, SK_CRIT_EYE) ? 15 : 0);
    crit_chance = tension_mod_crit(crit_chance, a->tension);
    if (rnd(100) < crit_chance) { dmg = dmg * 3 / 2; fl |= TK_CRIT; }

    /* Apply art level scaling */
    if (ad && ad->sp == SP_NONE) {
        int lvl_mod = art_level_mod(a->char_id, art_idx);
        dmg = bios_div(dmg * lvl_mod, 100);
    }

    if (ad && ad->sp == SP_BUSTER && (e->stt[ST_BREAK] || e->stt[ST_TOPPLE] || e->stt[ST_DAZE] || e->stt[ST_LAUNCH]))
        dmg = inv_has(a->id, SK_BUSTER_MASTER) ? dmg * 5 / 2 : dmg * 2;
    if (s_state == BS_CHAIN) dmg = bios_div(dmg * (s_cmult + (inv_has(a->id, SK_CHAIN_BOOST) ? 25 : 0)), 100);

    /* Apply tension damage bonus */
    dmg = tension_mod_damage(dmg, a->tension);

    /* Apply positional bonus */
    if (ad && ad->pos != 0) {
        int pos_mod = positional_bonus(a, e, ad);
        dmg = bios_div(dmg * pos_mod, 100);
    }

    fx_spawn(fx, x, y - 30);
    int d = enemy_take(ei, dmg, ai, fl);
    if (s_state == BS_CHAIN) s_cdmg += d;
    if (!d || !ad) return;
    if (ad->st && rnd(100) < 70) enemy_status(e, ad->st);
    if (ad->st2 && rnd(100) < 50) enemy_status(e, ad->st2);
    if (ad->brk) enemy_brk(e, ad->brk);
    if (ad->sp == SP_PURGE && e->aura) { e->aura = 0; e->aura_t = 0; popup(x, y - 66, "PURGED", PC_CYAN); }

    /* Call PROG hook for art usage */
    if (ad && ad->sp == SP_NONE) {
        prog_art_used(a->char_id, art_idx);
    }
}

static void ally_resolve(Ally *a, int ai)
{
    int p = a->pending;
    bool chain = s_state == BS_CHAIN;
    int ax, ay; ally_pos(a, &ax, &ay);
    a->hit = 1;

    if (p == 254) {
        /* Talent Art - character-specific */
        popup(ax, ay - 56, a->cd->talent, PC_GOLD);
        sfx_play(SFX_TALENT);
        if (a->id == 0) {
            /* Shulk: Monado Surge - party buff + tension boost */
            for (int i = 0; i < n_allies; i++) {
                if (A[i].hp > 0) {
                    ally_status(i, ST_HASTE);
                    ally_status(i, ST_EVADE);
                    A[i].tension += 20;
                    if (A[i].tension > 100) A[i].tension = 100;
                }
            }
        } else if (a->id == 1) {
            /* Reyn: Rage Smash - big hit + taunt */
            for (int ei = 0; ei < n_enemies; ei++)
                if (E[ei].state < ES_DYING)
                    hit_enemy(a, ai, ei, 80 + 3 * a->atk - E[ei].d->def / 2 + rnd(10), FX_BOOM, 0, -1);
            ally_status(ai, ST_TAUNT);
        } else if (a->id == 2) {
            /* Fiora: Spiral Gale - multi-hit + haste */
            for (int ei = 0; ei < n_enemies; ei++)
                if (E[ei].state < ES_DYING) {
                    hit_enemy(a, ai, ei, 30 + a->atk - E[ei].d->def / 3 + rnd(6), FX_SLASH, 0, -1);
                    hit_enemy(a, ai, ei, 30 + a->atk - E[ei].d->def / 3 + rnd(6), FX_SLASH, 0, -1);
                    hit_enemy(a, ai, ei, 30 + a->atk - E[ei].d->def / 3 + rnd(6), FX_SLASH, 0, -1);
                }
            ally_status(ai, ST_HASTE);
        } else if (a->id == 3) {
            /* Dunban: Ghost Blade - evade + crit buff */
            ally_status(ai, ST_EVADE);
            A[ai].tension = 100;
        } else if (a->id == 4) {
            /* Melia: Starfall - ether burst + seal */
            for (int ei = 0; ei < n_enemies; ei++)
                if (E[ei].state < ES_DYING) {
                    hit_enemy(a, ai, ei, 60 + 2 * a->eth - E[ei].d->def / 3 + rnd(8), FX_MONADO, 0, -1);
                    if (rnd(100) < 50) enemy_status(&E[ei], ST_SEAL);
                }
        } else if (a->id == 5) {
            /* Tess: Field Medic - big heal + regen */
            for (int i = 0; i < n_allies; i++) if (A[i].hp > 0) {
                heal_ally(i, a->eth * 3 + rnd(10));
                ally_status(i, ST_REGEN);
            }
        } else if (a->id == 6) {
            /* Pip: Tinker Trap - trap all enemies + buff party */
            for (int ei = 0; ei < n_enemies; ei++)
                if (E[ei].state < ES_DYING) {
                    enemy_status(&E[ei], ST_MARK);
                    enemy_status(&E[ei], ST_SLOW);
                }
            for (int i = 0; i < n_allies; i++) if (A[i].hp > 0) {
                ally_status(i, ST_HASTE);
                ally_status(i, ST_REGEN);
            }
        }
        heal_ally(ai, a->maxhp / 5);
        return;
    }

    const ArtDef *ad = p < NART ? &a->cd->arts[p] : 0;
    int kind = ad ? ad->kind : (a->id == 5 ? K_ETHER : (a->id == 4 ? K_ETHER : K_PHYS)); /* Tess is ranged (ether-like), Melia is ether */

    if (kind == K_HEAL) {
        int amt = ad->dmg + a->eth * 2 + rnd(6);
        if (inv_has(a->id, SK_HEALER)) amt += amt >> 2;
        if (ad->aoe) { for (int i = 0; i < n_allies; i++) heal_ally(i, amt * 3 / 4); }
        else {
            int t = a->tgt < n_allies ? a->tgt : ai;
            if (A[t].hp <= 0) t = lowest_ally();
            if (t >= 0) heal_ally(t, amt);
        }
        /* Affinity gain on heal */
        for (int i = 0; i < n_allies; i++) if (i != ai && A[i].hp > 0) {
            aff_add(ai, i, 2);
        }
    } else if (kind == K_BUFF) {
        fx_spawn(ad->fx, ax, ay - 20);
        sfx_play(ad->st == ST_EVADE ? SFX_MONADO_SPEED : SFX_MONADO_SHIELD);
        if (ad->aoe) {
            for (int i = 0; i < n_allies; i++) if (A[i].hp > 0) {
                ally_status(i, ad->st);
                if (ad->st2) ally_status(i, ad->st2);
            }
        } else {
            ally_status(ai, ad->st);
            if (ad->st2) ally_status(ai, ad->st2);
        }
        /* Affinity gain on buff */
        for (int i = 0; i < n_allies; i++) if (i != ai && A[i].hp > 0) {
            aff_add(ai, i, 1);
        }
    } else {
        int ti = cur_target(a);
        if (ti < 0) return;
        bool aoe = ad && ad->aoe;
        int nal = 0;
        for (int i = 0; i < n_enemies; i++) if (E[i].state < ES_DYING) nal++;
        bool spike = false;
        for (int ei = 0; ei < n_enemies; ei++) {
            if (E[ei].state >= ES_DYING) continue;
            if (!aoe && ei != ti) continue;
            const EnemyDef *d = E[ei].d;
            int base;
            if (ad) base = (kind == K_ETHER) ? ad->dmg + a->eth - d->def / 3 : ad->dmg + a->atk - d->def / 2;
            else    base = (kind == K_ETHER) ? 14 + a->eth - d->def / 3 : 14 + a->atk - d->def / 2;
            base += rnd(6);
            if (aoe && nal > 1) base = base * 3 / 4;
            if (E[ei].aura == 1 && kind == K_PHYS) spike = true;
            hit_enemy(a, ai, ei, base, ad ? ad->fx : (kind == K_ETHER ? FX_MONADO : FX_SLASH), ad, p);
        }
        if (spike && !chain) ally_take(ai, 6 + (a->atk >> 2), TK_PIERCE);
    }

    if (!chain) {
        if (p == 255) { a->talent += 8; s_chain += 4; if (a->id == 0) s_monado += 3; }
        else          { a->talent += 4; s_chain += 10; if (a->id == 0) s_monado += 8; }
        if (inv_has(a->id, SK_MP_SAVER)) a->talent += 3;
        if (a->talent > 100) a->talent = 100;
        if (s_chain > CHAIN_MAX) s_chain = CHAIN_MAX;
        if (s_monado > 100) s_monado = 100;
    }

    /* Tension gain on art use */
    if (p < NART && p != 254 && !chain) {
        tension_gain(ai, 8);
    }
}

void ally_start(Ally *a, int p)
{
    int ai = (int)(a - A);
    bool chain = s_state == BS_CHAIN;
    int x, y; ally_pos(a, &x, &y);
    int kind = K_PHYS;
    bool melee;
    a->pending = (u8)p; a->hit = 0; a->t = 0;
    if (p < NART) {
        const ArtDef *ad = &a->cd->arts[p];
        kind = ad->kind;
        if (!chain) a->cdn[p] = ad->cd;
        popup(x, y - 56, ad->name, PC_WHITE);
        sfx_play(ad->sp == SP_BUSTER ? SFX_MONADO_BUSTER : ad->sp == SP_PURGE ? SFX_MONADO_PURGE : SFX_ART);
        melee = kind == K_PHYS;
    } else if (p == 254) {
        a->talent = 0;
        melee = false;
    } else {
        /* Auto-attack: Tess (5) is ranged, Pip (6) is melee */
        melee = (a->id != 5 && a->id != 4); /* Only Tess (5) and Melia (4) are ranged for auto-attack */
    }
    a->tgt = (u8)(kind == K_HEAL ? lowest_ally() : s_tgt);
    if (a->tgt == 255) a->tgt = 0;
    if (melee) {
        if (chain) {
            int gx, gy; goal(a, &gx, &gy);
            a->ox = (s16)(gx - a->hx); a->oy = (s16)(gy - a->hy);
            a->state = AS_STRIKE;
        } else a->state = AS_DASH;
    } else a->state = AS_CAST;
    (void)ai;
    s_ui_dirty = true;
}

void ally_anim(Ally *a, int idx)
{
    bool chain = s_state == BS_CHAIN;
    if (a->flash) a->flash--;
    if (a->hp <= 0) { a->state = AS_DOWN; a->ox = a->oy = 0; return; }
    a->t++;
    switch (a->state) {
    case AS_DASH: {
        int gx, gy; goal(a, &gx, &gy);
        int tx = gx - a->hx, ty = gy - a->hy;
        a->ox = (s16)step_to(a->ox, tx, 7);
        a->oy = (s16)step_to(a->oy, ty, 3);
        if (a->ox == tx && a->oy == ty) { a->state = AS_STRIKE; a->t = 0; }
        break; }
    case AS_STRIKE:
        if (a->t == 4 && !a->hit) ally_resolve(a, idx);
        if (a->t > 14) {
            if (chain) { a->ox = a->oy = 0; a->state = AS_IDLE; }
            else a->state = AS_BACK;
        }
        break;
    case AS_BACK:
        a->ox = (s16)step_to(a->ox, 0, 8);
        a->oy = (s16)step_to(a->oy, 0, 4);
        if (!a->ox && !a->oy) a->state = AS_IDLE;
        break;
    case AS_CAST:
        if (a->t == 10 && !a->hit) ally_resolve(a, idx);
        if (a->t > 24) a->state = AS_IDLE;
        break;
    default: break;
    }
}

bool ai_pick(const Ally *a, int *out)
{
    if (a->stt[ST_SEAL]) return false;
    int ti = s_tgt;
    if (ti < 0 || ti >= n_enemies || E[ti].state >= ES_DYING) ti = first_alive_enemy();
    if (ti < 0) return false;
    const Enemy *e = &E[ti];
    bool broken = e->stt[ST_BREAK] || e->stt[ST_TOPPLE] || e->stt[ST_DAZE] || e->stt[ST_LAUNCH];
    int lo = lowest_ally();
    if (lo >= 0 && bios_div(A[lo].hp * 100, A[lo].maxhp) < 55)
        for (int i = 0; i < NART; i++)
            if (a->cd->arts[i].kind == K_HEAL && a->cdn[i] == 0) { *out = i; return true; }
    if (rnd(100) < 20)
        for (int i = 0; i < NART; i++) {
            const ArtDef *ad = &a->cd->arts[i];
            if (ad->kind == K_BUFF && a->cdn[i] == 0 && !a->stt[ad->st]) { *out = i; return true; }
        }
    if (broken)
        for (int i = 0; i < NART; i++)
            if (a->cd->arts[i].sp == SP_BUSTER && a->cdn[i] == 0) { *out = i; return true; }
    if (e->aura)
        for (int i = 0; i < NART; i++)
            if (a->cd->arts[i].sp == SP_PURGE && a->cdn[i] == 0) { *out = i; return true; }
    /* reaction chain: Break > Topple > Launch (or Daze) > Smash; pick the next link that is ready */
    int wants[2] = { 0, 0 };
    if (e->stt[ST_LAUNCH]) wants[0] = 5;
    else if (e->stt[ST_BREAK]) wants[0] = 2;
    else if (e->stt[ST_TOPPLE]) { wants[0] = 4; wants[1] = 3; }
    else if (!broken) wants[0] = 1;
    for (int w = 0; w < 2; w++) {
        if (!wants[w]) continue;
        for (int i = 0; i < NART; i++) {
            const ArtDef *ad = &a->cd->arts[i];
            if (ad->kind <= K_ETHER && a->cdn[i] == 0 && ad->brk == wants[w] && (ad->sp == SP_NONE || ad->brk == 5)) { *out = i; return true; }
        }
    }
    int n = 0;
    for (int i = 0; i < NART; i++) if (a->cd->arts[i].kind <= K_ETHER && a->cdn[i] == 0) n++;
    if (!n) return false;
    int k = rnd(n);
    for (int i = 0; i < NART; i++)
        if (a->cd->arts[i].kind <= K_ETHER && a->cdn[i] == 0 && k-- == 0) { *out = i; return true; }
    return false;
}

void ally_think(Ally *a, int idx)
{
    if (a->hp <= 0) return;
    int sp = spd(a->stt);
    for (int i = 0; i < NART; i++) if (a->cdn[i] > 0) { a->cdn[i] -= sp; if (a->cdn[i] < 0) a->cdn[i] = 0; }
    if (a->stt[ST_SLEEP]) return;
    bool ready = a->state == AS_IDLE || a->state == AS_BACK;
    if (a->atb < a->atb_need) {
        int atb_gain = sp;
        /* Tension modifies ATB gain */
        atb_gain = bios_div(atb_gain * (100 + a->tension / 2), 100);
        a->atb += atb_gain;
    }
    if (a->atb >= a->atb_need && ready && first_alive_enemy() >= 0) {
        a->atb = rnd(24);
        bool player = idx == s_ctrl && !s_auto;
        int p;
        if (!player && rnd(100) < 70 && ai_pick(a, &p)) ally_start(a, p);
        else ally_start(a, 255);
    }
}

/* ---------------------------------------------------------------- enemies */
static int enemy_target(void)
{
    int best = -1, bv = -1;
    for (int i = 0; i < n_allies; i++) {
        if (A[i].hp <= 0) continue;
        int v = A[i].threat + (A[i].stt[ST_TAUNT] ? 1000 : 0) + rnd(4);
        if (v > bv) { bv = v; best = i; }
    }
    if (best >= 0 && rnd(4) == 0) {
        int k = rnd(n_allies);
        for (int j = 0; j < n_allies; j++) {
            int i = (k + j) % n_allies;
            if (A[i].hp > 0) { best = i; break; }
        }
    }
    return best;
}

static int enemy_choose(Enemy *e)
{
    const EnemyDef *d = e->d;
    if (d->n_arts == 0) return A_SLASH;
    if (e->stt[ST_SEAL] || rnd(2)) return d->arts[0];
    int slot = rnd(d->n_arts);
    int id = d->arts[slot];
    if (slot == 0 || e->cdn[slot] > 0) return d->arts[0];
    const EnemyArtDef *ad = &g_enemy_arts[id];
    if (ad->flags & 1) {   /* skip redundant self buffs */
        if ((ad->status == 1 && e->aura == 1) || (ad->status == 10 && e->aura == 2) ||
            (ad->status == 9 && e->stt[ST_HASTE]) || (ad->status == 11 && e->stt[ST_EVADE])) return d->arts[0];
    }
    e->cdn[slot] = ad->cd;
    return id;
}

static int windup_need(const Enemy *e)
{
    const EnemyArtDef *ad = &g_enemy_arts[e->art];
    return (ad->dmg_mult >= 180 || (ad->flags & 2)) ? 40 : 28;
}

static bool art_is_phys(const Enemy *e)
{
    const EnemyArtDef *ad = &g_enemy_arts[e->art];
    return ad->type == 0;
}

static void enemy_resolve(Enemy *e, int ei)
{
    const EnemyArtDef *ad = &g_enemy_arts[e->art];
    int ex, ey; enemy_pos(e, &ex, &ey);
    int ti = e->tgt;
    if (ti < 0 || ti >= n_allies || A[ti].hp <= 0) ti = enemy_target();
    if (ti < 0) { e->vmod = 100; return; }
    bool aoe = (ad->flags & 2) != 0;
    int st = map_st(ad->status);
    (void)ei;

    if (ad->type <= 1) {
        int base = ad->type == 1 ? e->d->ether + bios_div(e->d->ether * (e->atk - e->d->atk), e->d->atk ? e->d->atk : 1) : e->atk;
        int drained = 0;
        for (int j = 0; j < n_allies; j++) {
            if (A[j].hp <= 0 || (!aoe && j != ti)) continue;
            int ax, ay; ally_pos(&A[j], &ax, &ay);
            if (e->vmod == 0) { popup(ax, ay - 46, "AVOIDED!", PC_CYAN); continue; }
            int dmg = bios_div(base * ad->dmg_mult, 100) + rnd(6) - A[j].def / 3;
            if (aoe) dmg = dmg * 7 / 10;
            dmg = bios_div(dmg * e->vmod, 100);
            dmg = bios_div(dmg * (100 + 4 * enemy_lvdiff(e)), 100);
            if (dmg < 1) dmg = 1;
            int dealt = ally_take(j, dmg, (ad->flags & 8) ? TK_PIERCE : 0);
            if (dealt) {
                drained += dealt;
                if (st && rnd(100) < 45) ally_status(j, st);
                if (ad->type == 1) fx_spawn(FX_BOOM, ax, ay - 20);
                if (!aoe && A[j].hp > 0 && inv_has(A[j].id, SK_COUNTER) && rnd(100) < 25 && e->state < ES_DYING) {
                    enemy_take(ei, 4 + (A[j].atk >> 2), -1, TK_RAW);
                    popup(ax, ay - 58, "COUNTER", PC_GOLD);
                }
            }
        }
        if ((ad->flags & 4) && drained) {
            e->hp += drained >> 1; if (e->hp > e->maxhp) e->hp = e->maxhp;
            popup_num(ex, ey - 58, drained >> 1, PC_GREEN);
        }
    } else if (ad->type == 3) {
        switch (ad->status) {
            case 1:  e->aura = 1; e->aura_t = 600; break;
            case 10: e->aura = 2; e->aura_t = 600; break;
            case 9:  e->stt[ST_HASTE] = k_dur[ST_HASTE]; break;
            case 11: e->stt[ST_EVADE] = k_dur[ST_EVADE]; break;
            default:
                if (ad->flags & 32) {
                    int h = e->maxhp / 5;
                    e->hp += h; if (e->hp > e->maxhp) e->hp = e->maxhp;
                    popup_num(ex, ey - 58, h, PC_GREEN);
                }
                break;
        }
        fx_spawn(FX_SHIELD, ex, ey - 32);
        sfx_play(SFX_MONADO);
    } else if (ad->type == 4 && st) {
        for (int j = 0; j < n_allies; j++) {
            if (A[j].hp <= 0 || (!aoe && j != ti)) continue;
            if (e->vmod == 0) continue;
            if (rnd(100) < 65) ally_status(j, st);
        }
    }
    e->vmod = 100;
}

static void enemy_begin_art(Enemy *e, int ei)
{
    int ex, ey; enemy_pos(e, &ex, &ey);
    int id = enemy_choose(e);
    e->art = (u8)id;
    e->tgt = (u8)enemy_target();
    e->state = ES_WINDUP; e->t = 0; e->vmod = 100;
    e->count++;
    if (e->d->n_arts && id != e->d->arts[0]) popup(ex, ey - 78, g_art_names[id], PC_ORANGE);
    vision_check(ei);
}

void enemy_anim(Enemy *e)
{
    if (e->flash) e->flash--;
    if (e->state < ES_DYING) e->oy = (s16)step_to(e->oy, e->stt[ST_LAUNCH] ? -LAUNCH_LIFT : 0, 3);
    if (e->state == ES_DYING && ++e->t > 30) e->state = ES_GONE;
}

void enemy_update(Enemy *e, int ei)
{
    enemy_anim(e);
    if (e->state >= ES_DYING) return;
    int sp = spd(e->stt);
    bool stunned = e->stt[ST_TOPPLE] || e->stt[ST_DAZE] || e->stt[ST_SLEEP] || e->stt[ST_LAUNCH];
    switch (e->state) {
    case ES_IDLE:
        if (e->aura && e->aura_t > 0 && --e->aura_t == 0) e->aura = 0;
        for (int i = 0; i < 5; i++) if (e->cdn[i] > 0) { e->cdn[i] -= sp; if (e->cdn[i] < 0) e->cdn[i] = 0; }
        if (stunned) break;
        e->atb += sp;
        if (e->atb >= e->atb_need) { e->atb = 0; enemy_begin_art(e, ei); }
        break;
    case ES_WINDUP:
        if (stunned) { e->state = ES_IDLE; break; }
        e->t += sp;
        if (e->t >= windup_need(e)) {
            if (art_is_phys(e)) { e->state = ES_LUNGE; e->t = 0; }
            else { enemy_resolve(e, ei); e->state = ES_IDLE; e->atb = 0; }
        }
        break;
    case ES_LUNGE:
        e->t++;
        e->ox = (s16)(e->t < 8 ? -e->t : -8 + (e->t - 8));
        if (e->t == 8) enemy_resolve(e, ei);
        if (e->t > 16) { e->state = ES_IDLE; e->ox = 0; e->atb = 0; }
        break;
    default: break;
    }
    /* Check for phase transitions */
    enemy_check_phase(ei);
}

/* ---------------------------------------------------------------- enemy phase transitions */
void enemy_check_phase(int ei)
{
    Enemy *e = &E[ei];
    if (e->state >= ES_DYING) return;
    if (!e->d) return;
    /* Phase system not yet supported in EnemyDef - disabled */
    (void)e; (void)ei;
}

/* ---------------------------------------------------------------- timers */
void statuses_tick(void)
{
    static int s_dot;
    for (int i = 0; i < n_allies; i++) {
        if (A[i].hp <= 0) continue;
        for (int s = 1; s < ST_COUNT; s++) if (A[i].stt[s] > 0) A[i].stt[s]--;
    }
    for (int i = 0; i < n_enemies; i++) {
        if (E[i].state >= ES_DYING) continue;
        for (int s = 1; s < ST_COUNT; s++) if (E[i].stt[s] > 0) E[i].stt[s]--;
    }
    if (++s_dot < 60) return;
    s_dot = 0;
    for (int i = 0; i < n_allies; i++) {
        Ally *a = &A[i];
        a->threat -= a->threat >> 3;
        if (a->hp <= 0) continue;
        if (inv_has(a->id, SK_AUTO_HEAL) && a->hp < a->maxhp) {
            int h = 2 + bios_div(a->maxhp, 50), x, y;
            a->hp += h; if (a->hp > a->maxhp) a->hp = a->maxhp;
            ally_pos(a, &x, &y); popup_num(x, y - 46, h, PC_GREEN);
            s_ui_dirty = true;
        }
        if (a->stt[ST_REGEN] && a->hp < a->maxhp) {
            int h = 2 + bios_div(a->maxhp, 40), x, y;
            a->hp += h; if (a->hp > a->maxhp) a->hp = a->maxhp;
            ally_pos(a, &x, &y); popup_num(x, y - 46, h, PC_GREEN);
            s_ui_dirty = true;
        }
        int d = (a->stt[ST_BLEED] ? 3 : 0) + (a->stt[ST_BURN] ? 5 : 0) + (a->stt[ST_POISON] ? 3 : 0);
        if (d && a->hp > 1) {
            int x, y; ally_pos(a, &x, &y);
            a->hp -= d; if (a->hp < 1) a->hp = 1;
            popup_num(x, y - 46, d, PC_RED);
            s_ui_dirty = true;
        }
    }
    for (int i = 0; i < n_enemies; i++) {
        Enemy *e = &E[i];
        if (e->state >= ES_DYING) continue;
        int d = (e->stt[ST_BLEED] ? 4 : 0) + (e->stt[ST_BURN] ? 6 : 0) + (e->stt[ST_POISON] ? 4 : 0);
        if (d) enemy_take(i, d, -1, TK_RAW);
    }
}

/* ---------------------------------------------------------------- tension */
void tension_gain(int ai, int amount)
{
    if (ai < 0 || ai >= n_allies) return;
    int gain = bios_div(amount * (100 + skill_bonus(A[ai].id, SB_TENSION_GAIN)), 100);
    A[ai].tension += gain;
    if (A[ai].tension > 100) A[ai].tension = 100;
}

void tension_lose(int ai, int amount)
{
    if (ai < 0 || ai >= n_allies) return;
    if (A[ai].tension <= (u8)amount) A[ai].tension = 0;
    else A[ai].tension -= (u8)amount;
}

int tension_mod_damage(int base, int tension)
{
    /* +1% damage per 2 tension, +5% at 100 */
    int bonus = (tension >> 1) + (tension == 100 ? 5 : 0);
    return base + bios_div(base * bonus, 100);
}

int tension_mod_crit(int base, int tension)
{
    /* +1% crit per 3 tension, +5% at 100 */
    return base + (tension / 3) + (tension == 100 ? 5 : 0);
}

/* ---------------------------------------------------------------- positional */
void reposition_ally(int ai, int new_pos)
{
    if (ai < 0 || ai >= n_allies) return;
    if (new_pos >= POS_FRONT && new_pos <= POS_BACK) A[ai].pos = (u8)new_pos;
}

void enemy_set_facing(int ei, int facing)
{
    if (ei < 0 || ei >= n_enemies) return;
    if (facing == FACE_LEFT || facing == FACE_RIGHT) E[ei].facing = (u8)facing;
}
