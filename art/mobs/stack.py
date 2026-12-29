"""python3 art/mobs/stack.py out.jpg a.jpg b.jpg ...   several strips on one page, for looking"""
import sys
from PIL import Image
ims = [Image.open(p) for p in sys.argv[2:]]
W = max(i.width for i in ims)
out = Image.new("RGB", (W, sum(i.height for i in ims) + 8 * len(ims)), "white")
y = 0
for i in ims:
    out.paste(i, (0, y))
    y += i.height + 8
out.thumbnail((2560, 4000))
out.save(sys.argv[1], quality=85)
