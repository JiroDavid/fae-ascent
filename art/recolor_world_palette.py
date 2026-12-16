import colorsys, glob, os
from PIL import Image
def H(x): return tuple(int(x[i:i+2],16)/255 for i in (0,2,4))
GOLD=H("D8A649"); EMER=H("205031"); LIME=H("EAE2D1"); SLATE=H("2B4A6F"); TERRA=H("B85133"); BARK=H("422E22")
MEAD=[H("D6C6A0"),H("9AA464"),H("546A34")]; SKY=[H("E3F3FC"),H("7BBCE2"),H("3E658E")]; STONE=[H("8F949B"),H("5B6068"),H("2D323A")]
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
DIRT_SETS={"DGroundPalette","TerrainPalette"}
def bucket(name,r,g,b):
    h,s,v=colorsys.rgb_to_hsv(r,g,b)
    if s<0.20:
        if v>0.62: return "lime",LIME
        if v>0.35: return "stonemid",STONE[1]
        return "stonedk",STONE[2]
    if h>=0.9 or h<0.02: return "wine",None
    if h<0.065: return "terra",TERRA
    if h<0.14:
        if s>=0.62 and v>0.5: return "gold",GOLD
        if name in DIRT_SETS or (name=="DGreenPalette" and v<0.45): return "dirt",MEAD[0]
        if v<0.45: return "bark",BARK
        if v<0.72: return "timber",lerp(BARK,MEAD[0],0.22)
        return ("dirt",MEAD[0]) if name in DIRT_SETS else ("lime",LIME)
    if h<0.38:
        if v>0.65: return "meadow",MEAD[1]
        if v>0.42: return "meadowdk",MEAD[2]
        return "emerald",EMER
    if h<0.75:
        if v>0.78 and s<0.4: return "skylt",SKY[1]
        if v>0.6: return "slatelt",SKY[2]
        return "slate",SLATE
    return "keep",None
for p in sorted(glob.glob("out/*Palette.png")):
    name=os.path.basename(p)[:-4]
    im=Image.open(p).convert("RGBA"); px=im.load()
    pix=[]; sums={}
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if r+g+b==0: continue
            lr,lg,lb=[min(1.0,x/255/0.76) for x in (r,g,b)]
            k,t=bucket(name,lr,lg,lb)
            v=colorsys.rgb_to_hsv(lr,lg,lb)[2]
            sums.setdefault(k,[0,0]); sums[k][0]+=v; sums[k][1]+=1
            pix.append((x,y,k,t,v,(r,g,b,a)))
    mean={k:s/n for k,(s,n) in sums.items()}
    for x,y,k,t,v,orig in pix:
        if t is None: continue
        f=min(1.12,max(0.88,(v/mean[k])**0.6))
        c=tuple(min(1,max(0,t[i]*f)) for i in range(3))
        px[x,y]=tuple(round(ch*0.76*255) for ch in c)+(orig[3],)
    im.save(f"out/recolor3/{name}.png"); print(name,{k:n for k,(s,n) in sums.items()})
