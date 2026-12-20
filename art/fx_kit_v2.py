"""Skill effect meshes v2 (crescent slash, starburst, shock ring, void afterimage shards, four-point star).
Same conventions as the friend kit's build_skillfx.py so they drop into ReplicatedStorage.Meshes.SkillFx and
src/shared/Data/FxMeshes.luau: Blender up +Z, forward +Y, 1 unit = 1 stud, plain untextured (the game colours them).
Live Blender (MCP): exec(open(r"E:/Roblox Games/anime-fighter/art/fx_kit_v2.py").read(), {"ARGV": ["--export"]})
Objects go into the collection `faeascent_weapons_v2_fx` (a child of faeascent_weapons_v2).
Writes art/out/weapons_v2/SkillFxV2.fbx and art/out/weapons_v2/skill_fx_v2.json (size and centre in game axes).
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = r"E:/Roblox Games/anime-fighter/art"
try:
    ARGS = ARGV  # noqa: F821
except NameError:
    ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "weapons_v2")
TAU = math.tau
PARENT = "faeascent_weapons_v2"
sys.path.insert(0, HERE)
try:
    import kit_check
except ImportError:
    kit_check = None
COLL = "faeascent_weapons_v2_fx"


def V(*a):
    return Vector(a if len(a) == 3 else a[0])


class Mesh:
    def __init__(self):
        self.verts, self.faces = [], []

    def add(self, verts, faces, M=None):
        o = len(self.verts)
        self.verts += [(M @ V(v)) if M is not None else V(v) for v in verts]
        self.faces += [[o + i for i in f] for f in faces if len(set(f)) >= 3]

    def loft(self, rings, cap0=True, cap1=True, M=None):
        n = len(rings[0])
        verts = [V(p) for r in rings for p in r]
        faces = []
        for i in range(len(rings) - 1):
            for k in range(n):
                m = (k + 1) % n
                faces.append([i * n + k, i * n + m, (i + 1) * n + m, (i + 1) * n + k])
        for ci, on in ((0, cap0), (1, cap1)):
            if not on:
                continue
            ring = rings[0] if ci == 0 else rings[-1]
            base = 0 if ci == 0 else (len(rings) - 1) * n
            verts.append(sum((V(p) for p in ring), Vector()) / n)
            j = len(verts) - 1
            for k in range(n):
                m = (k + 1) % n
                faces.append([base + m, base + k, j] if ci == 0 else [base + k, base + m, j])
        self.add(verts, faces, M)

    def star(self, R, r, pts, thick, dome, M=None, phase=0.0):
        """a faceted star in the xy plane, raised points on +z and -z"""
        ring = []
        for k in range(pts * 2):
            a = k / (pts * 2) * TAU + phase
            rr = R if k % 2 == 0 else r
            ring.append((math.cos(a) * rr, math.sin(a) * rr))
        n = len(ring)
        verts = [V(x, y, -thick / 2) for x, y in ring] + [V(x, y, thick / 2) for x, y in ring]
        verts += [V(0, 0, -thick / 2 - dome), V(0, 0, thick / 2 + dome)]
        a, b = 2 * n, 2 * n + 1
        faces = []
        for k in range(n):
            m = (k + 1) % n
            faces.append([k, m, n + m, n + k])
            faces.append([m, k, a])
            faces.append([n + k, n + m, b])
        self.add(verts, faces, M)

    def shard(self, base, top, r, sides=5, seed=0, M=None):
        rnd = random.Random(seed)
        base, top = V(base), V(top)
        d = (top - base).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a)
        rings = []
        for t, s in ((0.0, 0.7), (0.25, 1.0), (0.7, 0.75)):
            p = base + (top - base) * t
            rings.append([p + (a * math.cos(k / sides * TAU) + b * math.sin(k / sides * TAU)) * r * s * rnd.uniform(0.75, 1.2)
                          for k in range(sides)])
        rings.append([top] * sides)
        self.loft(rings, True, False, M)

    def bar(self, p0, p1, w0, w1=None, th=0.03):
        """a flat strip on the xy plane from p0 to p1, w0 wide at p0 and w1 at p1, th thick"""
        p0, p1 = V(p0[0], p0[1], 0), V(p1[0], p1[1], 0)
        d = (p1 - p0)
        if d.length < 1e-6:
            return
        s = V(-d.y, d.x, 0).normalized()
        w1 = w0 if w1 is None else w1
        q = [p0 + s * w0 / 2, p1 + s * w1 / 2, p1 - s * w1 / 2, p0 - s * w0 / 2]
        verts = [v + V(0, 0, th / 2) for v in q] + [v - V(0, 0, th / 2) for v in q]
        self.add(verts, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])

    def band(self, r0, r1, th, n=64):
        rings = []
        for i in range(n):
            a = i / n * TAU
            c, s_ = math.cos(a), math.sin(a)
            rings.append([V(c * r0, s_ * r0, th / 2), V(c * r1, s_ * r1, th / 2), V(c * r1, s_ * r1, -th / 2),
                          V(c * r0, s_ * r0, -th / 2)])
        rings.append(rings[0])
        self.loft(rings, False, False)


def crescent():
    m = Mesh()
    n = 44
    rings = []
    for i in range(n + 1):
        u = i / n
        a = math.radians(-100 + 200 * u)
        d = V(math.sin(a), math.cos(a), 0)
        w = 0.36 * math.sin(u * math.pi) ** 1.2 + 0.002
        th = 0.075 * math.sin(u * math.pi) ** 0.8 + 0.002
        ro = 1.0
        ri = ro - w
        rr = ro - w * 0.28  # the ridge sits near the cutting edge
        rings.append([d * ro, d * rr + V(0, 0, th), d * (ri + w * 0.35) + V(0, 0, th * 0.5), d * ri,
                      d * (ri + w * 0.35) - V(0, 0, th * 0.5), d * rr - V(0, 0, th)])
    rings[0] = [rings[0][0]] * 6
    rings[-1] = [rings[-1][0]] * 6
    m.loft(rings, False, False)
    # trailing wisps off the inner edge, swept back like a brush stroke
    for k, (u, ln) in enumerate(((0.3, 0.32), (0.42, 0.44), (0.55, 0.5), (0.68, 0.4), (0.8, 0.26))):
        a = math.radians(-100 + 200 * u)
        d = V(math.sin(a), math.cos(a), 0)
        w = 0.36 * math.sin(u * math.pi) ** 1.2
        root = d * (1.0 - w * 0.9)
        side = V(-d.y, d.x, 0) * 0.07
        tip = root - d * ln + V(-d.y, d.x, 0) * (ln * 0.5)
        th = 0.02
        m.add([root + side, root - side, tip, root + V(0, 0, th), root - V(0, 0, th)],
              [[0, 3, 2], [3, 1, 2], [1, 4, 2], [4, 0, 2], [0, 1, 3], [1, 0, 4]])
    return m


def starburst():
    m = Mesh()
    m.star(1.0, 0.24, 8, 0.08, 0.22)
    m.star(0.62, 0.16, 4, 0.06, 0.32, Matrix.Translation((0, 0, 0.02)) @ Matrix.Rotation(math.pi / 8, 4, "Z"))
    return m


def shock_ring():
    m = Mesh()
    n = 64
    rings = []
    prof = [(0.8, 0.0), (0.93, 0.13), (1.0, 0.0), (0.93, -0.02)]
    for i in range(n):
        a = i / n * TAU
        rings.append([V(math.cos(a) * r, math.sin(a) * r, z) for r, z in prof])
    rings.append(rings[0])
    m.loft(rings, False, False)
    for k in range(16):
        a = k / 16 * TAU
        d = V(math.cos(a), math.sin(a), 0)
        h = 0.45 if k % 2 == 0 else 0.26
        m.shard(d * 0.9, d * (0.9 + h * 0.35) + V(0, 0, h), 0.05, 4, k)
    return m


def afterimage():
    m = Mesh()
    m.shard((0, 0, 0), (0.12, 0.05, 2.0), 0.22, 5, 1)
    m.shard((0.18, -0.06, 0.0), (0.62, -0.18, 1.35), 0.15, 5, 2)
    m.shard((-0.16, 0.08, 0.0), (-0.55, 0.22, 1.1), 0.14, 5, 3)
    m.shard((0.05, 0.16, 0.0), (0.1, 0.5, 0.75), 0.1, 4, 4)
    return m


def star4():
    m = Mesh()
    # stands upright facing forward (+y in Blender)
    m.star(1.0, 0.26, 4, 0.12, 0.14, Matrix.Rotation(math.pi / 2, 4, "X"), phase=math.pi / 2)
    m.star(0.45, 0.14, 4, 0.1, 0.1, Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi / 4, 4, "Z"), phase=math.pi / 2)
    return m


def rune_circle():
    m = Mesh()
    th = 0.03
    # two bands with a ring of glyphs between them, an eight-point star inside, a small star at the centre
    m.band(0.93, 1.0, th, 72)
    m.band(0.66, 0.7, th, 64)
    m.band(0.3, 0.33, th, 40)
    glyphs = [((0, -1), (0, 1)), ((-1, -1), (1, 1)), ((-1, 1), (0, -1), (1, 1)), ((-1, 0), (1, 0), (0, 1)),
              ((0, -1), (0, 1), (1, 1)), ((-1, -1), (0, 1), (1, -1))]
    for k in range(24):
        a = (k + 0.5) / 24 * TAU
        c = V(math.cos(a), math.sin(a), 0) * 0.815
        rad, tan = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        g = glyphs[k % len(glyphs)]
        pts = [c + tan * x * 0.045 + rad * y * 0.065 for x, y in g]
        for p0, p1 in zip(pts, pts[1:]):
            m.bar(p0, p1, 0.022, th=th)
    for k in range(8):
        a0, a1 = k / 8 * TAU, (k + 3) / 8 * TAU
        m.bar((math.cos(a0) * 0.66, math.sin(a0) * 0.66), (math.cos(a1) * 0.66, math.sin(a1) * 0.66), 0.028, th=th)
    m.star(0.26, 0.08, 4, th, 0.0, phase=math.pi / 4)
    return m


def crack():
    m = Mesh()
    rnd = random.Random(7)
    th = 0.04
    # jagged cracks running out from the centre, each splitting once or twice
    def run(p, a, length, w, depth):
        steps = 5
        for i in range(steps):
            a += rnd.uniform(-0.45, 0.45)
            seg = length / steps * rnd.uniform(0.8, 1.2)
            q = (p[0] + math.cos(a) * seg, p[1] + math.sin(a) * seg)
            w1 = w * (1 - (i + 1) / (steps + 0.6))
            m.bar(p, q, w * (1 - i / (steps + 0.6)) + 0.004, w1 + 0.004, th)
            if depth > 0 and i in (1, 3) and rnd.random() < 0.8:
                run(q, a + rnd.choice((-1, 1)) * rnd.uniform(0.5, 0.9), length * 0.45, w1 * 0.8, depth - 1)
            p = q
    for k in range(7):
        a = k / 7 * TAU + rnd.uniform(-0.2, 0.2)
        run((0.0, 0.0), a, rnd.uniform(0.75, 0.95), 0.09, 1)
    m.star(0.16, 0.07, 7, th, 0.0)
    return m


# ---- stand-ins for the friend kit's element meshes, same names with fx2_, same footprint, origin where theirs is


def lathe(m, prof, sides, jitter=0.0, seed=0, twist=0.0, M=None):
    rnd = random.Random(seed)
    rings = []
    for j, (r, z) in enumerate(prof):
        ring = []
        for k in range(sides):
            a = k / sides * TAU + twist * z
            rr = r * (1 + rnd.uniform(-jitter, jitter)) if 0 < j < len(prof) - 1 else r
            ring.append(V(math.cos(a) * rr, math.sin(a) * rr, z))
        rings.append(ring)
    cap0, cap1 = prof[0][0] > 1e-4, prof[-1][0] > 1e-4
    if not cap0:
        rings[0] = [V(0, 0, prof[0][1])] * sides
    if not cap1:
        rings[-1] = [V(0, 0, prof[-1][1])] * sides
    m.loft(rings, cap0, cap1, M)


def boulder():
    m = Mesh()
    # a faceted rock: an octahedral blob with every vertex pushed in or out
    rnd = random.Random(11)
    rings = []
    rows, cols = 6, 9
    for j in range(1, rows):
        phi = j / rows * math.pi
        ring = []
        for k in range(cols):
            th = k / cols * TAU + j * 0.3
            r = rnd.uniform(0.82, 1.08)
            ring.append(V(math.sin(phi) * math.cos(th) * 0.92 * r, math.sin(phi) * math.sin(th) * 0.96 * r,
                          math.cos(phi) * 0.78 * r))
        rings.append(ring)
    rings.insert(0, [V(0.05, 0.02, 0.8)] * cols)
    rings.append([V(-0.04, 0, -0.76)] * cols)
    m.loft(rings[::-1], False, False)
    return m


def drop():
    m = Mesh()
    prof = [(0.0, 0.0)] + [(math.sin(t * math.pi) ** 0.9 * 0.56 * (1 - t * 0.35) if t < 0.62 else 0.56 * 0.78 * (1 - (t - 0.62) / 0.38) ** 1.3, t * 1.6)
                           for t in (i / 14 for i in range(1, 14))] + [(0.0, 1.6)]
    lathe(m, prof, 14)
    return m


def flame():
    m = Mesh()
    # three twisting tongues round a core
    lathe(m, [(0.0, 0.0), (0.42, 0.15), (0.5, 0.5), (0.4, 1.0), (0.22, 1.6), (0.0, 2.2)], 10, 0.12, 3, twist=0.6)
    for k in range(3):
        a = k / 3 * TAU
        base = V(math.cos(a) * 0.22, math.sin(a) * 0.22, 0.25)
        tip = V(math.cos(a + 0.9) * 0.36, math.sin(a + 0.9) * 0.36, 1.45 + 0.35 * k / 2)
        m.shard(base, tip, 0.16, 6, 20 + k)
    lathe(m, [(0.0, 1.5), (0.1, 1.7), (0.0, 2.4)], 6)
    return m


def ring():
    m = Mesh()
    m.band(0.86, 1.0, 0.06, 64)
    return m


def rock_spike():
    m = Mesh()
    m.shard((0, 0, 0), (0.06, 0.02, 2.27), 0.34, 6, 31)
    m.shard((0.22, 0.12, 0), (0.42, 0.26, 1.1), 0.17, 5, 32)
    m.shard((-0.2, -0.16, 0), (-0.4, -0.3, 0.85), 0.15, 5, 33)
    return m


def shard():
    m = Mesh()
    rings = []
    for z, r in ((0.0, 0.0), (0.12, 0.17), (0.95, 0.2), (1.4, 0.0)):
        rings.append([V(math.cos(k / 6 * TAU) * r * (0.9 if k % 2 else 1.0), math.sin(k / 6 * TAU) * r, z) for k in range(6)])
    m.loft(rings, False, False)
    return m


def splash():
    m = Mesh()
    # a crown of water: a short open ring with points rising off its rim
    lathe(m, [(0.7, 0.0), (0.82, 0.1), (0.95, 0.4), (0.9, 0.45), (0.76, 0.12), (0.62, 0.02)], 32)
    for k in range(10):
        a = k / 10 * TAU
        d = V(math.cos(a), math.sin(a), 0)
        h = 1.2 if k % 2 == 0 else 0.85
        m.shard(d * 0.88 + V(0, 0, 0.3), d * 1.0 + V(0, 0, h), 0.06, 5, 40 + k)
    return m


def tornado():
    m = Mesh()
    # a funnel of three twisted bands, wide at the top
    for k in range(3):
        rings = []
        n = 28
        for i in range(n + 1):
            t = i / n
            z = t * 3.1
            r = 0.15 + 0.85 * t ** 1.4
            a0 = k / 3 * TAU + t * 5.0
            ring = []
            for j, (da, dr, dz) in enumerate(((0, 0, 0.0), (0.9, 0.04, 0.05), (0.9, -0.04, 0.0), (0.0, -0.05, -0.03))):
                a = a0 + da * (0.5 + 0.5 * t)
                ring.append(V(math.cos(a) * (r + dr), math.sin(a) * (r + dr), z + dz))
            rings.append(ring)
        m.loft(rings, True, True)
    return m


def ribbon(m, path, width, thick, up=None):
    """a flat ribbon along path (list of Vectors), width across, thick along up (default +z), tapered at both ends"""
    n = len(path)
    rings = []
    for i, p in enumerate(path):
        p = V(p)
        d = (V(path[min(i + 1, n - 1)]) - V(path[max(i - 1, 0)])).normalized()
        u = V(up) if up is not None else V(0, 0, 1)
        side = d.cross(u).normalized()
        nrm = side.cross(d).normalized()
        t = i / (n - 1)
        k = math.sin(t * math.pi) ** 0.6 + 0.02
        w, h = width * k / 2, thick * k / 2
        rings.append([p + side * w, p + nrm * h, p - side * w, p - nrm * h])
    m.loft(rings, True, True)


def gust():
    m = Mesh()
    for k in range(2):
        path = []
        for i in range(41):
            t = i / 40
            a = k * math.pi + t * TAU * 0.85
            r = 0.95 - 0.55 * t
            path.append(V(math.cos(a) * r, math.sin(a) * r * 0.81, 0.03 + 0.3 * t))
        ribbon(m, path, 0.34, 0.06)
    return m


def leaf():
    m = Mesh()
    rings = []
    for i in range(13):
        t = i / 12
        y = -0.6 + 1.2 * t
        w = 0.223 * math.sin(t * math.pi) ** 0.8 + 0.002
        lift = 0.1 * math.sin(t * math.pi)
        th = 0.035 * math.sin(t * math.pi) + 0.003
        rings.append([V(w, y, lift - 0.02), V(0, y, lift + th + 0.03), V(-w, y, lift - 0.02), V(0, y, lift - th)])
    m.loft(rings, True, True)
    return m


def thorn():
    m = Mesh()
    rings = []
    n = 14
    for i in range(n + 1):
        t = i / n
        c = V(0, -0.2 + 0.72 * t ** 2, 1.346 * t)
        r = 0.32 * (1 - t) ** 1.1 + 0.004
        rings.append([c + V(math.cos(k / 7 * TAU) * r, math.sin(k / 7 * TAU) * r * 0.85, 0) for k in range(7)])
    m.loft(rings, True, True)
    return m


def claw():
    m = Mesh()
    # three torn marks in the x-z plane, facing the front, slanting down to the right
    for k, x in enumerate((-0.6, 0.0, 0.6)):
        path = []
        for i in range(17):
            t = i / 16
            path.append(V(x + 0.32 * (t - 0.5) + 0.12 * math.sin(t * math.pi), 0, 1.15 - 2.3 * t))
        ribbon(m, path, 0.28 - 0.04 * abs(k - 1), 0.06, up=(0, 1, 0))
    return m


def wave():
    m = Mesh()
    # a curling wave: a profile in the y-z plane, swept along x, its lip curling forward (+y)
    prof = []
    for i in range(15):
        t = i / 14
        a = math.pi * 1.05 * t
        r = 0.75 - 0.3 * t
        prof.append((-0.26 - math.cos(a) * 0.1 + math.sin(a) * r * 0.9 * t ** 0.3 + (0.6 * t - 0.4),
                     -0.15 + (1 - math.cos(a)) * 0.77 * (0.6 + 0.4 * t)))
    rings = []
    nx = 12
    for j in range(nx + 1):
        x = -1.2 + 2.4 * j / nx
        fall = 1 - (abs(x) / 1.2) ** 3 * 0.45
        ring = []
        for (y, z) in prof:
            ring.append(V(x, y, -0.15 + (z + 0.15) * fall))
        th = 0.05
        ring += [V(x, y - th, -0.15 + (z + 0.15) * fall - th) for (y, z) in reversed(prof)]
        rings.append(ring)
    m.loft(rings, True, True)
    return m


def note():
    m = Mesh()
    th = 0.12
    def disc(cx, cz, rx, rz, tilt, n=14):
        ring = []
        for k in range(n):
            a = k / n * TAU
            x, z = math.cos(a) * rx, math.sin(a) * rz
            ring.append((cx + x * math.cos(tilt) - z * math.sin(tilt), cz + x * math.sin(tilt) + z * math.cos(tilt)))
        verts = [V(x, -th / 2, z) for x, z in ring] + [V(x, th / 2, z) for x, z in ring]
        faces = [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
        faces += [list(range(n))[::-1], [n + k for k in range(n)]]
        m.add(verts, faces)
    disc(-0.13, -0.08, 0.2, 0.14, 0.45)
    def slab(x0, z0, x1, z1, w):
        d = V(x1 - x0, 0, z1 - z0).normalized()
        s_ = V(-d.z, 0, d.x) * w / 2
        q = [V(x0, 0, z0) + s_, V(x1, 0, z1) + s_, V(x1, 0, z1) - s_, V(x0, 0, z0) - s_]
        verts = [v - V(0, th / 2, 0) for v in q] + [v + V(0, th / 2, 0) for v in q]
        m.add(verts, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    slab(0.04, -0.02, 0.06, 1.25, 0.06)
    slab(0.06, 1.25, 0.42, 0.95, 0.07)
    slab(0.42, 0.95, 0.38, 0.62, 0.06)
    return m


def bolt():
    m = Mesh()
    pts = [(0.05, 1.3), (-0.22, 0.6), (0.06, 0.62), (-0.2, -0.5)]
    pts2 = [(0.27, 1.3), (0.02, 0.78), (0.28, 0.8), (-0.2, -0.5)]
    th = 0.14
    outline = pts + pts2[::-1][1:-1]
    outline = [(0.05, 1.3), (0.27, 1.3), (0.06, 0.8), (0.28, 0.8), (-0.2, -0.5), (0.02, 0.62), (-0.22, 0.6)]
    n = len(outline)
    verts = [V(x, -th / 2, z) for x, z in outline] + [V(x, th / 2, z) for x, z in outline]
    faces = [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
    # the outline is not convex: fan the caps from the two halves
    caps = [[0, 1, 2, 6], [2, 3, 4, 5], [2, 5, 6]]
    faces += [c[::-1] for c in caps] + [[n + i for i in c] for c in caps]
    m.add(verts, faces)
    return m


def gear():
    m = Mesh()
    th = 0.22
    ring = []
    teeth = 10
    for k in range(teeth * 4):
        a = k / (teeth * 4) * TAU
        r = 0.8 if (k % 4) in (1, 2) else 0.64
        ring.append((math.cos(a) * r, math.sin(a) * r))
    n = len(ring)
    hole = [(math.cos(k / n * TAU) * 0.22, math.sin(k / n * TAU) * 0.22) for k in range(n)]
    verts = [V(x, y, -th / 2) for x, y in ring] + [V(x, y, th / 2) for x, y in ring]
    verts += [V(x, y, -th / 2) for x, y in hole] + [V(x, y, th / 2) for x, y in hole]
    faces = []
    for k in range(n):
        j = (k + 1) % n
        faces.append([k, j, n + j, n + k])
        faces.append([2 * n + j, 2 * n + k, 3 * n + k, 3 * n + j])
        faces.append([2 * n + k, 2 * n + j, j, k])
        faces.append([n + k, n + j, 3 * n + j, 3 * n + k])
    m.add(verts, faces)
    return m


def shield():
    m = Mesh()
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    for e in bm.edges:
        a, b = e.verts[0].co.copy(), e.verts[1].co.copy()
        d = (b - a).normalized()
        out = ((a + b) / 2).normalized()
        side = d.cross(out).normalized() * 0.03
        o2 = out * 0.025
        q = [a + side, b + side, b - side, a - side]
        verts = [v - o2 for v in q] + [v + o2 for v in q]
        m.add(verts, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    bm.free()
    return m


def funnel():
    m = Mesh()
    prof = [(0.12 + 0.83 * (i / 16) ** 1.5, 3.01 * i / 16) for i in range(17)]
    outer = [(r, z) for r, z in prof]
    inner = [(max(r - 0.03, 0.05), z) for r, z in reversed(prof)]
    lathe(m, outer + inner + [outer[0]], 20, twist=0.0)
    return m


BUILD = {
    "fx2_crescent": (crescent, "Crescent Wave and big slashes: a sharp crescent with trailing wisps, flat, bulging forward"),
    "fx2_starburst": (starburst, "Starfall landing: an eight-point star lying on the ground"),
    "fx2_shockring": (shock_ring, "ground shock ring with shards standing up round it"),
    "fx2_afterimage": (afterimage, "Void Step: a cluster of dark shards left where the body was"),
    "fx2_star4": (star4, "upright four-point star for hit flashes and falling stars"),
    "fx2_rune_circle": (rune_circle, "floor brand: a magic circle of two bands, glyphs and an eight-point star, lying flat"),
    "fx2_crack": (crack, "earth brand: jagged cracks running out from the impact point, lying flat"),
    "fx2_boulder": (boulder, "earth: a faceted rock, centred"),
    "fx2_drop": (drop, "water: a drop standing on its base"),
    "fx2_flame": (flame, "fire: twisting tongues of flame standing on their base"),
    "fx2_ring": (ring, "a flat thin ring"),
    "fx2_rock_spike": (rock_spike, "earth: a cluster of rock spikes standing on their base"),
    "fx2_shard": (shard, "shadow and wild: a six-sided crystal shard standing on its base"),
    "fx2_splash": (splash, "water: a crown splash on its base"),
    "fx2_tornado": (tornado, "wind: a funnel of twisted bands, narrow end down"),
    "fx2_gust": (gust, "wind: a flat swirl of two ribbons"),
    "fx2_leaf": (leaf, "wind: a leaf-shaped blade pointing forward"),
    "fx2_thorn": (thorn, "wild: a curved thorn growing out of the ground, bending forward"),
    "fx2_claw": (claw, "beast: three claw marks in the air, facing the front"),
    "fx2_wave": (wave, "water: a curling wave, its lip forward"),
    "fx2_note": (note, "song: a music note facing the front"),
    "fx2_bolt": (bolt, "spark: a lightning bolt facing the front"),
    "fx2_gear": (gear, "forge: a flat cog"),
    "fx2_shield": (shield, "guard: a lattice shell, radius 1"),
    "fx2_funnel": (funnel, "wind: the thin open body of a tornado, narrow end down"),
}


def coll():
    parent = bpy.data.collections.get(PARENT)
    if parent is None:
        parent = bpy.data.collections.new(PARENT)
        bpy.context.scene.collection.children.link(parent)
    c = bpy.data.collections.get(COLL)
    if c is None:
        c = bpy.data.collections.new(COLL)
        parent.children.link(c)
    for ob in list(c.objects):
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    return c


def run():
    c = coll()
    mat = bpy.data.materials.get("fw2_fx_white") or bpy.data.materials.new("fw2_fx_white")
    made, info = [], {}
    for i, (name, (fn, purpose)) in enumerate(BUILD.items()):
        mm = fn()
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in mm.verts]
        for f in mm.faces:
            try:
                bm.faces.new([vs[j] for j in f])
            except ValueError:
                pass
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=list(bm.edges))
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        old = bpy.data.meshes.get(name)
        if old is not None and old.users == 0:
            bpy.data.meshes.remove(old)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        c.objects.link(ob)
        if kit_check is not None:
            kit_check.degenerate(ob, fix=True)
            kit_check.inside_out(ob, fix=True)
        ob.location = (i * 3.0 - 6.0, -95.0, 0.0)
        me.calc_loop_triangles()
        lo = Vector(tuple(min(v.co[k] for v in me.vertices) for k in range(3)))
        hi = Vector(tuple(max(v.co[k] for v in me.vertices) for k in range(3)))
        size, centre = hi - lo, (hi + lo) / 2
        info[name] = {"size": [round(size.x, 4), round(size.z, 4), round(size.y, 4)],
                      "centre": [round(centre.x, 4), round(centre.z, 4), round(-centre.y, 4)],
                      "triangles": len(me.loop_triangles), "purpose": purpose}
        made.append(ob)
    return c, made, info


def export(made, info):
    os.makedirs(OUT, exist_ok=True)
    keep = {o.name: o.location.copy() for o in made}
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.location = (0, 0, 0)
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    path = os.path.join(OUT, "SkillFxV2.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, global_scale=1.0,
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True,
        colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in made:
        o.location = keep[o.name]
        o.select_set(False)
    with open(os.path.join(OUT, "skill_fx_v2.json"), "w") as f:
        json.dump(info, f, indent=1)
    return path


C, MADE, INFO = run()
for k, v in INFO.items():
    print(k, v["triangles"], v["size"], v["centre"])
if "--export" in ARGS:
    print("FBX", export(MADE, INFO))
