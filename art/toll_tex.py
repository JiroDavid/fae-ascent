"""python3 art/toll_tex.py  paints the one 1024 atlas of the road band's camp kit: full width strips, each tiling along"""
import os

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "toll", "tex")
N = 1024
# strip, share of the atlas from the top. art/toll_kit.py reads the same list
STRIPS = (("timber", 0.24), ("canvas", 0.22), ("wine", 0.14), ("iron", 0.10), ("rope", 0.08), ("gold", 0.06),
          ("paper", 0.06), ("leather", 0.10))


def noise(rng, w, h, sx, sy):
    """noise that wraps along x"""
    fx = np.fft.fftfreq(w)[None, :]
    fy = np.fft.fftfreq(h)[:, None]
    k = np.exp(-2 * (np.pi ** 2) * ((fx * sx) ** 2 + (fy * sy) ** 2))
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((h, w))) * k).real
    return ((a - a.mean()) / (a.std() + 1e-9)).astype(np.float32)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def strip(name, h, rng):
    y, x = np.mgrid[0:h, 0:N].astype(np.float32)
    n = lambda sx, sy: noise(rng, N, h, sx, sy)
    metal = np.zeros((h, N), np.float32)
    if name == "timber":
        grain = n(90, 1.6)
        colour = mix(rgb("5E4531"), rgb("866444"), ss(-1.4, 1.4, grain + 0.5 * n(200, 9)))
        boards = h / 4
        seam = np.exp(-(((y % boards) - 1.5) / 1.8) ** 2)
        knot = ss(2.0, 2.8, n(9, 5))
        colour = mix(mix(colour, rgb("3A2A1C"), seam * 0.85), rgb("3F2D1E"), knot)
        height = grain * 1.1 - seam * 5 + n(3, 3) * 0.3
        rough = 0.8 + 0.05 * grain
    elif name == "canvas":
        weave = (np.sin(x * np.pi / 3) * np.sin(y * np.pi / 3))
        blot = n(60, 30)
        colour = mix(rgb("B4A585"), rgb("CDBF9E"), ss(-1.3, 1.3, n(130, 50)))
        colour = mix(colour, rgb("857458"), ss(0.7, 2.2, blot) * 0.6)
        seam = np.exp(-(((x % 341) - 8) / 2.2) ** 2)
        colour = mix(colour, rgb("85765A"), seam * 0.7) * (1 + 0.04 * weave)[..., None]
        height = weave * 0.5 + n(22, 40) * 2.2 - seam * 2
        rough = np.full((h, N), 0.92, np.float32)
    elif name == "wine":
        weave = (np.sin(x * np.pi / 3) * np.sin(y * np.pi / 3))
        colour = mix(rgb("6E232E"), rgb("96323E"), ss(-1.3, 1.3, n(100, 40)))
        colour = mix(colour, rgb("4C1C22"), ss(0.8, 2.2, n(50, 26)) * 0.6) * (1 + 0.06 * weave)[..., None]
        height = weave * 0.5 + n(20, 40) * 2
        rough = np.full((h, N), 0.9, np.float32)
    elif name == "iron":
        colour = mix(rgb("34302E"), rgb("5A5450"), ss(-1.3, 1.3, n(30, 14)))
        rust = ss(0.9, 2.1, n(18, 10))
        colour = mix(colour, rgb("6A4630"), rust * 0.6)
        height = n(5, 5) * 1.2
        rough = 0.5 + 0.25 * rust
        metal = 0.85 - 0.6 * rust
    elif name == "rope":
        twist = np.sin((x + y * 1.4) * 2 * np.pi / 32)
        colour = mix(rgb("6F5B3A"), rgb("B39A66"), ss(-0.9, 0.9, twist + 0.3 * n(6, 6)))
        height = twist * 3
        rough = np.full((h, N), 0.93, np.float32)
    elif name == "gold":
        colour = mix(rgb("8F6A2C"), rgb("D0A24C"), ss(-1.4, 1.4, n(14, 8)))
        height = n(4, 4) * 0.8
        rough = 0.32 + 0.1 * ss(-1, 1, n(20, 20))
        metal = np.full((h, N), 0.9, np.float32)
    elif name == "paper":
        colour = mix(rgb("C9B98F"), rgb("DDD0AA"), ss(-1.3, 1.3, n(40, 16)))
        # lines of a clerk's hand
        line = ((y % 15) < 3) & (noise(rng, N, h, 4, 0.5) > -0.3) & ((x % 256) > 24)
        colour = mix(colour, rgb("4A3B2A"), line.astype(np.float32) * 0.8)
        height = n(3, 3) * 0.4
        rough = np.full((h, N), 0.85, np.float32)
    else:
        crease = np.exp(-(n(22, 14) / 0.12) ** 2)
        colour = mix(rgb("5B412B"), rgb("86643F"), ss(-1.3, 1.3, n(60, 30)))
        colour = mix(colour, rgb("3C2A1C"), crease * 0.6)
        height = n(4, 4) * 0.8 - crease * 1.5
        rough = 0.66 + 0.1 * n(20, 20)
    gy, gx = np.gradient(height)
    nz = np.ones_like(height)
    v = np.stack((-gx * 0.6, gy * 0.6, nz), -1)
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    return colour, v * 127.5 + 127.5, rough, metal


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(29)
    parts, top = [], 0
    for i, (name, share) in enumerate(STRIPS):
        h = N - top if i == len(STRIPS) - 1 else int(round(N * share))
        top += h
        parts.append(strip(name, h, rng))
    for k, key in enumerate(("color", "normal", "rough", "metal")):
        a = np.concatenate([p[k] for p in parts], 0)
        if key in ("rough", "metal"):
            a = a * 255
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f"toll_{key}.png"))
    print("toll atlas", N)


if __name__ == "__main__":
    main()
