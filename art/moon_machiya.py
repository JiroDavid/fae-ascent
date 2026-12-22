"""Moonmere machiya kit (2026-12-21): Kyoto townhouse facades for the Moonmere town houses, replacing the European
half-timber look. Modular bays a street front is composed from in code (src/server/Map/MoonMachiya.luau), so no two
houses are the same: ground bays (koshi lattice, open door, shut door, yakisugi boards, shop with folding bench),
upper bays (mushiko slot window, lattice window with rail, moon window with a crescent and a sword), the deep pent
roof (hisashi) between the storeys, the tiled main roof, gable ends with a crescent-and-sword ridge crest, and a side
wall. Every module is split by material into <Module>_<Mat> objects, coloured in Studio from the moon palette.

Authored in Roblox-local studs through R(): X along the street, Y up, Z into the house; the street front is z = 0 and
the street is at -Z. A bay is 6 wide (x -3..3). Ground bays are 11 tall, upper bays 7, the roof covers a house 24
deep with 2.4 eaves front and back and a 0.5 pitch; gable modules are centred in z.
blender -b --factory-startup --python art/moon_machiya.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "moonmachiya")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "NONE"
KIT = bpy.data.collections.new("moonmachiya")
scene.collection.children.link(KIT)

PREVIEW = {
    "Wood": (0x5a / 255, 0x40 / 255, 0x3c / 255),
    "Slat": (0x48 / 255, 0x36 / 255, 0x36 / 255),
    "Plaster": (0xe4 / 255, 0xda / 255, 0xc8 / 255),
    "Paper": (0xf0 / 255, 0xd8 / 255, 0xb0 / 255),
    "Tile": (0x4e / 255, 0x50 / 255, 0x68 / 255),
    "Gold": (0xe2 / 255, 0xbe / 255, 0x6e / 255),
    "Stone": (0x96 / 255, 0x90 / 255, 0xa2 / 255),
}
MATS = {}
for k, c in PREVIEW.items():
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*[v ** 2.2 for v in c], 1)
    b.inputs["Roughness"].default_value = 0.8
    if k == "Gold":
        b.inputs["Metallic"].default_value = 0.8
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
        vs.extend(verts)
        fs.extend([[i + base for i in f] for f in faces])

    def box(self, mat, lo, hi, tf=None):
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        if x1 - x0 < 1e-3 or y1 - y0 < 1e-3 or z1 - z0 < 1e-3:
            return
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        if tf:
            v = [tf(Vector(p)) for p in v]
        f = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 4, 7, 3]]
        self.add(mat, [Vector(p) for p in v], f)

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

    def prism(self, mat, pts2d, z0, z1, plane="xy"):
        """an extruded polygon: pts in x,y extruded along z (plane xy) or in z,y extruded along x (plane zy)"""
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


def arc_pts(cx, cy, r_out, r_in, a0, a1, n=14):
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        pts.append((cx + math.cos(a) * r_out, cy + math.sin(a) * r_out))
    for i in range(n, -1, -1):
        a = a0 + (a1 - a0) * i / n
        pts.append((cx + math.cos(a) * r_in, cy + math.sin(a) * r_in))
    return pts


def crest(m, cx, cy, z, s=1.0, mat="Gold"):
    """the Moonmere sword-and-crescent crest, in the xy plane facing the street (-Z)"""
    # crescent: an outer arc with an offset inner arc, approximated by a thick arc opening to the upper right
    pts = []
    n = 16
    for i in range(n + 1):
        a = math.radians(70 + 220 * i / n)
        pts.append((cx + math.cos(a) * 0.9 * s, cy + math.sin(a) * 0.9 * s))
    for i in range(n, -1, -1):
        a = math.radians(70 + 220 * i / n)
        pts.append((cx + 0.28 * s + math.cos(a) * 0.68 * s, cy + 0.1 * s + math.sin(a) * 0.68 * s))
    m.prism(mat, pts, z - 0.12, z)
    # sword through it, point down
    m.box(mat, (cx - 0.07 * s, cy - 1.15 * s, z - 0.16), (cx + 0.07 * s, cy + 0.75 * s, z - 0.02))
    m.prism(mat, [(cx - 0.07 * s, cy - 1.15 * s), (cx, cy - 1.4 * s), (cx + 0.07 * s, cy - 1.15 * s)], z - 0.16, z - 0.02)
    m.box(mat, (cx - 0.42 * s, cy + 0.62 * s, z - 0.2), (cx + 0.42 * s, cy + 0.74 * s, z - 0.02))
    m.box(mat, (cx - 0.06 * s, cy + 0.74 * s, z - 0.18), (cx + 0.06 * s, cy + 1.08 * s, z - 0.03))
    m.tube(mat, (cx, cy + 1.14 * s, z - 0.18), (cx, cy + 1.14 * s, z - 0.02), 0.1 * s, seg=8)


G, U = 11.0, 7.0


def frame(m, h=G, transom=(8.6, 10.2)):
    """posts, head beam, transom plaster and top beam shared by every ground bay"""
    for sx in (-1, 1):
        m.box("Wood", (sx * 2.7 - 0.3, 0.35, -0.12), (sx * 2.7 + 0.3, h, 0.75))
        # v3: a squat stone footing (ishizue) under each post and a deep post face so the bay reads in relief
        m.box("Stone", (sx * 2.7 - 0.42, 0, -0.3), (sx * 2.7 + 0.42, 0.35, 0.8))
        m.box("Wood", (sx * 2.7 - 0.36, 0.35, -0.3), (sx * 2.7 + 0.36, 0.55, -0.12))
    m.box("Wood", (-2.4, transom[0], -0.3), (2.4, transom[0] + 0.6, 0.6))
    m.box("Plaster", (-2.4, transom[0] + 0.6, 0.12), (2.4, transom[1], 0.72))
    m.box("Wood", (-3.0, transom[1], -0.18), (3.0, h, 0.72))
    # a thin board along the top beam reads as the beam's face
    m.box("Wood", (-3.0, transom[1] + 0.12, -0.24), (3.0, transom[1] + 0.32, -0.18))


def lattice(m, x0, x1, y0, y1, step=0.34, w=0.15, rails=(), z0=-0.06, z1=0.3):
    x = x0 + step / 2
    while x < x1 - step / 4:
        m.box("Slat", (x - w / 2, y0, z0), (x + w / 2, y1, z1))
        x += step
    for ry in rails:
        m.box("Slat", (x0, ry - 0.09, z0 + 0.1), (x1, ry + 0.09, z1 + 0.06))


def g_lattice():
    m = Mod("GLattice")
    frame(m)
    m.box("Wood", (-2.4, 0, -0.06), (2.4, 0.5, 0.75))
    m.box("Paper", (-2.4, 0.5, 0.42), (2.4, 8.6, 0.56))
    lattice(m, -2.4, 2.4, 0.5, 8.6, rails=(2.6, 6.2))
    # the lower kogoshi: a short second lattice in front of the main one
    lattice(m, -2.4, 2.4, 0.5, 2.4, step=0.5, w=0.12, z0=-0.34, z1=-0.08)
    m.box("Slat", (-2.4, 2.4, -0.38), (2.4, 2.56, -0.06))
    return m


def door_frame(m):
    frame(m)
    for sx in (-1, 1):
        m.box("Wood", (sx * 2.3 - (0.1 if sx > 0 else 0), 0, 0.0), (sx * 2.3 + (0.1 if sx < 0 else 0), 8.6, 0.8))
    m.box("Stone", (-2.4, -0.02, -0.4), (2.4, 0.12, 0.8))
    crest(m, 0, 9.42, 0.1, s=0.62)


def g_door():
    m = Mod("GDoor")
    door_frame(m)
    return m


def g_shut():
    m = Mod("GShut")
    door_frame(m)
    m.box("Paper", (-2.2, 0.15, 0.48), (2.2, 8.5, 0.6))
    for x0, x1 in ((-2.2, 0.02), (-0.02, 2.2)):
        m.box("Slat", (x0, 0.15, 0.2), (x1, 0.45, 0.48))
        m.box("Slat", (x0, 8.2, 0.2), (x1, 8.5, 0.48))
        m.box("Slat", (x0, 0.15, 0.2), (x0 + 0.2, 8.5, 0.48))
        m.box("Slat", (x1 - 0.2, 0.15, 0.2), (x1, 8.5, 0.48))
        lattice(m, x0 + 0.2, x1 - 0.2, 0.45, 8.2, step=0.42, w=0.12, rails=(3.0, 5.8), z0=0.22, z1=0.46)
    return m


def g_board():
    m = Mod("GBoard")
    frame(m)
    m.box("Stone", (-2.4, 0, 0.0), (2.4, 0.55, 0.82))
    win = (-1.0, 1.0, 4.4, 6.3)
    x, k = -2.4, 0
    while x < 2.39:
        bw = min(0.58, 2.4 - x)
        lo, hi = x + 0.02, x + bw - 0.02
        dz = 0.03 if k % 2 else 0.0
        if hi > win[0] and lo < win[1]:
            m.box("Slat", (lo, 0.55, 0.06 - dz), (hi, win[2], 0.76))
            m.box("Slat", (lo, win[3], 0.06 - dz), (hi, 8.6, 0.76))
        else:
            m.box("Slat", (lo, 0.55, 0.06 - dz), (hi, 8.6, 0.76))
        x += bw
        k += 1
    for by in (2.6, 7.2):
        m.box("Wood", (-2.4, by, -0.05), (2.4, by + 0.22, 0.06))
    m.box("Paper", (win[0], win[2], 0.5), (win[1], win[3], 0.62))
    m.box("Wood", (win[0] - 0.18, win[2] - 0.2, -0.1), (win[1] + 0.18, win[2], 0.6))
    m.box("Wood", (win[0] - 0.18, win[3], -0.1), (win[1] + 0.18, win[3] + 0.2, 0.6))
    x = win[0] + 0.15
    while x < win[1]:
        m.tube("Slat", (x, win[2], 0.2), (x, win[3], 0.2), 0.07, seg=6)
        x += 0.3
    return m


def g_shop():
    m = Mod("GShop")
    frame(m)
    # battari shogi: the folding street bench, down for trade
    m.box("Wood", (-2.3, 1.7, -1.5), (2.3, 1.95, 0.05))
    m.box("Wood", (-2.3, 1.3, -1.5), (2.3, 1.7, -1.35))
    for sx in (-1, 1):
        m.box("Wood", (sx * 2.0 - 0.12, 0, -1.4), (sx * 2.0 + 0.12, 1.7, -1.16))
    m.box("Slat", (-2.4, 0, 0.1), (2.4, 1.7, 0.7))
    # shoji above: paper with a kumiko grid in two sliding panels
    m.box("Paper", (-2.4, 1.95, 0.5), (2.4, 8.6, 0.62))
    for x0, x1 in ((-2.4, 0.0), (0.0, 2.4)):
        for xx in (x0, x1 - 0.16):
            m.box("Wood", (xx, 1.95, 0.3), (xx + 0.16, 8.6, 0.5))
        m.box("Wood", (x0, 1.95, 0.3), (x1, 2.25, 0.5))
        k = 1
        while k < 4:
            gx = x0 + (x1 - x0) * k / 4
            m.box("Slat", (gx - 0.04, 2.25, 0.4), (gx + 0.04, 8.6, 0.5))
            k += 1
        gy = 3.1
        while gy < 8.5:
            m.box("Slat", (x0, gy - 0.04, 0.4), (x1, gy + 0.04, 0.5))
            gy += 1.0
    return m


def hisashi(name="Hisashi", depth=3.2, drop=1.4, w=6.0):
    """the deep pent roof between the storeys; y 0 at the wall"""
    m = Mod(name)
    sl = drop / depth
    ang = math.atan(sl)

    def tf(p):
        # tilt about the x axis so +(-z) runs down the slope
        return Vector((p.x, p.y + (-p.z) * -sl if p.z < 0 else p.y, p.z))

    hw = w / 2
    # tile bed: a slab sheared down the slope
    def sheared(lo, hi, mat):
        m.box(mat, lo, hi, tf=lambda p: Vector((p.x, p.y - (-p.z) * sl, p.z)))

    sheared((-hw, 0.0, -depth), (hw, 0.3, 0.2), "Tile")
    x = -hw + 0.25
    while x < hw:
        m.tube("Tile", (x, 0.38, 0.15), (x, 0.38 - depth * sl, -depth), 0.15, seg=7)
        m.tube("Tile", (x, 0.38 - depth * sl, -depth - 0.02), (x, 0.38 - depth * sl, -depth - 0.14), 0.2, seg=10)
        x += 0.5
    m.tube("Tile", (-hw, 0.5, 0.2), (hw, 0.5, 0.2), 0.24, seg=8)
    # v3: rafters (taruki) under the tile bed and a wall plate, the shadowed underside seen from the street
    xr = -hw + 0.375
    while xr < hw:
        m.box("Wood", (xr - 0.09, -0.22, -depth + 0.35), (xr + 0.09, 0.0, 0.0), tf=lambda p: Vector((p.x, p.y - (-p.z) * sl, p.z)))
        xr += 0.75
    m.box("Wood", (-hw, -0.65, -0.35), (hw, -0.05, 0.05))
    # fascia and brackets
    m.box("Wood", (-hw, -depth * sl - 0.35, -depth + 0.05), (hw, -depth * sl + 0.02, -depth + 0.3))
    for sx in (-1, 1):
        m.prism("Wood", [(0.4, -1.2), (0.4, 0.0), (-depth + 0.3, -depth * sl - 0.05), (-depth + 0.3, -depth * sl - 0.4)],
                sx * (hw - 0.3) - 0.14, sx * (hw - 0.3) + 0.14, plane="zy")
    return m


def upper_frame(m, h=U):
    for sx in (-1, 1):
        m.box("Wood", (sx * 2.7 - 0.28, 0, -0.08), (sx * 2.7 + 0.28, h, 0.75))
        # v3: the beam end (hanegi) that carries the eaves shows under the top beam
        m.box("Wood", (sx * 2.7 - 0.2, h - 1.05, -0.75), (sx * 2.7 + 0.2, h - 0.7, -0.08))
    m.box("Wood", (-3.0, h - 0.7, -0.14), (3.0, h, 0.75))
    m.box("Wood", (-3.0, 0, -0.08), (3.0, 0.4, 0.75))


def u_mushiko():
    m = Mod("UMushiko")
    upper_frame(m)
    win = (-1.9, 1.9, 2.0, 4.5)
    m.box("Plaster", (-2.42, 0.4, 0.1), (2.42, win[2], 0.75))
    m.box("Plaster", (-2.42, win[3], 0.1), (2.42, U - 0.7, 0.75))
    m.box("Plaster", (-2.42, win[2], 0.1), (win[0], win[3], 0.75))
    m.box("Plaster", (win[1], win[2], 0.1), (2.42, win[3], 0.75))
    m.box("Paper", (win[0], win[2], 0.5), (win[1], win[3], 0.62))
    x = win[0] + 0.3
    while x < win[1] - 0.1:
        m.tube("Plaster", (x, win[2], 0.25), (x, win[3], 0.25), 0.16, seg=8)
        x += 0.52
    m.box("Plaster", (win[0] - 0.25, win[2] - 0.25, -0.04), (win[1] + 0.25, win[2], 0.4))
    m.box("Plaster", (win[0] - 0.25, win[3], -0.04), (win[1] + 0.25, win[3] + 0.25, 0.4))
    return m


def u_window():
    m = Mod("UWindow")
    upper_frame(m)
    win = (-2.3, 2.3, 1.3, 5.4)
    m.box("Plaster", (-2.42, 0.4, 0.1), (2.42, win[2], 0.75))
    m.box("Plaster", (-2.42, win[3], 0.1), (2.42, U - 0.7, 0.75))
    m.box("Paper", (win[0], win[2], 0.5), (win[1], win[3], 0.62))
    lattice(m, win[0], win[1], win[2], win[3], step=0.3, w=0.11, rails=(3.35,), z0=0.18, z1=0.48)
    m.box("Wood", (win[0], win[2] - 0.15, 0.0), (win[1], win[2], 0.6))
    # balcony rail
    m.box("Wood", (-2.9, 0.4, -1.0), (2.9, 0.6, 0.1))
    m.box("Wood", (-2.9, 1.9, -1.0), (2.9, 2.1, -0.75))
    x = -2.7
    while x <= 2.71:
        m.box("Slat", (x - 0.06, 0.6, -0.95), (x + 0.06, 1.9, -0.8))
        x += 0.45
    for sx in (-1, 1):
        m.box("Wood", (sx * 2.75 - 0.12, 0.6, -1.0), (sx * 2.75 + 0.12, 2.2, -0.76))
    return m


def u_moon():
    m = Mod("UMoon")
    upper_frame(m)
    m.box("Plaster", (-2.42, 0.4, 0.1), (2.42, U - 0.7, 0.75))
    return m


def u_moon_round():
    """v3: the round window on its own, centred at y 0 (3.4 above the floor in the bay), scaled evenly in code"""
    m = Mod("UMoonR")
    cy = 0.0
    ring = arc_pts(0, cy, 1.62, 1.38, 0, math.tau, n=28)
    m.prism("Wood", ring, -0.12, 0.1)
    disc = [(math.cos(a / 24 * math.tau) * 1.4, cy + math.sin(a / 24 * math.tau) * 1.4) for a in range(24)]
    m.prism("Paper", disc, 0.0, 0.09)
    crest(m, 0, cy, 0.0, s=1.05)
    # a thin cross mullion behind the crest, as a real round window has
    m.box("Wood", (-1.4, cy - 0.04, -0.01), (1.4, cy + 0.04, 0.0))
    # a sill board under the ring gives the window a shadow line
    m.box("Wood", (-1.2, -1.82, -0.34), (1.2, -1.62, 0.1))
    return m


DEPTH, EAVE, PITCH = 24.0, 2.4, 0.5


def roof():
    m = Mod("Roof")
    half = DEPTH / 2
    for side in (-1, 1):
        # side -1: the street slope (z from -EAVE up to the ridge at z = half); side 1: the back slope
        zs, ze = (-EAVE, half) if side < 0 else (half, DEPTH + EAVE)

        def yat(z):
            return (z + EAVE) * PITCH - EAVE * PITCH if side < 0 else (DEPTH + EAVE - z) * PITCH - EAVE * PITCH

        def tf(p, yat=yat):
            return Vector((p.x, p.y + yat(p.z), p.z))

        m.box("Tile", (-3.0, -0.1, zs), (3.0, 0.3, ze), tf=tf)
        m.box("Wood", (-3.0, -0.5, zs), (3.0, -0.1, ze), tf=tf)
        x = -2.75
        while x < 3.0:
            z0, z1 = (zs, ze - 0.2) if side < 0 else (zs + 0.2, ze)
            m.tube("Tile", (x, 0.42 + yat(z0), z0), (x, 0.42 + yat(z1), z1), 0.17, seg=7)
            zend = zs if side < 0 else ze
            m.tube("Tile", (x, 0.42 + yat(zend), zend), (x, 0.42 + yat(zend), zend - side * 0.16), 0.22, seg=10)
            x += 0.5
        zf = zs if side < 0 else ze
        m.box("Wood", (-3.0, yat(zf) - 0.55, zf - 0.05 if side < 0 else zf - 0.3), (3.0, yat(zf) - 0.05, zf + 0.3 if side < 0 else zf + 0.05))
    top = half * PITCH
    # ridge: stacked noshi tiles and a round cap
    for i, (w, h) in enumerate(((1.4, 0.35), (1.1, 0.3), (0.95, 0.3), (0.8, 0.3))):
        y0 = top + 0.1 + sum(hh for _, hh in ((1.4, 0.35), (1.1, 0.3), (0.95, 0.3), (0.8, 0.3))[:i])
        m.box("Tile", (-3.0, y0, half - w / 2), (3.0, y0 + h, half + w / 2))
    m.tube("Tile", (-3.0, top + 1.45, half), (3.0, top + 1.45, half), 0.36, seg=10)
    return m


def gable():
    """one gable end, centred in z, the wall plane at x 0 with its face out at +x"""
    m = Mod("Gable")
    half = DEPTH / 2
    top = half * PITCH
    # v3: a Kyoto gable is clad in dark vertical boards (itabari) like the side walls below it, with one batten and
    # a small tiled hood (mizukiri) along its foot; no plaster panel, no exposed beams
    m.box("Wood", (-0.55, 0.0, -half), (0.12, 0.45, half))
    z = -half
    k = 0
    while z < half - 0.01:
        z1 = min(z + 0.6, half)
        dz = 0.04 if k % 2 else 0.0
        ya, yb2 = top * (1 - abs(z + 0.02) / half), top * (1 - abs(z1 - 0.02) / half)
        if z < 0 < z1:
            pts = [(z + 0.02, 0.45), (z1 - 0.02, 0.45), (z1 - 0.02, yb2), (0.0, top), (z + 0.02, ya)]
        else:
            pts = [(z + 0.02, 0.45), (z1 - 0.02, 0.45), (z1 - 0.02, yb2), (z + 0.02, ya)]
        if max(ya, yb2) > 0.5:
            m.prism("Slat", [(a, max(b, 0.45)) for a, b in pts], -0.55, -dz, plane="zy")
        z = z1
        k += 1
    for yb in (top * 0.34,):
        zb = half * (1 - yb / top) - 0.25
        m.box("Slat", (0.0, yb, -zb), (0.1, yb + 0.22, zb))
    # mizukiri: a short pent hood over the plaster strip of the side wall, tiles running out from the gable
    def hood(p):
        return Vector((p.x, p.y - p.x * 0.45, p.z))
    hz = half - 0.6
    m.box("Tile", (0.0, -0.05, -hz), (0.8, 0.2, hz), tf=hood)
    zt = -hz + 0.25
    while zt < hz:
        m.tube("Tile", (0.0, 0.28, zt), (0.8, 0.28 - 0.36, zt), 0.12, seg=6)
        zt += 0.5
    m.box("Wood", (0.7, -0.62, -hz), (0.85, -0.2, hz))
    # barge boards following the roof slope out over the eaves
    for s in (-1, 1):
        z_out = s * (half + EAVE)
        y_out = -EAVE * PITCH
        pts = [(z_out, y_out - 0.1), (z_out, y_out + 0.75), (0.0, top + 0.95), (0.0, top + 0.15)]
        if s > 0:
            pts = list(reversed(pts))
        m.prism("Wood", pts, 0.25, 0.55, plane="zy")
    # gegyo: the hanging board under the apex, carrying the crest
    m.prism("Wood", [(-0.7, top - 0.5), (0.7, top - 0.5), (0.0, top + 0.6)], 0.25, 0.5, plane="zy")
    # ridge-end crest: a crescent with a sword standing on the ridge (onigawara)
    oni = Mod("_tmp")
    crest(oni, 0, 0, 0.0, s=0.95)
    for vs, fs in [oni.geo["Gold"]]:
        rot = Matrix.Rotation(math.radians(90), 3, "Y")
        moved = [rot @ v + Vector((0.2, top + 3.0, 0.0)) for v in vs]
        m.add("Gold", moved, fs)
    m.box("Tile", (-0.45, top + 0.3, -0.7), (0.45, top + 1.85, 0.7))
    return m


H_SIDE = G + U


def side():
    # Kyoto side walls: tall dark board cladding (itabari) to under the eaves, a strip of plaster at the top, posts
    # flush with the boards so the wall never reads as a European timber frame
    m = Mod("Side")
    top_b = 14.2
    for sx in (-1, 1):
        m.box("Wood", (sx * 2.85 - 0.15, 0, 0.0), (sx * 2.85 + 0.15, H_SIDE, 0.8))
    m.box("Stone", (-2.7, 0, -0.04), (2.7, 0.55, 0.82))
    x, k = -2.7, 0
    while x < 2.69:
        bw = min(0.6, 2.7 - x)
        m.box("Slat", (x + 0.02, 0.55, 0.04 - (0.03 if k % 2 else 0)), (x + bw - 0.02, top_b, 0.78))
        x += bw
        k += 1
    for by in (4.6, 9.4):
        m.box("Slat", (-2.7, by, -0.04), (2.7, by + 0.16, 0.05))
    m.box("Wood", (-3.0, top_b, -0.05), (3.0, top_b + 0.3, 0.78))
    m.box("Plaster", (-2.7, top_b + 0.3, 0.1), (2.7, H_SIDE - 0.45, 0.78))
    m.box("Wood", (-3.0, H_SIDE - 0.45, -0.08), (3.0, H_SIDE, 0.78))
    return m


MODULES = [g_lattice(), g_door(), g_shut(), g_board(), g_shop(), hisashi(), u_mushiko(), u_window(), u_moon(), u_moon_round(), roof(),
           gable(), side()]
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
    # lay the modules out as a sample street front and render
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.5, 0.55, 0.65, 1)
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
                c.scale = scale
                c.rotation_euler = (0, 0, rotz)
                c.location = R(at)
                c.hide_render = False

    for o in PIECES:
        o.hide_render = True
    bays = [("GShop", "UMushiko"), ("GDoor", "UMoon"), ("GLattice", "UMushiko"), ("GBoard", "UWindow"), ("GShut", "UWindow"), ("GLattice", "UMoon")]
    for i, (g, u) in enumerate(bays):
        x = (i - (len(bays) - 1) / 2) * 6
        put(g, (x, 0, 0))
        put("Hisashi", (x, G + 0.3, 0))
        put(u, (x, G, 0))
        if u == "UMoon":
            put("UMoonR", (x, G + 3.4, 0))
        put("Roof", (x, G + U, 0))
        put("Side", (x, 0, DEPTH), rotz=math.pi)
    xr = len(bays) / 2 * 6
    put("Gable", (xr, G + U, DEPTH / 2))
    put("Gable", (-xr, G + U, DEPTH / 2), rotz=math.pi)
    for k in range(4):
        put("Side", (xr, 0, 3 + k * 6), rotz=-math.pi / 2)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1100, 700
    cam = bpy.data.cameras.new("cam")
    cam.lens = 30
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for nm, eye, tgt in (("front", (14, 9, -34), (0, 10, 4)), ("close", (6, 6, -10), (0, 8, 0)), ("high", (40, 40, -30), (0, 10, 10))):
        co.location = R(eye)
        co.rotation_euler = (R(tgt) - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, f"machiya_{nm}.png")
        bpy.ops.render.render(write_still=True)

BAKE_MATS = {"Wood": "wood", "Slat": "wood", "Plaster": "paint", "Tile": "plain", "Stone": "plain"}
# baked maps are near-white shading (AO, grain, edge light); Studio tints them per house through SurfaceAppearance.Color
BAKE_BASE = 0.86
if "--bake" in ARGS:
    import json
    import moon_bakefast as kit_bake
    bdir = os.path.join(OUT, "v3")
    os.makedirs(bdir, exist_ok=True)
    for k, kind in BAKE_MATS.items():
        m = MATS[k]
        m.name = kind + "_" + k
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (BAKE_BASE ** 2.2, BAKE_BASE ** 2.2, BAKE_BASE ** 2.2, 1)
    info = {}
    for o in PIECES:
        mat = o.name.split("_")[-1]
        if mat not in BAKE_MATS:
            continue
        area = sum(p.area for p in o.data.polygons)
        res = 1024 if area > 260 else 512
        r = kit_bake.bake(o, os.path.join(bdir, o.name + ".png"), res=res, samples=16)
        info[o.name] = {"res": res, "tps": r["texels_per_stud"], "fill": r["uv_fill"], "s": r["seconds"]}
        print("BAKED", o.name, info[o.name], flush=True)
    with open(os.path.join(bdir, "bake.json"), "w") as f:
        json.dump(info, f, indent=1)
    ARGS.append("--export")

if "--export" in ARGS:
    import kit_check
    for o in PIECES:
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in PIECES:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PIECES[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonMachiyaV3.fbx" if "--bake" in ARGS else "MoonMachiya.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    lines = []
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2)
        s = (hi.x - lo.x, hi.z - lo.z, hi.y - lo.y)
        lines.append('\t%s = { c = Vector3.new(%.4f, %.4f, %.4f), s = Vector3.new(%.4f, %.4f, %.4f) },' % (o.name, *c, *s))
    with open(os.path.join(OUT, "centres_v3.luau" if "--bake" in ARGS else "centres.luau"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("EXPORTED")
