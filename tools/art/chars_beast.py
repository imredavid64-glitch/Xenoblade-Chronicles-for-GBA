"""Creature enemies, 64x64 x4 frames (idle0, idle1, attack, hurt), all facing left (towards the party):
bunnit, plant (piranha), arachno, antol, spore, dino, fog (fog beast)."""
import numpy as np
from chars_kit import Pal, Canvas, G
from chars_mech import part


class BPose:
    def __init__(self, **kw):
        self.dx = 0.0
        self.dy = 0.0
        self.sq = 0.0            # vertical squash in px
        self.open = 0.0          # mouth / attack, 0..1
        self.hurt = False
        self.__dict__.update(kw)


# name: (outline, body hi/base/shade, accent hi/base/shade, dark, eye hi/base/glow, extra hi/base/shade)
COLS = {
    "bunnit":  ("#3a2418", "#f0d4a4", "#c89460", "#8c5c3c", "#ffc4c8", "#e88c9c", "#a8506c", "#5c3820",
                "#ffffff", "#2a1818", "#ff5c4c", "#fff8ec", "#e8dcc8", "#b4a48c"),
    "plant":   ("#14301c", "#9cdc5c", "#4ca83c", "#2c7034", "#ff9c8c", "#d8344c", "#8c1c3c", "#1c4824",
                "#fff4a0", "#ffc830", "#e88418", "#ffffff", "#f0f0dc", "#a8b49c"),
    "arachno": ("#1c1030", "#a888d8", "#6c50a8", "#403070", "#ffd468", "#f09c30", "#a85c20", "#241844",
                "#ffe8e8", "#ff3c54", "#b01840", "#f4f0ff", "#d0c8e4", "#8c84a8"),
    "antol":   ("#301410", "#f08454", "#c4502c", "#843020", "#ffd88c", "#e8a038", "#a86020", "#401c14",
                "#ffffff", "#201010", "#ff4430", "#fff0d0", "#e0c898", "#a08860"),
    "spore":   ("#2c1840", "#d89cf0", "#a060c8", "#683c98", "#fff0b8", "#f0c868", "#b88430", "#34204c",
                "#ffffff", "#201030", "#ff7cc0", "#fff4e4", "#e8d8c4", "#b0a090"),
    "dino":    ("#102c28", "#7cd4a0", "#3c9c78", "#246450", "#ffe8a0", "#f0b450", "#b07828", "#163c34",
                "#fff6c0", "#ffd028", "#e87818", "#ffffff", "#f0f0e0", "#a8b0a0"),
    "fog":     ("#101830", "#b4c4e0", "#6c84b4", "#40548c", "#e0f4ff", "#88c0f0", "#4c80c0", "#1c2848",
                "#ffffff", "#74f0ff", "#2c9cd0", "#dce8ff", "#a8b8d8", "#6c7ca4"),
}


def beast_pal(kind):
    v = COLS[kind]
    names = ["ol", "b_h", "b", "b_s", "a_h", "a", "a_s", "d", "e_h", "e", "e_g", "x_h", "x", "x_s"]
    P = Pal("e_" + kind)
    for n, col in zip(names, v):
        P.add(n, col)
    P.mat("body", "b_h", "b", "b_s", "ol", "d")
    P.mat("acc", "a_h", "a", "a_s", "ol", "a_s")
    P.mat("dark", "b_s", "d", "d", "ol", "ol")
    P.mat("eye", "e_h", "e", "e_g", "ol", "e_g")
    P.mat("xtra", "x_h", "x", "x_s", "ol", "x_s")
    return P


def eye(c, g, P, x, y, r, p, glow=False):
    if p.hurt:
        c.flat(g.cap((x - r, y - r * 0.6), (x + r, y + r * 0.6), 0.8), P.m_dark, P["ol"])
        return
    if glow:
        c.flat(g.ell(x, y, r + 1.4, r + 1.0), P.m_eye, P["e_g"])
    c.flat(g.ell(x, y, r, r * 1.05), P.m_eye, P["e"])
    c.flat(g.ell(x - r * 0.3, y - r * 0.3, r * 0.45, r * 0.45), P.m_eye, P["e_h"])


def d_bunnit(c, g, P, p):
    cx = 32 + p.dx
    ry = 13 - p.sq
    cy = 55 - ry + p.dy
    for fx, rx in ((cx - 6, 6), (cx + 12, 7.5)):
        part(c, g.ell(fx, 56.5, rx, 3.4), P.m_xtra)
    part(c, g.ell(cx + 19, cy + 1, 5.5, 5.5), P.m_xtra)
    part(c, g.ell(cx + 2, cy, 17, ry), P.m_body)
    c.flat(g.ell(cx - 1, cy + ry * 0.45, 10, ry * 0.5) & c.occupied(), P.m_xtra, P["x"])
    hx, hy = cx - 12, cy - 5 + p.open * 1.5
    for ex, ey in ((hx + 4, hx + 7 - p.open * 3), (hx - 2, hx - 6 - p.open * 3)):
        top = (ey, cy - 30 + p.hurt * 6 + p.dy)
        ear = g.cap((ex, hy - 6), top, 3.6, 2.6)
        part(c, ear, P.m_body)
        c.flat(g.cap((ex, hy - 8), (top[0], top[1] + 3), 1.4, 1.0) & ear, P.m_acc, P["a"])
    part(c, g.ell(hx, hy, 10.5, 9.2), P.m_body)
    part(c, g.ell(hx - 5, hy + 4, 6.0, 4.4), P.m_xtra)
    c.flat(g.ell(hx - 9.5, hy + 1.5, 1.8, 1.4), P.m_acc, P["a_s"])
    eye(c, g, P, hx - 3.5, hy - 2, 2.3, p)
    if p.open > 0.5:
        c.flat(g.rect(int(hx - 9), int(hy + 4), int(hx - 5), int(hy + 7)), P.m_dark, P["d"])
        c.flat(g.rect(int(hx - 8), int(hy + 4), int(hx - 7), int(hy + 5)), P.m_xtra, P["x_h"])
        c.flat(g.rect(int(hx - 6), int(hy + 4), int(hx - 5), int(hy + 5)), P.m_xtra, P["x_h"])
    c.outline()


def d_plant(c, g, P, p):
    cx = 32 + p.dx
    sw = p.sq * 0.4
    for sd in (-1, 1):
        lf = g.poly([(cx + sd * 3, 58), (cx + sd * 20, 48 + p.dy), (cx + sd * 25, 55), (cx + sd * 10, 60)])
        part(c, lf, P.m_dark)
    stem = g.cap((cx + 4, 58), (cx + 2 + sw, 36 + p.dy + p.sq), 5.2, 4.4)
    part(c, stem, P.m_body)
    hx, hy = cx - 4, 28 + p.dy + p.sq
    part(c, g.ell(hx + 3, hy, 17, 14 - p.sq * 0.5), P.m_body)
    for k in range(3):
        c.flat(g.ell(hx + 8 + k * 4, hy - 7 + k * 3, 2.0, 2.0) & c.occupied(), P.m_acc, P["a_h"])
    mo = 5.0 + p.open * 6.0
    mouth = g.ell(hx - 9, hy + 2, 9.5, mo)
    c.flat(mouth & c.occupied(), P.m_acc, P["a_s"])
    c.flat(g.ell(hx - 8, hy + 4 + p.open * 2, 6.0, mo * 0.5) & mouth, P.m_acc, P["a"])
    for i in range(4):
        tx = hx - 17 + i * 4.2
        c.flat(g.poly([(tx, hy + 2 - mo), (tx + 3, hy + 2 - mo), (tx + 1.5, hy + 5 - mo)]) & mouth, P.m_xtra, P["x_h"])
        c.flat(g.poly([(tx + 1, hy + 2 + mo), (tx + 4, hy + 2 + mo), (tx + 2.5, hy - 1 + mo)]) & mouth, P.m_xtra, P["x_h"])
    eye(c, g, P, hx + 1, hy - 7, 2.6, p)
    c.outline()


def d_spore(c, g, P, p):
    cx = 32 + p.dx
    sq = p.sq
    for sd in (-1, 1):
        part(c, g.ell(cx + sd * 6.5, 56.5, 5.2, 3.2), P.m_xtra)
    part(c, g.ell(cx, 45 + p.dy + sq * 0.5, 11, 12 - sq * 0.5), P.m_xtra)
    cap = g.ell(cx, 31 + p.dy + sq, 22, 18 - sq) & g.rect(0, 0, 63, int(36 + p.dy + sq))
    part(c, cap, P.m_body)
    c.flat(g.rect(int(cx - 21), int(35 + p.dy + sq), int(cx + 21), int(36 + p.dy + sq)) & cap, P.m_dark, P["b_s"])
    for sx, sy, r in ((-10, 24, 4.0), (6, 20, 3.4), (14, 29, 2.6), (-3, 29, 2.2)):
        c.flat(g.ell(cx + sx, sy + p.dy + sq, r, r) & cap, P.m_xtra, P["x_h"])
    for sd in (-1, 1):
        eye(c, g, P, cx + sd * 4.5 - 2, 44 + p.dy + sq * 0.5, 2.2, p)
    my = 51 + p.dy + sq * 0.5
    c.flat(g.ell(cx - 2, my, 3.4 + p.open * 1.0, 1.4 + p.open * 2.2), P.m_dark, P["d"])
    if p.open > 0.5:
        for ox, oy in ((-24, 30), (-28, 40), (-20, 46)):
            c.flat(g.ell(cx + ox, oy, 2.4, 2.4), P.m_acc, P["e_g"])
    c.outline()


def d_arachno(c, g, P, p):
    cx = 32 + p.dx
    dy = p.dy + p.sq * 0.5
    for i in range(4):
        x0 = cx - 8 + i * 6
        sp = (i - 1.5)
        knee = (x0 + sp * 7 + (-2 if i < 2 else 2), 24 + dy)
        foot = (x0 + sp * 12 + (-2 if i < 2 else 2), 58)
        part(c, g.cap((x0, 40 + dy), knee, 2.4, 2.0), P.m_dark, edge=False)
        part(c, g.cap(knee, foot, 2.0, 1.2), P.m_dark, edge=False)
    part(c, g.ell(cx + 11, 37 + dy, 14, 12 - p.sq * 0.5), P.m_body)
    c.flat(g.cap((cx + 4, 30 + dy), (cx + 18, 44 + dy), 1.6) & c.occupied(), P.m_acc, P["a"])
    c.flat(g.cap((cx + 12, 27 + dy), (cx + 20, 36 + dy), 1.2) & c.occupied(), P.m_acc, P["a"])
    hx, hy = cx - 10, 41 + dy
    part(c, g.ell(hx, hy, 9.5, 8.2), P.m_body)
    for ex, ey, r in ((hx - 4, hy - 3, 1.9), (hx + 0.5, hy - 4.5, 1.6), (hx - 6.5, hy + 0.5, 1.4)):
        eye(c, g, P, ex, ey, r, p, glow=False)
    sp = 1.0 + p.open * 3.0
    for sd in (0, 1):
        fx = hx - 8 + sd * 3
        part(c, g.cap((fx, hy + 4), (fx - 1, hy + 7 + sp), 1.9, 0.7), P.m_xtra, edge=False)
    c.outline()


def d_antol(c, g, P, p):
    cx = 32 + p.dx
    dy = p.dy + p.sq * 0.5
    for i in range(3):
        x0 = cx - 4 + i * 6
        sp = i - 1
        knee = (x0 + sp * 5, 30 + dy + (2 if i == 1 else 0))
        foot = (x0 + sp * 11, 58)
        part(c, g.cap((x0, 42 + dy), knee, 2.3, 1.8), P.m_dark, edge=False)
        part(c, g.cap(knee, foot, 1.8, 1.0), P.m_dark, edge=False)
    part(c, g.ell(cx + 16, 44 + dy, 12, 10 - p.sq * 0.4), P.m_body)
    c.flat(g.cap((cx + 8, 38 + dy), (cx + 8, 50 + dy), 0.9) & c.occupied(), P.m_dark, P["b_s"])
    c.flat(g.cap((cx + 15, 36 + dy), (cx + 15, 52 + dy), 0.9) & c.occupied(), P.m_dark, P["b_s"])
    part(c, g.ell(cx, 41 + dy, 7.5, 6.2), P.m_body)
    hx, hy = cx - 14, 38 + dy
    part(c, g.ell(hx, hy, 8.4, 7.4), P.m_body)
    for sd in (-1, 1):
        ax = hx + sd * 2 - 3
        part(c, g.cap((ax, hy - 5), (ax - 5 + sd * 3, 17 + dy - p.open * 2), 1.1, 0.8), P.m_dark, edge=False)
    eye(c, g, P, hx - 3, hy - 2, 2.1, p)
    o = p.open * 3.0
    for sd in (-1, 1):
        part(c, g.poly([(hx - 7, hy + 3 + sd * (1.5 + o)), (hx - 14 - o, hy + 4 + sd * (3 + o * 1.4)),
                        (hx - 6, hy + 5 + sd * (2.5 + o))]), P.m_xtra, edge=False)
    c.outline()


def d_dino(c, g, P, p):
    cx = 32 + p.dx
    dy = p.dy + p.sq * 0.4
    tail = g.cap((cx + 10, 34 + dy), (cx + 30, 47 + dy), 7.5, 1.6)
    part(c, tail, P.m_body)
    for off in (8, 0):
        lx = cx + 1 + off
        part(c, g.ell(lx, 47 + dy, 8.5, 9.5), P.m_body)
        part(c, g.cap((lx - 1, 50 + dy), (lx - 3, 56), 3.8, 2.8), P.m_body)
        part(c, g.ell(lx - 7, 58.3, 7.6, 2.8), P.m_dark)
    part(c, g.ell(cx + 4, 36 + dy, 17, 13 - p.sq * 0.5), P.m_body)
    c.flat(g.ell(cx - 1, 41 + dy, 11, 7) & c.occupied(), P.m_acc, P["a_h"])
    for k in range(4):
        sx = cx + 2 + k * 5
        part(c, g.poly([(sx, 25 + dy + k * 0.8), (sx + 4, 25 + dy + k * 0.8), (sx + 2, 19 + dy + k * 0.8)]), P.m_acc, edge=False)
    part(c, g.cap((cx - 8, 33 + dy), (cx - 15, 19 + dy), 6.2, 5.0), P.m_body)
    part(c, g.cap((cx - 6, 40 + dy), (cx - 12, 45 + dy), 2.2, 1.6), P.m_body)
    hx, hy = cx - 19, 15 + dy
    part(c, g.ell(hx + 1, hy, 9, 6.6), P.m_body)
    jo = p.open * 5.0
    part(c, g.ell(hx - 4, hy + 5 + jo, 8.2, 3.0), P.m_body)
    c.flat(g.rect(int(hx - 9), int(hy + 2), int(hx + 2), int(hy + 4 + jo)) & ~c.occupied(), P.m_dark, P["d"])
    for k in range(3):
        c.flat(g.poly([(hx - 10 + k * 3, hy + 3), (hx - 8 + k * 3, hy + 3), (hx - 9 + k * 3, hy + 6)]), P.m_xtra, P["x_h"])
    eye(c, g, P, hx + 1, hy - 2, 2.2, p)
    c.outline()


def d_fog(c, g, P, p):
    cx = 32 + p.dx
    dy = p.dy + p.sq * 0.4
    for k in range(7):
        c.flat(g.ell(cx - 14 + k * 5, 59, 4.4, 1.9), P.m_xtra, P["x_s"])
    for lx, back in ((cx - 12, 0), (cx - 6, 1), (cx + 12, 0), (cx + 18, 1)):
        m = P.m_dark if back else P.m_body
        part(c, g.cap((lx, 44 + dy), (lx - 1, 57), 5.4, 4.0), m)
        part(c, g.ell(lx - 1.5, 58, 5.6, 2.4), P.m_dark)
    part(c, g.ell(cx + 5, 36 + dy, 20, 13 - p.sq * 0.5), P.m_body)
    c.flat(g.ell(cx + 2, 42 + dy, 14, 6) & c.occupied(), P.m_xtra, P["x_s"])
    for k in range(5):
        sx = cx - 8 + k * 6
        part(c, g.poly([(sx, 26 + dy), (sx + 5, 26 + dy), (sx + 2.5, 17 + dy - (k % 2) * 3)]), P.m_dark, edge=False)
    hx, hy = cx - 18, 30 + dy + p.open * 1.5
    part(c, g.cap((cx - 9, 32 + dy), (hx + 3, hy), 7.0, 6.2), P.m_body)
    part(c, g.ell(hx, hy, 9, 8), P.m_body)
    part(c, g.ell(hx - 7, hy + 3, 5.6, 3.6 + p.open * 2), P.m_dark)
    for sd in (-1, 1):
        horn = g.cap((hx + 1 + sd * 3, hy - 6), (hx - 4 + sd * 8, hy - 16 - (sd > 0) * 3), 2.4, 0.7)
        part(c, horn, P.m_acc, edge=False)
    eye(c, g, P, hx - 3, hy - 2, 2.3, p, glow=True)
    if p.open > 0.5:
        for k in range(3):
            c.flat(g.poly([(hx - 11 + k * 3, hy + 3), (hx - 9 + k * 3, hy + 3), (hx - 10 + k * 3, hy + 6)]), P.m_xtra, P["x_h"])
    c.outline()


DRAW = {"bunnit": d_bunnit, "plant": d_plant, "arachno": d_arachno, "antol": d_antol,
        "spore": d_spore, "dino": d_dino, "fog": d_fog}


def beast_poses():
    F = BPose
    return [F(), F(dy=1.0, sq=1.5), F(dx=-5.0, open=1.0, sq=-1.0), F(dx=3.0, dy=1.0, sq=2.0, hurt=True)]


def render_beast(kind):
    P = beast_pal(kind)
    frames = []
    for p in beast_poses():
        c = Canvas(64, 64, P)
        DRAW[kind](c, c.g, P, p)
        frames.append(c.result())
    return frames, P
