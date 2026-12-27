"""Overworld character definitions: palettes, hair/outfit hooks.

Standard 15-slot palette layout (index 0 transparent):
  ol_d ol_c | skin_h skin skin_s | hair_h hair hair_s | c_h c c_s | a a_s | l l_s
"""
import numpy as np
from chars_kit import Pal, G, shift, dilate4, erode4
from chars_overworld import Char, T, head_masks, Pose, recolor


def palette(name, ol_d, ol_c, skin, hair, cloth, acc, low, alias=None, extra=()):
    P = Pal(name)
    alias = alias or {}
    def add(n, col):
        if n in alias:
            return
        P.add(n, col)
    add("ol_d", ol_d)
    add("ol_c", ol_c)
    for pre, cols in (("skin", skin), ("hair", hair)):
        add(pre + "_h", cols[0]); add(pre, cols[1]); add(pre + "_s", cols[2])
    add("c_h", cloth[0]); add("c", cloth[1]); add("c_s", cloth[2])
    add("a", acc[0]); add("a_s", acc[1])
    add("l", low[0]); add("l_s", low[1])
    for n, col in extra:
        P.add(n, col)
    P.alias = dict(alias)
    P.mat("skin", "skin_h", "skin", "skin_s", "ol_d", "skin_s")
    P.mat("hand", "skin_h", "skin", "skin_s", "ol_d", "skin_s")
    P.mat("hair", "hair_h", "hair", "hair_s", "ol_d", "hair_s")
    P.mat("cloth", "c_h", "c", "c_s", "ol_c", "c_s")
    P.mat("acc", "a", "a", "a_s", "ol_c", "a_s")
    P.mat("sleeve", "c_h", "c", "c_s", "ol_c", "c_s")
    P.mat("pants", "l", "l", "l_s", "ol_d", "l_s")
    P.mat("boots", "l", "l_s", "ol_c", "ol_d", "ol_c")
    return P


# ================================================================ generic hair

def stroke(c, mask, p0, p1, tone, r=0.5):
    c.px[c.g.cap(p0, p1, r) & mask] = tone


def hair_hook(spec):
    def hook(c, ch, view, hx, ht):
        g = c.g
        P = c.pal
        m = P.m_hair
        t = T(hx, ht)
        cran, face = head_masks(c, ch, view, hx, ht)
        extra = g.empty()
        for pts in spec.get("tris", {}).get(view, []):
            extra |= g.poly(t(pts))
        if spec.get("bald") and view != "up":
            c.fill(cran & ~face, P.m_skin)
            c.fill(cran, P.m_skin) if False else None
        if view == "up":
            lim = spec.get("up_len", 10.8)
            hair = (cran & (g.cy < ht + lim)) | extra
        else:
            fr = spec["fringe"][view]
            hair = (cran | extra) & g.poly(t(fr))
        if spec.get("bald"):
            # only keep hair outside the bald crown
            pass
        c.fill(hair, m, hi=True, sh=True, sh_t=spec.get("sh_t", 1))
        for (p0, p1) in spec.get("strands", {}).get(view, []):
            stroke(c, hair, (hx + p0[0], ht + p0[1]), (hx + p1[0], ht + p1[1]), m.sh)
        for (p0, p1) in spec.get("hl", {}).get(view, []):
            stroke(c, hair, (hx + p0[0], ht + p0[1]), (hx + p1[0], ht + p1[1]), m.hi)
        if view != "up":
            c.cast(hair, 0, 1, onto=[P.m_skin])
        return hair
    return hook


def hook_chain(*fns):
    def h(*a):
        for f in fns:
            f(*a)
    return h


def belt_row(c, g, hx, y, tm, mat, half, tone=None):
    m = g.rect(int(hx - half), int(y), int(hx + half - 1), int(y)) & tm
    c.flat(m, mat, tone)


# ================================================================ SHULK
SHULK_HAIR = dict(
    tris=dict(
        down=[[(-3.8, 2), (-5.6, -2.2), (-1.4, 0.6)], [(-1.2, 1), (0.4, -3), (2.6, 1)], [(2.0, 1), (5.4, -1.8), (5.4, 3.5)],
              [(-5.2, 3.5), (-6.9, 3.4), (-5.6, 7.5)], [(5.2, 3.5), (6.9, 4.4), (5.6, 8)]],
        up=[[(-3.8, 2), (-5.6, -2.2), (-1.4, 0.6)], [(-1.2, 1), (0.4, -3), (2.6, 1)], [(2.0, 1), (5.4, -1.8), (5.4, 3.5)],
            [(-5.2, 3.5), (-6.9, 3.4), (-5.6, 7.5)], [(5.2, 3.5), (6.9, 4.4), (5.6, 8)],
            [(-4, 9), (-3, 12.4), (-1.2, 10)], [(1.2, 10), (3, 12.4), (4, 9)]],
        side=[[(-3.0, 1.5), (-5, -2.2), (-0.8, 0.6)], [(-0.5, 0.8), (1.6, -3), (3.2, 1)], [(2.5, 1), (6.6, -0.6), (5.8, 4)],
              [(4, 5), (7.2, 6.4), (4.2, 9.2)], [(1, 9), (3.2, 12), (4.5, 8.5)]]),
    fringe=dict(
        down=[(-8, -4), (8, -4), (8, 9.5), (4.9, 9.5), (4.7, 5.0), (3.5, 3.4), (2.6, 5.8), (1.5, 3.6), (0.3, 6.4),
              (-0.7, 3.6), (-1.9, 5.8), (-3.0, 3.4), (-4.1, 5.2), (-4.9, 9.5), (-8, 9.5)],
        side=[(-8, -4), (1.2, -4), (7.5, 4), (7.5, 11), (-0.8, 11), (-1.2, 7.0), (-2.4, 5.0), (-3.3, 6.4), (-4.3, 3.6),
              (-5.4, 4.8), (-6.2, 2.4), (-8, 2.4)]),
    strands=dict(up=[((-3, 3), (-3.5, 7)), ((0, 2), (0, 9)), ((3, 3), (3.5, 7)), ((-1.5, 6), (-2, 10))],
                 side=[((2, 4), (3.5, 8)), ((4, 3), (5.5, 6.5))],
                 down=[((-2.6, 0), (-2.6, 2))]),
    hl=dict(down=[((-4.2, 1.2), (-2, 0.4)), ((2, 0.0), (3.6, 0.8))], up=[((-4.5, 3), (-2, 0.6)), ((1.4, 0.3), (3.5, 1.2))],
            side=[((-3, 0.6), (0.5, 0.2)), ((-5.2, 3.0), (-4, 2.6))]),
)


def shulk_torso_front(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    v = g.poly([(hx - 2.4, top), (hx + 2.4, top), (hx, top + 3.4)])
    c.fill(v & tm, P.m_acc, hi=False)
    belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
    c.setpx(int(hx) - 1, int(top + ch.TL - 3), P.m_belt.hi)
    c.setpx(int(hx), int(top + ch.TL - 3), P.m_belt.hi)


def shulk_torso_back(c, ch, hx, top, tm):
    belt_row(c, c.g, hx, top + ch.TL - 3, tm, c.pal.m_belt, 4)


def shulk_torso_side(c, ch, hx, top, tm):
    belt_row(c, c.g, hx + 0.3, top + ch.TL - 3, tm, c.pal.m_belt, 3)


def shulk_headband(c, ch, view, hx, ht):
    # thin red band across the brow under the hair (down/side)
    pass


def make_shulk():
    P = palette("shulk", "#34202e", "#4c1628",
                ("#ffe6c8", "#f4bd96", "#c9807c"), ("#fbe88e", "#e0a85a", "#a6643e"),
                ("#ff7e5e", "#d83c3c", "#8e2446"), ("#f8f0e4", "#b6b2d2"), ("#4a6cc8", "#2a3a86"))
    P.mat("belt", "hair_h", "hair_h", "hair", "ol_d")
    P.mat("boots", "a", "a_s", "l_s", "ol_d", "l_s")
    P.mat("sleeve", "a", "a", "a_s", "ol_c", "a_s")
    ch = Char("shulk", P, eye_col=P["l"])
    ch.arm_style = lambda side: (P.m_cloth, P.m_acc)
    ch.hooks = dict(hair_front=hair_hook(SHULK_HAIR), torso_deco_front=shulk_torso_front,
                    torso_deco_back=shulk_torso_back, torso_deco_side=shulk_torso_side)
    ch.weapon = monado_weapon
    return ch


def monado_weapon(c, ch, hand, mode):
    g = c.g
    P = c.pal
    # blade of blue-white light pointing up-left from the hand, with a glow
    x, y = hand
    tip = (x - 3.2, y - 10)
    m = g.cap((x, y - 1), tip, 1.5, 0.7)
    c.flat(m, P.m_belt, P["l"])
    core = g.cap((x, y - 1.5), (tip[0] + 0.3, tip[1] + 1.5), 0.5, 0.4)
    c.flat(core, P.m_belt, P["a"])
    hilt = g.cap((x + 0.4, y + 0.2), (x - 0.3, y - 1.4), 1.0)
    c.flat(hilt, P.m_belt, P["hair_s"] if False else P["a_s"])


# ================================================================ REYN
REYN_HAIR = dict(
    tris=dict(
        down=[[(-4.5, 1.5), (-6.4, -1.8), (-2.0, 0.4)], [(-2.0, 0.8), (-0.5, -2.8), (1.6, 0.8)], [(1.0, 0.8), (3.6, -2.5), (4.6, 1.8)],
              [(3.8, 1.4), (6.9, 0.2), (6.0, 4)], [(-6.0, 3.0), (-7.0, 6.5), (-5, 7.5)], [(5.4, 3.5), (7.0, 7), (5.4, 8.5)]],
        up=[[(-4.5, 1.5), (-6.4, -1.8), (-2.0, 0.4)], [(-2.0, 0.8), (-0.5, -2.8), (1.6, 0.8)], [(1.0, 0.8), (3.6, -2.5), (4.6, 1.8)],
            [(3.8, 1.4), (6.9, 0.2), (6.0, 4)], [(-6.0, 3.0), (-7.0, 6.5), (-5, 7.5)], [(5.4, 3.5), (7.0, 7), (5.4, 8.5)],
            [(-4.5, 9), (-3.2, 12.2), (-1, 10)], [(1.5, 10), (3.4, 12.2), (4.6, 9)]],
        side=[[(-3.6, 1.2), (-5.6, -2.0), (-1.0, 0.4)], [(-1.0, 0.8), (1.0, -3), (3.0, 0.8)], [(2.0, 0.8), (6.0, -2), (6.4, 3)],
              [(4.0, 3), (7.4, 4.4), (5.0, 8)], [(2, 8), (4.8, 11.5), (5.4, 7.5)]]),
    fringe=dict(
        down=[(-8, -4), (8, -4), (8, 9.5), (4.9, 9.5), (4.7, 5.6), (3.2, 3.8), (1.6, 4.6), (0.2, 3.4), (-1.4, 4.6),
              (-3.0, 3.6), (-4.6, 5.0), (-4.9, 9.5), (-8, 9.5)],
        side=[(-8, -4), (1.2, -4), (8, 4), (8, 11), (-0.8, 11), (-1.2, 7.0), (-2.4, 4.2), (-4.4, 3.4), (-6.2, 2.4), (-8, 2.4)]),
    strands=dict(up=[((-3, 3), (-3.5, 7)), ((0, 2), (0, 9)), ((3, 3), (3.5, 7))], side=[((2, 4), (3.5, 8))], down=[]),
    hl=dict(down=[((-4.2, 1.0), (-2, 0.2)), ((2.4, 0.0), (4.0, 0.5))], up=[((-4.5, 3), (-2, 0.6))], side=[((-3, 0.6), (0.5, 0.0))]),
)


def reyn_torso_front(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    # chest plate (lighter) and shoulder pads
    plate = g.poly([(hx - 3, top + 1), (hx + 3, top + 1), (hx + 2.4, top + 5.2), (hx - 2.4, top + 5.2)]) & tm
    c.fill(plate, P.m_acc, hi=True)
    for s in (-1, 1):
        pad = g.ell(hx + s * 5.0, top + 1.6, 2.0, 1.6)
        c.fill(pad, P.m_cloth, hi=True)
    belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 5)
    belt_row(c, g, hx, top + ch.TL - 2, tm, P.m_belt, 5, P.m_belt.sh)


def reyn_torso_back(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    for s in (-1, 1):
        pad = g.ell(hx + s * 5.0, top + 1.6, 2.0, 1.6)
        c.fill(pad, P.m_cloth, hi=True)
    belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 5)
    belt_row(c, g, hx, top + ch.TL - 2, tm, P.m_belt, 5, P.m_belt.sh)
    plate = g.rect(int(hx - 3), int(top + 2), int(hx + 2), int(top + 5)) & tm
    c.fill(plate, P.m_acc, hi=True)


def reyn_torso_side(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    belt_row(c, g, hx + 0.3, top + ch.TL - 3, tm, P.m_belt, 4)
    belt_row(c, g, hx + 0.3, top + ch.TL - 2, tm, P.m_belt, 4, P.m_belt.sh)
    pad = g.ell(hx, top + 1.8, 2.2, 1.7)
    c.fill(pad, P.m_cloth, hi=True)


def make_reyn():
    P = palette("reyn", "#3a2024", "#4c2216",
                ("#ffdcb2", "#e8aa78", "#b86e68"), ("#e8804c", "#b84a2a", "#762a2c"),
                ("#ffc062", "#e08a34", "#9a5030"), ("#d4d4e4", "#7c7c9c"), ("#4a4864", "#2c2a40"))
    P.mat("belt", "l", "l_s", "ol_d", "ol_d")
    P.mat("boots", "a", "a_s", "ol_d", "ol_d", "ol_d")
    P.mat("acc", "a", "a", "a_s", "ol_c", "a_s")
    ch = Char("reyn", P, tw=5.0, sw=3.9, armw=1.5, flare=0.4, TL=9, eye_col=None)
    ch.arm_style = lambda side: (P.m_cloth, P.m_acc)
    ch.hooks = dict(hair_front=hair_hook(REYN_HAIR), torso_deco_front=reyn_torso_front,
                    torso_deco_back=reyn_torso_back, torso_deco_side=reyn_torso_side)
    ch.weapon = lance_weapon
    return ch


def lance_weapon(c, ch, hand, mode):
    g = c.g
    P = c.pal
    x, y = hand
    shaft = g.cap((x, y + 1.5), (x - 2.5, y - 10), 0.8, 0.8)
    c.flat(shaft, P.m_acc, P["a_s"])
    tip = g.poly([(x - 2.0, y - 8), (x - 4.4, y - 10), (x - 2.5, y - 12.5)])
    c.fill(tip, P.m_acc)
    guard = g.ell(x - 0.4, y - 0.4, 2.4, 2.8)
    c.fill(guard, P.m_cloth, hi=True)


# ================================================================ FIORA
FIORA_HAIR = dict(
    tris=dict(
        down=[[(-6.2, 4), (-6.6, 10), (-4.6, 11.4), (-4.4, 6)], [(4.4, 6), (4.6, 11.4), (6.6, 10), (6.2, 4)]],
        up=[],
        side=[[(1, 9), (3.4, 11.4), (5, 8.5)]]),
    fringe=dict(
        down=[(-8, -4), (8, -4), (8, 12), (4.6, 12), (4.7, 6.2), (3.6, 4.2), (1.4, 3.4), (0.2, 4.6), (-0.6, 3.6),
              (-2.6, 3.6), (-4.2, 4.6), (-4.7, 12), (-8, 12)],
        side=[(-8, -4), (1.2, -4), (8, 4), (8, 12), (-0.8, 12), (-1.2, 7.4), (-2.2, 5.6), (-3.4, 5.0), (-4.6, 3.8), (-6.0, 2.6), (-8, 2.6)]),
    up_len=10.2,
    strands=dict(up=[((0, 0.5), (0, 8)), ((-3, 2), (-3.4, 7)), ((3, 2), (3.4, 7))], side=[((2, 4), (3, 8))], down=[((-1.2, 0.2), (-3.4, 3.2))]),
    hl=dict(down=[((-4.0, 1.6), (-1.6, 0.4)), ((1.4, 0.2), (3.8, 1.2))], up=[((-4, 2.2), (-1.2, 0.6))], side=[((-3.2, 0.8), (0.4, 0.2))]),
)


def fiora_ponytail(c, ch, view, hx, ht):
    g = c.g
    P = c.pal
    m = P.m_hair
    t = T(hx, ht)
    if view == "down":
        tail = g.poly(t([(4.6, 4.5), (6.4, 5.5), (7.0, 12), (6.2, 15.4), (4.6, 13.5), (5.2, 9)]))
        c.fill(tail, m)
    elif view == "side":
        tail = g.poly(t([(3.8, 2.6), (6.4, 4.4), (7.2, 11), (6.0, 16.4), (3.8, 12), (4.6, 8)]))
        c.fill(tail, m)
    return


def fiora_ponytail_front(c, ch, view, hx, ht):
    g = c.g
    P = c.pal
    m = P.m_hair
    t = T(hx, ht)
    if view == "up":
        tail = g.poly(t([(-1.8, 2.5), (1.8, 2.5), (2.6, 8), (3.0, 14), (1.2, 19), (-1.2, 20), (-2.6, 14), (-2.6, 8)]))
        c.fill(tail, m, hi=True, sh_t=1)
        for (p0, p1) in (((0, 6), (0.2, 17)), ((-1.2, 9), (-1.4, 16))):
            stroke(c, tail, (hx + p0[0], ht + p0[1]), (hx + p1[0], ht + p1[1]), m.sh)
        # tie
        c.flat(g.rect(int(hx) - 2, int(ht + 8), int(hx) + 1, int(ht + 8)) & tail, P.m_acc)


def fiora_torso_front(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    # white collar, white hem band, belt
    v = g.poly([(hx - 2.4, top), (hx + 2.4, top), (hx, top + 3.0)])
    c.fill(v & tm, P.m_acc, hi=False)
    belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
    hem = g.rect(int(hx - 6), int(top + ch.TL + ch.skirt - 0.4), int(hx + 5), int(top + ch.TL + ch.skirt)) & tm
    c.flat(hem, P.m_acc)


def fiora_torso_back(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
    hem = g.rect(int(hx - 6), int(top + ch.TL + ch.skirt - 0.4), int(hx + 5), int(top + ch.TL + ch.skirt)) & tm
    c.flat(hem, P.m_acc)


def fiora_torso_side(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    belt_row(c, g, hx + 0.3, top + ch.TL - 3, tm, P.m_belt, 3)
    hem = g.rect(int(hx - 4), int(top + ch.TL + ch.skirt - 0.4), int(hx + 4), int(top + ch.TL + ch.skirt)) & tm
    c.flat(hem, P.m_acc)


def make_fiora():
    P = palette("fiora", "#3a2430", "#1e4252",
                ("#ffeadb", "#fac9ab", "#d08e8c"), ("#946052", "#5e3834", "#3a2230"),
                ("#98ecea", "#4cb8cc", "#2c7690"), ("#fcf4ee", "#bcc0dc"), ("#8c5c3c", "#5a3428"))
    P.mat("belt", "a", "a_s", "c_s", "ol_d")
    P.mat("sleeve", "c_h", "c", "c_s", "ol_c", "c_s")
    P.mat("pants", "a", "a", "a_s", "ol_d", "a_s")
    P.mat("boots", "l", "l", "l_s", "ol_d", "l_s")
    ch = Char("fiora", P, tw=3.6, sw=3.0, armw=1.0, flare=1.0, skirt=1.5, TL=8, eye_col=P["hair_s"])
    ch.arm_style = lambda side: (P.m_cloth, P.m_skin)
    ch.hooks = dict(hair_back=hook_chain(fiora_ponytail), hair_front=hook_chain(hair_hook(FIORA_HAIR), fiora_ponytail_front),
                    torso_deco_front=fiora_torso_front, torso_deco_back=fiora_torso_back, torso_deco_side=fiora_torso_side)
    ch.weapon = sword_weapon
    return ch


def sword_weapon(c, ch, hand, mode):
    g = c.g
    P = c.pal
    x, y = hand
    blade = g.cap((x, y - 1), (x - 3, y - 9), 1.1, 0.5)
    c.flat(blade, P.m_acc, P["a"])
    edge = g.cap((x, y - 1.5), (x - 2.6, y - 8), 0.35)
    c.px[edge & blade] = P["skin_h"] if False else P["a"]
    c.px[blade & ~edge] = P["a_s"]
    hilt = g.cap((x + 0.6, y + 0.3), (x - 0.6, y - 1.0), 0.9)
    c.flat(hilt, P.m_hair, P["hair"])


# ================================================================ DUNBAN
DUNBAN_HAIR = dict(
    tris=dict(
        down=[[(-4.4, 1.5), (-5.8, -1.0), (-2.4, 0.2)], [(-1.6, 0.6), (0.2, -1.8), (2.0, 0.6)], [(2.0, 1.0), (5.6, -0.8), (5.2, 3)],
              [(-5.4, 4.5), (-6.6, 6.5), (-5.2, 7.4)], [(5.2, 4.2), (6.6, 6.5), (5.2, 7.6)]],
        up=[[(-4.4, 1.5), (-5.8, -1.0), (-2.4, 0.2)], [(-1.6, 0.6), (0.2, -1.8), (2.0, 0.6)], [(2.0, 1.0), (5.6, -0.8), (5.2, 3)],
            [(-3.6, 9.5), (-2.4, 12), (-0.6, 10.2)], [(1, 10), (2.6, 12), (3.6, 9.5)]],
        side=[[(-3.0, 1.0), (-4.6, -1.6), (-0.8, 0.4)], [(-0.4, 0.4), (1.4, -2.0), (3.0, 0.8)], [(3.0, 1), (6.4, 0.0), (6.0, 4)],
              [(3.5, 7), (6.6, 9.4), (3.4, 10)]]),
    fringe=dict(
        down=[(-8, -4), (8, -4), (8, 8.8), (4.9, 8.8), (4.7, 5.0), (3.4, 3.4), (2.0, 4.8), (0.8, 3.0), (-0.4, 4.6),
              (-1.8, 3.2), (-3.2, 4.8), (-4.6, 4.0), (-4.9, 8.8), (-8, 8.8)],
        side=[(-8, -4), (1.2, -4), (8, 4), (8, 11), (-0.8, 11), (-1.2, 6.4), (-2.4, 4.4), (-3.6, 5.2), (-4.4, 3.2), (-5.8, 3.6),
              (-6.4, 2.0), (-8, 2.0)]),
    up_len=10.4,
    strands=dict(up=[((-2.6, 2), (-3, 7)), ((0.4, 1.5), (0.4, 8)), ((3, 3), (3.4, 7))], side=[((2, 3), (3.2, 8))], down=[]),
    hl=dict(down=[((-4.0, 1.4), (-2, 0.6)), ((2.0, 0.2), (3.6, 0.8))], up=[((-4.2, 3), (-2, 0.6))], side=[((-3, 0.4), (0.4, 0.0))]),
)


def dunban_scarf(c, ch, hx, top, tm, view="down"):
    g = c.g
    P = c.pal
    sc = P.m_acc
    ring = g.ell(hx, top + 0.6, 4.2, 1.9)
    c.fill(ring, sc, hi=True)
    if view == "down":
        # knot + hanging tail on the viewer's right
        tail = g.poly([(hx + 1.2, top + 1.5), (hx + 3.4, top + 1.5), (hx + 3.8, top + 6.5), (hx + 2.4, top + 7.5), (hx + 1.0, top + 6.5)])
        c.fill(tail, sc, hi=True)
    elif view == "up":
        tail = g.poly([(hx - 2.8, top + 1.5), (hx + 1.0, top + 1.5), (hx + 1.6, top + 7.5), (hx - 0.4, top + 8.8), (hx - 2.0, top + 7)])
        c.fill(tail, sc, hi=True)


def dunban_front(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
    # chest strap
    for k in range(5):
        c.setpx(int(hx - 3 + k), int(top + 2 + k), P.m_belt.base) if (hx - 3 + k) < hx + 2 else None
    dunban_scarf(c, ch, hx, top, tm, "down")


def dunban_back(c, ch, hx, top, tm):
    belt_row(c, c.g, hx, top + ch.TL - 3, tm, c.pal.m_belt, 4)
    dunban_scarf(c, ch, hx, top, tm, "up")


def dunban_side(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    belt_row(c, g, hx + 0.3, top + ch.TL - 3, tm, P.m_belt, 3)
    ring = g.ell(hx + 0.4, top + 0.6, 3.2, 1.9)
    c.fill(ring, P.m_acc, hi=True)
    tail = g.poly([(hx + 1.5, top + 0.5), (hx + 4.6, top + 1.0), (hx + 6.2, top + 3.4), (hx + 4.6, top + 3.0), (hx + 2.2, top + 2.4)])
    c.fill(tail, P.m_acc, hi=True)


def make_dunban():
    P = palette("dunban", "#2a2034", "#1c1a2c",
                ("#f6caa0", "#dc9e74", "#a8666c"), ("#9ca0c0", "#40405e", "#262640"),
                ("#5a5a78", "#3c3c56", "#26263a"), ("#ea5c4a", "#a82c3e"), ("#d8d8ea", "#9a98ba"))
    # l/l_s = bandage
    P.mat("belt", "hair", "hair", "hair_s", "ol_d")
    P.mat("pants", "c", "c", "c_s", "ol_d", "c_s")
    P.mat("boots", "c_h", "c", "hair_s", "ol_d", "hair_s")
    P.mat("band", "l", "l", "l_s", "ol_d", "l_s")
    ch = Char("dunban", P, tw=4.2, sw=3.5, armw=1.2, eye_col=None)
    ch.arm_style = lambda side: ((P.m_band, P.m_band) if side < 0 else (P.m_cloth, P.m_cloth))
    ch.hooks = dict(hair_front=hair_hook(DUNBAN_HAIR), torso_deco_front=dunban_front,
                    torso_deco_back=dunban_back, torso_deco_side=dunban_side)
    ch.weapon = sword_weapon_d
    return ch


def sword_weapon_d(c, ch, hand, mode):
    g = c.g
    P = c.pal
    x, y = hand
    blade = g.cap((x, y - 1), (x - 3, y - 10), 1.2, 0.5)
    c.flat(blade, P.m_band, P["l"])
    c.px[blade & (c.g.cx > x - 1.2 - (y - c.g.cy) * 0.1)] = P["l_s"]
    hilt = g.cap((x + 0.6, y + 0.3), (x - 0.6, y - 1.0), 0.9)
    c.flat(hilt, P.m_hair, P["hair"])


# ================================================================ DICKSON
DICKSON_HAIR = dict(
    tris=dict(down=[[(-5.6, 3), (-6.4, 7), (-5.0, 8)], [(5.0, 3), (6.4, 7), (5.6, 8)]], up=[], side=[]),
    fringe=dict(
        down=[(-8, -4), (8, -4), (8, 8.6), (4.9, 8.6), (4.7, 5.0), (3.0, 3.8), (0.0, 3.0), (-3.0, 3.8),
              (-4.6, 5.0), (-4.9, 8.6), (-8, 8.6)],
        side=[(-8, -4), (1.2, -4), (8, 4), (8, 10.6), (-0.8, 10.6), (-1.2, 6.2), (-2.6, 4.2), (-4.6, 3.2), (-6.2, 2.8), (-8, 2.8)]),
    up_len=10.2,
    strands=dict(up=[((0, 1), (0, 9)), ((-3, 2), (-3.6, 8)), ((3, 2), (3.6, 8))], side=[((2, 2), (3, 8))], down=[((-2, 0.4), (-3.4, 2.6))]),
    hl=dict(down=[((-4, 1.4), (-1, 0.6))], up=[((-4, 2.4), (-1.4, 0.8))], side=[((-3, 0.6), (0.4, 0.2))]),
)


def dickson_face(c, ch, view, hx, ht, expr):
    g = c.g
    P = c.pal
    m = P.m_hair
    if view == "down":
        for x in (int(hx) - 2, int(hx) - 1, int(hx), int(hx) + 1):
            c.setpx(x, int(ht + 9), m.base)
        c.setpx(int(hx) - 1, int(ht + 11), m.base)
        c.setpx(int(hx), int(ht + 11), m.base)
        c.setpx(int(hx) - 1, int(ht + 12), m.sh)
        c.setpx(int(hx), int(ht + 12), m.sh)
    elif view == "side":
        c.setpx(int(hx - 5), int(ht + 9), m.base)
        c.setpx(int(hx - 4), int(ht + 9), m.base)
        c.setpx(int(hx - 4), int(ht + 11), m.base)
        c.setpx(int(hx - 3), int(ht + 12), m.sh)
        c.setpx(int(hx - 4), int(ht + 12), m.sh)


def uniform_front(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
    c.setpx(int(hx), int(top + ch.TL - 3), P["a"])
    c.setpx(int(hx) - 1, int(top + ch.TL - 3), P["a"])
    # collar + buttons
    v = g.poly([(hx - 2.4, top), (hx + 2.4, top), (hx, top + 2.4)])
    c.fill(v & tm, P.m_acc, hi=False)
    for yy in (top + 3, top + 5):
        c.setpx(int(hx) - 1, int(yy), P["a"])


def uniform_back(c, ch, hx, top, tm):
    belt_row(c, c.g, hx, top + ch.TL - 3, tm, c.pal.m_belt, 4)


def uniform_side(c, ch, hx, top, tm):
    belt_row(c, c.g, hx + 0.3, top + ch.TL - 3, tm, c.pal.m_belt, 3)


def make_dickson():
    P = palette("dickson", "#2e2a24", "#3a3a20",
                ("#f2d0a0", "#d8a474", "#a8706a"), ("#a08a78", "#5e4a44", "#3a2c2c"),
                ("#d4cc7c", "#a2a050", "#66663a"), ("#f0e090", "#9a8a44"), ("#5a4a3c", "#38302a"))
    P.mat("belt", "l", "l", "l_s", "ol_d")
    P.mat("pants", "c", "c", "c_s", "ol_d", "c_s")
    P.mat("boots", "l", "l", "l_s", "ol_d", "l_s")
    P.mat("acc", "a", "a", "a_s", "ol_c", "a_s")
    ch = Char("dickson", P, tw=4.2, sw=3.5, armw=1.2, eye_col=None)
    ch.arm_style = lambda side: (P.m_cloth, P.m_cloth)
    ch.hooks = dict(hair_front=hair_hook(DICKSON_HAIR), torso_deco_front=uniform_front, torso_deco_back=uniform_back,
                    torso_deco_side=uniform_side, face_deco=dickson_face)
    return ch


# ================================================================ NPCs
NPCA_HAIR = dict(   # older man: bald crown, white side hair
    bald=True,
    tris=dict(down=[], up=[], side=[]),
    fringe=dict(down=[(-8, 4.6), (-4.2, 4.6), (-4.2, 3.8), (-5.4, 3.0), (-8, 3.0)] and
                [(-8, 3.8), (-5.2, 3.8), (-4.6, 5.6), (-4.8, 9), (-8, 9)],
                side=[(-8, 20), (-8, 20), (8, 20)] and [(0.2, 4.2), (8, 4.2), (8, 11), (-0.8, 11), (-0.6, 7)]),
    up_len=10.2,
    strands=dict(up=[((-3, 5), (-3, 9)), ((3, 5), (3, 9))], side=[((2.5, 5), (3, 9))], down=[]),
    hl=dict(down=[], up=[((-4, 3), (-2, 1.2))], side=[]),
)


def npca_hair_down(c, ch, view, hx, ht):
    # custom: side tufts + bald scalp; builds on generic hook then adds the right-hand tuft
    g = c.g
    P = c.pal
    t = T(hx, ht)
    cran, face = head_masks(c, ch, view, hx, ht)
    m = P.m_hair
    if view == "down":
        c.fill(cran & ~face & (g.cy < ht + 6), P.m_skin)
        l = g.poly(t([(-6.4, 4), (-4.4, 5.0), (-4.5, 9.4), (-6.6, 8.6)]))
        r = g.poly(t([(6.4, 4), (4.4, 5.0), (4.5, 9.4), (6.6, 8.6)]))
        c.fill((l | r), m)
        # white brows
        c.setpx(int(hx) - 3, int(ht + 6), m.base); c.setpx(int(hx) - 2, int(ht + 6), m.base)
        c.setpx(int(hx) + 1, int(ht + 6), m.base); c.setpx(int(hx) + 2, int(ht + 6), m.base)
        c.fill(g.rect(int(hx) - 3, int(ht + 3), int(hx) - 2, int(ht + 3)), m, hi=False) if False else None
        # highlight on bald scalp
        c.setpx(int(hx) - 2, int(ht + 3), P.m_skin.hi); c.setpx(int(hx) - 3, int(ht + 4), P.m_skin.hi)
    elif view == "up":
        c.fill(cran & (g.cy < ht + 10), P.m_skin)
        bk = cran & (g.cy > ht + 5.5) & (g.cy < ht + 10.2)
        c.fill(bk | g.poly(t([(-6.4, 4), (-4.4, 5.0), (-4.5, 9.4), (-6.6, 8.6)])) | g.poly(t([(6.4, 4), (4.4, 5.0), (4.5, 9.4), (6.6, 8.6)])), m)
        c.setpx(int(hx) - 2, int(ht + 2), P.m_skin.hi); c.setpx(int(hx) - 3, int(ht + 3), P.m_skin.hi)
    else:
        c.fill(cran & (g.cy < ht + 10) & ~face, P.m_skin)
        bk = cran & (g.cx > hx + 0.8) & (g.cy > ht + 4.5) & (g.cy < ht + 10.6)
        c.fill(bk, m)
        c.setpx(int(hx - 1), int(ht + 3), P.m_skin.hi); c.setpx(int(hx - 2), int(ht + 4), P.m_skin.hi)


def npca_face(c, ch, view, hx, ht, expr):
    P = c.pal
    m = P.m_hair
    if view == "down":
        for x in (int(hx) - 3, int(hx) - 2, int(hx) - 1, int(hx), int(hx) + 1, int(hx) + 2):
            c.setpx(x, int(ht + 11), m.base)
        for x in (int(hx) - 2, int(hx) - 1, int(hx), int(hx) + 1):
            c.setpx(x, int(ht + 12), m.sh)
        c.setpx(int(hx) - 1, int(ht + 10), m.base); c.setpx(int(hx), int(ht + 10), m.base)
    elif view == "side":
        for x in (int(hx) - 5, int(hx) - 4, int(hx) - 3):
            c.setpx(x, int(ht + 11), m.base)
        c.setpx(int(hx) - 5, int(ht + 10), m.base)
        c.setpx(int(hx) - 4, int(ht + 12), m.sh); c.setpx(int(hx) - 3, int(ht + 12), m.sh)


def make_npc_a():
    P = palette("npc_a", "#302830", "#3e2a1e",
                ("#f4d0aa", "#dca880", "#aa7470"), ("#fcfcf8", "#d4d4e4", "#9898b8"),
                ("#a8785a", "#7e5440", "#523430"), ("#e8dcc4", "#b0a088"), ("#5a5a6e", "#383848"))
    P.mat("belt", "l", "l", "l_s", "ol_d")
    P.mat("acc", "a", "a", "a_s", "ol_c", "a_s")
    ch = Char("npc_a", P, tw=4.0, sw=3.4, TL=8, LL=7, eye_col=None, mouth=P["skin_s"])
    ch.arm_style = lambda side: (P.m_acc, P.m_acc) if False else (P.m_acc, P.m_hand)
    ch.hooks = dict(hair_front=npca_hair_down, face_deco=npca_face,
                    torso_deco_front=lambda c, ch, hx, top, tm: (
                        c.fill(c.g.rect(int(hx - 1), int(top + 1), int(hx), int(top + ch.TL - 1)) & tm, P.m_acc, hi=False),
                        belt_row(c, c.g, hx, top + ch.TL - 2, tm, P.m_belt, 4)),
                    torso_deco_back=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx, top + ch.TL - 2, tm, P.m_belt, 4),
                    torso_deco_side=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx + 0.3, top + ch.TL - 2, tm, P.m_belt, 3))
    return ch


# --- npc_b : woman, bun
NPCB_HAIR = dict(
    tris=dict(down=[[(-6.2, 4), (-6.6, 9.4), (-4.8, 10), (-4.4, 5)], [(4.4, 5), (4.8, 10), (6.6, 9.4), (6.2, 4)],
                    [(-2.4, 1.0), (-2.2, -2.2), (2.2, -2.2), (2.4, 1.0)]],
              up=[[(-2.4, 1.0), (-2.2, -2.4), (2.2, -2.4), (2.4, 1.0)]],
              side=[[(1.2, 1.0), (1.4, -2.4), (5.0, -2.2), (5.0, 1.4)]]),
    fringe=dict(
        down=[(-8, -4), (8, -4), (8, 10.5), (4.7, 10.5), (4.6, 6.0), (3.2, 3.6), (0.8, 3.2), (-0.8, 4.4), (-2.4, 3.6),
              (-4.4, 5.2), (-4.7, 10.5), (-8, 10.5)],
        side=[(-8, -4), (1.2, -4), (8, 4), (8, 12.5), (-0.8, 12.5), (-1.2, 7.0), (-2.4, 5.2), (-3.6, 4.0), (-5.4, 3.2), (-6.4, 2.8), (-8, 2.8)]),
    up_len=13.2,
    strands=dict(up=[((0, 1), (0, 12)), ((-3, 3), (-3.4, 11)), ((3, 3), (3.4, 11))], side=[((2, 3), (3, 10))], down=[((-1.4, 0.4), (-3, 2.8))]),
    hl=dict(down=[((-3.8, 1.4), (-1.4, 0.4))], up=[((-4.2, 2.4), (-1.4, 0.4))], side=[((-3, 0.8), (0.6, 0.0))]),
)


def make_npc_b():
    P = palette("npc_b", "#3a2428", "#3a2840",
                ("#ffe4cc", "#f6c4a2", "#cc8886"), ("#d8905a", "#a8563a", "#6e3030"),
                ("#9ee0b4", "#5ab88c", "#30806c"), ("#fff4e4", "#c8bcc8"), ("#a06a48", "#6a4030"))
    P.mat("belt", "a", "a", "a_s", "ol_d")
    P.mat("pants", "l", "l", "l_s", "ol_d", "l_s")
    ch = Char("npc_b", P, tw=3.8, sw=3.0, armw=1.0, flare=1.0, skirt=3.0, TL=8, LL=8, eye_col=None)
    ch.arm_style = lambda side: (P.m_cloth, P.m_skin)

    def front(c, ch, hx, top, tm):
        apron = c.g.poly([(hx - 2.5, top + 2), (hx + 2.5, top + 2), (hx + 3.6, top + ch.TL + ch.skirt), (hx - 3.6, top + ch.TL + ch.skirt)]) & tm
        c.fill(apron, P.m_acc, hi=False)
        belt_row(c, c.g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
    ch.hooks = dict(hair_front=hair_hook(NPCB_HAIR), torso_deco_front=front,
                    torso_deco_back=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx, top + ch.TL - 3, tm, P.m_belt, 4),
                    torso_deco_side=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx + 0.3, top + ch.TL - 3, tm, P.m_belt, 3))
    return ch


# --- npc_c : kid
NPCC_HAIR = dict(
    tris=dict(
        down=[[(-4.4, 1.5), (-6.0, -2.0), (-1.8, 0.4)], [(-1.4, 0.8), (0.6, -3.0), (2.4, 0.8)], [(2.0, 0.8), (6.0, -1.4), (5.0, 2.6)],
              [(-5.6, 3.6), (-6.8, 5.6), (-5.2, 6.8)], [(5.4, 3.6), (6.8, 5.6), (5.2, 6.8)]],
        up=[[(-4.4, 1.5), (-6.0, -2.0), (-1.8, 0.4)], [(-1.4, 0.8), (0.6, -3.0), (2.4, 0.8)], [(2.0, 0.8), (6.0, -1.4), (5.0, 2.6)],
            [(-5.6, 3.6), (-6.8, 5.6), (-5.2, 6.8)], [(5.4, 3.6), (6.8, 5.6), (5.2, 6.8)]],
        side=[[(-3.2, 1.0), (-5.0, -2.0), (-0.8, 0.4)], [(-0.4, 0.4), (1.6, -2.8), (3.2, 0.8)], [(3.0, 1), (6.6, -1.2), (6.4, 3)],
              [(4.4, 5), (7.0, 6), (4.6, 8)]]),
    fringe=dict(
        down=[(-8, -4), (8, -4), (8, 8), (4.9, 8), (4.7, 5), (3.2, 3.6), (1.8, 5.0), (0.2, 3.4), (-1.2, 5.0), (-2.8, 3.4), (-4.4, 5), (-4.9, 8), (-8, 8)],
        side=[(-8, -4), (1.2, -4), (8, 4), (8, 10), (-0.8, 10), (-1.2, 6.4), (-2.4, 4.2), (-3.6, 5.0), (-4.4, 3.2), (-6.2, 3.0), (-8, 2.6)]),
    up_len=9.4,
    strands=dict(up=[((0, 1), (0, 8)), ((-3, 3), (-3.4, 7)), ((3, 3), (3.4, 7))], side=[((2, 3), (3, 8))], down=[]),
    hl=dict(down=[((-4, 1.2), (-1.6, 0.4)), ((2.2, 0.0), (4.0, 0.6))], up=[((-4.2, 2.6), (-1.6, 0.4))], side=[((-3, 0.4), (0.6, 0.0))]),
)


def make_npc_c():
    P = palette("npc_c", "#34242c", "#1e3a2a",
                ("#ffe0bc", "#f2b88a", "#c47a74"), ("#e8c070", "#b88444", "#7a4c32"),
                ("#9ce06c", "#5cb04c", "#2e7a4a"), ("#fff0d8", "#c8b8a8"), ("#4a68b8", "#2a3a78"))
    P.mat("belt", "l", "l", "l_s", "ol_d")
    P.mat("pants", "l", "l", "l_s", "ol_d", "l_s")
    P.mat("boots", "a", "a_s", "l_s", "ol_d", "l_s")
    ch = Char("npc_c", P, tw=3.6, sw=3.0, armw=1.0, TL=6, LL=6, eye_col=P["l"])
    ch.arm_style = lambda side: (P.m_cloth, P.m_cloth)
    ch.hooks = dict(hair_front=hair_hook(NPCC_HAIR),
                    torso_deco_front=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx, top + ch.TL - 2, tm, P.m_belt, 4),
                    torso_deco_back=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx, top + ch.TL - 2, tm, P.m_belt, 4),
                    torso_deco_side=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx + 0.3, top + ch.TL - 2, tm, P.m_belt, 3))
    return ch


# --- npc_d : soldier with helmet
def helmet_hook(c, ch, view, hx, ht):
    g = c.g
    P = c.pal
    m = P.m_hair   # helmet metal
    t = T(hx, ht)
    cran, face = head_masks(c, ch, view, hx, ht)
    if view == "down":
        dome = cran & (g.cy < ht + 6.4)
        guard = g.poly(t([(-6.2, 5.0), (-4.6, 5.0), (-4.6, 10.4), (-5.8, 10.0), (-6.4, 7.5)])) | \
            g.poly(t([(6.2, 5.0), (4.6, 5.0), (4.6, 10.4), (5.8, 10.0), (6.4, 7.5)]))
        top = g.poly(t([(-0.9, -0.6), (0.9, -0.6), (1.6, 0.8), (-1.6, 0.8)]))
        c.fill(dome | guard | top, m, hi=True, sh_t=1)
        # brim band
        c.flat(g.rect(int(hx - 6), int(ht + 5), int(hx + 5), int(ht + 5)) & dome, P.m_acc)
        # nose guard
        c.flat(g.rect(int(hx) - 1, int(ht + 5), int(hx), int(ht + 8)), m, m.sh)
        c.setpx(int(hx) - 1, int(ht + 5), m.hi); c.setpx(int(hx), int(ht + 5), m.hi)
    elif view == "up":
        full = (cran & (g.cy < ht + 10)) | g.poly(t([(-0.9, -0.6), (0.9, -0.6), (1.6, 0.8), (-1.6, 0.8)]))
        c.fill(full, m, hi=True, sh_t=1)
        c.flat(g.rect(int(hx - 6), int(ht + 7), int(hx + 5), int(ht + 7)) & full, P.m_acc)
        c.px[g.cap((hx, ht + 1), (hx, ht + 7), 0.4) & full] = m.sh
    else:
        dome = (cran & (g.cy < ht + 6.4)) | (cran & (g.cx > hx + 0.5) & (g.cy < ht + 10)) | g.poly(t([(-0.9, -0.6), (0.9, -0.6), (1.6, 0.8), (-1.6, 0.8)]))
        c.fill(dome, m, hi=True, sh_t=1)
        c.flat(g.rect(int(hx - 6), int(ht + 5), int(hx + 5), int(ht + 5)) & dome, P.m_acc)
        c.px[g.cap((hx + 3, ht + 6), (hx + 3, ht + 10), 0.4) & dome] = m.sh


def make_npc_d():
    P = palette("npc_d", "#2a2c3c", "#1c2c44",
                ("#f4cca4", "#daa27c", "#a86c6c"), ("#d0e4f0", "#8aa8c8", "#5470a0"),
                ("#78a8dc", "#4a78b8", "#2e4c88"), ("#f0d070", "#b08a38"), ("#44506c", "#2a3048"))
    P.mat("belt", "a", "a_s", "l_s", "ol_d")
    P.mat("pants", "l", "l", "l_s", "ol_d", "l_s")
    P.mat("boots", "l", "l_s", "ol_c", "ol_d", "ol_c")
    P.mat("acc", "a", "a", "a_s", "ol_c", "a_s")
    ch = Char("npc_d", P, tw=4.4, sw=3.6, armw=1.2, eye_col=None)
    ch.arm_style = lambda side: (P.m_cloth, P.m_hand if False else P.m_cloth)

    def front(c, ch, hx, top, tm):
        g = c.g
        plate = g.poly([(hx - 3, top + 1), (hx + 3, top + 1), (hx + 2.4, top + 5.2), (hx - 2.4, top + 5.2)]) & tm
        c.fill(plate, P.m_cloth, hi=True)
        c.flat(g.rect(int(hx) - 1, int(top + 1), int(hx), int(top + 5)) & tm, P.m_acc)
        belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
        for s in (-1, 1):
            c.fill(g.ell(hx + s * 5.0, top + 1.6, 1.9, 1.5), P.m_cloth, hi=True)
    ch.hooks = dict(hair_front=helmet_hook, torso_deco_front=front,
                    torso_deco_back=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx, top + ch.TL - 3, tm, P.m_belt, 4),
                    torso_deco_side=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx + 0.3, top + ch.TL - 3, tm, P.m_belt, 3))
    return ch


# ================================================================ MELIA / SHARLA / EGIL
def _woman(name, skin, hair, cloth, acc, low, flare, skirt, apron=True):
    P = palette(name, "#34283a", "#2c3a40", skin, hair, cloth, acc, low)
    P.mat("belt", "a", "a", "a_s", "ol_d")
    P.mat("pants", "l", "l", "l_s", "ol_d", "l_s")
    ch = Char(name, P, tw=3.8, sw=3.0, armw=1.0, flare=flare, skirt=skirt, TL=8, LL=8, eye_col=None)
    ch.arm_style = lambda side: (P.m_cloth, P.m_skin)

    def front(c, ch, hx, top, tm):
        if apron:
            ap = c.g.poly([(hx - 2.0, top + 2), (hx + 2.0, top + 2), (hx + 3.0, top + ch.TL + ch.skirt),
                           (hx - 3.0, top + ch.TL + ch.skirt)]) & tm
            c.fill(ap, P.m_acc, hi=False)
        belt_row(c, c.g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
    ch.hooks = dict(hair_front=hair_hook(NPCB_HAIR), torso_deco_front=front,
                    torso_deco_back=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx, top + ch.TL - 3, tm, P.m_belt, 4),
                    torso_deco_side=lambda c, ch, hx, top, tm: belt_row(c, c.g, hx + 0.3, top + ch.TL - 3, tm, P.m_belt, 3))
    return ch


def make_melia():
    return _woman("melia", ("#fff0dc", "#f8d2b0", "#cc9490"), ("#fff4a0", "#ecc65c", "#b08a3c"),
                  ("#f2fff4", "#a8e4bc", "#5aa88c"), ("#ffe890", "#c89a3a"), ("#8a74b0", "#5a4a80"), 1.2, 3.6)


def make_sharla():
    return _woman("sharla", ("#ffe6d0", "#f4c4a0", "#c68682"), ("#d8908a", "#a4605e", "#6a3a40"),
                  ("#e8fff0", "#90d0a0", "#4a8a6a"), ("#fff8e8", "#c8c0b0"), ("#7a5a44", "#4a3830"), 0.4, 1.4)


def make_egil():
    P = palette("egil", "#201a28", "#2a2030",
                ("#e8c8a8", "#c89c78", "#946a6a"), ("#5a5a6e", "#34344a", "#1e1e30"),
                ("#6a4a7a", "#3e2a52", "#241a34"), ("#e8d078", "#9a8238"), ("#2c2a3c", "#1a1824"))
    P.mat("belt", "l", "l", "l_s", "ol_d")
    P.mat("pants", "c", "c", "c_s", "ol_d", "c_s")
    P.mat("boots", "l", "l", "l_s", "ol_d", "l_s")
    P.mat("acc", "a", "a", "a_s", "ol_c", "a_s")
    ch = Char("egil", P, tw=4.4, sw=3.6, armw=1.2, eye_col=None)
    ch.arm_style = lambda side: (P.m_cloth, P.m_cloth)
    ch.hooks = dict(hair_front=hair_hook(DICKSON_HAIR), torso_deco_front=uniform_front, torso_deco_back=uniform_back,
                    torso_deco_side=uniform_side, face_deco=dickson_face)
    return ch


ALL_HEROES = ["shulk", "reyn", "fiora", "dunban"]
ALL_NPCS = ["dickson", "npc_a", "npc_b", "npc_c", "npc_d", "melia", "sharla", "egil"]
