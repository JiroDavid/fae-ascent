"""Unity Square market stall (2026-12-21), replacing the four block stalls at the same footprint (posts 6.4 x 3.6, counter
on the front): a planked counter with a framed front and an overhanging top, four posts on feet with knee braces, a sloped
cream-and-gold striped awning with a scalloped valance, and goods on the counter: a basket of wine-red fruit, a rack of
teal potion bottles and a bolt of gold cloth; a crate behind. Uses the Board helpers of art/quest_boards.py.
1 unit = 1 stud, origin at the centre of the base on the ground, front (counter) facing -Y.
blender -b --factory-startup --python art/aster_unity_stall.py -- [--render] [--export]
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "quest_boards.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("def forge(b):")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
OUT = os.path.join(HERE, "out", "unitystall")
os.makedirs(OUT, exist_ok=True)
PREVIEW.update({"Post": (0.28, 0.2, 0.13), "Cream": (0.94, 0.89, 0.78), "Gold": (0.73, 0.54, 0.24), "Fruit": (0.55, 0.18, 0.23),
                "Bottle": (0.2, 0.59, 0.62), "Basket": (0.6, 0.45, 0.28)})


def stall(b):
    r = random.Random(3)
    # counter: frame, planked front, top board
    b.box("Timber", (6.6, 1.2, 0.25), (0, -1.5, 0.12), bevel=0.04)
    for i in range(8):
        x = -2.9 + i * 0.83
        b.box("Timber", (0.8, 0.12, 2.6), (x, -2.08, 1.55), bevel=0.02)
    for x in (-3.2, 3.2):
        b.box("Post", (0.25, 1.25, 2.95), (x, -1.5, 1.6), bevel=0.03)
    b.box("Post", (6.6, 0.18, 0.22), (0, -2.12, 2.75), bevel=0.03)
    b.box("Timber", (7.0, 1.55, 0.18), (0, -1.55, 3.15), bevel=0.04)
    # posts with feet and knee braces
    for x in (-3.2, 3.2):
        for y in (-1.8, 1.8):
            b.box("Post", (0.6, 0.6, 0.3), (x, y, 0.15), bevel=0.05)
            b.box("Post", (0.4, 0.4, 7.2), (x, y, 3.6), bevel=0.04)
        b.box("Post", (0.3, 3.9, 0.3), (x, 0, 6.6), bevel=0.03)
        for y in (-1.8, 1.8):
            b.box("Post", (0.18, 0.18, 1.1), (x, y * 0.78, 6.25), (math.copysign(0.65, -y), 0, 0), 0.02)
    # awning: sloped stripes, front lower, with a scalloped valance
    n = 8
    for i in range(n):
        x0 = -3.6 + i * 0.9
        kind = "Cream" if i % 2 == 0 else "Gold"
        verts = []
        for yy, zz in ((2.4, 7.55), (-2.6, 6.85)):
            for xx in (x0, x0 + 0.9):
                verts.append((xx, yy, zz))
        o = b.mesh(kind, verts, [[0, 1, 3, 2]], "awn")
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness = 0.08
        # scallop: a half disc hanging from the front edge
        sv = [(x0 + 0.45, -2.62, 6.85)]
        for k in range(9):
            a = math.pi * k / 8
            sv.append((x0 + 0.45 + math.cos(a) * 0.45, -2.62, 6.85 - math.sin(a) * 0.38))
        o2 = b.mesh(kind, sv, [[0] + list(range(1, 10))], "sc")
        s2 = o2.modifiers.new("s", "SOLIDIFY")
        s2.thickness = 0.06
    b.box("Post", (7.4, 0.2, 0.2), (0, -2.62, 6.9), bevel=0.03)
    b.box("Post", (7.4, 0.2, 0.2), (0, 2.42, 7.6), bevel=0.03)
    # goods: fruit basket, potion rack, cloth bolt
    b.cyl("Basket", 0.65, 0.45, (-2.0, -1.5, 3.47), seg=14, r2=0.5)
    for k in range(9):
        a = k * 2.4
        rr = 0.38 * math.sqrt((k + 0.5) / 9)
        b.sphere("Fruit", 0.17, (-2.0 + math.cos(a) * rr, -1.5 + math.sin(a) * rr, 3.75 + 0.05 * (k % 3)))
    b.box("Timber", (1.4, 0.6, 0.1), (0.0, -1.35, 3.29), bevel=0.02)
    b.box("Timber", (1.4, 0.08, 0.5), (0.0, -1.06, 3.5), bevel=0.01)
    for k in range(5):
        x = -0.55 + k * 0.27
        b.cyl("Bottle", 0.1, 0.42, (x, -1.35, 3.55), seg=10)
        b.cyl("Bottle", 0.04, 0.16, (x, -1.35, 3.84), seg=8)
        b.cyl("Basket", 0.045, 0.05, (x, -1.35, 3.94), seg=8)
    b.cyl("Gold", 0.32, 1.3, (2.0, -1.5, 3.56), (0, math.pi / 2, 0), seg=16)
    b.cyl("Gold", 0.28, 1.0, (2.0, -1.2, 3.9), (0, math.pi / 2, 0.1), seg=16)
    # crate behind
    b.box("Timber", (1.2, 1.2, 1.2), (-2.4, 1.0, 0.6), bevel=0.06)
    for z in (0.15, 1.05):
        b.box("Post", (1.26, 1.26, 0.12), (-2.4, 1.0, z))


sb = Board("UStall")
stall(sb)
PIECES = sb.finish()
for o in PIECES:
    print("PIECE", o.name, len(o.data.polygons), [round(v, 2) for v in o.dimensions])

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.6, 0.7, 1)
    bg.inputs["Strength"].default_value = 0.8
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.2
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((-0.4, 0.8, -0.7)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1000, 900
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 3.5))
    co.location = tgt + Vector((0.6, -1, 0.35)).normalized() * 16
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "stall.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "UnityStall.fbx"), use_selection=True, object_types={"MESH"},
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
