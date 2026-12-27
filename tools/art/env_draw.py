"""Procedural pixel-art toolkit for the environment art (ramps, canvas, textures, sprites)."""
import random
import numpy as np
from PIL import Image, ImageDraw


# ------------------------------------------------------------------ colour
def S(c):
    return tuple(int(((v >> 3) << 3) | (v >> 5)) for v in c)


def R(*cols):
    return [S(c) for c in cols]


def mix(a, b, t):
    return S(tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)))


def shadow_c(c, k=1.0):
    r, g, b = c
    return S((int(r * (1 - .28 * k) + 2), int(g * (1 - .30 * k) + 2), int(b * (1 - .12 * k) + 20 * k)))


# ramps light -> dark
PAVE = R((248, 238, 196), (236, 216, 166), (218, 192, 142), (192, 160, 122), (158, 126, 110), (122, 96, 102))
GRASS = R((196, 228, 104), (146, 204, 84), (104, 174, 72), (72, 142, 68), (52, 112, 68), (38, 84, 70))
PLAST = R((255, 247, 208), (246, 229, 184), (228, 201, 156), (200, 169, 136), (164, 135, 122), (128, 105, 110))
ROOFB = R((184, 230, 240), (124, 190, 220), (86, 150, 196), (60, 112, 168), (44, 82, 136), (34, 58, 104))
ROOFT = R((252, 200, 136), (234, 152, 98), (202, 106, 78), (162, 74, 68), (122, 56, 66), (88, 42, 62))
WOOD = R((214, 156, 92), (174, 116, 68), (132, 84, 58), (96, 60, 54), (66, 44, 50))
FOUND = R((196, 184, 178), (160, 148, 152), (128, 118, 132), (98, 90, 114), (72, 66, 94))
MARB = R((252, 252, 246), (230, 240, 240), (198, 214, 226), (162, 182, 208), (126, 142, 186), (94, 106, 152))
WATER = R((196, 246, 246), (136, 224, 238), (86, 188, 226), (60, 150, 208), (48, 110, 180), (42, 78, 142))
TEAL = R((176, 230, 218), (116, 188, 186), (76, 142, 160), (54, 102, 128), (42, 70, 100))
SKY = R((84, 140, 222), (102, 160, 232), (122, 178, 238), (144, 196, 242), (168, 212, 244), (194, 228, 244), (222, 240, 240), (248, 244, 216))
CLOUD = R((255, 252, 240), (226, 238, 248), (190, 214, 238), (156, 188, 224))
BION = R((228, 240, 248), (186, 208, 228), (144, 172, 206), (108, 136, 180), (82, 102, 148), (60, 72, 114), (44, 50, 90))
GLOW = R((156, 248, 240), (88, 210, 228), (56, 158, 204))
GOLD = R((255, 236, 150), (240, 200, 100), (198, 148, 74))
HAZE = R((214, 226, 234), (180, 204, 226), (152, 180, 210), (124, 152, 188))
LEAF = R((176, 220, 96), (124, 190, 78), (88, 158, 70), (60, 126, 66), (44, 96, 66), (34, 70, 64))
FLOW = R((252, 250, 236), (255, 226, 110), (240, 132, 152), (160, 150, 240), (232, 84, 96))
CLOTH_R = R((244, 130, 110), (214, 84, 84), (166, 58, 74), (120, 44, 66))
CLOTH_B = R((150, 200, 240), (98, 150, 214), (68, 100, 172), (50, 66, 126))
CLOTH_W = R((255, 252, 240), (232, 232, 232), (198, 202, 220), (160, 164, 196))
CLOTH_Y = R((255, 236, 134), (240, 196, 84), (206, 146, 66), (160, 106, 60))
CLOTH_G = R((176, 228, 140), (120, 192, 106), (78, 150, 90), (54, 108, 80))

# attack-variant explicit mappings (same indices, different palette) -----------------------------------------
ALT = {}


def _alt(src, dst):
    for a, b in zip(src, dst):
        ALT[a] = S(b)


_alt(SKY, [(66, 30, 58), (92, 36, 64), (126, 46, 66), (162, 60, 62), (198, 82, 56), (226, 112, 58), (248, 154, 72), (255, 204, 108)])
_alt(CLOUD, [(190, 118, 92), (146, 86, 80), (104, 62, 72), (72, 48, 66)])
_alt(BION, [(255, 208, 138), (238, 152, 102), (194, 100, 88), (144, 68, 82), (104, 50, 78), (74, 40, 68), (54, 34, 58)])
_alt(GLOW, [(255, 240, 160), (255, 186, 80), (232, 120, 60)])
_alt(HAZE, [(214, 134, 98), (186, 108, 88), (154, 88, 84), (130, 70, 80)])
_alt([GOLD[0], GOLD[1], GOLD[2]], [(255, 250, 190), (255, 214, 100), (240, 150, 60)])


def alt_color(c):
    if c in ALT:
        return ALT[c]
    r, g, b = c
    # smoky dusk: warm, desaturate, darken slightly
    l = 0.3 * r + 0.55 * g + 0.15 * b
    r2 = r * 0.55 + l * 0.45
    g2 = g * 0.55 + l * 0.45
    b2 = b * 0.55 + l * 0.45
    r2, g2, b2 = r2 * 1.12 + 22, g2 * 0.86 + 6, b2 * 0.68 + 4
    return S((min(255, int(r2 * .94)), min(255, int(g2 * .92)), min(255, int(b2 * .9))))


# ------------------------------------------------------------------ misc
def hsh(*v):
    h = 2166136261
    for x in v:
        h ^= (int(x) & 0xffffffff)
        h = (h * 16777619) & 0xffffffff
    h ^= h >> 15
    h = (h * 2246822519) & 0xffffffff
    h ^= h >> 13
    return h


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def bayer_mask(w, h, t, ox=0, oy=0):
    """Boolean mask: True where ordered-dither says 'upper colour' for fraction t in 0..1 (coords world aligned)."""
    ys = (np.arange(h)[:, None] + oy) % 4
    xs = (np.arange(w)[None, :] + ox) % 4
    return BAYER[ys, xs] < t


class Cv:
    def __init__(self, w, h, fill=None):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0) if fill is None else tuple(fill) + (255,))
        self.d = ImageDraw.Draw(self.im)

    @staticmethod
    def _c(c):
        return tuple(c) + (255,) if len(c) == 3 else tuple(c)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((x, y), self._c(c))

    def rect(self, x0, y0, x1, y1, c):
        if x1 >= x0 and y1 >= y0:
            self.d.rectangle([x0, y0, x1, y1], fill=self._c(c))

    def line(self, pts, c, w=1):
        self.d.line(pts, fill=self._c(c), width=w)

    def poly(self, pts, c):
        self.d.polygon(pts, fill=self._c(c))

    def ell(self, x0, y0, x1, y1, c):
        self.d.ellipse([x0, y0, x1, y1], fill=self._c(c))

    def clear(self, x0, y0, x1, y1):
        self.d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 0))

    def arr(self):
        return np.array(self.im)

    def set_arr(self, a):
        self.im = Image.fromarray(np.ascontiguousarray(a), "RGBA")
        self.d = ImageDraw.Draw(self.im)

    def paste(self, other, x, y):
        self.im.paste(other.im, (x, y), other.im)

    def get(self, x, y):
        return self.im.getpixel((x, y))[:3]


def dither_rect(cv, x0, y0, x1, y1, ca, cb, t):
    """Fill rect with ordered dither between ca (t=0) and cb (t=1)."""
    w, h = x1 - x0 + 1, y1 - y0 + 1
    m = bayer_mask(w, h, t, x0, y0)
    for yy in range(h):
        for xx in range(w):
            cv.px(x0 + xx, y0 + yy, cb if m[yy, xx] else ca)


def shade_region(cv, mask, k=1.0):
    """Darken (hue-shifted) pixels of cv where mask (h,w) True and alpha>0."""
    a = cv.arr()
    sel = mask & (a[..., 3] > 0)
    ys, xs = np.nonzero(sel)
    cache = {}
    for y, x in zip(ys, xs):
        c = tuple(int(v) for v in a[y, x, :3])
        if c not in cache:
            cache[c] = shadow_c(c, k)
        a[y, x, :3] = cache[c]
    cv.set_arr(a)


# ------------------------------------------------------------------ tileable textures
def grass_tex(P=32, seed=11):
    rng = random.Random(seed)
    t = np.full((P, P), 2, np.uint8)
    for _ in range(int(P * P / 26)):
        x, y = rng.randrange(P), rng.randrange(P)
        for dx, dy in rng.choice([[(0, 0), (1, 0), (1, 1)], [(0, 0), (1, 0), (2, 0), (1, 1)], [(0, 0), (0, 1), (1, 1)]]):
            t[(y + dy) % P, (x + dx) % P] = 3
    for _ in range(int(P * P / 22)):
        x, y = rng.randrange(P), rng.randrange(P)
        t[y % P, x % P] = 1
        t[y % P, (x + 2) % P] = 1
        t[(y + 1) % P, (x + 1) % P] = 1
        if rng.random() < .5:
            t[(y + 2) % P, (x + 1) % P] = 4
        if rng.random() < .35:
            t[(y - 1) % P, (x + 1) % P] = 0
    return t


def cobble_tex(P=32, seed=5, n=4):
    """Return (shade index table) as RGB (P,P,3) built from the PAVE ramp: toroidal Voronoi cobbles."""
    rng = random.Random(seed)
    cell = P // n
    seeds = []
    for j in range(n):
        for i in range(n):
            ox = (cell // 2) * (j % 2)
            seeds.append(((i * cell + cell // 2 + ox + rng.randint(-2, 2)) % P, (j * cell + cell // 2 + rng.randint(-2, 2)) % P))
    ys, xs = np.mgrid[0:P, 0:P]
    best = None
    lab = np.zeros((P, P), np.int32)
    bd = np.full((P, P), 1e9)
    for k, (sx, sy) in enumerate(seeds):
        dx = np.minimum(abs(xs - sx), P - abs(xs - sx)).astype(float)
        dy = np.minimum(abs(ys - sy), P - abs(ys - sy)).astype(float)
        d = dx * dx * 0.85 + dy * dy * 1.25
        m = d < bd
        bd[m] = d[m]
        lab[m] = k
    out = np.zeros((P, P, 3), np.uint8)
    for y in range(P):
        for x in range(P):
            l = lab[y, x]
            lr, ld = lab[y, (x + 1) % P], lab[(y + 1) % P, x]
            ll, lu = lab[y, (x - 1) % P], lab[(y - 1) % P, x]
            tint = hsh(l, seed) % 3
            base = (PAVE[2], PAVE[1], PAVE[2])[tint]
            hi = (PAVE[1], PAVE[0], PAVE[0])[tint]
            sh = (PAVE[3], PAVE[2], PAVE[3])[tint]
            if lr != l or ld != l:
                c = PAVE[4] if (lr != l and ld != l) or tint != 1 else PAVE[3]
                if lr != l and ld == l and tint == 2:
                    c = PAVE[3]
            elif ll != l or lu != l:
                c = hi
            else:
                c = base
                if hsh(x, y, seed) % 23 == 0:
                    c = sh
            out[y, x] = c
    return out


# ------------------------------------------------------------------ sprites: props (transparent bg)
def sp_barrel(c=WOOD):
    s = Cv(16, 16)
    s.ell(2, 1, 13, 5, c[0])  # top
    s.ell(3, 2, 12, 4, c[3])
    s.rect(2, 3, 13, 13, c[2])
    s.rect(2, 3, 4, 13, c[1])
    s.rect(11, 3, 13, 13, c[3])
    s.rect(2, 10, 13, 13, c[2])
    s.rect(2, 10, 4, 13, c[1])
    s.rect(11, 10, 13, 13, c[3])
    s.ell(2, 11, 13, 15, c[3])
    s.rect(3, 12, 12, 13, c[2])
    s.rect(2, 5, 13, 5, FOUND[3])
    s.rect(2, 11, 13, 11, FOUND[3])
    s.rect(2, 5, 4, 5, FOUND[1])
    s.rect(2, 11, 4, 11, FOUND[1])
    s.ell(3, 2, 12, 4, WOOD[0])
    s.ell(4, 2, 11, 3, WOOD[1])
    s.rect(4, 2, 7, 2, WOOD[0])
    return s


def sp_crate(c=WOOD, items=None):
    s = Cv(16, 16)
    s.rect(1, 3, 14, 14, c[3])
    s.rect(2, 4, 13, 13, c[1])
    s.rect(2, 4, 13, 5, c[0])
    for x in range(2, 14, 4):
        s.rect(x, 6, x, 13, c[2])
    s.rect(1, 3, 14, 3, c[0])
    s.rect(1, 3, 1, 14, c[0])
    s.rect(14, 4, 14, 14, c[4])
    s.rect(1, 14, 14, 14, c[4])
    s.line([(2, 6), (13, 13)], c[3])
    s.line([(13, 6), (2, 13)], c[3])
    if items:
        for k, col in enumerate(items):
            s.ell(2 + k * 4, 0, 5 + k * 4, 3, col[1])
            s.px(3 + k * 4, 0, col[0])
    return s


def sp_planter(flower=2):
    s = Cv(16, 16)
    s.ell(0, 0, 15, 11, GRASS[3])
    s.ell(1, 0, 12, 8, GRASS[2])
    s.ell(2, 1, 8, 5, GRASS[1])
    rng = random.Random(77 + flower)
    for _ in range(11):
        x, y = rng.randint(2, 13), rng.randint(1, 8)
        col = FLOW[rng.choice([0, 1, flower, 3])]
        s.px(x, y, col)
        if rng.random() < .5:
            s.px(x + 1, y, FLOW[1])
    s.rect(1, 9, 14, 14, MARB[3])
    s.rect(1, 9, 14, 10, MARB[0])
    s.rect(1, 9, 3, 14, MARB[1])
    s.rect(12, 10, 14, 14, MARB[4])
    s.rect(2, 11, 13, 11, MARB[2])
    s.rect(1, 15, 14, 15, MARB[5])
    s.rect(0, 9, 0, 14, MARB[2])
    s.rect(15, 9, 15, 14, MARB[5])
    return s


def sp_bench(w=2):
    W = w * 16
    s = Cv(W, 16)
    s.rect(2, 12, 4, 15, FOUND[3])
    s.rect(W - 5, 12, W - 3, 15, FOUND[4])
    s.rect(1, 5, W - 2, 9, WOOD[1])
    s.rect(1, 5, W - 2, 6, WOOD[0])
    s.rect(1, 9, W - 2, 10, WOOD[3])
    s.rect(1, 1, W - 2, 3, WOOD[2])
    s.rect(1, 1, W - 2, 1, WOOD[0])
    s.rect(1, 4, W - 2, 4, WOOD[4])
    s.rect(2, 3, 3, 7, FOUND[2])
    s.rect(W - 4, 3, W - 3, 7, FOUND[4])
    for x in range(4, W - 4, 5):
        s.px(x, 7, WOOD[2])
    return s


def sp_lamp_base():
    s = Cv(16, 16)
    s.ell(3, 11, 12, 15, FOUND[3])
    s.rect(4, 11, 11, 13, FOUND[2])
    s.rect(4, 11, 6, 13, FOUND[0])
    s.rect(6, 0, 9, 11, TEAL[3])
    s.rect(6, 0, 7, 11, TEAL[1])
    s.rect(9, 0, 9, 11, TEAL[4])
    s.rect(5, 9, 10, 10, TEAL[2])
    s.rect(5, 9, 6, 9, TEAL[0])
    return s


def sp_lamp_head(lit=True):
    s = Cv(16, 16)
    s.rect(7, 8, 8, 15, TEAL[3])
    s.rect(7, 8, 7, 15, TEAL[1])
    s.rect(8, 8, 8, 15, TEAL[4])
    s.rect(4, 7, 11, 8, TEAL[2])
    s.rect(4, 7, 11, 7, TEAL[0])
    s.rect(5, 2, 10, 6, GOLD[0])
    s.rect(6, 3, 9, 5, (255, 252, 214))
    s.rect(5, 2, 5, 6, GOLD[1])
    s.rect(10, 2, 10, 6, GOLD[2])
    s.poly([(4, 2), (11, 2), (9, 0), (6, 0)], TEAL[2])
    s.px(7, 0, TEAL[0])
    s.rect(4, 6, 11, 6, TEAL[3])
    return s


def sp_tree(variant=0):
    """Tree sprite 48x56: canopy (rows 0..39) -> over; trunk (rows 36..55) -> ground.  Returns (canopy Cv, trunk Cv)."""
    rng = random.Random(900 + variant)
    can = Cv(48, 40)
    cl = [(24, 20, 20), (13, 24, 13), (35, 24, 13), (18, 11, 12), (31, 12, 12), (10, 15, 9), (38, 16, 9)]
    # dark base shape
    for cx, cy, r in cl:
        can.ell(cx - r, cy - r + 2, cx + r, cy + r + 2, LEAF[4])
    for cx, cy, r in cl:
        can.ell(cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1, LEAF[3])
    for cx, cy, r in cl:
        can.ell(cx - r + 2, cy - r, cx + r - 3, cy + r - 4, LEAF[2])
    for cx, cy, r in cl:
        can.ell(cx - r + 4, cy - r + 1, cx + r - 7, cy + r - 8, LEAF[1])
    for cx, cy, r in cl[:5]:
        can.ell(cx - r + 6, cy - r + 3, cx + r - 11, cy + r - 13, LEAF[0])
    # leaf texture: dark & light dots
    a = can.arr()
    for _ in range(90):
        x, y = rng.randrange(48), rng.randrange(40)
        if a[y, x, 3]:
            c = tuple(int(v) for v in a[y, x, :3])
            if c in (LEAF[2], LEAF[1]):
                can.px(x, y, LEAF[3] if rng.random() < .5 else LEAF[0])
                if rng.random() < .5:
                    can.px(x + 1, y, LEAF[3])
    # dithered underside
    a = can.arr()
    for y in range(40):
        for x in range(48):
            if a[y, x, 3] and y > 24 and ((x + y) & 1) == 0 and tuple(a[y, x, :3]) == LEAF[3]:
                can.px(x, y, LEAF[4])
    tr = Cv(48, 20)
    tr.rect(20, 2, 27, 17, WOOD[2])
    tr.rect(20, 2, 22, 17, WOOD[1])
    tr.rect(26, 2, 27, 17, WOOD[3])
    tr.rect(22, 3, 22, 14, WOOD[0])
    tr.poly([(17, 19), (20, 14), (27, 14), (31, 19)], WOOD[3])
    tr.rect(18, 17, 21, 19, WOOD[2])
    tr.rect(21, 12, 24, 13, WOOD[3])
    return can, tr
