import sys
from pathlib import Path
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART.parent)); sys.path.insert(0,str(ART))
import numpy as np
from PIL import Image
from chars_kit import idx_to_rgba
import chars_overworld as ow, chars_battle as bt, chars_portraits as por, chars_newcast as nc
def sheet(items,cols,scale,path):
    items=[np.array(i) for i in items]
    h,w=items[0].shape[:2]
    rows=(len(items)+cols-1)//cols
    im=np.zeros((rows*(h+2),cols*(w+2),4),np.uint8); im[:]=(120,90,110,255)
    for i,it in enumerate(items):
        r,c=divmod(i,cols); im[r*(h+2):r*(h+2)+h,c*(w+2):c*(w+2)+w]=np.where(it[...,3:4]>0,it,im[r*(h+2):r*(h+2)+h,c*(w+2):c*(w+2)+w])
    Image.fromarray(im).resize((im.shape[1]*scale,im.shape[0]*scale),Image.NEAREST).save(path)
tch=nc.make_tess(); f1=ow.render_basic(tch,extra=True); f2,P2=nc.pip_overworld()
items=[idx_to_rgba(f,tch.pal.full_rgb()) for f in f1]+[idx_to_rgba(f,P2.full_rgb()) for f in f2]
sheet(items,12,5,str(ART.parent/"preview"/"new_ow.png"))
spec=nc.make_tess_bspec(); fb=bt.render_party(spec); fp,Pp=nc.pip_battle()
items=[idx_to_rgba(f,spec.P.full_rgb()) for f in fb]+[idx_to_rgba(f,Pp.full_rgb()) for f in fp]
sheet(items,11,4,str(ART.parent/"preview"/"new_b.png"))
pt,Pt=por.render_all()["tess"]; pp,Ppp=nc.render_pip_portraits()
items=[idx_to_rgba(f,Pt.full_rgb()) for f in pt]+[idx_to_rgba(f,Ppp.full_rgb()) for f in pp]
sheet(items,4,3,str(ART.parent/"preview"/"new_por.png"))
