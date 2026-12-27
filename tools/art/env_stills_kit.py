"""Shared painting kit for the cinematic stills (240x112, PIL + numpy, no external assets).

A `Canvas` keeps a PIL RGB image as its single source of truth.  Soft effects (glow, rays,
mist, clouds, water shimmer) are alpha-composited through float masks; crisp silhouettes are
drawn straight through ImageDraw so they keep a hard GBA pixel edge.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 240, 112
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


# ----------------------------------------------------------------------------- maths
def C(c): return np.asarray(c, np.float32)
def mix(a, b, t): return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))
def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-6), 0, 1)
    return t * t * (3 - 2 * t)


def multigrad(stops, w=W, h=H):
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, 3), np.float32)
    for c in range(3):
        out[:, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
    return np.tile(out[:, None, :], (1, w, 1))


def vgrad(y0, y1, c0, c1):
    t = np.clip((YY - y0) / (y1 - y0 + 1e-6), 0, 1)[:, :, None]
    return C(c0) * (1 - t) + C(c1) * t


def fbm(w, h, cell, octs=4, seed=0, persist=.5):
    """Normalised (0..1) value noise; `cell` may be (cx, cy) for anisotropic streaks."""
    cx, cy = (cell, cell) if np.isscalar(cell) else cell
    rs = np.random.RandomState(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0
    for _ in range(octs):
        cx, cy = max(1.0, cx), max(1.0, cy)
        gw, gh = int(w / cx) + 3, int(h / cy) + 3
        g = rs.rand(gh, gw).astype(np.float32)
        im = Image.fromarray(g, 'F').resize((int(gw * cx), int(gh * cy)), Image.BICUBIC)
        out += np.asarray(im)[:h, :w] * amp
        amp *= persist; cx /= 2; cy /= 2
    out -= out.min()
    return out / max(1e-6, out.max())


def mask(fn, blur=0):
    m = Image.new('L', (W, H), 0)
    fn(ImageDraw.Draw(m))
    if blur: m = m.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(m, np.float32) / 255


def edge(m, dx, dy):
    """Pixels of mask m whose neighbour at (+dx,+dy) is empty (rim towards a light)."""
    p = np.pad(m, 2)
    n = p[2 + dy:2 + dy + H, 2 + dx:2 + dx + W]
    return m * (1 - n)


def midpoint(n, rs, rough):
    pts = np.array([rs.rand(), rs.rand()])
    amp = 1.0
    for _ in range(n):
        mid = (pts[:-1] + pts[1:]) / 2 + (rs.rand(len(pts) - 1) - .5) * amp
        out = np.empty(len(pts) + len(mid)); out[0::2] = pts; out[1::2] = mid
        pts = out; amp *= rough
    return pts


def stamp(a, x, y, r, col, k=1.0, power=2.0):
    """Additive round glow stamp into float array a."""
    x0, x1 = max(0, int(x - r) - 1), min(W, int(x + r) + 2)
    y0, y1 = max(0, int(y - r) - 1), min(H, int(y + r) + 2)
    if x0 >= x1 or y0 >= y1: return
    d = np.sqrt((XX[y0:y1, x0:x1] - x) ** 2 + (YY[y0:y1, x0:x1] - y) ** 2) / max(r, .01)
    a[y0:y1, x0:x1] += C(col)[None, None, :] * (np.clip(1 - d, 0, 1) ** power * k)[:, :, None]


# ----------------------------------------------------------------------------- canvas
class Canvas:
    def __init__(s, stops, seed=1):
        s.seed = seed
        s.rs = random.Random(seed)
        s.nrs = np.random.RandomState(seed)
        s.im = Image.fromarray(multigrad(stops).astype(np.uint8))
        s.d = ImageDraw.Draw(s.im)

    # --- buffers
    def arr(s): return np.asarray(s.im).astype(np.float32)
    def put(s, a): s.im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))

    def paint(s, m, col, alpha=1.0, add=False):
        a = s.arr(); m = (m * alpha)[:, :, None]
        c = C(col)
        if c.ndim == 1: c = c[None, None, :]
        s.put(a + c * m if add else a * (1 - m) + c * m)

    # --- soft shapes (alpha-composited)
    def poly(s, pts, col, alpha=1, blur=0, add=False):
        s.paint(mask(lambda g: g.polygon([tuple(p) for p in pts], fill=255), blur), col, alpha, add)
    def ell(s, box, col, alpha=1, blur=0, add=False):
        s.paint(mask(lambda g: g.ellipse(box, fill=255), blur), col, alpha, add)
    def line(s, pts, col, width=1, alpha=1, blur=0, add=False):
        s.paint(mask(lambda g: g.line([tuple(p) for p in pts], fill=255, width=width), blur), col, alpha, add)
    def rect(s, box, col, alpha=1, blur=0, add=False):
        s.paint(mask(lambda g: g.rectangle(box, fill=255), blur), col, alpha, add)

    def glow(s, cx, cy, r, col, k=1.0, sx=1.0, sy=1.0, power=2.0, add=True):
        d = np.sqrt(((XX - cx) / sx) ** 2 + ((YY - cy) / sy) ** 2) / r
        m = np.clip(1 - d, 0, 1) ** power * k
        s.paint(m, col, 1.0, add=add)

    def ring(s, cx, cy, r, w, col, alpha=1.0, blur=0.8, sy=1.0, add=True):
        s.paint(mask(lambda g: g.ellipse((cx - r, cy - r * sy, cx + r, cy + r * sy), outline=255, width=w), blur), col, alpha, add)

    def rays(s, ox, oy, a0, a1, n, col, alpha=.15, length=200, blur=1.0, seed=0, wid=(1.0, 3.5), fall=1.0):
        """God rays: n wedges between angles a0..a1 degrees (90 = straight down, 0 = right)."""
        rs = random.Random(seed)
        def f(g):
            for _ in range(n):
                th = math.radians(rs.uniform(a0, a1)); hw = math.radians(rs.uniform(*wid) / 2)
                L = length * 2
                g.polygon([(ox, oy), (ox + math.cos(th - hw) * L, oy + math.sin(th - hw) * L),
                           (ox + math.cos(th + hw) * L, oy + math.sin(th + hw) * L)], fill=int(255 * rs.uniform(.4, 1)))
        m = mask(f, blur)
        dist = np.sqrt((XX - ox) ** 2 + (YY - oy) ** 2)
        s.paint(m * np.exp(-dist / (length * fall)), col, alpha, add=True)

    def clouds(s, y0, y1, hi, lo, seed=0, cover=.5, cell=(34, 9), sharp=.12, alpha=1.0, light=(0, -1), octs=5, amt=6.0):
        n = fbm(W, H, cell, octs, seed)
        band = smooth(y0 - 2, y0 + 8, YY) * (1 - smooth(y1 - 10, y1, YY))
        m = smooth(cover, cover + sharp, n) * band
        n2 = np.roll(n, (-light[1] * 3, -light[0] * 3), (0, 1))
        lit = np.clip((n - n2) * amt + .5, 0, 1)[:, :, None]
        col = C(lo) * (1 - lit) + C(hi) * lit
        s.paint(m, col, alpha)

    def mist(s, y, h, col, alpha=.4, seed=0, cell=(46, 10)):
        n = fbm(W, H, cell, 4, seed)
        m = np.exp(-((YY - y) / h) ** 2) * smooth(.3, .75, n)
        s.paint(m, col, alpha)

    def stars(s, n, y0, y1, seed=0, cols=((255, 255, 255),), big=.08, minb=.35, bias=1.6):
        rs = random.Random(seed); a = s.arr()
        for _ in range(n):
            x = rs.randrange(W); y = int(y0 + (y1 - y0) * rs.random() ** bias)
            if not (0 <= y < H): continue
            b = rs.uniform(minb, 1); col = C(rs.choice(cols))
            a[y, x] = a[y, x] * (1 - b) + col * b
            if rs.random() < big:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= x + dx < W and 0 <= y + dy < H: a[y + dy, x + dx] += col * .35 * b
                stamp(a, x, y, 5, col, .35)
        s.put(a)

    def motes(s, n, box, seed=0, cols=((255, 255, 255),), r=(1.5, 3.5), k=(.5, 1.0)):
        rs = random.Random(seed); a = s.arr()
        for _ in range(n):
            x = rs.uniform(box[0], box[2]); y = rs.uniform(box[1], box[3]); col = C(rs.choice(cols))
            stamp(a, x, y, rs.uniform(*r), col, rs.uniform(*k))
            xi, yi = int(x), int(y)
            if 0 <= xi < W and 0 <= yi < H: a[yi, xi] = np.maximum(a[yi, xi], np.minimum(255, col * 1.1 + 30))
        s.put(a)

    def lights(s, pts, col, r=5, k=.5):
        a = s.arr()
        for x, y in pts: stamp(a, x, y, r, col, k)
        s.put(a)

    # --- terrain
    def ridge(s, base, amp, top, bot, seed=0, rough=.55, tilt=0, peaks=(), rim=None, tex=.10,
              detail=7, alpha=1.0, flat=0.0):
        """Mountain/hill layer; returns the per-column ridge y. peaks: (x, height, width)."""
        rs = np.random.RandomState(seed)
        h = midpoint(detail, rs, rough)
        h = np.interp(np.linspace(0, len(h) - 1, W), np.arange(len(h)), h)
        h = (h - h.min()) / max(1e-6, np.ptp(h))
        h = h * (1 - flat) + flat * .5
        prof = base - amp * h + tilt * (np.arange(W) / W - .5)
        for px, ph, pw in peaks:
            prof = prof - ph * np.exp(-((np.arange(W) - px) / pw) ** 2)
        m = np.clip(YY - prof[None, :] + .5, 0, 1)
        col = vgrad(prof.min(), min(H + 10, prof.max() + amp * 1.2 + 14), top, bot)
        if tex: col = col * (1 + (fbm(W, H, (14, 5), 3, seed + 7) - .5) * tex * 2)[:, :, None]
        s.paint(m, col, alpha)
        if rim is not None:
            s.paint(edge((m > .5).astype(np.float32), 0, -1), rim, .85)
        return prof

    def water(s, y0, top, bot, seed=0, shim=(255, 255, 255), dark=None, sun_x=None, spread=.35, dens=1.0, alpha=.8):
        s.paint((YY >= y0).astype(np.float32), vgrad(y0, H, top, bot), 1.0)
        rs = np.random.RandomState(seed)
        for col, k, base_alpha in ((dark, 0, .55), (shim, 1, alpha)):
            if col is None: continue
            m = Image.new('L', (W, H), 0); g = ImageDraw.Draw(m)
            y = y0 + 1.0
            while y < H:
                depth = (y - y0) / (H - y0)
                for _ in range(int((10 + 34 * depth) * dens)):
                    if k and sun_x is not None and rs.rand() < .75: x = rs.normal(sun_x, 3 + 70 * depth * spread)
                    else: x = rs.uniform(-5, W)
                    ln = 2 + rs.rand() * (3 + depth * 11)
                    g.line((x, int(y), x + ln, int(y)), fill=int(255 * rs.uniform(.35, 1)))
                y += 1.4 + depth * 3
            s.paint(np.asarray(m, np.float32) / 255 * (YY >= y0), col, base_alpha, add=bool(k))

    # --- vegetation
    def tree(s, x, base, h, trunk, dark, mid, light, w=None, lean=0):
        rs = s.rs; w = w or h * .55
        s.d.polygon([(x - h * .05, base), (x - h * .03 + lean, base - h * .6), (x + h * .03 + lean, base - h * .6), (x + h * .06, base)], fill=trunk)
        cx, cy = x + lean, base - h * .68
        for i in range(7):
            ox, oy = rs.uniform(-.5, .5) * w, rs.uniform(-.3, .3) * h * .5
            r = rs.uniform(.28, .42) * w
            s.d.ellipse((cx + ox - r, cy + oy - r * .8, cx + ox + r, cy + oy + r * .8), fill=dark)
        for i in range(6):
            ox, oy = rs.uniform(-.4, .3) * w, rs.uniform(-.3, .1) * h * .5
            r = rs.uniform(.2, .32) * w
            s.d.ellipse((cx + ox - r, cy + oy - r * .8, cx + ox + r, cy + oy + r * .7), fill=mid)
        for i in range(4):
            ox, oy = rs.uniform(-.45, .1) * w, rs.uniform(-.4, -.1) * h * .5
            r = rs.uniform(.1, .18) * w
            s.d.ellipse((cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r * .6), fill=light)

    def pine(s, x, base, h, col, hi=None, tiers=4):
        w = h * .32
        s.d.line((x, base, x, base - h * .15), fill=col, width=1)
        for i in range(tiers):
            t0 = base - h * (.1 + .8 * i / tiers); t1 = base - h * (.1 + .8 * (i + 1.6) / tiers)
            ww = w * (1 - i / (tiers + .8))
            s.d.polygon([(x - ww, t0), (x, t1), (x + ww, t0)], fill=col)
            if hi: s.d.line((x, t1, x + ww * .8, t0 - 1), fill=hi)

    def dead(s, x, base, h, col, seed=0, width=2, depth=5):
        rs = random.Random(seed)
        def br(x0, y0, ang, ln, w, dp):
            x1, y1 = x0 + math.cos(ang) * ln, y0 - math.sin(ang) * ln
            s.d.line((x0, y0, x1, y1), fill=col, width=max(1, int(w)))
            if dp <= 0 or ln < 2: return
            for da in (rs.uniform(.25, .7), -rs.uniform(.25, .7)):
                if rs.random() < .85: br(x1, y1, ang + da, ln * rs.uniform(.55, .78), w * .7, dp - 1)
            if rs.random() < .5: br(x1, y1, ang + rs.uniform(-.2, .2), ln * .6, w * .6, dp - 1)
        br(x, base, math.pi / 2 + rs.uniform(-.15, .15), h * .38, width, depth)

    def grass(s, y0, y1, col, n, seed=0, hmax=6, cols=None):
        rs = random.Random(seed)
        for _ in range(n):
            x = rs.uniform(0, W); y = rs.uniform(y0, y1); hh = rs.uniform(2, hmax) * (.5 + (y - y0) / max(1, y1 - y0))
            c = rs.choice(cols) if cols else col
            s.d.line((x, y, x + rs.uniform(-2, 2), y - hh), fill=c)

    # --- finish
    def finish(s, vig=.22, grain=2.0, tint=None):
        a = s.arr()
        if vig:
            d = ((XX - 120) / 140) ** 2 + ((YY - 56) / 80) ** 2
            a *= (1 - vig * np.clip(d - .25, 0, 1))[:, :, None]
        pat = np.array([[0, 3, 1, 2], [2, 1, 3, 0], [1, 2, 0, 3], [3, 0, 2, 1]], np.float32)
        v = pat[np.arange(H)[:, None] % 4, np.arange(W)[None, :] % 4] - 1.5
        a += v[:, :, None] * grain
        if tint is not None: a = a * (1 - tint[1]) + C(tint[0]) * tint[1]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')


# ----------------------------------------------------------------------------- figures
def person(g, x, base, h, col, facing=1, pose='stand', hair=None, hairstyle=0, rim=None, lit=1,
           cloak=None, skin=None, sword=None, arm_up=False, one_arm=False):
    """Tiny person silhouette. g = ImageDraw on the canvas image. facing: +1 right, -1 left."""
    f = facing
    hd = max(1.7, h * .125); leg = h * .43; tor = h * .33
    tw = max(1.6, h * .17)
    lw = max(1, round(h * .09))
    hip = base - leg
    if pose == 'walk':
        g.line((x, hip, x + f * h * .2, base), fill=col, width=lw)
        g.line((x, hip, x - f * h * .16, base - h * .04), fill=col, width=lw)
    elif pose == 'kneel':
        hip = base - leg * .62
        g.line((x, hip, x + f * h * .3, hip + leg * .1), fill=col, width=lw)
        g.line((x + f * h * .3, hip + leg * .1, x + f * h * .3, base), fill=col, width=lw)
        g.line((x, hip, x - f * h * .2, base), fill=col, width=lw)
    elif pose == 'sit':
        hip = base - h * .04
        g.line((x, hip, x + f * h * .32, hip), fill=col, width=lw)
        g.line((x + f * h * .32, hip, x + f * h * .34, hip + leg * .7), fill=col, width=lw)
    else:
        g.line((x - tw * .3, hip, x - tw * .4, base), fill=col, width=lw)
        g.line((x + tw * .3, hip, x + tw * .4, base), fill=col, width=lw)
    sh = hip - tor
    if cloak: g.polygon([(x - f * tw * .4, sh), (x - f * tw * 1.7, hip + leg * .55), (x + f * tw * .4, hip + leg * .3)], fill=cloak)
    g.polygon([(x - tw, sh), (x + tw, sh), (x + tw * .7, hip + 1), (x - tw * .7, hip + 1)], fill=col)
    hy = sh - hd * .8
    if arm_up:
        g.line((x + f * tw * .8, sh + 1, x + f * h * .3, sh - h * .3), fill=col, width=lw)
        g.line((x - f * tw * .8, sh + 1, x - f * h * .15, hip), fill=col, width=lw)
    elif sword:
        g.line((x + f * tw * .8, sh + 1, x + f * h * .26, sh + h * .14), fill=col, width=lw)
        if not one_arm: g.line((x - f * tw * .8, sh + 1, x - f * h * .1, hip), fill=col, width=lw)
    else:
        g.line((x + tw * .9, sh + 1, x + tw * 1.1, hip), fill=col, width=lw)
        if not one_arm: g.line((x - tw * .9, sh + 1, x - tw * 1.1, hip), fill=col, width=lw)
    g.ellipse((x - hd, hy - hd, x + hd, hy + hd), fill=skin or col)
    if hair is not None:
        if hairstyle == 0:
            g.pieslice((x - hd - .5, hy - hd - .5, x + hd + .5, hy + hd + .5), 180, 360, fill=hair)
        elif hairstyle == 1:
            g.polygon([(x - hd, hy), (x - hd * 1.2, hy - hd * 1.3), (x - hd * .3, hy - hd * .9), (x, hy - hd * 1.7),
                       (x + hd * .5, hy - hd * .9), (x + hd * 1.3, hy - hd * 1.1), (x + hd, hy)], fill=hair)
        elif hairstyle == 2:
            g.polygon([(x - hd, hy - hd * .3), (x, hy - hd * 1.2), (x + hd, hy - hd * .3), (x + hd * 1.1 - f * hd * .8, hy + tor * .9), (x - hd * 1.1 - f * hd * .8, hy + tor * .9)], fill=hair)
        elif hairstyle == 3:
            g.pieslice((x - hd - .5, hy - hd - .5, x + hd + .5, hy + hd + .5), 180, 360, fill=hair)
            g.line((x - f * hd, hy, x - f * hd * 2.4, hy + hd * 1.8), fill=hair, width=max(1, lw))
    if rim:
        g.line((x + lit * tw, sh, x + lit * tw * .7, hip), fill=rim, width=1)
        g.arc((x - hd, hy - hd, x + hd, hy + hd), -70 if lit > 0 else 190, 10 if lit > 0 else 250, fill=rim)
    return hy


def blade(c, x, y, L, ang, w=3.2, core=(235, 255, 255), body=(90, 225, 240), edge=(40, 130, 200),
          glow=(70, 210, 235), accent=None, hilt=(40, 40, 60), k=1.0, gr=1.0):
    """Monado-style blade. (x,y) = guard; ang in degrees from straight up (clockwise +). Returns tip."""
    t = math.radians(ang); ux, uy = math.sin(t), -math.cos(t); px, py = -uy, ux
    def P(a, b): return (x + ux * a + px * b, y + uy * a + py * b)
    if glow is not None:
        c.line([P(0, 0), P(L, 0)], glow, width=int(w * 3), alpha=.55 * k, blur=4 * gr, add=True)
        c.line([P(L * .1, 0), P(L, 0)], glow, width=int(w * 1.5), alpha=.8 * k, blur=1.6 * gr, add=True)
    d = c.d
    d.line([P(-L * .22, 0), P(0, 0)], fill=hilt, width=2)
    d.polygon([P(0, -w * 1.15), P(w * .5, -w * 1.5), P(w * .5, w * 1.5), P(0, w * 1.15)], fill=hilt)
    d.polygon([P(w * .5, -w * .8), P(L * .78, -w * .95), P(L, 0), P(L * .78, w * .95), P(w * .5, w * .8)], fill=edge)
    d.polygon([P(w * .5, -w * .55), P(L * .78, -w * .7), P(L * .98, 0), P(L * .78, w * .7), P(w * .5, w * .55)], fill=body)
    d.line([P(w, 0), P(L * .96, 0)], fill=core, width=max(1, int(w * .3)))
    if accent:
        d.polygon([P(w * .6, -w * .5), P(L * .24, -w * .55), P(L * .24, w * .55), P(w * .6, w * .5)], fill=accent)
    return P(L, 0)


def spire(d, x, base, w, h, col, hi=None, cap=None):
    d.polygon([(x - w, base), (x - w * .8, base - h * .7), (x, base - h), (x + w * .8, base - h * .7), (x + w, base)], fill=col)
    if hi:
        d.line((x, base - h, x + w * .8, base - h * .7), fill=hi); d.line((x + w * .8, base - h * .7, x + w, base), fill=hi)
    if cap: d.ellipse((x - 1, base - h - 2, x + 1, base - h), fill=cap)


def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def tube(pts, w0, w1):
    """Polygon outline of a tapering tube following pts (width w0 at start, w1 at end)."""
    L, R = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln; w = (w0 + (w1 - w0) * i / max(1, n - 1)) / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    return L + R[::-1]


def catenary(p0, p1, sag, n=16):
    return [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n + sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]


def veins(c, seeds, glow_col, core_col, n_steps=(8, 22), seed=0, width=1, spread=.9, alpha=.8, blur=2.0, drift=(0, 0)):
    """Branching glowing veins (ether in rock). seeds: list of (x, y, angle_deg)."""
    rs = random.Random(seed)
    m = Image.new('L', (W, H), 0); g = ImageDraw.Draw(m)
    def walk(x, y, ang, steps, depth):
        for _ in range(steps):
            ang += rs.uniform(-spread, spread) * .6
            nx = x + math.cos(ang) * rs.uniform(2, 4) + drift[0]; ny = y + math.sin(ang) * rs.uniform(2, 4) + drift[1]
            g.line((x, y, nx, ny), fill=255, width=width)
            x, y = nx, ny
            if depth > 0 and rs.random() < .12: walk(x, y, ang + rs.choice((-1, 1)) * rs.uniform(.5, 1.0), rs.randint(3, 9), depth - 1)
    for x, y, a in seeds:
        walk(x, y, math.radians(a), rs.randint(*n_steps), 2)
    mm = np.asarray(m, np.float32) / 255
    c.paint(np.asarray(Image.fromarray((mm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255, glow_col, alpha, add=True)
    c.paint(mm, core_col, .9)


def reflect(c, y0, depth, tint, tint_a=.35, ripple=1.5, fade=.75, seed=0):
    """Mirror everything above y0 into the water below, with ripple + tint."""
    a = c.arr(); rs = np.random.RandomState(seed)
    out = a.copy()
    for k in range(1, min(depth, H - y0, y0)):
        src = a[y0 - k]
        sh = int(round(math.sin(k * .9 + rs.rand() * 2) * ripple * (.4 + k / depth)))
        row = np.roll(src, sh, axis=0)
        f = fade * (1 - k / (depth * 1.15))
        out[y0 + k] = a[y0 + k] * (1 - f) + (row * (1 - tint_a) + C(tint) * tint_a) * f
    c.put(out)
