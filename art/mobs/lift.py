# lifts the dark tones of a creature's colour map and keeps its hues: what reads in a Blender render is black in the game.
# python lift.py <map.png> <gamma> <saturation>  -> writes <map>_lift.png beside it
import sys
import numpy as np
from PIL import Image

path, gamma, sat = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
im = Image.open(path)
a = np.asarray(im).astype(float) / 255
rgb = a[..., :3]
lum = np.maximum((rgb * [0.3, 0.59, 0.11]).sum(-1, keepdims=True), 1e-4)
new = np.minimum(lum ** gamma, lum * 3)
out = rgb / lum * new
out = np.clip(new + (out - new) * sat, 0, 1)
a = a.copy()
a[..., :3] = out
Image.fromarray((a * 255).round().astype("uint8")).save(path.replace(".png", "_lift.png"))
