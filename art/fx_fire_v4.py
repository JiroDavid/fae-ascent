"""Animated effect textures v4: an explosion, a flame, a puff of smoke (4 x 4 frames, 1024), an impact flash and a scorch.
The first three are clouds of rolling noise looked through from the front and lit from above, so they have body and tear like fire.
blender -b --factory-startup -P art/fx_fire_v4.py            writes art/out/fx4/*.png and a preview on grey
Colour of the fire is baked (white hot to dark red), smoke, flash and scorch are for tinting.
"""
import os
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "fx4")
os.makedirs(OUT, exist_ok=True)
N = 256
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
CX, CY = X / N - 0.5, Y / N - 0.5  # y down


def fbm(rng, base=4, octaves=5, fall=0.55):
    out, amp = np.zeros((N, N), np.float32), 1.0
    for o in range(octaves):
        n = min(base * 2**o, N)
        g = rng.standard_normal((n, n))
        f = np.fft.fft2(g)
        big = np.zeros((N, N), complex)
        h = n // 2
        big[:h, :h], big[-h:, :h], big[:h, -h:], big[-h:, -h:] = f[:h, :h], f[-h:, :h], f[:h, -h:], f[-h:, -h:]
        layer = np.real(np.fft.ifft2(big))
        out += amp * (layer / (layer.std() + 1e-9)).astype(np.float32)
        amp *= fall
    return out / out.std()


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def vignette():
    r = np.maximum(np.abs(CX), np.abs(CY)) * 2
    return 1 - smooth(0.84, 0.98, r)


STOPS = [(0.0, (0.20, 0.03, 0.02)), (0.22, (0.62, 0.09, 0.02)), (0.45, (0.98, 0.33, 0.05)), (0.68, (1.0, 0.68, 0.20)), (0.88, (1.0, 0.93, 0.66)), (1.0, (1.0, 0.99, 0.93))]


def heat(t):
    t = np.clip(t, 0, 1)
    p = [s[0] for s in STOPS]
    return np.stack([np.interp(t, p, [s[1][k] for s in STOPS]) for k in range(3)], -1)


def save(name, rgb, alpha):
    h, w = alpha.shape
    px = np.zeros((h, w, 4), np.float32)
    px[..., :3], px[..., 3] = np.clip(rgb, 0, 1), np.clip(alpha, 0, 1)
    for tag, data in ((name, px), (name + "_preview", None)):
        if data is None:
            data = px.copy()
            data[..., :3] = px[..., :3] * px[..., 3:] + 0.36 * (1 - px[..., 3:])
            data[..., 3] = 1
        img = bpy.data.images.new(tag, w, h, alpha=True)
        img.alpha_mode = "STRAIGHT"
        img.colorspace_settings.name = "sRGB"
        img.pixels.foreach_set(np.ascontiguousarray(data[::-1]).ravel())
        img.filepath_raw = os.path.join(OUT, tag + ".png")
        img.file_format = "PNG"
        img.save()
        bpy.data.images.remove(img)


def sheet(frames):
    out = np.zeros((N * 4, N * 4) + frames[0].shape[2:], np.float32)
    for i, f in enumerate(frames):
        r, c = divmod(i, 4)
        out[r * N:(r + 1) * N, c * N:(c + 1) * N] = f
    return out


G = 64
_g = np.random.default_rng(41).random((G, G, G)).astype(np.float32)


def noise3(p):
    """smooth noise 0 to 1 that repeats every G"""
    i = np.floor(p).astype(int)
    f = p - i
    f = f * f * (3 - 2 * f)
    a, b = i % G, (i + 1) % G
    x0, y0, z0, x1, y1, z1 = a[..., 0], a[..., 1], a[..., 2], b[..., 0], b[..., 1], b[..., 2]
    fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
    c0 = (_g[x0, y0, z0] * (1 - fx) + _g[x1, y0, z0] * fx) * (1 - fy) + (_g[x0, y1, z0] * (1 - fx) + _g[x1, y1, z0] * fx) * fy
    c1 = (_g[x0, y0, z1] * (1 - fx) + _g[x1, y0, z1] * fx) * (1 - fy) + (_g[x0, y1, z1] * (1 - fx) + _g[x1, y1, z1] * fx) * fy
    return c0 * (1 - fz) + c1 * fz


# each octave looks along other axes, or the grid of the noise shows as squares
_q, _ = np.linalg.qr(np.random.default_rng(8).standard_normal((3, 3)))
TURNS = [np.linalg.matrix_power(_q, k + 1).astype(np.float32) for k in range(6)]


def puffs(p, octaves=4):
    """round heaps with sharp creases between them, 0 to 1, about 0.55 on average"""
    out, amp, total = 0.0, 1.0, 0.0
    for k in range(octaves):
        out = out + amp * np.clip(np.abs(noise3(p @ TURNS[k] * 2.03**k + 17.3 * k) * 2 - 1) * 1.9, 0, 1.15)
        total += amp
        amp *= 0.5
    return out / total


def licks(p, octaves=4):
    """thin bright ridges, 0 to 1"""
    return 1 - 0.8 * puffs(p, octaves)


STEPS = 56


def march(dense, colour, half=0.47):
    """looks through a cloud from the front. dense(points) -> thickness, colour(points, thickness, shade) -> rgb"""
    rgb, clear = np.zeros((N, N, 3), np.float32), np.ones((N, N), np.float32)
    dz = 2 * half / STEPS
    for k in range(STEPS):
        z = np.full((N, N), half - (k + 0.5) * dz, np.float32)
        p = np.stack([CX, -CY, z], -1)
        d = dense(p)
        if not (d > 0).any():
            continue
        # how much cloud lies toward the light, up and a little in front
        shade = np.exp(-(dense(p + np.array([0.01, 0.045, 0.03])) + dense(p + np.array([0.02, 0.10, 0.06]))) * 1.1)
        a = 1 - np.exp(-d * dz * 60)
        rgb += (clear * a)[..., None] * colour(p, d, shade)
        clear *= 1 - a
    alpha = 1 - clear
    return rgb / np.maximum(alpha, 1e-4)[..., None], alpha


def blast():
    rgbs, alphas, edge = [], [], vignette()
    for i in range(16):
        t = i / 15
        size = 0.17 + 0.17 * (1 - np.exp(-5.5 * t))
        lump = 0.05 + 0.13 * min(1, t * 2.5)
        gone = smooth(0.35, 1.0, t)

        def dense(p):
            r = np.linalg.norm(p, axis=-1) + 1e-5
            way = p / r[..., None]
            n = puffs(way * 2.1 + p * 3.0 + np.array([0, -1.1 * t, 0.7 * t]) + 5.0)
            holes = puffs(p * 9 + np.array([3.0, -2.2 * t, 8.0]), 3)
            d = (size + lump * (n - 0.55) * 1.7 - r) * 26
            return np.clip(d - gone * 9.0 * (1.15 - holes) , 0, 3)

        def colour(p, d, shade):
            r = np.linalg.norm(p, axis=-1)
            way = p / (r[..., None] + 1e-5)
            crease = 0.95 - puffs(way * 2.1 + p * 3.0 + np.array([0, -1.1 * t, 0.7 * t]) + 5.0)
            # white hot first, then the light sinks into the creases and the heaps turn to soot
            hot = 1.32 - 1.75 * t**0.62 + 1.9 * (crease - 0.34) * min(1, t * 3) - 0.25 * (r / size) * t
            fire = heat(hot)
            soot = np.array([0.17, 0.12, 0.11]) * (0.45 + 1.3 * shade[..., None])
            k = smooth(-0.05, 0.30, hot)[..., None]
            return fire * k + soot * (1 - k)

        rgb, a = march(dense, colour)
        rgbs.append(rgb)
        alphas.append(smooth(0.05, 0.75, a) * edge * (1 - 0.55 * smooth(0.6, 1.0, t)))
    save("fx4_blast", sheet(rgbs), sheet(alphas))


def flame():
    # licks torn upward: wide and white at the foot, ending in tongues that let go
    rgbs, alphas, edge = [], [], vignette()
    for i in range(16):
        t = i / 15
        grow = smooth(0, 0.22, t + 0.07)
        leave = smooth(0.45, 1.0, t)

        def shape(p):
            h = (p[..., 1] + 0.42) / (0.88 * (0.45 + 0.55 * grow))
            scroll = np.array([0, -2.6 * t - 0.2, 0.5 * t])
            bend = (noise3(p * 4.2 + scroll * 1.5 + 9) - 0.5) * 0.30 * np.clip(h, 0, 1.2)
            bend2 = (noise3(p * 4.2 + scroll * 1.5 + 31) - 0.5) * 0.30 * np.clip(h, 0, 1.2)
            x, z = p[..., 0] + bend, p[..., 2] + bend2
            r = np.sqrt(x**2 + z**2)
            hc = np.clip(h, 0, 1)
            # pointed at the foot, widest at a quarter, three tongues above that
            wide = 0.23 * grow * (0.75 + 0.25 * np.clip(hc / 0.2, 0, 1)) * (1 - hc) ** 0.9
            way = np.arctan2(z, x)
            tongue = 0.5 + 0.5 * np.sin(way * 3 + 5.5 * h - 9 * t + 4 * (noise3(p * 5 + scroll) - 0.5))
            wide = wide * (1 - smooth(0.12, 0.6, hc) * 0.95 * tongue)
            lick = licks(np.stack([x * 6, p[..., 1] * 2.6, z * 6], -1) + scroll * 1.4, 4)
            return h, r, wide, lick

        def dense(p):
            h, r, wide, lick = shape(p)
            d = (wide + 0.24 * (lick - 0.60) * np.clip(h * 3, 0.35, 1) - r) * 26
            d = d - leave * 7 * (1.05 - lick) - 10 * np.clip(leave * 0.75 - h, 0, 1)
            return np.where((h > 0) & (h < 0.99), np.clip(d, 0, 2.2), 0)

        def colour(p, d, shade):
            h, r, wide, lick = shape(p)
            hot = 1.12 - 0.62 * np.clip(h, 0, 1.2) - 0.5 * leave + 0.75 * (lick - 0.6) - 0.55 * r / (wide + 0.03) * 0.6
            return heat(np.maximum(hot, 0.16))

        rgb, a = march(dense, colour, 0.3)
        rgbs.append(rgb)
        # the foot fades out, so flames side by side melt into one fire
        foot = smooth(-0.40, -0.12, -CY - 3.2 * CX**2)
        alphas.append(smooth(0.08, 0.7, a) * edge * foot * (1 - 0.5 * smooth(0.75, 1.0, t)))
    save("fx4_flame", sheet(rgbs), sheet(alphas))


def smoke():
    rgbs, alphas, edge = [], [], vignette()
    for i in range(16):
        t = i / 15
        size = 0.18 + 0.15 * (1 - np.exp(-3.5 * t))
        gone = smooth(0.15, 1.0, t)

        def dense(p):
            r = np.linalg.norm(p, axis=-1) + 1e-5
            n = puffs(p * (10.5 - 2.5 * t) + np.array([0, -0.9 * t, 0.6 * t]) + 31.0, 3)
            holes = puffs(p * 7 + np.array([1.0, -1.2 * t, 4.0]), 4)
            return np.clip((size + 0.13 * (n - 0.45) - r) * 11 - gone * 5.0 * (1.0 - 0.7 * holes), 0, 1.6) * (1 - 0.55 * t)

        def colour(p, d, shade):
            return np.repeat(np.clip(0.30 + 0.72 * shade**0.8, 0, 1)[..., None], 3, -1)

        rgb, a = march(dense, colour)
        rgbs.append(rgb)
        alphas.append(a * edge * (1 - 0.8 * smooth(0.55, 1.0, t)))
    save("fx4_smoke", sheet(rgbs), sheet(alphas))


def flash():
    # hard white splinters of uneven length, a small core, a little ring of light: the frame of a hit
    M = 512
    y, x = np.mgrid[0:M, 0:M] / M - 0.5
    r, a = np.sqrt(x**2 + y**2), np.arctan2(y, x)
    rng = np.random.default_rng(3)
    s = np.zeros((M, M))
    for i in range(15):
        way = i / 15 * 2 * np.pi + rng.uniform(-0.16, 0.16)
        long = rng.choice([0.2, 0.28, 0.36, 0.47], p=[0.3, 0.3, 0.25, 0.15])
        wide = rng.uniform(0.012, 0.030)
        along = x * np.cos(way) + y * np.sin(way)
        off = np.abs(-x * np.sin(way) + y * np.cos(way))
        w = wide * np.clip(1 - along / long, 0, 1) * smooth(-0.02, 0.05, along)
        s = np.maximum(s, smooth(1.0, 0.55, off / (w + 1e-5)) * (along > 0) * (along < long))
    core = smooth(0.105, 0.06, r * (1 + 0.12 * np.sin(a * 7)))
    glow = np.exp(-((r / 0.13) ** 2)) * 0.55
    alpha = np.clip(np.maximum(np.maximum(s, core), glow), 0, 1)
    save("fx4_flash", np.ones((M, M, 3)), alpha * smooth(0.5, 0.47, r))


def scorch():
    # burnt ground: black in the middle, thrown out in uneven rays, nothing round about its edge
    M = 512
    y, x = np.mgrid[0:M, 0:M] / M - 0.5
    r, a = np.sqrt(x**2 + y**2), np.arctan2(y, x)
    rng = np.random.default_rng(9)
    n = np.kron(fbm(rng, 6, 5), np.ones((2, 2)))
    rays = sum(np.sin(a * k + rng.uniform(0, 6.28)) / k**0.55 for k in (3, 5, 8, 13, 21, 34, 47))
    reach = 0.27 + 0.045 * rays + 0.02 * n
    alpha = smooth(1.0, 0.45, r / np.clip(reach, 0.08, 0.47)) * np.clip(0.82 + 0.16 * n, 0, 1)
    save("fx4_scorch", np.ones((M, M, 3)), alpha * smooth(0.49, 0.44, r))


import sys

ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for make in (blast, flame, smoke, flash, scorch):
    if ONLY and make.__name__ not in ONLY:
        continue
    make()
    print("FX4", make.__name__, flush=True)
