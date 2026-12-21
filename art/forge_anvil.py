"""Forge anvil on its stump (2026-12-21), replacing the blocks of anvil() in HomelandInteriors at the same footprint.
Origin on the floor at the stump centre, horn toward +X. A sawn oak stump with bark ridges and two iron bands, a
London-pattern anvil (feet, waisted body, heel, face with hardy and pritchel holes, tapered horn), a glowing blade blank
on the face and a hammer lying across. Roblox axes through R().
blender -b --factory-startup --python art/forge_anvil.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgeanvil")
os.makedirs(OUT, exist_ok=True)

M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
M_GLOW = mat("Glow", (1.0, 0.55, 0.2), 0, 0.5)
WOOD, IRON, GLOW = [], [], []


def box(lst, size, pos, bevel=0.03, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = rot
    apply_all(o)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


# stump
st = lathe("stump", [(0.0, 0.0), (1.08, 0.0), (1.12, 0.12), (1.02, 0.4), (1.0, 1.0), (0.98, 1.7), (0.95, 1.8), (0.0, 1.8)], 16)
WOOD.append(st)
for k in range(16):
    a = k * math.tau / 16 + 0.1
    box(WOOD, (0.07, 1.1 + 0.3 * ((k * 7) % 3) / 2, 0.08), (math.cos(a) * 0.99, 0.85, math.sin(a) * 0.99), bevel=0.015, rot=(0, 0, -a))
for y in (0.45, 1.45):
    band = lathe("band", [(1.0, y - 0.08), (1.06, y - 0.08), (1.06, y + 0.08), (1.0, y + 0.08)], 16)
    IRON.append(band)
# anvil profile in the XY plane (Roblox), extruded in Z
prof = [(-1.05, 2.5), (-1.05, 2.82), (0.62, 2.82), (0.66, 2.4), (0.5, 2.3), (0.38, 2.05), (0.42, 1.92), (0.65, 1.86), (0.7, 1.8), (-0.75, 1.8), (-0.7, 1.86),
        (-0.48, 1.92), (-0.42, 2.05), (-0.55, 2.3), (-0.8, 2.42)]
me = bpy.data.meshes.new("anv")
me.from_pydata([(-x, -0.42, y) for x, y in prof], [], [list(range(len(prof)))])
an = link(bpy.data.objects.new("anv", me))
so = an.modifiers.new("s", "SOLIDIFY")
so.thickness = 0.84
so.offset = -1
bv = an.modifiers.new("b", "BEVEL")
bv.width = 0.03
bv.segments = 1
apply_all(an)
IRON.append(an)
# horn taper: cone along +X under the face's front end
hn = prim("cone", "horn", (0, 0, 0), (1, 1, 1), seg=12, r1=0.3, r2=0.02)
hn.scale = (1, 1, 1.15)
apply_all(hn)
hn.rotation_euler = (0, -math.pi / 2, 0)
apply_all(hn)
hn.location = (-0.6, 0, 2.5)
apply_all(hn)
IRON.append(hn)
# feet
for s in (-1, 1):
    box(IRON, (0.6, 0.18, 1.3), (s * 0.55, 1.89, 0), bevel=0.04)
# blade blank and hammer
box(GLOW, (1.5, 0.08, 0.22), (-0.3, 2.86, 0.12), bevel=0.02)
tip = prim("cone", "tip", (0, 0, 0), (1, 1, 1), seg=4, r1=0.14, r2=0.0)
tip.scale = (1, 0.3, 0.3)
apply_all(tip)
tip.rotation_euler = (0, -math.pi / 2, 0)
apply_all(tip)
tip.location = (-0.45, 0.12, 2.86)
apply_all(tip)
GLOW.append(tip)
box(WOOD, (1.3, 0.14, 0.14), (0.3, 2.92, -0.25), bevel=0.03)
box(IRON, (0.34, 0.3, 0.36), (-0.45, 2.97, -0.25), bevel=0.04)
PIECES = [join("AnvilWood", WOOD, M_WOOD), join("AnvilIron", IRON, M_IRON), join("AnvilGlow", GLOW, M_GLOW)]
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
    tgt = Vector((0, 0, 1.8))
    co.location = tgt + Vector((-0.7, 1, 0.6)).normalized() * 8
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "anvil.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeAnvil.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
