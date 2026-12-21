"""Moonmere chochin (2026-12-21): the paper lantern hung on the 130 lantern strings (1112 lanterns), replacing a Neon ball.
A ribbed paper body (0.7 wide, 0.85 tall like the old ball's box) and dark lacquer caps with a hanging loop. Origin at the
body's centre (Roblox axes; R() converts to Blender).
blender -b --factory-startup --python art/moon_chochin.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "chochin")
os.makedirs(OUT, exist_ok=True)

M_PAPER = mat("Paper", (0xEC / 255, 0xB6 / 255, 0x7A / 255), 0, 0.5)
M_CAP = mat("Cap", (0x2E / 255, 0x28 / 255, 0x3A / 255), 0, 0.5)

prof = []
N = 16
for i in range(N + 1):
    t = i / N
    y = -0.34 + 0.68 * t
    r = 0.35 * math.sqrt(max(0.0, 1 - ((t - 0.5) * 1.55) ** 2))
    r = max(r, 0.19)
    prof.append((r * (0.965 if i % 2 else 1.0), y))
body = lathe("body", [(0.01, -0.34)] + prof + [(0.01, 0.34)], 16)
caps = []
for y, h in ((-0.375, 0.07), (0.375, 0.07)):
    c = prim("cyl", "cap", (0, 0, y), (0.2, 0.2, h), seg=16)
    caps.append(c)
loop = prim("torus", "loop", (0, 0, 0), R=0.06, r=0.015, seg=10)
loop.rotation_euler = (math.pi / 2, 0, 0)
loop.location = (0, 0, 0.47)
apply_all(loop)
caps.append(loop)
B = join("ChochinBody", [body], M_PAPER)
C = join("ChochinCap", caps, M_CAP)
PIECES = [B, C]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 3) for d in o.dimensions])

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
    scene.render.resolution_x, scene.render.resolution_y = 600, 700
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    co.location = Vector((0.6, -2.2, 0.4))
    co.rotation_euler = (-co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "chochin.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonChochin.fbx"), use_selection=True, object_types={"MESH"},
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
