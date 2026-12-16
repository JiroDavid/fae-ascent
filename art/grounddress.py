"""GROUND LAYER, the whole walled city (out/grounddress.fbx, insert at the world origin): a thin draped skin over the Castle Hill ground inside
the city walls, leaving out whatever the placed sets already floor: cobbled lanes, a flagstone forecourt, building aprons, a packed-dirt yard, dirt verges and grass.
No collision in Roblox: players walk on the foundation just under it.
blender.exe -b --factory-startup --python art/build.py -- grounddress"""
import json
import math

import bmesh
import bpy
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())

C, LIFT, CHUNK = 3.5, 0.22, 168.0
LAY = json.load(open(ART + r"\plan\foundation_layout.json"))
PL = {p["id"]: p for p in json.load(open(ART + r"\plan\plots.json"))["plots"]}

SETS = ("cathedral", "guildhall", "eastfill1", "eastfill2", "eastfill3", "eastfill4", "eastfill5", "plaza", "craft", "civic", "castle",
        "social", "smallshops", "housesa", "housesb", "dtowers", "dground", "dgreen", "rows1", "rows2", "rows3", "rows4", "rows5",
        "swordacad", "magicacad", "harbourset", "highset", "lighthouse")


def tree(blends, skip):
    verts, tris, wall = [], [], []
    for blend in blends:
        with bpy.data.libraries.load(ART + "\\out\\" + blend + "_baked.blend" if blend != "foundation_island_ref" else ART + "\\out\\foundation_island_ref.blend") as (src, dst):
            dst.objects = src.objects
        for o in dst.objects:
            if o is None or o.type != "MESH" or o.name.startswith(skip):
                continue
            base = len(verts)
            verts += [o.matrix_world @ v.co for v in o.data.vertices]
            tris += [[base + i for i in p.vertices] for p in o.data.polygons]
            wall += [o.name.startswith("AsterWall")] * len(o.data.polygons)
            bpy.data.objects.remove(o)
    return BVHTree.FromPolygons(verts, tris), wall


TREE, IS_WALL = tree(("foundation_island_ref", "foundation"), ("AsterPlots", "AsterTrim"))
BUILT_ON, _ = tree(SETS, ("AsterPlots",))
OUTLINE = [(p[0], p[1]) for w in LAY["walls"] if w["name"].startswith("Wall ") for p in w["pts"]]
X0, X1 = min(p[0] for p in OUTLINE), max(p[0] for p in OUTLINE)
Y0, Y1 = min(p[1] for p in OUTLINE), max(p[1] for p in OUTLINE)


def height(x, y):
    hit, normal, index, _ = TREE.ray_cast(Vector((x, y, 420.0)), Vector((0, 0, -1)))
    if hit is None or IS_WALL[index] or abs(normal.z) < 0.9:
        return None
    return hit.z


def occupied(x, y, z):
    hit, _, _, _ = BUILT_ON.ray_cast(Vector((x, y, z + 2.5)), Vector((0, 0, -1)), 3.0)
    return hit is not None


def inside(x, y, poly):
    hit = False
    for i, (ax, ay) in enumerate(poly):
        bx, by = poly[i - 1]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def seg_dist(x, y, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)


def box_dist(x, y, pid):
    xs, ys = [c[0] for c in PL[pid]["corners"]], [c[1] for c in PL[pid]["corners"]]
    return math.hypot(max(min(xs) - x, 0.0, x - max(xs)), max(min(ys) - y, 0.0, y - max(ys)))


AREAS = LAY["areas"]
SEGS = {}
for st in LAY["streets"]:
    for a, b in zip(st["pts"], st["pts"][1:]):
        for gx in range(int((min(a[0], b[0]) - 14) // 40), int((max(a[0], b[0]) + 14) // 40) + 1):
            for gy in range(int((min(a[1], b[1]) - 14) // 40), int((max(a[1], b[1]) + 14) // 40) + 1):
                SEGS.setdefault((gx, gy), []).append((a, b, st["w"] / 2))


def kind(x, y, built):
    """built: cells to the nearest placed building or paving (3 = none near)."""
    edge = min((seg_dist(x, y, a, b) - w for a, b, w in SEGS.get((int(x // 40), int(y // 40)), [])), default=99.0)
    if edge < 0.0:
        return "cobble"
    if edge < 1.8:
        return "kerb"
    for a in AREAS:
        if inside(x, y, a["poly"]):
            if a["name"] == "Barracks Yard":
                return "yard"
            return "grass" if a["kind"] == "garden" else "flag"
    if built <= 1:
        return "apron"
    if built == 2 or edge < 3.8 + noise.noise(Vector((x / 9.0, y / 9.0, 0.3))) * 3.0:
        return "dirt"
    return "grass"


def mix(a, b, t):
    return "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (0, 2, 4))


TAN = [mix(CITY_TIMBER[2], CITY_STONE_DARK[0], t) for t in (0.5, 0.58)]
SHADES = {"cobble": CITY_PAVE, "kerb": CITY_STONE_DARK, "flag": CITY_PAVE + CITY_TRIM, "apron": CITY_STONE,
          "yard": TAN, "dirt": TAN, "grass": (CITY_LAWN[1], CITY_LAWN[0], CITY_LAWN[2])}
TINT = {k: tints(*v) for k, v in SHADES.items()}


def shade(k, x, y):
    rng_ = random.Random(int(x * 13 + y * 7919))
    if k in ("flag", "apron"):
        rng_ = random.Random(int(x // 6) * 31 + int((y + (3 if int(x // 6) % 2 else 0)) // 6) * 977)
    if k in ("grass", "dirt", "yard"):
        v = noise.noise(Vector((x / 26.0, y / 26.0, 9.0)))
        if k == "grass":
            return TINT[k][0 if v < -0.12 else 2 if v > 0.22 else 1]
        return TINT[k][1 if v > 0.1 else 0]
    return rng_.choice(TINT[k])


def jitter(i, j):
    x, y = X0 + i * C, Y0 + j * C
    return (x + noise.noise(Vector((x / 3.1, y / 3.1, 1.0))) * C * 0.35,
            y + noise.noise(Vector((x / 3.1, y / 3.1, 2.0))) * C * 0.35)


chunks = {}
nx, ny = int((X1 - X0) / C), int((Y1 - Y0) / C)
V = {(i, j): jitter(i, j) for i in range(nx + 1) for j in range(ny + 1)}
H = {k: height(*v) for k, v in V.items()}
count = {}
spot = []
CELLS, BUSY = {}, set()
for i in range(nx):
    for j in range(ny):
        zs = [H[(i, j)], H[(i + 1, j)], H[(i + 1, j + 1)], H[(i, j + 1)]]
        x, y = X0 + (i + 0.5) * C, Y0 + (j + 0.5) * C
        good = [z for z in zs if z is not None]
        if len(good) < 3 or max(good) - min(good) > 2.2 or not inside(x, y, OUTLINE):
            continue
        if occupied(x, y, sum(good) / len(good)):
            BUSY.add((i, j))
        else:
            CELLS[(i, j)] = zs
for (i, j), zs in CELLS.items():
        x, y = X0 + (i + 0.5) * C, Y0 + (j + 0.5) * C
        built = next((r for r in (1, 2) if any((i + a, j + b) in BUSY for a in range(-r, r + 1) for b in range(-r, r + 1))), 3)
        k = kind(x, y, built)
        key = (int((x - X0) // CHUNK), int((y - Y0) // CHUNK))
        if key not in chunks:
            bm = bmesh.new()
            chunks[key] = (bm, bm.loops.layers.float_color.new("col"), {})
        bm, layer, seen = chunks[key]
        corners = []
        for (a, b), z in zip(((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)), zs):
            if z is None:
                continue
            if (a, b) not in seen:
                seen[(a, b)] = bm.verts.new((V[(a, b)][0], V[(a, b)][1], z + LIFT + 0.002 * ((a + b) % 2)))
            corners.append(seen[(a, b)])
        face = bm.faces.new(corners)
        colour = shade(k, x, y)
        for loop in face.loops:
            loop[layer] = colour
        count[k] = count.get(k, 0) + 1
        if k in ("grass", "dirt"):
            top = [z for z in zs if z is not None]
            spot.append((k, i, j, sum(top) / len(top) + LIFT))

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit") or bpy.data.collections.new("fae_kit")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
for (a, b), (bm, _, _) in sorted(chunks.items()):
    mesh = bpy.data.meshes.new(f"Ground_{a}_{b}")
    bm.to_mesh(mesh)
    bm.free()
    coll.objects.link(bpy.data.objects.new(mesh.name, mesh))

# tufts, flowers and pebbles, each its own deletable item after export
bm = bmesh.new()
layer = bm.loops.layers.float_color.new("col")


def pyramid(x, y, z, r, h, colour, lean=(0.0, 0.0), sides=3):
    base = [bm.verts.new((x + r * math.cos(2 * math.pi * k / sides), y + r * math.sin(2 * math.pi * k / sides), z)) for k in range(sides)]
    tip = bm.verts.new((x + lean[0], y + lean[1], z + h))
    for k in range(sides):
        face = bm.faces.new((base[k], base[(k + 1) % sides], tip))
        for loop in face.loops:
            loop[layer] = colour


BLADE = tints(CITY_LAWN[3], CITY_LAWN[1])
BLOOM = tints(CITY_TRIM[0], CITY_GOLD)
STONE = tints(CITY_STONE_DARK[0], CITY_STONE_DARK[1])
dress = random.Random(41)
dress.shuffle(spot)
placed = []
for k, i, j, z in spot:
    x, y = V[(i, j)]
    if len(placed) >= 650 or any(math.hypot(x - a, y - b) < 9.0 for a, b in placed):
        continue
    placed.append((x, y))
    if k == "grass" and dress.random() < 0.75:
        for n in range(5):
            a = n * 1.26
            dx, dy = math.cos(a) * 0.35, math.sin(a) * 0.35
            pyramid(x + dx, y + dy, z - 0.05, 0.22, dress.uniform(0.8, 1.4), BLADE[n % 2], (dx * 1.2, dy * 1.2))
        if dress.random() < 0.3:
            bloom = dress.choice(BLOOM)
            for dx, dy in ((0.0, 0.0), (0.55, 0.3), (-0.4, 0.5)):
                pyramid(x + dx, y + dy, z + 0.8, 0.28, 0.3, bloom, sides=4)
    else:
        for dx, dy, r in ((0.0, 0.0, 0.6), (0.7, 0.35, 0.34), (-0.45, 0.55, 0.26)):
            pyramid(x + dx, y + dy, z - 0.05, r, r * 0.8, dress.choice(STONE), sides=5)
mesh = bpy.data.meshes.new("GroundDetail_Props")
bm.to_mesh(mesh)
bm.free()
coll.objects.link(bpy.data.objects.new(mesh.name, mesh))
print("details", len(placed))
json.dump([[i, j, round(X0 + (i + 0.5) * C, 2), round(Y0 + (j + 0.5) * C, 2), round(z, 2)] for k, i, j, z in spot if k == "grass"],
          open(ART + r"\plan\grass_cells.json", "w"))
SOLIDS = None
print("GROUNDDRESS", len(chunks), "meshes", count)
