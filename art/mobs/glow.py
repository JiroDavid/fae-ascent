"""Makes the maps that go up for a creature with a glow: python3 art/mobs/glow.py [kind ...]

The engine multiplies light and glow by the colour map and takes the glow as a grey mask, so a glow painted over dark
iron stays dark. Writes next to the originals, which stay as they are:
  <set>_glowmask.png   grey, the brightest glow is white
  <set>_colorglow.png  the colour map, lifted to the hue of the glow where the mask is lit
A set without any glow gets neither."""
import glob
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out", "creatures")
FLOOR = 12


def one(path):
    stem = path[: -len("_emissive.png")]
    for old in (stem + "_glowmask.png", stem + "_colorglow.png"):
        if os.path.exists(old):
            os.remove(old)
    glow = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    colour = Image.open(stem + "_color.png").convert("RGB")
    if colour.size != glow.shape[1::-1]:
        raise SystemExit(f"{stem}: colour and glow differ in size")
    colour = np.asarray(colour).astype(np.float32)
    level = np.clip(glow.max(2) - FLOOR, 0, None)
    lit = level > 0
    if (glow.max(2) > 60).sum() < 200:
        print(os.path.basename(stem), "no glow")
        return
    mask = np.clip(level / np.percentile(level[lit], 99), 0, 1)
    hue = glow / np.maximum(glow.max(2, keepdims=True), 1) * 255
    lift = np.sqrt(mask)[..., None]
    out = colour * (1 - lift) + np.maximum(colour, hue) * lift
    Image.fromarray((mask * 255).round().astype(np.uint8)).convert("RGB").save(stem + "_glowmask.png")
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(stem + "_colorglow.png")
    print(os.path.basename(stem), f"lit {(mask > 0.3).mean() * 100:.2f}%", "colour in the glow", out[mask > 0.3].mean(0).round())


kinds = sys.argv[1:] or sorted(os.listdir(OUT))
for kind in kinds:
    for path in sorted(glob.glob(os.path.join(OUT, kind, "*_emissive.png"))):
        one(path)
