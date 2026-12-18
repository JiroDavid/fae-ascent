"""Weapon kit: modelled swords, polearms, axes, hammers, magic staves, bows and shields, plus the display pieces
they hang on (racks, wall plaques, sword stone, scabbard stand, shield rail, trophy stand, shelf, mural, smith's work).
One mesh per material per piece; colours come from the faction palettes in src/server/Map/Weapons.luau, so one
upload dresses Aster, the Forge, Elderwood and Moonmere.
blender -b --factory-startup --python art/weapon_kit.py -- [--render aster,forge] [--only WKatana,...] [--export]
Built in studs. Weapons: blade or head along +z, the guard (or the grip centre of a polearm) at the origin, edges
along x, flats facing y. Display pieces stand on z 0 (wall pieces: back against y 0, facing -y).
"""
import bpy, bmesh, math, random, os, sys, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAU = math.tau

# preview palettes, kept equal to Weapons.luau
PALETTES = {
    "aster": {"Steel": (196, 202, 208), "Edge": (238, 242, 244), "Fuller": (120, 130, 142), "Metal": (192, 146, 70),
              "Trim": (236, 228, 212), "Grip": (140, 47, 58), "Wrap": (70, 52, 40), "Wood": (87, 72, 58),
              "Cloth": (140, 47, 58), "Gem": (52, 151, 159), "Glow": (90, 222, 226), "Stone": (214, 204, 186), "Moss": (157, 178, 123)},
    "forge": {"Steel": (96, 92, 96), "Edge": (206, 200, 194), "Fuller": (58, 54, 56), "Metal": (84, 78, 76),
              "Trim": (232, 182, 84), "Grip": (44, 36, 34), "Wrap": (150, 36, 28), "Wood": (88, 60, 46),
              "Cloth": (150, 36, 28), "Gem": (190, 52, 34), "Glow": (255, 150, 60), "Stone": (86, 78, 80), "Moss": (64, 52, 48)},
    "elder": {"Steel": (238, 230, 206), "Edge": (252, 248, 236), "Fuller": (214, 172, 84), "Metal": (222, 176, 80),
              "Trim": (250, 236, 196), "Grip": (74, 104, 58), "Wrap": (214, 172, 84), "Wood": (116, 88, 60),
              "Cloth": (92, 142, 64), "Gem": (126, 200, 170), "Glow": (255, 214, 120), "Stone": (138, 136, 118), "Moss": (88, 124, 56)},
    "moon": {"Steel": (200, 210, 228), "Edge": (236, 242, 252), "Fuller": (96, 92, 196), "Metal": (172, 180, 204),
             "Trim": (130, 118, 220), "Grip": (36, 40, 78), "Wrap": (172, 180, 204), "Wood": (62, 58, 74),
             "Cloth": (58, 104, 196), "Gem": (150, 136, 236), "Glow": (150, 206, 255), "Stone": (110, 116, 140), "Moss": (54, 112, 104)},
}
GLOWS = ("Glow",)
SHINY = {"Steel": 0.25, "Edge": 0.15, "Fuller": 0.35, "Metal": 0.3, "Trim": 0.3, "Gem": 0.1}
METALS = ("Steel", "Edge", "Fuller", "Metal", "Trim")


def V(*a):
    return Vector(a if len(a) == 3 else a[0])


class Piece:
    def __init__(self, name, kind="weapon"):
        self.name = name
        self.kind = kind
        self.bms = {}
        self.slots = []

    def bm(self, mat):
        if mat not in self.bms:
            self.bms[mat] = bmesh.new()
        return self.bms[mat]

    def add(self, mat, verts, faces):
        bm = self.bm(mat)
        vs = [bm.verts.new(v) for v in verts]
        for f in faces:
            bm.faces.new([vs[j] for j in f])

    def merge(self, mat, tmp, M=None):
        M = M or Matrix.Identity(4)
        tmp.verts.index_update()
        self.add(mat, [M @ v.co for v in tmp.verts], [[v.index for v in f.verts] for f in tmp.faces])
        tmp.free()

    def box(self, mat, size, c=(0, 0, 0), R=None, bevel=0.0):
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bevel > 0:
            bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=min(bevel, min(size) * 0.45), offset_type="OFFSET",
                            segments=1, profile=0.5, affect="EDGES", clamp_overlap=True)
        M = Matrix.Translation(V(c)) @ (R.to_4x4() if R is not None else Matrix.Identity(4))
        self.merge(mat, tmp, M)

    def tube(self, mat, pts, radii, sides=6, cap=True, squash=1.0, twist=0.0, a0=None):
        """a tube through pts; squash scales it along a0 (or an arbitrary side), for ribbons, limbs and sheaths"""
        verts, faces = [], []
        pts = [Vector(p) for p in pts]
        prev = Vector(a0) if a0 is not None else None
        for i, (p, r) in enumerate(zip(pts, radii)):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = d.orthogonal().normalized() if prev is None else (prev - d * prev.dot(d)).normalized()
            prev = a
            b = d.cross(a)
            for k in range(sides):
                t = k / sides * TAU + twist
                verts.append(p + (a * math.cos(t) * squash + b * math.sin(t)) * max(r, 0.002))
        n = len(pts)
        for i in range(n - 1):
            for k in range(sides):
                m = (k + 1) % sides
                faces.append([i * sides + k, i * sides + m, (i + 1) * sides + m, (i + 1) * sides + k])
        if cap:
            faces.append(list(range(sides - 1, -1, -1)))
            faces.append([(n - 1) * sides + k for k in range(sides)])
        self.add(mat, verts, faces)

    def ring(self, mat, c, axis, R, r, seg=12, sides=4, tilt=None):
        """a torus: centre c, normal axis, major radius R, tube radius r"""
        axis = V(axis).normalized()
        a = (tilt or axis.orthogonal()).normalized()
        b = axis.cross(a)
        pts = [V(c) + (a * math.cos(k / seg * TAU) + b * math.sin(k / seg * TAU)) * R for k in range(seg)]
        verts, faces = [], []
        for i, p in enumerate(pts):
            d = (pts[(i + 1) % seg] - pts[i - 1]).normalized()
            u = (p - V(c)).normalized()
            w = d.cross(u)
            for k in range(sides):
                t = k / sides * TAU + math.pi / sides
                verts.append(p + (u * math.cos(t) + w * math.sin(t)) * r)
        for i in range(seg):
            j = (i + 1) % seg
            for k in range(sides):
                m = (k + 1) % sides
                faces.append([i * sides + k, i * sides + m, j * sides + m, j * sides + k])
        self.add(mat, verts, faces)

    def lathe(self, mat, prof, sides=8, M=None, phase=0.0):
        """revolve [(r, z)] about local z; r 0 at an end closes it to a point"""
        M = M or Matrix.Identity(4)
        verts, faces, rings = [], [], []
        for r, z in prof:
            if r <= 1e-5:
                rings.append([len(verts)])
                verts.append(M @ Vector((0, 0, z)))
            else:
                ids = []
                for k in range(sides):
                    t = k / sides * TAU + phase
                    ids.append(len(verts))
                    verts.append(M @ Vector((math.cos(t) * r, math.sin(t) * r, z)))
                rings.append(ids)
        for a, b in zip(rings, rings[1:]):
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                for k in range(sides):
                    faces.append([a[0], b[k], b[(k + 1) % sides]])
            elif len(b) == 1:
                for k in range(sides):
                    faces.append([a[k], b[0], a[(k + 1) % sides]][::-1])
            else:
                for k in range(sides):
                    m = (k + 1) % sides
                    faces.append([a[k], a[m], b[m], b[k]])
        if len(rings[0]) > 1:
            faces.append(rings[0][::-1])
        if len(rings[-1]) > 1:
            faces.append(rings[-1])
        self.add(mat, verts, faces)

    def slab(self, mat, poly, thick, M=None, bevel=0.0):
        """an outline [(x, z)] in the xz plane, thickness along y, edges chamfered by bevel"""
        M = M or Matrix.Identity(4)
        tmp = bmesh.new()
        vs = [tmp.verts.new((x, -thick / 2, z)) for x, z in poly]
        f = tmp.faces.new(vs)
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
        ext = bmesh.ops.extrude_face_region(tmp, geom=[f])
        for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
            v.co.y += thick
        bmesh.ops.recalc_face_normals(tmp, faces=list(tmp.faces))
        if bevel > 0:
            bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=min(bevel, thick * 0.45), offset_type="OFFSET",
                            segments=1, profile=0.5, affect="EDGES", clamp_overlap=True)
        self.merge(mat, tmp, M)

    def lens(self, mat, edge, poly, thick, M=None, inset=0.3):
        """a flat shape with a sharpened rim: a thin edge outline in `edge`, flats raised in `mat`;
        inset is how far (0-1 toward the centroid) the flat top sits in from the rim"""
        M = M or Matrix.Identity(4)
        c = Vector((sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)))
        inner = [(c.x + (x - c.x) * (1 - inset), c.y + (z - c.y) * (1 - inset)) for x, z in poly]
        n = len(poly)
        verts = [M @ Vector((x, 0, z)) for x, z in poly]
        verts += [M @ Vector((x, -thick / 2, z)) for x, z in inner]
        verts += [M @ Vector((x, thick / 2, z)) for x, z in inner]
        ef, mf = [], []
        for i in range(n):
            j = (i + 1) % n
            ef.append([i, j, n + j, n + i])
            ef.append([j, i, 2 * n + i, 2 * n + j])
        mf.append([n + i for i in range(n)])
        mf.append([2 * n + i for i in range(n)][::-1])
        bm = self.bm(edge)
        bv = [bm.verts.new(v) for v in verts]
        for f in ef:
            bm.faces.new([bv[k] for k in f])
        bm2 = self.bm(mat)
        bv2 = {k: bm2.verts.new(verts[k]) for k in range(n, 3 * n)}
        for f in mf:
            bm2.faces.new([bv2[k] for k in f])

    def gem(self, mat, c, r, h=None, M=None, sides=4):
        c = V(c)
        h = h or r
        M = M or Matrix.Identity(3)
        prof = [(0, -h), (r, 0), (0, h)]
        self.lathe(mat, prof, sides, Matrix.Translation(c) @ M.to_4x4())

    def blade(self, L, w, th, cx=None, fuller=None, single=False, flat="Steel", edge="Edge", fmat="Fuller",
              n=10, z0=0.0, e=0.42, tipz=None, M=None, ridge=False):
        """a blade from z0 up along +z. w(t), th(t) give half width and half thickness at t in 0..1, cx(t) the
        centreline bend in x, fuller(t) -> (half width, depth) of the groove (a negative depth is a raised rib).
        single: one edge on +x with a flat spine on -x. The tip closes to one point."""
        M = M or Matrix.Identity(4)
        cx = cx or (lambda t: 0.0)
        stations = []
        for i in range(n):
            t = i / n
            z = z0 + L * t
            stations.append((t, Vector((cx(t), 0, z))))
        tip = Vector((cx(1.0), 0, z0 + L))
        verts, faces, mats = [], [], []
        sec_n = None
        for i, (t, c) in enumerate(stations):
            nxt = stations[i + 1][1] if i + 1 < len(stations) else tip
            prv = stations[i - 1][1] if i > 0 else c
            T = (nxt - prv).normalized() if i > 0 else (nxt - c).normalized()
            X = Vector((T.z, 0, -T.x)).normalized()
            ww, tt = w(t), th(t)
            fw, fd = fuller(t) if fuller else (0.0, 0.0)
            if fw < 0.012:
                fw, fd = 0.008, 0.0
            if single:
                r = 0.45
                pts = [(-ww, tt * 0.72, "S"), (ww * r - ww * (1 - r) * 0.0, tt, "E"), (ww, 0.0, "E"), (ww * r, -tt, "S"), (-ww, -tt * 0.72, "S")]
                if fuller:
                    mid = (-ww + ww * r) / 2
                    pts = [(-ww, tt * 0.72, "S"), (mid - fw, tt * 0.86, "F"), (mid, tt * 0.86 - fd, "F"), (mid + fw, tt * 0.9, "S"),
                           (ww * r, tt, "E"), (ww, 0.0, "E"), (ww * r, -tt, "S"), (mid + fw, -tt * 0.9, "F"), (mid, -tt * 0.86 + fd, "F"),
                           (mid - fw, -tt * 0.86, "S"), (-ww, -tt * 0.72, "S")]
            else:
                ws = ww * (1 - e)
                fw = max(0.008, min(fw, ws * 0.8))
                if ridge:
                    pts = [(-ww, 0.0, "E"), (-ws, tt * 0.55, "S"), (0.0, tt, "S"), (ws, tt * 0.55, "E"), (ww, 0.0, "E"),
                           (ws, -tt * 0.55, "S"), (0.0, -tt, "S"), (-ws, -tt * 0.55, "E")]
                else:
                    pts = [(-ww, 0.0, "E"), (-ws, tt, "S"), (-fw, tt, "F"), (0.0, tt - fd, "F"), (fw, tt, "S"), (ws, tt, "E"),
                           (ww, 0.0, "E"), (ws, -tt, "S"), (fw, -tt, "F"), (0.0, -tt + fd, "F"), (-fw, -tt, "S"), (-ws, -tt, "E")]
            if sec_n is None:
                sec_n = len(pts)
            assert len(pts) == sec_n, "blade section count must stay fixed (fuller on or off for the whole blade)"
            for x, y, m in pts:
                verts.append(c + X * x + Vector((0, y, 0)))
            mats.append([m for _, _, m in pts])
        tip_i = len(verts)
        verts.append(tip)
        N = sec_n
        out = {flat: [], edge: [], fmat: []}
        key = {"S": flat, "E": edge, "F": fmat}
        for i in range(len(stations) - 1):
            for k in range(N):
                m = (k + 1) % N
                out[key[mats[i][k]]].append([i * N + k, i * N + m, (i + 1) * N + m, (i + 1) * N + k])
        last = (len(stations) - 1) * N
        for k in range(N):
            m = (k + 1) % N
            out[key[mats[-1][k]]].append([last + k, last + m, tip_i])
        out[flat].append(list(range(N - 1, -1, -1)))
        for mat, fs in out.items():
            if not fs:
                continue
            used = sorted({v for f in fs for v in f})
            remap = {v: j for j, v in enumerate(used)}
            self.add(mat, [M @ verts[v] for v in used], [[remap[v] for v in f] for f in fs])

    def slot(self, kind, pos, axis, normal, **kw):
        """where display code mounts a weapon: pos (anchor), axis (the weapon's +z), normal (the weapon's +y)"""
        self.slots.append(dict(kind=kind, pos=V(pos), axis=V(axis).normalized(), normal=V(normal).normalized(), **kw))

    def unify(self):
        """join every material, weld, point all normals outward, split back by material; returns islands that
        still have a negative volume (inside out) or are open"""
        tmp = bmesh.new()
        lay = tmp.faces.layers.int.new("m")
        names = list(self.bms)
        for mi, mat in enumerate(names):
            src = self.bms[mat]
            src.verts.index_update()
            vs = [tmp.verts.new(v.co) for v in src.verts]
            for f in src.faces:
                try:
                    nf = tmp.faces.new([vs[v.index] for v in f.verts])
                except ValueError:
                    continue
                nf[lay] = mi
            src.free()
        bmesh.ops.remove_doubles(tmp, verts=list(tmp.verts), dist=1e-4)
        bmesh.ops.dissolve_degenerate(tmp, dist=1e-6, edges=list(tmp.edges))
        bmesh.ops.recalc_face_normals(tmp, faces=list(tmp.faces))
        bad = []
        seen = set()
        for f in tmp.faces:
            if f.index in seen:
                pass
        tmp.faces.index_update()
        todo = set(range(len(tmp.faces)))
        tmp.faces.ensure_lookup_table()
        while todo:
            start = todo.pop()
            isle, stack = [start], [start]
            while stack:
                f = tmp.faces[stack.pop()]
                for e in f.edges:
                    for g in e.link_faces:
                        if g.index in todo:
                            todo.discard(g.index)
                            isle.append(g.index)
                            stack.append(g.index)
            vol = 0.0
            open_ = False
            for i in isle:
                f = tmp.faces[i]
                co = [v.co for v in f.verts]
                for k in range(1, len(co) - 1):
                    vol += co[0].dot(co[k].cross(co[k + 1])) / 6
                if any(not e.is_manifold for e in f.edges):
                    open_ = True
            if vol < 0:
                for i in isle:
                    tmp.faces[i].normal_flip()
            if open_ or abs(vol) < 1e-7:
                bad.append((len(isle), round(vol, 5), open_))
        self.bms = {}
        for mi, mat in enumerate(names):
            out = bmesh.new()
            vmap = {}
            for f in tmp.faces:
                if f[lay] != mi:
                    continue
                vs = []
                for v in f.verts:
                    if v.index not in vmap:
                        vmap[v.index] = out.verts.new(v.co)
                    vs.append(vmap[v.index])
                out.faces.new(vs)
            if out.faces:
                self.bms[mat] = out
        tmp.free()
        return bad

    def objects(self, coll, mats):
        out = []
        for mat, bm in self.bms.items():
            bm.verts.index_update()
            me = bpy.data.meshes.new(f"{self.name}__{mat}")
            bm.to_mesh(me)
            me.materials.append(mats[mat])
            tris = sum(len(p.vertices) - 2 for p in me.polygons)
            ob = bpy.data.objects.new(me.name, me)
            coll.objects.link(ob)
            vs = [v.co for v in me.vertices]
            lo = Vector(tuple(min(v[i] for v in vs) for i in range(3)))
            hi = Vector(tuple(max(v[i] for v in vs) for i in range(3)))
            out.append((mat, ob, (lo + hi) / 2, hi - lo, tris))
        return out


def rotx(a):
    return Matrix.Rotation(a, 4, "X")


def roty(a):
    return Matrix.Rotation(a, 4, "Y")


def rotz(a):
    return Matrix.Rotation(a, 4, "Z")


def T(x, y, z):
    return Matrix.Translation((x, y, z))


# ---------------------------------------------------------------- shared hilt parts

def grip(p, z0, z1, r0, r1, wraps=5, mat="Grip", wrap="Wrap", slant=0.35, sides=6):
    """a leather grip from z0 down to z1 (z1 < z0) with slanted wrap bands"""
    p.tube(mat, [(0, 0, z0), (0, 0, (z0 + z1) / 2), (0, 0, z1)], [r0, (r0 + r1) / 2 * 1.04, r1], sides)
    for k in range(wraps):
        t = (k + 0.5) / wraps
        z = z0 + (z1 - z0) * t
        r = r0 + (r1 - r0) * t
        p.ring(wrap, (0, 0, z), (math.sin(slant), 0, math.cos(slant)), r * 1.06, r * 0.22, 6, 3)


def crossguard(p, half, r, droop=0.0, up=0.0, ends="ball", mat="Metal", trim="Trim", thick=1.0):
    """quillons along x through the origin; droop bends the ends toward the grip, up toward the blade"""
    bend = up - droop
    pts = [(-half, 0, bend), (-half * 0.6, 0, bend * 0.35), (0, 0, 0), (half * 0.6, 0, bend * 0.35), (half, 0, bend)]
    p.tube(mat, pts, [r * 0.7, r * 0.9, r * 1.25, r * 0.9, r * 0.7], 6, squash=thick)
    p.box(mat, (r * 3.2, r * 2.6 * thick, r * 2.4), (0, 0, 0), bevel=r * 0.5)
    for s in (-1, 1):
        if ends == "ball":
            p.lathe(trim, [(0, -r), (r * 1.15, -r * 0.3), (r * 1.15, r * 0.3), (0, r)], 6, T(s * half, 0, bend))
        elif ends == "flare":
            p.slab(trim, [(0, -r * 1.3), (r * 1.6, -r * 0.6), (r * 1.6, r * 0.6), (0, r * 1.3)], r * 1.4 * thick,
                   T(s * half, 0, bend) @ (rotz(math.pi) if s < 0 else Matrix.Identity(4)), bevel=r * 0.2)
        elif ends == "quatrefoil":
            for a in range(4):
                ang = a * math.pi / 2 + math.pi / 4
                p.gem(trim, (s * half + math.cos(ang) * r * 1.2 * s, 0, bend + math.sin(ang) * r * 1.2), r * 0.85, r * 0.85, sides=6)


def wheel_pommel(p, z, r, mat="Metal", trim="Trim"):
    """a disc pommel with a domed boss on each face and a short peen"""
    p.lathe(mat, [(0, -r * 0.42), (r * 0.8, -r * 0.42), (r, -r * 0.2), (r, r * 0.2), (r * 0.8, r * 0.42), (0, r * 0.42)], 10, T(0, 0, z) @ rotx(math.pi / 2))
    for s in (-1, 1):
        p.lathe(trim, [(r * 0.5, 0), (r * 0.36, r * 0.18), (0, r * 0.24)], 8, T(0, s * r * 0.4, z) @ rotx(-s * math.pi / 2))
    p.lathe(mat, [(r * 0.22, 0), (r * 0.16, -r * 0.45), (0, -r * 0.5)], 6, T(0, 0, z - r * 0.95))


def pear_pommel(p, z, r, mat="Metal", trim="Trim"):
    p.lathe(mat, [(r * 0.35, 0), (r * 0.9, -r * 0.6), (r, -r * 1.2), (r * 0.7, -r * 1.75), (r * 0.3, -r * 1.95), (0, -r * 2.0)], 8, T(0, 0, z))
    p.ring(trim, (0, 0, z - r * 0.55), (0, 0, 1), r * 0.88, r * 0.14, 10, 3)


def scabbard_shape(p, L, w, th, z0, mat="Grip", metal="Metal", trim="Trim", curve=None):
    """a sheath from z0 up L (mouth at z0 + L, tip at z0): leather body, throat, locket, chape"""
    cx = curve or (lambda t: 0.0)
    pts, rad = [], []
    for i in range(9):
        t = i / 8
        pts.append((cx(1 - t), 0, z0 + L * (1 - t)))
        rad.append(w * (1 - 0.35 * t ** 2))
    p.tube(mat, pts, rad, 8, squash=th / w, cap=True, a0=(0, 1, 0))
    p.box(metal, (w * 2.5, th * 2.6, L * 0.08), (cx(1.0), 0, z0 + L - L * 0.04), bevel=0.02)
    p.box(trim, (w * 2.6, th * 2.7, L * 0.02), (cx(1.0), 0, z0 + L - L * 0.085))
    p.box(metal, (w * 2.4, th * 2.5, L * 0.06), (cx(0.7), 0, z0 + L * 0.7), bevel=0.02)
    p.lathe(metal, [(0, 0), (w * 0.9, L * 0.05), (w * 1.05, L * 0.12), (w * 0.95, L * 0.13)], 6, T(cx(0.0), 0, z0))


# ---------------------------------------------------------------- swords

def w_longsword():
    p = Piece("WLongsword")
    L = 3.3
    p.blade(L, lambda t: 0.22 * (1 - t ** 2.6 * 0.7) * (1 - t ** 9), lambda t: 0.05 * (1 - t * 0.5),
            fuller=lambda t: (0.06 * max(0.0, 1 - t / 0.62), 0.03 * (1 if t < 0.6 else 0)), z0=0.06, n=10)
    p.box("Metal", (0.5, 0.16, 0.12), (0, 0, 0.05), bevel=0.03)
    crossguard(p, 0.85, 0.075, up=0.26, ends="ball")
    grip(p, -0.06, -1.3, 0.085, 0.1, 6)
    p.lathe("Metal", [(0.12, -0.04), (0.13, -0.1), (0.1, -0.14)], 6)
    wheel_pommel(p, -1.47, 0.21)
    return p


def w_arming():
    p = Piece("WArming")
    p.blade(2.6, lambda t: 0.25 * (1 - t ** 1.6) + 0.02, lambda t: 0.055 * (1 - t * 0.6),
            fuller=lambda t: (0.07 * max(0.0, 1 - t / 0.45), 0.035 * (1 if t < 0.45 else 0)), z0=0.1, n=8)
    p.box("Metal", (0.55, 0.18, 0.2), (0, 0, 0.06), bevel=0.04)
    p.box("Metal", (1.25, 0.16, 0.13), (0, 0, -0.02), bevel=0.05)
    for s in (-1, 1):
        p.box("Trim", (0.12, 0.2, 0.2), (s * 0.66, 0, -0.02), bevel=0.04)
    p.slab("Metal", [(-0.08, 0), (0.08, 0), (0.05, 0.42), (-0.05, 0.42)], 0.03, T(0, 0.06, 0.05))
    p.slab("Metal", [(-0.08, 0), (0.08, 0), (0.05, 0.42), (-0.05, 0.42)], 0.03, T(0, -0.06, 0.05))
    grip(p, -0.08, -0.78, 0.09, 0.085, 4)
    p.lathe("Metal", [(0, 0.06), (0.2, 0.03), (0.22, -0.05), (0.2, -0.12), (0, -0.15)], 10, T(0, 0, -0.9) @ rotx(math.pi / 2))
    p.gem("Gem", (0, -0.075, -0.9), 0.08, 0.06, rotx(math.pi / 2).to_3x3(), 6)
    p.gem("Gem", (0, 0.075, -0.9), 0.08, 0.06, rotx(math.pi / 2).to_3x3(), 6)
    return p


def w_claymore():
    p = Piece("WClaymore")
    rl = 0.7
    p.blade(rl, lambda t: 0.16, lambda t: 0.07, z0=0.0, n=2, e=0.2,
            fuller=lambda t: (0.05, 0.03), flat="Steel", edge="Steel")
    p.blade(4.4, lambda t: 0.3 * (1 - t ** 3 * 0.55) * (1 - t ** 12), lambda t: 0.07 * (1 - t * 0.5),
            fuller=lambda t: (0.08 * max(0.0, 1 - t / 0.55), 0.035 * (1 if t < 0.55 else 0)), z0=rl - 0.02, n=12)
    for s in (-1, 1):
        p.slab("Metal", [(0, 0), (0.26, 0.08), (0.3, 0.2), (0.16, 0.16), (0, 0.24)], 0.1, T(s * 0.15, 0, rl - 0.14) @ (rotz(math.pi) if s < 0 else Matrix.Identity(4)), bevel=0.02)
    p.box("Metal", (0.62, 0.24, 0.22), (0, 0, 0), bevel=0.05)
    pts = lambda s: [(0, 0, 0), (s * 0.5, 0, 0.12), (s * 0.95, 0, 0.42), (s * 1.18, 0, 0.62)]
    for s in (-1, 1):
        p.tube("Metal", pts(s), [0.13, 0.115, 0.095, 0.085], 6)
        for a in range(4):
            ang = a * math.pi / 2
            p.gem("Trim", (s * 1.18 + math.cos(ang) * 0.13, 0, 0.66 + math.sin(ang) * 0.13), 0.1, 0.1, sides=4)
    p.ring("Trim", (0, 0, 0), (0, 1, 0), 0.2, 0.05, 10, 4)
    grip(p, -0.12, -1.7, 0.11, 0.12, 6)
    p.ring("Metal", (0, 0, -0.9), (0, 0, 1), 0.135, 0.04, 8, 3)
    p.lathe("Metal", [(0.15, -0.1), (0.16, -0.18), (0.12, -0.22)], 6)
    pear_pommel(p, -1.72, 0.17)
    return p


def w_katana():
    p = Piece("WKatana")
    bend = lambda t: -0.32 * t ** 1.7
    p.blade(3.3, lambda t: 0.15 * (1 - t * 0.28) * (1 - t ** 14), lambda t: 0.05 * (1 - t * 0.3), cx=bend,
            single=True, fuller=lambda t: (0.04 * max(0.0, 1 - t / 0.75), 0.018), z0=0.12, n=12)
    p.box("Trim", (0.34, 0.13, 0.18), (0.02, 0, 0.12), bevel=0.03)
    p.lathe("Metal", [(0, -0.03), (0.34, -0.03), (0.38, -0.01), (0.38, 0.01), (0.34, 0.03), (0, 0.03)], 10, T(0, 0, 0.02))
    p.ring("Trim", (0, 0, 0.02), (0, 0, 1), 0.3, 0.025, 10, 3)
    p.box("Metal", (0.27, 0.12, 0.05), (0.01, 0, -0.04), bevel=0.01)
    curve = lambda t: (0.06 * t ** 1.5, 0, -0.08 - 1.35 * t)
    gp = [curve(i / 5) for i in range(6)]
    p.tube("Grip", gp, [0.1, 0.1, 0.105, 0.1, 0.095, 0.095], 6, squash=0.78)
    for k in range(5):
        t = (k + 0.5) / 5
        c = Vector(curve(t))
        for s in (-1, 1):
            p.ring("Wrap", c, (s * 0.55, 0, 0.84), 0.105, 0.024, 5, 3)
    for t in (0.18, 0.8):
        c = Vector(curve(t))
        p.gem("Trim", c + Vector((0, 0.08, 0)), 0.05, 0.08, rotx(math.pi / 2).to_3x3())
    end = Vector(curve(1.0))
    p.lathe("Metal", [(0.1, 0), (0.105, -0.06), (0.08, -0.13), (0, -0.15)], 8, T(*end))
    return p


def w_rapier():
    p = Piece("WRapier")
    p.blade(3.9, lambda t: 0.075 * (1 - t * 0.6) * (1 - t ** 10), lambda t: 0.05 * (1 - t * 0.6), ridge=True, z0=0.05, n=6)
    p.box("Metal", (0.14, 0.12, 0.22), (0, 0, 0.06), bevel=0.02)
    crossguard(p, 0.62, 0.045, droop=0.0, up=0.0, ends="ball")
    p.tube("Metal", [(0.62, 0, 0), (0.55, 0, -0.45), (0.35, 0, -0.85), (0.12, 0, -0.98)], [0.04, 0.04, 0.038, 0.035], 5)
    p.ring("Metal", (0, -0.2, 0.02), (0, 0, 1), 0.24, 0.035, 12, 4, tilt=Vector((1, 0, 0)))
    p.ring("Metal", (0, 0.2, 0.02), (0, 0, 1), 0.24, 0.035, 12, 4, tilt=Vector((1, 0, 0)))
    for s in (-1, 1):
        p.tube("Metal", [(s * 0.1, 0, 0), (s * 0.2, 0, 0.2), (s * 0.08, 0, 0.36)], [0.03, 0.03, 0.025], 4)
    grip(p, -0.05, -0.85, 0.07, 0.075, 7, slant=0.5)
    p.lathe("Metal", [(0, -0.84), (0.12, -0.9), (0.15, -1.0), (0.12, -1.1), (0, -1.16)], 8)
    p.gem("Trim", (0, 0, -1.2), 0.05, 0.07)
    return p


def w_scimitar():
    p = Piece("WScimitar")
    bend = lambda t: 0.55 * t ** 2.1
    wid = lambda t: (0.15 + 0.2 * t ** 1.4) * (1 - max(0.0, (t - 0.8) / 0.2) ** 1.4 * 0.98)
    p.blade(3.0, wid, lambda t: 0.05 * (1 - t * 0.4), cx=bend, single=True, z0=0.08, n=12,
            fuller=lambda t: (0.035 * max(0.0, 1 - t / 0.5), 0.02))
    # single edges run on +x; flip so the concave side is the spine like a shamshir
    p.box("Metal", (0.36, 0.14, 0.14), (0, 0, 0.05), bevel=0.03)
    for s in (-1, 1):
        p.tube("Metal", [(0, 0, 0.02), (s * 0.35, 0, -0.02), (s * 0.55, 0, -0.16), (s * 0.58, 0, -0.3)], [0.07, 0.06, 0.05, 0.03], 6)
        p.gem("Trim", (s * 0.58, 0, -0.34), 0.06, 0.08, sides=6)
    p.gem("Gem", (0, -0.08, 0.04), 0.07, 0.07, rotx(math.pi / 2).to_3x3(), 6)
    p.gem("Gem", (0, 0.08, 0.04), 0.07, 0.07, rotx(math.pi / 2).to_3x3(), 6)
    gp = [(0, 0, -0.04), (-0.02, 0, -0.4), (-0.05, 0, -0.75)]
    p.tube("Grip", gp, [0.08, 0.09, 0.085], 6)
    for k in range(4):
        z = -0.12 - k * 0.17
        p.ring("Wrap", (-0.02 * k / 3, 0, z), (0.25, 0, 1), 0.09, 0.02, 8, 3)
    p.tube("Metal", [(-0.05, 0, -0.75), (-0.1, 0, -0.88), (0.02, 0, -0.98), (0.16, 0, -0.92)], [0.1, 0.12, 0.09, 0.04], 6)
    return p


def w_falchion():
    p = Piece("WFalchion")
    wid = lambda t: (0.2 + 0.14 * t) * (1 - max(0.0, (t - 0.72) / 0.28) ** 1.1 * 0.97)
    cx = lambda t: 0.1 * t + max(0.0, (t - 0.72) / 0.28) * 0.16
    p.blade(2.6, wid, lambda t: 0.06 * (1 - t * 0.4), cx=cx, single=True, z0=0.07, n=10,
            fuller=lambda t: (0.04 * max(0.0, 1 - t / 0.6), 0.025))
    p.tube("Metal", [(-0.55, 0, -0.12), (-0.3, 0, 0.0), (0, 0, 0.03), (0.3, 0, 0.0), (0.55, 0, 0.12)], [0.05, 0.065, 0.09, 0.065, 0.05], 6)
    p.box("Metal", (0.4, 0.17, 0.15), (0.02, 0, 0.03), bevel=0.04)
    for s in (-1, 1):
        p.lathe("Trim", [(0, -0.06), (0.07, 0), (0, 0.06)], 6, T(s * 0.57, 0, 0.12 * s))
    grip(p, -0.04, -0.75, 0.085, 0.09, 4, wrap="Wrap")
    p.lathe("Metal", [(0, 0.05), (0.18, 0.02), (0.2, -0.06), (0.16, -0.12), (0, -0.14)], 8, T(0, 0, -0.85) @ rotx(math.pi / 2))
    return p


def w_dagger():
    p = Piece("WDagger")
    wid = lambda t: 0.08 + 0.16 * math.sin(math.pi * min(1.0, t * 1.25)) ** 0.8 * (1 - t ** 5) if t < 0.95 else 0.03
    p.blade(1.3, lambda t: (0.1 + 0.12 * math.sin(math.pi * min(t * 1.6, 1.0))) * (1 - t ** 4), lambda t: 0.045 * (1 - t * 0.5),
            ridge=True, z0=0.05, n=8, e=0.5)
    crossguard(p, 0.36, 0.05, droop=0.08, ends="ball")
    grip(p, -0.04, -0.55, 0.065, 0.07, 3)
    p.ring("Metal", (0, 0, -0.72), (0, 1, 0), 0.13, 0.04, 10, 4)
    p.gem("Gem", (0, 0, -0.72), 0.06, 0.06, sides=6)
    return p


def w_fang():
    p = Piece("WFang")
    bend = lambda t: 0.36 * t ** 1.8
    p.blade(1.5, lambda t: 0.16 * (1 - t ** 1.3 * 0.75) * (1 - t ** 8), lambda t: 0.045 * (1 - t * 0.5), cx=bend,
            single=True, z0=0.05, n=9, fuller=lambda t: (0.025 * max(0.0, 1 - t / 0.6), 0.015))
    p.tube("Metal", [(0.05, 0, 0.0), (-0.2, 0, -0.02), (-0.32, 0, 0.14), (-0.26, 0, 0.3)], [0.06, 0.05, 0.04, 0.025], 5)
    p.box("Metal", (0.3, 0.13, 0.12), (0.02, 0, 0.02), bevel=0.03)
    grip(p, -0.04, -0.62, 0.065, 0.07, 4, wrap="Wrap")
    p.lathe("Metal", [(0.08, -0.62), (0.07, -0.72), (0, -0.9)], 6)
    return p


# ---------------------------------------------------------------- polearms, axes, hammers

def shaft(p, z0, z1, r0, r1, mat="Wood", sides=7):
    p.tube(mat, [(0, 0, z0), (0, 0, (z0 + z1) / 2), (0, 0, z1)], [r0, (r0 + r1) / 2, r1], sides)


def bindings(p, zs, r, mat="Wrap"):
    for z in zs:
        p.ring(mat, (0, 0, z), (0, 0, 1), r * 1.08, r * 0.28, 8, 3)


def tassel(p, z, r, mat="Cloth"):
    p.ring("Metal", (0, 0, z), (0, 0, 1), r * 1.1, r * 0.35, 8, 3)
    for k in range(5):
        a = k / 5 * TAU
        o = Vector((math.cos(a), math.sin(a), 0)) * r * 1.2
        p.tube(mat, [V(o) + Vector((0, 0, z)), V(o) * 1.6 + Vector((0, 0, z - 0.35)), V(o) * 1.4 + Vector((0, 0, z - 0.8))],
               [0.05, 0.045, 0.012], 3, squash=0.5)


def w_spear():
    p = Piece("WSpear")
    shaft(p, -6.2, 0.0, 0.1, 0.085)
    p.lathe("Metal", [(0.1, -0.35), (0.11, -0.1), (0.09, 0.0), (0.07, 0.25)], 7)
    p.ring("Trim", (0, 0, -0.3), (0, 0, 1), 0.115, 0.03, 8, 3)
    p.blade(1.45, lambda t: (0.08 + 0.2 * math.sin(math.pi * min(t * 1.45, 1.0)) ** 0.9) * (1 - t ** 3),
            lambda t: 0.06 * (1 - t * 0.6), z0=0.22, n=9, ridge=True, e=0.55)
    bindings(p, (-0.6, -0.72, -0.84), 0.095)
    tassel(p, -0.45, 0.1)
    p.lathe("Metal", [(0.1, -6.0), (0.11, -6.25), (0, -6.45)], 7)
    return p


def w_glaive():
    p = Piece("WGlaive")
    shaft(p, -5.0, 0.0, 0.1, 0.09)
    p.lathe("Metal", [(0.11, -0.45), (0.13, -0.3), (0.1, -0.05), (0.09, 0.05)], 8)
    p.ring("Trim", (0, 0, -0.18), (0, 0, 1), 0.12, 0.035, 10, 3)
    bend = lambda t: -0.42 * t ** 1.6
    p.blade(2.3, lambda t: (0.17 + 0.07 * math.sin(math.pi * t)) * (1 - t ** 6), lambda t: 0.055 * (1 - t * 0.4), cx=bend,
            single=True, z0=0.05, n=11, fuller=lambda t: (0.04 * max(0.0, 1 - t / 0.7), 0.02))
    p.slab("Steel", [(0, 0), (0.22, 0.05), (0.32, 0.28), (0.18, 0.2), (0, 0.24)], 0.08, T(-0.12, 0, 0.0) @ rotz(math.pi), bevel=0.015)
    p.box("Metal", (0.34, 0.16, 0.12), (0, 0, 0.04), bevel=0.03)
    tassel(p, -0.55, 0.1)
    bindings(p, (-1.4, -1.55, -1.7, -1.85), 0.095)
    p.lathe("Metal", [(0.1, -4.85), (0.12, -5.05), (0.05, -5.25), (0, -5.3)], 7)
    return p


def w_halberd():
    p = Piece("WHalberd")
    shaft(p, -6.5, 0.6, 0.1, 0.09)
    p.blade(1.1, lambda t: 0.12 * (1 - t ** 2), lambda t: 0.06, z0=1.25, n=5, ridge=True)
    p.lathe("Metal", [(0.12, -0.6), (0.13, -0.45), (0.11, 1.0), (0.1, 1.28)], 8)
    axe = [(x * 1.3 if x > 0.1 else x, z * 1.25) for x, z in [(0.05, -0.2), (0.5, -0.45), (1.05, -0.62), (1.15, -0.25), (1.18, 0.35), (1.1, 0.95), (0.55, 0.78), (0.05, 0.6)]]
    p.lens("Steel", "Edge", axe, 0.12, T(0.06, 0, 0.35), inset=0.22)
    p.box("Fuller", (0.5, 0.135, 0.08), (0.42, 0, 0.32))
    spike = [(-0.05, 0.05), (-0.6, 0.22), (-1.15, -0.05), (-0.55, 0.55), (-0.05, 0.65)]
    p.lens("Steel", "Edge", spike, 0.1, T(-0.06, 0, 0.3), inset=0.25)
    for s in (-1, 1):
        p.box("Metal", (0.06, 0.02, 1.4), (0, s * 0.11, -0.2), bevel=0.01)
    bindings(p, (-1.5, -1.65, -1.8), 0.095)
    tassel(p, -0.5, 0.1)
    p.lathe("Metal", [(0.1, -6.35), (0.12, -6.55), (0.05, -6.8), (0, -6.85)], 7)
    return p


def w_scythe():
    p = Piece("WScythe")
    pts = [(0, 0, -5.4), (0.08, 0, -3.5), (0.0, 0, -1.4), (-0.12, 0, 0.0), (-0.1, 0, 0.35)]
    p.tube("Wood", pts, [0.1, 0.1, 0.095, 0.09, 0.09], 7)
    p.lathe("Metal", [(0.12, 0.0), (0.13, 0.15), (0.11, 0.5), (0, 0.62)], 8, T(-0.1, 0, 0))
    blade = [(0.0, 0.0), (-0.6, 0.18), (-1.4, 0.28), (-2.2, 0.15), (-2.85, -0.28), (-2.4, -0.02), (-1.6, -0.05), (-0.8, -0.12), (0.0, -0.22)]
    p.lens("Steel", "Edge", blade, 0.1, T(-0.1, 0, 0.42), inset=0.18)
    p.box("Fuller", (1.4, 0.11, 0.05), (-0.95, 0, 0.47))
    p.tube("Metal", [(0.0, 0, -2.3), (0.35, 0, -2.25), (0.45, 0, -2.0)], [0.06, 0.055, 0.05], 5)
    bindings(p, (-2.15, -2.45), 0.1)
    p.ring("Trim", (-0.1, 0, 0.1), (0, 0, 1), 0.12, 0.03, 8, 3)
    p.gem("Gem", (-0.1, 0, 0.7), 0.1, 0.16, sides=5)
    return p


def w_waraxe():
    p = Piece("WWarAxe")
    pts = [(0, 0, -3.0), (0.03, 0, -1.6), (0.0, 0, -0.2), (-0.05, 0, 0.35)]
    p.tube("Wood", pts, [0.09, 0.085, 0.085, 0.09], 7)
    head = [(0.0, -0.2), (0.4, -0.25), (0.62, -0.55), (0.9, -0.62), (0.98, -0.2), (0.98, 0.25), (0.85, 0.45), (0.45, 0.25), (0.0, 0.22)]
    p.lens("Steel", "Edge", head, 0.16, T(0.08, 0, 0.0), inset=0.2)
    p.box("Metal", (0.36, 0.26, 0.56), (-0.03, 0, 0.0), bevel=0.06)
    p.box("Metal", (0.3, 0.2, 0.22), (-0.3, 0, 0.0), bevel=0.05)
    p.box("Trim", (0.38, 0.28, 0.06), (-0.03, 0, 0.2))
    p.box("Trim", (0.38, 0.28, 0.06), (-0.03, 0, -0.2))
    p.lathe("Metal", [(0.1, 0.25), (0.11, 0.35), (0, 0.45)], 7, T(-0.05, 0, 0))
    grip(p, -2.0, -2.9, 0.1, 0.1, 4)
    p.lathe("Metal", [(0.1, -2.92), (0.12, -3.02), (0, -3.1)], 7)
    return p


def w_greataxe():
    p = Piece("WGreatAxe")
    shaft(p, -4.8, 0.55, 0.11, 0.1)
    bit = [(0.0, -0.35), (0.45, -0.5), (0.95, -0.95), (1.25, -0.6), (1.38, 0.0), (1.25, 0.6), (0.95, 0.95), (0.45, 0.5), (0.0, 0.35)]
    for s in (-1, 1):
        M = T(s * 0.12, 0, 0) @ (rotz(math.pi) if s < 0 else Matrix.Identity(4))
        p.lens("Steel", "Edge", bit, 0.14, M, inset=0.24)
        p.box("Fuller", (0.5, 0.15, 0.07), (s * 0.5, 0, 0.0))
    p.lathe("Metal", [(0.16, -0.55), (0.2, -0.4), (0.2, 0.4), (0.16, 0.55)], 8)
    for z in (-0.38, 0.38):
        p.ring("Trim", (0, 0, z), (0, 0, 1), 0.2, 0.04, 8, 3)
    p.lathe("Metal", [(0.12, 0.55), (0.1, 0.8), (0, 1.15)], 6)
    grip(p, -2.6, -3.8, 0.115, 0.115, 6)
    p.lathe("Metal", [(0.11, -4.75), (0.14, -4.9), (0, -5.05)], 7)
    return p


def w_warhammer():
    p = Piece("WWarhammer")
    shaft(p, -3.8, 0.3, 0.1, 0.095)
    p.box("Metal", (0.62, 0.56, 0.6), (0.38, 0, 0.0), bevel=0.08)
    p.box("Steel", (0.12, 0.62, 0.66), (0.74, 0, 0.0), bevel=0.04)
    for z in (-0.18, 0.0, 0.18):
        p.box("Fuller", (0.04, 0.6, 0.05), (0.81, 0, z))
    p.box("Trim", (0.66, 0.6, 0.08), (0.38, 0, 0.22))
    p.box("Trim", (0.66, 0.6, 0.08), (0.38, 0, -0.22))
    p.box("Metal", (0.36, 0.34, 0.44), (0.0, 0, 0.0), bevel=0.05)
    p.lathe("Steel", [(0.17, 0), (0.12, 0.35), (0.05, 0.72), (0, 0.8)], 6, T(-0.16, 0, 0) @ roty(-math.pi / 2 - 0.15))
    p.lathe("Steel", [(0.12, 0), (0.08, 0.25), (0, 0.45)], 6, T(0, 0, 0.2))
    for s in (-1, 1):
        p.box("Metal", (0.05, 0.03, 1.1), (0, s * 0.105, -0.6), bevel=0.01)
    grip(p, -2.7, -3.7, 0.105, 0.105, 5)
    p.lathe("Metal", [(0.11, -3.72), (0.15, -3.85), (0, -3.98)], 7)
    return p


def w_mace():
    p = Piece("WMace")
    shaft(p, -2.3, 0.0, 0.08, 0.085, "Metal")
    for k in range(7):
        a = k / 7 * TAU
        M = rotz(a)
        p.slab("Steel", [(0.06, -0.3), (0.36, -0.12), (0.38, 0.2), (0.22, 0.42), (0.06, 0.38)], 0.07, M @ T(0, 0, 0.25), bevel=0.015)
    p.lathe("Metal", [(0.15, -0.1), (0.2, 0.12), (0.2, 0.6), (0.12, 0.72), (0, 0.9)], 7)
    p.ring("Trim", (0, 0, -0.08), (0, 0, 1), 0.16, 0.04, 8, 3)
    grip(p, -1.4, -2.2, 0.095, 0.1, 5)
    p.lathe("Metal", [(0.1, -2.22), (0.16, -2.32), (0.12, -2.42), (0, -2.48)], 8)
    return p


# ---------------------------------------------------------------- magic

def crystal(p, c, r, h, mat="Glow", sides=6, M=None):
    M = M or Matrix.Identity(4)
    p.lathe(mat, [(0, -h * 0.35), (r, 0), (r * 0.85, h * 0.45), (0, h)], sides, M @ T(*c))


def w_staff():
    p = Piece("WStaff")
    pts, rad = [], []
    for i in range(11):
        t = i / 10
        pts.append((math.sin(t * 9) * 0.04, math.cos(t * 7) * 0.03, -5.5 + t * 6.2))
        rad.append(0.11 + 0.03 * math.sin(t * 13) ** 2 + (0.05 if i == 10 else 0))
    p.tube("Wood", pts, rad, 7)
    for k in range(3):
        a = k / 3 * TAU
        o = Vector((math.cos(a), math.sin(a), 0))
        p.tube("Metal", [V(pts[-1]) + o * 0.1, V(pts[-1]) + o * 0.34 + Vector((0, 0, 0.35)), V(pts[-1]) + o * 0.3 + Vector((0, 0, 0.85)),
                         V(pts[-1]) + o * 0.12 + Vector((0, 0, 1.15))], [0.07, 0.06, 0.045, 0.02], 5)
    crystal(p, (pts[-1][0], pts[-1][1], pts[-1][2] + 0.55), 0.24, 0.95)
    p.ring("Trim", (pts[-1][0], pts[-1][1], pts[-1][2] - 0.05), (0, 0, 1), 0.17, 0.045, 10, 3)
    p.ring("Trim", (pts[-2][0], pts[-2][1], pts[-2][2]), (0, 0, 1), 0.15, 0.035, 10, 3)
    bindings(p, (-1.1, -1.25, -1.4), 0.12)
    p.lathe("Metal", [(0.1, -5.45), (0.12, -5.6), (0, -5.75)], 7)
    return p


def w_wand():
    p = Piece("WWand")
    pts = [(0, 0, -0.75), (0.01, 0, 0.0), (0.0, 0.01, 0.75), (0.0, 0, 1.05)]
    p.tube("Wood", pts, [0.07, 0.06, 0.045, 0.04], 6)
    p.lathe("Metal", [(0.075, -0.78), (0.09, -0.9), (0.06, -0.98), (0, -1.02)], 7)
    for z in (-0.35, -0.1, 0.2):
        p.ring("Trim", (0, 0, z), (0, 0, 1), 0.07, 0.02, 8, 3)
    p.lathe("Metal", [(0.04, 0.95), (0.08, 1.05), (0.07, 1.12)], 6)
    crystal(p, (0, 0, 1.22), 0.08, 0.32)
    return p


def w_grimoire():
    p = Piece("WGrimoire")
    p.box("Cloth", (1.3, 0.34, 1.6), (0, 0, 0.8), bevel=0.05)
    p.box("Trim", (1.18, 0.28, 1.5), (0.06, 0, 0.8))
    p.box("Cloth", (0.18, 0.4, 1.62), (-0.62, 0, 0.8), bevel=0.06)
    for s in (-1, 1):
        for z in (0.12, 1.48):
            p.box("Metal", (0.28, 0.04, 0.28), (0.52, s * 0.18, z), bevel=0.02)
        p.slab("Metal", [(0, -0.42), (0.18, 0), (0, 0.42), (-0.18, 0)], 0.04, T(0.05, s * 0.18, 0.8))
        p.gem("Glow", (0.05, s * 0.21, 0.8), 0.08, 0.12, rotx(math.pi / 2).to_3x3())
    p.box("Metal", (0.22, 0.42, 0.12), (0.62, 0, 0.8), bevel=0.02)
    return p


# ---------------------------------------------------------------- named blades

def w_runeblade():
    """the Aether Knight blade: a straight long blade whose fuller is a lit rune channel, a winged guard round a crystal"""
    p = Piece("WRuneBlade")
    p.blade(3.6, lambda t: 0.24 * (1 - t ** 2.2 * 0.6) * (1 - t ** 10), lambda t: 0.055 * (1 - t * 0.5),
            fuller=lambda t: (0.065 * max(0.0, 1 - t / 0.78), 0.03), fmat="Glow", z0=0.08, n=12)
    for k, z in enumerate((0.5, 1.1, 1.7)):
        for s in (-1, 1):
            p.gem("Glow", (s * 0.15, 0, 0.0 + z), 0.035, 0.07, sides=4)
    for s in (-1, 1):
        wing = [(0.0, -0.1), (0.42, -0.06), (0.85, 0.16), (1.08, 0.62), (0.78, 0.36), (0.6, 0.48), (0.4, 0.26), (0.0, 0.16)]
        p.slab("Metal", wing, 0.12, rotz(math.pi) if s < 0 else Matrix.Identity(4), bevel=0.03)
        p.slab("Trim", [(0.36, 0.0), (0.78, 0.17), (0.94, 0.46), (0.62, 0.22)], 0.14, rotz(math.pi) if s < 0 else Matrix.Identity(4))
    p.lathe("Metal", [(0, -0.12), (0.2, -0.05), (0.2, 0.05), (0, 0.12)], 8, rotx(math.pi / 2))
    p.gem("Glow", (0, 0, 0.02), 0.12, 0.16, rotx(math.pi / 2).to_3x3(), 6)
    grip(p, -0.1, -1.05, 0.085, 0.09, 6)
    p.ring("Trim", (0, 0, -1.08), (0, 0, 1), 0.11, 0.035, 8, 3)
    crystal(p, (0, 0, -1.42), 0.12, 0.38, "Gem", 6, rotx(math.pi))
    p.gem("Glow", (0, 0, -1.33), 0.05, 0.1)
    return p


def w_emberblade():
    """ember-forged blade: broad blackened steel split down the middle to show a molten core, an anvil-heavy guard"""
    p = Piece("WEmberBlade")
    p.blade(3.6, lambda t: 0.32 * (1 - t ** 2 * 0.45) * (1 - t ** 9), lambda t: 0.075 * (1 - t * 0.5),
            fuller=lambda t: (0.1 * max(0.0, 1 - t / 0.72), 0.05), fmat="Glow", z0=0.1, n=12, e=0.32)
    for k in range(4):
        z = 0.6 + k * 0.65
        for s in (-1, 1):
            p.slab("Fuller", [(0, 0), (0.12, 0.05), (0.04, 0.16)], 0.16, T(s * 0.3 * (1 - k * 0.1), 0, z) @ (rotz(math.pi) if s > 0 else Matrix.Identity(4)))
    p.box("Metal", (1.1, 0.3, 0.3), (0, 0, 0.0), bevel=0.06)
    for s in (-1, 1):
        p.slab("Metal", [(0.0, -0.15), (0.4, -0.12), (0.62, 0.05), (0.52, 0.32), (0.4, 0.12), (0.0, 0.15)], 0.24,
               T(s * 0.5, 0, 0) @ (rotz(math.pi) if s < 0 else Matrix.Identity(4)), bevel=0.04)
    p.box("Trim", (1.14, 0.32, 0.06), (0, 0, -0.13))
    p.gem("Glow", (0, -0.16, 0.0), 0.09, 0.09, rotx(math.pi / 2).to_3x3(), 6)
    p.gem("Glow", (0, 0.16, 0.0), 0.09, 0.09, rotx(math.pi / 2).to_3x3(), 6)
    grip(p, -0.16, -1.25, 0.1, 0.11, 6)
    p.lathe("Metal", [(0.14, -1.25), (0.2, -1.35), (0.14, -1.45), (0.0, -1.48)], 6)
    for k in range(4):
        a = k / 4 * TAU + math.pi / 4
        p.lathe("Metal", [(0.06, 0), (0, 0.18)], 4, T(math.cos(a) * 0.16, math.sin(a) * 0.16, -1.36) @ Matrix.Rotation(math.pi / 2, 4, Vector((-math.sin(a), math.cos(a), 0))))
    return p


def w_leafblade():
    """elven leaf-blade: a broad leaf with a gold midrib and veins, a guard of two tendrils curling up the blade"""
    p = Piece("WLeafBlade")
    wid = lambda t: (0.1 + 0.22 * math.sin(math.pi * min(1.0, t * 0.85 + 0.12)) ** 1.3) * (1 - t ** 6)
    p.blade(3.1, wid, lambda t: 0.05 * (1 - t * 0.5), z0=0.06, n=12, ridge=True, e=0.5, flat="Steel", edge="Edge")
    p.tube("Fuller", [(0, 0.0, 0.1), (0, 0, 1.4), (0, 0, 2.6)], [0.03, 0.025, 0.008], 4, squash=1.0)
    for s in (-1, 1):
        for k in range(4):
            z = 0.55 + k * 0.5
            ww = wid((z - 0.06) / 3.1) * 0.72
            for f in (-1, 1):
                p.tube("Fuller", [(0, f * 0.045, z), (s * ww, f * 0.03, z + 0.24)], [0.018, 0.008], 3)
    for s in (-1, 1):
        pts = [(0, 0, -0.02), (s * 0.3, 0, -0.06), (s * 0.48, 0, 0.12), (s * 0.4, 0, 0.42), (s * 0.24, 0, 0.6), (s * 0.27, 0, 0.75)]
        p.tube("Metal", pts, [0.07, 0.065, 0.055, 0.045, 0.03, 0.015], 6)
        leaf = [(0, 0), (0.12, 0.12), (0.1, 0.32), (0, 0.42), (-0.06, 0.22)]
        p.slab("Trim", leaf, 0.04, T(s * 0.3, 0, -0.06) @ roty(s * 2.3), bevel=0.01)
    p.lathe("Metal", [(0, -0.08), (0.16, -0.04), (0.17, 0.06), (0.1, 0.12)], 8)
    p.gem("Gem", (0, -0.1, 0.02), 0.07, 0.09, rotx(math.pi / 2).to_3x3(), 6)
    p.gem("Gem", (0, 0.1, 0.02), 0.07, 0.09, rotx(math.pi / 2).to_3x3(), 6)
    grip(p, -0.06, -0.95, 0.08, 0.085, 6, slant=0.55)
    p.lathe("Metal", [(0.09, -0.95), (0.15, -1.05), (0.15, -1.18), (0.08, -1.3), (0, -1.36)], 8)
    p.gem("Glow", (0, 0, -1.42), 0.06, 0.1)
    return p


def w_moonblade():
    """moon blade: a deep crescent sweep with a blue-violet inlay channel, a crescent guard cradling an orb"""
    p = Piece("WMoonBlade")
    bend = lambda t: -0.75 * t ** 1.9
    p.blade(3.2, lambda t: (0.17 + 0.06 * math.sin(math.pi * t)) * (1 - t ** 10), lambda t: 0.05 * (1 - t * 0.4), cx=bend,
            single=True, z0=0.12, n=13, fuller=lambda t: (0.045 * max(0.0, 1 - t / 0.85), 0.02))
    moon = []
    for k in range(9):
        a = math.pi * (0.08 + 0.84 * k / 8)
        moon.append((math.cos(a) * 0.85, -0.1 + math.sin(a) * 0.62))
    for k in range(8, -1, -1):
        a = math.pi * (0.08 + 0.84 * k / 8)
        moon.append((math.cos(a) * 0.56, 0.06 + math.sin(a) * 0.3))
    p.slab("Metal", [(x, -z + 0.4) for x, z in moon], 0.14, Matrix.Identity(4), bevel=0.025)
    p.ring("Trim", (0, 0, 0.0), (0, 1, 0), 0.15, 0.04, 10, 4)
    p.lathe("Glow", [(0, -0.14), (0.13, -0.09), (0.16, 0), (0.13, 0.09), (0, 0.14)], 8, rotx(math.pi / 2))
    grip(p, -0.12, -1.05, 0.08, 0.085, 6, wrap="Wrap")
    p.slab("Metal", [(-0.2, 0.0), (0.0, -0.1), (0.2, 0.0), (0.12, -0.2), (0.0, -0.26), (-0.12, -0.2)], 0.1, T(0, 0, -1.08), bevel=0.02)
    return p


def w_herosword():
    """the Forge's monument blade at kit scale (scaled up in place): a huge claymore, winged guard, ember core, runes"""
    p = Piece("WHeroSword", "hero")
    p.blade(0.8, lambda t: 0.22, lambda t: 0.09, z0=0.0, n=2, e=0.2, fuller=lambda t: (0.07, 0.035), fmat="Glow", flat="Steel", edge="Steel")
    p.blade(4.6, lambda t: 0.36 * (1 - t ** 2.6 * 0.5) * (1 - t ** 11), lambda t: 0.085 * (1 - t * 0.5),
            fuller=lambda t: (0.1 * max(0.0, 1 - t / 0.7), 0.045), fmat="Glow", z0=0.78, n=14, e=0.3)
    for k in range(5):
        z = 0.95 + k * 0.6
        for s in (-1, 1):
            p.box("Fuller", (0.04, 0.2, 0.18), (s * 0.24 * (1 - k * 0.06), 0, z), R=Matrix.Rotation(0.6 * s, 3, "Y"))
    for s in (-1, 1):
        p.slab("Metal", [(0, 0), (0.3, 0.1), (0.36, 0.26), (0.18, 0.2), (0, 0.3)], 0.14, T(s * 0.2, 0, 0.62) @ (rotz(math.pi) if s < 0 else Matrix.Identity(4)), bevel=0.03)
        wing = [(0.0, -0.18), (0.5, -0.12), (1.05, 0.1), (1.4, 0.55), (1.2, 0.5), (0.95, 0.32), (1.05, 0.62), (0.7, 0.36), (0.3, 0.22), (0.0, 0.2)]
        p.slab("Metal", wing, 0.18, rotz(math.pi) if s < 0 else Matrix.Identity(4), bevel=0.04)
        p.slab("Trim", [(0.4, -0.02), (0.95, 0.15), (1.22, 0.45), (0.9, 0.24), (0.4, 0.12)], 0.2, rotz(math.pi) if s < 0 else Matrix.Identity(4))
    p.lathe("Metal", [(0, -0.2), (0.32, -0.12), (0.34, 0.12), (0, 0.2)], 10, rotx(math.pi / 2))
    p.gem("Glow", (0, 0, 0.0), 0.2, 0.24, rotx(math.pi / 2).to_3x3(), 6)
    p.ring("Trim", (0, 0, 0.0), (0, 1, 0), 0.3, 0.05, 12, 4)
    grip(p, -0.2, -1.9, 0.14, 0.15, 8)
    p.ring("Metal", (0, 0, -1.05), (0, 0, 1), 0.17, 0.05, 10, 3)
    p.lathe("Metal", [(0.18, -1.9), (0.26, -2.02), (0.3, -2.2), (0.22, -2.4), (0, -2.5)], 10)
    p.ring("Trim", (0, 0, -2.2), (0, 0, 1), 0.3, 0.05, 10, 3)
    p.gem("Gem", (0, 0, -2.6), 0.14, 0.2, sides=6)
    return p


# ---------------------------------------------------------------- shields and training

def w_shield_round():
    p = Piece("WShieldRound")
    R = 1.6
    p.lathe("Wood", [(0, 0.24), (R * 0.5, 0.2), (R * 0.95, 0.08), (R * 0.95, 0.0), (0, 0.0)], 16, rotx(-math.pi / 2))
    for k in range(5):
        x = -R * 0.76 + k * R * 0.38
        h = math.sqrt(max(0.0, (R * 0.93) ** 2 - x ** 2))
        p.box("Wrap", (0.035, 0.02, h * 2), (x, -0.205 + 0.13 * (abs(x) / R) ** 2, 0))
    p.ring("Metal", (0, 0, 0), (0, 1, 0), R * 0.96, 0.08, 20, 4)
    p.lathe("Metal", [(0.42, 0.2), (0.4, 0.3), (0.28, 0.4), (0, 0.46)], 10, rotx(-math.pi / 2))
    p.ring("Trim", (0, -0.26, 0), (0, 1, 0), 0.4, 0.04, 12, 3)
    for k in range(4):
        a = k / 4 * TAU
        M = rotz(0) @ Matrix.Rotation(a, 4, "Y")
        p.box("Metal", (0.16, 0.05, 1.0), (math.sin(a) * 0.95, -0.17, math.cos(a) * 0.95), R=Matrix.Rotation(a, 3, "Y"))
        p.gem("Trim", (math.sin(a) * 1.3, -0.16, math.cos(a) * 1.3), 0.06, 0.06, rotx(math.pi / 2).to_3x3())
    return p


def w_shield_kite():
    p = Piece("WShieldKite")
    out = [(0.0, -2.1), (0.62, -1.1), (0.95, 0.2), (1.0, 1.0), (0.75, 1.28), (0.0, 1.38), (-0.75, 1.28), (-1.0, 1.0), (-0.95, 0.2), (-0.62, -1.1)]
    p.slab("Cloth", out, 0.18, bevel=0.03)
    rim = [(x * 1.0, z) for x, z in out] + [out[0]]
    p.tube("Metal", [(x, -0.02, z) for x, z in rim], [0.08] * len(rim), 4)
    p.box("Trim", (0.12, 0.06, 2.2), (0, -0.12, -0.15), bevel=0.02)
    p.box("Trim", (0.7, 0.06, 0.12), (0, -0.12, 0.6), bevel=0.02)
    p.slab("Trim", [(0, 0), (0.09, 0.0), (0.0, -0.4), (-0.09, 0.0)], 0.06, T(0, -0.12, -1.25))
    p.gem("Trim", (0, -0.13, 0.95), 0.12, 0.12, rotx(math.pi / 2).to_3x3())
    star = []
    for k in range(8):
        a = k / 8 * TAU + math.pi / 2
        r = 0.36 if k % 2 == 0 else 0.13
        star.append((math.cos(a) * r, math.sin(a) * r))
    p.slab("Metal", star, 0.06, T(0, -0.13, 0.6))
    p.gem("Gem", (0, -0.18, 0.6), 0.08, 0.08, rotx(math.pi / 2).to_3x3(), 6)
    return p


def w_practice():
    p = Piece("WPractice")
    p.blade(2.7, lambda t: 0.19 * (1 - t ** 8 * 0.5), lambda t: 0.08, z0=0.08, n=5, ridge=True, e=0.35, flat="Wood", edge="Wood")
    p.box("Wood", (0.9, 0.2, 0.16), (0, 0, 0.0), bevel=0.04)
    p.box("Wrap", (0.92, 0.22, 0.04), (0, 0, 0.0))
    grip(p, -0.08, -0.85, 0.09, 0.09, 5, mat="Cloth", wrap="Wrap")
    p.lathe("Wood", [(0.1, -0.85), (0.15, -0.92), (0.12, -1.02), (0, -1.06)], 7)
    return p


def w_padpole():
    p = Piece("WPadPole")
    shaft(p, -2.9, 2.9, 0.09, 0.09)
    for s in (-1, 1):
        p.lathe("Cloth", [(0.08, 0), (0.3, 0.12), (0.34, 0.45), (0.28, 0.75), (0, 0.88)], 8, T(0, 0, s * 2.6) @ (rotx(math.pi) if s < 0 else Matrix.Identity(4)))
        for z in (2.72, 2.9, 3.08):
            p.ring("Wrap", (0, 0, s * z), (0, 0, 1), 0.33, 0.035, 8, 3)
    for z in (-0.5, 0.5):
        p.tube("Cloth", [(0, 0, z - 0.35), (0, 0, z + 0.35)], [0.11, 0.11], 6)
    return p


def w_scabbard():
    p = Piece("WScabbard")
    scabbard_shape(p, 3.4, 0.27, 0.11, -3.4, mat="Grip", metal="Metal", trim="Trim")
    p.ring("Wrap", (0, 0, -0.65), (0, 1, 0), 0.32, 0.04, 8, 3)
    return p


def w_saya():
    p = Piece("WSaya")
    bend = lambda t: -0.3 * t ** 1.7
    scabbard_shape(p, 3.4, 0.17, 0.09, -3.4, mat="Grip", metal="Metal", trim="Trim", curve=lambda t: -0.3 * (1 - t) ** 1.7)
    p.box("Trim", (0.2, 0.22, 0.12), (0.0, 0, -0.55), bevel=0.03)
    p.ring("Wrap", (0.0, 0, -0.75), (0, 0, 1), 0.18, 0.025, 8, 3)
    return p


def w_bow():
    p = Piece("WBow")
    pts, rad = [], []
    for i in range(15):
        t = i / 14 * 2 - 1
        z = t * 2.4
        x = -0.32 * (1 - t * t) + 0.18 * abs(t) ** 6
        rr = 0.11 * (1 - 0.55 * abs(t))
        pts.append((x, 0, z))
        rad.append(rr)
    p.tube("Wood", pts, rad, 6, squash=0.7, a0=(0, 1, 0))
    for s in (-1, 1):
        p.box("Metal", (0.12, 0.12, 0.18), (pts[0 if s < 0 else -1][0] + 0.02, 0, s * 2.38), bevel=0.03)
        p.ring("Trim", (pts[3 if s < 0 else 11][0], 0, s * 1.5), (0, 0, 1), 0.08, 0.025, 8, 3)
    p.tube("Grip", [(-0.33, 0, -0.35), (-0.36, 0, 0.0), (-0.33, 0, 0.35)], [0.12, 0.13, 0.12], 6)
    p.ring("Trim", (-0.33, 0, 0.38), (0, 0, 1), 0.12, 0.03, 8, 3)
    p.ring("Trim", (-0.33, 0, -0.38), (0, 0, 1), 0.12, 0.03, 8, 3)
    p.tube("Wrap", [(pts[0][0] + 0.06, 0, -2.36), (pts[-1][0] + 0.06, 0, 2.36)], [0.018, 0.018], 3)
    return p


def w_helm():
    """a knight's great helm: flat-topped barrel, eye slits either side of a cross of trim, breaths, a crest of cloth"""
    p = Piece("WHelm")
    p.lathe("Steel", [(0.56, 0.0), (0.6, 0.3), (0.62, 0.8), (0.58, 1.05), (0.42, 1.2), (0, 1.24)], 10, phase=math.pi / 10)
    p.ring("Metal", (0, 0, 0.04), (0, 0, 1), 0.57, 0.05, 10, 3)
    p.ring("Metal", (0, 0, 1.02), (0, 0, 1), 0.6, 0.045, 10, 3)
    for s in (-1, 1):
        p.box("Fuller", (0.34, 0.16, 0.085), (s * 0.22, -0.56, 0.74), R=Matrix.Rotation(s * 0.12, 3, "Z"))
        for k in range(3):
            p.box("Fuller", (0.05, 0.05, 0.12), (s * (0.16 + k * 0.1), -0.585, 0.4))
    p.box("Metal", (0.13, 0.12, 0.95), (0, -0.6, 0.55), bevel=0.03)
    p.box("Metal", (0.95, 0.1, 0.11), (0, -0.56, 0.9), bevel=0.02)
    crest = [(0, -0.5, 1.12), (0, -0.25, 1.48), (0, 0.15, 1.56), (0, 0.5, 1.4), (0, 0.72, 1.0), (0, 0.78, 0.55)]
    p.tube("Cloth", crest, [0.06, 0.18, 0.2, 0.18, 0.12, 0.03], 6, squash=0.4, a0=(1, 0, 0))
    p.lathe("Trim", [(0.09, 1.2), (0.1, 1.3), (0, 1.36)], 6, T(0, -0.42, 0))
    return p


# ---------------------------------------------------------------- display pieces

def d_rack_floor():
    """a floor rack: two posts on feet, a notched top bar and a slotted foot trough; 6 weapons lean point-up"""
    p = Piece("DRackFloor", "display")
    W = 5.0
    for s in (-1, 1):
        x = s * W / 2
        p.box("Wood", (0.32, 0.32, 3.9), (x, 0, 1.95), bevel=0.05)
        p.box("Wood", (0.36, 1.5, 0.3), (x, 0, 0.15), bevel=0.06)
        p.lathe("Metal", [(0.2, 3.9), (0.22, 4.0), (0, 4.2)], 6, T(x, 0, 0))
        p.box("Metal", (0.36, 0.36, 0.08), (x, 0, 3.55))
    p.box("Wood", (W + 0.2, 0.36, 0.28), (0, 0.25, 3.25), bevel=0.04)
    p.box("Wood", (W, 1.0, 0.24), (0, 0, 0.4), bevel=0.04)
    p.box("Wood", (W, 0.12, 0.5), (0, -0.44, 0.65), bevel=0.02)
    p.box("Wood", (W, 0.12, 0.5), (0, 0.44, 0.65), bevel=0.02)
    for k in range(6):
        x = -W / 2 + W / 7 * (k + 1)
        for d in (-0.16, 0.16):
            p.box("Metal", (0.06, 0.18, 0.26), (x + d, 0.05, 3.25))
        p.slot("stand", (x, -0.14, 0.55), (0, 0.03, 1), (0, -1, 0))
    p.slot_box = ((0, 0, 2.1), (W + 0.4, 1.5, 4.2))
    return p


def d_rack_wall():
    """a wall board with three pairs of iron pegs; weapons lie across them, edge up"""
    p = Piece("DRackWall", "display")
    p.box("Wood", (5.4, 0.22, 3.6), (0, -0.11, 0), bevel=0.04)
    for x in (-2.55, 2.55):
        p.box("Wood", (0.3, 0.3, 3.8), (x, -0.15, 0), bevel=0.05)
    for z in (-1.75, 1.75):
        p.box("Wood", (5.4, 0.3, 0.25), (0, -0.15, z), bevel=0.04)
    for k, z in enumerate((1.05, 0.0, -1.05)):
        for x in (-1.45, 1.45):
            p.tube("Metal", [(x, -0.2, z - 0.1), (x, -0.62, z - 0.12), (x, -0.7, z + 0.05)], [0.05, 0.045, 0.04], 5)
        p.slot("wall", (0, -0.5, z - 0.03), (-1, 0, 0), (0, -1, 0))
    return p


def d_rack_pole():
    """a round polearm stand: a base with sockets and an upper ring; 4 polearms stand in it"""
    p = Piece("DRackPole", "display")
    p.lathe("Wood", [(0, 0), (1.25, 0), (1.3, 0.3), (1.1, 0.5), (0, 0.5)], 10)
    p.ring("Metal", (0, 0, 0.42), (0, 0, 1), 1.12, 0.06, 14, 4)
    p.tube("Wood", [(0, 0, 0.5), (0, 0, 4.6)], [0.16, 0.13], 7)
    p.lathe("Metal", [(0.15, 4.5), (0.2, 4.7), (0, 5.0)], 6)
    for z in (2.2, 4.2):
        p.ring("Metal", (0, 0, z), (0, 0, 1), 0.85, 0.06, 14, 4)
        for k in range(4):
            a = k / 4 * TAU + math.pi / 4
            p.box("Wood", (0.7, 0.1, 0.1), (math.cos(a) * 0.45, math.sin(a) * 0.45, z), R=Matrix.Rotation(a, 3, "Z"))
    for k in range(4):
        a = k / 4 * TAU
        c = (math.cos(a) * 0.85, math.sin(a) * 0.85, 0.5)
        p.ring("Metal", c, (0, 0, 1), 0.16, 0.04, 8, 3)
        p.slot("pole", c, (0, 0, 1), (math.cos(a), math.sin(a), 0))
    return p


def d_plaque():
    """a heater-shaped wooden plaque for the wall: two swords cross behind a shield"""
    p = Piece("DPlaque", "display")
    out = [(0.0, -1.9), (1.0, -1.2), (1.45, 0.2), (1.45, 1.4), (0.0, 1.6), (-1.45, 1.4), (-1.45, 0.2), (-1.0, -1.2)]
    p.slab("Wood", out, 0.25, T(0, -0.13, 0), bevel=0.05)
    p.tube("Trim", [(x, -0.27, z) for x, z in out + [out[0]]], [0.06] * (len(out) + 1), 4)
    for s in (-1, 1):
        a = s * 0.62
        p.slot("cross", (0, -0.42 - (0.08 if s > 0 else 0), -0.3), (math.sin(a), 0, math.cos(a)), (0, -1, 0))
    p.slot("shield", (0, -0.75, 0.05), (0, 0, 1), (0, -1, 0))
    return p


def d_stone():
    """the sword stone: a chiselled block heaved up out of a broken rock bed, a moss cap, a rune band on its face
    and an iron collar round the cleft where the blade goes in"""
    p = Piece("DSwordStone", "display")
    r = random.Random(7)

    def rock(mat, size, c, rz, j=0.07, sub=0, bev=0.25):
        tmp = bmesh.new()
        if sub:
            bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=0.5)
        else:
            bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if not sub:
            bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bev, offset_type="OFFSET", segments=1, profile=0.5, affect="EDGES", clamp_overlap=True)
        for v in tmp.verts:
            v.co += Vector((r.uniform(-j, j), r.uniform(-j, j), r.uniform(-j, j)))
        p.merge(mat, tmp, Matrix.Translation(Vector(c)) @ rotz(rz))

    rock("Stone", (5.6, 4.6, 1.0), (0, 0, 0.45), 0.2, 0.12, 2)
    for k in range(6):
        a = k / 6 * TAU + r.uniform(-0.25, 0.25)
        d = r.uniform(2.0, 2.5)
        s = r.uniform(0.9, 1.4)
        rock("Stone", (s * 1.2, s, s * r.uniform(0.7, 1.1)), (math.cos(a) * d * 1.1, math.sin(a) * d * 0.9, 0.55), r.uniform(0, 3), 0.1, 1)
    rock("Stone", (2.3, 1.8, 2.0), (0, 0, 1.75), 0.08, 0.05, 0, 0.32)
    rock("Stone", (1.6, 1.3, 0.7), (0.1, 0.05, 2.95), -0.12, 0.05, 0, 0.2)
    rock("Moss", (1.75, 1.45, 0.22), (0.1, 0.05, 3.27), -0.12, 0.03, 0, 0.08)
    for k in range(3):
        a = k * 2.2 + 0.6
        rock("Moss", (1.1, 0.8, 0.25), (math.cos(a) * 2.3, math.sin(a) * 1.9, 1.02), a, 0.04, 1)
    glyphs = [(-0.65, 0.3, 0.1, 0.42), (-0.35, 0.18, 0.32, 0.08), (-0.05, 0.3, 0.08, 0.5), (0.22, 0.12, 0.3, 0.08),
              (0.25, 0.4, 0.08, 0.3), (0.55, 0.28, 0.24, 0.08), (0.66, 0.2, 0.08, 0.36)]
    for x, z, w, h in glyphs:
        p.box("Glow", (w, 0.12, h), (x, -0.93, 1.55 + z))
    p.box("Glow", (1.7, 0.12, 0.06), (0, -0.93, 1.42))
    p.box("Glow", (1.7, 0.12, 0.06), (0, -0.93, 2.32))
    p.lathe("Metal", [(0.55, 3.34), (0.6, 3.42), (0.45, 3.52)], 8, rotz(0) @ Matrix.Scale(1, 4))
    p.box("Fuller", (0.62, 0.24, 0.06), (0, 0, 3.52))
    p.slot("stone", (0, 0, 3.5), (0, 0, -1), (0, -1, 0), depth=1.1)
    return p


def d_scabbard_stand():
    p = Piece("DScabStand", "display")
    p.box("Wood", (3.6, 1.2, 0.3), (0, 0, 0.15), bevel=0.06)
    for s in (-1, 1):
        p.box("Wood", (0.28, 0.28, 3.4), (s * 1.6, 0.35, 1.85), bevel=0.05)
    p.box("Wood", (3.6, 0.3, 0.3), (0, 0.35, 3.35), bevel=0.05)
    for k in range(3):
        x = -1.0 + k
        p.lathe("Wood", [(0.25, 0.3), (0.3, 0.45), (0.22, 0.55)], 7, T(x, 0, 0))
        p.ring("Metal", (x, 0.0, 3.0), (0, 0, 1), 0.24, 0.04, 8, 3)
        p.box("Metal", (0.06, 0.4, 0.06), (x, 0.2, 3.0))
        p.slot("sheath", (x, 0, 0.55), (0, 0, 1), (0, -1, 0))
    return p


def d_shield_rail():
    p = Piece("DShieldRail", "display")
    p.box("Wood", (9.0, 0.24, 0.5), (0, -0.12, 0), bevel=0.05)
    for k in range(3):
        x = -3.0 + k * 3.0
        p.tube("Metal", [(x, -0.24, 0.0), (x, -0.5, 0.05), (x, -0.55, 0.25)], [0.07, 0.06, 0.05], 5)
        p.box("Metal", (0.3, 0.06, 0.4), (x, -0.25, 0))
        p.slot("shield", (x, -0.48, 0.1), (0, 0, 1), (0, -1, 0))
    return p


def d_trophy():
    """the trophy stand: a stepped plinth, two cradles holding a blade flat, and a brass plate"""
    p = Piece("DTrophy", "display")
    p.box("Stone", (2.4, 1.4, 0.4), (0, 0, 0.2), bevel=0.08)
    p.box("Stone", (2.0, 1.1, 2.4), (0, 0, 1.6), bevel=0.08)
    p.box("Stone", (2.4, 1.4, 0.3), (0, 0, 2.95), bevel=0.08)
    p.box("Trim", (1.2, 0.06, 0.45), (0, -0.56, 1.8), bevel=0.02)
    p.box("Metal", (1.0, 0.07, 0.3), (0, -0.58, 1.8))
    for x in (-0.75, 0.75):
        p.box("Wood", (0.25, 0.6, 0.5), (x, 0, 3.35), bevel=0.05)
        p.box("Cloth", (0.3, 0.55, 0.1), (x, 0, 3.58))
    p.slot("trophy", (0, 0, 3.75), (1, 0, 0), (0, 0, 1))
    return p


def d_shelf():
    p = Piece("DShelf", "display")
    W, D = 4.4, 1.4
    for s in (-1, 1):
        p.box("Wood", (0.25, D, 5.2), (s * W / 2, 0, 2.6), bevel=0.04)
    p.box("Wood", (W + 0.25, 0.15, 5.2), (0, D / 2 - 0.07, 2.6))
    for z in (0.35, 1.9, 3.45, 5.1):
        p.box("Wood", (W, D, 0.18), (0, 0, z), bevel=0.03)
        p.box("Metal", (W, 0.06, 0.1), (0, -D / 2, z + 0.02))
    p.slot("lay", (-1.05, -0.05, 2.08), (1, 0, 0), (0, 0, 1))
    p.slot("lay", (1.05, -0.05, 2.08), (1, 0, 0), (0, 0, 1))
    p.slot("small", (-0.8, -0.1, 3.63), (1, 0, 0), (0, 0, 1))
    p.slot("small", (0.9, -0.1, 3.63), (1, 0.2, 0), (0, 0, 1))
    p.slot("lean", (0.0, 0.25, 0.5), (0, 0.18, 1), (0, -1, 0))
    p.slot("helm", (1.4, -0.1, 0.44), (0, 0, 1), (0, -1, 0))
    p.slot("helm", (-1.4, -0.1, 0.44), (0, 0, 1), (0, -1, 0))
    return p


def d_mural():
    """a carved wall relief: a great sword point-down through a ring, crossed by a staff, a star over the hilt"""
    p = Piece("DMural", "display")
    p.box("Stone", (6.0, 0.4, 8.0), (0, -0.2, 0), bevel=0.1)
    out = [(-3.0, -4.0), (3.0, -4.0), (3.0, 4.0), (-3.0, 4.0)]
    p.tube("Trim", [(x, -0.42, z) for x, z in out + [out[0]]], [0.12] * 5, 4)
    rel = Piece("_tmp")
    rel.blade(4.6, lambda t: 0.42 * (1 - t ** 2.2 * 0.5) * (1 - t ** 10), lambda t: 0.12, fuller=lambda t: (0.12 * max(0.0, 1 - t / 0.7), 0.05),
              flat="Metal", edge="Edge", fmat="Glow", z0=0.0, n=8, M=T(0, -0.42, 0.7) @ rotx(math.pi))
    for m, bm in rel.bms.items():
        tmp = bm.copy()
        p.merge(m, tmp)
    p.box("Metal", (2.4, 0.3, 0.32), (0, -0.55, 0.85), bevel=0.06)
    p.box("Grip", (0.32, 0.28, 1.3), (0, -0.55, 1.65), bevel=0.06)
    p.lathe("Metal", [(0, -0.2), (0.32, -0.2), (0.35, 0.2), (0, 0.2)], 8, T(0, -0.55, 2.45) @ rotx(math.pi / 2))
    p.ring("Trim", (0, -0.48, -0.2), (0, 1, 0), 1.6, 0.14, 20, 4)
    p.tube("Wood", [(-2.3, -0.5, -3.3), (2.3, -0.5, 2.6)], [0.14, 0.12], 6)
    p.gem("Glow", (2.42, -0.5, 2.78), 0.22, 0.34, Matrix.Rotation(-0.66, 3, "Y"), 6)
    star = []
    for k in range(8):
        a = k / 8 * TAU + math.pi / 2
        rr = 0.75 if k % 2 == 0 else 0.25
        star.append((math.cos(a) * rr * 0.85, math.sin(a) * rr * 0.85 + 3.3))
    p.slab("Trim", star, 0.18, T(0, -0.48, 0))
    p.gem("Glow", (0, -0.6, 3.3), 0.14, 0.14, rotx(math.pi / 2).to_3x3(), 6)
    return p


def d_forgework():
    """smith's work for an anvil top (z 0 = the anvil face): a glowing blade blank in tongs and a hand hammer"""
    p = Piece("DForgeWork", "display")
    p.blade(1.5, lambda t: 0.16 * (1 - t ** 4 * 0.8), lambda t: 0.05, z0=0.0, n=5, flat="Glow", edge="Glow", fmat="Glow", ridge=True,
            M=T(-0.55, 0.05, 0.06) @ roty(math.pi / 2) @ rotx(0.0))
    p.box("Fuller", (0.5, 0.1, 0.08), (-0.75, 0.05, 0.07))
    for s in (-1, 1):
        p.tube("Metal", [(-0.4, 0.05 + s * 0.04, 0.1), (0.1, 0.05 + s * 0.15, 0.16), (1.0, 0.05 + s * 0.24, 0.12), (1.5, 0.05 + s * 0.2, 0.04)], [0.04, 0.035, 0.035, 0.03], 4)
    p.box("Metal", (0.12, 0.14, 0.12), (0.1, 0.05, 0.16))
    p.tube("Wood", [(-0.2, -0.3, 0.06), (0.6, -0.55, 0.06)], [0.05, 0.045], 5)
    p.box("Metal", (0.16, 0.42, 0.18), (-0.26, -0.28, 0.1), R=Matrix.Rotation(-0.3, 3, "Z"), bevel=0.03)
    return p


def build():
    return [w_longsword(), w_arming(), w_claymore(), w_katana(), w_rapier(), w_scimitar(), w_falchion(), w_dagger(), w_fang(),
            w_spear(), w_glaive(), w_halberd(), w_scythe(), w_waraxe(), w_greataxe(), w_warhammer(), w_mace(),
            w_staff(), w_wand(), w_grimoire(), w_bow(), w_shield_round(), w_shield_kite(),
            w_runeblade(), w_emberblade(), w_leafblade(), w_moonblade(), w_herosword(),
            w_practice(), w_padpole(), w_scabbard(), w_saya(), w_helm(),
            d_rack_floor(), d_rack_wall(), d_rack_pole(), d_plaque(), d_stone(), d_scabbard_stand(), d_shield_rail(),
            d_trophy(), d_shelf(), d_mural(), d_forgework()]


def materials(pal):
    out = {}
    for k, rgb in pal.items():
        m = bpy.data.materials.new(k)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        col = [(c / 255) ** 2.2 for c in rgb] + [1]
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = SHINY.get(k, 0.65)
        b.inputs["Metallic"].default_value = 0.75 if k in METALS else 0.0
        m.use_backface_culling = True
        if k in GLOWS:
            b.inputs["Emission Color"].default_value = col
            b.inputs["Emission Strength"].default_value = 3.0
        out[k] = m
    return out


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
PIECES = build()
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
first = "--render" in ARGS and ARGS[ARGS.index("--render") + 1].split(",")[0] or "aster"
MATS = materials(PALETTES[first])
PARTS = {}
for pc in PIECES:
    bad = pc.unify()
    if bad:
        print("  OPEN/FLAT ISLANDS", pc.name, bad[:6], len(bad))
    PARTS[pc.name] = pc.objects(kit, MATS)
total = 0
for pc in PIECES:
    parts = PARTS[pc.name]
    t = sum(x[4] for x in parts)
    total += t
    print("  ", pc.name, t, "tris", len(parts), "meshes", [x[0] for x in parts])
print("TOTAL TRIS", total, "PIECES", len(PIECES))

if "--render" in ARGS:
    out = os.path.join(HERE, "out", "weapons")
    os.makedirs(out, exist_ok=True)
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    scene.view_settings.view_transform = "AgX"
    scene.render.film_transparent = True
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.32, 0.34, 0.38, 1)
    bg.inputs["Strength"].default_value = 0.9
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.4
    sun.rotation_euler = (0.9, 0.15, -0.6)
    scene.collection.objects.link(sun)
    rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "SUN"))
    rim.data.energy = 2.0
    rim.data.color = (0.8, 0.9, 1.0)
    rim.rotation_euler = (1.3, 0, 2.6)
    scene.collection.objects.link(rim)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 70
    only = ARGS[ARGS.index("--only") + 1].split(",") if "--only" in ARGS else list(PARTS)
    view = ARGS[ARGS.index("--view") + 1] if "--view" in ARGS else "front"
    for pal in ARGS[ARGS.index("--render") + 1].split(","):
        for k, rgb in PALETTES[pal].items():
            b = next(nn for nn in MATS[k].node_tree.nodes if nn.type == "BSDF_PRINCIPLED")
            col = [(c / 255) ** 2.2 for c in rgb] + [1]
            b.inputs["Base Color"].default_value = col
            if k in GLOWS:
                b.inputs["Emission Color"].default_value = col
        for n in only:
            for nn, parts in PARTS.items():
                for mat, ob, *_ in parts:
                    ob.hide_render = nn != n
            parts = PARTS[n]
            lo = Vector(tuple(min(c[i] - s[i] / 2 for _, _, c, s, _ in parts) for i in range(3)))
            hi = Vector(tuple(max(c[i] + s[i] / 2 for _, _, c, s, _ in parts) for i in range(3)))
            mid = (lo + hi) / 2
            size = hi - lo
            tall = size.z >= max(size.x, size.y) * 1.3
            scene.render.resolution_x, scene.render.resolution_y = (360, 640) if tall else (520, 520)
            d = Vector((0.42, -1.0, 0.3)) if view == "front" else Vector((1.0, -0.25, 0.35))
            span = max(size.z, max(size.x, size.y) * (0.6 if tall else 1.0))
            pos = mid + d.normalized() * span * 2.25
            cam.location = pos
            cam.rotation_euler = (mid - pos).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = os.path.join(out, f"{pal}_{n}.png")
            bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    for parts in PARTS.values():
        for mat, ob, *_ in parts:
            ob.location = (0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT")
    for o in kit.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(kit.objects))
    path = os.path.join(HERE, "out", "WeaponKit.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    print("FBX MB", os.path.getsize(path) / 1e6)

    def rb(v):
        return (-v[0], v[2], v[1])

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") if abs(a) > 0.0004 else "0" for a in v)

    out = ["-- generated by art/weapon_kit.py: per piece, meshes { material, centre x y z, size x y z } in studs,",
           "-- lo/hi the bounds, slots { kind, pos, axis, normal, depth } where display code mounts weapons", "return {"]
    for pc in PIECES:
        parts = PARTS[pc.name]
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))}, {fmt((s.x, s.z, s.y))} }}' for m, o, c, s, t in parts)
        lo = Vector(tuple(min(c[i] - s[i] / 2 for _, _, c, s, _ in parts) for i in range(3)))
        hi = Vector(tuple(max(c[i] + s[i] / 2 for _, _, c, s, _ in parts) for i in range(3)))
        a, b = rb(lo), rb(hi)
        rlo = (min(a[0], b[0]), min(a[1], b[1]), min(a[2], b[2]))
        rhi = (max(a[0], b[0]), max(a[1], b[1]), max(a[2], b[2]))
        sl = ", ".join(f'{{ "{s["kind"]}", {fmt(rb(s["pos"]))}, {fmt(rb(s["axis"]))}, {fmt(rb(s["normal"]))}, {s.get("depth", 0)} }}' for s in pc.slots)
        out.append(f'\t{pc.name} = {{ kind = "{pc.kind}", lo = {{ {fmt(rlo)} }}, hi = {{ {fmt(rhi)} }},')
        out.append(f"\t\tmeshes = {{ {ms} }},")
        out.append(f"\t\tslots = {{ {sl} }} }},")
    out.append("}")
    open(os.path.join(HERE, "..", "src", "server", "Map", "WeaponKitData.luau"), "w").write("\n".join(out) + "\n")
    print("EXPORTED")
