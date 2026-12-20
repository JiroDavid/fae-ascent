"""Moonmere open pavilions (2026-12-21): the Shadow Dojo, the Undra water pavilion and the bell pavilion, replacing
their block posts, beams and slab gable roofs. Their stone footings, plank floors, steps and props stay.
Each pavilion: round posts with black foot caps on the floor, head beams and tie beams, kibana bracket ends, an
irimoya roof (hipped below, gabled above) that is concave with corners that sweep up, tile ribs, a ridge with
onigawara end tiles, a latticed gable with bargeboards, and rafter ends under the eaves. The bell pavilion also gets a
bonsho (lathe-turned, with bands, bosses and a dragon lug) hung from a cross beam, and a roped striker log.
Origin at the centre of the old floor slab (its top is 0.15 above), length along X, depth along Z (Roblox), so
Blender: X = length, Y = depth, Z = up.
blender -b --factory-startup --python art/moon_pavilions.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pavilions")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
KIT = bpy.data.collections.new("pav")
scene.collection.children.link(KIT)

# px, pz: post grid (x at -px, 0, px; z at -pz, pz), yb: head beam centre, ex/ez: eave half extents, ye: eave height,
# yr: ridge height
SPECS = {
    "PavDojo": dict(px=8.4, pz=4.9, yb=9.5, ex=10.2, ez=7.6, ye=9.9, yr=14.3, bell=False),
    "PavWater": dict(px=5.9, pz=3.9, yb=8.5, ex=7.9, ez=6.6, ye=9.1, yr=12.7, bell=False),
    "PavBell": dict(px=3.4, pz=3.4, yb=7.9, ex=5.6, ez=6.2, ye=8.6, yr=12.0, bell=True),
}
PREVIEW = {"Frame": (0.3, 0.22, 0.21), "Roof": (0.35, 0.33, 0.52), "Black": (0.18, 0.16, 0.23), "Bell": (0.38, 0.41, 0.38),
           "Rope": (0.16, 0.15, 0.25)}
MATS = {}
VM = 0.5


def material(kind):
    if kind not in MATS:
        m = bpy.data.materials.new(kind)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*PREVIEW[kind], 1)
        MATS[kind] = m
    return MATS[kind]


class Build:
    def __init__(self, name):
        self.name = name
        self.parts = {}

    def link(self, bm, kind, smooth=False):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("m")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = smooth
        o = bpy.data.objects.new("m", me)
        KIT.objects.link(o)
        self.parts.setdefault(kind, []).append(o)
        return o

    def box(self, kind, size, loc, rz=0.0, ry=0.0, rx=0.0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        m = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
        bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
        return self.link(bm, kind)

    def cyl(self, kind, r, h, loc, seg=12, r2=None):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
        bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
        return self.link(bm, kind, smooth=True)

    def lathe(self, kind, prof, loc, seg=20):
        bm = bmesh.new()
        rings = [[bm.verts.new((loc[0] + math.cos(i / seg * math.tau) * r, loc[1] + math.sin(i / seg * math.tau) * r, loc[2] + z)) for i in range(seg)] for r, z in prof]
        for a, b in zip(rings, rings[1:]):
            for i in range(seg):
                j = (i + 1) % seg
                bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
        return self.link(bm, kind, smooth=True)

    def finish(self):
        out = []
        for kind, objs in self.parts.items():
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
            j.name = j.data.name = "%s_%s" % (self.name, kind)
            out.append(j)
        return out


def heights(S):
    lift = 0.7 + S["ez"] * 0.06
    f = lambda v: S["ye"] + (S["yr"] - S["ye"]) * (v ** 1.4)
    return f, lift


def long_pt(S, u, v, side):
    """long slope (side +1 on +Y): u -1..1 along x, v 0 eave .. 1 ridge"""
    f, lift = heights(S)
    gx = S["ex"] - S["ez"] * VM
    L = S["ex"] - (S["ex"] - gx) * min(1.0, v / VM)
    return Vector((u * L, side * S["ez"] * (1 - v), f(v) + lift * abs(u) ** 3 * (1 - v) ** 2))


def end_pt(S, s, t, side):
    """hipped end (side +1 on +X): s -1..1 across, t 0 eave .. 1 where the gable starts"""
    f, lift = heights(S)
    gx = S["ex"] - S["ez"] * VM
    x = S["ex"] - (S["ex"] - gx) * t
    zh = S["ez"] * (1 - t * VM)
    return Vector((side * x, s * zh, f(t * VM) + lift * abs(s) ** 3 * (1 - t * VM) ** 2))


def surface(b, fn, nu, nv, kind="Roof"):
    bm = bmesh.new()
    grid = [[bm.verts.new(fn(-1 + 2 * i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    o = b.link(bm, kind)
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness = 0.45
    s.offset = -1
    return o


def ribs(b, fn, count, kind="Roof"):
    bm = bmesh.new()
    for i in range(count + 1):
        u = -0.94 + 1.88 * i / count
        prev = None
        for j in range(6):
            p = fn(u, j / 5 * 0.97)
            q = fn(min(1, u + 0.01), j / 5 * 0.97)
            side = (q - p).normalized() * 0.085 if (q - p).length > 1e-6 else Vector((0.085, 0, 0))
            p = p + Vector((0, 0, 0.05))
            tri = [bm.verts.new(p - side), bm.verts.new(p + Vector((0, 0, 0.11))), bm.verts.new(p + side)]
            if prev:
                for k in range(2):
                    bm.faces.new((prev[k], prev[k + 1], tri[k + 1], tri[k]))
            prev = tri
    b.link(bm, kind)


def roof(b, S):
    f, lift = heights(S)
    gx = S["ex"] - S["ez"] * VM
    for side in (-1, 1):
        surface(b, lambda u, v, sd=side: long_pt(S, u, v, sd), 18, 8)
        ribs(b, lambda u, v, sd=side: long_pt(S, u, v, sd), int(S["ex"] * 2.2))
        surface(b, lambda s, t, sd=side: end_pt(S, s, t, sd), 12, 4)
        ribs(b, lambda s, t, sd=side: end_pt(S, s, t, sd), int(S["ez"] * 1.6))
    # gables: a latticed pentagon at x = +-gx from the hip top up to the ridge, with bargeboards
    for side in (-1, 1):
        bm = bmesh.new()
        pts = [long_pt(S, 1, VM + (1 - VM) * k / 6, -1) for k in range(7)] + [long_pt(S, 1, 1 - (1 - VM) * k / 6, 1) for k in range(1, 7)]
        vs = [bm.verts.new((side * (gx - 0.25), p.y, p.z - 0.3)) for p in pts]
        bm.faces.new(vs)
        o = b.link(bm, "Frame")
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness = 0.2
        zb = long_pt(S, 1, VM, 1).z - 0.3
        zt = S["yr"] - 0.3
        for k in range(1, 6):
            y = -S["ez"] * (1 - VM) + 2 * S["ez"] * (1 - VM) * k / 6
            top = heights(S)[0](1 - abs(y) / S["ez"]) - 0.5
            if top - zb > 0.3:
                b.box("Frame", (0.14, 0.14, top - zb), (side * (gx - 0.05), y, (zb + top) / 2))
        b.box("Frame", (0.16, S["ez"] * 2 * (1 - VM), 0.16), (side * (gx - 0.05), 0, zb + 0.1))
        # bargeboards following the gable edges
        for sd in (-1, 1):
            prev = None
            for k in range(7):
                p = long_pt(S, 1, VM + (1 - VM) * k / 6, sd)
                p = Vector((side * (gx + 0.05), p.y, p.z + 0.1))
                if prev:
                    d = p - prev
                    b.box("Frame", (0.22, d.length + 0.1, 0.42), (prev + p) / 2, rx=math.atan2(d.z, d.y))
                prev = p
    # ridge and onigawara
    b.box("Black", (gx * 2 + 0.8, 0.7, 0.55), (0, 0, S["yr"] + 0.15))
    b.box("Black", (gx * 2 + 0.5, 0.95, 0.2), (0, 0, S["yr"] - 0.05))
    for side in (-1, 1):
        b.box("Black", (0.45, 1.1, 1.1), (side * (gx + 0.35), 0, S["yr"] + 0.45))
    # hip ridges down the four hip lines
    for sx in (-1, 1):
        for sz in (-1, 1):
            prev = None
            for k in range(5):
                p = long_pt(S, sx, VM * k / 4, sz) + Vector((0, 0, 0.28))
                if prev:
                    d = p - prev
                    hor = math.hypot(d.x, d.y)
                    b.box("Black", (math.hypot(hor, d.z) + 0.05, 0.36, 0.34), (prev + p) / 2, rz=math.atan2(d.y, d.x), ry=-math.atan2(d.z, hor))
                prev = p
            c = long_pt(S, sx, 0, sz)
            b.box("Black", (0.5, 0.5, 0.6), c + Vector((0, 0, 0.45)), rz=math.atan2(sz, sx))


def frame(b, S):
    px, pz, yb = S["px"], S["pz"], S["yb"]
    top = yb - 0.4
    for x in (-px, 0, px):
        for z in (-pz, pz):
            b.cyl("Frame", 0.45, top - 0.15, (x, z, 0.15 + (top - 0.15) / 2), 14, 0.41)
            b.cyl("Black", 0.55, 0.45, (x, z, 0.15 + 0.22), 14, 0.5)
            # kibana: bracket ends poking out under the head beam
            b.box("Frame", (0.55, 1.5, 0.45), (x, z + math.copysign(0.4, z), top - 0.1))
    for z in (-pz, pz):
        b.box("Frame", (px * 2 + 1.0, 0.7, 0.8), (0, z, yb))
        b.box("Frame", (px * 2 + 0.9, 0.5, 0.45), (0, z, yb - 1.3))
    for x in (-px, 0, px):
        b.box("Frame", (0.7, pz * 2 + 1.0, 0.7), (x, 0, yb - 0.1))
    # ridge beam and short posts carrying it
    b.box("Frame", ((S["ex"] - S["ez"] * VM) * 2, 0.6, 0.6), (0, 0, S["yr"] - 0.9))
    gx = S["ex"] - S["ez"] * VM
    for x in (-(gx - 0.6), 0, gx - 0.6):
        h = S["yr"] - 0.9 - (yb + 0.45)
        if h > 0.4:
            b.box("Frame", (0.45, 0.45, h), (x, 0, yb + 0.45 + h / 2))
    # rafter ends under the long eaves
    for side in (-1, 1):
        n = int(S["ex"] * 2 / 0.75)
        for k in range(n + 1):
            u = -0.96 + 1.92 * k / n
            p0 = long_pt(S, u, 0.32, side) - Vector((0, 0, 0.62))
            p1 = long_pt(S, u, 0.03, side) - Vector((0, 0, 0.55))
            d = p1 - p0
            b.box("Frame", (0.2, d.length, 0.2), (p0 + p1) / 2, rx=math.atan2(d.z, d.y))


def bell(b, S):
    # cross beams along Z carrying the bell and the striker
    b.box("Frame", (0.6, S["pz"] * 2 + 0.8, 0.6), (0, 0, S["yb"] - 0.05))
    # Blender +X is Roblox -X: the old striker hung at Roblox x -2.6, so it goes on Blender +X, on a short beam
    b.box("Frame", (S["px"] + 0.2, 0.45, 0.45), ((S["px"] + 0.2) / 2 + 0.3, 0, S["yb"] - 0.1))
    # bonsho: height 3.6, mouth diameter 3.2, crown at 6.8
    y0 = 5.0 - 1.8
    prof = [(1.45, 0), (1.6, 0.12), (1.58, 0.45), (1.5, 0.6), (1.48, 1.4), (1.5, 1.55), (1.46, 2.9), (1.38, 3.3), (1.0, 3.55), (0.0, 3.62)]
    b.lathe("Bell", [(1.3, 0.05)] + prof, (0, 0, y0), 28)
    # bands and bosses
    for z in (0.62, 1.5, 2.95):
        b.lathe("Bell", [(1.47, -0.07), (1.58, -0.05), (1.58, 0.05), (1.47, 0.07)], (0, 0, y0 + z), 28)
    for i in range(16):
        a = i / 16 * math.tau
        for row in range(3):
            z = y0 + 2.2 + row * 0.22
            p = Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, z))
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.08)
            bmesh.ops.translate(bm, vec=p, verts=bm.verts)
            b.link(bm, "Bell")
    # striking seat (two lotus bosses)
    for a in (0, math.pi):
        p = Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, y0 + 1.0))
        b.cyl("Bell", 0.3, 0.12, p)
    # ryuzu lug and its iron link up to the beam
    b.box("Bell", (0.8, 0.35, 0.55), (0, 0, y0 + 3.85))
    b.box("Black", (0.15, 0.15, S["yb"] - 0.35 - (y0 + 4.1)), (0, 0, (S["yb"] - 0.35 + y0 + 4.1) / 2))
    # striker log hung on two ropes
    b.cyl("Frame", 0.25, 3.2, (0, 0, 0), 10)
    log = b.parts["Frame"][-1]
    log.data.transform(Matrix.Translation((3.35, 0, 5.0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    for x in (2.2, 3.6):
        b.box("Rope", (0.08, 0.08, S["yb"] - 0.32 - 5.2), (x, 0, (S["yb"] - 0.32 + 5.2) / 2))


ALL = {}
for name, S in SPECS.items():
    b = Build(name)
    frame(b, S)
    roof(b, S)
    if S["bell"]:
        bell(b, S)
    ALL[name] = b.finish()
for name, objs in ALL.items():
    for o in objs:
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        print("PIECE", o.name, tris, [round(v, 2) for v in o.dimensions])

if "--render" in ARGS:
    offs = {"PavDojo": -26, "PavWater": 0, "PavBell": 20}
    for name, objs in ALL.items():
        for o in objs:
            o.location.x += offs[name]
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
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0.15))
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1600, 800
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for view, tgt, d, dist in (("all", Vector((-2, 0, 6)), Vector((0.45, -1, 0.35)), 62),
                               ("bell", Vector((20, 0, 6)), Vector((0.5, -1, 0.1)), 20)):
        co.location = tgt + d.normalized() * dist
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "pav_%s.png" % view)
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    allo = [o for objs in ALL.values() for o in objs]
    for o in allo:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in allo:
        o.select_set(True)
    bpy.context.view_layer.objects.active = allo[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonPavilions.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in allo:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
    print("EXPORTED")
