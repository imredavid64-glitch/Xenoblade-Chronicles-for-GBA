"""Stills 11-15: entia, mechonis, arm, galahad, prison."""
from env_stills_kit import *


def _robed(d, x, base, h, robe, trim, skin=(250, 226, 204), shade_c=None, hair=None):
    shade_c = shade_c or shade(robe, .72)
    w = h * .24
    d.polygon([(x - w * .6, base - h * .8), (x + w * .6, base - h * .8), (x + w * 1.15, base), (x - w * 1.15, base)], fill=robe)
    d.polygon([(x - w * .6, base - h * .8), (x - w * .1, base - h * .8), (x - w * .3, base), (x - w * 1.15, base)], fill=shade_c)
    d.line((x, base - h * .8, x, base), fill=trim, width=1)
    d.line((x - w * .6, base - h * .8, x + w * .6, base - h * .8), fill=trim, width=1)
    d.line((x - w * 1.15, base - 1, x + w * 1.15, base - 1), fill=trim, width=1)
    hr = max(1.8, h * .09)
    d.ellipse((x - hr, base - h * .8 - hr * 2, x + hr, base - h * .8), fill=skin)
    if hair: d.pieslice((x - hr - .5, base - h * .8 - hr * 2 - .5, x + hr + .5, base - h * .8 + .5), 170, 370, fill=hair)
    for sg in (-1, 1):  # winged ear ornaments
        d.polygon([(x + sg * hr, base - h * .8 - hr * 1.2), (x + sg * (hr + h * .13), base - h * .8 - hr * 2.4), (x + sg * (hr + h * .06), base - h * .8 - hr * 1.1)], fill=trim)


def entia():
    c = Canvas([(0, (30, 44, 100)), (.5, (96, 116, 176)), (1, (214, 224, 240))], 111)
    d = c.d
    # dome ribs radiating from the oculus
    c.glow(120, 4, 90, (255, 244, 200), k=1.0, sx=1.3, sy=.9)
    for k in range(-7, 8):
        ang = math.radians(90 + k * 11)
        d.line((120, 4, 120 + math.cos(ang) * 150, 4 + math.sin(ang) * 150), fill=(150, 168, 214) if k % 2 else (190, 204, 236))
    for r, col in [(30, (250, 214, 110)), (56, (230, 220, 200)), (84, (250, 214, 110)), (120, (200, 210, 236))]:
        d.arc((120 - r * 1.1, 4 - r * .7, 120 + r * 1.1, 4 + r * .7 * 1.05 + 0), 0, 180, fill=col)
    c.paint(np.clip(1 - np.sqrt(((XX - 120) / 24) ** 2 + ((YY - 4) / 10) ** 2), 0, 1), (255, 250, 220), 1.0)
    c.rays(120, 4, 60, 120, 14, (255, 248, 210), alpha=.3, length=130, seed=2, wid=(2, 7))
    # back wall arcade
    d.rectangle((0, 40, W, 74), fill=(214, 222, 240)); d.rectangle((0, 40, W, 42), fill=(250, 214, 110))
    for x in range(8, 240, 28):
        d.rectangle((x, 44, x + 14, 74), fill=(112, 140, 200)); d.pieslice((x, 38, x + 14, 52), 180, 360, fill=(112, 140, 200))
        d.rectangle((x + 4, 50, x + 10, 74), fill=(180, 200, 240))
    c.paint(np.clip(1 - np.abs(XX - 120) / 80, 0, 1) * (YY > 40) * (YY < 76), (255, 244, 210), .35, add=True)
    # stepped dais tiers with robed council
    tiers = [(62, 17, 74), (70, 20, 82)]
    robes = [((236, 242, 252), (250, 214, 110)), ((120, 180, 190), (250, 224, 130)), ((204, 188, 236), (250, 214, 110)), ((252, 246, 226), (230, 170, 80))]
    d.rectangle((0, 74, W, 112), fill=(176, 190, 224))
    for ti, (base, h, floor_y) in enumerate(tiers):
        d.rectangle((0, base, W, base + 7), fill=(228, 234, 248)); d.line((0, base, W, base), fill=(250, 214, 110))
        d.rectangle((0, base + 7, W, base + 8), fill=(130, 150, 200))
        for i, x in enumerate(list(range(10, 100, 14)) + list(range(142, 236, 14))):
            rb, tr = robes[(i + ti) % 4]
            _robed(d, x + (ti * 6), base, h, rb, tr, hair=[(236, 196, 90), (60, 50, 70), (200, 200, 220), None][(i * 3 + ti) % 4])
    # polished floor + centre aisle of light
    d.rectangle((0, 92, W, 112), fill=(150, 168, 214))
    c.paint(smooth(88, 112, YY) * (YY > 88), vgrad(88, 112, (190, 206, 236), (96, 112, 170)), .9)
    for x in range(-60, 300, 26):
        d.line((120 + (x - 120) * .25, 88, x, 112), fill=(210, 220, 244))
    d.line((0, 100, W, 100), fill=(210, 220, 244)); d.line((0, 108, W, 108), fill=(210, 220, 244))
    c.poly([(108, 88), (132, 88), (160, 112), (80, 112)], (255, 246, 214), alpha=.55)
    c.glow(120, 96, 50, (255, 244, 200), k=.55, sy=.6)
    # the hero at the foot of the dais
    person(d, 120, 104, 17, (150, 40, 52), 1, 'stand', hair=(255, 214, 110), hairstyle=1, rim=(255, 240, 200))
    # framing pillars
    for x, w in [(0, 11), (240, 11)]:
        d.rectangle((x - w, 0, x + w, 112), fill=(96, 112, 164))
        d.rectangle((x - w + (w if x == 0 else -w - 3), 0, x - w + (w + 3 if x == 0 else -w), 112), fill=(220, 228, 246))
        for yy in (8, 60, 100): d.rectangle((x - w - 1, yy, x + w + 1, yy + 3), fill=(250, 214, 110))
    c.motes(26, (14, 10, 226, 100), seed=5, cols=((255, 244, 200),), r=(1.5, 3), k=(.3, .6))
    return c.finish(vig=.2)


def mechonis():
    c = Canvas([(0, (24, 8, 22)), (.4, (96, 24, 40)), (.62, (214, 78, 50)), (.7, (255, 150, 70)), (1, (38, 14, 24))], 121)
    d = c.d
    c.clouds(-10, 62, (178, 58, 52), (28, 10, 24), seed=2, cover=.45, cell=(40, 12), alpha=.95, light=(0, 1))
    c.glow(120, 60, 110, (255, 110, 50), k=.8, sx=1.5, sy=.8)
    # lightning
    rs = random.Random(8)
    bolt = [(196, 0)]
    for i in range(9): bolt.append((bolt[-1][0] + rs.uniform(-7, 5), bolt[-1][1] + 7))
    c.line(bolt, (255, 200, 200), width=3, alpha=.8, blur=3, add=True)
    d.line(bolt, fill=(255, 245, 240), width=1)
    d.line([bolt[4], (bolt[4][0] + 12, bolt[4][1] + 10), (bolt[4][0] + 10, bolt[4][1] + 20)], fill=(255, 215, 210), width=1)
    # Mechonis: faceted black-steel colossus
    M, M2, MH, RIM = (40, 38, 54), (26, 24, 38), (74, 70, 90), (238, 128, 86)
    torso = [(84, 74), (80, 54), (88, 38), (104, 30), (136, 30), (152, 38), (160, 54), (156, 74)]
    d.polygon(torso, fill=M)
    d.polygon([(120, 30), (136, 30), (152, 38), (160, 54), (156, 74), (122, 74)], fill=M2)
    d.polygon([(60, 42), (70, 24), (94, 24), (96, 44), (82, 52)], fill=MH); d.polygon([(70, 24), (94, 24), (96, 44), (84, 38)], fill=M)
    d.polygon([(180, 42), (170, 24), (146, 24), (144, 44), (158, 52)], fill=M); d.polygon([(170, 24), (146, 24), (144, 44), (156, 38)], fill=M2)
    d.polygon([(104, 30), (108, 14), (120, 4), (132, 14), (136, 30)], fill=M); d.polygon([(120, 4), (132, 14), (136, 30), (121, 30)], fill=M2)
    d.polygon([(114, 4), (120, -6), (126, 4)], fill=M)
    d.line([(70, 24), (94, 24), (96, 44)], fill=RIM); d.line([(104, 30), (108, 14), (120, 4)], fill=RIM); d.line([(84, 74), (80, 54), (88, 38), (104, 30)], fill=(190, 96, 74))
    d.line([(146, 24), (170, 24)], fill=(160, 70, 60))
    for y in (46, 56, 66): d.line((86 + (y - 46) // 4, y, 154 - (y - 46) // 4, y), fill=(60, 58, 78))
    d.line((120, 30, 120, 74), fill=(58, 56, 76))
    # glowing visor and core
    c.glow(120, 16, 22, (255, 150, 60), k=.7)
    d.polygon([(110, 15), (130, 15), (128, 19), (112, 19)], fill=(255, 170, 70)); d.line((112, 17, 128, 17), fill=(255, 245, 190))
    c.glow(120, 48, 36, (255, 120, 40), k=.9)
    for r, col in [(9, (120, 40, 40)), (7, (255, 130, 50)), (4, (255, 220, 130))]: d.ellipse((120 - r, 48 - r, 120 + r, 48 + r), fill=col)
    # raised arm with giant sword (left), severed arm stump with sparks (right)
    d.polygon(tube(bez((66, 42), (50, 54), (50, 62), (56, 74), 12), 12, 7), fill=M2)
    d.polygon([(52, 76), (46, 76), (45, -10), (49, -16), (53, -10)], fill=(150, 150, 170)); d.line((49, -14, 49, 76), fill=(250, 220, 190))
    d.rectangle((40, 66, 58, 69), fill=(70, 60, 70)); d.line((53, -10, 53, 76), fill=(120, 60, 60))
    d.polygon([(182, 44), (200, 50), (196, 62), (184, 56)], fill=M2); d.polygon([(198, 50), (204, 46), (200, 54), (206, 56), (198, 60)], fill=(255, 170, 70))
    c.glow(202, 54, 16, (255, 170, 70), k=.8)
    a = c.arr()
    for _ in range(18): stamp(a, 202 + rs.uniform(-14, 14), 54 + rs.uniform(-6, 24), rs.uniform(1.2, 2.2), (255, 200, 110), .9)
    c.put(a)
    # fog at the colossus' feet
    c.mist(72, 8, (255, 134, 70), alpha=.85, seed=3)
    c.mist(76, 6, (120, 40, 50), alpha=.7, seed=4)
    # scorched wasteland and wreckage
    c.ridge(base=84, amp=8, top=(52, 24, 34), bot=(18, 10, 18), seed=5, rim=(230, 100, 60), tex=.2)
    for x, h in [(24, 12), (60, 8), (96, 14), (178, 10), (210, 14)]:
        d.polygon([(x, 90), (x + 2, 90 - h), (x + 6, 90 - h + 3), (x + 9, 90)], fill=(14, 10, 16)); d.line((x + 2, 90 - h, x + 6, 90 - h + 3), fill=(170, 74, 56))
    c.ridge(base=100, amp=8, top=(30, 16, 24), bot=(10, 6, 12), seed=6, rim=(190, 80, 56), tex=.2)
    for x, y in [(150, 96), (172, 92), (40, 96)]:
        d.ellipse((x - 4, y - 7, x + 4, y), fill=(14, 10, 18)); d.rectangle((x - 2, y - 2, x + 2, y + 5), fill=(14, 10, 18)); c.lights([(x, y - 4)], (255, 150, 50), 6, .7)
        d.point((x, y - 4), fill=(255, 220, 140))
    for px, ph in [(104, 15), (113, 16), (121, 14)]:
        person(d, px, 108, ph, (10, 8, 14), 1, 'stand', rim=(255, 160, 100), lit=1)
    for _ in range(40):
        x = rs.uniform(0, 240); y = rs.uniform(0, 100)
        d.line((x, y, x - 3, y + 8), fill=(120, 60, 70))
    c.motes(22, (10, 10, 230, 100), seed=3, cols=((255, 170, 80), (255, 110, 60)), r=(1.5, 2.5), k=(.4, .8))
    return c.finish(vig=.3)


def arm():
    c = Canvas([(0, (74, 52, 56)), (.4, (180, 112, 84)), (.62, (240, 176, 104)), (1, (60, 38, 40))], 131)
    d = c.d
    c.clouds(-6, 56, (234, 160, 108), (80, 56, 66), seed=4, cover=.5, cell=(54, 9), alpha=.85, light=(0, 1))
    c.glow(176, 62, 80, (255, 200, 120), k=.7, sx=1.5, sy=.7)
    c.ridge(base=64, amp=7, top=(176, 124, 104), bot=(212, 150, 100), seed=3, alpha=.9, tex=.05)
    for x, h in [(30, 22), (46, 14), (196, 20), (214, 12)]:
        d.polygon([(x - 3, 66), (x - 2, 66 - h), (x + 2, 66 - h + 4), (x + 3, 66)], fill=(130, 86, 80))
    c.mist(66, 6, (240, 180, 120), alpha=.7, seed=2)
    c.paint((YY >= 70).astype(np.float32), vgrad(70, 112, (150, 102, 80), (50, 32, 34)))
    c.ridge(base=74, amp=3, top=(120, 80, 70), bot=(60, 40, 40), seed=5, tex=.1)
    # the colossal arm lying across the ground: shoulder at the right, wrist and open hand at the left
    axis = bez((240, 62), (190, 58), (120, 72), (70, 76), 30)
    n_ax = len(axis)
    wid = [58 - 34 * (i / (n_ax - 1)) ** .8 for i in range(n_ax)]
    def outline(offset_top=0.0):
        top = [(p[0], p[1] - w / 2) for p, w in zip(axis, wid)]
        bot = [(p[0], p[1] + w / 2) for p, w in zip(axis, wid)]
        return top, bot
    top, bot = outline()
    body = top + bot[::-1]
    d.polygon(body, fill=(70, 66, 84))
    bodym = mask(lambda g: g.polygon(body, fill=255))
    # cylinder shading: lit crest near the top, deep shadow underneath
    ax_x = np.array([p[0] for p in axis])[::-1]; ax_y = np.array([p[1] for p in axis])[::-1]; ax_w = np.array(wid)[::-1]
    cy_ = np.interp(XX, ax_x, ax_y); cw_ = np.interp(XX, ax_x, ax_w)
    cyl = np.clip((YY - (cy_ - cw_ / 2)) / np.maximum(cw_, 1), 0, 1).astype(np.float32)
    c.paint(bodym * np.clip(1 - cyl * 3.0, 0, 1), (170, 164, 182), .75)
    c.paint(bodym * np.clip((cyl - .55) * 2.2, 0, 1), (22, 20, 32), .8)
    # armour plates: segment rings follow the arm and bulge slightly
    for i in range(3, n_ax - 2, 4):
        (x, y), w = axis[i], wid[i]
        d.line((x, y - w / 2 - 1, x - 2, y + w / 2 + 1), fill=(24, 22, 34), width=2)
        d.line((x + 2, y - w / 2, x, y + w / 2), fill=(160, 154, 172))
    # rust patches and wear
    c.paint(bodym * smooth(.56, .7, fbm(W, H, (9, 6), 3, 9)), (180, 96, 54), .8)
    c.paint(bodym * smooth(.7, .8, fbm(W, H, (6, 5), 3, 4)), (232, 144, 72), .55)
    d.line(top[:-1], fill=(232, 222, 230)); d.line(top[:-1], fill=(232, 222, 230))
    for i in range(1, n_ax - 1, 3):
        (x, y), w = axis[i], wid[i]
        d.point((x + 1, y - w * .3), fill=(210, 200, 210)); d.point((x + 1, y + w * .15), fill=(26, 22, 36))
    # wrist joint and open hand reaching up: palm plus four long fingers
    wx, wy = axis[-1]
    d.polygon([(wx + 2, wy - 14), (wx - 14, wy - 20), (wx - 26, wy - 8), (wx - 22, wy + 14), (wx - 6, wy + 22), (wx + 2, wy + 14)], fill=(84, 80, 98))
    d.polygon([(wx - 6, wy + 22), (wx + 2, wy + 14), (wx + 2, wy - 14), (wx - 14, wy - 20), (wx - 8, wy)], fill=(56, 52, 70))
    d.line([(wx + 2, wy - 14), (wx - 14, wy - 20), (wx - 26, wy - 8)], fill=(200, 192, 204))
    for k, (fx, fy, tx_, ty_, ln) in enumerate([(-14, -18, -22, -34, 24), (-22, -10, -34, -24, 26), (-25, 0, -40, -10, 24), (-23, 10, -36, 8, 20)]):
        fing = bez((wx + fx, wy + fy), (wx + fx + (tx_ - fx) * .4, wy + fy + (ty_ - fy) * .5), (wx + tx_, wy + ty_ + 6), (wx + tx_ - 2, wy + ty_), 8)
        d.polygon(tube(fing, 6, 3), fill=(92, 88, 106)); d.line(fing[:-1], fill=(190, 184, 196))
        d.point(fing[-1], fill=(255, 220, 160))
    # broken shoulder end with cables and sparks
    d.polygon([(232, 40), (244, 36), (244, 82), (232, 78), (228, 60)], fill=(60, 56, 72))
    for k in range(6):
        d.line(bez((232, 50 + k * 5), (224, 48 + k * 5), (218, 56 + k * 8), (212, 54 + k * 10)), fill=(250, 160, 80) if k % 2 else (80, 220, 240))
    c.glow(224, 58, 24, (255, 170, 80), k=.9)
    a = c.arr(); rs = random.Random(6)
    for _ in range(26): stamp(a, 224 + rs.gauss(-6, 9), 58 + rs.gauss(-8, 12), rs.uniform(1, 2.2), (255, 220, 130), .95)
    c.put(a)
    c.line(bez((222, 44), (214, 30), (222, 16), (212, -4)), (60, 44, 52), width=6, alpha=.7, blur=2)
    # tiny explorers on top of the arm
    for px, py, ph in [(122, 58, 9), (129, 58, 10), (135, 58, 9)]:
        person(d, px, py, ph, (24, 20, 32), -1, 'walk', rim=(255, 200, 140), lit=1)
    for _ in range(40):
        x = rs.uniform(0, 240); y = rs.uniform(96, 112); d.polygon([(x, y), (x + rs.uniform(1, 4), y - rs.uniform(1, 5)), (x + rs.uniform(4, 8), y)], fill=(22, 14, 20))
    c.motes(14, (10, 20, 230, 100), seed=3, cols=((255, 190, 100),), r=(1.5, 2.5), k=(.3, .6))
    return c.finish(vig=.28)


def galahad():
    c = Canvas([(0, (6, 8, 22)), (.5, (28, 16, 42)), (.75, (110, 24, 44)), (1, (14, 8, 16))], 141)
    d = c.d
    c.clouds(-10, 60, (80, 40, 70), (8, 8, 20), seed=2, cover=.5, cell=(46, 10), alpha=.9, light=(0, 1))
    c.glow(120, 70, 100, (210, 40, 50), k=.6, sx=1.5, sy=.7)
    c.stars(30, 0, 30, seed=3, minb=.15)
    # searchlight beams
    for ox, oy, ang, wd in [(46, 46, 118, 8), (190, 40, 62, 8), (120, 20, 80, 7)]:
        L = 170; t0 = math.radians(ang - wd / 2); t1 = math.radians(ang + wd / 2)
        c.poly([(ox, oy), (ox + math.cos(t0) * L, oy - math.sin(t0) * L), (ox + math.cos(t1) * L, oy - math.sin(t1) * L)], (150, 190, 240), alpha=.22, blur=1.3, add=True)
    # fortress: black metal masses
    K, K2, RIMB, RIMR = (14, 14, 24), (8, 8, 16), (92, 118, 164), (200, 44, 54)
    c.ridge(base=76, amp=8, top=(30, 22, 40), bot=(16, 12, 24), seed=7, tex=.1)
    wall = [(0, 90), (0, 62), (240, 62), (240, 90)]
    d.polygon(wall, fill=K)
    for x in range(0, 240, 10): d.rectangle((x, 58, x + 5, 62), fill=K)
    def tower(x, base, w, h, roof):
        d.rectangle((x - w, base - h, x + w, base), fill=K); d.rectangle((x, base - h, x + w, base), fill=K2)
        d.polygon([(x - w - 3, base - h), (x - w, base - h - roof), (x + w, base - h - roof), (x + w + 3, base - h)], fill=K)
        d.line((x - w, base - h, x - w, base), fill=RIMB); d.line((x - w - 3, base - h, x - w, base - h - roof, x + w, base - h - roof), fill=RIMB)
        for yy in range(int(base - h + 6), int(base - 6), 7): d.line((x - w + 1, yy, x + w - 1, yy), fill=(34, 36, 54))
    tower(120, 72, 20, 52, 12); tower(120, 36, 9, 26, 10)
    d.polygon([(110, 10), (120, -4), (130, 10)], fill=K); d.line((110, 10, 120, -4, 130, 10), fill=RIMB)
    tower(54, 70, 10, 34, 8); tower(186, 70, 10, 34, 8); tower(18, 70, 8, 22, 5); tower(222, 70, 8, 22, 5)
    # windows and alarm lights
    rs = random.Random(5); wl = []
    for x in range(8, 236, 9):
        if abs(x - 120) > 22 or rs.random() < .3:
            y = rs.choice((66, 70, 74)); d.rectangle((x, y, x + 2, y + 1), fill=(255, 90, 60)); wl.append((x + 1, y))
    for y in (34, 44, 54): d.rectangle((118, y, 122, y + 1), fill=(255, 150, 70)); wl.append((120, y))
    c.lights(wl, (255, 70, 50), 6, .45)
    for x, y in [(120, -3), (54, 48), (186, 48), (18, 56), (222, 56)]:
        c.glow(x, y, 16, (255, 40, 50), k=.9); d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(255, 190, 180))
    c.glow(120, 74, 90, (255, 40, 50), k=.28, sx=1.6, sy=.6)
    # gate
    d.polygon([(104, 90), (104, 74), (110, 68), (130, 68), (136, 74), (136, 90)], fill=(6, 6, 12))
    d.rectangle((112, 72, 128, 90), fill=(180, 30, 40)); c.glow(120, 82, 20, (255, 60, 60), k=.7)
    for x in range(112, 129, 4): d.line((x, 72, x, 90), fill=(40, 10, 20))
    c.mist(88, 6, (170, 50, 60), alpha=.5, seed=3)
    c.paint((YY >= 90).astype(np.float32), vgrad(90, 112, (20, 12, 22), (6, 4, 10)))
    # causeway and chains
    d.polygon([(100, 112), (112, 90), (128, 90), (146, 112)], fill=(30, 22, 34)); d.line((112, 90, 100, 112), fill=(150, 50, 60)); d.line((128, 90, 146, 112), fill=(120, 40, 56))
    for x0, x1 in [(54, 120), (120, 186)]:
        pts = catenary((x0, 58), (x1, 40), 14, 22)
        for i in range(0, len(pts), 1): d.ellipse((pts[i][0] - 1.4, pts[i][1] - 1, pts[i][0] + 1.4, pts[i][1] + 1), outline=(120, 130, 160) if i % 2 else (40, 44, 70))
    for x0, x1, sag in [(-10, 40, 36), (200, 250, 40)]:
        pts = catenary((x0, 0), (x1, 8), sag, 28)
        for i in range(len(pts)): d.ellipse((pts[i][0] - 2, pts[i][1] - 1.4, pts[i][0] + 2, pts[i][1] + 1.4), outline=(16, 16, 28) if i % 2 else (60, 64, 92), width=1)
    for px, ph in [(116, 14), (122, 15), (128, 13)]:
        person(d, px, 108, ph, (6, 6, 12), 1, 'stand', rim=(255, 90, 90), lit=1)
    return c.finish(vig=.3)


def _bolt(rs, x, y, ln, spread=7):
    pts = [(x, y)]
    while pts[-1][1] < y + ln: pts.append((pts[-1][0] + rs.uniform(-spread, spread), pts[-1][1] + rs.uniform(5, 9)))
    return pts


def prison():
    c = Canvas([(0, (8, 14, 36)), (.35, (30, 48, 86)), (.62, (86, 120, 160)), (1, (6, 14, 34))], 151)
    d = c.d
    rs = random.Random(11)
    c.clouds(-10, 62, (130, 160, 204), (14, 22, 48), seed=3, cover=.48, cell=(40, 11), alpha=.95, light=(0, -1))
    bolt = _bolt(rs, 160, -2, 74, 8)
    c.glow(160, 26, 70, (170, 200, 255), k=.55)
    c.line(bolt, (190, 220, 255), width=4, alpha=.9, blur=3, add=True)
    d.line(bolt, fill=(255, 255, 255), width=1)
    br = _bolt(rs, bolt[4][0], bolt[4][1], 28, 6); d.line(br, fill=(220, 238, 255), width=1)
    br = _bolt(rs, bolt[7][0], bolt[7][1], 16, 5); d.line(br, fill=(220, 238, 255), width=1)
    # sea, far
    c.paint((YY >= 66).astype(np.float32), vgrad(66, 112, (54, 86, 126), (6, 12, 30)))
    # island and prison towers
    rock = [(40, 80), (50, 70), (70, 66), (100, 62), (150, 64), (180, 68), (206, 78), (214, 86), (200, 88), (40, 88)]
    d.polygon(rock, fill=(16, 22, 40)); d.line(rock[1:7], fill=(100, 140, 190))
    def tower(x, base, w, h, cone, lit=True):
        d.rectangle((x - w, base - h, x + w, base), fill=(18, 26, 48)); d.rectangle((x + w * .2, base - h, x + w, base), fill=(10, 16, 34))
        d.polygon([(x - w - 2, base - h), (x, base - h - cone), (x + w + 2, base - h)], fill=(24, 34, 60)); d.line((x - w - 2, base - h, x, base - h - cone), fill=(130, 170, 220))
        d.line((x - w, base - h, x - w, base), fill=(120, 160, 210))
        for yy in range(int(base - h + 6), int(base - 4), 9):
            d.rectangle((x - 1, yy, x, yy + 2), fill=(210, 232, 255) if lit else (80, 110, 160))
    d.rectangle((60, 60, 190, 72), fill=(16, 24, 44)); d.line((60, 60, 190, 60), fill=(100, 140, 190))
    for x in range(60, 190, 8): d.rectangle((x, 56, x + 4, 60), fill=(16, 24, 44))
    tower(80, 70, 7, 30, 12); tower(160, 70, 9, 40, 16); tower(120, 70, 12, 56, 20); tower(184, 72, 6, 24, 9); tower(60, 72, 6, 22, 8)
    c.lights([(120, 20), (160, 36)], (200, 226, 255), 6, .35)
    d.rectangle((113, 40, 116, 46), fill=(255, 250, 220)); c.lights([(114, 42)], (255, 240, 200), 8, .5)
    # dock + bridge
    d.rectangle((40, 86, 100, 88), fill=(12, 18, 34));
    for x in range(44, 100, 8): d.line((x, 88, x, 94), fill=(12, 18, 34))
    # reflections and storm sea
    reflect(c, 88, 24, (60, 100, 150), .45, 2.0, .6, seed=3)
    c.water(88, (30, 52, 86), (4, 8, 22), seed=5, shim=(190, 220, 255), dark=(4, 8, 22), sun_x=160, spread=.4, dens=.9, alpha=.45) if False else None
    c.paint(smooth(88, 112, YY) * (YY >= 88), vgrad(88, 112, (26, 42, 74), (4, 8, 20)), .8)
    c.water(100, (18, 32, 58), (4, 8, 20), seed=6, shim=(180, 210, 250), dark=(2, 6, 16), sun_x=160, spread=.4, dens=.7, alpha=.5)
    # foreground waves
    for x in range(0, 240, 3):
        y = 108 + math.sin(x / 9) * 2 + math.sin(x / 3.7); d.line((x, y, x + 3, y + 1), fill=(130, 170, 220) if x % 9 == 0 else (14, 24, 46))
    c.mist(62, 5, (150, 190, 230), alpha=.35, seed=5)
    # a small boat in the foreground
    sx, sy = 40, 104
    d.polygon([(sx - 12, sy - 2), (sx + 12, sy - 2), (sx + 8, sy + 3), (sx - 8, sy + 3)], fill=(8, 12, 26)); d.line((sx - 12, sy - 2, sx + 12, sy - 2), fill=(120, 160, 210))
    person(d, sx, sy - 2, 10, (8, 12, 26), 1, 'stand', rim=(190, 220, 255), lit=1)
    # rain
    for _ in range(80):
        x = rs.uniform(0, 250); y = rs.uniform(0, 110); d.line((x, y, x - 2, y + 6), fill=(70, 100, 150))
    return c.finish(vig=.28)
