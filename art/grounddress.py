"""GROUND LAYER, test patch (out/grounddress.fbx, insert at the world origin): a thin draped skin over the Castle Hill ground between
the forecourt, gatehouse and barracks: cobbled lanes, a flagstone forecourt, building aprons, a packed-dirt yard, dirt verges and grass.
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

X0, X1, Y0, Y1 = -860.0, -630.0, -240.0, 80.0
C, LIFT, CHUNK = 2.0, 0.22, 64.0
LAY = json.load(open(ART + r"\plan\foundation_layout.json"))
PL = {p["id"]: p for p in json.load(open(ART + r"\plan\plots.json"))["plots"]}

verts, tris = [], []
for blend in ("foundation_island_ref", "foundation_baked"):
    with bpy.data.libraries.load(ART + "\\out\\" + blend + ".blend") as (src, dst):
        dst.objects = src.objects
    for o in dst.objects:
        if o is None or o.type != "MESH" or o.name.startswith("AsterPlots"):
            continue
        base = len(verts)
        verts += [o.matrix_world @ v.co for v in o.data.vertices]
        tris += [[base + i for i in p.vertices] for p in o.data.polygons]
TREE = BVHTree.FromPolygons(verts, tris)


def height(x, y):
    hit, normal, _, _ = TREE.ray_cast(Vector((x, y, 262.0)), Vector((0, 0, -1)))
    if hit is None or not 218.0 < hit.z < 226.5 or abs(normal.z) < 0.9:
        return None
    return hit.z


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


AREAS = {a["name"]: a["poly"] for a in LAY["areas"]}
STREETS = [s for s in LAY["streets"] if any(p[0] < -600 for p in s["pts"])]
TERRACE = next(t["poly"] for t in LAY["terraces"] if t["name"] == "Plot 1 terrace")


def kind(x, y):
    """None where a building or the castle terrace stands."""
    if inside(x, y, TERRACE) or box_dist(x, y, 7) < 0.1 or box_dist(x, y, 8) < 0.1:
        return None
    wob = noise.noise(Vector((x / 9.0, y / 9.0, 0.3)))
    for s in STREETS:
        d = min(seg_dist(x, y, a, b) for a, b in zip(s["pts"], s["pts"][1:]))
        if d < s["w"] / 2:
            return "cobble"
        if d < s["w"] / 2 + 1.6:
            return "kerb"
    if inside(x, y, AREAS.get("Castle Forecourt", [])):
        return "flag"
    if inside(x, y, AREAS.get("Barracks Yard", [])):
        return "yard"
    if box_dist(x, y, 7) < 6.0 or box_dist(x, y, 8) < 6.0:
        return "apron"
    near = min(min(box_dist(x, y, 7), box_dist(x, y, 8)) - 6.0,
               min(min(seg_dist(x, y, a, b) for a, b in zip(s["pts"], s["pts"][1:])) - s["w"] / 2 - 1.6 for s in STREETS))
    if near < 2.0 + wob * 3.0 or noise.noise(Vector((x / 16.0, y / 16.0, 4.0))) > 0.6:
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
    return (x + noise.noise(Vector((x / 3.1, y / 3.1, 1.0))) * C * 0.6,
            y + noise.noise(Vector((x / 3.1, y / 3.1, 2.0))) * C * 0.6)


chunks = {}
nx, ny = int((X1 - X0) / C), int((Y1 - Y0) / C)
V = {(i, j): jitter(i, j) for i in range(nx + 1) for j in range(ny + 1)}
H = {(i, j): height(*V[(i, j)]) for i in range(nx + 1) for j in range(ny + 1)}
count = {}
spot = []
for i in range(nx):
    for j in range(ny):
        zs = [H[(i, j)], H[(i + 1, j)], H[(i + 1, j + 1)], H[(i, j + 1)]]
        if any(z is None for z in zs) or max(zs) - min(zs) > 1.0:
            continue
        x, y = X0 + (i + 0.5) * C, Y0 + (j + 0.5) * C
        k = kind(x, y)
        if k is None:
            continue
        key = (int((x - X0) // CHUNK), int((y - Y0) // CHUNK))
        if key not in chunks:
            bm = bmesh.new()
            chunks[key] = (bm, bm.loops.layers.float_color.new("col"), {})
        bm, layer, seen = chunks[key]
        corners = []
        for (a, b), z in zip(((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)), zs):
            if (a, b) not in seen:
                seen[(a, b)] = bm.verts.new((V[(a, b)][0], V[(a, b)][1], z + LIFT + 0.002 * ((a + b) % 2)))
            corners.append(seen[(a, b)])
        face = bm.faces.new(corners)
        colour = shade(k, x, y)
        for loop in face.loops:
            loop[layer] = colour
        count[k] = count.get(k, 0) + 1
        if k in ("grass", "dirt"):
            spot.append((k, i, j, sum(zs) / 4 + LIFT))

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
    if len(placed) >= 220 or any(math.hypot(x - a, y - b) < 7.0 for a, b in placed):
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
SOLIDS = None
print("GROUNDDRESS", len(chunks), "meshes", count)
