"""Quest boards (2026-12-21) for the Forge landing and the Moonmere landing, replacing the block-part boards.
Each board is a few MeshParts split by surface (timber, stone, iron, roof, paper, glow) so Studio gives each a real
Roblox material and a homeland palette tint; no textures.
Forge: dwarven notice wall on a basalt plinth, iron-banded posts, slate roof on brackets, pinned parchment with ember wax
seals, a hanging iron lantern and an anvil plaque. Moonmere: a kosatsu (public notice board) with a small tiled gable,
upturned eaves, hanging prayer tablets, two paper lanterns and a stone kerb.
1 unit = 1 stud, origin at the centre of the base on the ground, front (notices) facing -Y.
blender -b --factory-startup --python art/quest_boards.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "questboards")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
KIT = bpy.data.collections.new("boards")
scene.collection.children.link(KIT)

PREVIEW = {"Timber": (0.42, 0.3, 0.2), "Stone": (0.25, 0.23, 0.24), "Iron": (0.15, 0.14, 0.14), "Roof": (0.3, 0.3, 0.33),
           "Paper": (0.85, 0.77, 0.6), "Seal": (0.6, 0.18, 0.08), "Glow": (1.0, 0.7, 0.35), "Cord": (0.2, 0.18, 0.2)}
MATS = {}


def material(kind):
    if kind not in MATS:
        m = bpy.data.materials.new(kind)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*PREVIEW[kind], 1)
        if kind == "Glow":
            b.inputs["Emission Color"].default_value = (*PREVIEW[kind], 1)
            b.inputs["Emission Strength"].default_value = 2.0
        MATS[kind] = m
    return MATS[kind]


class Board:
    def __init__(self, name):
        self.name = name
        self.parts = {}

    def put(self, kind, obj):
        self.parts.setdefault(kind, []).append(obj)

    def box(self, kind, size, loc, rot=(0, 0, 0), bevel=0.0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
        o = bpy.context.active_object
        o.scale = size
        if bevel:
            b = o.modifiers.new("b", "BEVEL")
            b.width = bevel
            b.segments = 2
        self._take(o)
        self.put(kind, o)
        return o

    def cyl(self, kind, r, h, loc, rot=(0, 0, 0), seg=12, r2=None):
        if r2 is None:
            bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=h, location=loc, rotation=rot)
        else:
            bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
        o = bpy.context.active_object
        self._take(o)
        self.put(kind, o)
        return o

    def sphere(self, kind, r, loc, scale=(1, 1, 1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r, location=loc)
        o = bpy.context.active_object
        o.scale = scale
        bpy.ops.object.shade_smooth()
        self._take(o)
        self.put(kind, o)
        return o

    def mesh(self, kind, verts, faces, name="m"):
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        o = bpy.data.objects.new(name, me)
        KIT.objects.link(o)
        self.put(kind, o)
        return o

    def _take(self, o):
        for c in o.users_collection:
            c.objects.unlink(o)
        KIT.objects.link(o)

    def finish(self):
        out = []
        for kind, objs in self.parts.items():
            bpy.ops.object.select_all(action="DESELECT")
            for o in objs:
                o.select_set(True)
                bpy.context.view_layer.objects.active = o
                for md in list(o.modifiers):
                    bpy.ops.object.modifier_apply(modifier=md.name)
                o.data.materials.clear()
                o.data.materials.append(material(kind))
            bpy.context.view_layer.objects.active = objs[0]
            bpy.ops.object.join()
            j = bpy.context.active_object
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            j.name = "%s_%s" % (self.name, kind)
            j.data.name = j.name
            out.append(j)
        return out


def gable(b, kind, w, d, ridge_z, eave_z, y0=0.0, upturn=0.0, thick=0.18, segs=8):
    """a roof of two slopes along x, optionally with upturned ends (Kyoto eaves); thickened"""
    verts, faces = [], []
    rows = []
    for side in (-1, 1):
        row = []
        for i in range(segs + 1):
            t = i / segs
            x = -w / 2 + w * t
            lift = upturn * (abs(t * 2 - 1) ** 3)
            for k, (yy, zz) in enumerate(((0.0, ridge_z), (side * d / 2, eave_z + lift))):
                row.append((x, y0 + yy, zz))
        rows.append(row)
    for row in rows:
        base = len(verts)
        verts += row
        for i in range(segs):
            a = base + i * 2
            faces.append([a, a + 2, a + 3, a + 1])
    o = b.mesh(kind, verts, faces, "roof")
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness = thick
    return o


def forge(b):
    r = random.Random(7)
    # basalt plinth of rough blocks
    for i, x in enumerate((-4.2, -2.2, 0.0, 2.2, 4.2)):
        b.box("Stone", (2.1 + r.uniform(-0.1, 0.2), 1.6 + r.uniform(-0.1, 0.15), 1.1 + r.uniform(-0.1, 0.25)), (x, r.uniform(-0.05, 0.05), 0.5), (0, 0, r.uniform(-0.04, 0.04)), 0.12)
    b.box("Stone", (10.6, 1.9, 0.35), (0, 0, 1.15), bevel=0.08)
    # posts with iron bands and capitals
    for x in (-4.6, 4.6):
        b.box("Timber", (0.7, 0.7, 8.0), (x, 0, 5.3), bevel=0.06)
        for z in (2.2, 5.2, 8.2):
            b.box("Iron", (0.8, 0.8, 0.16), (x, 0, z), bevel=0.02)
        b.box("Timber", (1.0, 1.0, 0.35), (x, 0, 9.35), bevel=0.06)
        # diagonal brackets to the roof
        b.box("Timber", (0.3, 0.3, 1.6), (x * 0.86, -0.55, 9.0), (0.6, 0, 0), 0.03)
        b.box("Timber", (0.3, 0.3, 1.6), (x * 0.86, 0.55, 9.0), (-0.6, 0, 0), 0.03)
    # plank board in a frame
    for i in range(7):
        b.box("Timber", (8.5, 0.28, 0.82), (0, 0.05 * (i % 2), 3.0 + i * 0.84), (0, r.uniform(-0.01, 0.01), 0), 0.03)
    for z in (2.55, 8.85):
        b.box("Timber", (9.2, 0.45, 0.35), (0, -0.05, z), bevel=0.05)
    # roof: slate gable on a ridge beam
    b.box("Timber", (11.4, 0.4, 0.4), (0, 0, 10.3))
    gable(b, "Roof", 11.6, 3.6, 10.55, 9.55, thick=0.22)
    # parchments with wax seals, pinned at slight angles, and iron pins
    spots = [(-3.0, 6.9), (-1.0, 7.2), (1.4, 6.8), (3.2, 7.1), (-2.4, 4.6), (0.2, 4.4), (2.6, 4.7), (-3.6, 3.4)]
    for k, (x, z) in enumerate(spots):
        w, h = r.uniform(1.3, 1.7), r.uniform(1.6, 2.1)
        ang = r.uniform(-0.12, 0.12)
        b.box("Paper", (w, 0.05, h), (x, -0.22, z), (0, ang, 0))
        # a curl at the bottom corner
        b.box("Paper", (w * 0.35, 0.05, 0.3), (x + w * 0.25, -0.3, z - h / 2 + 0.1), (0.5, ang, 0))
        b.cyl("Seal", 0.16, 0.06, (x, -0.27, z - h * 0.32), (math.pi / 2, 0, 0), 10)
        b.sphere("Iron", 0.07, (x, -0.26, z + h / 2 - 0.15))
    # anvil plaque on the top rail
    b.box("Iron", (1.2, 0.12, 0.7), (0, -0.32, 8.85), bevel=0.04)
    b.box("Iron", (0.7, 0.14, 0.18), (0, -0.4, 8.95))
    b.box("Iron", (0.3, 0.14, 0.25), (0, -0.4, 8.78))
    # hanging lantern from the right bracket
    b.box("Iron", (0.08, 0.08, 1.0), (5.6, -1.2, 8.7))
    b.box("Iron", (1.3, 0.08, 0.08), (5.0, -1.2, 9.2))
    b.cyl("Iron", 0.36, 0.14, (5.6, -1.2, 8.1))
    b.cyl("Iron", 0.32, 0.36, (5.6, -1.2, 7.15), seg=8, r2=0.08)
    b.cyl("Glow", 0.26, 0.7, (5.6, -1.2, 7.65), seg=8)
    for a in range(4):
        th = a * math.pi / 2 + math.pi / 4
        b.box("Iron", (0.06, 0.06, 0.8), (5.6 + math.cos(th) * 0.3, -1.2 + math.sin(th) * 0.3, 7.65))


def moon(b):
    r = random.Random(11)
    # stone kerb and a low stone base
    b.box("Stone", (9.6, 3.0, 0.4), (0, 0, 0.2), bevel=0.1)
    for x in (-4.0, 4.0):
        b.box("Stone", (1.2, 1.2, 1.0), (x, 0, 0.9), bevel=0.12)
    # posts and nuki (through-beams)
    for x in (-4.0, 4.0):
        b.box("Timber", (0.55, 0.55, 7.6), (x, 0, 5.2), bevel=0.04)
    for z, h in ((2.6, 0.35), (7.9, 0.4), (8.7, 0.32)):
        b.box("Timber", (9.4, 0.4, h), (0, 0, z), bevel=0.04)
    # board of vertical slats
    for i in range(14):
        x = -3.5 + i * 0.54
        b.box("Timber", (0.5, 0.2, 5.0), (x, 0.03 * (i % 2), 5.2), bevel=0.02)
    # roof: small tiled gable with upturned ends and a ridge
    gable(b, "Roof", 10.8, 3.8, 10.2, 9.2, upturn=0.55, thick=0.2, segs=12)
    b.box("Roof", (10.4, 0.42, 0.32), (0, 0, 10.32), bevel=0.06)
    for x in (-5.15, 5.15):
        b.box("Roof", (0.4, 0.5, 0.7), (x, 0, 10.35), bevel=0.08)
    # hanging prayer tablets on cords along the lower beam, and notices on the slats
    for k in range(9):
        x = -3.4 + k * 0.85
        drop = r.uniform(0.5, 0.9)
        b.box("Cord", (0.03, 0.03, drop), (x, -0.25, 2.4 - drop / 2))
        b.mesh("Timber", *tablet(x, -0.25, 2.4 - drop - 0.45, r.uniform(-0.1, 0.1)), name="tab")
    for k, (x, z) in enumerate([(-2.6, 6.6), (-0.8, 6.9), (1.0, 6.5), (2.8, 6.8), (-1.8, 4.3), (0.3, 4.1), (2.2, 4.4)]):
        w, h = r.uniform(1.1, 1.4), r.uniform(1.8, 2.3)
        b.box("Paper", (w, 0.05, h), (x, -0.2, z), (0, r.uniform(-0.05, 0.05), 0))
        b.box("Cord", (w * 0.9, 0.06, 0.08), (x, -0.24, z + h / 2 - 0.2))
    # paper lanterns hanging from the eaves at both ends
    for x in (-4.9, 4.9):
        b.box("Cord", (0.04, 0.04, 0.8), (x, -1.4, 8.85))
        b.sphere("Glow", 0.42, (x, -1.4, 8.05), (1, 1, 1.3))
        b.cyl("Timber", 0.26, 0.12, (x, -1.4, 8.62))
        b.cyl("Timber", 0.26, 0.12, (x, -1.4, 7.48))


def tablet(x, y, z, ang):
    """an ema-style tablet: a pentagon with a pointed top"""
    w, h, t = 0.62, 0.9, 0.08
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 4), (0, h / 2), (-w / 2, h / 4)]
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(ang, 4, "Y")
    verts = [tuple(m @ Vector((px, -t / 2, pz))) for px, pz in pts] + [tuple(m @ Vector((px, t / 2, pz))) for px, pz in pts]
    faces = [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5] for i in range(5)]
    return verts, faces


fb = Board("QBForge")
forge(fb)
FORGE = fb.finish()
mb = Board("QBMoon")
moon(mb)
MOON = mb.finish()
for o in MOON:
    o.location.x += 14
for o in FORGE + MOON:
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
    scene.render.resolution_x, scene.render.resolution_y = 1400, 800
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((7, 0, 5))
    for view, d in (("front", Vector((0.15, -1, 0.15))), ("three", Vector((0.7, -0.8, 0.35)))):
        co.location = tgt + d.normalized() * 26
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "boards_%s.png" % view)
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    for o in MOON:
        o.location.x -= 14
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True)
    import kit_check
    for o in FORGE + MOON:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in FORGE + MOON:
        o.select_set(True)
    bpy.context.view_layer.objects.active = FORGE[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "QuestBoards.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    print("EXPORTED")
