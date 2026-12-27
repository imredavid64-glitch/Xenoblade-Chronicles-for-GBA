"""Stills 6-10: makna, melia, satorl, eryth, alcamoth."""
from env_stills_kit import *


def _trunk(c, x, w, col, hi, dark, lit=1, sway=2.0, top=-4, bark=True):
    pts_l, pts_r = [], []
    for y in range(top, H + 4, 4):
        cx = x + math.sin(y / 26 + x) * sway
        ww = w * (1 + (max(0, y - 70) / 42) ** 2 * .9)
        pts_l.append((cx - ww, y)); pts_r.append((cx + ww, y))
    c.d.polygon(pts_l + pts_r[::-1], fill=col)
    if bark:
        rs = random.Random(int(x * 7))
        for _ in range(int(w)):
            i = rs.randrange(len(pts_l)); fx = rs.uniform(.1, .9)
            xx = pts_l[i][0] + (pts_r[i][0] - pts_l[i][0]) * fx
            c.d.line((xx, pts_l[i][1], xx + rs.uniform(-1, 1), pts_l[i][1] + rs.randint(8, 22)), fill=dark)
    side = pts_r if lit > 0 else pts_l
    c.d.line(side[:], fill=hi, width=1)


def makna():
    c = Canvas([(0, (8, 46, 46)), (.3, (28, 104, 88)), (.7, (64, 140, 92)), (1, (10, 38, 38))], 61)
    c.glow(160, -6, 90, (232, 255, 200), k=1.0, sx=1.4, sy=.9)
    c.glow(160, 20, 60, (200, 250, 190), k=.4, sx=1.5)
    d = c.d
    # three depth layers of trunks separated by luminous fog
    for x, w in [(20, 3), (58, 2.5), (96, 3.5), (130, 3), (176, 3), (214, 3.5)]:
        _trunk(c, x, w, (40, 110, 94), (120, 190, 140), (32, 92, 80), sway=1.5, bark=False)
    c.mist(60, 30, (160, 230, 190), alpha=.5, seed=3, cell=(60, 18))
    for x, w in [(4, 6), (76, 5.5), (112, 5), (150, 6), (196, 5.5), (236, 6)]:
        _trunk(c, x, w, (20, 76, 66), (110, 190, 130), (14, 58, 52), sway=2)
    c.mist(70, 26, (130, 210, 170), alpha=.4, seed=5, cell=(50, 16))
    # canopy
    c.clouds(-24, 34, (176, 238, 124), (6, 48, 44), seed=9, cover=.42, cell=(16, 11), sharp=.1, light=(1, -1), amt=5)
    c.clouds(-24, 22, (120, 214, 110), (4, 36, 36), seed=19, cover=.5, cell=(10, 8), sharp=.1, light=(1, -1), amt=5, alpha=.9)
    for x, w in [(-6, 11), (70, 7), (168, 9), (250, 12)]:
        _trunk(c, x, w, (8, 34, 34), (70, 150, 110), (4, 24, 26), sway=1.5, lit=1 if x < 100 else -1)
    # god rays + vines
    c.rays(160, -8, 62, 118, 16, (236, 255, 196), alpha=.26, length=170, seed=2, wid=(1.5, 5))
    rs = random.Random(3)
    for vx in range(6, 240, 14):
        vx += rs.randint(-4, 4); ln = rs.randint(12, 44)
        pts = bez((vx, 4), (vx + rs.randint(-4, 4), 4 + ln * .4), (vx + rs.randint(-6, 6), 4 + ln * .7), (vx + rs.randint(-3, 3), 4 + ln), 10)
        d.line(pts, fill=(6, 40, 38), width=1)
        for i in (4, 6, 8, 10): d.ellipse((pts[i][0] - 1.5, pts[i][1] - 1, pts[i][0] + 1.5, pts[i][1] + 1), fill=(50, 128, 80))
    # forest floor
    c.paint(smooth(80, 96, YY) * (YY >= 80), vgrad(80, 112, (30, 86, 62), (8, 30, 30)))
    for gx, gy, gr in [(120, 98, 40), (160, 94, 30), (70, 100, 24)]:
        c.glow(gx, gy, gr, (220, 255, 170), k=.35, sy=.2)
    c.line(bez((100, 112), (112, 100), (126, 94), (150, 88)), (176, 214, 140), width=6, alpha=.35, blur=1)
    c.grass(86, 112, None, 160, seed=4, hmax=8, cols=[(18, 66, 50), (40, 120, 80), (110, 190, 120), (8, 40, 38)])
    for fx in (30, 60, 190, 220):
        for k in range(5):
            d.arc((fx - 10 + k * 3, 94 - k * 2, fx + 10 + k * 3, 112 - k * 2), 200, 300, fill=(24, 100, 70))
    c.mist(100, 8, (140, 220, 180), alpha=.35, seed=8)
    # tiny travellers on the path
    for px, py, ph in [(116, 100, 11), (124, 98, 12), (131, 96, 10)]:
        person(d, px, py, ph, (10, 34, 34), 1, 'walk', rim=(210, 250, 170), lit=1)
    d.line(bez((126, 85), (127, 82), (126, 80), (126, 78)), fill=(255, 235, 150))
    c.motes(50, (10, 10, 230, 108), seed=7, cols=((220, 255, 180), (150, 250, 230), (255, 240, 170)), r=(1.5, 3.2), k=(.3, .8))
    return c.finish(vig=.28)


def melia():
    c = Canvas([(0, (14, 60, 54)), (.4, (60, 130, 100)), (.75, (150, 205, 140)), (1, (30, 80, 62))], 71)
    d = c.d; cx = 120
    # blurred forest behind her
    for x, w, k in [(12, 5, .55), (46, 4, .5), (84, 6, .6), (160, 6, .6), (196, 4, .5), (228, 6, .55)]:
        c.rect((x - w, 0, x + w, 112), (10, 50, 44), alpha=k, blur=2.5)
    c.glow(150, 10, 100, (240, 255, 200), k=.8, sx=1.5, sy=.9)
    c.rays(150, -10, 60, 130, 12, (240, 255, 200), alpha=.22, length=160, seed=3, wid=(3, 9), blur=2)
    rs = random.Random(5)
    a = c.arr()
    for _ in range(26):
        stamp(a, rs.uniform(0, 240), rs.uniform(0, 100), rs.uniform(5, 13), (170, 240, 170), rs.uniform(.12, .3))
    c.put(a)
    c.glow(cx, 54, 56, (190, 255, 210), k=.55, sx=1.1)
    # wings
    for sg in (-1, 1):
        for i in range(7):
            ang = math.radians(-70 + i * 11); ln = 46 - i * 2.5
            bx, by = cx + sg * 6, 44
            tx, ty = bx + sg * math.cos(ang) * ln, by + math.sin(ang) * ln
            nx, ny = -math.sin(ang) * 3.2, math.cos(ang) * 3.2
            c.poly([(bx, by), (tx + nx, ty + ny * sg), (tx, ty), (tx - nx, ty - ny * sg)], (226, 252, 232), alpha=.5)
            c.line([(bx, by), (tx, ty)], (255, 255, 240), width=1, alpha=.55)
    # hair (back)
    hair_back = [(cx - 9, 16), (cx - 16, 28), (cx - 19, 52), (cx - 18, 78), (cx - 22, 96), (cx - 13, 103), (cx - 7, 86), (cx + 6, 86),
                 (cx + 12, 104), (cx + 22, 96), (cx + 18, 74), (cx + 18, 50), (cx + 15, 28), (cx + 9, 16)]
    d.polygon(hair_back, fill=(226, 176, 76))
    d.polygon([(cx + 6, 20), (cx + 15, 30), (cx + 18, 52), (cx + 18, 74), (cx + 22, 96), (cx + 12, 104), (cx + 6, 86), (cx + 8, 50)], fill=(190, 138, 56))
    for k in range(6):
        d.line(bez((cx - 12 + k * 1.2, 30), (cx - 16 + k, 50), (cx - 15 + k * 2, 76), (cx - 18 + k * 2.5, 98)), fill=(250, 214, 120), width=1)
    # dress: fitted bodice, nipped waist, bell skirt with flowing hem
    def side(sg, pts_x):
        return [(cx + sg * x, y) for x, y in pts_x]
    left = bez((cx - 5, 56), (cx - 8, 74), (cx - 22, 94), (cx - 36, 112), 14)
    right = bez((cx + 5, 56), (cx + 8, 74), (cx + 22, 94), (cx + 36, 112), 14)
    d.polygon(left + right[::-1], fill=(184, 232, 200))
    d.polygon([(cx - 5, 56), (cx - 1, 56)] + [(cx - 2 - (cx - p[0]) * .5, p[1]) for p in left[1:]][::1][::-1] + [], fill=(184, 232, 200)) if False else None
    d.polygon(left + [(cx - 8, 112), (cx - 3, 80)][::-1] if False else left + [(cx - 10, 112), (cx - 3, 76)], fill=(132, 190, 164))
    d.polygon([(cx + 2, 58)] + right[1:] + [(cx + 8, 112), (cx + 5, 80)], fill=(224, 252, 232))
    for k, fx in enumerate((-26, -16, -7, 3, 13, 25)):
        d.line(bez((cx + fx * .15, 62), (cx + fx * .5, 80), (cx + fx * .85, 96), (cx + fx * 1.3, 112)), fill=(118, 176, 150) if k < 3 else (246, 255, 244), width=1)
    # hem trim, sash and bodice
    d.line(bez((cx - 36, 111), (cx - 18, 108), (cx + 18, 109), (cx + 36, 111)), fill=(250, 222, 120), width=1)
    d.polygon([(cx - 7, 39), (cx + 7, 39), (cx + 5, 56), (cx - 5, 56)], fill=(214, 246, 222))
    d.polygon([(cx - 1, 39), (cx + 7, 39), (cx + 5, 56), (cx + 1, 56)], fill=(240, 255, 244))
    d.polygon([(cx - 5, 52), (cx + 5, 52), (cx + 6, 57), (cx - 6, 57)], fill=(250, 222, 120))
    d.polygon([(cx - 6, 57), (cx - 12, 70), (cx - 8, 71), (cx - 3, 58)], fill=(250, 222, 120))  # sash tail
    d.line((cx - 7, 39, cx, 46, cx + 7, 39), fill=(250, 222, 120), width=1)
    for sg in (-1, 1):  # long sleeves
        d.polygon([(cx + sg * 6, 38), (cx + sg * 9, 40), (cx + sg * 14, 64), (cx + sg * 20, 80), (cx + sg * 12, 76), (cx + sg * 6, 60)], fill=(236, 252, 238))
        d.line((cx + sg * 9, 40, cx + sg * 20, 80), fill=(250, 222, 120))
    # ether orb in cupped hands
    c.glow(cx + 2, 60, 22, (200, 255, 210), k=.8)
    d.ellipse((cx - 2, 57, cx + 6, 65), fill=(240, 255, 240))
    d.ellipse((cx - 4, 62, cx + 8, 67), fill=(252, 226, 208))
    # neck / head
    d.polygon([(cx - 2, 33), (cx + 2, 33), (cx + 2, 39), (cx - 2, 39)], fill=(244, 214, 194))
    d.ellipse((cx - 6, 18, cx + 6, 35), fill=(252, 228, 208))
    d.pieslice((cx - 6, 18, cx + 6, 35), 100, 260, fill=(238, 206, 188))
    d.polygon([(cx - 7, 21), (cx - 1, 17), (cx + 7, 21), (cx + 8, 28), (cx + 5, 24), (cx + 1, 21), (cx - 3, 25), (cx - 6, 30)], fill=(236, 188, 84))
    d.line((cx - 5, 21, cx - 3, 19, cx, 18, cx + 3, 19, cx + 5, 21), fill=(255, 238, 150))
    d.ellipse((cx - .8, 17, cx + .8, 19), fill=(60, 200, 150))
    d.line((cx - 4, 28, cx - 2, 28), fill=(40, 110, 96)); d.line((cx + 2, 28, cx + 4, 28), fill=(40, 110, 96))
    d.point((cx, 31), fill=(220, 130, 130)); d.point((cx + 1, 31), fill=(220, 130, 130))
    for sg in (-1, 1):  # winged ears
        d.polygon([(cx + sg * 6, 26), (cx + sg * 16, 20), (cx + sg * 14, 25), (cx + sg * 18, 24), (cx + sg * 8, 29)], fill=(255, 244, 200))
    # hair front
    d.polygon([(cx - 8, 22), (cx - 11, 40), (cx - 15, 60), (cx - 11, 58), (cx - 8, 40), (cx - 6, 30)], fill=(244, 198, 92))
    d.polygon([(cx + 8, 22), (cx + 11, 40), (cx + 14, 62), (cx + 10, 58), (cx + 8, 40), (cx + 6, 30)], fill=(244, 198, 92))
    d.line((cx + 8, 24, cx + 13, 58), fill=(255, 238, 160))
    # foreground leaves + motes
    for x, y, w, h, col in [(0, 100, 40, 18, (8, 40, 36)), (30, 112, 40, 10, (10, 50, 40)), (230, 98, 40, 20, (8, 40, 36)), (200, 114, 50, 12, (10, 50, 40)),
                            (0, 0, 24, 14, (6, 36, 34)), (226, 0, 30, 18, (6, 36, 34))]:
        c.ell((x - w, y - h, x + w, y + h), col, alpha=.95, blur=1.2)
    c.motes(46, (30, 6, 214, 108), seed=9, cols=((220, 255, 200), (255, 240, 170), (160, 255, 220)), r=(1.8, 4.5), k=(.4, 1.0))
    return c.finish(vig=.25)


def satorl():
    c = Canvas([(0, (84, 76, 140)), (.35, (140, 140, 190)), (.6, (190, 214, 220)), (.64, (176, 206, 214)), (1, (80, 120, 140))], 81)
    d = c.d
    c.glow(176, 40, 64, (255, 250, 230), k=.9)
    c.ell((168, 32, 184, 48), (255, 252, 236), alpha=.9)
    c.clouds(6, 50, (214, 214, 240), (110, 100, 170), seed=4, cover=.52, cell=(50, 8), alpha=.5, light=(0, 1))
    c.ridge(base=66, amp=10, top=(120, 120, 170), bot=(176, 196, 214), seed=11, alpha=.9, tex=.05)
    c.mist(62, 8, (200, 220, 230), alpha=.7, seed=2)
    # far dead trees
    for x, h, s in [(18, 36, 1), (60, 30, 2), (96, 40, 3), (150, 34, 4), (206, 38, 5), (232, 30, 6)]:
        c.dead(x, 68, h, (110, 112, 162), seed=s, width=1, depth=4)
    c.mist(66, 7, (200, 222, 232), alpha=.65, seed=5)
    c.ridge(base=70, amp=3, top=(80, 92, 130), bot=(110, 140, 160), seed=12, tex=0)
    for x, h, s in [(34, 62, 11), (124, 70, 12), (188, 58, 13), (-2, 64, 14)]:
        c.dead(x, 72, h, (44, 50, 84), seed=s, width=2, depth=5)
    c.mist(70, 6, (190, 214, 228), alpha=.45, seed=6)
    reflect(c, 72, 38, (120, 150, 190), .35, 1.8, .7, seed=3)
    # shore tufts and foreground reeds
    rs0 = random.Random(21)
    x = 0
    while x < 240:
        w = rs0.randint(8, 22); h = rs0.choice([1, 2, 3])
        d.polygon([(x, 73), (x + w * .3, 72 - h), (x + w * .7, 72 - h * .6), (x + w, 73)], fill=(52, 62, 100))
        x += w + rs0.randint(0, 10)
    # will-o-wisps
    rs = random.Random(9); a = c.arr()
    wisps = [(70, 58, (110, 250, 240)), (104, 66, (200, 140, 255)), (150, 54, (110, 250, 240)), (206, 62, (200, 140, 255)), (40, 64, (200, 140, 255)), (128, 76, (110, 250, 240))]
    for x, y, col in wisps:
        stamp(a, x, y, 12, col, .8)
        if y < 72: stamp(a, x, 72 + (72 - y), 9, col, .35, 1.5)  # mirrored in the water
    c.put(a)
    for x, y, col in wisps:
        d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(255, 255, 255)); d.point((x, y - 3), fill=col)
    c.mist(88, 12, (150, 190, 210), alpha=.4, seed=8)
    for x, h, k in [(8, 34, 1), (24, 26, 2), (212, 32, 3), (228, 38, 4), (236, 24, 5), (200, 24, 6), (60, 18, 7), (180, 16, 8)]:
        for j in range(5):
            xx = x + j * 2 - 4; hh = h * rs.uniform(.6, 1)
            d.line(bez((xx, 114), (xx + rs.uniform(-3, 3), 114 - hh * .5), (xx + rs.uniform(-4, 4), 114 - hh * .8), (xx + rs.uniform(-5, 5), 114 - hh)), fill=(22, 30, 58), width=1)
    # mossy boulders in the shallows, rim-lit by the pale sun
    for bx, by, bw, bh in [(104, 108, 22, 12), (130, 110, 14, 8), (88, 111, 10, 6)]:
        d.ellipse((bx - bw, by - bh, bx + bw, by + bh), fill=(36, 44, 76))
        d.pieslice((bx - bw, by - bh, bx + bw, by + bh), 200, 330, fill=(110, 150, 180))
        d.pieslice((bx - bw + 1, by - bh + 2, bx + bw - 1, by + bh), 200, 330, fill=(36, 44, 76))
        d.ellipse((bx - bw * .5, by - bh * .9, bx + bw * .3, by - bh * .3), fill=(48, 80, 90))
    c.motes(30, (0, 40, 240, 108), seed=3, cols=((180, 250, 255), (210, 170, 255)), r=(1.5, 3), k=(.2, .5))
    return c.finish(vig=.28)


def eryth():
    c = Canvas([(0, (84, 168, 238)), (.35, (150, 212, 246)), (.52, (238, 250, 252)), (.54, (248, 252, 250)), (1, (10, 52, 100))], 91)
    d = c.d
    c.glow(52, 30, 90, (255, 252, 220), k=.9, sx=1.2)
    c.ell((44, 22, 60, 38), (255, 255, 240))
    c.clouds(6, 54, (255, 255, 255), (150, 190, 232), seed=6, cover=.52, cell=(46, 9), alpha=.9, light=(-1, -1))
    c.clouds(30, 60, (255, 255, 255), (170, 205, 236), seed=16, cover=.55, cell=(60, 7), alpha=.7, light=(-1, -1))
    c.water(60, (40, 140, 190), (8, 48, 98), seed=1, shim=(255, 252, 230), dark=(6, 40, 86), sun_x=52, spread=.45, dens=1.1, alpha=.85)
    c.mist(60, 3, (236, 250, 255), alpha=.8, seed=3)
    # the leviathan
    neck = bez((172, 74), (186, 44), (150, -2), (108, 24), 28)
    c.poly(tube(neck, 44, 11), (22, 44, 86), alpha=1)
    c.poly(tube(bez((168, 74), (176, 54), (160, 20), (128, 12), 24), 10, 2), (46, 80, 124), alpha=.6)
    c.ell((136, 56, 212, 86), (18, 38, 76), blur=1.6)
    c.ell((150, 58, 204, 78), (34, 62, 104), alpha=.5, blur=2)
    # head and jaw
    hx, hy = neck[-1]
    d.polygon([(hx + 6, hy - 10), (hx - 14, hy - 4), (hx - 26, hy + 8), (hx - 14, hy + 8), (hx - 2, hy + 6), (hx + 10, hy + 4)], fill=(20, 40, 80))
    d.polygon([(hx - 8, hy + 5), (hx - 22, hy + 14), (hx - 6, hy + 14), (hx + 8, hy + 6)], fill=(14, 30, 64))
    for i in range(5): d.line((hx - 24 + i * 4, hy + 8, hx - 23 + i * 4, hy + 12), fill=(236, 246, 255))
    for i in range(4): d.polygon([(hx + 8 + i * 5, hy - 10 + i * 2), (hx + 17 + i * 6, hy - 19 + i * 3), (hx + 14 + i * 5, hy - 8 + i * 2)], fill=(34, 62, 104))
    c.glow(hx - 4, hy - 1, 8, (255, 200, 90), k=.9); d.ellipse((hx - 6, hy - 3, hx - 2, hy), fill=(255, 236, 140))
    # spines along the neck and rim light
    for i in range(3, 26, 3):
        px, py = neck[i]; d.polygon([(px + 4, py - 2), (px + 12, py - 8), (px + 7, py + 2)], fill=(30, 58, 98))
    d.line([(p[0] - 3, p[1] - 3) for p in neck[2:25]], fill=(150, 200, 232), width=1)
    # water streaming off the body and foam
    for k in range(26):
        x = 150 + k * 2.6 + random.Random(k).uniform(-2, 2); y0 = 40 + random.Random(k + 40).uniform(0, 24)
        d.line((x, y0, x - .5, 62), fill=(200, 230, 248))
    c.mist(64, 4, (250, 255, 255), alpha=.9, seed=4, cell=(14, 5))
    a = c.arr(); rs = random.Random(5)
    for _ in range(60):
        stamp(a, rs.gauss(170, 28), rs.uniform(44, 66), rs.uniform(1.2, 3), (255, 255, 255), .8)
    c.put(a)
    # foam: broken crests round the base, plus spray fans on either side
    rf = random.Random(12)
    for k in range(46):
        t = k / 45.0; fx = 132 + t * 84
        fy = 69 + math.sin(t * 3.14) * 3 + rf.uniform(-1.5, 1.5); fw = rf.uniform(3, 8)
        d.ellipse((fx - fw, fy - 1.2, fx + fw, fy + 1.5), fill=(250, 254, 255) if k % 3 else (200, 232, 248))
    a = c.arr()
    for k in range(70):
        sg = rf.choice((-1, 1)); bx = 174 + sg * rf.uniform(30, 46)
        stamp(a, bx + sg * rf.uniform(0, 14), 66 - rf.uniform(0, 16) ** 1.0, rf.uniform(.9, 1.8), (255, 255, 255), .8)
    c.put(a)
    c.mist(70, 3, (255, 255, 255), alpha=.6, seed=9, cell=(10, 3))
    c.water(78, (24, 100, 160), (6, 38, 82), seed=6, shim=(220, 245, 255), dark=(4, 30, 72), sun_x=52, spread=.5, dens=.9, alpha=.55)
    # tiny ship for scale
    sx, sy = 54, 100
    d.polygon([(sx - 12, sy - 2), (sx + 12, sy - 2), (sx + 8, sy + 3), (sx - 8, sy + 3)], fill=(40, 26, 30))
    d.line((sx, sy - 2, sx, sy - 24), fill=(60, 40, 36), width=1)
    d.polygon([(sx + 1, sy - 22), (sx + 12, sy - 6), (sx + 1, sy - 6)], fill=(250, 244, 226)); d.polygon([(sx - 1, sy - 20), (sx - 9, sy - 6), (sx - 1, sy - 6)], fill=(214, 224, 238))
    d.line((sx - 12, sy - 2, sx + 12, sy - 2), fill=(250, 200, 120))
    return c.finish(vig=.2)


def _gold_tower(c, x, base, w, h, roof=1.0, lit=1):
    d = c.d
    d.rectangle((x - w, base - h, x + w, base), fill=(238, 242, 248))
    d.rectangle((x + (0 if lit > 0 else -w), base - h, x + (w if lit > 0 else 0), base), fill=(168, 190, 226))
    d.rectangle((x - w, base - h, x + w, base - h + 1), fill=(250, 214, 110)); d.rectangle((x - w, base - h * .45, x + w, base - h * .45 + 1), fill=(250, 214, 110))
    d.polygon([(x - w - 1, base - h), (x, base - h - h * .55 * roof), (x + w + 1, base - h)], fill=(252, 216, 104))
    d.polygon([(x, base - h - h * .55 * roof), (x + w + 1, base - h), (x + 1, base - h)], fill=(214, 164, 70))
    d.point((x, base - h - h * .55 * roof - 1), fill=(255, 255, 230))
    for i in range(int(h // 9)):
        wy = base - h + 5 + i * 9
        if wy < base - 3: d.rectangle((x - 1, wy, x, wy + 3), fill=(90, 120, 190))


def alcamoth():
    c = Canvas([(0, (84, 160, 236)), (.4, (160, 214, 248)), (.7, (252, 244, 220)), (1, (210, 228, 246))], 101)
    d = c.d
    c.glow(190, 20, 90, (255, 252, 220), k=.9)
    c.rays(190, 14, 90, 190, 14, (255, 250, 220), alpha=.2, length=150, seed=7)
    c.clouds(6, 40, (255, 255, 255), (170, 206, 240), seed=3, cover=.55, cell=(50, 8), alpha=.75, light=(1, -1))
    # far hazy spires
    for x, h in [(24, 30), (50, 40), (186, 34), (214, 42), (232, 28)]:
        spire(d, x, 76, 5, h, (186, 210, 238), hi=(240, 248, 255), cap=(255, 230, 150))
    c.mist(72, 8, (240, 250, 255), alpha=.6, seed=2)
    # island rock hanging beneath the city
    rock = [(14, 76), (226, 76), (214, 88), (190, 98), (160, 104), (140, 112), (110, 112), (96, 102), (60, 94), (30, 86)]
    d.polygon(rock, fill=(120, 132, 164))
    d.polygon([(130, 76), (226, 76), (214, 88), (190, 98), (160, 104), (140, 112), (122, 112), (128, 94)], fill=(86, 100, 140))
    d.line([(14, 76), (30, 86), (60, 94), (96, 102), (110, 112)], fill=(220, 232, 246))
    # city: terraced buildings, domes and gold-capped towers
    d.rectangle((14, 66, 226, 77), fill=(222, 232, 244)); d.rectangle((14, 76, 226, 77), fill=(250, 214, 110))
    for x, h, w in [(30, 14, 4), (46, 20, 4), (62, 12, 3)]: _gold_tower(c, x, 70, w, h, lit=1)
    for x, h, w in [(188, 20, 4), (204, 14, 4), (218, 18, 3)]: _gold_tower(c, x, 70, w, h, lit=1)
    # colonnade arcs
    for x in range(72, 170, 12):
        d.rectangle((x, 56, x + 2, 70), fill=(244, 248, 252)); d.line((x + 2, 56, x + 2, 70), fill=(170, 192, 226))
        d.arc((x, 52, x + 12, 62), 180, 360, fill=(250, 214, 110))
    d.rectangle((70, 54, 170, 56), fill=(250, 214, 110))
    # central great spires and dome
    d.pieslice((92, 36, 148, 76), 180, 360, fill=(240, 246, 252))
    d.pieslice((92, 36, 148, 76), 270, 360, fill=(255, 255, 255)); d.pieslice((92, 36, 148, 76), 180, 235, fill=(176, 198, 230))
    d.arc((92, 36, 148, 76), 180, 360, fill=(250, 214, 110))
    d.rectangle((92, 55, 148, 70), fill=(236, 242, 250)); d.rectangle((92, 55, 148, 56), fill=(250, 214, 110))
    for x in range(98, 146, 8): d.rectangle((x, 58, x + 2, 66), fill=(92, 124, 196))
    _gold_tower(c, 120, 40, 5, 34, 1.6)
    _gold_tower(c, 98, 52, 3, 26, 1.3); _gold_tower(c, 142, 52, 3, 26, 1.3)
    _gold_tower(c, 82, 56, 3, 14); _gold_tower(c, 158, 56, 3, 14)
    d.ellipse((115, 36, 125, 42), fill=(252, 216, 104))
    c.glow(120, 8, 22, (255, 240, 170), k=.7)
    for x in (30, 46, 62, 188, 204, 218):
        c.lights([(x, 62)], (255, 230, 160), 7, .3)
    # waterfalls pouring off the island rim
    for x0 in (36, 72, 168, 204):
        yy = 77 if x0 < 100 else 80
        for k in range(3):
            d.line((x0 + k, yy, x0 + k + (k - 1) * .5, 112), fill=(236, 248, 255) if k == 1 else (190, 220, 244))
    c.mist(100, 7, (255, 255, 255), alpha=.8, seed=3, cell=(30, 8))
    c.clouds(88, 114, (255, 255, 255), (170, 200, 238), seed=8, cover=.4, cell=(40, 8), alpha=.95, light=(1, -1))
    for bx, by in [(70, 24), (78, 28), (84, 22)]:
        d.line((bx - 2, by + 1, bx, by, bx + 2, by + 1), fill=(120, 140, 190))
    return c.finish(vig=.12)
