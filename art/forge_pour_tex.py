# crust overlay for the crucible pour: dark cooling skin on a transparent ground, laid over the Neon core so the
# molten glow only shows between the floes; tileable, isotropic (stretched along the flow by StudsPerTile)
import numpy as np
import os

N = 512
rng = np.random.default_rng(7)


def fbm(octaves=5):
    out = np.zeros((N, N))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        f = 4 * 2 ** o
        g = rng.random((f, f))
        idx = np.arange(N) * f / N
        i0 = np.floor(idx).astype(int) % f
        i1 = (i0 + 1) % f
        t = idx - np.floor(idx)
        t = t * t * (3 - 2 * t)
        a = g[i0][:, i0] * (1 - t)[None, :] + g[i0][:, i1] * t[None, :]
        b = g[i1][:, i0] * (1 - t)[None, :] + g[i1][:, i1] * t[None, :]
        out += amp * (a * (1 - t)[:, None] + b * t[:, None])
        total += amp
        amp *= 0.5
    return out / total


n = fbm()
n = (n - n.min()) / (n.max() - n.min())
grain = fbm(3)
img = np.zeros((N, N, 4))
crust = np.clip((n - 0.5) / 0.12, 0, 1)
rim = np.clip(1 - abs(n - 0.47) / 0.05, 0, 1) * (1 - crust)
dark = np.array([46, 26, 22]) * (0.8 + 0.4 * grain)[..., None]
red = np.array([150, 44, 18])
img[..., :3] = dark * crust[..., None] + red * rim[..., None] * (1 - crust[..., None])
img[..., 3] = np.clip(crust * 0.92 + rim * 0.55, 0, 1)
# run inside Blender (numpy + bpy): python3 here has neither
import bpy

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ROOT, "out", "forge_pour", "pour_crust.png")
im = bpy.data.images.new("pour_crust", N, N, alpha=True)
px = img.copy()
px[..., :3] /= 255.0
im.pixels = px[::-1].astype(np.float32).ravel()
im.filepath_raw = OUT
im.file_format = "PNG"
im.save()
bpy.data.images.remove(im)
print("coverage", float((img[..., 3] > 0.5).mean()))
