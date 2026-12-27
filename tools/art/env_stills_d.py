"""Stills 16-21: core, memory, egil, zanza, fiora, h2h."""
from env_stills_kit import *


def core():
    c = Canvas([(0, (20, 6, 30)), (.5, (80, 16, 60)), (1, (20, 8, 20))], 161)
    d = c.d
    rs = random.Random(3)
    cx, cy = 120, 52
    # radial chamber walls: dark machinery receding to the reactor
    c.glow(cx, cy, 120, (255, 90, 60), k=.9, sx=1.4, sy=1.0)
    for i in range(14):
        a = math.radians(i * 360 / 14 + 7)
        d.polygon([(cx + math.cos(a - .09) * 40, cy + math.sin(a - .09) * 30), (cx + math.cos(a + .09) * 40, cy + math.sin(a + .09) * 30),
                   (cx + math.cos(a + .14) * 220, cy + math.sin(a + .14) * 160), (cx + math.cos(a - .14) * 220, cy + math.sin(a - .14) * 160)], fill=(34, 16, 40))
    # concentric rings in perspective (ellipses) alternating orange / magenta
    rings = [(26, (255, 224, 140)), (36, (255, 150, 60)), (50, (255, 70, 120)), (68, (255, 150, 60)), (90, (200, 50, 150)), (118, (255, 120, 60)), (150, (150, 40, 130))]
    for r, col in rings[::-1]:
        c.ring(cx, cy, r * 1.25, col, width=2.2, alpha=.9, sy=.72) if False else None
    for r, col in rings[::-1]:
        bx0, by0, bx1, by1 = cx - r * 1.3, cy - r * .85, cx + r * 1.3, cy + r * .85
        d.ellipse((bx0, by0, bx1, by1), outline=col, width=3 if r > 40 else 2)
        d.ellipse((bx0 + 3, by0 + 2, bx1 - 3, by1 - 2), outline=shade(col, .35), width=1)
        for k in range(0, 360, 20 if r < 70 else 12):
            a = math.radians(k + r)
            x, y = cx + math.cos(a) * r * 1.3, cy + math.sin(a) * r * .85
            d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(255, 235, 180))
    c.glow(cx, cy, 70, (255, 120, 70), k=.7, sx=1.25, sy=.9)
    # reactor sphere
    c.glow(cx, cy, 30, (255, 230, 170), k=1.0)
    d.ellipse((cx - 17, cy - 17, cx + 17, cy + 17), fill=(255, 150, 80))
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(255, 196, 110))
    d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(255, 238, 190))
    c.paint(np.clip(1 - np.hypot(XX - cx + 4, YY - cy + 4) / 10, 0, 1), (255, 255, 240), .9)
    # energy arcs
    for _ in range(7):
        a0 = rs.uniform(0, 6.28); pts = [(cx + math.cos(a0) * 17, cy + math.sin(a0) * 17)]
        for i in range(8):
            pts.append((pts[-1][0] + math.cos(a0 + rs.uniform(-.7, .7)) * 8, pts[-1][1] + math.sin(a0 + rs.uniform(-.7, .7)) * 7))
        d.line(pts, fill=(255, 250, 210), width=1)
    # conduits: thick tubes coming from corners toward the rings
    for sx_, sy_ in [(0, 0), (240, 0), (0, 112), (240, 112)]:
        mid = (sx_ + (cx - sx_) * .5, sy_ + (cy - sy_) * .35)
        pts = bez((sx_, sy_), mid, (cx + (sx_ - cx) * .3, cy + (sy_ - cy) * .1), (cx + (sx_ - cx) * .45, cy + (sy_ - cy) * .45), 20)
        d.polygon(tube(pts, 9, 4), fill=(30, 12, 34)); d.line(pts, fill=(255, 100, 140), width=1)
        for p in pts[::3]: d.rectangle((p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1), fill=(255, 190, 110))
    # catwalk across the foreground
    d.polygon([(0, 94), (240, 94), (240, 112), (0, 112)], fill=(14, 6, 18)); d.line((0, 94, 240, 94), fill=(255, 130, 90))
    for x in range(0, 240, 12): d.line((x, 94, x - 3, 112), fill=(60, 24, 50))
    d.line((0, 86, 240, 86), fill=(180, 70, 100))
    for x in range(4, 240, 24): d.line((x, 86, x, 94), fill=(180, 70, 100))
    c.paint(smooth(94, 112, YY) * (YY > 90), (255, 90, 70), .12, add=True)
    for px, ph in [(108, 16), (118, 17), (126, 15)]:
        person(d, px, 96, ph, (10, 4, 14), 1, 'stand', rim=(255, 150, 100), lit=1)
    c.motes(30, (0, 0, 240, 100), seed=4, cols=((255, 190, 120), (255, 110, 170)), r=(1, 2), k=(.3, .7))
    return c.finish(vig=.3)


def memory():
    c = Canvas([(0, (30, 24, 80)), (.5, (96, 80, 168)), (1, (170, 190, 236))], 171)
    d = c.d
    c.stars(110, 0, 100, seed=5, minb=.3)
    c.clouds(10, 100, (190, 170, 240), (60, 50, 130), seed=6, cover=.38, cell=(50, 18), alpha=.55, light=(0, -1))
    rs = random.Random(7)
    # floating islands of varied scale
    def island(x, y, w, h, tint, trees=True):
        top = [(x - w, y), (x - w * .6, y - 1.5), (x, y - 2), (x + w * .6, y - 1), (x + w, y)]
        bot = [(x + w, y), (x + w * .6, y + h * .5), (x + w * .2, y + h * .75), (x, y + h), (x - w * .2, y + h * .7), (x - w * .55, y + h * .45), (x - w, y)]
        d.polygon(top + bot[1:], fill=shade(tint, .45));
        d.polygon([(x - w, y), (x, y - 2), (x + w, y), (x + w * .6, y + 2), (x - w * .6, y + 2)], fill=(120, 190, 160))
        d.line([(x - w, y), (x - w * .6, y - 1.5), (x, y - 2), (x + w * .6, y - 1), (x + w, y)], fill=(210, 250, 230))
        d.polygon([(x, y + 1), (x + w, y), (x + w * .6, y + h * .5), (x + w * .2, y + h * .75), (x, y + h)], fill=shade(tint, .3))
        if trees:
            for tx in (-.5, -.1, .4):
                d.ellipse((x + tx * w - 2, y - 6, x + tx * w + 2, y - 1), fill=(90, 170, 150))
        c.glow(x, y + h * .5, w * 1.4, (200, 190, 255), k=.18, add=True)
    for x, y, w, h, t in [(34, 74, 22, 14, (150, 140, 200)), (200, 40, 17, 11, (150, 140, 210)), (186, 82, 10, 7, (170, 160, 220)),
                          (58, 24, 8, 6, (170, 160, 220)), (24, 100, 7, 5, (170, 170, 230)), (226, 100, 8, 5, (170, 170, 230))]:
        island(x, y, w, h, t)
    # fragments (broken shards)
    for _ in range(36):
        x, y = rs.uniform(0, 240), rs.uniform(0, 112)
        if math.hypot(x - 120, y - 56) < 30: continue
        s = rs.uniform(1.2, 3.4); a = rs.uniform(0, 6.28)
        d.polygon([(x + math.cos(a) * s * 1.6, y + math.sin(a) * s), (x + math.cos(a + 2.2) * s, y + math.sin(a + 2.2) * s), (x + math.cos(a + 4.1) * s, y + math.sin(a + 4.1) * s)],
                  fill=rs.choice([(190, 210, 255), (230, 200, 255), (150, 230, 240)]))
    # the memory sphere: halo, rings, shaft
    cx, cy = 120, 52
    c.glow(cx, cy, 80, (200, 200, 255), k=.55, sx=1.3)
    c.rays(cx, cy, 0, 360, 22, (220, 220, 255), alpha=.22, length=90, seed=3, wid=(1, 4))
    for r in (36, 28):
        d.ellipse((cx - r * 1.5, cy - r * .3, cx + r * 1.5, cy + r * .3), outline=(190, 210, 255) if r > 30 else (150, 240, 240))
    c.glow(cx, cy, 24, (240, 240, 255), k=1.0)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(150, 170, 240))
    d.ellipse((cx - 13, cy - 13, cx + 11, cy + 11), fill=(190, 210, 250))
    d.ellipse((cx - 11, cy - 11, cx + 7, cy + 7), fill=(225, 240, 255))
    c.paint(np.clip(1 - np.hypot(XX - cx + 5, YY - cy + 5) / 6, 0, 1), (255, 255, 255), 1.0)
    for r, col in [(20, (150, 240, 240)), (24, (230, 200, 255))]:
        c.ring(cx, cy, r, col, width=1, alpha=.7) if False else d.arc((cx - r, cy - r, cx + r, cy + r), 200, 320, fill=col)
    # memory streams: ribbons curling around the sphere
    for k, col in enumerate([(160, 240, 240), (230, 190, 255), (255, 240, 200)]):
        pts = bez((20 + k * 40, 100 - k * 8), (90, 90 - k * 18), (70 + k * 20, 40 + k * 10), (cx, cy), 28)
        c.line(pts, col, width=2, alpha=.45, blur=1.5, add=True); d.line(pts, fill=shade(col, 1.0), width=1)
        pts = bez((220 - k * 40, 100 - k * 5), (150, 92 - k * 16), (170 - k * 20, 40 + k * 8), (cx, cy), 28)
        c.line(pts, col, width=2, alpha=.45, blur=1.5, add=True); d.line(pts, fill=col, width=1)
    # a tiny figure standing on a floating path, reaching toward the sphere
    d.polygon([(78, 104), (158, 104), (150, 108), (86, 108)], fill=(120, 110, 190)); d.line((78, 104, 158, 104), fill=(200, 230, 255))
    person(d, 112, 104, 12, (60, 40, 90), 1, 'stand', hair=(255, 214, 110), hairstyle=1, rim=(220, 230, 255), lit=1)
    c.motes(46, (0, 0, 240, 112), seed=9, cols=((230, 240, 255), (180, 255, 245), (240, 200, 255)), r=(1, 2.2), k=(.4, .9))
    return c.finish(vig=.22)


def egil():
    c = Canvas([(0, (30, 6, 20)), (.5, (110, 14, 40)), (.85, (210, 40, 56)), (1, (50, 8, 24))], 181)
    d = c.d
    rs = random.Random(5)
    c.clouds(-10, 80, (200, 50, 70), (30, 6, 18), seed=2, cover=.55, cell=(50, 14), alpha=.7, light=(0, 1))
    cx = 120
    # back light: huge red sun-disc behind the figure
    c.glow(cx, 52, 90, (255, 70, 70), k=.8)
    c.glow(cx, 48, 38, (255, 170, 150), k=.9)
    d.ellipse((cx - 22, 30, cx + 22, 74), fill=(255, 106, 100)); d.ellipse((cx - 17, 35, cx + 17, 69), fill=(255, 150, 140))
    c.rays(cx, 52, 0, 360, 24, (255, 90, 90), alpha=.25, length=140, seed=4, wid=(1, 5))
    # floor in crimson, reflective
    c.paint((YY >= 88).astype(np.float32), vgrad(88, 112, (120, 24, 46), (20, 4, 14)))
    c.glow(cx, 92, 70, (255, 80, 80), k=.45, sx=1.8, sy=.28)
    for y in range(90, 112, 3): d.line((0, y, 240, y), fill=(150, 36, 56) if y % 6 else (90, 14, 34))
    # towering shards in distance
    for x, h in [(10, 50), (30, 32), (206, 46), (226, 62), (190, 26)]:
        d.polygon([(x - 6, 90), (x, 90 - h), (x + 7, 90)], fill=(40, 6, 22)); d.line((x - 6, 90, x, 90 - h), fill=(190, 50, 70))
    # Egil: tall dark coat, faceless mask, long coat tails, black Monado
    K = (10, 4, 14); R = (255, 100, 110)
    bx, base = cx, 108
    # coat
    d.polygon([(bx - 9, 40), (bx + 9, 40), (bx + 13, 70), (bx + 22, base), (bx + 8, base - 3), (bx, base), (bx - 8, base - 3), (bx - 22, base), (bx - 13, 70)], fill=K)
    d.polygon([(bx - 14, 36), (bx - 5, 34), (bx, 40), (bx + 5, 34), (bx + 14, 36), (bx + 10, 48), (bx - 10, 48)], fill=(20, 8, 24))
    d.polygon([(bx - 24, 40), (bx - 12, 36), (bx - 11, 52), (bx - 20, 60)], fill=(20, 8, 24))  # shoulders
    d.polygon([(bx + 24, 40), (bx + 12, 36), (bx + 11, 52), (bx + 20, 60)], fill=(20, 8, 24))
    d.line([(bx - 22, base), (bx - 13, 70), (bx - 9, 40), (bx - 14, 36), (bx - 24, 40)], fill=R)
    d.line([(bx + 22, base), (bx + 13, 70), (bx + 9, 40), (bx + 14, 36), (bx + 24, 40)], fill=(220, 70, 90))
    d.line((bx, 48, bx, base), fill=(34, 12, 36));
    d.line((bx - 12, 62, bx + 12, 62), fill=(40, 14, 36)); d.rectangle((bx - 2, 61, bx + 2, 64), fill=(140, 40, 70))
    # mask head: pale faceless oval
    d.ellipse((bx - 6, 20, bx + 6, 38), fill=(214, 200, 214)); d.ellipse((bx - 1, 21, bx + 6, 38), fill=(150, 130, 158))
    d.pieslice((bx - 7, 17, bx + 7, 33), 180, 360, fill=K)
    d.line((bx - 6, 24, bx + 6, 24), fill=(110, 90, 120))
    d.line((bx - 7, 20, bx - 6, 38), fill=R)
    # arm holding the corrupted Monado: black/magenta blade, angled and pointed down-left
    d.line([(bx + 12, 44), (bx + 22, 54), (bx + 26, 64)], fill=K, width=5)
    d.line([(bx + 11, 44), (bx + 21, 54), (bx + 25, 64)], fill=(190, 70, 100), width=1)
    blade(c, bx + 26, 66, 52, 205, w=5, core=(255, 140, 220), body=(34, 8, 40), edge=(220, 40, 160), glow=(230, 30, 170), accent=(255, 90, 200), hilt=(30, 10, 30), k=.8, gr=1.4)
    # twisted spikes on blade
    d.line([(bx + 15, 98), (bx + 8, 94)], fill=(230, 40, 160), width=1)
    c.glow(bx + 26, 66, 14, (255, 70, 180), k=.5)
    # cracks of magenta on the ground
    for i in range(8):
        x = bx + rs.uniform(-70, 70); d.line([(x, 110), (x + rs.uniform(-6, 6), 100 + rs.uniform(0, 4)), (x + rs.uniform(-12, 12), 94)], fill=(255, 80, 150))
    # tiny hero silhouette far below, facing the villain
    person(d, 52, 108, 14, (10, 4, 14), 1, 'stand', rim=(255, 100, 100), lit=1, sword=True)
    c.motes(26, (0, 0, 240, 100), seed=5, cols=((255, 120, 140), (255, 60, 170)), r=(1, 2), k=(.4, .8))
    return c.finish(vig=.32)


def zanza():
    c = Canvas([(0, (250, 226, 150)), (.4, (255, 242, 200)), (.8, (190, 214, 246)), (1, (96, 120, 190))], 191)
    d = c.d
    cx = 120
    c.glow(cx, 34, 110, (255, 250, 210), k=1.0, sx=1.2)
    c.clouds(60, 112, (255, 250, 240), (120, 150, 210), seed=4, cover=.5, cell=(46, 11), alpha=.85, light=(0, -1))
    c.rays(cx, 34, 0, 360, 36, (255, 246, 190), alpha=.26, length=170, seed=2, wid=(1, 6))
    # huge wings: layered feather rows fanning left and right
    for side in (-1, 1):
        for row, (rot0, rows_n, ln) in enumerate([(-60, 9, 112), (-30, 8, 100), (0, 7, 86)]):
            for k in range(rows_n):
                ang = math.radians(rot0 + k * (130 / rows_n) - 10)
                ox, oy = cx + side * 14, 40 + row * 4
                ex = ox + side * math.cos(ang) * ln * (1 - k * .02)
                ey = oy + math.sin(ang) * ln * .62
                mx, my = (ox + ex) / 2 + side * 4, (oy + ey) / 2 - 8
                col = [(255, 252, 232), (255, 238, 190), (250, 220, 150)][row]
                d.polygon([(ox, oy - 2), (mx, my - 5), (ex, ey), (mx - side * 3, my + 3), (ox, oy + 3)], fill=col)
                d.line([(ox, oy), (mx, my), (ex, ey)], fill=(255, 255, 250))
                c.line([(ox, oy), (mx, my), (ex, ey)], (255, 244, 180), width=3, alpha=.25, blur=2, add=True)
    c.glow(cx, 40, 50, (255, 252, 230), k=.9)
    # halo
    for r, col in [(22, (255, 220, 120)), (19, (255, 250, 220))]:
        d.ellipse((cx - r, 10 - r * .1 - 2, cx + r, 10 + r * 1.55), outline=col, width=2)
    c.ring(cx, 25, 26, (255, 240, 170), width=2, alpha=.5, add=True) if False else None
    # the figure: white-gold armor robes, heavy and tall
    Wh, Gd, Sh = (252, 246, 232), (240, 190, 90), (178, 170, 190)
    d.polygon([(cx - 15, 36), (cx + 15, 36), (cx + 24, 66), (cx + 30, 112), (cx - 30, 112), (cx - 24, 66)], fill=Wh)
    d.polygon([(cx, 36), (cx + 15, 36), (cx + 24, 66), (cx + 30, 112), (cx + 2, 112)], fill=Sh)
    d.polygon([(cx - 24, 36), (cx - 12, 30), (cx - 14, 44)], fill=Gd); d.polygon([(cx + 24, 36), (cx + 12, 30), (cx + 14, 44)], fill=Gd)
    d.line((cx - 15, 44, cx + 15, 44), fill=Gd, width=2); d.line((cx, 44, cx, 112), fill=Gd)
    d.polygon([(cx - 6, 44), (cx + 6, 44), (cx, 56)], fill=Gd)
    d.ellipse((cx - 8, 18, cx + 8, 36), fill=(255, 230, 190)); d.ellipse((cx - 1, 19, cx + 8, 36), fill=(226, 190, 160))
    d.pieslice((cx - 9, 15, cx + 9, 33), 180, 360, fill=(250, 220, 120))
    d.polygon([(cx - 9, 24), (cx - 15, 40), (cx - 8, 32)], fill=(250, 220, 120)); d.polygon([(cx + 9, 24), (cx + 15, 40), (cx + 8, 32)], fill=(232, 196, 100))
    d.line((cx - 5, 27, cx - 2, 27), fill=(120, 80, 70)); d.line((cx + 2, 27, cx + 5, 27), fill=(120, 80, 70))
    # arm raised holding a glowing blade down toward the party
    d.line([(cx + 15, 42), (cx + 30, 52), (cx + 34, 64)], fill=Wh, width=5); d.line([(cx + 15, 42), (cx + 30, 52), (cx + 34, 64)], fill=Gd, width=1)
    blade(c, cx + 34, 66, 50, 160, w=5, core=(255, 255, 255), body=(255, 236, 160), edge=(255, 200, 80), glow=(255, 214, 100), accent=(255, 255, 220), hilt=(200, 150, 70), k=.9, gr=1.5)
    # lower clouds in front of the legs
    c.clouds(80, 112, (255, 250, 240), (150, 170, 220), seed=7, cover=.42, cell=(40, 9), alpha=.9, light=(0, -1))
    # tiny party silhouettes on a rock in the foreground
    d.polygon([(40, 112), (50, 102), (130, 99), (170, 104), (190, 112)], fill=(36, 44, 86)); d.line([(50, 102), (130, 99), (170, 104)], fill=(160, 190, 240))
    for px, ph, col in [(96, 12, (30, 34, 70)), (104, 13, (30, 34, 70)), (111, 12, (30, 34, 70)), (118, 11, (30, 34, 70))]:
        person(d, px, 101, ph, col, 1, 'stand', rim=(255, 240, 190), lit=1)
    blade(c, 105, 101 - 10, 8, 10, w=2, core=(255, 255, 255), body=(120, 230, 255), edge=(60, 190, 240), glow=(80, 220, 255), accent=(200, 250, 255), hilt=(60, 60, 80), k=.5, gr=1.0) if False else None
    c.motes(30, (0, 0, 240, 100), seed=5, cols=((255, 250, 200), (255, 230, 150)), r=(1, 2.4), k=(.4, .8))
    return c.finish(vig=.18)


def fiora():
    """A girl turned away, looking back over her shoulder: warm light on one side, cold metal shadow on the other."""
    c = Canvas([(0, (150, 176, 220)), (.4, (252, 226, 170)), (.7, (255, 190, 120)), (1, (150, 100, 90))], 201)
    d = c.d
    cx = 142
    # warm side: a huge open sky seen through a broken hull, sun low on the right
    c.glow(228, 58, 84, (255, 214, 140), k=.8, sx=1.2, sy=1.0)
    c.clouds(0, 80, (255, 240, 200), (230, 160, 130), seed=3, cover=.45, cell=(50, 10), alpha=.75, light=(0, 1))
    c.glow(228, 54, 22, (255, 250, 220), k=.95)
    c.rays(228, 54, 100, 250, 9, (255, 236, 180), alpha=.22, length=150, seed=3, wid=(3, 9))
    c.ridge(base=88, amp=10, top=(190, 140, 110), bot=(230, 170, 120), seed=5, alpha=.85, tex=.05)
    c.ridge(base=98, amp=5, top=(140, 96, 84), bot=(210, 150, 110), seed=7, alpha=1)
    # cold side: bulkhead of dark panelled metal with pipes, ending in a jagged torn edge
    edge = [(0, 0), (118, 0), (126, 14), (122, 30), (132, 46), (128, 66), (134, 84), (130, 112), (0, 112)]
    d.polygon(edge, fill=(26, 32, 54))
    for x in range(0, 120, 24):
        d.rectangle((x + 1, 0, x + 22, 112), fill=(30 + (x // 24) % 2 * 4, 38, 62))
        d.line((x + 23, 0, x + 23, 112), fill=(66, 80, 112)); d.line((x, 0, x, 112), fill=(14, 18, 34))
        for y in range(10, 112, 22):
            d.point((x + 4, y), fill=(120, 140, 176)); d.point((x + 19, y), fill=(120, 140, 176))
    for y, th in [(24, 5), (62, 6), (94, 4)]:
        d.rectangle((0, y, 130, y + th), fill=(44, 54, 84)); d.line((0, y, 130, y), fill=(120, 140, 180)); d.line((0, y + th, 130, y + th), fill=(14, 18, 34))
    d.line(edge[1:-1], fill=(190, 206, 236))
    for x, y, col in [(14, 38, (255, 80, 70)), (46, 74, (80, 200, 240)), (94, 40, (80, 200, 240)), (100, 80, (255, 80, 70))]:
        d.rectangle((x, y, x + 2, y + 1), fill=col)
    c.lights([(15, 38), (47, 74), (95, 40), (101, 80)], (120, 190, 240), 7, .5)
    # floor
    c.paint((YY >= 100).astype(np.float32), vgrad(100, 112, (110, 76, 70), (40, 30, 44)))
    d.rectangle((0, 104, 130, 112), fill=(18, 22, 40)); d.line((0, 104, 132, 104), fill=(90, 106, 140))
    # ---- the girl ----
    SK, SKS, SKL = (246, 208, 182), (206, 160, 148), (255, 228, 202)
    DR, DRS, DRL = (44, 154, 158), (20, 74, 98), (126, 232, 220)
    HR, HRS, HRL = (126, 74, 48), (66, 38, 34), (206, 140, 92)
    # ponytail swinging behind her back
    tail = bez((cx - 8, 20), (cx - 30, 18), (cx - 34, 50), (cx - 22, 76), 22)
    d.polygon(tube(tail, 7, 2), fill=HR)
    d.polygon(tube(tail, 7, 2)[:len(tail)], fill=HRL) if False else None
    d.line(tail, fill=HRS, width=1)
    d.line([(p[0] + 2, p[1] - 1) for p in tail[2:-3]], fill=HRL, width=1)
    # dress: bodice with V back, nipped waist, bell skirt
    skl = bez((cx - 12, 76), (cx - 16, 92), (cx - 30, 106), (cx - 38, 118), 10)
    skr = bez((cx + 12, 76), (cx + 16, 92), (cx + 30, 106), (cx + 38, 118), 10)
    d.polygon(skl + skr[::-1], fill=DR)
    d.polygon(skl + [(cx - 6, 118), (cx - 4, 90)], fill=DRS)
    d.polygon([(cx + 4, 78)] + skr + [(cx + 10, 118)], fill=DRL)
    for fx in (-24, -14, -4, 8, 20, 30):
        d.line(bez((cx + fx * .25, 80), (cx + fx * .55, 92), (cx + fx * .85, 104), (cx + fx * 1.1, 114)), fill=DRS if fx < 8 else (84, 200, 196))
    d.polygon([(cx - 17, 54), (cx + 17, 54), (cx + 13, 78), (cx - 13, 78)], fill=DR)
    d.polygon([(cx - 17, 54), (cx - 4, 54), (cx - 5, 78), (cx - 13, 78)], fill=DRS)
    # bare shoulders, back, and arms
    d.polygon([(cx - 19, 55), (cx - 10, 48), (cx + 10, 48), (cx + 19, 55), (cx + 17, 60), (cx, 70), (cx - 17, 60)], fill=SK)
    d.polygon([(cx - 19, 55), (cx - 10, 48), (cx - 2, 48), (cx - 2, 66), (cx - 17, 60)], fill=SKS)
    d.polygon([(cx - 9, 61), (cx + 9, 61), (cx + 11, 66), (cx, 72), (cx - 11, 66)], fill=DR) if False else None
    d.polygon([(cx - 14, 60), (cx, 72), (cx + 14, 60), (cx + 12, 55), (cx, 62), (cx - 12, 55)], fill=DR)
    d.line([(cx - 19, 56), (cx - 24, 70), (cx - 22, 88)], fill=SKS, width=4)
    d.line([(cx + 19, 56), (cx + 24, 70), (cx + 21, 86)], fill=SK, width=4)
    d.ellipse((cx - 25, 86, cx - 19, 92), fill=SKS); d.ellipse((cx + 18, 84, cx + 24, 90), fill=SK)
    # waist sash and bow
    d.rectangle((cx - 13, 75, cx + 13, 79), fill=(250, 240, 220)); d.line((cx - 13, 75, cx + 13, 75), fill=(255, 255, 250))
    d.polygon([(cx, 77), (cx - 8, 72), (cx - 8, 83)], fill=(250, 240, 220)); d.polygon([(cx, 77), (cx + 8, 72), (cx + 8, 83)], fill=(236, 226, 206))
    d.polygon([(cx - 2, 79), (cx - 5, 92), (cx - 1, 90)], fill=(250, 240, 220))
    # neck and head, turned in profile toward the light
    d.polygon([(cx - 4, 38), (cx + 4, 38), (cx + 5, 50), (cx - 5, 50)], fill=SKS)
    face = [(cx - 7, 22), (cx + 5, 19), (cx + 10, 23), (cx + 10, 28), (cx + 13, 31), (cx + 10, 33), (cx + 10, 36), (cx + 11, 38), (cx + 7, 42), (cx, 44), (cx - 5, 41), (cx - 8, 32)]
    d.polygon(face, fill=SK)
    d.polygon([(cx + 4, 22), (cx + 10, 24), (cx + 10, 28), (cx + 13, 31), (cx + 10, 33), (cx + 10, 36), (cx + 11, 38), (cx + 7, 42), (cx + 4, 42)], fill=SKL)
    d.line((cx + 6, 28, cx + 9, 28), fill=(54, 36, 40)); d.point((cx + 7, 29), fill=(54, 36, 40))
    d.point((cx + 6, 27), fill=(120, 80, 70)); d.point((cx + 10, 38), fill=(214, 108, 112)); d.point((cx + 9, 38), fill=(214, 108, 112))
    d.point((cx + 4, 33), fill=(240, 170, 160))
    # hair: sweeping bangs, volume over the crown, tied back
    hair = [(cx - 12, 36), (cx - 13, 22), (cx - 6, 13), (cx + 4, 12), (cx + 11, 17), (cx + 11, 22), (cx + 7, 22), (cx + 2, 20), (cx - 3, 24), (cx - 5, 32), (cx - 4, 42), (cx - 9, 44)]
    d.polygon(hair, fill=HR)
    d.polygon([(cx - 13, 22), (cx - 6, 13), (cx - 4, 22), (cx - 10, 36)], fill=HRS)
    d.line([(cx - 8, 15), (cx, 12), (cx + 8, 16)], fill=HRL)
    d.line([(cx - 3, 24), (cx + 3, 21), (cx + 9, 23)], fill=HRL)
    d.rectangle((cx - 11, 19, cx - 7, 23), fill=(250, 240, 220))  # hair tie
    # light and shadow: a slanted terminator through the figure
    lit = np.clip((XX - (cx - 2 + (YY - 56) * .12)) / 6.0, 0, 1)
    cold = (1 - lit)
    c.paint(cold * (XX < 150).astype(np.float32), (14, 26, 70), .5)
    c.paint(lit, (255, 190, 120), .10, add=True)
    c.paint(np.clip(1 - np.abs(XX - (cx - 2 + (YY - 56) * .12)) / 2.0, 0, 1) * (YY > 12) * (YY < 112) * ((YY > 46) | (XX < cx)), (255, 244, 210), .10, add=True)  # rim glow on the terminator
    # a single teardrop glint and floating light motes
    d.point((cx + 9, 32), fill=(255, 255, 255))
    c.glow(cx + 14, 30, 6, (255, 250, 230), k=.35, add=True)
    c.motes(26, (150, 0, 240, 104), seed=6, cols=((255, 240, 190),), r=(1, 2.2), k=(.4, .8))
    c.motes(10, (0, 0, 120, 100), seed=8, cols=((120, 190, 230),), r=(1, 2), k=(.3, .6))
    return c.finish(vig=.3)


def h2h():
    c = Canvas([(0, (8, 10, 40)), (.35, (22, 28, 80)), (.65, (60, 66, 140)), (.9, (170, 120, 150)), (1, (240, 180, 130))], 211)
    d = c.d
    c.stars(180, 0, 70, seed=3, minb=.3)
    # milky way band
    c.clouds(0, 60, (180, 190, 255), (30, 34, 100), seed=8, cover=.4, cell=(34, 8), alpha=.35, light=(0, -1))
    c.stars(100, 6, 54, seed=11, minb=.15)
    # shooting star
    d.line((170, 8, 150, 18), fill=(255, 255, 255)); c.line([(190, 0), (150, 18)], (200, 220, 255), width=2, alpha=.4, blur=1.2, add=True)
    # Bionis' glow on the horizon: distant giant, faintly lit
    c.glow(180, 90, 100, (250, 190, 150), k=.5, sx=2.0, sy=.5)
    c.ridge(base=84, amp=6, top=(70, 60, 120), bot=(120, 80, 130), seed=3, rim=(255, 190, 150), alpha=.9, tex=.05)
    # Bionis body silhouette, softly lit, rising at far right
    bx = 176
    B1, B2 = (84, 70, 134), (58, 50, 112)
    # shoulders, neck and crested head of the Bionis, seen far across the sea of clouds
    d.polygon([(bx - 52, 88), (bx - 50, 64), (bx - 38, 52), (bx - 20, 48), (bx + 20, 48), (bx + 38, 52), (bx + 52, 64), (bx + 56, 88)], fill=B1)
    d.polygon([(bx + 4, 48), (bx + 20, 48), (bx + 38, 52), (bx + 52, 64), (bx + 56, 88), (bx + 4, 88)], fill=B2)
    d.polygon([(bx - 54, 66), (bx - 46, 54), (bx - 34, 56), (bx - 36, 72)], fill=B1)  # left shoulder block
    d.polygon([(bx - 8, 48), (bx - 10, 36), (bx - 6, 26), (bx, 22), (bx + 6, 26), (bx + 10, 36), (bx + 8, 48)], fill=B1)  # head
    d.polygon([(bx + 1, 22), (bx + 6, 26), (bx + 10, 36), (bx + 8, 48), (bx + 1, 48)], fill=B2)
    d.polygon([(bx - 2, 22), (bx, 12), (bx + 3, 22)], fill=B1)  # crest
    d.line([(bx - 52, 70), (bx - 50, 64), (bx - 38, 52), (bx - 20, 48), (bx - 8, 48), (bx - 10, 36), (bx - 6, 26), (bx, 22), (bx, 12)], fill=(250, 190, 160))
    d.line([(bx + 20, 48), (bx + 38, 52), (bx + 52, 64)], fill=(200, 140, 150))
    d.polygon([(bx + 36, 66), (bx + 40, 50), (bx + 56, 52), (bx + 60, 70)], fill=B1)  # right shoulder block
    d.line([(bx + 40, 50), (bx + 56, 52), (bx + 60, 70)], fill=(210, 150, 150))
    for k in range(3):  # glowing ether seams down the chest
        d.line((bx - 22 + k * 22, 56, bx - 24 + k * 22, 84), fill=(150, 200, 230))
    d.line((bx - 30, 60, bx + 30, 60), fill=(120, 110, 170))
    d.line((bx - 6, 34, bx + 6, 34), fill=(250, 200, 150))  # glowing visor slit
    c.glow(bx, 34, 14, (255, 200, 150), k=.5)
    c.glow(bx, 52, 40, (255, 190, 170), k=.25, sx=2.0, sy=.6)
    c.mist(86, 8, (200, 140, 160), alpha=.5, seed=2)
    c.paint((YY >= 84).astype(np.float32), vgrad(84, 112, (46, 40, 90), (10, 10, 30)))
    # city lights far below
    c.lights([(30, 92), (36, 94), (45, 91), (60, 93), (70, 92)], (255, 210, 130), 5, .5)
    # the ledge: big foreground cliff with grass, lit warm from the horizon
    ledge = [(0, 112), (0, 80), (24, 78), (70, 80), (112, 84), (150, 82), (186, 86), (214, 92), (240, 98), (240, 112)]
    d.polygon(ledge, fill=(12, 10, 28)); d.line(ledge[1:8], fill=(150, 100, 120))
    for x in range(0, 240, 3):
        y = np.interp(x, [p[0] for p in ledge[1:9]], [p[1] for p in ledge[1:9]])
        d.line((x, y, x + (x * 7 % 3 - 1), y - 2 - (x * 13) % 3), fill=(20, 28, 44))
    # grass and flowers
    c.grass(0, 0, None, 0) if False else None
    # two seated figures, shoulder to shoulder
    person(d, 72, 80, 15, (12, 10, 30), 1, 'sit', hair=(255, 214, 110), hairstyle=1, rim=(255, 190, 150), lit=1)
    person(d, 84, 80, 15, (12, 10, 30), 1, 'sit', hairstyle=2, rim=(255, 190, 150), lit=1)
    c.glow(78, 70, 24, (255, 190, 140), k=.2, add=True)
    # a small lantern between them
    d.rectangle((77, 78, 79, 80), fill=(255, 220, 140)); c.glow(78, 79, 8, (255, 200, 120), k=.7)
    # drifting fireflies
    c.motes(18, (0, 50, 160, 90), seed=4, cols=((255, 240, 160), (190, 255, 200)), r=(1, 2), k=(.4, .8))
    return c.finish(vig=.3)
