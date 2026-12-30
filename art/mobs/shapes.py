"""Shapes for creatures: soft bodies from distance fields (numpy) and clean plates, tubes and boxes. Everything returns
(verts, faces) in Blender space: x is the creature's left, -y its front, z up, the floor at 0."""
import math

import numpy as np
from mathutils import Euler, Matrix, Vector

TAU = math.tau


def rot(x=0, y=0, z=0):
    """Degrees, as a 4x4."""
    return Euler([math.radians(a) for a in (x, y, z)]).to_matrix().to_4x4()


def at(x, y, z, m=None):
    t = Matrix.Translation((x, y, z))
    return t @ m if m else t


# ---------------------------------------------------------------- distance fields

class Soft:
    """A body made of soft masses. Each call adds one: k is how far it melts into what is there already."""

    def __init__(self, mirror=False):
        self.ops, self.mirror = [], mirror
        self.low, self.high = np.full(3, 1e9), np.full(3, -1e9)

    def _room(self, points, r):
        for p in points:
            for s in ((1, -1) if self.mirror else (1,)):
                q = np.array((p[0] * s, p[1], p[2]), float)
                self.low, self.high = np.minimum(self.low, q - r), np.maximum(self.high, q + r)

    def ball(self, c, r, k=0.1, turn=None, cut=False):
        r = np.array((r, r, r) if np.isscalar(r) else r, float)
        m = np.array((turn or Matrix()).to_3x3().inverted())
        c = np.array(c, float)

        def f(P):
            q = (P - c) @ m.T
            a, b = np.linalg.norm(q / r, axis=-1), np.linalg.norm(q / (r * r), axis=-1)
            return a * (a - 1) / np.maximum(b, 1e-6)
        self.ops.append((f, k, cut))
        if not cut:
            self._room([c], r.max())
        return self

    def bone(self, a, b, r1, r2, k=0.1, cut=False):
        """A tapered capsule."""
        a, b = np.array(a, float), np.array(b, float)
        ba = b - a
        n = max(ba @ ba, 1e-9)

        def f(P):
            h = np.clip((P - a) @ ba / n, 0, 1)
            return np.linalg.norm(P - a - h[..., None] * ba, axis=-1) - (r1 + (r2 - r1) * h)
        self.ops.append((f, k, cut))
        if not cut:
            self._room([a, b], max(r1, r2))
        return self

    def limb(self, a, b, r1, r2, k=0.1, flat=1.0, cut=False):
        """A tapered capsule squeezed side to side: flat under 1 is narrower across x than deep."""
        a, b = np.array(a, float), np.array(b, float)
        ba = b - a
        n = max(ba @ ba, 1e-9)
        s = np.array((1 / flat, 1.0, 1.0))

        def f(P):
            h = np.clip((P - a) @ ba / n, 0, 1)
            r = r1 + (r2 - r1) * h
            return (np.linalg.norm((P - a - h[..., None] * ba) * s, axis=-1) - r) * min(flat, 1.0)
        self.ops.append((f, k, cut))
        if not cut:
            self._room([a, b], max(r1, r2) * max(flat, 1.0))
        return self

    def box(self, c, half, r, k=0.1, turn=None, cut=False):
        half = np.array(half, float) - r
        m = np.array((turn or Matrix()).to_3x3().inverted())
        c = np.array(c, float)

        def f(P):
            q = np.abs((P - c) @ m.T) - half
            return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
        self.ops.append((f, k, cut))
        if not cut:
            self._room([c], np.linalg.norm(half + r))
        return self

    def value(self, P):
        if self.mirror:
            P = P * np.array((1, 1, 1.0))
            P[..., 0] = np.abs(P[..., 0])
        d = np.full(P.shape[:-1], 1e3)
        for f, k, cut in self.ops:
            e = f(P)
            if cut:
                h = np.maximum(k - np.abs(d + e), 0) / k
                d = np.maximum(d, -e) + h * h * k * 0.25
            else:
                h = np.maximum(k - np.abs(d - e), 0) / k
                d = np.minimum(d, e) - h * h * k * 0.25
        return d

    def mesh(self, step=0.05, faces=None):
        """Surface nets, then thinned to about this many triangles."""
        low, high = self.low - step * 3, self.high + step * 3
        n = np.ceil((high - low) / step).astype(int) + 1
        axes = [low[i] + step * np.arange(n[i]) for i in range(3)]
        P = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
        D = self.value(P)
        inside = D < 0
        # one vertex per cell the surface goes through, at the mean of its edge crossings
        total, count = np.zeros((*(n - 1), 3)), np.zeros(n - 1)
        corner = lambda o: tuple(slice(o[i], n[i] - 1 + o[i]) for i in range(3))
        corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        for a in corners:
            for axis in range(3):
                if a[axis]:
                    continue
                b = tuple(c + (i == axis) for i, c in enumerate(a))
                da, db = D[corner(a)], D[corner(b)]
                hit = (da < 0) != (db < 0)
                t = np.where(hit, da / np.where(hit, da - db, 1), 0)
                p = np.array(a, float)[None, None, None] + t[..., None] * np.eye(3)[axis]
                total += p * hit[..., None]
                count += hit
        index = -np.ones(n - 1, int)
        cells = np.argwhere(count > 0)
        index[tuple(cells.T)] = np.arange(len(cells))
        verts = low + step * (cells + total[tuple(cells.T)] / count[tuple(cells.T)][:, None])
        quads = []
        for axis in range(3):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            a = [slice(None)] * 3
            b = [slice(None)] * 3
            a[axis], b[axis] = slice(0, -1), slice(1, None)
            ia, ib = inside[tuple(a)], inside[tuple(b)]
            e = np.argwhere(ia != ib)
            e = e[(e[:, u] > 0) & (e[:, v] > 0) & (e[:, u] < n[u] - 1) & (e[:, v] < n[v] - 1)]
            du, dv = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]
            q = np.stack([index[tuple((e - o).T)] for o in (du + dv, dv, 0 * du, du)], 1)
            flip = ia[tuple(e.T)]
            q[~flip] = q[~flip][:, ::-1]
            quads.append(q)
        faces_ = np.concatenate(quads)
        return thin(verts, faces_, faces, self.mirror) if faces else (verts.tolist(), faces_.tolist())


def thin(verts, faces, target, symmetric=False):
    import bpy
    me = bpy.data.meshes.new("thin")
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    ob = bpy.data.objects.new("thin", me)
    bpy.context.scene.collection.objects.link(ob)
    have = sum(len(f) - 2 for f in faces)
    mod = ob.modifiers.new("d", "DECIMATE")
    mod.ratio = min(1, target / have)
    mod.use_symmetry, mod.symmetry_axis = symmetric, "X"
    dg = bpy.context.evaluated_depsgraph_get()
    out = ob.evaluated_get(dg).to_mesh()
    v, f = [tuple(p.co) for p in out.vertices], [tuple(p.vertices) for p in out.polygons]
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return v, f


# ---------------------------------------------------------------- clean pieces

def turned(shape, m):
    v, f = shape
    out = [tuple(m @ Vector(p)) for p in v]
    if m.to_3x3().determinant() < 0:
        f = [tuple(reversed(q)) for q in f]
    return out, [tuple(q) for q in f]


def mirrored(shape):
    return turned(shape, Matrix.Scale(-1, 4, (1, 0, 0)))


def join(*shapes):
    verts, faces = [], []
    for v, f in shapes:
        n = len(verts)
        verts += list(v)
        faces += [tuple(i + n for i in q) for q in f]
    return verts, faces


def box(size, bevel=0.0, taper=1.0):
    """Centred; taper is the size of the top against the bottom."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        t = taper if v.co.z > 0 else 1
        v.co = (v.co.x * size[0] * t, v.co.y * size[1] * t, v.co.z * size[2])
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES")
    out = [tuple(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return out


def lathe(profile, segs=12, turn=0.0, squash=1.0):
    """profile: (radius, z) from the bottom up. Radius 0 closes to a point; open ends get a cap."""
    verts, rings = [], []
    for r, z in profile:
        if r < 1e-6:
            rings.append([len(verts)])
            verts.append((0, 0, z))
        else:
            rings.append(list(range(len(verts), len(verts) + segs)))
            verts += [(r * math.cos(TAU * i / segs + turn), r * squash * math.sin(TAU * i / segs + turn), z) for i in range(segs)]
    return verts, _skin(rings)


def _skin(rings):
    faces = []
    for a, b in zip(rings, rings[1:]):
        n = max(len(a), len(b))
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1:
                faces.append((a[0], b[j], b[i]))
            elif len(b) == 1:
                faces.append((a[i], a[j], b[0]))
            else:
                faces.append((a[i], a[j], b[j], b[i]))
    if len(rings[0]) > 1:
        faces.append(tuple(reversed(rings[0])))
    if len(rings[-1]) > 1:
        faces.append(tuple(rings[-1]))
    return faces


def tube(path, radii, segs=6, flat=1.0, twist=0.0, up=(0, 0, 1), closed=False):
    """Along the points; radii one per point, 0 makes a tip. flat squeezes it along the second axis."""
    pts = [Vector(p) for p in path]
    n = len(pts)
    verts, rings, side = [], [], None
    for i, p in enumerate(pts):
        a, b = (pts[(i - 1) % n], pts[(i + 1) % n]) if closed else (pts[max(i - 1, 0)], pts[min(i + 1, n - 1)])
        d = (b - a).normalized()
        if side is None:
            side = d.cross(Vector(up))
            side = side.normalized() if side.length > 1e-4 else d.cross(Vector((0, 1, 0))).normalized()
        side = (side - d * side.dot(d)).normalized()
        other = d.cross(side)
        r = radii[i] if hasattr(radii, "__len__") else radii
        if r < 1e-6:
            rings.append([len(verts)])
            verts.append(tuple(p))
            continue
        rings.append(list(range(len(verts), len(verts) + segs)))
        for j in range(segs):
            t = TAU * j / segs + twist * i
            verts.append(tuple(p + side * math.cos(t) * r + other * math.sin(t) * r * flat))
    if closed:
        faces = _skin(rings + [rings[0]])[:-2] if len(rings[0]) > 1 else []
        return verts, faces
    return verts, _skin(rings)


def curve(points, n):
    """A smooth line through the points, n samples."""
    p = [Vector(q) for q in points]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(n):
        x = (len(p) - 3) * i / (n - 1)
        k = min(int(x), len(p) - 4)
        t = x - k
        a, b, c, d = p[k:k + 4]
        out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out


def lock(points, width, n=4, flat=0.45, up=(0, 0, 1), tip=True, segs=4):
    """A strand of hair, a leaf or a cloth tail: widest a third along, sharp at the end."""
    path = curve(points, n + 1)
    radii = [width * (0.72 + 0.6 * math.sin(math.pi * min(i / n * 1.25, 1)) * 0.6) * (1 - (i / n) ** 2.2) for i in range(n + 1)]
    radii[-1] = 0 if tip else width * 0.3
    return tube(path, radii, segs, flat, up=up)


def sheet(grid, thick):
    """A plate or a piece of cloth: grid[row][column] of points, given a back at thick along the normals."""
    rows, cols = len(grid), len(grid[0])
    P = np.array(grid, float)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    verts = [tuple(p) for p in P.reshape(-1, 3)] + [tuple(p) for p in (P - N * thick).reshape(-1, 3)]
    m = rows * cols
    faces = []
    for r in range(rows - 1):
        for c in range(cols - 1):
            a, b, d, e = r * cols + c, r * cols + c + 1, (r + 1) * cols + c + 1, (r + 1) * cols + c
            faces += [(a, b, d, e), (m + e, m + d, m + b, m + a)]
    rim = [c for c in range(cols)] + [r * cols + cols - 1 for r in range(1, rows)] + \
          [(rows - 1) * cols + c for c in range(cols - 2, -1, -1)] + [r * cols for r in range(rows - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        faces.append((b, a, m + a, m + b))
    return verts, faces
