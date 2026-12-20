"""Moonmere torii (2026-12-21), replacing the block-part gates of the senbon torii path, the great gate and the Kyoto gate.
Myojin style: tapered round pillars leaning in a little, a black kamaki sleeve on a stone dai-ishi that reaches 2.2 studs
under the ground (so a gate on a slope never floats), a nuki through-beam with kusabi wedges, a gakuzuka strut (with a
framed plaque on the great gate), the shimaki and a black kasagi whose ends sweep up.
Three sizes match the old gates exactly (pillar spacing, height, beam heights). Pieces per size are split by surface:
Lacquer, Black, Stone; no textures, Studio gives materials and the Moonmere tints.
1 unit = 1 stud, origin at the centre between the pillars on the ground, gate plane along X.
blender -b --factory-startup --python art/moon_torii.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "torii")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
KIT = bpy.data.collections.new("torii")
scene.collection.children.link(KIT)

# s: pillar half spacing, top: pillar top, d: pillar diameter, ny/nl/nh/nt: nuki centre y, length, height, depth,
# shy/shl/shh/sht: shimaki, ky/kh/kt: kasagi centre y, height, depth, kh2: kasagi half span (to the tip), gy/gh: gakuzuka
SPECS = {
    "ToriiL": dict(s=7.39, top=14.0, d=1.12, ny=10.92, nl=17.48, nh=0.76, nt=0.57, shy=14.43, shl=17.92, shh=0.96, sht=1.05,
                   ky=15.29, kh=0.86, kt=1.34, kh2=10.0, gy=12.46, gh=2.52, plaque=True),
    "ToriiS": dict(s=6.70, top=10.5, d=1.02, ny=8.19, nl=15.84, nh=0.69, nt=0.52, shy=10.89, shl=16.25, shh=0.87, sht=0.95,
                   ky=11.67, kh=0.78, kt=1.21, kh2=9.05, gy=9.35, gh=1.89, plaque=False),
    "ToriiK": dict(s=6.40, top=12.0, d=0.98, ny=9.36, nl=15.15, nh=0.66, nt=0.50, shy=12.37, shl=15.53, shh=0.83, sht=0.91,
                   ky=13.12, kh=0.75, kt=1.16, kh2=8.65, gy=10.68, gh=2.16, plaque=False),
}
PREVIEW = {"Lacquer": (0.41, 0.2, 0.35), "Black": (0.18, 0.16, 0.25), "Stone": (0.35, 0.33, 0.52)}
MATS = {}
LEAN = math.radians(1.2)


def material(kind):
    if kind not in MATS:
        m = bpy.data.materials.new(kind)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*PREVIEW[kind], 1)
        MATS[kind] = m
    return MATS[kind]


def obj_from_bm(bm, name):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    KIT.objects.link(o)
    return o


def box(size, loc, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = obj_from_bm(bm, "box")
    o.location = loc
    o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = 1
        b.limit_method = "ANGLE"
    return o


def pillar(x, y0, y1, r0, r1, lean, seg=16):
    """a tapered round pillar from y0 to y1 (Blender z), leaning toward the gate centre"""
    bm = bmesh.new()
    rings = []
    for (z, r) in ((y0, r0), (y1, r1)):
        ring = []
        for i in range(seg):
            a = i / seg * math.tau
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rings.append(ring)
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(bm, "pillar")
    o.location = (x, 0, 0)
    o.rotation_euler = (0, -lean if x > 0 else lean, 0)
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def swept_beam(half, y, h, t, rise, tip_cut, thick_end=1.0, seg=16):
    """a beam along x from -half to +half whose underside and top rise toward the ends (sori); the ends are cut on a
    slant (tip_cut, studs of overhang of the top over the bottom) and grow thick_end times taller at the tips"""
    bm = bmesh.new()
    cols = []
    for i in range(seg * 2 + 1):
        u = i / (seg * 2) * 2 - 1
        x = u * half
        lift = rise * abs(u) ** 2.4
        hh = h * (1 + (thick_end - 1) * abs(u) ** 2)
        zb = y - h / 2 + lift
        zt = zb + hh
        xb = x - math.copysign(tip_cut, u) * (abs(u) ** 8) if i not in (0, seg * 2) else x - math.copysign(tip_cut, u)
        col = [bm.verts.new((xb, -t / 2, zb)), bm.verts.new((xb, t / 2, zb)), bm.verts.new((x, t / 2, zt)), bm.verts.new((x, -t / 2, zt))]
        cols.append(col)
    for a, b in zip(cols, cols[1:]):
        for k in range(4):
            bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
    bm.faces.new(list(reversed(cols[0])))
    bm.faces.new(cols[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, "beam")


def gate(name, P):
    parts = {"Lacquer": [], "Black": [], "Stone": []}
    s, d = P["s"], P["d"]
    # stone dai-ishi: an octagonal-ish block with a chamfered top, 2.2 studs under ground
    for sx in (-1, 1):
        x = sx * s
        st = box((d * 1.75, d * 1.75, 3.0), (x, 0, -0.8), bevel=0.14)
        parts["Stone"].append(st)
        cap = box((d * 1.45, d * 1.45, 0.25), (x, 0, 0.8), bevel=0.06)
        parts["Stone"].append(cap)
        # kamaki: the black sleeve at the pillar foot
        parts["Black"].append(pillar(x, 0.9, 0.9 + d * 0.85, d * 0.62, d * 0.6, LEAN, 16))
        parts["Black"].append(pillar(x, 0.9 + d * 0.85, 0.9 + d * 0.95, d * 0.66, d * 0.66, LEAN, 16))
        # the pillar runs up into the shimaki
        parts["Lacquer"].append(pillar(x, 0.85, P["shy"], d * 0.52, d * 0.44, LEAN, 16))
        # kusabi wedges outside the pillar on the nuki
        lean_dx = math.tan(LEAN) * P["ny"] * -sx
        parts["Black"].append(box((0.18, P["nt"] * 1.5, P["nh"] * 1.25), (x + lean_dx + sx * (d * 0.5 + 0.1), 0, P["ny"]), bevel=0.03))
    # nuki
    nuki = box((P["nl"], P["nt"], P["nh"]), (0, 0, P["ny"]), bevel=0.05)
    parts["Lacquer"].append(nuki)
    # nuki end grain caps a touch darker? keep lacquer; small end chamfer comes from the bevel
    # gakuzuka (and the plaque on the great gate)
    gb, gt = P["ny"] + P["nh"] / 2, P["shy"] - P["shh"] / 2
    if P["plaque"]:
        parts["Lacquer"].append(box((d * 0.9, P["nt"] * 0.8, gt - gb), (0, 0, (gb + gt) / 2)))
        pw, ph = 1.9, (gt - gb) * 0.86
        parts["Black"].append(box((pw, 0.34, ph), (0, 0, (gb + gt) / 2), bevel=0.06))
        parts["Lacquer"].append(box((pw * 0.72, 0.4, ph * 0.8), (0, 0, (gb + gt) / 2), bevel=0.03))
    else:
        parts["Lacquer"].append(box((d * 1.1, P["nt"] * 0.8, gt - gb), (0, 0, (gb + gt) / 2), bevel=0.03))
    # shimaki: lacquered lower lintel, a slight sweep
    # kasagi: black top lintel with upturned, thickening ends; a thin top cap that overhangs a little. The shimaki follows
    # the same curve (the rise at its shorter tips) so the two lintels stay pressed together end to end.
    rise = P["kh"] * 1.1
    sh_rise = rise * (P["shl"] / 2 / P["kh2"]) ** 2.4
    parts["Lacquer"].append(swept_beam(P["shl"] / 2, P["shy"], P["shh"], P["sht"], sh_rise, 0.3))
    parts["Black"].append(swept_beam(P["kh2"], P["ky"], P["kh"], P["kt"], rise, 0.55, thick_end=1.25))
    parts["Black"].append(swept_beam(P["kh2"] + 0.12, P["ky"] + P["kh"] / 2 + 0.07, 0.16, P["kt"] + 0.16, rise * 1.08, 0.1, thick_end=1.15))
    out = []
    for kind, objs in parts.items():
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
        j.name = j.data.name = "%s_%s" % (name, kind)
        out.append(j)
    return out


PIECES = {}
for k, (name, P) in enumerate(SPECS.items()):
    PIECES[name] = gate(name, P)
for name, objs in PIECES.items():
    for o in objs:
        print("PIECE", o.name, len(o.data.polygons), [round(v, 2) for v in o.dimensions])

if "--render" in ARGS:
    offs = {"ToriiL": -24, "ToriiS": 0, "ToriiK": 22}
    for name, objs in PIECES.items():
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
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1600, 700
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for view, tgt, d, dist in (("all", Vector((0, 0, 7)), Vector((0.25, -1, 0.2)), 62),
                               ("close", Vector((-24 + 7, 0, 14)), Vector((0.6, -0.8, -0.05)), 12)):
        co.location = tgt + d.normalized() * dist
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "torii_%s.png" % view)
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    allo = [o for objs in PIECES.values() for o in objs]
    for o in allo:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in allo:
        o.select_set(True)
    bpy.context.view_layer.objects.active = allo[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonTorii.fbx"), use_selection=True, object_types={"MESH"},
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
