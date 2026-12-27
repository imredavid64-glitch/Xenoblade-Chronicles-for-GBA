import glob,sys
from PIL import Image
d=sys.argv[1]; files=sorted(glob.glob(d+"/s*.png"))
cols=4; w,h=240,160
for part in range(0,len(files),16):
    fs=files[part:part+16]
    rows=(len(fs)+cols-1)//cols
    sh=Image.new("RGB",(cols*w,rows*h))
    for i,f in enumerate(fs):
        im=Image.open(f).convert("RGB").resize((w,h))
        sh.paste(im,((i%cols)*w,(i//cols)*h))
    sh.save(f"{d}/sheet{part//16}.png"); print(f"{d}/sheet{part//16}.png",[f[-9:-4] for f in fs])
