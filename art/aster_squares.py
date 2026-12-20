"""City of Aster civic square furniture (sword x magic): fountain, lamp, planter, bench, bollard. Every object is built at
the origin (pivot at the centre of its base, front facing -Y). <Name>_Glow objects become Neon.
blender.exe -b --factory-startup --python art/build.py -- squares"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\dground_lib.py").read(), globals())
STEEL, EDGE, FULLER = STONE[2], TRIM[0], STONE_D[2]
rnd = random.Random(7301)
V = Vector
RAD = math.radians
UP = V((0, 0, 1))
FRONT = V((0, -1, 0))
T22 = math.tan(PI / 8)
C22 = math.cos(PI / 8)

MADE = {}


def group(name):
    if name not in MADE:
        MADE[name] = Group(name)
    return MADE[name]


def solid(g, verts, faces, colour, bevel=0.0, cols=None):
    """One closed island, edges sharper than 35 degrees bevelled with a single segment."""
    bm = bmesh.new()
    lay = bm.faces.layers.int.new("c")
    table = []
    vs = [bm.verts.new(v) for v in verts]
    for k, f in enumerate(faces):
        face = bm.faces.new([vs[i] for i in f])
        c = cols[k] if cols else colour
        if c not in table:
            table.append(c)
        face[lay] = table.index(c)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel:
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > RAD(35)]
        bmesh.ops.bevel(bm, geom=sharp, offset=bevel, offset_type="OFFSET", segments=1, profile=0.5,
                        affect="EDGES", clamp_overlap=True)
    bm.verts.index_update()
    bm.faces.ensure_lookup_table()
    g.add([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], colour,
          [table[f[lay]] for f in bm.faces])
    bm.free()


def loft(g, rings, colour, bevel=0.0, strip=None, closed=False):
    """Rings of equal length joined side by side; capped at both ends unless the rings form a loop."""
    n = len(rings[0])
    verts = [V(p) for r in rings for p in r]
    faces, cols = [], []
    m = len(rings)
    for i in range(m if closed else m - 1):
        j = (i + 1) % m
        for k in range(n):
            l = (k + 1) % n
            faces.append((i * n + k, i * n + l, j * n + l, j * n + k))
            cols.append(strip[k] if strip else colour)
    if not closed:
        faces.append(tuple(range(n - 1, -1, -1)))
        cols.append(colour)
        faces.append(tuple(range((m - 1) * n, m * n)))
        cols.append(colour)
    solid(g, verts, faces, colour, bevel, cols)


def extrude(g, outline, a, b, colour, bevel=0.0):
    """Prism from a 2D outline; a and b map (u, v) to the two end faces."""
    loft(g, [[a(u, v) for u, v in outline], [b(u, v) for u, v in outline]], colour, bevel)


def slab(g, ring, z0, z1, colour, bevel=0.0):
    extrude(g, ring, lambda x, y: (x, y, z0), lambda x, y: (x, y, z1), colour, bevel)


def plate(g, outline, y0, y1, colour, bevel=0.0):
    """Upright plate in the XZ plane, outline as (x, z), from depth y0 to y1."""
    extrude(g, outline, lambda x, z: (x, y0, z), lambda x, z: (x, y1, z), colour, bevel)


def bx(g, c, size, colour, bevel=0.0, rot=None, yaw=0.0):
    m = rot or Matrix.Rotation(yaw, 3, "Z")
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    c = V(c)
    verts = [c + m @ V((sx * hx, sy * hy, sz * hz)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    faces = [(0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6), (0, 1, 3, 2), (4, 6, 7, 5)]
    solid(g, verts, faces, colour, bevel)


def bar(g, a, b, w, d, colour, bevel=0.0, up=(0, 0, 1)):
    a, b = V(a), V(b)
    x = (b - a).normalized()
    u = V(up)
    if abs(u.dot(x)) > 0.95:
        u = V((1, 0, 0)) if abs(x.x) < 0.9 else V((0, 1, 0))
    y = u.cross(x).normalized()
    m = Matrix((x, y, x.cross(y))).transposed()
    bx(g, (a + b) / 2, ((b - a).length, w, d), colour, bevel, rot=m)


def ngon(r, n, z, phase=0.0, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(phase + 2 * PI * i / n), cy + r * math.sin(phase + 2 * PI * i / n), z) for i in range(n)]


def turned(g, prof, colour, n=8, cx=0.0, cy=0.0, phase=PI / 8, bevel=0.0):
    """Stacked (radius, z) rings, capped: a lathe shape that never touches the axis."""
    loft(g, [ngon(r, n, z, phase, cx, cy) for r, z in prof], colour, bevel)


def annulus(g, r0, r1, z0, z1, colour, n=64, phase=0.0, bevel=0.0, cx=0.0, cy=0.0):
    rings = []
    for i in range(n):
        t = phase + 2 * PI * i / n
        c, s = math.cos(t), math.sin(t)
        rings.append([(cx + r * c, cy + r * s, z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    loft(g, rings, colour, bevel, closed=True)


def octring(g, a0, a1, z0, z1, colour, bevel=0.0):
    annulus(g, a0 / C22, a1 / C22, z0, z1, colour, 8, PI / 8, bevel)


def arc(g, r0, r1, t0, t1, z0, z1, colour, bevel=0.0, seg=3, cx=0.0, cy=0.0):
    rings = []
    for i in range(seg + 1):
        t = t0 + (t1 - t0) * i / seg
        c, s = math.cos(t), math.sin(t)
        rings.append([(cx + r * c, cy + r * s, z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    loft(g, rings, colour, bevel)


def side_pt(k, apo, u, z):
    """Point on side k of an octagon; u runs -1..1 along the side. Side 6 faces -Y."""
    t = k * PI / 4
    n, s = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0))
    return n * apo + s * (u * apo * T22) + V((0, 0, z))


def octslabs(g, a0, a1, z0, z1, per, colours, gap=0.07, bevel=0.07, sides=range(8), stagger=0.0):
    for k in sides:
        cuts = [-1.0] + [-1 + 2 * i / per + (stagger / per if k % 2 else -stagger / per) for i in range(1, per)] + [1.0]
        for i in range(per):
            u0, u1 = cuts[i], cuts[i + 1]
            g0, g1 = gap / 2 / (a1 * T22), gap / 2 / (a1 * T22)
            pts = [side_pt(k, a0, u0 + g0, 0), side_pt(k, a1, u0 + g0, 0), side_pt(k, a1, u1 - g1, 0), side_pt(k, a0, u1 - g1, 0)]
            slab(g, [(p.x, p.y) for p in pts], z0, z1, colours[(k * per + i) % len(colours)], bevel)


def diamond(g, c, rx, rz, depth, colour, normal=FRONT, bevel=0.0):
    c, n = V(c), V(normal).normalized()
    s = UP.cross(n)
    s = s.normalized() if s.length > 1e-4 else V((1, 0, 0))
    u = n.cross(s)
    verts = [c + s * rx, c + u * rz, c - s * rx, c - u * rz, c + n * depth, c - n * depth]
    faces = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
    solid(g, verts, faces, colour, bevel)


def gem(g, c, r, hgt, colour, sides=6, yaw=0.0):
    crystal(g, c, r, hgt, colour, yaw, sides)


def taper(g, pts, radii, colour, sides=6, flat=1.0, bevel=0.0):
    """Tapering tube along pts; flat squashes it along Y."""
    rings = []
    for i, p in enumerate(pts):
        d = (V(pts[min(i + 1, len(pts) - 1)]) - V(pts[max(i - 1, 0)])).normalized()
        a = d.cross(V((0, 1, 0)))
        a = a.normalized() if a.length > 1e-4 else V((1, 0, 0))
        b = d.cross(a).normalized()
        r = radii[i]
        rings.append([V(p) + a * math.cos(2 * PI * s / sides) * r + b * math.sin(2 * PI * s / sides) * r * flat for s in range(sides)])
    loft(g, rings, colour, bevel)


def blade_section(z, w, t, f, cx=0.0, cy=0.0):
    hw, ht = w / 2, t / 2
    inner = ht - f * t * 0.3
    half = [(-hw, 0), (-hw * 0.68, -ht), (-hw * 0.3, -ht), (-hw * 0.15, -inner), (hw * 0.15, -inner),
            (hw * 0.3, -ht), (hw * 0.68, -ht), (hw, 0)]
    pts = half + [(-x, -y) for x, y in half[1:-1]]
    return [(cx + x, cy + y, z) for x, y in pts]


BLADE_STRIP = [EDGE, STEEL, FULLER, FULLER, FULLER, STEEL, EDGE] * 2



def moved(g, m, offset, build):
    """Run build(g) and then carry what it added by rotation m and translation offset."""
    g.bm.verts.ensure_lookup_table()
    start = len(g.bm.verts)
    build(g)
    g.bm.verts.ensure_lookup_table()
    for v in list(g.bm.verts)[start:]:
        v.co = m @ v.co + V(offset)


def square(g, a0, a1, z0, z1, colour, bevel=0.0):
    annulus(g, a0 * math.sqrt(2), a1 * math.sqrt(2), z0, z1, colour, 4, PI / 4, bevel)


def block(g, half, z0, z1, colour, bevel=0.0):
    bx(g, (0, 0, (z0 + z1) / 2), (half * 2, half * 2, z1 - z0), colour, bevel)


def octa(g, apo, z0, z1, colour, bevel=0.0):
    slab(g, [(p[0], p[1]) for p in ngon(apo / C22, 8, 0, PI / 8)], z0, z1, colour, bevel)


def arming_sword(g, length, width):
    """Upright sword from z 0 (pommel end) to z length (point), flat in XZ; wine grip, gold furniture."""
    diamond(g, (0, 0, 0.3), width * 0.42, 0.34, width * 0.32, GOLD)
    turned(g, [(width * 0.17, 0.5), (width * 0.21, 1.05), (width * 0.17, 1.65)], WINE, 8)
    turned(g, [(width * 0.25, 1.0), (width * 0.25, 1.14)], GOLD, 8)
    w = width
    plate(g, [(-w * 1.45, 2.05), (-w * 1.15, 1.6), (0, 1.5), (w * 1.15, 1.6), (w * 1.45, 2.05), (w * 0.6, 1.98), (0, 2.25), (-w * 0.6, 1.98)],
          -w * 0.27, w * 0.27, GOLD, 0.05)
    loft(g, [blade_section(*s) for s in ((1.9, w, w * 0.32, 0), (2.7, w, w * 0.32, 1), (length - 1.0, w * 0.86, w * 0.27, 1), (length, 0.07, 0.06, 0))],
         STEEL, 0.0, BLADE_STRIP)
    for face in (-1, 1):
        diamond(g, (0, face * w * 0.3, 1.86), w * 0.2, w * 0.24, 0.07, TRIM[0], (0, face, 0))


# ---------------------------------------------------------------- fountain
def fountain():
    g, glow = group("Square_Fountain"), group("Square_Fountain_Glow")
    octring(g, 6.3, 7.72, 0.0, 0.42, STONE_D[1])
    octslabs(g, 7.0, 8.0, 0.02, 0.55, 3, [STONE_D[0], STONE_D[2], STONE_D[1]], 0.08, 0.1)
    octa(g, 6.4, 0.03, 0.7, STONE_D[2])
    octring(g, 6.02, 6.92, 0.5, 2.3, STONE[1])
    octslabs(g, 5.82, 7.22, 2.22, 2.85, 2, [TRIM[0], TRIM[1]], 0.06, 0.13)
    octring(g, 6.82, 7.12, 0.52, 0.86, STONE_D[0], 0.06)
    for k in range(8):
        n = side_pt(k, 1, 0, 0)
        yaw = k * PI / 4 + PI / 2
        bx(g, side_pt(k, 6.94, 0, 1.58), (3.7, 0.16, 1.02), STONE_D[0], 0.05, yaw=yaw)
        for s in (-1, 1):
            bx(g, side_pt(k, 7.02, s * 0.6, 1.58), (0.24, 0.2, 1.14), TRIM[1], 0.05, yaw=yaw)
        diamond(g, side_pt(k, 7.06, 0, 1.58), 0.8, 0.4, 0.1, GOLD, n)
        for s in (-1, 1):
            diamond(g, side_pt(k, 7.04, s * 0.33, 1.58), 0.2, 0.2, 0.09, TRIM[0], n)
        a = k * PI / 4 + PI / 8
        cx, cy = 6.95 / C22 * math.cos(a), 6.95 / C22 * math.sin(a)
        bx(g, (cx, cy, 1.535), (0.85, 0.95, 2.13), STONE[3], 0.14, yaw=a)
        turned(g, [(0.5, 2.6), (0.56, 2.95), (0.4, 3.08)], STONE[0], 8, cx, cy, bevel=0.05)
        turned(g, [(0.2, 3.02), (0.34, 3.3), (0.12, 3.52)], GOLD, 8, cx, cy)

    octring(glow, 2.45, 6.06, 1.7, 2.02, WATER)
    for r in (3.5, 4.9):
        annulus(glow, r, r + 0.12, 1.96, 2.07 if r < 4 else 2.06, CRYSTAL, 32)

    octa(g, 2.75, 0.62, 1.5, STONE_D[0], 0.14)
    octa(g, 2.5, 1.44, 2.45, STONE[0], 0.1)
    octa(g, 2.72, 2.38, 2.8, TRIM[0], 0.12)
    for k in range(8):
        n = side_pt(k, 1, 0, 0)
        diamond(g, side_pt(k, 2.5, 0, 2.2), 0.42, 0.18, 0.09, GOLD, n)
    turned(g, [(1.9, 2.75), (1.5, 3.2), (1.25, 4.3), (1.5, 4.8)], STONE[2], 8, bevel=0.07)
    turned(g, [(1.5, 3.5), (1.55, 3.6), (1.45, 3.78)], GOLD, 8)
    turned(g, [(1.5, 4.7), (2.35, 5.15), (2.95, 5.55)], STONE[1], 8, bevel=0.08)
    octring(g, 2.45, 3.02, 5.48, 5.92, TRIM[1], 0.1)
    octring(glow, 1.55, 2.5, 5.45, 5.74, WATER)
    for k in range(8):
        n = side_pt(k, 1, 0, 0)
        diamond(g, side_pt(k, 3.02, 0, 5.7), 0.24, 0.16, 0.08, GOLD, n)
    turned(g, [(1.8, 5.45), (1.8, 6.15), (2.05, 6.35), (2.05, 6.65), (1.55, 6.85)], STONE[0], 8, bevel=0.08)
    turned(g, [(1.86, 5.95), (1.92, 6.02), (1.86, 6.12)], GOLD, 8)

    for k in range(4):
        a = -PI / 2 + k * PI / 2
        d, side = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        yaw = a + PI / 2
        c = d * 2.0
        bx(g, (c.x, c.y, 3.6), (0.95, 0.7, 0.78), GOLD, 0.16, yaw=yaw)
        bx(g, ((d * 2.41).x, (d * 2.41).y, 3.5), (0.44, 0.22, 0.3), IRON, 0.05, yaw=yaw)
        for s in (-1, 1):
            p = c + d * 0.36 + side * s * 0.24
            diamond(g, (p.x, p.y, 3.78), 0.11, 0.09, 0.07, NAVY, d)
        taper(glow, [d * r + UP * z for r, z in ((2.38, 3.5), (3.2, 3.82), (4.0, 3.6), (4.6, 2.85), (4.9, 1.86))],
              [0.1, 0.13, 0.12, 0.11, 0.18], WATER, 6)
        dd = Matrix.Rotation(PI / 4, 3, "Z") @ d
        taper(glow, [dd * r + UP * z for r, z in ((2.98, 5.7), (3.3, 5.66), (3.66, 5.1), (3.86, 3.9), (3.96, 1.86))],
              [0.11, 0.14, 0.13, 0.12, 0.2], WATER, 6)

    for k in range(4):
        a = PI / 4 + k * PI / 2
        x, y = math.cos(a) * 4.3, math.sin(a) * 4.3
        turned(g, [(0.82, 0.64), (0.82, 1.55), (0.66, 1.85), (0.66, 2.2), (0.8, 2.34), (0.8, 2.5), (0.45, 2.66)], STONE[0], 8, x, y)
        turned(g, [(0.7, 1.93), (0.73, 2.0), (0.7, 2.1)], GOLD, 8, x, y)
        m = Matrix.Rotation(a + PI / 2, 3, "Z") @ Matrix.Rotation(PI, 3, "X")
        moved(g, m, (x, y, 5.5), lambda gg: arming_sword(gg, 3.1, 0.6))

    # pinwheel offset lets the four blades cross without cutting through each other
    for k in range(4):
        rot = Matrix.Rotation(k * PI / 2 + PI / 4, 3, "Z")
        foot, tip = V((2.2, 0.42, 6.1)), V((-1.25, 0.42, 10.75))
        axis = (tip - foot).normalized()
        flat = V((0, 1, 0))
        xdir = flat.cross(axis).normalized()
        m = rot @ Matrix((xdir, flat, axis)).transposed()
        moved(g, m, rot @ foot, lambda gg: arming_sword(gg, (tip - foot).length, 0.95))
        for face in (-1, 1):
            for z in (2.9, 3.7):
                moved(glow, m, rot @ foot, lambda gg: diamond(gg, (0, face * 0.15, z), 0.08, 0.4, 0.06, CRYSTAL, (0, face, 0)))
    turned(g, [(0.75, 6.75), (0.6, 7.3), (0.32, 7.6)], GOLD, 8, bevel=0.05)

    star(glow, (0, 0, 12.25), 1.75, 0.72, 0.8, CRYSTAL, 8, -PI / 2)
    star(glow, (0, 0, 12.25), 1.36, 0.58, 0.72, TEAL[3], 8, 0.0)
    gem(glow, (0, 0, 12.05), 0.62, 1.5, TEAL[0], 8, PI / 8)
    for k in range(4):
        a = k * PI / 2
        gem(glow, (math.cos(a) * 2.05, math.sin(a) * 2.05, 11.15 + 0.3 * (k % 2)), 0.2, 0.75, CRYSTAL, 4)


# ---------------------------------------------------------------- lamp
def lamp():
    g, glow = group("Square_Lamp"), group("Square_Lamp_Glow")
    octa(g, 1.3, 0.0, 0.42, STONE_D[0], 0.1)
    turned(g, [(1.15, 0.36), (1.15, 0.8), (0.82, 1.1)], STONE[0], 8, bevel=0.08)
    turned(g, [(0.8, 1.0), (0.8, 1.55), (0.95, 1.7), (0.6, 1.95)], STONE[2], 8, bevel=0.07)
    for k in range(4):
        diamond(g, side_pt(k * 2, 1.08, 0, 0.6), 0.28, 0.18, 0.09, GOLD, side_pt(k * 2, 1, 0, 0))
    turned(g, [(0.5, 1.85), (0.36, 2.3), (0.28, 6.8), (0.42, 7.1)], IRON, 8, bevel=0.03)
    for z in (2.35, 4.6, 6.6):
        turned(g, [(0.36, z), (0.48, z + 0.12), (0.36, z + 0.24)], GOLD, 8)
    for lean, y in ((-1, -0.36), (1, 0.36)):
        m = Matrix.Rotation(lean * RAD(34), 3, "Y")
        moved(g, m, V((0, y, 4.3)) - m @ V((0, 0, 2.3)), lambda gg: arming_sword(gg, 5.0, 0.6))
    for face in (-1, 1):
        plate(g, [(-0.55, 4.75), (0.55, 4.75), (0.5, 4.05), (0, 3.55), (-0.5, 4.05)], face * 0.44, face * 0.66, GOLD, 0.06)
        plate(g, [(-0.37, 4.6), (0.37, 4.6), (0.33, 4.12), (0, 3.8), (-0.33, 4.12)], face * 0.6, face * 0.73, WINE, 0.03)

    plate(g, [(-1.45, 7.85), (-0.95, 7.1), (0, 6.9), (0.95, 7.1), (1.45, 7.85), (0.7, 7.55), (-0.7, 7.55)], -0.3, 0.3, GOLD, 0.08)
    for s in (-1, 1):
        diamond(g, (s * 1.43, 0, 7.92), 0.18, 0.26, 0.24, GOLD)
    turned(g, [(0.4, 7.35), (0.95, 7.8), (1.05, 8.0), (1.05, 8.18), (0.8, 8.3)], IRON, 8, bevel=0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            taper(g, [(sx * r, sy * r, z) for r, z in ((0.5, 8.15), (0.78, 8.9), (0.8, 9.8), (0.58, 10.55))], [0.11, 0.1, 0.1, 0.11], IRON, 5)
    square(g, 0.7, 0.86, 8.55, 8.72, GOLD)
    gem(glow, (0, 0, 9.0), 0.6, 1.95, CRYSTAL, 6)
    loft(g, [[(sx * a, sy * a, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, z in ((0.98, 10.42), (1.02, 10.6), (0.45, 11.15), (0.22, 11.25))], IRON, 0.05)
    turned(g, [(1.0, 10.36), (1.0, 10.5)], GOLD, 8)
    turned(g, [(0.16, 11.15), (0.3, 11.4), (0.14, 11.55)], GOLD, 8)
    diamond(g, (0, 0, 11.7), 0.14, 0.36, 0.14, GOLD)


# ---------------------------------------------------------------- planter
def planter():
    g = group("Square_Planter")
    block(g, 2.5, 0.0, 0.4, STONE_D[0], 0.09)
    square(g, 1.92, 2.28, 0.34, 2.1, STONE[0])
    square(g, 1.8, 2.5, 2.02, 2.5, TRIM[0], 0.11)
    block(g, 1.94, 0.36, 1.98, TIMBER_D[1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(g, (sx * 2.18, sy * 2.18, 1.2), (0.6, 0.6, 1.9), STONE[1], 0.12)
            bx(g, (sx * 2.2, sy * 2.2, 2.34), (0.66, 0.66, 0.54), STONE[2], 0.12)
            diamond(g, (sx * 2.2, sy * 2.2, 2.76), 0.22, 0.2, 0.22, GOLD)
    for k in range(4):
        rot = Matrix.Rotation(k * PI / 2, 3, "Z")

        def face(gg):
            bx(gg, (0, -2.3, 1.22), (2.9, 0.14, 1.2), STONE_D[1], 0.05)
            diamond(gg, (0, -2.39, 1.22), 0.95, 0.38, 0.1, GOLD)
            diamond(gg, (0, -2.48, 1.22), 0.26, 0.26, 0.09, NAVY)
            for s in (-1, 1):
                diamond(gg, (s * 1.18, -2.39, 1.22), 0.18, 0.3, 0.08, TRIM[0])
        moved(g, rot, (0, 0, 0), face)

    leaves = random.Random(5)
    turned(g, [(1.2, 1.9), (1.36, 2.15), (1.36, 2.95), (1.1, 3.2)], LAWN[1], 8, bevel=0.14)
    turned(g, [(0.5, 3.1), (0.82, 3.35), (0.86, 3.75), (0.55, 4.15), (0.18, 4.32)], LAWN[2], 8, phase=0.0, bevel=0.1)
    for i in range(16):
        a = i * 2 * PI / 16 + 0.2
        z = 2.3 + (i % 3) * 0.3
        blob(g, (math.cos(a) * 1.24, math.sin(a) * 1.24, z), 0.27, LAWN[(0, 2, 3)[i % 3]], 0.8, 1, leaves, 0.12)
    for i in range(6):
        a = i * 2 * PI / 6
        blob(g, (math.cos(a) * 0.72, math.sin(a) * 0.72, 3.55 + (i % 2) * 0.2), 0.24, LAWN[(1, 3)[i % 2]], 0.8, 1, leaves, 0.1)
    for i in range(12):
        a = i * 2 * PI / 12 + PI / 12
        rr = 1.62 if i % 2 else 1.5
        x, y = math.cos(a) * rr, math.sin(a) * rr
        turned(g, [(0.05, 1.9), (0.05, 2.53 + (i % 3) * 0.08)], LAWN[3], 6, x, y)
        z = 2.5 + (i % 3) * 0.08
        for j in range(5):
            b = j * 2 * PI / 5 + i
            blob(g, (x + math.cos(b) * 0.17, y + math.sin(b) * 0.17, z), 0.15, GOLD if i % 2 else TRIM[0], 0.6, 1)
        blob(g, (x, y, z + 0.06), 0.09, TRIM[1] if i % 2 else GOLD, 1.0, 1)


# ---------------------------------------------------------------- bench
def bench():
    g = group("Square_Bench")
    for s in (-1, 1):
        x = s * 2.95
        bx(g, (x, 0, 0.16), (0.95, 2.4, 0.32), STONE_D[0], 0.08)
        bx(g, (x, 0.0, 0.85), (0.66, 1.8, 1.2), STONE[0], 0.14)
        bx(g, (x, -0.02, 1.47), (0.82, 2.14, 0.24), TRIM[1], 0.07)
        diamond(g, (x, -0.92, 0.85), 0.2, 0.4, 0.09, GOLD)
        diamond(g, (x + s * 0.34, 0, 0.85), 0.45, 0.34, 0.09, GOLD, (s, 0, 0))
        bx(g, (x, 0.86, 2.5), (0.6, 0.5, 2.0), STONE[1], 0.13)
        turned(g, [(0.42, 3.42), (0.42, 3.62), (0.18, 3.86)], STONE_D[0], 8, x, 0.86, bevel=0.04)
        diamond(g, (x, 0.86, 3.98), 0.16, 0.2, 0.16, GOLD)
        # arm is a sword laid front to back: pommel forward, then grip and guard
        bx(g, (x, -0.6, 1.95), (0.42, 0.42, 0.85), STONE[2], 0.09)
        bar(g, (x, -0.28, 2.44), (x, 0.72, 2.44), 0.46, 0.2, STEEL, 0.05)
        bar(g, (x, -0.2, 2.56), (x, 0.66, 2.56), 0.14, 0.08, FULLER)
        bx(g, (x, -0.38, 2.45), (1.0, 0.26, 0.36), GOLD, 0.08)
        for t in (-1, 1):
            diamond(g, (x + t * 0.52, -0.38, 2.45), 0.14, 0.2, 0.14, GOLD)
        bar(g, (x, -0.45, 2.45), (x, -1.02, 2.45), 0.28, 0.28, WINE, 0.08)
        for y in (-0.65, -0.86):
            bar(g, (x, y, 2.45), (x, y - 0.08, 2.45), 0.34, 0.34, GOLD, 0.05)
        diamond(g, (x, -1.14, 2.45), 0.26, 0.27, 0.2, GOLD)
    for i, (y, w) in enumerate(((-0.78, 0.6), (-0.12, 0.6), (0.52, 0.52))):
        bx(g, (0, y, 1.68), (6.2, w, 0.24), TIMBER[i], 0.06)
        for s in (-1, 1):
            diamond(g, (s * 2.45, y, 1.8), 0.1, 0.1, 0.05, IRON, (0, 0, 1))
    bx(g, (0, -0.1, 1.3), (5.4, 0.24, 0.3), TIMBER_D[0], 0.05)
    for i, z in enumerate((2.38, 2.99)):
        bx(g, (0, 0.86, z), (5.4, 0.22, 0.52), TIMBER[(i + 1) % 3], 0.06)
    bx(g, (0, 0.86, 3.4), (5.42, 0.36, 0.24), TIMBER_D[1], 0.07)
    plate(g, [(-0.95, 3.45), (-0.5, 3.66), (0, 3.98), (0.5, 3.66), (0.95, 3.45)], 0.7, 1.02, TRIM[0], 0.05)
    diamond(g, (0, 0.68, 3.62), 0.2, 0.24, 0.08, GOLD)
    plate(g, [(-0.5, 3.05), (0.5, 3.05), (0.45, 2.55), (0, 2.2), (-0.45, 2.55)], 0.66, 0.78, GOLD, 0.04)
    diamond(g, (0, 0.62, 2.68), 0.2, 0.3, 0.08, WINE)


# ---------------------------------------------------------------- bollard
def bollard():
    g, glow = group("Square_Bollard"), group("Square_Bollard_Glow")
    octa(g, 0.7, 0.0, 0.34, STONE_D[0], 0.08)
    turned(g, [(0.66, 0.28), (0.55, 0.55), (0.55, 2.05)], STONE[0], 8, bevel=0.05)
    turned(g, [(0.6, 1.9), (0.66, 1.96), (0.66, 2.18), (0.6, 2.24)], IRON, 8)
    turned(g, [(0.5, 2.18), (0.5, 2.4), (0.68, 2.55), (0.68, 2.72), (0.36, 2.9)], TRIM[0], 8, bevel=0.05)
    diamond(g, (0, 0, 2.94), 0.24, 0.13, 0.24, GOLD, (0, 0, 1))
    face = 0.55 * C22
    for k in range(4):
        rot = Matrix.Rotation(k * PI / 2, 3, "Z")

        def stud(gg):
            diamond(gg, (0, -0.66 * C22 - 0.01, 2.07), 0.09, 0.09, 0.06, GOLD)

        def rune(gg):
            y = -face - 0.025
            bar(gg, (0, y, 0.82), (0, y, 1.66), 0.09, 0.08, CRYSTAL)
            bar(gg, (-0.014, y - 0.008, 1.38), (0.17, y - 0.008, 1.57), 0.085, 0.08, CRYSTAL)
            bar(gg, (0.014, y - 0.015, 1.14), (-0.17, y - 0.015, 1.33), 0.085, 0.08, CRYSTAL)
            diamond(gg, (0, y - 0.02, 0.7), 0.08, 0.1, 0.05, CRYSTAL)
        moved(g, rot, (0, 0, 0), stud)
        moved(glow, rot, (0, 0, 0), rune)


fountain()
lamp()
planter()
bench()
bollard()

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit") or bpy.data.collections.new("fae_kit")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
OBJS = {}
for name, g in MADE.items():
    bmesh.ops.dissolve_degenerate(g.bm, dist=0.0005, edges=g.bm.edges[:])
    OBJS[name] = g.build(coll)
# the star crystal and its shards hover on purpose
OBJS["Square_Fountain_Glow"]["kit_float_ok"] = True
OBJS["Square_Lamp_Glow"]["kit_float_ok"] = True

import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("kit_check", ART + r"\kit_check.py")
kc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kc)

FAILED, total = [], 0
for o in OBJS.values():
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    total += tris
    co = [v.co for v in o.data.vertices]
    size = [max(c[i] for c in co) - min(c[i] for c in co) for i in range(3)]
    flipped, closed = kc.inside_out(o)
    faces, edges = kc.degenerate(o)
    cop, islands = kc.coplanar(o)
    opened = kc.open_edges(o)["open_edges"]
    print(f"CHECK {o.name} tris={tris} size={size[0]:.2f},{size[1]:.2f},{size[2]:.2f} zmin={min(c.z for c in co):.3f} "
          f"islands={islands} insideout={flipped}/{closed} zero={faces},{edges} coplanar={len(cop)} open={opened}")
    for d in sorted(cop.values(), key=lambda d: -d["area"])[:6]:
        print("   coplanar at", d["at"], round(d["area"], 3))
    if tris > 10000 or flipped or faces or edges or cop or opened:
        FAILED.append(o.name)
for names in (["Square_Fountain", "Square_Fountain_Glow"], ["Square_Lamp", "Square_Lamp_Glow"], ["Square_Planter"],
              ["Square_Bench"], ["Square_Bollard", "Square_Bollard_Glow"]):
    r = kc.floating([OBJS[n] for n in names])
    print("GROUND", names[0], "floating", r["floating"], "ground_z", r.get("ground_z"), r["floating_top"][:3])
    if not r["ok"]:
        FAILED.append(names[0] + " floating")
if total > 40000:
    FAILED.append("kit budget")
print("CHECK total tris", total, "FAILED", FAILED)
SOLIDS = None
