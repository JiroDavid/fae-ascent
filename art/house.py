"""Test house for the painted anime kit. Run inside Blender; 1 unit = 1 stud, front faces -Y."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

rng = random.Random(7)


def hexc(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (lin(int(h[0:2], 16) / 255), lin(int(h[2:4], 16) / 255), lin(int(h[4:6], 16) / 255), 1.0)


PLASTER = hexc("F6E6C8")
TIMBER = hexc("6E4330")
TIMBER_DARK = hexc("52301F")
STONE = [hexc(c) for c in ("A5A0B2", "918CA0", "B4ADBA", "8A879B")]
ROOF = [hexc(c) for c in ("3D72B8", "4683C4", "3565A6", "5292CC", "3A6BAE")]
DOOR = hexc("9A5435")
SHUTTER = hexc("3F8F7E")
METAL = hexc("3B3848")
LEAF = [hexc(c) for c in ("5FA548", "4C8E3E", "76B752")]
FLOWER = [hexc(c) for c in ("F27BA8", "FFD15C", "F6F1FF", "FF8A5C")]
GLOW = hexc("FFD592")

W, D = 17.0, 15.0  # ground floor footprint
BASE, G, U = 1.6, 8.6, 8.4  # plinth, ground storey, upper storey heights
JET = 0.7  # how far the upper floor juts out
EAVE = BASE + G + U
RISE, OVER, SIDE = 9.0, 2.0, 1.3

# kit.py runs this file with a dict called P to make variants
P = globals().get("P", {})
FLOORS = P.get("floors", 2)
RISE = P.get("rise", RISE)
ROOF = [hexc(c) for c in P["roof"]] if "roof" in P else ROOF
SHUTTER = hexc(P["shutter"]) if "shutter" in P else SHUTTER
PLASTER = hexc(P["plaster"]) if "plaster" in P else PLASTER
JET = JET if FLOORS > 1 else 0.0
EAVE = BASE + G + U * (FLOORS - 1)


class Group:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("col")

    def add(self, verts, faces, color, bevel=0.0):
        vs = [self.bm.verts.new(v) for v in verts]
        fs = [self.bm.faces.new([vs[i] for i in f]) for f in faces]
        bmesh.ops.recalc_face_normals(self.bm, faces=fs)
        if bevel > 0:
            edges = list({e for f in fs for e in f.edges})
            res = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1, affect="EDGES", profile=0.5)
            island, todo = set(res["faces"]), list(res["faces"])
            while todo:
                f = todo.pop()
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in island:
                            island.add(g)
                            todo.append(g)
            fs = list(island)
        for f in fs:
            for loop in f.loops:
                loop[self.col] = color

    def box(self, centre, size, color, rot=None, bevel=0.0):
        m = rot or Matrix.Identity(3)
        c = Vector(centre)
        h = Vector(size) / 2
        if min(size) < 0.6:
            bevel = 0.0
        verts = [c + m @ Vector((sx * h.x, sy * h.y, sz * h.z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        self.add(verts, faces, color, bevel)

    def beam(self, a, b, width, depth, color, out=(0, -1, 0), bevel=0.08):
        a, b = Vector(a), Vector(b)
        along = b - a
        length = along.length
        x = along.normalized()
        y = Vector(out)
        y = (y - x * y.dot(x)).normalized()
        z = x.cross(y)
        m = Matrix((x, y, z)).transposed()
        self.box((a + b) / 2, (length, depth, width), color, m, bevel)

    def prism(self, outline, y0, y1, color, bevel=0.0):
        """outline: (x, z) points, extruded from y0 to y1."""
        n = len(outline)
        verts = [Vector((x, y0, z)) for x, z in outline] + [Vector((x, y1, z)) for x, z in outline]
        faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        self.add(verts, faces, color, bevel)

    def blob(self, centre, radius, color, squash=1.0):
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=radius)
        c = Vector(centre)
        tmp.verts.ensure_lookup_table()
        verts = [c + Vector((v.co.x, v.co.y, v.co.z * squash)) for v in tmp.verts]
        faces = [tuple(v.index for v in f.verts) for f in tmp.faces]
        tmp.free()
        self.add(verts, faces, color)

    def build(self, collection):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        return obj


body, roof, glow = Group("House_Body"), Group("House_Roof"), Group("House_Glow")


# -- stone plinth: separate rounded blocks in two courses -------------------
def stone_run(a, b, z, height, out):
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    length = (b - a).length
    u = (b - a) / length
    d = 0.0
    while d < length - 0.01:
        w = min(rng.uniform(1.7, 2.9), length - d)
        if length - d - w < 1.0:
            w = length - d
        c = a + u * (d + w / 2) + Vector(out) * rng.uniform(0.0, 0.18)
        m = Matrix((u, -Vector(out), Vector((0, 0, 1)))).transposed()
        body.box((c.x, c.y, z + height / 2), (w - 0.1, 0.9, height - 0.08), rng.choice(STONE), m, 0.16)
        d += w


hw, hd = W / 2, D / 2
for z, h in ((0.0, 0.85), (0.85, 0.75)):
    stone_run((-hw - 0.2, -hd), (hw + 0.2, -hd), z, h, (0, -1, 0))
    stone_run((-hw - 0.2, hd), (hw + 0.2, hd), z, h, (0, 1, 0))
    stone_run((-hw, -hd + 0.5), (-hw, hd - 0.5), z, h, (-1, 0, 0))
    stone_run((hw, -hd + 0.5), (hw, hd - 0.5), z, h, (1, 0, 0))

# -- walls ------------------------------------------------------------------
body.box((0, 0, BASE + G / 2), (W - 0.2, D - 0.2, G), PLASTER, bevel=0.12)
def frame(y_front, y_back, half, z0, z1, braces):
    for y, out in ((y_front, (0, -1, 0)), (y_back, (0, 1, 0))):
        for x in (-half, half):
            body.beam((x, y, z0), (x, y, z1), 0.85, 0.6, TIMBER, out)
        for z in (z0 + 0.35, z1 - 0.35):
            body.beam((-half, y, z), (half, y, z), 0.7, 0.55, TIMBER, out)
        for x in braces:
            body.beam((x, y, z0), (x, y, z1), 0.55, 0.5, TIMBER, out)
    for x, out in ((-half, (-1, 0, 0)), (half, (1, 0, 0))):
        for z in (z0 + 0.35, z1 - 0.35):
            body.beam((x, y_front, z), (x, y_back, z), 0.7, 0.55, TIMBER, out)
        mid = (y_front + y_back) / 2
        body.beam((x, mid, z0), (x, mid, z1), 0.55, 0.5, TIMBER, out)


uf, ub, uh = -hd - JET, hd + JET, (W + JET) / 2
frame(-hd + 0.05, hd - 0.05, hw - 0.05, BASE, BASE + G, [])
for level in range(FLOORS - 1):
    z0 = BASE + G + U * level
    body.box((0, 0, z0 + U / 2), (W + JET, D + JET * 2, U), PLASTER, bevel=0.12)
    frame(uf, ub, uh, z0, z0 + U, [-2.6, 2.6])
    for s in (-1, 1):
        body.beam((s * uh, uf - 0.02, z0 + 0.6), (s * 2.9, uf - 0.02, z0 + 3.4), 0.45, 0.4, TIMBER)
if FLOORS > 1:
    for s in (-1, 1):
        body.beam((s * uh, -hd - 0.1, BASE + G - 1.8), (s * uh, uf, BASE + G), 0.5, 0.5, TIMBER_DARK, (s, 0, 0))
    for i in range(9):
        x = -hw + 0.8 + i * (W - 1.6) / 8
        body.box((x, -hd - JET / 2, BASE + G - 0.25), (0.55, JET + 0.5, 0.55), TIMBER_DARK, bevel=0.08)


# -- windows ----------------------------------------------------------------
def window(cx, cz, y, w, h, shutters=True, box=True, out=-1, axis="x"):
    def at(dx, dy, dz):
        if axis == "x":
            return (cx + dx, y + out * dy, cz + dz)
        return (y + out * dy, cx + dx, cz + dz)

    def size(sx, sy, sz):
        return (sx, sy, sz) if axis == "x" else (sy, sx, sz)

    normal = (0, out, 0) if axis == "x" else (out, 0, 0)
    glow.box(at(0, 0.08, 0), size(w, 0.16, h), GLOW)
    for dx in (-w / 2 - 0.15, w / 2 + 0.15):
        body.box(at(dx, 0.22, 0), size(0.34, 0.5, h + 0.6), TIMBER_DARK, bevel=0.06)
    body.box(at(0, 0.25, h / 2 + 0.2), size(w + 0.9, 0.55, 0.4), TIMBER_DARK, bevel=0.07)
    body.box(at(0, 0.38, -h / 2 - 0.2), size(w + 1.0, 0.85, 0.35), TIMBER, bevel=0.07)
    body.box(at(0, 0.2, 0), size(0.16, 0.2, h), TIMBER_DARK)
    body.box(at(0, 0.2, 0.15), size(w, 0.2, 0.16), TIMBER_DARK)
    if shutters:
        for side in (-1, 1):
            sx = side * (w / 2 + 0.95)
            body.box(at(sx, 0.22, 0), size(1.15, 0.22, h + 0.1), SHUTTER, bevel=0.07)
            for dz in (-h / 3, h / 3):
                body.box(at(sx, 0.37, dz), size(1.15, 0.12, 0.22), TIMBER_DARK)
    if box:
        body.box(at(0, 0.8, -h / 2 - 0.75), size(w + 0.4, 0.75, 0.6), DOOR, bevel=0.09)
        for i in range(11):
            dx = -w / 2 + i * w / 10
            body.blob(at(dx, 0.85 + rng.uniform(-0.1, 0.15), -h / 2 - 0.35), rng.uniform(0.28, 0.42), rng.choice(LEAF), 0.8)
        for i in range(8):
            dx = -w / 2 + 0.15 + i * (w - 0.3) / 7
            body.blob(at(dx, 1.15 + rng.uniform(-0.1, 0.1), -h / 2 - 0.2 + rng.uniform(-0.1, 0.2)), 0.17, rng.choice(FLOWER))
    _ = normal


for level in range(FLOORS - 1):
    z = BASE + G + U * level + 4.4
    for x in (-5.2, 5.2):
        window(x, z, uf, 2.5, 3.2)
    window(0, z, uf, 2.9, 3.4, shutters=False)
    for side in (-1, 1):
        window(0, z, side * uh, 2.4, 3.0, box=False, out=side, axis="y")
    for x in (-4.2, 4.2):
        window(x, z, ub, 2.4, 3.0, shutters=False, box=False, out=1)
window(4.3, BASE + 4.3, -hd + 0.1, 3.4, 3.6)
for side in (-1, 1):
    window(-2.8, BASE + 4.3, side * hw, 2.2, 3.0, box=False, out=side, axis="y")

# -- arched door with a stone surround --------------------------------------
def arch(cx, half, spring, z0, n=8):
    pts = [(cx - half, z0), (cx + half, z0), (cx + half, spring)]
    pts += [(cx + half * math.cos(math.pi * i / n), spring + half * math.sin(math.pi * i / n)) for i in range(1, n)]
    pts.append((cx - half, spring))
    return pts


DX, DH, spring = -4.0, 1.9, BASE + 3.9
body.prism(arch(DX, DH, spring, 0.9), -hd - 0.35, -hd + 0.2, DOOR, 0.08)
for i in range(-2, 3):
    top = spring + math.sqrt(max(0, DH * DH - (i * 0.7) ** 2)) - 0.25
    body.box((DX + i * 0.7, -hd - 0.37, (0.95 + top) / 2), (0.09, 0.08, top - 0.95), TIMBER_DARK)
for z in (2.0, spring - 0.2):
    body.box((DX - 0.5, -hd - 0.43, z), (2.6, 0.12, 0.3), METAL, bevel=0.04)
body.blob((DX + 1.2, -hd - 0.5, 3.5), 0.24, hexc("E8B64A"))
for i in range(9):
    a = math.pi * i / 8
    c = (DX + math.cos(a) * (DH + 0.45), -hd - 0.3, spring + math.sin(a) * (DH + 0.45))
    body.box(c, (0.85, 0.8, 0.95), rng.choice(STONE), Matrix.Rotation(math.pi / 2 - a, 3, "Y"), 0.14)
for side in (-1, 1):
    for k, z in enumerate((1.6, 2.75, 3.9, 5.0)):
        w = 0.95 if k % 2 else 0.75
        body.box((DX + side * (DH + 0.45), -hd - 0.3, z), (w, 0.8, 1.05), rng.choice(STONE), bevel=0.14)
body.box((DX, -hd - 1.3, 0.35), (5.6, 2.0, 0.7), STONE[2], bevel=0.18)
body.box((DX, -hd - 2.6, 0.17), (6.4, 1.2, 0.35), STONE[1], bevel=0.12)

# lantern on an iron arm
lx = DX + DH + 1.5
body.beam((lx, -hd, 7.6), (lx, -hd - 1.3, 7.6), 0.18, 0.18, METAL, (1, 0, 0), 0.03)
body.beam((lx, -hd, 6.7), (lx, -hd - 1.0, 7.5), 0.14, 0.14, METAL, (1, 0, 0), 0.02)
body.box((lx, -hd - 1.3, 7.25), (0.08, 0.08, 0.6), METAL)
glow.box((lx, -hd - 1.3, 6.45), (0.65, 0.65, 0.9), GLOW, bevel=0.1)
for dz, s in ((6.98, 0.95), (5.92, 0.75)):
    body.box((lx, -hd - 1.3, dz), (s, s, 0.18), METAL, bevel=0.05)


# -- roof: a swept curve with a flared eave, covered in shingles -------------
def roof_point(t, side):
    """t 0 at the eave, 1 at the ridge."""
    reach = D / 2 + JET + OVER
    y = side * reach * (1 - t)
    z = EAVE - 0.55 + RISE * (0.55 * t + 0.45 * t * t) + 0.9 * max(0.0, 1 - t / 0.16) ** 2
    return y, z


half_len = (W + JET) / 2 + SIDE
STEPS = 12
for side in (-1, 1):
    # solid deck under the shingles
    for i in range(STEPS):
        y0, z0 = roof_point(i / STEPS, side)
        y1, z1 = roof_point((i + 1) / STEPS, side)
        verts = [(x, y, z) for x in (-half_len + 0.2, half_len - 0.2) for y, z in ((y0, z0 - 0.45), (y1, z1 - 0.45), (y1, z1 - 0.1), (y0, z0 - 0.1))]
        faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        roof.add(verts, faces, TIMBER_DARK)
    ROWS = 10
    for r in range(ROWS):
        t0, t1 = r / ROWS, min(1.0, (r + 1.45) / ROWS)
        y0, z0 = roof_point(t0, side)
        y1, z1 = roof_point(t1, side)
        along = Vector((0, y1 - y0, z1 - z0))
        length = along.length
        u = along / length
        x_axis = Vector((1, 0, 0))
        normal = x_axis.cross(u)
        if normal.z < 0:
            normal = -normal
        x = -half_len - (0.75 if r % 2 else 0.0)
        while x < half_len - 0.05:
            w = rng.uniform(1.8, 2.3)
            a, b = max(x, -half_len), min(x + w, half_len)
            x += w
            if b - a < 0.35:
                continue
            base = Vector(((a + b) / 2, y0, z0))
            hw_s = (b - a) / 2 - 0.05
            lift = rng.uniform(0.0, 0.06)

            def p(sx, along_t, off):
                return base + x_axis * sx + u * along_t + normal * (off + lift)

            # rounded lower edge, lifted a little so each row casts onto the one below
            outline = [(-hw_s, 0.35), (-hw_s * 0.55, 0.0), (hw_s * 0.55, 0.0), (hw_s, 0.35), (hw_s, length), (-hw_s, length)]
            rise_at = [0.24, 0.3, 0.3, 0.24, 0.02, 0.02]
            verts = [p(sx, al, off) for (sx, al), off in zip(outline, rise_at)]
            verts += [p(sx, al, off - 0.18) for (sx, al), off in zip(outline, rise_at)]
            faces = [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)]
            faces += [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)]
            roof.add(verts, faces, rng.choice(ROOF))
    # fascia along the eave
    ye, ze = roof_point(0, side)
    roof.box((0, ye * 0.985, ze - 0.3), (half_len * 2, 0.35, 0.5), TIMBER, bevel=0.08)

# ridge caps
ry, rz = roof_point(1, 1)
n = 14
for i in range(n):
    x = -half_len + (i + 0.5) * half_len * 2 / n
    roof.box((x, 0, rz + 0.22), (half_len * 2 / n - 0.06, 1.0, 0.55), ROOF[2], bevel=0.2)
for s in (-1, 1):
    roof.blob((s * half_len, 0, rz + 0.75), 0.45, hexc("E8B64A"))

# gable walls, their timbers and curved bargeboards
for s in (-1, 1):
    xw = s * (W + JET) / 2
    pts = []
    for i in range(0, STEPS + 1):
        y, z = roof_point(i / STEPS, -1)
        if abs(y) <= D / 2 + JET:
            pts.append((y, z - 0.45))
    left = [(-(D / 2 + JET), EAVE)] + pts
    right = [(-y, z) for y, z in reversed(left)]
    outline = left + right[1:]
    verts = [Vector((xw - s * 0.5, y, max(z, EAVE))) for y, z in outline] + [Vector((xw, y, max(z, EAVE))) for y, z in outline]
    m = len(outline)
    faces = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]
    faces += [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)]
    body.add(verts, faces, PLASTER)
    body.beam((xw, 0, EAVE), (xw, 0, EAVE + RISE - 1.0), 0.6, 0.45, TIMBER, (s, 0, 0))
    body.beam((xw, -D / 2 - JET, EAVE + 0.1), (xw, D / 2 + JET, EAVE + 0.1), 0.65, 0.5, TIMBER, (s, 0, 0))
    body.beam((xw, -3.6, EAVE + 3.4), (xw, 3.6, EAVE + 3.4), 0.5, 0.45, TIMBER, (s, 0, 0))
    for q in (-1, 1):
        body.beam((xw, q * 5.4, EAVE + 0.3), (xw, q * 0.3, EAVE + 4.4), 0.45, 0.4, TIMBER, (s, 0, 0))
        for i in range(STEPS):
            y0, z0 = roof_point(i / STEPS, q)
            y1, z1 = roof_point((i + 1) / STEPS, q)
            roof.beam((s * (half_len + 0.05), y0, z0 - 0.15), (s * (half_len + 0.05), y1, z1 - 0.15), 0.75, 0.45, TIMBER, (s, 0, 0))

# chimney in staggered bricks
cx, cy = 5.2, 2.6
top = EAVE + RISE + 1.6
z = EAVE + 2.0
row = 0
while z < top:
    for dx in (-0.55, 0.55):
        for dy in (-0.55, 0.55):
            body.box((cx + dx + (0.08 if row % 2 else -0.08), cy + dy, z + 0.3), (1.06, 1.06, 0.56), rng.choice(STONE), bevel=0.09)
    z += 0.58
    row += 1
body.box((cx, cy, z + 0.2), (2.7, 2.7, 0.4), STONE[1], bevel=0.12)
for dx in (-0.5, 0.5):
    body.box((cx + dx, cy, z + 0.75), (0.55, 0.55, 0.75), DOOR, bevel=0.1)

# a shrub and a barrel by the door
for i in range(9):
    body.blob((6.9 + rng.uniform(-0.9, 0.9), -hd - 1.3 + rng.uniform(-0.5, 0.5), 0.7 + rng.uniform(-0.2, 0.7)), rng.uniform(0.55, 0.9), rng.choice(LEAF), 0.85)


def barrel(cx, cy, r, h, n=10):
    rings = [(0.0, r * 0.84), (h * 0.5, r), (h, r * 0.84)]
    verts = [(cx + math.cos(2 * math.pi * i / n) * rr, cy + math.sin(2 * math.pi * i / n) * rr, z) for z, rr in rings for i in range(n)]
    faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(2 * n, 3 * n))]
    body.add(verts, faces, DOOR)
    for z in (h * 0.2, h * 0.8):
        hoop = r * 0.96
        verts = [(cx + math.cos(2 * math.pi * i / n) * hoop, cy + math.sin(2 * math.pi * i / n) * hoop, z + dz) for dz in (-0.13, 0.13) for i in range(n)]
        faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        body.add(verts, faces, METAL)


barrel(-7.6, -hd - 1.2, 0.95, 2.4)

if not P:
    # -- into the scene ----------------------------------------------------------
    for name in ("Cube", "Light", "Camera"):
        old = bpy.data.objects.get(name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
    coll = bpy.data.collections.get("fae_kit")
    if coll:
        for o in list(coll.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        coll = bpy.data.collections.new("fae_kit")
        bpy.context.scene.collection.children.link(coll)
    objects = [g.build(coll) for g in (body, roof, glow)]
    for o in objects:
        o.data.calc_loop_triangles()
        print(o.name, "tris", len(o.data.loop_triangles), "size", tuple(round(v, 1) for v in o.dimensions))
