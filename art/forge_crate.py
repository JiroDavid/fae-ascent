"""Homeland crate (2026-12-21), replacing the plank cube with two iron straps of crate() in HomelandInteriors. Unit
sized (1 x 1 x 1, origin at the centre) so game code scales it to every crate: a framed box with edge battens, three
planks a side with gaps, a diagonal brace on each side face, and iron corner caps. Roblox axes through R().
blender -b --factory-startup --python art/forge_crate.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgecrate")
os.makedirs(OUT, exist_ok=True)

M_WOOD = mat("Wood", (0.41, 0.28, 0.18), 0, 0.7)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
WOOD, IRON = [], []


def box(lst, size, pos, rot=(0, 0, 0), bevel=0.012):
    """size and pos in Roblox axes"""
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = rot
    apply_all(o)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


# core box slightly inset so the planks read
box(WOOD, (0.9, 0.9, 0.9), (0, 0, 0), bevel=0)
# planks: three per face with small gaps, on all six faces
for axis in range(3):
    for side in (-1, 1):
        for k in range(3):
            off = -0.3 + k * 0.3
            size = [0.0, 0.0, 0.0]
            pos = [0.0, 0.0, 0.0]
            size[axis] = 0.05
            pos[axis] = side * 0.465
            a2, a3 = [a for a in range(3) if a != axis]
            size[a2] = 0.28
            size[a3] = 0.86
            pos[a2] = off
            box(WOOD, size, pos)
# edge battens along the 12 edges
for axis in range(3):
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            size = [0.11, 0.11, 0.11]
            pos = [0.0, 0.0, 0.0]
            size[axis] = 0.98
            others = [a for a in range(3) if a != axis]
            pos[others[0]] = s1 * 0.455
            pos[others[1]] = s2 * 0.455
            box(WOOD, size, pos, bevel=0.015)
# diagonal braces on the four side faces (Roblox X and Z faces)
for s in (-1, 1):
    box(WOOD, (0.04, 1.12, 0.12), (s * 0.5, 0, 0), rot=(math.pi / 4, 0, 0))
    box(WOOD, (0.12, 1.12, 0.04), (0, 0, s * 0.5), rot=(0, math.pi / 4, 0))
# iron corner caps
for sx in (-1, 1):
    for sy in (-1, 1):
        for sz in (-1, 1):
            box(IRON, (0.16, 0.16, 0.16), (sx * 0.47, sy * 0.47, sz * 0.47), bevel=0.02)

PIECES = [join("CrateWood", WOOD, M_WOOD), join("CrateIron", IRON, M_IRON)]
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
    so.rotation_euler = Vector((-0.4, 0.7, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 600, 600
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    co.location = Vector((0.7, -1, 0.7)).normalized() * 3.5
    co.rotation_euler = (-co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "crate.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeCrate.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("SIZE", o.name, "%.4f %.4f %.4f" % (hi.x - lo.x, hi.z - lo.z, hi.y - lo.y), "CENTRE %.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
