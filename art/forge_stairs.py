"""Forge Mountains stair kit: chunky hewn stone slabs with chipped edges and rough boulder edging (refs: art/refs/homelands/stairs_ref_*.png).
Pieces (each one object, pivot at the bottom centre of the foot, flight climbs toward +Y, front is -Y):
  Forge_Stair_Flight (8 steps, 8 wide), Forge_Stair_Landing (8 x 8 flagstones), Forge_Stair_Boulder_A..D (loose edging rocks),
  Forge_Stair_Glow (thin ember seams, one flat colour).
Palette: dark basalt and warm cobble, ember glow only in seams (Forge palette, not the Aster colour set).
blender.exe -b --factory-startup --python art/forge_stairs.py
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out"
rng = random.Random(41)

BASALT = ["3B3338", "322C30", "443A3D", "4A3F42"]
COBBLE = ["5A463E", "50403A", "63504A"]
ROCK = ["2F2A2E", "38312F", "403836"]
EMBER = "FF6A1F"

RISE, RUN, WIDTH, STEPS = 0.9, 2.2, 8.0, 8


def srgb(hexs):
    return tuple(int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


MATS = {}


def mat(prefix, hexs):
    key = prefix + "_" + hexs
    if key not in MATS:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        n.inputs["Base Color"].default_value = (*lin(srgb(hexs)), 1)
        n.inputs["Roughness"].default_value = 0.9
        MATS[key] = m
    return MATS[key]


def new_obj(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def slab(bm, centre, size, chip=0.07, yaw=0.0, bevel=0.09):
    """A hewn block: box, two subdivisions, noise-roughened surface, broken corners, tilted top, bevelled edges, merged into bm."""
    t = bmesh.new()
    bmesh.ops.create_cube(t, size=1.0)
    bmesh.ops.subdivide_edges(t, edges=list(t.edges), cuts=2, use_grid_fill=True)
    sx, sy, sz = size
    rot = Matrix.Rotation(yaw, 4, "Z")
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    tilt_x, tilt_y = rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03)
    for v in t.verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        corner = abs(v.co.x) > 0.499 and abs(v.co.y) > 0.499 and abs(v.co.z) > 0.499
        outward = Vector((v.co.x, v.co.y, v.co.z))
        n = noise.noise(p * 0.75 + off) * 0.6 + noise.noise(p * 2.3 + off) * 0.4
        p += outward.normalized() * n * chip * 2.2
        p += Vector((rng.uniform(-chip, chip), rng.uniform(-chip, chip), rng.uniform(-chip, chip) * 0.5)) * 0.6
        if corner and rng.random() < 0.45:
            p -= Vector((v.co.x, v.co.y, v.co.z * 0.5)).normalized() * rng.uniform(0.08, 0.3)
        if v.co.z > 0.1:
            p.z += p.x * tilt_x + p.y * tilt_y
        v.co = rot @ p + Vector(centre)
    if bevel > 0:
        bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new("t")
    t.to_mesh(me)
    t.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def flat_faces(bm, material_index=0):
    for f in bm.faces:
        f.smooth = False
        f.material_index = material_index


def rock(bm, centre, radius, squash=(1.0, 1.0, 0.8), seed=0):
    """An angular boulder: convex hull of random points, worn edges, a little surface noise."""
    r = random.Random(seed)
    pts = []
    for _ in range(r.randint(14, 20)):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1) * 0.8)).normalized() * r.uniform(0.7, 1.0)
        pts.append(Vector((d.x * squash[0], d.y * squash[1], d.z * squash[2])) * radius + Vector(centre))
    t = bmesh.new()
    verts = [t.verts.new(p) for p in pts]
    res = bmesh.ops.convex_hull(t, input=verts)
    dead = list({g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)})
    bmesh.ops.delete(t, geom=dead, context="VERTS")
    bmesh.ops.bevel(t, geom=list(t.edges), offset=radius * 0.05, segments=1, affect="EDGES", clamp_overlap=True)
    off = Vector((r.uniform(0, 40), r.uniform(0, 40), r.uniform(0, 40)))
    for v in t.verts:
        v.co += (v.co - Vector(centre)).normalized() * noise.noise(v.co * 1.4 + off) * radius * 0.08
    me = bpy.data.meshes.new("t")
    t.to_mesh(me)
    t.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return []


def finish(ob, material_list=None):
    me = ob.data
    for p in me.polygons:
        p.use_smooth = False
    return ob


def build_flight():
    bm = bmesh.new()
    top = STEPS * RISE
    w = (WIDTH - 0.6) / 2
    y1 = STEPS * RUN
    prof = [(0.1, 0.0), (y1 - 0.3, 0.0), (y1 - 0.3, top - 0.5), (0.2, 0.2)]
    sides = [[bm.verts.new((x, y, z)) for y, z in prof] for x in (-w, w)]
    bm.faces.new(sides[0])
    bm.faces.new(list(reversed(sides[1])))
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        bm.faces.new((sides[0][i], sides[0][j], sides[1][j], sides[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    for i in range(STEPS):
        z1 = (i + 1) * RISE
        yc = i * RUN + RUN / 2 + 0.25
        pieces = rng.choice((2, 3))
        cuts = sorted(rng.uniform(0.25, 0.75) for _ in range(pieces - 1))
        edges = [0.0] + cuts + [1.0]
        for a, b in zip(edges, edges[1:]):
            x0, x1 = -WIDTH / 2 + a * WIDTH + 0.05, -WIDTH / 2 + b * WIDTH - 0.05
            thick = RISE + rng.uniform(0.0, 0.5)
            slab(bm, ((x0 + x1) / 2, yc + rng.uniform(-0.08, 0.08), z1 - thick / 2 + rng.uniform(-0.03, 0.03)),
                 (x1 - x0, RUN + 0.7, thick), chip=0.06, yaw=rng.uniform(-0.03, 0.03))
    for i in range(STEPS):
        z1 = (i + 1) * RISE
        for side in (-1, 1):
            slab(bm, (side * (WIDTH / 2 - 0.15), i * RUN + RUN / 2 + 0.25, (z1 - 0.2) / 2), (1.1 + rng.uniform(-0.1, 0.25), RUN + rng.uniform(-0.1, 0.3), z1 + 0.2 + rng.uniform(0, 0.4)), chip=0.09, yaw=rng.uniform(-0.05, 0.05), bevel=0.1)
    return new_obj("Forge_Stair_Flight", bm, mat("plain", BASALT[0]))


def build_landing():
    bm = bmesh.new()
    cols = [0.0, 0.42, 1.0]
    rows = [0.0, 0.33, 0.68, 1.0]
    for ci in range(len(cols) - 1):
        for ri in range(len(rows) - 1):
            x0 = -4 + cols[ci] * 8 + 0.05
            x1 = -4 + cols[ci + 1] * 8 - 0.05
            y0 = rows[ri] * 8 + 0.05
            y1 = rows[ri + 1] * 8 - 0.05
            thick = 1.0 + rng.uniform(-0.04, 0.12)
            slab(bm, ((x0 + x1) / 2, (y0 + y1) / 2, thick / 2 - 0.1), (x1 - x0, y1 - y0, thick), chip=0.07, yaw=rng.uniform(-0.02, 0.02))
    ob = new_obj("Forge_Stair_Landing", bm, mat("plain", COBBLE[0]))
    return ob


def build_boulder(n):
    bm = bmesh.new()
    r = rng.uniform(0.9, 1.4)
    rock(bm, (0, 0, r * 0.45), r, (rng.uniform(0.9, 1.3), rng.uniform(0.9, 1.3), rng.uniform(0.6, 0.85)), seed=100 + n)
    ob = new_obj("Forge_Stair_Boulder_" + "ABCD"[n], bm, mat("plain", ROCK[0]))
    return ob


def build_glow():
    bm = bmesh.new()
    # thin ember seams along the landing joints and under the first risers
    for x in (-4 + 0.42 * 8,):
        slab(bm, (x, 4, 0.78), (0.1, 7.6, 0.08), chip=0.0, bevel=0.0)
    for y in (0.33 * 8, 0.68 * 8):
        slab(bm, (0, y, 0.78), (7.6, 0.1, 0.08), chip=0.0, bevel=0.0)
    return new_obj("Forge_Stair_Glow", bm, mat("plain", EMBER))


def edging(ob_boulders):
    """Rows of rough boulders along both flanks of the flight, built as copies of the loose pieces."""
    pass


def render():
    s = bpy.context.scene
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 1400, 800
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.08, 0.07, 0.09, 1)
    s.world = w
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    s.collection.objects.link(sun)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
    fill.data.energy = 1.0
    fill.rotation_euler = (math.radians(60), 0, math.radians(140))
    s.collection.objects.link(fill)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    views = {"flight_3q": ((-15, -16, 9), (0, 10, 4)), "flight_side": ((26, 9, 5), (0, 9, 4)), "sheet": ((6, -30, 14), (3, 6, 2))}
    for name, (loc, tgt) in views.items():
        cam.location = loc
        d = Vector(tgt) - Vector(loc)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = OUT + "\\forge_stairs_" + name + ".png"
        bpy.ops.render.render(write_still=True)


def run():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "NONE"
    flight = build_flight()
    landing = build_landing()
    landing.location = (0, 0, 0)
    boulders = [build_boulder(i) for i in range(4)]
    glow = build_glow()
    for ob in [flight, landing, glow] + boulders:
        finish(ob)

    # layout for the contact sheet only, plain world positions
    flight.location = (0, 0, 0)
    landing.location = (14, 0, 0)
    glow.location = (14, 0, 0)
    for i, b in enumerate(boulders):
        b.location = (-10 + i * 4, 4, 0)

    # edging: linked copies of the four boulders (shared mesh and map), two rows per flank, separate objects
    n = 0
    for side in (-1, 1):
        for row in (0, 1):
            for k in range(5 if row == 0 else 3):
                r = random.Random(500 + n)
                y = 1.0 + k * (3.6 if row == 0 else 5.2) + r.uniform(-0.3, 0.3) + row * 1.2
                z = min(STEPS * RISE, y / RUN * RISE) - 0.1 - row * 0.4
                base = boulders[r.randrange(4)]
                ob = bpy.data.objects.new(f"Forge_Stair_Edge_{n:02d}", base.data)
                bpy.context.scene.collection.objects.link(ob)
                sc = r.uniform(0.8, 1.15) * (1.1 if row else 1.0)
                ob.scale = (sc, sc * r.uniform(0.85, 1.15), sc * r.uniform(0.8, 1.2))
                ob.rotation_euler = (0, 0, r.uniform(0, 6.28))
                ob.location = (side * (WIDTH / 2 - 0.2 + row * 1.3 + r.uniform(-0.1, 0.3)), y, z)
                n += 1
    render()
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_stairs_raw.blend")
    print("tris", {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"})


run()
