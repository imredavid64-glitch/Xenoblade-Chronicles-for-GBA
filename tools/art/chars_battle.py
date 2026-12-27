"""Battle sprites: party 32x32 x11 (seen from behind, three-quarter right) and Mechon 64x64 x4."""
import math
import numpy as np
from chars_kit import Pal, Canvas, G, shift, dilate4, erode4, edge_dist

# =====================================================================  party

class BPose:
    def __init__(self, **kw):
        self.dx = 0.0          # whole body shift
        self.dy = 0.0
        self.lean = 0.0        # shoulder x offset relative to hips
        self.crouch = 0.0      # torso shortening (head drops)
        self.hdx = 0.0         # head x offset relative to shoulders
        self.hdy = 0.0
        self.feet = [(-3.4, 0.0), (3.4, 0.0)]   # (x offset, lift) left,right
        self.larm = (-0.6, 8.4)      # hand offset from left shoulder
        self.rarm = (0.6, 8.4)       # hand offset from right shoulder
        self.wang = None             # weapon angle (deg, 0=up, +cw)
        self.wlen = 1.0
        self.face = "back"           # back | cheek | hurt
        self.glow = False
        self.__dict__.update(kw)


def torso_poly(sx, sy, hx, hy, w_sh=5.4, w_wa=4.2, flare=0.6):
    return [(sx - w_sh + 1.0, sy), (sx + w_sh - 1.0, sy), (sx + w_sh, sy + 1.3),
            (hx + w_wa + flare, hy), (hx - w_wa - flare, hy), (sx - w_sh, sy + 1.3)]


def bpal(name, cols, mats):
    P = Pal(name)
    for n, c in cols:
        P.add(n, c)
    for m in mats:
        P.mat(*m)
    return P


class BSpec:
    def __init__(self, name, P, **kw):
        self.name, self.P = name, P
        self.hair = None       # fn(c, spec, hx, hy, pose)
        self.torso_deco = None
        self.weapon = None
        self.arm_style = lambda side: (P.m_cloth, P.m_cloth)
        self.TL = 9.0
        self.w_sh, self.w_wa, self.flare = 5.4, 4.2, 0.6
        self.skirt = 0.0
        self.__dict__.update(kw)


def darken_mask(c, mask, mat):
    ys, xs = np.nonzero(mask & (c.mid == mat.id))
    for y, x in zip(ys, xs):
        v = int(c.px[y, x])
        c.px[y, x] = mat.base if v == mat.hi else (mat.sh if v == mat.base else (mat.sh2 if v == mat.sh else v))


def recolor_mask(c, mask, mfrom, mto):
    ys, xs = np.nonzero(mask & (c.mid == mfrom.id))
    mp = {mfrom.hi: mto.hi, mfrom.base: mto.base, mfrom.sh: mto.sh, mfrom.sh2: mto.sh2}
    for y, x in zip(ys, xs):
        c.px[y, x] = mp.get(int(c.px[y, x]), mto.base)
        c.mid[y, x] = mto.id


def draw_party(spec, pose):
    P = spec.P
    c = Canvas(32, 32, P)
    g = c.g
    hipx, hipy = 16 + pose.dx, 22.0 + pose.dy
    TL = spec.TL - pose.crouch
    shx, shy = hipx + pose.lean, hipy - TL
    hx, hy = shx + pose.hdx, shy - 5.0 + pose.hdy
    # ---------------- legs
    pm, bm = P.m_pants, P.m_boots
    for i, (fo, lift) in enumerate(pose.feet):
        fx = 16 + pose.dx * 0.5 + fo
        fy = 29.5 - lift
        top = (hipx + (-2.2 if i == 0 else 2.2), hipy - 1.5)
        m = g.cap(top, (fx, fy - 1.2), 2.0, 1.8) & g.rect(0, 0, 31, int(fy))
        c.fill(m, pm, hi=(i == 0), sh=True)
        if i == 1:
            pass
        bt = g.ell(fx + (0.4 if i else -0.4), fy - 0.6, 2.9, 2.2) & g.rect(0, int(fy) - 3, 31, int(fy))
        c.fill(bt, bm, hi=True)
    # skirt / tabard hooks drawn with torso
    # ---------------- far (left) arm behind torso
    def arm(side, off, behind):
        sx = shx + side * (spec.w_sh - 0.3)
        sy = shy + 1.8
        hand = (sx + off[0], sy - 1.8 + off[1])
        m = g.cap((sx, sy), hand, 1.7, 1.5)
        up, fore = spec.arm_style(side)
        c.fill(m, up, hi=True)
        mid = (sy + hand[1]) / 2 + 0.4 if hand[1] > sy else sy + 1.2
        if fore is not up:
            recolor_mask(c, m & (((g.cy - sy) ** 2 + (g.cx - sx) ** 2) > 7.0), up, fore)
        hm = g.ell(hand[0], hand[1], 1.9, 1.9)
        c.fill(hm, P.m_hand, hi=True)
        return hand
    tm = g.poly(torso_poly(shx, shy, hipx, hipy, spec.w_sh, spec.w_wa, spec.flare)) | g.rect(int(hipx - spec.w_wa - spec.flare), int(hipy), int(hipx + spec.w_wa + spec.flare), int(hipy + spec.skirt)) * (spec.skirt > 0)
    if spec.skirt:
        sk = g.poly([(hipx - spec.w_wa - spec.flare, hipy - 1), (hipx + spec.w_wa + spec.flare, hipy - 1),
                     (hipx + spec.w_wa + spec.flare + 1.2, hipy + spec.skirt), (hipx - spec.w_wa - spec.flare - 1.2, hipy + spec.skirt)])
        tm = tm | sk
    lh = None
    c.fill(tm, P.m_cloth, hi=True, sh=True)
    if spec.skirt:
        c.fill(sk & ~g.poly(torso_poly(shx, shy, hipx, hipy, spec.w_sh, spec.w_wa, spec.flare)), P.m_acc, hi=True, sh=True)
    if spec.torso_deco:
        spec.torso_deco(c, spec, shx, shy, hipx, hipy, tm, pose)
    arms_late = []
    hands = {}
    for side, off in ((-1, pose.larm), (1, pose.rarm)):
        if off[1] < 2.0:
            arms_late.append((side, off))
        else:
            hands[side] = arm(side, off, True)
    # ---------------- head
    spec.hair(c, spec, hx, hy, pose, g.ell(hx, hy, 5.8, 5.6))
    for side, off in arms_late:
        hands[side] = arm(side, off, False)
    rh = hands[1]
    c.cast(g.ell(hx, hy, 5.8, 5.6), 0, 1, onto=[P.m_cloth]) if not arms_late else None
    # ---------------- weapon
    if pose.wang is not None and spec.weapon:
        spec.weapon(c, spec, rh, pose)
        hm = g.ell(rh[0], rh[1], 1.8, 1.8)
        c.fill(hm, P.m_hand, hi=True)
    c.outline()
    return c.result()


def head_back(c, spec, hx, hy, pose, hair_fn, rx=5.8, ry=5.6):
    """skin head + cheek sliver, then hair callback"""
    g = c.g
    P = c.pal
    cran = g.ell(hx, hy, rx, ry)
    neck = g.rect(int(hx - 2), int(hy + ry - 2), int(hx + 1), int(hy + ry + 1))
    c.fill(neck, P.m_skin, hi=False)
    c.fill(cran, P.m_skin, hi=True)
    hair_fn(c, spec, hx, hy, pose, cran)


def face_bits(c, spec, hx, hy, pose, cran):
    """cheek / profile sliver on the right side of the head (faces up-right)"""
    g = c.g
    P = c.pal
    if pose.face == "back":
        side = g.ell(hx + 4.6, hy + 3.0, 2.0, 2.6) & cran
        c.fill(side, P.m_skin, hi=False, sh=True)
        c.setpx(int(hx + 4.6), int(hy + 4.0), P.m_skin.sh2)
    else:
        face = g.ell(hx + 4.0, hy + 3.0, 3.4, 3.8) & cran & (g.cy > hy - 0.6)
        c.fill(face, P.m_skin, hi=True)
        ex, ey = int(hx + 4), int(hy + 2)
        col = spec.eye
        c.setpx(ex, ey, col); c.setpx(ex, ey + 1, col)
        if pose.face == "hurt":
            c.setpx(ex - 1, ey, col); c.setpx(ex, ey - 1, P.m_skin.sh2)
            c.setpx(int(hx + 4.4), int(hy + 5), P.m_skin.sh2); c.setpx(int(hx + 5.4), int(hy + 5), P.m_skin.sh2)


def spikes(c, mat, tris, hx, hy, tone=None):
    g = c.g
    m = g.empty()
    for pts in tris:
        m |= g.poly([(hx + u, hy + v) for u, v in pts])
    return m


# ---------------------------------------------------------------- weapons

def wdir(a):
    r = math.radians(a)
    return math.sin(r), -math.cos(r)


def monado(c, spec, hand, pose):
    g = c.g
    P = c.pal
    dx, dy = wdir(pose.wang)
    L = 17.0 * pose.wlen
    x, y = hand
    base = (x - dx * 1.5, y - dy * 1.5)
    tip = (x + dx * L, y + dy * L)
    # blade: tapered capsule, edge white, body cyan, core magenta near hilt
    mid = (x + dx * (L - 4.5), y + dy * (L - 4.5))
    blade = g.cap((x + dx * 3.5, y + dy * 3.5), mid, 1.8, 1.8) | g.cap(mid, tip, 1.8, 0.4)
    c.flat(blade, P.m_blade, P["mc"])
    # white edge on the top-left side
    nx, ny = -dy, dx
    edge = g.cap((x + dx * 3.5 + nx * -0.9, y + dy * 3.5 + ny * -0.9), (tip[0] + nx * -0.2, tip[1] + ny * -0.2), 0.55, 0.3) & blade
    if nx > 0:
        edge = g.cap((x + dx * 3.5 + nx * 0.9, y + dy * 3.5 + ny * 0.9), (tip[0] + nx * 0.2, tip[1] + ny * 0.2), 0.55, 0.3) & blade
    c.px[edge] = P["a"]
    sh = blade & ~edge & (((g.cx - x) * nx + (g.cy - y) * ny) * (-1 if nx > 0 else 1) < -0.3)
    c.px[sh] = P["l"]
    # magenta core near the hilt
    core = g.ell(x + dx * 5.0, y + dy * 5.0, 1.5, 1.5)
    c.flat(core, P.m_blade, P["mm"])
    # guard + grip
    guard = g.cap((x + dx * 2.4 + nx * 2.0, y + dy * 2.4 + ny * 2.0), (x + dx * 2.4 - nx * 2.0, y + dy * 2.4 - ny * 2.0), 0.9)
    c.flat(guard, P.m_blade, P["a_s"])
    grip = g.cap(base, (x + dx * 2.0, y + dy * 2.0), 1.0)
    c.flat(grip, P.m_blade, P["l"])
    if pose.glow:
        gl = dilate4(blade) & ~blade & ~c.occupied()
        c.px[gl] = P["mc"]
        c.mid[gl] = P.m_blade.id


def gunlance(c, spec, hand, pose):
    g = c.g
    P = c.pal
    dx, dy = wdir(pose.wang)
    L = 17.0 * pose.wlen
    x, y = hand
    nx, ny = -dy, dx
    shaft = g.cap((x - dx * 4, y - dy * 4), (x + dx * 6, y + dy * 6), 1.1)
    c.fill(shaft, P.m_boots, hi=True)
    blade = g.poly([(x + dx * 6 + nx * 3.0, y + dy * 6 + ny * 3.0), (x + dx * (L - 4) + nx * 2.2, y + dy * (L - 4) + ny * 2.2),
                    (x + dx * L, y + dy * L), (x + dx * (L - 4) - nx * 2.2, y + dy * (L - 4) - ny * 2.2),
                    (x + dx * 6 - nx * 3.0, y + dy * 6 - ny * 3.0)])
    c.fill(blade, P.m_acc, hi=True, sh=True)
    ctr = g.cap((x + dx * 7, y + dy * 7), (x + dx * (L - 3), y + dy * (L - 3)), 0.5)
    c.px[ctr & blade] = P["a"]
    gun = g.cap((x + dx * 3.0, y + dy * 3.0), (x + dx * 6.0, y + dy * 6.0), 2.0)
    c.fill(gun, P.m_belt, hi=True, sh=True)
    ring = g.cap((x + dx * 3.2 + nx * 1.9, y + dy * 3.2 + ny * 1.9), (x + dx * 3.2 - nx * 1.9, y + dy * 3.2 - ny * 1.9), 0.6) & gun
    c.px[ring] = P["x"]


def shortsword(c, spec, hand, pose):
    g = c.g
    P = c.pal
    dx, dy = wdir(pose.wang)
    L = 12.0 * pose.wlen
    x, y = hand
    nx, ny = -dy, dx
    blade = g.poly([(x + dx * 2.5 + nx * 1.5, y + dy * 2.5 + ny * 1.5), (x + dx * (L - 3) + nx * 1.4, y + dy * (L - 3) + ny * 1.4),
                    (x + dx * L, y + dy * L), (x + dx * (L - 3) - nx * 1.4, y + dy * (L - 3) - ny * 1.4),
                    (x + dx * 2.5 - nx * 1.5, y + dy * 2.5 - ny * 1.5)])
    c.fill(blade, P.m_blade, hi=True, sh=True)
    guard = g.cap((x + dx * 2.2 + nx * 2.2, y + dy * 2.2 + ny * 2.2), (x + dx * 2.2 - nx * 2.2, y + dy * 2.2 - ny * 2.2), 0.8)
    c.flat(guard, P.m_blade, P["x"])
    grip = g.cap((x - dx * 1.2, y - dy * 1.2), (x + dx * 2, y + dy * 2), 0.9)
    c.flat(grip, P.m_blade, P["l"])


# ---------------------------------------------------------------- characters

def shulk_hair(c, spec, hx, hy, pose, cran):
    g = c.g
    P = c.pal
    m = P.m_hair
    tris = [[(-4.5, -2), (-8.0, -6.5), (-1.5, -4.8)], [(-2.0, -4.8), (0.2, -9.6), (3.0, -4.6)], [(2.0, -4.8), (7.2, -8), (6.2, -1.2)],
            [(-5.5, 0), (-8.8, 1.5), (-6.4, 5.2)], [(5.0, 1), (8.8, 3), (6, 6.4)],
            [(-4.0, 4.8), (-3.6, 8.4), (-0.8, 5.8)], [(0.4, 5.0), (1.6, 8.2), (3.6, 5.2)]]
    base = cran & (g.cy < hy + 5.3)
    ex = spikes(c, m, tris, hx, hy)
    hair = base | ex
    head_back(c, spec, hx, hy, pose, lambda *a: None)
    c.fill(hair, m, hi=True, sh=True, sh_t=2)
    face_bits(c, spec, hx, hy, pose, cran)
    # hair strands (shadow tone) + highlights
    for p0, p1 in [((-1.5, -2), (-1.8, 4)), ((1.2, -1), (1.5, 5)), ((-4, 1), (-4.2, 4.5))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & hair & ~erode4(erode4(hair)) * False] = m.sh
    for p0, p1 in [((-4.8, -3.2), (-2.4, -4.3)), ((-3.2, -0.5), (-1.2, -2.2)), ((2.5, -5.4), (4.2, -5.4))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & hair] = m.hi


def reyn_hair(c, spec, hx, hy, pose, cran):
    g = c.g
    P = c.pal
    m = P.m_hair
    tris = [[(-5, -2), (-9.2, -6), (-2, -5)], [(-3, -5), (-1.5, -10.4), (1.8, -5)], [(1, -5), (5.4, -9.8), (5.8, -3)],
            [(4.4, -3), (9.6, -3.8), (6.6, 1.2)], [(-6, 0), (-9.8, 2.4), (-6.2, 5.4)], [(5.6, 2), (9.4, 5), (6, 7)],
            [(-4.6, 4.8), (-5.4, 8.6), (-1.4, 6.0)], [(0, 5.0), (1.8, 9), (4.2, 5.4)]]
    base = cran & (g.cy < hy + 5.6)
    hair = base | spikes(c, m, tris, hx, hy)
    head_back(c, spec, hx, hy, pose, lambda *a: None)
    c.fill(hair, m, hi=True, sh=True, sh_t=2)
    face_bits(c, spec, hx, hy, pose, cran)
    for p0, p1 in [((-2, -2), (-2.4, 4)), ((1.5, -2), (1.8, 5.5)), ((-4.6, 0.5), (-4.8, 4.5)), ((4, -1), (4.6, 3))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & hair] = m.sh
    for p0, p1 in [((-5.4, -3.8), (-3.0, -5.0)), ((-3.6, -0.5), (-1.4, -2.5)), ((2.8, -6), (4.6, -6.6))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & hair] = m.hi
    # headband-less; small goggle strap none


def fiora_hair(c, spec, hx, hy, pose, cran):
    g = c.g
    P = c.pal
    m = P.m_hair
    head_back(c, spec, hx, hy, pose, lambda *a: None)
    hair = cran & (g.cy < hy + 5.8)
    # fringe bumps on top
    hair |= g.ell(hx - 1, hy - 3.5, 5.5, 3.2)
    # ponytail: from tie (hx+0.5, hy-2) sweeping down back
    pts = [(hx - 0.5, hy - 4.5), (hx + 3.5, hy - 4.5), (hx + 4.8, hy + 2), (hx + 5.0, hy + 9), (hx + 3.6, hy + 15), (hx + 1.0, hy + 14),
           (hx + 0.6, hy + 8), (hx - 0.8, hy + 2)]
    tail = g.poly(pts)
    # back of head hair down to the nape
    hair |= g.ell(hx, hy + 1.5, 6.0, 5.0) & cran
    c.fill(hair, m, hi=True, sh=True, sh_t=2)
    face_bits(c, spec, hx, hy, pose, cran)
    c.fill(tail & ~cran | tail & cran, m, hi=True, sh=True, sh_t=2) if False else None
    c.fill(tail, m, hi=True, sh=True, sh_t=2)
    for p0, p1 in [((1.2, -3), (2.4, 12)), ((3.6, -1), (4.2, 11))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & tail] = m.sh
    for p0, p1 in [((-3.8, -3.6), (-1.0, -4.8)), ((-4.8, -0.6), (-3.4, -3.0))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & hair] = m.hi
    # ribbon
    rb = g.ell(hx + 2.2, hy - 4.2, 1.8, 1.4)
    c.flat(rb, P.m_acc, P["a_s"] if False else P["x"])


def belt_back(c, spec, shx, shy, hipx, hipy, tm, pose, mat=None, dy=-2.0):
    g = c.g
    P = c.pal
    y = int(round(hipy + dy))
    m = g.rect(0, y, 31, y + 1) & tm
    c.flat(m, mat or P.m_belt, (mat or P.m_belt).base)


def shulk_deco(c, spec, shx, shy, hipx, hipy, tm, pose):
    g = c.g
    P = c.pal
    belt_back(c, spec, shx, shy, hipx, hipy, tm, pose)
    # white back trim under shoulders
    y = int(shy + 1.5)
    m = g.rect(0, y, 31, y) & tm & g.rect(int(shx - 3), 0, int(shx + 2), 31)
    c.flat(m, P.m_acc, P["a"])
    # blue gem strap
    st = g.cap((shx - 3.5, shy + 1.2), (hipx + 3.5, hipy - 2.5), 0.6) & tm
    c.flat(st, P.m_acc, P["a_s"])


def dunban_hair(c, spec, hx, hy, pose, cran):
    g = c.g
    P = c.pal
    m = P.m_hair
    head_back(c, spec, hx, hy, pose, lambda *a: None)
    # long hair tied back, flowing
    hair = cran & (g.cy < hy + 6.0)
    # ponytail
    tail = g.ell(hx + 1.0, hy + 1.0, 2.5, 8.0)
    hair |= tail
    c.fill(hair, m, hi=True, sh=True, sh_t=2)
    face_bits(c, spec, hx, hy, pose, cran)
    for p0, p1 in [((1.5, -2), (2.5, 10)), ((3.5, 0), (4.5, 8))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & tail] = m.sh
    for p0, p1 in [((-4.0, -3), (-2.0, -5)), ((-5, 0), (-4, 5))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & hair] = m.hi


def dunban_deco(c, spec, shx, shy, hipx, hipy, tm, pose):
    g = c.g
    P = c.pal
    belt_back(c, spec, shx, shy, hipx, hipy, tm, pose, dy=-1.5)
    # red sash
    y = int(shy + 1)
    c.flat(g.rect(0, y, 31, y) & tm & g.rect(int(shx - 3), 0, int(shx + 2), 31), P.m_acc, P["x"])
    # katana scabbard on left hip
    sc = g.ell(shx - 5.0, hipy - 1.0, 0.8, 6.0)
    c.fill(sc, P.m_belt, hi=True, sh=True)


def melia_hair(c, spec, hx, hy, pose, cran):
    g = c.g
    P = c.pal
    m = P.m_hair
    head_back(c, spec, hx, hy, pose, lambda *a: None)
    # elegant long hair with headpiece
    hair = cran & (g.cy < hy + 5.5)
    # headpiece
    hp = g.ell(hx, hy - 4.5, 5.0, 2.5)
    hair |= hp
    c.fill(hair, m, hi=True, sh=True, sh_t=2)
    face_bits(c, spec, hx, hy, pose, cran)
    for p0, p1 in [((-4.0, -3), (-2.0, -5)), ((4.0, -3), (2.0, -5))]:
        c.px[g.cap((hx + p0[0], hy + p0[1]), (hx + p1[0], hy + p1[1]), 0.5) & hair] = m.hi
    # headpiece glow
    c.flat(hp, P.m_acc, P["a"])


def melia_deco(c, spec, shx, shy, hipx, hipy, tm, pose):
    g = c.g
    P = c.pal
    belt_back(c, spec, shx, shy, hipx, hipy, tm, pose, dy=-1.0)
    # flowing robe hem
    y = int(shy + 1)
    c.flat(g.rect(0, y, 31, y) & tm & g.rect(int(shx - 3), 0, int(shx + 2), 31), P.m_acc, P["a_s"])


def staff(c, spec, hand, pose):
    g = c.g
    P = c.pal
    dx, dy = wdir(pose.wang)
    L = 16.0 * pose.wlen
    x, y = hand
    nx, ny = -dy, dx
    shaft = g.cap((x - dx * 3, y - dy * 3), (x + dx * L, y + dy * L), 1.0)
    c.fill(shaft, P.m_blade, hi=True, sh=True)
    # orb at top
    orb = g.ell(x + dx * L, y + dy * L, 2.0, 2.0)
    c.flat(orb, P.m_blade, P["mc"])


def reyn_deco(c, spec, shx, shy, hipx, hipy, tm, pose):
    g = c.g
    P = c.pal
    # back plate bands
    y = int(round(shy + TLmid(spec)))
    c.flat(g.rect(0, y, 31, y) & tm, P.m_cloth, P["c_s"])
    belt_back(c, spec, shx, shy, hipx, hipy, tm, pose, dy=-2.0)
    # pauldrons
    for sd in (-1, 1):
        pm = g.ell(shx + sd * 5.6, shy + 1.8, 2.8, 2.4)
        c.fill(pm, P.m_cloth, hi=True, sh=True)


def TLmid(spec):
    return 4.0


def fiora_deco(c, spec, shx, shy, hipx, hipy, tm, pose):
    g = c.g
    P = c.pal
    belt_back(c, spec, shx, shy, hipx, hipy, tm, pose, dy=-1.5)
    y = int(shy + 1)
    c.flat(g.rect(0, y, 31, y) & tm & g.rect(int(shx - 3), 0, int(shx + 2), 31), P.m_acc, P["a"])


def make_party():
    M = []
    # ---- Shulk
    P = bpal("b_shulk", [("ol", "#34202e"), ("skin", "#f4bd96"), ("skin_s", "#c9807c"),
                         ("hair_h", "#fbe88e"), ("hair", "#e0a85a"), ("hair_s", "#a6643e"),
                         ("c_h", "#ff7e5e"), ("c", "#d83c3c"), ("c_s", "#8e2446"),
                         ("a", "#f8f0e4"), ("a_s", "#b6b2d2"), ("l", "#4a6cc8"), ("l_s", "#2a3a86"),
                         ("mc", "#5fe4f0"), ("mm", "#ff6cc8")],
             [("skin", "skin", "skin", "skin_s", "ol", "skin_s"), ("hand", "skin", "skin", "skin_s", "ol", "skin_s"),
              ("hair", "hair_h", "hair", "hair_s", "ol", "hair_s"), ("cloth", "c_h", "c", "c_s", "ol", "c_s"),
              ("acc", "a", "a", "a_s", "ol", "a_s"), ("belt", "hair_h", "hair_h", "hair", "ol", "hair"),
              ("pants", "l", "l", "l_s", "ol", "l_s"), ("boots", "a", "a_s", "l_s", "ol", "l_s"),
              ("blade", "mc", "mc", "l", "ol", "l")])
    M.append(BSpec("shulk", P, hair=shulk_hair, torso_deco=shulk_deco, weapon=monado, eye=P["l_s"],
                   arm_style=lambda side, P=P: (P.m_cloth, P.m_acc)))
    # ---- Reyn
    P = bpal("b_reyn", [("ol", "#3a2024"), ("skin_h", "#ffdcb2"), ("skin", "#e8aa78"), ("skin_s", "#b86e68"),
                        ("hair_h", "#e8804c"), ("hair", "#b84a2a"), ("hair_s", "#762a2c"),
                        ("c_h", "#ffc062"), ("c", "#e08a34"), ("c_s", "#9a5030"),
                        ("a", "#d4d4e4"), ("a_s", "#7c7c9c"), ("l", "#4a4864"), ("l_s", "#2c2a40"), ("x", "#d83c3c")],
             [("skin", "skin_h", "skin", "skin_s", "ol", "skin_s"), ("hand", "skin_h", "skin", "skin_s", "ol", "skin_s"),
              ("hair", "hair_h", "hair", "hair_s", "ol", "hair_s"), ("cloth", "c_h", "c", "c_s", "ol", "c_s"),
              ("acc", "a", "a", "a_s", "ol", "a_s"), ("belt", "l", "l_s", "l_s", "ol", "l_s"),
              ("pants", "l", "l", "l_s", "ol", "l_s"), ("boots", "a", "a_s", "l_s", "ol", "l_s")])
    M.append(BSpec("reyn", P, hair=reyn_hair, torso_deco=reyn_deco, weapon=gunlance, eye=P["l_s"],
                   arm_style=lambda side, P=P: (P.m_cloth, P.m_acc), w_sh=6.0, w_wa=4.8, flare=0.5))
    # ---- Fiora
    P = bpal("b_fiora", [("ol", "#3a2430"), ("skin_h", "#ffeadb"), ("skin", "#fac9ab"), ("skin_s", "#d08e8c"),
                         ("hair_h", "#946052"), ("hair", "#5e3834"), ("hair_s", "#3a2230"),
                         ("c_h", "#98ecea"), ("c", "#4cb8cc"), ("c_s", "#2c7690"),
                         ("a", "#fcf4ee"), ("a_s", "#bcc0dc"), ("l", "#8c5c3c"), ("l_s", "#5a3428"), ("x", "#e0506c")],
             [("skin", "skin_h", "skin", "skin_s", "ol", "skin_s"), ("hand", "skin_h", "skin", "skin_s", "ol", "skin_s"),
              ("hair", "hair_h", "hair", "hair_s", "ol", "hair_s"), ("cloth", "c_h", "c", "c_s", "ol", "c_s"),
              ("acc", "a", "a", "a_s", "ol", "a_s"), ("belt", "a", "a_s", "a_s", "ol", "a_s"),
              ("pants", "a", "a", "a_s", "ol", "a_s"), ("boots", "l", "l", "l_s", "ol", "l_s"),
              ("blade", "a", "a", "a_s", "ol", "a_s")])
    M.append(BSpec("fiora", P, hair=fiora_hair, torso_deco=fiora_deco, weapon=shortsword, eye=P["l_s"],
                   arm_style=lambda side, P=P: (P.m_cloth, P.m_cloth), w_sh=4.8, w_wa=3.8, flare=0.8, skirt=3.0))
    # ---- Dunban
    P = bpal("b_dunban", [("ol", "#2a1820"), ("skin_h", "#ffe0c8"), ("skin", "#e8b88c"), ("skin_s", "#c88478"),
                          ("hair_h", "#ffd890"), ("hair", "#e0a050"), ("hair_s", "#a06030"),
                          ("c_h", "#f0e0c0"), ("c", "#d0b880"), ("c_s", "#907850"),
                          ("a", "#f0d0a0"), ("a_s", "#b09070"), ("l", "#403020"), ("l_s", "#201810"),
                          ("x", "#d83c3c")],
             [("skin", "skin_h", "skin", "skin_s", "ol", "skin_s"), ("hand", "skin_h", "skin", "skin_s", "ol", "skin_s"),
              ("hair", "hair_h", "hair", "hair_s", "ol", "hair_s"), ("cloth", "c_h", "c", "c_s", "ol", "c_s"),
              ("acc", "a", "a", "a_s", "ol", "a_s"), ("belt", "x", "x", "x", "ol", "x"),
              ("pants", "l", "l", "l_s", "ol", "l_s"), ("boots", "a", "a_s", "l_s", "ol", "l_s"),
              ("blade", "a", "a", "a_s", "ol", "a_s")])
    M.append(BSpec("dunban", P, hair=dunban_hair, torso_deco=dunban_deco, weapon=shortsword, eye=P["l_s"],
                   arm_style=lambda side, P=P: (P.m_cloth, P.m_acc), w_sh=4.5, w_wa=3.5, flare=1.0))
    # ---- Melia
    P = bpal("b_melia", [("ol", "#302038"), ("skin_h", "#ffe8f0"), ("skin", "#f0c8e0"), ("skin_s", "#d0a0c0"),
                         ("hair_h", "#d0a0f0"), ("hair", "#a070d0"), ("hair_s", "#704090"),
                         ("c_h", "#f0e0ff"), ("c", "#d0b8e8"), ("c_s", "#9078b0"),
                         ("a", "#f8f0ff"), ("a_s", "#c0b0e0"), ("l", "#503070"), ("l_s", "#281838"),
                         ("mc", "#f080ff")],
             [("skin", "skin_h", "skin", "skin_s", "ol", "skin_s"), ("hand", "skin_h", "skin", "skin_s", "ol", "skin_s"),
              ("hair", "hair_h", "hair", "hair_s", "ol", "hair_s"), ("cloth", "c_h", "c", "c_s", "ol", "c_s"),
              ("acc", "a", "a", "a_s", "ol", "a_s"), ("belt", "mc", "mc", "mc", "ol", "mc"),
              ("pants", "a", "a", "a_s", "ol", "a_s"), ("boots", "l", "l", "l_s", "ol", "l_s"),
              ("blade", "mc", "mc", "mc", "ol", "mc")])
    M.append(BSpec("melia", P, hair=melia_hair, torso_deco=melia_deco, weapon=staff, eye=P["mc"],
                   arm_style=lambda side, P=P: (P.m_cloth, P.m_cloth), w_sh=4.0, w_wa=3.0, flare=1.2, skirt=4.0))
    return M


def party_poses(name):
    F = BPose
    wa = {"shulk": (20, 1.0), "reyn": (18, 1.0), "fiora": (24, 1.0), "dunban": (22, 1.0), "melia": (18, 1.0), "tess": (22, 1.0)}[name]
    big = name not in ("fiora", "melia", "tess")
    ps = []
    ps.append(F(rarm=(1.6, 7.6), wang=wa[0], wlen=wa[1], larm=(-0.8, 8.4)))
    ps.append(F(crouch=1.0, rarm=(1.6, 6.8), wang=wa[0] + 5, wlen=wa[1], larm=(-0.8, 7.6), hdx=0.0))
    ps.append(F(lean=-1.4, hdx=-0.4, crouch=0.6, dx=-0.5, rarm=(2.4, -2.6), wang=60, wlen=wa[1] * 0.9, larm=(-2.0, 5.5),
                feet=[(-3.8, 0), (3.2, 0)]))
    ps.append(F(lean=0.8, hdx=0.6, crouch=2.0, dy=-0.5, rarm=(-3.2, 0.6), wang=-62, wlen=wa[1] * 0.9, larm=(-4.5, 4.5),
                feet=[(-5.0, 0), (4.4, 0)], face="cheek"))
    ps.append(F(lean=0.4, crouch=1.2, rarm=(2.2, 5.6), wang=95, wlen=wa[1] * 0.75, larm=(-1.5, 7.0), feet=[(-4.0, 0), (4.0, 0)]))
    ps.append(F(lean=1.8, hdx=1.6, hdy=0.6, crouch=1.2, dx=-0.3, face="hurt", rarm=(3.4, 3.2), wang=140, wlen=wa[1] * 0.6,
                larm=(-3.6, 2.2), feet=[(-4.4, 0), (3.2, 0)]))
    ps.append(F(crouch=0.0, rarm=(1.8, -4.8), wang=38, wlen=0.62 if big else 0.9, larm=(-1.8, -3.6), glow=False, face="back"))
    ps.append(F(crouch=-0.6, dy=-0.3, rarm=(2.0, -6.0), wang=30, wlen=0.62 if big else 0.9, larm=(-2.0, -5.0), glow=True))
    ps.append(F(rarm=(2.4, -4.4), wang=14, wlen=0.62 if big else 0.9, larm=(1.4, 5.8), hdy=-0.3, face="cheek"))
    ps.append(F(dy=-2.0, feet=[(-3.0, 1.5), (3.0, 1.5)], rarm=(2.6, -5.8), wang=16, wlen=0.62 if big else 0.9, larm=(-2.6, -5.4), face="cheek"))
    ps.append(F(dy=3.5, crouch=4.0, hdx=-1.0, hdy=2.0, feet=[(-4.6, 0), (4.6, 0)], rarm=(2.6, 3.6), wang=92, wlen=0.5, larm=(-2.4, 4.2), face="back"))
    return ps


def render_party(spec):
    return [draw_party(spec, p) for p in party_poses(spec.name)]
