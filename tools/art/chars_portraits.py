"""64x64 Golden-Sun-style procedural character portraits."""
import numpy as np
from chars_kit import Pal, Canvas, dilate4, erode4


def ppal(name, skin, hair, cloth, accent, low, eye):
    P=Pal("por_"+name)
    for n,col in [("ol","#34243e"),("sk_h",skin[0]),("sk",skin[1]),("sk_s",skin[2]),
                  ("ha_h",hair[0]),("ha",hair[1]),("ha_s",hair[2]),("c_h",cloth[0]),("c",cloth[1]),("c_s",cloth[2]),
                  ("a",accent[0]),("a_s",accent[1]),("l",low[0]),("l_s",low[1]),("eye",eye)]: P.add(n,col)
    P.mat("skin","sk_h","sk","sk_s","ol","sk_s"); P.mat("hair","ha_h","ha","ha_s","ol","ha_s")
    P.mat("cloth","c_h","c","c_s","ol","c_s"); P.mat("acc","a","a","a_s","ol","a_s"); P.mat("low","l","l","l_s","ol","l_s")
    return P


def defs():
    return {
      "shulk": ppal("shulk",("#ffe6c8","#f4bd96","#c9807c"),("#fbe88e","#e0a85a","#a6643e"),("#ff7e5e","#d83c3c","#8e2446"),("#f8f0e4","#b6b2d2"),("#4a6cc8","#2a3a86"),"#3850b0"),
      "reyn": ppal("reyn",("#ffdcb2","#e8aa78","#b86e68"),("#e8804c","#b84a2a","#762a2c"),("#ffc062","#e08a34","#9a5030"),("#d4d4e4","#7c7c9c"),("#4a4864","#2c2a40"),"#563b58"),
      "fiora": ppal("fiora",("#ffeadb","#fac9ab","#d08e8c"),("#946052","#5e3834","#3a2230"),("#98ecea","#4cb8cc","#2c7690"),("#fcf4ee","#bcc0dc"),("#8c5c3c","#5a3428"),"#3e557c"),
      "dunban": ppal("dunban",("#f6caa0","#dc9e74","#a8666c"),("#9ca0c0","#40405e","#262640"),("#5a5a78","#3c3c56","#26263a"),("#ea5c4a","#a82c3e"),("#d8d8ea","#9a98ba"),"#47374c"),
      "dickson": ppal("dickson",("#f2d0a0","#d8a474","#a8706a"),("#a08a78","#5e4a44","#3a2c2c"),("#d4cc7c","#a2a050","#66663a"),("#f0e090","#9a8a44"),("#5a4a3c","#38302a"),"#4a3d34"),
      "melia": ppal("melia",("#fff0dc","#f8d2b0","#cc9490"),("#fff6a8","#ecc65c","#b08a3c"),("#f4fff6","#a8e4bc","#5aa88c"),("#ffe890","#c89a3a"),("#8a74b0","#5a4a80"),"#3c8c78"),
      "sharla": ppal("sharla",("#ffe6d0","#f4c4a0","#c68682"),("#e0988e","#a4605e","#6a3a40"),("#e8fff0","#90d0a0","#4a8a6a"),("#fff8e8","#c8c0b0"),("#7a5a44","#4a3830"),"#5a4a7a"),
      "egil": ppal("egil",("#e8c8a8","#c89c78","#946a6a"),("#6a6a80","#34344a","#1e1e30"),("#8a62a0","#3e2a52","#241a34"),("#e8d078","#9a8238"),("#2c2a3c","#1a1824"),"#c8302c"),
      "zanza": ppal("zanza",("#fff0e0","#f4d0b0","#c89290"),("#ffffff","#e8e4d8","#b4aec0"),("#fff8c8","#f0c848","#a87820"),("#ffffff","#e8d890"),("#d8b848","#a07828"),"#e0a020"),
      "tess": ppal("tess",("#ffe8d2","#f4c8a8","#c88c7c"),("#d0b496","#8a6a58","#4c383a"),("#5fd0b0","#1f8a7a","#124c52"),("#fbf1da","#c6b68e"),("#80563a","#4c3226"),"#2c8a86"),
      "npc": ppal("npc",("#ffe0bc","#f2b88a","#c47a74"),("#e8c070","#b88444","#7a4c32"),("#9ce06c","#5cb04c","#2e7a4a"),("#fff0d8","#c8b8a8"),("#4a68b8","#2a3a78"),"#3d4d66")}


def poly(g, pts): return g.poly(pts)
def cap(g,a,b,r): return g.cap(a,b,r)

def render(name, expr):
    P=defs()[name]; c=Canvas(64,64,P); g=c.g
    # torso 3/4, shoulder nearer right. Hair behind is intentionally a large readable silhouette.
    backhair = g.ell(34,30,19,24)
    if name=="fiora": backhair |= poly(g,[(38,22),(57,25),(59,58),(49,62),(43,49)])
    if name=="melia": backhair |= poly(g,[(15,22),(8,40),(10,62),(22,64),(20,40)]) | poly(g,[(38,22),(58,26),(61,60),(48,64),(44,46)])
    if name=="sharla": backhair |= poly(g,[(40,20),(52,30),(54,48),(46,50),(42,38)])
    if name=="zanza": backhair |= poly(g,[(17,21),(8,12),(22,12),(28,0),(34,12),(46,3),(52,22)]) | poly(g,[(12,24),(6,50),(16,56)])
    if name=="reyn": backhair |= poly(g,[(18,20),(9,10),(27,13),(32,4),(38,15),(51,8),(49,27)])
    if name=="shulk": backhair |= poly(g,[(17,21),(10,11),(23,14),(28,3),(33,14),(44,7),(48,22)])
    if name=="dunban": backhair |= poly(g,[(18,20),(13,11),(26,15),(34,5),(42,16),(51,12),(48,28)])
    if name=="tess": backhair = g.ell(33,29,18,22) | poly(g,[(40,28),(52,34),(55,56),(48,62),(44,46)])
    if name in ("dickson","egil"): backhair |= g.ell(32,26,18,17)
    c.fill(backhair,P.m_hair,hi=True,sh=True,sh_t=2)
    # shoulders / bust
    bust=poly(g,[(8,64),(10,53),(19,45),(31,43),(43,45),(55,53),(60,64)])
    c.fill(bust,P.m_cloth,hi=True,sh=True,sh_t=2)
    # nearer shoulder accent and collar
    c.fill(g.ell(45,53,12,10)&bust,P.m_acc,hi=True,sh=True)
    collar=poly(g,[(23,45),(35,43),(45,48),(40,54),(31,50)])
    c.fill(collar,P.m_low,hi=True,sh=True)
    # face 3/4 looking right
    neck=poly(g,[(28,38),(39,37),(42,50),(25,50)])
    c.fill(neck,P.m_skin,hi=False,sh=True)
    face=poly(g,[(22,13),(36,10),(47,17),(50,29),(46,39),(39,46),(29,45),(20,37),(17,27)])
    c.fill(face,P.m_skin,hi=True,sh=True,sh_t=2)
    cheek=g.ell(41,31,8,10)&face; c.fill(cheek,P.m_skin,hi=False,sh=True)
    # hair front; identity shape
    if name=="shulk":
        h=poly(g,[(17,26),(13,13),(23,16),(29,4),(34,15),(42,7),(44,17),(51,17),(46,27),(40,24),(37,19),(33,25),(29,19),(24,27)])
    elif name=="reyn":
        h=poly(g,[(16,28),(11,13),(23,16),(28,5),(33,16),(42,7),(45,17),(54,15),(47,30),(40,26),(37,18),(31,27),(26,19),(21,29)])
    elif name=="fiora":
        h=poly(g,[(17,26),(16,12),(27,9),(37,13),(44,20),(44,30),(39,26),(35,19),(31,25),(26,19),(21,31)])
    elif name=="dunban":
        h=poly(g,[(17,25),(14,14),(23,15),(29,8),(35,16),(44,11),(47,22),(42,28),(36,20),(31,27),(25,20),(21,29)])
    elif name=="melia":
        h=poly(g,[(16,28),(15,13),(26,8),(38,11),(46,19),(46,32),(41,27),(36,19),(31,25),(25,19),(20,32)])
    elif name=="sharla":
        h=poly(g,[(17,26),(15,13),(25,9),(36,11),(45,18),(46,28),(40,24),(35,17),(30,23),(25,18),(20,27)])
    elif name=="zanza":
        h=poly(g,[(16,27),(11,12),(22,15),(28,2),(33,15),(42,6),(45,17),(53,13),(47,29),(40,25),(37,17),(31,26),(26,18),(21,28)])
    elif name=="tess":
        # sleek side-swept fringe parted high on the left, falls across the brow to the right
        h=poly(g,[(17,27),(16,14),(26,9),(37,10),(46,17),(47,30),(42,25),(36,20),(28,17),(23,22),(21,30)])
    elif name in ("dickson","egil"):
        h=poly(g,[(17,24),(18,14),(26,10),(36,10),(45,16),(47,26),(42,22),(37,18),(30,20),(24,18),(21,26)])
    else:
        h=poly(g,[(17,25),(14,13),(24,15),(29,7),(35,16),(43,12),(46,25),(40,22),(35,18),(30,24),(25,18),(20,27)])
    c.fill(h,P.m_hair,hi=True,sh=True,sh_t=2)
    # hair locks / rim shine
    for a,b in [((22,16),(20,27)),((28,13),(27,22)),((35,14),(38,21))]:
        m=cap(g,a,b,0.8)&h; c.px[m]=P.m_hair.sh
    c.px[cap(g,(19,16),(28,11),0.9)&h]=P.m_hair.hi
    # Facial features. Two large anime eyes on three-quarter face.
    ecolor=P["eye"]
    ey=27
    if expr==2: # serious brows
        for a,b in [((25,23),(30,22)),((37,22),(42,24))]: c.flat(cap(g,a,b,0.8),P.m_hair,P["ha_s"])
    elif expr==3: # shocked brows
        for a,b in [((25,22),(30,20)),((37,20),(42,22))]: c.flat(cap(g,a,b,0.7),P.m_hair,P["ha_s"])
    for x,wide in ((29,2.3),(40,2.8)):
        eye=g.ell(x,ey,wide,3.1)&face; c.flat(eye,P.m_low,ecolor)
        c.flat(g.ell(x-.5,ey-.8,.9,1.0)&eye,P.m_low,P["a"])
        c.setpx(int(x+wide-1),ey+1,P["ol"])
    # nose and mouth
    c.flat(cap(g,(36,29),(37,33),0.55)&face,P.m_skin,P["sk_s"])
    if expr==0:
        mouth=cap(g,(33,37),(39,37),0.65)
    elif expr==1:
        mouth=poly(g,[(32,36),(40,36),(38,39),(35,39)])
    elif expr==2:
        mouth=cap(g,(33,38),(40,37),0.65)
    else:
        mouth=g.ell(36.5,38,2.0,1.5)
    c.flat(mouth&face,P.m_skin,P["sk_s"])
    # individual signature clothing
    if name=="shulk":
        c.flat(cap(g,(16,54),(41,60),1.1)&bust,P.m_acc,P["a"]); c.flat(cap(g,(22,49),(46,57),1.0)&bust,P.m_acc,P["a_s"])
    elif name=="reyn":
        for x in (14,48): c.fill(g.ell(x,50,7,7)&bust,P.m_acc,hi=True,sh=True)
    elif name=="fiora":
        c.flat(g.rect(17,55,49,58)&bust,P.m_acc,P["a"])
    elif name=="dunban":
        scarf=poly(g,[(19,46),(42,45),(47,51),(30,54),(21,50)]); c.fill(scarf,P.m_acc,hi=True,sh=True)
    elif name=="melia":
        c.flat(poly(g,[(24,12),(31,8),(38,11),(31,13)]),P.m_acc,P["a"]); c.flat(cap(g,(18,54),(48,58),1.0)&bust,P.m_acc,P["a_s"])
    elif name=="sharla":
        c.flat(g.rect(17,55,49,57)&bust,P.m_acc,P["a"]); c.flat(cap(g,(20,12),(34,9),0.8)&h,P.m_acc,P["a"])
    elif name=="zanza":
        c.flat(cap(g,(20,13),(44,10),1.0)&h,P.m_acc,P["a"]); c.flat(cap(g,(14,54),(50,50),1.4)&bust,P.m_acc,P["a_s"])
    elif name=="tess":
        # travelling-coat collar tabs, cream scarf, brass goggles pushed up on the crown, braid tie
        c.flat(poly(g,[(21,46),(31,50),(43,47),(50,54),(30,58),(18,54)]),P.m_acc,P["a"])
        c.flat(cap(g,(20,13),(40,9),1.6)&h,P.m_acc,P["a_s"]); c.flat(g.ell(25,12,3.2,2.4)&h,P.m_low,P["l"]); c.flat(g.ell(35,10,3.2,2.4)&h,P.m_low,P["l"])
        c.flat(g.ell(25,12,1.8,1.2)&h,P.m_acc,P["c_h"]); c.flat(g.ell(35,10,1.8,1.2)&h,P.m_acc,P["c_h"])
        c.flat(cap(g,(50,48),(52,52),1.6),P.m_acc,P["a"])
    elif name=="egil":
        c.flat(cap(g,(25,38),(40,39),1.0)&face,P.m_hair,P["ha_s"]); c.flat(cap(g,(20,52),(46,47),1.2)&bust,P.m_acc,P["a_s"])
    elif name=="dickson":
        c.flat(cap(g,(25,38),(40,39),1.2)&face,P.m_hair,P["ha_s"]); c.flat(g.rect(34,40,38,43)&face,P.m_hair,P["ha"])
    c.outline(); return c.result(),P


def render_all():
    out={}
    for name in ("shulk","reyn","fiora","dunban","dickson","melia","sharla","egil","zanza","tess"):
        out[name]=[render(name,i)[0] for i in range(4)],defs()[name]
    out["npc"]=[render("npc",i)[0] for i in range(2)],defs()["npc"]
    return out
