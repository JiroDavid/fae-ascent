"""Aster notice board (2026-12-21) for Unity Square, replacing the block board at the same footprint: two posts on stone
feet with capitals, a framed plank board, a small terracotta gable on brackets, pinned notices with wine wax seals and a
gilded sword-and-staff crest on the top rail. Uses the Board helpers of art/quest_boards.py.
1 unit = 1 stud, origin at the centre of the base on the ground, front (notices) facing -Y.
blender -b --factory-startup --python art/aster_notice.py -- [--render] [--export]
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "quest_boards.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("def forge(b):")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
OUT = os.path.join(HERE, "out", "asternotice")
os.makedirs(OUT, exist_ok=True)
PREVIEW.update({"Post": (0.28, 0.2, 0.13), "Gold": (0.73, 0.54, 0.24), "Roof": (0.82, 0.44, 0.31), "Stone": (0.76, 0.72, 0.63)})


def aster(b):
    r = random.Random(5)
    for x in (-2.6, 2.6):
        b.box("Stone", (0.95, 0.95, 0.5), (x, 0, 0.25), bevel=0.08)
        b.box("Post", (0.5, 0.5, 6.6), (x, 0, 3.8), bevel=0.05)
        b.box("Post", (0.7, 0.7, 0.25), (x, 0, 7.0), bevel=0.04)
        b.box("Post", (0.22, 0.22, 1.0), (x * 0.86, -0.35, 6.7), (0.6, 0, 0), 0.02)
        b.box("Post", (0.22, 0.22, 1.0), (x * 0.86, 0.35, 6.7), (-0.6, 0, 0), 0.02)
    for i in range(5):
        b.box("Timber", (4.8, 0.22, 0.66), (0, 0.04 * (i % 2), 3.0 + i * 0.68), bevel=0.025)
    for z in (2.6, 6.15):
        b.box("Post", (5.3, 0.36, 0.26), (0, -0.04, z), bevel=0.04)
    b.box("Post", (6.4, 0.32, 0.32), (0, 0, 7.3))
    gable(b, "Roof", 6.6, 2.2, 7.95, 7.05, thick=0.16)
    b.box("Roof", (6.5, 0.3, 0.22), (0, 0, 8.0), bevel=0.05)
    # crest on the top rail: crossed sword and staff with a small star
    for sgn in (1, -1):
        b.box("Gold", (0.07, 0.06, 0.75), (0, -0.2, 7.3), (0, sgn * 0.6, 0))
    b.box("Gold", (0.3, 0.06, 0.06), (0.12, -0.22, 7.13), (0, 0.6, 0))
    b.sphere("Gold", 0.1, (0, -0.25, 7.3))
    spots = [(-1.4, 5.1, 1.2, 1.4), (0.2, 4.5, 1.1, 1.3), (1.6, 5.1, 1.0, 1.1), (-0.6, 3.5, 1.3, 0.8), (1.5, 3.4, 0.9, 0.9)]
    for x, z, w, h in spots:
        ang = r.uniform(-0.1, 0.1)
        b.box("Paper", (w, 0.04, h), (x, -0.16, z), (0, ang, 0))
        b.box("Paper", (w * 0.3, 0.04, 0.22), (x + w * 0.28, -0.22, z - h / 2 + 0.08), (0.5, ang, 0))
        b.cyl("Seal", 0.11, 0.05, (x, -0.2, z - h * 0.28), (math.pi / 2, 0, 0), 10)
        b.sphere("Gold", 0.05, (x, -0.2, z + h / 2 - 0.1))


PREVIEW.setdefault("Seal", (0.55, 0.18, 0.23))
ab = Board("QBAster")
aster(ab)
ASTER = ab.finish()
for o in ASTER:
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
    scene.render.resolution_x, scene.render.resolution_y = 900, 900
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 4.5))
    co.location = tgt + Vector((0.5, -1, 0.2)).normalized() * 14
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "notice.png")
    bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    for o in ASTER:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in ASTER:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ASTER[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "AsterNotice.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in ASTER:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
    print("EXPORTED")
