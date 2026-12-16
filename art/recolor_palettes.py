import colorsys, sys
from PIL import Image
SRC="out"; DST="out/recolor"
DIRT_SETS={"DGroundPalette","TerrainPalette"}
def is_brown(h,s,v):
    return 0.065<=h<=0.13 and 0.22<=s<=0.8 and 0.15<=v<=0.72 and not (s>0.62 and v>0.5)
def wood(h,s,v):
    return h, s*0.82, min(0.80, v*1.10+0.06)
def dirt(h,s,v):
    # light warm packed earth, about D5C29D, dark soil stays a mid tan
    t=max(0,min(1,(v-0.25)/0.45))
    return 0.108, 0.31-0.04*t, 0.70+0.08*t
import glob,os
for p in sorted(glob.glob(f"{SRC}/*Palette.png")):
    name=os.path.basename(p)[:-4]
    im=Image.open(p).convert("RGBA"); px=im.load(); n=0
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
            if is_brown(h,s,v):
                f=dirt if (name in DIRT_SETS or (name=='DGreenPalette' and v<0.45)) else wood
                h2,s2,v2=f(h,s,v)
                r2,g2,b2=colorsys.hsv_to_rgb(h2,s2,v2)
                px[x,y]=(round(r2*255),round(g2*255),round(b2*255),a); n+=1
    im.save(f"{DST}/{name}.png"); print(name,im.size,n)

# pastel pass (2026-12-16): s*0.62, v+(1-v)*0.26 on every used pixel, after the brown fix; output art/out/recolor2
