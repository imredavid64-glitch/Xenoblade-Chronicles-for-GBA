"""Stills 1-5: departure, tephra, gaur, frontier, colony6."""
from env_stills_kit import *


def departure():
    c = Canvas([(0, (46, 58, 120)), (.28, (116, 92, 156)), (.5, (236, 146, 122)), (.64, (255, 204, 140)),
                (.7, (255, 228, 176)), (1, (255, 196, 140))], 11)
    SX, SY = 152, 72
    c.stars(45, 0, 40, seed=2, big=.1, minb=.2)
    c.clouds(6, 46, (255, 196, 176), (120, 96, 156), seed=5, cover=.6, cell=(46, 5), alpha=.5, light=(0, 1))
    c.glow(SX, SY, 84, (255, 190, 110), k=.85)
    c.rays(SX, SY, 205, 335, 18, (255, 225, 160), alpha=.22, length=190, seed=3)
    c.ell((SX - 15, SY - 15, SX + 15, SY + 15), (255, 248, 220))
    c.glow(SX, SY, 30, (255, 240, 200), k=.6)
    c.ridge(base=77, amp=9, top=(176, 140, 176), bot=(236, 170, 150), seed=21, rough=.5, peaks=[(206, 7, 18)], alpha=.85)
    # sea of clouds in depth layers
    c.paint((YY >= 72).astype(np.float32), vgrad(72, 112, (250, 190, 150), (170, 110, 150)))
    c.clouds(70, 98, (255, 238, 204), (216, 142, 152), seed=31, cover=.45, cell=(30, 6))
    c.clouds(84, 114, (255, 214, 176), (150, 96, 140), seed=32, cover=.4, cell=(40, 9))
    # headland with the colony on the left
    prof = c.ridge(base=86, amp=4, top=(104, 78, 104), bot=(34, 28, 54), seed=4, peaks=[(30, 17, 26), (214, -36, 40)],
                   rim=(255, 208, 140), tex=.15)
    d = c.d
    for hx, hw, hh in [(6, 8, 6), (16, 8, 8), (28, 10, 7), (41, 8, 6), (51, 9, 7), (66, 9, 6), (76, 8, 5)]:
        by = int(prof[hx + hw // 2]) + 3
        d.rectangle((hx, by - hh, hx + hw, by), fill=(50, 38, 66))
        d.polygon([(hx - 1, by - hh), (hx + hw / 2, by - hh - 5), (hx + hw + 1, by - hh)], fill=(66, 46, 78))
        d.line((hx + hw / 2, by - hh - 5, hx + hw + 1, by - hh), fill=(255, 190, 120))
        d.line((hx + hw, by - hh + 1, hx + hw, by), fill=(236, 164, 108))
        d.point((hx + 2, by - 3), fill=(255, 214, 120)); d.point((hx + hw - 3, by - 4), fill=(255, 214, 120))
    tx = 22; ty = int(prof[tx]) + 3
    d.rectangle((tx, ty - 24, tx + 5, ty), fill=(46, 34, 62)); d.polygon([(tx - 1, ty - 24), (tx + 2.5, ty - 32), (tx + 6, ty - 24)], fill=(70, 48, 80))
    d.line((tx + 2.5, ty - 32, tx + 2.5, ty - 38), fill=(40, 30, 54)); d.polygon([(tx + 3, ty - 38), (tx + 8, ty - 36), (tx + 3, ty - 34)], fill=(220, 70, 70))
    d.line((tx + 5, ty - 24, tx + 5, ty), fill=(236, 164, 108)); d.point((tx + 2, ty - 18), fill=(255, 214, 120))
    c.lights([(11, 76), (20, 70), (33, 74), (55, 74)], (255, 190, 100), 5, .4)
    # smoke wisps from chimneys
    for sx in (18, 45):
        c.line(bez((sx, 70), (sx + 3, 64), (sx - 3, 58), (sx + 6, 50)), (250, 190, 170), width=2, alpha=.35, blur=1.2)
    # road
    axis = bez((92, 116), (102, 104), (128, 99), (152, 91))
    c.poly(tube(axis, 30, 3), vgrad(88, 112, (176, 118, 104), (84, 58, 76)), alpha=1)
    edge = tube(axis, 30, 3)
    c.line(axis[:], (214, 150, 112), width=1, alpha=.35)
    c.line([(p[0] + 1, p[1]) for p in edge[:len(axis)]], (255, 206, 140), width=1, alpha=.7)
    c.grass(96, 112, None, 55, seed=8, hmax=4, cols=[(44, 36, 60), (60, 46, 72), (86, 66, 86)])
    for rx, ry, rr in [(8, 106, 6), (30, 109, 5), (206, 108, 5)]:
        d.ellipse((rx - rr, ry - rr * .6, rx + rr, ry + rr * .5), fill=(36, 30, 52)); d.arc((rx - rr, ry - rr * .6, rx + rr, ry + rr * .5), 200, 330, fill=(190, 130, 110))
    # the party, seen from behind, walking towards the sun
    c.glow(134, 88, 24, (70, 220, 235), k=.4)
    person(d, 108, 103, 17, (52, 56, 90), 1, 'walk', hair=(30, 24, 40), hairstyle=3, rim=(255, 200, 130), one_arm=True, cloak=(70, 70, 110))
    person(d, 119, 100, 19, (118, 70, 60), 1, 'walk', hair=(236, 120, 46), hairstyle=1, rim=(255, 200, 130))
    person(d, 130, 97, 16, (176, 48, 56), 1, 'walk', hair=(255, 214, 110), hairstyle=1, rim=(255, 210, 140), sword=True)
    blade(c, 135, 88, 14, 40, w=1.6, k=1.1, gr=.8)
    c.motes(8, (120, 70, 150, 98), seed=4, cols=((120, 240, 250),), r=(1.5, 3), k=(.3, .6))
    for bx, by in [(96, 30), (104, 26), (113, 33), (88, 38)]:
        d.line((bx - 2, by - 1, bx, by, bx + 2, by - 1), fill=(60, 44, 90))
    return c.finish()


def tephra():
    c = Canvas([(0, (6, 8, 16)), (1, (12, 20, 32))], 21)
    n = fbm(W, H, (20, 12), 4, 3)
    c.put(vgrad(0, 112, (12, 16, 30), (28, 40, 58)) * (.55 + .9 * n)[:, :, None])
    c.glow(120, 62, 110, (36, 130, 150), k=.6, sx=1.3, sy=.75)
    # back wall veins
    veins(c, [(100, 20, 80), (150, 14, 100), (60, 30, 40), (180, 30, 140), (120, 8, 90), (30, 50, 10), (210, 56, 170), (84, 64, 200), (160, 66, 340)],
          (40, 190, 220), (170, 255, 255), seed=2, alpha=.75)
    # ceiling and stalactites
    rs = random.Random(5); d = c.d
    top = [(x, 5 + 12 * float(n[3, min(W - 1, x)]) + 2 * math.sin(x / 7)) for x in range(0, W + 6, 6)]
    d.polygon([(0, 0)] + top + [(W, 0)], fill=(6, 8, 14))
    for x in range(0, W, 9):
        x += rs.randint(-3, 3); ln = rs.choice([10, 14, 20, 26, 34, 44]) * (1.2 if 70 < x < 180 else .8)
        w = rs.uniform(2.5, 5)
        d.polygon([(x - w, 8), (x + rs.uniform(-1, 1), 8 + ln), (x + w, 8)], fill=(7, 10, 17))
        d.line((x + w - 1, 8, x + .5, 8 + ln * .8), fill=(36, 112, 130))
    # floor + ether pool
    c.water(88, (18, 62, 78), (6, 20, 32), seed=3, shim=(120, 245, 250), dark=(4, 14, 24), sun_x=125, spread=.5, dens=.8, alpha=.7)
    # crystals
    for cx, cb, ch, cw in [(150, 90, 30, 6), (160, 91, 20, 5), (141, 91, 16, 4), (176, 92, 24, 5), (186, 92, 12, 4)]:
        c.glow(cx, cb - ch * .5, ch * 1.3, (60, 220, 240), k=.55)
        d.polygon([(cx - cw, cb), (cx - cw * .6, cb - ch * .7), (cx, cb - ch), (cx + cw * .6, cb - ch * .7), (cx + cw, cb)], fill=(60, 190, 224))
        d.polygon([(cx, cb - ch), (cx + cw * .6, cb - ch * .7), (cx + cw, cb), (cx + 1, cb)], fill=(24, 118, 170))
        d.line((cx - cw * .3, cb - ch * .9, cx - cw * .5, cb - ch * .2), fill=(210, 255, 255))
    reflect(c, 88, 40, (30, 150, 180), .45, 1.4, .8, seed=4)
    # stalagmites / ledge
    x = 6
    while x < 235:
        h = rs.choice([3, 5, 8, 12, 17]); w = rs.uniform(1.8, 4.5)
        d.polygon([(x - w, 91), (x + rs.uniform(-1.5, 1.5), 90 - h), (x + w, 91)], fill=(8, 11, 18))
        x += rs.randint(7, 26)
    c.mist(86, 6, (50, 150, 170), alpha=.25, seed=3)
    # foreground masses framing the scene
    L = [(0, 30), (12, 40), (22, 54), (30, 76), (26, 96), (40, 112), (0, 112)]
    R = [(240, 26), (226, 38), (214, 52), (210, 72), (216, 90), (206, 112), (240, 112)]
    d.polygon(L, fill=(5, 7, 12)); d.polygon(R, fill=(5, 7, 12))
    d.line(L[1:5], fill=(40, 130, 150), width=1); d.line(R[1:5], fill=(40, 130, 150), width=1)
    veins(c, [(2, 70, 0), (4, 90, 10), (238, 60, 180), (236, 90, 170), (14, 44, 60)], (40, 190, 220), (150, 245, 250), seed=9, n_steps=(6, 12), alpha=.7)
    # foreground rock path with the party
    d.polygon([(30, 112), (50, 98), (112, 94), (150, 99), (160, 112)], fill=(10, 14, 22))
    d.line([(50, 98), (112, 94), (150, 99)], fill=(60, 150, 170))
    c.glow(120, 96, 70, (50, 200, 220), k=.18, sy=.4)
    for px, ph in [(88, 13), (98, 14), (107, 12)]:
        person(d, px, 96 + (px % 3), ph, (10, 14, 22), 1, 'walk', rim=(110, 235, 245), lit=1)
    d.point((106, 82), fill=(255, 220, 140)); c.lights([(106, 82)], (255, 200, 120), 6, .6)
    c.motes(26, (30, 20, 210, 100), seed=6, cols=((90, 230, 245), (160, 250, 255)), r=(1.5, 3), k=(.3, .7))
    return c.finish(vig=.3)


def _animal(d, x, y, s, col):
    d.ellipse((x - 3 * s, y - 2.6 * s, x + 3 * s, y), fill=col)
    d.polygon([(x + 2 * s, y - 2.4 * s), (x + 4.4 * s, y - 3.8 * s), (x + 4.6 * s, y - 2.2 * s), (x + 2.4 * s, y - 1.4 * s)], fill=col)
    d.line((x + 4.2 * s, y - 3.8 * s, x + 5 * s, y - 5 * s), fill=col)
    for lx in (-2, -1, 1, 2):
        d.line((x + lx * s, y - .5 * s, x + lx * s - .3 * s, y + 1.6 * s), fill=col)


def gaur():
    c = Canvas([(0, (84, 144, 206)), (.35, (150, 200, 228)), (.55, (238, 240, 212)), (.6, (252, 232, 164)), (1, (200, 160, 70))], 31)
    c.clouds(8, 50, (255, 255, 255), (168, 198, 228), seed=2, cover=.58, cell=(52, 9), alpha=.85)
    c.glow(196, 26, 70, (255, 244, 200), k=.7)
    c.ell((188, 18, 204, 34), (255, 252, 230))
    d = c.d
    # the Bionis, colossal and hazy on the horizon: head with crest, wide shoulders, one raised arm
    HZ, HZ2, HZL = (128, 158, 196), (100, 130, 176), (222, 236, 232)
    torso = [(8, 70), (10, 48), (22, 36), (38, 33), (60, 33), (78, 36), (92, 46), (96, 70)]
    c.poly(torso, HZ)
    c.poly([(60, 33), (78, 36), (92, 46), (96, 70), (60, 70)], HZ2, alpha=.8)
    c.poly([(8, 70), (10, 48), (22, 36), (30, 36), (26, 52), (22, 70)], (146, 174, 206), alpha=.7)
    # shoulder blocks and a raised right arm (viewer's right) reaching up
    c.poly([(80, 38), (94, 30), (108, 30), (110, 44), (96, 52)], HZ2)
    c.poly([(98, 32), (108, 10), (116, 12), (112, 40)], HZ2, alpha=.9)
    c.poly([(2, 44), (12, 34), (24, 38), (14, 52)], (146, 174, 206))
    # neck and head
    c.poly([(40, 36), (60, 36), (58, 28), (42, 28)], HZ2)
    c.poly([(36, 28), (38, 14), (46, 6), (54, 6), (62, 14), (64, 28), (50, 32)], HZ)
    c.poly([(54, 6), (62, 14), (64, 28), (52, 31), (54, 18)], HZ2, alpha=.85)
    c.poly([(44, 6), (48, -4), (52, 6)], HZ)  # crest
    c.poly([(40, 18), (60, 18), (60, 22), (40, 22)], (92, 124, 168), alpha=.7)  # visor band
    d.line([(8, 54), (10, 48), (22, 36), (38, 33), (36, 28), (38, 14), (46, 6), (48, -4)], fill=(206, 224, 236))
    d.line([(98, 32), (108, 10), (116, 12)], fill=HZL)
    for i in range(3):
        d.line((14 + i * 2, 50 + i * 7, 56 - i * 4, 46 + i * 8), fill=(150, 180, 210))
    d.line((50, 33, 50, 66), fill=(112, 142, 184))
    c.clouds(40, 64, (255, 255, 255), (196, 214, 232), seed=14, cover=.55, cell=(60, 7), alpha=.8)
    c.paint((YY >= 62).astype(np.float32), vgrad(62, 112, (232, 214, 140), (190, 150, 64)))
    c.ridge(base=66, amp=6, top=(204, 204, 150), bot=(226, 204, 124), seed=41, rough=.35, tex=.05)
    c.ridge(base=76, amp=9, top=(232, 204, 110), bot=(204, 164, 74), seed=42, rough=.3, tex=.1)
    c.ridge(base=86, amp=10, top=(214, 172, 80), bot=(160, 118, 50), seed=43, rough=.3, tex=.12)
    # herd
    for (x, y, s, col) in [(60, 80, 1.1, (96, 72, 40)), (72, 83, 1.3, (88, 64, 36)), (84, 80, 1.1, (96, 72, 40)), (98, 84, 1.5, (84, 60, 34)),
                           (112, 81, 1.2, (92, 68, 38)), (126, 85, 1.6, (80, 58, 32)), (140, 82, 1.2, (92, 68, 38)), (152, 86, 1.4, (82, 60, 34)),
                           (50, 77, .8, (130, 100, 60)), (166, 79, .8, (130, 100, 60)), (180, 80, .8, (130, 100, 60))]:
        _animal(d, x, y, s, col)
    c.ridge(base=98, amp=9, top=(176, 132, 58), bot=(92, 66, 32), seed=44, rough=.3, tex=.14)
    c.grass(70, 112, None, 420, seed=9, hmax=5, cols=[(250, 226, 130), (240, 206, 108), (226, 184, 90), (176, 134, 60)])
    # wind streaks
    rs = random.Random(7)
    def streaks(g):
        for _ in range(40):
            x = rs.uniform(-20, 240); y = rs.uniform(70, 108); ln = rs.uniform(18, 50); pts = []
            for i in range(10):
                pts.append((x + ln * i / 9, y - i * .5 + math.sin(i * .9 + x) * 1.1))
            g.line(pts, fill=int(rs.uniform(110, 255)))
    c.paint(mask(streaks, .5), (255, 246, 190), .45, add=False)
    # foreground blades
    c.paint(smooth(88, 112, YY) * (YY > 86), (70, 46, 22), .55)
    for _ in range(90):
        x = rs.uniform(0, W); h = rs.uniform(5, 12); col = rs.choice([(150, 108, 44), (126, 92, 38), (176, 132, 56)])
        bend = rs.uniform(-4, 6)
        d.line([(x, 114), (x + bend * .3, 114 - h * .6), (x + bend, 114 - h)], fill=col)
        if rs.random() < .4: d.line((x + bend, 114 - h, x + bend + 1, 114 - h - 2), fill=(250, 220, 120))
    for bx, by in [(122, 22), (130, 18), (138, 24), (150, 12)]:
        d.line((bx - 2, by + 1, bx, by, bx + 2, by + 1), fill=(70, 80, 110))
    return c.finish(vig=.18)


def frontier():
    c = Canvas([(0, (52, 32, 100)), (.3, (112, 62, 134)), (.52, (214, 104, 128)), (.66, (255, 166, 98)),
                (.74, (255, 198, 120)), (1, (70, 40, 84))], 41)
    c.stars(34, 0, 32, seed=3, minb=.25)
    c.clouds(8, 52, (255, 156, 124), (84, 52, 120), seed=4, cover=.55, cell=(50, 7), alpha=.65, light=(0, 1))
    c.glow(160, 68, 74, (255, 170, 90), k=.8, sx=1.5, sy=.8)
    c.ell((148, 58, 172, 82), (255, 226, 160))
    c.ridge(base=72, amp=14, top=(150, 86, 134), bot=(188, 104, 120), seed=5)
    c.ridge(base=82, amp=14, top=(100, 56, 112), bot=(128, 70, 114), seed=6, rim=(255, 170, 110))
    c.mist(86, 7, (214, 120, 140), alpha=.5, seed=2)
    d = c.d
    wins = []
    def house(x, by, w, h, depth, roof, wall, lit=True):
        sp = (44, 28, 56) if depth >= 1 else mix((44, 28, 56), (120, 70, 118), .5)
        for sx in (x + 1, x + w - 1):
            d.line((sx, by, sx, by + 40 * depth), fill=sp, width=1)
        d.line((x + 1, by + 4, x + w - 1, by + 16 * depth + 4), fill=sp); d.line((x + w - 1, by + 4, x + 1, by + 16 * depth + 4), fill=sp)
        d.rectangle((x - 1, by - 1, x + w + 1, by), fill=sp)
        d.rectangle((x, by - h, x + w, by - 1), fill=wall)
        d.polygon([(x - 2, by - h), (x + w / 2, by - h - h * .6), (x + w + 2, by - h)], fill=roof)
        d.line((x + w / 2, by - h - h * .6, x + w + 2, by - h), fill=mix((255, 170, 100), roof, 1 - depth * .8 if depth < 1 else 0))
        if lit:
            wx = x + w * .3
            d.rectangle((wx, by - h * .7, wx + max(1, w * .22), by - h * .35), fill=(255, 210, 120)); wins.append((wx + 1, by - h * .5))
    # back row (hazy), front row
    for x, by, w, h in [(112, 56, 9, 7), (138, 54, 8, 6), (176, 58, 10, 7), (200, 55, 8, 6), (218, 60, 9, 7)]:
        house(x, by, w, h, .55, (120, 66, 112), (92, 52, 100))
    house(121, 62, 11, 22, .8, (84, 44, 84), (70, 40, 78))
    for x, by, w, h in [(6, 64, 12, 9), (30, 70, 14, 10), (58, 62, 12, 9), (84, 72, 14, 10), (152, 66, 13, 10), (186, 72, 14, 10)]:
        house(x, by, w, h, 1, (72, 40, 76), (54, 34, 66))
    # bridges
    for p0, p1, sag in [((20, 63), (30, 70), 3), ((44, 70), (58, 62), 5), ((70, 62), (84, 72), 5), ((98, 72), (121, 62), 5),
                        ((133, 62), (152, 66), 4), ((165, 66), (186, 72), 4), ((200, 72), (217, 60), 5), ((10, 63), (-4, 70), 3)]:
        pts = catenary(p0, p1, sag); d.line(pts, fill=(40, 26, 50), width=1)
        pts2 = catenary((p0[0], p0[1] - 3), (p1[0], p1[1] - 3), sag); d.line(pts2, fill=(70, 44, 70), width=1)
        for i in range(0, 17, 4): d.line((pts[i][0], pts[i][1], pts2[i][0], pts2[i][1]), fill=(54, 34, 60))
        mid = pts[8]; wins.append((mid[0], mid[1] - 4)); d.point((mid[0], mid[1] - 4), fill=(255, 220, 140))
    c.lights(wins, (255, 170, 80), 7, .55)
    # valley fog + foreground pines
    c.mist(92, 8, (190, 100, 140), alpha=.6, seed=7)
    c.mist(100, 9, (120, 70, 130), alpha=.7, seed=8)
    for x, by, h in [(-2, 112, 70), (14, 112, 54), (30, 114, 36), (226, 112, 70), (212, 114, 52), (244, 112, 60), (198, 116, 30)]:
        c.pine(x, by, h, (24, 16, 40), hi=(120, 66, 100), tiers=6)
    c.motes(14, (20, 50, 220, 100), seed=1, cols=((255, 210, 120),), r=(1.5, 2.5), k=(.3, .6))
    return c.finish(vig=.25)


def colony6():
    c = Canvas([(0, (26, 18, 28)), (.35, (88, 38, 44)), (.6, (202, 84, 52)), (.74, (255, 150, 70)), (1, (36, 24, 28))], 51)
    c.glow(120, 74, 120, (255, 120, 50), k=.9, sx=1.5, sy=.8)
    c.glow(120, 76, 40, (255, 200, 110), k=.5, sx=1.6, sy=.6)
    c.clouds(-10, 70, (130, 66, 60), (22, 16, 24), seed=3, cover=.45, cell=(12, 28), alpha=.9, light=(0, 1))
    # smoke columns
    for x0, drift, wd in [(36, -14, 30), (112, 16, 36), (178, -8, 32), (220, 12, 26)]:
        c.poly(tube(bez((x0, 80), (x0 + 6, 56), (x0 + drift, 34), (x0 + drift * 2, -8)), 8, wd), (44, 26, 32), alpha=.5, blur=3.2)
    d = c.d
    rs = random.Random(8)

    def ruins(base, x0, x1, hmin, hmax, col, rim, glow_pts, gap=None):
        x = x0
        while x < x1:
            w = rs.randint(7, 16); h = rs.randint(hmin, hmax)
            if gap and gap[0] < x < gap[1]: x = gap[1]; continue
            tops = [(x, base)]
            for i in range(0, w + 1, 3): tops.append((x + i, base - h + rs.randint(0, max(2, h // 3)) * (1 if i % 6 else 2)))
            tops.append((x + w, base)); d.polygon(tops, fill=col)
            d.line(tops[1:-1], fill=rim)
            if h > 9 and rs.random() < .4:
                wy = base - h * .6; d.rectangle((x + 2, wy, x + 4, wy + 3), fill=(255, 150, 60)); glow_pts.append((x + 3, wy + 1))
            x += w + rs.randint(0, 5)
    gp = []
    ruins(80, -4, 244, 6, 20, (66, 30, 38), (200, 90, 60), gp)
    c.lights(gp, (255, 130, 50), 8, .5)
    c.mist(78, 6, (255, 140, 70), alpha=.35, seed=4)
    gp = []
    ruins(94, -4, 244, 10, 32, (28, 18, 24), (150, 62, 46), gp, gap=(96, 150))
    c.lights(gp, (255, 120, 40), 9, .6)
    c.paint((YY >= 94).astype(np.float32), vgrad(94, 112, (30, 20, 26), (14, 10, 14)))
    # fallen beams and rubble
    d.line((10, 100, 70, 84), fill=(20, 14, 18), width=3); d.line((10, 99, 70, 83), fill=(150, 60, 40))
    d.line((170, 86, 232, 104), fill=(20, 14, 18), width=3)
    for x in range(0, 240, 5):
        h = rs.randint(1, 5); d.polygon([(x, 106), (x + 2, 106 - h), (x + 5, 106)], fill=(18, 12, 16))
    # ember cracks
    ems = Image.new('L', (W, H), 0); g = ImageDraw.Draw(ems)
    for _ in range(14):
        x = rs.uniform(0, W); y = rs.uniform(98, 111); pts = [(x, y)]
        for i in range(5): x += rs.uniform(2, 7); y += rs.uniform(-1.5, 1.5); pts.append((x, y))
        g.line(pts, fill=255)
    em = np.asarray(ems, np.float32) / 255
    c.paint(np.asarray(Image.fromarray((em * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255, (255, 110, 30), .8, add=True)
    c.paint(em, (255, 190, 90), .9)
    # lone figure
    c.glow(122, 84, 34, (255, 150, 60), k=.55)
    person(d, 118, 102, 26, (14, 10, 16), -1, 'stand', rim=(255, 150, 70), lit=1, cloak=(24, 16, 24), hair=(14, 10, 16))
    c.motes(34, (30, 20, 220, 100), seed=2, cols=((255, 160, 60), (255, 210, 110), (255, 110, 40)), r=(1.5, 3), k=(.4, .9))
    return c.finish(vig=.3)
