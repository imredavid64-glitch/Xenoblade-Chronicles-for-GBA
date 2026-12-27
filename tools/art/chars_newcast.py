"""Original expansion cast: TESS (long-range marksman / field medic, rifle-blade, teal-and-cream travelling coat)
and PIP (small round quillmole tinkerer with an oversized wrench-hammer).

Tess reuses the shared overworld / battle / portrait machinery via hooks.  Pip is a non-humanoid creature, so it has
its own compact drawer that renders at all three scales (16x32 overworld, 32x32 battle, 64x64 portrait)."""
import math
import numpy as np
from chars_kit import Pal, Canvas, G, shift, dilate4, erode4
import chars_overworld as ow
from chars_overworld import Char, T, head_masks, Pose
import chars_roster as ro
from chars_roster import palette, hair_hook, hook_chain, belt_row, stroke
import chars_battle as bt


# =====================================================================  TESS  (overworld)

TESS_HAIR = dict(
    tris=dict(
        down=[[(-6.0, 3.5), (-6.6, 10.5), (-4.4, 11.0), (-4.4, 6)], [(4.4, 6), (4.9, 10.0), (6.4, 9.2), (6.0, 3.5)]],
        up=[],
        side=[[(1.5, 8.5), (3.6, 11.0), (5.2, 8.0)]]),
    fringe=dict(
        # side-swept fringe: long to the viewer's left, short over the right brow
        down=[(-8, -4), (8, -4), (8, 11), (4.8, 11), (4.6, 5.6), (3.0, 3.8), (0.6, 3.2), (-1.8, 4.0), (-3.4, 5.4), (-4.2, 7.4),
              (-4.7, 11), (-8, 11)],
        side=[(-8, -4), (1.2, -4), (8, 4), (8, 11), (-0.8, 11), (-1.2, 7.0), (-2.6, 5.4), (-4.4, 4.4), (-6.0, 3.6), (-8, 3.6)]),
    up_len=10.0,
    strands=dict(up=[((0, 0.5), (0.4, 8)), ((-3, 2), (-3.4, 7)), ((3, 2), (3.4, 7))], side=[((2, 4), (3, 8))],
                 down=[((-2.0, 0.2), (-3.4, 4.2))]),
    hl=dict(down=[((-4.0, 1.6), (-1.6, 0.4)), ((1.4, 0.2), (3.8, 1.2))], up=[((-4, 2.2), (-1.2, 0.6))],
            side=[((-3.2, 0.8), (0.4, 0.2))]),
)


def tess_braid(c, ch, view, hx, ht):
    """low side braid, tied with a cream band; drawn behind the head"""
    g = c.g
    P = c.pal
    m = P.m_hair
    t = T(hx, ht)
    if view == "down":
        braid = g.poly(t([(-7.4, 6.0), (-5.4, 6.0), (-5.0, 12), (-5.6, 17.6), (-7.2, 17.6), (-7.8, 12)]))
        c.fill(braid, m, hi=True, sh=True)
        for yy in (9, 12, 15):
            c.setpx(int(hx - 6.4), int(ht + yy), m.sh)
            c.setpx(int(hx - 5.6), int(ht + yy + 1), m.sh)
        c.flat(g.rect(int(hx - 7.4), int(ht + 17), int(hx - 5.4), int(ht + 17)) & braid, P.m_acc)
    elif view == "side":
        braid = g.poly(t([(3.6, 3.0), (6.4, 4.4), (7.0, 11), (6.4, 17.4), (4.6, 17.4), (4.4, 10)]))
        c.fill(braid, m, hi=True, sh=True)
        for yy in (8, 11, 14):
            c.setpx(int(hx + 5), int(ht + yy), m.sh)
        c.flat(g.rect(int(hx + 4.4), int(ht + 17), int(hx + 6.4), int(ht + 17)) & braid, P.m_acc)
    elif view == "up":
        braid = g.poly(t([(1.2, 3.0), (4.4, 4.0), (4.8, 11), (4.2, 18), (2.4, 18), (2.0, 10)]))
        c.fill(braid, m, hi=True, sh=True)
        for yy in (9, 12, 15):
            c.setpx(int(hx + 3), int(ht + yy), m.sh)
        c.flat(g.rect(int(hx + 2), int(ht + 17), int(hx + 4), int(ht + 17)) & braid, P.m_acc)


def tess_goggles(c, ch, view, hx, ht):
    """flight goggles pushed up onto the forehead: dark strap, brown rims, pale-teal lenses"""
    g = c.g
    P = c.pal
    cran, face = head_masks(c, ch, view, hx, ht)
    y = int(ht + 2)
    strap = g.rect(int(hx - 7), y, int(hx + 6), y + 1) & cran
    c.flat(strap, P.m_acc, P["l_s"])
    lens = P["c_h"]
    if view == "down":
        for ox in (-2.7, 2.3):
            rim = g.ell(hx + ox, ht + 2.0, 2.3, 1.9)
            c.flat(rim, P.m_acc, P["l"])
            c.flat(g.ell(hx + ox, ht + 2.0, 1.4, 1.0), P.m_acc, lens)
            c.setpx(int(hx + ox - 0.5), int(ht + 1.5), P["a"])
    elif view == "side":
        rim = g.ell(hx - 2.4, ht + 2.0, 2.4, 1.9)
        c.flat(rim, P.m_acc, P["l"])
        c.flat(g.ell(hx - 2.4, ht + 2.0, 1.5, 1.0), P.m_acc, lens)
        c.setpx(int(hx - 3), int(ht + 1.5), P["a"])
    else:
        c.flat(g.rect(int(hx - 1), y, int(hx), y + 1) & cran, P.m_acc, P["l"])   # strap buckle


def tess_torso_front(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    # cream scarf / collar wrap
    sc = g.poly([(hx - 3.2, top - 0.4), (hx + 3.2, top - 0.4), (hx + 2.6, top + 2.6), (hx - 2.6, top + 2.6)]) & tm
    c.fill(sc, P.m_acc, hi=True)
    # scarf tail over the left chest
    c.flat(g.rect(int(hx - 3), int(top + 2), int(hx - 2), int(top + 5)) & tm, P.m_acc, P["a"])
    # cream placket
    c.flat(g.rect(int(hx), int(top + 3), int(hx), int(top + ch.TL + ch.skirt - 1)) & tm, P.m_acc, P["a"])
    belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
    # pouch on the right hip
    c.flat(g.rect(int(hx + 2), int(top + ch.TL - 2), int(hx + 3), int(top + ch.TL)) & tm, P.m_acc, P["l"])
    hem = g.rect(int(hx - 6), int(top + ch.TL + ch.skirt - 0.4), int(hx + 5), int(top + ch.TL + ch.skirt)) & tm
    c.flat(hem, P.m_acc, P["a_s"])


def tess_torso_back(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    # slung rifle-blade: diagonal barrel, dark sling strap, short blade tip above the shoulder
    strap = g.cap((hx - 3.6, top + 0.6), (hx + 3.0, top + ch.TL - 1), 0.5) & tm
    c.flat(strap, P.m_acc, P["l_s"])
    barrel = g.cap((hx + 3.8, top - 1.4), (hx - 2.8, top + ch.TL + 1.6), 0.8)
    c.flat(barrel, P.m_acc, P["a_s"])
    c.px[g.cap((hx + 3.8, top - 1.4), (hx + 3.0, top + 0.8), 0.5)] = P["c_h"]   # muzzle glow
    stock = g.cap((hx - 2.4, top + ch.TL - 0.4), (hx - 3.0, top + ch.TL + 2.0), 1.3)
    c.flat(stock, P.m_acc, P["l"])
    belt_row(c, g, hx, top + ch.TL - 3, tm, P.m_belt, 4)
    hem = g.rect(int(hx - 6), int(top + ch.TL + ch.skirt - 0.4), int(hx + 5), int(top + ch.TL + ch.skirt)) & tm
    c.flat(hem, P.m_acc, P["a_s"])


def tess_torso_side(c, ch, hx, top, tm):
    g = c.g
    P = c.pal
    belt_row(c, g, hx + 0.3, top + ch.TL - 3, tm, P.m_belt, 3)
    c.flat(g.rect(int(hx - 1), int(top - 0.4), int(hx + 2), int(top + 1.8)) & tm, P.m_acc, P["a"])   # scarf
    c.flat(g.rect(int(hx - 1), int(top + ch.TL - 2), int(hx), int(top + ch.TL)) & tm, P.m_acc, P["l"])   # pouch
    hem = g.rect(int(hx - 4), int(top + ch.TL + ch.skirt - 0.4), int(hx + 4), int(top + ch.TL + ch.skirt)) & tm
    c.flat(hem, P.m_acc, P["a_s"])


def tess_back_item(c, ch, hx, top):
    """rifle-blade slung on the back, seen edge-on behind the torso in the side view"""
    g = c.g
    P = c.pal
    barrel = g.cap((hx + 3.6, top - 2.4), (hx + 3.0, top + ch.TL + 2.4), 0.9)
    c.flat(barrel, P.m_acc, P["a_s"])
    c.flat(g.cap((hx + 3.5, top - 2.2), (hx + 3.3, top - 0.4), 0.6), P.m_acc, P["c_h"])
    c.flat(g.cap((hx + 3.0, top + ch.TL), (hx + 2.6, top + ch.TL + 3.0), 1.3), P.m_acc, P["l"])


def tess_weapon(c, ch, hand, mode):
    """rifle-blade raised for the overworld attack frame: stock, barrel, glowing muzzle, short blade underneath"""
    g = c.g
    P = c.pal
    x, y = hand
    stock = g.cap((x + 2.6, y + 1.6), (x + 0.6, y + 0.4), 1.2)
    c.flat(stock, P.m_acc, P["l"])
    barrel = g.cap((x + 1.0, y + 0.2), (x - 5.4, y - 3.6), 0.85)
    c.flat(barrel, P.m_acc, P["a_s"])
    c.px[g.cap((x - 4.2, y - 3.0), (x - 5.6, y - 3.8), 0.7)] = P["c_h"]
    blade = g.cap((x - 2.0, y - 1.2), (x - 6.2, y - 0.4), 0.55, 0.25)
    c.flat(blade, P.m_acc, P["a"])


def make_tess():
    P = palette("tess", "#23303c", "#123c44",
                ("#ffe8d2", "#f4c8a8", "#c88c7c"), ("#c8b4a0", "#8c7466", "#56443f"),
                ("#5fd0b0", "#1f8a7a", "#124c52"), ("#fbf1da", "#c6b68e"), ("#80563a", "#4c3226"))
    P.mat("belt", "l", "l", "l_s", "ol_d", "l_s")
    P.mat("pants", "l_s", "l_s", "ol_c", "ol_d", "ol_c")
    P.mat("boots", "l", "l", "l_s", "ol_d", "l_s")
    P.mat("sleeve", "c_h", "c", "c_s", "ol_c", "c_s")
    ch = Char("tess", P, tw=3.8, sw=3.2, armw=1.05, flare=1.2, skirt=2.6, TL=8, LL=8, eye_col=P["c_s"])
    ch.arm_style = lambda side: (P.m_cloth, P.m_cloth)
    ch.hooks = dict(hair_back=tess_braid, hair_front=hair_hook(TESS_HAIR), head_deco=tess_goggles,
                    torso_deco_front=tess_torso_front, torso_deco_back=tess_torso_back,
                    torso_deco_side=tess_torso_side, back_item=tess_back_item)
    ch.weapon = tess_weapon
    return ch


# =====================================================================  TESS  (battle 32x32)

def tess_bhair(c, spec, hx, hy, pose, cran):
    g = c.g
    P = c.pal
    m = P.m_hair
    bt.head_back(c, spec, hx, hy, pose, lambda *a: None)
    hair = cran & (g.cy < hy + 5.4)
    hair |= g.ell(hx - 0.5, hy + 0.6, 6.2, 5.6) & cran          # bob
    braid = g.poly([(hx - 5.8, hy + 2.5), (hx - 3.4, hy + 3.5), (hx - 3.2, hy + 10), (hx - 4.0, hy + 14.5), (hx - 6.0, hy + 14.5), (hx - 6.6, hy + 9)])
    c.fill(braid, m, hi=True, sh=True)
    for yy in (7, 10, 13):
        c.setpx(int(hx - 4.6), int(hy + yy), m.sh)
    c.flat(g.rect(int(hx - 6), int(hy + 14), int(hx - 4), int(hy + 14)) & braid, P.m_acc, P["a"])
    c.fill(hair, m, hi=True, sh=True, sh_t=2)
    bt.face_bits(c, spec, hx, hy, pose, cran)
    for p0, p1 in [((-3.8, -3.2), (-1.2, -4.4)), ((-4.8, -0.4), (-3.6, -2.8))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & hair] = m.hi
    # goggles on the crown: dark strap and a pale lens catching the light on the right
    c.flat(g.rect(int(hx - 6), int(hy - 2), int(hx + 5), int(hy - 1)) & cran, P.m_acc, P["l_s"])
    c.flat(g.ell(hx + 3.0, hy - 2.4, 2.2, 1.8), P.m_acc, P["l"])
    c.flat(g.ell(hx + 3.0, hy - 2.4, 1.4, 1.0), P.m_acc, P["mc"])
    c.flat(g.ell(hx - 1.6, hy - 2.4, 2.0, 1.7), P.m_acc, P["l"])
    c.flat(g.ell(hx - 1.6, hy - 2.4, 1.2, 0.9), P.m_acc, P["mc"])


def tess_bdeco(c, spec, shx, shy, hipx, hipy, tm, pose):
    g = c.g
    P = c.pal
    bt.belt_back(c, spec, shx, shy, hipx, hipy, tm, pose, dy=-1.8)
    y = int(shy + 1.2)
    c.flat(g.rect(0, y, 31, y) & tm & g.rect(int(shx - 3), 0, int(shx + 2), 31), P.m_acc, P["a"])
    # cream scarf tail hanging between the shoulder blades
    sc = g.poly([(shx - 2.4, shy), (shx + 1.6, shy), (shx + 1.0, shy + 5.4), (shx - 0.6, shy + 6.4), (shx - 2.2, shy + 5)]) & tm
    c.fill(sc, P.m_acc, hi=True, sh=True)
    # sling strap + slung rifle
    st = g.cap((shx - 3.6, shy + 1.0), (hipx + 3.2, hipy - 2.0), 0.55) & tm
    c.flat(st, P.m_acc, P["l_s"])
    rf = g.cap((shx + 3.6, shy - 2.8), (hipx - 3.6, hipy - 0.6), 0.8)
    c.flat(rf & ~(g.ell(shx, shy - 4, 9, 4)), P.m_blade, P["a_s"])
    # hem trim
    if spec.skirt:
        y2 = int(hipy + spec.skirt - 0.4)
        c.flat(g.rect(0, y2, 31, y2 + 1) & tm, P.m_acc, P["a"])


def rifleblade(c, spec, hand, pose):
    g = c.g
    P = c.pal
    dx, dy = bt.wdir(pose.wang)
    L = 15.0 * pose.wlen
    x, y = hand
    nx, ny = -dy, dx
    stock = g.cap((x - dx * 4.2, y - dy * 4.2), (x - dx * 0.5, y - dy * 0.5), 1.3)
    c.fill(stock, P.m_boots, hi=True, sh=True)
    barrel = g.cap((x - dx * 0.5, y - dy * 0.5), (x + dx * L, y + dy * L), 0.9)
    c.flat(barrel, P.m_blade, P["a_s"])
    top = g.cap((x + dx * 1.0 + nx * -0.5, y + dy * 1.0 + ny * -0.5), (x + dx * (L - 1) - nx * 0.5, y + dy * (L - 1) - ny * 0.5), 0.35) & barrel
    c.px[top] = P["a"]
    grip = g.ell(x + dx * 2.5 + nx * 1.3, y + dy * 2.5 + ny * 1.3, 1.1, 1.1)
    c.flat(grip, P.m_belt, P["l_s"])
    ring = g.cap((x + dx * (L - 2.4) + nx * 1.3, y + dy * (L - 2.4) + ny * 1.3), (x + dx * (L - 2.4) - nx * 1.3, y + dy * (L - 2.4) - ny * 1.3), 0.5)
    c.flat(ring, P.m_blade, P["mc"])
    # short blade under the muzzle, glowing edge
    blade = g.poly([(x + dx * (L - 4) + nx * 1.2, y + dy * (L - 4) + ny * 1.2), (x + dx * (L + 4.0) + nx * 0.2, y + dy * (L + 4.0) + ny * 0.2),
                    (x + dx * (L - 2) + nx * 0.2, y + dy * (L - 2) + ny * 0.2)])
    c.flat(blade, P.m_blade, P["a"])
    if pose.glow:
        gl = dilate4(barrel | blade) & ~(barrel | blade) & ~c.occupied()
        c.px[gl] = P["mc"]
        c.mid[gl] = P.m_blade.id


def make_tess_bspec():
    P = bt.bpal("b_tess", [("ol", "#23303c"), ("skin_h", "#ffe8d2"), ("skin", "#f4c8a8"), ("skin_s", "#c88c7c"),
                           ("hair_h", "#c8b4a0"), ("hair", "#8c7466"), ("hair_s", "#56443f"),
                           ("c_h", "#5fd0b0"), ("c", "#1f8a7a"), ("c_s", "#124c52"),
                           ("a", "#fbf1da"), ("a_s", "#c6b68e"), ("l", "#80563a"), ("l_s", "#4c3226"), ("mc", "#9cf4ff")],
                [("skin", "skin_h", "skin", "skin_s", "ol", "skin_s"), ("hand", "skin_h", "skin", "skin_s", "ol", "skin_s"),
                 ("hair", "hair_h", "hair", "hair_s", "ol", "hair_s"), ("cloth", "c_h", "c", "c_s", "ol", "c_s"),
                 ("acc", "a", "a", "a_s", "ol", "a_s"), ("belt", "l", "l", "l_s", "ol", "l_s"),
                 ("pants", "l_s", "l_s", "ol", "ol", "ol"), ("boots", "l", "l", "l_s", "ol", "l_s"),
                 ("blade", "mc", "mc", "a_s", "ol", "a_s")])
    return bt.BSpec("tess", P, hair=tess_bhair, torso_deco=tess_bdeco, weapon=rifleblade, eye=P["c_s"],
                    arm_style=lambda side, P=P: (P.m_cloth, P.m_cloth), w_sh=4.6, w_wa=3.8, flare=0.9, skirt=3.4)


# =====================================================================  PIP  (all scales)

def pip_palette(name="pip"):
    P = Pal(name)
    for n, col in [("ol", "#2c2238"), ("fur_h", "#bccaee"), ("fur", "#8ea4d4"), ("fur_s", "#5c6cac"),
                   ("bel_h", "#fff2d4"), ("bel", "#e6c694"), ("q", "#ec7a4a"), ("q_s", "#a8442e"),
                   ("br_h", "#ffe27a"), ("br", "#d8a232"), ("st", "#d0d8e4"), ("st_s", "#78839c"),
                   ("lea", "#7c4c36"), ("lens", "#74eaf2"), ("nose", "#f48e92")]:
        P.add(n, col)
    P.mat("fur", "fur_h", "fur", "fur_s", "ol", "fur_s")
    P.mat("belly", "bel_h", "bel_h", "bel", "ol", "bel")
    P.mat("quill", "q", "q", "q_s", "ol", "q_s")
    P.mat("brass", "br_h", "br", "q_s", "ol", "q_s")
    P.mat("steel", "bel_h", "st", "st_s", "ol", "st_s")
    P.mat("lea", "lea", "lea", "ol", "ol", "ol")
    P.mat("lens", "bel_h", "lens", "st_s", "ol", "st_s")
    P.mat("nose", "nose", "nose", "q_s", "ol", "q_s")
    return P


def _wdir(a):
    r = math.radians(a)
    return math.sin(r), -math.cos(r)


def draw_pip(c, cx, by, s, face="front", expr=0, bob=0.0, sy=1.0, feet=((-2.4, 0.0), (2.4, 0.0)),
             rh=(5.8, -7.0), lh=(-5.4, -4.6), ham=None, hlen=1.0, glow=False, tilt=0.0, tail=True):
    """cx,by = centre-x and ground-y of the figure; s = scale (1.0 ~= 22 px tall).
    face: front | q (3/4 right) | back | side (profile, faces left).  ham: angle in degrees (0 = up) or None."""
    P = c.pal
    g = c.g
    fur, bel, qu, br, stl, lea, lens, nose = P.m_fur, P.m_belly, P.m_quill, P.m_brass, P.m_steel, P.m_lea, P.m_lens, P.m_nose

    def B(x, y):
        return (cx + (x + tilt * (-y) * 0.12) * s, by + y * s * sy - bob * s)

    def E(x, y, rx, ry):
        px, py = B(x, y)
        return g.ell(px, py, max(rx * s, 0.5), max(ry * s * sy, 0.5))

    def CP(p0, p1, r0, r1=None):
        return g.cap(B(*p0), B(*p1), r0 * s, (r1 if r1 is not None else r0) * s)

    fo = {"front": 0.0, "back": 0.0, "q": 2.0, "side": -3.6}[face]       # horizontal shift of face features
    tail_dir = 1 if face != "side" else 1
    # ------------------------------------------------ hammer helper
    def hammer():
        if ham is None:
            return
        dx, dy = _wdir(ham)
        nx, ny = -dy, dx
        hx_, hy_ = B(*rh)
        L = 11.5 * s * hlen
        p0 = (hx_ - dx * 2.2 * s, hy_ - dy * 2.2 * s)
        p1 = (hx_ + dx * L, hy_ + dy * L)
        haft = g.cap(p0, p1, 0.95 * s)
        c.fill(haft, lea, hi=True, sh=True)
        # wrench jaw at the butt: open brass U
        jw = 1.9 * s
        j0 = (p0[0] - dx * 1.0 * s, p0[1] - dy * 1.0 * s)
        jaw = g.cap((j0[0] + nx * jw, j0[1] + ny * jw), (j0[0] - nx * jw, j0[1] - ny * jw), 0.85 * s) | \
            g.cap((j0[0] + nx * jw, j0[1] + ny * jw), (j0[0] + nx * jw - dx * 2.2 * s, j0[1] + ny * jw - dy * 2.2 * s), 0.8 * s) | \
            g.cap((j0[0] - nx * jw, j0[1] - ny * jw), (j0[0] - nx * jw - dx * 2.2 * s, j0[1] - ny * jw - dy * 2.2 * s), 0.8 * s)
        c.fill(jaw, br, hi=True, sh=True)
        # hammer head: broad steel block across the top, brass collar under it
        hw, hh = 3.3 * s, 2.3 * s
        ctr = (p1[0] + dx * 0.3 * s, p1[1] + dy * 0.3 * s)
        head = g.poly([(ctr[0] + nx * hw + dx * hh, ctr[1] + ny * hw + dy * hh), (ctr[0] - nx * hw + dx * hh, ctr[1] - ny * hw + dy * hh),
                       (ctr[0] - nx * hw - dx * hh, ctr[1] - ny * hw - dy * hh), (ctr[0] + nx * hw - dx * hh, ctr[1] + ny * hw - dy * hh)])
        c.fill(head, stl, hi=True, sh=True)
        col_ = g.cap((p1[0] - dx * (hh + 0.2 * s) + nx * 0.9 * s, p1[1] - dy * (hh + 0.2 * s) + ny * 0.9 * s),
                     (p1[0] - dx * (hh + 0.2 * s) - nx * 0.9 * s, p1[1] - dy * (hh + 0.2 * s) - ny * 0.9 * s), 0.8 * s)
        c.fill(col_, br, hi=True, sh=True)
        if glow:
            gl = dilate4(head) & ~head & ~c.occupied()
            c.px[gl] = P["lens"]
            c.mid[gl] = lens.id

    # ------------------------------------------------ order: back hammer, tail, feet, body, arms, ears, quills, head, face
    if face == "back":
        hammer()
    # tail stub
    if tail:
        if face == "back":
            c.fill(E(0.0, -2.2, 2.4, 1.9), fur, hi=True, sh=True)
        elif face == "side":
            c.fill(E(5.4, -3.2, 2.0, 1.7), fur, hi=True, sh=True)
        else:
            c.fill(E(-4.6 if face == "q" else 4.8, -2.4, 1.7, 1.5), fur, hi=False, sh=True)
    # feet (leather boots)
    for i, (fx, lift) in enumerate(feet):
        if face == "side":
            fx = fx * 0.6
        c.fill(E(fx, -0.9 - lift, 2.3, 1.5), lea, hi=True, sh=True)
    # body
    body = E(0.0, -6.2, 5.0, 4.8)
    c.fill(body, fur, hi=True, sh=True, sh_t=2)
    if face != "back":
        bx = {"front": 0.4, "q": 1.4, "side": -1.4}[face]
        c.fill(E(bx, -5.6, 3.1, 3.3) & body, bel, hi=False, sh=True)
    # tool belt (leather band) with brass buckle / back pouch
    by0 = by + (-4.6) * s * sy - bob * s
    belt = g.rect(0, int(round(by0)), c.w - 1, int(round(by0 + max(1.0, 1.1 * s) - 1))) & body
    c.flat(belt, lea, lea.base)
    if face in ("front", "q"):
        bxx, byy = B(0.6 + fo * 0.5, -4.1)
        c.flat(g.rect(int(bxx) - (1 if s >= 1.4 else 0), int(byy) - (1 if s >= 1.4 else 0), int(bxx) + (1 if s >= 1.4 else 0),
                      int(byy) + (1 if s >= 1.4 else 0)) & body, br, br.hi)
    if face == "back":
        c.fill(E(2.4, -3.8, 1.6, 1.4), lea, hi=True, sh=True)
        c.fill(E(-2.4, -3.8, 1.2, 1.1), br, hi=False, sh=True)
    # arms
    def arm(sh_, hand, r=1.3):
        m = CP(sh_, hand, r, r * 0.9)
        c.fill(m, fur, hi=True, sh=True)
        c.fill(E(hand[0], hand[1], 1.5, 1.5), fur, hi=True, sh=True)
    if face == "side":
        arm((-1.5, -8.6), (lh[0] * 0.45, lh[1]))
    else:
        arm((-4.0, -8.4), lh)
    arm((4.0, -8.4) if face != "side" else (0.6, -8.6), rh if face != "side" else (rh[0] * 0.3 - 1.0, rh[1]))
    # ears (behind head)
    ey = -17.2
    if face in ("front", "back"):
        for sx_ in (-1, 1):
            c.fill(E(sx_ * 4.7, ey, 1.9, 2.0), fur, hi=True, sh=True)
            if face == "front":
                c.fill(E(sx_ * 4.7, ey + 0.2, 0.9, 1.1), nose, hi=False, sh=False)
    elif face == "q":
        c.fill(E(-4.4 + fo * 0.5, ey, 1.8, 2.0), fur, hi=True, sh=True)
        c.fill(E(5.2 + fo * 0.5, ey, 1.8, 2.0), fur, hi=True, sh=True)
        c.fill(E(5.2 + fo * 0.5, ey + 0.2, 0.8, 1.0), nose, hi=False, sh=False)
    else:
        c.fill(E(1.6, ey - 0.2, 1.9, 2.2), fur, hi=True, sh=True)
        c.fill(E(1.6, ey - 0.0, 0.9, 1.2), nose, hi=False, sh=False)
    # quill crown: fan of rust spikes rising from the crown
    qs = [(-3.6, -3.0, -6.6), (-1.8, -1.2, -8.6), (0.2, 0.2, -9.6), (2.0, 1.8, -8.6), (3.6, 3.2, -6.6)]
    if face == "side":
        qs = [(-2.8, -3.2, -6.4), (-0.6, -1.2, -8.2), (1.4, 0.8, -9.0), (3.0, 3.0, -8.0), (4.0, 5.4, -6.4)]
    qm = g.empty()
    for x0, xt, yt in qs:
        w0 = 1.5
        qm |= g.poly([B(x0 - w0 + fo * 0.5, -17.0), B(x0 + w0 + fo * 0.5, -17.0), B(xt + fo * 0.5, -17.8 + yt + 4.4)])
    c.fill(qm, qu, hi=True, sh=True)
    # head
    head = E(fo * 0.35, -13.2, 5.6 if face != "side" else 5.0, 4.6)
    c.fill(head, fur, hi=True, sh=True, sh_t=2)
    if face == "back":
        # goggle strap around the back of the head
        yb = int(round(by + (-15.4) * s * sy - bob * s))
        c.flat(g.rect(0, yb, c.w - 1, yb + (1 if s >= 1.3 else 0)) & head, lea, lea.base)
        c.fill(E(0.0, -15.0, 1.2, 0.9), br, hi=True, sh=False)
    else:
        # muzzle
        if face == "front":
            mz = E(0.0, -11.2, 3.2, 2.4)
        elif face == "q":
            mz = E(fo + 0.4, -11.2, 3.0, 2.3)
        else:
            mz = E(-4.6, -11.0, 2.8, 2.0)
        c.fill(mz & (head | mz), bel, hi=False, sh=True)
        nx_, ny_ = B(fo * 1.0 + (0.4 if face == "q" else 0.0) if face != "side" else -6.6, -12.0 if face != "side" else -11.6)
        c.fill(g.ell(nx_, ny_, max(1.0 * s, 0.7), max(0.75 * s, 0.6)), nose, hi=False, sh=False)
        if s < 1.4:
            c.setpx(int(nx_), int(ny_), P["nose"], nose)
        # eyes
        ecol = P["ol"]
        if face == "side":
            eyes = [(-2.4, -13.1)]
        elif face == "q":
            eyes = [(fo - 1.6, -13.0), (fo + 2.9, -13.0)]
        else:
            eyes = [(-2.6, -13.0), (2.6, -13.0)]
        for (ex, ey_) in eyes:
            px_, py_ = B(ex, ey_)
            if expr == 4:      # hurt: little X
                for (ox, oy) in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
                    c.setpx(int(px_) + ox, int(py_) + oy, ecol)
            elif expr == 1:    # happy arcs
                if s >= 2.0:
                    c.px[g.cap((px_ - 1.4 * s * 0.6, py_ + 0.3 * s), (px_, py_ - 0.5 * s), 0.35 * s) | g.cap((px_, py_ - 0.5 * s), (px_ + 1.4 * s * 0.6, py_ + 0.3 * s), 0.35 * s)] = ecol
                else:
                    c.setpx(int(px_) - 1, int(py_) + 1, ecol); c.setpx(int(px_), int(py_), ecol); c.setpx(int(px_) + 1, int(py_) + 1, ecol)
            else:
                if s >= 2.0:
                    rr = 0.75 * s if expr != 3 else 0.9 * s
                    ee = g.ell(px_, py_, rr * 0.82, rr * (1.15 if expr != 2 else 0.7))
                    c.flat(ee, fur, ecol)
                    c.px[g.ell(px_ - 0.25 * rr, py_ - 0.35 * rr, 0.3 * rr, 0.34 * rr)] = P["bel_h"]
                else:
                    c.setpx(int(px_), int(py_), ecol)
                    c.setpx(int(px_), int(py_) + 1, ecol)
        # mouth
        mx_, my_ = B(fo * 1.0 + (0.4 if face == "q" else 0.0) if face != "side" else -5.8, -9.8)
        if s >= 2.0:
            if expr in (1, 3):
                c.flat(g.ell(mx_, my_ + 0.4 * s, 1.1 * s, (0.9 if expr == 3 else 0.7) * s), nose, P["q_s"])
            elif expr == 2:
                c.flat(g.cap((mx_ - 1.2 * s, my_), (mx_ + 1.2 * s, my_ - 0.2 * s), 0.25 * s), nose, P["ol"])
            else:
                c.flat(g.cap((mx_ - 1.2 * s, my_), (mx_, my_ + 0.5 * s), 0.25 * s) | g.cap((mx_, my_ + 0.5 * s), (mx_ + 1.2 * s, my_), 0.25 * s), nose, P["ol"])
        else:
            if expr in (1, 3):
                c.setpx(int(mx_), int(my_), P["q_s"])
            else:
                c.setpx(int(mx_), int(my_), P["fur_s"])
        # goggles pushed up on the brow
        if face == "front":
            lensxy = [(-2.7, -16.3), (2.7, -16.3)]
        elif face == "q":
            lensxy = [(fo - 2.0, -16.3), (fo + 3.0, -16.3)]
        else:
            lensxy = [(-2.2, -16.4)]
        yb = int(round(by + (-16.4) * s * sy - bob * s))
        sm = g.rect(0, yb - (1 if s >= 1.6 else 0), c.w - 1, yb + (1 if s >= 1.3 else 0)) & head
        c.flat(sm, lea, lea.base)
        for (lx, ly) in lensxy:
            c.fill(E(lx, ly, 2.2, 1.8), br, hi=True, sh=True)
            c.fill(E(lx, ly, 1.35, 1.05), lens, hi=False, sh=False)
            px_, py_ = B(lx - 0.4, ly - 0.35)
            c.setpx(int(px_), int(py_), P["bel_h"])
    if face != "back":
        hammer()
    c.outline()


def _pip_canvas(w, h):
    P = pip_palette()
    return Canvas(w, h, P), P


# ---- overworld frames -------------------------------------------------------------------------

def pip_overworld():
    frames = []
    P = pip_palette("pip_ow")
    def mk(**kw):
        c = Canvas(16, 32, P)
        kw2 = dict(kw)
        draw_pip(c, kw2.pop("cx", 6.8), kw2.pop("by", 31.0), 1.0, **kw2)
        return c.result()
    walk = [dict(bob=0.0, feet=((-2.4, 0), (2.4, 0))),
            dict(bob=0.5, feet=((-2.4, 1.3), (2.4, 0))),
            dict(bob=0.5, feet=((-2.4, 0), (2.4, 1.3)))]
    for f in ("front", "back", "side"):
        for w in walk:
            kw = dict(w)
            if f == "side":
                kw.update(cx=9.0, rh=(-2.0, -5.0), lh=(-0.5, -4.0), ham=24, feet=((-1.8 if w["feet"][0][1] == 0 else -0.4, w["feet"][0][1]), (1.8, w["feet"][1][1])))
                if w["bob"] == 0:
                    kw["feet"] = ((-1.4, 0), (1.4, 0))
            else:
                kw.update(rh=(5.8, -7.2), lh=(-5.4, -4.6), ham=6)
            frames.append(mk(face=f, **kw))
    # surprised: hands up, big eyes
    frames.append(mk(face="front", expr=3, bob=0.8, rh=(6.2, -11.5), lh=(-6.0, -12.0), ham=0, hlen=0.9))
    # kneel / hurt
    frames.append(mk(face="front", expr=4, bob=-1.2, sy=0.82, rh=(6.0, -3.6), lh=(-5.6, -3.4), ham=62, hlen=0.8,
                     feet=((-3.2, 0), (3.2, 0))))
    # attack (side, hammer swung forward over the head)
    frames.append(mk(face="side", cx=10.2, expr=2, rh=(-4.6, -9.4), lh=(-3.0, -8.0), ham=-52, hlen=0.8,
                     feet=((-2.4, 0), (1.0, 1.0))))
    return frames, P


# ---- battle frames ----------------------------------------------------------------------------

def pip_battle():
    P = pip_palette("b_pip")
    S = 1.12
    def mk(**kw):
        c = Canvas(32, 32, P)
        cx = kw.pop("cx", 16.0)
        draw_pip(c, cx, 30.4, S, **kw)
        return c.result()
    F = []
    F.append(mk(face="back", ham=20, rh=(6.0, -7.0), lh=(-5.4, -4.8), hlen=0.95))                                       # 0 idle
    F.append(mk(face="back", ham=24, bob=-0.5, sy=0.96, rh=(6.0, -6.6), lh=(-5.4, -4.4), hlen=0.95))                    # 1 idle 2
    F.append(mk(face="q", cx=15.2, ham=64, rh=(6.8, -5.8), lh=(-5.6, -6.0), hlen=0.9, feet=((-3.6, 0), (3.0, 1.4)), tilt=-0.6))  # 2 dash
    F.append(mk(face="q", cx=15.8, ham=118, rh=(6.4, -3.0), lh=(-3.4, -4.8), hlen=0.9, sy=0.94, bob=-0.4, feet=((-4.2, 0), (3.8, 0))))  # 3 strike
    F.append(mk(face="q", cx=17.2, ham=82, rh=(6.0, -5.8), lh=(-5.6, -5.0), hlen=0.85, feet=((-3.6, 0), (3.6, 0)), tilt=0.5))    # 4 back
    F.append(mk(face="q", cx=15.6, expr=4, ham=150, rh=(6.2, -4.0), lh=(-6.2, -9.0), hlen=0.8, bob=-0.2, tilt=-1.6, feet=((-4.0, 0), (3.2, 0))))  # 5 hurt
    F.append(mk(face="q", ham=0, rh=(5.2, -13.0), lh=(-5.4, -12.0), hlen=0.8, expr=2, bob=0.3))                         # 6 cast
    F.append(mk(face="q", ham=0, rh=(5.2, -13.6), lh=(-5.4, -12.6), hlen=0.8, expr=2, bob=1.2, glow=True,
                feet=((-2.4, 1.0), (2.4, 1.0))))                                                                        # 7 cast 2
    F.append(mk(face="q", ham=14, rh=(6.0, -12.4), lh=(-5.6, -4.6), hlen=0.85, expr=1, bob=2.2, feet=((-2.6, 1.5), (2.6, 1.5))))  # 8 victory
    F.append(mk(face="q", ham=34, rh=(6.4, -12.0), lh=(-6.0, -12.6), hlen=0.85, expr=1, bob=0.8))                       # 9 victory 2
    F.append(mk(face="q", cx=15.4, expr=4, sy=0.66, bob=-3.6, ham=96, rh=(6.4, -2.6), lh=(-5.0, -2.6), hlen=0.8, feet=((-4.8, 0), (4.8, 0)))) # 10 down
    return F, P


# ---- portraits --------------------------------------------------------------------------------

def pip_portrait(expr):
    P = pip_palette("por_pip")
    c = Canvas(64, 64, P)
    ex = {0: 0, 1: 1, 2: 2, 3: 3}[expr]
    # shoulders / belly bust of a dusty-blue coat? Pip has fur; give it a leather tool strap across the chest
    draw_pip(c, 29.0, 86.0, 4.15, face="q", expr=ex, rh=(8.6, -6.0), lh=(-9.0, -5.0), ham=8, hlen=0.62, tail=False)
    return c.result(), P


def render_pip_portraits():
    return [pip_portrait(i)[0] for i in range(4)], pip_palette("por_pip")
