"""Overworld 16x32 character sprites (procedural).  Frame order per chars contract:
0 down_idle 1 down_walk1 2 down_walk2 3 up_idle 4 up_walk1 5 up_walk2 6 side_idle 7 side_walk1 8 side_walk2
heroes also: 9 surprised 10 kneel/hurt 11 attack.   Side frames face LEFT (engine flips for right)."""
import numpy as np
from chars_kit import Pal, Canvas, G, shift, dilate4, erode4, despeckle

W, HGT = 16, 32


class Pose:
    def __init__(self, bob=0, ph=0, **kw):
        self.bob, self.ph = bob, ph
        self.expr = "neutral"
        self.spread = 0
        self.stride = None
        self.__dict__.update(kw)


class Char:
    """per-character parameters; hooks are plain callables"""

    def __init__(self, name, pal, **kw):
        self.name, self.pal = name, pal
        self.TL = 9          # torso length
        self.LL = 8          # leg length
        self.tw = 4.0        # torso half-width (front)
        self.sw = 3.4        # torso half-width (side)
        self.armw = 1.1      # arm radius
        self.flare = 0.3
        self.skirt = 0.0
        self.eye_col = None
        self.eye_dark = None
        self.hooks = {}
        self.weapon = None
        self.__dict__.update(kw)
        if self.eye_dark is None:
            self.eye_dark = pal.m_skin.line

    @property
    def hip(self):
        return 31 - self.LL

    @property
    def tt(self):  # torso top
        return self.hip - self.TL

    @property
    def ht(self):  # head top
        return self.tt - 10


# ---------------------------------------------------------------- helpers

def T(hx, ht):
    return lambda pts: [(hx + u, ht + v) for u, v in pts]


def head_masks(c, ch, view, hx, ht):
    g = c.g
    if view == "down" or view == "up":
        cran = g.ell(hx, ht + 5.8, 6, 5.8)
        face = g.ell(hx, ht + 7.4, 4.6, 4.6)
    else:
        cran = g.ell(hx + 0.6, ht + 5.8, 5.6, 5.8)
        face = g.ell(hx - 1.3, ht + 7.4, 4.2, 4.6)
    return cran, face


def recolor(c, mask, mfrom, mto):
    ys, xs = np.nonzero(mask & (c.mid == mfrom.id))
    mp = {mfrom.hi: mto.hi, mfrom.base: mto.base, mfrom.sh: mto.sh, mfrom.sh2: mto.sh2}
    for y, x in zip(ys, xs):
        c.px[y, x] = mp.get(int(c.px[y, x]), mto.base)
        c.mid[y, x] = mto.id


def darken(c, mask, mat):
    """map mat's pixels in mask one tone darker (far limbs)"""
    ys, xs = np.nonzero(mask & (c.mid == mat.id))
    for y, x in zip(ys, xs):
        v = int(c.px[y, x])
        if v == mat.hi:
            c.px[y, x] = mat.base
        elif v == mat.base:
            c.px[y, x] = mat.sh
        elif v == mat.sh:
            c.px[y, x] = mat.sh2


def draw_head(c, ch, view, hx, ht, expr="neutral"):
    g = c.g
    P = c.pal
    skin = P.m_skin
    hooks = ch.hooks
    cran, face = head_masks(c, ch, view, hx, ht)
    if "hair_back" in hooks:
        hooks["hair_back"](c, ch, view, hx, ht)
    if view != "up":
        c.fill(face, skin)
        if view == "side":
            c.setpx(int(hx - 6), int(ht + 8), skin.base, skin)
            c.setpx(int(hx - 6), int(ht + 9), skin.sh, skin) if False else None
            c.setpx(int(hx + 0.2), int(ht + 7.5), skin.sh)
            c.setpx(int(hx + 0.2), int(ht + 8.5), skin.sh)
        else:
            c.setpx(int(hx - 5), int(ht + 8), skin.sh)
            c.setpx(int(hx + 4), int(ht + 8), skin.sh)
    hooks["hair_front"](c, ch, view, hx, ht)
    if "head_deco" in hooks:
        hooks["head_deco"](c, ch, view, hx, ht)
    if view != "up":
        draw_face(c, ch, view, hx, ht, expr)
    return cran, face


def draw_face(c, ch, view, hx, ht, expr):
    P = c.pal
    d = ch.eye_dark
    ic = ch.eye_col if ch.eye_col is not None else d
    sk = P.m_skin
    mouth = getattr(ch, "mouth", sk.sh2)
    if "face_deco" in ch.hooks:
        ch.hooks["face_deco"](c, ch, view, hx, ht, expr)
    if view == "down":
        ex = [int(hx - 3), int(hx + 2)]
        ey = int(ht + 7)
        mx = int(hx)
        if expr == "surprised":
            for x in ex:
                c.setpx(x, ey, d); c.setpx(x, ey + 1, ic); c.setpx(x, ey + 2, d)
            c.setpx(mx - 1, int(ht + 10), d); c.setpx(mx, int(ht + 10), d)
            c.setpx(mx - 1, int(ht + 11), sk.sh2); c.setpx(mx, int(ht + 11), sk.sh2)
        elif expr == "hurt":
            for x in ex:
                c.setpx(x, ey + 1, d)
                c.setpx(x + (1 if x < hx else -1), ey + 1, d)
            c.setpx(mx - 1, int(ht + 10), mouth)
            c.setpx(mx, int(ht + 10), mouth)
        else:
            for x in ex:
                c.setpx(x, ey, d)
                c.setpx(x, ey + 1, ic)
            c.setpx(mx, int(ht + 10), mouth)
            c.setpx(mx - 1, int(ht + 10), mouth)
    elif view == "side":
        x = int(hx - 4)
        ey = int(ht + 7)
        if expr == "surprised":
            c.setpx(x, ey, d); c.setpx(x, ey + 1, ic); c.setpx(x, ey + 2, d)
            c.setpx(int(hx - 5), int(ht + 10), d)
        elif expr == "hurt":
            c.setpx(x, ey + 1, d); c.setpx(x + 1, ey + 1, d)
        else:
            c.setpx(x, ey, d)
            c.setpx(x, ey + 1, ic)
            c.setpx(int(hx - 5), int(ht + 10), mouth)


# ---------------------------------------------------------------- body parts

def torso_mask(c, ch, hx, top, half, TL=None, skirt=None):
    g = c.g
    TL = ch.TL if TL is None else TL
    skirt = ch.skirt if skirt is None else skirt
    fl = ch.flare
    pts = [(hx - half + 1.0, top), (hx + half - 1.0, top), (hx + half, top + 1.2),
           (hx + half + fl * 0.5, top + TL * 0.6),
           (hx + half + fl, top + TL + 0.5 + skirt), (hx - half - fl, top + TL + 0.5 + skirt),
           (hx - half - fl * 0.5, top + TL * 0.6), (hx - half, top + 1.2)]
    return g.poly(pts)


def legs(c, ch, view, hx, hip, bob, ph, pose):
    g = c.g
    P = c.pal
    pm, bm = P.m_pants, P.m_boots
    top = hip + bob - 1
    LAST = 30
    if view in ("down", "up"):
        for side in (-1, 1):
            lift = 0
            if ph != 0 and ((ph > 0 and side > 0) or (ph < 0 and side < 0)):
                lift = 2
            sp = pose.spread * side
            x0 = int(hx - 3) if side < 0 else int(hx)
            x0 += sp
            x1 = x0 + 2
            btm = LAST - lift
            lm = g.rect(x0, top, x1, btm)
            c.fill(lm, pm, hi=False)
            bx0 = x0 - 1 if side < 0 else x0
            bx1 = x1 if side < 0 else x1 + 1
            bt = g.rect(bx0, btm - 2, bx1, btm)
            c.fill(bt, bm, hi=True)
        return
    stride = pose.stride if pose.stride is not None else ph * 2.6
    for near in (False, True):
        s = stride if near else -stride
        lift = 1 if (ph != 0 and s > 0) else 0
        base_x = hx + (-0.3 if near else 0.5)
        fx = base_x + s * 0.6
        btm = LAST - lift
        knee = (base_x + s * 0.3, top + 3)
        m = g.cap((base_x, top + 1.5), (fx, btm - 1.5), 1.6, 1.5)
        m &= g.rect(0, top, 15, btm)
        c.fill(m, pm, hi=near)
        if not near:
            darken(c, m, pm)
        bx = int(round(fx - 1.5))
        bt = g.rect(bx - 1, btm - 2, bx + 2, btm)
        c.fill(bt, bm, hi=near)
        if not near:
            darken(c, bt, bm)


def arm_paint(c, ch, side, m, ybreak, yhand, far=False):
    P = c.pal
    g = c.g
    up, fore = ch.arm_style(side)
    c.fill(m, up, hi=not far)
    if fore is not up:
        recolor(c, m & (g.cy > ybreak), up, fore)
    hm = m & (g.cy > yhand)
    c.fill(hm, P.m_hand, hi=False, sh=True)
    if far:
        darken(c, m, up)
        if fore is not up:
            darken(c, m, fore)
        darken(c, m, P.m_hand)


# ---------------------------------------------------------------- full frames

def frame_down(c, ch, pose, view="down"):
    g = c.g
    P = c.pal
    hx = 8.0
    bob = pose.bob
    ph = pose.ph
    tt, hip = ch.tt, ch.hip
    legs(c, ch, "down", hx, hip, bob, ph, pose)
    tm = torso_mask(c, ch, hx, tt + bob, ch.tw)
    c.fill(tm, P.m_cloth, hi=True, sh=True)
    if view == "down":
        arms_front(c, ch, hx, tt, bob, ph, pose)
        if "torso_deco_front" in ch.hooks:
            ch.hooks["torso_deco_front"](c, ch, hx, tt + bob, tm)
        cran, face = draw_head(c, ch, "down", hx, ch.ht + bob, pose.expr)
        c.cast(face, 0, 1, onto=[P.m_cloth])
    else:
        arms_front(c, ch, hx, tt, bob, -ph, pose)
        if "torso_deco_back" in ch.hooks:
            ch.hooks["torso_deco_back"](c, ch, hx, tt + bob, tm)
        cran, face = draw_head(c, ch, "up", hx, ch.ht + bob)
        c.cast(cran, 0, 1, onto=[P.m_cloth])


def arms_front(c, ch, hx, tt, bob, ph, pose):
    g = c.g
    top = tt + bob + 1.6
    y_hand = tt + bob + ch.TL - 1.0
    for side in (-1, 1):
        sx = hx + side * (ch.tw + 0.9)
        dy = 0
        if ph != 0:
            dy = -1 if ph * side < 0 else 1
        hx2 = sx + side * 0.2
        m = g.cap((sx, top), (hx2, y_hand + dy), ch.armw)
        arm_paint(c, ch, side, m, top + (y_hand - top) * 0.45, y_hand + dy - 1.2)


def frame_side(c, ch, pose):
    g = c.g
    P = c.pal
    hx = 8.0
    bob = pose.bob
    ph = pose.ph
    tt, hip = ch.tt, ch.hip
    top = tt + bob
    legs(c, ch, "side", hx, hip, bob, ph, pose)
    if "back_item" in ch.hooks:
        ch.hooks["back_item"](c, ch, hx, top)
    sw = ph * 2.4
    tm = torso_mask(c, ch, hx + 0.3, top, ch.sw)
    # far arm
    ya = top + ch.TL - 1.0
    farm = g.cap((hx + 0.6, top + 1.8), (hx + 0.6 + sw, ya), ch.armw)
    arm_paint(c, ch, 1, farm, top + 4, ya - 1.2, far=True)
    c.fill(tm, P.m_cloth, hi=True, sh=True)
    if "torso_deco_side" in ch.hooks:
        ch.hooks["torso_deco_side"](c, ch, hx, top, tm)
    nsw = -ph * 2.6
    narm = g.cap((hx - 0.1, top + 1.8), (hx - 0.1 + nsw, ya), ch.armw)
    arm_paint(c, ch, -1, narm, top + 4, ya - 1.2)
    cran, face = draw_head(c, ch, "side", hx, ch.ht + bob, pose.expr)
    c.cast(face, 0, 1, onto=[P.m_cloth])


def frame_surprised(c, ch, pose):
    g = c.g
    P = c.pal
    hx = 8.0
    bob = -1
    tt, hip = ch.tt, ch.hip
    pose = Pose(bob=bob, ph=0, spread=1, expr="surprised")
    legs(c, ch, "down", hx, hip, -1 + 1, 0, pose)
    tm = torso_mask(c, ch, hx, tt + bob, ch.tw)
    c.fill(tm, P.m_cloth)
    top = tt + bob + 1.6
    for side in (-1, 1):
        sx = hx + side * (ch.tw + 0.9)
        m = g.cap((sx, top), (hx + side * 6.6, tt + bob - 3.2), ch.armw)
        arm_paint(c, ch, side, m, top + 1.5, tt + bob - 5.2)
    if "torso_deco_front" in ch.hooks:
        ch.hooks["torso_deco_front"](c, ch, hx, tt + bob, tm)
    cran, face = draw_head(c, ch, "down", hx, ch.ht + bob, "surprised")
    c.cast(face, 0, 1, onto=[P.m_cloth])


def frame_kneel(c, ch, pose):
    g = c.g
    P = c.pal
    hx = 8.0
    drop = 5 if ch.LL >= 8 else 3
    TLk = ch.TL - 2
    tt = ch.tt + drop
    pm, bm = P.m_pants, P.m_boots
    top = tt + TLk + 0
    # folded legs: thighs forward + boots
    thigh = g.rect(int(hx - 4), 25, int(hx + 3), 28)
    c.fill(thigh, pm, hi=False)
    c.fill(g.rect(int(hx - 5), 29, int(hx - 2), 30), bm)
    c.fill(g.rect(int(hx + 1), 29, int(hx + 4), 30), bm)
    tm = torso_mask(c, ch, hx, tt, ch.tw, TL=TLk)
    c.fill(tm, P.m_cloth)
    for side in (-1, 1):
        sx = hx + side * (ch.tw + 0.9)
        m = g.cap((sx, tt + 1.6), (sx + side * 0.8, tt + TLk + 1.5), ch.armw)
        arm_paint(c, ch, side, m, tt + 4, tt + TLk - 0.2)
    if "torso_deco_front" in ch.hooks:
        ch.hooks["torso_deco_front"](c, ch, hx, tt, tm)
    cran, face = draw_head(c, ch, "down", hx, tt - 10 + 1, "hurt")
    c.cast(face, 0, 1, onto=[P.m_cloth])


def frame_attack(c, ch, pose):
    g = c.g
    P = c.pal
    hx = 9.6
    top = ch.tt + 1
    pose = Pose(bob=1, ph=1, stride=4.4)
    legs(c, ch, "side", hx + 0.2, ch.hip, 1, 1, pose)
    tm = torso_mask(c, ch, hx - 0.2, top, ch.sw)
    far = g.cap((hx + 1, top + 1.8), (hx + 3.0, top + ch.TL - 2), ch.armw)
    arm_paint(c, ch, 1, far, top + 4, top + ch.TL - 3.2, far=True)
    c.fill(tm, P.m_cloth)
    if "torso_deco_side" in ch.hooks:
        ch.hooks["torso_deco_side"](c, ch, hx - 0.3, top, tm)
    cran, face = draw_head(c, ch, "side", hx - 1, ch.ht + 1, "neutral")
    c.cast(face, 0, 1, onto=[P.m_cloth])
    sh = (hx - 1.0, top + 2.0)
    hand = (hx - 5.0, top + 3.4)
    narm = g.cap(sh, hand, ch.armw)
    if ch.weapon:
        ch.weapon(c, ch, hand, "attack")
    arm_paint(c, ch, -1, narm, top + 2.5, 1000)
    hm = g.ell(hand[0] - 0.2, hand[1] + 0.1, 1.3, 1.3)
    c.fill(hm, P.m_hand, hi=False)


def render(ch, view, pose, prefer=None):
    c = Canvas(W, HGT, ch.pal)
    if view == "down":
        frame_down(c, ch, pose, "down")
    elif view == "up":
        frame_down(c, ch, pose, "up")
    elif view == "side":
        frame_side(c, ch, pose)
    elif view == "surprised":
        frame_surprised(c, ch, pose)
    elif view == "kneel":
        frame_kneel(c, ch, pose)
    elif view == "attack":
        frame_attack(c, ch, pose)
    c.outline(prefer=prefer)
    return c.result()


WALK = [Pose(0, 0), Pose(1, 1), Pose(1, -1)]


def render_basic(ch, extra=True):
    fr = []
    for view in ("down", "up", "side"):
        for p in WALK:
            fr.append(render(ch, view, p))
    if extra:
        for v in ("surprised", "kneel", "attack"):
            fr.append(render(ch, v, Pose()))
    return fr
