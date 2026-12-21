"""Moonmere wagasa (2026-12-21): the paper parasol over the five teahouse benches, replacing a stick and eight flat panels.
A pleated paper canopy (radius 2.45, apex 2.84, rim 2.07 over the pole's centre, like the old one) with a ring of ribs
underneath, stretchers to a runner on the pole, an apex cap and a wrapped handle. Origin at the pole's centre
(Roblox axes; R() converts to Blender).
blender -b --factory-startup --python art/moon_wagasa.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "wagasa")
os.makedirs(OUT, exist_ok=True)

M_PAPER = mat("Paper", (0xA8 / 255, 0x34 / 255, 0x3C / 255), 0, 0.6)
M_WOOD = mat("Wood", (0x4E / 255, 0x38 / 255, 0x36 / 255), 0, 0.6)
CANOPY, FRAME = [], []


def R(x, y, z):
    return (-x, z, y)


def rod_r(lst, a, b, r, seg=6):
    a, b = Vector(R(*a)), Vector(R(*b))
    o = prim("cyl", "r", (0, 0, 0.5), (r, r, 1), seg=seg)
    o.scale = (1, 1, (b - a).length)
    apply_all(o)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.location = a
    apply_all(o)
    lst.append(o)
    return o


RIM, APEX, RIMY = 2.45, 2.84, 2.07
prof = []
for i in range(9):
    t = i / 8
    r = RIM * (1 - t) + 0.12 * t
    y = RIMY + (APEX - RIMY) * (t ** 0.85)
    prof.append((r, y))
outer = [(RIM, RIMY - 0.02)] + prof
canopy = lathe("canopy", outer + [(0.01, APEX)], 32, ripple=0.035, ripples=16)
so = canopy.modifiers.new("s", "SOLIDIFY")
so.thickness = 0.04
apply_all(canopy)
CANOPY.append(canopy)
# ribs under the canopy, the runner and the stretchers
for k in range(16):
    a = k * math.tau / 16
    ca, sa = math.cos(a), math.sin(a)
    pts = [(ca * r, y - 0.05, sa * r) for r, y in prof[::2]]
    for p, q in zip(pts, pts[1:]):
        rod_r(FRAME, p, q, 0.025, 4)
    rod_r(FRAME, (ca * 1.2, 2.33, sa * 1.2), (ca * 0.09, 1.5, sa * 0.09), 0.02, 4)
FRAME.append(lathe("runner", [(0.1, 1.38), (0.12, 1.5), (0.1, 1.62), (0.01, 1.62)], 12))
rod_r(FRAME, (0, -2.6, 0), (0, 2.9, 0), 0.06, 10)
FRAME.append(lathe("cap", [(0.16, 2.84), (0.14, 2.95), (0.06, 3.05), (0.01, 3.08)], 12))
for k in range(6):
    o = prim("torus", "wrap", (0, 0, 0), R=0.07, r=0.018, seg=10)
    o.location = R(0, -2.2 + k * 0.12, 0)
    apply_all(o)
    FRAME.append(o)
PIECES = [join("WagasaCanopy", CANOPY, M_PAPER), join("WagasaFrame", FRAME, M_WOOD)]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 2) for d in o.dimensions])

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.62, 0.75, 1)
    bg.inputs["Strength"].default_value = 0.7
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((-0.4, 0.7, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 800, 800
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for view, d in (("side", Vector((0.4, -1, 0.05))), ("under", Vector((0.4, -1, -0.5)))):
        co.location = d.normalized() * 11
        co.rotation_euler = (-co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "wagasa_%s.png" % view)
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonWagasa.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
    print("EXPORTED")
