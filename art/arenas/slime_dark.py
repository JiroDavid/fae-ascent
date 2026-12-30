# the jelly of the slimes' spring in the colour of the new Mire Slime: only the mint in the painted map changes
from PIL import Image
import numpy as np, colorsys
im = Image.open("art/out/arenas/HomeSlime.png").convert("RGB"); a = np.asarray(im).astype(float) / 255
hsv = np.asarray(im.convert("HSV")).astype(float)
h, s, v = hsv[..., 0] / 255 * 360, hsv[..., 1] / 255, hsv[..., 2] / 255
w = np.clip((h - 135) / 12, 0, 1) * np.clip((205 - h) / 12, 0, 1) * np.clip((s - .10) / .12, 0, 1)
# light to dark over the slime's own range
lum = (a @ [.3, .59, .11])[..., None]
t = np.clip((lum - .25) / .7, 0, 1)
dark, mid, lit = np.array([10, 38, 46]) / 255, np.array([22, 82, 90]) / 255, np.array([70, 158, 156]) / 255
new = np.where(t < .6, dark + (mid - dark) * t / .6, mid + (lit - mid) * (t - .6) / .4)
out = a + (new - a) * w[..., None]
Image.fromarray((out * 255).round().astype("uint8")).save("art/out/arenas/HomeSlimeDark.png")
b = Image.new("RGB", (1600, 800)); b.paste(im.resize((800, 800)), (0, 0)); b.paste(Image.open("art/out/arenas/HomeSlimeDark.png").resize((800, 800)), (800, 0)); b.save("art/out/work/slimemap.jpg")
