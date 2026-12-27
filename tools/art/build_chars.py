"""Build all character OBJ sheets and portraits. Run from repository root."""
import os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"tools")); sys.path.insert(0,str(ART))
from gbalib import Emitter, image_to_tiles4, lz77, lz77_decompress
from chars_kit import idx_to_rgba, contact_sheet, save_gif
import chars_overworld as ow
import chars_roster as roster
import chars_battle as battle
import chars_mech as mech
import chars_beast as beast
import chars_fx as fx
import chars_portraits as portraits
import chars_newcast as newcast

PREV=ROOT/"tools"/"preview"


def pack(frames):
    raw=b"".join(image_to_tiles4(f) for f in frames)
    blob=lz77(raw)
    assert lz77_decompress(blob)==raw, "LZ77 round-trip failed"
    return raw,blob


def emit_palette(e, ident, P):
    e.array("u16",ident,P.words(),align4=False)


def emit_sprite(e, ident, frames, P, shape, wtiles, htiles, palident=None):
    raw,blob=pack(frames)
    assert len(raw)==len(frames)*wtiles*htiles*32
    gfx="%s_gfx_lz"%ident
    e.blob(gfx,blob)
    if palident is None:
        palident="pal_"+ident
        emit_palette(e,palident,P)
    e.raw_c("const SpriteSheet %s = { %s, %s, %d, %d, %d, %s };"%(ident,gfx,palident,wtiles,htiles,len(frames),shape))
    e.raw_h("extern const SpriteSheet %s;"%ident)
    return len(blob)


def emit_portrait(e, ident, frames, P):
    raw,blob=pack(frames)
    assert len(raw)==len(frames)*64*32
    gfx="%s_gfx_lz"%ident; pal="pal_"+ident
    e.blob(gfx,blob); emit_palette(e,pal,P)
    e.raw_c("const Portrait %s = { %s, %s, %d };"%(ident,gfx,pal,len(frames)))
    e.raw_h("extern const Portrait %s;"%ident)
    return len(blob)


def previews(ows, parties, enemies, fxs, pors):
    # All final deliverable contact sheets are fixed at 4x, magenta-grounded.
    its=[]
    for n,frames,P in ows:
        for i,f in enumerate(frames): its.append(("%s %d"%(n,i),idx_to_rgba(f,P.full_rgb())))
    contact_sheet(its,str(PREV/"chars_overworld.png"),scale=4,cols=12)
    its=[]
    for n,frames,P in parties+enemies:
        for i,f in enumerate(frames): its.append(("%s %d"%(n,i),idx_to_rgba(f,P.full_rgb())))
    contact_sheet(its,str(PREV/"chars_battle.png"),scale=4,cols=11)
    its=[]; P=fx.fx_palette()
    for n,frames in fxs.items():
        for i,f in enumerate(frames): its.append(("%s %d"%(n,i),idx_to_rgba(f,P.full_rgb())))
    contact_sheet(its,str(PREV/"chars_fx.png"),scale=4,cols=8)
    its=[]
    for n,frames,P in pors:
        for i,f in enumerate(frames): its.append(("%s %d"%(n,i),idx_to_rgba(f,P.full_rgb())))
    contact_sheet(its,str(PREV/"chars_portraits.png"),scale=4,cols=4)
    # Animated 0,1,0,2 walk loops, independent per character for jitter inspection.
    for n,frames,P in ows:
        ims=[idx_to_rgba(frames[i],P.full_rgb()) for i in (0,1,0,2)]
        save_gif(ims,str(PREV/("chars_walk_%s.gif"%n)),scale=6,ms=150,bg=(120,90,110))


def main():
    e=Emitter("chars",includes=("gba.h","assets.h"))
    e.raw_h("extern const u16 pal_fx[16];")
    sizes=[]
    # overworld sheets: heroes 12, NPCs 9.  This stage deliberately owns their source palettes.
    ows=[]
    for n in ("shulk","reyn","fiora","dunban","dickson","npc_a","npc_b","npc_c","npc_d","melia","sharla","egil"):
        ch=getattr(roster,"make_"+n)()
        frames=ow.render_basic(ch,extra=n in ("shulk","reyn","fiora","dunban"))
        assert len(frames)==(12 if n in ("shulk","reyn","fiora","dunban") else 9)
        ows.append((n,frames,ch.pal))
        sizes.append(("spr_"+n,emit_sprite(e,"spr_"+n,frames,ch.pal,"SPR_16x32",2,4)))
    # new cast (PARTY): Tess (humanoid, shared pipeline) and Pip (quillmole tinkerer, own drawer)
    tch=newcast.make_tess()
    frames=ow.render_basic(tch,extra=True); assert len(frames)==12
    ows.append(("tess",frames,tch.pal)); sizes.append(("spr_tess",emit_sprite(e,"spr_tess",frames,tch.pal,"SPR_16x32",2,4)))
    frames,P=newcast.pip_overworld(); assert len(frames)==12
    ows.append(("pip",frames,P)); sizes.append(("spr_pip",emit_sprite(e,"spr_pip",frames,P,"SPR_16x32",2,4)))
    # party battle sheets
    parties=[]
    for spec in battle.make_party()+[newcast.make_tess_bspec()]:
        frames=battle.render_party(spec); parties.append(("b_"+spec.name,frames,spec.P))
        sizes.append(("spr_b_"+spec.name,emit_sprite(e,"spr_b_"+spec.name,frames,spec.P,"SPR_32x32",4,4)))
    frames,P=newcast.pip_battle(); assert len(frames)==11
    parties.append(("b_pip",frames,P)); sizes.append(("spr_b_pip",emit_sprite(e,"spr_b_pip",frames,P,"SPR_32x32",4,4)))
    enemies=[]
    for k, public in (("m71","e_m71"),("elite","e_m71_elite"),("faced","e_faced")):
        frames,P=mech.render_mech(k); enemies.append((public,frames,P))
        sizes.append(("spr_"+public,emit_sprite(e,"spr_"+public,frames,P,"SPR_64x64",8,8)))
    for k in mech.VARIANTS:
        frames,P=mech.render_variant(k); enemies.append(("e_"+k,frames,P))
        sizes.append(("spr_e_"+k,emit_sprite(e,"spr_e_"+k,frames,P,"SPR_64x64",8,8)))
    for k in beast.DRAW:
        frames,P=beast.render_beast(k); enemies.append(("e_"+k,frames,P))
        sizes.append(("spr_e_"+k,emit_sprite(e,"spr_e_"+k,frames,P,"SPR_64x64",8,8)))
    # shared effect palette
    fxs,Pfx=fx.render_fx(); emit_palette(e,"pal_fx",Pfx)
    shp={"fx_slash":("SPR_32x32",4,4),"fx_hit":("SPR_16x16",2,2),"fx_monado":("SPR_32x32",4,4),"fx_heal":("SPR_16x16",2,2),"fx_boom":("SPR_32x32",4,4),"fx_warn":("SPR_16x16",2,2),"ui_cursor":("SPR_16x16",2,2),"shadow":("SPR_16x8",2,1)}
    for n,frames in fxs.items():
        shape,w,h=shp[n]; sizes.append(("spr_"+n,emit_sprite(e,"spr_"+n,frames,Pfx,shape,w,h,"pal_fx")))
    # portrait expressions
    pd=portraits.render_all(); por=[]
    pd["pip"]=newcast.render_pip_portraits()
    for n,(frames,P) in pd.items():
        ident="por_"+n; por.append((n,frames,P)); sizes.append((ident,emit_portrait(e,ident,frames,P)))
    manifest="/* Character asset manifest (LZ77 ROM bytes):\n"+"\n".join(" * %-18s %5d"%x for x in sizes)+"\n * TOTAL %d bytes\n */"%sum(b for _,b in sizes)
    e.raw_c(manifest)
    assert sum(b for _,b in sizes)<250*1024
    e.write()
    previews(ows,parties,enemies,fxs,por)
    print("chars: %d compressed bytes across %d sheets"%(sum(b for _,b in sizes),len(sizes)))

if __name__=="__main__": main()
