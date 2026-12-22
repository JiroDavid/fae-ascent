"""Elderwood living root bridge (2026-12-22): a footbridge grown from tree roots over the Elderwood streams, like the
living root bridges of Meghalaya. Deck strands of twisted root packed side by side and set with flat stepping stones,
a braided root handrail each side tied down by thin tendrils, three thick roots sagging under the deck, and root flares
that dive into both banks, with moss cushions where the roots meet the ground.

Authored in Roblox-local studs through R(): X along the span (the deck walks from x = -15 to 15, banks at about
|x| = 12), Y up (the bank top is y = 0, the deck crests 1.4 above it), Z across (the deck is about 4.8 wide).
In Studio the model is scaled along X to the gap (src/server/Map/ElderDress.luau, rootBridges()).
Pieces: RootBridge_Root, RootBridge_Bark, RootBridge_Stone, RootBridge_Moss.
blender -b --factory-startup --python art/elder_rootbridge.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "elderrootbridge")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "NONE"
KIT = bpy.data.collections.new("rootbridge")
scene.collection.children.link(KIT)
rng = random.Random(1221)

PREVIEW = {
    "Root": (128 / 255, 100 / 255, 74 / 255),
    "Bark": (70 / 255, 52 / 255, 36 / 255),
    "Stone": (150 / 255, 148 / 255, 128 / 255),
    "Moss": (78 / 255, 104 / 255, 52 / 255),
}
MATS = {}
for k, c in PREVIEW.items():
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*[v ** 2.2 for v in c], 1)
    b.inputs["Roughness"].default_value = 0.9
    MATS[k] = m

HALF = 15.0
RISE = 1.4
WIDTH = 2.4


def R(p):
    return Vector((-p[0], p[2], p[1]))


def arch(x):
    return max(RISE * (1 - (x / 13.0) ** 2), -0.6)


class Mod:
    def __init__(self, name):
        self.name = name
        self.geo = {}

    def add(self, mat, verts, faces):
        vs, fs = self.geo.setdefault(mat, ([], []))
        base = len(vs)
        vs.extend(Vector(v) for v in verts)
        fs.extend([[i + base for i in f] for f in faces])

    def tube(self, mat, p0, p1, r, seg=7, r1=None, flat=1.0):
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0).normalized()
        up = Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))
        u = ax.cross(up).normalized()
        w = ax.cross(u).normalized()
        r1 = r if r1 is None else r1
        v = []
        for p, rr in ((p0, r), (p1, r1)):
            for k in range(seg):
                a = k / seg * math.tau
                d = u * math.cos(a) + w * math.sin(a)
                d.y *= flat
                v.append(p + d * rr)
        f = [[k, (k + 1) % seg, seg + (k + 1) % seg, seg + k] for k in range(seg)]
        f.append(list(range(seg - 1, -1, -1)))
        f.append([seg + k for k in range(seg)])
        self.add(mat, v, f)

    def chain(self, mat, pts, r0, r1, seg=7, flat=1.0, radii=None):
        n = len(pts) - 1
        for i in range(n):
            a, b = Vector(pts[i]), Vector(pts[i + 1])
            ra = radii[i] if radii else r0 + (r1 - r0) * i / n
            rb = radii[i + 1] if radii else r0 + (r1 - r0) * (i + 1) / n
            d = (b - a).normalized() * min(0.06, ra * 0.3)
            self.tube(mat, a - (d if i else Vector()), b, ra, seg=seg, r1=rb, flat=flat)

    def slab(self, mat, centre, pts2d, t, yaw=0.0, pitch=0.0):
        """a flat irregular stone or cushion: a convex polygon in x,z, thickness t, turned by yaw then tilted by pitch"""
        rot = Matrix.Rotation(pitch, 3, "Z") @ Matrix.Rotation(yaw, 3, "Y")
        n = len(pts2d)
        v = []
        for dy in (-t / 2, t / 2):
            for a, b in pts2d:
                v.append(Vector(centre) + rot @ Vector((a, dy, b)))
        f = [list(range(n)), [n + k for k in range(n - 1, -1, -1)]]
        f += [[k, n + k, n + (k + 1) % n, (k + 1) % n] for k in range(n)]
        self.add(mat, v, f)

    def build(self):
        out = []
        for mat, (vs, fs) in self.geo.items():
            name = f"{self.name}_{mat}"
            me = bpy.data.meshes.new(name)
            me.from_pydata([R(p) for p in vs], [], fs)
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new(name, me)
            KIT.objects.link(o)
            o.data.materials.append(MATS[mat])
            out.append(o)
        return out


def blob(rx, rz, n=8, jitter=0.18):
    pts = []
    for k in range(n):
        a = k / n * math.tau
        s = 1 + rng.uniform(-jitter, jitter)
        pts.append((math.cos(a) * rx * s, math.sin(a) * rz * s))
    return pts


def rail_y(x):
    ax = abs(x)
    h = 2.7 if ax <= 11.5 else 2.7 * max(0.0, 1 - (ax - 11.5) / 4.0)
    return arch(x) + h


m = Mod("RootBridge")

# deck strands: twisted roots side by side, thicker toward the banks, a little flattened so the walk reads level
NS = 9
for i in range(NS):
    z0 = -WIDTH + 0.15 + i * (2 * WIDTH - 0.3) / (NS - 1)
    ph = rng.uniform(0, math.tau)
    pts, radii = [], []
    for k in range(31):
        x = -HALF - 0.6 + k * (2 * HALF + 1.2) / 30
        pts.append((x, arch(x) - 0.28 + 0.04 * math.sin(x * 1.3 + ph), z0 + 0.12 * math.sin(x * 0.6 + ph)))
        radii.append(0.27 + 0.13 * (abs(x) / HALF) ** 2 + 0.02 * math.sin(x * 2.1 + ph))
    m.chain("Root", pts, 0, 0, seg=7, flat=0.7, radii=radii)

# flat stepping stones down the middle, following the crest of the deck
x = -12.4
side = 1
while x <= 12.5:
    slope = math.atan2(arch(x + 0.3) - arch(x - 0.3), 0.6)
    w = rng.uniform(0.55, 0.75)
    m.slab("Stone", (x, arch(x) + 0.02, side * rng.uniform(0.35, 0.7)), blob(w, w * 0.8, 7, 0.22), 0.26, rng.uniform(0, math.pi), slope)
    side = -side
    x += rng.uniform(1.05, 1.35)

# three thick roots sag under the deck and dive into both banks
for z in (-1.3, 0.0, 1.3):
    ph = rng.uniform(0, math.tau)
    pts, radii = [], []
    for k in range(25):
        x = -18 + k * 36 / 24
        ax = abs(x)
        y = arch(min(ax, 13.0)) - 0.95 - 0.35 * max(0.0, 1 - (x / 13) ** 2)
        if ax > 13:
            y -= (ax - 13) * 0.9
        pts.append((x, y, z + 0.25 * math.sin(x * 0.4 + ph)))
        radii.append(0.42 + 0.22 * (ax / 18) ** 2)
    m.chain("Bark", pts, 0, 0, seg=8, radii=radii)

# handrails: a main rail root each side with a thinner strand braided round it
for s in (-1, 1):
    zr = s * (WIDTH + 0.35)
    pts = [(x, rail_y(x), zr) for x in [(-15.5 + k * 31 / 40) for k in range(41)]]
    m.chain("Root", pts, 0.2, 0.2, seg=6)
    ph = rng.uniform(0, math.tau)
    braid = []
    for k in range(81):
        x = -15.3 + k * 30.6 / 80
        a = x * 2.2 + ph
        braid.append((x, rail_y(x) + 0.2 * math.sin(a), zr + 0.2 * math.cos(a)))
    m.chain("Bark", braid, 0.085, 0.085, seg=5)
    # tendrils tying the rail to the deck edge, bowed a little outward
    x = -11.0 + rng.uniform(-0.2, 0.2)
    while x <= 11.2:
        lean = rng.uniform(-0.7, 0.7)
        top = Vector((x + lean, rail_y(x + lean) - 0.05, zr))
        foot = Vector((x - 0.15, arch(x) - 0.15, s * (WIDTH - 0.2)))
        mid = (top + foot) / 2 + Vector((rng.uniform(-0.25, 0.25), 0, s * rng.uniform(0.1, 0.3)))
        m.chain("Root", [foot, mid, top], rng.uniform(0.09, 0.13), 0.06, seg=5)
        # now and then a second tendril crosses the first on the slant, as grown roots do
        if rng.random() < 0.35 and abs(x) < 10:
            t2 = Vector((x - 1.1, rail_y(x - 1.1) - 0.05, zr))
            f2 = Vector((x + 0.7, arch(x + 0.7) - 0.15, s * (WIDTH - 0.2)))
            m.chain("Root", [f2, (t2 + f2) / 2 + Vector((0, 0, s * 0.22)), t2], 0.08, 0.05, seg=5)
        x += rng.uniform(1.3, 2.0)

# root flares into both banks: they leave the deck ends and spread out and down into the ground
for end in (-1, 1):
    for i in range(7):
        z0 = -WIDTH + i * (2 * WIDTH) / 6
        spread = 1.0 + 0.5 * abs(z0) / WIDTH
        ph = rng.uniform(-0.4, 0.4)
        pts = []
        for k in range(9):
            t = k / 8
            x = end * (12.5 + t * 6.0)
            y = arch(12.5) - 0.2 - t * t * 3.6
            pts.append((x, y, z0 * (1 + t * (spread - 1) * 1.6) + ph * t * 2))
        m.chain("Bark" if i % 2 else "Root", pts, 0.42, 0.14, seg=7)
    # the rails end in roots that plunge into the bank beside the deck
    for s in (-1, 1):
        zr = s * (WIDTH + 0.35)
        pts = [(end * (15.3 + t * 2.2), rail_y(15.3) - t * 2.6, zr + s * t * 0.8) for t in (0.0, 0.35, 0.7, 1.0)]
        m.chain("Root", pts, 0.22, 0.12, seg=6)

# moss where the roots meet the banks and in the hollows of the end flares, a few cushions on the rails
for end in (-1, 1):
    for i in range(6):
        x = end * rng.uniform(13.2, 17.0)
        z = rng.uniform(-3.4, 3.4)
        y = arch(12.5) - 0.2 - ((abs(x) - 12.5) / 6.0) ** 2 * 3.6 + 0.25
        m.slab("Moss", (x, y, z), blob(rng.uniform(0.6, 1.0), rng.uniform(0.45, 0.8), 8, 0.25), 0.3, rng.uniform(0, math.pi),
               -end * 0.35)
for s in (-1, 1):
    for x in (rng.uniform(-9, -5), rng.uniform(-2, 2), rng.uniform(5, 9)):
        m.slab("Moss", (x, rail_y(x) + 0.14, s * (WIDTH + 0.35)), blob(0.55, 0.22, 8, 0.15), 0.14, 0.0,
               math.atan2(rail_y(x + 0.3) - rail_y(x - 0.3), 0.6))

PIECES = m.build()
tri_total = 0
for o in PIECES:
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    tri_total += tris
    print("PIECE", o.name, tris, [round(d, 3) for d in o.dimensions])
print("TRIS", tri_total)

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.62, 0.5, 1)
    bg.inputs["Strength"].default_value = 0.7
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.2
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((0.5, 0.8, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1000, 620
    cam = bpy.data.cameras.new("cam")
    cam.lens = 30
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for nm, eye, tgt in (("side", (6, 4, -30), (0, 0.5, 0)), ("deck", (-16, 5.5, -2), (4, 0.5, 0.5)), ("high", (18, 22, -22), (0, 0, 0))):
        co.location = R(eye)
        co.rotation_euler = (R(tgt) - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, f"rootbridge_{nm}.png")
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    for o in PIECES:
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in PIECES:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PIECES[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ElderRootBridge.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    print("EXPORTED")
