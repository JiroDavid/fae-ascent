"""Forge hall wall shield (2026-12-21), replacing the three discs per shield of shieldWall() in HomelandInteriors.
One round shield 2.8 across, origin at its centre, back at z -0.15, face toward +Z (into the room).
- ShieldFace: a gently domed face of seven boards with a painted ring band (tinted cloth or bronze at runtime).
- ShieldRim: an iron rim, two iron cross straps and a ring of rivets.
- ShieldBoss: a gold boss with an eight-point star (the magic motif) on a sword-shaped bar (the sword motif).
Roblox axes through R().
blender -b --factory-startup --python art/forge_shield.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgeshield")
os.makedirs(OUT, exist_ok=True)

M_FACE = mat("Face", (0.55, 0.15, 0.12), 0, 0.7)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
M_GOLD = mat("Gold", (0.91, 0.71, 0.33), 0.8, 0.35)
FACE, IRON, GOLD = [], [], []


def R(x, y, z):
    return (-x, z, y)


def facing(o):
    """lathe axis (Blender Z) turned to point along Roblox +Z (Blender +Y)"""
    o.rotation_euler = (-math.pi / 2, 0, 0)
    apply_all(o)
    return o


RAD = 1.32
# boards: each board is a slice of a domed disc
dome = facing(lathe("dome", [(0.0, 0.17), (0.4, 0.16), (0.8, 0.12), (1.1, 0.06), (RAD, 0.0), (RAD, -0.12), (0.0, -0.12)], 32))
FACE.append(dome)
for k in range(-3, 4):
    gx = k * (2 * RAD / 7) + RAD / 7
    if abs(gx) < RAD - 0.05:
        h = math.sqrt(max(RAD ** 2 - gx ** 2, 0.0))
        g = prim("cube", "groove", (0, 0, 0), (0.035, 0.04, 2 * h - 0.1))
        g.location = (-gx, 0.15 - 0.1 * (abs(gx) / RAD) ** 2, 0)
        apply_all(g)
        IRON.append(g)
rim = prim("torus", "rim", (0, 0, 0), R=RAD + 0.02, r=0.08, seg=32)
rim.rotation_euler = (math.pi / 2, 0, 0)
apply_all(rim)
rim.location = (0, -0.02, 0)
apply_all(rim)
IRON.append(rim)
for k in range(16):
    a = k * math.tau / 16
    rv = prim("sphere", "rv", (0, 0, 0), (0.05, 0.03, 0.05), seg=6, rings=4)
    rv.location = (math.cos(a) * (RAD - 0.12), 0.04, math.sin(a) * (RAD - 0.12))
    apply_all(rv)
    IRON.append(rv)
for s in (-1, 1):
    st = prim("cube", "strap", (0, 0, 0), (0.16, 0.05, 2 * RAD - 0.3), bevel=0.01)
    st.rotation_euler = (0, s * math.pi / 4, 0)
    apply_all(st)
    st.location = (0, 0.12, 0)
    apply_all(st)
    IRON.append(st)
boss = facing(lathe("boss", [(0.0, 0.48), (0.12, 0.47), (0.26, 0.4), (0.34, 0.28), (0.36, 0.2), (0.44, 0.19), (0.44, 0.13), (0.0, 0.13)], 20))
GOLD.append(boss)
GOLD.append(star("star", R(0, 0, 0.2), 0.62, 0.26, points=8, depth=0.04, face=(0, 1, 0)))
bar = prim("cube", "blade", (0, 0, 0), (0.14, 0.04, 1.5), bevel=0.01)
bar.location = (0, 0.18, -0.13)
apply_all(bar)
GOLD.append(bar)
tip = prim("cone", "tip", (0, 0, 0), (1, 1, 1), seg=4, r1=0.1, r2=0.0)
tip.scale = (1, 0.3, 0.22)
tip.rotation_euler = (math.pi, 0, math.pi / 4)
apply_all(tip)
tip.location = (0, 0.18, -0.98)
apply_all(tip)
GOLD.append(tip)
grip = prim("cyl", "grip", (0, 0, 0), (0.05, 0.05, 0.3), seg=8)
grip.location = (0, 0.18, 0.79)
apply_all(grip)
GOLD.append(grip)
pom = prim("sphere", "pommel", (0, 0, 0), (0.09, 0.06, 0.09), seg=10, rings=6)
pom.location = (0, 0.18, 0.98)
apply_all(pom)
GOLD.append(pom)
gd = prim("cube", "guard", (0, 0, 0), (0.6, 0.05, 0.08), bevel=0.01)
gd.location = (0, 0.19, 0.62)
apply_all(gd)
GOLD.append(gd)

PIECES = [join("ShieldFace", FACE, M_FACE), join("ShieldRim", IRON, M_IRON), join("ShieldBoss", GOLD, M_GOLD)]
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
    scene.render.resolution_x, scene.render.resolution_y = 600, 600
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 0))
    co.location = tgt + Vector((-0.35, 1, 0.25)).normalized() * 6
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "shield.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeShield.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
