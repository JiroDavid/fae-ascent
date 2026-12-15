"""Building pieces shared by the town, landmark and wild sets. 1 unit = 1 stud, fronts face -Y."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
ns = {"__name__": "house", "P": {"floors": 1}}
exec(open(ART + r"\house.py").read(), ns)
Group, hexc = ns["Group"], ns["hexc"]
TIMBER, TIMBER_DARK, METAL, DOOR, GLOW = ns["TIMBER"], ns["TIMBER_DARK"], ns["METAL"], ns["DOOR"], ns["GLOW"]
LEAF, FLOWER, PLASTER = ns["LEAF"], ns["FLOWER"], ns["PLASTER"]
GOLD = hexc("E8B64A")
rng = random.Random(31)


def tints(*codes):
    return [hexc(c) for c in codes]


WALL = tints("C2BBB0", "B2ACA4", "CDC6BA", "A9A39E")
CORE = hexc("8E8892")
CAP = tints("8F8A99", "A19CAA")
BLUE = tints("3D72B8", "4683C4", "3565A6", "5292CC", "3A6BAE")
RUST = tints("B4503F", "C65D48", "A04436", "D06E52")
GREEN = tints("4F8A5B", "5C9A66", "437A50", "68A86E")
AMBER = tints("B06C38", "BD7A42", "9E5F30", "C88650")
PLUM = tints("6C5590", "7A62A0", "5E4A80", "866EAC")
CREAM = hexc("F6E6C8")
ROSE = hexc("EDC9BC")
SAGE = hexc("D9E0CC")
SKY = hexc("D6E2EA")
OCHRE = hexc("E8CB94")


def frame(x=0.0, y=0.0, z=0.0, yaw=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z")


HERE = Matrix.Identity(4)


class Asset:
    def __init__(self, name, size=1024):
        self.name, self.size = name, size
        self.body, self.roof, self.glow = Group(name + "_Body"), Group(name + "_Roof"), Group(name + "_Glow")
        self.solids = []

    # -- primitives in a local frame ----------------------------------------
    def box(self, g, m, centre, dims, colour, bevel=0.0, tilt=None):
        rot = m.to_3x3()
        if tilt:
            rot = rot @ tilt
        g.box(m @ Vector(centre), dims, colour, rot, bevel)

    def beam(self, m, a, b, width, depth, colour, out=(0, -1, 0), g=None):
        (g or self.body).beam(m @ Vector(a), m @ Vector(b), width, depth, colour, m.to_3x3() @ Vector(out), 0.0)

    def add(self, g, m, verts, faces, colour):
        g.add([m @ Vector(v) for v in verts], faces, colour)

    def solid(self, m, centre, dims, shows=False):
        c = m @ Vector(centre)
        yaw = m.to_euler().z
        self.solids.append((tuple(c), tuple(dims), yaw, shows))

    def tube(self, g, m, cx, cy, z0, z1, r0, r1, colour, n=12):
        verts = [(cx + math.cos(2 * math.pi * i / n) * r, cy + math.sin(2 * math.pi * i / n) * r, z)
                 for z, r in ((z0, r0), (z1, r1)) for i in range(n)]
        faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        self.add(g, m, verts, faces, colour)

    # -- walls ----------------------------------------------------------------
    def plaster(self, m, cx, cy, z0, w, d, h, colour=CREAM, braces=True, solid=True):
        b = self.body
        self.box(b, m, (cx, cy, z0 + h / 2), (w, d, h), colour)
        hw, hd = w / 2, d / 2
        for sy, out in ((-1, (0, -1, 0)), (1, (0, 1, 0))):
            y = cy + sy * hd
            bays = max(1, round(w / 7))
            for i in range(bays + 1):
                x = cx - hw + i * w / bays
                self.beam(m, (x, y, z0), (x, y, z0 + h), 0.7, 0.55, TIMBER, out)
            for z in (z0 + 0.35, z0 + h - 0.35):
                self.beam(m, (cx - hw, y, z), (cx + hw, y, z), 0.7, 0.6, TIMBER, out)
            if braces:
                for s in (-1, 1):
                    self.beam(m, (cx + s * hw, y, z0 + 0.6), (cx + s * (hw - min(3.0, w / bays)), y, z0 + h * 0.55), 0.45, 0.4, TIMBER, out)
        for sx, out in ((-1, (-1, 0, 0)), (1, (1, 0, 0))):
            x = cx + sx * hw
            for y in (cy - hd, cy, cy + hd):
                self.beam(m, (x, y, z0), (x, y, z0 + h), 0.6, 0.55, TIMBER, out)
            for z in (z0 + 0.35, z0 + h - 0.35):
                self.beam(m, (x, cy - hd, z), (x, cy + hd, z), 0.7, 0.6, TIMBER, out)
        if solid:
            self.solid(m, (cx, cy, z0 + h / 2), (w - 0.6, d - 0.6, h), True)

    def stone(self, m, cx, cy, z0, w, d, h, block=4.0, row=2.2, solid=True, g=None):
        g = g or self.body
        self.box(g, m, (cx, cy, z0 + h / 2), (w - 0.3, d - 0.3, h - 0.1), CORE)
        rows = max(1, round(h / row))
        step = h / rows
        for face in range(4):
            span, off = (w, d / 2) if face < 2 else (d, w / 2)
            sign = -1 if face % 2 == 0 else 1
            for r in range(rows):
                z = z0 + (r + 0.5) * step
                x = -span / 2 - (block / 2 if r % 2 else 0)
                while x < span / 2 - 0.05:
                    long = block * rng.uniform(0.85, 1.2)
                    a, b = max(x, -span / 2), min(x + long, span / 2)
                    x += long
                    if b - a < 0.5:
                        continue
                    mid = (a + b) / 2
                    out = sign * (off + rng.uniform(-0.08, 0.12))
                    centre = (cx + mid, cy + out, z) if face < 2 else (cx + out, cy + mid, z)
                    dims = (b - a - 0.22, 0.5, step - 0.22) if face < 2 else (0.5, b - a - 0.22, step - 0.22)
                    self.box(g, m, centre, dims, rng.choice(WALL))
        if solid:
            self.solid(m, (cx, cy, z0 + h / 2), (w - 0.4, d - 0.4, h), True)

    def footing(self, m, cx, cy, w, d, h=1.4):
        """A plinth that carries on below the ground, for uneven plots."""
        self.stone(m, cx, cy, -5.0, w + 0.8, d + 0.8, 5.0 + h, max(3.4, w / 9), 1.6 if w < 30 else 3.2, solid=False)
        self.solid(m, (cx, cy, h / 2), (w + 0.8, d + 0.8, h))

    # -- openings ---------------------------------------------------------------
    def window(self, m, x, y, z, face=0.0, w=2.4, h=3.0, shutter=None, sill=True):
        """face 0 looks -Y, pi looks +Y, pi/2 looks +X, -pi/2 looks -X."""
        f = m @ frame(x, y, z, face)
        b = self.body
        self.box(self.glow, f, (0, -0.2, 0), (w, 0.2, h), GLOW)
        for s in (-1, 1):
            self.box(b, f, (s * (w / 2 + 0.15), -0.3, 0), (0.34, 0.6, h + 0.6), TIMBER_DARK)
            self.box(b, f, (0, -0.3, s * (h / 2 + 0.2)), (w + 0.9, 0.65, 0.4), TIMBER_DARK)
        self.box(b, f, (0, -0.35, 0), (0.18, 0.12, h), TIMBER_DARK)
        self.box(b, f, (0, -0.35, h * 0.12), (w, 0.12, 0.18), TIMBER_DARK)
        if shutter:
            for s in (-1, 1):
                self.box(b, f, (s * (w / 2 + 0.95), -0.35, 0), (1.15, 0.25, h + 0.1), shutter)
        if sill:
            self.box(b, f, (0, -0.75, -h / 2 - 0.55), (w + 0.6, 0.8, 0.55), DOOR)
            for i in range(5):
                self.box(b, f, (-w / 2 + i * w / 4, -0.8, -h / 2 - 0.1), (0.5, 0.5, 0.45), rng.choice(LEAF if i % 2 else FLOWER))

    def arch_outline(self, half, spring, z0, n=8):
        pts = [(-half, z0), (half, z0), (half, spring)]
        pts += [(half * math.cos(math.pi * i / n), spring + half * math.sin(math.pi * i / n)) for i in range(1, n)]
        return pts + [(-half, spring)]

    def door(self, m, x, y, z0=0.0, face=0.0, half=1.9, high=4.2, colour=DOOR):
        f = m @ frame(x, y, z0, face)
        spring = high
        pts = self.arch_outline(half, spring, 0.0)
        n = len(pts)
        verts = [(px, -0.45, pz) for px, pz in pts] + [(px, 0.1, pz) for px, pz in pts]
        faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        self.add(self.body, f, verts, faces, colour)
        count = 9
        for i in range(count):
            a = math.pi * i / (count - 1)
            self.box(self.body, f, (math.cos(a) * (half + 0.45), -0.45, spring + math.sin(a) * (half + 0.45)),
                     (0.9, 0.8, 0.9 + half * 0.12), rng.choice(WALL), tilt=Matrix.Rotation(math.pi / 2 - a, 3, "Y"))
        for s in (-1, 1):
            rows = max(2, round(high / 1.3))
            for k in range(rows):
                self.box(self.body, f, (s * (half + 0.45), -0.45, (k + 0.5) * spring / rows),
                         (0.9 if k % 2 else 0.75, 0.8, spring / rows - 0.12), rng.choice(WALL))
        for i in range(-int(half), int(half) + 1):
            self.box(self.body, f, (i * 0.8, -0.5, spring / 2), (0.1, 0.08, spring - 0.3), TIMBER_DARK)
        self.box(self.body, f, (half * 0.55, -0.6, spring * 0.5), (0.35, 0.3, 0.35), GOLD)
        self.box(self.body, f, (0, -1.4, 0.2), (half * 2 + 2.4, 2.0, 0.4), WALL[1])

    # -- roofs --------------------------------------------------------------------
    def gable(self, m, cx, cy, z, w, d, rise, colours, over=1.8, side=1.2, ends=CREAM, tile=3.0, solid=True):
        """Ridge along local X."""
        r, b = self.roof, self.body
        half = w / 2 + side
        reach = d / 2 + over

        def point(t, s):
            return cy + s * reach * (1 - t), z - 0.5 + rise * (0.55 * t + 0.45 * t * t) + 0.8 * max(0.0, 1 - t / 0.16) ** 2

        rows = max(5, round(math.hypot(reach, rise) / 2.2))
        for s in (-1, 1):
            for i in range(rows):
                y0, z0 = point(i / rows, s)
                y1, z1 = point((i + 1) / rows, s)
                verts = [(px, py, pz) for px in (cx - half + 0.2, cx + half - 0.2)
                         for py, pz in ((y0, z0 - 0.55), (y1, z1 - 0.55), (y1, z1 - 0.2), (y0, z0 - 0.2))]
                faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
                self.add(r, m, verts, faces, TIMBER_DARK)
                y2, z2 = point(min(1.0, (i + 1.4) / rows), s)
                along = Vector((0, y2 - y0, z2 - z0))
                length = along.length
                u = along / length
                normal = Vector((1, 0, 0)).cross(u)
                if normal.z < 0:
                    normal = -normal
                x = cx - half - (tile * 0.4 if i % 2 else 0)
                while x < cx + half - 0.05:
                    wide = tile * rng.uniform(0.85, 1.15)
                    a, c = max(x, cx - half), min(x + wide, cx + half)
                    x += wide
                    if c - a < 0.4:
                        continue
                    base = Vector(((a + c) / 2, y0, z0))
                    hw = (c - a) / 2 - 0.06
                    pts = [(-hw, 0.0, 0.28), (hw, 0.0, 0.28), (hw, length, 0.02), (-hw, length, 0.02)]
                    verts = [base + Vector((px, 0, 0)) + u * al + normal * off for px, al, off in pts]
                    verts += [base + Vector((px, 0, 0)) + u * al + normal * (off - 0.2) for px, al, off in pts]
                    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
                    self.add(r, m, verts, faces, rng.choice(colours))
            ye, ze = point(0, s)
            self.box(r, m, (cx, cy + (ye - cy) * 0.98, ze - 0.35), (half * 2, 0.35, 0.55), TIMBER)
        _, rz = point(1, 1)
        self.box(r, m, (cx, cy, rz + 0.15), (half * 2, 1.0, 0.6), colours[-1])
        for s in (-1, 1):
            self.box(r, m, (cx + s * half, cy, rz + 0.9), (0.45, 0.45, 1.4), GOLD)
            for q in (-1, 1):
                for i in range(rows):
                    y0, z0 = point(i / rows, q)
                    y1, z1 = point((i + 1) / rows, q)
                    self.beam(m, (cx + s * (half + 0.05), y0, z0 - 0.2), (cx + s * (half + 0.05), y1, z1 - 0.2), 0.8, 0.45, TIMBER, (s, 0, 0), r)
            if ends is None:
                continue
            xw = cx + s * w / 2
            pts = [(cy - d / 2, z)]
            for i in range(rows + 1):
                y, pz = point(i / rows, -1)
                if y - cy >= -d / 2:
                    pts.append((y, max(z, pz - 0.5)))
            pts += [(2 * cy - y, pz) for y, pz in reversed(pts)]
            clean = [pts[0]]
            for p in pts[1:]:
                if abs(p[0] - clean[-1][0]) > 0.01 or abs(p[1] - clean[-1][1]) > 0.01:
                    clean.append(p)
            n = len(clean)
            verts = [(xw - s * 0.5, y, pz) for y, pz in clean] + [(xw, y, pz) for y, pz in clean]
            faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
            self.add(b, m, verts, faces, ends)
            self.beam(m, (xw, cy, z), (xw, cy, z + rise - 1.0), 0.6, 0.45, TIMBER, (s, 0, 0))
            self.beam(m, (xw, cy - d / 2, z), (xw, cy + d / 2, z), 0.65, 0.5, TIMBER, (s, 0, 0))
            self.beam(m, (xw, cy - d * 0.24, z + rise * 0.4), (xw, cy + d * 0.24, z + rise * 0.4), 0.5, 0.45, TIMBER, (s, 0, 0))
        if solid:
            for k, frac in enumerate((0.8, 0.5, 0.22)):
                self.solid(m, (cx, cy, z + rise * (k + 0.5) / 3.2), (w, d * frac + 1, rise / 3.2))

    def cone(self, m, cx, cy, z0, radius, height, colours, rows=9, around=26, solid=True):
        r = self.roof

        def point(t, a, lift=0.0):
            rr = radius * (1 - t) ** 1.15 + 0.15 + lift
            return (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 + height * t + lift * 0.5)

        core = 16
        verts = [point(k / 6, 2 * math.pi * i / core, -0.35) for k in range(7) for i in range(core)]
        faces = [(k * core + i, k * core + (i + 1) % core, (k + 1) * core + (i + 1) % core, (k + 1) * core + i) for k in range(6) for i in range(core)]
        faces += [tuple(range(core - 1, -1, -1)), tuple(range(6 * core, 7 * core))]
        self.add(r, m, verts, faces, colours[0])
        for row in range(rows):
            t0, t1 = row / rows, min(1.0, (row + 1.35) / rows)
            count = max(7, round(around * (1 - t0)))
            for i in range(count):
                a0 = (i + 0.5 * (row % 2)) * 2 * math.pi / count
                step = 2 * math.pi / count * 0.94
                outline = [(t0, a0), (t0, a0 + step), (t1, a0 + step), (t1, a0)]
                lift = [0.34, 0.34, 0.05, 0.05]
                verts = [point(t, a, l) for (t, a), l in zip(outline, lift)] + [point(t, a, l - 0.24) for (t, a), l in zip(outline, lift)]
                faces = [(0, 1, 2, 3), (7, 6, 5, 4)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)]
                self.add(r, m, verts, faces, rng.choice(colours))
        self.box(r, m, (cx, cy, z0 + height + 1.2), (0.35, 0.35, 3.0), METAL)
        self.box(r, m, (cx, cy, z0 + height + 2.9), (0.9, 0.9, 0.9), GOLD, 0.2)
        if solid:
            for k in range(3):
                side = radius * (1.6 - k * 0.45)
                self.solid(m, (cx, cy, z0 + height * (k + 0.5) / 3.4), (side, side, height / 3.4))

    def pyramid(self, m, cx, cy, z0, radius, height, colours, sides=8):
        verts = [(cx + math.cos(2 * math.pi * (i + 0.5) / sides) * radius, cy + math.sin(2 * math.pi * (i + 0.5) / sides) * radius, z0) for i in range(sides)]
        for i in range(sides):
            a, b = verts[i], verts[(i + 1) % sides]
            self.add(self.roof, m, [a, b, (cx, cy, z0 + height)], [(0, 1, 2)], colours[i % len(colours)])
            self.beam(m, a, (cx, cy, z0 + height), 0.7, 0.7, CAP[1], (a[0] - cx, a[1] - cy, 0), self.roof)
        self.add(self.roof, m, verts, [tuple(range(sides - 1, -1, -1))], colours[0])
        self.box(self.roof, m, (cx, cy, z0 + height + 1.5), (0.4, 0.4, 4), METAL)
        self.box(self.roof, m, (cx, cy, z0 + height + 3.4), (1.2, 1.2, 1.2), GOLD, 0.3)
        for k in range(3):
            side = radius * (1.4 - k * 0.4)
            self.solid(m, (cx, cy, z0 + height * (k + 0.5) / 3.4), (side, side, height / 3.4))

    # -- trimmings -----------------------------------------------------------------
    def chimney(self, m, cx, cy, z0, top, size=2.4):
        z = z0
        while z < top:
            h = min(1.1, top - z)
            self.box(self.body, m, (cx + rng.uniform(-0.06, 0.06), cy, z + h / 2), (size, size, h - 0.12), rng.choice(WALL))
            z += 1.1
        self.box(self.body, m, (cx, cy, top + 0.2), (size + 0.8, size + 0.8, 0.45), CAP[0])
        for s in (-0.5, 0.5):
            self.box(self.body, m, (cx + s, cy, top + 0.95), (0.6, 0.6, 1.1), DOOR)

    def balcony(self, m, x, y, z, w, depth=3.0, face=0.0):
        f = m @ frame(x, y, z, face)
        self.box(self.body, f, (0, -depth / 2, -0.25), (w, depth, 0.5), TIMBER)
        for s in (-1, 1):
            self.beam(f, (s * (w / 2 - 0.6), 0, -2.6), (s * (w / 2 - 0.6), -depth + 0.6, -0.5), 0.5, 0.5, TIMBER_DARK, (s, 0, 0))
        count = max(4, round(w / 1.4))
        for i in range(count + 1):
            self.box(self.body, f, (-w / 2 + i * w / count, -depth + 0.2, 1.3), (0.28, 0.28, 2.6), TIMBER_DARK)
        self.box(self.body, f, (0, -depth + 0.2, 2.7), (w + 0.4, 0.45, 0.4), TIMBER)
        for s in (-1, 1):
            self.box(self.body, f, (s * w / 2, -depth / 2, 2.7), (0.4, depth, 0.4), TIMBER)
        self.solid(f, (0, -depth / 2, -0.25), (w, depth, 0.5))

    def brackets(self, m, cx, y, z, w, out=-1, reach=1.2):
        count = max(3, round(w / 3.2))
        for i in range(count + 1):
            x = cx - w / 2 + 0.4 + i * (w - 0.8) / count
            self.box(self.body, m, (x, y + out * reach / 2, z - 0.3), (0.55, reach + 0.4, 0.55), TIMBER_DARK)
            self.beam(m, (x, y, z - 1.8), (x, y + out * reach, z - 0.4), 0.45, 0.45, TIMBER_DARK, (1, 0, 0))

    def sign(self, m, x, y, z, kind):
        f = m @ frame(x, y, z)
        self.beam(f, (0, 0, 0), (0, -3.4, 0), 0.35, 0.35, METAL, (1, 0, 0))
        self.beam(f, (0, 0, -2.0), (0, -2.4, -0.1), 0.25, 0.25, METAL, (1, 0, 0))
        for dy in (-1.0, -3.0):
            self.box(self.body, f, (0, dy, -0.7), (0.12, 0.12, 1.2), METAL)
        self.box(self.body, f, (0, -2.0, -2.6), (0.35, 3.2, 2.8), TIMBER_DARK, 0.1)
        for s in (-0.25, 0.25):
            g = f @ frame(s, -2.0, -2.6)
            if kind == "anvil":
                for c, dims, col in (((0, 0, 0.35), (0.12, 2.2, 0.6), CAP[1]), ((0, 0, -0.25), (0.12, 0.8, 0.6), CAP[1]), ((0, 0, -0.75), (0.12, 1.6, 0.4), CAP[1])):
                    self.box(self.body, g, c, dims, col)
            elif kind == "mug":
                self.box(self.body, g, (0, 0.1, -0.15), (0.12, 1.2, 1.5), GOLD)
                self.box(self.body, g, (0, -0.85, -0.1), (0.12, 0.45, 0.8), GOLD)
                self.box(self.body, g, (0, 0.1, 0.75), (0.14, 1.5, 0.55), CREAM)
            elif kind == "loaf":
                self.box(self.body, g, (0, 0, -0.1), (0.14, 2.3, 1.1), AMBER[1], 0.05)
                for i in (-0.6, 0, 0.6):
                    self.box(self.body, g, (0, i, 0.3), (0.18, 0.18, 0.7), AMBER[2])
            elif kind == "book":
                self.box(self.body, g, (0, 0, 0), (0.12, 1.9, 1.8), BLUE[1])
                self.box(self.body, g, (0, -0.1, 0), (0.16, 1.5, 1.4), CREAM)
            elif kind == "needle":
                self.box(self.body, g, (0, 0, 0), (0.14, 0.25, 2.2), CAP[1])
                self.box(self.body, g, (0, 0, -0.5), (0.12, 1.6, 0.8), PLUM[1])
            else:
                self.box(self.body, g, (0, 0, -0.1), (0.14, 1.6, 1.6), DOOR)
                self.box(self.body, g, (0, 0, -0.1), (0.18, 1.8, 0.3), METAL)

    def banner(self, m, x, y, z, w, h, colour):
        self.box(self.body, m, (x, y - 0.3, z), (w + 0.8, 0.3, 0.3), METAL)
        self.add(self.body, m, [(x - w / 2, y - 0.4, z), (x + w / 2, y - 0.4, z), (x + w / 2, y - 0.4, z - h),
                                (x, y - 0.4, z - h + w / 2), (x - w / 2, y - 0.4, z - h),
                                (x - w / 2, y - 0.25, z), (x + w / 2, y - 0.25, z), (x + w / 2, y - 0.25, z - h),
                                (x, y - 0.25, z - h + w / 2), (x - w / 2, y - 0.25, z - h)],
                 [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], colour)
        self.box(self.body, m, (x, y - 0.45, z - h * 0.4), (w * 0.4, 0.1, w * 0.4), GOLD, tilt=Matrix.Rotation(math.pi / 4, 3, "Y"))

    def crenels(self, m, a, b, z, depth=1.6, g=None):
        g = g or self.body
        a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
        along = b - a
        count = max(1, int(along.length // 5))
        rot = Matrix.Rotation(math.atan2(along.y, along.x), 3, "Z")
        for i in range(count):
            p = a + along * ((i + 0.5) / count)
            self.box(g, m, (p.x, p.y, z + 1.4), (2.8, depth, 2.8), rng.choice(WALL), tilt=rot)


def split(obj, coll, most=17000, tall=1400):
    """Cut a mesh too big for Roblox (too many triangles, or taller than the engine's mesh limit) into Name, Name2, Name3."""
    obj.data.calc_loop_triangles()
    total = len(obj.data.loop_triangles)
    pieces = -(-total // most)
    high = max((v.co.z for v in obj.data.vertices), default=0) - min((v.co.z for v in obj.data.vertices), default=0)
    if pieces < 2 and high <= tall:
        return [obj]
    faces = [len(p.vertices) - 2 for p in obj.data.polygons]
    keys, run = [], 0
    for count, poly in zip(faces, obj.data.polygons):
        keys.append((min(pieces - 1, run * pieces // total), int(poly.center.z // tall)))
        run += count
    order = sorted(set(keys))
    owner = [order.index(k) for k in keys]
    pieces = len(order)
    made = []
    for n in range(pieces):
        copy = obj.copy()
        copy.data = obj.data.copy()
        coll.objects.link(copy)
        copy["size"] = obj["size"]
        bm = bmesh.new()
        bm.from_mesh(copy.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if owner[i] != n], context="FACES")
        bm.to_mesh(copy.data)
        bm.free()
        copy.data.update()
        made.append(copy)
    name = obj.name
    bpy.data.objects.remove(obj)
    for n, copy in enumerate(made):
        copy.name = name + (str(n + 1) if n else "")
    return made


def publish(assets, spacing=420):
    """Put every asset's groups into the kit collection, each asset in its own spot so bakes do not shade each other."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    coll = bpy.data.collections.get("fae_kit")
    if not coll:
        coll = bpy.data.collections.new("fae_kit")
        bpy.context.scene.collection.children.link(coll)
    solids, over = {}, []
    for i, a in enumerate(assets):
        for part, g in (a.groups() if hasattr(a, "groups") else (("Body", a.body), ("Roof", a.roof), ("Glow", a.glow))):
            if not g.bm.faces:
                g.bm.free()
                continue
            obj = g.build(coll)
            obj.location = ((i % 6) * spacing, (i // 6) * spacing, 0)
            obj["size"] = 64 if part == "Glow" else a.size
            for made in split(obj, coll):
                made.data.calc_loop_triangles()
                tris = len(made.data.loop_triangles)
                print(made.name, "tris", tris, "dims", tuple(round(v) for v in made.dimensions))
                if tris > 20000:
                    over.append((made.name, tris))
        solids[a.name] = a.solids
    assert not over, f"over the mesh limit: {over}"
    return solids
