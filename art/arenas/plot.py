"""The ground under a boss arena and the pieces that stand on it. Everything is built where it will stand, on the heights
of the real terrain (ground.json, casts in the place), in studs: X east, Z south as in the game, h above the arena's
datum. One Plot is one FBX with one colour map; every part of it becomes one MeshPart."""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mobs"))
import kit
from kit import Body, mix, noise, ramp, rgb
from shapes import at, box, curve, lathe, lock, rot, sheet, tube, turned

kit.OUT = os.path.normpath(os.path.join(HERE, "..", "out", "arenas"))
S = 2.8         # the golem's scale, so noise, cracks and shading are as big as on him
GROUND = json.load(open(os.path.join(HERE, "ground.json")))


class Ground:
    def __init__(self, name, datum):
        g = GROUND[name]
        self.fine, self.wide, self.datum, self.middle = g["fine"], g["wide"], datum, g["middle"]
        for q in (self.fine, self.wide):
            q["a"] = np.array(q["rows"], float)

    def __call__(self, X, Z):
        X, Z = np.asarray(X, float), np.asarray(Z, float)
        out = self._read(self.wide, X, Z)
        near = np.maximum(np.abs(X), np.abs(Z)) <= self.fine["half"]
        return np.where(near, self._read(self.fine, X, Z), out) - self.datum

    @staticmethod
    def _read(g, X, Z):
        a, n = g["a"], len(g["a"])
        x, z = np.clip((X + g["half"]) / g["step"], 0, n - 1.001), np.clip((Z + g["half"]) / g["step"], 0, n - 1.001)
        i, j = x.astype(int), z.astype(int)
        u, v = x - i, z - j
        return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def game(p):
    """Blender studs to X, h, Z."""
    return -p[0], p[2], p[1]


def spot(X, Z, h=0.0):
    return Vector((-X, Z, h))


class Plot(Body):
    def __init__(self, name, ground):
        super().__init__(name, S)
        self.ground, self.solids, self.lights = ground, [], []
        self.loose = {}

    # ---- places

    def polar(self, deg, r):
        t = math.radians(deg)
        return r * math.cos(t), r * math.sin(t)

    def h(self, X, Z):
        return float(self.ground(X, Z))

    def frame(self, deg, r, up=0.0, turn=0.0, h=None):
        """Local x along the rim, y outwards, z up, standing on the ground. deg 0 is east, 90 south, -90 north."""
        X, Z = self.polar(deg, r)
        t = math.radians(deg)
        o = Vector((-math.cos(t), math.sin(t), 0))
        s = Vector((math.sin(t), math.cos(t), 0))
        m = Matrix((s, o, (0, 0, 1))).transposed().to_4x4()
        m.translation = spot(X, Z, (self.h(X, Z) if h is None else h) + up)
        return m @ rot(0, 0, turn)

    def drop(self, m, x, y):
        """Height of the ground under a local point, in the local frame (which stands upright)."""
        p = m @ Vector((x, y, 0))
        return self.h(-p.x, p.y) - m.translation.z

    # ---- pieces

    def put(self, part, mat, shape, m=None, smooth=40, shut=True):
        """shut: a closed body whose faces are turned outwards; otherwise the faces are right as they are."""
        self.add(part, mat, turned(shape, m) if m else shape, smooth)
        self.loose[id(self.parts[part][-1])] = not shut

    def solid(self, m, size, kind="box"):
        """Something to bump into: a box of this size (local x, y, z) in the middle of the frame m."""
        X, h, Z = game(m.translation)
        axes = [game(m.to_3x3().col[i].normalized()) for i in range(3)]
        # game axes of the part: right = local x, up = local z, back = right x up
        r, u = Vector(axes[0]), Vector(axes[2])
        b = r.cross(u)
        self.solids.append({"kind": kind, "at": [X, h, Z], "size": [size[0], size[2], size[1]],
                            "rot": [r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z]})

    def light(self, m, reach):
        self.lights.append([*game(m.translation), reach])

    def build(self, size=1024, sunk=.5):
        self.objects = {}
        lost = 0
        for part, pieces in self.parts.items():
            bm = bmesh.new()
            kind = bm.faces.layers.int.new("kind")
            for piece in pieces:
                mat, (verts, faces), smooth = piece
                one = bmesh.new()
                vs = [one.verts.new(v) for v in verts]
                for f in faces:
                    if len(set(f)) > 2:
                        try:
                            one.faces.new([vs[i] for i in f])
                        except ValueError:
                            pass
                bmesh.ops.remove_doubles(one, verts=one.verts[:], dist=3e-4)
                bmesh.ops.triangulate(one, faces=one.faces[:])
                if not self.loose[id(piece)]:
                    bmesh.ops.recalc_face_normals(one, faces=one.faces[:])
                    if one.calc_volume(signed=True) < 0:
                        bmesh.ops.reverse_faces(one, faces=one.faces[:])
                co = np.array([v.co for v in one.verts])
                under = co[:, 2] < self.ground(-co[:, 0], co[:, 1]) - sunk
                one.verts.index_update()
                gone = [f for f in one.faces if all(under[v.index] for v in f.verts)]
                lost += len(gone)
                bmesh.ops.delete(one, geom=gone, context="FACES")
                for e in one.edges:
                    e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(smooth)
                for v in one.verts:
                    v.co /= S
                me = bpy.data.meshes.new("piece")
                one.to_mesh(me)
                one.free()
                n = len(bm.faces)
                bm.from_mesh(me)
                bm.faces.ensure_lookup_table()
                for f in bm.faces[n:]:
                    f[kind] = self.mats.index(mat)
                    f.smooth = True
                bpy.data.meshes.remove(me)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            me = bpy.data.meshes.new(part)
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(part, me)
            bpy.context.scene.collection.objects.link(ob)
            self.objects[part] = ob
        area = sum(p.area for o in self.objects.values() for p in o.data.polygons) * S * S
        print(f"mob {self.name}: {lost} triangles under the ground left out, {area:.0f} square studs")
        self.unwrap(size)
        self.size = size
        return self

    def unwrap(self, size):
        obs = list(self.objects.values())
        for o in obs:
            o.data.uv_layers.new(name="UVMap")
        self.select(obs)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0)
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        for shape in ("AABB", "CONCAVE"):
            bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=1.6 / size, shape_method=shape)
        bpy.ops.object.mode_set(mode="OBJECT")

    def shade_bake(self):
        # shading is soft, so a large map gets it from a small bake
        big, self.size = self.size, min(self.size, 1024)
        out = super().shade_bake()
        k, self.size = big // self.size, big
        return np.kron(out, np.ones((k, k, 1), out.dtype)) if k > 1 else out

    # ---- out

    def export(self):
        copies, card = [], {"name": self.name, "parts": {}, "solids": self.solids, "lights": self.lights, "size": self.size}
        for part, o in self.objects.items():
            me = o.data.copy()
            me.transform(Matrix.Scale(S, 4))
            co = np.array([v.co for v in me.vertices])
            lo, hi = co.min(0), co.max(0)
            X, h, Z = game((lo + hi) / 2)
            d = hi - lo
            card["parts"][part] = {"at": [round(float(v), 3) for v in (X, h, Z)], "size": [round(float(v), 3) for v in (d[0], d[2], d[1])],
                                   "tris": len(me.polygons), "color": self.mean[part]}
            o.name = part + "_design"
            c = bpy.data.objects.new(part, me)
            bpy.context.scene.collection.objects.link(c)
            copies.append(c)
        self.select(copies)
        self.fbx(self.name + ".fbx")
        for c in copies:
            bpy.data.objects.remove(c)
        os.makedirs(os.path.join(HERE, "cards"), exist_ok=True)
        with open(os.path.join(HERE, "cards", self.name + ".json"), "w", newline="\n") as f:
            json.dump(card, f, indent=1)
        print(f"mob {self.name}: {sum(p['tris'] for p in card['parts'].values())} triangles in {len(card['parts'])} parts, "
              f"{len(self.solids)} solids, atlas {self.fill:.0%} full: " + ", ".join(f"{k} {v['tris']}" for k, v in card["parts"].items()))
        return card


# ---------------------------------------------------------------- stone

def worn(shape, seed, wear):
    v, f = shape
    r = np.random.default_rng(seed)
    return [tuple(np.array(p) + r.uniform(-wear, wear, 3)) for p in v], f


def block(w, d, h, bevel, bare="lrtbfk", seed=0, wear=.07, flare=0.0, slant=None):
    """A stone of a wall with only the sides that can be seen: l r along x, f front (-y), k back, t b. Front and back
    are pillowed, so that a wall is not a flat sheet."""
    x, y, z = w / 2, d / 2, h / 2
    b = min(bevel, x * .45, z * .45)
    ring = lambda i, yy: [(-x + i, yy, -z + i), (x - i, yy, -z + i), (x - i, yy, z - i), (-x + i, yy, z - i)]
    v = ring(b, -y) + ring(0, -y + b) + ring(0, y - b) + ring(b, y)
    if slant:
        # the ends follow a line that runs askew: how far left and right move at the bottom and at the top
        (l0, l1), (r0, r1) = slant
        up = lambda p: p[2] / h + .5
        v = [(p[0] + (l0 + (l1 - l0) * up(p) if p[0] < 0 else r0 + (r1 - r0) * up(p)), p[1], p[2]) for p in v]
    v = [(p[0] * (1 + flare * p[1]), p[1], p[2]) for p in v]
    f = []
    if "f" in bare:
        f.append((0, 1, 2, 3))
        f += [(4 + i, 4 + (i + 1) % 4, (i + 1) % 4, i) for i in range(4)]
    if "k" in bare:
        f.append((15, 14, 13, 12))
        f += [(12 + i, 12 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)]
    for i, side in enumerate("brtl"):
        if side in bare:
            f.append((8 + i, 8 + (i + 1) % 4, 4 + (i + 1) % 4, 4 + i))
    return worn((v, f), seed, wear)


def rough(size, bevel, seed, wear=.07, taper=1.0):
    return worn(box(size, bevel, taper), seed, wear)


def masonry(plot, part, line, length, depth, profile, seed, course=2.3, stone=4.2, hole=None, bevel=.28, mat="stone", low=None, loose=.0, bend=None, lying=False):
    """A dry wall. line(u) -> frame at u studs along it whose x runs along, y through the wall and z up from the plot's
    datum. profile(u) -> height of its top above the datum. hole(h) -> list of (from, to) that are open at a height."""
    r = np.random.default_rng(seed)
    us = np.linspace(0, length, max(int(length), 2))
    foot = low if low is not None else min(plot.drop(line(u), 0, y) for u in us for y in (-depth / 2, depth / 2)) - .8
    top = max(profile(u) for u in us)
    rows, z = [], foot
    while z < top:
        h = course * r.uniform(.82, 1.2)
        mid = z + h / 2
        spans, slants = [(0, length)], {}
        gaps = hole(mid) if hole else ()
        if gaps:
            under, over_ = hole(z + .05), hole(z + h - .05)
            for g, (a, b) in enumerate(gaps):
                u0, u1 = (under[g], over_[g]) if len(under) == len(over_) == len(gaps) else ((a, b), (a, b))
                slants[a], slants[b] = (u0[0] - a, u1[0] - a), (u0[1] - b, u1[1] - b)
        for a, b in gaps:
            spans = [s for p, q in spans for s in ((p, min(q, a)), (max(p, b), q)) if s[1] - s[0] > .5]
        row = []
        for p, q in spans:
            n = max(1, round((q - p) / stone + r.uniform(-.3, .3)))
            cuts = np.linspace(p, q, n + 1)
            cuts[1:-1] += r.uniform(-.28, .28, n - 1) * (q - p) / n
            for a, b in zip(cuts, cuts[1:]):
                if z + h * .55 <= profile((a + b) / 2) + r.uniform(-.25, .25) * course * loose:
                    row.append((a, b))
        rows.append((z, h, row, slants))
        z += h
    for i, (z, h, row, slants) in enumerate(rows):
        above, below = (rows[i + 1][2] if i + 1 < len(rows) else []), (rows[i - 1][2] if i else [(0, length)])
        cover = lambda other, a, b: sum(max(0, min(b, q) - max(a, p)) for p, q in other) > (b - a) * .97
        for k, (a, b) in enumerate(row):
            m = line((a + b) / 2)
            if not lying and max(plot.drop(m, 0, -depth / 2), plot.drop(m, 0, depth / 2)) > z + h + .3:
                continue
            bare = "fk"
            bare += "" if cover(above, a, b) else "t"
            bare += "" if i == 0 or cover(below, a, b) else "b"
            bare += "" if any(abs(q - a) < .02 for _, q in row) else "l"
            bare += "" if any(abs(p - b) < .02 for p, _ in row) else "r"
            s = int(r.integers(1 << 30))
            out = r.uniform(-.14, .14)
            tilt = r.uniform(-1, 1) * (2.4 if "t" in bare else .6)
            what = mat(a, b, z, h) if callable(mat) else mat
            if what == "stone":
                what = ("stone", "stone", "stone2", "stone3")[int(r.integers(4))]
            slant = (slants.get(a, (0, 0)), slants.get(b, (0, 0))) if a in slants or b in slants else None
            plot.put(part, what, block(b - a, depth + r.uniform(-.1, .24), h, bevel, bare, s, flare=1 / bend if bend else 0, slant=slant), m @ at(0, out, z + h / 2, rot(0, tilt, r.uniform(-1.2, 1.2))), 30, shut=False)
    return rows


def bump(plot, line, length, depth, rows, step):
    """Boxes for a wall that masonry has laid: a column every step studs, one box for every run of courses in it."""
    n = max(1, round(length / step))
    for i in range(n):
        u, runs = (i + .5) * length / n, []
        for z, h, row, _ in rows:
            if any(a <= u <= b for a, b in row):
                if runs and abs(runs[-1][1] - z) < .01:
                    runs[-1][1] = z + h
                else:
                    runs.append([z, z + h])
        for a, b in runs:
            m = line(u)
            if b > plot.drop(m, 0, 0) + .4:
                plot.solid(m @ at(0, 0, (a + b) / 2), (length / n + .1, depth, b - a))


def rubble(plot, part, spots, seed, mat="stone"):
    """spots: (deg, r, size)."""
    r = np.random.default_rng(seed)
    for deg, far, size in spots:
        w = [size * r.uniform(.7, 1.25), size * r.uniform(.6, 1.0), size * r.uniform(.5, .8)]
        m = plot.frame(deg, far, w[2] * r.uniform(.12, .34), r.uniform(0, 360)) @ rot(r.uniform(-16, 16), r.uniform(-16, 16), 0)
        plot.put(part, mat, rough(w, size * .11, int(r.integers(1 << 30)), size * .035), m, 30)
        if size > 2.6:
            plot.solid(m, [q * .94 for q in w])


# ---------------------------------------------------------------- growth

def stem_solids(plot, path, rr, inner, tall=12.0, least=.45):
    """Boxes along the thick part of a stem, as high as anybody jumps, never on the fighting floor."""
    n = len(path) - 1
    step = max(1, round(3.2 / max(math.dist(path[0], path[1]), .1)))
    for i in range(0, n, step):
        a, b = Vector(path[i]), Vector(path[min(i + step, n)])
        w = float(min(rr[i], rr[min(i + step, n)]))
        c = (a + b) / 2
        up = c.z - plot.h(-c.x, c.y)
        if w < least or up > tall or up < -w or min(math.hypot(a.x, a.y), math.hypot(b.x, b.y)) - w < inner:
            continue
        m = Matrix.Translation(c) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
        plot.solid(m, (w * 1.7, w * 1.7, (b - a).length + w * .4))


def fluted(path, radii, segs=10, flutes=5, deep=.20, twist=.22):
    """An old stem: ribs that wind round it, so that it is wood and no pipe."""
    from shapes import _skin
    pts, verts, rings, side = [Vector(p) for p in path], [], [], None
    n = len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is None:
            side = d.cross(Vector((.2, .1, 1))).normalized()
        side = (side - d * side.dot(d)).normalized()
        other = d.cross(side)
        if radii[i] < .03:
            rings.append([len(verts)])
            verts.append(tuple(p))
            continue
        rings.append(list(range(len(verts), len(verts) + segs)))
        knot = 1 + .07 * math.sin(i * 2.7)
        for j in range(segs):
            t = math.tau * j / segs
            q = radii[i] * knot * (1 + deep * math.cos(flutes * t))
            verts.append(tuple(p + (side * math.cos(t + twist * i) + other * math.sin(t + twist * i)) * q))
    return verts, _skin(rings)


def briar(plot, part, points, radii, seed, segs=7, thorn=1.0, gap=2.2, samples=None, leaf=0.0, mat="briar", first=1, inner=None):
    """A bramble along points (blender studs) with its thorns, returns the path. inner: solid from this far out on."""
    r = np.random.default_rng(seed)
    long = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
    n = samples or max(5, int(long / max(gap, 1.4)))
    path = curve(points, n)
    x = np.linspace(0, len(radii) - 1, n)
    rr = np.interp(x, range(len(radii)), radii)
    if segs >= 9:
        plot.put(part, mat, fluted(path, [float(q) for q in rr], segs), None, 75)
    else:
        plot.put(part, mat, tube(path, [float(q) if q > .02 else 0 for q in rr], segs, twist=.12), None, 75)
    if inner:
        stem_solids(plot, path, rr, inner)
    side = r.uniform(0, math.tau)
    for i in range(first, n - 1):
        side += 2.4 + r.uniform(-.4, .4)
        d = (Vector(path[i + 1]) - Vector(path[i - 1])).normalized()
        a = d.cross(Vector((.13, .2, 1))).normalized()
        b = d.cross(a)
        out = a * math.cos(side) + b * math.sin(side)
        w = float(rr[i])
        p = Vector(path[i]) + out * w * .72
        long_ = thorn * (.55 + w * 1.05) * r.uniform(.8, 1.2)
        plot.put(part, "thorn", tube([p, p + out * long_ * .5 + d * long_ * .08, p + out * long_ + d * long_ * .36], [w * .34 + .06, w * .20 + .04, 0], 3), None, 35)
        if leaf and r.random() < leaf:
            q = Vector(path[i]) - out * w * .7
            leaves(plot, part, q, -out, 1.5 + w * .5, r)
    return path


def leaf_shape(p, d, up, size):
    """One leaf, folded along its rib, with a back."""
    d, up = Vector(d).normalized(), Vector(up)
    side = d.cross(up).normalized()
    up = side.cross(d).normalized()
    p = Vector(p)
    mid = p + d * size * .48 - up * size * .06
    v = [p, mid + side * size * .30 + up * size * .10, p + d * size - up * size * .16, mid - side * size * .30 + up * size * .10, mid]
    v += [q - up * .03 * size for q in v]
    f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (6, 5, 9), (7, 6, 9), (8, 7, 9), (5, 8, 9)]
    if (v[1] - v[0]).cross(v[4] - v[0]).dot(up) < 0:
        f = [tuple(reversed(q)) for q in f]
    return [tuple(q) for q in v], f


def leaves(plot, part, p, out, size, r, count=3):
    out = Vector(out).normalized()
    for k in range(count):
        turn = Matrix.Rotation((k - 1) * .95 + r.uniform(-.3, .3), 3, "Z") @ Matrix.Rotation(r.uniform(-.5, .5), 3, "X")
        d = (turn @ out + Vector((0, 0, -.25))).normalized()
        plot.put(part, "leaf", leaf_shape(p, d, Vector((0, 0, 1)) + out * .4, size * r.uniform(1.15, 1.7)), None, 30, shut=False)


def thin_sheet(grid, thick):
    """A petal: front and back meet along the rim, so it costs nothing at the edge."""
    rows, cols = len(grid), len(grid[0])
    front = [Vector(p) for row in grid for p in row]
    v, back = list(front), []
    n = (front[cols] - front[0]).cross(front[1] - front[0]).normalized()
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            if 0 < r < rows - 1 and 0 < c < cols - 1:
                back.append(len(v))
                v.append(front[i] + n * thick)
            else:
                back.append(i)
    f = []
    for r in range(rows - 1):
        for c in range(cols - 1):
            q = (r * cols + c, r * cols + c + 1, (r + 1) * cols + c + 1, (r + 1) * cols + c)
            f += [q, tuple(back[i] for i in reversed(q))]
    return [tuple(p) for p in v], f


def rose(plot, part, p, face, size, seed, rings=3):
    """The witch's own flower: sheets of petal curling back round a closed heart. face: where it looks."""
    m = Matrix.Translation(Vector(p)) @ Vector(face).to_track_quat("Z", "Y").to_matrix().to_4x4()
    r = np.random.default_rng(seed)
    plot.put(part, "heart", turned(lathe([(0, 0), (.30 * size, .16 * size), (.27 * size, .44 * size), (.10 * size, .56 * size), (0, .50 * size)], 6), m), None, 60)
    for ring in range(rings):
        n, far = 4 + ring, (.44, .72, 1.02)[ring] * size
        lift = (.58, .44, .20)[ring] * size
        for i in range(n):
            t = math.tau * (i + ring * .5) / n + r.uniform(-.12, .12)
            wide = math.tau / n * .66
            grid = []
            for v, (k, zz) in enumerate(((.20, .02), (.86, .92), (1.16, .84))):
                row = []
                for u in (-1, 0, 1):
                    a = t + u * wide * (.72 if v == 0 else 1.0 if v < 2 else .66)
                    q = far * k * (1 - .06 * abs(u))
                    row.append((q * math.cos(a), q * math.sin(a), lift * zz + .03 * size * abs(u)))
                grid.append(row)
            plot.put(part, "petal", turned(thin_sheet(grid, .06 * size), m), None, 70)
    for i in range(3):
        t = math.tau * i / 3 + 1
        plot.put(part, "leaf", turned(leaf_shape((0, 0, -.05 * size), (math.cos(t), math.sin(t), -.10), (0, 0, 1), 1.75 * size), m), None, 30, shut=False)


def _ring(verts, rows, pts):
    rows.append(list(range(len(verts), len(verts) + len(pts))))
    verts += pts


BLADES = {  # length, half width, share of the point, bend, guard, droop, grip
    "great": (9.6, .52, .12, 0, 1.55, 0, 2.6), "katana": (8.0, .27, .08, .62, .42, 0, 2.3), "leaf": (7.0, .55, .30, 0, .85, -.2, 1.7),
    "claymore": (9.0, .42, .10, 0, 1.45, .42, 2.5), "rapier": (7.6, .17, .16, 0, .75, .15, 1.4), "falchion": (6.6, .50, .12, .45, .80, .1, 1.6),
    "long": (7.8, .36, .10, 0, 1.15, 0, 1.8)}


def sword(plot, part, kind, m, scale=1.0, broken=0.0, wrap=None):
    """Point down in the ground: the origin of m is where it enters, +z runs up the blade to the pommel."""
    from shapes import _skin
    long, w, tip, bend, guard, droop, grip = BLADES[kind]
    deep = long * .16
    up = lambda s: Matrix.Scale(scale, 4) @ at(0, 0, 0) if s else None
    m = m @ Matrix.Scale(scale, 4)
    verts, rows = [], []
    for u in (0, .33, .66, 1):
        z = long * (1 - u) - deep
        k = (1 - .18 * u) * (.72 + .5 * math.sin(math.pi * min(u * 1.25, 1)) if kind == "leaf" else 1)
        if u == 1:
            k *= .55
        x = bend * u * u
        _ring(verts, rows, [(x + w * k, 0, z), (x, .10, z), (x - w * k, 0, z), (x, -.10, z)])
    if not broken:
        plot.put(part, "steel", turned((verts, _skin(rows)), m), None, 25)
    top = long - deep
    if broken:
        # only the hilt end is left, laid or stuck by whoever calls
        plot.put(part, "steel", turned((verts[:8] , _skin(rows[:2])), m), None, 25)
    plot.put(part, "gold", turned(tube([(-guard, 0, top + droop), (0, 0, top), (guard, 0, top + droop)], [.13, .20, .13], 5), m), None, 40)
    plot.put(part, "grip", turned(tube([(0, 0, top + .1), (0, 0, top + grip)], [.15, .15], 6), m), None, 60)
    plot.put(part, "gold", turned(lathe([(0, -.26), (.26, 0), (0, .24)], 6), m @ at(0, 0, top + grip + .1)), None, 40)
    if wrap is not None:
        r = np.random.default_rng(wrap)
        a0 = r.uniform(0, 6)
        pts = [m @ Vector(((w + .16) * math.cos(a0 + t * 9) * .9, (w + .16) * math.sin(a0 + t * 9) * .7, -deep * .1 + t * top * .92)) for t in np.linspace(0, 1, 9)]
        briar(plot, part, pts, [.20, .17, .12, 0], wrap, 5, .8, 1.2, samples=12)


# ---------------------------------------------------------------- colour

STONE, STONE_DEEP, STONE_PALE, MORTAR = rgb("A79F8B"), rgb("6A6459"), rgb("CEC6B0"), rgb("4C4740")
MOSS, MOSS_DEEP, MOSS_PALE = rgb("677544"), rgb("3B4A34"), rgb("8C9658")
ROOT, ROOT_DEEP, ROOT_PALE = rgb("6B513B"), rgb("38291F"), rgb("8E7150")
IRON, IRON_PALE, GOLD, STEEL, STEEL_DEEP, RUST = rgb("3B3836"), rgb("6C665F"), rgb("C2944A"), rgb("C6CDD6"), rgb("76808F"), rgb("8A5136")
THORN, BRIAR, BRIAR_DEEP = rgb("EADDBE"), rgb("6E3F42"), rgb("3B2230")
WINE, WINE_DEEP, WINE_PALE, DRY = rgb("93344A"), rgb("491A30"), rgb("C8646A"), rgb("B08660")
GREEN, GREEN_DEEP, GREEN_PALE = rgb("4C6149"), rgb("253630"), rgb("8C9A62")
WOOD, WOOD_DEEP = rgb("6E4A34"), rgb("3A2620")
EARTH = rgb("4A3D2E")


def colours(c, ground, mossy=.5):
    """The bosses' stone, root, briar and steel, by the place of every texel."""
    P, N = c.P, c.N
    up = c.z * S - ground(-c.x * S, c.y * S)        # studs above the ground
    top = N[:, 2]
    out = np.zeros_like(P)
    grain, cloud = noise(P, 9, 1), noise(P, .9, 2)

    def put(m, colour):
        w = c.mat(m)
        if w.any():
            out[w] = colour[w] if np.ndim(colour) == 2 else colour
    st = mix(STONE, STONE_DEEP, ramp(cloud, .44, .74) * .55 + ramp(-top, .2, 1) * .25)
    st = mix(st, STONE_PALE, ramp(grain, .52, .8) * .30 + c.edge * .5)
    pits = noise(P, 22, 23, 2)
    st = mix(st, STONE_DEEP * .85, ramp(pits, .64, .84) * .22)
    crack = np.abs(noise(P, 2.6, 21) - .5)
    st = mix(st, MORTAR, ramp(-crack, -.014, -.003) * .55)
    streak = ramp(noise(P * (4, 4, .5), 1.6, 7), .56, .76) * ramp(1 - np.abs(top), .3, .8) * ramp(noise(P, .55, 31), .46, .62)
    st = mix(st, STONE_DEEP * .75, ramp(-up, -4.5, 0) * .45)
    green = mix(MOSS, MOSS_DEEP, ramp(noise(P, 7, 6), .4, .7))
    green = mix(green, MOSS_PALE, ramp(grain, .6, .85) * .6)
    moss = ramp(top + (noise(P, 3.2, 5) - .5) * 1.5, mossy, mossy + .35)
    foot = ramp(-up + (noise(P, 2.2, 17) - .5) * 5, -1.6, .8)
    for name, tone, much in (("stone", STONE, 0), ("stone2", STONE_DEEP, .42), ("stone3", rgb("B7A583"), .45)):
        one = mix(st, tone, much)
        # rain has drawn dark lines from every ledge
        one = mix(one, STONE_DEEP * .72, ramp(noise(P * (5, 5, .35), 1.7, 51), .56, .74) * ramp(1 - np.abs(top), .4, .9) * .42)
        put(name, mix(mix(one, green, np.maximum(moss * .9, streak * .75)), mix(green, EARTH, .5), foot * .75))
    put("scar", mix(mix(st, STONE_PALE, .30 + ramp(grain, .4, .7) * .3), MORTAR, ramp(cloud, .5, .8) * .25))
    strands = noise(P * (6, 6, 1.0), 2.0, 9)
    rt = mix(ROOT, ROOT_DEEP, ramp(strands, .42, .62) * .75)
    rt = mix(rt, ROOT_PALE, c.edge * .4 + ramp(top, .4, 1) * .35)
    rt = mix(rt, green, ramp(top + (noise(P, 2.4, 8) - .5) * 1.8, .60, 1.0) * .8)
    put("root", mix(rt, EARTH * .8, ramp(-up, -1.2, 0) * .5))
    ir = mix(mix(IRON, IRON_PALE, c.edge * .7 + ramp(grain, .55, .8) * .25), RUST, ramp(noise(P, 4, 12), .50, .72) * .65)
    put("iron", ir)
    grid = noise(P * (5, 5, .8), 2.6, 10)
    put("wood", mix(mix(WOOD, WOOD_DEEP, ramp(grid, .42, .64) * .7), rgb("94694A"), c.edge * .5))
    put("gold", mix(GOLD, rgb("7C5530"), ramp(noise(P, 3, 2), .45, .75) * .6))
    put("grip", mix(rgb("6B3A3E"), rgb("33202A"), (np.sin((c.z + c.x) * 40) > .1) * .8))
    steel = mix(STEEL, STEEL_DEEP, ramp(noise(P * (1.5, 1.5, 2), 4, 6), .48, .70) * .6)
    steel = mix(steel, RUST, np.maximum(ramp(noise(P, 3, 13), .54, .74) * .7, ramp(-up, -2.2, 0) * .6))
    put("steel", steel)
    bri = mix(BRIAR, BRIAR_DEEP, ramp(noise(P, 2.1, 9), .40, .70) * .45 + ramp(noise(P, 11, 19), .46, .70) * .35 + ramp(-c.ao, -.80, -.45) * .5)
    bri = mix(bri, rgb("A8685A"), c.edge * .7 + ramp(top, .3, 1) * .25)
    bri = mix(bri, green, ramp(top + (noise(P, 2.0, 18) - .5) * 1.8, .80, 1.2) * .55)
    put("briar", mix(bri, EARTH * .7, ramp(-up, -1.0, 0) * .5))
    put("thorn", mix(THORN, rgb("B08A62"), ramp(grain, .5, .8) * .5))
    lf = mix(mix(GREEN, GREEN_DEEP, ramp(noise(P, 5, 8), .45, .68) * .7), GREEN_PALE, c.edge * .45 + ramp(grain, .6, .85) * .3)
    put("leaf", lf)
    put("vine", mix(MOSS_DEEP, ROOT, ramp(grain, .4, .7) * .6))
    pet = mix(mix(WINE, rgb("B8465A"), .55), WINE_DEEP, ramp(noise(P, 4, 11), .52, .78) * .35 + ramp(-c.ao, -.60, -.15) * .7)
    pet = mix(pet, WINE_PALE, c.edge * .9 + ramp(grain, .56, .9) * .25 + ramp(c.ao, .82, 1.0) * .35)
    put("petal", mix(pet, DRY, ramp(noise(P, 2.2, 14), .70, .86) * .4))
    put("heart", mix(WINE_DEEP, WINE, ramp(grain, .5, .8) * .6))
    # what lies on the fighting floor stays close to the earth, so that every warning stands out from it
    pave = mix(mix(STONE_DEEP, STONE, .34 + ramp(grain, .45, .8) * .26 + c.edge * .3), STONE_DEEP * .72, ramp(pits, .55, .78) * .55 + ramp(-crack, -.022, -.004) * .5)
    grown = ramp(noise(P, 1.5, 41) + (noise(P, 6, 42) - .5) * .35, .44, .62)
    put("pave", mix(pave, mix(mix(MOSS_DEEP, MOSS, .35), EARTH, ramp(noise(P, 2.6, 43), .4, .6) * .8), grown * .8))
    put("fallen", mix(mix(WINE_DEEP, EARTH, .30), mix(DRY, EARTH, .62), ramp(noise(P, 1.1, 44), .42, .60)))
    dark = mix(np.array([.40, .34, .42]), np.ones(3), .15 + .85 * np.clip(c.ao, 0, 1) ** 1.2)
    low = c.mat("pave", "fallen")
    shade = np.where(low[:, None], mix(np.ones(3), dark, .35), dark)
    return out * shade * np.where(low, 1, (.95 + .10 * top) * (.8 + .2 * np.clip(c.tight, 0, 1)))[:, None]
