"""NPC outfit kit: hoods, cowls, hats, helms, hair, beards, ears, layered tops, harness, chains, armour, aprons,
robes, cloaks, scarves, belts, tattered skirts, bracers, gauntlets, boots and hand props for the interactable NPCs.
Fitted to Roblox's blocky R15 body (feet at z 0, facing -y, character's left on +x). Every mesh is one material
on one body part (Piece__Mat__Part), coloured in game per character from art/npc_cast.json, so one upload dresses
every homeland. Weapons come from the weapon kit (art/out/WeaponKit.fbx) and are only previewed here.
blender -b --factory-startup --python art/npc_kit.py -- [--render all|hilda,kaida] [--sheet] [--export]
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAU = math.tau

# blocky R15 rest pose measured in Studio (HumanoidDescription defaults), Roblox space: centre and size
REST_R = {
    "Head": ((0, 4.867, 0), (1.159, 1.182, 1.161)),
    "UpperTorso": ((0, 3.442, 0), (1.943, 1.698, 1.004)),
    "LowerTorso": ((0, 2.393, 0), (1.991, 0.401, 1.004)),
    "LeftUpperArm": ((-1.472, 3.621, 0), (1.001, 1.242, 1.002)),
    "LeftLowerArm": ((-1.472, 2.991, 0), (1.001, 1.118, 1.002)),
    "LeftHand": ((-1.472, 2.327, 0), (0.984, 0.316, 1.028)),
    "RightUpperArm": ((1.472, 3.621, 0), (1.001, 1.242, 1.002)),
    "RightLowerArm": ((1.472, 2.991, 0), (1.001, 1.118, 1.002)),
    "RightHand": ((1.472, 2.327, 0), (0.984, 0.316, 1.028)),
    "LeftUpperLeg": ((-0.498, 1.721, 0), (0.993, 1.363, 0.973)),
    "LeftLowerLeg": ((-0.498, 0.858, 0), (0.993, 1.301, 0.973)),
    "LeftFoot": ((-0.498, 0.156, 0), (1.009, 0.312, 1.001)),
    "RightUpperLeg": ((0.498, 1.721, 0), (0.993, 1.363, 0.973)),
    "RightLowerLeg": ((0.498, 0.858, 0), (0.993, 1.301, 0.973)),
    "RightFoot": ((0.498, 0.156, 0), (1.009, 0.312, 1.001)),
}


def r2b(v):
    return Vector((-v[0], v[2], v[1]))


def rb(v):
    return (-v[0], v[2], v[1])


# Blender-space centre and half size of each body part
BODY = {k: (r2b(c), Vector((s[0], s[2], s[1])) / 2) for k, (c, s) in REST_R.items()}
SIDES = {"L": 1, "R": -1}

MATS = ("C1", "C2", "C3", "Leather", "Metal", "Trim", "Wrap", "Hair", "Fur", "Skin", "Wood", "Paper", "Glow", "Ink", "Eye", "Horn", "Coral", "Blush")
PREVIEW = {"C1": (200, 200, 204), "C2": (120, 120, 126), "C3": (60, 60, 66), "Leather": (52, 44, 40), "Metal": (110, 110, 116),
           "Trim": (210, 210, 214), "Wrap": (226, 222, 214), "Hair": (236, 236, 236), "Fur": (180, 176, 170),
           "Skin": (230, 200, 170), "Wood": (87, 72, 58), "Paper": (236, 228, 212), "Glow": (150, 206, 255), "Ink": (28, 24, 28), "Eye": (60, 70, 90),
           "Horn": (58, 44, 40), "Coral": (96, 150, 226), "Blush": (236, 150, 140)}
SHINY = {"Metal": 0.3, "Trim": 0.25}


def V(*a):
    return Vector(a if len(a) == 3 else a[0])


def rotx(a):
    return Matrix.Rotation(a, 4, "X")


def roty(a):
    return Matrix.Rotation(a, 4, "Y")


def rotz(a):
    return Matrix.Rotation(a, 4, "Z")


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def rbox(t, hx, hy, n=5.0):
    c, s = math.cos(t), math.sin(t)
    return (hx * math.copysign(abs(c) ** (2 / n), c), hy * math.copysign(abs(s) ** (2 / n), s))


def hsh(*a):
    h = 2166136261
    for v in a:
        h = ((h ^ (int(v * 1000) & 0xffffffff)) * 16777619) & 0xffffffff
    return h / 4294967296


class Piece:
    def __init__(self, name, hand=None):
        self.name = name
        self.bms = {}
        self.on = "UpperTorso"

    def key(self, mat, part=None):
        k = (mat, part or self.on)
        if k not in self.bms:
            self.bms[k] = bmesh.new()
        return self.bms[k]

    def add(self, mat, verts, faces, part=None):
        bm = self.key(mat, part)
        vs = [bm.verts.new(v) for v in verts]
        for f in faces:
            try:
                bm.faces.new([vs[j] for j in f])
            except ValueError:
                pass

    def merge(self, mat, tmp, M=None, part=None):
        M = M or Matrix.Identity(4)
        tmp.verts.index_update()
        self.add(mat, [M @ v.co for v in tmp.verts], [[v.index for v in f.verts] for f in tmp.faces], part)
        tmp.free()

    def box(self, mat, size, c=(0, 0, 0), R=None, bevel=0.0, part=None):
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bevel > 0:
            bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=min(bevel, min(size) * 0.45), offset_type="OFFSET",
                            segments=1, profile=0.5, affect="EDGES", clamp_overlap=True)
        M = Matrix.Translation(V(c)) @ (R.to_4x4() if R is not None else Matrix.Identity(4))
        self.merge(mat, tmp, M, part)

    def tube(self, mat, pts, radii, sides=6, cap=True, squash=1.0, twist=0.0, a0=None, part=None):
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
        self.add(mat, verts, faces, part)

    def ring(self, mat, c, axis, R, r, seg=12, sides=4, tilt=None, part=None, sx=1.0):
        axis = V(axis).normalized()
        a = (tilt or axis.orthogonal()).normalized()
        b = axis.cross(a)
        pts = [V(c) + (a * math.cos(k / seg * TAU) * R * sx + b * math.sin(k / seg * TAU) * R) for k in range(seg)]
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
        self.add(mat, verts, faces, part)

    def lathe(self, mat, prof, sides=8, M=None, phase=0.0, part=None, sx=1.0):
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
                    verts.append(M @ Vector((math.cos(t) * r * sx, math.sin(t) * r, z)))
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
        self.add(mat, verts, faces, part)

    def slab(self, mat, poly, thick, M=None, bevel=0.0, part=None):
        """an outline [(x, z)] in the xz plane, thickness along y"""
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
        self.merge(mat, tmp, M, part)

    def sheet(self, mat, P, nu, nv, thick, closed=False, keep=None, part=None):
        """a cloth or plate surface P(u, v) with u, v in 0..1, given thickness; keep(u, v) drops faces"""
        tmp = bmesh.new()
        cols = nu if closed else nu + 1
        grid = []
        for j in range(nv + 1):
            row = []
            for i in range(cols):
                row.append(tmp.verts.new(P(i / nu, j / nv)))
            grid.append(row)
        for j in range(nv):
            for i in range(nu):
                i2 = (i + 1) % cols if closed else i + 1
                if keep and not keep((i + 0.5) / nu, (j + 0.5) / nv):
                    continue
                try:
                    tmp.faces.new([grid[j][i], grid[j][i2], grid[j + 1][i2], grid[j + 1][i]])
                except ValueError:
                    pass
        loose = [v for v in tmp.verts if not v.link_faces]
        bmesh.ops.delete(tmp, geom=loose, context="VERTS")
        bmesh.ops.remove_doubles(tmp, verts=list(tmp.verts), dist=1e-5)
        bmesh.ops.recalc_face_normals(tmp, faces=list(tmp.faces))
        bmesh.ops.solidify(tmp, geom=list(tmp.faces), thickness=thick)
        self.merge(mat, tmp, None, part)

    def band(self, mat, c, hx, hy, z0, z1, thick=0.05, sides=16, n=6.0, flare=0.0, part=None, wob=0.0, seed=0):
        """a closed band hugging a box-shaped body part (belts, cuffs, boot shafts); z0, z1 absolute"""
        c = Vector((c[0], c[1], 0))

        def P(u, v):
            t = u * TAU
            k = 1 + flare * v + wob * math.sin(t * 5 + seed) * (0.5 + v)
            x, y = rbox(t, hx * k, hy * k, n)
            return c + Vector((x, y, z1 + (z0 - z1) * v))
        self.sheet(mat, P, sides, 1, thick, closed=True, part=part)

    def stud(self, mat, c, normal, r=0.05, h=0.04, part=None):
        nrm = V(normal).normalized()
        q = nrm.to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.lathe(mat, [(r, 0), (r * 0.8, h * 0.7), (0, h)], 5, Matrix.Translation(V(c)) @ q, part=part)

    def unify(self):
        tmp = bmesh.new()
        lay = tmp.faces.layers.int.new("m")
        names = list(self.bms)
        for mi, k in enumerate(names):
            src = self.bms[k]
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
        self.bms = {}
        for mi, k in enumerate(names):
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
                try:
                    out.faces.new(vs)
                except ValueError:
                    pass
            if out.faces:
                self.bms[k] = out
        tmp.free()

    def objects(self, coll, mats):
        out = []
        for (mat, part), bm in self.bms.items():
            me = bpy.data.meshes.new(f"{self.name}__{mat}__{part}")
            bm.to_mesh(me)
            me.materials.append(mats[mat])
            tris = sum(len(p.vertices) - 2 for p in me.polygons)
            ob = bpy.data.objects.new(me.name, me)
            coll.objects.link(ob)
            vs = [v.co for v in me.vertices]
            lo = Vector(tuple(min(v[i] for v in vs) for i in range(3)))
            hi = Vector(tuple(max(v[i] for v in vs) for i in range(3)))
            out.append((mat, part, ob, (lo + hi) / 2, hi - lo, tris))
        return out


def B(part):
    return BODY[part]


# ======================================================================== head
HC, HH = B("Head")  # head centre (0,0,4.867), half size ~0.58


def hood_shape(p, mat, peak=0.0, drape=0.55, open_w=0.95, lining=None, folds=0.03, deep=0.0):
    """a cloth hood over the head that drapes onto the shoulders; open at the face"""
    p.on = "Head"
    c = HC + Vector((0, 0.06 + deep, 0.06))

    def P(u, v):
        a = (u - 0.5) * TAU  # 0 = front (-y)
        phi = 0.08 + v * 2.45
        r = 0.74 + 0.05 * math.sin(a * 3 + v * 4) * folds / 0.03
        r += max(0, phi - 1.7) * drape
        x = math.sin(phi) * math.sin(a) * r * 1.02
        y = -math.sin(phi) * math.cos(a) * r * 1.02
        z = math.cos(phi) * r * 0.98
        if peak:
            z += peak * max(0, math.cos(phi)) ** 3 * (0.6 + 0.4 * math.cos(a))
            y += peak * 0.6 * max(0, math.cos(phi)) ** 4
        return c + Vector((x, y, z))

    def keep(u, v):
        a = abs((u - 0.5) * TAU)
        phi = 0.08 + v * 2.45
        if phi > 0.55 and phi < 2.15 and a < open_w * (0.6 + 0.4 * math.sin(min(phi, 2.0) * 1.5)):
            return False
        return True
    p.sheet(mat, P, 28, 12, 0.05, closed=True, keep=keep)
    if lining:
        def Pl(u, v):
            a = (u - 0.5) * TAU
            phi = 0.6 + v * 1.4
            r = 0.69
            return c + Vector((math.sin(phi) * math.sin(a) * r, -math.sin(phi) * math.cos(a) * r, math.cos(phi) * r * 0.98))

        def kl(u, v):
            a = abs((u - 0.5) * TAU)
            return a > open_w * 0.75 and a < open_w * 1.6
        p.sheet(lining, Pl, 28, 4, 0.02, closed=True, keep=kl)


def h_hoodscarf():
    """ref 1: a soft hood with a long scarf wound at the neck, one tail down the chest, one down the back"""
    p = Piece("HoodScarf")
    hood_shape(p, "C1", drape=0.35, open_w=0.9, lining="C2")
    p.on = "UpperTorso"
    # scarf wound twice round the neck
    for k, (z, r) in enumerate(((4.36, 0.62), (4.22, 0.7))):
        pts = []
        for i in range(13):
            t = i / 12 * TAU
            pts.append(Vector((math.sin(t) * r * 1.05, -math.cos(t) * r * 0.75, z + 0.05 * math.sin(t * 2 + k))))
        p.tube("C1", pts, [0.16 + 0.03 * math.sin(i * 1.7) for i in range(13)], 6, cap=True)
    # long tail over the right shoulder down the chest, and one down the back
    tail = [(-0.35, -0.52, 4.25), (-0.55, -0.6, 3.8), (-0.62, -0.62, 3.2), (-0.58, -0.64, 2.6), (-0.66, -0.68, 2.0), (-0.72, -0.62, 1.55)]
    p.tube("C1", tail, [0.2, 0.24, 0.26, 0.27, 0.27, 0.25], 6, squash=0.22, a0=(0, 1, 0))
    for i in range(5):
        x = -0.72 + (i - 2) * 0.09
        p.tube("C1", [(x, -0.64, 1.6), (x - 0.02, -0.66, 1.3 - 0.06 * (i % 2))], [0.035, 0.02], 4)
    back = [(0.3, 0.45, 4.3), (0.5, 0.62, 3.8), (0.6, 0.7, 3.0), (0.66, 0.72, 2.3)]
    p.tube("C1", back, [0.22, 0.26, 0.27, 0.24], 6, squash=0.2, a0=(0, 1, 0))
    return p


def h_cowl():
    """ref 2: a deep pointed cowl, a mask wrap over the mouth and scarf ends flowing to one side"""
    p = Piece("Cowl")
    hood_shape(p, "C1", peak=0.35, drape=0.45, open_w=0.8, lining="C3", deep=0.04)
    p.on = "Head"
    # mask: wraps the lower face
    p.band("C2", HC + Vector((0, 0.02, 0)), 0.64, 0.64, HC.z - 0.5, HC.z - 0.08, thick=0.05, n=4.0, flare=0.1, wob=0.03, seed=2)
    p.on = "UpperTorso"
    for i, (dx, dz, ln) in enumerate(((0, 0, 1.0), (0.1, -0.15, 0.8), (-0.05, 0.12, 0.6))):
        pts = [(0.45, 0.35, 4.3 + dz), (0.9 + dx, 0.55, 4.25 + dz), (1.4 + dx, 0.75, 4.0 + dz), (1.75 + dx * 2, 0.85, 3.7 + dz)]
        pts = [Vector(q).lerp(Vector(pts[0]), 1 - ln) if j else Vector(q) for j, q in enumerate(pts)]
        p.tube("C1" if i != 1 else "C3", pts, [0.16, 0.17, 0.15, 0.1], 6, squash=0.2, a0=(0, 0, 1))
    return p


def h_magehat():
    p = Piece("MageHat")
    p.on = "Head"
    z0 = HC.z + 0.42
    p.lathe("C1", [(0, z0 - 0.02), (1.25, z0 - 0.05), (1.32, z0), (1.2, z0 + 0.04), (0.66, z0 + 0.06), (0, z0 + 0.06)], 20)
    pts, rr = [], []
    for i in range(9):
        t = i / 8
        pts.append(Vector((0.0, 0.25 * t ** 2 + 0.35 * t ** 4, z0 + 0.04 + t * 1.6)))
        rr.append(0.6 * (1 - t) ** 1.1 + 0.03)
    p.tube("C1", pts, rr, 10, cap=True)
    p.band("C3", Vector((0, 0.01, 0)), 0.64, 0.64, z0 + 0.06, z0 + 0.3, thick=0.04, sides=16, n=2.0)
    p.box("Trim", (0.3, 0.06, 0.24), (0, -0.66, z0 + 0.18), bevel=0.03)
    p.box("Glow", (0.12, 0.04, 0.12), (0, -0.7, z0 + 0.18), R=Matrix.Rotation(math.pi / 4, 3, "Y"))
    p.ring("Trim", (0, 0, z0 + 0.02), (0, 0, 1), 1.27, 0.03, seg=20, sides=4)
    return p


def h_helm():
    p = Piece("Helm")
    p.on = "Head"
    c = HC + Vector((0, 0, 0.05))

    def P(u, v):
        a = (u - 0.5) * TAU
        phi = 0.05 + v * 1.95
        r = 0.72
        return c + Vector((math.sin(phi) * math.sin(a) * r, -math.sin(phi) * math.cos(a) * r * 1.04, math.cos(phi) * r))

    def keep(u, v):
        a = abs((u - 0.5) * TAU)
        phi = 0.05 + v * 1.95
        return not (phi > 1.05 and a < 0.62) and not (phi > 0.9 and phi < 1.15 and a < 0.75)
    p.sheet("Metal", P, 20, 8, 0.06, closed=True, keep=keep)
    p.ring("Trim", c + Vector((0, 0, 0.27)), (0, 0, 1), 0.7, 0.05, seg=16, sides=4)
    p.box("Trim", (0.1, 0.12, 0.55), (0, -0.74, c.z - 0.05), bevel=0.02)
    # crest ridge and plume
    p.slab("Trim", [(-0.02, 0.0), (0.02, 0.0), (0.02, 0.7), (-0.02, 0.7)], 0.1, M=T(0, 0, c.z + 0.6) @ rotz(math.pi / 2) @ rotx(math.pi / 2) @ T(0, 0, -0.35))
    pts = [(0, -0.55, c.z + 0.72), (0, -0.2, c.z + 0.98), (0, 0.3, c.z + 1.0), (0, 0.75, c.z + 0.7), (0, 1.0, c.z + 0.15)]
    p.tube("C3", pts, [0.08, 0.17, 0.2, 0.17, 0.08], 6, squash=0.45, a0=(1, 0, 0))
    for s in (-1, 1):
        p.box("Metal", (0.08, 0.36, 0.55), (s * 0.7, -0.22, c.z - 0.42), R=Matrix.Rotation(-s * 0.12, 3, "Y"), bevel=0.03)
        for k in range(3):
            p.stud("Trim", (s * 0.75, -0.45 + k * 0.2, c.z + 0.27), (s, 0, 0), 0.04, 0.03)
    return p


def h_circlet():
    p = Piece("Circlet")
    p.on = "Head"
    z = HC.z + 0.32
    p.ring("Trim", (0, 0, z), (0, 0, 1), 0.66, 0.035, seg=20, sides=4, sx=0.98)
    p.slab("Trim", [(-0.12, 0), (0, -0.06), (0.12, 0), (0.06, 0.28), (0, 0.42), (-0.06, 0.28)], 0.05, M=T(0, -0.67, z - 0.02))
    # crescent horns at the front
    for s in (-1, 1):
        pts = [(s * 0.1, -0.66, z + 0.05), (s * 0.26, -0.63, z + 0.25), (s * 0.24, -0.6, z + 0.48)]
        p.tube("Trim", pts, [0.05, 0.035, 0.01], 4)
    p.lathe("Glow", [(0, -0.09), (0.07, 0), (0, 0.09)], 4, T(0, -0.71, z + 0.12) @ rotx(math.pi / 2))
    return p


def h_bakercap():
    p = Piece("BakerCap")
    p.on = "Head"
    z = HC.z + 0.3
    pr = [(0.64, z - 0.05), (0.66, z + 0.15), (0.8, z + 0.35), (0.82, z + 0.55), (0.6, z + 0.72), (0.3, z + 0.78), (0, z + 0.79)]
    p.lathe("Wrap", pr, 14)
    p.band("C3", Vector((0, 0, 0)), 0.67, 0.67, z - 0.08, z + 0.12, thick=0.04, n=2.0)
    return p


def h_strawhat():
    p = Piece("StrawHat")
    p.on = "Head"
    z = HC.z + 0.35
    pr = [(1.35, z - 0.18), (1.1, z - 0.06), (0.75, z + 0.1), (0.45, z + 0.32), (0.12, z + 0.52), (0, z + 0.56)]
    p.lathe("Wrap", pr, 18)
    for k in range(4):
        p.ring("Wood", (0, 0, z - 0.14 + k * 0.17), (0, 0, 1), 1.22 - k * 0.24, 0.02, seg=18, sides=3)
    p.band("C3", Vector((0, 0, 0)), 0.7, 0.7, z - 0.02, z + 0.1, thick=0.03, n=2.0)
    return p


def h_headwrap():
    """a wound cloth wrap with a knot and two tails at the back, for smiths and cooks"""
    p = Piece("Headwrap")
    p.on = "Head"
    c = HC + Vector((0, 0.02, 0.12))

    def P(u, v):
        a = u * TAU
        phi = 0.15 + v * 1.25
        r = 0.66 + 0.025 * math.sin(a * 6 + v * 9)
        return c + Vector((math.sin(phi) * math.sin(a) * r, -math.sin(phi) * math.cos(a) * r, math.cos(phi) * r * 0.9))
    p.sheet("C3", P, 20, 5, 0.04, closed=True)
    p.lathe("C3", [(0, -0.12), (0.16, -0.06), (0.17, 0.06), (0, 0.12)], 6, T(0.0, 0.66, c.z + 0.05) @ rotx(math.pi / 2))
    for s in (-1, 1):
        p.tube("C3", [(s * 0.05, 0.7, c.z + 0.02), (s * 0.18, 0.82, c.z - 0.35), (s * 0.26, 0.86, c.z - 0.75)], [0.11, 0.12, 0.09], 5, squash=0.25, a0=(0, 1, 0))
    return p


def h_goggles():
    p = Piece("Goggles")
    p.on = "Head"
    z = HC.z + 0.38
    p.band("Leather", Vector((0, 0, 0)), 0.62, 0.62, z - 0.06, z + 0.06, thick=0.03, n=4.0)
    for s in (-1, 1):
        M = T(s * 0.24, -0.62, z + 0.02) @ rotx(math.pi / 2)
        p.lathe("Trim", [(0.13, -0.08), (0.17, -0.05), (0.17, 0.08), (0.13, 0.1), (0, 0.1)], 8, M)
        p.lathe("Glow", [(0, 0.09), (0.12, 0.1), (0, 0.13)], 8, M)
    p.box("Trim", (0.16, 0.05, 0.05), (0, -0.66, z + 0.02))
    return p


# ---------------------------------------------------------------- hair
def strands(p, mat, roots, length, droop, r0, sides=4, curl=0.0, seed=1):
    for i, (pos, out) in enumerate(roots):
        pos, out = V(pos), V(out).normalized()
        ln = length * (0.75 + 0.5 * hsh(seed, i))
        pts, rr = [pos], [r0]
        d = out
        cur = pos
        for k in range(1, 4):
            d = (d + Vector((0, 0, -droop))).normalized()
            if curl:
                d = (d + Vector((math.sin(i + k) * curl, math.cos(i * 2 + k) * curl, 0))).normalized()
            cur = cur + d * ln / 3
            pts.append(cur.copy())
            rr.append(r0 * (1 - k / 3.4))
        p.tube(mat, pts, rr, sides, squash=0.55)


def hair_cap(p, mat, c=None, r=0.66, back=0.0):
    c = c or HC + Vector((0, 0.04, 0.1))

    def P(u, v):
        a = (u - 0.5) * TAU
        phi = 0.02 + v * 1.6
        rr = r + 0.04 * math.sin(a * 7 + v * 5)
        y = -math.sin(phi) * math.cos(a) * rr
        if abs(a) > 1.2:
            phi2 = phi + back * v
            return c + Vector((math.sin(phi2) * math.sin(a) * rr, -math.sin(phi2) * math.cos(a) * rr, math.cos(phi2) * rr))
        return c + Vector((math.sin(phi) * math.sin(a) * rr, y, math.cos(phi) * rr * 0.95))

    def keep(u, v):
        a = abs((u - 0.5) * TAU)
        return not (a < 0.75 and v > 0.45)
    p.sheet(mat, P, 20, 6, 0.06, closed=True, keep=keep)


def r_messy():
    """ref 1: chunky messy fringe over the eyes"""
    p = Piece("HairMessy")
    p.on = "Head"
    hair_cap(p, "Hair", back=0.5)
    roots = []
    for i in range(9):
        x = -0.5 + i * 0.125
        roots.append(((x, -0.5, HC.z + 0.5 - abs(x) * 0.2), (x * 0.4, -1.0, -0.2)))
    strands(p, "Hair", roots, 0.6, 0.55, 0.12, seed=3)
    side = []
    for s in (-1, 1):
        for k in range(3):
            side.append(((s * 0.62, -0.2 + k * 0.25, HC.z + 0.35), (s * 0.6, 0.1, -0.5)))
    strands(p, "Hair", side, 0.55, 0.7, 0.12, seed=4)
    back = [((x, 0.62, HC.z + 0.2), (x * 0.3, 0.5, -0.6)) for x in (-0.4, -0.15, 0.1, 0.35)]
    strands(p, "Hair", back, 0.6, 0.8, 0.14, seed=5)
    return p


def r_long():
    p = Piece("HairLong")
    p.on = "Head"
    hair_cap(p, "Hair", back=0.4)
    roots = [((x, 0.55 - abs(x) * 0.3, HC.z + 0.3), (x * 0.3, 0.6, -0.2)) for x in (-0.55, -0.35, -0.12, 0.12, 0.35, 0.55)]
    for i, (pos, out) in enumerate(roots):
        pos = V(pos)
        pts = [pos, pos + Vector((0, 0.12, -0.5)), pos + Vector((pos.x * 0.15, 0.22, -1.3)), pos + Vector((pos.x * 0.25, 0.24, -2.1))]
        p.tube("Hair", pts, [0.16, 0.18, 0.16, 0.05], 5, squash=0.5)
    for s in (-1, 1):
        pts = [(s * 0.6, -0.25, HC.z + 0.3), (s * 0.66, -0.3, HC.z - 0.4), (s * 0.66, -0.32, HC.z - 1.3)]
        p.tube("Hair", pts, [0.15, 0.15, 0.04], 5, squash=0.5)
    fr = [((x, -0.6, HC.z + 0.5), (x * 0.3, -1, -0.1)) for x in (-0.3, -0.1, 0.12, 0.32)]
    strands(p, "Hair", fr, 0.35, 0.9, 0.11, seed=7)
    return p


def r_bun():
    p = Piece("HairBun")
    p.on = "Head"
    hair_cap(p, "Hair", back=0.15)
    c = HC + Vector((0, 0.5, 0.45))
    p.lathe("Hair", [(0, -0.3), (0.26, -0.22), (0.32, 0), (0.26, 0.2), (0, 0.27)], 8, T(*c) @ rotx(-0.9))
    p.ring("Trim", c + Vector((0, 0.05, -0.05)), (0, 0.6, 0.8), 0.3, 0.035, seg=10, sides=3)
    for s in (-1, 1):
        p.tube("Trim", [c + Vector((s * 0.35, -0.05, 0.25)), c + Vector((-s * 0.35, 0.05, -0.25))], [0.025, 0.025], 4)
    fr = [((x, -0.6, HC.z + 0.45), (x * 0.4, -1, -0.2)) for x in (-0.45, -0.25, 0.3, 0.48)]
    strands(p, "Hair", fr, 0.4, 1.0, 0.1, seed=9)
    return p


def r_ponytail():
    p = Piece("HairPonytail")
    p.on = "Head"
    hair_cap(p, "Hair", back=0.2)
    base = HC + Vector((0, 0.66, 0.3))
    pts = [base, base + Vector((0, 0.3, -0.1)), base + Vector((0, 0.45, -0.6)), base + Vector((0, 0.4, -1.2)), base + Vector((0, 0.3, -1.7))]
    p.tube("Hair", pts, [0.2, 0.24, 0.22, 0.16, 0.04], 6)
    p.ring("C3", base + Vector((0, 0.12, -0.02)), (0, 1, -0.2), 0.2, 0.05, seg=8, sides=4)
    fr = [((x, -0.6, HC.z + 0.48), (x * 0.5, -1, -0.1)) for x in (-0.4, -0.2, 0.0, 0.2, 0.4)]
    strands(p, "Hair", fr, 0.4, 0.8, 0.11, seed=11)
    return p


def r_spiky():
    p = Piece("HairSpiky")
    p.on = "Head"
    hair_cap(p, "Hair", back=0.1, r=0.64)
    roots = []
    for i in range(14):
        a = i / 14 * TAU
        roots.append(((math.sin(a) * 0.45, -math.cos(a) * 0.45 + 0.08, HC.z + 0.55), (math.sin(a) * 0.7, -math.cos(a) * 0.5 + 0.2, 0.9)))
    for i, (pos, out) in enumerate(roots):
        pos, out = V(pos), V(out).normalized()
        p.lathe("Hair", [(0.15, 0), (0.1, 0.25), (0, 0.55 + 0.2 * hsh(i, 2))], 4, T(*pos) @ out.to_track_quat("Z", "Y").to_matrix().to_4x4())
    return p


def r_braids():
    p = Piece("HairBraids")
    p.on = "Head"
    hair_cap(p, "Hair", back=0.25)
    for s in (-1, 1):
        cur = HC + Vector((s * 0.55, 0.15, -0.1))
        for k in range(7):
            p.lathe("Hair", [(0, -0.13), (0.14, -0.05), (0.13, 0.07), (0, 0.13)], 6, T(cur.x, cur.y, cur.z) @ rotx(0.3))
            cur = cur + Vector((s * 0.03, -0.05, -0.22))
        p.ring("Trim", cur + Vector((0, 0.05, 0.12)), (0, 0, 1), 0.1, 0.04, seg=8, sides=3)
    fr = [((x, -0.6, HC.z + 0.48), (x * 0.4, -1, -0.15)) for x in (-0.35, -0.12, 0.12, 0.35)]
    strands(p, "Hair", fr, 0.35, 0.85, 0.1, seed=13)
    return p


def b_braided():
    p = Piece("BeardBraided")
    p.on = "Head"
    z = HC.z - 0.25
    p.sheet("Hair", lambda u, v: Vector(((u - 0.5) * 1.2 * (1 - v * 0.3), -0.6 - 0.12 * math.sin(u * math.pi) - v * 0.06, z + 0.1 - v * 0.5)), 8, 3, 0.18)
    for s in (-1, 0, 1):
        cur = Vector((s * 0.25, -0.72, z - 0.4))
        for k in range(5):
            p.lathe("Hair", [(0, -0.12), (0.13 - k * 0.01, -0.04), (0.12 - k * 0.01, 0.06), (0, 0.12)], 6, T(*cur))
            cur = cur + Vector((s * 0.02, -0.03 - 0.02 * k, -0.2))
        p.ring("Trim", cur + Vector((0, 0, 0.12)), (0, 0, 1), 0.09, 0.04, seg=8, sides=3)
    # moustache
    for s in (-1, 1):
        p.tube("Hair", [(0, -0.64, z + 0.32), (s * 0.25, -0.68, z + 0.27), (s * 0.4, -0.64, z + 0.12)], [0.09, 0.08, 0.04], 5)
    return p


def b_short():
    p = Piece("BeardShort")
    p.on = "Head"
    z = HC.z - 0.25

    def P(u, v):
        a = (u - 0.5) * 2.6
        r = 0.62 + 0.03 * math.sin(u * 30)
        return Vector((math.sin(a) * r, -math.cos(a) * r * 1.02, z + 0.32 - v * 0.62 - 0.12 * math.cos(a) * v))
    p.sheet("Hair", P, 12, 3, 0.1)
    for s in (-1, 1):
        p.tube("Hair", [(0, -0.64, z + 0.32), (s * 0.24, -0.66, z + 0.28), (s * 0.33, -0.64, z + 0.18)], [0.07, 0.06, 0.03], 5)
    return p


def e_elf():
    p = Piece("EarsElf")
    p.on = "Head"
    for s in (-1, 1):
        base = HC + Vector((s * 0.56, 0.05, 0.02))
        p.slab("Skin", [(0, -0.2), (0.08, 0.18), (0.75, 0.62), (0.2, -0.05), (0.1, -0.25)], 0.08,
               M=T(*base) @ rotz(math.pi / 2 if s > 0 else -math.pi / 2) @ rotz(-math.pi / 2 if s > 0 else math.pi / 2) @ Matrix.Scale(s, 4, Vector((1, 0, 0))) @ roty(-0.15))
    return p


def e_cat():
    p = Piece("EarsCat")
    p.on = "Head"
    for s in (-1, 1):
        base = HC + Vector((s * 0.32, 0.05, 0.55))
        M = T(*base) @ roty(s * 0.25)
        p.slab("Hair", [(-0.22, 0), (0.22, 0), (0.04, 0.5)], 0.12, M=M)
        p.slab("Skin", [(-0.13, 0.04), (0.13, 0.04), (0.03, 0.34)], 0.04, M=M @ T(0, -0.07, 0))
    return p


# ======================================================================== torso
UC, UH = B("UpperTorso")  # z 2.59..4.29, half (0.97, 0.5, 0.85)
LC, LH = B("LowerTorso")  # z 2.19..2.59


def torso_shell(p, mat, z0, z1, gap=0.0, grow=0.06, n=6.0, thick=0.05, front_open=0.0, flare=0.0, nv=3, keep=None, sides=24, wob=0.0):
    def P(u, v):
        t = u * TAU - math.pi / 2  # u 0 = front centre
        z = z1 + (z0 - z1) * v
        k = 1 + flare * max(0, (UC.z - 0.85 - z)) + wob * math.sin(u * 37) * v
        x, y = rbox(t, (UH.x + grow) * k, (UH.y + grow) * k, n)
        return Vector((x, y, z))

    def kp(u, v):
        if front_open and (u < front_open or u > 1 - front_open):
            return False
        return keep(u, v) if keep else True
    p.sheet(mat, P, sides, nv, thick, closed=True, keep=kp)


def t_vest():
    """a layered open coat: high collar, lapels, coat tails over the hips, buttons"""
    p = Piece("Vest")
    p.on = "UpperTorso"
    torso_shell(p, "C2", UC.z - 0.85, UC.z + 0.85, grow=0.06, front_open=0.06)
    # collar
    p.sheet("C2", lambda u, v: Vector((math.sin((u - 0.5) * 4.0) * (0.55 + 0.1 * v), math.cos((u - 0.5) * 4.0) * (0.4 + 0.08 * v) + 0.05, UC.z + 0.82 + v * 0.3)), 10, 1, 0.05)
    for s in (-1, 1):
        p.slab("C3", [(0, 0), (0.16, 0), (0.34, 0.95), (0.1, 1.5), (0, 1.5)], 0.04, M=T(s * 0.08, -UH.y - 0.1, UC.z - 0.7) @ Matrix.Scale(s, 4, Vector((1, 0, 0))))
        for k in range(3):
            p.stud("Trim", (s * 0.22, -UH.y - 0.12, UC.z - 0.5 + k * 0.32), (0, -1, 0), 0.05, 0.04)
    p.on = "LowerTorso"
    # coat tails: four panels over the hips
    for i, (x, y, w) in enumerate(((-0.6, -0.56, 0.6), (0.6, -0.56, 0.6), (-0.55, 0.56, 0.75), (0.55, 0.56, 0.75))):
        def P(u, v, x=x, y=y, w=w):
            return Vector((x + (u - 0.5) * w * (1 + 0.2 * v), y * (1 + 0.15 * v), LC.z + 0.25 - v * 1.25))
        p.sheet("C2", P, 3, 3, 0.04)
    return p


def t_harness():
    p = Piece("Harness")
    p.on = "UpperTorso"
    y0 = -UH.y - 0.04
    for s in (-1, 1):
        pts = [(s * 0.62, y0, UC.z + 0.86), (s * 0.3, y0 - 0.01, UC.z + 0.1), (-s * 0.35, y0, UC.z - 0.55), (-s * 0.75, y0 + 0.2, UC.z - 0.8)]
        p.tube("Leather", pts, [0.09, 0.09, 0.09, 0.09], 4, squash=0.35, a0=(0, 1, 0))
        pts = [(s * 0.62, UH.y + 0.04, UC.z + 0.86), (-s * 0.35, UH.y + 0.04, UC.z - 0.4), (-s * 0.8, UH.y, UC.z - 0.8)]
        p.tube("Leather", pts, [0.09, 0.09, 0.09], 4, squash=0.35, a0=(0, 1, 0))
        p.ring("Metal", (s * 0.62, 0, UC.z + 0.88), (1, 0, 0), 0.5, 0.05, seg=10, sides=3, sx=1.0)
    p.ring("Metal", (0, y0 - 0.04, UC.z - 0.2), (0, 1, 0), 0.14, 0.04, seg=10, sides=4)
    p.band("Leather", Vector((0, 0, 0)), UH.x + 0.03, UH.y + 0.03, UC.z - 0.4, UC.z - 0.22, thick=0.04)
    for k in range(5):
        p.stud("Metal", (-0.6 + k * 0.3, -UH.y - 0.08, UC.z - 0.31), (0, -1, 0), 0.04, 0.03)
    return p


def t_chains():
    """ref 1: several chains and cords of different lengths with pendants"""
    p = Piece("Chains")
    p.on = "UpperTorso"
    y = -UH.y - 0.07
    for i, (depth, mat, pend) in enumerate(((0.35, "Metal", "ring"), (0.75, "Trim", "sword"), (1.05, "Metal", "fang"), (0.55, "Leather", "gem"))):
        pts = []
        for k in range(9):
            t = k / 8
            x = (t - 0.5) * 0.9
            z = UC.z + 0.85 - depth * math.sin(t * math.pi) ** 1.3
            pts.append(Vector((x, y - 0.02 * i - 0.08 * math.sin(t * math.pi), z)))
        p.tube(mat, pts, [0.03] * 9, 4, cap=True)
        bot = pts[4] + Vector((0, -0.03, -0.04))
        if pend == "ring":
            p.ring("Metal", bot + Vector((0, 0, -0.1)), (0, 1, 0), 0.09, 0.03, seg=8, sides=3)
        elif pend == "sword":
            p.box("Trim", (0.05, 0.04, 0.36), bot + Vector((0, 0, -0.2)))
            p.box("Trim", (0.2, 0.05, 0.04), bot + Vector((0, 0, -0.06)))
        elif pend == "fang":
            p.lathe("Glow", [(0.06, 0), (0.05, -0.1), (0, -0.28)], 4, T(*bot))
        else:
            p.lathe("Glow", [(0, -0.1), (0.08, 0), (0, 0.1)], 4, T(*(bot + Vector((0, 0, -0.08)))) @ rotx(math.pi / 2))
    return p


def t_breastplate():
    p = Piece("Breastplate")
    p.on = "UpperTorso"

    def P(u, v):
        t = u * TAU - math.pi / 2
        z = UC.z + 0.82 - v * 1.6
        bulge = 0.1 * math.cos(t) ** 2 * math.sin(v * math.pi) if math.sin(t) < 0 else 0.0
        x, y = rbox(t, UH.x + 0.1, UH.y + 0.1 + bulge, 5)
        return Vector((x, y, z))
    p.sheet("Metal", P, 24, 4, 0.07, closed=True)
    p.slab("Trim", [(-0.05, 0), (0.05, 0), (0.05, 1.4), (-0.05, 1.4)], 0.05, M=T(0, -UH.y - 0.21, UC.z - 0.75))
    for z in (UC.z - 0.82, UC.z + 0.8):
        p.band("Trim", Vector((0, 0, 0)), UH.x + 0.13, UH.y + 0.13, z - 0.05, z + 0.05, thick=0.03, n=5)
    # gorget
    p.lathe("Metal", [(0.62, UC.z + 0.8), (0.6, UC.z + 0.95), (0.5, UC.z + 1.05)], 14, sx=1.0)
    for k in range(4):
        for s in (-1, 1):
            p.stud("Trim", (s * 0.75, -UH.y - 0.16, UC.z - 0.6 + k * 0.4), (0, -1, 0), 0.04, 0.03)
    return p


def pauldron(p, s, size=1.0, mat="Metal", trim="Trim", spikes=False):
    """three overlapping domed lames over the shoulder, rivets on the top one"""
    part = ("Left" if s > 0 else "Right") + "UpperArm"
    c, h = B(part)
    p.on = part
    for k in range(3):
        r = (0.66 + k * 0.05) * size
        hh = (0.34 - k * 0.06) * size
        cen = Vector((c.x + s * (0.12 + k * 0.08) * size, 0, c.z + (0.52 - k * 0.24) * size))
        M = T(*cen) @ roty(-s * (0.35 + k * 0.18))
        prof = [(0, hh), (r * 0.62, hh * 0.78), (r, 0), (r - 0.07, -0.01), (r * 0.62 - 0.05, hh * 0.78 - 0.07), (0, hh - 0.07)]
        p.lathe(mat if k != 1 else mat, prof, 14, M, sx=1.0)
        p.lathe(trim, [(r + 0.02, -0.03), (r + 0.03, 0.02), (r - 0.04, 0.03), (r - 0.05, -0.02)], 14, M)
    top = T(c.x + s * 0.12 * size, 0, c.z + 0.52 * size) @ roty(-s * 0.35)
    for k in range(5):
        a = k / 5 * TAU
        q = top @ Vector((math.cos(a) * 0.4 * size, math.sin(a) * 0.4 * size, 0.2 * size))
        p.stud(trim, q, (top.to_3x3() @ Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 1))), 0.05, 0.04)
    if spikes:
        for k in range(3):
            q = top @ Vector(((k - 1) * 0.28 * size, 0, 0.3 * size))
            d = top.to_3x3() @ Vector((s * 0.2, 0, 1))
            p.lathe(trim, [(0.09, 0), (0, 0.42)], 4, T(*q) @ d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4())


def t_pauldrons():
    p = Piece("Pauldrons")
    pauldron(p, 1)
    pauldron(p, -1)
    return p


def t_pauldron_big():
    """one heavy pauldron on the left shoulder with spikes, the drill master's asymmetric look"""
    p = Piece("PauldronBig")
    pauldron(p, 1, 1.3, spikes=True)
    return p


def t_apron():
    p = Piece("Apron")
    p.on = "UpperTorso"
    y = -UH.y - 0.06
    p.sheet("Leather", lambda u, v: Vector(((u - 0.5) * (1.1 + 0.3 * v), y - 0.02 * math.sin(u * math.pi), UC.z + 0.6 - v * 1.45)), 4, 4, 0.06)
    for s in (-1, 1):
        p.tube("Leather", [(s * 0.5, y, UC.z + 0.55), (s * 0.45, -0.2, UC.z + 0.9), (s * 0.3, 0.2, UC.z + 0.92)], [0.05] * 3, 4)
        p.stud("Metal", (s * 0.5, y - 0.05, UC.z + 0.52), (0, -1, 0), 0.06, 0.04)
    p.box("Leather", (0.6, 0.05, 0.4), (0, y - 0.06, UC.z + 0.05), bevel=0.02)
    p.on = "LowerTorso"
    p.sheet("Leather", lambda u, v: Vector(((u - 0.5) * (1.45 + 0.25 * v), y - 0.03 * math.sin(u * math.pi) - 0.08 * v, LC.z + 0.22 - v * 1.75)), 5, 5, 0.06)
    for s in (-1, 1):
        p.box("Leather", (0.42, 0.06, 0.4), (s * 0.4, y - 0.18, LC.z - 0.5), bevel=0.02)
        for k in range(2):
            p.stud("Metal", (s * 0.4 + (k - 0.5) * 0.3, y - 0.22, LC.z - 0.33), (0, -1, 0), 0.04, 0.03)
    p.band("Leather", Vector((0, 0, 0)), LH.x + 0.08, LH.y + 0.08, LC.z - 0.05, LC.z + 0.12, thick=0.04)
    return p


def t_robe():
    """a robe: torso overlay with crossed front and a long flared skirt with a trim band"""
    p = Piece("Robe")
    p.on = "UpperTorso"
    torso_shell(p, "C1", UC.z - 0.85, UC.z + 0.85, grow=0.05)
    for s in (-1, 1):
        p.slab("C3", [(-0.08, 0), (0.08, 0), (0.62, 1.55), (0.46, 1.6)], 0.04, M=T(0, -UH.y - 0.08, UC.z - 0.8) @ Matrix.Scale(s, 4, Vector((1, 0, 0))))
    p.on = "LowerTorso"

    def P(u, v):
        t = u * TAU - math.pi / 2
        z = LC.z + 0.22 - v * 2.25
        fl = 1 + 0.5 * v ** 1.2
        x, y = rbox(t, (LH.x + 0.07) * fl, (LH.y + 0.1) * fl, 3.0)
        r = 1 + 0.04 * math.sin(u * TAU * 8) * v
        return Vector((x * r, y * r, z))
    p.sheet("C1", P, 32, 5, 0.05, closed=True)

    def Pt(u, v):
        t = u * TAU - math.pi / 2
        z = LC.z + 0.22 - 2.25 + 0.25 - v * 0.27
        fl = 1 + 0.5 * (0.9 + 0.1 * v)
        x, y = rbox(t, (LH.x + 0.1) * fl, (LH.y + 0.13) * fl, 3.0)
        r = 1 + 0.04 * math.sin(u * TAU * 8)
        return Vector((x * r, y * r, z))
    p.sheet("C3", Pt, 32, 1, 0.04, closed=True)
    p.band("Trim", Vector((0, 0, 0)), LH.x + 0.1, LH.y + 0.1, LC.z + 0.0, LC.z + 0.14, thick=0.03)
    return p


def t_cloak(tatter=True):
    p = Piece("Cloak" if tatter else "CapeLong")
    p.on = "UpperTorso"

    def P(u, v):
        a = -1.9 + u * 3.8  # around the back
        z = UC.z + 0.95 - v * 3.6
        r = 1.05 + 0.35 * v + 0.07 * math.sin(u * 30) * v
        x = math.sin(a) * r * (1.0 if v > 0.08 else 0.85)
        y = math.cos(a) * r * 0.55 + 0.15 * v
        if tatter and v > 0.85:
            z += 0.25 * (hsh(int(u * 22)) - 0.3) * (v - 0.85) / 0.15
        return Vector((x, y + 0.05, z))
    p.sheet("C1", P, 22, 8, 0.05)
    p.sheet("C1", lambda u, v: Vector((-1.0 + u * 2.0, -0.3 + 0.75 * v, UC.z + 0.95 + 0.06 * math.sin(u * math.pi))), 6, 2, 0.05)
    for s in (-1, 1):
        M = T(s * 0.55, -UH.y - 0.1, UC.z + 0.78) @ rotx(math.pi / 2)
        p.lathe("Trim", [(0, -0.04), (0.14, -0.03), (0.15, 0.03), (0, 0.05)], 8, M)
    p.tube("Trim", [(-0.55, -UH.y - 0.14, UC.z + 0.74), (0, -UH.y - 0.2, UC.z + 0.62), (0.55, -UH.y - 0.14, UC.z + 0.74)], [0.025] * 3, 4)
    return p


def t_capelong():
    return t_cloak(False)


def t_mantle():
    p = Piece("Mantle")
    p.on = "UpperTorso"

    def P(u, v):
        a = u * TAU
        z = UC.z + 0.98 - v * 0.62
        r = 0.78 + v * 0.42 + 0.05 * math.sin(a * 9) * v
        return Vector((math.sin(a) * r * 1.3, -math.cos(a) * r * 0.82, z))
    p.sheet("C2", P, 26, 3, 0.05, closed=True)
    pts = [Vector((math.sin(i / 14 * TAU) * 0.72, -math.cos(i / 14 * TAU) * 0.55, UC.z + 0.98)) for i in range(15)]
    p.tube("Fur", pts, [0.17 + 0.04 * math.sin(i * 2.3) for i in range(15)], 6)
    p.lathe("Trim", [(0, -0.03), (0.12, -0.02), (0.13, 0.03), (0, 0.04)], 8, T(0, -0.62, UC.z + 0.84) @ rotx(math.pi / 2))
    return p


def t_flowscarf():
    """ref 2: a long scarf at the neck, its ends streaming out to one side"""
    p = Piece("FlowScarf")
    p.on = "UpperTorso"
    pts = [Vector((math.sin(i / 12 * TAU) * 0.66, -math.cos(i / 12 * TAU) * 0.58, UC.z + 0.95 + 0.05 * math.sin(i))) for i in range(13)]
    p.tube("C3", pts, [0.17 + 0.03 * math.sin(i * 1.9) for i in range(13)], 6)
    for k, dz in enumerate((0.0, -0.25)):
        pts = [(-0.4, -0.45, UC.z + 0.9 + dz), (-0.9, -0.2, UC.z + 0.75 + dz), (-1.5, 0.3, UC.z + 0.6 + dz + 0.15 * k), (-2.1, 0.6, UC.z + 0.4 + dz), (-2.55, 0.8, UC.z + 0.45 + dz)]
        p.tube("C3", pts, [0.18, 0.2, 0.19, 0.16, 0.1], 6, squash=0.18, a0=(0, 0, 1), twist=0.3 * k)
    return p


def t_tabard():
    p = Piece("Tabard")
    p.on = "UpperTorso"
    for side in (-1, 1):
        y = side * (UH.y + 0.14)
        p.sheet("C1", lambda u, v, y=y: Vector(((u - 0.5) * 1.15, y + side * 0.05 * v, UC.z + 0.86 - v * 3.0)), 3, 6, 0.04)
        p.sheet("C3", lambda u, v, y=y: Vector(((u - 0.5) * 1.25, y + side * (0.05 * v - 0.02), UC.z + 0.86 - 3.0 - v * 0.0 + 0.18 - v * 0.2)), 3, 1, 0.05)
    # crossed swords emblem on the chest
    for s in (-1, 1):
        M = T(0, -UH.y - 0.2, UC.z - 0.15) @ roty(s * 0.6)
        p.slab("Trim", [(-0.04, -0.45), (0.04, -0.45), (0.04, 0.32), (0, 0.42), (-0.04, 0.32)], 0.04, M=M)
        p.slab("Trim", [(-0.16, -0.27), (0.16, -0.27), (0.16, -0.22), (-0.16, -0.22)], 0.05, M=M)
    p.lathe("Glow", [(0, -0.07), (0.08, 0), (0, 0.07)], 4, T(0, -UH.y - 0.23, UC.z - 0.15) @ rotx(math.pi / 2))
    return p


def t_sash():
    p = Piece("Sash")
    p.on = "UpperTorso"

    def P(u, v):
        t = u * TAU
        z = UC.z + 0.55 * math.cos(t + 0.6) - 0.15 + v * 0.28
        x, y = rbox(t, UH.x + 0.08, UH.y + 0.08, 6)
        return Vector((x, y, z))
    p.sheet("C3", P, 24, 1, 0.04, closed=True)
    p.lathe("C3", [(0, -0.1), (0.14, -0.05), (0.14, 0.05), (0, 0.1)], 6, T(0.7, -0.55, UC.z - 0.6) @ rotx(math.pi / 2))
    for k in range(2):
        p.tube("C3", [(0.7, -0.6, UC.z - 0.65), (0.75 + k * 0.15, -0.62, UC.z - 1.1), (0.78 + k * 0.2, -0.6, UC.z - 1.5)], [0.11, 0.1, 0.08], 4, squash=0.25, a0=(0, 1, 0))
    return p


# ======================================================================== waist
def w_studbelt():
    """ref 1: a wide studded belt, a second belt slung low across it, grommets and a hanging strap"""
    p = Piece("StudBelt")
    p.on = "LowerTorso"
    p.band("Leather", Vector((0, 0, 0)), LH.x + 0.07, LH.y + 0.07, LC.z - 0.12, LC.z + 0.14, thick=0.05)
    for k in range(14):
        t = k / 14 * TAU
        x, y = rbox(t, LH.x + 0.13, LH.y + 0.13, 6)
        p.stud("Metal", (x, y, LC.z + 0.01), (x, y, 0), 0.045, 0.035)
    p.box("Metal", (0.34, 0.06, 0.3), (0, -LH.y - 0.14, LC.z + 0.01), bevel=0.03)
    p.box("Leather", (0.2, 0.07, 0.16), (0, -LH.y - 0.16, LC.z + 0.01))

    def P(u, v):
        t = u * TAU
        z = LC.z - 0.25 + 0.2 * math.sin(t + 0.8) + v * 0.18
        x, y = rbox(t, LH.x + 0.14, LH.y + 0.16, 6)
        return Vector((x, y, z))
    p.sheet("Leather", P, 24, 1, 0.04, closed=True)
    for k in range(7):
        t = 0.6 + k * 0.3
        x, y = rbox(t, LH.x + 0.19, LH.y + 0.21, 6)
        p.ring("Metal", (x, y, LC.z - 0.16 + 0.2 * math.sin(t + 0.8)), (x, y, 0), 0.04, 0.015, seg=6, sides=3)
    p.tube("Leather", [(0.55, -0.6, LC.z - 0.2), (0.6, -0.62, LC.z - 0.6), (0.52, -0.6, LC.z - 0.95)], [0.06, 0.06, 0.05], 4, squash=0.4, a0=(0, 1, 0))
    p.box("Metal", (0.14, 0.05, 0.1), (0.6, -0.65, LC.z - 0.55))
    return p


def w_moonbelt():
    """ref 2: a belt with a crescent-and-cross buckle and a swag of chain"""
    p = Piece("MoonBelt")
    p.on = "LowerTorso"
    p.band("Leather", Vector((0, 0, 0)), LH.x + 0.07, LH.y + 0.07, LC.z - 0.1, LC.z + 0.12, thick=0.05)
    for k in range(10):
        t = k / 10 * TAU + 0.3
        x, y = rbox(t, LH.x + 0.13, LH.y + 0.13, 6)
        p.ring("Metal", (x, y, LC.z + 0.01), (x, y, 0), 0.045, 0.015, seg=6, sides=3)
    y = -LH.y - 0.15
    crescent = []
    for i in range(9):
        a = math.pi * 0.15 + i / 8 * math.pi * 1.7
        crescent.append((math.cos(a) * 0.22, math.sin(a) * 0.22))
    for i in range(8, -1, -1):
        a = math.pi * 0.15 + i / 8 * math.pi * 1.7
        crescent.append((math.cos(a) * 0.13 + 0.06, math.sin(a) * 0.13))
    p.slab("Trim", crescent, 0.05, M=T(-0.05, y, LC.z + 0.05))
    p.slab("Trim", [(-0.03, -0.38), (0.03, -0.38), (0.03, -0.18), (0.1, -0.18), (0.1, -0.12), (0.03, -0.12), (0.03, 0.0), (-0.03, 0.0), (-0.03, -0.12), (-0.1, -0.12), (-0.1, -0.18), (-0.03, -0.18)], 0.05, M=T(-0.05, y, LC.z - 0.08))
    pts = [Vector((0.3 + 0.5 * t, -LH.y - 0.14, LC.z - 0.05 - 0.35 * math.sin(t * math.pi))) for t in (i / 8 for i in range(9))]
    p.tube("Metal", pts, [0.03] * 9, 4)
    return p


def w_tattered():
    """ref 1: two layers of torn cloth strips over the hips and thighs"""
    p = Piece("TatteredSkirt")
    p.on = "LowerTorso"
    for layer, (mat, ln, r0, n) in enumerate((("C1", 1.55, 0.04, 11), ("C2", 1.05, 0.1, 9))):
        for i in range(n):
            u0 = (i + 0.08 * layer) / n
            w = 1.0 / n * (1.05 + 0.15 * hsh(i, layer))
            L = ln * (0.7 + 0.45 * hsh(i, 3 + layer))

            def P(u, v, u0=u0, w=w, L=L):
                t = (u0 + u * w) * TAU - math.pi / 2
                z = LC.z + 0.16 - v * L
                fl = 1 + 0.32 * v
                x, y = rbox(t, (LH.x + r0 + 0.02) * fl, (LH.y + r0 + 0.07) * fl, 4.0)
                if v > 0.75:
                    z += (0.15 * math.sin(u * 9 + i)) * (v - 0.75) * 4
                return Vector((x, y, z))
            p.sheet(mat, P, 2, 4, 0.035)
    p.band("C2", Vector((0, 0, 0)), LH.x + 0.06, LH.y + 0.06, LC.z + 0.02, LC.z + 0.2, thick=0.035)
    return p


def w_pouches():
    p = Piece("Pouches")
    p.on = "LowerTorso"
    for s, (x, y) in ((1, (0.95, -0.15)), (-1, (-0.95, 0.15))):
        p.box("Leather", (0.22, 0.42, 0.38), (x + s * 0.08, y, LC.z - 0.3), bevel=0.05)
        p.box("Leather", (0.25, 0.45, 0.12), (x + s * 0.09, y, LC.z - 0.08), bevel=0.03)
        p.stud("Trim", (x + s * 0.22, y, LC.z - 0.15), (s, 0, 0), 0.05, 0.03)
    p.lathe("Glow", [(0, 0), (0.08, 0.02), (0.09, 0.15), (0.04, 0.2), (0.04, 0.27), (0, 0.27)], 6, T(0.7, -0.58, LC.z - 0.55))
    p.lathe("Wood", [(0.045, 0.27), (0.05, 0.33), (0, 0.33)], 5, T(0.7, -0.58, LC.z - 0.55))
    return p


def w_faulds():
    p = Piece("Faulds")
    p.on = "LowerTorso"
    for k in range(3):
        z0 = LC.z - 0.05 - k * 0.3

        def P(u, v, z0=z0, k=k):
            t = u * TAU - math.pi / 2
            fl = 1.05 + 0.12 * k + 0.06 * v
            x, y = rbox(t, (LH.x + 0.12) * fl, (LH.y + 0.15) * fl, 4.0)
            return Vector((x, y, z0 - v * 0.34))

        def keep(u, v):
            return not (0.2 < u < 0.3 or 0.7 < u < 0.8)
        p.sheet("Metal", P, 24, 1, 0.05, closed=True, keep=keep)
        p.ring("Trim", (0, 0, z0 - 0.33), (0, 0, 1), (LH.x + 0.12) * (1.05 + 0.12 * k + 0.06), 0.025, seg=20, sides=3, sx=1.0)
    p.band("Leather", Vector((0, 0, 0)), LH.x + 0.08, LH.y + 0.08, LC.z - 0.08, LC.z + 0.14, thick=0.04)
    p.box("Trim", (0.3, 0.06, 0.26), (0, -LH.y - 0.15, LC.z + 0.03), bevel=0.03)
    return p


# ======================================================================== arms and legs
def limb(side, name):
    return ("Left" if side > 0 else "Right") + name


def a_bracers():
    """ref 1: bandage wraps over the forearm, a studded leather cuff and stacked bands"""
    p = Piece("Bracers")
    for s in (1, -1):
        part = limb(s, "LowerArm")
        c, h = B(part)
        p.on = part
        for k in range(6):
            z = c.z - 0.45 + k * 0.17
            p.band("Wrap", c, h.x + 0.04, h.y + 0.04, z, z + 0.2, thick=0.04, sides=12, n=5, wob=0.02, seed=k + s)
        p.band("Leather", c, h.x + 0.09, h.y + 0.09, c.z - 0.22, c.z + 0.12, thick=0.05, sides=12, n=6)
        for k in range(8):
            t = k / 8 * TAU
            x, y = rbox(t, h.x + 0.15, h.y + 0.15, 6)
            p.stud("Metal", (c.x + x, y, c.z - 0.05), (x, y, 0), 0.04, 0.035)
        p.band("Metal", c, h.x + 0.08, h.y + 0.08, c.z + 0.2, c.z + 0.27, thick=0.03, sides=12, n=6)
    return p


def a_gauntlets():
    """ref 2: spiked armoured gauntlets"""
    p = Piece("Gauntlets")
    for s in (1, -1):
        part = limb(s, "LowerArm")
        c, h = B(part)
        p.on = part
        p.band("Metal", c, h.x + 0.08, h.y + 0.08, c.z - 0.5, c.z + 0.05, thick=0.06, sides=12, n=5, flare=-0.12)
        p.band("Trim", c, h.x + 0.12, h.y + 0.12, c.z + 0.02, c.z + 0.1, thick=0.03, sides=12, n=5)
        for k in range(3):
            p.lathe("Trim", [(0.07, 0), (0, 0.3)], 4, T(c.x + s * (h.x + 0.08), -0.2 + k * 0.2, c.z - 0.2 + k * 0.05) @ roty(s * math.pi / 2))
        part = limb(s, "Hand")
        c, h = B(part)
        p.on = part
        p.box("Metal", (h.x * 2 + 0.12, h.y * 2 + 0.12, h.z * 2 + 0.06), c, bevel=0.05)
        for k in range(4):
            p.box("Trim", (0.06, 0.18, 0.06), (c.x - s * 0.3 + s * k * 0.2, -h.y - 0.05, c.z - 0.05), bevel=0.02)
    return p


def a_gloves():
    p = Piece("Gloves")
    for s in (1, -1):
        part = limb(s, "LowerArm")
        c, h = B(part)
        p.on = part
        p.band("Leather", c, h.x + 0.06, h.y + 0.06, c.z - 0.5, c.z + 0.2, thick=0.05, sides=12, n=5, flare=0.18)
        p.band("Leather", c, h.x + 0.14, h.y + 0.14, c.z + 0.12, c.z + 0.3, thick=0.05, sides=12, n=5)
        part = limb(s, "Hand")
        c, h = B(part)
        p.on = part
        p.box("Leather", (h.x * 2 + 0.08, h.y * 2 + 0.08, h.z * 2 + 0.04), c, bevel=0.06)
    return p


def a_cuffs():
    p = Piece("Cuffs")
    for s in (1, -1):
        part = limb(s, "LowerArm")
        c, h = B(part)
        p.on = part
        p.band("C2", c, h.x + 0.08, h.y + 0.08, c.z - 0.55, c.z - 0.05, thick=0.04, sides=14, n=4, flare=0.38)
        p.band("C3", c, h.x * 1.38 + 0.06, h.y * 1.38 + 0.06, c.z - 0.62, c.z - 0.5, thick=0.04, sides=14, n=4)
    return p


def l_boots():
    p = Piece("Boots")
    for s in (1, -1):
        part = limb(s, "LowerLeg")
        c, h = B(part)
        p.on = part
        p.band("Leather", c, h.x + 0.06, h.y + 0.06, c.z - 0.62, c.z + 0.35, thick=0.06, sides=12, n=5, flare=0.06)
        p.band("Leather", c, h.x + 0.13, h.y + 0.13, c.z + 0.3, c.z + 0.6, thick=0.06, sides=12, n=4, flare=0.15)
        for k in range(2):
            z = c.z - 0.3 + k * 0.35
            p.band("Metal" if k == 0 else "Leather", c, h.x + 0.1, h.y + 0.1, z, z + 0.09, thick=0.03, sides=12, n=6)
            p.box("Metal", (0.08, 0.1, 0.14), (c.x + s * (h.x + 0.12), -0.1, z + 0.045))
        part = limb(s, "Foot")
        c, h = B(part)
        p.on = part
        p.box("Leather", (h.x * 2 + 0.12, h.y * 2 + 0.3, h.z * 2 + 0.06), c + Vector((0, -0.12, 0.0)), bevel=0.07)
        p.box("Metal", (h.x * 2 + 0.14, 0.2, h.z * 2 + 0.08), c + Vector((0, -h.y - 0.17, 0.0)), bevel=0.05)
        p.box("Ink", (h.x * 2 + 0.15, h.y * 2 + 0.32, 0.08), c + Vector((0, -0.12, -h.z + 0.02)))
    return p


def l_greaves():
    p = Piece("Greaves")
    for s in (1, -1):
        part = limb(s, "LowerLeg")
        c, h = B(part)
        p.on = part

        def P(u, v, c=c, h=h):
            t = -math.pi * 0.9 + u * math.pi * 0.8 - math.pi / 2 + math.pi / 2
            x, y = rbox(t - math.pi / 2, h.x + 0.16, h.y + 0.17, 4)
            return Vector((c.x + x, y, c.z - 0.5 + v * 1.0))
        p.sheet("Metal", P, 8, 2, 0.05)
        p.lathe("Metal", [(0, -0.2), (0.3, -0.1), (0.32, 0.05), (0, 0.18)], 8, T(c.x, -h.y - 0.08, c.z + 0.6) @ rotx(math.pi / 2), sx=1.0)
        p.stud("Trim", (c.x, -h.y - 0.3, c.z + 0.6), (0, -1, 0), 0.07, 0.05)
        part = limb(s, "UpperLeg")
        c, h = B(part)
        p.on = part
        p.sheet("Metal", lambda u, v, c=c, h=h: Vector((c.x + (u - 0.5) * (h.x * 2 + 0.1), -h.y - 0.1 - 0.06 * math.sin(u * math.pi), c.z - 0.1 + v * 0.7)), 4, 2, 0.05)
    return p


def l_wraps():
    p = Piece("LegWraps")
    for s in (1, -1):
        part = limb(s, "LowerLeg")
        c, h = B(part)
        p.on = part
        for k in range(6):
            z = c.z - 0.6 + k * 0.18
            p.band("Wrap", c, h.x + 0.04, h.y + 0.04, z, z + 0.21, thick=0.035, sides=12, n=5, wob=0.025, seed=k * 3 + s)
        p.tube("Leather", [(c.x - s * 0.1, -h.y - 0.08, c.z - 0.6), (c.x + s * 0.2, -h.y - 0.08, c.z), (c.x - s * 0.1, -h.y - 0.08, c.z + 0.5)], [0.04] * 3, 4)
        part = limb(s, "Foot")
        c, h = B(part)
        p.on = part
        p.box("Leather", (h.x * 2 + 0.08, h.y * 2 + 0.16, h.z * 2 + 0.02), c + Vector((0, -0.06, 0)), bevel=0.06)
    return p


# ======================================================================== hand props
LHc = B("LeftHand")[0]
RHc = B("RightHand")[0]


def p_tome():
    """ref 2: a heavy tome with metal corners, a clasp and a rune on the cover, held at the left side"""
    p = Piece("Tome")
    p.on = "LeftHand"
    c = LHc + Vector((0.32, -0.05, -0.55))
    M = T(*c) @ rotz(0.15)
    for s in (-1, 1):
        p.merge("Leather", _box(0.08, 1.05, 1.35), M @ T(s * 0.15, 0, 0))
    p.merge("Paper", _box(0.24, 0.98, 1.28), M @ T(0, 0.03, 0))
    p.merge("Leather", _box(0.38, 0.12, 1.35), M @ T(0, 0.52, 0))
    for sy in (-1, 1):
        for sz in (-1, 1):
            for s in (-1, 1):
                p.merge("Metal", _box(0.06, 0.22, 0.22), M @ T(s * 0.19, sy * 0.44, sz * 0.58))
    p.merge("Metal", _box(0.42, 0.2, 0.12), M @ T(0, -0.52, 0))
    p.merge("Glow", _box(0.03, 0.4, 0.4, rz=math.pi / 4), M @ T(0.2, 0, 0) @ rotx(math.pi / 4))
    p.merge("Trim", _box(0.035, 0.6, 0.06), M @ T(0.2, 0, 0.42))
    return p


def _box(x, y, z, rz=0.0):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    for v in tmp.verts:
        v.co = Vector((v.co.x * x, v.co.y * y, v.co.z * z))
    bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=min(0.02, min(x, y, z) * 0.3), offset_type="OFFSET", segments=1, profile=0.5, affect="EDGES", clamp_overlap=True)
    return tmp


def p_lantern():
    p = Piece("Lantern")
    p.on = "LeftHand"
    c = LHc + Vector((0, 0, -0.85))
    p.ring("Metal", c + Vector((0, 0, 0.65)), (1, 0, 0), 0.16, 0.025, seg=8, sides=3)
    p.lathe("Metal", [(0, 0.5), (0.18, 0.38), (0.3, 0.3), (0.3, 0.24), (0, 0.24)], 6, T(*c))
    p.lathe("Glow", [(0, -0.3), (0.2, -0.28), (0.24, 0.0), (0.2, 0.22), (0, 0.24)], 6, T(*c))
    for k in range(6):
        a = k / 6 * TAU
        p.tube("Metal", [c + Vector((math.cos(a) * 0.26, math.sin(a) * 0.26, -0.32)), c + Vector((math.cos(a) * 0.29, math.sin(a) * 0.29, 0.25))], [0.025, 0.025], 3)
    p.lathe("Metal", [(0.3, -0.32), (0.32, -0.38), (0.2, -0.45), (0, -0.45)], 6, T(*c))
    return p


def p_tongs():
    p = Piece("Tongs")
    p.on = "LeftHand"
    c = LHc + Vector((0, -0.1, -0.15))
    for s in (-1, 1):
        p.tube("Metal", [c + Vector((s * 0.05, 0, 0.25)), c + Vector((s * 0.06, 0, -0.5)), c + Vector((s * 0.12, -0.05, -1.4)), c + Vector((s * 0.03, -0.08, -1.75))], [0.04, 0.04, 0.035, 0.03], 4)
    p.box("Metal", (0.2, 0.12, 0.12), c + Vector((0, 0, -0.55)), bevel=0.02)
    p.merge("Glow", _box(0.08, 0.3, 0.55), T(*(c + Vector((0, -0.1, -1.95)))))
    return p


def p_peel():
    p = Piece("Peel")
    p.on = "RightHand"
    c = RHc + Vector((0, 0, -0.15))
    p.tube("Wood", [c + Vector((0, 0, -0.9)), c + Vector((0, 0, 1.9))], [0.06, 0.06], 6)
    p.slab("Wood", [(-0.45, 0), (0.45, 0), (0.5, 0.6), (0.35, 0.85), (-0.35, 0.85), (-0.5, 0.6)], 0.05, M=T(*(c + Vector((0, 0, 1.85)))) @ rotz(math.pi / 2), bevel=0.02)
    p.lathe("Paper", [(0, -0.12), (0.2, -0.1), (0.24, 0.02), (0.15, 0.12), (0, 0.14)], 8, T(*(c + Vector((0.12, 0, 2.3)))) @ roty(math.pi / 2), sx=1.6)
    return p


def p_basket():
    p = Piece("Basket")
    p.on = "LeftHand"
    c = LHc + Vector((0, -0.1, -0.85))
    p.lathe("Wood", [(0, -0.3), (0.42, -0.3), (0.55, 0.15), (0.5, 0.17), (0.38, -0.24), (0, -0.24)], 10, T(*c), sx=1.3)
    for k in range(3):
        p.ring("Wood", c + Vector((0, 0, -0.2 + k * 0.14)), (0, 0, 1), 0.47 + k * 0.03, 0.025, seg=12, sides=3, sx=1.3)
    p.ring("Wood", c + Vector((0, 0, 0.18)), (1, 0, 0), 0.55, 0.035, seg=10, sides=4, sx=1.0)
    for k in range(7):
        a = k / 7 * TAU
        p.lathe("C2", [(0, 0), (0.1, 0.1), (0.04, 0.38), (0, 0.4)], 4, T(*(c + Vector((math.cos(a) * 0.3, math.sin(a) * 0.22, -0.05)))) @ roty(math.cos(a) * 0.4) @ rotx(-math.sin(a) * 0.4))
    for k in range(3):
        p.lathe("Glow", [(0, -0.06), (0.07, 0), (0, 0.06)], 4, T(*(c + Vector((-0.2 + k * 0.2, 0.05, 0.2)))))
    return p


def p_rod():
    p = Piece("Rod")
    p.on = "RightHand"
    c = RHc + Vector((0, 0, -0.15))
    pts = [c + Vector((0, 0, -0.6)), c + Vector((0, -0.4, 1.5)), c + Vector((0, -1.2, 3.4)), c + Vector((0, -2.0, 4.3))]
    p.tube("Wood", pts, [0.07, 0.05, 0.035, 0.02], 5)
    p.lathe("Metal", [(0, -0.12), (0.16, -0.1), (0.16, 0.1), (0, 0.12)], 8, T(*(c + Vector((0.12, -0.05, 0.25)))) @ roty(math.pi / 2))
    p.tube("Paper", [c + Vector((0, -2.0, 4.3)), c + Vector((0, -2.1, 2.6))], [0.012, 0.012], 3)
    p.lathe("Glow", [(0, -0.08), (0.07, 0), (0, 0.08)], 5, T(*(c + Vector((0, -2.1, 2.55)))))
    return p


def p_scroll():
    p = Piece("Scroll")
    p.on = "LeftHand"
    c = LHc + Vector((0, -0.05, -0.2))
    p.lathe("Paper", [(0, -0.55), (0.14, -0.55), (0.16, 0.55), (0, 0.55)], 8, T(*c) @ roty(0.0))
    for s in (-1, 1):
        p.lathe("Trim", [(0, -0.05), (0.18, -0.05), (0.18, 0.05), (0, 0.05)], 8, T(*(c + Vector((0, 0, s * 0.6)))))
    p.sheet("Paper", lambda u, v: c + Vector((0.14 + v * 0.5, -0.05 * math.sin(v * 3), -0.5 + u * 1.0)), 2, 3, 0.02)
    p.ring("C3", c, (0, 0, 1), 0.17, 0.03, seg=8, sides=3)
    return p


def p_teapot():
    p = Piece("Teapot")
    p.on = "LeftHand"
    c = LHc + Vector((0, -0.15, -0.55))
    p.lathe("Metal", [(0, -0.3), (0.3, -0.28), (0.4, -0.05), (0.35, 0.18), (0.18, 0.28), (0, 0.3)], 10, T(*c))
    p.lathe("Trim", [(0, 0.28), (0.12, 0.3), (0.05, 0.38), (0, 0.42)], 6, T(*c))
    p.tube("Metal", [c + Vector((0, -0.35, -0.1)), c + Vector((0, -0.6, 0.1)), c + Vector((0, -0.7, 0.3))], [0.08, 0.06, 0.04], 5)
    p.tube("Trim", [c + Vector((0, 0.3, 0.2)), c + Vector((0, 0.55, 0.1)), c + Vector((0, 0.52, -0.15)), c + Vector((0, 0.33, -0.2))], [0.035] * 4, 4)
    p.ring("Glow", c + Vector((0, 0, -0.02)), (0, 0, 1), 0.4, 0.025, seg=12, sides=3)
    return p


def p_ladle():
    p = Piece("Ladle")
    p.on = "RightHand"
    c = RHc + Vector((0, 0, -0.15))
    p.tube("Wood", [c + Vector((0, 0, -0.35)), c + Vector((0, -0.05, 1.3))], [0.05, 0.045], 6)
    p.lathe("Metal", [(0, -0.2), (0.2, -0.16), (0.27, 0.02), (0.24, 0.04), (0.16, -0.12), (0, -0.15)], 8, T(*(c + Vector((0, -0.25, 1.4)))) @ rotx(-0.4))
    return p



# ---------------------------------------------------------------- pieces after the witch-hat and top-hat references
def h_witchhat():
    """a wide witch hat whose tip curls back, a pale brim and a star charm hanging from the tip"""
    p = Piece("WitchHat")
    p.on = "Head"
    z0 = HC.z + 0.4
    p.lathe("C2", [(0, z0 - 0.02), (1.15, z0 - 0.12), (1.45, z0 - 0.02), (1.3, z0 + 0.05), (0.66, z0 + 0.07), (0, z0 + 0.07)], 22, T(0, 0, 0) @ rotx(0.08))
    pts, rr = [], []
    for i in range(11):
        t = i / 10
        bend = t ** 2.2
        pts.append(Vector((-0.75 * bend, 0.55 * t ** 1.5, z0 + 0.05 + 1.45 * math.sin(t * 1.35) - 0.35 * t ** 3)))
        rr.append(0.62 * (1 - t) ** 1.2 + 0.025)
    p.tube("C1", pts, rr, 10)
    p.band("C3", Vector((0, 0.02, 0)), 0.65, 0.65, z0 + 0.06, z0 + 0.24, thick=0.04, n=2.0)
    tip = pts[-1]
    p.tube("Trim", [tip, tip + Vector((0, 0, -0.35))], [0.012, 0.012], 3)
    star = []
    for k in range(8):
        a = k / 8 * TAU
        r = 0.2 if k % 2 == 0 else 0.07
        star.append((math.cos(a) * r, math.sin(a) * r))
    p.slab("Trim", star, 0.04, M=T(*(tip + Vector((0, 0, -0.55)))))
    p.lathe("Glow", [(0, -0.05), (0.05, 0), (0, 0.05)], 4, T(*(tip + Vector((0, -0.03, -0.55)))))
    for k in range(5):
        a = 0.6 + k * 0.5
        p.lathe("Trim", [(0, -0.03), (0.04, 0), (0, 0.03)], 4, T(math.sin(a - 1.6) * 0.67, -math.cos(a - 1.6) * 0.67, z0 + 0.15))
    return p


def h_tophat():
    """a tall top hat: striped band, a clock badge and a cloth rose, small cat-ear points on the brim"""
    p = Piece("TopHat")
    p.on = "Head"
    z0 = HC.z + 0.42
    p.lathe("C1", [(0, z0 - 0.02), (0.98, z0 - 0.04), (1.02, z0 + 0.04), (0.9, z0 + 0.08), (0, z0 + 0.08)], 18)
    p.lathe("C1", [(0, z0 + 0.06), (0.62, z0 + 0.06), (0.6, z0 + 0.5), (0.66, z0 + 1.25), (0.68, z0 + 1.3), (0, z0 + 1.3)], 16)
    for k in range(4):
        p.ring("C3", (0, 0, z0 + 0.62 + k * 0.15), (0, 0, 1), 0.64 + k * 0.012, 0.035, seg=16, sides=3)
    M = T(0.32, -0.6, z0 + 0.33) @ rotx(math.pi / 2)
    p.lathe("Trim", [(0, -0.03), (0.17, -0.03), (0.18, 0.03), (0, 0.04)], 10, M)
    p.lathe("Paper", [(0, 0.035), (0.14, 0.035), (0, 0.05)], 10, M)
    p.box("Ink", (0.02, 0.02, 0.12), (0.32, -0.66, z0 + 0.37))
    for k in range(5):
        a = k / 5 * TAU
        p.lathe("C3", [(0, -0.08), (0.11, -0.02), (0.08, 0.08), (0, 0.06)], 5, T(-0.3 + math.cos(a) * 0.08, -0.62, z0 + 0.3 + math.sin(a) * 0.08) @ rotx(math.pi / 2))
    for s in (-1, 1):
        p.slab("C1", [(-0.18, 0), (0.18, 0), (0.02, 0.36)], 0.08, M=T(s * 0.8, 0.0, z0 + 0.05) @ rotz(math.pi / 2) @ roty(-s * 0.35))
    return p


def t_longcoat():
    """a long coat: fitted torso, lapels, studded shoulders, and an open skirt to below the knee"""
    p = Piece("LongCoat")
    p.on = "UpperTorso"
    torso_shell(p, "C2", UC.z - 0.85, UC.z + 0.85, grow=0.07, front_open=0.07)
    for s in (-1, 1):
        p.slab("C2", [(0, 0), (0.2, 0), (0.42, 1.05), (0.22, 1.62), (0.04, 1.62)], 0.05, M=T(s * 0.1, -UH.y - 0.11, UC.z - 0.75) @ Matrix.Scale(s, 4, Vector((1, 0, 0))))
        for k in range(4):
            p.stud("Trim", (s * 0.9, -0.3 + k * 0.2, UC.z + 0.92), (s * 0.3, 0, 1), 0.06, 0.06)
            p.lathe("Trim", [(0, -0.05), (0.06, 0), (0, 0.05)], 4, T(s * (0.75 + 0.1 * k), -0.1 + k * 0.12, UC.z + 1.02 + 0.05 * k) @ roty(s * 0.8))
        for k in range(3):
            p.stud("Trim", (s * 0.28, -UH.y - 0.14, UC.z - 0.55 + k * 0.3), (0, -1, 0), 0.045, 0.035)
    p.sheet("C2", lambda u, v: Vector((math.sin((u - 0.5) * 4.0) * (0.56 + 0.12 * v), math.cos((u - 0.5) * 4.0) * (0.42 + 0.1 * v) + 0.06, UC.z + 0.84 + v * 0.34)), 10, 1, 0.05)
    p.on = "LowerTorso"

    def P(u, v):
        t = u * TAU - math.pi / 2
        z = LC.z + 0.2 - v * 2.1
        fl = 1 + 0.45 * v ** 1.1
        x, y = rbox(t, (LH.x + 0.1) * fl, (LH.y + 0.12) * fl, 3.5)
        r = 1 + 0.035 * math.sin(u * TAU * 7) * v
        return Vector((x * r, y * r, z))
    p.sheet("C2", P, 30, 5, 0.05, closed=True, keep=lambda u, v: not (u < 0.07 or u > 0.93))
    p.band("Trim", Vector((0, 0, 0)), LH.x + 0.11, LH.y + 0.11, LC.z + 0.02, LC.z + 0.08, thick=0.02)
    return p


def w_bucklebelt():
    """ref witch hat: two stacked belts, each with a square buckle, punched holes and a loose tongue"""
    p = Piece("BuckleBelt")
    p.on = "LowerTorso"
    for k, (z, dx) in enumerate(((LC.z + 0.05, 0.12), (LC.z - 0.22, -0.05))):
        p.band("Leather", Vector((0, 0, 0)), LH.x + 0.08 + k * 0.05, LH.y + 0.08 + k * 0.05, z - 0.1, z + 0.1, thick=0.05)
        y = -LH.y - 0.16 - k * 0.05
        p.slab("Metal", [(-0.13, -0.13), (0.13, -0.13), (0.13, 0.13), (-0.13, 0.13), (-0.13, -0.13), (-0.08, -0.08), (-0.08, 0.08), (0.08, 0.08), (0.08, -0.08), (-0.08, -0.08)], 0.04, M=T(dx, y, z))
        p.box("Metal", (0.03, 0.05, 0.2), (dx, y - 0.01, z))
        p.box("Leather", (0.32, 0.05, 0.16), (dx + 0.28, y + 0.01, z - 0.04 - 0.05 * k), R=Matrix.Rotation(-0.2, 3, "Y"))
        for j in range(4):
            p.stud("Ink", (dx - 0.25 - j * 0.15, y + 0.025, z), (0, -1, 0), 0.025, 0.01)
    return p


def t_orbcharm():
    """the witch-hat staff's head as a floating charm over the right shoulder: a crescent, an orb and its ring"""
    p = Piece("OrbCharm")
    p.on = "UpperTorso"
    c = Vector((-1.35, 0.35, UC.z + 1.35))
    arc = []
    for i in range(10):
        a = -1.2 + i / 9 * 2.6
        arc.append(c + Vector((math.cos(a) * 0.55, 0.0, math.sin(a) * 0.55)))
    p.tube("Metal", arc, [0.02 + 0.07 * math.sin(i / 9 * math.pi) for i in range(10)], 5)
    p.lathe("Ink", [(0, -0.22), (0.16, -0.17), (0.22, 0), (0.16, 0.17), (0, 0.22)], 8, T(*(c + Vector((0.12, 0, 0)))))
    p.ring("Metal", c + Vector((0.12, 0, 0)), (0.3, 0.2, 1), 0.34, 0.02, seg=16, sides=3)
    p.lathe("Glow", [(0, -0.05), (0.05, 0), (0, 0.05)], 4, T(*(c + Vector((0.42, -0.1, 0.12)))))
    p.tube("Metal", [c + Vector((0.05, 0, -0.55)), c + Vector((0.25, 0.1, -0.85)), c + Vector((0.5, 0.2, -0.95))], [0.05, 0.035, 0.01], 4)
    return p


def face(name, eye_h, eye_w, brow, closed=False, old=False, lash=False):
    p = Piece(name)
    p.on = "Head"
    y = -0.585 - 0.012
    z = HC.z - 0.02
    for s in (-1, 1):
        x = s * 0.23
        if closed:
            arc = [(x + (t - 0.5) * eye_w * 1.6, y, z + 0.05 + 0.06 * math.sin(t * math.pi)) for t in (i / 5 for i in range(6))]
            p.tube("Ink", arc, [0.022] * 6, 4)
            continue
        p.box("Paper", (eye_w + 0.04, 0.012, eye_h + 0.04), (x, y + 0.004, z))
        p.box("Eye", (eye_w, 0.014, eye_h), (x + s * 0.01, y - 0.004, z - 0.01))
        p.box("Ink", (eye_w * 0.5, 0.016, eye_h * 0.55), (x + s * 0.01, y - 0.008, z - 0.02))
        p.box("Paper", (0.045, 0.018, 0.055), (x - s * 0.02 + 0.03, y - 0.012, z + eye_h * 0.22))
        p.box("Ink", (eye_w + 0.07, 0.016, 0.035), (x, y - 0.006, z + eye_h / 2 + 0.03), R=Matrix.Rotation(s * 0.12, 3, "Y"))
        if lash:
            p.box("Ink", (0.05, 0.016, 0.03), (x + s * (eye_w / 2 + 0.03), y - 0.006, z + eye_h / 2 + 0.01), R=Matrix.Rotation(s * 0.6, 3, "Y"))
        if brow:
            p.box("Hair", (0.24, 0.02, brow), (x + s * 0.02, y - 0.004, z + eye_h / 2 + 0.13), R=Matrix.Rotation(s * (0.2 if brow > 0.05 else 0.05), 3, "Y"))
        if old:
            p.box("Ink", (0.12, 0.012, 0.015), (x + s * 0.16, y, z - eye_h / 2 - 0.05), R=Matrix.Rotation(-s * 0.4, 3, "Y"))
    if closed:
        p.tube("Ink", [(-0.1, y, z - 0.28), (0, y, z - 0.33), (0.1, y, z - 0.28)], [0.018] * 3, 4)
    else:
        p.box("Ink", (0.08, 0.014, 0.025), (0, y, z - 0.3))
    return p


def f_soft():
    return face("FaceSoft", 0.24, 0.17, 0.035, lash=True)


def f_stern():
    return face("FaceStern", 0.14, 0.17, 0.07)


def f_closed():
    return face("FaceClosed", 0.1, 0.17, 0.0, closed=True)


def f_old():
    return face("FaceOld", 0.12, 0.15, 0.06, old=True)


# ======================================================================== v2 (2026-12-20): anime faces, hair, race features, garments, job props
FY = -HH.y - 0.004  # front face plane of the head


def ell(cx, cz, rx, rz, n=14, a0=0.0):
    return [(cx + math.cos(a0 + k / n * TAU) * rx, cz + math.sin(a0 + k / n * TAU) * rz) for k in range(n)]


def clip(poly, a, b, c):
    """keep the part of a convex polygon where a*x + b*z <= c"""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0) != (fq < 0) and abs(fp - fq) > 1e-9:
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def clip_to(poly, hull):
    """intersection of a convex polygon with a convex counter-clockwise hull"""
    for i in range(len(hull)):
        p, q = hull[i], hull[(i + 1) % len(hull)]
        nx, nz = q[1] - p[1], -(q[0] - p[0])
        poly = clip(poly, nx, nz, nx * p[0] + nz * p[1])
        if len(poly) < 3:
            return poly
    return poly


def turn(poly, cx, cz, a):
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (z - cz) * s, cz + (x - cx) * s + (z - cz) * c) for x, z in poly]


def flat(p, mat, poly, depth, thick=0.012):
    """a thin decal-like slab on the face plane; depth steps it forward so layers never share a plane"""
    if len(poly) >= 3:
        p.slab(mat, poly, thick, M=T(0, FY - depth - thick / 2, 0))


def stroke(p, mat, pts, w0, w1, depth, thick=0.012):
    """a tapered ink stroke along points [(x, z)] on the face plane"""
    n = len(pts)
    left, right = [], []
    for i, (x, z) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dz) or 1
        nx, nz = -dz / ln, dx / ln
        w = (w0 + (w1 - w0) * i / max(n - 1, 1)) / 2
        left.append((x + nx * w, z + nz * w))
        right.append((x - nx * w, z - nz * w))
    poly = left + right[::-1]
    for i in range(n - 1):
        quad = [left[i], left[i + 1], right[i + 1], right[i]]
        flat(p, mat, quad, depth, thick)


def anime_eye(p, s, spec):
    """one eye: sclera, iris, pupil, lash shade, highlights, upper lash line with an outer flick, brow"""
    ex = s * spec.get("x", 0.245)
    ez = HC.z + spec.get("z", -0.06)
    w, h = spec.get("w", 0.15), spec.get("h", 0.19)
    tilt = s * spec.get("tilt", 0.0)
    lid = spec.get("lid", 1.0)  # 1 open, 0.4 half lidded
    if spec.get("closed"):
        arc = [(ex + (t - 0.5) * 2 * w, ez + 0.02 + spec.get("smile", 1) * 0.07 * math.sin(t * math.pi)) for t in (i / 6 for i in range(7))]
        stroke(p, "Ink", turn(arc, ex, ez, tilt), 0.035, 0.05, 0.004)
        if spec.get("lash"):
            o = arc[-1] if s > 0 else arc[0]
            stroke(p, "Ink", [o, (o[0] + s * 0.07, o[1] + 0.03)], 0.03, 0.01, 0.004)
    else:
        sclera = ell(ex, ez, w, h, 16)
        top = ez + h * (2 * lid - 1)
        sclera = clip(sclera, 0, 1, top)
        sclera = turn(sclera, ex, ez, tilt)
        flat(p, "Paper", sclera, 0.002)
        ir = spec.get("iris", 0.78)
        iris = ell(ex + s * spec.get("look", 0.0), ez - h * 0.08, w * ir, h * 0.86, 14)
        iris = clip_to(iris, sclera)
        flat(p, "Eye", iris, 0.008)
        pupil = clip_to(ell(ex + s * spec.get("look", 0.0), ez - h * 0.05, w * ir * 0.45, h * 0.42, 10), sclera)
        flat(p, "Ink", pupil, 0.014, 0.008)
        shade = clip_to(clip(ell(ex, ez, w * 1.02, h * 1.02, 16), 0, -1, -(top - h * 0.38)), sclera)
        flat(p, "Ink", shade, 0.012, 0.006)
        hl = ell(ex - w * 0.32, ez + h * 0.25, w * 0.22, h * 0.19, 8)
        flat(p, "Paper", clip_to(hl, sclera), 0.02, 0.006)
        flat(p, "Paper", clip_to(ell(ex + w * 0.3, ez - h * 0.4, w * 0.1, h * 0.08, 6), sclera), 0.02, 0.006)
        # upper lash line along the top of the sclera
        arc = []
        for i in range(9):
            t = i / 8
            x = ex + (t - 0.5) * 2 * w * 1.08
            z = min(top, ez + h * math.sqrt(max(0.0, 1 - ((x - ex) / (w * 1.08)) ** 2))) + 0.01
            arc.append((x, z))
        arc = turn(arc, ex, ez, tilt)
        if s < 0:
            arc = arc[::-1]
        lw = spec.get("lash_w", 0.055)
        stroke(p, "Ink", arc, lw * 0.6, lw, 0.018)
        o = arc[-1]
        flick = spec.get("flick", 0.06)
        if flick:
            stroke(p, "Ink", [o, (o[0] + s * flick, o[1] + flick * 0.35 * (1 if spec.get("tilt", 0) >= 0 else -1))], lw, 0.012, 0.018)
        if spec.get("lower", True):
            lo = [(ex + s * w * 0.35, ez - h * 0.95), (ex + s * w * 0.95, ez - h * 0.55)]
            stroke(p, "Ink", turn(lo, ex, ez, tilt), 0.018, 0.01, 0.006)
    # brow
    bz = ez + h + spec.get("brow_gap", 0.1)
    ba = spec.get("brow_angle", 0.0)  # positive: inner end down (angry)
    bw = spec.get("brow_w", 0.17)
    inner, outer = (ex - s * bw * 0.9, bz - ba * 0.1), (ex + s * bw, bz + ba * 0.06 - 0.02)
    mid = ((inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 + spec.get("brow_arch", 0.025))
    if spec.get("brow_raise") and s == spec["brow_raise"]:
        inner, mid, outer = (inner[0], inner[1] + 0.05), (mid[0], mid[1] + 0.07), (outer[0], outer[1] + 0.05)
    stroke(p, "Hair", [inner, mid, outer], spec.get("brow_t", 0.045), spec.get("brow_t", 0.045) * 0.45, 0.006)


def mouth(p, kind, z=-0.34, w=0.07):
    mz = HC.z + z
    if kind == "smile":
        stroke(p, "Ink", [(-w, mz + 0.025), (-w * 0.4, mz - 0.005), (w * 0.4, mz - 0.005), (w, mz + 0.025)], 0.024, 0.024, 0.004)
    elif kind == "frown":
        stroke(p, "Ink", [(-w, mz - 0.02), (0, mz + 0.01), (w, mz - 0.02)], 0.026, 0.026, 0.004)
    elif kind == "flat":
        stroke(p, "Ink", [(-w * 0.8, mz), (w * 0.8, mz)], 0.024, 0.024, 0.004)
    elif kind == "smirk":
        stroke(p, "Ink", [(-w * 0.8, mz - 0.005), (w * 0.3, mz - 0.01), (w * 1.0, mz + 0.035)], 0.024, 0.02, 0.004)
    elif kind == "open":
        flat(p, "Ink", ell(0, mz - 0.01, w * 0.55, 0.05, 10, math.pi / 10), 0.004)
        flat(p, "Blush", ell(0, mz - 0.035, w * 0.35, 0.02, 8), 0.01, 0.006)
    elif kind == "grin":
        flat(p, "Ink", [(-w * 1.1, mz + 0.03), (w * 1.1, mz + 0.03), (w * 0.6, mz - 0.04), (-w * 0.6, mz - 0.04)], 0.004)
        flat(p, "Paper", [(-w * 0.9, mz + 0.025), (w * 0.9, mz + 0.025), (w * 0.8, mz + 0.0), (-w * 0.8, mz + 0.0)], 0.01, 0.006)
    elif kind == "fang":
        stroke(p, "Ink", [(-w * 1.1, mz + 0.02), (-w * 0.3, mz - 0.01), (w * 0.3, mz - 0.01), (w * 1.1, mz + 0.02)], 0.024, 0.024, 0.004)
        flat(p, "Paper", [(w * 0.35, mz - 0.02), (w * 0.6, mz - 0.01), (w * 0.47, mz - 0.075)], 0.008, 0.008)
    elif kind == "beard":
        pass


FACES = {
    "FaceKind": dict(w=0.15, h=0.2, tilt=-0.05, brow_angle=-0.25, brow_t=0.04, mouth="smile", blush=True),
    "FaceGruff": dict(w=0.15, h=0.12, lid=0.85, tilt=0.12, brow_angle=0.55, brow_t=0.075, brow_gap=0.05, iris=0.7, lash_w=0.06, flick=0.0, mouth="frown", scar=True, w_mouth=0.1),
    "FaceSly": dict(w=0.15, h=0.16, lid=0.62, tilt=0.18, brow_angle=0.05, brow_raise=1, look=0.03, mouth="smirk", flick=0.08),
    "FaceElder": dict(w=0.13, h=0.13, lid=0.8, tilt=-0.15, brow_angle=-0.35, brow_t=0.06, brow_w=0.2, iris=0.7, flick=0.0, mouth="flat", wrinkle=True, lower=False),
    "FaceBright": dict(w=0.16, h=0.23, z=-0.08, brow_angle=-0.15, brow_t=0.035, iris=0.82, mouth="open", blush=True, flick=0.07),
    "FaceSharp": dict(w=0.16, h=0.13, tilt=0.28, lid=0.9, brow_angle=0.35, brow_t=0.05, brow_gap=0.06, iris=0.66, flick=0.1, lash_w=0.065, mouth="flat"),
    "FaceSerene": dict(closed=True, w=0.14, h=0.1, smile=1, lash=True, brow_angle=-0.2, brow_t=0.035, mouth="smile", blush=True),
    "FaceFierce": dict(w=0.16, h=0.16, tilt=0.2, brow_angle=0.6, brow_t=0.06, brow_gap=0.05, iris=0.68, mouth="fang", flick=0.09, lash_w=0.065),
    "FaceWeary": dict(w=0.14, h=0.15, lid=0.6, tilt=-0.2, brow_angle=-0.45, brow_t=0.045, mouth="flat", look=-0.02, lower=False, bags=True),
    "FaceGrin": dict(closed=True, w=0.15, h=0.1, smile=1.4, brow_angle=-0.1, brow_t=0.05, mouth="grin", w_mouth=0.11),
}


def make_face(name, spec):
    def fn():
        p = Piece(name)
        p.on = "Head"
        for s in (-1, 1):
            anime_eye(p, s, spec)
            if spec.get("blush"):
                flat(p, "Blush", ell(s * 0.31, HC.z - 0.25, 0.09, 0.035, 10), 0.003, 0.006)
            if spec.get("wrinkle"):
                stroke(p, "Ink", [(s * 0.37, HC.z - 0.08), (s * 0.43, HC.z - 0.16)], 0.014, 0.008, 0.004)
                stroke(p, "Ink", [(s * 0.13, HC.z - 0.24), (s * 0.18, HC.z - 0.34)], 0.014, 0.008, 0.004)
            if spec.get("bags"):
                stroke(p, "Ink", [(s * 0.17, HC.z - 0.23), (s * 0.25, HC.z - 0.25), (s * 0.33, HC.z - 0.23)], 0.012, 0.012, 0.004)
        if spec.get("scar"):
            stroke(p, "Ink", [(0.2, HC.z + 0.2), (0.27, HC.z + 0.02), (0.34, HC.z - 0.18)], 0.02, 0.014, 0.022)
        stroke(p, "Ink", [(0.012, HC.z - 0.17), (-0.012, HC.z - 0.2)], 0.018, 0.012, 0.004)
        mouth(p, spec.get("mouth", "flat"), w=spec.get("w_mouth", 0.07))
        return p
    fn.__name__ = name
    return fn


# ---------------------------------------------------------------- hair v2: rounded-box cap and chunky blade clumps
def S(w, e):
    return math.copysign(abs(w) ** e, w)


HAIR_HALF = Vector((HH.x + 0.1, HH.y + 0.1, HH.z + 0.14))


def cap_point(theta, phi, grow=0.0, half=None):
    """rounded box around the head; theta 0 = front (-y), phi 0 = top"""
    h = (half or HAIR_HALF) + Vector((grow, grow, grow))
    e = 0.45
    return HC + Vector((h.x * S(math.sin(phi), e) * S(math.sin(theta), e), -h.y * S(math.sin(phi), e) * S(math.cos(theta), e), h.z * S(math.cos(phi), e) + 0.04))


def cap_normal(theta, phi):
    return Vector((math.sin(phi) * math.sin(theta), -math.sin(phi) * math.cos(theta), math.cos(phi))).normalized()


def cap2(p, mat="Hair", hairline=0.95, nape=2.2, side=1.75, grow=0.0, half=None, back=7):
    """the hair shell: open over the face below the hairline (phi), down to the nape at the back"""
    def P(u, v):
        th = (u - 0.5) * TAU
        return cap_point(th, 0.03 + v * (nape - 0.03), grow, half)

    def keep(u, v):
        th = abs((u - 0.5) * TAU)
        phi = 0.03 + v * (nape - 0.03)
        if th < 0.95:
            return phi < hairline
        if th < 1.75:
            return phi < side
        return True
    p.sheet(mat, P, 28, 10, 0.05, closed=True, keep=keep)
    if back:
        for k in range(back):
            th = math.pi + (k - (back - 1) / 2) * (2.6 / back)
            root = cap_point(th, 0.35 + 0.25 * (k % 2), 0.01, half)
            pts, cur = [root], root
            for j in range(1, 5):
                phi = 0.35 + 0.25 * (k % 2) + j * (nape - 0.4) / 4
                q = cap_point(th + 0.06 * j * (1 if k % 2 else -1), min(phi, nape + 0.1), 0.03 + 0.03 * j, half)
                pts.append(q)
            blade(p, mat, pts, 0.2, 0.35, a0=cap_normal(th, 1.0), sides=5)


def blade(p, mat, pts, w0, thick=0.4, a0=None, tip=0.012, sides=4, part=None):
    """a chunky anime hair lock: wide flat root tapering to a point; a0 is the thin direction (out of the head)"""
    n = len(pts)
    radii = [max(tip, w0 * (1 - (i / (n - 1)) ** 1.3) + (0.15 * w0 if i == 0 else 0)) for i in range(n)]
    radii[0] = w0 * 0.85
    p.tube(mat, pts, radii, sides, squash=thick, a0=a0, part=part)


def lock(p, theta, phi, length, droop=0.6, out=0.12, w0=0.13, curl=0.0, thick=0.42, mat="Hair", sweep=0.0, steps=5, lift=0.0):
    """a lock rooted on the cap that follows the head then falls under gravity"""
    root = cap_point(theta, phi, -0.02)
    nrm = cap_normal(theta, phi)
    down = Vector((0, 0, -1))
    tang = (down - nrm * down.dot(nrm))
    if tang.length < 1e-4:
        tang = Vector((math.sin(theta), -math.cos(theta), 0))
    tang = tang.normalized()
    side = nrm.cross(tang).normalized()
    pts = [root]
    cur = root
    d = (tang + nrm * (out + lift)).normalized()
    seg = length / steps
    for k in range(1, steps + 1):
        d = (d + down * droop * 0.35 + side * sweep * 0.3 + nrm * (curl * 0.2)).normalized()
        cur = cur + d * seg
        pts.append(cur.copy())
    blade(p, mat, pts, w0, thick, a0=nrm)


def bangs(p, xs, z_tip=0.2, y_out=0.07, w0=0.12, lean=0.0, length=None, mat="Hair", seed=0, curve=0.25):
    """front fringe locks from the top-front edge down over the forehead"""
    for i, x in enumerate(xs):
        j = hsh(seed, i)
        top = Vector((x * 0.85, -HAIR_HALF.y + 0.12, HC.z + HAIR_HALF.z + 0.02))
        zt = HC.z + z_tip + (0.06 * j if length is None else 0) - (length or 0)
        tipx = x + lean + (x * curve)
        pts = [top, Vector((x * 0.95 + lean * 0.2, -HAIR_HALF.y - 0.01, HC.z + HAIR_HALF.z - 0.12)),
               Vector((x + lean * 0.6, -HH.y - y_out, (HC.z + HAIR_HALF.z - 0.12 + zt) / 2)), Vector((tipx, -HH.y - y_out * 0.7, zt))]
        blade(p, mat, pts, w0 * (1.25 + 0.35 * j), 0.36, a0=(0, -1, 0.3), sides=5)


def spike(p, root, direction, length, w0, mat="Hair", bend=(0, 0, 0), a0=None):
    d = V(direction).normalized()
    b = V(bend)
    pts = [V(root)]
    for k in range(1, 5):
        t = k / 4
        pts.append(V(root) + d * length * t + b * t * t)
    blade(p, mat, pts, w0, 0.55, a0=a0 or (d.cross(Vector((0, 0, 1))).cross(d) if abs(d.z) < 0.95 else Vector((0, -1, 0))))


def h2_swept():
    """short side-swept hair: one big lock across the brow, tidy sides"""
    p = Piece("HairSwept")
    p.on = "Head"
    cap2(p, hairline=0.75, nape=2.15)
    for i in range(7):
        bangs(p, [-0.4 + i * 0.13], z_tip=0.2 - 0.03 * i, lean=0.18, w0=0.13, seed=i, curve=0.1)
    for s in (-1, 1):
        for k in range(3):
            lock(p, s * (1.45 + k * 0.35), 1.3, 0.38, droop=0.5, w0=0.13, sweep=-s * 0.2)
    for k in range(5):
        lock(p, math.pi + (k - 2) * 0.4, 1.6, 0.35, droop=0.4, w0=0.14)
    for k in range(3):
        lock(p, (k - 1) * 0.5 + 0.2, 0.25, 0.4, droop=-0.1, out=0.5, w0=0.12, lift=0.2)
    return p


def h2_twintails():
    p = Piece("HairTwinTails")
    p.on = "Head"
    cap2(p, hairline=0.85, nape=2.2)
    bangs(p, [-0.36, -0.13, 0.1, 0.34], z_tip=0.16, w0=0.12, seed=21)
    for s in (-1, 1):
        lock(p, s * 1.3, 1.25, 0.75, droop=0.9, w0=0.15, out=0.05)
        base = HC + Vector((s * 0.62, 0.22, 0.5))
        p.lathe("C3", [(0, -0.12), (0.14, -0.09), (0.15, 0.09), (0, 0.12)], 8, T(*base) @ roty(s * 1.2))
        main = [base + Vector((s * 0.1, 0, 0.02)), base + Vector((s * 0.3, 0.08, -0.15)), base + Vector((s * 0.42, 0.14, -0.65)),
                base + Vector((s * 0.4, 0.12, -1.25)), base + Vector((s * 0.3, 0.06, -1.8)), base + Vector((s * 0.22, 0.02, -2.1))]
        p.tube("Hair", main, [0.15, 0.24, 0.27, 0.22, 0.12, 0.02], 8)
        for k, (dy, dx) in enumerate(((-0.18, 0.08), (0.2, 0.05), (0.0, 0.22))):
            pts = [q + Vector((s * dx * (0.4 + i * 0.15), dy * min(i, 2) * 0.6, 0.05)) for i, q in enumerate(main[1:])]
            pts[-1] = pts[-1] + Vector((s * 0.1 * (k - 1), 0, 0.3))
            blade(p, "Hair", pts, 0.18, 0.45, a0=(s, dy * 3, 0), sides=5)
        p.ring("Trim", base + Vector((s * 0.12, 0, 0)), (s, 0, -0.2), 0.16, 0.035, seg=8, sides=3)
    return p


def h2_flowing():
    p = Piece("HairFlowing")
    p.on = "Head"
    cap2(p, hairline=0.85, nape=2.3)
    bangs(p, [-0.36, -0.16, 0.0, 0.16, 0.36], z_tip=0.14, w0=0.13, seed=31, curve=0.35)
    for s in (-1, 1):
        for k in range(3):
            lock(p, s * (1.05 + k * 0.25), 1.15, 1.7 - k * 0.2, droop=1.2, w0=0.2, out=0.1 + 0.05 * k, sweep=s * 0.1 * k, steps=6)
    for k in range(9):
        th = math.pi + (k - 4) * 0.28
        lock(p, th, 1.4 + 0.1 * (k % 2), 2.6 - abs(k - 4) * 0.15, droop=1.5, w0=0.22, out=0.12, sweep=(k - 4) * 0.02, steps=6)
    return p


def h2_spiky():
    """swept-back anime spikes (Cindren)"""
    p = Piece("HairSpikyBack")
    p.on = "Head"
    cap2(p, hairline=0.7, nape=2.0)
    for i in range(11):
        th = (i - 5) / 5 * 1.9
        phi = 0.55 + 0.15 * (i % 2)
        root = cap_point(th, phi, -0.03)
        d = cap_normal(th, phi) * 0.5 + Vector((0, 1.0, 0.25))
        spike(p, root, d, 0.85 + 0.3 * hsh(41, i), 0.2, bend=(0, 0.1, -0.15))
    for i in range(7):
        th = math.pi + (i - 3) * 0.45
        root = cap_point(th, 1.3, -0.03)
        spike(p, root, cap_normal(th, 1.3) + Vector((0, 0.6, -0.5)), 0.6, 0.18, bend=(0, 0, -0.1))
    bangs(p, [-0.3, 0.05, 0.32], z_tip=0.32, w0=0.11, seed=42, curve=0.6)
    for s in (-1, 1):
        lock(p, s * 1.35, 1.2, 0.4, droop=0.3, w0=0.12)
    return p


def h2_topknot():
    """tight cap with a samurai top knot and two face-framing locks"""
    p = Piece("HairTopKnot")
    p.on = "Head"
    cap2(p, hairline=0.7, nape=2.1, grow=-0.02)
    c = HC + Vector((0, 0.15, HAIR_HALF.z + 0.12))
    p.lathe("Hair", [(0, -0.12), (0.2, -0.08), (0.22, 0.08), (0.14, 0.22), (0, 0.27)], 8, T(*c) @ rotx(-0.3))
    p.ring("C3", c + Vector((0, 0, -0.08)), (0, -0.3, 1), 0.2, 0.04, seg=10, sides=4)
    spike(p, c + Vector((0, 0.08, 0.12)), (0, 1, 0.3), 0.5, 0.14, bend=(0, 0.1, -0.2))
    for s in (-1, 1):
        pts = [cap_point(s * 0.85, 0.75, -0.02), HC + Vector((s * 0.55, -0.68, 0.1)), HC + Vector((s * 0.6, -0.7, -0.25)), HC + Vector((s * 0.58, -0.66, -0.5))]
        blade(p, "Hair", pts, 0.1, 0.4, a0=(s * 0.5, -1, 0))
    return p


def h2_braid():
    p = Piece("HairBraid")
    p.on = "Head"
    cap2(p, hairline=0.85, nape=2.2)
    bangs(p, [-0.34, -0.12, 0.1, 0.3], z_tip=0.18, w0=0.13, seed=51, lean=-0.06)
    cur = HC + Vector((0, 0.72, -0.2))
    for k in range(9):
        r = 0.17 - k * 0.008
        p.lathe("Hair", [(0, -0.14), (r, -0.06), (r * 0.95, 0.07), (0, 0.15)], 6, T(cur.x + (0.04 if k % 2 else -0.04), cur.y, cur.z) @ roty(0.35 if k % 2 else -0.35))
        cur = cur + Vector((0, 0.03 - k * 0.004, -0.21))
    p.ring("C3", cur + Vector((0, 0, 0.14)), (0, 0, 1), 0.1, 0.04, seg=8, sides=3)
    spike(p, cur + Vector((0, 0, 0.1)), (0, 0.1, -1), 0.4, 0.12)
    for s in (-1, 1):
        lock(p, s * 1.25, 1.2, 0.8, droop=1.0, w0=0.11)
    return p


def h2_mane():
    """wild big mane (Felyn, hunters)"""
    p = Piece("HairMane")
    p.on = "Head"
    cap2(p, hairline=0.8, nape=2.25, grow=0.04)
    bangs(p, [-0.42, -0.25, -0.08, 0.1, 0.27, 0.44], z_tip=0.18, w0=0.13, seed=61, curve=0.4)
    for k in range(14):
        th = 0.9 + k / 13 * (TAU - 1.8)
        phi = 0.9 + 0.35 * (k % 3) / 2
        lock(p, th, phi, 1.0 + 0.4 * hsh(62, k), droop=0.55, out=0.45, w0=0.17, curl=0.4 * (1 if k % 2 else -1), steps=5)
    for k in range(5):
        lock(p, (k - 2) * 0.5, 0.35, 0.45, droop=-0.2, out=0.6, w0=0.14, lift=0.3)
    return p


def h2_bob():
    """short bob with blunt bangs"""
    p = Piece("HairBob")
    p.on = "Head"
    cap2(p, hairline=0.85, nape=2.2, grow=0.02)
    bangs(p, [-0.42 + i * 0.12 for i in range(8)], z_tip=0.2, w0=0.1, seed=71, curve=0.0)
    for k in range(12):
        th = 1.0 + k / 11 * (TAU - 2.0)
        lock(p, th, 1.35, 0.55, droop=0.5, out=0.15, w0=0.15, curl=0.5, steps=4)
    return p


def h2_shaggy():
    """shaggy violet hair, a long lock over one eye (Noxling)"""
    p = Piece("HairShaggy")
    p.on = "Head"
    cap2(p, hairline=0.8, nape=2.25, grow=0.03)
    bangs(p, [-0.35, -0.15, 0.15, 0.35], z_tip=0.2, w0=0.12, seed=81, curve=0.3)
    pts = [Vector((0.1, -0.6, HC.z + 0.62)), Vector((0.2, -0.68, HC.z + 0.35)), Vector((0.3, -0.7, HC.z + 0.05)), Vector((0.35, -0.68, HC.z - 0.15))]
    blade(p, "Hair", pts, 0.16, 0.4, a0=(0, -1, 0.2))
    for k in range(12):
        th = 1.0 + k / 11 * (TAU - 2.0)
        lock(p, th, 1.25 + 0.2 * (k % 2), 0.75 + 0.25 * hsh(82, k), droop=0.6, out=0.25, w0=0.15, curl=0.3 * (1 if k % 3 else -1), steps=4)
    for k in range(4):
        lock(p, (k - 1.5) * 0.7, 0.3, 0.4, droop=0.2, out=0.5, w0=0.13, lift=0.2, sweep=0.5)
    return p


def h2_crop():
    """short neat crop with a small quiff"""
    p = Piece("HairCrop")
    p.on = "Head"
    cap2(p, hairline=0.62, nape=2.05, grow=-0.02)
    for i in range(5):
        x = -0.3 + i * 0.15
        spike(p, Vector((x, -0.5, HC.z + 0.62)), (x * 0.3, -0.6, 0.6), 0.32, 0.12, bend=(0, -0.05, -0.08))
    for s in (-1, 1):
        lock(p, s * 1.4, 1.35, 0.2, droop=0.2, w0=0.12)
    return p


def h2_goggles():
    """brow goggles sized to sit over the v2 hair volume"""
    p = Piece("GogglesUp")
    p.on = "Head"
    z = HC.z + 0.5
    hx, hy = HAIR_HALF.x + 0.03, HAIR_HALF.y + 0.03
    p.band("Leather", Vector((0, 0.04, 0)), hx, hy, z - 0.07, z + 0.07, thick=0.04, n=4.5, sides=20)
    for s in (-1, 1):
        M = T(s * 0.26, -hy - 0.04, z + 0.04) @ rotx(math.pi / 2 - 0.35)
        p.lathe("Trim", [(0.15, -0.1), (0.19, -0.06), (0.19, 0.09), (0.15, 0.11), (0, 0.11)], 10, M)
        p.lathe("Glow", [(0, 0.1), (0.14, 0.11), (0, 0.15)], 10, M)
    p.box("Trim", (0.18, 0.06, 0.06), (0, -hy - 0.06, z + 0.04))
    return p


def h2_circlet():
    """a fine circlet over the v2 hair with a leaf brow jewel"""
    p = Piece("CircletHigh")
    p.on = "Head"
    z = HC.z + 0.42
    p.band("Trim", Vector((0, 0.02, 0)), HAIR_HALF.x + 0.02, HAIR_HALF.y + 0.02, z - 0.04, z + 0.04, thick=0.03, n=4.5, sides=20)
    p.slab("Trim", [(0, -0.12), (0.12, 0.02), (0, 0.22), (-0.12, 0.02)], 0.04, M=T(0, -HAIR_HALF.y - 0.06, z + 0.02), bevel=0.01)
    p.lathe("Glow", [(0, -0.05), (0.06, 0), (0, 0.05)], 6, T(0, -HAIR_HALF.y - 0.1, z + 0.04))
    for s in (-1, 1):
        p.slab("Trim", [(0, -0.05), (0.2, 0.0), (0.32, 0.14), (0.12, 0.05)], 0.03, M=T(s * 0.2, -HAIR_HALF.y - 0.05, z) @ Matrix.Scale(s, 4, Vector((1, 0, 0))))
    return p


# ---------------------------------------------------------------- race features as real meshes
def horn(p, mat, root, pts_dir, r0, ridges=0, sides=7):
    pts = [V(root)] + [V(root) + V(d) for d in pts_dir]
    n = len(pts)
    radii = [r0 * (1 - (i / (n - 1)) ** 1.1) + 0.012 for i in range(n)]
    p.tube(mat, pts, radii, sides)
    for k in range(ridges):
        t = (k + 1) / (ridges + 1) * 0.7
        i = int(t * (n - 1))
        a, b = pts[i], pts[min(i + 1, n - 1)]
        c = a.lerp(b, (t * (n - 1)) % 1)
        p.ring(mat, c, (b - a).normalized(), radii[i] * 0.95, 0.025, seg=sides, sides=3)


def r2_horns_sweep():
    """Cindren: short dark horns curving up and back from the temples, ridged"""
    p = Piece("HornsSweep")
    p.on = "Head"
    for s in (-1, 1):
        root = HC + Vector((s * 0.42, -0.12, 0.52))
        horn(p, "Horn", root, [(s * 0.12, 0.05, 0.22), (s * 0.2, 0.22, 0.42), (s * 0.2, 0.48, 0.55), (s * 0.15, 0.75, 0.58)], 0.15, ridges=3)
    return p


def r2_horns_ram():
    """Noxling: horns rising from the temples, curling back, down behind the ear and forward to the cheek"""
    p = Piece("HornsRam")
    p.on = "Head"
    for s in (-1, 1):
        c = Vector((s * 0.8, 0.14, HC.z + 0.12))
        pts, rr = [], []
        for k in range(13):
            t = k / 12
            a = t * 1.55 * math.pi
            r = 0.46 - 0.24 * t
            pts.append(c + Vector((s * (0.0 + 0.3 * t - 0.12 * (1 - t) ** 3), r * math.sin(a), r * math.cos(a))))
            rr.append(0.19 * (1 - t) + 0.025)
        p.tube("Horn", pts, rr, 7)
        for k in (2, 4, 6, 8):
            d = (pts[k + 1] - pts[k - 1]).normalized()
            p.ring("Horn", pts[k], d, rr[k] * 0.98, 0.022, seg=7, sides=3)
    return p


def r2_horns_bull():
    """Terran helm horns: big forward-up bull horns at the helm sides"""
    p = Piece("HornsBull")
    p.on = "Head"
    for s in (-1, 1):
        root = HC + Vector((s * 0.72, 0.0, 0.3))
        horn(p, "Horn", root, [(s * 0.25, -0.02, 0.05), (s * 0.48, -0.08, 0.25), (s * 0.58, -0.15, 0.58), (s * 0.5, -0.2, 0.85)], 0.17, ridges=2, sides=8)
        p.ring("Trim", root + Vector((s * 0.12, 0, 0.02)), (s, 0, 0.2), 0.17, 0.035, seg=8, sides=3)
    return p


def r2_coral():
    """Undra antler-coral crown: a band of coral with branching tines and glowing buds"""
    p = Piece("CoralCrown")
    p.on = "Head"
    z = HC.z + HAIR_HALF.z - 0.06
    for s in (-1, 1):
        for j, (x, ang, ln) in enumerate(((0.3, 0.3, 0.8), (0.52, 0.8, 0.6))):
            root = Vector((s * x, -0.25 + j * 0.15, z))
            d = Vector((s * math.sin(ang), 0.1, math.cos(ang))).normalized()
            main = [root, root + d * ln * 0.4 + Vector((0, 0.03, 0)), root + d * ln * 0.75 + Vector((s * 0.06, 0.06, 0)), root + d * ln + Vector((s * 0.15, 0.08, 0.02))]
            p.tube("Coral", main, [0.1, 0.08, 0.06, 0.03], 6)
            for k, t in enumerate((0.45, 0.75)):
                b0 = main[1].lerp(main[2], t)
                bd = Vector((s * (0.35 if k else -0.1), 0.05, 0.25)).normalized()
                b1 = b0 + bd * ln * 0.35
                p.tube("Coral", [b0, b0 + bd * ln * 0.18 + Vector((0, 0, 0.03)), b1], [0.055, 0.04, 0.02], 5)
                p.lathe("Glow", [(0, -0.06), (0.065, 0), (0, 0.065)], 6, T(*b1))
            p.lathe("Glow", [(0, -0.08), (0.085, 0), (0, 0.085)], 6, T(*main[-1]))
    p.band("Coral", Vector((0, 0.04, 0)), HAIR_HALF.x - 0.02, HAIR_HALF.y - 0.02, z - 0.06, z + 0.02, thick=0.04, n=4.5, sides=20, wob=0.06, seed=3)
    for k in range(5):
        a = (k - 2) * 0.32
        p.lathe("Glow", [(0, -0.04), (0.04, 0), (0, 0.04)], 5, T(math.sin(a) * 0.62, -math.cos(a) * 0.62 + 0.04, z - 0.02))
    return p


def r2_ears_cat():
    """big anime cat ears: rounded triangle, thick rim, fluffy inner tufts"""
    p = Piece("EarsCatBig")
    p.on = "Head"
    for s in (-1, 1):
        base = HC + Vector((s * 0.36, 0.06, HAIR_HALF.z + 0.0))
        M = T(*base) @ roty(s * 0.32) @ rotx(-0.12)
        outline = [(-0.27, 0), (-0.22, 0.2), (-0.1, 0.45), (0.0, 0.58), (0.08, 0.5), (0.2, 0.25), (0.27, 0)]
        p.slab("Hair", outline, 0.16, M=M, bevel=0.03)
        inner = [(-0.17, 0.04), (-0.08, 0.3), (0.0, 0.42), (0.1, 0.28), (0.17, 0.04)]
        p.slab("Skin", inner, 0.03, M=M @ T(0, -0.085, 0))
        for k in range(3):
            p.lathe("Fur", [(0, 0), (0.05, 0.05), (0, 0.2 + 0.04 * k)], 4, M @ T(-0.08 + k * 0.08, -0.1, 0.04) @ rotx(-0.3))
    return p


def r2_ears_elf():
    """long elf ears that read as small wing tips, swept back"""
    p = Piece("EarsElfLong")
    p.on = "Head"
    for s in (-1, 1):
        M = T(s * (HH.x - 0.02), 0.04, HC.z - 0.02) @ Matrix.Scale(s, 4, Vector((1, 0, 0))) @ rotz(0.45) @ roty(-0.12)
        p.slab("Skin", [(0.0, -0.2), (0.12, -0.2), (0.4, 0.05), (0.95, 0.52), (0.3, 0.2), (0.0, 0.16)], 0.08, M=M, bevel=0.02)
        p.slab("Blush", [(0.06, -0.1), (0.3, 0.04), (0.7, 0.36), (0.25, 0.13), (0.06, 0.08)], 0.02, M=M @ T(0, -0.045, 0))
    return p


def r2_tail_cat():
    """a long curving cat tail with a fluffy cream tip"""
    p = Piece("TailCat")
    p.on = "LowerTorso"
    pts, rr = [], []
    for i in range(12):
        t = i / 11
        pts.append(Vector((-0.3 * math.sin(t * 2.6), LH.y + 0.05 + 0.85 * t, LC.z - 0.05 - 0.95 * t + 1.9 * t * t)))
        rr.append(0.13 - 0.02 * t)
    p.tube("Hair", pts, rr, 8)
    d = (pts[-1] - pts[-2]).normalized()
    tipc = pts[-1] + d * 0.12
    p.lathe("Fur", [(0, -0.18), (0.15, -0.1), (0.17, 0.05), (0.1, 0.18), (0, 0.24)], 8, T(*tipc) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    p.ring("Trim", pts[8], (pts[9] - pts[7]).normalized(), 0.13, 0.035, seg=8, sides=3)
    return p


def r2_lute():
    """the Melodin lute slung across the back: bowl-backed pear body, rose, bent pegbox, strings, strap"""
    p = Piece("LuteBack")
    p.on = "UpperTorso"
    c = Vector((0.2, UH.y + 0.3, UC.z - 0.4))
    ax = Vector((-0.5, 0, 1)).normalized()
    yv = Vector((0, 1, 0))
    xv = yv.cross(ax)
    R = Matrix((xv, yv, ax)).transposed().to_4x4()
    M = T(*c) @ R @ Matrix.Scale(0.42, 4, Vector((0, 1, 0)))
    p.lathe("Wood", [(0, -0.62), (0.32, -0.55), (0.48, -0.3), (0.5, -0.05), (0.4, 0.25), (0.22, 0.48), (0.08, 0.62)], 14, M)
    face = c - yv * 0.215
    p.ring("Trim", face + ax * 0.08, yv, 0.13, 0.025, seg=12, sides=3)
    p.lathe("Ink", [(0, 0), (0.11, 0), (0, 0.01)], 10, T(*(face + ax * 0.08 - yv * 0.005)) @ rotx(math.pi / 2))
    p.box("Trim", (0.3, 0.05, 0.07), face - ax * 0.32 - yv * 0.02, R=R.to_3x3())
    neck0 = c + ax * 0.5 - yv * 0.08
    neck1 = c + ax * 1.4 - yv * 0.08
    p.tube("Wood", [neck0, neck1], [0.085, 0.07], 6)
    p.tube("Ink", [neck0 - yv * 0.07, neck1 - yv * 0.06], [0.05, 0.045], 4, squash=0.35, a0=(0, 1, 0))
    head1 = neck1 + (ax + yv * 1.1).normalized() * 0.42
    p.tube("Trim", [neck1, head1], [0.085, 0.06], 5)
    for k in range(3):
        q = neck1.lerp(head1, 0.25 + k * 0.3)
        p.tube("Trim", [q + xv * 0.13, q - xv * 0.13], [0.025, 0.025], 4)
    for k in range(4):
        dx = xv * (k - 1.5) * 0.045
        p.tube("Paper", [face - ax * 0.32 - yv * 0.05 + dx, neck1 - yv * 0.11 + dx * 0.6], [0.008, 0.008], 3)
    for yy in (-UH.y - 0.06, UH.y + 0.06):
        sgn = 1 if yy > 0 else -1
        p.tube("Leather", [Vector((-0.72, yy, UC.z + 0.86)), Vector((0.05, yy + sgn * 0.05, UC.z + 0.1)), Vector((0.82, yy, UC.z - 0.72))], [0.07, 0.07, 0.07], 4, squash=0.3, a0=(0, 1, 0))
    return p


# ---------------------------------------------------------------- garments v2
def t2_kimono():
    """Moonmere wrap kimono: crossed collar band, wide obi with a back knot, long skirt, hanging sleeves"""
    p = Piece("Kimono")
    p.on = "UpperTorso"
    torso_shell(p, "C1", UC.z - 0.85, UC.z + 0.85, grow=0.06)
    for s in (-1, 1):
        p.slab("C3", [(-0.1, 0), (0.08, 0), (0.62, 1.72), (0.42, 1.74)], 0.04, M=T(0, -UH.y - 0.09, UC.z - 0.86) @ Matrix.Scale(s, 4, Vector((1, 0, 0))))
    p.slab("Trim", [(-0.02, 0), (0.06, 0), (0.56, 1.6), (0.5, 1.62)], 0.02, M=T(0, -UH.y - 0.115, UC.z - 0.8))
    p.band("C2", Vector((0, 0, 0)), UH.x + 0.1, UH.y + 0.1, UC.z - 0.85, UC.z - 0.42, thick=0.05)
    p.band("Trim", Vector((0, 0, 0)), UH.x + 0.14, UH.y + 0.14, UC.z - 0.66, UC.z - 0.6, thick=0.02)
    kc = Vector((0, UH.y + 0.22, UC.z - 0.6))
    for s in (-1, 1):
        p.slab("C2", [(0, -0.2), (0.45, -0.32), (0.5, 0.3), (0, 0.2)], 0.1, M=T(*kc) @ Matrix.Scale(s, 4, Vector((1, 0, 0))), bevel=0.03)
        p.slab("C2", [(-0.1, 0), (0.1, 0), (0.18 * s, -0.75), (0.0, -0.7)], 0.06, M=T(*(kc + Vector((s * 0.15, 0.02, -0.15)))))
    p.box("C2", (0.3, 0.24, 0.42), kc + Vector((0, 0.02, 0)), bevel=0.05)
    p.on = "LowerTorso"

    def P(u, v):
        t = u * TAU - math.pi / 2
        z = LC.z + 0.22 - v * 2.2
        fl = 1 + 0.18 * v
        x, y = rbox(t, (LH.x + 0.08) * fl, (LH.y + 0.1) * fl, 3.5)
        return Vector((x, y, z))
    p.sheet("C1", P, 28, 4, 0.05, closed=True, keep=lambda u, v: not (u < 0.03 or u > 0.97) or v < 0.3)
    p.sheet("C3", lambda u, v: Vector((0.05 + 0.25 * u * v, -LH.y - 0.2 - 0.05 * v, LC.z + 0.2 - v * 2.15)), 2, 4, 0.04)
    for s in (-1, 1):
        part = "LeftLowerArm" if s > 0 else "RightLowerArm"
        ac = B(part)[0]

        def Ps(u, v, ac=ac, s=s):
            a = u * TAU
            r = 0.62 + 0.25 * v
            return Vector((ac.x + math.cos(a) * r * 0.95, ac.y + math.sin(a) * r * 0.85 + 0.12 * v, ac.z + 0.7 - v * 1.35 - 0.25 * v * max(0, math.sin(a))))
        p.sheet("C1", Ps, 14, 3, 0.04, closed=True, part=part)
        p.band("C3", Vector((ac.x, ac.y + 0.12, 0)), 0.85 * 0.95, 0.87 * 0.85, ac.z - 0.68, ac.z - 0.56, thick=0.03, part=part, n=2.0, sides=14)
    return p


def t2_dress():
    """Melodin dress: fitted bodice with lacing, puffed sleeves, two ruffled tiers, a bow at the back"""
    p = Piece("Dress")
    p.on = "UpperTorso"
    torso_shell(p, "C1", UC.z - 0.85, UC.z + 0.72, grow=0.05)
    p.sheet("C2", lambda u, v: Vector((math.sin((u - 0.5) * 4.0) * (0.6 + 0.05 * v), math.cos((u - 0.5) * 4.0) * (0.45 + 0.04 * v) + 0.04, UC.z + 0.66 + v * 0.14)), 12, 1, 0.05)
    for k in range(4):
        z = UC.z - 0.6 + k * 0.3
        p.tube("Trim", [(-0.16, -UH.y - 0.09, z), (0.16, -UH.y - 0.09, z + 0.15)], [0.02, 0.02], 3)
        p.tube("Trim", [(0.16, -UH.y - 0.09, z), (-0.16, -UH.y - 0.09, z + 0.15)], [0.02, 0.02], 3)
    p.slab("C2", [(-0.3, 0), (0.3, 0), (0.18, 1.35), (-0.18, 1.35)], 0.03, M=T(0, -UH.y - 0.07, UC.z - 0.82))
    for s in (-1, 1):
        part = "LeftUpperArm" if s > 0 else "RightUpperArm"
        ac = B(part)[0]
        p.lathe("C1", [(0.3, -0.35), (0.6, -0.25), (0.66, 0.05), (0.55, 0.32), (0.2, 0.42)], 10, T(ac.x + s * 0.03, ac.y, ac.z + 0.25), part=part)
        p.ring("C2", Vector((ac.x + s * 0.03, ac.y, ac.z - 0.1)), (0, 0, 1), 0.56, 0.045, seg=12, sides=4, tilt=Vector((1, 0, 0)), part=part)
    bc = Vector((0, UH.y + 0.12, UC.z - 0.75))
    for s in (-1, 1):
        p.slab("C2", [(0, -0.05), (0.42, -0.25), (0.45, 0.25), (0, 0.05)], 0.08, M=T(*bc) @ Matrix.Scale(s, 4, Vector((1, 0, 0))), bevel=0.025)
        p.slab("C2", [(-0.07, 0), (0.07, 0), (0.2 * s + 0.07, -1.0), (0.2 * s - 0.07, -0.95)], 0.05, M=T(*(bc + Vector((s * 0.08, 0.02, -0.05)))))
    p.box("Trim", (0.18, 0.12, 0.18), bc, bevel=0.04)
    p.on = "LowerTorso"
    for tier, (z0, ln, fl, mat, n) in enumerate(((LC.z + 0.2, 1.2, 0.4, "C1", 9), (LC.z - 0.8, 1.15, 0.45, "C1", 11))):
        def P(u, v, z0=z0, ln=ln, fl=fl, n=n, tier=tier):
            t = u * TAU - math.pi / 2
            z = z0 - v * ln
            k = 1 + tier * 0.32 + fl * v
            x, y = rbox(t, (LH.x + 0.08) * k, (LH.y + 0.1) * k, 2.6)
            r = 1 + 0.06 * math.sin(u * TAU * n) * v
            return Vector((x * r, y * r, z))
        p.sheet(mat, P, 36, 3, 0.045, closed=True)
        z1 = z0 - ln

        def Pt(u, v, z1=z1, fl=fl, n=n, tier=tier):
            t = u * TAU - math.pi / 2
            k = 1 + tier * 0.32 + fl + 0.04
            x, y = rbox(t, (LH.x + 0.08) * k, (LH.y + 0.1) * k, 2.6)
            r = 1 + 0.06 * math.sin(u * TAU * n)
            return Vector((x * r, y * r, z1 + 0.14 - v * 0.17))
        p.sheet("C2", Pt, 36, 1, 0.035, closed=True)
    p.band("Trim", Vector((0, 0, 0)), LH.x + 0.1, LH.y + 0.12, LC.z + 0.05, LC.z + 0.16, thick=0.03)
    return p


def t2_tunic():
    """Elderwood tunic: leaf-cut hem, high wrap collar, diagonal belt with a leaf clasp"""
    p = Piece("TunicLeaf")
    p.on = "UpperTorso"
    torso_shell(p, "C1", UC.z - 0.85, UC.z + 0.85, grow=0.055)
    p.sheet("C2", lambda u, v: Vector((math.sin((u - 0.5) * 4.6) * (0.56 + 0.12 * v), math.cos((u - 0.5) * 4.6) * (0.42 + 0.1 * v) + 0.05, UC.z + 0.8 + v * 0.26)), 12, 1, 0.05)
    p.slab("C2", [(0, 0), (0.12, 0), (0.6, 1.0), (0.48, 1.05)], 0.035, M=T(-0.05, -UH.y - 0.085, UC.z + 0.0))
    p.tube("Leather", [(0.95, -UH.y - 0.08, UC.z + 0.85), (0.0, -UH.y - 0.1, UC.z - 0.05), (-0.95, -UH.y - 0.06, UC.z - 0.8)], [0.07, 0.07, 0.07], 4, squash=0.3, a0=(0, 1, 0))
    p.slab("Trim", [(0, -0.14), (0.09, 0), (0, 0.16), (-0.09, 0)], 0.04, M=T(0.05, -UH.y - 0.15, UC.z - 0.1), bevel=0.01)
    p.on = "LowerTorso"
    p.band("Leather", Vector((0, 0, 0)), LH.x + 0.08, LH.y + 0.08, LC.z - 0.05, LC.z + 0.12, thick=0.05)
    for i in range(10):
        a = i / 10 * TAU
        nx, ny = math.sin(a), -math.cos(a)
        x, y = rbox(a - math.pi / 2, LH.x + 0.12, LH.y + 0.14, 4)
        x, y = -y if False else x, y
        cx, cy = math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)
        px, py = rbox(a - math.pi / 2, LH.x + 0.12, LH.y + 0.14, 4)
        R = rotz(math.atan2(py, px) - math.pi / 2)
        tilt = 0.18
        M = T(px, py, LC.z) @ R @ rotx(-tilt)
        mat = "C1" if i % 2 else "C2"
        p.slab(mat, [(-0.34, 0.05), (0.34, 0.05), (0.26, -0.7), (0.0, -1.05), (-0.26, -0.7)], 0.035, M=M @ T(0, 0.02 * (i % 2), 0))
    return p


# ---------------------------------------------------------------- job props v2
def p2_broom():
    p = Piece("Broom")
    p.on = "RightHand"
    c = RHc + Vector((0, -0.1, -0.1))
    p.tube("Wood", [c + Vector((0, 0.05, 1.9)), c + Vector((0, -0.05, -1.1))], [0.06, 0.06], 6)
    b = c + Vector((0, -0.08, -1.1))
    p.lathe("Fur", [(0.08, 0.12), (0.2, -0.05), (0.32, -0.6), (0.3, -0.72), (0, -0.74)], 9, T(*b), sx=1.0)
    p.ring("C3", b + Vector((0, 0, 0.02)), (0, 0, 1), 0.13, 0.04, seg=9, sides=3)
    p.ring("C3", b + Vector((0, 0, -0.2)), (0, 0, 1), 0.23, 0.03, seg=9, sides=3)
    return p


def p2_pickaxe():
    p = Piece("Pickaxe")
    p.on = "RightHand"
    c = RHc + Vector((0, -0.05, 0))
    top = c + Vector((0, -0.25, 1.75))
    p.tube("Wood", [c + Vector((0, 0.05, -0.4)), top], [0.065, 0.06], 6)
    p.tube("Leather", [c + Vector((0, 0.02, -0.25)), c + Vector((0, -0.02, 0.15))], [0.08, 0.08], 6)
    d = Vector((0, -1, 0.14)).normalized()
    p.tube("Metal", [top - d * 0.75 + Vector((0, 0, -0.18)), top - d * 0.4 + Vector((0, 0, -0.04)), top, top + d * 0.4 + Vector((0, 0, -0.04)), top + d * 0.8 + Vector((0, 0, -0.2))], [0.015, 0.06, 0.1, 0.06, 0.015], 5, squash=0.7, a0=(1, 0, 0))
    p.box("Metal", (0.18, 0.18, 0.22), top, bevel=0.03)
    return p


def p2_hammer():
    p = Piece("SmithHammer")
    p.on = "RightHand"
    c = RHc + Vector((0, -0.05, 0))
    top = c + Vector((0, -0.25, 1.0))
    p.tube("Wood", [c + Vector((0, 0.05, -0.3)), top], [0.055, 0.05], 6)
    p.box("Metal", (0.24, 0.6, 0.24), top + Vector((0, 0.05, 0.05)), R=Matrix.Rotation(-0.24, 3, "X"), bevel=0.04)
    p.lathe("Metal", [(0, 0), (0.12, 0), (0.12, 0.08), (0, 0.1)], 6, T(*(top + Vector((0, -0.25, 0.1)))) @ rotx(math.pi / 2 - 0.24))
    p.tube("Leather", [c + Vector((0, 0.02, -0.2)), c + Vector((0, -0.02, 0.15))], [0.07, 0.07], 6)
    return p


def p2_crate():
    """a crate carried on the right shoulder"""
    p = Piece("Crate")
    p.on = "UpperTorso"
    c = Vector((-1.2, 0.05, UC.z + 1.25))
    R = Matrix.Rotation(0.12, 3, "Y")
    p.box("Wood", (1.15, 1.0, 0.85), c, R=R, bevel=0.03)
    for dz in (-0.3, 0.3):
        p.box("Trim", (1.2, 1.05, 0.1), c + R @ Vector((0, 0, dz)), R=R, bevel=0.015)
    for sx in (-1, 1):
        p.box("Trim", (0.1, 1.06, 0.88), c + R @ Vector((sx * 0.52, 0, 0)), R=R, bevel=0.015)
    for k in range(3):
        p.lathe("Glow" if k == 1 else "Paper", [(0, -0.1), (0.12, 0), (0, 0.1)], 6, T(*(c + R @ Vector((-0.3 + k * 0.3, 0, 0.47)))))
    return p


def p2_hoe():
    p = Piece("Hoe")
    p.on = "RightHand"
    c = RHc + Vector((0, -0.05, 0))
    top = c + Vector((0, -0.2, 2.0))
    p.tube("Wood", [c + Vector((0, 0.05, -0.5)), top], [0.055, 0.05], 6)
    p.slab("Metal", [(-0.2, 0), (0.2, 0), (0.24, -0.5), (-0.24, -0.5)], 0.04, M=T(*(top + Vector((0, -0.15, 0)))) @ rotx(-1.0), bevel=0.01)
    return p


def p2_bell():
    p = Piece("Handbell")
    p.on = "RightHand"
    c = RHc + Vector((0, -0.15, 0.0))
    p.tube("Wood", [c + Vector((0, 0, -0.1)), c + Vector((0, 0, 0.35))], [0.06, 0.06], 6)
    p.lathe("Trim", [(0, 0.85), (0.1, 0.85), (0.16, 0.75), (0.2, 0.5), (0.32, 0.35), (0.3, 0.33), (0, 0.38)], 10, T(*c) @ Matrix.Scale(1, 4))
    return p


def p2_sack():
    """a cloth sack slung over the left shoulder"""
    p = Piece("Sack")
    p.on = "UpperTorso"
    c = Vector((0.75, UH.y + 0.45, UC.z + 0.55))
    p.lathe("Wrap", [(0, -0.6), (0.4, -0.5), (0.52, -0.1), (0.45, 0.3), (0.18, 0.55), (0.1, 0.7), (0.18, 0.85), (0, 0.85)], 9, T(*c) @ rotx(0.4) @ roty(-0.3), sx=1.15)
    p.ring("Leather", c + Vector((0.1, 0.25, 0.6)), (0.3, 0.4, 1), 0.12, 0.03, seg=8, sides=3)
    p.tube("Leather", [Vector((0.7, -0.4, UC.z + 0.92)), Vector((0.8, UH.y + 0.25, UC.z + 1.05))], [0.04, 0.04], 4)
    return p


V2_FN = [make_face(k, v) for k, v in FACES.items()] + [
    h2_goggles, h2_circlet, h2_swept, h2_twintails, h2_flowing, h2_spiky, h2_topknot, h2_braid, h2_mane, h2_bob, h2_shaggy, h2_crop,
    r2_horns_sweep, r2_horns_ram, r2_horns_bull, r2_coral, r2_ears_cat, r2_ears_elf, r2_tail_cat, r2_lute,
    t2_kimono, t2_dress, t2_tunic, p2_broom, p2_pickaxe, p2_hammer, p2_crate, p2_hoe, p2_bell, p2_sack]


PIECES_FN = [h_hoodscarf, h_cowl, h_magehat, h_helm, h_circlet, h_bakercap, h_strawhat, h_headwrap, h_goggles,
             r_messy, r_long, r_bun, r_ponytail, r_spiky, r_braids, b_braided, b_short, e_elf, e_cat,
             t_vest, t_harness, t_chains, t_breastplate, t_pauldrons, t_pauldron_big, t_apron, t_robe, t_cloak, t_capelong, t_mantle,
             t_flowscarf, t_tabard, t_sash,
             w_studbelt, w_moonbelt, w_tattered, w_pouches, w_faulds,
             a_bracers, a_gauntlets, a_gloves, a_cuffs, l_boots, l_greaves, l_wraps,
             p_tome, p_lantern, p_tongs, p_peel, p_basket, p_rod, p_scroll, p_teapot, p_ladle,
             h_witchhat, h_tophat, t_longcoat, w_bucklebelt, t_orbcharm, f_soft, f_stern, f_closed, f_old] + V2_FN


def materials():
    out = {}
    for k in MATS:
        m = bpy.data.materials.new(k)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        col = [(c / 255) ** 2.2 for c in PREVIEW[k]] + [1]
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = SHINY.get(k, 0.7)
        b.inputs["Metallic"].default_value = 0.7 if k in SHINY else 0.0
        if k == "Glow":
            b.inputs["Emission Color"].default_value = col
            b.inputs["Emission Strength"].default_value = 2.0
        out[k] = m
    return out


def set_colour(mat, rgb, glow=False):
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = [(c / 255) ** 2.2 for c in rgb] + [1]
    b.inputs["Base Color"].default_value = col
    if glow:
        b.inputs["Emission Color"].default_value = col


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
MATOBJ = materials()
PARTS = {}
total = 0
for fn in PIECES_FN:
    pc = fn()
    pc.unify()
    PARTS[pc.name] = pc.objects(kit, MATOBJ)
    t = sum(x[5] for x in PARTS[pc.name])
    total += t
    print("  ", pc.name, t, "tris", len(PARTS[pc.name]), "meshes")
print("TOTAL TRIS", total, "PIECES", len(PARTS), "MESHES", sum(len(v) for v in PARTS.values()))

CASTFILE = json.load(open(os.path.join(HERE, "npc_cast.json")))
MOUNTS = CASTFILE["mounts"]
CAST = CASTFILE["cast"]
for tid, ch in CASTFILE.get("townsfolk", {}).items():
    ch["id"] = tid
for ch in CAST + list(CASTFILE.get("townsfolk", {}).values()):
    for w in ch.get("weapons", []):
        base = dict(MOUNTS[w["mount"]])
        base.update({k: v for k, v in w.items() if k != "mount"})
        w.clear()
        w.update(base)


# ---------------------------------------------------------------- preview: body, weapons, characters
def rmat(rx, ry, rz):
    """Roblox CFrame.Angles(rx, ry, rz) in degrees as a 3x3 in Roblox space"""
    return (Matrix.Rotation(math.radians(rx), 3, "X") @ Matrix.Rotation(math.radians(ry), 3, "Y") @ Matrix.Rotation(math.radians(rz), 3, "Z"))


C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))


def r2b_frame(pos, ang):
    R = C @ rmat(*ang) @ C.inverted()
    return Matrix.Translation(r2b(pos)) @ R.to_4x4()


def body_objects(coll, ch, mats):
    """the blocky body as boxes with the character's skin, shirt and pants colours"""
    obs = []
    wsc, hsc = ch.get("width", 1.0), ch.get("height", 1.0)
    for part, (c, h) in BODY.items():
        me = bpy.data.meshes.new("body_" + part)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.06, segments=2, affect="EDGES", clamp_overlap=True)
        for v in bm.verts:
            v.co = Vector((v.co.x * h.x * 2 * 0.98, v.co.y * h.y * 2 * 0.98, v.co.z * h.z * 2 * 0.98))
        bm.to_mesh(me)
        key = "skin" if part == "Head" or (part.endswith("Hand")) or (part.endswith("Arm") and ch.get("bare_arms")) else (
            "shirt" if "Torso" in part and part != "LowerTorso" or "Arm" in part else "pants")
        if part == "UpperTorso" and ch.get("bare_torso"):
            key = "skin"
        m = mats.setdefault(key + ch["id"], bpy.data.materials.new(key + ch["id"]))
        m.use_nodes = True
        set_colour(m, ch[key])
        me.materials.append(m)
        ob = bpy.data.objects.new(me.name, me)
        ob.location = c
        coll.objects.link(ob)
        obs.append(ob)
    # a face: two eyes and brows
    hc = BODY["Head"][0]
    for s in ():
        for nm, (sz, dz) in (("eye", ((0.1, 0.02, 0.16), 0.02)), ("brow", ((0.2, 0.02, 0.05), 0.2))):
            me = bpy.data.meshes.new(nm)
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            for v in bm.verts:
                v.co = Vector((v.co.x * sz[0], v.co.y * sz[1], v.co.z * sz[2]))
            bm.to_mesh(me)
            m = mats.setdefault("face", bpy.data.materials.new("face"))
            m.use_nodes = True
            set_colour(m, (30, 26, 28))
            me.materials.append(m)
            ob = bpy.data.objects.new(nm, me)
            ob.location = hc + Vector((s * 0.22, -0.585, dz))
            coll.objects.link(ob)
            obs.append(ob)
    for ob in obs:
        ob.scale = (wsc, wsc, hsc)
        ob.location = Vector((ob.location.x * wsc, ob.location.y * wsc, ob.location.z * hsc))
    return obs


WEAPONS = {}


def load_weapons():
    path = os.path.join(HERE, "out", "WeaponKit.fbx")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, axis_forward="-Z", axis_up="Y")
    for ob in set(bpy.data.objects) - before:
        name = ob.name.split(".")[0]
        if "__" in name:
            w, mat = name.split("__")[:2]
            ob.data.transform(ob.matrix_world)
            ob.matrix_world = Matrix.Identity(4)
            WEAPONS.setdefault(w, []).append((mat, ob))
            ob.hide_render = True
            for c in list(ob.users_collection):
                c.objects.unlink(ob)
            scene.collection.objects.link(ob)


WPAL = {
    "forge": {"Steel": (96, 92, 96), "Edge": (206, 200, 194), "Fuller": (58, 54, 56), "Metal": (84, 78, 76), "Trim": (232, 182, 84), "Grip": (44, 36, 34), "Wrap": (150, 36, 28), "Wood": (88, 60, 46), "Cloth": (150, 36, 28), "Gem": (190, 52, 34), "Glow": (214, 92, 36), "Stone": (86, 78, 80)},
    "moon": {"Steel": (200, 210, 228), "Edge": (236, 242, 252), "Fuller": (96, 92, 196), "Metal": (172, 180, 204), "Trim": (130, 118, 220), "Grip": (36, 40, 78), "Wrap": (172, 180, 204), "Wood": (62, 58, 74), "Cloth": (58, 104, 196), "Gem": (150, 136, 236), "Glow": (150, 206, 255), "Stone": (110, 116, 140)},
    "elder": {"Steel": (238, 230, 206), "Edge": (252, 248, 236), "Fuller": (214, 172, 84), "Metal": (222, 176, 80), "Trim": (250, 236, 196), "Grip": (74, 104, 58), "Wrap": (214, 172, 84), "Wood": (116, 88, 60), "Cloth": (92, 142, 64), "Gem": (126, 200, 170), "Glow": (255, 214, 120), "Stone": (138, 136, 118)},
    "aster": {"Steel": (196, 202, 208), "Edge": (238, 242, 244), "Fuller": (120, 130, 142), "Metal": (192, 146, 70), "Trim": (236, 228, 212), "Grip": (140, 47, 58), "Wrap": (70, 52, 40), "Wood": (87, 72, 58), "Cloth": (140, 47, 58), "Gem": (52, 151, 159), "Glow": (90, 222, 226), "Stone": (214, 204, 186)},
}


def auto_colour(ch, mat):
    """Skin and Blush follow the body skin unless the cast gives them (npc_looks.py does the same)"""
    sk = ch.get("skin")
    if not sk:
        return None
    if mat == "Skin":
        return sk
    if mat == "Blush":
        return [round(a + (b - a) * 0.4) for a, b in zip(sk, (226, 110, 110))]
    return None


EXTRA_DEFAULT = {"horns": "HornsSweep", "coral": "CoralCrown", "tail": "TailCat", "lute": "LuteBack"}


def extra_piece(e):
    """the kit piece and colours that carry a race extra (NpcRigService.extra does the same in game)"""
    name = e.get("piece") or EXTRA_DEFAULT.get(e.get("kind"), "")
    c = e.get("colour")
    cols = {"Horn": c, "Coral": c, "Hair": c, "Glow": e.get("glow"), "Fur": e.get("tip"), "Wood": e.get("wood"),
            "Trim": e.get("trim"), "Leather": e.get("strap")}
    return name, {k: v for k, v in cols.items() if v}


def character(ch, coll, x0):
    """everything one character wears, previewed at x offset x0"""
    mats = {}
    obs = body_objects(coll, ch, mats)
    wsc, hsc = ch.get("width", 1.0), ch.get("height", 1.0)
    for name in ch["wear"]:
        for mat, part, src, cen, size, tris in PARTS[name]:
            ob = src.copy()
            m = mats.get(mat + "_" + ch["id"])
            if not m:
                m = MATOBJ[mat].copy()
                rgb = ch["colours"].get(mat) or auto_colour(ch, mat) or PREVIEW[mat]
                set_colour(m, rgb, mat == "Glow")
                mats[mat + "_" + ch["id"]] = m
            ob.data = src.data.copy()
            ob.data.materials[0] = m
            ob.scale = (wsc, wsc, hsc)
            ob.hide_render = False
            coll.objects.link(ob)
            obs.append(ob)
    for e in ch.get("extras", []):
        name, cols = extra_piece(e)
        for mat, part, src, cen, size, tris in PARTS.get(name, []):
            ob = src.copy()
            m = MATOBJ[mat].copy()
            set_colour(m, cols.get(mat) or ch["colours"].get(mat) or PREVIEW[mat], mat == "Glow")
            ob.data = src.data.copy()
            ob.data.materials[0] = m
            ob.scale = (wsc, wsc, hsc)
            ob.hide_render = False
            coll.objects.link(ob)
            obs.append(ob)
    fac = ch.get("faction", "aster")
    for w in ch.get("weapons", []):
        part = w["part"]
        prc, prs = REST_R[part]
        pos = (prc[0] + w["pos"][0], prc[1] + w["pos"][1], prc[2] + w["pos"][2])
        M = r2b_frame(pos, w.get("ang", (0, 0, 0))) @ Matrix.Scale(w.get("s", 1.0), 4)
        for mat, src in WEAPONS.get(w["kit"], []):
            ob = src.copy()
            ob.data = src.data.copy()
            m = MATOBJ["Metal"].copy()
            set_colour(m, WPAL[fac].get(mat, (200, 200, 200)), mat == "Glow")
            if mat == "Glow":
                b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                b.inputs["Emission Strength"].default_value = 2.0
            ob.data.materials.clear()
            ob.data.materials.append(m)
            ob.matrix_world = Matrix.Scale(1, 4) @ Matrix(((wsc, 0, 0, 0), (0, wsc, 0, 0), (0, 0, hsc, 0), (0, 0, 0, 1))) @ M
            ob.hide_render = False
            coll.objects.link(ob)
            obs.append(ob)
    for ob in obs:
        ob.location.x += x0
    return obs


if "--render" in ARGS or "--sheet" in ARGS:
    load_weapons()
    out = os.path.join(HERE, "out", "npcs")
    os.makedirs(out, exist_ok=True)
    for o in kit.objects:
        o.hide_render = True
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    scene.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.05, 0.07, 1)
    bg.inputs["Strength"].default_value = 1.0
    scene.world = world
    for nm, en, rot, col in (("key", 3.2, (0.95, 0.1, -0.5), (1, 0.97, 0.92)), ("fill", 1.2, (1.2, 0, 2.2), (0.75, 0.85, 1.0)), ("rim", 2.4, (1.9, 0, 3.3), (1, 1, 1))):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN"))
        L.data.energy = en
        L.data.color = col
        L.rotation_euler = rot
        scene.collection.objects.link(L)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 85
    want = ARGS[ARGS.index("--render") + 1].split(",") if "--render" in ARGS else ["all"]
    pool = CAST + list(CASTFILE.get("townsfolk", {}).values())
    if "--gallery" in ARGS:
        pool = json.load(open(ARGS[ARGS.index("--gallery") + 1]))
    chars = [c for c in pool if "all" in want or c["id"] in want or ("tf" in want and c["id"].startswith("tf_")) or ("named" in want and not c["id"].startswith("tf_"))]
    if "--sheet" in ARGS:
        coll = bpy.data.collections.new("sheet")
        scene.collection.children.link(coll)
        per = 7
        rows = (len(chars) + per - 1) // per
        for i, ch in enumerate(chars):
            obs = character(ch, coll, (i % per) * 4.4)
            for ob in obs:
                ob.location.z -= (i // per) * 8.0
        span = per * 4.4
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = max(span, rows * 8.0)
        mid = Vector(((per - 1) * 4.4 / 2, 0, 3.4 - (rows - 1) * 4.0))
        cam.location = mid + Vector((0, -40, 1.5))
        cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler()
        res = int(ARGS[ARGS.index("--res") + 1]) if "--res" in ARGS else 2100
        scene.render.resolution_x, scene.render.resolution_y = res, int(res * rows * 8.0 / span)
        scene.render.filepath = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else os.path.join(out, "sheet_" + ("all" if "all" in want else "_".join(want)) + ".png")
        bpy.ops.render.render(write_still=True)
    else:
        for ch in chars:
            coll = bpy.data.collections.new(ch["id"])
            scene.collection.children.link(coll)
            obs = character(ch, coll, 0)
            for view, d, x in (("front", Vector((0.25, -1.0, 0.12)), -2.2), ("back", Vector((-0.6, 1.0, 0.2)), 2.2)):
                pass
            # two views side by side: front three-quarter and back three-quarter
            obs2 = character(ch, coll, 4.6)
            bpy.context.view_layer.update()
            for ob in obs2:
                ob.matrix_world = Matrix.Translation((4.6, 0, 0)) @ Matrix.Rotation(math.pi * 0.85, 4, "Z") @ Matrix.Translation((-4.6, 0, 0)) @ ob.matrix_world
            mid = Vector((2.3, 0, 3.1))
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = 9.6
            cam.location = mid + Vector((0, -30, 1.5))
            cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.resolution_x, scene.render.resolution_y = 900, 1000
            scene.render.filepath = os.path.join(out, f"npc_{ch['id']}.png")
            bpy.ops.render.render(write_still=True)
            for ob in list(coll.objects):
                bpy.data.objects.remove(ob)

if "--export" in ARGS:
    for o in list(scene.objects):
        if o.name not in kit.objects:
            o.select_set(False)
    bpy.ops.object.select_all(action="DESELECT")
    for o in kit.objects:
        o.hide_render = False
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(kit.objects))
    path = os.path.join(HERE, "out", "NpcKitV2.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    print("FBX MB", os.path.getsize(path) / 1e6)

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") if abs(a) > 0.0004 else "0" for a in v)

    lines = ["-- generated by art/npc_kit.py: per kit piece, meshes { material, body part, centre x y z, size x y z }",
             "-- in Roblox body space of the blocky R15 rest pose (feet at y 0, facing -z); rest = each part's centre and size",
             "return {", "\trest = {"]
    for k, (c, s) in REST_R.items():
        lines.append(f"\t\t{k} = {{ {fmt(c)}, {fmt(s)} }},")
    lines.append("\t},")
    lines.append("\tpieces = {")
    for name, parts in PARTS.items():
        ms = ", ".join(f'{{ "{m}", "{pt}", {fmt(rb(c))}, {fmt((s.x, s.z, s.y))} }}' for m, pt, o, c, s, t in parts)
        lines.append(f"\t\t{name} = {{ {ms} }},")
    lines.append("\t},")
    lines.append("}")
    open(os.path.join(HERE, "..", "src", "shared", "Data", "NpcKitData.luau"), "w").write("\n".join(lines) + "\n")
    print("EXPORTED")
