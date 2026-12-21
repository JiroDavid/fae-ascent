"""Forge hall rune lectern (2026-12-21), replacing the blocks of lectern() in HomelandInteriors at the same footprint.
Origin on the floor at the centre, the reader stands on +Z. A round basalt foot, a fluted stone column with a capital,
a slanted oak book desk with a lip and carved side cheeks, an open book with curled pages and a glowing rune, and a
bronze orb post with a gold ring at the back (the glow ball that carries the light stays a part). Roblox axes through R().
blender -b --factory-startup --python art/forge_lectern.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgelectern")
os.makedirs(OUT, exist_ok=True)

M_BASALT = mat("Basalt", (0.16, 0.14, 0.14), 0, 0.85)
M_STONE = mat("Stone", (0.41, 0.37, 0.34), 0, 0.85)
M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_PAGE = mat("Page", (0.81, 0.75, 0.63), 0, 0.9)
M_RUNE = mat("Rune", (1.0, 0.6, 0.3), 0, 0.5)
M_BRONZE = mat("Bronze", (0.6, 0.4, 0.22), 0.8, 0.4)
M_GOLD = mat("Gold", (0.91, 0.71, 0.33), 0.8, 0.35)
BASALT, STONE, WOOD, PAGE, RUNE, BRONZE, GOLD = [], [], [], [], [], [], []


def R(x, y, z):
    return (-x, z, y)


TILT = -0.35


def desk(lst, obj, cx, cy, cz):
    """tilt an object built at the origin by the desk slope (top toward -Z rises) and move it into place"""
    obj.rotation_euler = (TILT, 0, 0)
    apply_all(obj)
    obj.location = R(cx, cy, cz)
    apply_all(obj)
    lst.append(obj)
    return obj


BASALT.append(lathe("foot", [(0.0, 0.0), (1.2, 0.0), (1.2, 0.35), (1.05, 0.45), (0.85, 0.6), (0.0, 0.6)], 16))
STONE.append(lathe("col", [(0.0, 0.6), (0.6, 0.6), (0.6, 0.78), (0.45, 0.9), (0.42, 3.0), (0.6, 3.2), (0.7, 3.45), (0.0, 3.45)], 16))
for k in range(8):
    a = k * math.tau / 8
    fl = prim("cube", "flute", (0, 0, 0), (0.08, 0.08, 2.0))
    fl.location = (math.cos(a) * 0.43, math.sin(a) * 0.43, 1.95)
    apply_all(fl)
    BASALT.append(fl)
# desk board and lip, sloped
d = prim("cube", "desk", (0, 0, 0), (2.4, 1.8, 0.22), bevel=0.04)
desk(WOOD, d, 0, 3.7, 0.1)
lp = prim("cube", "lip", (0, 0, 0), (2.4, 0.12, 0.3), bevel=0.03)
lp.location = (0, 0.88, 0.12)
apply_all(lp)
desk(WOOD, lp, 0, 3.7, 0.1)
for s in (-1, 1):
    ch = prim("cube", "cheek", (0, 0, 0), (0.14, 1.6, 0.7), bevel=0.04)
    ch.location = (s * 1.05, 0, -0.35)
    apply_all(ch)
    desk(WOOD, ch, 0, 3.7, 0.1)
# open book: two curled page blocks and a spine
for s in (-1, 1):
    pg = lathe("pages", [(0.0, 0.0), (0.95, 0.0), (0.95, 0.12), (0.0, 0.2)], 4)
    pg.scale = (0.75, 0.95, 1.0)
    apply_all(pg)
    pg.rotation_euler = (0, s * 0.08, math.pi / 4)
    apply_all(pg)
    pg.location = (-s * 0.5, 0, 0.11)
    apply_all(pg)
    desk(PAGE, pg, 0, 3.75, 0.15)
sp = prim("cyl", "spine", (0, 0, 0), (0.05, 0.05, 1.3), seg=8)
sp.rotation_euler = (math.pi / 2, 0, 0)
apply_all(sp)
sp.location = (0, 0, 0.12)
apply_all(sp)
desk(WOOD, sp, 0, 3.75, 0.15)
rn = star("rune", (0, 0, 0), 0.3, 0.12, points=6, depth=0.02, face=(0, 0, 1))
rn.location = (-0.5, 0, 0.36)
apply_all(rn)
desk(RUNE, rn, 0, 3.75, 0.15)
rr = prim("torus", "runering", (0, 0, 0), R=0.3, r=0.02, seg=16)
rr.location = (0.5, 0, 0.35)
apply_all(rr)
desk(RUNE, rr, 0, 3.75, 0.15)
# orb post at the back
BRONZE.append(lathe("post", [(0.0, 3.3), (0.16, 3.3), (0.1, 3.45), (0.09, 4.6), (0.16, 4.7), (0.0, 4.72)], 8))
for o in BRONZE[-1:]:
    o.location = R(0, 0, -0.9)
    apply_all(o)
ring = prim("torus", "ring", (0, 0, 0), R=0.65, r=0.05, seg=24)
ring.rotation_euler = (0, math.pi / 2, 0)
apply_all(ring)
ring.location = R(0, 5.4, -0.9)
apply_all(ring)
GOLD.append(ring)
ring2 = prim("torus", "ring2", (0, 0, 0), R=0.65, r=0.035, seg=24)
ring2.rotation_euler = (math.pi / 2, 0, 0)
apply_all(ring2)
ring2.location = R(0, 5.4, -0.9)
apply_all(ring2)
GOLD.append(ring2)

PIECES = [join("LecternFoot", BASALT, M_BASALT), join("LecternColumn", STONE, M_STONE), join("LecternDesk", WOOD, M_WOOD),
          join("LecternPages", PAGE, M_PAGE), join("LecternRune", RUNE, M_RUNE), join("LecternPost", BRONZE, M_BRONZE),
          join("LecternRing", GOLD, M_GOLD)]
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
    scene.render.resolution_x, scene.render.resolution_y = 600, 800
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 3.0))
    co.location = tgt + Vector((-0.5, 1, 0.55)).normalized() * 10
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "lectern.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeLectern.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
