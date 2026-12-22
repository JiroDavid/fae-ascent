"""Held weapons: the meshes a player carries, one per weapon type and tier, baked colour maps.
Types follow src/shared/Data/WeaponTypes.luau; tiers are wood (training), iron and fae. A tier changes the shape
first (wood is thick and blunt with pegs and lashings, iron is forged with plain fittings, fae is refined with gilt,
the star-and-crescent motif and a small gem), the material second. Glow stays a few small pieces on fae only.

Headless:  blender -b --factory-startup --python art/held_weapons.py -- [--bake] [--export] [--render]
Live:      exec(open(r"E:/Roblox Games/anime-fighter/art/held_weapons.py").read(), {"ARGV": [...]})
Writes art/out/held_weapons/ (HeldWeapons.fbx, HW_<type>_<tier>.png maps, meta.json, sheet renders).
Run art/held_weapons_data.py afterwards with the upload ids to write src/shared/Data/HeldWeapons.luau.

Kit space (Blender): the hand is at the origin, the weapon points along +z, edges along x, flats facing y.
Export turns it so Roblox gets x = kit y, y = kit x, z = -kit z: the tip on -z, the edge up and down, which is
the weapon space of Looks.luau and ItemModel.luau. Extents match the part-built looks so the swing trail fits.
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"E:/Roblox Games/anime-fighter/art"
try:
    ARGS = ARGV  # noqa: F821
except NameError:
    ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.path.insert(0, HERE)

# the shared mesh helpers (Piece, blade, lathe, wrapped_grip...) of weapon kit v2, without running its build
_src = open(os.path.join(HERE, "weapon_kit_v2.py")).read()
_cut = "# ==================================================================== the weapons"
assert _cut in _src
_ns = {"__file__": os.path.join(HERE, "weapon_kit_v2.py"), "ARGV": [], "__name__": "weapon_kit_v2_helpers"}
exec(compile(_src.split(_cut)[0], "weapon_kit_v2_helpers", "exec"), _ns)
Piece, V, T, rotx, roty, rotz, bez, lerp, TAU = (_ns[k] for k in ("Piece", "V", "T", "rotx", "roty", "rotz", "bez", "lerp", "TAU"))
import kit_check
import kit_bake

COLL = "faeascent_held_weapons"
OUT = os.path.join(HERE, "out", "held_weapons")
# --only lute,claws builds just those types; --out <dir> writes there instead (a partial re-upload of a few pieces)
ONLY = set(ARGS[ARGS.index("--only") + 1].split(",")) if "--only" in ARGS else set()
if "--out" in ARGS:
    OUT = ARGS[ARGS.index("--out") + 1]
TIERS = ("wood", "iron", "fae")

# colours: training wood from Looks.PAINT.wood, metals and gilt from PALETTES_V2 aster in Weapons.luau
PAL = {
    "wood_oak": (176, 132, 84), "wood_dark": (104, 70, 42), "wood_haft": (128, 92, 60),
    "cloth_leather": (70, 44, 36), "cloth_linen": (236, 226, 200), "cloth_red": (140, 47, 58),
    "cloth_cord": (70, 52, 40),
    "metal_iron": (84, 78, 76), "metal_steel": (176, 184, 194), "metal_edge": (226, 232, 238),
    "metal_fuller": (124, 134, 148), "metal_forged": (128, 130, 138), "metal_forgededge": (214, 216, 220),
    "metal_forgedful": (70, 70, 76), "metal_gold": (192, 146, 70), "metal_cream": (236, 228, 212),
    "paint_red": (140, 47, 58), "paint_cream": (236, 228, 212), "paint_gem": (52, 151, 159),
    "paint_water": (92, 190, 255), "paint_hole": (40, 26, 22),
    "Glow": (90, 222, 226),
}
# per tier: blade flat, edge, fuller, fittings, trim, grip core, grip wrap
MATS = {
    "wood": dict(flat="wood_oak", edge="wood_oak", ful="wood_dark", fit="wood_dark", trim="metal_iron",
                 core="wood_dark", wrap="cloth_leather", shaft="wood_haft"),
    "iron": dict(flat="metal_forged", edge="metal_forgededge", ful="metal_forgedful", fit="metal_iron", trim="metal_iron",
                 core="cloth_leather", wrap="cloth_cord", shaft="wood_dark"),
    "fae": dict(flat="metal_steel", edge="metal_edge", ful="metal_fuller", fit="metal_gold", trim="metal_cream",
                core="cloth_red", wrap="metal_gold", shaft="wood_dark"),
}


def taper(w, tip=0.86, k=0.8, slope=0.0):
    def f(u):
        base = w - slope * u
        if u > tip:
            base = (w - slope * tip) * (1 - (u - tip) / (1 - tip)) ** k
        return base
    return f


def grip(p, tier, z0, z1, r, turns=6, squash=1.0):
    m = MATS[tier]
    if tier == "wood":
        p.wrapped_grip(z0, z1, r, int(turns * 1.6), m["core"], m["wrap"], 0.42, squash=squash)
    elif tier == "iron":
        p.wrapped_grip(z0, z1, r, turns, m["core"], m["wrap"], 0.3, diamond=True, squash=squash)
    else:
        p.wrapped_grip(z0, z1, r, turns, m["core"], m["wrap"], 0.22, squash=squash)


def collar(p, mat, z, r, h=0.05, sides=12):
    p.lathe(mat, [(r * 0.85, z - h), (r, z - h * 0.4), (r, z + h * 0.4), (r * 0.85, z + h)], sides)


def pommel(p, tier, z, r):
    """a pommel below z (towards -z)"""
    m = MATS[tier]
    if tier == "wood":
        p.lathe(m["fit"], [(r * 0.6, z), (r * 1.15, z - r * 0.5), (r * 1.2, z - r * 1.1), (r * 0.8, z - r * 1.6),
                           (0.0, z - r * 1.75)], 10)
        # a peg through the knob
        p.lathe(m["trim"], [(0.0, -r * 1.3), (r * 0.28, -r * 1.25), (r * 0.28, r * 1.25), (0.0, r * 1.3)], 6,
                T(0, 0, z - r * 0.9) @ rotx(math.pi / 2))
    elif tier == "iron":
        p.lathe(m["fit"], [(r * 0.6, z), (r, z - r * 0.4), (r * 0.7, z - r * 0.7)], 10)
        p.lathe(m["fit"], [(0.0, -r * 0.45), (r * 1.3, -r * 0.4), (r * 1.55, 0.0), (r * 1.3, r * 0.4), (0.0, r * 0.45)],
                10, T(0, 0, z - r * 1.9) @ rotx(math.pi / 2), phase=math.pi / 10)
    else:
        p.lathe(m["fit"], [(r * 0.6, z), (r, z - r * 0.4), (r * 0.7, z - r * 0.7)], 12)
        # an upright star with a gem on each face, a small point below
        p.star(m["fit"], r * 1.9, r * 0.75, 4, r * 0.9, r * 0.35, T(0, 0, z - r * 2.1))
        for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
            # the only glow on a fae sword: a small gem on each face of the pommel star
            p.gem("Glow", r * 0.5, r * 0.4, 6, T(0, y * r * 0.62, z - r * 2.1) @ rotx(a))
        p.lathe(m["trim"], [(0.0, z - r * 3.6), (r * 0.35, z - r * 3.7), (r * 0.3, z - r * 3.95), (0.0, z - r * 4.05)], 8)


def crossguard(p, tier, z, half, r=0.07, gem_r=0.06):
    """a guard across x at height z"""
    m = MATS[tier]
    if tier == "wood":
        p.box(m["fit"], (half * 2, r * 3.2, r * 2.4), (0, 0, z), bevel=r * 0.6, seg=2)
        for s in (1, -1):
            # lashing either side of the blade root
            p.box("cloth_leather", (r * 0.8, r * 3.5, r * 2.7), (half * 0.42 * s, 0, z), bevel=r * 0.2)
            p.lathe(m["trim"], [(0.0, -r * 1.75), (r * 0.35, -r * 1.7), (r * 0.35, r * 1.7), (0.0, r * 1.75)], 6,
                    T(half * 0.78 * s, 0, z) @ rotx(math.pi / 2))
    elif tier == "iron":
        p.box(m["fit"], (r * 4.0, r * 2.2, r * 2.0), (0, 0, z), bevel=r * 0.4, seg=2)
        for s in (1, -1):
            arm = bez((r * 1.6 * s, 0, z), (half * 0.6 * s, 0, z - r * 0.2), (half * s, 0, z + r * 0.8), 8)
            p.guard_arm(m["fit"], arm, r, r * 0.75, 8)
            p.lathe(m["fit"], [(0.0, -r * 0.9), (r * 1.0, -r * 0.6), (r * 1.0, r * 0.6), (0.0, r * 0.9)], 8,
                    T(half * 1.02 * s, 0, z + r * 0.95) @ rotx(math.pi / 2))
    else:
        p.box(m["fit"], (r * 4.4, r * 2.4, r * 2.2), (0, 0, z), bevel=r * 0.5, seg=2)
        for s in (1, -1):
            arm = bez((r * 1.8 * s, 0, z), (half * 0.62 * s, 0, z - r * 0.6), (half * s, 0, z + r * 2.4), 12)
            p.guard_arm(m["fit"], arm, r * 1.15, r * 0.45, 8)
            inner = bez((r * 1.8 * s, 0, z - r * 0.3), (half * 0.45 * s, 0, z - r * 1.6), (half * 0.62 * s, 0, z - r * 0.6), 8)
            p.guard_arm(m["trim"], inner, r * 0.55, r * 0.3, 6)
            p.star(m["fit"], r * 1.5, r * 0.55, 4, r * 0.7, r * 0.3, T(half * 1.03 * s, 0, z + r * 2.9))
        for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
            p.star(m["trim"], r * 2.6, r * 0.9, 4, r * 0.5, r * 0.3, T(0, y * r * 1.2, z))
            p.gem("paint_gem", gem_r, gem_r * 0.8, 8, T(0, y * r * 1.55, z) @ rotx(a))


def fae_runes(p, z0, z1, t_at, step=0.42, gold=True):
    """gilt marks stepping up the fuller on both faces"""
    z = z0
    k = 0
    while z < z1:
        tt = t_at(z) + 0.004
        for side in (-1, 1):
            if k % 2 == 0:
                p.star("metal_gold", 0.065, 0.024, 4, 0.012, 0.004, T(0, side * tt, z))
            else:
                p.box("metal_gold", (0.03, 0.012, 0.11), (0, side * tt, z), bevel=0.004)
        z += step
        k += 1


# ============================================================================== types

def blade_type(tier, name="blade", L=3.55, z0=0.72, gz=0.66, half=0.48, grip_z=(-0.62, 0.6)):
    p = Piece(f"HW_{name}_{tier}")
    m = MATS[tier]
    if tier == "wood":
        p.blade(L, taper(0.25, 0.88, 0.5), lambda u: 0.085, z0=z0, n=18, e=0.2, flat=m["flat"], edge=m["edge"],
                ful=m["ful"], fuller=lambda u: (0.045, 0.02) if 0.04 < u < 0.82 else None)
    elif tier == "iron":
        p.blade(L, taper(0.23, 0.84, 0.75, 0.04), lambda u: 0.058 - 0.02 * u, z0=z0, n=30, e=0.32, flat=m["flat"],
                edge=m["edge"], ful=m["ful"], fuller=lambda u: (0.05, 0.026) if 0.04 < u < 0.7 else None)
        p.box(m["flat"], (0.36, 0.13, 0.12), (0, 0, z0 - 0.02), bevel=0.03, seg=2)
    else:
        # a waisted leaf-point blade, wider near the tip, single swept curve to the point
        def w(u):
            base = 0.22 + 0.04 * math.sin(u * math.pi * 0.9)
            return base * (1 - ((u - 0.84) / 0.16) ** 1.0) ** 0.75 if u > 0.84 else base
        tf = lambda u: 0.06 - 0.022 * u
        p.blade(L, w, tf, z0=z0, n=40, e=0.34, flat=m["flat"], edge=m["edge"], ful=m["ful"],
                fuller=lambda u: (0.055, 0.028) if 0.04 < u < 0.74 else None)
        p.box(m["fit"], (0.4, 0.14, 0.13), (0, 0, z0 - 0.02), bevel=0.03, seg=2)
        fae_runes(p, z0 + 0.4, z0 + L * 0.7, lambda z: tf((z - z0) / L) - 0.028 * 0.7)
    crossguard(p, tier, gz, half)
    grip(p, tier, grip_z[0], grip_z[1], 0.12, 6)
    collar(p, m["fit"], grip_z[1], 0.13)
    collar(p, m["fit"], grip_z[0], 0.13)
    pommel(p, tier, grip_z[0] - 0.03, 0.1)
    return p


def greatsword(tier):
    p = Piece(f"HW_greatsword_{tier}")
    m = MATS[tier]
    L, z0 = 4.95, 0.95
    if tier == "wood":
        p.blade(L, taper(0.44, 0.9, 0.45), lambda u: 0.12, z0=z0, n=20, e=0.18, flat=m["flat"], edge=m["edge"],
                ful=m["ful"], fuller=lambda u: (0.08, 0.03) if 0.04 < u < 0.85 else None)
        # two rawhide lashings and an iron band where a real one would have a ricasso
        for z in (1.25, 1.5):
            p.box("cloth_leather", (0.92, 0.27, 0.09), (0, 0, z), bevel=0.02)
        p.box("metal_iron", (0.94, 0.28, 0.12), (0, 0, 2.6), bevel=0.02)
        for s in (1, -1):
            p.lathe("metal_iron", [(0.0, -0.16), (0.045, -0.15), (0.045, 0.15), (0.0, 0.16)], 6,
                    T(0.3 * s, 0, 2.6) @ rotx(math.pi / 2))
    elif tier == "iron":
        p.blade(L, taper(0.42, 0.86, 0.7, 0.06), lambda u: 0.09 - 0.032 * u, z0=z0, n=38, e=0.27, flat=m["flat"],
                edge=m["edge"], ful=m["ful"], fuller=lambda u: (0.11, 0.05) if 0.05 < u < 0.78 else None)
        p.box(m["flat"], (0.7, 0.21, 0.36), (0, 0, z0 + 0.08), bevel=0.04, seg=2)
        p.box(m["fit"], (0.74, 0.24, 0.07), (0, 0, z0 + 0.22), bevel=0.02)
    else:
        def w(u):
            base = 0.42 - 0.05 * u
            if u < 0.07:
                base += 0.07 * (1 - u / 0.07)
            if u > 0.86:
                base *= (1 - (u - 0.86) / 0.14) ** 0.75
            return base
        tf = lambda u: 0.095 - 0.035 * u
        p.blade(L, w, tf, z0=z0, n=44, e=0.27, flat=m["flat"], edge=m["edge"], ful=m["ful"],
                fuller=lambda u: (0.1, 0.045) if 0.06 < u < 0.78 else None)
        fae_runes(p, z0 + 0.55, z0 + L * 0.72, lambda z: tf((z - z0) / L) - 0.045 * 0.7, step=0.5)
    crossguard(p, tier, 0.85, 1.0, r=0.11, gem_r=0.09)
    grip(p, tier, -1.12, 0.72, 0.15, 9)
    collar(p, m["fit"], 0.74, 0.17)
    collar(p, m["fit"], -1.12, 0.17)
    pommel(p, tier, -1.16, 0.14)
    return p


def daggers(tier):
    p = Piece(f"HW_daggers_{tier}")
    m = MATS[tier]
    L, z0 = 1.6, 0.46
    if tier == "wood":
        p.blade(L, taper(0.19, 0.7, 0.7), lambda u: 0.07, z0=z0, n=14, e=0.22, flat=m["flat"], edge=m["edge"],
                ful=m["ful"])
    elif tier == "iron":
        p.blade(L, lambda u: 0.16 - 0.06 * u if u < 0.8 else (0.16 - 0.048) * (1 - (u - 0.8) / 0.2) ** 0.8,
                lambda u: 0.045 - 0.015 * u, z0=z0, n=22, e=0.38, flat=m["flat"], edge=m["edge"], ful=m["ful"],
                fuller=lambda u: (0.025, 0.014) if 0.05 < u < 0.7 else None)
    else:
        # a fang: one edge sweeps forward in a crescent
        p.blade(L + 0.15, lambda u: 0.07 + 0.11 * math.sin(min(u / 0.45, 1) * math.pi / 2) if u < 0.45
                else 0.18 * (1 - ((u - 0.45) / 0.55) ** 1.5) ** 0.9,
                lambda u: 0.045 - 0.016 * u, z0=z0, n=26, e=0.42, flat=m["flat"], edge=m["edge"], ful=m["ful"],
                cx=lambda u: -0.16 * u ** 2, fuller=lambda u: (0.02, 0.012) if 0.06 < u < 0.7 else None)
    if tier == "fae":
        # a crescent guard, horns towards the point
        p.torus(m["fit"], 0.3, 0.05, 20, 7, T(0, 0, 0.62) @ rotx(math.pi / 2), arc=(math.pi * 1.15, math.pi * 1.85))
        p.box(m["fit"], (0.26, 0.13, 0.15), (0, 0, 0.4), bevel=0.03, seg=2)
        p.gem("paint_gem", 0.05, 0.04, 6, T(0, -0.07, 0.36) @ rotx(math.pi / 2))
        p.gem("paint_gem", 0.05, 0.04, 6, T(0, 0.07, 0.36) @ rotx(-math.pi / 2))
    else:
        crossguard(p, tier, 0.4, 0.34, r=0.055)
    grip(p, tier, -0.42, 0.34, 0.1, 4)
    collar(p, m["fit"], -0.42, 0.11)
    pommel(p, tier, -0.44, 0.085)
    return p


def rapier(tier):
    p = Piece(f"HW_rapier_{tier}")
    m = MATS[tier]
    L, z0 = 4.25, 0.58
    if tier == "wood":
        p.lathe(m["flat"], [(0.0, z0 - 0.02), (0.075, z0), (0.07, z0 + L * 0.5), (0.055, z0 + L - 0.15),
                            (0.04, z0 + L - 0.04), (0.0, z0 + L)], 8)
        # a padded practice tip
        p.lathe("cloth_leather", [(0.0, z0 + L - 0.22), (0.08, z0 + L - 0.18), (0.1, z0 + L - 0.06), (0.0, z0 + L + 0.05)], 8)
    else:
        p.blade(L, lambda u: 0.075 - 0.035 * u if u < 0.92 else (0.075 - 0.032) * (1 - (u - 0.92) / 0.08) ** 0.7,
                lambda u: 0.045 - 0.02 * u, z0=z0, n=26, e=0.45, flat=m["flat"], edge=m["edge"], ful=m["ful"])
    # cup on the blade side of the hand
    cup = [(0.07, 0.0), (0.3, 0.06), (0.42, 0.13), (0.45, 0.17)]
    p.lathe(m["fit"], cup, 16 if tier != "wood" else 10, T(0, 0, 0.58) @ rotx(math.pi))
    p.box(m["fit"], (0.16, 0.11, 0.22), (0, 0, 0.6), bevel=0.02)
    if tier != "wood":
        p.tube(m["fit"], [(-0.62, 0, 0.5), (0, 0, 0.48), (0.62, 0, 0.5)], [0.035, 0.05, 0.035], 7)
        for s in (1, -1):
            p.lathe(m["fit"], [(0.0, -0.04), (0.05, -0.02), (0.05, 0.02), (0.0, 0.04)], 8, T(0.66 * s, 0, 0.5) @ roty(math.pi / 2))
        # knuckle bow on the edge side (Roblox +y, kit +x) down to the pommel
        p.tube(m["fit"], bez((0.3, 0, 0.42), (0.46, 0, -0.1), (0.07, 0, -0.55), 12), [0.03] * 13, 6)
    if tier == "fae":
        p.torus(m["trim"], 0.24, 0.025, 18, 5, T(0, 0, 0.44) @ rotx(math.pi / 2), arc=(0.0, math.pi))
        p.torus(m["trim"], 0.24, 0.025, 18, 5, T(0, 0, 0.44) @ rotx(math.pi / 2) @ rotz(math.pi), arc=(0.0, math.pi))
        p.star(m["fit"], 0.2, 0.08, 4, 0.06, 0.03, T(0, 0, 0.38))
        p.gem("paint_gem", 0.06, 0.05, 8, T(0, -0.36, 0.5) @ rotx(math.pi / 2))
        p.gem("paint_gem", 0.06, 0.05, 8, T(0, 0.36, 0.5) @ rotx(-math.pi / 2))
    grip(p, tier, -0.5, 0.43, 0.075, 7)
    collar(p, m["fit"], -0.5, 0.08)
    pommel(p, tier, -0.52, 0.075)
    return p


def claws(tier):
    p = Piece(f"HW_claws_{tier}")
    m = MATS[tier]
    # knuckle plate across the fist (kit y is across the knuckles), strap over the back of the hand
    plate = m["fit"]

    # the outer blades fan out from their root so the three read apart at play distance instead of one sliver
    def fan(y):
        return T(0, y, 0.6) @ rotx(-0.11 * (1 if y > 0 else -1 if y < 0 else 0)) @ T(0, 0, -0.6)
    p.box(plate, (0.42, 1.1, 0.46), (0.1, 0, 0.42), bevel=0.07, seg=2)
    p.box("cloth_leather", (0.24, 1.18, 0.62), (0.56, 0, 0.02), bevel=0.06, seg=2)
    for y in (-0.45, 0.45):
        p.box("cloth_leather", (0.62, 0.14, 0.42), (0.32, y, 0.13), bevel=0.04)
    if tier == "wood":
        for y in (-0.4, 0.0, 0.4):
            p.blade(1.55, taper(0.16, 0.7, 0.8), lambda u: 0.07, z0=0.6, n=12, e=0.25, flat=m["flat"], edge=m["edge"],
                    ful=m["ful"], cx=lambda u: -0.12 * u ** 2, M=fan(y))
            p.lathe(m["trim"], [(0.0, -0.3), (0.04, -0.28), (0.04, 0.28), (0.0, 0.3)], 6, T(0.0, y, 0.52) @ roty(math.pi / 2))
    else:
        long = 1.75 if tier == "iron" else 1.9
        for y, ln in ((-0.4, long * 0.88), (0.0, long), (0.4, long * 0.88)):
            p.blade(ln, lambda u: 0.16 * (1 - u ** 1.6) + 0.006, lambda u: 0.05 - 0.02 * u, z0=0.6, n=20, e=0.4,
                    flat=m["flat"], edge=m["edge"], ful=m["ful"], single=True,
                    cx=lambda u: -(0.22 if tier == "fae" else 0.14) * u ** 2, M=fan(y))
            p.lathe(m["trim"], [(0.0, -0.04), (0.06, -0.02), (0.06, 0.02), (0.0, 0.04)], 8, T(0.27, y, 0.5) @ roty(math.pi / 2))
    if tier == "fae":
        p.star(m["trim"], 0.24, 0.09, 4, 0.06, 0.03, T(0.33, 0, 0.42) @ roty(math.pi / 2))
        p.gem("paint_gem", 0.07, 0.05, 6, T(0.36, 0, 0.42) @ roty(math.pi / 2))
        for y in (-0.42, 0.42):
            p.box(m["trim"], (0.05, 0.12, 0.5), (0.33, y, 0.42), bevel=0.012)
    return p


def staff(tier):
    p = Piece(f"HW_staff_{tier}")
    m = MATS[tier]
    shaft = m["shaft"] if tier != "wood" else "wood_oak"
    p.lathe(shaft, [(0.1, -2.1), (0.13, -2.0), (0.14, -0.8), (0.135, 1.5), (0.12, 3.3), (0.11, 3.55)], 10, phase=0.15)
    p.lathe(m["trim"], [(0.0, -2.28), (0.08, -2.24), (0.13, -2.12), (0.13, -2.02), (0.1, -1.98)], 10)
    grip(p, tier, -0.6, 0.6, 0.142, 6)
    collar(p, m["fit"], 0.62, 0.15)
    collar(p, m["fit"], -0.62, 0.15)
    head = 4.4
    if tier == "wood":
        # a river stone held by two carved prongs and lashed in
        p.lathe(m["fit"], [(0.11, 3.5), (0.16, 3.6), (0.17, 3.8), (0.13, 3.9)], 10)
        for s in (1, -1):
            prong = bez((0.08 * s, 0, 3.85), (0.55 * s, 0, 4.2), (0.18 * s, 0, 4.95), 10)
            p.guard_arm("wood_oak", prong, 0.09, 0.05, 7)
        p.lathe("paint_water", [(0.0, head - 0.42), (0.3, head - 0.3), (0.42, head), (0.3, head + 0.3), (0.0, head + 0.42)], 12)
        for z in (3.62, 3.75):
            p.lathe("cloth_leather", [(0.17, z - 0.03), (0.185, z), (0.17, z + 0.03)], 10)
    elif tier == "iron":
        # an iron wave crest holding a glass orb
        collar(p, m["fit"], 3.55, 0.16, 0.08)
        p.lathe(m["fit"], [(0.12, 3.5), (0.2, 3.7), (0.16, 3.85)], 10)
        for k in range(3):
            a = k / 3 * TAU
            d = V(math.cos(a), math.sin(a), 0)
            pts = bez(V(0, 0, 3.8) + d * 0.12, V(0, 0, 4.0) + d * 0.6, V(0, 0, 4.75) + d * 0.22, 10)
            p.guard_arm(m["fit"], pts, 0.06, 0.03, 6)
        p.lathe("paint_water", [(0.0, head - 0.38), (0.28, head - 0.27), (0.38, head), (0.28, head + 0.27), (0.0, head + 0.38)], 14)
        p.lathe(m["fit"], [(0.0, 4.72), (0.07, 4.84), (0.0, 5.0)], 8)
    else:
        # the ring of the order around a crystal; the glow is only the crystal's small core
        p.lathe(m["fit"], [(0.11, 3.45), (0.16, 3.55), (0.18, 3.7), (0.13, 3.85), (0.11, 3.9)], 12)
        p.lathe(m["trim"], [(0.17, 3.6), (0.19, 3.63), (0.17, 3.66)], 12)
        ringM = T(0, 0, head) @ rotx(math.pi / 2)
        p.torus(m["fit"], 0.5, 0.05, 32, 8, ringM)
        p.torus(m["trim"], 0.42, 0.022, 32, 6, ringM)
        for k in range(4):
            a = k / 4 * TAU
            p.star(m["fit"], 0.13, 0.05, 4, 0.05, 0.03, T(math.cos(a) * 0.5, 0, head + math.sin(a) * 0.5))
        p.tube(m["fit"], [(0, 0, 3.85), (0, 0, head - 0.5)], [0.05, 0.04], 6)
        p.crystal("paint_gem", 0.15, 0.3, 0.42, 6, T(0, 0, head + 0.02), waist=0.05)
        # the only glow: the small crystal tip above the ring
        p.crystal("Glow", 0.05, 0.08, 0.16, 6, T(0, 0, head + 0.68))
    return p


def scythe(tier):
    p = Piece(f"HW_scythe_{tier}")
    m = MATS[tier]
    shaft = "wood_oak" if tier == "wood" else m["shaft"]
    p.lathe(shaft, [(0.11, -2.0), (0.13, -1.9), (0.13, 1.0), (0.12, 3.6), (0.115, 4.0)], 10)
    p.lathe(m["trim"], [(0.0, -2.18), (0.09, -2.12), (0.14, -2.0), (0.12, -1.92)], 10)
    grip(p, tier, -0.6, 0.6, 0.135, 6)
    collar(p, m["fit"], -0.62, 0.15)
    collar(p, m["fit"], 0.62, 0.15)
    # the side nib for the other hand
    p.tube(shaft, [(0, 0, 1.6), (0.28, 0, 1.72), (0.42, 0, 1.68)], [0.065, 0.06, 0.055], 7)
    collar(p, m["fit"], 1.6, 0.15)
    # head collar, then the blade sweeps out to kit -x (Roblox -y) and curls back down
    p.lathe(m["fit"], [(0.11, 3.75), (0.17, 3.85), (0.17, 4.2), (0.12, 4.3)], 10)
    reach = 3.0 if tier != "fae" else 3.2

    def path(u):
        a = u * 1.15
        P = V(-(0.12 + reach * math.sin(a) / math.sin(1.15)), 0, 4.1 + 0.25 * math.sin(u * math.pi) - 1.2 * u ** 2.2)
        D = V(-math.cos(a) * reach, 0, 0.25 * math.pi * math.cos(u * math.pi) - 2.64 * u ** 1.2).normalized()
        S = V(D.z, 0, -D.x)
        if S.z > 0:
            S = -S
        return P, S, V(0, 1, 0)
    wmax = 0.3 if tier == "wood" else 0.27
    p.blade(1.0, lambda u: wmax * (1 - u ** 1.8) + 0.006, (lambda u: 0.08) if tier == "wood" else (lambda u: 0.05 - 0.02 * u),
            n=32, single=True, e=0.5 if tier != "wood" else 0.3, flat=m["flat"], edge=m["edge"], ful=m["ful"],
            fuller=(lambda u: (0.035, 0.016) if u < 0.7 else None) if tier != "wood" else None, path=path)
    if tier == "wood":
        p.box("cloth_leather", (0.34, 0.24, 0.5), (-0.2, 0, 4.08), bevel=0.04)
    elif tier == "fae":
        # a crescent moon on the collar and a star at the blade root
        p.torus(m["fit"], 0.32, 0.045, 20, 6, T(0.18, 0, 4.2) @ rotx(math.pi / 2), arc=(-math.pi * 0.7, math.pi * 0.7))
        for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
            p.star(m["trim"], 0.18, 0.065, 4, 0.04, 0.02, T(0, y * 0.18, 4.05))
            p.gem("Glow", 0.06, 0.05, 6, T(0, y * 0.21, 4.05) @ rotx(a))
    return p


def lute(tier):
    p = Piece(f"HW_lute_{tier}")
    m = MATS[tier]
    # one wood tone per tier so the three read apart from behind: light oak, mid haft, dark
    body = {"wood": "wood_oak", "iron": "wood_haft", "fae": "wood_dark"}[tier]
    # the bowl: a half pear, flat soundboard facing kit +y (Roblox +x), back bulging to -y
    zc, zl = 2.85, 1.25
    rings = []
    n = 16
    for i in range(n + 1):
        t = i / n
        z = zc - zl + 2 * zl * t
        # pear: widest low on the body
        r = max(0.02, 1.0 * math.sin(math.pi * t) ** 0.8 * (1.0 - 0.25 * t))
        ring = []
        for k in range(12):
            a = math.pi * k / 11
            ring.append((math.cos(a) * r, -math.sin(a) * r * 0.55, z))
        for k in range(1, 5):
            ring.append((-r + 2 * r * k / 5, 0.0, z))
        rings.append(ring)
    p.rings(body, rings, True, True)
    # ribs on the back, few and thick enough to read at play distance (thin ones shimmered)
    for k in range(1, 5):
        a = math.pi * k / 5
        pts = []
        for i in range(1, n):
            t = i / n
            z = zc - zl + 2 * zl * t
            r = max(0.02, 1.0 * math.sin(math.pi * t) ** 0.8 * (1.0 - 0.25 * t)) + 0.012
            pts.append((math.cos(a) * r, -math.sin(a) * r * 0.55, z))
        p.tube(m["fit"] if tier == "fae" else ("metal_iron" if tier == "iron" else "wood_dark"), pts,
               [0.03] * len(pts), 5)
    # soundboard edge band, rosette and bridge
    p.box("paint_hole", (0.5, 0.02, 0.5), (0, 0.012, 3.0), bevel=0.0)
    p.torus(m["fit"] if tier != "wood" else "wood_dark", 0.27, 0.03, 20, 5, T(0, 0.02, 3.0) @ rotx(math.pi / 2))
    if tier == "fae":
        p.star(m["fit"], 0.22, 0.08, 4, 0.02, 0.01, T(0, 0.03, 3.0))
    p.box("wood_dark", (0.7, 0.13, 0.1), (0, 0.07, 3.75), bevel=0.02)
    p.box("wood_dark", (0.33, 0.09, 0.07), (0, 0.1, -1.0), bevel=0.015)
    # neck through the hand, fretboard on the front
    p.box(body, (0.3, 0.24, 2.7), (0, -0.08, 0.35), bevel=0.05, seg=2)
    p.box("wood_dark", (0.26, 0.05, 2.6), (0, 0.06, 0.33), bevel=0.012)
    # four wide frets instead of seven hairlines: at 15 studs a 0.02 stud fret is under a pixel and blurs
    for i in range(4):
        p.box(m["trim"] if tier != "wood" else "metal_iron", (0.29, 0.08, 0.05), (0, 0.08, 1.25 - i * 0.42), bevel=0.01)
    # pegbox bent back (away from the soundboard)
    pb = T(0, -0.05, -1.0) @ rotx(-0.35)
    p.box(body, (0.28, 0.16, 0.9), (0, 0, -0.42), M=pb, bevel=0.03)
    for i in range(4):
        for s in (1, -1):
            p.lathe("wood_dark", [(0.0, -0.08), (0.035, -0.06), (0.035, 0.2), (0.06, 0.22), (0.06, 0.3), (0.0, 0.32)], 6,
                    pb @ T(0.12 * s, 0, -0.18 - i * 0.18) @ roty(math.pi / 2 * s))
    if tier == "fae":
        p.gem("paint_gem", 0.07, 0.05, 6, pb @ T(0, 0.09, -0.86) @ rotx(-math.pi / 2))
    # three strings from bridge to nut, thick enough to stay one clear line each at play distance
    for x in (-0.075, 0.0, 0.075):
        p.tube("cloth_linen", [(x, 0.135, 3.75), (x * 0.8, 0.135, -0.98)], [0.022, 0.022], 5)
    return p


def sword_shield(tier):
    p = blade_type(tier, "sword_shield", L=2.8, z0=0.66, gz=0.6, half=0.6, grip_z=(-0.5, 0.54))
    return p


def shield(tier):
    p = Piece(f"HW_shield_{tier}")
    m = MATS[tier]
    # a heater: top along z at kit x 1.75, point at kit x -1.6; face towards kit -y (Roblox -x, away from the body)
    cy = -0.6
    outline = []
    for k in range(9):
        t = k / 8
        outline.append((1.75, -1.1 + 2.2 * t))
    for k in range(1, 12):
        t = k / 12
        outline.append((1.75 - 3.35 * t, 1.1 * (1 - t ** 2.4)))
    outline.append((-1.6, 0.0))
    for k in range(11, 0, -1):
        t = k / 12
        outline.append((1.75 - 3.35 * t, -1.1 * (1 - t ** 2.4)))
    poly = [(x, z) for x, z in outline]
    # prism takes (x, z) and thickness along y
    def bowed(mat, pts, thick, y, dome=0.0, bevel=0.0):
        p.prism(mat, pts, thick, T(0, y, 0), dome=dome, bevel=bevel)

    def shrink(pts, d):
        cx = sum(a for a, _ in pts) / len(pts)
        cz = sum(b for _, b in pts) / len(pts)
        return [(cx + (a - cx) * (1 - d), cz + (b - cz) * (1 - d)) for a, b in pts]
    if tier == "wood":
        bowed("wood_dark", poly, 0.16, cy + 0.02)
        # boards: four vertical planks proud of the backing
        inner = shrink(poly, 0.08)
        bowed("wood_oak", inner, 0.06, cy - 0.08)
        for zz in (-0.5, 0.0, 0.5):
            # a groove between planks, ending inside the board outline
            t = (1 - abs(zz) / 1.1 * 1.08) ** (1 / 2.4) if abs(zz) > 0 else 1.0
            x0 = 1.75 - 3.35 * t * 0.88
            p.box("wood_dark", (1.6 - x0, 0.02, 0.03), ((1.6 + x0) / 2, cy - 0.11, zz))
        p.lathe("metal_iron", [(0.0, -0.07), (0.3, -0.05), (0.33, 0.0), (0.25, 0.08), (0.0, 0.12)], 10,
                T(0.45, cy - 0.1, 0) @ rotx(math.pi / 2))
        # iron rim on the edge
        for a, b in zip(poly, poly[1:] + poly[:1]):
            p.tube("metal_iron", [(a[0], cy - 0.02, a[1]), (b[0], cy - 0.02, b[1])], [0.05, 0.05], 5)
    else:
        bowed(m["fit"] if tier == "iron" else "metal_gold", poly, 0.14, cy + 0.02, bevel=0.03)
        field = shrink(poly, 0.07)
        bowed("paint_red" if tier == "iron" else "paint_cream", field, 0.06, cy - 0.07, dome=0.06)
        if tier == "iron":
            p.box("metal_steel", (3.0, 0.04, 0.22), (0.1, cy - 0.16, 0), bevel=0.02)
            p.box("metal_steel", (0.22, 0.05, 1.85), (1.05, cy - 0.18, 0), bevel=0.02)
            p.lathe("metal_steel", [(0.0, -0.08), (0.28, -0.06), (0.3, 0.0), (0.2, 0.09), (0.0, 0.14)], 12,
                    T(0.45, cy - 0.15, 0) @ rotx(math.pi / 2))
        else:
            # the crest: a gilt four-point star over a crescent, a gem in the middle
            p.star("metal_gold", 0.85, 0.28, 4, 0.06, 0.06, T(0.45, cy - 0.18, 0))
            p.torus("metal_gold", 0.6, 0.05, 28, 6, T(0.45, cy - 0.16, 0) @ rotx(math.pi / 2),
                    arc=(math.pi * 0.15, math.pi * 0.85))
            p.gem("paint_gem", 0.14, 0.1, 8, T(0.45, cy - 0.22, 0) @ rotx(math.pi / 2))
    # straps on the back (towards the hand at the origin)
    for zz in (-0.35, 0.35):
        p.box("cloth_leather", (0.16, 0.5, 0.12), (0.0, cy + 0.32, zz), bevel=0.03)
    p.box("cloth_leather", (0.16, 0.1, 0.82), (0.0, cy + 0.56, 0), bevel=0.03)
    return p


def hammer(tier):
    p = Piece(f"HW_hammer_{tier}")
    m = MATS[tier]
    shaft = "wood_oak" if tier == "wood" else m["shaft"]
    p.lathe(shaft, [(0.14, -1.05), (0.16, -0.95), (0.165, 1.5), (0.15, 3.3), (0.15, 3.55)], 10)
    grip(p, tier, -0.7, 0.62, 0.17, 7)
    collar(p, m["fit"], 0.64, 0.18)
    collar(p, m["fit"], -0.72, 0.18)
    pommel(p, tier, -1.05, 0.15)
    hz = 3.8
    if tier == "wood":
        # a mallet: one oak block, iron bands at both faces
        p.box("wood_oak", (2.3, 1.15, 1.25), (0, 0, hz), bevel=0.12, seg=2)
        for s in (1, -1):
            p.box("metal_iron", (0.22, 1.24, 1.34), (0.92 * s, 0, hz), bevel=0.04)
            for y in (-0.63, 0.63):
                p.lathe("metal_iron", [(0.0, -0.03), (0.05, 0.0), (0.0, 0.03)], 6, T(0.92 * s, y, hz) @ rotx(math.pi / 2))
        p.box("cloth_leather", (0.5, 1.18, 0.15), (0, 0, hz - 0.5), bevel=0.03)
    else:
        p.box(m["flat"], (1.2, 1.05, 1.15), (0, 0, hz), bevel=0.1, seg=2)
        p.box(m["fit"], (1.3, 1.12, 0.14), (0, 0, hz - 0.45), bevel=0.03)
        p.box(m["fit"], (1.3, 1.12, 0.14), (0, 0, hz + 0.45), bevel=0.03)
        # striking face on kit +x (Roblox +y, the swing's leading side)
        p.lathe(m["flat"], [(0.0, 0.6), (0.5, 0.6), (0.62, 0.75), (0.62, 1.12), (0.56, 1.25), (0.0, 1.25)], 8,
                T(0, 0, hz) @ roty(math.pi / 2), phase=math.pi / 8)
        if tier == "iron":
            p.crystal(m["flat"], 0.32, 0.0, 0.85, 4, T(-0.6, 0, hz) @ roty(-math.pi / 2) @ rotz(math.pi / 4))
        else:
            # a gilt star on each flat and a crescent-backed beak
            p.crystal(m["flat"], 0.3, 0.0, 0.95, 4, T(-0.6, 0, hz) @ roty(-math.pi / 2) @ rotz(math.pi / 4))
            for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
                p.star("metal_gold", 0.42, 0.15, 4, 0.05, 0.04, T(0, y * 0.54, hz))
                p.gem("paint_gem", 0.1, 0.08, 8, T(0, y * 0.6, hz) @ rotx(a))
            p.lathe("metal_gold", [(0.0, hz + 0.55), (0.12, hz + 0.6), (0.1, hz + 0.75), (0.0, hz + 0.95)], 8)
    return p


def build():
    out = []
    for tier in TIERS:
        out += [blade_type(tier), greatsword(tier), daggers(tier), rapier(tier), claws(tier), staff(tier), scythe(tier),
                lute(tier), sword_shield(tier), shield(tier), hammer(tier)]
    if ONLY:
        out = [pc for pc in out if pc.name.split("_", 1)[1].rsplit("_", 1)[0] in ONLY]
    return out


# ============================================================================== scene, bake, export

def material(name):
    # kit_bake reads the kind (wood, cloth, metal, paint) from the name before the first underscore
    mt = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mt.use_nodes = True
    b = next(n for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = [(c / 255) ** 2.2 for c in PAL[name]] + [1]
    b.inputs["Base Color"].default_value = col
    kind = name.split("_")[0]
    b.inputs["Metallic"].default_value = 0.8 if kind == "metal" else 0.0
    b.inputs["Roughness"].default_value = 0.35 if kind == "metal" else 0.7
    if name == "Glow":
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = 1.25
    mt.diffuse_color = col
    return mt


def get_coll():
    coll = bpy.data.collections.get(COLL)
    if coll is None:
        coll = bpy.data.collections.new(COLL)
        bpy.context.scene.collection.children.link(coll)
    for ob in list(coll.objects):
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    return coll


def make(pc, coll):
    """one textured object per piece (every non-glow material joined), plus <name>_Glow when it has glow"""
    for bm in pc.bms.values():
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.0025)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=list(bm.edges))
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    objs = []
    body = bmesh.new()
    names = [k for k in pc.bms if k != "Glow"]
    for i, k in enumerate(names):
        src = pc.bms[k]
        me = bpy.data.meshes.new("tmp")
        src.to_mesh(me)
        n0 = len(body.faces)
        body.from_mesh(me)
        body.faces.ensure_lookup_table()
        for f in body.faces[n0:]:
            f.material_index = i
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(pc.name)
    body.to_mesh(me)
    body.free()
    for k in names:
        me.materials.append(material(k))
    ob = bpy.data.objects.new(pc.name, me)
    coll.objects.link(ob)
    objs.append(ob)
    if "Glow" in pc.bms:
        gm = bpy.data.meshes.new(pc.name + "_Glow")
        pc.bms["Glow"].to_mesh(gm)
        gm.materials.append(material("Glow"))
        go = bpy.data.objects.new(pc.name + "_Glow", gm)
        coll.objects.link(go)
        objs.append(go)
    for o in objs:
        for poly in o.data.polygons:
            poly.use_smooth = False
        kit_check.degenerate(o, fix=True)
        kit_check.inside_out(o, fix=True)
    return objs


# kit (x, y, z) -> export frame, so Roblox gets (kit y, kit x, -kit z) after the FBX mapping (-x, z, y)
TO_EXPORT = Matrix(((0, -1, 0, 0), (0, 0, -1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))


def roblox(v):
    return (v[1], v[0], -v[2])


def bounds(ob):
    vs = [v.co for v in ob.data.vertices]
    lo = Vector(tuple(min(v[i] for v in vs) for i in range(3)))
    hi = Vector(tuple(max(v[i] for v in vs) for i in range(3)))
    return lo, hi


def run():
    os.makedirs(OUT, exist_ok=True)
    coll = get_coll()
    pieces = build()
    made = {}
    for pc in pieces:
        made[pc.name] = make(pc, coll)
    return pieces, made


def meta(made):
    out = {}
    for name, objs in made.items():
        for ob in objs:
            lo, hi = bounds(ob)
            c = (lo + hi) / 2
            s = hi - lo
            tris = sum(len(q.vertices) - 2 for q in ob.data.polygons)
            out[ob.name] = {"at": [round(x, 4) for x in roblox(c)], "size": [round(s[1], 4), round(s[0], 4), round(s[2], 4)],
                            "tris": tris, "glow": ob.name.endswith("_Glow")}
    return out


def bake_all(made, res=512):
    info = {}
    for name, objs in made.items():
        ob = objs[0]
        r = kit_bake.bake(ob, os.path.join(OUT, f"{ob.name}.png"), res=res, samples=24, ao_distance=0.5, bevel_radius=0.03)
        info[ob.name] = {k: r[k] for k in ("texels_per_stud", "uv_fill", "seconds") if k in r}
    return info


def export(made):
    coll = bpy.data.collections[COLL]
    keep = {}
    for ob in coll.objects:
        keep[ob.name] = (ob.location.copy(), ob.matrix_world.copy())
        ob.data.transform(TO_EXPORT)
        ob.location = (0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in coll.objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(coll.objects))
    path = os.path.join(OUT, "HeldWeapons.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True,
        colors_type="NONE", add_leaf_bones=False, bake_anim=False, path_mode="AUTO", embed_textures=False)
    inv = TO_EXPORT.inverted()
    for ob in coll.objects:
        ob.data.transform(inv)
        ob.select_set(False)
    return path, os.path.getsize(path)


def layout(made, tier, gap=0.9):
    """lay one tier's pieces out in a row along x for the sheet render, kit z up; the others are hidden"""
    x = 0.0
    for name, objs in made.items():
        mine = name.split("_")[-1] == tier
        for ob in objs:
            ob.hide_render = not mine
        if not mine:
            continue
        lo, hi = bounds(objs[0])
        for ob in objs:
            ob.location = (x - lo.x, 0, 0)
        x += (hi.x - lo.x) + gap


def render(path, view="front"):
    scene = bpy.context.scene
    for ob in scene.objects:
        if ob.type in ("MESH", "LIGHT") and not ob.name.startswith(("HW_", "hw_")):
            ob.hide_render = True
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            continue
    scene.render.resolution_x, scene.render.resolution_y = 2400, 1200
    world = scene.world or bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.18, 0.19, 0.21, 1)
    bg.inputs[1].default_value = 0.9
    bpy.context.view_layer.update()
    coll = bpy.data.collections[COLL]
    obs = [o for o in coll.objects if not o.hide_render]
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    lo = Vector(tuple(min(p[i] for p in pts) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in pts) for i in range(3)))
    c = (lo + hi) / 2
    cam = bpy.data.objects.get("hw_cam") or bpy.data.objects.new("hw_cam", bpy.data.cameras.new("hw_cam"))
    if cam.name not in scene.collection.objects:
        scene.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(hi.x - lo.x, (hi.z - lo.z) * 2.0) * 1.06
    if view == "front":
        cam.location = (c.x, lo.y - 30, c.z)
        cam.rotation_euler = (math.radians(90), 0, 0)
    else:
        cam.location = (c.x + 12, lo.y - 26, c.z + 10)
        cam.rotation_euler = (math.radians(68), 0, math.radians(25))
    cam.data.clip_end = 200
    scene.camera = cam
    sun = bpy.data.objects.get("hw_sun") or bpy.data.objects.new("hw_sun", bpy.data.lights.new("hw_sun", "SUN"))
    if sun.name not in scene.collection.objects:
        scene.collection.objects.link(sun)
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(55), math.radians(-25), math.radians(-30))
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__" or "ARGV" in globals():
    PIECES, MADE = run()
    print("PIECES", len(MADE))
    bad = 0
    for name, objs in MADE.items():
        fl = kit_check.floating(objs, grounded=False)
        for ob in objs:
            rep = kit_check.report(ob, grounded=False, alone=False)
            keys = ("tris", "inside_out", "coplanar_pairs", "zero_area_faces", "transform_ok")
            if rep["coplanar_pairs"]:
                print("COPLANAR", ob.name, [(d.get("at") or d) for d in rep["coplanar_top"][:3]])
            print("CHECK", ob.name, {k: rep[k] for k in keys}, "floating_ok" if fl.get("ok") else ("FLOAT", fl.get("groups"), [(f["object"], f["bbox"]) for f in fl["floating_top"][:3]]))
            bad += (rep["inside_out"] > 0) + (not fl.get("ok"))
    print("BAD", bad)
    M = meta(MADE)
    for name, objs in MADE.items():
        for ob in objs:
            lo, hi = bounds(ob)
            mean = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices) - (lo + hi) / 2
            # the vertex mean from the bounding-box centre, in Roblox axes: checks the axis turn after upload
            M[ob.name]["mean"] = [round(x, 4) for x in roblox(mean)]
    if "--bake" in ARGS:
        info = bake_all(MADE, 512)
        for k, v in info.items():
            M[k].update(v)
    if "--export" in ARGS:
        print("FBX", export(MADE))
    json.dump(M, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
    if "--render" in ARGS:
        for tier in TIERS:
            layout(MADE, tier)
            render(os.path.join(OUT, f"sheet_{tier}.png"))
            render(os.path.join(OUT, f"sheet_{tier}_34.png"), "three")
    print("DONE")
