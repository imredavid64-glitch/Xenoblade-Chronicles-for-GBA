"""Procedural pixel-art toolkit for the character art generator (numpy only, no antialiasing).

Everything is drawn at native resolution on an indexed canvas.  Geometry is defined in continuous
coordinates (pixel (i,j) covers [i,i+1]x[j,j+1], sampled at its centre) so ellipses/polygons are
symmetric about e.g. x=8.0 on a 16 px canvas.

    Pal      named 16-colour palette (index 0 transparent), snapped to RGB555
    Mat      material = (hi, base, sh, sh2, line) palette indices
    Canvas   indexed canvas + per-pixel material id; fill()/outline()/cast()
    G        geometry helper producing boolean masks (ell, poly, cap, rect, ...)
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ------------------------------------------------------------------ colour


def H(s):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def snap(c):
    r, g, b = c
    r, g, b = (r >> 3), (g >> 3), (b >> 3)
    return ((r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2))


def rgb555(c):
    r, g, b = c
    return (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)


class Mat:
    def __init__(self, mid, hi, base, sh, sh2, line):
        self.id, self.hi, self.base, self.sh, self.sh2, self.line = mid, hi, base, sh, sh2, line


class Pal:
    def __init__(self, name="pal"):
        self.name = name
        self.names = ["_"]
        self.rgb = [(0, 0, 0)]
        self.mats = []
        self.alias = {}

    def add(self, name, col):
        if isinstance(col, str):
            col = H(col)
        assert len(self.names) < 16, f"{self.name}: palette overflow at {name}"
        assert name not in self.names, name
        self.names.append(name)
        self.rgb.append(snap(col))
        return len(self.names) - 1

    def __getitem__(self, n):
        n = self.alias.get(n, n)
        return self.names.index(n)

    def mat(self, name, hi, base, sh, line, sh2=None):
        m = Mat(len(self.mats), self[hi], self[base], self[sh], self[sh2 or sh], self[line])
        self.mats.append(m)
        setattr(self, "m_" + name, m)
        return m

    def words(self):
        w = [rgb555(c) for c in self.rgb]
        w[0] = 0
        while len(w) < 16:
            w.append(0)
        return w

    def full_rgb(self):
        r = list(self.rgb)
        while len(r) < 16:
            r.append((0, 0, 0))
        return r


# ------------------------------------------------------------------ geometry


class G:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.yy, self.xx = np.mgrid[0:h, 0:w]
        self.cx = self.xx + 0.5
        self.cy = self.yy + 0.5

    def empty(self):
        return np.zeros((self.h, self.w), bool)

    def ell(self, cx, cy, rx, ry):
        return ((self.cx - cx) / rx) ** 2 + ((self.cy - cy) / ry) ** 2 <= 1.0

    def rect(self, x0, y0, x1, y1):
        """inclusive pixel bounds"""
        return (self.xx >= x0) & (self.xx <= x1) & (self.yy >= y0) & (self.yy <= y1)

    def poly(self, pts):
        """even-odd polygon in continuous coords"""
        inside = np.zeros((self.h, self.w), bool)
        n = len(pts)
        px, py = self.cx, self.cy
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if y1 == y2:
                continue
            cond = (y1 > py) != (y2 > py)
            xin = (x2 - x1) * (py - y1) / (y2 - y1) + x1
            inside ^= cond & (px < xin)
        return inside

    def cap(self, p0, p1, r0, r1=None):
        """capsule / tapered line between points with radii"""
        if r1 is None:
            r1 = r0
        x0, y0 = p0
        x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        if L2 == 0:
            t = np.zeros_like(self.cx)
        else:
            t = np.clip(((self.cx - x0) * dx + (self.cy - y0) * dy) / L2, 0, 1)
        qx, qy = x0 + t * dx, y0 + t * dy
        d = np.hypot(self.cx - qx, self.cy - qy)
        return d <= (r0 + (r1 - r0) * t)

    def pts(self, lst):
        m = self.empty()
        for x, y in lst:
            if 0 <= x < self.w and 0 <= y < self.h:
                m[y, x] = True
        return m

    def hline(self, x0, x1, y):
        return self.rect(x0, y, x1, y)


def shift(m, dx, dy):
    """out[y+dy, x+dx] = m[y, x]"""
    out = np.zeros_like(m)
    h, w = m.shape
    xs0, xs1 = max(0, -dx), min(w, w - dx)
    ys0, ys1 = max(0, -dy), min(h, h - dy)
    if xs1 <= xs0 or ys1 <= ys0:
        return out
    out[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx] = m[ys0:ys1, xs0:xs1]
    return out


def dilate4(m):
    return m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)


def erode4(m):
    return m & shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1)


def despeckle(m, minn=1):
    n = shift(m, 1, 0).astype(int) + shift(m, -1, 0) + shift(m, 0, 1) + shift(m, 0, -1)
    return m & (n >= minn)


def edge_dist(m):
    """chamfer-ish distance from each inside pixel to the outside (1 at the boundary pixels)."""
    d = np.zeros(m.shape, np.float32)
    cur = m.copy()
    k = 1
    while cur.any():
        d[cur] = k
        cur = erode4(cur)
        k += 1
    return d


# ------------------------------------------------------------------ canvas

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16.0


class Canvas:
    def __init__(self, w, h, pal):
        self.w, self.h, self.pal = w, h, pal
        self.px = np.zeros((h, w), np.uint8)
        self.mid = np.full((h, w), -1, np.int16)
        self.g = G(w, h)

    # -- basic
    def paint(self, mask, mat, tone):
        self.px[mask] = tone
        self.mid[mask] = mat.id if mat is not None else -1

    def setpx(self, x, y, col, mat=None):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y, x] = col
            if mat is not None:
                self.mid[y, x] = mat.id

    def occupied(self):
        return self.px != 0

    # -- shaded fill with top-left light
    def fill(self, mask, mat, hi=True, sh=True, hi_t=1, sh_t=1, sh_tone=None, hi_tone=None):
        mask = mask.copy()
        base = mask
        self.paint(base, mat, mat.base)
        if hi:
            hm = mask & ~shift(mask, 1, 1)
            if hi_t >= 2:
                hm |= mask & ~shift(mask, 2, 2) & (~shift(mask, 1, 0) | ~shift(mask, 0, 1) | ~shift(mask, 2, 0) | ~shift(mask, 0, 2))
            self.px[hm] = hi_tone if hi_tone is not None else mat.hi
        if sh:
            sm = mask & ~shift(mask, -1, -1)
            if sh_t >= 2:
                sm |= mask & ~shift(mask, -2, -2) & (~shift(mask, -1, 0) | ~shift(mask, 0, -1) | ~shift(mask, -2, 0) | ~shift(mask, 0, -2))
            self.px[sm] = sh_tone if sh_tone is not None else mat.sh

    def flat(self, mask, mat, tone=None):
        self.paint(mask, mat, mat.base if tone is None else tone)

    def over(self, mask, mat, tone):
        """paint only on already-occupied pixels"""
        self.paint(mask & self.occupied(), mat, tone)

    def round_fill(self, mask, mat, light=(-0.55, -0.6), ambient=0.18, dither=True, bias=0.0, levels=None):
        """pseudo-3D shading from a rounded height field derived from distance to edge.
        Tones: hi / base / sh / sh2 chosen by lambert term (4 levels)."""
        d = edge_dist(mask)
        # smooth a little
        hmax = max(d.max(), 1)
        hgt = np.sqrt(np.clip(d / hmax, 0, 1)) * min(hmax, 6.0)
        gy, gx = np.gradient(hgt)
        # normal = (-gx, -gy, 1)
        nx, ny, nz = -gx, -gy, np.ones_like(gx)
        ln = np.sqrt(nx * nx + ny * ny + nz * nz)
        lx, ly = light
        lz = np.sqrt(max(0.0, 1 - lx * lx - ly * ly))
        lam = (nx * lx + ny * ly + nz * lz) / ln
        lam = lam + bias
        if dither:
            thr = np.tile(BAYER4, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w] * 0.18 - 0.09
            lam = lam + thr
        tones = np.full(mask.shape, mat.base, np.uint8)
        tones[lam > 0.93] = mat.hi
        tones[lam < 0.70] = mat.sh
        tones[lam < 0.45] = mat.sh2
        self.paint(mask, mat, mat.base)
        self.px[mask] = tones[mask]

    def cast(self, mask, dx=0, dy=1, onto=None):
        """cast a shadow of `mask` shifted by (dx,dy): occupied pixels outside mask become their material's sh"""
        sm = shift(mask, dx, dy) & ~mask & self.occupied()
        ys, xs = np.nonzero(sm)
        for y, x in zip(ys, xs):
            mid = self.mid[y, x]
            if mid < 0:
                continue
            if onto is not None and mid not in [m.id for m in onto]:
                continue
            m = self.pal.mats[mid]
            if self.px[y, x] in (m.hi, m.base):
                self.px[y, x] = m.sh

    def edge_line(self, mask, color_of_mat=True, only_on=None):
        """inner line: boundary pixels of `mask` that sit over other occupied material become the mat's line colour"""
        b = mask & ~erode4(mask)
        ys, xs = np.nonzero(b)
        for y, x in zip(ys, xs):
            m = self.mid[y, x]
            if m >= 0:
                self.px[y, x] = self.pal.mats[m].sh2

    def outline(self, diag=False, prefer=None):
        occ = self.occupied()
        nb = dilate4(occ)
        if diag:
            nb |= shift(occ, 1, 1) | shift(occ, -1, 1) | shift(occ, 1, -1) | shift(occ, -1, -1)
        ring = nb & ~occ
        ys, xs = np.nonzero(ring)
        newpx = self.px.copy()
        newmid = self.mid.copy()
        for y, x in zip(ys, xs):
            best = None
            for dx, dy in ((0, 1), (-1, 0), (1, 0), (0, -1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                if dx and dy and not diag:
                    continue
                xx, yy = x + dx, y + dy
                if 0 <= xx < self.w and 0 <= yy < self.h and occ[yy, xx]:
                    m = self.mid[yy, xx]
                    if m >= 0:
                        pr = 0 if prefer is None else (1 if m in prefer else 0)
                        if best is None or pr > best[0]:
                            best = (pr, m)
            if best is None:
                continue
            newpx[y, x] = self.pal.mats[best[1]].line
            newmid[y, x] = -2
        self.px, self.mid = newpx, newmid

    def result(self):
        return self.px.copy()


# ------------------------------------------------------------------ preview helpers


def idx_to_rgba(idx, pal_rgb):
    idx = np.asarray(idx)
    out = np.zeros(idx.shape + (4,), np.uint8)
    p = np.array(pal_rgb, np.uint8)
    out[..., :3] = p[idx]
    out[..., 3] = np.where(idx == 0, 0, 255)
    return Image.fromarray(out, "RGBA")


_FONT = None


def font():
    global _FONT
    if _FONT is None:
        try:
            _FONT = ImageFont.load_default()
        except Exception:
            _FONT = None
    return _FONT


def contact_sheet(items, path, scale=4, cols=8, bg=(255, 0, 255), pad=3, label_h=10, cell=None):
    """items: list of (label, PIL RGBA).  Writes a labelled grid, nearest-upscaled."""
    w = max(i.width for _, i in items)
    h = max(i.height for _, i in items)
    if cell:
        w, h = cell
    rows = (len(items) + cols - 1) // cols
    cw, ch = w * scale + pad * 2, h * scale + label_h + pad * 2
    sheet = Image.new("RGB", (cols * cw, rows * ch), bg)
    d = ImageDraw.Draw(sheet)
    for k, (lab, im) in enumerate(items):
        x0, y0 = (k % cols) * cw, (k // cols) * ch
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        sheet.paste(big, (x0 + pad, y0 + pad + label_h), big)
        d.text((x0 + pad, y0 + 1), lab, fill=(255, 255, 255), font=font())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)
    return sheet


def save_gif(frames, path, scale=6, ms=150, bg=(120, 150, 110)):
    ims = []
    for f in frames:
        im = Image.new("RGB", (f.width, f.height), bg)
        im.paste(f, (0, 0), f)
        ims.append(im.resize((im.width * scale, im.height * scale), Image.NEAREST))
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=ms, loop=0)
