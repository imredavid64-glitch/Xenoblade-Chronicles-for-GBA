#!/usr/bin/env python3
"""World maps for the Xenoblade GBA port: 19 procedurally generated field maps (+ the hand-built Colony 9
Square and Lab from build_env.py), their exits / landmarks / encounter tables, and the world-map still.

Not a build_*.py on purpose: build_env.py imports it and emits everything into src/gen/env.c|h (maps) and
src/gen/world_data.c|h (MapDef table), so the generators stay one pass.

Art approach: ONE shared metatile set whose palette banks are *roles* (ground, path, foliage, rock, wall, water,
roof, glow, wood, dark).  Every theme just supplies different role colours, so the same tiles read as grass,
snow-white Alcamoth marble, Mechonis steel or a violet Memory Space.
"""
import random, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from gbalib import Emitter, image_to_tiles4, dedupe_tiles4, lz77, rgb555

MA_SOLID = 1; MA_WATER = 2; MA_DOOR = 4
DIR_DOWN, DIR_UP, DIR_LEFT, DIR_RIGHT = 0, 1, 2, 3

# palette index names inside a role bank
P1, P2, P3, P4, P5, P6, HI, AC, S1, S2, S3, S4, S5, S6, DK = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15

# ----------------------------------------------------------------------------------------------- palettes
def mix(a, b, t): return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))

def ramp(c, n=6):
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(mix(c, (255, 255, 240), (.38 - t) / .38 * .55) if t < .38 else mix(c, (18, 14, 34), (t - .38) / .62 * .64))
    return out

def role_bank(prim, sec, acc, dark):
    return [(0, 0, 0)] + ramp(prim) + [mix(prim, (255, 255, 255), .72), acc] + ramp(sec) + [mix(dark, (0, 0, 0), .35)]

BASE = dict(ground=(112, 176, 84), ground2=(206, 186, 148), foliage=(66, 136, 72), rock=(158, 156, 166),
            wall=(232, 220, 196), water=(84, 152, 204), roof=(206, 94, 72), glow=(120, 232, 240),
            wood=(156, 104, 62), dark=(54, 46, 64), accent=(255, 222, 120))
THEME_COL = {
    'town': {},
    'gaur': dict(ground=(126, 190, 84), ground2=(214, 196, 140), foliage=(74, 150, 70), rock=(176, 170, 160), water=(86, 160, 214), glow=(150, 240, 230)),
    'leg': dict(ground=(178, 160, 112), ground2=(214, 190, 140), foliage=(110, 140, 70), rock=(150, 140, 130), water=(92, 150, 190), dark=(56, 46, 56), accent=(255, 200, 110)),
    'cave': dict(ground=(96, 86, 110), ground2=(140, 120, 110), foliage=(80, 120, 100), rock=(110, 100, 122), wall=(150, 140, 150), water=(60, 110, 160), glow=(120, 210, 255), wood=(120, 90, 70), dark=(30, 26, 44), accent=(130, 235, 255)),
    'forest': dict(ground=(84, 150, 80), ground2=(170, 150, 100), foliage=(40, 104, 60), rock=(120, 130, 120), glow=(190, 255, 150), wood=(120, 84, 52), dark=(22, 42, 40), accent=(255, 240, 140)),
    'marsh': dict(ground=(112, 130, 80), ground2=(150, 130, 90), foliage=(90, 120, 70), rock=(110, 110, 100), water=(70, 120, 120), glow=(180, 255, 160), wood=(110, 84, 60), dark=(36, 44, 40), accent=(210, 255, 150)),
    'coast': dict(ground=(230, 214, 160), ground2=(180, 150, 110), foliage=(80, 150, 100), rock=(170, 160, 160), water=(60, 160, 220), glow=(180, 255, 255), dark=(40, 60, 90), accent=(255, 240, 190)),
    'alcamoth': dict(ground=(232, 236, 246), ground2=(190, 200, 230), foliage=(130, 190, 170), rock=(210, 214, 235), wall=(240, 240, 250), water=(130, 190, 240), roof=(130, 150, 220), glow=(255, 255, 200), wood=(200, 180, 140), dark=(70, 80, 130), accent=(255, 230, 130)),
    'mech': dict(ground=(110, 118, 134), ground2=(150, 156, 170), foliage=(90, 110, 100), rock=(90, 96, 112), wall=(130, 138, 156), water=(60, 80, 110), roof=(160, 80, 70), glow=(255, 170, 70), wood=(130, 100, 80), dark=(30, 34, 48), accent=(255, 170, 60)),
    'core': dict(ground=(96, 60, 70), ground2=(160, 96, 90), foliage=(110, 70, 80), rock=(110, 70, 80), wall=(140, 90, 100), water=(80, 40, 60), roof=(180, 70, 60), glow=(255, 90, 80), wood=(120, 70, 60), dark=(28, 16, 28), accent=(255, 110, 70)),
    'prison': dict(ground=(90, 100, 96), ground2=(140, 140, 120), foliage=(90, 110, 90), rock=(80, 86, 90), wall=(120, 124, 120), water=(60, 90, 100), glow=(200, 255, 170), wood=(110, 90, 70), dark=(24, 28, 30), accent=(255, 230, 110)),
    'memory': dict(ground=(60, 40, 110), ground2=(150, 110, 210), foliage=(110, 90, 200), rock=(100, 80, 170), wall=(150, 130, 220), water=(80, 60, 160), roof=(190, 120, 220), glow=(255, 200, 255), wood=(130, 100, 190), dark=(20, 12, 50), accent=(130, 255, 255)),
}
# bank layout: (primary role, secondary role)
BANK_ROLES = [('ground', 'rock'), ('ground2', 'ground'), ('foliage', 'wood'), ('rock', 'dark'), ('wall', 'roof'),
              ('water', 'ground2'), ('roof', 'wall'), ('glow', 'dark'), ('wood', 'foliage'), ('dark', 'rock')]
B_GA, B_GB, B_FO, B_RK, B_WL, B_WA, B_RF, B_GL, B_WD, B_DK = range(10)

def theme_pal(name):
    col = dict(BASE); col.update(THEME_COL[name])
    ents = []
    for p, s in BANK_ROLES:
        ents += role_bank(col[p], col[s], col['accent'], col['dark'])
    ents += [(0, 0, 0)] * (192 - len(ents))          # banks 10,11 unused
    return [rgb555(*c) for c in ents] + [0] * (256 - 192), ents

# ----------------------------------------------------------------------------------------------- drawing
def D(a, fn):
    im = Image.fromarray(a); d = ImageDraw.Draw(im); fn(d); a[:] = np.array(im)

def rect(a, xy, c): a[xy[1]:xy[3] + 1, xy[0]:xy[2] + 1] = c
def noise(a, rr, base, alts):
    a[:] = base
    for y in range(16):
        for x in range(16):
            r = rr.random(); acc = 0
            for i, p in alts:
                acc += p
                if r < acc: a[y, x] = i; break

def draw_landmark(a, bg, edge, mid, c1, c2, c3, dk):
    """Ether landmark plate: a glowing crystal on a pedestal.  Palette indexes are passed so the old
    Colony 9 tileset (different banks) can reuse it."""
    a[:] = bg
    a[0, :] = a[15, :] = a[:, 0] = a[:, 15] = edge
    def f(d):
        d.ellipse((1, 8, 14, 15), fill=dk); d.ellipse((2, 8, 13, 14), fill=mid)
        d.polygon([(8, 0), (12, 6), (8, 13), (4, 6)], fill=c2)
        d.polygon([(8, 0), (8, 13), (4, 6)], fill=c3)
        d.line((8, 2, 10, 5), fill=c1)
    D(a, f)

class Lib:
    def __init__(self):
        self.metas = [np.zeros((16, 16), np.uint8)]; self.banks = [0]; self.attrs = [0]; self.names = {'empty': 0}
    def add(self, name, bank, fn, attr=0):
        a = np.zeros((16, 16), np.uint8); fn(a)
        self.metas.append(a); self.banks.append(bank); self.attrs.append(attr); self.names[name] = len(self.metas) - 1

def build_world_lib():
    L = Lib()
    # ---- walkable floors
    def ga(v):
        def f(a):
            rr = random.Random(100 + v)
            noise(a, rr, P2, [(P3, .10), (P1, .06)])
            if v == 1:
                for _ in range(6):
                    x, y = rr.randrange(1, 14), rr.randrange(1, 13); a[y:y + 2, x] = P4
            if v == 2:
                for _ in range(3):
                    x, y = rr.randrange(1, 13), rr.randrange(1, 14); a[y, x:x + 2] = S2
        return f
    for v in range(3): L.add(f'ga{v}', B_GA, ga(v))
    def gfl(a):
        ga(0)(a)
        for x, y in ((3, 4), (10, 11), (13, 5)):
            a[y, x] = HI; a[y, x + 1 if x < 15 else x] = AC; a[y + 1, x] = P4
    L.add('gfl', B_GA, gfl)
    def gb(v):
        def f(a):
            rr = random.Random(200 + v)
            noise(a, rr, P2, [(P3, .12), (P1, .08)])
            if v == 1:
                for _ in range(4):
                    x, y = rr.randrange(1, 13), rr.randrange(1, 14); a[y:y + 2, x:x + 2] = S3
        return f
    for v in range(2): L.add(f'gb{v}', B_GB, gb(v))
    def gstone(a):
        a[:] = P2
        for y in range(16):
            for x in range(16):
                xx = (x + (y // 6 % 2) * 4) % 8
                if y % 6 == 0 or xx == 0: a[y, x] = P4
                elif (x + y) % 9 == 0: a[y, x] = P1
    L.add('gstone', B_RK, gstone)
    def gplank(a):
        for y in range(16):
            band = y // 4
            a[y, :] = P5 if y % 4 == 0 else (P2 if band % 2 == 0 else P3)
            a[y, (band * 5 + 3) % 16] = P5
        for band in range(4): a[band * 4 + 1, 1] = a[band * 4 + 1, 14] = HI
    L.add('gplank', B_WD, gplank)
    def gmetal(hazard):
        def f(a):
            a[:] = P3
            for y in range(16):
                for x in range(16):
                    if x % 8 == 0 or y % 8 == 0: a[y, x] = P5
                    elif x % 8 == 1 or y % 8 == 1: a[y, x] = P2
                    if x % 8 == 4 and y % 8 == 4: a[y, x] = P1
            if hazard:
                for y in range(6, 10):
                    for x in range(16): a[y, x] = AC if ((x + y) // 3) % 2 == 0 else P6
        return f
    L.add('gmetal', B_WL, gmetal(False)); L.add('gmetal2', B_WL, gmetal(True))
    def gwater(a):
        for y in range(16):
            for x in range(16):
                a[y, x] = P2 if ((x + y * 2) // 5) % 3 == 0 else P3
                if (x * 7 + y * 3) % 23 == 0: a[y, x] = HI
    L.add('gwater', B_WA, gwater, MA_WATER)
    L.add('gcave0', B_RK, lambda a: noise(a, random.Random(300), P3, [(P4, .15), (P2, .10)]))
    def gcave1(a):
        rr = random.Random(301); noise(a, rr, P3, [(P4, .10), (P2, .06)])
        x, y = rr.randrange(2, 14), 1
        while y < 15:
            a[y, x] = P5; y += 1; x = max(1, min(14, x + rr.choice((-1, 0, 0, 1))))
    L.add('gcave1', B_RK, gcave1)
    def gglow(a):
        rr = random.Random(302); a[:] = P5
        for y in range(16):
            for x in range(16):
                if x % 8 == 0 or y % 8 == 0: a[y, x] = P4
                if x % 8 == 0 and y % 8 == 0: a[y, x] = P2
                elif rr.random() < .02: a[y, x] = HI
    L.add('gglow', B_GL, gglow)
    arrow = np.zeros((16, 16), bool)
    im = Image.new('L', (16, 16), 0); ImageDraw.Draw(im).polygon([(8, 3), (13, 9), (10, 9), (10, 13), (6, 13), (6, 9), (3, 9)], fill=1)
    arrow = np.array(im) == 1
    for nm, k in (('u', 0), ('l', 1), ('d', 2), ('r', 3)):
        def f(a, k=k):
            gb(0)(a); a[np.rot90(arrow, k)] = AC
        L.add('gex_' + nm, B_GB, f)
    # ---- solid full-tile blocks (their own backdrop, so actors never poke through overhead art)
    def b_tree(a):
        a[:] = P5
        def f(d):
            d.ellipse((-1, 1, 16, 14), fill=P3); d.ellipse((2, 0, 13, 9), fill=P2); d.ellipse((4, 1, 9, 5), fill=P1)
            d.rectangle((6, 12, 9, 15), fill=S2); d.line((0, 15, 15, 15), fill=P6)
        D(a, f)
    L.add('b_tree', B_FO, b_tree, MA_SOLID)
    def b_tree2(a):
        a[:] = P6
        def f(d):
            d.ellipse((0, 3, 9, 14), fill=P3); d.ellipse((6, 1, 15, 12), fill=P3); d.ellipse((1, 4, 6, 8), fill=P2)
            d.ellipse((8, 2, 13, 6), fill=P2); d.point((3, 5), fill=P1); d.point((10, 3), fill=P1)
            d.rectangle((3, 13, 4, 15), fill=S2); d.rectangle((10, 11, 11, 15), fill=S2)
        D(a, f)
    L.add('b_tree2', B_FO, b_tree2, MA_SOLID)
    def b_boulder(a):
        a[:] = P5
        def f(d):
            d.ellipse((1, 3, 14, 15), fill=P3); d.ellipse((3, 4, 10, 10), fill=P2); d.ellipse((4, 5, 7, 7), fill=P1)
            d.line((2, 14, 13, 14), fill=P6)
        D(a, f)
    L.add('b_boulder', B_RK, b_boulder, MA_SOLID)
    def b_cliff(a):
        rr = random.Random(310); a[:] = P3
        for y in range(16):
            a[y, :] = P4 if (y // 4) % 2 else P3
            if y % 5 == 0: a[y, :] = P5
        for _ in range(4):
            x = rr.randrange(1, 15); y = rr.randrange(0, 12); a[y:y + 4, x] = P5
        a[0:2, :] = P1; a[14:16, :] = P6
    L.add('b_cliff', B_RK, b_cliff, MA_SOLID)
    def b_stal(a):
        a[:] = P6
        def f(d):
            d.polygon([(1, 15), (5, 3), (9, 15)], fill=P3); d.polygon([(7, 15), (11, 6), (15, 15)], fill=P4)
            d.line((5, 4, 3, 13), fill=P2); d.line((11, 7, 9, 14), fill=P3)
        D(a, f)
    L.add('b_stal', B_RK, b_stal, MA_SOLID)
    def b_crystal(a):
        a[:] = S4
        def f(d):
            d.polygon([(8, 0), (13, 8), (8, 15), (3, 8)], fill=P2); d.polygon([(8, 0), (8, 15), (3, 8)], fill=P4)
            d.line((8, 2, 11, 7), fill=HI); d.polygon([(2, 10), (4, 11), (3, 15), (1, 13)], fill=P3)
        D(a, f)
    L.add('b_crystal', B_GL, b_crystal, MA_SOLID)
    def b_dead(a):
        a[:] = P6
        def f(d):
            d.line((8, 15, 8, 6), fill=P3, width=2); d.line((8, 10, 3, 4), fill=P3); d.line((8, 8, 13, 3), fill=P3)
            d.line((3, 4, 2, 1), fill=P3); d.line((13, 3, 14, 1), fill=P3); d.line((7, 6, 7, 14), fill=P2)
        D(a, f)
    L.add('b_dead', B_WD, b_dead, MA_SOLID)
    def b_reed(a):
        rr = random.Random(311); a[:] = P6
        for x in range(1, 15, 2):
            h = rr.randrange(6, 14); a[16 - h:16, x] = P2 if x % 4 == 1 else P3; a[16 - h, x] = P1
            if x % 4 == 1: a[16 - h:16 - h + 3, x] = S3
    L.add('b_reed', B_FO, b_reed, MA_SOLID)
    def b_wall(a):
        a[:] = P2
        for y in range(16):
            for x in range(16):
                xx = (x + (y // 5 % 2) * 4) % 8
                if y % 5 == 0 or xx == 0: a[y, x] = P4
        a[0, :] = P1; a[15, :] = P5
    L.add('b_wall', B_WL, b_wall, MA_SOLID)
    def b_pillar(a):
        a[:] = P5; rect(a, (4, 0, 11, 15), P2); rect(a, (4, 0, 5, 15), P1); rect(a, (10, 0, 11, 15), P4)
        rect(a, (2, 0, 13, 2), P3); rect(a, (2, 13, 13, 15), P3)
    L.add('b_pillar', B_WL, b_pillar, MA_SOLID)
    def b_pylon(a):
        a[:] = P5; rect(a, (5, 2, 10, 15), P3); rect(a, (6, 3, 9, 14), P4); rect(a, (3, 0, 12, 2), P2)
        for y in (4, 8, 12): a[y, 7:9] = AC
    L.add('b_pylon', B_WL, b_pylon, MA_SOLID)
    def b_house(a):
        a[:] = P2; rect(a, (0, 13, 15, 15), P4); rect(a, (0, 0, 15, 1), P1)
        for x0 in (2, 9): rect(a, (x0, 3, x0 + 4, 9), P5); rect(a, (x0 + 1, 4, x0 + 3, 8), S1)
    L.add('b_house', B_WL, b_house, MA_SOLID)
    def b_housed(a):
        a[:] = P2; rect(a, (0, 13, 15, 15), P4); rect(a, (0, 0, 15, 1), P1)
        rect(a, (5, 2, 10, 15), P5); rect(a, (6, 3, 9, 15), S4); a[9, 9] = HI; rect(a, (4, 1, 11, 2), P1)
    L.add('b_housed', B_WL, b_housed, MA_SOLID)
    def b_roof(a):
        a[:] = P2
        for y in range(16):
            for x in range(16):
                if y % 4 == 0: a[y, x] = P4
                elif (x + (y // 4) * 4) % 8 == 0: a[y, x] = P3
        a[0:2, :] = P1; a[14:16, :] = P5
    L.add('b_roof', B_RF, b_roof, MA_SOLID)
    def b_crate(a):
        a[:] = P6; rect(a, (1, 1, 14, 14), P3); rect(a, (2, 2, 13, 13), P2)
        D(a, lambda d: (d.line((2, 2, 13, 13), fill=P5), d.line((13, 2, 2, 13), fill=P5)))
    L.add('b_crate', B_WD, b_crate, MA_SOLID)
    def b_machine(a):
        a[:] = P6; rect(a, (1, 2, 14, 14), P3); rect(a, (2, 3, 13, 13), P2); rect(a, (3, 4, 12, 5), P5)
        for x in (3, 6, 9): a[10, x:x + 2] = AC
        rect(a, (11, 8, 13, 12), P4)
    L.add('b_machine', B_WL, b_machine, MA_SOLID)
    L.add('b_lm', B_GL, lambda a: draw_landmark(a, S5, S6, S3, HI, P2, P4, DK), MA_SOLID)

    # ---- Exploration interactables
    def b_chest_closed(a):
        a[:] = P5; rect(a, (2, 4, 13, 15), P3); rect(a, (3, 5, 12, 14), P2)
        D(a, lambda d: (d.line((3, 5, 12, 5), fill=P1), d.line((3, 5, 3, 14), fill=P1),
                        d.line((12, 5, 12, 14), fill=P4), d.line((3, 14, 12, 14), fill=P4)))
    L.add('b_chest_closed', B_WD, b_chest_closed, MA_SOLID)

    def b_chest_open(a):
        a[:] = P5; rect(a, (2, 4, 13, 15), P3); rect(a, (3, 5, 12, 7), P2)
        D(a, lambda d: (d.line((3, 5, 12, 5), fill=P1), d.line((3, 5, 3, 7), fill=P1),
                        d.line((12, 5, 12, 7), fill=P4), d.line((3, 7, 12, 7), fill=P4),
                        d.rectangle((4, 8, 11, 14), fill=HI)))
    L.add('b_chest_open', B_WD, b_chest_open, MA_SOLID)

    def b_sign(a):
        a[:] = P6; rect(a, (5, 1, 10, 12), P3); rect(a, (6, 2, 9, 11), P2)
        D(a, lambda d: (d.line((4, 12, 4, 15), fill=P5, width=2), d.line((11, 12, 11, 15), fill=P5, width=2)))
    L.add('b_sign', B_WD, b_sign, MA_SOLID)

    def b_dig_spot(a):
        a[:] = P6
        D(a, lambda d: (d.ellipse((3, 10, 12, 15), fill=P3), d.line((6, 12, 7, 14), fill=P2),
                        d.line((9, 11, 10, 13), fill=P2)))
    L.add('b_dig_spot', B_FO, b_dig_spot, 0)

    def b_dig_dug(a):
        a[:] = P6
        D(a, lambda d: (d.ellipse((3, 10, 12, 15), fill=P3), d.line((6, 12, 7, 14), fill=P2),
                        d.line((9, 11, 10, 13), fill=P2), d.rectangle((5, 9, 10, 10), fill=S3)))
    L.add('b_dig_dug', B_FO, b_dig_dug, 0)

    def b_fish_spot(a):
        a[:] = P3
        for y in range(16):
            for x in range(16):
                a[y, x] = P2 if ((x + y * 2) // 5) % 3 == 0 else P3
                if (x * 7 + y * 3) % 23 == 0: a[y, x] = HI
        D(a, lambda d: d.ellipse((4, 4, 11, 11), outline=AC, width=1))
    L.add('b_fish_spot', B_WA, b_fish_spot, MA_WATER)

    def b_herb_bush(a):
        a[:] = P6
        D(a, lambda d: (d.ellipse((1, 8, 14, 15), fill=P3), d.ellipse((3, 6, 12, 10), fill=P2),
                        d.ellipse((5, 4, 10, 7), fill=P1), d.point((7, 5), fill=HI)))
    L.add('b_herb_bush', B_FO, b_herb_bush, 0)

    def b_stump(a):
        a[:] = P6
        D(a, lambda d: (d.rectangle((4, 6, 11, 15), fill=P3), d.rectangle((5, 5, 10, 7), fill=P2),
                        d.ellipse((4, 5, 11, 8), fill=P1)))
    L.add('b_stump', B_WD, b_stump, MA_SOLID)

    def b_lever_off(a):
        a[:] = P5; rect(a, (6, 0, 9, 10), P3); rect(a, (7, 1, 8, 9), P2)
        D(a, lambda d: (d.line((6, 10, 9, 10), fill=P4), d.rectangle((5, 10, 10, 15), fill=P6)))
    L.add('b_lever_off', B_WL, b_lever_off, MA_SOLID)

    def b_lever_on(a):
        a[:] = P5; rect(a, (6, 0, 9, 10), P3); rect(a, (7, 1, 8, 9), P2)
        D(a, lambda d: (d.line((6, 10, 9, 10), fill=P4), d.rectangle((5, 10, 10, 15), fill=P6),
                        d.line((7, 1, 9, 10), fill=AC, width=2)))
    L.add('b_lever_on', B_WL, b_lever_on, MA_SOLID)

    def b_gate_closed(a):
        a[:] = P5; rect(a, (2, 0, 13, 15), P3); rect(a, (3, 1, 12, 14), P2)
        for y in range(0, 16, 3): D(a, lambda d, y=y: d.line((2, y, 13, y), fill=P4, width=2))
    L.add('b_gate_closed', B_WL, b_gate_closed, MA_SOLID)

    def b_gate_open(a):
        a[:] = P5; rect(a, (2, 0, 13, 15), P3); rect(a, (3, 1, 12, 14), P2)
        for y in range(0, 16, 3): D(a, lambda d, y=y: d.line((2, y, 13, y), fill=P4, width=1))
        D(a, lambda d: (d.line((1, 1, 2, 14), fill=P6, width=2), d.line((13, 1, 14, 14), fill=P6, width=2)))
    L.add('b_gate_open', B_WL, b_gate_open, 0)

    def b_push_block(a):
        a[:] = P5; rect(a, (1, 1, 14, 14), P3); rect(a, (2, 2, 13, 13), P2)
        D(a, lambda d: (d.line((2, 2, 13, 13), fill=P5), d.line((13, 2, 2, 13), fill=P5),
                        d.rectangle((5, 5, 10, 10), fill=HI)))
    L.add('b_push_block', B_WD, b_push_block, MA_SOLID)

    def b_pressure_plate(a):
        a[:] = P4; rect(a, (2, 2, 13, 13), P2); rect(a, (4, 4, 11, 11), P1)
        D(a, lambda d: (d.polygon([(8, 4), (11, 7), (8, 11), (5, 7)], fill=AC)))
    L.add('b_pressure_plate', B_RK, b_pressure_plate, 0)

    def b_crystal_glyph(a, glyph):
        a[:] = S4
        def f(d):
            d.polygon([(8, 0), (13, 8), (8, 15), (3, 8)], fill=P2)
            d.polygon([(8, 0), (8, 15), (3, 8)], fill=P4)
            d.line((8, 2, 11, 7), fill=HI)
            # Glyph pattern
            if glyph == 0:   # circle
                d.ellipse((5, 5, 11, 11), fill=HI)
            elif glyph == 1: # triangle
                d.polygon([(8, 3), (12, 12), (4, 12)], fill=HI)
            elif glyph == 2: # square
                d.rectangle((5, 5, 11, 11), fill=HI)
            elif glyph == 3: # star
                d.polygon([(8, 2), (9, 7), (13, 7), (10, 10), (11, 14), (8, 11), (5, 14), (6, 10), (3, 7), (7, 7)], fill=HI)
        D(a, f)
    for g in range(4):
        L.add(f'b_crystal_{g}', B_GL, lambda a, g=g: b_crystal_glyph(a, g), MA_SOLID)
        def lit(a, g=g):
            b_crystal_glyph(a, g)
            a[a == S4] = AC
            D(a, lambda d: (d.rectangle((0, 0, 15, 15), outline=HI), d.line((1, 14, 14, 14), fill=HI)))
        L.add(f'b_crystal_{g}_lit', B_GL, lit, MA_SOLID)

    def b_secret_wall(a):
        a[:] = P5
        for y in range(16):
            for x in range(16):
                xx = (x + (y // 5 % 2) * 4) % 8
                if y % 5 == 0 or xx == 0: a[y, x] = P4
                elif (x + y) % 7 == 0: a[y, x] = S3  # subtle cracks
        a[0, :] = P1; a[15, :] = P5
    L.add('b_secret_wall', B_WL, b_secret_wall, MA_SOLID)

    def b_vista_obelisk(a):
        a[:] = P6
        D(a, lambda d: (d.rectangle((7, 0, 8, 13), fill=P3), d.rectangle((6, 2, 9, 12), fill=P2),
                        d.polygon([(8, 0), (13, 5), (8, 10), (3, 5)], fill=P1),
                        d.polygon([(8, 0), (8, 10), (3, 5)], fill=P4),
                        d.rectangle((4, 13, 11, 15), fill=P5)))
    L.add('b_vista_obelisk', B_GL, b_vista_obelisk, MA_SOLID)

    # ---- Colony 6 reconstruction tiles
    def b_rubble(a):
        a[:] = P6
        D(a, lambda d: (d.ellipse((2, 12, 13, 15), fill=P3), d.line((4, 13, 5, 15), fill=P2),
                        d.line((8, 12, 9, 14), fill=P2), d.line((11, 13, 12, 15), fill=P2)))
    L.add('b_rubble', B_WD, b_rubble, MA_SOLID)

    def b_stall(a):
        a[:] = P2; rect(a, (1, 8, 14, 15), P4); rect(a, (1, 1, 14, 8), P5)
        for x in (3, 8, 12): D(a, lambda d, x=x: d.line((x, 1, x, 7), fill=P3, width=2))
    L.add('b_stall', B_WL, b_stall, MA_SOLID)

    def b_lamp(a):
        a[:] = P5; rect(a, (7, 1, 8, 10), P3); rect(a, (6, 0, 9, 1), P2)
        D(a, lambda d: (d.ellipse((5, 1, 10, 7), fill=HI), d.rectangle((4, 10, 11, 11), fill=P6)))
    L.add('b_lamp', B_GL, b_lamp, 0)

    def b_flowers(a):
        a[:] = P6
        D(a, lambda d: (d.ellipse((1, 10, 6, 15), fill=P3), d.ellipse((4, 8, 9, 12), fill=P2),
                        d.ellipse((9, 10, 14, 15), fill=P4), d.ellipse((10, 8, 13, 12), fill=HI)))
    L.add('b_flowers', B_FO, b_flowers, 0)

    def b_banner(a):
        a[:] = P5; rect(a, (0, 0, 15, 1), P3); rect(a, (1, 1, 14, 12), P2)
        D(a, lambda d: (d.polygon([(2, 1), (13, 1), (13, 6), (2, 6)], fill=AC),
                        d.rectangle((6, 6, 9, 12), fill=HI)))
    L.add('b_banner', B_WL, b_banner, 0)

    def b_well(a):
        a[:] = P3; rect(a, (4, 4, 11, 15), P2); rect(a, (5, 3, 10, 4), P1)
        D(a, lambda d: (d.ellipse((4, 2, 11, 5), fill=P4), d.line((2, 2, 3, 0), fill=P5, width=2),
                        d.line((12, 2, 13, 0), fill=P5, width=2)))
    L.add('b_well', B_WL, b_well, MA_SOLID)

    def b_deep_water(a):
        for y in range(16):
            for x in range(16):
                a[y, x] = P1 if ((x + y * 2) // 4) % 3 == 0 else (P2 if ((x + y * 2) // 4) % 3 == 1 else P3)
                if (x * 5 + y * 7) % 19 == 0: a[y, x] = HI
    L.add('b_deep_water', B_WA, b_deep_water, MA_WATER)

    def b_ruin_floor(a):
        a[:] = P2
        for y in range(16):
            for x in range(16):
                xx = (x + (y // 8 % 2) * 4) % 8
                if y % 8 == 0 or xx == 0: a[y, x] = P4
                elif (x + y) % 11 == 0: a[y, x] = S3
    L.add('b_ruin_floor', B_RK, b_ruin_floor, 0)

    def b_rune(a):
        a[:] = P4
        D(a, lambda d: (d.polygon([(8, 2), (13, 8), (8, 14), (3, 8)], fill=P2),
                        d.line((8, 4, 8, 12), fill=HI), d.line((4, 8, 12, 8), fill=HI)))
    L.add('b_rune', B_GL, b_rune, 0)

    def b_broken_pillar(a):
        a[:] = P5; rect(a, (5, 4, 10, 15), P3); rect(a, (6, 5, 9, 14), P2)
        D(a, lambda d: (d.rectangle((4, 2, 11, 5), fill=P4), d.line((6, 5, 7, 14), fill=P1),
                        d.line((8, 5, 7, 14), fill=P4)))
    L.add('b_broken_pillar', B_RK, b_broken_pillar, MA_SOLID)

    return L

# ----------------------------------------------------------------------------------------------- geometry per theme
GEOM = {
    'town':     dict(floors=['ga0', 'ga0', 'ga1', 'ga2', 'gfl'], path='gstone', blocks=['b_tree'], border='b_wall', dens=.02, water=0, houses=True),
    'plain':    dict(floors=['ga0', 'ga0', 'ga1', 'ga2', 'gfl'], path='gb0', blocks=['b_boulder', 'b_tree', 'b_boulder'], border='b_cliff', dens=.07, water=0),
    'cave':     dict(floors=['gcave0', 'gcave0', 'gcave1'], path='gb1', blocks=['b_stal', 'b_boulder'], border='b_cliff', dens=.10, water=.04),
    'forest':   dict(floors=['ga0', 'ga1', 'ga2', 'gfl'], path='gb0', blocks=['b_tree', 'b_tree2'], border='b_tree', dens=.20, water=0),
    'marsh':    dict(floors=['ga0', 'ga1', 'ga2'], path='gplank', blocks=['b_dead', 'b_reed'], border='b_dead', dens=.07, water=.18),
    'coast':    dict(floors=['ga0', 'ga1', 'ga2'], path='gplank', blocks=['b_boulder'], border='gwater', dens=.04, water=.28),
    'alcamoth': dict(floors=['gstone', 'gmetal'], path='gmetal', blocks=['b_pillar', 'b_crystal'], border='b_wall', dens=.05, water=0),
    'mech':     dict(floors=['gmetal', 'gmetal', 'gstone'], path='gmetal2', blocks=['b_machine', 'b_pylon', 'b_crate'], border='b_wall', dens=.10, water=0),
    'prison':   dict(floors=['gmetal', 'gplank'], path='gmetal2', blocks=['b_wall', 'b_crate'], border='b_wall', dens=.12, water=0),
    'memory':   dict(floors=['gglow'], path='gb0', blocks=['b_crystal', 'b_pillar'], border='b_crystal', dens=.08, water=0),
    'ruin':     dict(floors=['gcave0', 'gstone'], path='gb1', blocks=['b_pillar', 'b_crystal', 'b_stal'], border='b_cliff', dens=.12, water=.03),
    'valley':   dict(floors=['ga0', 'ga1', 'gfl'], path='gb0', blocks=['b_tree2', 'b_boulder', 'b_crystal'], border='b_tree', dens=.06, water=.12),
    'skyruin':  dict(floors=['gglow', 'gmetal'], path='gmetal', blocks=['b_pylon', 'b_crystal', 'b_pillar'], border='b_crystal', dens=.10, water=0),
}

MUS = dict(town='MUS_COLONY9', wild='MUS_QUIET', mech='MUS_TENSION', mem='MUS_VISION')
# per-map theme overrides (anything not listed falls back to its mus kind)
MAP_MUS = dict(TEPHRA1='MUS_TEPHRA', TEPHRA2='MUS_TEPHRA', LEG='MUS_GAUR', GAUR_N='MUS_GAUR', GAUR_S='MUS_GAUR',
               FRONTIER='MUS_FRONTIER', MAKNA1='MUS_MAKNA', MAKNA2='MUS_MAKNA', SATORL='MUS_SATORL', ERYTH='MUS_ERYTH',
               ALCAMOTH='MUS_ALCAMOTH', FALLEN_ARM='MUS_MECHONIS', MECH_FIELD='MUS_MECHONIS', GALAHAD='MUS_PRISON',
               PRISON='MUS_PRISON', CORE='MUS_CORE', MEMORY='MUS_VISION', RESIDENTIAL='MUS_COLONY9', OUTLOOK='MUS_QUIET',
               COLONY6='MUS_COLONY6', GLASSVEIN='MUS_GLASSVEIN', HALCYON='MUS_HALCYON', MIRROR_LAKE='MUS_MIRROR_LAKE',
               WINDGATE='MUS_WINDGATE', SKYREACH='MUS_SKYREACH')

# id, label, palette theme, geometry, w, h, music, act, rate, enemies, lvl, node(wx,wy), exit sides
MAPS = [
    dict(id='RESIDENTIAL', name='RESIDENTIAL', pal='town', geom='town', w=32, h=24, mus='town', act=1, rate=0, en=[], lvl=1, node=(10, 12), sides='E'),
    dict(id='OUTLOOK', name='OUTLOOK PARK', pal='town', geom='town', w=32, h=22, mus='town', act=1, rate=0, en=[], lvl=1, node=(38, 12), sides='W'),
    dict(id='TEPHRA1', name='TEPHRA CAVE 1', pal='cave', geom='cave', w=26, h=40, mus='wild', act=2, rate=2, en=[4, 3], lvl=3, node=(24, 26), sides='NSW'),
    dict(id='TEPHRA2', name='TEPHRA CAVE 2', pal='cave', geom='cave', w=40, h=26, mus='wild', act=2, rate=2, en=[3, 4, 3], lvl=5, node=(24, 40), sides='NE'),
    dict(id='LEG', name='BIONIS LEG', pal='leg', geom='plain', w=56, h=24, mus='wild', act=2, rate=2, en=[3, 5], lvl=7, node=(42, 42), sides='WE'),
    dict(id='GAUR_N', name='GAUR PLAIN N', pal='gaur', geom='plain', w=48, h=32, mus='wild', act=2, rate=2, en=[3, 5, 6], lvl=9, node=(62, 42), sides='WSN'),
    dict(id='GAUR_S', name='GAUR PLAIN S', pal='gaur', geom='plain', w=48, h=32, mus='wild', act=2, rate=3, en=[5, 6, 0], lvl=11, node=(62, 56), sides='NEW'),
    dict(id='FRONTIER', name='FRONTIER VILLAGE', pal='gaur', geom='town', w=36, h=26, mus='town', act=3, rate=0, en=[], lvl=12, node=(82, 56), sides='WNE'),
    dict(id='MAKNA1', name='MAKNA FOREST 1', pal='forest', geom='forest', w=28, h=40, mus='wild', act=3, rate=2, en=[7, 8, 3], lvl=14, node=(82, 42), sides='SN'),
    dict(id='MAKNA2', name='MAKNA FOREST 2', pal='forest', geom='forest', w=40, h=40, mus='wild', act=3, rate=3, en=[7, 8, 6], lvl=16, node=(82, 28), sides='SE'),
    dict(id='SATORL', name='SATORL MARSH', pal='marsh', geom='marsh', w=48, h=28, mus='wild', act=3, rate=3, en=[8, 9, 4], lvl=18, node=(100, 28), sides='WE'),
    dict(id='ERYTH', name='ERYTH SEA', pal='coast', geom='coast', w=52, h=26, mus='wild', act=4, rate=2, en=[4, 9], lvl=20, node=(126, 34), sides='WEN'),
    dict(id='ALCAMOTH', name='ALCAMOTH', pal='alcamoth', geom='alcamoth', w=40, h=28, mus='town', act=4, rate=0, en=[], lvl=22, node=(146, 26), sides='WEN'),
    dict(id='FALLEN_ARM', name='FALLEN ARM', pal='mech', geom='mech', w=56, h=26, mus='mech', act=4, rate=3, en=[10, 0, 9], lvl=24, node=(166, 28), sides='WE'),
    dict(id='MECH_FIELD', name='MECHON FIELD', pal='mech', geom='mech', w=48, h=34, mus='mech', act=4, rate=3, en=[10, 11, 0], lvl=26, node=(180, 42), sides='WE'),
    dict(id='GALAHAD', name='GALAHAD FORTRESS', pal='mech', geom='mech', w=44, h=30, mus='mech', act=5, rate=3, en=[11, 12, 1], lvl=28, node=(196, 56), sides='WE'),
    dict(id='PRISON', name='PRISON ISLAND', pal='prison', geom='prison', w=40, h=32, mus='mech', act=5, rate=3, en=[12, 1, 11], lvl=30, node=(214, 56), sides='WN'),
    dict(id='CORE', name='MECHONIS CORE', pal='core', geom='mech', w=34, h=36, mus='mech', act=5, rate=4, en=[12, 1, 2], lvl=33, node=(214, 42), sides='SN'),
    dict(id='MEMORY', name='MEMORY SPACE', pal='memory', geom='memory', w=30, h=30, mus='mem', act=5, rate=4, en=[2, 13, 12], lvl=36, node=(214, 28), sides='SEW'),

    # ---- New exploration maps ----
    dict(id='COLONY6', name='COLONY 6', pal='town', geom='town', w=40, h=30, mus='town', act=1, rate=0, en=[], lvl=1, node=(18, 8), sides='NESW'),
    dict(id='GLASSVEIN', name='GLASSVEIN CAVES', pal='cave', geom='ruin', w=36, h=40, mus='wild', act=2, rate=3, en=[19, 4, 3], lvl=8, node=(22, 22), sides='NESW'),
    dict(id='HALCYON', name='HALCYON VALLEY', pal='gaur', geom='valley', w=48, h=32, mus='wild', act=3, rate=1, en=[20, 21, 22], lvl=10, node=(54, 48), sides='WESN'),
    dict(id='MIRROR_LAKE', name='MIRROR LAKE', pal='coast', geom='coast', w=44, h=28, mus='wild', act=4, rate=2, en=[23, 24, 25], lvl=15, node=(110, 30), sides='WESN'),
    dict(id='WINDGATE', name='WINDGATE PASS', pal='leg', geom='plain', w=52, h=26, mus='wild', act=4, rate=3, en=[26, 27, 6], lvl=22, node=(130, 18), sides='WENS'),
    dict(id='SKYREACH', name='SKYREACH RUINS', pal='alcamoth', geom='skyruin', w=36, h=34, mus='town', act=5, rate=3, en=[28, 29, 30], lvl=35, node=(150, 20), sides='NESW'),
]
BY_ID = {m['id']: m for m in MAPS}
# (map A, side on A, map B, side on B)
LINKS = [
    ('SQUARE', 'S', 'TEPHRA1', 'N'), ('TEPHRA1', 'S', 'TEPHRA2', 'N'), ('TEPHRA2', 'E', 'LEG', 'W'), ('LEG', 'E', 'GAUR_N', 'W'),
    ('GAUR_N', 'S', 'GAUR_S', 'N'), ('GAUR_S', 'E', 'FRONTIER', 'W'), ('FRONTIER', 'N', 'MAKNA1', 'S'), ('MAKNA1', 'N', 'MAKNA2', 'S'),
    ('MAKNA2', 'E', 'SATORL', 'W'), ('SATORL', 'E', 'ERYTH', 'W'), ('ERYTH', 'E', 'ALCAMOTH', 'W'), ('ALCAMOTH', 'E', 'FALLEN_ARM', 'W'),
    ('FALLEN_ARM', 'E', 'MECH_FIELD', 'W'), ('MECH_FIELD', 'E', 'GALAHAD', 'W'), ('GALAHAD', 'E', 'PRISON', 'W'), ('PRISON', 'N', 'CORE', 'S'),
    ('CORE', 'N', 'MEMORY', 'S'), ('RESIDENTIAL', 'E', 'SQUARE', 'W'), ('SQUARE', 'E', 'OUTLOOK', 'W'),
    # ---- optional dead-end branches (the new exploration maps)
    ('SQUARE', 'N', 'COLONY6', 'S'), ('TEPHRA1', 'W', 'GLASSVEIN', 'E'), ('GAUR_N', 'N', 'HALCYON', 'S'),
    ('ERYTH', 'N', 'MIRROR_LAKE', 'S'), ('FRONTIER', 'E', 'WINDGATE', 'W'), ('ALCAMOTH', 'N', 'SKYREACH', 'S'),
]
# only keep the exit sides a map actually links through (original side order preserved: it seeds the layout)
_USED = {}
for _a, _sa, _b, _sb in LINKS: _USED.setdefault(_a, set()).add(_sa); _USED.setdefault(_b, set()).add(_sb)
for _m in MAPS: _m['sides'] = ''.join(c for c in _m['sides'] if c in _USED.get(_m['id'], ()))
# hidden ether warp-rune pairs (both maps hold a rune pad that leads to the other)
WARPS = [('LEG', 'GAUR_S'), ('GLASSVEIN', 'HALCYON'), ('MIRROR_LAKE', 'SKYREACH'), ('SATORL', 'WINDGATE')]
# Hand-built Colony 9 maps (tilemaps come from build_env.py): exits are fixed rects.
SQUARE = dict(id='SQUARE', name='COLONY 9', tm='map_square', w=48, h=36, mus='town', act=1, rate=0, en=[], lvl=1, node=(24, 12),
              lm=(30, 32), start=(31, 33),
              sides={'W': ((0, 26, 0, 28), (2, 27), DIR_RIGHT), 'E': ((47, 26, 47, 28), (45, 27), DIR_LEFT), 'S': ((23, 35, 25, 35), (24, 33), DIR_UP), 'N': ((23, 0, 25, 0), (24, 2), DIR_DOWN)})
LAB = dict(id='LAB', name='LAB', tm='map_lab', w=20, h=14, mus='town', act=1, rate=0, en=[], lvl=1, node=None, lm=None, start=(10, 11), sides={})
SQ_LAB_DOOR = (6, 17); SQ_FROM_LAB = (7, 18)
SIDE_DIR = {'N': DIR_DOWN, 'S': DIR_UP, 'W': DIR_RIGHT, 'E': DIR_LEFT}   # facing after arriving through that side

# ----------------------------------------------------------------------------------------------- generation
def blocked(L, g, x, y): return bool(L.attrs[g[y, x]] & (MA_SOLID | MA_WATER))

def gen_map(spec, L, seed):
    N = L.names; th = GEOM[spec['geom']]; w, h = spec['w'], spec['h']
    for attempt in range(300):
        rr = random.Random(seed * 1000 + attempt)
        prot = np.zeros((h, w), bool)
        # exits: centre along each used side, kept clear of the landmark column / row
        lx, ly = w // 2 + rr.randrange(-3, 4), h // 2 + rr.randrange(-2, 3)
        ex = {}
        for s in spec['sides']:
            if s in 'NS':
                c = rr.randrange(4, w - 4)
                while abs(c - lx) < 4: c = rr.randrange(4, w - 4)
                rect_ = (c - 1, 0 if s == 'N' else h - 1, c + 1, 0 if s == 'N' else h - 1)
                arr = (c, 2 if s == 'N' else h - 3)
            else:
                c = rr.randrange(4, h - 4)
                while abs(c - ly) < 4: c = rr.randrange(4, h - 4)
                rect_ = (0 if s == 'W' else w - 1, c - 1, 0 if s == 'W' else w - 1, c + 1)
                arr = (2 if s == 'W' else w - 3, c)
            ex[s] = dict(rect=rect_, arrive=arr, dir=SIDE_DIR[s], c=c)
        fx, fy = lx, ly + 1
        path = np.zeros((h, w), bool)
        def carve(x0, y0, x1, y1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for x in range(min(x0, x1), max(x0, x1) + 1):
                    for yy, xx in ((y, x), (y + 1, x), (y, x + 1), (y + 1, x + 1)):
                        if 1 <= xx < w - 1 and 1 <= yy < h - 1: path[yy, xx] = True
        for s, e in ex.items():
            c = e['c']
            if s in 'NS':
                carve(c, 1 if s == 'N' else h - 2, c, fy); carve(c, fy, fx, fy)
            else:
                carve(1 if s == 'W' else w - 2, c, fx, c); carve(fx, c, fx, fy)
        for dy in range(-1, 3):
            for dx in range(-1, 2):
                if 1 <= ly + dy < h - 1: path[ly + dy, lx + dx] = True
        prot |= path
        for e in ex.values():
            x0, y0, x1, y1 = e['rect']; prot[y0:y1 + 1, x0:x1 + 1] = True
        # base floors
        g = np.zeros((h, w), np.uint16)
        for y in range(h):
            for x in range(w): g[y, x] = N[rr.choice(th['floors'])]
        # lakes
        if th['water']:
            for _ in range(max(1, int(w * h * th['water'] / 14))):
                cx, cy, r = rr.randrange(2, w - 2), rr.randrange(2, h - 2), rr.randrange(2, 5)
                for y in range(max(1, cy - r), min(h - 1, cy + r + 1)):
                    for x in range(max(1, cx - r), min(w - 1, cx + r + 1)):
                        if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + rr.randrange(-1, 3) and not prot[y, x]: g[y, x] = N['gwater']
        used = prot.copy()
        # houses (town geometry): roof row over a facade row, one door
        if th.get('houses'):
            for _ in range(w * h // 50):
                hw = rr.randrange(4, 7); x0 = rr.randrange(2, w - hw - 2); y0 = rr.randrange(2, h - 5)
                if used[max(0, y0 - 1):y0 + 4, max(0, x0 - 1):x0 + hw + 1].any(): continue
                for x in range(x0, x0 + hw):
                    g[y0, x] = N['b_roof']; g[y0 + 1, x] = N['b_house']
                g[y0 + 1, x0 + hw // 2] = N['b_housed']
                used[y0 - 1:y0 + 3, x0 - 1:x0 + hw + 1] = True
        # obstacle blobs
        for _ in range(int(w * h * th['dens'] / 4)):
            cx, cy, r = rr.randrange(1, w - 1), rr.randrange(1, h - 1), rr.randrange(1, 3)
            for y in range(max(1, cy - r), min(h - 1, cy + r + 1)):
                for x in range(max(1, cx - r), min(w - 1, cx + r + 1)):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 1 and not used[y, x] and rr.random() < .85:
                        g[y, x] = N[rr.choice(th['blocks'])]
        # paths over everything protected
        for y in range(h):
            for x in range(w):
                if path[y, x]: g[y, x] = N[th['path']]
        # border + exit gaps
        for x in range(w): g[0, x] = g[h - 1, x] = N[th['border']]
        for y in range(h): g[y, 0] = g[y, w - 1] = N[th['border']]
        for s, e in ex.items():
            x0, y0, x1, y1 = e['rect']
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1): g[y, x] = N['gex_' + {'N': 'u', 'S': 'd', 'W': 'l', 'E': 'r'}[s]]
        g[ly, lx] = N['b_lm']
        # connectivity check
        seen = np.zeros((h, w), bool); st = [(fx, fy)]; seen[fy, fx] = True
        while st:
            x, y = st.pop()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and not seen[ny, nx] and not blocked(L, g, nx, ny): seen[ny, nx] = True; st.append((nx, ny))
        ok = not blocked(L, g, fx, fy)
        for e in ex.values():
            ax, ay = e['arrive']; ok = ok and seen[ay, ax]
            x0, y0, x1, y1 = e['rect']; ok = ok and seen[y0:y1 + 1, x0:x1 + 1].all()
        if ok:
            return dict(w=w, h=h, ground=g, over=np.zeros((h, w), np.uint16), lm=(lx, ly), start=(fx, fy), exits=ex, prot=prot)
    raise RuntimeError('map generation failed: ' + spec['id'])


# ----------------------------------------------------------------------------------------------- exploration objects
WT = dict(NONE=0, CHEST=1, SIGN=2, HINT=3, DIG=4, HERB=5, FISH=6, VISTA=7, LEVER=8, GATE=9, CRYSTAL=10, SECRET=11, RUBBLE=12, WARP=13)
# per-geometry object budget: chests, vault (0/1), dig, herb, fish, vista
OBJ_BUDGET = {
    'town':     dict(chest=1, vault=0, dig=0, herb=2, fish=0, vista=0),
    'plain':    dict(chest=2, vault=1, dig=2, herb=2, fish=0, vista=1),
    'cave':     dict(chest=2, vault=1, dig=3, herb=1, fish=1, vista=1),
    'forest':   dict(chest=2, vault=1, dig=2, herb=3, fish=0, vista=1),
    'marsh':    dict(chest=2, vault=1, dig=2, herb=3, fish=2, vista=1),
    'coast':    dict(chest=2, vault=1, dig=2, herb=2, fish=2, vista=1),
    'alcamoth': dict(chest=2, vault=0, dig=1, herb=1, fish=0, vista=1),
    'mech':     dict(chest=2, vault=1, dig=3, herb=0, fish=0, vista=1),
    'prison':   dict(chest=2, vault=1, dig=2, herb=0, fish=0, vista=0),
    'memory':   dict(chest=2, vault=1, dig=1, herb=0, fish=0, vista=1),
    'ruin':     dict(chest=3, vault=1, dig=3, herb=2, fish=1, vista=1),
    'valley':   dict(chest=3, vault=1, dig=2, herb=4, fish=1, vista=1),
    'skyruin':  dict(chest=3, vault=1, dig=2, herb=1, fish=0, vista=1),
}
SOLID_WT = (WT['CHEST'], WT['SIGN'], WT['HINT'], WT['FISH'], WT['VISTA'], WT['LEVER'], WT['CRYSTAL'], WT['SECRET'], WT['RUBBLE'], WT['GATE'])

def flood(L, G, start):
    h, w = G.shape; seen = np.zeros((h, w), bool)
    if blocked(L, G, *start): return seen
    st = [start]; seen[start[1], start[0]] = True
    while st:
        x, y = st.pop()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny, nx] and not blocked(L, G, nx, ny): seen[ny, nx] = True; st.append((nx, ny))
    return seen

def place_objects(spec, L, d, seed, mi):
    """Put chests / vault / dig / herb / fish / vista / sign / warp pad (and Colony 6 rubble) into the generated map.
    Returns (ground, objs): objs = [(x, y, type, kind, val)] with kind 'p' (permanent bit), 'd' (daily bit), 'r' (raw)
    or 'w' (warp partner map).  Permanent / daily bits are map-local here; emission offsets them to global ids."""
    N = L.names; th = GEOM[spec['geom']]; h, w = d['h'], d['w']
    bud = dict(OBJ_BUDGET[spec['geom']])
    floors = {N[f] for f in th['floors']} | {N[th['path']]}
    wall = N['b_boulder'] if th['border'] == 'gwater' else N[th['border']]
    start = d['start']; prot = d['prot']
    for attempt in range(80):
        rr = random.Random(seed * 7919 + attempt)
        G = d['ground'].copy(); occ = prot.copy(); objs = []
        lx, ly = d['lm']
        occ[max(0, ly - 3):ly + 4, max(0, lx - 4):lx + 5] = True
        def mark(x, y, r=1):
            occ[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1] = True
        base = flood(L, G, start)
        def cands(pred=None):
            out = [(x, y) for y in range(2, h - 2) for x in range(2, w - 2)
                   if not occ[y, x] and base[y, x] and int(G[y, x]) in floors and (pred is None or pred(x, y))]
            rr.shuffle(out); return out
        def nook(x, y):
            return sum(1 for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if blocked(L, G, nx, ny)) >= 2
        def put(x, y, tile, t, kind='r', val=0, r=1):
            G[y, x] = N[tile]; mark(x, y, r); objs.append((x, y, WT[t], kind, val))
        np_ = 0; nd_ = 0; vault = None
        # --- vault: a walled 3x3 alcove sealed by a gate / secret wall; its puzzle lives elsewhere on the map
        if bud['vault']:
            vc = [(x, y) for y in range(5, h - 3) for x in range(3, w - 3)
                  if base[y, x] and int(G[y, x]) in floors and not occ[y - 4:y + 1, x - 2:x + 3].any()]
            rr.shuffle(vc)
            if not vc: continue
            x, y = vc[0]; v = mi % 3
            c = np_; u = np_ + 1; np_ += 2
            G[y - 3, x - 1:x + 2] = wall; G[y - 2, x - 1] = wall; G[y - 2, x + 1] = wall; G[y - 1, x - 1] = wall; G[y - 1, x + 1] = wall
            G[y - 2, x] = N['b_chest_closed']; G[y - 1, x] = N['b_secret_wall'] if v == 2 else N['b_gate_closed']
            occ[y - 4:y + 1, x - 2:x + 3] = True
            objs.append((x, y - 2, WT['CHEST'], 'p', c))
            objs.append((x, y - 1, WT['SECRET'] if v == 2 else WT['GATE'], 'p', u))
            vault = (x, y, v, u)
            base = flood(L, G, start)
        # --- ordinary chests (nooks first)
        for _ in range(bud['chest']):
            cs = cands(nook) or cands()
            if not cs: break
            x, y = cs[0]; put(x, y, 'b_chest_closed', 'CHEST', 'p', np_); np_ += 1
        if vault and vault[2] == 0:
            cs = cands(nook) or cands()
            if not cs: continue
            x, y = cs[0]; put(x, y, 'b_lever_off', 'LEVER', 'p', vault[3])
        if vault and vault[2] == 1:
            seq = list(range(4)); rr.shuffle(seq)
            pts = []
            for (x, y) in cands():
                if all(abs(x - a) + abs(y - b) >= 6 for a, b in pts): pts.append((x, y))
                if len(pts) == 4: break
            if len(pts) < 4: continue
            for gi, (x, y) in enumerate(pts): put(x, y, f'b_crystal_{gi}', 'CRYSTAL', 'p', gi)
            code = seq[0] | seq[1] << 2 | seq[2] << 4 | seq[3] << 6
            near = sorted(cands(), key=lambda q: abs(q[0] - vault[0]) + abs(q[1] - vault[1]))
            if not near: continue
            x, y = near[0]; put(x, y, 'b_sign', 'HINT', 'r', code)
        # --- sign near the start, dig / herb spots, vista, fish, warp
        near = [q for q in sorted(cands(), key=lambda q: abs(q[0] - start[0]) + abs(q[1] - start[1]))
                if abs(q[0] - start[0]) + abs(q[1] - start[1]) >= 3]
        if near: x, y = near[0]; put(x, y, 'b_sign', 'SIGN', 'r', 0)
        for _ in range(bud['dig']):
            cs = cands()
            if not cs: break
            x, y = cs[0]; put(x, y, 'b_dig_spot', 'DIG', 'd', nd_, 1); nd_ += 1
        for _ in range(bud['herb']):
            cs = cands()
            if not cs: break
            x, y = cs[0]; put(x, y, 'b_herb_bush', 'HERB', 'd', nd_, 1); nd_ += 1
        if bud['vista']:
            cs = cands()
            cs.sort(key=lambda q: -(abs(q[0] - start[0]) + abs(q[1] - start[1])))
            cs = cs[:max(1, len(cs) // 8)]; rr.shuffle(cs)
            if cs: x, y = cs[0]; put(x, y, 'b_vista_obelisk', 'VISTA', 'p', np_, 2); np_ += 1
        if bud['fish']:
            wat = [(x, y) for y in range(2, h - 2) for x in range(2, w - 2)
                   if int(G[y, x]) == N['gwater'] and not occ[y, x]
                   and any(base[ny, nx] and not occ[ny, nx] for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))]
            rr.shuffle(wat); n = 0
            for x, y in wat:
                if n >= bud['fish']: break
                if occ[y, x]: continue
                put(x, y, 'b_fish_spot', 'FISH', 'd', nd_, 2); nd_ += 1; n += 1
        partner = next((b if a == spec['id'] else a for a, b in WARPS if spec['id'] in (a, b)), None)
        if partner:
            cs = cands(lambda x, y: base[y + 1, x] and int(G[y + 1, x]) in floors and not occ[y + 1, x])
            if not cs: continue
            x, y = cs[0]; put(x, y, 'b_rune', 'WARP', 'w', 0, 1); objs[-1] = (x, y, WT['WARP'], 'w', partner)
        if spec['id'] == 'COLONY6':
            for stage in range(5):
                cs = cands()
                if not cs: break
                cx, cy = cs[0]
                grp = [(cx, cy)] + [q for q in cs[1:] if abs(q[0] - cx) + abs(q[1] - cy) <= 4][:2]
                for k, (x, y) in enumerate(grp): put(x, y, 'b_rubble', 'RUBBLE', 'r', stage * 3 + k, 0)
        # ---- verification: every interactable must be reachable
        seen = flood(L, G, start); ok = True
        for e in d['exits'].values():
            ax, ay = e['arrive']; x0, y0, x1, y1 = e['rect']; ok = ok and seen[ay, ax] and seen[y0:y1 + 1, x0:x1 + 1].all()
        for (x, y, t, kd, val) in objs:
            if vault and x == vault[0] and y in (vault[1] - 2, vault[1] - 1): ok = ok and seen[vault[1], vault[0]]; continue
            if t in SOLID_WT:
                ok = ok and any(0 <= nx < w and 0 <= ny < h and seen[ny, nx] for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
            else:
                ok = ok and bool(seen[y, x])
        if ok: return G, objs, np_, nd_
    raise RuntimeError('object placement failed: ' + spec['id'])

# ----------------------------------------------------------------------------------------------- previews
def render_map(L, pal_ents, d):
    h, w = d['h'], d['w']; out = np.zeros((h * 16, w * 16, 3), np.uint8)
    rgb = np.array(pal_ents + [(0, 0, 0)] * (192 - len(pal_ents)), np.uint8)
    for y in range(h):
        for x in range(w):
            m = int(d['ground'][y, x]); out[y * 16:y * 16 + 16, x * 16:x * 16 + 16] = rgb[L.banks[m] * 16 + L.metas[m]]
    return Image.fromarray(out, 'RGB')

# ----------------------------------------------------------------------------------------------- world map still
def worldmap_image(nodes, links):
    W, H = 240, 112
    im = Image.new('RGB', (W, H), (24, 44, 86)); d = ImageDraw.Draw(im)
    for y in range(H): d.line((0, y, W, y), fill=mix((20, 36, 78), (46, 84, 122), y / H))
    for y in range(6, 70, 5): d.line((0, y, W, y), fill=(52, 92, 132))
    # Bionis (west) and Mechonis (east) coastlines
    d.polygon([(2, 4), (58, 0), (112, 6), (122, 28), (116, 58), (74, 68), (18, 64), (2, 38)], fill=(60, 118, 76))
    d.polygon([(8, 8), (56, 4), (104, 10), (112, 28), (106, 54), (72, 62), (22, 58), (8, 36)], fill=(86, 148, 92))
    d.polygon([(128, 8), (178, 2), (234, 8), (238, 40), (232, 66), (180, 68), (138, 60), (126, 34)], fill=(78, 80, 96))
    d.polygon([(136, 12), (178, 8), (226, 12), (230, 40), (224, 60), (180, 62), (144, 54), (134, 34)], fill=(112, 116, 132))
    for x in range(140, 230, 14): d.line((x, 14, x + 6, 58), fill=(92, 96, 112))
    d.ellipse((134, 16, 160, 36), fill=(222, 228, 244))      # Alcamoth isle
    d.ellipse((112, 26, 132, 44), fill=(200, 184, 140))      # Eryth shoal
    f = ImageFont.load_default()
    d.text((38, 62), 'BIONIS', font=f, fill=(210, 240, 220)); d.text((176, 62), 'MECHONIS', font=f, fill=(226, 226, 240))
    for a, b in links:
        (x0, y0), (x1, y1) = nodes[a], nodes[b]
        n = max(abs(x1 - x0), abs(y1 - y0)); steps = max(1, n // 3)
        for i in range(steps + 1):
            t = i / steps
            if i % 2 == 0: d.point((int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t)), fill=(250, 236, 150))
    d.rectangle((0, 70, W, H), fill=(14, 20, 40))
    return im


def emit_objects(order, gen, ids, L):
    """src/gen/world_obj.c|h: interactable table (x, y, type, id) per map plus per-map permanent / daily bit ranges."""
    N = L.names
    wo = Emitter('world_obj', includes=('gba.h', 'world_data.h'))
    wo.raw_h('typedef struct { u8 x, y, type, id; } MapObj;')
    wo.raw_h('typedef struct { u16 first; u8 n, perm0, nperm, daily0, ndaily, pad; } MapObjIdx;')
    wo.raw_h('enum { ' + ', '.join(f'WT_{k} = {v}' for k, v in WT.items()) + ' };')
    tl = ['chest_closed', 'chest_open', 'lever_off', 'lever_on', 'gate_closed', 'gate_open', 'dig_spot', 'dig_dug', 'herb_bush', 'stump',
          'crystal_0', 'crystal_1', 'crystal_2', 'crystal_3', 'crystal_0_lit', 'crystal_1_lit', 'crystal_2_lit', 'crystal_3_lit',
          'secret_wall', 'stall', 'lamp', 'flowers', 'banner', 'well', 'ruin_floor']
    wo.raw_h('enum { ' + ', '.join(f'WTL_{t.upper()} = {N["b_" + t]}' for t in tl) + ', WTL_FLOOR = %d };' % N[GEOM['town']['path']])
    wo.raw_h('extern const MapObj g_mapobjs[];')
    wo.raw_h('extern const MapObjIdx g_mapobj_idx[MAP_COUNT];')
    wo.raw_h('extern const int g_mapobj_total;')
    rows = []; idx = []; perm = 0; daily = 0
    for m in order:
        d = gen.get(m['id'])
        if not d: idx.append((len(rows), 0, 0, 0, 0, 0)); continue
        first = len(rows); p0 = perm; d0 = daily
        for (x, y, t, kd, val) in d['objs']:
            if kd == 'p': val += p0
            elif kd == 'd': val += d0
            sv = 'MAP_' + val if kd == 'w' else str(val)
            rows.append('    {%d,%d,%d,%s},' % (x, y, t, sv))
        perm += d['np']; daily += d['nd']
        idx.append((first, len(d['objs']), p0, d['np'], d0, d['nd']))
    assert perm <= 255 and daily <= 255, (perm, daily)
    rows.append('    {0,0,0,0}')
    NL = chr(10)
    wo.raw_c('const MapObj g_mapobjs[] = {' + NL + NL.join(rows) + NL + '};')
    wo.raw_c('const MapObjIdx g_mapobj_idx[MAP_COUNT] = {' + NL + NL.join('    {%d,%d,%d,%d,%d,%d,0},' % t for t in idx) + NL + '};')
    wo.raw_c('const int g_mapobj_total = %d;' % (len(rows) - 1))
    wo.raw_h('#define WORLD_NPERM %d' % perm)
    wo.raw_h('#define WORLD_NDAILY %d' % daily)
    wo.write()
    print('objects:', len(rows) - 1, 'perm', perm, 'daily', daily)
    return perm, daily

# ----------------------------------------------------------------------------------------------- emit
def emit_world(e, PREVIEW, emit_still_im, sq_tm_dims):
    """e: the 'env' Emitter (tile maps + stills).  Returns nothing; writes world_data.c/h itself."""
    L = build_world_lib()
    metas = np.stack(L.metas)
    tiles = b''.join(image_to_tiles4(m.reshape(16, 16)) for m in metas)
    unique, entries = dedupe_tiles4(tiles); ntiles = len(unique) // 32
    assert ntiles <= 1024, ntiles
    meta = []
    for m in range(len(metas)):
        meta += [en | (L.banks[m] << 12) for en in entries[m * 4:m * 4 + 4]]
    e.blob('world_tiles_lz', lz77(unique)); e.array('u16', 'world_meta', meta); e.array('u8', 'world_attr', L.attrs)
    pals = {}
    for th in sorted({m['pal'] for m in MAPS}):
        words, ents = theme_pal(th); pals[th] = ents
        e.array('u16', 'world_pal_' + th, words)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    gen = {}
    for i, spec in enumerate(MAPS):
        d = gen_map(spec, L, i + 1); gen[spec['id']] = d
        d['ground'], d['objs'], d['np'], d['nd'] = place_objects(spec, L, d, i + 1, i)
        n = 'map_w_' + spec['id'].lower()
        e.blob(n + '_ground_lz', lz77(d['ground'].astype('<u2').tobytes())); e.blob(n + '_over_lz', lz77(d['over'].astype('<u2').tobytes()))
        e.raw_c(f'const TileMap {n} = {{ world_tiles_lz, {ntiles}, world_pal_{spec["pal"]}, world_meta, world_attr, {len(L.attrs)}, {d["w"]}, {d["h"]}, {n}_ground_lz, {n}_over_lz, 0 }};')
        e.raw_h(f'extern const TileMap {n};')
        render_map(L, pals[spec['pal']], d).save(PREVIEW / f'world_{spec["id"].lower()}.png')
    # ---- MapDef table (Lab and Square first so their ids are stable)
    order = [LAB, SQUARE] + MAPS
    ids = {m['id']: i for i, m in enumerate(order)}
    info = {}
    for m in order:
        if m['id'] in gen:
            d = gen[m['id']]
            info[m['id']] = dict(lm=d['lm'], start=d['start'], arrive={s: (x['arrive'], x['dir']) for s, x in d['exits'].items()},
                                 rects={s: x['rect'] for s, x in d['exits'].items()})
        else:
            info[m['id']] = dict(lm=m['lm'], start=m['start'], arrive={s: (v[1], v[2]) for s, v in m['sides'].items()},
                                 rects={s: v[0] for s, v in m['sides'].items()})
    exits = {m['id']: [] for m in order}
    for a, sa, b, sb in LINKS:
        ra, rb = info[a]['rects'][sa], info[b]['rects'][sb]
        (bx, by), bd = info[b]['arrive'][sb]; (ax, ay), ad = info[a]['arrive'][sa]
        exits[a].append((ra, ids[b], bx, by, bd)); exits[b].append((rb, ids[a], ax, ay, ad))
    exits['SQUARE'].append(((SQ_LAB_DOOR[0], SQ_LAB_DOOR[1], SQ_LAB_DOOR[0], SQ_LAB_DOOR[1]), ids['LAB'], 10, 11, DIR_UP))
    exits['LAB'].append(((9, 13, 11, 13), ids['SQUARE'], SQ_FROM_LAB[0], SQ_FROM_LAB[1], DIR_DOWN))
    wd = Emitter('world_data', includes=('gba.h', 'assets.h', 'env.h', 'audio_ids.h', 'mapdefs.h'))
    wd.raw_h('enum { ' + ', '.join('MAP_' + m['id'] for m in order) + ', MAP_COUNT };')
    wd.raw_h('extern const MapDef g_maps[MAP_COUNT];')
    rows = []
    for m in order:
        tm = m.get('tm', 'map_w_' + m['id'].lower()); i = info[m['id']]
        lm = i['lm'] or (255, 255); st = i['start']; nd = m['node'] or (255, 255)
        en = (m['en'] + [0, 0, 0])[:3]; ex = exits[m['id']]; assert len(ex) <= 6, m['id']
        exs = ', '.join('{%d,%d,%d,%d,%d,%d,%d,%d}' % (r[0] + (r[1], r[2], r[3], r[4])) for r in ex)
        rows.append(f'    {{ "{m["name"]}", &{tm}, {MAP_MUS.get(m["id"], MUS[m["mus"]])}, {m["act"]}, {m["rate"]}, {len(m["en"])}, {{{en[0]},{en[1]},{en[2]}}}, {m["lvl"]}, '
                    f'{lm[0]},{lm[1]},{st[0]},{st[1]}, {nd[0]},{nd[1]},{len(ex)},0, {{ {exs} }} }},')
    wd.raw_c('const MapDef g_maps[MAP_COUNT] = {\n' + '\n'.join(rows) + '\n};')
    # world-map still + node list
    nodes = {m['id']: m['node'] for m in order if m['node']}
    links = [(a, b) for a, _, b, _ in LINKS if a in nodes and b in nodes]
    im = worldmap_image(nodes, links)
    emit_still_im(e, 'still_worldmap', im)
    wd.write()
    emit_objects(order, gen, ids, L)
    return len(MAPS), ntiles, len(L.metas)
