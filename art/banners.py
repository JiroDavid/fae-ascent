"""STREET BANNERS of the City of Aster, in TRUE WORLD COORDINATES (out/banners.fbx, insert at the world origin).
Free-standing iron banner poles along Main Street, Harbour Road, Garden Lane and Forge Lane, set at the kerb (positions and
ground heights from plan/banner_pos.json). The banner shows the district: red with crossed swords near the Sword Academy,
teal with a gold star near the Magic Academy, cream with a terracotta band and a gold coin for vendors everywhere else.
Every pole and every banner is its own named piece (Banners_Street_Props_Item_<n>, Banners_Street_Props_<name>_Banner).
blender.exe -b --factory-startup --python art/build.py -- banners"""
import json
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())
exec(open(ART + r"\swordacad_lib.py").read(), globals())

TEAL_B = tints(*CITY_TEAL)
CREAM = tints(*CITY_PLASTER)
TERRA = tints(*CITY_TERRA)


def street_part(seed):
    global A, M
    M = Matrix.Identity(4)
    A = Bldg("Banners_Street")
    BUILT.append(A)
    rng.seed(seed)
    return A


def magic_banner(name, m, x, y, z, w, h):
    g = A.cloth(name)
    extrude(g, m, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, TEAL_B[0])
    cz = z - h * 0.42
    for side, yy in ((-1, y - 0.14), (1, y + 0.14)):
        extrude(g, m, [(px + x, pz + cz) for px, pz in star(0, 0, w * 0.1, w * 0.36, 4)], "y", yy - 0.03, yy + 0.03, GOLD)
        A.box(g, m, (x, yy + side * 0.05, z - 0.55), (w - 0.3, 0.05, 0.22), GOLD)
        A.box(g, m, (x, yy + side * 0.05, cz - w * 0.62), (w * 0.5, 0.05, 0.18), GOLD)
    A.box(A.props, m, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        A.props.blob(m @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)


def vendor_banner(name, m, x, y, z, w, h):
    g = A.cloth(name)
    extrude(g, m, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, CREAM[0])
    cz = z - h * 0.42
    for side, yy in ((-1, y - 0.14), (1, y + 0.14)):
        A.box(g, m, (x, yy + side * 0.02, z - 0.9), (w - 0.2, 0.05, 0.9), TERRA[0])
        extrude(g, m, [(px + x, pz + cz) for px, pz in circle(0, 0, w * 0.26, 14)], "y", yy - 0.03, yy + 0.03, GOLD)
        extrude(g, m, [(px + x, pz + cz) for px, pz in circle(0, 0, w * 0.15, 12)], "y", yy - 0.05, yy + 0.05, CREAM[1])
    A.box(A.props, m, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        A.props.blob(m @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)


street_part(9301)
for i, p in enumerate(json.load(open(ART + r"\plan\banner_pos.json"))):
    M = frame(p["x"], p["y"], p["z"], math.atan2(p["dy"], p["dx"]) - PI / 2)
    nm = f"{p['zone'][:2].title()}{i + 1}"
    if p["zone"] == "sword":
        flag_pole(nm, 0.0, 0.0, 0.0, 9.0, 3.2, 6.0)
    else:
        A.tube(A.props, M, 0.0, 0.0, 0.0, 9.0, 0.28, 0.22, IRON, 8)
        A.props.blob(W(0.0, 0.0, 9.3), 0.5, GOLD)
        (magic_banner if p["zone"] == "magic" else vendor_banner)(nm, M, 0.0, 0.0, 8.2, 3.2, 6.0)
    A.box(A.props, M, (0, 0, 0.15), (1.4, 1.4, 0.3), IRON)

ASSETS = BUILT
publish(ASSETS, 0)
SOLIDS = None
print("BANNERS", len(ASSETS), "parts")
