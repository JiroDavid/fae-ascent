"""Elderwood sylvan house kit (2026-12-21): elven living-wood facades for the Elderwood town houses, replacing the
European half-timber look they shared with Aster. Modular bays a street front is composed from in code
(src/server/Map/ElderSylvan.luau), so no two houses are the same.

Look: a mossy fieldstone ground storey with pointed (lancet) arches framed in dark living bark, a jettied upper storey
in vertical boards on curved branch brackets, a steep bell-cast roof of scalloped leaf shingles, gables with a round
leaf-rose window and bargeboards that curl up like young branches, living trunk posts at the corners with roots that
grip the plinth, and the Elder crest (a leaf pierced by a sword) on doors, gables and rose windows.

Modules: ground bays GWin (lancet window), GTwin (two narrow lancets), GDoor (open arch), GShut (plank door), GShop
(counter under a wide arch), GRoot (a living trunk grown into the wall); Brace (carved band and branch brackets between
the storeys); upper bays UWin, UTwin, URose (leaf-rose window), UBalc (lancet door and branch-rail balcony), UTrunk
(the trunk going on up); Roof, Gable, Side, Post. Every module is split by material into <Module>_<Mat> objects and is
coloured in Studio from the Elder palette.

Authored in Roblox-local studs through R(): X along the street, Y up, Z into the house; the street front is z = 0 and
the street is at -Z. A bay is 6 wide (x -3..3). Ground bays are 13.5 tall, upper bays 9, the roof covers a house 24
deep with 2.6 eaves front and back; gable modules are centred in z.
blender -b --factory-startup --python art/elder_sylvan.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "eldersylvan")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "NONE"
KIT = bpy.data.collections.new("eldersylvan")
scene.collection.children.link(KIT)

PREVIEW = {
    "Stone": (0x86 / 255, 0x80 / 255, 0x6e / 255),
    "Wood": (0x96 / 255, 0x6c / 255, 0x3e / 255),
    "Bark": (0x46 / 255, 0x34 / 255, 0x24 / 255),
    "Shingle": (0x4e / 255, 0x5a / 255, 0x36 / 255),
    "Moss": (0x4e / 255, 0x68 / 255, 0x34 / 255),
    "Gold": (0xc4 / 255, 0x9e / 255, 0x52 / 255),
    "Glass": (0xf0 / 255, 0xc8 / 255, 0x80 / 255),
}
MATS = {}
for k, c in PREVIEW.items():
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*[v ** 2.2 for v in c], 1)
    b.inputs["Roughness"].default_value = 0.85
    if k == "Gold":
        b.inputs["Metallic"].default_value = 0.8
    if k == "Glass":
        b.inputs["Emission Color"].default_value = (*[v ** 2.2 for v in c], 1)
        b.inputs["Emission Strength"].default_value = 0.6
    MATS[k] = m


def R(p):
    return Vector((-p[0], p[2], p[1]))


class Mod:
    """one module: geometry collected per material, in Roblox-local coordinates"""

    def __init__(self, name):
        self.name = name
        self.geo = {}

    def add(self, mat, verts, faces):
        vs, fs = self.geo.setdefault(mat, ([], []))
        base = len(vs)
        vs.extend(Vector(v) for v in verts)
        fs.extend([[i + base for i in f] for f in faces])

    def hexa(self, mat, v):
        """8 corners: front face 0-3 (z0) then back face 4-7, each counter-clockwise seen from -z"""
        f = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 4, 7, 3]]
        self.add(mat, v, f)

    def box(self, mat, lo, hi, tf=None):
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        if x1 - x0 < 1e-3 or y1 - y0 < 1e-3 or z1 - z0 < 1e-3:
            return
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        if tf:
            v = [tf(Vector(p)) for p in v]
        self.hexa(mat, [Vector(p) for p in v])

    def tube(self, mat, p0, p1, r, seg=8, r1=None):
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
                v.append(p + (u * math.cos(a) + w * math.sin(a)) * rr)
        f = [[k, (k + 1) % seg, seg + (k + 1) % seg, seg + k] for k in range(seg)]
        f.append(list(range(seg - 1, -1, -1)))
        f.append([seg + k for k in range(seg)])
        self.add(mat, v, f)

    def chain(self, mat, pts, r0, r1, seg=6):
        """a bent branch: tubes along a polyline, tapering from r0 to r1, joints overlapped by a hair"""
        n = len(pts) - 1
        for i in range(n):
            a, b = Vector(pts[i]), Vector(pts[i + 1])
            ra = r0 + (r1 - r0) * i / n
            rb = r0 + (r1 - r0) * (i + 1) / n
            d = (b - a).normalized() * min(0.06, ra * 0.3)
            self.tube(mat, a - (d if i else Vector()), b, ra, seg=seg, r1=rb)

    def prism(self, mat, pts2d, z0, z1, plane="xy"):
        """an extruded convex polygon: pts in x,y extruded along z (plane xy) or in z,y extruded along x (plane zy)"""
        n = len(pts2d)
        v = []
        for d in (z0, z1):
            for a, b in pts2d:
                v.append(Vector((a, b, d)) if plane == "xy" else Vector((d, b, a)))
        f = [list(range(n - 1, -1, -1)), [n + k for k in range(n)]]
        f += [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
        if plane == "zy":
            f = [list(reversed(x)) for x in f]
        self.add(mat, v, f)

    def band(self, mat, outer, inner, z0, z1):
        """a curved band between two matching polylines in the xy plane, one small solid per segment"""
        for i in range(len(outer) - 1):
            q = [outer[i], outer[i + 1], inner[i + 1], inner[i]]
            self.prism(mat, q, z0, z1)

    def under(self, mat, curve, ytop, z0, z1):
        """fills from a rising or falling curve up to ytop (wall over an arch), one vertical strip per segment"""
        for i in range(len(curve) - 1):
            (xa, ya), (xb, yb) = curve[i], curve[i + 1]
            if abs(xb - xa) < 1e-4:
                continue
            if xb < xa:
                (xa, ya), (xb, yb) = (xb, yb), (xa, ya)
            self.prism(mat, [(xa, ya), (xb, yb), (xb, ytop), (xa, ytop)], z0, z1)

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


# --- shapes ----------------------------------------------------------------------------------------------------------

def lancet(cx, w, ys, n=8, grow=0.0):
    """an equilateral pointed arch: points from the left springer over the apex to the right springer"""
    r = w + grow
    h = w / 2
    left, right = [], []
    a_end = math.acos((h) / r) if r > 0 else 0
    # left arc: centre at (cx + h, ys), from angle pi (x = cx - h - grow) to the apex
    a0 = math.pi
    a1 = math.pi - a_end
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        left.append((cx + h + math.cos(a) * r, ys + math.sin(a) * r))
    for i in range(n + 1):
        a = a_end * (1 - i / n)
        right.append((cx - h + math.cos(a) * r, ys + math.sin(a) * r))
    return left + right[1:]


def apex_y(w, ys):
    return ys + math.sqrt(w * w - (w / 2) ** 2)


def leaf_pts(cx, cy, length, width, n=10, tilt=0.0):
    """a pointed leaf outline (vesica) along local y"""
    pts = []
    for i in range(n + 1):
        t = i / n
        y = -length / 2 + length * t
        x = math.sin(t * math.pi) * width / 2
        pts.append((x, y))
    for i in range(n - 1, 0, -1):
        t = i / n
        y = -length / 2 + length * t
        x = -math.sin(t * math.pi) * width / 2
        pts.append((x, y))
    c, s = math.cos(tilt), math.sin(tilt)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def crest(m, cx, cy, z, s=1.0, mat="Gold"):
    """the Elder crest in the xy plane facing the street (-Z): a leaf pierced by a sword, point down"""
    pts = leaf_pts(cx, cy, 1.9 * s, 1.05 * s, n=10)
    # the leaf as two halves either side of the blade (each half is convex)
    right = sorted([p for p in pts if p[0] > cx + 1e-6], key=lambda p: p[1])
    m.prism(mat, [(cx, cy - 0.95 * s)] + right + [(cx, cy + 0.95 * s)], z - 0.1, z)
    left = sorted([p for p in pts if p[0] < cx - 1e-6], key=lambda p: -p[1])
    m.prism(mat, [(cx, cy + 0.95 * s)] + left + [(cx, cy - 0.95 * s)], z - 0.1, z)
    # leaf veins read as the blade itself; the sword stands proud of the leaf
    m.box(mat, (cx - 0.08 * s, cy - 1.25 * s, z - 0.22), (cx + 0.08 * s, cy + 0.7 * s, z - 0.08))
    m.prism(mat, [(cx - 0.08 * s, cy - 1.25 * s), (cx, cy - 1.5 * s), (cx + 0.08 * s, cy - 1.25 * s)], z - 0.22, z - 0.08)
    m.box(mat, (cx - 0.48 * s, cy + 0.62 * s, z - 0.26), (cx + 0.48 * s, cy + 0.76 * s, z - 0.06))
    m.box(mat, (cx - 0.07 * s, cy + 0.76 * s, z - 0.22), (cx + 0.07 * s, cy + 1.1 * s, z - 0.08))
    m.tube(mat, (cx, cy + 1.17 * s, z - 0.24), (cx, cy + 1.17 * s, z - 0.06), 0.11 * s, seg=8)


G, U = 13.5, 9.0
BAY = 6.0
WALL_T = 0.9  # wall thickness, z 0..WALL_T


def stone_wall(m, x0, x1, y0, y1, z0=0.0, z1=WALL_T, quoin=True):
    m.box("Stone", (x0, y0, z0), (x1, y1, z1))
    if quoin:
        # dressed corner stones at the bay edges, alternating long and short, standing a hair proud
        y, k = y0 + 0.9, 0
        while y < y1 - 0.4:
            hgt = min(0.9, y1 - y)
            for sx, xe in ((1, x0), (-1, x1)):
                ln = 1.0 if k % 2 == 0 else 0.6
                xa, xb = (xe, xe + ln) if sx > 0 else (xe - ln, xe)
                m.box("Stone", (xa, y + 0.04, z0 - 0.12), (xb, y + hgt - 0.04, z0 + 0.1))
            y += hgt
            k += 1


def plinth_course(m, x0, x1):
    """the plinth course every ground bay stands on, with a moss lip"""
    m.box("Stone", (x0, 0, -0.3), (x1, 0.9, WALL_T))
    m.box("Moss", (x0, 0.9, -0.28), (x1, 1.02, 0.1))


def arch_wall(m, cx, w, ys, ytop, y0, x0=-3.0, x1=3.0, z0=0.0, z1=WALL_T, mat="Stone"):
    """a wall from y0 to ytop with a lancet opening of width w springing at ys (opening bottom at y0)"""
    hw = w / 2
    m.box(mat, (x0, y0, z0), (cx - hw, ytop, z1))
    m.box(mat, (cx + hw, y0, z0), (x1, ytop, z1))
    curve = lancet(cx, w, ys, n=8)
    m.under(mat, curve, ytop, z0, z1)


def arch_frame(m, cx, w, ys, y0, t=0.42, z0=-0.22, z1=0.55, roots=False, crest_s=0.0):
    """dark living-wood frame round a lancet: jambs, arch band and a sill; roots at the jambs' feet"""
    hw = w / 2
    for sx in (-1, 1):
        xi = cx + sx * hw
        xo = cx + sx * (hw + t)
        m.box("Bark", (min(xi, xo), y0, z0), (max(xi, xo), ys, z1))
    inner = lancet(cx, w, ys, n=8)
    o2 = []
    for i, (x, y) in enumerate(inner):
        # offset each inner point outward from the arch's interior by t (approximate normal: away from the opening axis and up)
        if i == len(inner) // 2:
            o2.append((x, y + t * 1.15))
            continue
        side = -1 if i < len(inner) // 2 else 1
        cxa = cx + (hw if side < 0 else -hw)
        dx, dy = x - cxa, y - ys
        ln = math.hypot(dx, dy) or 1
        o2.append((x + dx / ln * t, y + dy / ln * t))
    m.band("Bark", o2, inner, z0, z1)
    if roots:
        for sx in (-1, 1):
            xb = cx + sx * (hw + t / 2)
            for k, (dx, dz) in enumerate(((sx * 0.9, -0.9), (sx * 0.2, -1.3), (sx * 1.3, -0.1))):
                m.chain("Bark", [(xb, y0 + 1.6 - k * 0.2, -0.05), (xb + dx * 0.5, y0 + 0.7, dz * 0.6), (xb + dx, y0 + 0.05, dz)], 0.3, 0.1, seg=6)
    if crest_s > 0:
        crest(m, cx, apex_y(w, ys) + t + 0.05, z0 - 0.02, s=crest_s)


def glass_arch(m, cx, w, ys, y0, z=0.55):
    pts = [(cx - w / 2, y0)] + lancet(cx, w, ys, n=8) + [(cx + w / 2, y0)]
    # convex: springers, arch and the sill corners
    m.prism("Glass", pts, z, z + 0.12)


def mullion(m, cx, y0, y1, z=0.42):
    m.box("Bark", (cx - 0.1, y0, z), (cx + 0.1, y1, z + 0.12))


# --- ground bays ---------------------------------------------------------------------------------------------------

def ground_shell(m, cx, w, ys, y0):
    plinth_course(m, -3.0, 3.0)
    arch_wall(m, cx, w, ys, G, max(1.02, y0) if y0 > 1.0 else 1.02)
    if y0 > 1.02:
        m.box("Stone", (cx - w / 2, 1.02, 0.0), (cx + w / 2, y0, WALL_T))
    # a carved timber string course at the top of the ground storey
    m.box("Bark", (-3.0, G - 0.55, -0.18), (3.0, G, WALL_T))


def g_win():
    m = Mod("GWin")
    w, y0, ys = 3.0, 3.4, 7.8
    ground_shell(m, 0, w, ys, y0)
    arch_frame(m, 0, w, ys, y0)
    glass_arch(m, 0, w, ys, y0)
    mullion(m, 0, y0, apex_y(w, ys))
    m.box("Bark", (-w / 2, 6.1, 0.42), (w / 2, 6.28, 0.54))
    # stone sill with a moss lip
    m.box("Stone", (-w / 2 - 0.6, y0 - 0.35, -0.5), (w / 2 + 0.6, y0, WALL_T))
    m.box("Moss", (-w / 2 - 0.55, y0, -0.48), (w / 2 + 0.55, y0 + 0.1, -0.1))
    return m


def g_twin():
    m = Mod("GTwin")
    plinth_course(m, -3.0, 3.0)
    w, y0, ys = 1.6, 3.6, 8.4
    # wall with two openings: piers outside and between, arches over each
    m.box("Stone", (-3.0, 1.02, 0), (3.0, y0, WALL_T))
    m.box("Stone", (-3.0, y0, 0), (-1.35 - w / 2, G, WALL_T))
    m.box("Stone", (1.35 + w / 2, y0, 0), (3.0, G, WALL_T))
    m.box("Stone", (-1.35 + w / 2, y0, 0), (1.35 - w / 2, G, WALL_T))
    for cx in (-1.35, 1.35):
        m.under("Stone", lancet(cx, w, ys, n=6), G, 0, WALL_T)
        arch_frame(m, cx, w, ys, y0, t=0.3)
        glass_arch(m, cx, w, ys, y0)
    m.box("Bark", (-3.0, G - 0.55, -0.18), (3.0, G, WALL_T))
    m.box("Stone", (-2.6, y0 - 0.35, -0.5), (2.6, y0, WALL_T))
    m.box("Moss", (-2.55, y0, -0.48), (2.55, y0 + 0.1, -0.1))
    # a small carved leaf over the pier between the arches
    m.prism("Gold", leaf_pts(0, apex_y(w, ys) + 0.9, 1.2, 0.6), -0.1, 0.0)
    return m


DOOR_W, DOOR_YS = 5.0, 8.2


def door_shell(m):
    plinth_course(m, -3.0, -DOOR_W / 2 - 0.42)
    plinth_course(m, DOOR_W / 2 + 0.42, 3.0)
    arch_wall(m, 0, DOOR_W, DOOR_YS, G, 0.0)
    m.box("Bark", (-3.0, G - 0.55, -0.18), (3.0, G, WALL_T))
    arch_frame(m, 0, DOOR_W, DOOR_YS, 0.0, t=0.42, roots=True)
    # a worn stone threshold
    m.box("Stone", (-DOOR_W / 2, -0.02, -0.5), (DOOR_W / 2, 0.14, WALL_T))
    # the crest on a small corbel above the apex
    crest(m, 0, G - 1.25, -0.25, s=0.5)


def g_door():
    m = Mod("GDoor")
    door_shell(m)
    return m


def g_shut():
    m = Mod("GShut")
    door_shell(m)
    pts = [(-DOOR_W / 2, 0.14)] + lancet(0, DOOR_W, DOOR_YS, n=8) + [(DOOR_W / 2, 0.14)]
    m.prism("Wood", pts, 0.45, 0.7)
    # vertical door boards read through grooves; strap hinges with leaf ends and a ring pull in gold
    x = -DOOR_W / 2 + 0.62
    while x < DOOR_W / 2 - 0.3:
        top = min(apex_y(DOOR_W, DOOR_YS) - 0.3, DOOR_YS + math.sqrt(max(0.0, DOOR_W ** 2 - (abs(x) + DOOR_W / 2) ** 2)) - 0.25)
        m.box("Bark", (x - 0.04, 0.2, 0.38), (x + 0.04, top, 0.46))
        x += 0.62
    for y in (1.8, 6.4):
        m.box("Gold", (-DOOR_W / 2 + 0.2, y, 0.32), (-0.3, y + 0.22, 0.45))
        m.prism("Gold", leaf_pts(-0.15, y + 0.11, 0.7, 0.4, n=6, tilt=-math.pi / 2), 0.32, 0.45)
    m.tube("Gold", (1.3, 4.3, 0.34), (1.3, 4.3, 0.45), 0.34, seg=10)
    return m


def g_shop():
    m = Mod("GShop")
    w, y0, ys = 5.0, 3.3, 8.2
    plinth_course(m, -3.0, 3.0)
    m.box("Stone", (-3.0, 1.02, 0.0), (3.0, y0 - 0.4, WALL_T))
    arch_wall(m, 0, w, ys, G, y0 - 0.4)
    m.box("Bark", (-3.0, G - 0.55, -0.18), (3.0, G, WALL_T))
    arch_frame(m, 0, w, ys, y0 - 0.4, t=0.42)
    # the counter: a thick slab on two branch brackets, overhanging the street
    m.box("Wood", (-w / 2 - 0.2, y0 - 0.4, -1.5), (w / 2 + 0.2, y0, WALL_T))
    m.box("Bark", (-w / 2 - 0.2, y0 - 0.55, -1.55), (w / 2 + 0.2, y0 - 0.4, -1.2))
    for sx in (-1, 1):
        m.chain("Bark", [(sx * 1.6, 1.0, 0.05), (sx * 1.7, 2.0, -0.55), (sx * 1.6, y0 - 0.45, -1.2)], 0.2, 0.14, seg=6)
    # shutters swung up as a canopy, on chains
    m.box("Wood", (-w / 2, ys + 0.4, -2.2), (w / 2, ys + 0.62, -0.1), tf=lambda p: Vector((p.x, p.y + (-p.z) * 0.32, p.z)))
    for sx in (-1, 1):
        m.tube("Gold", (sx * (w / 2 - 0.2), ys + 1.3, -2.1), (sx * (w / 2 - 0.2), ys + 3.2, 0.2), 0.05, seg=6)
    # hanging herb bundles under the canopy
    for x in (-1.6, -0.5, 0.6, 1.7):
        m.tube("Bark", (x, ys + 0.9, -1.2), (x, ys + 0.2, -1.2), 0.03, seg=5)
        m.tube("Moss", (x, ys + 0.25, -1.2), (x, ys - 0.75, -1.2), 0.22, seg=6, r1=0.07)
    return m


def trunk_ring(cx, cz, r, y, wob, k):
    return [(cx + math.cos(a) * r * (1 + wob * math.sin(3 * a + k)), y, cz + math.sin(a) * r * (1 + wob * math.cos(2 * a + k)))
            for a in [i / 10 * math.tau for i in range(10)]]


def trunk(m, cx, cz, y0, y1, r0, r1, rings=5, seed=0.0):
    """a lumpy living trunk as stacked rings"""
    rs = []
    for i in range(rings + 1):
        t = i / rings
        rs.append(trunk_ring(cx, cz, r0 + (r1 - r0) * t, y0 + (y1 - y0) * t, 0.06, seed + i * 1.3))
    v, f = [], []
    for ring in rs:
        v += ring
    n = 10
    for i in range(rings):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            f.append([a, b, b + n, a + n])
    f.append(list(range(n - 1, -1, -1)))
    f.append([rings * n + k for k in range(n)])
    m.add("Bark", v, f)


def g_root():
    m = Mod("GRoot")
    plinth_course(m, -3.0, 3.0)
    # the wall behind the trunk
    m.box("Stone", (-3.0, 1.02, 0.3), (3.0, G - 0.55, WALL_T))
    m.box("Bark", (-3.0, G - 0.55, -0.18), (3.0, G, WALL_T))
    trunk(m, 0, 0.6, 0.0, G, 2.5, 2.1, rings=6, seed=0.4)
    for k, (dx, dz) in enumerate(((-2.8, -1.3), (-1.0, -2.2), (1.2, -2.0), (2.9, -1.1))):
        m.chain("Bark", [(dx * 0.55, 2.2, 0.0), (dx * 0.85, 0.9, dz * 0.7), (dx, 0.05, dz)], 0.55, 0.18, seg=7)
    # a round window grown into the trunk, with a gold leaf ring
    cy = 7.2
    disc = [(math.cos(a / 16 * math.tau) * 0.95, cy + math.sin(a / 16 * math.tau) * 0.95) for a in range(16)]
    m.prism("Glass", disc, -1.88, -1.76)
    ring_o = [(math.cos(a / 16 * math.tau) * 1.25, cy + math.sin(a / 16 * math.tau) * 1.25) for a in range(17)]
    ring_i = [(math.cos(a / 16 * math.tau) * 0.95, cy + math.sin(a / 16 * math.tau) * 0.95) for a in range(17)]
    m.band("Gold", ring_o, ring_i, -1.98, -1.8)
    # moss in the crook of the roots
    m.box("Moss", (-1.8, 0.9, -1.6), (1.8, 1.1, -0.2))
    return m


# --- between the storeys -------------------------------------------------------------------------------------------

JETTY = 0.7


def brace():
    """the carved band the jettied upper storey rests on, with two curved branch brackets per bay; y 0 at G"""
    m = Mod("Brace")
    m.box("Wood", (-3.0, -0.2, -JETTY - 0.2), (3.0, 0.7, WALL_T))
    m.box("Bark", (-3.0, 0.7, -JETTY - 0.3), (3.0, 0.95, WALL_T))
    # a row of carved leaves along the band's face
    x = -2.55
    while x < 2.6:
        m.prism("Wood", leaf_pts(x, 0.25, 0.8, 0.42, n=6, tilt=math.pi / 2), -JETTY - 0.32, -JETTY - 0.2)
        x += 0.85
    for sx in (-1, 1):
        x = sx * 2.4
        m.box("Stone", (x - 0.42, -3.15, -0.42), (x + 0.42, -2.55, 0.05))
        m.chain("Bark", [(x, -2.6, -0.15), (x, -1.6, -0.3), (x, -0.7, -0.6), (x, -0.15, -JETTY - 0.05)], 0.26, 0.17, seg=6)
        m.tube("Bark", (x, -0.15, -JETTY - 0.05), (x + sx * 0.25, 0.1, -JETTY - 0.45), 0.13, seg=6, r1=0.06)
    m.box("Moss", (-3.0, 0.95, -JETTY - 0.28), (3.0, 1.05, -JETTY + 0.1))
    return m


# --- upper bays (z offset -JETTY is applied by the composer) ---------------------------------------------------------

def boards(m, x0, x1, y0, y1, holes=()):
    """vertical boards with battens, broken round the openings given as (xa, xb, ya, yb)"""
    x, k = x0, 0
    while x < x1 - 0.01:
        bw = min(0.55, x1 - x)
        lo, hi = x + 0.015, x + bw - 0.015
        dz = 0.04 if k % 2 else 0.0
        spans = [(y0, y1)]
        for (xa, xb, ya, yb) in holes:
            if hi > xa and lo < xb:
                nxt = []
                for (a, b) in spans:
                    if yb <= a or ya >= b:
                        nxt.append((a, b))
                    else:
                        if ya > a:
                            nxt.append((a, ya))
                        if yb < b:
                            nxt.append((yb, b))
                spans = nxt
        for a, b in spans:
            m.box("Wood", (lo, a, dz), (hi, b, WALL_T))
        x += bw
        k += 1


def upper_frame(m):
    m.box("Bark", (-3.0, 0, -0.12), (3.0, 0.45, WALL_T))
    m.box("Bark", (-3.0, U - 0.5, -0.12), (3.0, U, WALL_T))


def u_win():
    m = Mod("UWin")
    upper_frame(m)
    w, y0, ys = 2.6, 2.0, 5.2
    ap = apex_y(w, ys)
    boards(m, -3.0, 3.0, 0.45, U - 0.5, holes=[(-w / 2 - 0.42, w / 2 + 0.42, y0 - 0.3, ap + 0.55)])
    # wall over and around the arch: boards cut to the curve as short pieces
    m.under("Wood", lancet(0, w, ys, n=8, grow=0.0), ap + 0.55, 0.0, WALL_T)
    m.box("Wood", (-w / 2 - 0.42, y0 - 0.3, 0), (-w / 2, ys, WALL_T))
    m.box("Wood", (w / 2, y0 - 0.3, 0), (w / 2 + 0.42, ys, WALL_T))
    arch_frame(m, 0, w, ys, y0, t=0.34)
    glass_arch(m, 0, w, ys, y0)
    mullion(m, 0, y0, ap)
    m.box("Bark", (-w / 2 - 0.5, y0 - 0.3, -0.45), (w / 2 + 0.5, y0, WALL_T))
    m.box("Moss", (-w / 2 - 0.45, y0, -0.42), (w / 2 + 0.45, y0 + 0.1, -0.05))
    return m


def u_twin():
    m = Mod("UTwin")
    upper_frame(m)
    w, y0, ys = 1.4, 2.2, 5.6
    ap = apex_y(w, ys)
    holes = [(cx - w / 2 - 0.3, cx + w / 2 + 0.3, y0 - 0.25, ap + 0.4) for cx in (-1.2, 1.2)]
    boards(m, -3.0, 3.0, 0.45, U - 0.5, holes=holes)
    for cx in (-1.2, 1.2):
        m.under("Wood", lancet(cx, w, ys, n=6), ap + 0.4, 0.0, WALL_T)
        m.box("Wood", (cx - w / 2 - 0.3, y0 - 0.25, 0), (cx - w / 2, ys, WALL_T))
        m.box("Wood", (cx + w / 2, y0 - 0.25, 0), (cx + w / 2 + 0.3, ys, WALL_T))
        arch_frame(m, cx, w, ys, y0, t=0.28)
        glass_arch(m, cx, w, ys, y0)
    m.box("Bark", (-2.4, y0 - 0.25, -0.4), (2.4, y0, WALL_T))
    m.prism("Gold", leaf_pts(0, ap - 0.6, 1.3, 0.62), -0.08, 0.02)
    return m


def rose(m, cx, cy, r, z, crest_s=0.85):
    """a round leaf-rose window: glass disc, bark ring, six leaf petals as tracery and the crest at the hub"""
    n = 20
    disc = [(cx + math.cos(a / n * math.tau) * r, cy + math.sin(a / n * math.tau) * r) for a in range(n)]
    m.prism("Glass", disc, z + 0.45, z + 0.57)
    ro = [(cx + math.cos(a / n * math.tau) * (r + 0.38), cy + math.sin(a / n * math.tau) * (r + 0.38)) for a in range(n + 1)]
    ri = [(cx + math.cos(a / n * math.tau) * r, cy + math.sin(a / n * math.tau) * r) for a in range(n + 1)]
    m.band("Bark", ro, ri, z - 0.18, z + 0.6)
    for k in range(6):
        a = k / 6 * math.tau + math.pi / 6
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        m.prism("Bark", leaf_pts(px, py, r * 0.8, r * 0.32, n=6, tilt=a - math.pi / 2), z + 0.2, z + 0.42)
    crest(m, cx, cy, z + 0.12, s=crest_s)


def u_rose():
    m = Mod("URose")
    upper_frame(m)
    cy, r = 4.6, 1.75
    boards(m, -3.0, 3.0, 0.45, U - 0.5, holes=[(-r - 0.4, r + 0.4, cy - r - 0.4, cy + r + 0.4)])
    # boards round the disc: short strips filling the square hole down to the ring
    n = 12
    for i in range(n):
        x0 = -r - 0.4 + (2 * r + 0.8) * i / n
        x1 = -r - 0.4 + (2 * r + 0.8) * (i + 1) / n
        xm = abs((x0 + x1) / 2)
        hh = math.sqrt(max(0.0, (r + 0.2) ** 2 - min(xm, r + 0.2) ** 2))
        m.box("Wood", (x0 + 0.01, cy - r - 0.4, 0.0), (x1 - 0.01, cy - hh, WALL_T))
        m.box("Wood", (x0 + 0.01, cy + hh, 0.0), (x1 - 0.01, cy + r + 0.4, WALL_T))
    rose(m, 0, cy, r, 0.0, crest_s=0.85)
    return m


def u_balc():
    m = Mod("UBalc")
    upper_frame(m)
    w, y0, ys = 2.8, 0.45, 5.0
    ap = apex_y(w, ys)
    boards(m, -3.0, 3.0, 0.45, U - 0.5, holes=[(-w / 2 - 0.42, w / 2 + 0.42, y0, ap + 0.55)])
    m.under("Wood", lancet(0, w, ys, n=8), ap + 0.55, 0.0, WALL_T)
    m.box("Wood", (-w / 2 - 0.42, y0, 0), (-w / 2, ys, WALL_T))
    m.box("Wood", (w / 2, y0, 0), (w / 2 + 0.42, ys, WALL_T))
    arch_frame(m, 0, w, ys, y0, t=0.34)
    glass_arch(m, 0, w, ys, y0)
    mullion(m, 0, y0, ap)
    # the balcony: a plank deck on branch brackets and a rail of bent living branches
    m.box("Wood", (-2.8, 0.25, -1.9), (2.8, 0.5, 0.0))
    for sx in (-1, 1):
        m.chain("Bark", [(sx * 2.3, -1.9, 0.1), (sx * 2.35, -0.9, -0.6), (sx * 2.3, 0.2, -1.7)], 0.2, 0.13, seg=6)
    rail = []
    for i in range(13):
        t = i / 12
        rail.append((-2.7 + 5.4 * t, 2.0 + 0.18 * math.sin(t * math.pi * 3), -1.8 + 0.12 * math.sin(t * math.pi)))
    m.chain("Bark", rail, 0.1, 0.1, seg=6)
    for i in range(7):
        x = -2.6 + i * (5.2 / 6)
        m.chain("Bark", [(x, 0.5, -1.75), (x + 0.15 * math.sin(i * 1.7), 1.3, -1.82), (x, 2.05, -1.78)], 0.08, 0.06, seg=5)
    m.box("Bark", (-2.75, 0.5, -1.85), (-2.55, 2.1, -1.65))
    m.box("Bark", (2.55, 0.5, -1.85), (2.75, 2.1, -1.65))
    # moss trailing over the deck edge
    m.box("Moss", (-2.6, 0.12, -1.95), (2.6, 0.28, -1.75))
    return m


def u_trunk():
    m = Mod("UTrunk")
    upper_frame(m)
    m.box("Wood", (-3.0, 0.45, 0.3), (3.0, U - 0.5, WALL_T))
    trunk(m, 0, 0.6 + JETTY, -0.2, U - 0.6, 2.1, 1.75, rings=5, seed=2.1)
    # a branch stub reaching out under the roof, with a small leaf crown of moss
    m.chain("Bark", [(0.6, 6.5, -1.2 + JETTY), (1.6, 7.6, -2.1 + JETTY), (2.4, 8.2, -2.4 + JETTY)], 0.45, 0.2, seg=7)
    m.box("Moss", (1.7, 8.1, -2.9 + JETTY), (3.0, 8.6, -1.8 + JETTY))
    # a slot window high in the trunk
    m.prism("Glass", leaf_pts(-0.4, 4.6, 2.2, 0.8), -1.43 + JETTY, -1.33 + JETTY)
    return m


# --- roof ------------------------------------------------------------------------------------------------------------

DEPTH, EAVE, PITCH, KICK = 24.0, 2.6, 0.85, 0.42


def roof_y(z):
    """roof height over the wall top at depth z (street slope); a steep main pitch that bells out to a low kick at the eave"""
    half = DEPTH / 2
    if z >= 0:
        return z * PITCH
    return z * KICK


def slope_pts(side):
    """the roof line as (z, y) from the eave to the ridge for the street slope (side -1) or the back slope (side 1)"""
    half = DEPTH / 2
    pts = []
    steps = 16
    for i in range(steps + 1):
        z = -EAVE + (half + EAVE) * i / steps
        pts.append((z, roof_y(z)))
    if side > 0:
        pts = [(DEPTH - z, y) for z, y in pts]
    return pts


def cushion(m, base, along, across, normal, rx, ry, h, rng, n=9):
    """a soft moss cushion: an irregular low dome sitting on a surface. base is its centre on the surface, along and
    across the surface directions, normal out of it; rx, ry its half extents, h its height"""
    ring0, ring1 = [], []
    for k in range(n):
        a = k / n * math.tau
        j = 0.78 + rng.random() * 0.34
        u, v = math.cos(a) * rx * j, math.sin(a) * ry * j
        ring0.append(base + across * u + along * v - normal * 0.05)
        ring1.append(base + across * u * 0.62 + along * v * 0.62 + normal * h * (0.62 + rng.random() * 0.2))
    apex = base + normal * h + across * (rng.random() - 0.5) * rx * 0.3
    v = ring0 + ring1 + [apex]
    f = [list(range(n - 1, -1, -1))]
    f += [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
    f += [[n + k, n + (k + 1) % n, 2 * n] for k in range(n)]
    m.add("Moss", v, f)


def leaf3d(m, mat, origin, mtx, length, width, t=0.1):
    """one flat leaf (a vesica outline along local y, t thick) turned by mtx and set at origin"""
    pts = leaf_pts(0.0, length / 2, length, width, n=6)
    n = len(pts)
    v = [origin + mtx @ Vector((x, y, d)) for d in (-t / 2, t / 2) for x, y in pts]
    f = [list(range(n - 1, -1, -1)), [n + k for k in range(n)]]
    f += [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
    m.add(mat, v, f)


def roof(name="Roof", seed=1, ridge="moss"):
    """one roof bay. Variants differ in the moss, the set of the leaf tabs and the ridge (moss, leaf tufts or sprigs),
    so a row of bays never repeats"""
    import random
    rng = random.Random(seed)
    m = Mod(name)
    half = DEPTH / 2
    for side in (-1, 1):
        pts = slope_pts(side)
        # deck: a thick board following the bell-cast profile, one slab per segment
        for i in range(len(pts) - 1):
            (za, ya), (zb, yb) = pts[i], pts[i + 1]
            m.hexa("Bark", [Vector((-3.0, ya - 0.45, za)), Vector((3.0, ya - 0.45, za)), Vector((3.0, ya - 0.05, za)), Vector((-3.0, ya - 0.05, za)),
                            Vector((-3.0, yb - 0.45, zb)), Vector((3.0, yb - 0.45, zb)), Vector((3.0, yb - 0.05, zb)), Vector((-3.0, yb - 0.05, zb))])
        # shingle courses from the eave up: a sheet per course and a row of rounded leaf tabs on its lower edge
        seglen = []
        total = 0.0
        for i in range(len(pts) - 1):
            l = math.dist(pts[i], pts[i + 1])
            seglen.append(l)
            total += l

        def at(s):
            for i, l in enumerate(seglen):
                if s <= l or i == len(seglen) - 1:
                    t = min(1.0, s / l)
                    (za, ya), (zb, yb) = pts[i], pts[i + 1]
                    return za + (zb - za) * t, ya + (yb - ya) * t, (zb - za) / l, (yb - ya) / l
                s -= l

        course = 1.35
        s, row = 0.0, 0
        while s < total - 0.5:
            z0, y0, dz, dy = at(s)
            z1, y1, _, _ = at(min(total, s + course + 0.25))
            # sheet: from this course's lower edge up past the next course's edge, lifted a little per course
            # the butt edge stands thick and the sheet thins toward the next course, so the courses read as steps
            lift = 0.26
            m.hexa("Shingle", [Vector((-3.0, y0 - 0.02, z0)), Vector((3.0, y0 - 0.02, z0)), Vector((3.0, y0 + 0.16 + lift, z0)), Vector((-3.0, y0 + 0.16 + lift, z0)),
                               Vector((-3.0, y1 - 0.02, z1)), Vector((3.0, y1 - 0.02, z1)), Vector((3.0, y1 + 0.16, z1)), Vector((-3.0, y1 + 0.16, z1))])
            # leaf tabs: half-ellipses hanging off the lower edge, staggered per course
            nt = 4
            off = (row % 2) * 0.75
            for k in range(nt + 1):
                cx = -3.0 + off + k * 1.5
                if cx - 0.72 < -3.0 or cx + 0.72 > 3.0:
                    continue
                v = []
                ring = []
                # each tab a little shorter or longer, a few lifted: hand-split leaf shingles, not stamped ones
                reach = 0.75 * (0.78 + rng.random() * 0.36)
                tw = 0.72 * (0.9 + rng.random() * 0.1)
                rise = 0.4 + (0.07 if rng.random() < 0.18 else 0.0)
                for j in range(7):
                    a = math.pi * j / 6
                    lx = cx - math.cos(a) * tw
                    ld = math.sin(a) * reach  # how far down the slope the tab reaches
                    ring.append((lx, ld))
                for (lx, ld) in ring:
                    v.append(Vector((lx, y0 - dy * ld + 0.0, z0 - dz * ld)))
                for (lx, ld) in ring:
                    v.append(Vector((lx, y0 - dy * ld + rise, z0 - dz * ld)))
                n = len(ring)
                f = [list(range(n)), [n + k2 for k2 in range(n - 1, -1, -1)]]
                f += [[k2, n + k2, n + (k2 + 1) % n, (k2 + 1) % n] for k2 in range(n)]
                m.add("Shingle", v, f)
            # moss settles in soft irregular cushions, thicker toward the eave and the shaded back slope
            chance = (0.2 if side > 0 else 0.13) * (1.4 if row < 4 else 1.0)
            for k in range(2):
                if rng.random() < chance:
                    rx = 0.35 + rng.random() * 0.45
                    mx = (rng.random() * 2 - 1) * (2.95 - rx * 1.12)
                    zc, yc, tz, ty = at(min(total, s + 0.55))
                    along = Vector((0.0, ty, tz))
                    nrm = Vector((0.0, tz, -ty)) if tz > 0 else Vector((0.0, -tz, ty))
                    base = Vector((mx, yc + 0.3, zc))
                    cushion(m, base, along, Vector((1.0, 0.0, 0.0)), nrm, rx, 0.3 + rng.random() * 0.25, 0.16 + rng.random() * 0.12, rng)
            s += course
            row += 1
        # fascia at the eave
        za, ya = pts[0]
        m.box("Bark", (-3.0, ya - 0.75, (za - 0.25) if side < 0 else (za - 0.05)), (3.0, ya - 0.2, (za + 0.05) if side < 0 else (za + 0.25)))
    top = half * PITCH
    # the ridge: a long branch lying along it, mossed on top in an uneven run of cushions
    m.tube("Bark", (-3.05, top + 0.35, half), (3.05, top + 0.35, half), 0.5, seg=10)
    up, ax, ac = Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0)), Vector((1.0, 0.0, 0.0))
    x = -2.7
    while x < 2.2:
        rx = min(0.45 + rng.random() * 0.5, (2.85 - x) / 2.2)
        cushion(m, Vector((x + rx, top + 0.78, half + (rng.random() - 0.5) * 0.2)), ax, ac, up, rx, 0.38, 0.18 + rng.random() * 0.1, rng)
        x += rx * 2 + rng.random() * 0.5
    if ridge == "leaves":
        # tufts of young leaves sprouting from the ridge branch, a living roof seen from above
        for k in range(2):
            cx = -1.6 + k * 3.2 + (rng.random() - 0.5) * 0.8
            o = Vector((cx, top + 0.7, half))
            for j in range(6):
                yaw = j / 6 * math.tau + rng.random() * 0.4
                tilt = 0.75 + rng.random() * 0.35
                mt = Matrix.Rotation(yaw, 3, "Y") @ Matrix.Rotation(tilt, 3, "X")
                leaf3d(m, "Moss", o, mt, 1.3 + rng.random() * 0.4, 0.55, t=0.08)
    elif ridge == "sprigs":
        # a carved branch knot at each end of the bay's ridge, curling up like a new shoot
        for sx in (-1, 1):
            bx = sx * (1.4 + rng.random() * 0.6)
            curl = []
            for j in range(7):
                a = j / 6 * math.pi * 1.2
                curl.append((bx + sx * math.sin(a) * 0.35, top + 0.7 + (1 - math.cos(a)) * 0.55, half - math.sin(a) * 0.2))
            m.chain("Bark", curl, 0.2, 0.08, seg=6)
            mt = Matrix.Rotation(sx * 0.6, 3, "Z")
            leaf3d(m, "Moss", Vector(curl[-1]), mt, 0.9, 0.45, t=0.08)
    return m


def gable():
    """one gable end, centred in z, the wall plane at x 0 with its face out at +x"""
    m = Mod("Gable")
    half = DEPTH / 2
    top = half * PITCH
    # board gable: vertical boards under the roof line, one strip per board
    zz = -half
    k = 0
    while zz < half - 0.01:
        bw = min(0.6, half - zz)
        zc = zz + bw / 2
        yt = top - abs(zc) * PITCH - 0.35
        dz = 0.05 if k % 2 else 0.0
        rc = top * 0.42
        if yt > 0.05:
            if abs(zc) < 1.85:
                hh = math.sqrt(1.85 ** 2 - zc ** 2)
                m.box("Wood", (-0.6, 0.0, zz + 0.015), (0.0 + dz, rc - hh, zz + bw - 0.015))
                if yt > rc + hh:
                    m.box("Wood", (-0.6, rc + hh, zz + 0.015), (0.0 + dz, yt, zz + bw - 0.015))
            else:
                m.box("Wood", (-0.6, 0.0, zz + 0.015), (0.0 + dz, yt, zz + bw - 0.015))
        zz += bw
        k += 1
    m.box("Bark", (0.0, 0.0, -half), (0.22, 0.45, half))
    # the rose window high in the gable, facing +x
    rm = Mod("_tmp")
    rose(rm, 0, 0, 1.45, 0.0, crest_s=0.7)
    rot = Matrix.Rotation(math.radians(-90), 3, "Y")
    for mat, (vs, fs) in rm.geo.items():
        m.add(mat, [rot @ v + Vector((0.12, top * 0.42, 0.0)) for v in vs], fs)
    # bargeboards following the bell-cast roof line out over the eaves, each ending in an upturned curl
    for s in (-1, 1):
        line = [(s * (z - half), y) for z, y in slope_pts(-1)]
        line.sort(key=lambda p: abs(p[0]), reverse=True)
        for i in range(len(line) - 1):
            (za, ya), (zb, yb) = line[i], line[i + 1]
            q = [(za, ya + 0.15), (zb, yb + 0.15), (zb, yb + 0.95), (za, ya + 0.95)]
            if s > 0:
                q = list(reversed(q))
            m.prism("Bark", [(a, b) for a, b in q], 0.25, 0.6, plane="zy")
        ze, ye = line[0]
        curl = []
        for j in range(8):
            a = j / 7 * math.pi * 1.3
            curl.append((0.42, ye + 0.55 + (1 - math.cos(a)) * 0.6, ze + s * math.sin(a) * 0.6))
        m.chain("Bark", curl, 0.22, 0.1, seg=6)
    # apex: a carved king post and the gold crest standing over the ridge
    m.box("Bark", (0.0, top - 2.6, -0.25), (0.45, top + 0.9, 0.25))
    cm = Mod("_tmp2")
    crest(cm, 0, 0, 0.0, s=1.2)
    rot = Matrix.Rotation(math.radians(-90), 3, "Y")
    for vs, fs in [cm.geo["Gold"]]:
        m.add("Gold", [rot @ v + Vector((0.3, top + 2.5, 0.0)) for v in vs], fs)
    return m


H_SIDE = G + U


def side():
    """a side or back wall module: fieldstone to the storey line, a bark band, boards above"""
    m = Mod("Side")
    m.box("Stone", (-3.0, 0, -0.3), (3.0, 0.9, WALL_T))
    m.box("Moss", (-3.0, 0.9, -0.28), (3.0, 1.02, 0.1))
    stone_wall(m, -3.0, 3.0, 1.02, G - 0.55, quoin=False)
    m.box("Bark", (-3.0, G - 0.55, -0.18), (3.0, G + 0.4, WALL_T))
    boards(m, -3.0, 3.0, G + 0.4, H_SIDE - 0.45)
    m.box("Bark", (-3.0, H_SIDE - 0.45, -0.12), (3.0, H_SIDE, WALL_T))
    # a small lancet slit window in the stone
    w, y0, ys = 0.9, 5.2, 7.6
    m.prism("Glass", [(-w / 2, y0)] + lancet(0, w, ys, n=4) + [(w / 2, y0)], -0.06, 0.0)
    for sx in (-1, 1):
        m.box("Bark", (sx * w / 2 - (0.18 if sx < 0 else 0), y0, -0.14), (sx * w / 2 + (0.18 if sx > 0 else 0), ys, 0.0))
    m.box("Bark", (-w / 2 - 0.18, y0 - 0.18, -0.14), (w / 2 + 0.18, y0, 0.0))
    return m


def post():
    """a living trunk corner post from the ground to the eaves (H_SIDE), roots gripping the plinth, a branch curl at the top"""
    m = Mod("Post")
    trunk(m, 0, 0, -0.4, H_SIDE + 0.6, 1.05, 0.7, rings=7, seed=1.1)
    for k in range(5):
        a = k / 5 * math.tau + 0.4
        dx, dz = math.cos(a), math.sin(a)
        m.chain("Bark", [(dx * 0.6, 2.0, dz * 0.6), (dx * 1.2, 0.8, dz * 1.2), (dx * 1.9, -0.1, dz * 1.9)], 0.42, 0.14, seg=6)
    curl = []
    for j in range(9):
        a = j / 8 * math.pi * 1.5
        curl.append((-math.sin(a) * 0.9, H_SIDE + 0.6 + (1 - math.cos(a)) * 0.9, -0.3 - math.sin(a) * 0.4))
    m.chain("Bark", curl, 0.38, 0.12, seg=6)
    import random
    rng = random.Random(7)
    for k in range(4):
        a = k / 4 * math.tau + rng.random() * 0.8
        d = Vector((math.cos(a), 0.0, math.sin(a)))
        cushion(m, Vector((0.0, 1.0, 0.0)) + d * 0.95, Vector((-d.z, 0.0, d.x)), Vector((0.0, 1.0, 0.0)), d, 0.38, 0.32, 0.16, rng, n=7)
    return m


def dormer():
    """a small lancet dormer standing on the street slope; y 0 and z 0 at its front foot on the roof surface, its body runs
    back into the main roof (which rises 0.85 per stud)"""
    m = Mod("Dormer")
    w, hgt, back = 3.6, 3.4, 5.5
    hw = w / 2
    # cheeks: side walls cut to the roof slope
    for sx in (-1, 1):
        x0, x1 = (sx * hw - 0.3, sx * hw) if sx > 0 else (sx * hw, sx * hw + 0.3)
        m.prism("Wood", [(0.0, -0.4), (back, back * 0.85 - 0.4), (back, hgt), (0.0, hgt)], x0, x1, plane="zy")
    # front: boards round a small lancet window
    ww, ys = 1.6, 1.6
    ap = apex_y(ww, ys)
    m.box("Wood", (-hw, -0.4, 0.0), (-ww / 2, hgt, 0.4))
    m.box("Wood", (ww / 2, -0.4, 0.0), (hw, hgt, 0.4))
    m.box("Wood", (-ww / 2, -0.4, 0.0), (ww / 2, 0.5, 0.4))
    m.under("Wood", lancet(0, ww, ys, n=6), hgt, 0.0, 0.4)
    arch_frame(m, 0, ww, ys, 0.5, t=0.24, z0=-0.12, z1=0.3)
    m.prism("Glass", [(-ww / 2, 0.5)] + lancet(0, ww, ys, n=6) + [(ww / 2, 0.5)], 0.3, 0.38)
    # a small steep roof with its own curled bargeboards and a gold leaf at the peak
    rp = 1.15
    ridge = hgt + hw * rp + 0.3
    for sx in (-1, 1):
        for mat, t0, t1 in (("Shingle", 0.05, 0.4), ("Bark", -0.25, 0.05)):
            v = []
            for (zz) in (-0.6, back):
                v.append(Vector((0.0, ridge + t0, zz)))
                v.append(Vector((sx * (hw + 0.5), ridge - (hw + 0.5) * rp + t0, zz)))
                v.append(Vector((sx * (hw + 0.5), ridge - (hw + 0.5) * rp + t1, zz)))
                v.append(Vector((0.0, ridge + t1, zz)))
            m.hexa(mat, v)
    m.prism("Wood", [(-hw, hgt), (hw, hgt), (0.0, hgt + hw * rp)], 0.0, 0.4)
    m.tube("Bark", (0, ridge + 0.4, -0.6), (0, ridge + 0.4, back), 0.22, seg=8)
    m.prism("Gold", leaf_pts(0, ridge + 1.1, 1.2, 0.6), -0.7, -0.55)
    return m


MODULES = [dormer(), g_win(), g_twin(), g_door(), g_shut(), g_shop(), g_root(), brace(), u_win(), u_twin(), u_rose(), u_balc(), u_trunk(),
           roof(), roof("RoofB", 2, "leaves"), roof("RoofC", 3, "sprigs"), roof("RoofD", 4), gable(), side(), post()]
PIECES = []
for mod in MODULES:
    PIECES += mod.build()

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

    def put(modname, at, rotz=0.0, scale=(1, 1, 1)):
        for o in PIECES:
            if o.name.startswith(modname + "_"):
                c = o.copy()
                KIT.objects.link(c)
                # scale is given in Roblox axes (x along, y up, z in); Blender axes are (x, z, y)
                c.scale = (scale[0], scale[2], scale[1])
                c.rotation_euler = (0, 0, rotz)
                c.location = R(at)
                c.hide_render = False

    for o in PIECES:
        o.hide_render = True
    bays = [("GShop", "UTwin"), ("GDoor", "URose"), ("GWin", "UBalc"), ("GRoot", "UTrunk"), ("GTwin", "UWin"), ("GShut", "UWin")]
    nb = len(bays)
    for i, (g, u) in enumerate(bays):
        x = (i - (nb - 1) / 2) * 6
        put(g, (x, 0, 0))
        put("Brace", (x, G, 0))
        put(u, (x, G, -JETTY))
        put(("Roof", "RoofB", "RoofC", "RoofD")[i % 4], (x, G + U, -JETTY))
        put("Side", (x, 0, DEPTH), rotz=math.pi)
    xr = nb / 2 * 6
    put("Gable", (xr, G + U, DEPTH / 2 - JETTY))
    put("Gable", (-xr, G + U, DEPTH / 2 - JETTY), rotz=math.pi)
    for k in range(4):
        put("Side", (xr, 0, 3 + k * 6), rotz=-math.pi / 2)
    put("Post", (xr, 0, -0.2))
    put("Post", (-xr, 0, -0.2))
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1100, 700
    cam = bpy.data.cameras.new("cam")
    cam.lens = 30
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for nm, eye, tgt in (("front", (14, 10, -40), (0, 13, 4)), ("close", (5, 7, -11), (0, 9, 0)), ("high", (44, 44, -30), (0, 14, 10))):
        co.location = R(eye)
        co.rotation_euler = (R(tgt) - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, f"sylvan_{nm}.png")
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    for o in PIECES:
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in PIECES:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PIECES[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ElderSylvan.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    print("EXPORTED")
