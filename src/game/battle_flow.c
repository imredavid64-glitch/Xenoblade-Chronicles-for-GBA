/* Battle flow: setup, waves, real-time input, Monado Vision, Chain Attack, win/lose, public API. */
#include "battle_int.h"
#include "inv.h"

static int  s_party_mask = 3;
static int battle_theme(void);
static u8   s_waves[2][MAXE];
static u8   s_wn[2];
static int  s_nwaves, s_wave, s_sub;
static bool s_won, s_hint_used;
static int  s_etile[MAXE];
static struct { const SpriteSheet *sh; SheetRT *rt; } s_cache[6];
static int  s_ncache;

static const s16 k_apos[4][2] = { {30, 92}, {58, 86}, {86, 93}, {112, 88} };
static const s16 k_ehx[3][3]  = { {168, 0, 0}, {146, 206, 0}, {128, 168, 208} };

static void zero(void *p, int n) { u8 *b = (u8 *)p; while (n-- > 0) *b++ = 0; }

void set_state(int s) { s_state = s; s_sub = 0; s_ui_dirty = true; }

static SheetRT *enemy_rt(const SpriteSheet *sh)
{
    for (int i = 0; i < s_ncache; i++) if (s_cache[i].sh == sh) return s_cache[i].rt;
    SheetRT *rt = sheet_load(sh);
    if (s_ncache < 6) { s_cache[s_ncache].sh = sh; s_cache[s_ncache].rt = rt; s_ncache++; }
    return rt;
}

/* ---------------------------------------------------------------- setup */
int g_blevel = 1;

/* party stats grow with the shared party level: HP fastest, then Atk/Ether, then Def */
static int lvscale(int base, int per) { return base + bios_div(base * per * (g_blevel - 1), 100); }

/* final stats the character would take into a fight at party level `lv` (field status / equip screens) */
void battle_hero_stats(int c, int lv, int *hp, int *atk, int *def, int *eth, int *agi)
{
    int save = g_blevel, tal = 0;
    g_blevel = lv;
    const CharDef *cd = &g_chars[c];
    *hp = lvscale(cd->hp, 16); *atk = lvscale(cd->atk, 9); *def = lvscale(cd->def, 6);
    *eth = lvscale(cd->eth, 9); *agi = cd->agi + ((lv - 1) >> 2);
    g_blevel = save;
    hero_stats(c, hp, atk, def, eth, agi, &tal);
}

static void load_wave(int w)
{
    int n = s_wn[w];
    n_enemies = n; s_tgt = 0;
    for (int i = 0; i < MAXE; i++) { zero(&E[i], sizeof(Enemy)); E[i].state = ES_GONE; E[i].last_frame = 255; }
    for (int i = 0; i < n; i++) {
        Enemy *e = &E[i];
        const EnemyDef *d = &g_enemy_defs[s_waves[w][i]];
        e->d = d; e->rt = enemy_rt(d->sheet); e->tile = s_etile[i];
        /* base HP * 1.5, then scale by NG+ (10% per cycle) */
        int base_hp = d->hp * 3 / 2;
        e->maxhp = e->hp = base_hp + bios_div(base_hp * g_ngp * 10, 100);
        /* scale ATK similarly (5% per cycle) */
        e->atk = d->atk + bios_div(d->atk * g_ngp * 5, 100);
        e->atb_need = 200 - d->agi * 4; if (e->atb_need < 90) e->atb_need = 90;
        e->atb = rnd(e->atb_need >> 1);
        e->hx = k_ehx[n - 1][i];
        e->state = ES_IDLE; e->vmod = 100;
        e->aura = d->aura; e->aura_t = d->aura ? 1500 : 0;
    }
    s_ui_dirty = true;
}

static void begin(void)
{
    pool_reset(); obj_reset();
    still_show(&bg_battle_c9);
    text_show(true); cv_clear();
    ui_begin();
    s_ncache = 0;

    n_allies = 0;
    for (int c = 0; c < NCHAR && n_allies < MAXA; c++) {
        if (!(s_party_mask & (1 << c))) continue;
        Ally *a = &A[n_allies];
        zero(a, sizeof(Ally));
        a->cd = &g_chars[c]; a->id = c; a->char_id = (u8)c;
        a->rt = sheet_load(a->cd->sh); a->tile = obj_tiles_alloc(16);
        a->maxhp = a->hp = lvscale(a->cd->hp, 16); a->atk = lvscale(a->cd->atk, 9); a->def = lvscale(a->cd->def, 6);
        a->eth = lvscale(a->cd->eth, 9); a->agi = a->cd->agi + ((g_blevel - 1) >> 2);
        { int tal = 0;
          hero_stats(c, &a->maxhp, &a->atk, &a->def, &a->eth, &a->agi, &tal);
          if (inv_has(c, SK_EARLY_BIRD)) a->agi += 3 + (a->agi >> 3);
          a->hp = a->maxhp;
          a->talent = tal > 100 ? 100 : tal; }
        a->atb_need = 150 - a->agi * 2; a->atb = rnd(a->atb_need >> 1);
        if (inv_has(c, SK_FIRST_STRIKE)) a->atb = a->atb_need;
        a->hx = k_apos[n_allies][0]; a->hy = k_apos[n_allies][1];
        a->state = AS_IDLE; a->last_frame = 255;
        n_allies++;
    }
    if (!n_allies) {   /* never start empty */
        s_party_mask = 3; begin(); return;
    }
    for (int i = 0; i < MAXE; i++) s_etile[i] = obj_tiles_alloc(64);

    s_wave = 0;
    load_wave(0);
    s_ctrl = 0; s_sel = 0; s_tgt = 0;
    s_monado = 40; s_chain = 0;
#ifdef DEBUG_CHAIN0
    s_chain = DEBUG_CHAIN0;   /* test hook: start with a stocked party gauge */
#endif
    s_vis_cd = 0; s_vis_t = 0; s_vis_who = 0; s_vis_ans = 0;
    s_cstep = s_csub = s_cwho = s_cn = 0; s_cmult = 100;
    s_won = false;
    s_hint = !s_hint_used; s_hint_used = true;
    s_t = 0;
    set_state(BS_INTRO);
    music_play(battle_theme());
    gfx_fade_set(16, 0); gfx_fade_to(0, 24, 0);
}

/* ---------------------------------------------------------------- music */
static int battle_theme(void)
{
    int best = MUS_BATTLE;
    for (int w = 0; w < s_nwaves; w++)
        for (int i = 0; i < s_wn[w]; i++) {
            int e = s_waves[w][i];
            /* Bosses with exp >= 5000 are final boss tier */
            if (e >= ENEMY_COUNT) e = 0;
            if (e < ENEMY_COUNT && g_enemy_defs[e].exp >= 5000) return MUS_FINAL;
            /* Faced/uniques with exp >= 1000 are major boss tier */
            if (e < ENEMY_COUNT && g_enemy_defs[e].exp >= 1000 && (g_enemy_defs[e].is_faced || g_enemy_defs[e].aura >= 2))
                best = MUS_FACED_BOSS;
            /* Standard bosses with exp >= 500 */
            else if (e < ENEMY_COUNT && g_enemy_defs[e].exp >= 500 && best == MUS_BATTLE)
                best = MUS_BOSS;
        }
    return best;
}

/* ---------------------------------------------------------------- small helpers */
static int next_ally(int from, bool alive_only)
{
    for (int k = 1; k <= n_allies; k++) {
        int i = bios_mod(from + k, n_allies);
        if (!alive_only || A[i].hp > 0) return i;
    }
    return from;
}

static void cycle_target(void)
{
    for (int k = 1; k <= n_enemies; k++) {
        int i = bios_mod(s_tgt + k, n_enemies);
        if (E[i].state < ES_DYING) { s_tgt = i; break; }
    }
    sfx_play(SFX_CURSOR); s_ui_dirty = true;
}

static void move_sel(void)
{
    int row = s_sel & 3;
    if (KEY_PRESSED(KEY_UP))    { row = (row + 3) & 3; sfx_play(SFX_CURSOR); }
    if (KEY_PRESSED(KEY_DOWN))  { row = (row + 1) & 3; sfx_play(SFX_CURSOR); }
    int col = s_sel & 4;
    if (KEY_PRESSED(KEY_LEFT) || KEY_PRESSED(KEY_RIGHT)) { col ^= 4; sfx_play(SFX_CURSOR); }
    if ((row | col) != s_sel) { s_sel = row | col; s_ui_dirty = true; }
}

static bool ally_ready(const Ally *a)
{
    return a->hp > 0 && (a->state == AS_IDLE || a->state == AS_BACK) && !a->stt[ST_SLEEP];
}

/* L/R leader swap */
static void leader_swap(int dir)
{
    int new_ctrl = s_ctrl;
    for (int k = 1; k <= n_allies; k++) {
        int i = bios_mod(s_ctrl + dir * k, n_allies);
        if (A[i].hp > 0) { new_ctrl = i; break; }
    }
    if (new_ctrl != s_ctrl) {
        s_ctrl = new_ctrl;
        s_sel = 0;
        sfx_play(SFX_CURSOR);
        s_ui_dirty = true;
    }
}

/* ---------------------------------------------------------------- Monado Vision */
void vision_check(int ei)
{
    if (s_vis_cd > 0 || s_state != BS_FIGHT) return;
    bool shulk = false;
    for (int i = 0; i < n_allies; i++) if (A[i].id == 0 && A[i].hp > 0) shulk = true;
    if (!shulk || s_monado < 35) return;
    const Enemy *e = &E[ei];
    const EnemyArtDef *ad = &g_enemy_arts[e->art];
    if (ad->type > 1) return;
    if (!(ad->dmg_mult >= 140 || (ad->flags & 2) || bios_mod(e->count, 3) == 0)) return;
    s_vis_who = ei; s_vis_t = 0; s_vis_ans = 0; s_vis_cd = 600;
    set_state(BS_VISION);
    gfx_fade_set(10, 1); gfx_fade_to(0, 14, 1);
    sfx_play(SFX_VISION);
}

static void vision_frame(void)
{
    Enemy *e = &E[s_vis_who];
    s_vis_t++;
    bool l = KEY_PRESSED(KEY_L), r = KEY_PRESSED(KEY_R);
    if (s_auto && s_vis_t == 35) l = true;
    if (!s_vis_ans && (l || r)) {
        if (s_monado >= 35) {
            s_monado -= 35;
            s_vis_ans = l ? 1 : 2;
            e->vmod = l ? 30 : 0;
            popup(100, 58, l ? "SHIELD!" : "SPEED UP!", l ? PC_CYAN : PC_GREEN);
            sfx_play(SFX_MONADO);
        } else sfx_play(SFX_CANCEL);
    }
    if (s_vis_ans || s_vis_t >= 100) {
        if (!s_vis_ans) e->vmod = 150;
        set_state(BS_FIGHT);
    }
    s_ui_dirty = true;
}

/* ---------------------------------------------------------------- Chain Attack */
static void start_chain(void)
{
    int n = 0;
    for (int i = 0; i < n_allies; i++) {
        if (A[i].hp > 0) n++;
        A[i].state = A[i].hp > 0 ? AS_IDLE : AS_DOWN; A[i].ox = A[i].oy = 0;
    }
    int stocks = s_chain / 100; if (stocks < 1) stocks = 1;
    s_chain = 0; s_cmult = 100; s_cstep = 0; s_cn = n * (1 + stocks); s_cdmg = 0;   /* every stock adds a round */
    s_csub = CH_INTRO;
    set_state(BS_CHAIN);
    sfx_play(SFX_CHAIN);
    gfx_fade_set(8, 1); gfx_fade_to(0, 12, 1);
}

static int rand_dmg_art(const Ally *a)
{
    int n = 0;
    for (int i = 0; i < NART; i++) if (a->cd->arts[i].kind <= K_ETHER) n++;
    int k = rnd(n);
    for (int i = 0; i < NART; i++) if (a->cd->arts[i].kind <= K_ETHER && k-- == 0) return i;
    return 0;
}

static void chain_pick_next(void)
{
    s_cwho = s_cstep == 0 ? s_ctrl : next_ally(s_cwho, true);
    if (A[s_cwho].hp <= 0) s_cwho = next_ally(s_cwho, true);
    s_csub = CH_SEL; s_sub = 0; s_sel = 0;
    s_ui_dirty = true;
}

static void chain_out(void)
{
    if (s_sub == 1) {
        for (int i = 0; i < n_enemies; i++) {
            Enemy *e = &E[i];
            if (e->state >= ES_DYING) continue;
            e->stt[ST_BREAK] = e->stt[ST_DAZE] = e->stt[ST_LAUNCH] = 0;
            e->stt[ST_TOPPLE] = 300;
            e->state = ES_IDLE; e->ox = 0; e->atb = 0; e->vmod = 100;
        }
        for (int i = 0; i < n_allies; i++) {
            Ally *a = &A[i];
            if (a->hp <= 0) { a->hp = a->maxhp * 3 / 10; a->state = AS_IDLE; a->flash = 0; }
            a->talent += 25; if (a->talent > 100) a->talent = 100;
        }
        char b[12] = "CHAIN x0.0";
        b[7] = (char)('0' + bios_div(s_cmult, 100));
        b[9] = (char)('0' + bios_div(bios_mod(s_cmult, 100), 10));
        popup(120, 60, b, PC_GOLD);
        sfx_play(SFX_LEVELUP);
        gfx_shake(3, 14);
        /* Chain Finale: a quarter of the chain's total damage, dealt again to every enemy still standing */
        if (s_cstep >= 2 && s_cdmg > 0) {
            int fin = s_cdmg >> 2;
            for (int i = 0; i < n_enemies; i++) {
                if (E[i].state >= ES_DYING) continue;
                int x, y; enemy_pos(&E[i], &x, &y);
                fx_spawn(FX_BOOM, x, y - 20);
                popup(x, y - 80, "FINALE", PC_GOLD);
                enemy_take(i, fin < 1 ? 1 : fin, -1, TK_RAW);
            }
            sfx_play(SFX_EXPLODE);
        }
        s_ui_dirty = true;
    }
    if (s_sub > 60) {
        for (int i = 0; i < n_allies; i++) if (A[i].hp > 0) { A[i].state = AS_IDLE; A[i].ox = A[i].oy = 0; }
        set_state(BS_FIGHT);
    }
}

static void chain_frame(void)
{
    s_sub++;
    for (int i = 0; i < n_allies; i++) ally_anim(&A[i], i);
    for (int i = 0; i < n_enemies; i++) enemy_anim(&E[i]);
    switch (s_csub) {
    case CH_INTRO:
        if (s_sub > 40) chain_pick_next();
        break;
    case CH_SEL: {
        Ally *a = &A[s_cwho];
        int p = -1;
        move_sel();
        if (KEY_PRESSED(KEY_SELECT)) cycle_target();
        if (KEY_PRESSED(KEY_A)) {
            if (a->cd->arts[s_sel].kind <= K_ETHER) p = s_sel; else sfx_play(SFX_CANCEL);
        }
        if (KEY_PRESSED(KEY_B)) { s_csub = CH_OUT; s_sub = 0; sfx_play(SFX_CANCEL); break; }
        if ((s_auto && s_sub == 20) || s_sub > 600) p = rand_dmg_art(a);
        if (E[s_tgt].state >= ES_DYING) { int t = first_alive_enemy(); if (t >= 0) s_tgt = t; }
        if (p >= 0) { s_sel = p; ally_start(a, p); s_csub = CH_EXEC; s_sub = 0; s_ui_dirty = true; }
        break; }
    case CH_EXEC: {
        Ally *a = &A[s_cwho];
        if (a->state == AS_IDLE && a->hit) {
            /* Chain link bonus scaled by affinity */
            int link_bonus = 40;
            if (s_cstep > 0) {
                int prev = (s_cwho + n_allies - 1) % n_allies;
                while (prev != s_cwho && A[prev].hp <= 0) prev = (prev + n_allies - 1) % n_allies;
                if (prev != s_cwho) {
                    int stars = aff_stars(A[prev].char_id, a->char_id);
                    link_bonus += stars * 10; /* +10% per affinity star */
                }
            }
            if (a->cd->arts[s_sel].brk) link_bonus += 20;   /* reaction Arts keep the chain climbing */
            s_cmult += link_bonus; if (s_cmult > 990) s_cmult = 990;   /* HUD shows one digit */
            s_cstep++;
            s_ui_dirty = true;
            if (s_cstep >= s_cn || first_alive_enemy() < 0) { s_csub = CH_OUT; s_sub = 0; }
            else chain_pick_next();
        }
        break; }
    default:
        chain_out();
        break;
    }
}

/* ---------------------------------------------------------------- real-time fight */
static void fight_input(void)
{
    Ally *c = &A[s_ctrl];
    bool talent = false, chain = false;
    if (!s_auto) {
        move_sel();
        if (KEY_PRESSED(KEY_A)) {
            const ArtDef *ad = &c->cd->arts[s_sel];
            if (ally_ready(c) && c->cdn[s_sel] == 0 && !c->stt[ST_SEAL] && first_alive_enemy() >= 0
                && (ad->kind != K_HEAL || lowest_ally() >= 0)) ally_start(c, s_sel);
            else sfx_play(SFX_CANCEL);
        }
        if (KEY_PRESSED(KEY_B) && n_allies > 1) { s_ctrl = next_ally(s_ctrl, true); sfx_play(SFX_CURSOR); s_ui_dirty = true; }
        if (KEY_PRESSED(KEY_START)) { open_item_menu(); return; }
        if (KEY_PRESSED(KEY_SELECT)) cycle_target();

        /* A+R = revive a downed ally (costs party gauge) */
        bool revive = KEY_DOWN_NOW(KEY_A) && KEY_PRESSED(KEY_R) && s_chain >= REVIVE_COST && downed_ally() >= 0;
        if (revive) ally_revive(downed_ally());

        /* L/R = leader swap (cycle controlled character) */
        if (KEY_PRESSED(KEY_L)) { leader_swap(-1); }
        if (KEY_PRESSED(KEY_R) && !revive) { leader_swap(1); }

        /* L+R = Talent Art (when talent >= 100) */
        if (KEY_DOWN_NOW(KEY_L) && KEY_PRESSED(KEY_R) && c->talent >= 100) {
            talent = true;
        }
        /* A+L = Chain Attack (when chain >= 100) */
        if (KEY_DOWN_NOW(KEY_A) && KEY_PRESSED(KEY_L) && s_chain >= 100) {
            chain = true;
        }
        if ((talent && c->talent < 100) || (chain && s_chain < 100)) { sfx_play(SFX_CANCEL); talent = chain = false; }
    } else {
        talent = c->talent >= 100;
        chain = s_chain >= 100;
    }
    if (s_auto && s_chain < 100 && s_chain >= REVIVE_COST && downed_ally() >= 0) ally_revive(downed_ally());
    if (talent && ally_ready(c) && first_alive_enemy() >= 0) ally_start(c, 254);
    if (chain && s_chain >= 100 && first_alive_enemy() >= 0) start_chain();
}

static void fight_frame(void)
{
    if (s_hint && s_t > 420) { s_hint = false; s_ui_dirty = true; }
    if (s_tgt < 0 || s_tgt >= n_enemies || E[s_tgt].state >= ES_DYING) {
        int t = first_alive_enemy();
        if (t >= 0) { s_tgt = t; s_ui_dirty = true; }
    }
    if (A[s_ctrl].hp <= 0) { s_ctrl = next_ally(s_ctrl, true); s_ui_dirty = true; }

    fight_input();
    if (s_state != BS_FIGHT) return;

    for (int i = 0; i < n_allies; i++) {
        Ally *a = &A[i];
        ally_anim(a, i);
        ally_think(a, i);
        if (a->talent >= 100 && i != s_ctrl && ally_ready(a) && first_alive_enemy() >= 0) ally_start(a, 254);
    }
    for (int i = 0; i < n_enemies && s_state == BS_FIGHT; i++) enemy_update(&E[i], i);
    if (s_state != BS_FIGHT) return;
    statuses_tick();
    if (s_vis_cd > 0) s_vis_cd--;

    int dead = 0;
    for (int i = 0; i < n_allies; i++) if (A[i].hp <= 0) dead++;
    if (dead == n_allies) {
        set_state(BS_LOSE);
        popup(120, 56, "DEFEAT", PC_RED);
        music_fade(30);
        return;
    }
    int gone = 0;
    for (int i = 0; i < n_enemies; i++) if (E[i].state == ES_GONE) gone++;
    if (gone == n_enemies) {
        if (s_wave + 1 < s_nwaves) {
            set_state(BS_WAVE);
        } else {
            s_won = true;
            set_state(BS_VICTORY);
            for (int i = 0; i < n_allies; i++)
                if (A[i].hp > 0) { A[i].state = AS_VICTORY; A[i].ox = A[i].oy = 0; }
            popup(120, 56, "VICTORY!", PC_GOLD);
            music_play(MUS_VICTORY);
        }
    }
}

/* ---------------------------------------------------------------- per frame */
bool battle_update(void)
{
    s_t++;
    switch (s_state) {
    case BS_INTRO:
        s_sub++;
        for (int i = 0; i < n_allies; i++) ally_anim(&A[i], i);
        if (s_sub == 12) popup(120, 50, "FIGHT!", PC_ORANGE);
        if (s_sub > 42) set_state(BS_FIGHT);
        break;
    case BS_FIGHT:
        fight_frame();
        break;
    case BS_ITEM:
        battle_item_update();
        for (int i = 0; i < n_allies; i++) ally_anim(&A[i], i);
        for (int i = 0; i < n_enemies; i++) enemy_anim(&E[i]);
        break;
    case BS_VISION:
        vision_frame();
        break;
    case BS_CHAIN:
        chain_frame();
        break;
    case BS_WAVE:
        s_sub++;
        for (int i = 0; i < n_allies; i++) {
            if (s_sub == 1 && A[i].hp > 0) { A[i].state = AS_IDLE; A[i].ox = A[i].oy = 0; }
            ally_anim(&A[i], i);
        }
        if (s_sub == 1) popup(120, 56, "ANOTHER ONE!", PC_GOLD);
        if (s_sub > 70) {
            s_wave++;
            load_wave(s_wave);
            set_state(BS_INTRO);
        }
        break;
    case BS_VICTORY:
    case BS_LOSE:
        s_sub++;
        for (int i = 0; i < n_allies; i++) ally_anim(&A[i], i);
        for (int i = 0; i < n_enemies; i++) enemy_anim(&E[i]);
        if (s_sub > 150 || (s_sub > 40 && KEY_PRESSED(KEY_A))) set_state(BS_DONE);
        break;
    default:
        break;
    }
    ui_draw();
    draw_sprites();
    return s_state == BS_DONE;
}

/* ---------------------------------------------------------------- public API */
void battle_set_party(int mask) { s_party_mask = mask ? mask : 3; }
void battle_autopilot(bool on)  { s_auto = on; }
bool battle_won(void)           { return s_won; }
bool battle_poll(void)          { return battle_update(); }

static int clamp_enemy(int e) { return (e < 0 || e >= ENEMY_COUNT) ? 0 : e; }

void battle_begin(int encounter)
{
    (void)encounter;
    s_nwaves = 2;
    s_wn[0] = 1; s_waves[0][0] = 0;
    s_wn[1] = 2; s_waves[1][0] = 1; s_waves[1][1] = 0;
    begin();
}

void battle_begin_field(int enemy)
{
    s_nwaves = 1;
    s_wn[0] = 1; s_waves[0][0] = (u8)clamp_enemy(enemy);
    begin();
}

void battle_begin_group(int e1, int e2)
{
    s_nwaves = 1;
    s_wn[0] = 2; s_waves[0][0] = (u8)clamp_enemy(e1); s_waves[0][1] = (u8)clamp_enemy(e2);
    begin();
}

void battle_begin_pack(int e1, int e2, int e3)
{
    s_nwaves = 1;
    s_wn[0] = 3; s_waves[0][0] = (u8)clamp_enemy(e1); s_waves[0][1] = (u8)clamp_enemy(e2); s_waves[0][2] = (u8)clamp_enemy(e3);
    begin();
}
