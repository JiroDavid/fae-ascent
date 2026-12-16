"""GREEN FILL (out/greenfill.fbx, insert at the world origin): trees, bushes and benches in the city's empty lawns.
Spots come from art/plan/grass_cells.json (written by grounddress.py). Tree and bench shapes are dgreen.py's, seeded per spot,
so no two are alike. Lower trunks and benches collide, crowns do not.
blender.exe -b --factory-startup --python art/build.py -- greenfill"""
import json
import math
import random
import time

ART = r"E:\Roblox Games\anime-fighter\art"
SRC = open(ART + r"\dgreen.py").read()
exec(SRC[:SRC.index("# -- planting")], globals())
exec(SRC[SRC.index("# -- street furniture"):SRC.index("# -- build")], globals())

CELLS = {(i, j): (x, y, z) for i, j, x, y, z in json.load(open(ART + r"\plan\grass_cells.json"))}
rnd = random.Random(1612)
keys = sorted(CELLS)
rnd.shuffle(keys)
taken = []


def clear(i, j, r):
    z = CELLS[(i, j)][2]
    return all((i + a, j + b) in CELLS and abs(CELLS[(i + a, j + b)][2] - z) < 1.0 for a in range(-r, r + 1) for b in range(-r, r + 1))


def free(x, y, gap):
    return all(math.hypot(x - a, y - b) > max(gap, g) for a, b, g in taken)


trees = bushes = benches = 0
FORM = sorted(FORMS)
for i, j in keys:
    x, y, z = CELLS[(i, j)]
    zone = f"T{trees:03d}"
    local = random.Random(seed_at(x, y))
    if trees < 150 and clear(i, j, 3) and free(x, y, 22.0):
        FORMS[local.choice(FORM)](zone, x, y, z - 0.22, local.uniform(0.75, 1.1), local)
        taken.append((x, y, 22.0))
        trees += 1
        for _ in range(local.randint(1, 3)):
            a = local.uniform(0, 2 * PI)
            g = B.get(zone, "Bush_Props", 300)
            bx, by = x + math.cos(a) * 5.0, y + math.sin(a) * 5.0
            blob(g, (bx, by, z + 0.4), local.uniform(0.8, 1.4), local.choice(LEAF_DARK), 0.7, 2, local, 0.09)
            bushes += 1
    elif benches < 30 and clear(i, j, 2) and free(x, y, 16.0):
        zone = f"B{benches:02d}"
        bench({"at": (x, y), "zone": zone, "heading": local.uniform(0, 360), "surf": "court", "z": z - 0.2}, local)
        taken.append((x, y, 8.0))
        benches += 1

objs, total = B.publish()
print(f"GREENFILL trees {trees} bushes {bushes} benches {benches} meshes {len(objs)} tris {total}")
SOLIDS = None
