"""Forge tavern round table and stool (2026-12-21), replacing the cylinder stacks of forgeTable and forgeStool in
HomelandInteriors. Origins on the floor at the centre, Roblox axes through R().
- TableTop / TableBand: authored for radius 1 and scaled in X and Z to the table's radius (1.8 or 2.4): a stone top with
  a bevelled edge and a bronze band under the lip.
- TablePed: fixed size: a waisted stone pedestal on a stepped foot, top under y 2.8.
- StoolWood / StoolLeather / StoolIron: a stool 1.7 across and 1.68 tall: a round wooden seat on three splayed legs
  with an iron ring stretcher, and a domed leather pad.
blender -b --factory-startup --python art/forge_table.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgetable")
os.makedirs(OUT, exist_ok=True)

M_STONE = mat("Stone", (0.3, 0.27, 0.27), 0, 0.85)
M_BRONZE = mat("Bronze", (0.6, 0.4, 0.22), 0.8, 0.4)
M_PED = mat("Ped", (0.41, 0.37, 0.34), 0, 0.85)
M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_LEATHER = mat("Leather", (0.35, 0.2, 0.12), 0, 0.6)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
TOP, BAND, PED, SW, SL, SI = [], [], [], [], [], []


def R(x, y, z):
    return (-x, z, y)


def rod(lst, a, b, r, seg=6):
    a, b = Vector(R(*a)), Vector(R(*b))
    o = prim("cyl", "r", (0, 0, 0.5), (r, r, 1), seg=seg)
    o.scale = (1, 1, (b - a).length)
    apply_all(o)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.location = a
    apply_all(o)
    lst.append(o)
    return o


def hollow(name, prof, seg):
    """a lathe of a closed profile with no end caps: a hollow band, not a disc (lathe() caps both ends, and a band's
    inner cap was a solid bronze disc showing under the table top)"""
    import bmesh
    o = lathe(name, list(prof) + [prof[0]], seg)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) == seg], context="FACES_ONLY")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(o.data)
    bm.free()
    return o


TOP.append(lathe("top", [(0.0, 2.8), (0.94, 2.8), (1.0, 2.86), (1.0, 3.24), (0.96, 3.3), (0.0, 3.3)], 36))
BAND.append(hollow("band", [(0.97, 2.72), (1.05, 2.72), (1.05, 2.86), (0.97, 2.86)], 36))
PED.append(lathe("ped", [(0.0, 0.0), (1.2, 0.0), (1.2, 0.22), (1.0, 0.3), (1.0, 0.42), (0.62, 0.55), (0.5, 1.0), (0.46, 1.6),
                         (0.55, 2.3), (0.75, 2.6), (0.8, 2.8), (0.0, 2.8)], 20))

# stool
SW.append(lathe("seat", [(0.0, 1.32), (0.8, 1.32), (0.85, 1.38), (0.85, 1.52), (0.8, 1.56), (0.0, 1.56)], 20))
SL.append(lathe("pad", [(0.0, 1.55), (0.74, 1.55), (0.76, 1.6), (0.6, 1.67), (0.0, 1.69)], 20))
for k in range(3):
    a = k * math.tau / 3
    rod(SW, (math.cos(a) * 0.45, 1.34, math.sin(a) * 0.45), (math.cos(a) * 0.72, 0.0, math.sin(a) * 0.72), 0.09, 6)
ring = prim("torus", "ring", (0, 0, 0), R=0.6, r=0.035, seg=20)
ring.location = (0, 0, 0.5)
apply_all(ring)
SI.append(ring)
SI.append(hollow("rim", [(0.84, 1.4), (0.88, 1.4), (0.88, 1.5), (0.84, 1.5)], 20))

PIECES = [join("TableTop", TOP, M_STONE), join("TableBand", BAND, M_BRONZE), join("TablePed", PED, M_PED),
          join("StoolWood", SW, M_WOOD), join("StoolLeather", SL, M_LEATHER), join("StoolIron", SI, M_IRON)]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 3) for d in o.dimensions])

if "--render" in ARGS:
    for o in PIECES[:2]:
        o.scale = (2.4, 2.4, 1)
    for o in PIECES[3:]:
        o.location = (0, -3.8, 0)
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
    scene.render.resolution_x, scene.render.resolution_y = 800, 600
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, -1.5, 1.6))
    co.location = tgt + Vector((0.6, -1, 0.5)).normalized() * 12
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "table.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeTable.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
