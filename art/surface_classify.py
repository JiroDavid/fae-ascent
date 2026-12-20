"""Shared by surface_split.py: names each palette swatch's colour family (city_palette.py) so a baked Aster set can be
split into one mesh per surface kind and given a Roblox material instead of a flat atlas texel."""
import colorsys
import importlib.util

spec = importlib.util.spec_from_file_location("city_palette", r"E:\Roblox Games\anime-fighter\art\city_palette.py")
CP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CP)

FAMILIES = {
    "stone": CP.CITY_STONE + CP.CITY_PAVE,
    "stonedark": CP.CITY_STONE_DARK,
    "trim": CP.CITY_TRIM,
    "plaster": CP.CITY_PLASTER,
    "terra": CP.CITY_TERRA,
    "orange": CP.CITY_ORANGE,
    "teal": CP.CITY_TEAL + CP.CITY_TEAL_DARK,
    "greenroof": CP.CITY_GREEN_ROOF,
    "timber": CP.CITY_TIMBER,
    "timberdark": CP.CITY_TIMBER_DARK,
    "navy": (CP.CITY_NAVY,),
    "gold": (CP.CITY_GOLD,),
    "wine": (CP.CITY_WINE,),
    "iron": (CP.CITY_IRON,),
    "lawn": CP.CITY_LAWN,
}


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def enc(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


REFS = []
for fam, hexes in FAMILIES.items():
    for h in hexes:
        rgb = hexrgb(h)
        REFS.append((fam, rgb))
        REFS.append((fam, tuple(enc(lin(v) * 0.36 * w) for v, w in zip(rgb, (1.3, 1.02, 0.66)))))


def family(rgb):
    """Nearest family by hue-weighted distance; very grey or very dark texels fall to iron, unmatched ones to misc."""
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    best, bd = "misc", 9.0
    for fam, ref in REFS:
        rh, rs, rv = colorsys.rgb_to_hsv(*ref)
        dh = min(abs(h - rh), 1 - abs(h - rh)) * min(s, rs) * 2.2
        d = (dh * dh + (s - rs) ** 2 + (v - rv) ** 2 * 0.6) ** 0.5
        if d < bd:
            best, bd = fam, d
    if bd > 0.22:
        if v < 0.22:
            return "iron", bd
        return "misc", bd
    return best, bd
