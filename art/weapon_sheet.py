"""Contact sheets for the weapon kit renders (art/out/weapons/<pal>_<piece>.png):
<pal>_sheet.png (each piece on a flat background, labelled) and <pal>_silhouette.png (black on white, 128 px tall).
python3 art/weapon_sheet.py aster [forge ...]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "out", "weapons")
BG = (58, 62, 70)


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/mnt/c/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def sheet(pal, prefix=""):
    files = sorted(f for f in os.listdir(DIR) if f.startswith(pal + "_") and f.endswith(".png") and "sheet" not in f and "silhouette" not in f)
    names = [f[len(pal) + 1:-4] for f in files]
    order = [n for n in names if n.startswith("W")] + [n for n in names if n.startswith("D")]
    cw, ch, cols = 240, 330, 9
    rows = (len(order) + cols - 1) // cols
    img = Image.new("RGB", (cw * cols, ch * rows), BG)
    sil = Image.new("RGB", (100 * cols, 150 * rows), (255, 255, 255))
    d = ImageDraw.Draw(img)
    ds = ImageDraw.Draw(sil)
    f = font(15)
    fs = font(10)
    for i, n in enumerate(order):
        im = Image.open(os.path.join(DIR, f"{pal}_{n}.png")).convert("RGBA")
        bb = im.getbbox() or (0, 0, im.width, im.height)
        im = im.crop(bb)
        s = min((cw - 16) / im.width, (ch - 40) / im.height)
        im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        x, y = (i % cols) * cw, (i // cols) * ch
        img.paste(im2, (x + (cw - im2.width) // 2, y + 6 + (ch - 40 - im2.height) // 2), im2)
        d.text((x + 8, y + ch - 28), n, fill=(236, 232, 220), font=f)
        a = im.split()[3].point(lambda v: 255 if v > 40 else 0)
        s2 = 128 / max(a.width, a.height)
        a = a.resize((max(1, int(a.width * s2)), max(1, int(a.height * s2))), Image.BILINEAR)
        blk = Image.new("RGB", a.size, (0, 0, 0))
        sx, sy = (i % cols) * 100, (i // cols) * 150
        sil.paste(blk, (sx + (100 - a.width) // 2, sy + 2 + (128 - a.height) // 2), a)
        ds.text((sx + 3, sy + 136), n, fill=(120, 40, 40), font=fs)
    img.save(os.path.join(DIR, f"{pal}_sheet.png"))
    sil.save(os.path.join(DIR, f"{pal}_silhouette.png"))
    print("sheet", pal, len(order))


for p in sys.argv[1:] or ["aster"]:
    sheet(p)
