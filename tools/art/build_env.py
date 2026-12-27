#!/usr/bin/env python3
"""Procedurally paint the Xenoblade GBA environment maps and cinematic stills.
Run from repository root: python tools/art/build_env.py
"""
import os, sys, math, random, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from gbalib import Emitter, image_to_tiles4, image_to_tiles8, dedupe_tiles4, lz77, pal_words, rgb555
from env_render import save_preview, bgr555_to_rgb
sys.path.insert(0, str(Path(__file__).resolve().parent))
import env_world
import env_stills
PREVIEW = ROOT / 'tools' / 'preview'
R = random.Random(0xC901)

# Twelve deliberately small material palettes. Index zero is black/transparent; all ground pixels use 1..15.
PALS = [
[(0,0,0),(242,218,163),(211,178,119),(177,137,95),(136,95,78),(105,73,73),(73,55,72),(252,238,188),(195,160,110),(153,113,84),(117,83,75),(80,61,73),(225,194,140),(166,128,91),(122,88,77),(255,246,199)],
[(0,0,0),(105,174,82),(76,143,68),(52,112,63),(39,83,65),(31,61,65),(169,207,83),(240,224,122),(224,122,126),(129,185,76),(87,156,69),(48,98,67),(194,224,115),(236,242,171),(73,129,65),(121,192,74)],
[(0,0,0),(248,230,177),(226,198,142),(193,158,119),(158,120,105),(111,83,84),(79,61,74),(255,244,202),(239,213,158),(183,144,105),(145,108,97),(98,71,77),(252,236,185),(208,177,132),(169,130,106),(255,249,211)],
[(0,0,0),(102,165,185),(72,132,162),(54,101,137),(45,75,112),(52,56,91),(38,45,74),(159,203,210),(216,226,206),(113,179,190),(79,144,168),(57,113,144),(40,84,119),(137,185,194),(82,124,150),(183,216,214)],
[(0,0,0),(209,114,78),(176,78,67),(139,58,64),(102,48,66),(71,43,62),(52,38,55),(244,160,100),(236,128,77),(193,94,68),(153,66,64),(119,51,63),(87,43,58),(225,139,86),(165,83,65),(252,183,114)],
[(0,0,0),(175,112,62),(139,84,53),(105,62,49),(76,49,50),(52,42,48),(37,34,43),(221,158,86),(199,130,65),(159,94,51),(124,70,49),(92,56,49),(65,46,48),(239,180,99),(188,118,62),(113,72,51)],
[(0,0,0),(239,244,224),(202,222,210),(161,195,196),(109,157,176),(66,111,148),(50,76,119),(255,252,230),(186,227,231),(96,194,207),(54,152,183),(48,112,158),(46,83,132),(214,237,224),(144,206,212),(114,176,192)],
[(0,0,0),(160,220,239),(112,190,224),(80,153,205),(69,116,177),(67,84,145),(55,62,112),(226,244,235),(244,231,186),(200,216,224),(135,185,211),(94,144,189),(76,106,160),(183,225,236),(126,178,211),(234,248,244)],
[(0,0,0),(118,164,169),(81,128,146),(60,96,121),(49,72,101),(43,55,79),(34,43,62),(183,211,196),(229,232,204),(146,191,188),(93,153,165),(66,117,142),(49,86,116),(198,221,201),(106,172,174),(79,142,151)],
[(0,0,0),(195,206,190),(153,169,167),(112,132,145),(78,97,119),(55,70,96),(40,51,73),(239,234,202),(210,175,114),(179,110,75),(132,74,68),(101,58,70),(70,49,62),(230,220,181),(166,185,178),(117,148,155)],
[(0,0,0),(255,202,104),(244,132,66),(211,75,61),(162,54,70),(108,43,66),(70,39,54),(255,237,154),(255,176,85),(238,104,62),(187,64,65),(138,49,67),(91,42,60),(255,218,123),(234,126,64),(192,76,66)],
[(0,0,0),(255,237,142),(255,181,104),(236,103,119),(192,72,129),(119,58,112),(74,48,82),(255,251,200),(215,238,171),(141,205,127),(91,166,111),(65,124,102),(52,86,83),(255,224,122),(218,134,119),(161,82,112)],
]

def warm(c):
    r,g,b = c
    # attack palette: smoke dulling + sunset red; black remains black.
    if not (r or g or b): return c
    return (min(255, int(r*1.05+26)), min(255, int(g*.72+13)), min(255, int(b*.56+8)))

class Lib:
    def __init__(self):
        self.metas=[np.zeros((16,16),np.uint8)] # meta 0 is transparent over empty
        self.banks=[0]; self.attrs=[0]; self.names={'empty':0}
    def add(self,name,bank,fn,attr=0):
        if name in self.names:return self.names[name]
        a=np.zeros((16,16),np.uint8); fn(a); self.metas.append(a);self.banks.append(bank);self.attrs.append(attr);self.names[name]=len(self.metas)-1
        return len(self.metas)-1
    def pix(self,name,bank,base=1,accent=2, noise=0, attr=0):
        def f(a):
            a[:]=base
            rr=random.Random(hash(name)&0xffffffff)
            for y in range(16):
                for x in range(16):
                    if noise and rr.random()<noise:a[y,x]=accent
        return self.add(name,bank,f,attr)

def line(a, xy, fill, width=1): ImageDraw.Draw(Image.fromarray(a)).line(xy,fill=fill,width=width)
def rect(a, xy, fill): a[xy[1]:xy[3]+1,xy[0]:xy[2]+1]=fill
def ellipse(a, xy, fill):
    im=Image.fromarray(a);ImageDraw.Draw(im).ellipse(xy,fill=fill);a[:]=np.array(im)

def build_lib():
    L=Lib()
    # Repeating ground materials with selective dither/texture.
    for n,b,base,acc in [('grass',1,1,2),('grass_flower',1,1,2),('stone',0,2,3),('sand',0,1,2),('labfloor',9,1,2),('water',6,9,10),('sky',7,1,2),('skycloud',7,1,7)]:
        def mk(a,n=n,b=b,base=base,acc=acc):
            a[:]=base; rr=random.Random(n)
            for y in range(16):
                for x in range(16):
                    if n=='stone':
                        a[y,x] = 1 if ((x//7+y//6)&1)==0 else 2
                        if x%7==0 or y%6==0:a[y,x]=3
                    elif n=='labfloor':
                        a[y,x]=1 if ((x//8+y//8)&1)==0 else 2
                        if x%8==0 or y%8==0:a[y,x]=3
                    elif n=='water': a[y,x]=9 if (y+x//4)%7<3 else 10
                    elif n.startswith('sky'):
                        a[y,x]=min(5,1+y//4)
                        if n=='skycloud' and (x-8)**2+(y-7)**2<35:a[y,x]=7
                    else:
                        a[y,x]=base if rr.random()>.13 else acc
            if n=='grass_flower':
                for x,y in ((3,4),(10,11),(13,5)):a[y:y+2,x:x+2]=7 if (x+y)%2 else 8
        L.add(n,b,mk, MA_WATER if n=='water' else 0)
    # paved variants that visibly carry cobble highlights/cracks.
    for n, shift in [('stone_a',0),('stone_b',3),('stone_shadow',6)]:
        def mk(a,shift=shift):
            a[:]=2
            for y in range(16):
                for x in range(16):
                    xx=(x+shift)%16; yy=(y+shift//2)%16
                    if xx in (0,7,15) or yy in (0,6,13):a[y,x]=3
                    elif (xx+yy)%11==0:a[y,x]=1
            if shift==6: a[8:16,:]=4
        L.add(n,0,mk)
    # Broad painted scenery: Bionis metallic limb/torso silhouettes inhabit sky metatiles.
    for n,kind in [('bionis_limb','limb'),('bionis_body','body'),('hills','hill')]:
        def mk(a,kind=kind):
            a[:]=3 if kind!='hill' else 2
            if kind=='limb':
                for y in range(16):
                    for x in range(16):
                        if x>3+y//3:a[y,x]= 10 if (x+y)%5 else 8
                rect(a,(0,12,15,15),5)
            elif kind=='body':
                ellipse(a,(-3,-6,20,22),10); ellipse(a,(1,-2,17,18),8); rect(a,(4,2,6,15),4);rect(a,(11,0,13,15),5)
            else:
                for y in range(16):
                    for x in range(16):
                        if y>8+int(3*math.sin((x+2)/4)):a[y,x]= 14 if y<13 else 4
        L.add(n,8 if kind!='hill' else 1,mk)
    # architecture metatiles: plaster facade, roofs and transparent overhead details.
    def facade(a):
        a[:]=2; rect(a,(0,0,15,2),7); rect(a,(0,14,15,15),4); rect(a,(1,4,6,10),9);rect(a,(2,5,5,9),3);rect(a,(9,4,14,10),9);rect(a,(10,5,13,9),3);rect(a,(0,11,15,12),3)
    L.add('facade',2,facade,MA_SOLID)
    def door(a):
        a[:]=2; rect(a,(0,0,15,2),7);rect(a,(4,3,11,15),10);rect(a,(5,4,10,15),5);rect(a,(6,5,6,14),13);rect(a,(10,9,10,10),7)
    L.add('door',2,door,MA_DOOR)
    for n,b in [('roof_blue',3),('roof_terra',4)]:
        def mk(a,b=b):
            a[:]=2
            for y in range(16):
                for x in range(16):
                    if y%4==0 or (x+y//4*3)%8==0:a[y,x]=3
                    if y<2:a[y,x]=7
            rect(a,(0,13,15,15),5)
        L.add(n,b,mk,MA_SOLID)
    def roof_eave(a):
        a[:]=0;rect(a,(0,5,15,15),3);rect(a,(0,5,15,6),7);rect(a,(0,14,15,15),5)
    L.add('roof_eave',3,roof_eave,MA_SOLID)
    # Fountain and planters live on the base layer but are solid, so paths are clear.
    def fountain(a):
        a[:]=2;ellipse(a,(1,1,14,14),3);ellipse(a,(3,3,12,12),7);ellipse(a,(5,5,10,10),9);rect(a,(7,1,8,7),1);ellipse(a,(5,0,10,4),13)
    L.add('fountain',6,fountain,MA_SOLID|MA_WATER)
    def planter(a):
        a[:]=2;rect(a,(1,8,14,14),3);rect(a,(2,9,13,12),5);ellipse(a,(1,1,9,10),10);ellipse(a,(7,0,15,10),1);ellipse(a,(4,2,11,11),12)
    L.add('planter',1,planter,MA_SOLID)
    def stall(a):
        a[:]=0
        for y in range(2,9):
            for x in range(16):a[y,x]=7 if ((x//3+y//3)&1)==0 else 2
        rect(a,(1,9,2,15),4);rect(a,(13,9,14,15),4);rect(a,(0,8,15,9),5)
    L.add('stall',4,stall,MA_SOLID)
    def crate(a):
        a[:]=2;rect(a,(2,4,13,14),2);rect(a,(3,5,12,13),1);ImageDraw.Draw(Image.fromarray(a)).line((3,5,12,13),fill=4);ImageDraw.Draw(Image.fromarray(a)).line((12,5,3,13),fill=4)
    L.add('crate',5,crate,MA_SOLID)
    def stairs(a):
        a[:]=2
        for y in range(16):a[y,:]=1+(y//3)%3
        for y in range(0,16,3):a[y:y+1,:]=5
    L.add('stairs',0,stairs)
    def arch(a):
        a[:]=0;rect(a,(0,7,3,15),3);rect(a,(12,7,15,15),3);rect(a,(0,4,15,8),3);ellipse(a,(3,4,12,14),0);rect(a,(1,5,14,6),7)
    L.add('arch',0,arch,MA_SOLID)
    def lamp(a):
        a[:]=0;rect(a,(7,4,8,15),4);rect(a,(5,3,10,5),5);ellipse(a,(5,0,10,5),7);rect(a,(6,1,9,3),13)
    L.add('lamp',8,lamp,MA_SOLID)
    # Lab objects.
    def labwall(a): a[:]=2;rect(a,(0,0,15,2),7);rect(a,(0,14,15,15),4);rect(a,(3,5,12,12),3);rect(a,(4,6,11,11),1)
    L.add('labwall',9,labwall,MA_SOLID)
    def bench(a): a[:]=0;rect(a,(0,6,15,9),9);rect(a,(1,10,3,15),4);rect(a,(12,10,14,15),4);rect(a,(4,4,7,6),7);rect(a,(9,3,11,6),10)
    L.add('bench',9,bench,MA_SOLID)
    def shelf(a):
        a[:]=0;rect(a,(1,1,14,15),4)
        for y in (3,8,13):rect(a,(2,y,13,y+1),2)
        for x,y in ((3,1),(8,1),(5,6),(10,6),(3,11),(9,11)):rect(a,(x,y,x+2,y+2),7 if (x+y)%2 else 10)
    L.add('shelf',9,shelf,MA_SOLID)
    def case(a):
        a[:]=0;rect(a,(2,2,13,15),4);rect(a,(3,3,12,13),1);rect(a,(5,4,10,11),10);rect(a,(7,2,8,11),7);rect(a,(4,12,11,14),9)
    L.add('monado_case',9,case,MA_SOLID)
    def window(a):
        a[:]=2;rect(a,(1,1,14,13),4);rect(a,(3,3,12,11),3);ellipse(a,(5,1,14,12),10);rect(a,(7,3,8,11),5);rect(a,(2,14,13,15),5)
    L.add('lab_window',9,window,MA_SOLID)
    L.add('landmark',6,lambda a: env_world.draw_landmark(a,6,5,4,7,9,10,5),MA_SOLID)
    return L

MA_SOLID=1; MA_WATER=2; MA_DOOR=4

def sq_map(L):
    w,h=48,36; g=np.full((h,w),L.names['grass'],np.uint16);o=np.zeros((h,w),np.uint16)
    # top sky / painted giant Bionis, with an irregular green horizon.
    for y in range(0,9):
        for x in range(w):g[y,x]=L.names['skycloud' if (x//6+y)%7==0 else 'sky']
    for y in range(2,8):
        for x in range(12,39):
            if (x-25)**2//40+(y-3)**2<8:g[y,x]=L.names['bionis_body']
    for y in range(4,9):
        for x in range(35,48):
            if x>35+(y-4)*2:g[y,x]=L.names['bionis_limb']
    for x in range(w):g[9,x]=L.names['hills']
    # stone plaza, branch roads, and varied cobble shading.
    for y in range(14,30):
        for x in range(13,36):g[y,x]=L.names[['stone','stone_a','stone_b'][((x//3)+(y//3))%3]]
    for y in range(10,36):
        for x in range(21,27):g[y,x]=L.names['stone_a']
    for y in range(25,31):
        for x in range(0,48):g[y,x]=L.names['stone_b']
    # northern street facades/houses, outer buildings, all marked solid.
    buildings=[(2,11,9,16,'roof_blue'),(10,10,17,15,'roof_terra'),(32,10,40,16,'roof_blue'),(40,12,47,18,'roof_terra'),(2,30,10,35,'roof_terra'),(37,28,46,35,'roof_blue')]
    for x0,y0,x1,y1,roof in buildings:
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                g[y,x]=L.names['facade']
                if y<y0+2:o[y,x]=L.names[roof]
        for x in range(x0,x1+1):o[y0,x]=L.names['roof_eave']
    # Lab is recognisable on the west, with a marked door cell.
    g[17,6]=L.names['door'];o[16,6]=L.names['roof_eave']
    # fountain, planters, stalls, stairs, lighting.
    for y in range(20,23):
        for x in range(23,26):g[y,x]=L.names['fountain']
    for x,y in [(16,17),(33,17),(16,27),(32,27),(19,12),(29,12)]:g[y,x]=L.names['planter']
    for x,y in [(15,19),(31,19),(15,24),(31,24)]:o[y,x]=L.names['stall'];g[y+1,x]=L.names['crate']
    for x in range(21,27):g[30,x]=L.names['stairs']
    for x in range(20,28):o[10,x]=L.names['arch']
    for x,y in [(18,15),(29,15),(18,28),(29,28),(11,26),(36,26)]:o[y,x]=L.names['lamp']
    # Clear exact walkable cells for scripts and their connecting cobbles.
    marks={'SQ_FROM_LAB':(7,18),'SQ_LAB_DOOR':(6,17),'SQ_CENTER':(24,24),'SQ_NPC1':(18,20),'SQ_NPC2':(29,20),'SQ_NPC3':(18,26),'SQ_NPC4':(30,26),'SQ_NPC5':(22,16),'SQ_NPC6':(27,16),'SQ_GATE':(24,11),'SQ_FIORA':(20,23),'SQ_DUNBAN':(28,23),'SQ_MECHON1':(21,18),'SQ_MECHON2':(27,18),'SQ_MECHON3':(24,27),'SQ_CAM_ATTACK':(24,18),'SQ_LAND_FRONT':(30,33)}
    for x,y in marks.values():
        if y>=14:g[y,x]=L.names['stone_a']
        o[y,x]=0
    g[32,30]=L.names['landmark'];o[32,30]=0
    return dict(w=w,h=h,ground=g,over=o,marks=marks)

def lab_map(L):
    w,h=20,14;g=np.full((h,w),L.names['labfloor'],np.uint16);o=np.zeros((h,w),np.uint16)
    for x in range(w):g[0,x]=g[h-1,x]=L.names['labwall']
    for y in range(h):g[y,0]=g[y,w-1]=L.names['labwall']
    for x in range(2,8):g[2,x]=L.names['bench']
    for x in range(12,18):g[2,x]=L.names['shelf']
    for y in range(4,9):g[y,18]=L.names['shelf']
    for x in range(4,7):g[7,x]=L.names['monado_case']
    g[4,10]=L.names['lab_window'];g[4,11]=L.names['lab_window']
    g[13,10]=L.names['door']
    # Ensure path from START (10,11) to EXIT (10,13) is clear - clear row 13
    for x in range(1, w-1):
        if g[13,x] == L.names['labwall']:
            g[13,x] = L.names['labfloor']
    marks={'LAB_START':(10,11),'LAB_EXIT':(10,13),'LAB_REYN':(8,10),'LAB_FIORA':(12,10),'LAB_MONADO':(5,8)}
    for x,y in marks.values():
        if (x,y)!=(10,13):g[y,x]=L.names['labfloor']
    return dict(w=w,h=h,ground=g,over=o,marks=marks)

def make_tilemap(L, raw):
    metas=np.stack(L.metas); tiles=b''.join(image_to_tiles4(m.reshape(16,16)) for m in metas)   # per meta: TL,TR,BL,BR
    unique, entries=dedupe_tiles4(tiles)
    assert len(unique)//32 <=1024
    meta=[]
    for m in range(len(metas)):
        es=entries[m*4:m*4+4];bank=L.banks[m]
        meta += [e | (bank<<12) for e in es]
    pal=[rgb555(*c) for p in PALS for c in p] + [0]*(256-192)
    alt=[rgb555(*warm(c)) for p in PALS for c in p] + [0]*(256-192)
    raw.update(metas=metas,banks=L.banks,attrs=L.attrs,pal=pal,pal_alt=alt,tiles=unique,meta=meta)
    return raw

def emit_map(e,name,d,alt=True):
    e.blob(name+'_tiles_lz',lz77(d['tiles']))
    e.array('u16',name+'_pal',d['pal']);
    if alt:e.array('u16',name+'_pal_alt',d['pal_alt'])
    e.array('u16',name+'_meta',d['meta']);e.array('u8',name+'_attr',d['attrs'])
    e.blob(name+'_ground_lz',lz77(d['ground'].astype('<u2').tobytes()));e.blob(name+'_over_lz',lz77(d['over'].astype('<u2').tobytes()))
    altp=name+'_pal_alt' if alt else '0'
    e.raw_c(f'const TileMap {name} = {{ {name}_tiles_lz, {len(d["tiles"])//32}, {name}_pal, {name}_meta, {name}_attr, {len(d["attrs"])}, {d["w"]}, {d["h"]}, {name}_ground_lz, {name}_over_lz, {altp} }};')
    e.raw_h(f'extern const TileMap {name};')

def snap5(a): return ((a.astype(np.uint16)>>3)<<3 | (a.astype(np.uint16)>>6)).astype(np.uint8)
def gradient(size, top, bottom):
    w,h=size;t=np.linspace(0,1,h)[:,None,None];return np.tile((np.array(top)*(1-t)+np.array(bottom)*t).astype(np.uint8),(1,w,1))
def dither(a):
    # Tiny ordered grain gives a painterly GBA atmosphere without high-frequency noise.
    pat=np.array([[0,3,1,2],[2,1,3,0],[1,2,0,3],[3,0,2,1]])
    v=(pat[np.arange(a.shape[0])[:,None]%4,np.arange(a.shape[1])[None,:]%4]-1.5)
    a[:]=np.clip(a.astype(int)+v[:,:,None]*2,0,255).astype(np.uint8)

def titan(draw,x,base,scale,flip=False,mechan=False):
    s=-1 if flip else 1
    col=(39,51,89) if not mechan else (55,62,84);hi=(94,124,153) if not mechan else (126,111,113)
    # Giant torso/head/arms, intentionally faceted to read at GBA scale.
    draw.polygon([x-16*s,base,x-25*s,base-42*scale,x-10*s,base-68*scale,x+12*s,base-66*scale,x+23*s,base-35*scale,x+16*s,base],fill=col)
    draw.ellipse((x-13*scale,base-86*scale,x+15*scale,base-56*scale),fill=col)
    draw.line((x-15*s,base-42*scale,x-44*s,base-16*scale),fill=col,width=max(3,int(8*scale)))
    draw.line((x+15*s,base-39*scale,x+40*s,base-62*scale),fill=col,width=max(3,int(7*scale)))
    draw.line((x-7*s,base-61*scale,x+8*s,base-22*scale),fill=hi,width=max(1,int(3*scale)))
    if mechan: draw.ellipse((x-2*scale,base-77*scale,x+8*scale,base-67*scale),fill=(248,167,66))

def scene(kind):
    W,H=240,112
    palette={'title':((22,47,93),(244,137,76)),'titans':((39,63,115),(219,113,76)),'monado':((10,25,68),(110,53,128)),'dawn':((67,102,158),(249,179,101)),'attack':((74,38,53),(228,92,61)),'vision':((80,16,42),(204,57,68)),'aftermath':((60,70,96),(240,159,89)),'battle':((72,40,52),(233,103,64))}[kind]
    a=gradient((W,H),*palette);dither(a);im=Image.fromarray(a,'RGB');d=ImageDraw.Draw(im)
    # sea/plains horizon, reused as a compositional motif across all scenes.
    horizon=72 if kind not in ('battle','attack') else 54
    d.rectangle((0,horizon,W,H),fill=(41,78,100) if kind not in ('attack','battle') else (75,53,54))
    for y in range(horizon,H,4):d.line((0,y,W,y),fill=(56,105,125) if kind not in ('attack','battle') else (105,62,55),width=1)
    if kind in ('title','titans','dawn','aftermath'):
        # two huge mythic silhouettes on the horizon.
        titan(d,62,82,0.8,False,False);titan(d,181,82,.8,True,True)
        for x in range(0,240,18):d.polygon([x,82,x+9,64+(x%11),x+18,82],fill=(43,76,80))
    if kind=='title':
        # Dawn sun and hero deliberately sit behind/below the logo.
        d.ellipse((95,33,145,83),fill=(255,207,117));titan(d,54,88,.68,False,False);titan(d,188,88,.68,True,True)
        d.ellipse((113,75,127,99),fill=(35,43,69));d.line((121,82,145,64),fill=(88,231,238),width=3);d.line((126,84,145,64),fill=(238,89,170),width=1)
        font=ImageFont.truetype('C:/Windows/Fonts/GeorgiaPro-Bold.ttf',31);sub=ImageFont.truetype('C:/Windows/Fonts/ArialNova-Bold.ttf',8)
        text='XENOBLADE';box=d.textbbox((0,0),text,font=font);x=(240-(box[2]-box[0]))//2
        d.text((x+2,9),text,font=font,fill=(28,42,82),stroke_width=3,stroke_fill=(245,225,164))
        d.text((x,7),text,font=font,fill=(214,235,235),stroke_width=1,stroke_fill=(72,89,146))
        for yy in range(9,39):
            # narrow metallic warmed lower edge.
            pass
        txt='GBA  CHRONICLES';b=d.textbbox((0,0),txt,font=sub);d.text(((240-(b[2]-b[0]))//2,44),txt,font=sub,fill=(255,224,150),stroke_width=1,stroke_fill=(62,50,77))
    elif kind=='titans':
        titan(d,61,103,1.2,False,False);titan(d,181,102,1.2,True,True);d.line((87,50,159,38),fill=(239,208,139),width=2)
    elif kind=='monado':
        # A huge cyan blade and magenta energy core.
        d.polygon([113,103,121,101,143,16,136,10,124,64],fill=(107,224,238));d.line((122,101,139,17),fill=(255,238,222),width=3);d.line((128,92,140,25),fill=(239,71,179),width=3)
        for r,c in [(34,(87,137,203)),(26,(135,77,178)),(18,(231,85,189))]:d.ellipse((132-r,42-r,132+r,42+r),outline=c,width=2)
    elif kind=='dawn':
        d.ellipse((173,25,220,72),fill=(255,221,139));titan(d,63,94,.9,False,False)
        for x in range(0,240,15):d.rectangle((x,72-(x%13),x+11,83),fill=(54,76,96));d.polygon([x-2,72-(x%13),x+6,60-(x%13),x+14,72-(x%13)],fill=(78,102,122))
    elif kind in ('attack','battle'):
        for x in (35,114,190):
            d.ellipse((x-19,20+(x%17),x+20,34+(x%17)),fill=(48,52,69));d.polygon([x-28,28+(x%17),x+27,28+(x%17),x+10,43+(x%17),x-15,43+(x%17)],fill=(58,58,73));d.ellipse((x-4,28+(x%17),x+5,37+(x%17)),fill=(255,177,75))
        for x in range(0,240,24):d.polygon([x,65,x+10,47+(x%11),x+21,65],fill=(77,65,68));d.rectangle((x+5,61,x+15,72),fill=(109,62,57))
        if kind=='battle':
            # Spacious front-facing battle floor from y=62 onward.
            # Keep bottom ~45% (y>=62) mostly flat-ish ground for party positioning.
            d.polygon([0,62,240,62,240,112,0,112],fill=(105,72,63))
            # Subtle horizontal bands only (no perspective lines) to keep ground flat
            for y in range(66,112,8):d.line((0,y,240,y),fill=(95,65,58),width=1)
            # Subtle darker bands
            for y in range(70,112,16):d.line((0,y,240,y),fill=(85,58,52),width=1)
            # Faint Mechonis silhouette on horizon
            d.ellipse((107,35,133,61),fill=(50,54,70));d.ellipse((116,40,124,48),fill=(255,174,67))
    elif kind=='vision':
        d.rectangle((0,0,240,112),outline=(255,70,83),width=4)
        d.ellipse((101,60,128,99),fill=(58,29,55));d.line((179,10,122,89),fill=(38,28,47),width=9);d.line((179,10,122,89),fill=(248,87,96),width=2)
        for x in range(0,240,12):d.line((x,0,240-x,112),fill=(116,28,51),width=1)
    elif kind=='aftermath':
        for x in range(0,240,23):d.rectangle((x,63,x+15,83),fill=(65,62,70));d.line((x+7,62,x+2,46),fill=(108,105,115),width=4)
        d.ellipse((174,19,222,67),fill=(255,205,130))
    return im

def still_data(im):
    # Palette entry zero is deliberately black (letterbox colour). Art indices begin at one.
    a=np.asarray(im.convert('RGB')).copy();a=snap5(a)
    q=Image.fromarray(a).quantize(colors=239,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    p=q.getpalette()[:239*3];idx=np.asarray(q,dtype=np.uint8)+1
    pal=[(0,0,0)]+[tuple(p[i:i+3]) for i in range(0,len(p),3)]
    while len(pal)<240:pal.append((0,0,0))
    # exact tile dedupe, with reserved blank physical tile zero.
    raw=image_to_tiles8(idx); unique=[bytes(64)];seen={unique[0]:0};mp=[]
    for i in range(0,len(raw),64):
        t=raw[i:i+64]
        if t not in seen:seen[t]=len(unique);unique.append(t)
        mp.append(seen[t])
    assert max(idx.flatten())<=239 and not np.any(idx==0) and len(unique)<=512
    return bytes().join(unique),np.array(mp,dtype='<u2').tobytes(),pal,len(unique),idx

def emit_still(e,name,kind): return emit_still_im(e,name,scene(kind))

def emit_still_im(e,name,im):
    tiles,mp,pal,n,idx=still_data(im)
    e.blob(name+'_tiles_lz',lz77(tiles));e.blob(name+'_map_lz',lz77(mp));e.array('u16',name+'_pal',pal_words(pal))
    e.raw_c(f'const Still {name} = {{ {name}_tiles_lz, {name}_map_lz, {name}_pal, {n} }};');e.raw_h(f'extern const Still {name};')
    PREVIEW.mkdir(parents=True,exist_ok=True);im.save(PREVIEW/(name+'.png'))
    return n,len(set(map(tuple,np.asarray(im).reshape(-1,3))))

def verify(square,lab,L):
    for d,prefix in [(square,'SQ'),(lab,'LAB')]:
        solid=np.zeros((d['h'],d['w']),bool)
        for y in range(d['h']):
            for x in range(d['w']):solid[y,x]=bool((L.attrs[d['ground'][y,x]]|L.attrs[d['over'][y,x]])&MA_SOLID)
        for n,(x,y) in d['marks'].items():
            assert not solid[y,x], f'{n} solid'
        def reachable(a,b):
            seen={a};todo=[a]
            while todo:
                x,y=todo.pop()
                if (x,y)==b:return True
                for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if 0<=p[0]<d['w'] and 0<=p[1]<d['h'] and not solid[p[1],p[0]] and p not in seen:seen.add(p);todo.append(p)
            return False
        if prefix=='LAB':assert reachable(d['marks']['LAB_START'],d['marks']['LAB_EXIT'])
        else:
            assert reachable(d['marks']['SQ_FROM_LAB'],d['marks']['SQ_GATE'])
            assert reachable(d['marks']['SQ_CENTER'],d['marks']['SQ_LAND_FRONT']),'landmark front'
            for k in ('SQ_NPC1','SQ_NPC2','SQ_NPC3','SQ_NPC4','SQ_NPC5','SQ_NPC6','SQ_MECHON1','SQ_MECHON2','SQ_MECHON3','SQ_FIORA','SQ_DUNBAN'):assert reachable(d['marks']['SQ_CENTER'],d['marks'][k]),k

def marks_header(lab,sq):
    out=['/* GENERATED by tools/art/build_env.py */','#ifndef GEN_MARKS_H','#define GEN_MARKS_H','#define LAB_W 20','#define LAB_H 14','#define SQ_W 48','#define SQ_H 36']
    for d in (lab,sq):
        for n,(x,y) in d['marks'].items():out += [f'#define {n}_X {x}',f'#define {n}_Y {y}']
    out+=['#endif','']
    (ROOT/'src/gen/marks.h').write_text('\n'.join(out),newline='\n')

def main():
    L=build_lib();sq=make_tilemap(L,sq_map(L));lab=make_tilemap(L,lab_map(L));verify(sq,lab,L);marks_header(lab,sq)
    e=Emitter('env',includes=('gba.h','assets.h'));emit_map(e,'map_lab',lab,False);emit_map(e,'map_square',sq,True)
    stats={}
    for name,kind in [('still_title','title'),('still_titans','titans'),('still_monado','monado'),('still_dawn','dawn'),('still_attack','attack'),('still_vision','vision'),('still_aftermath','aftermath'),('bg_battle_c9','battle')]:stats[name]=emit_still(e,name,kind)
    sstats=env_stills.emit_all(e,emit_still_im)
    print('STILLS OK: %d new stills, max unique tiles %d'%(len(sstats),max(v[0] for v in sstats.values())))
    wstats=env_world.emit_world(e,PREVIEW,emit_still_im,None)
    print('WORLD OK: maps=%d tiles=%d metas=%d'%wstats)
    e.write();PREVIEW.mkdir(parents=True,exist_ok=True)
    # Use render_map + save_preview with crops
    for name,d,alt,crop in [('env_map_square',sq,False,(176,160,416,320)),('env_map_square_alt',sq,True,(176,160,416,320)),('env_map_lab',lab,False,(24,24,296,200))]:
        # composite via our lib palette and metas
        pal = d['pal_alt'] if alt and d.get('pal_alt') is not None else d['pal']
        rgb = np.array([bgr555_to_rgb(c) for c in pal], dtype=np.uint8)
        h,w = d['h'],d['w']
        out = np.zeros((h*16, w*16, 3), dtype=np.uint8)
        for layer, transparent in ((d['ground'], False), (d['over'], True)):
            for y in range(h):
                for x in range(w):
                    mid = int(layer[y, x])
                    if transparent and mid == 0:
                        continue
                    mt = d['metas'][mid]
                    bank = d['banks'][mid]
                    pix = mt.reshape(16, 16)
                    if transparent:
                        mask = pix != 0
                        dst = out[y*16:y*16+16, x*16:x*16+16]
                        dst[mask] = rgb[bank * 16 + pix[mask]]
                    else:
                        out[y*16:y*16+16, x*16:x*16+16] = rgb[bank * 16 + pix]
        im = Image.fromarray(out, 'RGB')
        save_preview(im, PREVIEW/f'{name}.png', crops=[crop], scale=2)
    # material/tile-sheet previews use exactly the indexed palette values.
    for name,d in [('square',sq),('lab',lab)]:
        # physical tiles are hard to inspect without bank data; metatile library is the useful sheet.
        canvas=np.zeros((math.ceil(len(L.metas)/8)*16,8*16,3),np.uint8)
        for i,m in enumerate(L.metas):
            p=np.array([PALS[L.banks[i]][v] for v in m.flat],np.uint8).reshape(16,16,3);x=(i%8)*16;y=(i//8)*16;canvas[y:y+16,x:x+16]=p
        Image.fromarray(canvas).resize((canvas.shape[1]*3,canvas.shape[0]*3),Image.Resampling.NEAREST).save(PREVIEW/f'env_tileset_{name}.png')
    print(f'ENV OK: square {sq["w"]}x{sq["h"]}, lab {lab["w"]}x{lab["h"]}; tiles square={len(sq["tiles"])//32} lab={len(lab["tiles"])//32}')
    for n,(tiles,cols) in stats.items():print(f'  {n}: {tiles} tiles, source_colours={cols}')
if __name__=='__main__':main()
