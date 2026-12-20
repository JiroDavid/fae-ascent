"""Effect textures v2 for the skill particles: white-to-grey RGBA PNGs (the game tints them through
ParticleEmitter.Color), drawn procedurally with numpy inside Blender.
Live Blender (MCP): exec(open(r"E:/Roblox Games/anime-fighter/art/fx_textures_v2.py").read(), {})
Writes art/out/weapons_v2/fx2_*.png.
"""
import os
import numpy as np
import bpy

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"E:/Roblox Games/anime-fighter/art"
OUT = os.path.join(HERE, "out", "weapons_v2")
rng = np.random.default_rng(7)


def grid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return (x + 0.5) / w * 2 - 1, (y + 0.5) / h * 2 - 1


def noise(w, h, octaves=5, base=4, seed=1):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = base * 2 ** o
        g = r.random((n + 1, n + 1)).astype(np.float32)
        ys = np.linspace(0, n, h, endpoint=False)
        xs = np.linspace(0, n, w, endpoint=False)
        y0, x0 = ys.astype(int), xs.astype(int)
        fy, fx = ys - y0, xs - x0
        fy = fy * fy * (3 - 2 * fy)
        fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]
        b = g[y0][:, x0 + 1]
        c = g[y0 + 1][:, x0]
        d = g[y0 + 1][:, x0 + 1]
        top = a + (b - a) * fx[None, :]
        bot = c + (d - c) * fx[None, :]
        out += (top + (bot - top) * fy[:, None]) * amp
        tot += amp
        amp *= 0.5
    return out / tot


def save(name, rgb, alpha):
    h, w = alpha.shape
    rgba = np.zeros((h, w, 4), np.float32)
    rgba[..., :3] = np.clip(rgb, 0, 1)[..., None] if rgb.ndim == 2 else np.clip(rgb, 0, 1)
    rgba[..., 3] = np.clip(alpha, 0, 1)
    rgba = rgba[::-1]  # Blender images start at the bottom row
    img = bpy.data.images.get(name)
    if img is not None:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba.ravel())
    path = os.path.join(OUT, name + ".png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return path


def slash_streak():
    # a long crescent streak: hot white core along an arc, soft falloff, tapering to both tips, frayed trailing side
    w, h = 1024, 512
    x, y = grid(w, h)
    cy = 0.55 - 0.9 * (1 - x * x)          # the arc
    d = y - cy
    t = np.clip(1 - np.abs(x) ** 2.2, 0, 1)  # taper along the length
    width = 0.05 + 0.16 * t
    fray = noise(w, h, 4, 6, 3)
    core = np.exp(-(d / (width * 0.32)) ** 2) * t
    glow = np.exp(-(np.maximum(d, 0) / (width * 1.6)) ** 2) * np.exp(-(np.minimum(d, 0) / (width * 0.55)) ** 2) * t
    streaks = (0.6 + 0.4 * np.sin(x * 40 + fray * 9)) * np.exp(-(np.maximum(d, 0) / (width * 2.6)) ** 1.5) * t
    a = np.clip(core * 1.3 + glow * 0.7 + streaks * 0.25 * (d > 0), 0, 1)
    rgb = np.clip(0.78 + core * 0.4, 0, 1)
    return save("fx2_slash_streak", rgb, a)


def spark():
    w = h = 512
    x, y = grid(w, h)
    r = np.sqrt(x * x + y * y)
    ang = np.arctan2(y, x)
    core = np.exp(-(r / 0.08) ** 2)
    halo = np.exp(-(r / 0.32) ** 2) * 0.45
    rays = (np.abs(np.cos(ang * 2)) ** 60) * np.exp(-(r / 0.75) ** 1.3) * 0.9
    rays2 = (np.abs(np.cos(ang * 2 + np.pi / 4)) ** 90) * np.exp(-(r / 0.4) ** 1.3) * 0.4
    a = np.clip(core + halo + rays + rays2, 0, 1) * np.clip((1 - r) * 4, 0, 1)
    rgb = 0.85 + 0.15 * np.clip(core * 2, 0, 1)
    return save("fx2_spark", rgb, a)


def star_flare():
    # the sword-and-star motif: a four-point star, thinner diagonal points, a thin halo ring
    w = h = 1024
    x, y = grid(w, h)
    r = np.sqrt(x * x + y * y) + 1e-6
    ang = np.arctan2(y, x)
    # star shape: distance along the four main axes
    main = np.minimum(np.abs(x) * 7 + np.abs(y), np.abs(y) * 7 + np.abs(x))
    star = np.clip(1 - main / 0.95, 0, 1) ** 1.6
    diag = np.minimum(np.abs(x + y) * 10 + np.abs(x - y), np.abs(x - y) * 10 + np.abs(x + y)) / 1.41
    star2 = np.clip(1 - diag / 0.55, 0, 1) ** 2 * 0.6
    core = np.exp(-(r / 0.07) ** 2)
    halo = np.exp(-(r / 0.25) ** 2) * 0.35
    ring = np.exp(-((r - 0.5) / 0.012) ** 2) * 0.35 * (0.7 + 0.3 * np.cos(ang * 8))
    a = np.clip(star + star2 + core + halo + ring, 0, 1) * np.clip((1 - r) * 5, 0, 1)
    rgb = np.clip(0.8 + 0.2 * (core + star), 0, 1)
    return save("fx2_star_flare", rgb, a)


def smoke_wisp():
    w = h = 512
    x, y = grid(w, h)
    n = noise(w, h, 6, 3, 11)
    n2 = noise(w, h, 5, 5, 23)
    # warp the radial mask by the noise for a ragged edge
    xx, yy = x + (n2 - 0.5) * 0.5, y + (n - 0.5) * 0.5
    r = np.sqrt(xx * xx + yy * yy)
    mask = np.clip(1 - r / 0.85, 0, 1) ** 1.5
    dens = np.clip((n - 0.32) * 2.2, 0, 1)
    a = np.clip(mask * (0.35 + 0.65 * dens), 0, 1) * np.clip((1 - np.sqrt(x * x + y * y)) * 3, 0, 1)
    rgb = 0.62 + 0.38 * n2
    return save("fx2_smoke_wisp", rgb, a)


def shock_ring():
    w = h = 1024
    x, y = grid(w, h)
    r = np.sqrt(x * x + y * y)
    ang = np.arctan2(y, x)
    n = noise(w, h, 4, 8, 5)
    edge = 0.82
    inner = np.exp(-(np.maximum(edge - r, 0) / 0.16) ** 1.4) * (r < edge + 0.02)
    front = np.exp(-((r - edge) / 0.018) ** 2)
    streak = (0.65 + 0.35 * np.sin(ang * 36 + n * 6)) * inner
    a = np.clip(front * 1.2 + streak * 0.55, 0, 1) * np.clip((0.98 - r) * 20, 0, 1)
    rgb = 0.8 + 0.2 * front
    return save("fx2_shock_ring", rgb, a)


def swing_trail():
    # the player's swing trail: a soft band across its width with fine light streaks running along it
    w, h = 512, 128
    x, y = grid(w, h)
    n = noise(w, h, 4, 6, 31)
    band = np.clip(1 - np.abs(y) ** 1.6, 0, 1)
    lines = np.zeros_like(y)
    for c, s, a in ((-0.55, 0.035, 0.5), (-0.15, 0.025, 0.7), (0.2, 0.03, 0.8), (0.62, 0.04, 0.55)):
        lines += np.exp(-((y - c - (n - 0.5) * 0.08) / s) ** 2) * a
    head = np.clip((x + 1) * 2.5, 0, 1)  # the newest end (u 0) stays bright, it fades along the length
    a = np.clip(band * 0.45 + lines * 0.6, 0, 1) * (0.55 + 0.45 * (1 - (x + 1) / 2)) * head
    rgb = np.clip(0.85 + lines * 0.3, 0, 1)
    return save("fx2_swing_trail", rgb, a)


os.makedirs(OUT, exist_ok=True)
ONLY = globals().get("ONLY")
for f in (slash_streak, spark, star_flare, smoke_wisp, shock_ring, swing_trail):
    if ONLY is None or f.__name__ in ONLY:
        print(f())
