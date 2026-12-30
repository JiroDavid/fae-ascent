"""PBR maps for the graphics pass, from Poly Haven (CC0). Run: python art/pbr_sets.py (needs Pillow and numpy).
Writes 1024 jpgs to art/out/tex/pbr/. Nothing is uploaded here; docs/GRAPHICS.md lists what to upload."""

import json
import os
import urllib.request

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "tex", "pbr")
SRC = os.path.join(OUT, "src")
UA = {"User-Agent": "asset-fetch/1.0"}
SIZE = 1024
RNG = np.random.default_rng(1230)

# new dry variants: colour, normal and roughness
NEW = {
    "plaster": "white_plaster_02",
    "rooftile": "clay_roof_tiles",
    "timber": "brown_planks_03",
    "ground": "forrest_ground_01",
    "infected": "brown_mud_leaves_01",
}
# wet roughness only, over the colour and normal maps the FA_ variants already use (art/fetch_tex.py)
WET = {
    "cobble": ("cobblestone_floor_08", 0.42),
    "stone": ("stone_brick_wall_001", 0.2),
    "plank": ("weathered_brown_planks", 0.22),
    "rock": ("rock_face_03", 0.34),
}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()


def maps(asset):
    """the named maps of one Poly Haven asset as float arrays 0..1"""
    files = None
    out = {}
    for key in ("Diffuse", "nor_gl", "Rough", "Displacement"):
        dest = os.path.join(SRC, f"{asset}_{key}.jpg")
        if not os.path.exists(dest):
            files = files or json.loads(get("https://api.polyhaven.com/files/" + asset))
            with open(dest, "wb") as f:
                f.write(get(files[key]["1k"]["jpg"]["url"]))
        image = Image.open(dest)
        if image.mode.startswith("I"):
            image = Image.fromarray((np.asarray(image) / 257).astype(np.uint8))
        image = image.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
        out[key] = np.asarray(image, np.float32) / 255
    return out


def blur(a, sigma):
    """gaussian blur that wraps round, so the result still tiles"""
    fy = np.fft.fftfreq(a.shape[0])[:, None]
    fx = np.fft.fftfreq(a.shape[1])[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx**2 + fy**2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g)).astype(np.float32)


def noise(sigma):
    n = blur(RNG.standard_normal((SIZE, SIZE)).astype(np.float32), sigma)
    return (n - n.mean()) / n.std()


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def puddles(height, share):
    """1 where water stands: the low places of the surface, gathered into patches. share = part of the area"""
    h = blur(height, 3)
    h = (h - h.mean()) / (h.std() + 1e-6)
    field = -h + 0.9 * noise(46)
    edge = np.quantile(field, 1 - share)
    return smooth(edge - 0.35, edge + 0.25, field)


def save(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + ".jpg"), quality=92)


def light(colour, mean=0.8, chroma=0.15, contrast=0.7):
    """near-neutral and light, so that the part's palette colour decides the hue"""
    lum = colour @ np.array([0.3, 0.59, 0.11], np.float32)
    flat = np.clip(mean + (lum * (mean / lum.mean()) - mean) * contrast, 0, 1)
    return flat[..., None] + (colour - lum[..., None]) * chroma


def infected(m):
    """dead earth with swollen wine-red veins (CITY_WINE); the veins stay glossy, like wet flesh"""
    wine = np.array([0x8C, 0x2F, 0x3A], np.float32) / 255
    base = light(m["Diffuse"], 0.58, 0.25)
    warp = noise(22) * 0.35
    ridge = 1 - np.abs(noise(30) + warp)
    fine = 1 - np.abs(noise(11) + warp)
    veins = np.maximum(smooth(0.78, 0.96, ridge), smooth(0.85, 0.98, fine) * 0.6)
    # broken up, or the veins read as one even net
    veins *= smooth(-0.9, 0.3, noise(70))
    halo = blur(veins, 9)
    colour = base * (1 - 0.35 * halo[..., None]) + wine * 0.35 * halo[..., None]
    colour = colour * (1 - veins[..., None]) + wine * (0.75 + 0.5 * veins[..., None]) * veins[..., None]
    height = blur(veins, 3) * 10
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
    n = m["nor_gl"] * 2 - 1
    # OpenGL maps: green points up the image, against the row index
    n = np.stack([n[..., 0] - dx, n[..., 1] + dy, n[..., 2]], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    rough = m["Rough"][..., 0] * (1 - veins) + 0.16 * veins
    return colour, n * 0.5 + 0.5, rough


def main():
    os.makedirs(SRC, exist_ok=True)
    sheet = []
    for name, asset in NEW.items():
        m = maps(asset)
        if name == "infected":
            colour, normal, rough = infected(m)
        else:
            colour, normal, rough = light(m["Diffuse"]), m["nor_gl"], m["Rough"][..., 0]
        save(f"{name}_color", colour)
        save(f"{name}_normal", normal)
        save(f"{name}_rough", rough)
        sheet.append(colour)
        if name == "infected":
            wet = puddles(m["Displacement"][..., 0], 0.4)
            save("infected_rough_wet", rough * 0.5 * (1 - wet) + 0.05 * wet)
        print(name, asset)
    for name, (asset, share) in WET.items():
        m = maps(asset)
        wet = puddles(m["Displacement"][..., 0], share)
        save(f"{name}_rough_wet", m["Rough"][..., 0] * 0.55 * (1 - wet) + 0.05 * wet)
        print(name, asset, "wet")
    row = np.concatenate([np.asarray(Image.fromarray((c * 255).clip(0, 255).astype(np.uint8)).resize((320, 320))) for c in sheet], 1)
    Image.fromarray(row).save(os.path.join(OUT, "preview.jpg"))


main()
