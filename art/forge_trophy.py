"""Forge hall trophy (2026-12-21), replacing the block skull of trophy() in HomelandInteriors: a shield-shaped oak
plaque with an iron rim and nails, a horned beast skull (long snout, brow ridge, eye sockets with ember eyes, two
ridged horns curling forward and down). Origin at the hang point (old plaque centre is at z 0.1), the skull faces +Z
(into the room). Roblox axes through R().
blender -b --factory-startup --python art/forge_trophy.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgetrophy")
os.makedirs(OUT, exist_ok=True)

M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
M_BONE = mat("Bone", (0.77, 0.72, 0.63), 0, 0.7)
M_HORN = mat("Horn", (0.44, 0.38, 0.32), 0, 0.6)
M_EYE = mat("Eye", (1.0, 0.45, 0.15), 0, 0.5)
WOOD, IRON, BONE, HORN, EYE = [], [], [], [], []


def R(x, y, z):
    return (-x, z, y)


def at(lst, o, x, y, z):
    o.location = R(x, y, z)
    apply_all(o)
    lst.append(o)
    return o


# plaque: shield outline extruded 0.25 deep, back at z -0.025
outline = []
for i in range(9):
    a = math.pi * i / 8
    outline.append((math.cos(a) * 1.2, 1.0 + math.sin(a) * 0.4))
for i in range(1, 12):
    t = i / 12
    outline.append((-1.2 * (1 - t ** 1.6), 1.0 - 2.4 * t))
outline.append((0, -1.45))
for i in range(11, 0, -1):
    t = i / 12
    outline.append((1.2 * (1 - t ** 1.6), 1.0 - 2.4 * t))
outline = list(dict.fromkeys(outline))
me = bpy.data.meshes.new("plaque")
me.from_pydata([R(x, y, 0.1) for x, y in outline], [], [list(range(len(outline)))])
pl = link(bpy.data.objects.new("plaque", me))
so = pl.modifiers.new("s", "SOLIDIFY")
so.thickness = 0.25
so.offset = 0
bv = pl.modifiers.new("b", "BEVEL")
bv.width = 0.04
bv.segments = 2
apply_all(pl)
WOOD.append(pl)
for k in range(len(outline)):
    if k % 3 == 0:
        x, y = outline[k]
        at(IRON, prim("sphere", "nail", (0, 0, 0), (0.06, 0.06, 0.06), seg=6, rings=4), x * 0.9, y * 0.92 + 0.02, 0.24)

# skull: cranium, snout, brow, jaw line, sockets
at(BONE, prim("sphere", "cran", (0, 0, 0), (0.62, 0.55, 0.6), seg=16, rings=10), 0, 0.2, 0.6)
sn = prim("sphere", "snout", (0, 0, 0), (0.36, 0.75, 0.3), seg=14, rings=8)
sn.rotation_euler = (math.radians(-55), 0, 0)
apply_all(sn)
at(BONE, sn, 0, -0.55, 0.95)
brow = prim("sphere", "brow", (0, 0, 0), (0.42, 0.14, 0.12), seg=12, rings=6)
at(BONE, brow, 0, 0.33, 0.98)
for s in (-1, 1):
    at(BONE, prim("sphere", "nost", (0, 0, 0), (0.08, 0.05, 0.06), seg=8, rings=4), s * 0.12, -1.05, 1.32)
    at(EYE, prim("sphere", "eye", (0, 0, 0), (0.11, 0.09, 0.06), seg=10, rings=6), s * 0.27, 0.13, 1.02)
    # horn: tapering segments sweeping out, forward and down
    pts = []
    for i in range(12):
        t = i / 11
        a = t * math.pi * 1.1
        x = s * (0.45 + 0.9 * math.sin(a * 0.75))
        y = 0.45 + 0.55 * math.sin(a) - 0.6 * t * t
        z = 0.55 + 0.75 * (1 - math.cos(a)) * 0.6
        pts.append((Vector((x, y, z)), 0.2 * (1 - t) + 0.035))
    for (p, r0), (q, r1) in zip(pts, pts[1:]):
        a, b = Vector(R(*p)), Vector(R(*q))
        o = prim("cone", "h", (0, 0, 0.5), (1, 1, 1), seg=10, r1=r0, r2=r1)
        o.scale = (1, 1, (b - a).length + 0.03)
        apply_all(o)
        o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        o.location = a
        apply_all(o)
        HORN.append(o)
        rib = prim("torus", "rib", (0, 0, 0), R=r0 * 1.02, r=0.015, seg=10)
        rib.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        apply_all(rib)
        rib.location = a
        apply_all(rib)
        HORN.append(rib)
PIECES = [join("TrophyPlaque", WOOD, M_WOOD), join("TrophyIron", IRON, M_IRON), join("TrophyBone", BONE, M_BONE),
          join("TrophyHorn", HORN, M_HORN), join("TrophyEyes", EYE, M_EYE)]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 3) for d in o.dimensions])

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.6, 0.66, 1)
    bg.inputs["Strength"].default_value = 0.8
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((0.3, -0.9, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 700, 700
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0.6, 0))
    co.location = tgt + Vector((-0.5, 1, 0.2)).normalized() * 7
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "trophy.png")
    bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    for o in PIECES:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in PIECES:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PIECES[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeTrophy.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
