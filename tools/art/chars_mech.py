"""Mechon enemies, 64x64 x4 frames (idle0, idle1, attack, hurt): M71, M71 elite, Faced Mechon."""
import numpy as np
from chars_kit import Pal, Canvas, G, shift, dilate4, erode4
from chars_battle import wdir


class MPose:
    def __init__(self, **kw):
        self.dx = 0.0
        self.dy = 0.0
        self.lean = 0.0          # upper body x shift
        self.sword = (54.0, 37.0, 25.0)   # hand x, y, blade angle (deg, 0=up, +cw)
        self.sword_len = 30.0
        self.larm = (11.0, 40.0)
        self.eye = 1.0           # 0 dim, 1 normal, 2 flash
        self.hurt = False
        self.squat = 0.0
        self.__dict__.update(kw)


def part(c, mask, mat, edge=True, **kw):
    prev = c.occupied().copy()
    c.round_fill(mask, mat, **kw)
    if edge:
        bnd = mask & ~erode4(mask)
        c.px[bnd & dilate4(prev & ~mask)] = mat.sh2


def mech_pal(kind):
    if kind == "m71":
        cols = [("ol", "#2a2638"), ("st_h", "#e4ebf4"), ("st", "#a0acc2"), ("st_s", "#68739a"), ("st_d", "#42496c"),
                ("jt", "#34364e"), ("jt_h", "#585c7e"),
                ("ey_h", "#fff6a8"), ("ey", "#ffb82c"), ("ey_g", "#e8701c"),
                ("bl_h", "#f4fbff"), ("bl", "#b8d0e8"), ("bl_s", "#6c88b0"), ("tr", "#d8562c"), ("tr_s", "#8e2c30")]
    elif kind == "elite":
        cols = [("ol", "#241c34"), ("st_h", "#e0d4f4"), ("st", "#9c88c8"), ("st_s", "#69559c"), ("st_d", "#3e3070"),
                ("jt", "#2c2644"), ("jt_h", "#524a78"),
                ("ey_h", "#ffd0c8"), ("ey", "#ff4458"), ("ey_g", "#b01c40"),
                ("bl_h", "#fdf0ff"), ("bl", "#d0b4e8"), ("bl_s", "#7c5cac"), ("tr", "#f2c84c"), ("tr_s", "#a8742c")]
    else:  # faced
        cols = [("ol", "#2a1c2c"), ("st_h", "#fbf2ec"), ("st", "#d8ccd0"), ("st_s", "#9c8ca8"), ("st_d", "#5e4e78"),
                ("jt", "#2e2440"), ("jt_h", "#54486e"),
                ("ey_h", "#ffe0c0"), ("ey", "#ff5030"), ("ey_g", "#b82030"),
                ("bl_h", "#fff6e8"), ("bl", "#e4c8a8"), ("bl_s", "#a8784c"), ("tr", "#f0b83c"), ("tr_s", "#9c5c24")]
    P = Pal("e_" + kind)
    for n, col in cols:
        P.add(n, col)
    P.mat("body", "st_h", "st", "st_s", "ol", "st_d")
    P.mat("joint", "jt_h", "jt", "jt", "ol", "ol")
    P.mat("trim", "tr", "tr", "tr_s", "ol", "tr_s")
    P.mat("eye", "ey_h", "ey", "ey_g", "ol", "ey_g")
    P.mat("blade", "bl_h", "bl", "bl_s", "ol", "bl_s")
    P.mat("dark", "st_s", "st_d", "jt", "ol", "ol")
    return P


def draw_mech(kind, pose):
    P = mech_pal(kind)
    c = Canvas(64, 64, P)
    g = c.g
    faced = kind == "faced"
    elite = kind == "elite"
    cx = 32.0 + pose.dx
    dy = pose.dy
    lean = pose.lean
    sq = pose.squat
    ty = 18 + dy + sq              # shoulder line
    hy = 40 + dy + sq              # hip line
    sc = 1.08 if faced else 1.0
    sw = 17 * sc                   # half shoulder width

    # ---- legs
    for sd in (-1, 1):
        lx = cx + sd * 8.5
        fx = cx + sd * (10.5 + (1.5 if pose.hurt else 0))
        leg = g.cap((lx, hy + 2), (fx, 54 + dy * 0.3), 6.0 * (sc ** 0.5), 5.0)
        part(c, leg, P.m_body)
        knee = g.ell(lx + sd * 0.8, hy + 9, 5.6, 3.2)
        part(c, knee, P.m_dark)
        foot = g.ell(fx + sd * 1.2, 59.5, 8.6 * sc, 4.4)
        part(c, foot, P.m_body)
        toe = g.ell(fx + sd * 1.2, 61.0, 7.0 * sc, 1.6)
        c.flat(toe & c.occupied(), P.m_joint, P["jt"])
    # ---- pelvis / waist
    pel = g.ell(cx + lean * 0.3, hy - 0.5, 11.5 * sc, 5.4)
    part(c, pel, P.m_joint)
    waist = g.ell(cx + lean * 0.5, hy - 4.5, 8.0 * sc, 4.0)
    part(c, waist, P.m_dark)
    # ---- left arm (viewer left)
    lsx, lsy = cx + lean - sw + 1.5, ty + 4
    lhx, lhy = pose.larm[0] + pose.dx, pose.larm[1] + dy + sq
    arm_l = g.cap((lsx, lsy), (lhx, lhy), 5.0 * sc, 4.2 * sc)
    part(c, arm_l, P.m_body)
    elb = g.ell((lsx + lhx) / 2, (lsy + lhy) / 2 + 1, 4.6, 3.0)
    part(c, elb, P.m_joint)
    fist = g.ell(lhx, lhy + 3.5, 5.0, 4.4)
    part(c, fist, P.m_dark)
    for k in (-2.0, 0.0, 2.0):
        claw = g.cap((lhx + k, lhy + 5), (lhx + k * 1.3, lhy + 9.2), 1.2, 0.5)
        part(c, claw, P.m_body, edge=False)
    # ---- torso
    tor = g.poly([(cx + lean - sw + 3, ty), (cx + lean + sw - 3, ty), (cx + lean + sw, ty + 4),
                  (cx + 11.5 * sc, hy - 5), (cx - 11.5 * sc, hy - 5), (cx + lean - sw, ty + 4)])
    part(c, tor, P.m_body)
    core = g.ell(cx + lean, ty + 9.5, 4.8, 4.2)
    part(c, core, P.m_joint)
    glow = g.ell(cx + lean, ty + 9.5, 2.5, 2.2)
    c.flat(glow, P.m_eye, P["ey_g"] if not pose.hurt else P["ey"])
    for k in range(3):
        y = int(ty + 16 + k * 2.6)
        v = g.rect(int(cx + lean - 7 * sc), y, int(cx + lean + 6 * sc), y) & tor
        c.flat(v, P.m_dark, P["st_d"])
    band = g.rect(int(cx - 11 * sc), int(hy - 8), int(cx + 11 * sc), int(hy - 7)) & tor
    c.flat(band, P.m_trim, P["tr"])
    # ---- head
    hx = cx + lean + 0.5
    hcy = ty - 7.5
    head = g.ell(hx, hcy, 10.2 * sc, 8.6 * sc)
    visor = g.ell(hx, hcy + 1.0, 8.0 * sc, 4.2 * sc) & g.rect(0, int(hcy - 1.5), 63, int(hcy + 5))
    if faced:
        hood = g.ell(hx, hcy - 1, 11.6, 9.8)
        part(c, hood, P.m_dark)
        face = g.poly([(hx - 7.0, hcy - 3.5), (hx + 7.0, hcy - 3.5), (hx + 6.6, hcy + 3.5), (hx + 2.8, hcy + 8.6),
                       (hx - 2.8, hcy + 8.6), (hx - 6.6, hcy + 3.5)])
        part(c, face, P.m_body)
        for sd in (-1, 1):
            br = g.cap((hx + sd * 1.6, hcy + 0.2), (hx + sd * 6.0, hcy - 1.8), 0.8)
            c.flat(br & face, P.m_dark, P["st_d"])
            ey = g.cap((hx + sd * 2.2, hcy + 1.9), (hx + sd * 5.0, hcy + 1.2), 0.9)
            c.flat(ey, P.m_eye, P["ey_h"] if pose.eye > 1.5 else P["ey"])
        c.flat(g.rect(int(hx - 1), int(hcy + 3), int(hx), int(hcy + 6)) & face, P.m_dark, P["st_s"])
        c.flat(g.rect(int(hx - 2), int(hcy + 6), int(hx + 1), int(hcy + 6)) & face, P.m_dark, P["st_d"])
        for sd in (-1, 1):
            horn = g.poly([(hx + sd * 7.0, hcy - 6.5), (hx + sd * 13.5, hcy - 15), (hx + sd * 10.0, hcy - 3.5)])
            part(c, horn, P.m_trim)
    else:
        part(c, head, P.m_body)
        part(c, visor, P.m_joint)
        er = 2.9 if pose.eye > 0 else 2.2
        halo = g.ell(hx, hcy + 1.4, er + 2.2, er + 1.4) & visor
        c.flat(halo, P.m_eye, P["ey_g"] if pose.eye > 0.5 else P["jt_h"])
        eye = g.ell(hx, hcy + 1.4, er, er * 0.85)
        c.flat(eye, P.m_eye, P["ey"] if pose.eye < 1.5 else P["ey_h"])
        hl = g.ell(hx - 0.8, hcy + 0.7, er * 0.5, er * 0.4)
        c.flat(hl, P.m_eye, P["ey_h"])
        for sd in (-1, 1):
            ear = g.ell(hx + sd * 10.4 * sc, hcy + 1, 2.2, 3.4)
            part(c, ear, P.m_dark)
        if elite:
            cr = g.poly([(hx - 2, hcy - 7), (hx + 2, hcy - 7), (hx + 1, hcy - 15), (hx - 1, hcy - 15)])
            part(c, cr, P.m_trim)
            for sd in (-1, 1):
                sp = g.poly([(hx + sd * 7.5, hcy - 5), (hx + sd * 12, hcy - 13), (hx + sd * 10, hcy - 3)])
                part(c, sp, P.m_trim)
        else:
            ant = g.cap((hx + 7.5, hcy - 5), (hx + 10.5, hcy - 12), 0.9)
            c.flat(ant, P.m_dark, P["st_d"])
    # ---- shoulders
    for sd in (-1, 1):
        pcx = cx + lean + sd * (sw - 1.5)
        pad = g.ell(pcx, ty + 2.5, 8.6 * sc, 6.6 * sc)
        part(c, pad, P.m_body)
        trimr = pad & ~g.ell(pcx, ty + 2.5, 6.4 * sc, 4.6 * sc) & (g.cy > ty + 5)
        c.flat(trimr & c.occupied(), P.m_trim, P["tr"])
        if elite or faced:
            sp = g.poly([(cx + lean + sd * (sw + 2), ty - 2), (cx + lean + sd * (sw + 8.5), ty - 9), (cx + lean + sd * (sw - 4), ty - 4.5)])
            part(c, sp, P.m_trim)
    # ---- sword arm (viewer right)
    rsx, rsy = cx + lean + sw - 1.5, ty + 4
    hx2, hy2, ang = pose.sword
    hx2 += pose.dx
    hy2 += dy + sq
    arm_r = g.cap((rsx, rsy), (hx2, hy2), 5.0 * sc, 4.4 * sc)
    part(c, arm_r, P.m_body)
    elb = g.ell((rsx + hx2) / 2, (rsy + hy2) / 2 + 1, 4.6, 3.0)
    part(c, elb, P.m_joint)
    hand = g.ell(hx2, hy2, 4.6, 4.0)
    part(c, hand, P.m_dark)
    dxv, dyv = wdir(ang)
    nxv, nyv = -dyv, dxv
    L = pose.sword_len * (1.12 if faced else 1.0)
    w0 = 4.0 if not faced else 4.6
    bl = g.poly([(hx2 + dxv * 3 + nxv * w0, hy2 + dyv * 3 + nyv * w0),
                 (hx2 + dxv * (L - 6) + nxv * (w0 - 0.6), hy2 + dyv * (L - 6) + nyv * (w0 - 0.6)),
                 (hx2 + dxv * L, hy2 + dyv * L),
                 (hx2 + dxv * (L - 6) - nxv * (w0 - 0.6), hy2 + dyv * (L - 6) - nyv * (w0 - 0.6)),
                 (hx2 + dxv * 3 - nxv * w0, hy2 + dyv * 3 - nyv * w0)])
    part(c, bl, P.m_blade, edge=False)
    ctr = g.cap((hx2 + dxv * 5, hy2 + dyv * 5), (hx2 + dxv * (L - 5), hy2 + dyv * (L - 5)), 0.7) & bl
    c.px[ctr] = P["bl_s"]
    gd = g.cap((hx2 + dxv * 3 + nxv * 6, hy2 + dyv * 3 + nyv * 6), (hx2 + dxv * 3 - nxv * 6, hy2 + dyv * 3 - nyv * 6), 1.6)
    part(c, gd, P.m_trim, edge=False)
    part(c, hand, P.m_dark, edge=False)
    c.outline()
    return c.result()


def mech_poses():
    F = MPose
    return [
        F(),
        F(dy=1.0, larm=(11.0, 41.0), sword=(54.0, 38.0, 22.0)),
        F(lean=-3.0, squat=1.0, sword=(46.0, 8.0, 150.0), sword_len=34, larm=(10.0, 38.0), eye=2),
        F(lean=3.0, dx=1.5, dy=1.0, hurt=True, sword=(55.0, 44.0, 170.0), sword_len=22, larm=(8.0, 28.0), eye=0),
    ]


def render_mech(kind):
    return [draw_mech(kind, p) for p in mech_poses()], mech_pal(kind)


# recoloured boss variants: (shape kind, {palette name: hex})
VARIANTS = {
    "apes":   ("elite", {"st_h": "#e0f4f8", "st": "#74c0d0", "st_s": "#3c8098", "st_d": "#1c4458", "jt": "#18303c", "jt_h": "#34607c",
                         "ey_h": "#f0ffe0", "ey": "#7cf0a0", "ey_g": "#2c9c60", "tr": "#e8e0a0", "tr_s": "#988c48"}),
    "tele":   ("faced", {"st_h": "#fff8ff", "st": "#e4d0f4", "st_s": "#a888d0", "st_d": "#684c94", "jt": "#3c2c60", "jt_h": "#6c5c98",
                         "ey_h": "#ffffff", "ey": "#c8a0ff", "ey_g": "#7048c0", "tr": "#9ce8ff", "tr_s": "#4c90b8"}),
    "xord":   ("faced", {"st_h": "#f0c8c8", "st": "#a84850", "st_s": "#6c2438", "st_d": "#3c1428", "jt": "#201018", "jt_h": "#483040",
                         "ey_h": "#ffe0a0", "ey": "#ffc020", "ey_g": "#c06010", "tr": "#2c2430", "tr_s": "#141018"}),
    "metal":  ("faced", {"st_h": "#e8f0e4", "st": "#9cac98", "st_s": "#5c705c", "st_d": "#2c402c", "jt": "#1c2c1c", "jt_h": "#3c543c",
                         "ey_h": "#f0ffe0", "ey": "#a0ff40", "ey_g": "#40a010", "tr": "#c0c8b0", "tr_s": "#707c60"}),
    "egil":   ("elite", {"st_h": "#d0c0e0", "st": "#6c5894", "st_s": "#40306c", "st_d": "#201440", "jt": "#140c28", "jt_h": "#382c58",
                         "ey_h": "#ffd0f8", "ey": "#ff40d0", "ey_g": "#a01890", "tr": "#8c7cb0", "tr_s": "#48386c"}),
    "zanza":  ("faced", {"st_h": "#fffce8", "st": "#f4e4a0", "st_s": "#c0a050", "st_d": "#705c28", "jt": "#403018", "jt_h": "#78602c",
                         "ey_h": "#ffffff", "ey": "#ffffff", "ey_g": "#e8d070", "tr": "#ffffff", "tr_s": "#c8b878",
                         "bl_h": "#ffffff", "bl": "#fff0a0", "bl_s": "#d8a830"}),
}


def render_variant(name):
    import copy
    from chars_kit import H, snap
    base, ov = VARIANTS[name]
    frames, P = render_mech(base)
    P = copy.deepcopy(P)
    P.name = "e_" + name
    for n, col in ov.items():
        P.rgb[P.names.index(n)] = snap(H(col))
    return frames, P
