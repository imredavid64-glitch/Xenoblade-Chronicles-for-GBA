"""Stills 22-27: night, fall, final, sunrise, battlend, epilogue."""
from env_stills_kit import *

CYAN = dict(core=(255, 255, 255), body=(120, 235, 255), edge=(50, 190, 240), glow=(70, 210, 255), accent=(210, 252, 255), hilt=(60, 70, 96))


def night():
    c = Canvas([(0, (6, 8, 30)), (.5, (20, 28, 70)), (.8, (70, 56, 100)), (1, (110, 70, 90))], 221)
    d = c.d
    rs = random.Random(5)
    c.stars(200, 0, 70, seed=2, minb=.25)
    c.clouds(4, 52, (120, 130, 200), (20, 24, 60), seed=3, cover=.3, cell=(48, 10), alpha=.35, light=(0, -1))
    # moon
    c.glow(46, 20, 40, (200, 220, 255), k=.6)
    d.ellipse((40, 14, 52, 26), fill=(238, 244, 255)); d.ellipse((44, 13, 54, 24), fill=(20, 28, 70)) if False else None
    c.paint(np.clip(1 - np.hypot(XX - 45, YY - 19) / 7, 0, 1), (255, 255, 255), .6)
    c.ridge(base=62, amp=22, top=(60, 62, 120), bot=(54, 50, 100), seed=4, rim=None, alpha=.95,
            peaks=[(30, 14, 26), (176, 30, 34)], tex=.1)
    c.ridge(base=76, amp=14, top=(34, 36, 80), bot=(28, 28, 62), seed=6, rim=None, alpha=1, tex=.1)
    c.mist(76, 10, (90, 90, 150), alpha=.55, seed=2)
    c.ridge(base=88, amp=8, top=(16, 18, 40), bot=(10, 10, 26), seed=8, tex=.1)
    for x, h in [(10, 22), (22, 16), (222, 24), (234, 18), (210, 14)]: c.pine(x, 92, h, (8, 12, 28), (60, 80, 110), 5)
    # foreground ground
    c.paint((YY >= 90).astype(np.float32), vgrad(90, 112, (22, 22, 34), (8, 8, 16)))
    # campfire glow
    fx, fy = 120, 96
    c.glow(fx, fy, 70, (255, 140, 60), k=.75, sx=1.5, sy=.8)
    c.glow(fx, fy, 24, (255, 210, 120), k=.9)
    c.paint(np.clip(1 - np.hypot((XX - fx) / 60, (YY - 100) / 12), 0, 1), (255, 150, 70), .4, add=True)
    # tents
    d.polygon([(20, 96), (44, 78), (68, 96)], fill=(40, 34, 50)); d.polygon([(44, 78), (68, 96), (46, 96)], fill=(24, 22, 36)); d.line((20, 96, 44, 78), fill=(190, 120, 100))
    d.polygon([(34, 96), (44, 84), (52, 96)], fill=(10, 8, 16))
    d.polygon([(184, 98), (204, 82), (226, 98)], fill=(46, 36, 52)); d.polygon([(204, 82), (226, 98), (206, 98)], fill=(28, 22, 38)); d.line((184, 98, 204, 82), fill=(220, 130, 100))
    # logs and stones around the fire
    for sx, sy in [(106, 100), (112, 103), (128, 103), (134, 100)]: d.ellipse((sx - 3, sy - 2, sx + 3, sy + 2), fill=(30, 24, 30)); d.line((sx - 2, sy - 2, sx + 2, sy - 2), fill=(170, 90, 60))
    # fire flames
    for h_, col, w in [(11, (255, 100, 40), 5), (9, (255, 170, 60), 3.5), (6, (255, 240, 170), 2)]:
        d.polygon([(fx - w, fy + 2), (fx - w * .5, fy - h_ * .5), (fx + 1, fy - h_), (fx + w * .6, fy - h_ * .4), (fx + w, fy + 2)], fill=col)
    d.line((fx - 7, fy + 3, fx + 7, fy + 1), fill=(60, 36, 30), width=2)
    # party seated and standing around the fire
    person(d, 100, 100, 13, (22, 18, 34), 1, 'sit', hair=(255, 214, 110), hairstyle=1, rim=(255, 170, 110), lit=1)
    person(d, 90, 99, 14, (22, 18, 34), 1, 'sit', hairstyle=2, rim=(255, 170, 110), lit=1)
    person(d, 142, 101, 15, (22, 18, 34), -1, 'stand', hairstyle=3, rim=(255, 170, 110), lit=1)
    person(d, 152, 100, 12, (22, 18, 34), -1, 'sit', hair=(255, 224, 150), hairstyle=3, rim=(255, 170, 110), lit=1)
    person(d, 164, 100, 13, (22, 18, 34), -1, 'sit', hairstyle=2, rim=(255, 170, 110), lit=1)
    # cyan blade planted by the tent
    blade(c, 76, 102, 22, 3, w=3, **CYAN, k=.6, gr=1.0) if False else None
    # embers drifting up
    a = c.arr()
    for _ in range(46):
        x = fx + rs.gauss(0, 12) + (96 - rs.uniform(0, 96)) * .15; y = fy - rs.uniform(6, 90)
        stamp(a, x, y, rs.uniform(.9, 1.7), rs.choice([(255, 200, 100), (255, 130, 60)]), rs.uniform(.5, .95))
    c.put(a)
    return c.finish(vig=.3)


def fall():
    c = Canvas([(0, (14, 28, 100)), (.35, (60, 110, 200)), (.7, (170, 210, 250)), (1, (252, 240, 230))], 231)
    d = c.d
    rs = random.Random(8)
    # sky streaking diagonally: use a rotated cloud field by drawing sheared bands
    c.clouds(-10, 120, (255, 252, 246), (110, 150, 220), seed=3, cover=.52, cell=(60, 7), alpha=.9, light=(0, -1))
    # diagonal motion streaks (up-right)
    for _ in range(90):
        x = rs.uniform(-20, 260); y = rs.uniform(-10, 112); L = rs.uniform(12, 46)
        col = rs.choice([(255, 255, 255), (200, 226, 255), (150, 190, 240)])
        d.line((x, y, x + L * .5, y - L * .9), fill=col)
    # light trail of the falling figure
    fx, fy = 150, 44
    trail = bez((250, -30), (220, 0), (190, 16), (fx, fy), 28)
    c.line(trail, (255, 250, 220), width=14, alpha=.35, blur=5, add=True)
    c.line(trail, (255, 255, 255), width=5, alpha=.7, blur=1.5, add=True)
    c.line(bez((236, -20), (200, 20), (180, 24), (fx - 4, fy + 4), 20), (120, 235, 255), width=3, alpha=.8, blur=1, add=True)
    c.glow(fx, fy, 38, (255, 250, 230), k=.45)
    # debris tumbling: metal chunks and stone, each with a light edge
    for _ in range(26):
        x = rs.uniform(10, 240); y = rs.uniform(0, 100)
        if math.hypot(x - fx, y - fy) < 24: continue
        s = rs.uniform(1.8, 6.5); a = rs.uniform(0, 6.28); k = rs.randint(3, 5)
        pts = [(x + math.cos(a + i * 6.28 / k) * s * rs.uniform(.7, 1.3), y + math.sin(a + i * 6.28 / k) * s * rs.uniform(.6, 1)) for i in range(k)]
        col = rs.choice([(54, 58, 86), (74, 70, 96), (120, 70, 60)])
        d.polygon(pts, fill=col); d.line(pts[:3], fill=(230, 240, 255))
        c.line([(x, y), (x + s * 3.5, y - s * 6)], (255, 255, 255), width=1, alpha=.45, blur=.5, add=True)
    # far below: the sea and a green shore, tiny, tilted
    c.ridge(base=108, amp=6, top=(60, 130, 90), bot=(30, 90, 90), seed=4, rim=(210, 250, 200), alpha=1, tex=.1)
    c.paint(smooth(100, 112, YY) * (YY > 96), (120, 190, 230), .6)
    # the figure: red-clad, head down, arms flung back, blade trailing
    ang = math.radians(-60)
    def rot(px, py):
        x, y = px - 0, py - 0
        return (fx + x * math.cos(ang) - y * math.sin(ang), fy + x * math.sin(ang) + y * math.cos(ang))
    body = [rot(-4, -2), rot(4, -2), rot(6, 9), rot(0, 15), rot(-6, 9)]
    d.polygon([rot(-4, -4), rot(4, -4), rot(7, 12), rot(-7, 12)], fill=(180, 40, 54))
    d.polygon([rot(-4, -4), rot(0, -4), rot(-2, 12), rot(-7, 12)], fill=(120, 24, 44))
    for lx, ly in [(-5, 12), (5, 12)]:
        d.line([rot(lx * .5, 11), rot(lx + (3 if lx > 0 else -2), 18), rot(lx * 1.6, 25)], fill=(60, 44, 70), width=3)
    d.line([rot(-4, -2), rot(-14, 4), rot(-18, 14)], fill=(240, 200, 170), width=2)
    d.line([rot(4, -2), rot(14, 2), rot(18, 12)], fill=(240, 200, 170), width=2)
    hx, hy = rot(0, -10)
    d.ellipse((hx - 4.5, hy - 4.5, hx + 4.5, hy + 4.5), fill=(250, 216, 190))
    d.pieslice((hx - 5, hy - 5, hx + 5, hy + 5), 200, 420, fill=(255, 214, 100))
    hr = [rot(-3, -12), rot(-7, -22), rot(-1, -16), rot(2, -24), rot(3, -12)]; d.polygon(hr, fill=(255, 214, 100))
    tip = blade(c, *rot(18, 12), 36, 20, w=4, **CYAN, k=.8, gr=1.3)
    c.glow(*rot(18, 12), 16, (110, 230, 255), k=.6)
    d.line([rot(-4, -4), rot(-4, 12)], fill=(255, 140, 150))
    c.motes(24, (0, 0, 240, 100), seed=3, cols=((255, 255, 255),), r=(1, 2), k=(.5, .9))
    return c.finish(vig=.2)


def final():
    c = Canvas([(0, (10, 12, 50)), (.5, (60, 56, 130)), (.8, (200, 150, 170)), (1, (255, 214, 150))], 241)
    d = c.d
    rs = random.Random(7)
    cx, cy = 120, 42
    c.stars(100, 0, 60, seed=4, minb=.25)
    # burst: layered glows
    c.glow(cx, cy, 130, (255, 220, 150), k=.7, sx=1.3, sy=1.0)
    c.glow(cx, cy, 70, (255, 244, 200), k=.9)
    c.rays(cx, cy, 0, 360, 40, (255, 244, 190), alpha=.4, length=190, seed=3, wid=(1, 7))
    c.rays(cx, cy, 0, 360, 24, (255, 255, 255), alpha=.35, length=120, seed=9, wid=(1, 4))
    # shock ring (ellipse in perspective), triple
    for r, w, a in [(78, 4, .5), (92, 2, .35), (62, 2, .5)]:
        c.paint(np.clip(1 - np.abs(np.hypot((XX - cx) / (r * 1.5), (YY - 62) / (r * .22)) - 1) * r * .22 / w, 0, 1), (255, 250, 220), a, add=True)
    d.arc((cx - 117, 62 - 17, cx + 117, 62 + 17), 0, 360, fill=(255, 255, 255))
    # white-gold core burst
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(255, 238, 180)); d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=(255, 250, 220)); d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(255, 255, 255))
    # sparkle star cross
    for ang in range(0, 360, 45):
        L = 38 if ang % 90 == 0 else 22
        d.line((cx, cy, cx + math.cos(math.radians(ang)) * L, cy + math.sin(math.radians(ang)) * L), fill=(255, 255, 255))
    # the Monado piercing the burst, vertical and enormous, blazing cyan
    blade(c, cx, 104, 112, 0, w=9, **CYAN, k=1.0, gr=1.6)
    c.glow(cx, 60, 40, (130, 240, 255), k=.5)
    d.line((cx, 100, cx, 0), fill=(255, 255, 255))
    # pedestal and ground lit from above
    c.ridge(base=96, amp=6, top=(150, 110, 130), bot=(60, 40, 70), seed=5, rim=(255, 230, 190), alpha=1, tex=.05)
    c.paint((YY >= 96).astype(np.float32), vgrad(96, 112, (90, 60, 90), (26, 16, 36)))
    c.glow(cx, 98, 60, (255, 230, 180), k=.5, sx=2.0, sy=.4)
    # debris rising on the beam
    a = c.arr()
    for _ in range(50):
        x = cx + rs.gauss(0, 34); y = rs.uniform(0, 100)
        stamp(a, x, y, rs.uniform(.8, 1.8), rs.choice([(255, 255, 230), (160, 240, 255)]), rs.uniform(.5, .95))
    c.put(a)
    person(d, cx - 12, 104, 15, (14, 8, 24), 1, 'stand', rim=(255, 230, 190), lit=1, hairstyle=1)
    return c.finish(vig=.2)


def sunrise():
    c = Canvas([(0, (90, 120, 200)), (.3, (190, 190, 230)), (.55, (255, 214, 190)), (.62, (255, 236, 180)), (1, (180, 220, 240))], 251)
    d = c.d
    sx = 150
    c.glow(sx, 62, 100, (255, 240, 190), k=.8, sx=1.6, sy=.8)
    c.clouds(0, 54, (255, 244, 230), (190, 170, 220), seed=3, cover=.42, cell=(50, 9), alpha=.8, light=(0, 1))
    c.rays(sx, 62, 190, 350, 10, (255, 244, 190), alpha=.2, length=130, seed=2, wid=(3, 8))
    # sun, half in the sea
    c.glow(sx, 62, 28, (255, 250, 220), k=1.0)
    d.pieslice((sx - 11, 51, sx + 11, 73), 180, 360, fill=(255, 246, 200)); d.pieslice((sx - 8, 54, sx + 8, 70), 180, 360, fill=(255, 255, 240))
    # horizon band and sea
    c.paint((YY >= 62).astype(np.float32), vgrad(62, 112, (255, 220, 170), (70, 150, 190)))
    c.water(62, (255, 226, 180), (60, 140, 190), seed=4, shim=(255, 250, 220), dark=(40, 110, 170), sun_x=sx, spread=.5, dens=1.0, alpha=.7)
    # far island, silhouette soft
    c.ridge(base=64, amp=3, top=(150, 160, 190), bot=(190, 190, 210), seed=2, alpha=.7)
    # fresh green land at left, rolling and lit by rim
    c.ridge(base=76, amp=14, top=(110, 190, 120), bot=(70, 150, 110), seed=5, rim=(250, 250, 190), alpha=1, tex=.12,
            tilt=-.6)
    c.ridge(base=88, amp=10, top=(70, 160, 100), bot=(40, 110, 90), seed=7, rim=(230, 250, 180), alpha=1, tex=.1, tilt=-.35)
    # shoreline strip and left foreground
    c.paint(np.clip((140 - XX) / 80, 0, 1) * (YY > 80), vgrad(80, 112, (40, 120, 84), (20, 70, 64)), 1.0)
    # small trees and blossom
    for x, b, h in [(18, 96, 16), (30, 98, 12), (46, 94, 10), (64, 92, 8)]:
        d.rectangle((x - 1, b - h * .5, x, b), fill=(60, 40, 40)); d.ellipse((x - h * .45, b - h, x + h * .45, b - h * .3), fill=(54, 140, 88)); d.ellipse((x - h * .4, b - h, x + h * .1, b - h * .6), fill=(130, 210, 120))
    for x, y in [(12, 96), (24, 100), (44, 102), (70, 98), (88, 100), (100, 102)]:
        d.point((x, y), fill=(255, 230, 120)); d.point((x + 3, y + 1), fill=(255, 190, 220))
    # path down to shore
    d.polygon([(60, 112), (82, 98), (120, 93), (140, 97), (90, 112)], fill=(200, 176, 130)) if False else None
    # two small figures on the ridge, watching
    person(d, 104, 87, 10, (30, 50, 56), 1, 'stand', rim=(255, 240, 180), lit=1, hairstyle=1, hair=(255, 214, 110)) if False else None
    person(d, 90, 92, 11, (30, 50, 56), 1, 'stand', rim=(255, 240, 190), lit=1, hairstyle=1, hair=(255, 214, 110))
    person(d, 98, 92, 10, (30, 50, 56), 1, 'stand', rim=(255, 240, 190), lit=1, hairstyle=2)
    # birds
    for x, y in [(200, 20), (210, 26), (190, 30)]:
        d.line([(x - 3, y - 1), (x, y), (x + 3, y - 1)], fill=(70, 80, 120))
    c.motes(20, (0, 0, 240, 100), seed=6, cols=((255, 250, 210),), r=(1, 2), k=(.3, .6))
    return c.finish(vig=.12)


def battlend():
    c = Canvas([(0, (30, 20, 64)), (.4, (120, 54, 100)), (.7, (240, 130, 100)), (.85, (255, 190, 120)), (1, (60, 34, 54))], 261)
    d = c.d
    rs = random.Random(5)
    c.clouds(-6, 70, (250, 150, 120), (60, 34, 84), seed=5, cover=.5, cell=(52, 9), alpha=.9, light=(0, 1))
    c.glow(190, 72, 90, (255, 180, 110), k=.8, sx=1.6, sy=.7)
    d.pieslice((179, 62, 201, 84), 180, 360, fill=(255, 222, 160))
    c.ridge(base=76, amp=14, top=(120, 70, 100), bot=(180, 100, 100), seed=3, rim=(255, 190, 130), alpha=.9, tex=.05)
    c.ridge(base=84, amp=8, top=(70, 40, 70), bot=(100, 64, 80), seed=6, rim=(255, 170, 120), alpha=1, tex=.05)
    # smoke wisps
    for x in (40, 130, 214):
        c.line([(x, 90), (x + 6, 70), (x - 4, 50), (x + 8, 30)], (60, 40, 70), width=9, alpha=.35, blur=4)
    c.mist(86, 7, (240, 150, 110), alpha=.6, seed=3)
    c.paint((YY >= 88).astype(np.float32), vgrad(88, 112, (84, 52, 70), (24, 14, 26)))
    # wrecked Mechon: shattered torso with head and spilled limbs
    M, M2, ML = (36, 30, 48), (22, 18, 34), (150, 100, 100)
    d.polygon([(10, 98), (16, 70), (30, 60), (50, 66), (62, 84), (68, 98)], fill=M)
    d.polygon([(30, 60), (50, 66), (62, 84), (68, 98), (40, 98)], fill=M2)
    d.line([(16, 70), (30, 60), (50, 66), (62, 84)], fill=ML)
    d.ellipse((20, 62, 30, 72), fill=(18, 14, 26)); d.point((25, 66), fill=(255, 80, 60)); c.glow(25, 66, 7, (255, 80, 60), k=.4)
    d.polygon([(60, 70), (96, 60), (98, 68), (64, 80)], fill=M2); d.line((60, 70, 96, 60), fill=ML)  # fallen arm
    d.polygon([(180, 98), (176, 84), (190, 76), (214, 82), (224, 98)], fill=M); d.line([(176, 84), (190, 76), (214, 82)], fill=ML)
    d.polygon([(200, 78), (204, 62), (209, 80)], fill=M2)
    d.line([(204, 62), (210, 58)], fill=ML, width=1)
    for x, y in [(100, 98), (146, 100), (160, 96), (22, 104), (230, 104)]:
        d.polygon([(x, y), (x + 3, y - 6), (x + 8, y - 3), (x + 10, y)], fill=M2); d.line((x + 3, y - 6, x + 8, y - 3), fill=ML)
    # embers and sparks from wreck
    c.glow(46, 84, 14, (255, 120, 60), k=.5)
    a = c.arr()
    for _ in range(26): stamp(a, 46 + rs.gauss(0, 16), 84 - rs.uniform(0, 40), rs.uniform(.8, 1.6), (255, 170, 90), rs.uniform(.5, .9))
    c.put(a)
    # cracked ground and foreground rubble
    for i in range(10):
        x = rs.uniform(0, 240); d.line([(x, 112), (x + rs.uniform(-8, 8), 106), (x + rs.uniform(-16, 16), 100)], fill=(16, 10, 20))
    # the hero kneeling, blade planted
    hx = 126
    d.line((hx + 12, 104, hx + 12, 72), fill=(255, 255, 255)) if False else None
    blade(c, hx + 11, 106, 36, 0, w=5, **CYAN, k=.7, gr=1.1)
    c.glow(hx + 11, 90, 22, (100, 230, 255), k=.35)
    person(d, hx, 106, 18, (26, 14, 34), 1, 'kneel', hair=(60, 40, 40), hairstyle=1, rim=(255, 190, 130), lit=1)
    # red tunic accent so he reads as the hero
    d.polygon([(hx - 4, 94), (hx + 3, 94), (hx + 4, 100), (hx - 3, 100)], fill=(150, 30, 46)) if False else None
    # banner torn
    d.line((150, 106, 152, 76), fill=(30, 20, 36), width=1); d.polygon([(152, 76), (166, 80), (160, 85), (166, 90), (152, 88)], fill=(86, 30, 50))
    return c.finish(vig=.3)


def epilogue():
    c = Canvas([(0, (150, 180, 230)), (.35, (250, 226, 190)), (.62, (255, 200, 130)), (1, (120, 90, 110))], 271)
    d = c.d
    rs = random.Random(9)
    c.glow(60, 56, 120, (255, 220, 150), k=.85, sx=1.8, sy=.8)
    c.clouds(0, 58, (255, 244, 216), (220, 170, 170), seed=4, cover=.42, cell=(50, 9), alpha=.8, light=(0, 1))
    c.rays(40, 60, 190, 350, 8, (255, 236, 180), alpha=.2, length=140, seed=3, wid=(3, 8))
    # far hills & the Bionis hint
    c.ridge(base=60, amp=14, top=(200, 170, 180), bot=(230, 180, 160), seed=5, rim=(255, 240, 190), alpha=.85, tex=.04)
    c.ridge(base=70, amp=10, top=(130, 150, 130), bot=(190, 170, 130), seed=7, rim=(255, 230, 160), alpha=1, tex=.08)
    # water below the town (Colony 9 lake)
    c.paint((YY >= 80).astype(np.float32), vgrad(80, 112, (180, 200, 190), (90, 120, 120)), .0)
    # village on the mid slope: rebuilt houses with bright roofs and banners
    base = 88
    c.mist(base - 2, 6, (255, 220, 160), alpha=.4, seed=2)
    c.paint((YY >= base).astype(np.float32), vgrad(base, 112, (120, 170, 100), (40, 80, 72)))
    houses = [(18, 20, 14), (44, 24, 18), (76, 18, 12), (100, 26, 20), (134, 20, 14), (160, 24, 18), (190, 20, 14), (214, 26, 18)]
    roofs = [(214, 70, 60), (60, 140, 190), (230, 170, 70), (214, 70, 60), (60, 140, 190), (230, 170, 70), (214, 70, 60), (60, 140, 190)]
    wl = []
    for (x, w, h), rc in zip(houses, roofs):
        b = base - 3 + (x * 7 % 5)
        d.rectangle((x - w / 2, b - h, x + w / 2, b), fill=(250, 232, 200)); d.rectangle((x, b - h, x + w / 2, b), fill=(214, 184, 160))
        d.polygon([(x - w / 2 - 2, b - h), (x, b - h - h * .55), (x + w / 2 + 2, b - h)], fill=rc); d.polygon([(x, b - h - h * .55), (x + w / 2 + 2, b - h), (x, b - h)], fill=shade(rc, .75))
        d.line((x - w / 2 - 2, b - h, x, b - h - h * .55), fill=shade(rc, 1.3))
        d.rectangle((x - 2, b - h * .55, x + 1, b - 2), fill=(120, 90, 80)); d.rectangle((x + w / 4, b - h * .75, x + w / 4 + 2, b - h * .5), fill=(255, 220, 130)); wl.append((x + w / 4 + 1, b - h * .62))
    c.lights(wl, (255, 220, 130), 5, .4)
    # the tall central tower with banner flags and bunting
    tx = 118
    d.rectangle((tx - 5, 36, tx + 5, 82), fill=(244, 226, 196)); d.rectangle((tx + 1, 36, tx + 5, 82), fill=(210, 180, 160))
    d.polygon([(tx - 8, 36), (tx, 22), (tx + 8, 36)], fill=(214, 70, 60)); d.line((tx - 8, 36, tx, 22), fill=(255, 150, 120))
    d.line((tx, 22, tx, 10), fill=(90, 70, 60)); d.polygon([(tx, 10), (tx + 12, 13), (tx, 17)], fill=(250, 210, 80))
    d.rectangle((tx - 1, 50, tx + 2, 58), fill=(255, 220, 130))
    for (x0, y0, x1, y1) in [(tx, 40, 76, 74), (tx, 40, 160, 74), (18, 76, 100, 70)]:
        pts = catenary((x0, y0), (x1, y1), 6, 20)
        d.line(pts, fill=(120, 90, 80))
        for i in range(2, len(pts) - 1, 3):
            p = pts[i]; d.polygon([(p[0] - 1.5, p[1]), (p[0] + 1.5, p[1]), (p[0], p[1] + 4)], fill=[(230, 70, 60), (250, 210, 80), (70, 150, 210)][i % 3])
    # tall banner poles along the ridge
    for x in (34, 62, 150, 176, 204):
        d.line((x, 78, x, 54), fill=(100, 70, 60)); d.polygon([(x, 54), (x + 9, 57 + x % 3), (x, 62)], fill=[(230, 70, 60), (250, 210, 80), (70, 150, 210)][x % 3])
    # foreground meadow with a road, and the crowd
    c.paint((YY >= 92).astype(np.float32), vgrad(92, 112, (110, 170, 90), (36, 80, 64)))
    d.polygon([(70, 112), (104, 92), (134, 92), (190, 112)], fill=(226, 196, 140)); d.line((104, 92, 70, 112), fill=(255, 236, 180))
    cols = [(214, 70, 60), (60, 140, 190), (230, 170, 70), (120, 190, 120), (200, 120, 200), (250, 240, 220)]
    for i in range(34):
        t = rs.random(); y = 94 + t * 14; x = rs.uniform(70 + (y - 94) * -1.6 + 6, 190 + (y - 94) * 2 - 6) if rs.random() < .7 else rs.uniform(6, 234)
        h = 5 + t * 6
        d.rectangle((x - h * .22, y - h * .6, x + h * .22, y), fill=rs.choice(cols)); d.ellipse((x - h * .2, y - h * .6 - h * .36, x + h * .2, y - h * .6), fill=(250, 214, 184))
        d.point((x - h * .1, y - h * .85), fill=rs.choice([(255, 214, 110), (120, 70, 50), (50, 40, 50), (200, 90, 60)]))
    # hero group at front, facing the town
    for px, hh, col, hs in [(24, 17, (160, 40, 56), 1), (34, 18, (170, 100, 60), 2), (42, 16, (50, 40, 70), 3)]:
        person(d, px, 110, hh, col, 1, 'stand', hairstyle=hs, hair=[(255, 214, 110), (230, 120, 50), (60, 40, 50)][hs - 1], rim=(255, 230, 170), lit=1)
    c.motes(20, (0, 0, 240, 100), seed=6, cols=((255, 240, 190),), r=(1, 2), k=(.3, .6))
    return c.finish(vig=.15)
