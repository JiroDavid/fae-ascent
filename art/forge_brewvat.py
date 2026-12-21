"""Forge brewhouse copper vat (2026-12-21), replacing the blocks of brewVat() in HomelandInteriors at the same footprint.
Origin on the floor at the vat centre, firebox door toward +Z. An octagonal basalt plinth with a moulded top, a
hammered copper kettle (bellied body, shoulder, dome and neck collar; the copper flue above 9 stays a part), bronze
hoops and riveted vertical seams, an iron firebox door with a grate, and a bronze tap with a wheel. Roblox axes
through R().
blender -b --factory-startup --python art/forge_brewvat.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgebrewvat")
os.makedirs(OUT, exist_ok=True)

M_BASE = mat("Base", (0.16, 0.14, 0.14), 0, 0.85)
M_COPPER = mat("Copper", (0.72, 0.4, 0.25), 0.85, 0.35)
M_BRONZE = mat("Bronze", (0.6, 0.4, 0.22), 0.8, 0.4)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
BASE, COPPER, BRONZE, IRON = [], [], [], []


def R(x, y, z):
    return (-x, z, y)


def box(lst, size, pos, bevel=0.03, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = rot
    apply_all(o)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


pl = lathe("plinth", [(0.0, 0.0), (3.3, 0.0), (3.3, 0.7), (3.15, 0.78), (3.15, 0.9), (3.0, 1.0), (0.0, 1.0)], 8)
pl.rotation_euler = (0, 0, math.pi / 8)
apply_all(pl)
BASE.append(pl)
COPPER.append(lathe("kettle", [(0.0, 1.0), (2.4, 1.0), (2.75, 1.5), (2.85, 2.6), (2.85, 4.8), (2.7, 5.9), (2.3, 6.8),
                                (1.7, 7.6), (1.0, 8.2), (0.62, 8.4), (0.0, 8.4)], 32))
COPPER.append(lathe("neck", [(0.0, 8.3), (0.55, 8.3), (0.5, 9.1), (0.0, 9.1)], 16))
BRONZE.append(lathe("collar", [(0.6, 8.35), (0.82, 8.35), (0.82, 8.85), (0.6, 8.85)], 16))
for y in (1.6, 3.6, 5.6):
    rr = 2.85 if y < 5 else 2.78
    BRONZE.append(lathe("hoop", [(rr - 0.02, y - 0.13), (rr + 0.07, y - 0.13), (rr + 0.07, y + 0.13), (rr - 0.02, y + 0.13)], 32))
for i in range(6):
    a = i / 6 * math.tau + math.pi / 6
    box(BRONZE, (0.22, 4.6, 0.08), (math.sin(a) * 2.88, 3.6, math.cos(a) * 2.88), bevel=0.02, rot=(0, 0, a))
    for k in range(7):
        rv = prim("sphere", "rv", (0, 0, 0), (0.05, 0.05, 0.05), seg=6, rings=4)
        rv.location = R(math.sin(a) * 2.93, 1.6 + k * 0.67, math.cos(a) * 2.93)
        apply_all(rv)
        BRONZE.append(rv)
# firebox door at +Z, set into the kettle foot
box(IRON, (1.5, 1.5, 0.3), (0, 2.0, 2.85), bevel=0.04)
box(IRON, (1.2, 1.2, 0.1), (0, 2.0, 3.0), bevel=0.01)
for k in range(5):
    box(IRON, (0.08, 0.9, 0.1), (-0.4 + k * 0.2, 2.0, 3.08), bevel=0.01)
box(IRON, (0.4, 0.1, 0.12), (0.5, 2.0, 3.12), bevel=0.02)
# tap and wheel
tap = prim("cyl", "tap", (0, 0, 0), (0.13, 0.13, 1.2), seg=10)
tap.rotation_euler = (math.pi / 2, 0, 0)
apply_all(tap)
tap.location = R(2.3, 1.2, 2.5)
apply_all(tap)
BRONZE.append(tap)
tp = prim("cyl", "spout", (0, 0, 0), (0.1, 0.1, 0.5), seg=8)
tp.location = R(2.3, 0.95, 3.05)
apply_all(tp)
BRONZE.append(tp)
wh = prim("torus", "wheel", (0, 0, 0), R=0.25, r=0.04, seg=16)
wh.rotation_euler = (math.pi / 2, 0, 0)
apply_all(wh)
wh.location = R(2.3, 1.55, 2.95)
apply_all(wh)
BRONZE.append(wh)

PIECES = [join("VatBase", BASE, M_BASE), join("VatCopper", COPPER, M_COPPER), join("VatBronze", BRONZE, M_BRONZE),
          join("VatIron", IRON, M_IRON)]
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
    scene.render.resolution_x, scene.render.resolution_y = 700, 800
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 4.5))
    co.location = tgt + Vector((-0.4, 1, 0.3)).normalized() * 19
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "vat.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeBrewVat.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
