"""City of Aster main monument kit: stepped dais, greatsword in a split rock, rune rings, plaque, lamps, gate statue
plinths and the castle lawn arcane circle. Every object is built at the origin (pivot at the centre of its base, front
facing -Y); parts of one assembly share that origin. <Name>_Glow objects become Neon.
blender.exe -b --factory-startup --python art/build.py -- monument"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\dground_lib.py").read(), globals())
STEEL, EDGE, FULLER = STONE[2], TRIM[0], STONE_D[2]
rnd = random.Random(4120)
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


# ---------------------------------------------------------------- dais and steps
def dais():
    g, s = group("Monument_Dais"), group("Monument_Steps")

    octring(s, 10.0, 14.7, 0.0, 0.7, STONE_D[1])
    octslabs(s, 14.55, 14.88, 0.02, 0.66, 4, [STONE[0], STONE[3], STONE[1]], 0.12, 0.0)
    octslabs(s, 12.5, 15.0, 0.62, 1.0, 5, [STONE[2], STONE[0], STONE[4], STONE[1]], 0.09, 0.09, stagger=0.35)
    octring(s, 10.02, 12.3, 0.6, 1.7, STONE_D[0])
    octslabs(s, 12.15, 12.48, 0.96, 1.66, 3, [STONE[1], STONE[4], STONE[0]], 0.12, 0.0)
    octslabs(s, 10.05, 12.6, 1.62, 2.0, 4, [STONE[4], STONE[2], STONE[1], STONE[3]], 0.09, 0.09, stagger=0.35)
    for k in range(8):
        for apo, z in ((14.88, 0.33), (12.48, 1.31)):
            n = side_pt(k, 1, 0, 0)
            diamond(s, side_pt(k, apo, 0, z), 0.42, 0.24, 0.09, GOLD, n)
            for u in (-0.5, 0.5):
                diamond(s, side_pt(k, apo, u, z), 0.16, 0.16, 0.07, TRIM[1], n)

    slab(g, [(p[0], p[1]) for p in ngon(10.0 / C22, 8, 0, PI / 8)], 0.0, 2.72, STONE_D[2])
    for k in range(8):
        n = side_pt(k, 1, 0, 0)
        yaw = k * PI / 4 + PI / 2
        for u, width in ((-0.62, 1.9), (0.0, 3.1), (0.62, 1.9)):
            c = side_pt(k, 10.04, u, 2.36)
            bx(g, c, (width, 0.3, 0.56), STONE[(k + 1) % 5], 0.08, yaw=yaw)
            diamond(g, c + n * 0.17, 0.5 if u == 0 else 0.3, 0.19, 0.08, GOLD if u == 0 else TRIM[0], n)
        bx(g, side_pt(k, 10.08, 0.985, 2.36), (0.7, 0.5, 0.75), TRIM[1], 0.1, yaw=yaw + PI / 8)

    octslabs(g, 9.15, 10.38, 2.66, 3.1, 4, [TRIM[0], TRIM[1]], 0.06, 0.12)
    octslabs(g, 6.45, 9.12, 2.62, 3.0, 3, [STONE[0], STONE[2], STONE[4], STONE[1], STONE[3]], 0.08, 0.0)
    slab(g, [(p[0], p[1]) for p in ngon(6.42 / C22, 8, 0, PI / 8)], 2.6, 2.96, STONE_D[1])
    annulus(g, 6.02, 6.36, 2.9, 3.022, GOLD, 48)
    annulus(g, 4.35, 4.55, 2.9, 3.004, TRIM[0], 48)
    for i in range(8):
        a = i * PI / 4 + PI / 2
        d, side = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        long = i % 2 == 0
        tip, half, top = (6.2, 1.15, 3.058) if long else (4.2, 0.85, 3.034)
        base = d * 1.7
        for sgn, col in ((1, GOLD), (-1, NAVY if long else STONE_D[0])):
            tri = [(0, 0), (d.x * tip, d.y * tip), (base.x + side.x * half * sgn, base.y + side.y * half * sgn)]
            slab(g, tri, 2.91 if long else 2.93, top, col)
    slab(g, [(p[0], p[1]) for p in ngon(1.25, 16, 0)], 2.9, 3.08, GOLD, 0.05)
    slab(g, [(p[0], p[1]) for p in ngon(0.85, 16, 0, PI / 16)], 3.0, 3.11, NAVY, 0.03)
    for i in range(4):
        a = i * PI / 2
        slab(g, [(0.62 * math.cos(a + d), 0.62 * math.sin(a + d)) if d else (0.16 * math.cos(a), 0.16 * math.sin(a)) for d in (0, 0.5, -0.5)], 3.05, 3.13 + i * 0.001, TRIM[0])

    posts = [V((math.cos(PI / 8 + i * PI / 4), math.sin(PI / 8 + i * PI / 4), 0)) * (9.75 / C22) for i in range(8)]
    for p in posts:
        turned(g, [(0.62, 3.02), (0.62, 3.3), (0.46, 3.45), (0.4, 4.15), (0.58, 4.32), (0.58, 4.52), (0.3, 4.66)], STONE[2], 8, p.x, p.y, bevel=0.05)
        turned(g, [(0.5, 3.42), (0.5, 3.54)], GOLD, 8, p.x, p.y)
        diamond(g, (p.x, p.y, 4.92), 0.24, 0.36, 0.24, GOLD, p.normalized())
    for i in range(8):
        a, b = posts[i], posts[(i + 1) % 8]
        mid = (a + b) / 2
        if abs(mid.x) < 1:
            continue
        d = (b - a).normalized()
        a2, b2 = a + d * 0.35, b - d * 0.35
        bar(g, a2 + UP * 3.66, b2 + UP * 3.66, 0.34, 0.26, TRIM[1], 0.07)
        for j in (0.2, 0.5, 0.8):
            c = a2.lerp(b2, j)
            bx(g, (c.x, c.y, 3.31), (0.6 if j == 0.5 else 0.42, 0.26, 0.5), STONE[3], 0.07, yaw=math.atan2(d.y, d.x))


# ---------------------------------------------------------------- blade, rock, rings
def boulder(g, centre, radii, keep_x, seed, flat_z=0.0):
    r = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    lumps = [(V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.4, 1))).normalized(), r.uniform(0.72, 0.95)) for _ in range(13)]
    for v in bm.verts:
        p = v.co.normalized()
        # flat cleavage planes rather than noise, so it reads as broken stone
        k = min([1.0] + [h / p.dot(n) for n, h in lumps if p.dot(n) > 0.3])
        v.co = V((centre[0] + p.x * k * radii[0], centre[1] + p.y * k * radii[1], centre[2] + p.z * k * radii[2]))
    cuts = [((0, 0, flat_z), (0, 0, -1))]
    if keep_x:
        cuts.append(((keep_x * 0.22, 0, 0), (-keep_x, 0.0, -keep_x * 0.09)))
    for co, no in cuts:
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and len(e.link_faces) == 1]
        if edges:
            bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bmesh.ops.dissolve_degenerate(bm, dist=0.06, edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.index_update()
    verts = [v.co.copy() for v in bm.verts]
    faces, cols = [], []
    for f in bm.faces:
        faces.append(tuple(v.index for v in f.verts))
        nz = f.normal.z
        cols.append(shade(STONE_D[2], 0.66 if r.random() < 0.3 else 0.74) if nz > 0.55 else
                    shade(STONE_D[1], r.choice((0.48, 0.55, 0.62))) if nz > -0.1 else shade(STONE_D[1], 0.4))
    bm.free()
    solid(g, verts, faces, STONE_D[0], 0.0, cols)


def blade():
    g, glow = group("Monument_Blade"), group("Monument_Blade_Glow")

    octslabs(g, 4.3, 6.7, 0.0, 0.55, 2, [STONE[1], STONE[3], STONE[0]], 0.1, 0.12)
    slab(g, [(p[0], p[1]) for p in ngon(4.45 / C22, 8, 0, PI / 8)], 0.02, 0.5, STONE_D[0])
    octslabs(g, 5.45, 5.85, 0.5, 0.68, 2, [GOLD], 0.5, 0.04)
    boulder(g, (0.1, 0.0, 0.8), (5.2, 4.3, 4.4), -1, 11, 0.3)
    boulder(g, (-0.1, 0.1, 0.7), (4.8, 4.1, 3.7), 1, 29, 0.3)
    for x, y, rx, rz, seed in ((-4.6, -2.6, 1.5, 2.1, 3), (4.4, -3.1, 1.1, 1.3, 5), (4.9, 2.2, 1.7, 2.4, 8), (-4.0, 3.5, 1.3, 1.8, 13), (1.4, -4.6, 0.8, 0.9, 21)):
        boulder(g, (x, y, 0.75), (rx, rx * 0.85, rz), 0, seed, 0.42)
    for x, y, r, hg, z in ((0.05, -3.6, 0.36, 1.9, 1.9), (-0.15, -3.05, 0.26, 1.3, 3.2), (0.12, 3.6, 0.34, 1.6, 1.8), (-5.6, -0.6, 0.42, 2.2, 1.1),
                           (-5.3, 0.4, 0.27, 1.3, 1.0), (5.5, -0.6, 0.36, 1.8, 1.1), (3.0, -4.1, 0.24, 1.1, 0.7), (-2.4, -4.5, 0.3, 1.5, 0.8)):
        gem(glow, (x, y, z), r, hg, CRYSTAL, 6, rnd.random())
    for y in (-3.85, 3.75):
        taper(glow, [(0.0, y * 0.93, 0.7), (0.2, y, 1.8), (-0.1, y * 0.92, 2.9), (0.08, y * 0.68, 3.9)], [0.08, 0.15, 0.11, 0.05], CRYSTAL, 4)

    # (z, width, thickness, fuller)
    stations = [(0.7, 0.14, 0.1, 0.0), (2.8, 2.5, 0.7, 0.0), (5.4, 3.35, 0.86, 0.3), (7.4, 3.55, 0.96, 1.0), (14.0, 3.9, 1.02, 1.0),
                (20.0, 4.5, 1.08, 1.0), (21.6, 4.45, 1.08, 1.0), (22.8, 4.15, 1.1, 0.4), (25.2, 4.15, 1.1, 0.0)]
    loft(g, [blade_section(*s) for s in stations], STEEL, 0.0, BLADE_STRIP)

    def width_at(z):
        for (z0, w0, t0, _), (z1, w1, t1, _) in zip(stations, stations[1:]):
            if z0 <= z <= z1:
                k = (z - z0) / (z1 - z0)
                return w0 + (w1 - w0) * k, t0 + (t1 - t0) * k
        return stations[-1][1], stations[-1][2]

    for face in (-1, 1):
        for s in (-1, 1):
            pts = [(s * width_at(z)[0] * 0.245, face * (width_at(z)[1] / 2 + 0.012), z) for z in (4.2, 7.0, 14.0, 20.0, 21.6)]
            for a, b in zip(pts, pts[1:]):
                bar(g, V(a), V(b) + (V(b) - V(a)).normalized() * 0.04, 0.1, 0.075, GOLD, 0.0, (0, 1, 0))
        z = 8.0
        for i in range(8):
            w, t = width_at(z)
            y = face * (t / 2 - t * 0.3 + 0.045)
            kind = i % 4
            if kind == 0:
                diamond(glow, (0, y, z), 0.2, 0.48, 0.09, CRYSTAL, (0, face, 0))
            elif kind == 1:
                bar(glow, (0, y, z - 0.55), (0, y, z + 0.55), 0.1, 0.11, CRYSTAL)
                for dz in (-0.2, 0.3):
                    bar(glow, (-0.2, y + face * 0.012, z + dz + 0.2), (0.012, y + face * 0.012, z + dz), 0.1, 0.1, CRYSTAL)
                    bar(glow, (-0.012, y + face * 0.024, z + dz), (0.2, y + face * 0.024, z + dz + 0.2), 0.1, 0.1, CRYSTAL)
            elif kind == 2:
                for dz in (-0.28, 0.28):
                    diamond(glow, (0, y, z + dz), 0.15, 0.22, 0.08, CRYSTAL, (0, face, 0))
            else:
                for sg in (-1, 1):
                    bar(glow, (sg * 0.19, y + face * sg * 0.008, z - 0.34), (-sg * 0.19, y + face * sg * 0.008, z + 0.34), 0.1, 0.1, CRYSTAL)
            z += 1.62

        # ricasso sleeve
        y0, y1 = face * 0.48, face * 0.66
        plate(g, [(-2.3, 24.6), (-1.95, 22.2), (-1.0, 22.8), (0, 20.6), (1.0, 22.8), (1.95, 22.2), (2.3, 24.6)], y0, y1, GOLD, 0.06)
        plate(g, [(-1.15, 24.3), (-0.95, 23.2), (0, 21.9), (0.95, 23.2), (1.15, 24.3)], face * 0.6, face * 0.73, NAVY, 0.035)
        bar(g, (0, face * 0.77, 22.4), (0, face * 0.77, 24.0), 0.14, 0.1, EDGE, 0.02, (0, 1, 0))
        for s in (-1, 1):
            bar(g, (s * 0.02, face * 0.775, 23.1), (s * 0.68, face * 0.775, 23.8), 0.12, 0.1, EDGE, 0.02, (0, 1, 0))

    for s in (-1, 1):
        plate(g, [(s * x, z) for x, z in ((1.75, 18.1), (3.0, 18.9), (3.75, 20.4), (3.0, 19.95), (2.75, 20.9), (1.95, 20.3))], -0.3, 0.3, STEEL, 0.09)
        diamond(g, (s * 2.2, 0, 19.55), 0.3, 0.42, 0.45, GOLD, (0, 1, 0))
    for face in (-1, 1):
        for s in (-1, 1):
            w, t = width_at(5.9)
            bar(g, (0, face * (t / 2 + 0.05), 5.5), (s * w * 0.42, face * (t / 2 + 0.05 + (s + 1) * 0.006), 6.5), 0.24, 0.12, GOLD, 0.0, (0, 1, 0))

    for s, cloth in ((-1, WINE), (1, NAVY)):
        x = s * 4.55
        rows = [(25.0, 1.7, 0.0), (23.3, 1.75, -0.28), (21.4, 1.8, 0.12), (19.6, 1.85, 0.42), (17.9, 1.9, 0.22)]
        loft(g, [[(x + s * (25.0 - z) * 0.06 + dx * w / 2, y + dy, z) for dx, dy in ((-1, -0.07), (1, -0.07), (1, 0.07), (-1, 0.07))] for z, w, y in rows], cloth)
        end = x + s * 7.1 * 0.06
        for side in (-1, 1):
            plate(g, [(end + side * 0.95, 17.95), (end + side * 0.04, 17.95), (end + side * 0.7, 16.3)], 0.15, 0.29, cloth)
        for z, w, y in (rows[0], rows[-1]):
            cx = x + s * (25.0 - z) * 0.06
            bar(g, (cx - w / 2 - 0.15, y, z), (cx + w / 2 + 0.15, y, z), 0.3, 0.3, GOLD, 0.08, (0, 1, 0))
        for face in (-1, 1):
            c = V((x + s * 3.6 * 0.06, 0.12 + face * 0.2, 21.4))
            bar(g, c + V((0, 0, -1.1)), c + V((0, 0, 1.2)), 0.26, 0.1, EDGE, 0.0, (0, 1, 0))
            bar(g, c + V((-0.55, face * 0.032, 0.5)), c + V((0.55, face * 0.032, 0.5)), 0.2, 0.14, GOLD, 0.0, (0, 1, 0))
            diamond(g, c + V((0, face * 0.09, -0.3)), 0.4, 0.4, 0.07, GOLD, (0, face, 0))

    # crossguard
    plate(g, [(-2.3, 25.1), (-1.5, 24.0), (0, 23.6), (1.5, 24.0), (2.3, 25.1), (1.5, 26.3), (0, 26.9), (-1.5, 26.3)], -0.85, 0.85, GOLD, 0.16)
    for face in (-1, 1):
        ring = [(math.cos(i * PI / 6) * 1.2, 25.2 + math.sin(i * PI / 6) * 1.2) for i in range(12)]
        plate(g, ring, face * 0.8, face * 1.03, NAVY, 0.06)
        for i in range(12):
            a, b = ring[i], ring[(i + 1) % 12]
            bar(g, (a[0], face * 1.05, a[1]), (b[0], face * 1.05, b[1]), 0.22, 0.2, GOLD, 0.0, (0, 1, 0))
        diamond(glow, (0, face * 1.08, 25.2), 0.62, 0.88, 0.42, CRYSTAL, (0, face, 0))
        for i in range(4):
            a = PI / 4 + i * PI / 2
            diamond(g, (math.cos(a) * 1.62, face * 0.9, 25.2 + math.sin(a) * 1.05), 0.2, 0.2, 0.14, EDGE, (0, face, 0))
    for s in (-1, 1):
        path = [(1.9, 25.4), (3.2, 25.05), (4.6, 25.0), (5.7, 25.5), (6.35, 26.5), (6.2, 27.5), (5.45, 27.9), (4.85, 27.45), (5.05, 26.9)]
        taper(g, [(s * x, 0, z) for x, z in path], [0.82, 0.72, 0.62, 0.52, 0.44, 0.36, 0.28, 0.2, 0.1], GOLD, 8, 0.85)
        taper(g, [(s * x, 0, z) for x, z in ((2.2, 26.0), (3.4, 25.9), (4.4, 26.2), (4.7, 26.8))], [0.3, 0.24, 0.17, 0.08], EDGE, 6, 0.8)
        bar(g, (s * 2.9, 0, 24.55), (s * 3.25, 0, 25.85), 1.6, 0.42, EDGE, 0.08, (0, 1, 0))
        diamond(g, (s * 6.33, 0, 26.45), 0.34, 0.34, 0.62, EDGE, (0, 1, 0))
        for i, (x0, zz, ln, ang) in enumerate(((1.7, 24.3, 2.4, -38), (2.7, 24.55, 2.0, -48), (3.7, 24.6, 1.5, -58))):
            d = V((s * math.cos(RAD(ang)), 0, math.sin(RAD(ang))))
            p = V((s * x0, 0, zz))
            q = V((-d.z, 0, d.x)) * 0.36
            pts = [p + q, p + d * ln * 0.65 + q * 0.7, p + d * ln, p + d * ln * 0.55 - q * 0.8, p - q]
            thick = 0.34 - i * 0.05
            plate(g, [(v.x, v.z) for v in pts], -thick, thick, (EDGE, GOLD, EDGE)[i], 0.07)

    # grip and pommel
    turned(g, [(0.86, 26.5), (0.86, 27.0), (0.62, 27.2)], GOLD, 10, bevel=0.06)
    turned(g, [(0.6, 27.05), (0.7, 28.4), (0.58, 29.8)], WINE, 10)
    for turn in (0, 1):
        pts = []
        for i in range(29):
            k = i / 28
            a = turn * PI + k * PI * 5 * (1 if turn == 0 else -1)
            r = 0.68 + 0.08 * math.sin(k * PI)
            pts.append((math.cos(a) * r, math.sin(a) * r, 27.2 + k * 2.55))
        taper(g, pts, [0.11 + turn * 0.006] * 29, NAVY if turn == 0 else shade(WINE, 0.65), 4)
    turned(g, [(0.72, 28.25), (0.92, 28.4), (0.92, 28.55), (0.72, 28.7)], GOLD, 10)
    turned(g, [(0.62, 29.65), (0.95, 29.9), (0.95, 30.3), (0.7, 30.5)], GOLD, 10, bevel=0.06)
    hexa = [(math.cos(PI / 8 + i * PI / 4) * 1.55, 31.4 + math.sin(PI / 8 + i * PI / 4) * 1.4) for i in range(8)]
    plate(g, hexa, -0.62, 0.62, GOLD, 0.14)
    for face in (-1, 1):
        plate(g, [(x * 0.62, 31.4 + (z - 31.4) * 0.62) for x, z in hexa], face * 0.56, face * 0.77, NAVY, 0.05)
        diamond(glow, (0, face * 0.82, 31.4), 0.46, 0.66, 0.3, CRYSTAL, (0, face, 0))
        for i in range(4):
            a = i * PI / 2
            diamond(g, (math.cos(a) * 1.18, face * 0.66, 31.4 + math.sin(a) * 1.06), 0.17, 0.17, 0.12, EDGE, (0, face, 0))
    for s in (-1, 1):
        diamond(g, (s * 1.68, 0, 31.4), 0.55, 0.32, 0.32, EDGE, (0, 1, 0))
    turned(g, [(0.72, 32.55), (0.86, 32.85), (0.55, 33.05)], GOLD, 8)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        c, sn = math.cos(a), math.sin(a)
        taper(g, [(c * r, sn * r, z) for r, z in ((0.5, 32.85), (1.15, 33.25), (1.3, 33.9), (1.0, 34.55))], [0.24, 0.2, 0.15, 0.05], GOLD, 6)
    gem(glow, (0, 0, 33.55), 0.95, 2.6, CRYSTAL, 6)


RINGS = ((5.0, 27.0, "X", 0.0), (6.0, -23.0, "Y", 14.0), (7.0, 9.0, "X", -10.0))
RING_Z = 13.8


def rings():
    glow, frame = group("Monument_Rings_Glow"), group("Monument_RingFrame")
    for n, (r, tilt, axis, extra) in enumerate(RINGS):
        m = Matrix.Rotation(RAD(extra), 3, "Y" if axis == "X" else "X") @ Matrix.Rotation(RAD(tilt), 3, axis)
        c = V((0, 0, RING_Z))

        def at(a, rr, z=0.0):
            return c + m @ V((rr * math.cos(a), rr * math.sin(a), z))
        loft(glow, [[at(2 * PI * i / 72, rr, z) for rr, z in ((r - 0.09, -0.13), (r + 0.09, -0.13), (r + 0.09, 0.13), (r - 0.09, 0.13))] for i in range(72)], CRYSTAL, closed=True)
        for i in range(36):
            if i % 9 == 0:
                continue
            a = 2 * PI * i / 36 + n * 0.11
            if i % 3 == 0:
                diamond(glow, at(a, r + 0.34), 0.17, 0.3, 0.07, CRYSTAL, m @ UP)
            else:
                out = 0.36 if i % 2 else 0.24
                bar(glow, at(a, r + 0.02), at(a, r + out), 0.11, 0.1, CRYSTAL, 0.0, m @ UP)
        for i in range(4):
            a = i * PI / 2 + n * 0.11 + 0.012
            tang = m @ V((-math.sin(a), math.cos(a), 0))
            bar(frame, at(a, r) - tang * 0.42, at(a, r) + tang * 0.42, 0.38, 0.46, GOLD, 0.08, m @ UP)
            for s in (-1, 1):
                bar(frame, at(a, r) + tang * s * 0.45, at(a, r) + tang * s * 0.62, 0.48, 0.56, GOLD, 0.06, m @ UP)
            diamond(frame, at(a, r, -0.5), 0.2, 0.36, 0.2, GOLD, m @ V((math.cos(a), math.sin(a), 0)))
            diamond(frame, at(a, r, 0.38), 0.14, 0.2, 0.14, EDGE, m @ V((math.cos(a), math.sin(a), 0)))


# ---------------------------------------------------------------- plaque and lamps
PLATE_C = V((0, -0.15, 3.15))


def plaque():
    g = group("Monument_Plaque")
    bx(g, (0, 0, 0.28), (6.2, 2.8, 0.56), STONE_D[0], 0.14)
    bx(g, (0, 0, 0.7), (5.6, 2.3, 0.4), STONE[0], 0.1)
    bx(g, (0, 0.1, 1.45), (4.4, 1.5, 1.3), STONE[2], 0.08)
    for s in (-1, 1):
        bx(g, (s * 2.25, 0.05, 1.45), (0.7, 1.9, 1.34), STONE[1], 0.14)
        diamond(g, (s * 2.25, -0.95, 1.45), 0.2, 0.42, 0.1, GOLD)
    bx(g, (0, -0.68, 1.45), (2.8, 0.2, 0.8), STONE_D[1], 0.07)
    diamond(g, (0, -0.8, 1.45), 0.9, 0.3, 0.09, GOLD)
    bx(g, (0, 0.1, 2.22), (5.5, 2.1, 0.34), TRIM[0], 0.12)
    m = Matrix.Rotation(RAD(-38), 3, "X")

    def at(x, y, z):
        return PLATE_C + m @ V((x, y, z))
    bx(g, at(0, 0.12, 0), (5.3, 0.34, 2.45), TIMBER_D[0], 0.08, rot=m)
    bx(g, at(0, -0.09, 0), (4.7, 0.14, 1.9), GOLD, 0.03, rot=m)
    for s in (-1, 1):
        bx(g, at(0, -0.14, s * 1.07), (5.1, 0.28, 0.26), IRON, 0.07, rot=m)
        bx(g, at(s * 2.47, -0.15, 0), (0.28, 0.3, 2.34), IRON, 0.07, rot=m)
        for t in (-1, 1):
            diamond(g, at(s * 2.47, -0.33, t * 1.07), 0.26, 0.26, 0.14, GOLD, m @ FRONT)
    diamond(g, at(0, -0.3, 1.14), 0.62, 0.3, 0.14, GOLD, m @ FRONT)
    for s in (-1, 1):
        diamond(g, at(s * 0.82, -0.3, 1.1), 0.34, 0.14, 0.09, GOLD, m @ FRONT)
    bx(g, (0, 0.55, 2.7), (3.2, 0.7, 1.0), STONE_D[2], 0.1)


def lamps():
    for n in range(1, 5):
        g, glow = group(f"Monument_Lamp_{n}"), group(f"Monument_Lamp_{n}_Glow")
        turned(g, [(1.45, 0.0), (1.45, 0.35), (1.2, 0.55)], STONE_D[0], 8, bevel=0.08)
        turned(g, [(1.05, 0.5), (1.05, 0.95), (0.7, 1.25)], STONE[0], 8, bevel=0.07)
        turned(g, [(0.62, 1.2), (0.62, 1.45), (0.42, 1.75)], IRON, 8)
        for i in range(4):
            a = i * PI / 2
            taper(g, [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.92, 1.05), (0.72, 1.7), (0.36, 2.1), (0.14, 2.9))], [0.18, 0.15, 0.12, 0.08], IRON, 5)
        loft(g, [blade_section(*s) for s in ((1.4, 0.3, 0.24, 0), (2.6, 0.62, 0.36, 1), (6.6, 0.92, 0.42, 1), (7.5, 0.8, 0.42, 0))], IRON, 0.0,
             [TRIM[1], IRON, shade(IRON, 0.7), shade(IRON, 0.7), shade(IRON, 0.7), IRON, TRIM[1]] * 2)
        for face in (-1, 1):
            diamond(g, (0, face * 0.22, 6.55), 0.17, 0.42, 0.07, GOLD, (0, face, 0))
            for z in (3.6, 4.5, 5.4):
                diamond(glow, (0, face * 0.14, z), 0.09, 0.26, 0.05, CRYSTAL, (0, face, 0))
        plate(g, [(-0.75, 7.55), (0, 7.05), (0.75, 7.55), (0.55, 8.0), (-0.55, 8.0)], -0.34, 0.34, GOLD, 0.07)
        for face in (-1, 1):
            diamond(glow, (0, face * 0.36, 7.56), 0.2, 0.28, 0.12, CRYSTAL, (0, face, 0))
        for s in (-1, 1):
            taper(g, [(s * x, 0, z) for x, z in ((0.5, 7.65), (1.15, 7.5), (1.6, 7.72), (1.72, 8.2), (1.45, 8.42))], [0.27, 0.22, 0.17, 0.12, 0.06], IRON, 6, 0.85)
            diamond(g, (s * 1.72, 0, 8.05), 0.17, 0.17, 0.3, GOLD, (0, 1, 0))
        turned(g, [(0.3, 7.9), (0.36, 8.35), (0.29, 8.8)], WINE, 8)
        for z in (8.15, 8.5):
            turned(g, [(0.34, z), (0.42, z + 0.06), (0.34, z + 0.12)], GOLD, 8)
        turned(g, [(0.34, 8.75), (0.72, 9.0), (0.72, 9.18), (0.4, 9.3)], GOLD, 8, bevel=0.04)
        for i in range(4):
            a = PI / 4 + i * PI / 2
            taper(g, [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.5, 9.1), (0.95, 9.55), (0.98, 10.25), (0.62, 10.85))], [0.14, 0.12, 0.09, 0.04], IRON, 5)
        gem(glow, (0, 0, 10.08), 0.66, 2.3, CRYSTAL, 6)


# ---------------------------------------------------------------- gate statue plinths
def relief_sword(g, x, y, z0, z1, width, face, colour=EDGE):
    """Upright sword, point down, standing proud of a face at depth y; face is the outward direction (+-1 in y)."""
    h = z1 - z0
    gz = z0 + h * 0.72
    yb = y + face * 0.2
    plate(g, [(x, z0), (x - width / 2, z0 + h * 0.14), (x - width * 0.55, gz), (x + width * 0.55, gz), (x + width / 2, z0 + h * 0.14)], y, yb, colour, 0.05)
    bar(g, (x, yb + face * 0.02, z0 + h * 0.14), (x, yb + face * 0.02, gz - 0.15), width * 0.2, 0.08, FULLER, 0.0, (0, 1, 0))
    plate(g, [(x - width * 1.9, gz + 0.22), (x - width * 1.5, gz - 0.2), (x, gz - 0.05), (x + width * 1.5, gz - 0.2), (x + width * 1.9, gz + 0.22), (x, gz + 0.3)], y, y + face * 0.34, GOLD, 0.06)
    bar(g, (x, y + face * 0.14, gz + 0.2), (x, y + face * 0.14, z1 - h * 0.07), width * 0.45, 0.26, TIMBER_D[0], 0.05, (0, 1, 0))
    diamond(g, (x, y + face * 0.16, z1 - h * 0.05), width * 0.5, width * 0.55, 0.2, GOLD, (0, face, 0))


def plinths():
    for tag in ("A", "B"):
        name = "Gate_Plinth" + tag
        g, glow = group(name), group(name + "_Glow")
        bx(g, (0, 0, 0.4), (8.0, 8.0, 0.8), STONE_D[0], 0.18)
        loft(g, [[(sx * a, sy * a, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                 for a, z in ((3.8, 0.7), (3.8, 1.05), (3.3, 1.4), (3.3, 1.75), (3.0, 1.85))], STONE[0], 0.07)
        bx(g, (0, 0, 3.7), (5.7, 5.7, 3.9), STONE[2], 0.1)
        for sx in (-1, 1):
            for sy in (-1, 1):
                c = (sx * 2.82, sy * 2.82)
                bx(g, (c[0], c[1], 3.7), (0.95, 0.95, 3.88), STONE[1], 0.16)
                bx(g, (c[0], c[1], 2.02), (1.2, 1.2, 0.5), TRIM[0], 0.12)
                bx(g, (c[0], c[1], 5.36), (1.2, 1.2, 0.5), TRIM[0], 0.12)
        for k in range(4):
            yaw = k * PI / 2
            m = Matrix.Rotation(yaw, 3, "Z")
            at = lambda x, y, z: m @ V((x, y, z))
            bx(g, at(0, -2.9, 2.14), (4.4, 0.3, 0.34), TRIM[1], 0.08, yaw=yaw)
            bx(g, at(0, -2.9, 5.24), (4.4, 0.3, 0.34), TRIM[1], 0.08, yaw=yaw)
            for s in (-1, 1):
                bx(g, at(s * 2.04, -2.91, 3.69), (0.3, 0.28, 2.8), TRIM[1], 0.08, yaw=yaw)
            bx(g, at(0, -2.86, 3.69), (3.8, 0.12, 2.8), NAVY if (tag == "B") else WINE, yaw=yaw)
            for x in (-1.9, -0.63, 0.63, 1.9):
                bx(g, at(x, -3.5, 1.25), (0.5, 0.3, 0.3), TRIM[0], 0.07, yaw=yaw)
        if tag == "A":
            relief_sword(g, 0, -2.9, 1.95, 5.5, 0.62, -1)
            for s in (-1, 1):
                def at(deg, rr, y):
                    return V((s * math.cos(RAD(deg)) * rr, y, 3.6 + math.sin(RAD(deg)) * rr))
                stem = [at(d, 1.45, -3.0) for d in (-78, -50, -22, 6, 34)]
                taper(g, stem, [0.08, 0.08, 0.07, 0.06, 0.04], GOLD, 4, 0.7)
                for i, d in enumerate((-62, -38, -14, 10, 34)):
                    for k, (dr, dd) in enumerate(((0.36, 17), (-0.34, 15))):
                        p, q = at(d, 1.45, 0), at(d + dd, 1.45 + dr, 0)
                        side = V((q.z - p.z, 0, p.x - q.x)).normalized() * 0.15
                        mid = p.lerp(q, 0.5)
                        plate(g, [(v.x, v.z) for v in (p, mid + side, q, mid - side)], -2.92, -3.08 - k * 0.012 - (i % 2) * 0.006, GOLD)
            diamond(glow, (0, -3.3, 4.55), 0.19, 0.25, 0.14, CRYSTAL)
        else:
            turned(g, [(0.19, 1.95), (0.15, 4.5)], TIMBER[0], 8, 0, -3.1)
            turned(g, [(0.28, 2.0), (0.28, 2.25)], GOLD, 8, 0, -3.1)
            turned(g, [(0.2, 4.35), (0.36, 4.6)], GOLD, 8, 0, -3.1)
            star(g, (0, -3.12, 4.85), 0.95, 0.36, 0.2, GOLD, 5, -PI / 2)
            gem(glow, (0, -3.36, 4.85), 0.19, 0.55, CRYSTAL, 6)
            for s in (-1, 1):
                taper(g, [(s * x, -3.05, z) for x, z in ((0.12, 3.0), (0.9, 3.3), (1.25, 4.1), (1.05, 4.8), (0.75, 4.65))], [0.12, 0.14, 0.11, 0.08, 0.04], GOLD, 5, 0.7)
                diamond(g, (s * 1.3, -3.0, 2.7), 0.22, 0.22, 0.12, EDGE)
                diamond(g, (s * 1.45, -3.0, 4.9), 0.16, 0.16, 0.1, EDGE)
        # other three faces carry a smaller emblem each
        for k in (1, 2, 3):
            m = Matrix.Rotation(k * PI / 2, 3, "Z")
            start = len(g.bm.verts)
            if tag == "A":
                if k == 2:
                    ring = [(-1.0, 4.6), (1.0, 4.6), (0.9, 3.4), (0, 2.6), (-0.9, 3.4)]
                    plate(g, ring, -2.9, -3.1, GOLD, 0.07)
                    plate(g, [(x * 0.72, 3.75 + (z - 3.75) * 0.72) for x, z in ring], -3.07, -3.18, NAVY, 0.03)
                    diamond(g, (0, -3.22, 3.8), 0.24, 0.55, 0.1, EDGE)
                else:
                    for i, s in enumerate((-1, 1)):
                        d = V((s * 0.55, 0, 1)).normalized()
                        c = V((0, -3.02 - i * 0.12, 3.6))
                        bar(g, c - d * 0.75, c + d * 1.35, 0.26, 0.1, EDGE, 0.03, (0, 1, 0))
                        side = V((d.z, 0, -d.x))
                        bar(g, c - d * 0.75 - side * 0.5, c - d * 0.75 + side * 0.5, 0.2, 0.18, GOLD, 0.04, (0, 1, 0))
                        bar(g, c - d * 1.3, c - d * 0.7, 0.18, 0.14, TIMBER_D[0], 0.03, (0, 1, 0))
            else:
                n_pts = 4 if k == 2 else 6
                annulus_pts = [(math.cos(PI / 2 + i * PI / 8) * 1.05, 3.7 + math.sin(PI / 2 + i * PI / 8) * 1.05) for i in range(16)]
                for i in range(16):
                    a, b = annulus_pts[i], annulus_pts[(i + 1) % 16]
                    bar(g, (a[0], -3.0, a[1]), (b[0], -3.0, b[1]), 0.18, 0.16, GOLD, 0.0, (0, 1, 0))
                star(g, (0, -3.0, 3.7), 0.82, 0.3, 0.17, TRIM[0], n_pts, -PI / 2)
            g.bm.verts.ensure_lookup_table()
            for v in list(g.bm.verts)[start:]:
                v.co = m @ v.co
        # cornice and cap; flat 6 x 6 top at z 7
        loft(g, [[(sx * a, sy * a, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                 for a, z in ((3.05, 5.55), (3.35, 5.75), (3.35, 5.95), (3.75, 6.3), (3.75, 6.55), (3.45, 6.62))], TRIM[0], 0.07)
        bx(g, (0, 0, 6.79), (6.0, 6.0, 0.42), STONE[0], 0.09)
        for k in range(4):
            m = Matrix.Rotation(k * PI / 2, 3, "Z")
            for x in (-2.4, -1.2, 0, 1.2, 2.4):
                diamond(g, m @ V((x, -3.76, 6.42)), 0.34, 0.11, 0.08, GOLD, m @ FRONT)


# ---------------------------------------------------------------- arcane circle
def circle():
    g, glow = group("Circle_Floor"), group("Circle_Runes_Glow")
    slab(g, [(p[0], p[1]) for p in ngon(19.4, 64, 0)], 0.0, 0.46, STONE_D[1])

    def segs(r0, r1, z0, z1, n, colours, phase=0.0, gap=0.09, bevel=0.0):
        for i in range(n):
            a0, a1 = phase + 2 * PI * i / n, phase + 2 * PI * (i + 1) / n
            arc(g, r0, r1, a0 + gap / 2 / r1, a1 - gap / 2 / r1, z0, z1, colours[i % len(colours)], bevel, 4 if n < 20 else 3)

    segs(18.55, 20.0, 0.02, 0.6, 32, [TRIM[0], TRIM[1]], 0.0, 0.08, 0.18)
    segs(16.45, 18.52, 0.36, 0.6, 24, [STONE_D[0], STONE_D[2]], 0.05)
    segs(13.1, 16.4, 0.38, 0.6, 24, [STONE[0], STONE[2], STONE[4], STONE[1]], 0.18)
    segs(11.0, 13.05, 0.36, 0.6, 16, [STONE_D[2], STONE_D[0]], 0.0)
    segs(7.6, 10.95, 0.38, 0.6, 16, [STONE[3], STONE[1], STONE[2]], PI / 16)
    segs(4.3, 7.55, 0.38, 0.6, 8, [STONE[2], STONE[0]], 0.0)
    slab(g, [(p[0], p[1]) for p in ngon(4.26, 32, 0)], 0.36, 0.595, STONE_D[0], 0.06)

    tips = []
    for i in range(16):
        a = PI / 2 + i * PI / 8
        rr = (10.7 if i % 4 == 0 else 9.2) if i % 2 == 0 else 5.9
        tips.append((math.cos(a) * rr, math.sin(a) * rr))
    for i in range(0, 16, 2):
        for j, col in ((1, GOLD), (-1, NAVY)):
            slab(g, [(0, 0), tips[i], tips[(i + j) % 16]], 0.52, 0.645, col)
    for i in range(16):
        a, b = V((*tips[i], 0)), V((*tips[(i + 1) % 16], 0))
        d = (b - a).normalized() * 0.06
        z = 0.6 + (i % 2) * 0.008
        bar(glow, a - d + UP * z, b + d + UP * z, 0.2, 0.17, CRYSTAL)
    for r, w, z1 in ((10.98, 0.16, 0.655), (13.07, 0.18, 0.66), (16.43, 0.2, 0.655), (18.53, 0.16, 0.65)):
        annulus(glow, r - w / 2, r + w / 2, 0.52, z1, CRYSTAL, 48)

    def glyph(r, a, kind, size):
        out = V((math.cos(a), math.sin(a), 0))
        side = V((-out.y, out.x, 0))
        c = out * r

        def line(p, q, k):
            z = 0.6 + k * 0.009
            bar(glow, c + side * p[0] * size + out * p[1] * size + UP * z, c + side * q[0] * size + out * q[1] * size + UP * z, 0.15, 0.11, CRYSTAL)
        shapes = (
            [((0, -0.7), (0, 0.7)), ((0, 0.7), (0.45, 0.25)), ((0, 0.15), (0.45, -0.3))],
            [((-0.45, -0.7), (0, 0.7)), ((0, 0.7), (0.45, -0.7)), ((-0.25, -0.1), (0.25, -0.1))],
            [((0, -0.7), (0.45, 0)), ((0.45, 0), (0, 0.7)), ((0, 0.7), (-0.45, 0)), ((-0.45, 0), (0, -0.7))],
            [((-0.4, -0.7), (-0.4, 0.7)), ((-0.4, 0.7), (0.4, -0.1)), ((0.4, -0.1), (-0.4, -0.1))],
            [((0, -0.7), (0, 0.7)), ((-0.45, 0.4), (0, 0)), ((0, 0), (0.45, 0.4))],
        )
        for k, (p, q) in enumerate(shapes[kind % 5]):
            line(p, q, k)

    for i in range(24):
        glyph(12.02, 2 * PI * (i + 0.5) / 24, i * 2 + 1, 1.0)
    for i in range(32):
        a = 2 * PI * (i + 0.5) / 32
        if i % 4 == 0:
            annulus(glow, 0.42, 0.62, 0.52, 0.648, CRYSTAL, 12, cx=17.48 * math.cos(a), cy=17.48 * math.sin(a))
        else:
            glyph(17.48, a, i, 1.05)
    for i in range(8):
        a = i * PI / 4 + PI / 8
        c = (math.cos(a) * 14.75, math.sin(a) * 14.75)
        annulus(g, 0.95, 1.3, 0.52, 0.635, GOLD, 24, cx=c[0], cy=c[1])
        slab(g, [(p[0], p[1]) for p in ngon(0.93, 16, 0, 0, *c)], 0.52, 0.625, NAVY)
        slab(glow, [(c[0] + math.cos(a + j * PI / 4) * (0.8 if j % 2 == 0 else 0.25), c[1] + math.sin(a + j * PI / 4) * (0.8 if j % 2 == 0 else 0.25)) for j in range(8)], 0.55, 0.66, CRYSTAL)


def obelisk():
    g, glow = group("Circle_Obelisk"), group("Circle_Obelisk_Glow")
    turned(g, [(4.45, 0.0), (4.45, 0.75), (4.2, 1.0)], STONE_D[0], 8, bevel=0.14)
    turned(g, [(3.45, 0.9), (3.45, 1.85), (3.65, 2.0), (3.65, 2.22), (3.35, 2.3)], STONE[0], 8, bevel=0.07)
    turned(g, [(2.5, 2.2), (2.5, 2.95), (2.85, 3.2), (2.85, 3.5), (2.4, 3.65)], TRIM[1], 8, bevel=0.07)
    for k in range(8):
        n = side_pt(k, 1, 0, 0)
        diamond(g, side_pt(k, 3.45 * C22, 0, 1.45), 0.7, 0.3, 0.12, GOLD, n)
        diamond(g, side_pt(k, 2.5 * C22, 0, 2.6), 0.36, 0.24, 0.1, GOLD, n)
        p = V((math.cos(PI / 8 + k * PI / 4), math.sin(PI / 8 + k * PI / 4), 0)) * 4.05
        turned(g, [(0.3, 0.9), (0.3, 1.2), (0.42, 1.35), (0.26, 1.55)], TRIM[0], 8, p.x, p.y)
    for k in range(4):
        a = -PI / 2 + k * PI / 2
        c, s = math.cos(a), math.sin(a)
        m = Matrix.Rotation(a + PI / 4, 3, "Z")
        for outline, thick, col in ((((1.2, 3.45), (2.8, 3.45), (2.75, 3.95), (2.15, 4.3), (1.75, 5.3), (1.5, 6.9), (1.2, 6.2)), 0.22, STONE[1]),
                                    (((2.2, 4.2), (2.95, 3.55), (3.0, 4.15), (2.3, 4.6), (1.9, 5.5), (1.62, 6.95), (1.56, 6.6), (1.8, 5.25)), 0.29, GOLD)):
            extrude(g, outline, lambda r_, z: m @ V((r_, -thick, z)), lambda r_, z: m @ V((r_, thick, z)), col, 0.06)
    def rad(z):
        return 1.72 + (1.12 - 1.72) * (z - 3.5) / 8.3
    loft(g, [ngon(rad(z), 8, z, PI / 8) for z in (3.55, 11.8)], STONE[0], 0.08,
         [STONE[2], STONE[0], STONE[1], STONE[0]] * 2)
    for z, h_, grow in ((4.0, 0.5, 0.2), (7.55, 0.34, 0.17), (10.85, 0.5, 0.2)):
        turned(g, [(rad(z) + grow * 0.5, z - h_ / 2), (rad(z) + grow, z - h_ / 4), (rad(z) + grow, z + h_ / 4), (rad(z) + grow * 0.5, z + h_ / 2)], GOLD, 8, bevel=0.03)
    for k in (0, 2, 4, 6):
        n = side_pt(k, 1, 0, 0)
        for i, z in enumerate((4.95, 5.85, 6.75, 8.35, 9.25, 10.1)):
            c = side_pt(k, rad(z) * C22 + 0.02, 0, z)
            if i % 3 == 0:
                diamond(glow, c, 0.2, 0.34, 0.09, CRYSTAL, n)
            elif i % 3 == 1:
                diamond(glow, c + UP * 0.2, 0.3, 0.1, 0.08, CRYSTAL, n)
                diamond(glow, c - UP * 0.2, 0.18, 0.1, 0.08, CRYSTAL, n)
            else:
                diamond(glow, c, 0.09, 0.38, 0.08, CRYSTAL, n)
                for s in (-1, 1):
                    diamond(glow, side_pt(k, rad(z) * C22 + 0.02, s * 0.5, z), 0.07, 0.14, 0.07, CRYSTAL, n)

    turned(g, [(1.15, 11.6), (1.75, 12.05), (1.75, 12.25)], TRIM[0], 8, bevel=0.06)
    turned(g, [(1.2, 12.15), (1.35, 12.45), (1.0, 12.75)], STONE_D[0], 8)
    for i in range(16):
        a, b = 2 * PI * i / 16 + PI / 16, 2 * PI * (i + 1) / 16 + PI / 16
        bar(g, (math.cos(a) * 1.72, math.sin(a) * 1.72, 12.47), (math.cos(b) * 1.72, math.sin(b) * 1.72, 12.47), 0.26, 0.5, GOLD, 0.0)
    for i in range(8):
        a = 2 * PI * i / 8
        c, s = math.cos(a), math.sin(a)
        tall = i % 2 == 0
        top = 14.3 if tall else 13.55
        taper(g, [(c * 1.72, s * 1.72, 12.65), (c * 1.95, s * 1.95, 13.2), (c * 1.9, s * 1.9, top)], [0.3, 0.2, 0.03], GOLD, 4, 0.6)
        diamond(g, (c * 1.9, s * 1.9, 12.55), 0.2, 0.2, 0.12, NAVY, (c, s, 0))
    turned(g, [(0.55, 12.6), (0.62, 13.0), (0.34, 13.25)], GOLD, 8)
    loft(g, [blade_section(*s) for s in ((13.0, 1.0, 0.44, 0), (15.3, 1.2, 0.44, 1), (16.0, 0.95, 0.36, 1), (17.1, 0.06, 0.06, 0))], STEEL, 0.0, BLADE_STRIP)
    gem(glow, (0, 0, 18.4), 0.95, 2.8, CRYSTAL, 6)
    for i in range(4):
        a = i * PI / 2 + PI / 4
        gem(glow, (math.cos(a) * 1.55, math.sin(a) * 1.55, 17.7 + (i % 2) * 0.35), 0.22, 0.8, CRYSTAL, 4)


def benches():
    R = 17.2
    t = lambda d: RAD(90 + d)
    for n in range(1, 5):
        g = group(f"Circle_Bench_{n}")

        def a(r0, r1, d0, d1, z0, z1, col, bevel=0.08, seg=3):
            arc(g, r0, r1, t(d0), t(d1), z0, z1, col, bevel, seg, 0.0, -R)
        for i, (d0, d1) in enumerate(((-12.4, -4.25), (-4.1, 4.1), (4.25, 12.4))):
            a(R - 1.0, R + 1.0, d0, d1, 1.52, 2.0, TRIM[i % 2], 0.13, 3)
        a(R - 0.78, R + 0.78, -12.0, 12.0, 1.3, 1.56, GOLD, 0.0, 6)
        for d in (-7.9, 0.0, 7.9):
            a(R - 0.8, R + 0.8, d - 1.1, d + 1.1, 0.0, 0.34, STONE_D[0], 0.0, 1)
            a(R - 0.55, R + 0.6, d - 0.75, d + 0.75, 0.28, 1.36, STONE[0], 0.14, 1)
            p = V((math.cos(t(d)) * (R - 0.6), -R + math.sin(t(d)) * (R - 0.6), 0.82))
            diamond(g, p, 0.24, 0.36, 0.1, GOLD, (-math.cos(t(d)), -math.sin(t(d)), 0))
        for i in range(5):
            d0 = -12.0 + i * 4.8
            a(R + 0.55, R + 0.98, d0 + 0.2, d0 + 4.6, 1.95, 3.25, STONE[(i + n) % 5], 0.0, 2)
            d = d0 + 2.4
            if i != 2:
                nrm = V((-math.cos(t(d)), -math.sin(t(d)), 0))
                p = V((math.cos(t(d)) * (R + 0.54), -R + math.sin(t(d)) * (R + 0.54), 2.62))
                diamond(g, p, 0.62, 0.34, 0.1, STONE_D[1], nrm)
                diamond(g, p + nrm * 0.08, 0.24, 0.17, 0.08, GOLD, nrm)
        a(R + 0.42, R + 1.12, -12.3, 12.3, 3.18, 3.52, TRIM[0], 0.12, 6)
        cz = R + 0.77
        plate(g, [(-1.2, 3.45), (-0.62, 3.75), (0, 4.35), (0.62, 3.75), (1.2, 3.45)], -R + cz - 0.25, -R + cz + 0.25, TRIM[1], 0.08)
        star(g, (0, -R + cz - 0.3, 3.82), 0.44, 0.17, 0.14, GOLD, 4, -PI / 2)
        for s in (-1, 1):
            d = s * 13.1
            ct, st = math.cos(t(d)), math.sin(t(d))
            yaw = t(d) - PI / 2
            p = lambda r, z: (ct * r, -R + st * r, z)
            bx(g, p(R, 0.22), (1.0, 2.5, 0.44), STONE_D[0], 0.1, yaw=yaw)
            bx(g, p(R, 1.4), (0.78, 2.2, 2.0), STONE[1], 0.16, yaw=yaw)
            bx(g, p(R + 0.75, 2.85), (0.8, 0.74, 1.1), STONE[1], 0.12, yaw=yaw)
            side = V((-st, ct, 0))
            c = V(p(R - 0.78, 2.45))
            bar(g, c - side * 0.45, c + side * 0.45, 0.82, 0.82, TRIM[0], 0.25)
            diamond(g, V(p(R - 1.13, 1.4)), 0.22, 0.55, 0.09, GOLD, (-ct, -st, 0))
            turned(g, [(0.5, 3.35), (0.42, 3.6), (0.2, 3.72)], GOLD, 8, *p(R + 0.75, 0)[:2])
            diamond(g, p(R + 0.75, 3.95), 0.2, 0.3, 0.2, GOLD, (-ct, -st, 0))


dais()
blade()
rings()
plaque()
lamps()
plinths()
circle()
obelisk()
benches()

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit") or bpy.data.collections.new("fae_kit")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
OBJS = {}
for name, g in MADE.items():
    bmesh.ops.dissolve_degenerate(g.bm, dist=0.0005, edges=g.bm.edges[:])
    OBJS[name] = g.build(coll)
# the obelisk crystals and the rune rings hover on purpose
for name in ("Circle_Obelisk_Glow", "Monument_Rings_Glow", "Monument_RingFrame"):
    OBJS[name]["kit_float_ok"] = True

import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("kit_check", ART + r"\kit_check.py")
kc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kc)

ASSEMBLIES = [["Monument_Dais"], ["Monument_Steps"], ["Monument_Blade", "Monument_Blade_Glow"], ["Monument_Rings_Glow", "Monument_RingFrame"],
              ["Monument_Plaque"]] + [[f"Monument_Lamp_{n}", f"Monument_Lamp_{n}_Glow"] for n in (1,)] + \
             [["Gate_PlinthA", "Gate_PlinthA_Glow"], ["Gate_PlinthB", "Gate_PlinthB_Glow"], ["Circle_Floor", "Circle_Runes_Glow"],
              ["Circle_Obelisk", "Circle_Obelisk_Glow"], ["Circle_Bench_1"]]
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
    for d in sorted(cop.values(), key=lambda d: -d["area"])[:4]:
        print("   coplanar at", d["at"], round(d["area"], 3))
    if tris > 15000 or flipped or faces or edges or cop or opened:
        FAILED.append(o.name)
for names in ASSEMBLIES:
    if names[0] == "Monument_Rings_Glow":
        continue
    r = kc.floating([OBJS[n] for n in names])
    print("GROUND", names[0], "floating", r["floating"], "ground_z", r.get("ground_z"), r["floating_top"][:3])
    if not r["ok"]:
        FAILED.append(names[0] + " floating")
print("CHECK total tris", total, "FAILED", FAILED)
SOLIDS = None
