"""Weapon kit v2: ten hero weapons, one per race or faction plus a training sword and a knight's shield.
Same layout as art/weapon_kit.py (one mesh per material per piece, named <Piece>__<Mat>, coloured in Roblox from the
v2 palettes in src/server/Map/Weapons.luau), but built for close-up: lofted blades with real bevels and fullers,
helix-wrapped grips, faceted sword-and-star guards, separate steel and edge meshes so blades always read as metal.

Live Blender (MCP):  exec(open(r"E:/Roblox Games/anime-fighter/art/weapon_kit_v2.py").read(), {"ARGV": ["--export"]})
Headless:            blender -b --factory-startup --python art/weapon_kit_v2.py -- [--export] [--render]
Everything goes into the collection `faeascent_weapons_v2`; nothing else in the scene is touched.
Built in studs. Weapons: blade or head along +z, the guard (or a polearm's head collar) at the origin, edges along x,
flats facing y. Shields face -y.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"E:/Roblox Games/anime-fighter/art"
try:
    ARGS = ARGV  # noqa: F821  (set by exec from the live session)
except NameError:
    ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAU = math.tau
COLL = "faeascent_weapons_v2"
sys.path.insert(0, HERE)
try:
    import kit_check
except ImportError:
    kit_check = None
OUT = os.path.join(HERE, "out", "weapons_v2")

# preview palettes, kept equal to PALETTES_V2 in Weapons.luau. Steel is cool grey in every faction.
PALETTES = {
    "aster": {"Steel": (176, 184, 194), "Edge": (226, 232, 238), "Fuller": (124, 134, 148), "Metal": (192, 146, 70),
              "Trim": (236, 228, 212), "Grip": (140, 47, 58), "Wrap": (70, 52, 40), "Wood": (87, 72, 58),
              "Cloth": (140, 47, 58), "Gem": (52, 151, 159), "Glow": (90, 222, 226)},
    "forge": {"Steel": (128, 130, 138), "Edge": (214, 216, 220), "Fuller": (70, 70, 76), "Metal": (84, 78, 76),
              "Trim": (232, 182, 84), "Grip": (44, 36, 34), "Wrap": (150, 36, 28), "Wood": (88, 60, 46),
              "Cloth": (150, 36, 28), "Gem": (190, 52, 34), "Glow": (214, 92, 36)},
    "elder": {"Steel": (188, 198, 200), "Edge": (236, 242, 240), "Fuller": (150, 162, 160), "Metal": (222, 176, 80),
              "Trim": (250, 236, 196), "Grip": (74, 104, 58), "Wrap": (214, 172, 84), "Wood": (116, 88, 60),
              "Cloth": (92, 142, 64), "Gem": (126, 200, 170), "Glow": (255, 214, 120)},
    "moon": {"Steel": (184, 194, 214), "Edge": (232, 238, 250), "Fuller": (96, 92, 196), "Metal": (172, 180, 204),
             "Trim": (130, 118, 220), "Grip": (36, 40, 78), "Wrap": (172, 180, 204), "Wood": (62, 58, 74),
             "Cloth": (58, 104, 196), "Gem": (150, 136, 236), "Glow": (150, 206, 255)},
}
METALS = ("Steel", "Edge", "Fuller", "Metal", "Trim")
ROUGH = {"Steel": 0.28, "Edge": 0.18, "Fuller": 0.35, "Metal": 0.3, "Trim": 0.35, "Gem": 0.1}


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


def lerp(a, b, t):
    return a + (b - a) * t


class Piece:
    def __init__(self, name, faction=None, kind="weapon"):
        self.name = name
        self.faction = faction
        self.kind = kind
        self.bms = {}

    def bm(self, mat):
        if mat not in self.bms:
            self.bms[mat] = bmesh.new()
        return self.bms[mat]

    def add(self, mat, verts, faces, M=None):
        bm = self.bm(mat)
        vs = [bm.verts.new((M @ V(v)) if M is not None else V(v)) for v in verts]
        for f in faces:
            if len(set(f)) < 3:
                continue
            try:
                bm.faces.new([vs[j] for j in f])
            except ValueError:
                pass

    # ---------------------------------------------------------------- primitives

    def rings(self, mat, rings, cap0=True, cap1=True, M=None, mats=None):
        """loft closed rings of equal size; mats(k) picks the material of the strip from point k to k+1"""
        n = len(rings[0])
        verts, idx = [], []
        for r in rings:
            idx.append(list(range(len(verts), len(verts) + n)))
            verts += [V(p) for p in r]
        strips = {}
        for i in range(len(rings) - 1):
            for k in range(n):
                m = (k + 1) % n
                f = [idx[i][k], idx[i][m], idx[i + 1][m], idx[i + 1][k]]
                strips.setdefault(mats(k) if mats else mat, []).append(f)
        caps = []
        for ci, (on, r) in enumerate(((cap0, rings[0]), (cap1, rings[-1]))):
            if not on:
                continue
            c = sum((V(p) for p in r), Vector()) / n
            verts.append(c)
            j = len(verts) - 1
            ring = idx[0] if ci == 0 else idx[-1]
            for k in range(n):
                m = (k + 1) % n
                caps.append([ring[m], ring[k], j] if ci == 0 else [ring[k], ring[m], j])
        for mm, fs in strips.items():
            self.add(mm, verts, fs, M)
        if caps:
            self.add(mats(0) if (mats and mat is None) else mat or mats(0), verts, caps, M)

    def tube(self, mat, pts, radii, sides=8, cap=True, squash=1.0, up=None, M=None):
        pts = [V(p) for p in pts]
        rings, prev = [], None
        for i, (p, r) in enumerate(zip(pts, radii)):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if prev is None:
                a = (V(up) - d * V(up).dot(d)).normalized() if up is not None else d.orthogonal().normalized()
            else:
                a = (prev - d * prev.dot(d)).normalized()
            prev = a
            b = d.cross(a)
            rings.append([p + (a * math.cos(k / sides * TAU) * squash + b * math.sin(k / sides * TAU)) * max(r, 0.003)
                          for k in range(sides)])
        self.rings(mat, rings, cap, cap, M)

    def lathe(self, mat, prof, sides=12, M=None, phase=0.0, squash=1.0):
        """revolve [(r, z)] about z"""
        rings = []
        for r, z in prof:
            rings.append([(math.cos(k / sides * TAU + phase) * max(r, 0.002) * squash,
                           math.sin(k / sides * TAU + phase) * max(r, 0.002), z) for k in range(sides)])
        self.rings(mat, rings, True, True, M)

    def torus(self, mat, R, r, seg=24, sides=8, M=None, arc=None):
        rings = []
        a0, a1 = arc or (0, TAU)
        full = arc is None
        cnt = seg if full else seg + 1
        for i in range(cnt):
            t = a0 + (a1 - a0) * i / seg
            c = V(math.cos(t) * R, math.sin(t) * R, 0)
            u = V(math.cos(t), math.sin(t), 0)
            rings.append([c + (u * math.cos(k / sides * TAU) + V(0, 0, 1) * math.sin(k / sides * TAU)) * r
                          for k in range(sides)])
        if full:
            # close the loop by lofting ring by ring with wrap-around
            n = sides
            verts = [p for rg in rings for p in rg]
            faces = []
            for i in range(seg):
                j = (i + 1) % seg
                for k in range(n):
                    m = (k + 1) % n
                    faces.append([i * n + k, i * n + m, j * n + m, j * n + k])
            self.add(mat, verts, faces, M)
        else:
            self.rings(mat, rings, True, True, M)

    def box(self, mat, size, c=(0, 0, 0), M=None, bevel=0.0, seg=1):
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bevel > 0:
            bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=min(bevel, min(size) * 0.45), offset_type="OFFSET",
                            segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
        bmesh.ops.triangulate(tmp, faces=[f for f in tmp.faces if len(f.verts) > 4])
        tmp.verts.index_update()
        Mx = (M if M is not None else Matrix.Identity(4)) @ T(*c)
        self.add(mat, [v.co for v in tmp.verts], [[v.index for v in f.verts] for f in tmp.faces], Mx)
        tmp.free()

    def prism(self, mat, poly, thick, M=None, dome=0.0, bevel=0.0):
        """an extruded outline in x,z (front -y); dome raises a faceted point on both faces, bevel chamfers the rim"""
        n = len(poly)
        c = Vector((sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n))
        h = thick / 2
        verts, faces = [], []
        ins = [(c.x + (p[0] - c.x) * (1 - bevel), c.y + (p[1] - c.y) * (1 - bevel)) for p in poly] if bevel else poly
        layers = [(ins, -h), (poly, -h + h * 0.5 * (bevel > 0)), (poly, h - h * 0.5 * (bevel > 0)), (ins, h)] if bevel \
            else [(poly, -h), (poly, h)]
        for pl, y in layers:
            verts += [V(x, y, z) for x, z in pl]
        L = len(layers)
        for li in range(L - 1):
            for k in range(n):
                m = (k + 1) % n
                faces.append([li * n + k, (li + 1) * n + k, (li + 1) * n + m, li * n + m])
        verts.append(V(c.x, -h - dome, c.y))
        verts.append(V(c.x, h + dome, c.y))
        a, b = len(verts) - 2, len(verts) - 1
        for k in range(n):
            m = (k + 1) % n
            faces.append([k, m, a])
            faces.append([(L - 1) * n + m, (L - 1) * n + k, b])
        self.add(mat, verts, faces, M)

    def star(self, mat, R, r, pts=4, thick=0.06, dome=0.05, M=None, phase=math.pi / 2):
        poly = []
        for k in range(pts * 2):
            a = k / (pts * 2) * TAU + phase
            rr = R if k % 2 == 0 else r
            poly.append((math.cos(a) * rr, math.sin(a) * rr))
        self.prism(mat, poly, thick, M, dome=dome)

    def gem(self, mat, r, h, sides=6, M=None, table=0.55):
        """a cut gem: crown with a flat table on +z, pointed pavilion below; lies in its own xy plane"""
        verts = [V(0, 0, -h)]
        verts += [V(math.cos(k / sides * TAU) * r, math.sin(k / sides * TAU) * r, 0) for k in range(sides)]
        verts += [V(math.cos((k + 0.5) / sides * TAU) * r * table, math.sin((k + 0.5) / sides * TAU) * r * table, h * 0.45)
                  for k in range(sides)]
        verts.append(V(0, 0, h * 0.45))
        faces = []
        top = len(verts) - 1
        for k in range(sides):
            m = (k + 1) % sides
            faces.append([0, 1 + m, 1 + k])
            faces.append([1 + k, 1 + m, 1 + sides + k])
            faces.append([1 + m, 1 + sides + m, 1 + sides + k])
            faces.append([1 + sides + k, 1 + sides + m, top])
        self.add(mat, verts, faces, M)

    def crystal(self, mat, r, h0, h1, sides=6, M=None, waist=0.0):
        """a long double-pointed crystal along z"""
        verts = [V(0, 0, -h0)]
        verts += [V(math.cos(k / sides * TAU) * r, math.sin(k / sides * TAU) * r, -waist) for k in range(sides)]
        verts += [V(math.cos(k / sides * TAU) * r, math.sin(k / sides * TAU) * r, waist) for k in range(sides)]
        verts.append(V(0, 0, h1))
        faces = []
        top = len(verts) - 1
        for k in range(sides):
            m = (k + 1) % sides
            faces.append([0, 1 + m, 1 + k])
            if waist:
                faces.append([1 + k, 1 + m, 1 + sides + m, 1 + sides + k])
            faces.append([1 + sides + k, 1 + sides + m, top])
        self.add(mat, verts, faces, M)

    # ---------------------------------------------------------------- weapon parts

    def blade(self, L, w, t, z0=0.0, n=30, cx=None, fuller=None, single=False, e=0.32, flat="Steel", edge="Edge",
              ful="Fuller", M=None, tip=None, path=None):
        """lofted blade from z0 to z0+L. w(u), t(u): half width and half thickness; fuller(u) -> (half width,
        depth) or None; single: the -x side is a thick spine; cx(u): sideways bend; e: how much of the half width
        the edge bevel takes; path(u) -> (point, side, normal) overrides the straight z axis"""
        rings = []
        for i in range(n + 1):
            u = min(i / n, 1 - 1e-6)
            if path:
                P, S, N = path(u)
            else:
                P, S, N = V((cx(u) if cx else 0.0), 0, z0 + L * u), V(1, 0, 0), V(0, 1, 0)
            ww, tt = max(w(u), 0.004), max(t(u), 0.003)
            fw, fd = (fuller(u) if fuller else None) or (ww * 0.18, 0.0)
            fw = min(fw, ww * 0.45)
            fd = min(fd, tt * 0.7)
            be = ww * (1 - e)
            sp = tt * 0.92 if single else tt * 0.82
            # around the section: +x edge, top face, spine or -x edge, bottom face
            sec = [(ww, 0), (be, tt * 0.8), (fw, tt), (fw * 0.55, tt - fd * 0.8), (0, tt - fd), (-fw * 0.55, tt - fd * 0.8),
                   (-fw, tt)]
            if single:
                sec += [(-ww * 0.92, sp), (-ww, sp * 0.55), (-ww, -sp * 0.55), (-ww * 0.92, -sp)]
            else:
                sec += [(-be, tt * 0.8), (-ww, 0), (-be, -tt * 0.8)]
            sec += [(-fw, -tt), (-fw * 0.55, -(tt - fd * 0.8)), (0, -(tt - fd)), (fw * 0.55, -(tt - fd * 0.8)), (fw, -tt),
                    (be, -tt * 0.8)]
            rings.append([P + S * x + N * y for x, y in sec])
        nsec = len(rings[0])

        def matof(k):
            if single:
                # 0-1 edge, 1-2 flat, 2-6 fuller, 6-7 flat, 7-10 spine, 10-11 flat, 11-15 fuller, 15-16 flat, 16-0 edge
                if k in (0, 16):
                    return edge
                if 2 <= k <= 5 or 11 <= k <= 14:
                    return ful
                return flat
            if k in (0, 7, 8, 15):
                return edge
            if 2 <= k <= 5 or 10 <= k <= 13:
                return ful
            return flat
        tipP = tip if tip is not None else rings[-1][0] * 0 + (sum((p for p in rings[-1]), Vector()) / nsec)
        rings[-1] = [tipP] * nsec
        self.rings(None, rings, True, False, M, mats=matof)

    def wrapped_grip(self, z0, z1, r, turns=6, core="Grip", wrap="Wrap", cord=0.32, diamond=False, M=None, sides=12,
                     squash=1.0):
        """a grip core with a cord wound round it in a helix; diamond winds a second cord the other way"""
        self.lathe(core, [(r * 0.9, z0), (r, z0 + 0.02), (r, z1 - 0.02), (r * 0.9, z1)], sides, M, squash=squash)
        pitch = abs(z1 - z0) / max(turns, 1)
        half_w = pitch * (0.21 if diamond else 0.3) * (cord / 0.3)
        thick = r * 0.17
        for sgn in ((1, -1) if diamond else (1,)):
            pts, rad = [], []
            steps = int(turns * 16)
            for i in range(steps + 1):
                u = i / steps
                a = u * turns * TAU * sgn
                z = lerp(z0 + 0.03, z1 - 0.03, u)
                rr = r + thick * (0.6 if diamond and sgn < 0 else 0.35)
                pts.append((math.cos(a) * rr * squash, math.sin(a) * rr, z))
                rad.append(thick * (0.4 if i in (0, steps) else 1))
            self.tube(wrap, pts, rad, 6, True, half_w / thick, up=(0, 0, 1), M=M)

    def guard_arm(self, mat, pts, r0, r1, sides=8, M=None):
        n = len(pts)
        self.tube(mat, pts, [lerp(r0, r1, i / (n - 1)) for i in range(n)], sides, True, M=M)


def bez(p0, p1, p2, n):
    p0, p1, p2 = V(p0), V(p1), V(p2)
    return [p0 * (1 - t) ** 2 + p1 * 2 * (1 - t) * t + p2 * t * t for t in (i / n for i in range(n + 1))]


# ==================================================================== the weapons

def aster_longsword():
    p = Piece("W2AsterLongsword", "aster")
    L = 3.7
    p.blade(L, lambda u: 0.25 - 0.07 * u if u < 0.82 else (0.25 - 0.07 * 0.82) * (1 - (u - 0.82) / 0.18) ** 0.8,
            lambda u: 0.055 - 0.02 * u, z0=0.12, n=34,
            fuller=lambda u: (0.055, 0.03) if 0.04 < u < 0.72 else None)
    p.box("Metal", (0.36, 0.13, 0.14), (0, 0, 0.07), bevel=0.03, seg=2)  # ricasso collar
    # crossguard: a bar sweeping up at the ends to four-point star finials
    for s in (1, -1):
        arm = bez((0.1 * s, 0, 0), (0.6 * s, 0, -0.02), (0.98 * s, 0, 0.16), 10)
        p.guard_arm("Metal", arm, 0.075, 0.05)
        p.star("Trim", 0.15, 0.05, 4, 0.06, 0.04, T(1.02 * s, 0, 0.2) @ rotz(0))
        p.gem("Gem", 0.035, 0.03, 6, T(1.02 * s, -0.05, 0.2) @ rotx(math.pi / 2))
        p.gem("Gem", 0.035, 0.03, 6, T(1.02 * s, 0.05, 0.2) @ rotx(-math.pi / 2))
    p.prism("Metal", [(0.2, 0.0), (0.0, -0.28), (-0.2, 0.0), (0.0, 0.34)], 0.18, dome=0.03, bevel=0.15)  # langet
    for y, a in ((-0.1, math.pi / 2), (0.1, -math.pi / 2)):
        p.star("Trim", 0.17, 0.06, 4, 0.04, 0.03, T(0, y * 0.9, 0.02))
        p.gem("Gem", 0.06, 0.05, 8, T(0, y * 1.15, 0.02) @ rotx(a))
    p.wrapped_grip(-0.22, -1.3, 0.1, 7, "Grip", "Wrap", 0.3, diamond=True)
    p.lathe("Metal", [(0.08, -0.12), (0.13, -0.16), (0.12, -0.22)], 12)
    # pommel: a faceted wheel with a star on each face
    p.lathe("Metal", [(0.06, -1.3), (0.1, -1.36), (0.07, -1.42)], 12)
    p.prism("Metal", [(math.cos(k / 8 * TAU) * 0.2, -1.6 + math.sin(k / 8 * TAU) * 0.2) for k in range(8)], 0.14, bevel=0.2)
    for y, a in ((-0.08, math.pi / 2), (0.08, -math.pi / 2)):
        p.star("Trim", 0.13, 0.045, 4, 0.03, 0.02, T(0, y, -1.6))
        p.gem("Gem", 0.045, 0.04, 6, T(0, y * 1.35, -1.6) @ rotx(a))
    p.lathe("Metal", [(0.05, -1.8), (0.04, -1.86), (0.0, -1.9)], 8)
    return p


def aster_staff():
    p = Piece("W2AsterStaff", "aster")
    # shaft below the collar, slowly tapering, with gilt bands and a wrapped hand hold
    prof = [(0.065, -5.2), (0.09, -5.05), (0.085, -4.9)]
    for i in range(14):
        z = -4.9 + i * 0.35
        prof.append((0.085 - 0.012 * i / 13, z))
    prof.append((0.08, -0.05))
    p.lathe("Wood", prof, 10)
    p.lathe("Metal", [(0.0, -5.45), (0.06, -5.3), (0.1, -5.12), (0.1, -5.0), (0.08, -4.95)], 10)
    for z in (-4.3, -3.0, -1.6):
        p.lathe("Metal", [(0.09, z - 0.06), (0.11, z - 0.03), (0.11, z + 0.03), (0.09, z + 0.06)], 10)
    p.wrapped_grip(-3.0, -1.6, 0.092, 8, "Grip", "Wrap", 0.28)
    # collar and four gilt prongs rising to the ring
    p.lathe("Metal", [(0.08, -0.15), (0.12, -0.05), (0.14, 0.05), (0.1, 0.18), (0.08, 0.24)], 12)
    p.lathe("Trim", [(0.13, -0.03), (0.15, 0.0), (0.15, 0.03), (0.13, 0.06)], 12)
    for k in range(4):
        a = k / 4 * TAU + math.pi / 4
        d = V(math.cos(a), math.sin(a), 0)
        pts = [V(0, 0, 0.2) + d * 0.08, V(0, 0, 0.6) + d * 0.42, V(0, 0, 1.05) + d * 0.5, V(0, 0, 1.35) + d * 0.3]
        pts = bez(pts[0], pts[1] + (pts[2] - pts[1]) * 0.5, pts[3], 10)
        p.guard_arm("Metal", pts, 0.05, 0.03, 7)
    # the ring of the order, upright, with star studs
    ringM = T(0, 0, 1.3) @ rotx(math.pi / 2)
    p.torus("Trim", 0.62, 0.055, 32, 8, ringM)
    p.torus("Metal", 0.53, 0.025, 32, 6, ringM)
    for k in range(4):
        a = k / 4 * TAU
        p.star("Metal", 0.14, 0.05, 4, 0.06, 0.04, T(math.cos(a) * 0.62, 0, 1.3 + math.sin(a) * 0.62))
    # the star in the ring and the crystal at its heart
    p.star("Metal", 0.5, 0.12, 4, 0.05, 0.03, T(0, 0.08, 1.3))
    p.star("Trim", 0.36, 0.1, 4, 0.04, 0.02, T(0, 0.08, 1.3) @ roty(math.pi / 4))
    p.crystal("Glow", 0.12, 0.3, 0.55, 6, T(0, -0.03, 1.32), waist=0.06)
    p.crystal("Gem", 0.06, 0.12, 0.18, 6, T(0, 0, 2.08))
    p.lathe("Metal", [(0.0, 1.9), (0.06, 1.95), (0.04, 2.02), (0.0, 2.05)], 8)
    return p


def forge_greatsword():
    p = Piece("W2ForgeGreatsword", "forge")
    L = 5.1

    def w(u):
        if u < 0.86:
            return 0.4 - 0.05 * u
        return (0.4 - 0.05 * 0.86) * (1 - (u - 0.86) / 0.14) ** 0.7
    p.blade(L, w, lambda u: 0.085 - 0.03 * u, z0=0.2, n=38, e=0.26,
            fuller=lambda u: (0.11, 0.05) if 0.03 < u < 0.8 else None)
    # ember runes burning in the fuller: flat diamonds, alternating with small stars
    for i in range(7):
        z = 0.65 + i * 0.55
        if i % 2 == 0:
            for y, a in ((-0.045, math.pi / 2), (0.045, -math.pi / 2)):
                p.crystal("Glow", 0.06, 0.16, 0.16, 4, T(0, y, z) @ rotz(math.pi / 4), 0)
        else:
            p.star("Glow", 0.1, 0.035, 4, 0.1, 0.01, T(0, 0, z))
    # heavy ricasso block with straps
    p.box("Steel", (0.66, 0.2, 0.32), (0, 0, 0.18), bevel=0.04, seg=2)
    p.box("Metal", (0.7, 0.23, 0.07), (0, 0, 0.3), bevel=0.02)
    # anvil-horn guard: blocky arms bent down to points, a gem block at the centre
    for s in (1, -1):
        pts = bez((0.2 * s, 0, 0.0), (0.85 * s, 0, 0.05), (1.25 * s, 0, -0.32), 10)
        p.guard_arm("Metal", pts, 0.13, 0.05, 6)
        p.box("Trim", (0.08, 0.27, 0.2), (0.55 * s, 0, 0.01), bevel=0.02)
        p.crystal("Steel", 0.07, 0.02, 0.22, 4, T(1.27 * s, 0, -0.34) @ roty(math.pi * (1 if s > 0 else -1) * 0.85))
    p.box("Metal", (0.5, 0.3, 0.3), (0, 0, -0.04), bevel=0.06, seg=2)
    for y, a in ((-0.16, math.pi / 2), (0.16, -math.pi / 2)):
        p.prism("Trim", [(0.12, 0), (0, -0.12), (-0.12, 0), (0, 0.12)], 0.03, T(0, y, -0.04), dome=0.0)
        p.gem("Gem", 0.08, 0.06, 6, T(0, y * 1.12, -0.04) @ rotx(a))
    p.wrapped_grip(-0.22, -2.0, 0.12, 9, "Grip", "Wrap", 0.32, diamond=True)
    p.lathe("Metal", [(0.1, -0.18), (0.16, -0.22), (0.15, -0.3)], 10)
    # hammer-head pommel
    p.box("Metal", (0.42, 0.26, 0.28), (0, 0, -2.18), bevel=0.05, seg=2)
    for s in (1, -1):
        p.box("Steel", (0.12, 0.3, 0.32), (0.25 * s, 0, -2.18), bevel=0.03)
    for y in (-0.135, 0.135):
        p.star("Trim", 0.11, 0.04, 4, 0.02, 0.015, T(0, y, -2.18))
    p.crystal("Glow", 0.05, 0.02, 0.14, 4, T(0, 0, -2.32) @ rotx(math.pi))
    return p


def forge_warhammer():
    p = Piece("W2ForgeWarhammer", "forge")
    # haft down from the head, origin at the head's base
    p.lathe("Wood", [(0.09, -4.0), (0.1, -3.9), (0.1, -2.4), (0.09, -0.6), (0.095, 0.2)], 10)
    p.lathe("Metal", [(0.0, -4.25), (0.08, -4.2), (0.13, -4.08), (0.13, -3.95), (0.1, -3.9)], 10)
    p.wrapped_grip(-3.85, -2.5, 0.11, 7, "Grip", "Wrap", 0.32, diamond=True)
    for z in (-2.45, -1.2):
        p.lathe("Metal", [(0.1, z - 0.07), (0.13, z - 0.03), (0.13, z + 0.03), (0.1, z + 0.07)], 10)
    # langets riveted up the haft
    for s in (1, -1):
        p.box("Metal", (0.04, 0.14, 1.0), (0.1 * s, 0, -0.35), bevel=0.015)
        for z in (-0.7, -0.35, 0.0):
            p.lathe("Trim", [(0.0, -0.02), (0.035, 0.0), (0.0, 0.03)], 6, T(0.125 * s, 0, z) @ roty(math.pi / 2 * s))
    # the head: a forged block, waffled striking face on +x, a back spike on -x
    p.box("Steel", (0.9, 0.62, 0.64), (0.1, 0, 0.42), bevel=0.06, seg=2)
    p.box("Metal", (0.95, 0.66, 0.1), (0.1, 0, 0.18), bevel=0.02)
    p.box("Metal", (0.95, 0.66, 0.1), (0.1, 0, 0.66), bevel=0.02)
    p.box("Steel", (0.2, 0.72, 0.74), (0.62, 0, 0.42), bevel=0.05, seg=2)
    for iy in range(3):
        for iz in range(3):
            p.box("Edge", (0.08, 0.17, 0.17), (0.74, (iy - 1) * 0.22, 0.42 + (iz - 1) * 0.22), bevel=0.02)
    p.crystal("Steel", 0.17, 0.0, 0.75, 4, T(-0.35, 0, 0.42) @ roty(-math.pi / 2) @ rotz(math.pi / 4))
    p.box("Metal", (0.12, 0.5, 0.5), (-0.38, 0, 0.42), bevel=0.03)
    # star of the forge on both cheeks with an ember heart
    for y, a in ((-0.32, math.pi / 2), (0.32, -math.pi / 2)):
        p.star("Trim", 0.24, 0.08, 4, 0.04, 0.03, T(0.1, y, 0.42))
        p.gem("Glow", 0.07, 0.05, 6, T(0.1, y * 1.13, 0.42) @ rotx(a))
    # top spike
    p.lathe("Metal", [(0.12, 0.74), (0.1, 0.8)], 8)
    p.crystal("Steel", 0.08, 0.0, 0.42, 4, T(0.1, 0, 0.8) @ rotz(math.pi / 4))
    return p


def elder_leafblade():
    p = Piece("W2ElderLeafBlade", "elder")
    L = 3.1

    def w(u):
        return 0.13 + 0.2 * math.sin(min(u / 0.62, 1) * math.pi / 2) ** 1.4 if u < 0.62 else 0.33 * (1 - ((u - 0.62) / 0.38) ** 1.6) ** 0.85
    p.blade(L, w, lambda u: 0.05 - 0.015 * u, z0=0.1, n=36, e=0.38,
            fuller=lambda u: (0.03, 0.022) if 0.05 < u < 0.88 else None)
    # leaf veins in gold on both flats
    for i in range(5):
        z = 0.7 + i * 0.42
        for s in (1, -1):
            for y in (-0.052, 0.052):
                ww = w((z - 0.1) / L)
                p.tube("Metal", [(0.03 * s, y, z), (ww * 0.55 * s, y * 0.9, z + 0.22)], [0.012, 0.006], 4)
    p.lathe("Metal", [(0.08, 0.0), (0.1, 0.05), (0.07, 0.12)], 10, squash=1.6)
    # the guard: two vines curling up beside the blade, each ending in a leaf
    for s in (1, -1):
        pts = bez((0.05 * s, 0, -0.02), (0.6 * s, 0, -0.05), (0.42 * s, 0, 0.45), 12)
        p.guard_arm("Metal", pts, 0.06, 0.03, 7)
        leaf = [(0, 0), (0.07, 0.1), (0.06, 0.22), (0, 0.32), (-0.06, 0.22), (-0.07, 0.1)]
        p.prism("Cloth", leaf, 0.03, T(0.42 * s, 0, 0.45) @ roty(-0.4 * s), dome=0.02)
        pts2 = bez((0.1 * s, 0, -0.05), (0.38 * s, 0, -0.25), (0.6 * s, 0, -0.08), 8)
        p.guard_arm("Metal", pts2, 0.045, 0.02, 6)
        p.prism("Cloth", leaf, 0.025, T(0.62 * s, 0, -0.07) @ roty(-1.6 * s) , dome=0.015)
    p.lathe("Metal", [(0.06, -0.12), (0.13, -0.06), (0.12, 0.02), (0.07, 0.04)], 12)
    for y, a in ((-0.11, math.pi / 2), (0.11, -math.pi / 2)):
        p.gem("Gem", 0.07, 0.05, 6, T(0, y, -0.03) @ rotx(a))
    p.wrapped_grip(-0.14, -1.05, 0.085, 6, "Grip", "Wrap", 0.3)
    # a bud pommel with a glowing seed
    p.lathe("Metal", [(0.07, -1.05), (0.12, -1.12), (0.13, -1.22), (0.08, -1.32), (0.0, -1.42)], 10)
    for k in range(5):
        a = k / 5 * TAU
        M = T(math.cos(a) * 0.1, math.sin(a) * 0.1, -1.18) @ rotz(a + math.pi / 2) @ rotx(0.5)
        p.prism("Cloth", [(0, 0), (0.05, 0.08), (0, 0.18), (-0.05, 0.08)], 0.025, M @ rotx(math.pi), dome=0.01)
    p.crystal("Glow", 0.05, 0.04, 0.1, 6, T(0, 0, -1.46))
    return p


def elder_bow():
    p = Piece("W2ElderBow", "elder")
    # limbs in the xz plane, the back of the bow toward +x, recurved tips; origin at the grip
    def limb(s):
        pts, rad = [], []
        n = 22
        for i in range(n + 1):
            u = i / n
            z = s * (0.3 + 2.3 * u)
            x = 0.55 * math.sin(u * math.pi * 0.62) - (0.55 * ((u - 0.78) / 0.22) ** 2 if u > 0.78 else 0)
            pts.append((x, 0, z))
            rad.append(lerp(0.09, 0.035, u))
        return pts, rad
    tips = []
    for s in (1, -1):
        pts, rad = limb(s)
        p.tube("Wood", pts, rad, 8, True, 1.6, up=(1, 0, 0))
        tips.append(V(pts[-1]))
        # gold inlay bands and leaf decorations along the limb
        for i in (5, 11, 17):
            c = V(pts[i])
            d = (V(pts[i + 1]) - V(pts[i - 1])).normalized()
            q = d.to_track_quat("Z", "X").to_matrix().to_4x4()
            p.torus("Metal", rad[i] * 1.15, 0.015, 12, 4, T(*c) @ q @ Matrix.Diagonal((1.55, 1, 1, 1)))
        c = V(pts[8])
        leaf = [(0, 0), (0.06, 0.12), (0.05, 0.26), (0, 0.38), (-0.05, 0.26), (-0.06, 0.12)]
        for y in (-0.06, 0.06):
            p.prism("Cloth", leaf, 0.025, T(c.x + 0.05, y, c.z) @ roty((-0.6 if s > 0 else math.pi + 0.6)), dome=0.015)
        # nock: a gold leaf cap on the tip
        p.crystal("Metal", 0.05, 0.02, 0.16, 6, T(*pts[-1]) @ roty(-0.9 * s if s > 0 else math.pi + 0.9))
    # riser: thicker carved centre with the grip and an arrow shelf
    p.tube("Wood", [(0.02, 0, -0.45), (0.08, 0, -0.2), (0.1, 0, 0.0), (0.08, 0, 0.2), (0.02, 0, 0.45)],
           [0.08, 0.1, 0.11, 0.1, 0.08], 10, True, 1.3, up=(1, 0, 0))
    p.wrapped_grip(-0.28, 0.28, 0.1, 5, "Grip", "Wrap", 0.28, M=T(0.1, 0, 0), squash=1.2)
    p.gem("Gem", 0.07, 0.05, 6, T(0.24, 0, 0.42) @ roty(math.pi / 2))
    p.crystal("Glow", 0.045, 0.06, 0.1, 6, T(0.2, 0, -0.4) @ roty(math.pi / 2))
    # the string, tip to tip, sitting on the belly side
    a, b = tips[0] + V(-0.03, 0, -0.02), tips[1] + V(-0.03, 0, 0.02)
    p.tube("Trim", [a, (a + b) / 2, b], [0.014, 0.014, 0.014], 5)
    return p


def moon_glaive():
    p = Piece("W2MoonGlaive", "moon")
    # pole below the collar
    p.lathe("Wood", [(0.075, -5.4), (0.085, -5.3), (0.085, -3.0), (0.08, -0.2), (0.08, 0.05)], 10)
    p.lathe("Metal", [(0.0, -5.7), (0.07, -5.62), (0.11, -5.48), (0.1, -5.36)], 10)
    for z in (-4.6, -2.0):
        p.lathe("Metal", [(0.09, z - 0.05), (0.11, z), (0.09, z + 0.05)], 10)
    p.wrapped_grip(-4.5, -3.2, 0.09, 7, "Grip", "Wrap", 0.28, diamond=True)
    p.wrapped_grip(-1.9, -1.1, 0.09, 4, "Grip", "Wrap", 0.28, diamond=True)
    # collar with a moon orb held in a crescent frame
    p.lathe("Metal", [(0.08, -0.3), (0.12, -0.2), (0.14, 0.0), (0.11, 0.2), (0.09, 0.35)], 12)
    p.torus("Trim", 0.24, 0.035, 20, 6, T(0, 0, 0.0) @ rotx(math.pi / 2), arc=(math.pi * 0.85, math.pi * 2.15))
    p.crystal("Glow", 0.14, 0.14, 0.14, 8, T(0, 0, 0.0), waist=0.04)
    # the long curved single-edged blade, edge toward +x, bending back toward -x
    L = 2.7
    p.blade(L, lambda u: 0.22 + 0.08 * math.sin(u * math.pi) if u < 0.8 else (0.22 + 0.08 * math.sin(0.8 * math.pi)) * (1 - (u - 0.8) / 0.2) ** 1.15,
            lambda u: 0.05 - 0.015 * u, z0=0.35, n=34, single=True, e=0.36,
            cx=lambda u: -0.5 * u ** 2, fuller=lambda u: (0.04, 0.02) if 0.08 < u < 0.7 else None)
    p.box("Metal", (0.5, 0.16, 0.18), (-0.02, 0, 0.36), bevel=0.04, seg=2)
    # crescent hook on the spine side
    path_c = V(-0.25, 0, 0.6)

    def cpath(u):
        a = lerp(math.pi * 0.55, math.pi * 1.25, u)
        P = path_c + V(math.cos(a) * 0.5, 0, math.sin(a) * 0.5)
        return P, V(math.cos(a), 0, math.sin(a)), V(0, 1, 0)
    p.blade(1.0, lambda u: 0.12 * math.sin(u * math.pi) ** 0.8 + 0.004, lambda u: 0.035, n=20, e=0.45, path=cpath,
            tip=cpath(1.0)[0])
    # a small star where the hook meets the blade
    for y in (-0.06, 0.06):
        p.star("Trim", 0.12, 0.04, 4, 0.03, 0.02, T(-0.18, y, 0.5))
    return p


def moon_katana():
    p = Piece("W2MoonKatana", "moon")
    L = 3.5
    curve = lambda u: -0.3 * u ** 2
    p.blade(L, lambda u: 0.17 - 0.03 * u if u < 0.9 else (0.17 - 0.027) * (1 - (u - 0.9) / 0.1) ** 0.55,
            lambda u: 0.048 - 0.012 * u, z0=0.16, n=36, single=True, e=0.42, cx=curve,
            fuller=lambda u: (0.025, 0.018) if 0.04 < u < 0.6 else None)
    p.box("Metal", (0.24, 0.13, 0.2), (-0.01, 0, 0.08), bevel=0.03, seg=2)  # habaki
    # tsuba: a pierced moon disc, crescent and star in glow on both faces
    p.lathe("Trim", [(0.12, -0.04), (0.4, -0.035), (0.44, -0.015), (0.44, 0.015), (0.4, 0.035), (0.12, 0.04)], 24,
            squash=1.12)
    p.torus("Metal", 0.44, 0.022, 24, 5, Matrix.Diagonal((1.12, 1, 1, 1)))
    for z, flip in ((-0.042, math.pi), (0.042, 0)):
        p.torus("Glow", 0.25, 0.022, 14, 5, T(0.05, 0, z) @ rotx(flip) @ rotz(math.pi * 0.25), arc=(0, math.pi))
        p.star("Glow", 0.07, 0.025, 4, 0.03, 0.0, T(-0.22, 0.18, z) @ rotx(math.pi / 2))
    p.box("Metal", (0.22, 0.14, 0.05), (0, 0, -0.065), bevel=0.015)  # seppa
    # tsuka with the diamond wrap, menuki star under the wrap, kashira cap
    p.wrapped_grip(-0.1, -1.45, 0.095, 8, "Grip", "Wrap", 0.36, diamond=True, squash=1.25)
    for y in (-0.1, 0.1):
        p.star("Trim", 0.09, 0.03, 4, 0.03, 0.02, T(0, y, -0.75))
    p.lathe("Metal", [(0.11, -0.05), (0.13, -0.1), (0.12, -0.16)], 10, squash=1.25)
    p.lathe("Metal", [(0.12, -1.42), (0.13, -1.48), (0.1, -1.56), (0.0, -1.6)], 10, squash=1.25)
    p.crystal("Glow", 0.035, 0.0, 0.08, 6, T(0, 0, -1.6) @ rotx(math.pi))
    return p


def training_sword():
    p = Piece("W2TrainingSword")
    p.blade(2.8, lambda u: 0.2 if u < 0.9 else 0.2 * (1 - (u - 0.9) / 0.1) ** 0.4 + 0.02, lambda u: 0.085, z0=0.12,
            n=16, e=0.25, flat="Wood", edge="Wood", ful="Wood", fuller=lambda u: (0.04, 0.015) if 0.05 < u < 0.85 else None)
    p.box("Wood", (0.95, 0.22, 0.17), (0, 0, 0.02), bevel=0.05, seg=2)
    for s in (1, -1):
        p.box("Wrap", (0.06, 0.25, 0.2), (0.3 * s, 0, 0.02), bevel=0.015)
    p.box("Wrap", (0.3, 0.24, 0.1), (0, 0, 0.14), bevel=0.02)
    p.wrapped_grip(-0.08, -0.95, 0.095, 5, "Cloth", "Wrap", 0.3)
    p.lathe("Wood", [(0.08, -0.95), (0.14, -1.02), (0.13, -1.12), (0.0, -1.18)], 10)
    return p


def knight_shield():
    p = Piece("W2KnightShield")
    # heater shield face toward -y, slightly convex
    def hw(z):
        # half width at height z (bottom point at -1.9, top at 1.3)
        if z > 0.6:
            return 1.0
        t = (0.6 - z) / 2.5
        return 1.0 * math.cos(t * math.pi / 2) ** 0.8
    Z = [1.3 - 3.2 * i / 20 for i in range(21)]
    Z[-1] = -1.9
    cols = 12
    bulge = 0.18
    th = 0.14
    front, back = [], []
    for z in Z:
        w = max(hw(z), 0.02)
        front.append([V(lerp(-w, w, j / cols), -bulge * (1 - (lerp(-w, w, j / cols)) ** 2), z) for j in range(cols + 1)])
        back.append([V(q.x, q.y + th, q.z) for q in front[-1]])
    verts, faces = [], []
    R, C = len(Z), cols + 1

    def idx(face, i, j):
        return face * R * C + i * C + j
    for g in (front, back):
        for row in g:
            verts += row
    for i in range(R - 1):
        for j in range(cols):
            faces.append([idx(0, i, j), idx(0, i, j + 1), idx(0, i + 1, j + 1), idx(0, i + 1, j)])
            faces.append([idx(1, i, j), idx(1, i + 1, j), idx(1, i + 1, j + 1), idx(1, i, j + 1)])
    # walls round the outline
    ring = [(0, j) for j in range(C)] + [(i, cols) for i in range(1, R)] + [(R - 1, j) for j in range(cols - 1, -1, -1)] + \
        [(i, 0) for i in range(R - 2, 0, -1)]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        faces.append([idx(0, *a), idx(1, *a), idx(1, *b), idx(0, *b)])
    p.add("Cloth", verts, faces)
    # a cream chief across the top
    cv, cf = [], []
    for i, z in enumerate([1.3 - 0.11 * k for k in range(6)]):
        w = 0.98
        cv += [V(lerp(-w, w, j / cols), -bulge * (1 - lerp(-w, w, j / cols) ** 2) - 0.012, z) for j in range(cols + 1)]
    for i in range(5):
        for j in range(cols):
            a = i * C + j
            cf.append([a, a + 1, a + C + 1, a + C][::-1])
    p.add("Trim", cv, cf)
    # rim: a metal tube round the outline
    outline = [front[0][j] for j in range(C)] + [front[i][cols] for i in range(1, R)] + \
        [front[R - 1][0]] + [front[i][0] for i in range(R - 2, -1, -1)]
    outline = [q + V(0, th / 2, 0) for q in outline]
    pts = []
    for q in outline:
        if not pts or (q - pts[-1]).length > 0.01:
            pts.append(q)
    p.tube("Metal", pts, [0.085] * len(pts), 6, True, 1.0, up=(0, 1, 0))
    # emblem: a sword over an eight-point star with a gem
    def face_y(x):
        return -bulge * (1 - x * x) - 0.02
    p.star("Metal", 0.55, 0.2, 8, 0.06, 0.06, T(0, face_y(0) - 0.01, 0.15), phase=math.pi / 2)
    p.star("Trim", 0.36, 0.13, 4, 0.05, 0.05, T(0, face_y(0) - 0.05, 0.15) @ roty(math.pi / 4))
    p.blade(1.8, lambda u: 0.1 if u < 0.85 else 0.1 * (1 - (u - 0.85) / 0.15) + 0.004, lambda u: 0.03, n=10, e=0.4,
            M=T(0, face_y(0) - 0.08, -0.55))
    p.box("Metal", (0.62, 0.08, 0.08), (0, face_y(0) - 0.09, -0.55), bevel=0.02)
    p.lathe("Grip", [(0.05, -1.1), (0.05, -0.6)], 8, T(0, face_y(0) - 0.09, 0) @ Matrix.Identity(4))
    p.gem("Metal", 0.09, 0.07, 6, T(0, face_y(0) - 0.09, -1.16) @ rotx(math.pi / 2))
    p.gem("Gem", 0.11, 0.08, 8, T(0, face_y(0) - 0.12, 0.15) @ rotx(math.pi / 2))
    # back: two straps and a wrapped handle
    for z in (0.5, -0.4):
        p.box("Wood", (1.3, 0.05, 0.16), (0, th + 0.03 - bulge * 0.2, z), bevel=0.015)
    p.wrapped_grip(-0.35, 0.35, 0.06, 4, "Grip", "Wrap", 0.3, M=T(0, th + 0.2 - bulge * 0.2, 0.05) @ roty(math.pi / 2))
    for s in (1, -1):
        p.box("Metal", (0.08, 0.2, 0.12), (0.38 * s, th + 0.11 - bulge * 0.2, 0.05), bevel=0.02)
    return p


def axe_head(p, z0, L, reach, spine=0.1, beard=0.35, t=0.085, M=None):
    """a bearded axe head as a vertical single-edged blade: edge on +x, spine against the haft"""
    def edge(u):
        return spine + 0.12 + reach * math.sin(math.pi * min(u * 1.05, 1)) ** 0.55 + beard * max(0, 0.35 - u) / 0.35 * 0.4
    p.blade(L, lambda u: (edge(u) - spine) / 2, lambda u: t * (1 - 0.3 * u), z0=z0, n=22, single=True, e=0.55,
            cx=lambda u: spine + (edge(u) - spine) / 2, M=M)


def forge_waraxe():
    p = Piece("W2ForgeWarAxe", "forge")
    p.lathe("Wood", [(0.085, -3.4), (0.095, -3.3), (0.095, -1.0), (0.09, 0.4), (0.08, 0.75)], 10)
    p.lathe("Metal", [(0.0, -3.62), (0.08, -3.56), (0.12, -3.45), (0.11, -3.32)], 10)
    p.wrapped_grip(-3.28, -2.1, 0.105, 7, "Grip", "Wrap", 0.32, diamond=True)
    p.lathe("Metal", [(0.1, -2.1), (0.13, -2.05), (0.13, -1.98), (0.1, -1.94)], 10)
    # socket block with straps and the head: a broad bearded blade, a hammer poll behind with the forge star
    p.box("Metal", (0.32, 0.3, 0.8), (0, 0, 0.12), bevel=0.04, seg=2)
    for z in (-0.22, 0.46):
        p.box("Trim", (0.36, 0.33, 0.07), (0, 0, z), bevel=0.015)
    axe_head(p, -0.62, 1.45, 0.95, spine=0.14, beard=0.5, t=0.09)
    for y, a in ((-0.075, math.pi / 2), (0.075, -math.pi / 2)):
        for z in (-0.05, 0.3):
            p.crystal("Glow", 0.045, 0.12, 0.12, 4, T(0.45, y, z) @ rotz(math.pi / 4), 0)
    p.box("Steel", (0.34, 0.26, 0.34), (-0.3, 0, 0.12), bevel=0.04, seg=2)
    p.box("Edge", (0.06, 0.3, 0.38), (-0.48, 0, 0.12), bevel=0.02)
    for y in (-0.15, 0.15):
        p.star("Trim", 0.13, 0.045, 4, 0.03, 0.02, T(-0.3, y, 0.12))
    p.crystal("Steel", 0.07, 0.0, 0.35, 4, T(0, 0, 0.52) @ rotz(math.pi / 4))
    return p


def aster_halberd():
    p = Piece("W2AsterHalberd", "aster")
    p.lathe("Wood", [(0.075, -5.3), (0.085, -5.2), (0.085, -2.0), (0.08, 0.0), (0.075, 0.4)], 10)
    p.lathe("Metal", [(0.0, -5.55), (0.07, -5.48), (0.1, -5.36), (0.09, -5.25)], 10)
    for z in (-4.4, -2.2):
        p.lathe("Metal", [(0.085, z - 0.05), (0.105, z), (0.085, z + 0.05)], 10)
    p.wrapped_grip(-4.3, -3.2, 0.088, 6, "Grip", "Wrap", 0.28)
    p.wrapped_grip(-2.1, -1.4, 0.088, 4, "Grip", "Wrap", 0.28)
    # red cloth tassel under the head
    for k in range(6):
        a = k / 6 * TAU
        p.tube("Cloth", [(math.cos(a) * 0.1, math.sin(a) * 0.1, -0.12), (math.cos(a) * 0.2, math.sin(a) * 0.2, -0.55)],
               [0.04, 0.015], 5)
    p.lathe("Metal", [(0.08, -0.2), (0.12, -0.12), (0.13, 0.4), (0.1, 0.55)], 10)
    for s in (1, -1):
        p.tube("Metal", [(0.13 * s, 0, -0.1), (0.13 * s, 0, 0.55)], [0.03, 0.03], 5)
    axe_head(p, 0.0, 0.85, 0.62, spine=0.12, beard=0.2, t=0.06)
    # back hook and the top spike, a star at the socket
    hook = [(-0.12, 0.15), (-0.55, 0.32), (-0.72, 0.6), (-0.6, 0.42), (-0.12, 0.42)]
    p.prism("Steel", hook, 0.08, bevel=0.12, dome=0.01)
    p.blade(1.3, lambda u: 0.1 * (1 - u ** 1.6) + 0.004, lambda u: 0.045, z0=0.55, n=14, e=0.45,
            fuller=lambda u: (0.02, 0.012) if u < 0.6 else None)
    for y, a in ((-0.14, math.pi / 2), (0.14, -math.pi / 2)):
        p.star("Trim", 0.15, 0.05, 4, 0.03, 0.02, T(0, y, 0.2))
        p.gem("Gem", 0.05, 0.04, 6, T(0, y * 1.2, 0.2) @ rotx(a))
    return p


def elder_spear():
    p = Piece("W2ElderSpear", "elder")
    p.lathe("Wood", [(0.07, -5.6), (0.08, -5.5), (0.08, -2.0), (0.075, -0.2), (0.07, 0.1)], 10)
    p.lathe("Metal", [(0.0, -5.85), (0.07, -5.78), (0.1, -5.66), (0.09, -5.55)], 10)
    p.wrapped_grip(-4.4, -3.0, 0.082, 8, "Grip", "Wrap", 0.28)
    for z in (-4.5, -2.9, -1.4):
        p.lathe("Metal", [(0.08, z - 0.04), (0.1, z), (0.08, z + 0.04)], 10)
    # leaf collar and a spray of bronze-gold leaves under the head
    p.lathe("Metal", [(0.07, -0.25), (0.1, -0.1), (0.12, 0.1), (0.07, 0.3)], 10)
    leaf = [(0, 0), (0.06, 0.1), (0.05, 0.22), (0, 0.32), (-0.05, 0.22), (-0.06, 0.1)]
    for k in range(5):
        a = k / 5 * TAU
        M = T(math.cos(a) * 0.1, math.sin(a) * 0.1, -0.05) @ rotz(a + math.pi / 2) @ rotx(math.pi + 0.5)
        p.prism("Cloth", leaf, 0.025, M, dome=0.012)
    # the head: a long leaf blade with a gold midrib
    p.blade(1.45, lambda u: 0.07 + 0.11 * math.sin(min(u / 0.45, 1) * math.pi / 2) if u < 0.45 else 0.18 * (1 - ((u - 0.45) / 0.55) ** 1.5) ** 0.9,
            lambda u: 0.04 - 0.012 * u, z0=0.28, n=26, e=0.4, fuller=lambda u: (0.025, 0.015) if 0.06 < u < 0.85 else None)
    for y in (-0.034, 0.034):
        p.tube("Metal", [(0, y, 0.35), (0, y * 0.8, 1.4)], [0.014, 0.006], 4)
    p.crystal("Glow", 0.05, 0.06, 0.12, 6, T(0, 0, 0.2))
    return p


def moon_dagger():
    p = Piece("W2MoonDagger", "moon")
    p.blade(1.35, lambda u: 0.12 if u < 0.7 else 0.12 * (1 - (u - 0.7) / 0.3) ** 0.8, lambda u: 0.04 - 0.01 * u, z0=0.08,
            n=24, single=True, e=0.45, cx=lambda u: -0.28 * u ** 2, fuller=lambda u: (0.018, 0.012) if u < 0.55 else None)
    # crescent guard holding a moon gem
    p.torus("Trim", 0.26, 0.04, 18, 6, T(0, 0, -0.06) @ rotx(math.pi / 2) @ rotz(math.pi), arc=(0.2, math.pi - 0.2))
    p.crystal("Glow", 0.08, 0.08, 0.08, 8, T(0, 0, 0.02), waist=0.02)
    p.box("Metal", (0.22, 0.12, 0.1), (0, 0, 0.03), bevel=0.02)
    p.wrapped_grip(-0.12, -0.75, 0.075, 5, "Grip", "Wrap", 0.34, diamond=True, squash=1.2)
    p.lathe("Metal", [(0.08, -0.72), (0.1, -0.78), (0.07, -0.86), (0.0, -0.9)], 10, squash=1.2)
    p.star("Trim", 0.12, 0.04, 4, 0.04, 0.03, T(0, 0, -0.98))
    return p


def aster_arming():
    p = Piece("W2AsterArming", "aster")
    p.blade(2.7, lambda u: 0.27 - 0.05 * u if u < 0.84 else (0.27 - 0.05 * 0.84) * (1 - (u - 0.84) / 0.16) ** 0.9,
            lambda u: 0.05 - 0.016 * u, z0=0.1, n=28, e=0.3, fuller=lambda u: (0.05, 0.026) if 0.03 < u < 0.62 else None)
    p.box("Metal", (0.34, 0.12, 0.12), (0, 0, 0.05), bevel=0.03, seg=2)
    # straight quillons with star tips, a side ring guarding the hand
    p.tube("Metal", [(-0.62, 0, 0), (-0.3, 0, 0.01), (0, 0, 0.02), (0.3, 0, 0.01), (0.62, 0, 0)], [0.05, 0.065, 0.075, 0.065, 0.05], 8)
    for s in (1, -1):
        p.star("Trim", 0.12, 0.04, 4, 0.05, 0.03, T(0.68 * s, 0, 0))
    p.torus("Metal", 0.24, 0.03, 18, 6, T(0, -0.0, -0.05) @ rotx(math.pi / 2) @ rotz(-math.pi), arc=(0.15, math.pi - 0.15))
    p.gem("Gem", 0.05, 0.04, 6, T(0, -0.08, 0.02) @ rotx(math.pi / 2))
    p.gem("Gem", 0.05, 0.04, 6, T(0, 0.08, 0.02) @ rotx(-math.pi / 2))
    p.wrapped_grip(-0.08, -0.85, 0.09, 5, "Grip", "Wrap", 0.32)
    # disc pommel with a four-point star
    p.lathe("Metal", [(0.06, -0.85), (0.09, -0.9)], 10)
    p.lathe("Metal", [(0.0, -0.07), (0.13, -0.065), (0.18, -0.03), (0.18, 0.03), (0.13, 0.065), (0.0, 0.07)], 16,
            T(0, 0, -1.08) @ rotx(math.pi / 2))
    p.star("Trim", 0.13, 0.045, 4, 0.17, 0.02, T(0, 0, -1.08))
    return p


def aster_mace():
    p = Piece("W2AsterMace", "aster")
    p.lathe("Wood", [(0.075, -2.3), (0.085, -2.2), (0.085, -0.6), (0.08, 0.0)], 10)
    p.lathe("Metal", [(0.0, -2.5), (0.07, -2.45), (0.11, -2.35), (0.1, -2.22)], 10)
    p.wrapped_grip(-2.2, -1.3, 0.095, 6, "Grip", "Wrap", 0.3)
    p.lathe("Metal", [(0.09, -1.3), (0.12, -1.26), (0.12, -1.2), (0.09, -1.16)], 10)
    # collar, core and eight flanges, a star crown on top
    p.lathe("Trim", [(0.09, -0.1), (0.14, -0.04), (0.14, 0.04), (0.1, 0.1)], 12)
    p.lathe("Metal", [(0.1, 0.1), (0.16, 0.2), (0.17, 0.75), (0.12, 0.85)], 12)
    flange = [(0.0, 0.12), (0.22, 0.2), (0.34, 0.45), (0.3, 0.7), (0.0, 0.86)]
    for k in range(8):
        a = k / 8 * TAU
        p.prism("Steel", [(x + 0.1, z) for x, z in flange], 0.06, rotz(a), bevel=0.1)
    p.lathe("Trim", [(0.13, 0.84), (0.15, 0.88), (0.12, 0.92)], 12)
    p.star("Metal", 0.22, 0.07, 4, 0.06, 0.04, T(0, 0, 1.08))
    p.star("Metal", 0.22, 0.07, 4, 0.06, 0.04, T(0, 0, 1.08) @ rotz(math.pi / 2))
    p.crystal("Glow", 0.06, 0.06, 0.1, 6, T(0, 0, 1.08))
    return p


def round_shield():
    p = Piece("W2RoundShield")
    face = rotx(math.pi / 2)  # lathe z (out of the face) becomes -y, the shield's front
    prof = [(0.0, -0.06), (1.0, -0.06), (1.02, 0.0), (1.0, 0.05), (0.75, 0.1), (0.4, 0.13), (0.0, 0.14)]
    p.lathe("Wood", prof, 36, face)
    p.torus("Metal", 1.02, 0.065, 40, 6, face @ T(0, 0, 0.0))

    def z_at(r):
        pts = prof[2:]
        for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
            if r1 <= r <= r0:
                return z0 + (z1 - z0) * (r0 - r) / (r0 - r1)
        return 0.14
    # painted quarters: two cloth sectors and six metal bands over the planks
    for q in (0, 2):
        verts, faces = [V(0, -(z_at(0.0) + 0.012), 0)], []
        for i in range(13):
            a = (q + i / 12) * math.pi / 2
            verts.append(V(math.cos(a) * 0.95, -(z_at(0.95) + 0.012), math.sin(a) * 0.95))
            verts.append(V(math.cos(a) * 0.5, -(z_at(0.5) + 0.012), math.sin(a) * 0.5))
        for i in range(12):
            o, n2 = 1 + i * 2, 1 + (i + 1) * 2
            faces.append([0, o + 1, n2 + 1])
            faces.append([o + 1, o, n2, n2 + 1])
        # give it a back so it is a closed thin shell
        back = [V(v.x, v.y + 0.008, v.z) for v in verts]
        nb = len(verts)
        verts += back
        faces += [[b + nb for b in reversed(f)] for f in faces[:]]
        p.add("Cloth", verts, faces)
    for k in range(6):
        a = k / 6 * TAU + math.pi / 12
        pts = [(math.cos(a) * r, -(z_at(r) + 0.02), math.sin(a) * r) for r in (0.28, 0.5, 0.72, 0.95)]
        p.tube("Metal", pts, [0.035] * 4, 5)
        p.lathe("Trim", [(0.0, -0.01), (0.04, 0.0), (0.0, 0.03)], 6, T(*pts[-1]) @ rotx(math.pi / 2))
    # the boss: a domed metal cup with an eight-point star and a gem
    p.lathe("Metal", [(0.3, 0.1), (0.3, 0.16), (0.22, 0.26), (0.1, 0.32), (0.0, 0.33)], 20, face)
    p.star("Trim", 0.34, 0.12, 8, 0.04, 0.06, T(0, -0.3, 0))
    p.gem("Gem", 0.09, 0.07, 8, T(0, -0.37, 0) @ rotx(math.pi / 2))
    # back strap and handle
    p.box("Wood", (1.5, 0.05, 0.14), (0, 0.09, 0.0), bevel=0.015)
    p.wrapped_grip(-0.3, 0.3, 0.055, 4, "Grip", "Wrap", 0.3, M=T(0, 0.24, 0) @ roty(math.pi / 2))
    for s in (1, -1):
        p.box("Metal", (0.08, 0.2, 0.12), (0.34 * s, 0.15, 0), bevel=0.02)
    return p


def falchion():
    p = Piece("W2Falchion")
    # a single edge that widens towards a clipped point, the spine straight
    def w(u):
        if u < 0.78:
            return 0.19 + 0.1 * u
        return (0.19 + 0.078) * (1 - ((u - 0.78) / 0.22) ** 1.6) + 0.004
    p.blade(2.55, w, lambda u: 0.05 - 0.018 * u, z0=0.1, n=30, single=True, e=0.4, cx=lambda u: 0.06 * u,
            fuller=lambda u: (0.03, 0.02) if 0.03 < u < 0.55 else None)
    p.box("Metal", (0.32, 0.12, 0.12), (-0.02, 0, 0.05), bevel=0.03, seg=2)
    # an S guard: one quillon curls up towards the edge, the other down towards the hand
    p.guard_arm("Metal", bez((0.0, 0, 0.0), (0.45, 0, -0.02), (0.6, 0, 0.22), 10), 0.06, 0.04)
    p.guard_arm("Metal", bez((0.0, 0, 0.0), (-0.45, 0, 0.02), (-0.58, 0, -0.22), 10), 0.06, 0.04)
    p.lathe("Trim", [(0.0, -0.05), (0.06, -0.03), (0.06, 0.03), (0.0, 0.05)], 8, T(0.62, 0, 0.25) @ rotx(math.pi / 2))
    p.lathe("Trim", [(0.0, -0.05), (0.06, -0.03), (0.06, 0.03), (0.0, 0.05)], 8, T(-0.6, 0, -0.25) @ rotx(math.pi / 2))
    p.wrapped_grip(-0.06, -0.86, 0.09, 5, "Grip", "Wrap", 0.32)
    # pear pommel with a trim band
    p.lathe("Metal", [(0.07, -0.86), (0.12, -0.92), (0.14, -1.0), (0.12, -1.08), (0.06, -1.13), (0.0, -1.15)], 12)
    p.lathe("Trim", [(0.135, -0.97), (0.15, -1.0), (0.135, -1.03)], 12)
    return p


def scimitar():
    p = Piece("W2Scimitar")
    curve = lambda u: 0.55 * u ** 2
    def w(u):
        if u < 0.74:
            return 0.17 + 0.11 * u
        return (0.17 + 0.0814) * (1 - (u - 0.74) / 0.26) ** 0.85 + 0.003
    p.blade(3.0, w, lambda u: 0.05 - 0.02 * u, z0=0.1, n=36, single=True, e=0.42, cx=curve,
            fuller=lambda u: (0.024, 0.016) if 0.03 < u < 0.5 else None)
    # the edge is on +x, the curve sweeps the point back towards it like a sabre; flip so the spine leads
    p.box("Metal", (0.3, 0.13, 0.12), (0, 0, 0.05), bevel=0.03, seg=2)
    for s in (1, -1):
        p.guard_arm("Metal", bez((0.08 * s, 0, 0.0), (0.4 * s, 0, 0.0), (0.52 * s, 0, -0.2), 10), 0.065, 0.035)
        p.gem("Trim", 0.05, 0.05, 6, T(0.53 * s, 0, -0.24) @ rotx(math.pi))
    p.prism("Metal", [(0.12, 0.0), (0.0, -0.12), (-0.12, 0.0), (0.0, 0.2)], 0.16, dome=0.02, bevel=0.15)
    p.gem("Gem", 0.04, 0.035, 6, T(0, -0.09, 0.02) @ rotx(math.pi / 2))
    p.gem("Gem", 0.04, 0.035, 6, T(0, 0.09, 0.02) @ rotx(-math.pi / 2))
    p.wrapped_grip(-0.08, -0.85, 0.085, 6, "Grip", "Wrap", 0.3, squash=1.15)
    # a pommel bent back like a bird's head, capped with trim
    head = bez((0.0, 0, -0.84), (0.02, 0, -1.02), (-0.2, 0, -1.06), 8)
    p.tube("Metal", head, [0.085, 0.095, 0.1, 0.1, 0.095, 0.085, 0.07, 0.06, 0.05], 10)
    p.lathe("Trim", [(0.0, -0.04), (0.06, -0.02), (0.05, 0.03), (0.0, 0.04)], 8, T(-0.22, 0, -1.06) @ roty(-math.pi / 2))
    return p


def ember_blade():
    p = Piece("W2EmberBlade", "forge")
    # a flamberge: the width ripples down a broad blade, a molten core runs up the middle
    def w(u):
        base = 0.3 - 0.06 * u
        wave = 0.035 * math.sin(u * math.pi * 7) * (1 - u) ** 0.5
        if u > 0.86:
            base *= (1 - (u - 0.86) / 0.14) ** 0.8
        return base + wave
    p.blade(3.6, w, lambda u: 0.065 - 0.025 * u, z0=0.14, n=56, e=0.3, ful="Glow",
            fuller=lambda u: (0.045, 0.012) if 0.02 < u < 0.8 else None)
    p.box("Metal", (0.5, 0.17, 0.16), (0, 0, 0.07), bevel=0.04, seg=2)
    # guard: two swept wings like rising flames with a glowing ember at the cross
    for s in (1, -1):
        p.guard_arm("Metal", bez((0.12 * s, 0, 0.0), (0.7 * s, 0, -0.05), (0.95 * s, 0, 0.35), 12), 0.1, 0.03)
        p.guard_arm("Trim", bez((0.15 * s, 0, -0.04), (0.55 * s, 0, -0.12), (0.72 * s, 0, 0.12), 10), 0.05, 0.02)
    p.lathe("Metal", [(0.0, -0.14), (0.2, -0.12), (0.24, -0.06), (0.24, 0.06), (0.2, 0.12), (0.0, 0.14)], 10,
            rotx(math.pi / 2))
    p.crystal("Glow", 0.09, 0.07, 0.07, 6, T(0, -0.12, 0) @ rotx(math.pi / 2))
    p.crystal("Glow", 0.09, 0.07, 0.07, 6, T(0, 0.12, 0) @ rotx(-math.pi / 2))
    p.wrapped_grip(-0.14, -1.2, 0.11, 7, "Grip", "Wrap", 0.32, diamond=True)
    p.lathe("Metal", [(0.09, -0.12), (0.14, -0.16), (0.12, -0.2)], 12)
    # pommel: a cage of metal round an ember
    p.lathe("Metal", [(0.08, -1.2), (0.13, -1.25), (0.1, -1.3)], 12)
    for k in range(4):
        a = k / 4 * TAU
        p.tube("Metal", bez((math.cos(a) * 0.1, math.sin(a) * 0.1, -1.29), (math.cos(a) * 0.24, math.sin(a) * 0.24, -1.4),
                            (0, 0, -1.52), 8), [0.035] * 9, 6)
    p.crystal("Glow", 0.1, 0.08, 0.08, 6, T(0, 0, -1.4))
    return p


def moon_blade():
    p = Piece("W2MoonBlade", "moon")
    p.blade(3.1, lambda u: 0.2 - 0.04 * u if u < 0.84 else (0.2 - 0.034) * (1 - (u - 0.84) / 0.16) ** 0.75,
            lambda u: 0.05 - 0.016 * u, z0=0.14, n=34, e=0.34, cx=lambda u: -0.12 * u ** 2,
            fuller=lambda u: (0.04, 0.022) if 0.04 < u < 0.7 else None)
    # guard: a crescent cupping the blade, horns up, a star in its hollow
    p.torus("Metal", 0.42, 0.06, 26, 7, T(0, 0, 0.3) @ rotx(math.pi / 2), arc=(math.pi * 1.12, math.pi * 1.88))
    p.torus("Trim", 0.42, 0.028, 26, 5, T(0, -0.05, 0.3) @ rotx(math.pi / 2), arc=(math.pi * 1.14, math.pi * 1.86))
    for s in (1, -1):
        hx, hz = 0.42 * math.cos(math.pi * (1.12 if s < 0 else 1.88)), 0.3 + 0.42 * math.sin(math.pi * 1.12)
        p.crystal("Glow", 0.04, 0.0, 0.1, 6, T(hx, 0, hz) @ rotx(0))
    p.box("Metal", (0.36, 0.13, 0.12), (0, 0, 0.0), bevel=0.03, seg=2)
    p.star("Glow", 0.09, 0.03, 4, 0.03, 0.01, T(0, -0.075, 0.03))
    p.star("Glow", 0.09, 0.03, 4, 0.03, 0.01, T(0, 0.075, 0.03))
    p.wrapped_grip(-0.06, -1.1, 0.09, 6, "Grip", "Wrap", 0.32, squash=1.15)
    # pommel: a full moon disc ringed in trim
    p.lathe("Metal", [(0.07, -1.1), (0.1, -1.16)], 10)
    p.lathe("Metal", [(0.0, -0.05), (0.15, -0.045), (0.18, -0.02), (0.18, 0.02), (0.15, 0.045), (0.0, 0.05)], 18,
            T(0, 0, -1.33) @ rotx(math.pi / 2))
    p.torus("Trim", 0.18, 0.025, 20, 5, T(0, 0, -1.33) @ rotx(math.pi / 2))
    p.gem("Glow", 0.07, 0.04, 8, T(0, -0.05, -1.33) @ rotx(math.pi / 2))
    p.gem("Glow", 0.07, 0.04, 8, T(0, 0.05, -1.33) @ rotx(-math.pi / 2))
    return p


def rune_blade():
    p = Piece("W2RuneBlade", "aster")
    p.blade(3.5, lambda u: 0.3 - 0.06 * u if u < 0.8 else (0.3 - 0.048) * (1 - (u - 0.8) / 0.2) ** 0.85,
            lambda u: 0.06 - 0.022 * u, z0=0.14, n=34, e=0.3,
            fuller=lambda u: (0.08, 0.03) if 0.03 < u < 0.74 else None)
    # runes: small glowing glyphs set into both fullers, a different glyph every step
    glyphs = [[(0, -1), (0, 1)], [(-1, -1), (1, 1)], [(-1, 1), (1, -1), (0, -1)], [(0, -1), (0, 1), (-1, 0)]]
    for k in range(7):
        z = 0.42 + k * 0.33
        u = (z - 0.14) / 3.5
        tt = (0.06 - 0.022 * u) - 0.03 * 0.7 + 0.004
        g = glyphs[k % 4]
        for side in (-1, 1):
            for a, b in zip(g, g[1:]):
                pa = (a[0] * 0.035, side * tt, z + a[1] * 0.08)
                pb = (b[0] * 0.035, side * tt, z + b[1] * 0.08)
                p.tube("Glow", [pa, pb], [0.012, 0.012], 4)
    p.box("Metal", (0.62, 0.16, 0.16), (0, 0, 0.07), bevel=0.04, seg=2)
    # guard: angular wings stepping out to star points
    for s in (1, -1):
        p.prism("Metal", [(0.25 * s, -0.08), (0.75 * s, 0.02), (0.95 * s, 0.24), (0.7 * s, 0.1), (0.25 * s, 0.1)][::s], 0.14,
                bevel=0.12)
        p.star("Trim", 0.13, 0.045, 4, 0.05, 0.03, T(0.98 * s, 0, 0.27))
    p.lathe("Trim", [(0.0, -0.1), (0.17, -0.09), (0.2, 0.0), (0.17, 0.09), (0.0, 0.1)], 8, rotx(math.pi / 2), phase=math.pi / 8)
    p.gem("Glow", 0.08, 0.05, 8, T(0, -0.1, 0) @ rotx(math.pi / 2))
    p.gem("Glow", 0.08, 0.05, 8, T(0, 0.1, 0) @ rotx(-math.pi / 2))
    p.wrapped_grip(-0.12, -1.2, 0.1, 7, "Grip", "Wrap", 0.3)
    p.lathe("Metal", [(0.08, -0.1), (0.13, -0.14), (0.12, -0.18)], 12)
    p.lathe("Metal", [(0.08, -1.2), (0.12, -1.25), (0.1, -1.29)], 12)
    p.star("Trim", 0.2, 0.07, 4, 0.12, 0.04, T(0, 0, -1.42))
    p.gem("Glow", 0.06, 0.04, 6, T(0, -0.08, -1.42) @ rotx(math.pi / 2))
    p.gem("Glow", 0.06, 0.04, 6, T(0, 0.08, -1.42) @ rotx(-math.pi / 2))
    return p


def hero_sword():
    p = Piece("W2HeroSword", "forge")
    # the Forge monument's sword: a broad blade with a molten channel and runes, a winged sunburst guard
    L = 5.2
    def w(u):
        base = 0.42 - 0.08 * u
        if u < 0.06:
            base += 0.08 * (1 - u / 0.06)  # a flared ricasso
        if u > 0.84:
            base *= (1 - (u - 0.84) / 0.16) ** 0.8
        return base
    p.blade(L, w, lambda u: 0.09 - 0.035 * u, z0=0.18, n=48, e=0.28, ful="Glow",
            fuller=lambda u: (0.06, 0.016) if 0.05 < u < 0.78 else None)
    # rune plates stepping up beside the channel
    for k in range(6):
        z = 0.75 + k * 0.6
        u = (z - 0.18) / L
        tt = 0.09 - 0.035 * u
        for sx in (1, -1):
            for sy in (1, -1):
                p.box("Trim", (0.06, 0.02, 0.22), (sx * 0.15, sy * (tt * 0.86), z), bevel=0.008)
    p.box("Metal", (0.8, 0.24, 0.24), (0, 0, 0.1), bevel=0.05, seg=2)
    # guard: layered swept wings, the outer one rising to a flame point
    for s in (1, -1):
        p.guard_arm("Metal", bez((0.2 * s, 0, 0.0), (1.0 * s, 0, -0.12), (1.35 * s, 0, 0.5), 14), 0.15, 0.04)
        p.guard_arm("Trim", bez((0.22 * s, 0, -0.08), (0.85 * s, 0, -0.22), (1.12 * s, 0, 0.16), 12), 0.08, 0.025)
        p.guard_arm("Metal", bez((0.2 * s, 0, -0.1), (0.6 * s, 0, -0.38), (0.72 * s, 0, -0.18), 10), 0.07, 0.03)
        p.crystal("Glow", 0.07, 0.0, 0.18, 6, T(1.36 * s, 0, 0.52) @ roty(-0.5 * s))
    # the sunburst at the cross: a gilt eight-point star around an ember crystal, on both faces
    for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
        p.star("Trim", 0.46, 0.16, 8, 0.06, 0.05, T(0, y * 0.13, 0.02))
        p.crystal("Glow", 0.12, 0.1, 0.06, 8, T(0, y * 0.17, 0.02) @ rotx(a))
    p.lathe("Metal", [(0.0, -0.13), (0.28, -0.12), (0.32, -0.05), (0.32, 0.05), (0.28, 0.12), (0.0, 0.13)], 16, rotx(math.pi / 2))
    p.wrapped_grip(-0.2, -1.95, 0.15, 9, "Grip", "Wrap", 0.32, diamond=True)
    p.lathe("Metal", [(0.12, -0.16), (0.2, -0.2), (0.18, -0.26)], 14)
    p.lathe("Metal", [(0.13, -1.95), (0.19, -2.0), (0.16, -2.06)], 14)
    # pommel: a gilt cage round an ember heart, a spike below
    p.lathe("Trim", [(0.14, -2.06), (0.2, -2.12), (0.16, -2.16)], 14)
    for k in range(6):
        a = k / 6 * TAU
        p.tube("Metal", bez((math.cos(a) * 0.15, math.sin(a) * 0.15, -2.15), (math.cos(a) * 0.36, math.sin(a) * 0.36, -2.33),
                            (0, 0, -2.56), 8), [0.04] * 9, 6)
    p.crystal("Glow", 0.15, 0.12, 0.12, 8, T(0, 0, -2.34))
    p.lathe("Metal", [(0.08, -2.54), (0.06, -2.66), (0.0, -2.8)], 8)
    return p


def elder_staff():
    p = Piece("W2ElderStaff", "elder")
    # a living-wood staff: a gnarled shaft that splits into three roots cradling a leaf crystal
    prof = [(0.07, -5.6), (0.085, -5.4), (0.09, -4.0), (0.08, -2.4), (0.085, -1.0), (0.1, 0.2), (0.12, 0.6)]
    p.lathe("Wood", prof, 9, phase=0.2)
    p.lathe("Metal", [(0.0, -5.75), (0.06, -5.7), (0.09, -5.6), (0.085, -5.5)], 9)
    p.wrapped_grip(-3.4, -2.3, 0.088, 6, "Grip", "Wrap", 0.3)
    for z in (-3.45, -2.25):
        p.lathe("Metal", [(0.085, z - 0.04), (0.105, z), (0.085, z + 0.04)], 9)
    for k in range(3):
        a = k / 3 * TAU
        root = bez((math.cos(a) * 0.08, math.sin(a) * 0.08, 0.55), (math.cos(a) * 0.4, math.sin(a) * 0.4, 1.2),
                   (math.cos(a + 0.6) * 0.1, math.sin(a + 0.6) * 0.1, 2.05), 10)
        p.tube("Wood", root, [0.075, 0.07, 0.065, 0.06, 0.055, 0.05, 0.045, 0.04, 0.035, 0.03, 0.02], 7)
        # a leaf off each root
        M = T(math.cos(a) * 0.36, math.sin(a) * 0.36, 1.0) @ rotz(a + math.pi / 2) @ rotx(-0.9)
        p.prism("Cloth", [(0, 0), (0.08, 0.12), (0.06, 0.3), (0, 0.42), (-0.06, 0.3), (-0.08, 0.12)], 0.025, M, dome=0.012)
    p.crystal("Glow", 0.14, 0.22, 0.32, 6, T(0, 0, 1.35))
    p.gem("Gem", 0.06, 0.05, 6, T(0, 0, 0.62) @ rotx(math.pi))
    p.lathe("Trim", [(0.1, 0.45), (0.135, 0.5), (0.1, 0.55)], 9)
    return p


def elder_dagger():
    p = Piece("W2ElderDagger", "elder")
    p.blade(1.25, lambda u: 0.06 + 0.12 * math.sin(min(u / 0.4, 1) * math.pi / 2) if u < 0.4 else 0.18 * (1 - ((u - 0.4) / 0.6) ** 1.4) ** 0.9,
            lambda u: 0.04 - 0.015 * u, z0=0.08, n=22, e=0.42, fuller=lambda u: (0.02, 0.012) if 0.05 < u < 0.8 else None)
    # guard: two curled leaves
    for s in (1, -1):
        p.prism("Metal", [(0, -0.05), (0.1, -0.06), (0.32, 0.0), (0.42, 0.08), (0.3, 0.05), (0.1, 0.05), (0, 0.05)],
                0.06, T(0, 0, 0.03) @ rotx(math.pi / 2) @ Matrix.Diagonal((s, 1, 1, 1)), bevel=0.12)
    p.wrapped_grip(-0.05, -0.6, 0.065, 4, "Grip", "Wrap", 0.3)
    p.lathe("Metal", [(0.05, -0.6), (0.08, -0.64), (0.07, -0.7)], 9)
    p.crystal("Glow", 0.05, 0.04, 0.1, 6, T(0, 0, -0.76))
    return p


def rapier():
    p = Piece("W2Rapier")
    p.blade(3.75, lambda u: 0.075 - 0.035 * u if u < 0.92 else (0.075 - 0.032) * (1 - (u - 0.92) / 0.08) ** 0.7,
            lambda u: 0.045 - 0.02 * u, z0=0.18, n=26, e=0.45)
    p.box("Metal", (0.16, 0.1, 0.22), (0, 0, 0.09), bevel=0.02)
    # swept hilt: straight quillons, a cup shell on the front, knuckle bow and side rings
    p.tube("Metal", [(-0.62, 0, 0.02), (0, 0, 0.0), (0.62, 0, 0.02)], [0.035, 0.05, 0.035], 7)
    for s in (1, -1):
        p.lathe("Trim", [(0.0, -0.04), (0.05, -0.02), (0.05, 0.02), (0.0, 0.04)], 8, T(0.66 * s, 0, 0.02) @ roty(math.pi / 2))
    p.lathe("Metal", [(0.06, 0.0), (0.3, 0.05), (0.42, 0.1), (0.44, 0.13)], 18, T(0, 0, 0.02) @ rotx(math.pi))
    p.torus("Metal", 0.24, 0.025, 18, 5, T(0, 0, -0.05) @ rotx(math.pi / 2), arc=(0.0, math.pi))
    p.torus("Metal", 0.24, 0.025, 18, 5, T(0, 0, -0.05) @ rotx(math.pi / 2) @ rotz(math.pi), arc=(0.0, math.pi))
    bow = bez((0.3, 0, 0.0), (0.42, 0, -0.6), (0.06, 0, -1.08), 12)
    p.tube("Metal", bow, [0.03] * 13, 6)
    p.wrapped_grip(-0.1, -1.05, 0.07, 9, "Grip", "Wrap", 0.3)
    p.lathe("Metal", [(0.06, -1.05), (0.1, -1.1), (0.11, -1.17), (0.08, -1.24), (0.0, -1.27)], 12)
    return p


def scabbard():
    p = Piece("W2Scabbard")
    # straight leather scabbard with a metal throat and chape, hanging from its mouth at the origin
    p.lathe("Cloth", [(0.12, -0.12), (0.12, -2.9), (0.08, -3.2), (0.04, -3.3)], 10, squash=2.2)
    p.lathe("Metal", [(0.0, -0.0), (0.14, -0.0), (0.14, -0.28), (0.125, -0.3)], 10, squash=2.2)
    p.lathe("Metal", [(0.13, -2.75), (0.13, -3.15), (0.06, -3.38), (0.0, -3.4)], 10, squash=2.2)
    for z in (-0.45, -1.2):
        p.lathe("Trim", [(0.125, z - 0.035), (0.135, z), (0.125, z + 0.035)], 10, squash=2.2)
    for y in (-0.14, 0.14):
        p.star("Trim", 0.08, 0.03, 4, 0.02, 0.01, T(0, y, -3.0))
    return p


def saya():
    p = Piece("W2Saya", "moon")
    # lacquered katana scabbard, curving with the blade, a cord knot at the mouth
    curve = lambda u: -0.28 * u ** 2
    rings = []
    n = 24
    for i in range(n + 1):
        u = i / n
        z = -0.02 - 3.38 * u
        cx = curve(u)
        w = 0.15 if u < 0.92 else 0.15 * (1 - (u - 0.92) / 0.08 * 0.55)
        t = 0.095 if u < 0.92 else 0.095 * (1 - (u - 0.92) / 0.08 * 0.55)
        rings.append([V(cx + math.cos(k / 10 * TAU) * w, math.sin(k / 10 * TAU) * t, z) for k in range(10)])
    p.rings("Cloth", rings, True, True)
    p.lathe("Metal", [(0.0, 0.0), (0.16, 0.0), (0.16, -0.12), (0.15, -0.14)], 10, squash=1.6)
    p.lathe("Metal", [(0.15, -3.1), (0.15, -3.3), (0.0, -3.42)], 10, T(-0.26, 0, 0), squash=1.6)
    for z in (-0.32, -0.42):
        p.lathe("Wrap", [(0.165, z - 0.025), (0.175, z), (0.165, z + 0.025)], 10, squash=1.6)
    p.star("Glow", 0.07, 0.025, 4, 0.02, 0.0, T(-0.03, -0.1, -0.75))
    return p


def scythe():
    p = Piece("W2Scythe")
    p.lathe("Wood", [(0.075, -5.2), (0.085, -5.1), (0.085, -2.0), (0.08, 0.5), (0.075, 0.7)], 10)
    p.lathe("Metal", [(0.0, -5.4), (0.07, -5.34), (0.1, -5.22), (0.09, -5.1)], 10)
    p.wrapped_grip(-4.6, -3.7, 0.088, 6, "Grip", "Wrap", 0.28)
    p.wrapped_grip(-2.2, -1.7, 0.088, 4, "Grip", "Wrap", 0.28)
    # a side handle (the snath's nib) and the collar
    p.tube("Wood", [(0, 0, -2.0), (0, -0.25, -1.9), (0, -0.4, -1.92)], [0.05, 0.05, 0.045], 7)
    p.lathe("Metal", [(0.08, 0.35), (0.12, 0.42), (0.12, 0.72), (0.09, 0.86)], 10)
    # the blade sweeps out to Roblox +x (Blender -x) from the top and curls down to a point
    def path(u):
        a = u * 1.15
        P = V(-(0.1 + 2.75 * math.sin(a) / math.sin(1.15)), 0, 0.62 + 0.25 * math.sin(u * math.pi) - 0.55 * u ** 2.2)
        D = V(-math.cos(a) * 2.75, 0, 0.25 * math.pi * math.cos(u * math.pi) - 1.21 * u ** 1.2).normalized()
        S = V(D.z, 0, -D.x)
        if S.z > 0:
            S = -S
        return P, S, V(0, 1, 0)
    p.blade(1.0, lambda u: 0.22 * (1 - u ** 1.8) + 0.004, lambda u: 0.05 - 0.02 * u, n=30, single=True, e=0.5,
            fuller=lambda u: (0.03, 0.015) if u < 0.7 else None, path=path)
    p.star("Trim", 0.14, 0.05, 4, 0.04, 0.03, T(0, -0.1, 0.6))
    return p


def great_axe():
    p = Piece("W2GreatAxe", "forge")
    p.lathe("Wood", [(0.1, -4.8), (0.11, -4.7), (0.11, -2.0), (0.1, 0.6), (0.09, 0.9)], 10)
    p.lathe("Metal", [(0.0, -5.05), (0.09, -4.98), (0.13, -4.86), (0.12, -4.72)], 10)
    p.wrapped_grip(-4.7, -3.3, 0.12, 8, "Grip", "Wrap", 0.32, diamond=True)
    p.lathe("Metal", [(0.11, -3.3), (0.15, -3.25), (0.15, -3.17), (0.11, -3.12)], 10)
    p.box("Metal", (0.38, 0.34, 1.0), (0, 0, 0.1), bevel=0.05, seg=2)
    for z in (-0.32, 0.52):
        p.box("Trim", (0.42, 0.37, 0.08), (0, 0, z), bevel=0.02)
    # a double-bit head: two broad crescents, each with a glowing forge rune
    axe_head(p, -0.62, 1.5, 1.1, spine=0.16, beard=0.3, t=0.1)
    axe_head(p, -0.62, 1.5, 1.1, spine=0.16, beard=0.3, t=0.1, M=rotz(math.pi))
    for s in (1, -1):
        for y, a in ((-0.09, math.pi / 2), (0.09, -math.pi / 2)):
            p.crystal("Glow", 0.06, 0.1, 0.1, 4, T(0.62 * s, y, 0.12) @ rotz(math.pi / 4), 0)
    p.crystal("Steel", 0.09, 0.0, 0.42, 4, T(0, 0, 0.62) @ rotz(math.pi / 4))
    return p


def build():
    return [aster_longsword(), aster_staff(), forge_greatsword(), forge_warhammer(), elder_leafblade(), elder_bow(),
            moon_glaive(), moon_katana(), training_sword(), knight_shield(),
            forge_waraxe(), aster_halberd(), elder_spear(), moon_dagger(),
            aster_arming(), aster_mace(), round_shield(),
            falchion(), scimitar(), ember_blade(), moon_blade(), rune_blade(), hero_sword(),
            elder_staff(), elder_dagger(), rapier(), scabbard(), saya(), scythe(), great_axe()]


BLADES = ("W2AsterLongsword", "W2ForgeGreatsword", "W2ElderLeafBlade", "W2MoonKatana", "W2TrainingSword", "W2MoonDagger",
          "W2AsterArming", "W2Falchion", "W2Scimitar", "W2EmberBlade", "W2MoonBlade", "W2RuneBlade", "W2HeroSword",
          "W2ElderDagger", "W2Rapier")


# ==================================================================== scene, checks, export

def unify(pc):
    """weld each material's mesh and point its normals outward"""
    for mat, bm in pc.bms.items():
        # 0.0025 also closes the tiny rings lathes leave at their poles (r clamped to 0.002)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.0025)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=list(bm.edges))
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))


def get_coll():
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL)
    if coll is None:
        coll = bpy.data.collections.new(COLL)
        scene.collection.children.link(coll)
    for ob in list(coll.objects):
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    return coll


def make_objects(pc, coll, mats, offset):
    out = []
    for mat, bm in pc.bms.items():
        name = f"{pc.name}__{mat}"
        me = bpy.data.meshes.get(name)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mats[mat])
        for poly in me.polygons:
            poly.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=math.radians(32))
        except Exception:
            for poly in me.polygons:
                poly.use_smooth = False
        ob = bpy.data.objects.new(name, me)
        ob["fw2_piece"] = pc.name
        coll.objects.link(ob)
        if kit_check is not None:
            kit_check.degenerate(ob, fix=True)
        ob.location = offset
        tris = sum(len(q.vertices) - 2 for q in me.polygons)
        vs = [v.co for v in me.vertices]
        lo = Vector(tuple(min(v[i] for v in vs) for i in range(3)))
        hi = Vector(tuple(max(v[i] for v in vs) for i in range(3)))
        out.append((mat, ob, (lo + hi) / 2, hi - lo, tris))
    return out


def run():
    os.makedirs(OUT, exist_ok=True)
    coll = get_coll()
    pal = ARGS[ARGS.index("--pal") + 1] if "--pal" in ARGS else None
    pieces = build()
    parts = {}
    report = []
    for i, pc in enumerate(pieces):
        unify(pc)
        mats = materials_for(pal or pc.faction or "aster")
        parts[pc.name] = make_objects(pc, coll, mats, (i * 3.2 - 14.4, -80.0, 0.0))
        t = sum(x[4] for x in parts[pc.name])
        report.append((pc.name, t, [x[0] for x in parts[pc.name]]))
    return pieces, parts, report


_matcache = {}


def materials_for(fac):
    if fac not in _matcache:
        out = {}
        for k, rgb in PALETTES[fac].items():
            name = f"fw2_{fac}_{k}"
            m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
            m.use_nodes = True
            b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            col = [(c / 255) ** 2.2 for c in rgb] + [1]
            b.inputs["Base Color"].default_value = col
            b.inputs["Roughness"].default_value = ROUGH.get(k, 0.7)
            b.inputs["Metallic"].default_value = 0.85 if k in METALS else 0.0
            if k == "Glow":
                b.inputs["Emission Color"].default_value = col
                b.inputs["Emission Strength"].default_value = 1.5
            m.diffuse_color = col
            out[k] = m
        _matcache[fac] = out
    return _matcache[fac]


def export(pieces, parts):
    coll = bpy.data.collections[COLL]
    keep = {}
    for ob in coll.objects:
        keep[ob.name] = ob.location.copy()
        ob.location = (0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in coll.objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(coll.objects))
    path = os.path.join(OUT, "WeaponKitV2.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="OFF", use_triangles=True,
        colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for ob in coll.objects:
        ob.location = keep[ob.name]
        ob.select_set(False)

    def rb(v):
        return (-v[0], v[2], v[1])

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") if abs(a) > 0.0004 else "0" for a in v)

    out = ["-- generated by art/weapon_kit_v2.py: per piece, meshes { material, centre x y z, size x y z } in studs,",
           "-- lo/hi the bounds; faction is the palette the piece is always drawn in (nil: the caller's)", "return {"]
    for pc in pieces:
        ps = parts[pc.name]
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))}, {fmt((s.x, s.z, s.y))} }}' for m, o, c, s, t in ps)
        lo = Vector(tuple(min(c[i] - s[i] / 2 for _, _, c, s, _ in ps) for i in range(3)))
        hi = Vector(tuple(max(c[i] + s[i] / 2 for _, _, c, s, _ in ps) for i in range(3)))
        a, b = rb(lo), rb(hi)
        rlo = (min(a[0], b[0]), min(a[1], b[1]), min(a[2], b[2]))
        rhi = (max(a[0], b[0]), max(a[1], b[1]), max(a[2], b[2]))
        fac = f'"{pc.faction}"' if pc.faction else "nil"
        out.append(f'\t{pc.name} = {{ kind = "{pc.kind}", faction = {fac}, lo = {{ {fmt(rlo)} }}, hi = {{ {fmt(rhi)} }},')
        out.append(f"\t\tmeshes = {{ {ms} }},")
        out.append("\t\tslots = {} },")
    out.append("}")
    open(os.path.join(HERE, "..", "src", "server", "Map", "WeaponKitV2Data.luau"), "w").write("\n".join(out) + "\n")
    return path, os.path.getsize(path)


PIECES, PARTS, REPORT = run()
for r in REPORT:
    print(r[0], r[1], "tris", r[2])
print("TOTAL", sum(r[1] for r in REPORT))
if "--export" in ARGS:
    print("FBX", export(PIECES, PARTS))
