import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "out", "tex")

# name: (texture, studs per tile, tint, roughness)
MATS = {
    "Stone": ("stone", 9, (255, 238, 215), 0.9),
    "StoneDark": ("stone", 9, (200, 192, 195), 0.9),
    "Cobble": ("cobble", 8, (190, 170, 150), 0.85),
    "Plank": ("plank", 7, (215, 165, 120), 0.75),
    "Timber": ("plank", 5, (135, 95, 70), 0.75),
    "Plaster": (None, 0, (214, 190, 150), 0.9),
    "Slate": ("slate", 8, (120, 140, 160), 0.7),
    "SlateRed": ("slate", 8, (170, 95, 75), 0.7),
    "Rock": ("rock", 18, (165, 182, 205), 0.95),
    "RockFar": (None, 0, (110, 130, 165), 1.0),
    "Snow": (None, 0, (225, 232, 245), 0.8),
    "Bark": ("bark", 6, (185, 160, 140), 0.95),
    "Moss": ("rock", 9, (112, 150, 62), 1.0),
    "Sail": (None, 0, (232, 218, 186), 0.9),
    "Glow": (None, 0, (255, 170, 70), 0.5),
}
CARDS = {"Leaves": "leaves", "LeavesFine": "leaves_fine", "Vine": "vine",
         "FlowerPink": "flowers_pink", "FlowerWhite": "flowers_white", "Blossom": "blossom"}

def material(key):
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if key in CARDS:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(TEX, CARDS[key] + ".png"), check_existing=True)
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = 0.8
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 0.06
        return m
    tex, tile, tint, rough = MATS[key]
    col = [(c / 255) ** 2.2 for c in tint] + [1]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Base Color"].default_value = col
    if key == "Glow":
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = 5
    if tex:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        scale = nt.nodes.new("ShaderNodeVectorMath")
        scale.operation = "SCALE"
        scale.inputs["Scale"].default_value = 1 / tile
        nt.links.new(geo.outputs["Position"], scale.inputs[0])
        def img(kind, noncolor):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.join(TEX, f"{tex}_{kind}.jpg"), check_existing=True)
            if noncolor:
                t.image.colorspace_settings.name = "Non-Color"
            t.projection = "BOX"
            t.projection_blend = 0.15
            nt.links.new(scale.outputs[0], t.inputs["Vector"])
            return t
        mix = nt.nodes.new("ShaderNodeVectorMath")
        mix.operation = "MULTIPLY"
        nt.links.new(img("color", False).outputs["Color"], mix.inputs[0])
        mix.inputs[1].default_value = col[:3]
        nt.links.new(mix.outputs[0], b.inputs["Base Color"])
        nt.links.new(img("rough", True).outputs["Color"], b.inputs["Roughness"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.6
        bump.inputs["Distance"].default_value = 0.35
        nt.links.new(img("color", False).outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m

class Piece:
    def __init__(self, name):
        self.name = name
        self.bms = {}
        self.lights = []
        self.smoke = []

    def bm(self, mat):
        if mat not in self.bms:
            self.bms[mat] = bmesh.new()
            self.bms[mat].loops.layers.uv.new("UVMap")
        return self.bms[mat]

    def add(self, mat, verts, faces, uvs=None):
        bm = self.bm(mat)
        layer = bm.loops.layers.uv.active
        vs = [bm.verts.new(v) for v in verts]
        for i, f in enumerate(faces):
            face = bm.faces.new([vs[j] for j in f])
            if uvs:
                for loop, uv in zip(face.loops, uvs[i]):
                    loop[layer].uv = uv

    def box(self, mat, size, pos, rz=0, rx=0, ry=0, bevel=0.0, jitter=0.0, rng=None):
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1)
        bmesh.ops.scale(tmp, vec=size, verts=tmp.verts)
        if jitter:
            for v in tmp.verts:
                v.co += Vector((rng.uniform(-jitter, jitter) for _ in range(3)))
        if bevel:
            bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=bevel, segments=1, affect="EDGES", profile=0.5)
        m = Matrix.Translation(pos) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
        tmp.verts.index_update()
        self.add(mat, [m @ v.co for v in tmp.verts], [[v.index for v in f.verts] for f in tmp.faces])
        tmp.free()

    def tube(self, mat, points, radii, sides=8):
        verts, faces = [], []
        for i, (p, r) in enumerate(zip(points, radii)):
            p = Vector(p)
            d = (Vector(points[min(i + 1, len(points) - 1)]) - Vector(points[max(i - 1, 0)])).normalized()
            a = d.orthogonal().normalized()
            b = d.cross(a)
            for k in range(sides):
                t = k / sides * math.tau
                verts.append(p + (a * math.cos(t) + b * math.sin(t)) * r)
        for i in range(len(points) - 1):
            for k in range(sides):
                n = (k + 1) % sides
                faces.append([i * sides + k, i * sides + n, (i + 1) * sides + n, (i + 1) * sides + k])
        faces.append(list(range(sides - 1, -1, -1)))
        faces.append([(len(points) - 1) * sides + k for k in range(sides)])
        self.add(mat, verts, faces)

    def beam(self, mat, a, b, w, h=None):
        a, b = Vector(a), Vector(b)
        d = b - a
        m = Matrix.Translation((a + b) / 2) @ d.to_track_quat("X", "Z").to_matrix().to_4x4()
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1)
        bmesh.ops.scale(tmp, vec=(d.length, w, h or w), verts=tmp.verts)
        tmp.verts.index_update()
        self.add(mat, [m @ v.co for v in tmp.verts], [[v.index for v in f.verts] for f in tmp.faces])
        tmp.free()

    def card(self, mat, pos, w, h, rz, tilt):
        m = Matrix.Translation(pos) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
        v = [m @ Vector(c) for c in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
        self.add(mat, v, [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]])

    def lantern(self, pos, s=1.0, chain=0.0):
        x, y, z = pos
        self.box("Glow", (0.9 * s, 0.9 * s, 1.2 * s), (x, y, z))
        for dx in (-0.5, 0.5):
            for dy in (-0.5, 0.5):
                self.box("Timber", (0.2 * s, 0.2 * s, 1.35 * s), (x + dx * s, y + dy * s, z))
        self.box("Timber", (1.4 * s, 1.4 * s, 0.25 * s), (x, y, z - 0.75 * s), bevel=0.06 * s)
        self.box("Timber", (1.5 * s, 1.5 * s, 0.25 * s), (x, y, z + 0.75 * s), bevel=0.06 * s)
        self.box("Timber", (0.8 * s, 0.8 * s, 0.4 * s), (x, y, z + 1.0 * s), bevel=0.1 * s)
        for i in range(int(chain / 0.45)):
            self.box("Timber", (0.3, 0.1, 0.55) if i % 2 else (0.1, 0.3, 0.55), (x, y, z + 1.3 * s + i * 0.45))
        self.lights.append((x, y, z))

    def objects(self, coll):
        out = []
        for mat, bm in self.bms.items():
            if mat not in CARDS and mat not in ("Rock", "Moss"):
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.verts.index_update()
            vs = [v.co.copy() for v in bm.verts]
            lo = Vector(tuple(min(v[i] for v in vs) for i in range(3)))
            hi = Vector(tuple(max(v[i] for v in vs) for i in range(3)))
            centre = (lo + hi) / 2
            me = bpy.data.meshes.new(f"{self.name}__{mat}")
            bm.to_mesh(me)
            me.materials.append(material(mat))
            tris = sum(len(p.vertices) - 2 for p in me.polygons)
            assert tris <= 20000, (self.name, mat, tris)
            ob = bpy.data.objects.new(me.name, me)
            coll.objects.link(ob)
            out.append((mat, ob, centre, tris))
        return out

def rock(name, seed, flat=1.0):
    p = Piece(name)
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=5)
    off = Vector((seed * 7.3, seed * 3.1, seed * 5.7))
    for v in tmp.verts:
        d = v.co.normalized()
        column = Vector((d.x * 3.2, d.y * 3.2, d.z * 0.8))
        big = noise.noise(d * 1.2 + off)
        cell = noise.voronoi(column + off)[0][0]
        r = 5 * (1 + 0.3 * big + 0.42 * (cell - 0.35) + 0.07 * noise.noise(d * 6 + off))
        c = d * r
        step = 2.1
        s = c.z / step + 0.3 * noise.noise(Vector((d.x * 1.5, d.y * 1.5, 0)) + off)
        ledge = math.floor(s) + min(1, max(0, (s - math.floor(s) - 0.62) / 0.38))
        c.z = ledge * step * flat
        shelf = 1 + 0.09 * ((s - math.floor(s)) - 0.5)
        c.x *= shelf
        c.y *= shelf
        v.co = c
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    tmp.normal_update()
    tmp.verts.index_update()
    for mat, mossy in (("Rock", False), ("Moss", True)):
        fs = [f for f in tmp.faces if (f.normal.z > 0.78 and f.calc_center_median().z > 0) == mossy]
        used = sorted({v.index for f in fs for v in f.verts})
        idx = {j: n for n, j in enumerate(used)}
        tmp.verts.ensure_lookup_table()
        p.add(mat, [tmp.verts[j].co for j in used], [[idx[v.index] for v in f.verts] for f in fs])
    tmp.free()
    return p

def bush(name, seed, mat, radius, count, card):
    p = Piece(name)
    r = random.Random(seed)
    for i in range(count):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * radius * r.random() ** 0.4
        d.z *= 0.7
        s = card * r.uniform(0.75, 1.2)
        p.card(mat, d, s, s, r.uniform(0, math.tau), r.uniform(-1.1, 0.5))
    return p

def vines(name, seed, width, length):
    p = Piece(name)
    r = random.Random(seed)
    for i in range(int(width / 1.6) + 2):
        h = length * r.uniform(0.5, 1.15)
        x = -width / 2 + i * 1.6 + r.uniform(-0.6, 0.6)
        p.card("Vine", (x, r.uniform(-0.5, 0.5), -h / 2), h * 0.6, h, r.uniform(-0.45, 0.45), r.uniform(-0.08, 0.08))
    return p

def tree(name, seed, leaf, height):
    p = Piece(name)
    r = random.Random(seed)
    pts = [Vector((0, 0, -1))]
    for i in range(1, 5):
        pts.append(Vector((r.uniform(-1.2, 1.2) * i * 0.5, r.uniform(-1.2, 1.2) * i * 0.5, height * i / 5)))
    p.tube("Bark", pts, [height * 0.075, height * 0.055, height * 0.045, height * 0.035, height * 0.025])
    for i in range(3):
        a = pts[2 + i % 2]
        ang = i * 2.2 + r.random()
        tip = a + Vector((math.cos(ang) * height * 0.3, math.sin(ang) * height * 0.3, height * 0.22))
        p.tube("Bark", [a, a.lerp(tip, 0.55) + Vector((0, 0, height * 0.02)), tip], [height * 0.03, height * 0.022, height * 0.01], 6)
        pts.append(tip)
    for centre in pts[4:] + [pts[4] + Vector((0, 0, height * 0.14))]:
        for i in range(34):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * height * 0.19 * r.random() ** 0.35
            d.z *= 0.6
            s = height * 0.17 * r.uniform(0.7, 1.2)
            p.card(leaf, centre + d, s, s, r.uniform(0, math.tau), r.uniform(-1.3, 0.3))
    return p

def step(name, seed, width):
    p = Piece(name)
    r = random.Random(seed)
    x = -width / 2
    while x < width / 2 - 0.1:
        w = min(r.uniform(1.8, 3.4), width / 2 - x)
        p.box("Cobble", (w - 0.08, 2.3, 1.15), (x + w / 2, r.uniform(-0.08, 0.08), -0.575 + r.uniform(-0.05, 0.03)), rz=r.uniform(-0.015, 0.015), bevel=0.14)
        x += w
    return p

def wall(name, seed, length, height, mat="Stone"):
    p = Piece(name)
    r = random.Random(seed)
    z = 0.0
    while z < height - 0.1:
        h = min(r.uniform(0.9, 1.5), height - z)
        x = -length / 2
        while x < length / 2 - 0.1:
            w = min(r.uniform(1.6, 3.6), length / 2 - x)
            p.box(mat, (w - 0.06, r.uniform(1.3, 1.75), h - 0.06), (x + w / 2, r.uniform(-0.12, 0.12), z + h / 2), bevel=0.13, jitter=0.05, rng=r)
            x += w
        z += h
    return p

def fence(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    for x in (-3, 3):
        p.box("Timber", (0.9, 0.9, 4.2), (x, 0, 2.1), rz=r.uniform(-0.1, 0.1), bevel=0.14)
        p.box("Timber", (1.15, 1.15, 0.35), (x, 0, 4.3), bevel=0.1)
    for z in (1.6, 3.1):
        p.box("Plank", (6.0, 0.35, 0.45), (0, 0, z + r.uniform(-0.1, 0.1)), ry=r.uniform(-0.03, 0.03), bevel=0.07)
    p.box("Plank", (0.3, 0.3, 1.6), (0, 0, 2.3), ry=0.7)
    return p

def lantern_post(name):
    p = Piece(name)
    p.box("StoneDark", (2.0, 2.0, 1.6), (0, 0, 0.8), bevel=0.2)
    p.box("Timber", (1.5, 1.5, 0.4), (0, 0, 1.8), bevel=0.08)
    p.lantern((0, 0, 3.1), 1.1)
    return p

def hanging(name):
    p = Piece(name)
    p.beam("Timber", (-3.5, 0, 4.2), (1.0, 0, 4.2), 0.7)
    p.beam("Timber", (-3.2, 0, 1.4), (-0.8, 0, 4.0), 0.45)
    p.lantern((0, 0, 0), 1.5, 1.8)
    return p

def barrel(name):
    p = Piece(name)
    p.tube("Plank", [(0, 0, 0), (0, 0, 0.6), (0, 0, 1.5), (0, 0, 2.4), (0, 0, 3.0)], [0.95, 1.14, 1.22, 1.14, 0.95], 12)
    for z, rr in ((0.5, 1.17), (2.45, 1.17)):
        p.tube("Timber", [(0, 0, z), (0, 0, z + 0.22)], [rr, rr], 12)
    return p

def crate(name):
    p = Piece(name)
    p.box("Plank", (2.4, 2.4, 2.4), (0, 0, 1.2), bevel=0.08)
    for x in (-1.2, 1.2):
        for y in (-1.2, 1.2):
            p.box("Timber", (0.35, 0.35, 2.6), (x, y, 1.25), bevel=0.05)
    for z in (0.15, 2.35):
        for s in (-1.22, 1.22):
            p.box("Timber", (2.5, 0.25, 0.3), (0, s, z))
            p.box("Timber", (0.25, 2.5, 0.3), (s, 0, z))
    return p

def deck(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    x = -4.0
    while x < 3.9:
        w = r.uniform(0.9, 1.4)
        w = min(w, 4.0 - x)
        p.box("Plank", (w - 0.1, 8.0 + r.uniform(-0.35, 0.35), 0.45), (x + w / 2, r.uniform(-0.15, 0.15), -0.22 + r.uniform(-0.05, 0.05)), bevel=0.07)
        x += w
    for y in (-3.3, 3.3):
        p.box("Timber", (8.2, 0.6, 0.7), (0, y, -0.8))
    return p

def pierpost(name, lamp):
    p = Piece(name)
    p.tube("Bark", [(0, 0, -6), (0, 0, 1.6)], [0.65, 0.55], 9)
    p.box("Timber", (1.3, 1.3, 0.35), (0, 0, 1.75), bevel=0.1)
    p.tube("Plank", [(0, 0, 0.5), (0, 0, 0.95)], [0.68, 0.68], 9)
    if lamp:
        p.lantern((0, 0, 2.85), 0.75)
    return p

def roof(p, rng, mat, w, d, z, rise):
    half = w / 2 + 1.0
    slope = math.atan2(rise, half)
    length = math.hypot(half, rise)
    rows = int(length / 1.0) + 1
    for side in (-1, 1):
        for i in range(rows):
            t = (i + 0.5) / rows
            x = side * half * (1 - t)
            zz = z + rise * t + 0.12 * math.sin(t * math.pi) * -1.5
            y = -d / 2 - 0.9
            while y < d / 2 + 0.85:
                s = min(rng.uniform(1.0, 2.1), d / 2 + 0.9 - y)
                p.box(mat, (length / rows * 1.45, s - 0.07, 0.24), (x, y + s / 2, zz + 0.22 + rng.uniform(-0.05, 0.07)), ry=side * (slope - 0.07))
                y += s
        for y in (-d / 2 - 0.95, d / 2 + 0.95):
            p.beam("Timber", (side * half, y, z - 0.05), (0, y, z + rise), 0.45, 0.8)
    p.beam("Timber", (0, -d / 2 - 1.2, z + rise + 0.4), (0, d / 2 + 1.2, z + rise + 0.4), 0.6)

def window(p, x, y, z, face, w=1.7, h=2.2, box=True, rng=None):
    n = Vector((math.sin(face), -math.cos(face), 0))
    t = Vector((math.cos(face), math.sin(face), 0))
    c = Vector((x, y, z))
    p.box("Glow", (w, 0.2, h), c + n * 0.06, rz=face)
    for dx in (-w / 2, 0, w / 2):
        p.box("Timber", (0.22 if dx else 0.12, 0.45, h + 0.2), c + t * dx + n * 0.12, rz=face)
    for dz in (-h / 2, h * 0.12, h / 2):
        p.box("Timber", (w + 0.45, 0.5 if dz else 0.3, 0.2), c + Vector((0, 0, dz)) + n * 0.13, rz=face)
    p.box("Timber", (w + 0.9, 0.75, 0.25), c + Vector((0, 0, -h / 2 - 0.2)) + n * 0.25, rz=face)
    if box:
        p.box("Plank", (w + 0.3, 0.7, 0.55), c + Vector((0, 0, -h / 2 - 0.6)) + n * 0.55, rz=face, bevel=0.07)
        for i in range(5):
            q = c + t * (-w / 2 + i * w / 4) + n * 0.65 + Vector((0, 0, -h / 2 - 0.15))
            p.card(rng.choice(["LeavesFine", "FlowerPink", "FlowerWhite"]), q, 1.2, 1.2, face + rng.uniform(-0.6, 0.6), rng.uniform(-0.5, 0.2))

def house(name, seed, w, d, floors, roofmat):
    p = Piece(name)
    r = random.Random(seed)
    base = 5.0
    p.box("StoneDark", (w - 0.3, d - 0.3, base), (0, 0, base / 2))
    for y in (-d / 2, d / 2):
        x = -w / 2
        for row in range(4):
            x = -w / 2
            while x < w / 2 - 0.1:
                s = min(r.uniform(1.5, 3.0), w / 2 - x)
                p.box("Stone", (s - 0.08, 0.7, 1.19), (x + s / 2, y, 0.62 + row * 1.25), bevel=0.12, jitter=0.04, rng=r)
                x += s
    for x in (-w / 2, w / 2):
        for row in range(4):
            y = -d / 2 + 0.4
            while y < d / 2 - 0.5:
                s = min(r.uniform(1.5, 3.0), d / 2 - 0.4 - y)
                p.box("Stone", (0.7, s - 0.08, 1.19), (x, y + s / 2, 0.62 + row * 1.25), bevel=0.12, jitter=0.04, rng=r)
                y += s
    p.box("Timber", (2.9, 0.5, 4.2), (-w / 5, -d / 2 - 0.3, 2.1), bevel=0.08)
    p.box("Plank", (2.2, 0.35, 3.7), (-w / 5, -d / 2 - 0.5, 1.9))
    p.lantern((-w / 5 + 2.4, -d / 2 - 1.1, 3.6), 0.8)
    window(p, w / 4, -d / 2 - 0.4, 2.8, 0, 1.8, 2.0, True, r)
    z, fw, fd = base, w, d
    for f in range(floors):
        fw, fd = w + 1.2 - f * 0.2, d + 1.2 - f * 0.2
        h = 4.6
        p.box("Plaster", (fw - 0.4, fd - 0.4, h), (0, 0, z + h / 2))
        for k in range(int(fd / 1.6)):
            y = -fd / 2 + 0.6 + k * 1.6
            p.box("Timber", (fw + 0.5, 0.45, 0.45), (0, y, z - 0.15))
        for zz in (z + 0.25, z + h - 0.2):
            for y in (-fd / 2 + 0.1, fd / 2 - 0.1):
                p.box("Timber", (fw + 0.15, 0.5, 0.5), (0, y, zz), bevel=0.06)
            for x in (-fw / 2 + 0.1, fw / 2 - 0.1):
                p.box("Timber", (0.5, fd + 0.15, 0.5), (x, 0, zz), bevel=0.06)
        for x in (-fw / 2 + 0.1, -fw / 6, fw / 6, fw / 2 - 0.1):
            for y in (-fd / 2 + 0.1, fd / 2 - 0.1):
                p.box("Timber", (0.45, 0.45, h), (x, y, z + h / 2))
        for y in (-fd / 2 + 0.1, 0, fd / 2 - 0.1):
            for x in (-fw / 2 + 0.1, fw / 2 - 0.1):
                p.box("Timber", (0.45, 0.45, h), (x, y, z + h / 2))
        for s in (-1, 1):
            p.beam("Timber", (s * (fw / 2 - 0.3), -fd / 2 + 0.05, z + 0.4), (s * (fw / 6 + 0.2), -fd / 2 + 0.05, z + h - 0.4), 0.35)
            window(p, s * fw / 3, -fd / 2 + 0.05, z + 2.4, 0, 1.5, 2.1, f == 0, r)
            window(p, s * (fw / 2 - 0.05), fd / 4, z + 2.4, s * math.pi / 2, 1.5, 2.0, False, r)
            window(p, s * (fw / 2 - 0.05), -fd / 4, z + 2.4, s * math.pi / 2, 1.5, 2.0, False, r)
        window(p, 0, -fd / 2 + 0.05, z + 2.4, 0, 1.6, 2.3, False, r)
        z += h
    rise = fw * 0.62
    for y in (-fd / 2 + 0.25, fd / 2 - 0.25):
        v = [(-fw / 2, y - 0.2, z), (fw / 2, y - 0.2, z), (0, y - 0.2, z + rise), (-fw / 2, y + 0.2, z), (fw / 2, y + 0.2, z), (0, y + 0.2, z + rise)]
        p.add("Plaster", v, [[0, 1, 2], [3, 5, 4], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]])
    p.box("Timber", (0.4, 0.4, rise - 0.3), (0, -fd / 2, z + rise / 2))
    p.box("Timber", (fw * 0.55, 0.4, 0.4), (0, -fd / 2, z + rise * 0.45))
    window(p, 0, -fd / 2, z + rise * 0.23, 0, 1.5, 1.7, False, r)
    roof(p, r, roofmat, fw, fd, z, rise)
    cx, cz = fw / 4, z + rise * 0.75
    for i in range(5):
        p.box("StoneDark", (1.9, 1.9, 1.0), (cx, fd / 5, cz + i * 0.98), bevel=0.15, jitter=0.07, rng=r)
    p.box("Stone", (2.4, 2.4, 0.5), (cx, fd / 5, cz + 5), bevel=0.12)
    p.smoke.append((cx, fd / 5, cz + 5.8))
    return p

def walkway(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    x = -6.0
    while x < 5.9:
        w = min(r.uniform(0.9, 1.3), 6.0 - x)
        p.box("Plank", (w - 0.1, 3.8 + r.uniform(-0.2, 0.2), 0.35), (x + w / 2, 0, -0.18 + r.uniform(-0.04, 0.04)), bevel=0.06)
        x += w
    p.box("Timber", (12.2, 0.4, 0.55), (0, -1.6, -0.6))
    for x in (-5.6, 0, 5.6):
        p.box("Timber", (0.55, 0.55, 3.1), (x, -1.8, 1.4), bevel=0.08)
        p.beam("Timber", (x, -1.5, -3.6), (x, 1.2, -0.5), 0.45)
        p.box("Timber", (0.5, 4.0, 0.5), (x, 0, -0.65))
    for z in (1.5, 2.8):
        p.box("Plank", (11.4, 0.28, 0.32), (0, -1.8, z), bevel=0.05)
    p.lantern((0, -2.4, 1.9), 0.65)
    for i in range(14):
        p.card("LeavesFine" if i % 3 else "FlowerPink", (r.uniform(-6, 6), -2.0, r.uniform(-1.0, 0.1)), 1.5, 1.5, r.uniform(-0.5, 0.5), r.uniform(-0.4, 0.3))
    return p

def garland(name, span, seed):
    p = Piece(name)
    r = random.Random(seed)
    pts = []
    for i in range(17):
        t = i / 16
        pts.append(Vector((-span / 2 + span * t, 0, -math.sin(t * math.pi) * span * 0.09)))
    for a, b in zip(pts, pts[1:]):
        p.beam("Timber", a, b, 0.14)
    for i in range(2, 15, 2):
        p.lantern(tuple(pts[i] + Vector((0, 0, -1.1))), 0.55)
        p.card("Vine", pts[i + 1] + Vector((0, 0, -1.2)), 1.4, 2.4, r.uniform(-0.5, 0.5), 0)
    return p

def reeds(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    for i in range(16):
        x, y = r.uniform(-2.2, 2.2), r.uniform(-2.2, 2.2)
        tip = Vector((x + r.uniform(-0.6, 0.6), y + r.uniform(-0.6, 0.6), r.uniform(1.6, 3.6)))
        p.tube("Moss", [(x, y, -1), tip], [0.14, 0.03], 4)
        if i % 4 == 0:
            p.tube("Bark", [tip * 1.0 + Vector((0, 0, -0.9)), tip + Vector((0, 0, -0.1))], [0.2, 0.2], 6)
    return p

def lilies(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    for i in range(9):
        x, y = r.uniform(-4, 4), r.uniform(-4, 4)
        rr = r.uniform(0.5, 1.2)
        p.tube("Moss", [(x, y, 0.02), (x, y, 0.14)], [rr, rr], 9)
        if i % 3 == 0:
            p.card("FlowerPink" if i else "FlowerWhite", (x, y, 0.55), 1.2, 1.2, r.uniform(0, 6), -0.6)
    return p

def stall(name, seed, cloth):
    p = Piece(name)
    for x in (-3, 3):
        for y in (-2, 2):
            p.box("Timber", (0.45, 0.45, 6 if y > 0 else 5.2), (x, y, 3 if y > 0 else 2.6), bevel=0.06)
    for i in range(8):
        p.box(cloth if i % 2 else "Sail", (0.95, 5.6, 0.18), (-3.35 + i * 0.95, 0, 5.75), rx=0.17)
    p.box("Plank", (6.4, 1.5, 1.9), (0, -1.7, 0.95), bevel=0.1)
    for i in range(5):
        p.tube("Plank", [(-2.4 + i * 1.2, -1.7, 1.9), (-2.4 + i * 1.2, -1.7, 2.5)], [0.4, 0.5], 9)
        p.card(["FlowerPink", "LeavesFine", "FlowerWhite"][i % 3], (-2.4 + i * 1.2, -1.7, 2.7), 1.0, 1.0, i, -0.7)
    p.lantern((-2.2, -2.6, 4.2), 0.6)
    p.lantern((2.2, -2.6, 4.2), 0.6)
    return p

def bridge(name, span, seed):
    p = Piece(name)
    r = random.Random(seed)
    rad = span / 2
    n = int(math.pi * rad / 2.0)
    for i in range(n):
        a = (i + 0.5) / n * math.pi
        p.box("Stone", (2.4, 7.6, math.pi * rad / n - 0.1), (math.cos(a) * rad, 0, math.sin(a) * rad * 0.72), ry=-math.atan2(math.sin(a), math.cos(a) * 0.72) + math.pi / 2 - math.pi / 2, bevel=0.15)
    top = rad * 0.72 + 2.2
    x = -rad - 4
    while x < rad + 3.9:
        p.box("Cobble", (2.9, 8.4, 1.4), (x + 1.5, 0, top), bevel=0.15, jitter=0.05, rng=r)
        for y in (-4, 4):
            p.box("Stone", (1.1, 0.9, 1.9), (x + 1.5, y, top + 1.6), bevel=0.14)
            p.box("StoneDark", (3.0, 1.0, 0.55), (x + 1.5, y, top + 2.75), bevel=0.1)
        x += 3.0
    for i in range(-int(rad / 2.3), int(rad / 2.3) + 1):
        xx = i * 2.3
        under = math.sqrt(max(0, 1 - (xx / rad) ** 2)) * rad * 0.72
        if top - under > 1.6:
            p.box("StoneDark", (2.25, 6.4, top - under - 1.0), (xx, 0, (top + under) / 2), bevel=0.1)
    for x in (-rad - 1.5, rad + 1.5):
        p.box("StoneDark", (4.5, 8.6, top + 6), (x, 0, (top + 6) / 2 - 6), bevel=0.4)
        p.lantern((x, -4.2, top + 4.2), 1.2)
    return p

def tower(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    z = 0.0
    for i, rad in enumerate([5.2, 4.9, 4.7, 5.4]):
        rows = 6
        for row in range(rows):
            n = 12
            for k in range(n):
                a = (k + 0.5 * (row % 2)) / n * math.tau
                p.box("Stone" if i < 3 else "Timber", (math.tau * rad / n - 0.1, 1.3, 1.25), (math.cos(a) * rad * 0.93, math.sin(a) * rad * 0.93, z + 0.65), rz=a + math.pi / 2, bevel=0.14, jitter=0.05, rng=r)
            z += 1.3
        p.tube("Timber", [(0, 0, z - 0.3), (0, 0, z + 0.2)], [rad + 0.6, rad + 0.6], 14)
        for k in range(4):
            a = -math.pi / 2 + k * math.pi / 2 + i * 0.4
            window(p, math.cos(a) * rad * 1.05, math.sin(a) * rad * 1.05, z - 3.6, a + math.pi / 2, 1.3, 2.0, False, r)
    for row in range(14):
        t = row / 14
        rad = 6.8 * (1 - t) ** 1.25 + 0.3
        n = max(6, int(rad * 3.2))
        for k in range(n):
            a = (k + 0.5 * (row % 2)) / n * math.tau
            p.box("SlateRed", (math.tau * rad / n + 0.1, 0.3, 1.5), (math.cos(a) * rad, math.sin(a) * rad, z + row * 0.82 + 0.4), rz=a + math.pi / 2, rx=-0.55)
    p.box("Timber", (0.4, 0.4, 4), (0, 0, z + 13))
    return p

def boat(name, small):
    p = Piece(name)
    L, W, H = (9, 4, 1.8) if small else (30, 10.5, 5)
    nx, nk = 18, 8
    verts, faces = [], []
    for i in range(nx + 1):
        t = i / nx * 2 - 1
        half = W / 2 * max(0.06, 1 - abs(t) ** 2.6) * (1 if t > -0.7 else 0.92)
        sheer = H * 0.55 * t * t
        for k in range(nk + 1):
            a = k / nk * math.pi
            y = -math.cos(a) * half
            z = -math.sin(a) ** 0.7 * H * 0.55 + H * 0.5 + sheer
            verts.append(Vector((t * L / 2, y, z)))
    for i in range(nx):
        for k in range(nk):
            a = i * (nk + 1) + k
            faces.append([a, a + 1, a + nk + 2, a + nk + 1])
    p.add("Plank", verts, faces)
    inner = [v * 1 for v in verts]
    for v in inner:
        v.y *= 0.9
        v.z += 0.12
    p.add("Timber", inner, [f[::-1] for f in faces])
    for side in (0, nk):
        for i in range(nx):
            p.beam("Timber", verts[i * (nk + 1) + side], verts[(i + 1) * (nk + 1) + side], 0.5 if small else 0.9)
            if not small and i % 2 == 0:
                a = verts[i * (nk + 1) + side]
                p.box("Timber", (0.35, 0.35, 2.0), a + Vector((0, 0, 1.0)))
                b = verts[min(i + 2, nx) * (nk + 1) + side]
                p.beam("Plank", a + Vector((0, 0, 1.9)), b + Vector((0, 0, 1.9)), 0.3)
    if small:
        p.box("Plank", (0.9, W * 0.8, 0.25), (-1, 0, H * 0.35))
        p.box("Plank", (0.9, W * 0.8, 0.25), (1.6, 0, H * 0.35))
        return p
    p.box("Plank", (L * 0.82, W * 0.78, 0.4), (0, 0, H * 0.45))
    for x, h in ((-8, 24), (1, 30), (10, 22)):
        p.tube("Bark", [(x, 0, H * 0.4), (x, 0, H * 0.4 + h)], [0.55, 0.3], 8)
        for zz, ww, drop in ((h * 0.93, 9, h * 0.3), (h * 0.58, 12, h * 0.34)):
            top = H * 0.4 + zz
            p.beam("Timber", (x, -ww / 2, top), (x, ww / 2, top), 0.35)
            sv, sf = [], []
            for i in range(9):
                u = i / 8
                for k in range(7):
                    v = k / 6
                    sv.append((x + math.sin(v * math.pi) * 1.9 * (0.4 + math.sin(u * math.pi)) , (u - 0.5) * ww * (0.92 + 0.08 * v), top - v * drop + math.sin(u * math.pi) * v * 0.9))
            for i in range(8):
                for k in range(6):
                    a = i * 7 + k
                    sf.append([a, a + 1, a + 8, a + 7])
            p.add("Sail", sv, sf)
        for y in (-W / 2 + 0.4, W / 2 - 0.4):
            for off in (-3.5, 3.5):
                p.beam("Timber", (x, 0, H * 0.4 + h * 0.95), (x + off, y, H * 0.85), 0.12)
    p.beam("Timber", (L / 2 - 1, 0, H), (L / 2 + 8, 0, H + 4), 0.6)
    p.box("Plank", (6, W * 0.62, 3.2), (-L / 2 + 4.2, 0, H * 0.45 + 1.8), bevel=0.2)
    for y in (-2, 0, 2):
        window(p, -L / 2 + 7.2, y, H * 0.45 + 2, math.pi / 2, 1.1, 1.3, False)
    p.lantern((-L / 2 + 1, 0, H + 3.6), 1.3)
    p.lantern((L / 2 - 0.5, 0, H + 3.2), 1.0)
    return p

def mountain(name, seed):
    p = Piece(name)
    n = 72
    verts, faces = [], []
    off = Vector((seed * 3.7, seed, 0))
    for i in range(n + 1):
        for k in range(n + 1):
            x, y = i / n * 2 - 1, k / n * 2 - 1
            d = math.hypot(x, y)
            ridge = 1 - abs(noise.noise(Vector((x * 2.2, y * 2.2, seed)) + off))
            fine = noise.noise(Vector((x * 7, y * 7, seed)))
            crag = 1 - abs(noise.noise(Vector((x * 6.5, y * 6.5, seed + 9))))
            fine += 1.6 * (crag ** 4) + 0.5 * noise.noise(Vector((x * 19, y * 19, seed)))
            z = max(0, 1 - d) ** 1.15 * (0.35 + 0.85 * ridge ** 3) * 138 + fine * 13 * max(0, 1 - d)
            verts.append(Vector((x * 120, y * 120, z * 0.8 - 4)))
    low, high = [], []
    for i in range(n):
        for k in range(n):
            a = i * (n + 1) + k
            for tri in ([a, a + n + 1, a + n + 2], [a, a + n + 2, a + 1]):
                (high if sum(verts[j].z for j in tri) / 3 > 72 + 14 * noise.noise(verts[tri[0]] / 14) else low).append(tri)
    for mat, fs in (("RockFar", low), ("Snow", high)):
        used = sorted({j for f in fs for j in f})
        idx = {j: n_ for n_, j in enumerate(used)}
        if fs:
            p.add(mat, [verts[j] for j in used], [[idx[j] for j in f] for f in fs])
    return p
