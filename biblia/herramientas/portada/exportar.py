import numpy as np
from PIL import Image
OUT="/home/claude/luisdavidgarcia/biblia/img/"
rng=np.random.default_rng(3)
def preparar(ruta):
    im=np.asarray(Image.open(ruta)).astype(np.float32)/255
    a=im[...,3]
    ys,xs=np.nonzero(a>0.03)
    y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    p=int(0.02*(x1-x0))
    y0=max(0,y0-p);y1=min(a.shape[0]-1,y1+p);x0=max(0,x0-p);x1=min(a.shape[1]-1,x1+p)
    im=im[y0:y1+1,x0:x1+1]
    g=rng.normal(0,0.011,im.shape[:2]).astype(np.float32)
    im[...,:3]=np.clip(im[...,:3]+g[...,None],0,1)
    return Image.fromarray((im*255+.5).astype(np.uint8),"RGBA")
# Desde diciembre de 2026 la portada lleva solo el rollo (python3 render.py rollo). Las escenas con el códice ya no se usan.
for nombre,src,anchos in (("rollo","/home/claude/portada/escena_rollo.png",(700,)),):
    im=preparar(src); W,H=im.size
    im.save(OUT+nombre+".webp",quality=86,method=6)
    for w in anchos:
        im.resize((w,round(H*w/W)),Image.LANCZOS).save(OUT+f"{nombre}-{w}.webp",quality=84,method=6)
    q=im.resize((min(W,1200),round(H*min(W,1200)/W)),Image.LANCZOS).quantize(colors=256,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.FLOYDSTEINBERG)
    q.save(OUT+nombre+".png",optimize=True)
    print(nombre,W,H)
