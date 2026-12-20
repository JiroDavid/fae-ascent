"""Moonmere five-storey pagoda (2026-12-21) for the Kyoto hill, replacing the block pagoda at the same tier heights.
Each storey: plastered walls framed by posts and nageshi beams, a lattice window with lit paper on every face,
three-step bracket sets and rafter ends under the eaves, a concave hipped roof whose corners sweep up, tile ribs,
hip ridges with end tiles, and a railed balcony. On top a sorin: roban base, bowl, lotus, nine rings on the shaft,
four suien flame plates and the crystal hoju. Pieces split by surface: Timber, Plaster, Roof, Balcony, Lacquer, Stone,
Metal, Paper (glow), Crystal (glow). Origin at the ground centre of the plinth (the old pagoda's pivot).
blender -b --factory-startup --python art/moon_pagoda.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pagoda")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
KIT = bpy.data.collections.new("pagoda")
scene.collection.children.link(KIT)

PREVIEW = {"Timber": (0.3, 0.22, 0.21), "Plaster": (0.89, 0.85, 0.78), "Roof": (0.35, 0.33, 0.52), "Balcony": (0.48, 0.35, 0.29),
           "Lacquer": (0.41, 0.2, 0.35), "Stone": (0.69, 0.67, 0.71), "Metal": (0.81, 0.67, 0.41), "Paper": (0.93, 0.71, 0.48),
           "Crystal": (0.69, 0.55, 1.0)}
MATS = {}
PARTS = {k: [] for k in PREVIEW}

# storeys: wall half width, wall bottom, wall top, eave reach (half), eave height, roof top (core) half and height,
# balcony height (None for the top storey)
TIERS = [
    dict(w=5.7, y0=1.85, y1=10.55, reach=10.8, ye=9.6, core=6.6, yc=11.25, bal=11.8),
    dict(w=5.1, y0=11.95, y1=18.5, reach=10.0, ye=17.6, core=6.0, yc=19.15, bal=19.8),
    dict(w=4.5, y0=19.95, y1=26.05, reach=9.05, ye=25.2, core=5.4, yc=26.75, bal=27.4),
    dict(w=3.9, y0=27.55, y1=33.25, reach=8.25, ye=32.5, core=4.8, yc=33.95, bal=34.6),
    dict(w=3.3, y0=34.75, y1=40.2, reach=7.4, ye=39.4, core=4.2, yc=40.85, bal=None),
]


def material(kind):
    if kind not in MATS:
        m = bpy.data.materials.new(kind)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*PREVIEW[kind], 1)
        if kind in ("Paper", "Crystal"):
            b.inputs["Emission Color"].default_value = (*PREVIEW[kind], 1)
            b.inputs["Emission Strength"].default_value = 1.5
        MATS[kind] = m
    return MATS[kind]


def link(bm, kind, name="m", smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    KIT.objects.link(o)
    PARTS[kind].append(o)
    return o


def box(kind, size, loc, rz=0.0, rx=0.0, ry=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    m = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return link(bm, kind, "box")


def cyl(kind, r, h, loc, seg=12, r2=None, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    m = Matrix.Translation(loc) @ (rot or Matrix.Identity(4))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return link(bm, kind, "cyl", smooth=True)


def lathe(kind, prof, loc, seg=16):
    """revolve (radius, z) pairs around Z"""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((loc[0] + math.cos(i / seg * math.tau) * r, loc[1] + math.sin(i / seg * math.tau) * r, loc[2] + z)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return link(bm, kind, "lathe", smooth=True)


def side_frame(k):
    """yields (rotation about z, outward normal) for the four faces"""
    for i in range(4):
        a = i * math.pi / 2
        yield a, Vector((math.cos(a), math.sin(a), 0))


def roof_point(T, u, v, up):
    """a point on one side of the roof (side along +X outward): u -1..1 along the eave, v 0 at the eave to 1 at the
    core; concave, corners sweep up"""
    R, C = T["reach"], T["core"]
    half = R + (C - R) * v
    x = half
    y = u * half
    # concave: most of the rise happens near the core
    z = T["ye"] + (T["yc"] - T["ye"]) * (v ** 1.8)
    z += up * (abs(u) ** 3) * (1 - v) ** 1.5
    return Vector((x, y, z))


def under(T, y, x):
    """the roof underside height above a point x out from the centre on one side (y along the side)"""
    up = 0.9 + T["reach"] * 0.06
    R, C = T["reach"], T["core"]
    v = max(0.0, min(1.0, (R - x) / (R - C)))
    half = R + (C - R) * v
    u = max(-1.0, min(1.0, y / half))
    return roof_point(T, u, v, up).z - 0.55


def roof(T):
    up = 0.9 + T["reach"] * 0.06
    nu, nv = 16, 6
    bm = bmesh.new()
    for a, n in side_frame(0):
        rot = Matrix.Rotation(a, 3, "Z")
        grid = [[bm.verts.new(rot @ roof_point(T, -1 + 2 * i / nu, j / nv, up)) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv):
            for i in range(nu):
                bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    # a cap over the core
    o = link(bm, "Roof", "roof")
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness = 0.55
    s.offset = -1
    # flat core top
    box("Roof", (T["core"] * 2 + 0.1, T["core"] * 2 + 0.1, 0.5), (0, 0, T["yc"] - 0.2))
    # tile ribs: thin prisms down each side following the surface
    bm = bmesh.new()
    for a, n in side_frame(0):
        rot = Matrix.Rotation(a, 3, "Z")
        count = int(T["reach"] * 2.4)
        for i in range(count + 1):
            u = -0.93 + 1.86 * i / count
            pts = [rot @ (roof_point(T, u, j / 5 * 0.96, up) + Vector((0, 0, 0.06))) for j in range(6)]
            side = (rot @ Vector((0, 1, 0))) * 0.09
            prev = None
            for p in pts:
                tri = [bm.verts.new(p - side), bm.verts.new(p + Vector((0, 0, 0.12))), bm.verts.new(p + side)]
                if prev:
                    for kk in range(2):
                        bm.faces.new((prev[kk], prev[kk + 1], tri[kk + 1], tri[kk]))
                prev = tri
    link(bm, "Roof", "ribs")
    # hip ridges from each eave corner to the core corner, with an end tile
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        rot = Matrix.Rotation(i * math.pi / 2, 3, "Z")
        p0 = rot @ roof_point(T, 1, 0, up)
        p1 = rot @ roof_point(T, 1, 1, up)
        steps = 6
        bm = bmesh.new()
        prev = None
        for j in range(steps + 1):
            v = j / steps
            p = rot @ roof_point(T, 1, v, up) + Vector((0, 0, 0.35))
            sq = [bm.verts.new(p + Vector((math.cos(a + math.pi / 2) * 0.22 * sx, math.sin(a + math.pi / 2) * 0.22 * sx, 0.22 * sz))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if prev:
                for kk in range(4):
                    bm.faces.new((prev[kk], prev[(kk + 1) % 4], sq[(kk + 1) % 4], sq[kk]))
            else:
                bm.faces.new(list(reversed(sq)))
            prev = sq
        bm.faces.new(prev)
        link(bm, "Roof", "hip")
        tip = p0 + Vector((0, 0, 0.55))
        box("Roof", (0.6, 0.6, 0.75), tip, rz=a)
        # a small bronze bell hanging from the corner
        cyl("Metal", 0.22, 0.5, p0 + Vector((-math.cos(a) * 0.3, -math.sin(a) * 0.3, -0.85)), 10, 0.1)
        box("Metal", (0.05, 0.05, 0.4), p0 + Vector((-math.cos(a) * 0.3, -math.sin(a) * 0.3, -0.45)))


def storey(T, top=False):
    w, y0, y1 = T["w"], T["y0"], T["y1"]
    h = y1 - y0
    box("Plaster", (w * 2 - 0.3, w * 2 - 0.3, h), (0, 0, y0 + h / 2))
    # posts: corners and two between on each face
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("Timber", (0.8, 0.8, h + 0.2), (sx * (w - 0.1), sy * (w - 0.1), y0 + h / 2))
    for a, n in side_frame(0):
        rot = Matrix.Rotation(a, 3, "Z")
        for t in (-0.36, 0.36):
            box("Timber", (0.18 + 0.5, 0.55, h), rot @ Vector((w - 0.05, t * w * 2, y0 + h / 2)), rz=a)
        # nageshi beams at the foot, the lintel and the top
        for z, hh in ((y0 + 0.25, 0.5), (y0 + h * 0.78, 0.45), (y1 - 0.2, 0.55)):
            box("Timber", (0.4, w * 2 + 0.3, hh), rot @ Vector((w + 0.05, 0, z)), rz=a)
        # central lattice window with lit paper behind
        ww, wh = w * 0.62, h * 0.52
        wz = y0 + h * 0.43
        box("Paper", (0.08, ww - 0.2, wh - 0.2), rot @ Vector((w - 0.02, 0, wz)), rz=a)
        box("Timber", (0.26, ww + 0.3, 0.26), rot @ Vector((w + 0.08, 0, wz + wh / 2)), rz=a)
        box("Timber", (0.26, ww + 0.3, 0.26), rot @ Vector((w + 0.08, 0, wz - wh / 2)), rz=a)
        for t in (-1, 1):
            box("Timber", (0.26, 0.26, wh), rot @ Vector((w + 0.08, t * ww / 2, wz)), rz=a)
        for k in range(1, 6):
            box("Timber", (0.12, 0.08, wh), rot @ Vector((w + 0.06, -ww / 2 + ww * k / 6, wz)), rz=a)
        for k in range(1, 4):
            box("Timber", (0.12, ww, 0.08), rot @ Vector((w + 0.06, 0, wz - wh / 2 + wh * k / 4)), rz=a)
        # bracket sets (three stepped blocks) under the eave at the posts, each block tucked under the roof's underside
        for t in (-1, -0.36, 0.36, 1):
            yy = t * (w - 0.1)
            for s_, (d, hh) in enumerate(((0.9, 0.4), (1.6, 0.4), (2.3, 0.45))):
                ztop = min(y1 - 0.05 + s_ * 0.0, under(T, yy, w + d - 0.2) - 0.05)
                box("Timber", (d, 0.55, hh), rot @ Vector((w + d / 2 - 0.2, yy, ztop - hh / 2 - (2 - s_) * 0.4)), rz=a)
        # rafter ends: short beams just under the eave, following the underside
        count = int(w * 2 / 0.7)
        for k in range(count + 1):
            yy = -w + 2 * w * k / count
            x0, x1 = T["reach"] - 2.4, T["reach"] - 0.35
            start = Vector((x0, yy, under(T, yy, x0) - 0.2))
            end = Vector((x1, yy, under(T, yy, x1) - 0.14))
            mid = (start + end) / 2
            d = end - start
            box("Timber", (d.length, 0.22, 0.22), rot @ mid, rz=a, ry=-math.atan2(d.z, d.x))
    if T["bal"] is not None:
        # the balcony of the storey above sits on this roof's core
        pass
    roof(T)


def balcony(T, above):
    """a railed walkway at T['bal'] around the next storey's walls"""
    y = T["bal"]
    half = above["w"] + 1.3
    box("Balcony", (half * 2, half * 2, 0.3), (0, 0, y))
    for a, n in side_frame(0):
        rot = Matrix.Rotation(a, 3, "Z")
        box("Lacquer", (0.2, half * 2, 0.22), rot @ Vector((half - 0.1, 0, y + 1.25)), rz=a)
        box("Lacquer", (0.14, half * 2, 0.14), rot @ Vector((half - 0.1, 0, y + 0.7)), rz=a)
        for k in range(7):
            yy = -half + 0.1 + (half * 2 - 0.2) * k / 6
            box("Lacquer", (0.22, 0.22, 1.25), rot @ Vector((half - 0.1, yy, y + 0.7)), rz=a)
        # gilded caps on the rail corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl("Metal", 0.16, 0.28, (sx * (half - 0.1), sy * (half - 0.1), y + 1.5), 8, 0.05)


def plinth():
    box("Stone", (19.0, 19.0, 1.6), (0, 0, 0.6))
    box("Stone", (17.6, 17.6, 0.3), (0, 0, 1.45))
    box("Stone", (16.4, 16.4, 0.2), (0, 0, 1.7))
    # stone steps on all four sides (the old had two)
    for a, n in side_frame(0):
        rot = Matrix.Rotation(a, 3, "Z")
        for s in range(3):
            box("Stone", (1.3, 6.0, 0.5), rot @ Vector((9.5 + 1.2 - s * 0.6 + 0.6, 0, 0.25 + s * 0.45 - 0.2)), rz=a)
        # carved band on the plinth face
        box("Stone", (0.12, 17.0, 0.3), rot @ Vector((9.52, 0, 0.9)), rz=a)


def sorin(top_y):
    base = top_y + 0.4
    # roban: a stepped square base
    box("Metal", (2.8, 2.8, 0.6), (0, 0, base + 0.3))
    box("Metal", (2.3, 2.3, 0.5), (0, 0, base + 0.85))
    # fukubachi bowl and ukebana lotus
    lathe("Metal", [(0.4, 0), (1.15, 0.1), (1.3, 0.45), (1.1, 0.8), (0.5, 0.9)], (0, 0, base + 1.1))
    lathe("Metal", [(0.45, 0), (0.75, 0.15), (1.25, 0.45), (1.2, 0.55), (0.5, 0.5)], (0, 0, base + 2.0))
    # shaft and nine rings
    cyl("Metal", 0.28, 10.4, (0, 0, base + 2.5 + 5.2), 12, 0.2)
    for k in range(9):
        r = 0.95 - k * 0.04
        z = base + 3.2 + k * 0.82
        lathe("Metal", [(0.3, -0.1), (r, -0.08), (r, 0.08), (0.3, 0.1)], (0, 0, z), 18)
    # suien: four flame plates crossed around the shaft
    ztop = base + 3.2 + 9 * 0.82 + 0.3
    for i in range(4):
        a = i * math.pi / 2
        bm = bmesh.new()
        prof = [(0.25, 0), (0.85, 0.2), (1.0, 0.6), (0.7, 0.9), (0.9, 1.3), (0.5, 1.7), (0.55, 2.1), (0.25, 2.4)]
        vs = [bm.verts.new((0.25, 0, ztop))] + [bm.verts.new((x, 0, ztop + z)) for x, z in prof[1:]] + [bm.verts.new((0.25, 0, ztop + 2.4))]
        bm.faces.new(vs)
        r = Matrix.Rotation(a, 4, "Z")
        bmesh.ops.transform(bm, matrix=r, verts=bm.verts)
        o = link(bm, "Metal", "suien")
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness = 0.08
        s.offset = 0
    lathe("Metal", [(0.15, 0), (0.45, 0.1), (0.5, 0.35), (0.2, 0.5)], (0, 0, ztop + 2.4))
    # the crystal hoju (the old pagoda's crystal, at its height)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.9)
    bmesh.ops.scale(bm, vec=(1, 1, 1.35), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, 53.4), verts=bm.verts)
    link(bm, "Crystal", "crystal")
    return ztop


plinth()
for k, T in enumerate(TIERS):
    storey(T)
    if T["bal"] is not None:
        balcony(T, TIERS[k + 1])
sorin(TIERS[-1]["yc"])

OBJS = []
for kind, objs in PARTS.items():
    if not objs:
        continue
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        o.data.materials.clear()
        o.data.materials.append(material(kind))
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    j = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    j.name = j.data.name = "Pagoda_" + kind
    OBJS.append(j)
for o in OBJS:
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print("PIECE", o.name, tris, [round(v, 2) for v in o.dimensions])

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.6, 0.65, 0.75, 1)
    bg.inputs["Strength"].default_value = 0.8
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.4
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((-0.4, 0.8, -0.7)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.2))
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1000, 1400
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for view, tgt, d, dist in (("all", Vector((0, 0, 26)), Vector((0.75, -1, 0.12)), 88),
                               ("close", Vector((0, 0, 14)), Vector((0.5, -1, -0.15)), 26)):
        co.location = tgt + d.normalized() * dist
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "pagoda_%s.png" % view)
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    for o in OBJS:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in OBJS:
        o.select_set(True)
    bpy.context.view_layer.objects.active = OBJS[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonPagoda.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in OBJS:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
    print("EXPORTED")
