"""Shared-palette procedural battle effects."""
import math
from chars_kit import Pal, Canvas, dilate4, erode4


def fx_palette():
    P = Pal("fx")
    for n, col in [("dk", "#302040"), ("vio", "#754c9a"), ("blue", "#4a80d0"), ("cyan", "#54e8f0"),
                   ("white", "#fff8dc"), ("yellow", "#ffd85a"), ("orange", "#f4903c"), ("red", "#e54c48"),
                   ("magenta", "#ee5aaa"), ("pink", "#ffc0d8"), ("green", "#68dc88"), ("green_h", "#d8ffb8"),
                   ("smoke", "#9ca0bc"), ("smoke_d", "#5a587c"), ("skin", "#ffc89a")]:
        P.add(n, col)
    P.mat("fx", "white", "cyan", "blue", "dk", "vio")
    return P


def C(w, h):
    return Canvas(w, h, fx_palette())


def ring(g, cx, cy, r0, r1):
    d2 = (g.cx-cx)**2 + (g.cy-cy)**2
    return (d2 <= r1*r1) & (d2 >= r0*r0)


def slash(frame):
    c=C(32,32); g=c.g; P=c.pal
    ang = (-55, -30, -10, 15)[frame]
    r = math.radians(ang)
    # angled sweeping crescent center shifts over time
    cx, cy = 12 + frame*2.0, 20-frame*1.4
    d = ((g.cx-cx)*math.cos(r)+(g.cy-cy)*math.sin(r))
    q = (-(g.cx-cx)*math.sin(r)+(g.cy-cy)*math.cos(r))
    m = (d > -12+frame) & (d < 12) & (q > -2.2) & (q < 2.2) & ((g.cx-cx)**2+(g.cy-cy)**2 < (15-frame*.7)**2)
    c.flat(m, P.m_fx, P["cyan"])
    c.px[m & (q < -0.5)] = P["white"]
    c.px[m & (q > 1.0)] = P["blue"]
    c.outline(); return c.result()


def hit(frame):
    c=C(16,16); g=c.g; P=c.pal
    r=(3.2,5.4,6.4,7.0)[frame]
    # angular burst, grows then fades
    m=g.empty()
    for a in range(0,360,45):
        rr=math.radians(a+frame*8); x,y=8+math.cos(rr)*r,8+math.sin(rr)*r
        m |= g.cap((8,8),(x,y),1.3,0.35)
    c.flat(m,P.m_fx,P["yellow"] if frame<2 else P["orange"])
    core=g.ell(8,8,max(1,4-frame*.7),max(1,4-frame*.7)); c.flat(core,P.m_fx,P["white"])
    c.outline(); return c.result()


def monado(frame):
    c=C(32,32); g=c.g; P=c.pal
    rad=(6,9,12,14)[frame]
    m=ring(g,16,16,max(1,rad-1.8),rad+1.2)
    # broken energy ring
    m &= ((g.cx+g.cy+frame*2).astype(int)%5 != 0)
    c.flat(m,P.m_fx,P["cyan"]); c.px[m & (g.cy>16)] = P["magenta"]
    core=g.ell(16,16,3+frame*.4,3+frame*.4); c.flat(core,P.m_fx,P["pink"])
    for a in (25,145,260):
        rr=math.radians(a+frame*15); tip=(16+math.cos(rr)*(rad+4),16+math.sin(rr)*(rad+4))
        spark=g.cap((16+math.cos(rr)*rad,16+math.sin(rr)*rad),tip,0.8,0.2); c.flat(spark,P.m_fx,P["white"])
    c.outline(); return c.result()


def heal(frame):
    c=C(16,16); g=c.g; P=c.pal
    for a in range(0,360,72):
        rr=math.radians(a-frame*18); r=5.5-frame*.5
        x,y=8+math.cos(rr)*r,8+math.sin(rr)*r
        leaf=g.ell(x,y,1.6,3.0); c.flat(leaf,P.m_fx,P["green_h"] if frame<2 else P["green"])
    c.flat(g.ell(8,8,2.3,2.3),P.m_fx,P["white"])
    c.outline(); return c.result()


def boom(frame):
    c=C(32,32); g=c.g; P=c.pal
    r=(4,7,11,14,15,16)[frame]
    m=g.empty()
    for a in range(0,360,30):
        rr=math.radians(a+frame*7); rr2=r+(a%60)/20
        m |= g.cap((16,16),(16+math.cos(rr)*rr2,16+math.sin(rr)*rr2),max(1,r*.25),1.0)
    c.flat(m,P.m_fx,P["yellow"] if frame<3 else P["orange"])
    core=g.ell(16,16,max(2,r*.55),max(2,r*.55)); c.flat(core,P.m_fx,P["white"] if frame<2 else P["red"])
    if frame>=3:
        for x,y in ((7,9),(24,10),(9,25),(25,23)):
            sm=g.ell(x,y,3,2); c.flat(sm,P.m_fx,P["smoke"])
    c.outline(); return c.result()


def warn(frame):
    c=C(16,16); g=c.g; P=c.pal
    yoff=(0,1,0,0)[frame]
    tri=g.poly([(8,1+yoff),(14,14+yoff),(2,14+yoff)])
    c.flat(tri,P.m_fx,P["red"]); inner=g.poly([(8,4+yoff),(11,12+yoff),(5,12+yoff)]); c.flat(inner,P.m_fx,P["orange"])
    c.flat(g.rect(7,5+yoff,8,9+yoff),P.m_fx,P["white"]); c.flat(g.ell(8,11+yoff,1.1,1.1),P.m_fx,P["white"])
    c.outline(); return c.result()


def cursor(frame):
    c=C(16,16); g=c.g; P=c.pal; dx=(0,1)[frame]
    hand=g.poly([(2+dx,1),(5+dx,1),(6+dx,6),(8+dx,4),(10+dx,6),(8+dx,8),(11+dx,11),(9+dx,13),(6+dx,10),(5+dx,14),(3+dx,13)])
    c.flat(hand,P.m_fx,P["skin"]); cuff=g.poly([(3+dx,11),(7+dx,10),(9+dx,14),(4+dx,15)]); c.flat(cuff,P.m_fx,P["blue"])
    c.outline(); return c.result()


def shadow():
    c=C(16,8); g=c.g; P=c.pal
    m=g.ell(8,4,6.8,2.2); c.flat(m,P.m_fx,P["smoke_d"])
    c.px[g.ell(8,4,4.0,1.1)] = P["dk"]
    return c.result()


def render_fx():
    return {"fx_slash":[slash(i) for i in range(4)], "fx_hit":[hit(i) for i in range(4)],
            "fx_monado":[monado(i) for i in range(4)], "fx_heal":[heal(i) for i in range(4)],
            "fx_boom":[boom(i) for i in range(6)], "fx_warn":[warn(i) for i in range(4)],
            "ui_cursor":[cursor(i) for i in range(2)], "shadow":[shadow()]}, fx_palette()
