"""Dual daggers and spear, second design (2027-01-01): slim recurved blades, hooked backs, claw guards.

    python3 art/weapons/daggers_2027.py [--fast]            wood, iron, fae: model, check, bake, FBX (--fast: no bake/FBX)
    python3 art/weapons/daggers_2027.py --warden [--fast]   the warden pieces, one PBR atlas (--fast: 512 px, no FBX)
    python3 art/weapons/daggers_2027.py --look              renders
    python3 art/weapons/daggers_2027.py --json              art/weapons/daggers_2027.json, ROWS.md and the overviews

Kit space as art/held_weapons.py: hand at the origin, tip to +z, sharp edge +x (Roblox +y), flats facing y. Roblox
gets (kit y, kit x, -kit z). The left dagger is authored like the right one and then mirrored in x, so its sharp edge
is Roblox -y and its spine +y, which is the side convention of the night 31 left mesh."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
OUT = os.path.join(ART, "out", "dagger_weapons")
STD = os.path.join(OUT, "std")
WAR = os.path.join(OUT, "warden")
SHOTS = os.path.join(OUT, "shots")
JSON = os.path.join(HERE, "daggers_2027.json")
TIERS = ("wood", "iron", "fae")
ALL = TIERS + ("warden",)
PARTS = ("dual_blades", "dual_blades_off", "spear")
TAU = math.tau
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ART, "mobs"))

# ============================================================================== geometry (plain tuples)


def lerp(a, b, t):
    return a + (b - a) * t


def spline(points, n):
    """Catmull-Rom through the points (any dimension), n steps a span."""
    p = [tuple(q) for q in points]
    if len(p) < 3:
        return p
    first = tuple(2 * a - b for a, b in zip(p[0], p[1]))
    last = tuple(2 * a - b for a, b in zip(p[-1], p[-2]))
    p = [first] + p + [last]
    out = []
    for k in range(1, len(p) - 2):
        a, b, c, d = p[k - 1:k + 3]
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - s) * t * t + (3 * q - o - 3 * r + s) * t ** 3)
                             for o, q, r, s in zip(a, b, c, d)))
    out.append(p[-2])
    return out


def outline(*chains, n=5):
    """A closed outline of (x, z): every chain is a smooth curve, where two chains meet there is a corner."""
    out = []
    for chain in chains:
        for q in spline(chain, n):
            if not out or math.dist(q, out[-1]) > .004:
                out.append(q)
    if math.dist(out[0], out[-1]) < .004:
        out.pop()
    return out


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def inset(poly, d):
    """Each vertex moved inwards on the mitre (d: one width, or one for each edge i to i + 1); where two have passed each
    other they are drawn into one."""
    n = len(poly)
    sign = 1 if area(poly) > 0 else -1
    ds = list(d) if isinstance(d, (list, tuple)) else [d] * n
    normals = []
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz) or 1
        normals.append((-dz / l * sign, dx / l * sign))
    inner = []
    for i in range(n):
        n0, n1, d0, d1 = normals[i - 1], normals[i], ds[i - 1], ds[i]
        c = n0[0] * n1[0] + n0[1] * n1[1]
        if c > .96:
            k = (d0 + d1) / 2 / (1 + c)
            v = ((n0[0] + n1[0]) * k, (n0[1] + n1[1]) * k)
        else:
            q = max(1 - c * c, .03)
            p0, p1 = (d0 - c * d1) / q, (d1 - c * d0) / q
            v = (n0[0] * p0 + n1[0] * p1, n0[1] * p0 + n1[1] * p1)
            l, top = math.hypot(*v), 4 * max(d0, d1)
            if l > top:
                v = (v[0] * top / l, v[1] * top / l)
        inner.append((poly[i][0] + v[0], poly[i][1] + v[1]))
    group = list(range(n))      # vertices sharing one inner point

    def find(i):
        while group[i] != i:
            group[i] = group[group[i]]
            i = group[i]
        return i
    for _ in range(60):
        changed = False
        for i in range(n):
            j = (i + 1) % n
            a, b = find(i), find(j)
            if a == b:
                continue
            e = (poly[j][0] - poly[i][0], poly[j][1] - poly[i][1])
            f = (inner[b][0] - inner[a][0], inner[b][1] - inner[a][1])
            if e[0] * f[0] + e[1] * f[1] <= 0 or math.hypot(*f) < .006:
                ca = sum(1 for k in range(n) if find(k) == a)
                cb = sum(1 for k in range(n) if find(k) == b)
                inner[a] = tuple((p * ca + q * cb) / (ca + cb) for p, q in zip(inner[a], inner[b]))
                group[b] = a
                changed = True
        # two stretches that cross: draw in the shorter loop between them
        loop = [i for i in range(n) if find(i) != find(i - 1)]
        pts = [inner[find(i)] for i in loop]
        hit = crossing(pts)
        if hit:
            i, j = hit
            m = len(pts)
            between = [(i + 1 + k) % m for k in range((j - i) % m)]
            if len(between) > m / 2:
                between = [(j + 1 + k) % m for k in range((i - j) % m)]
            roots = [find(loop[k]) for k in between]
            centre = tuple(sum(inner[r][c] for r in roots) / len(roots) for c in (0, 1))
            for r in roots[1:]:
                group[r] = roots[0]
            inner[roots[0]] = centre
            changed = True
        if not changed:
            break
    return [find(i) for i in range(n)], inner


def crossing(pts):
    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    m = len(pts)
    for i in range(m):
        a, b = pts[i], pts[(i + 1) % m]
        for j in range(i + 2, m):
            if (j + 1) % m == i:
                continue
            c, d = pts[j], pts[(j + 1) % m]
            if side(a, b, c) * side(a, b, d) < -1e-12 and side(c, d, a) * side(c, d, b) < -1e-12:
                return i, j
    return None


class Model:
    """The solids of one weapon piece: (role, verts, faces, hard) and, for a plate, which faces are the honed bevel."""

    def __init__(self):
        self.solids = []
        self.shapes = []

    def add(self, role, verts, faces, hard=30, roles=None):
        """roles: one for each face, for a solid of several metals."""
        self.solids.append(dict(role=role, verts=verts, faces=faces, hard=hard, roles=roles))

    def plate(self, poly, t, d, role, edge_role=None, name="", rings=()):
        """A flat piece with a real edge: the outline lies at y = 0 and the flats d inside it at +-t. t: half
        thickness, a number or (z0, t0, z1, t1), straight between so the flat stays a plane. rings: further bands inside
        the bevel, (width, height factor, role)."""
        def th(z):
            if not isinstance(t, tuple):
                return t
            z0, t0, z1, t1 = t
            return lerp(t0, t1, (z - z0) / (z1 - z0))
        self.shapes.append((role, poly))
        verts = [(x, 0.0, z) for x, z in poly]
        faces, roles = [], []

        def face(f, r):
            g = [v for k, v in enumerate(f) if v != f[k - 1]]
            if len(set(g)) >= 3:
                faces.append(g)
                roles.append(r)
        up = down = list(range(len(poly)))
        for width, factor, r in ((d, 1.0, edge_role or role),) + tuple(rings):
            group, inner = inset([(verts[v][0], verts[v][2]) for v in up], width)
            n, index = len(up), {}
            for i in range(n):
                g = group[i]
                if g not in index:
                    x, z = inner[g]
                    index[g] = len(verts)
                    verts += [(x, th(z) * factor, z), (x, -th(z) * factor, z)]
            for i in range(n):
                j = (i + 1) % n
                a, b = index[group[i]], index[group[j]]
                tone = r[i] if isinstance(r, list) else r
                face([up[i], up[j], b, a], tone)
                face([down[j], down[i], a + 1, b + 1], tone)
            up = [index[group[i]] for i in range(n) if group[i] != group[i - 1]]
            down = [v + 1 for v in up]
            hit = crossing([(verts[v][0], verts[v][2]) for v in up])
            if hit:
                print("!! CROSS", name, r, [tuple(round(c, 2) for c in verts[up[k]]) for k in hit])
        if len(up) >= 3:
            from mathutils import Vector
            from mathutils.geometry import tessellate_polygon
            for tri in tessellate_polygon([[Vector((verts[v][0], verts[v][2], 0)) for v in up]]):
                face([up[k] for k in tri], role)
                face([down[k] for k in reversed(tri)], role)
        self.add(role, verts, faces, 24, roles)

    def tube(self, role, pts, radii, sides=6, squash=1.0, steps=5, up=(0, 1, 0), smooth=True, hard=50):
        """Along the points, radii spread over the length; squash flattens it along `up` (y). 0 radius: a point."""
        from mathutils import Vector
        path = [Vector(p) for p in (spline(pts, steps) if smooth else pts)]
        m = len(path)
        verts, loops, prev = [], [], None
        for i, p in enumerate(path):
            u = i / (m - 1) * (len(radii) - 1)
            k = min(int(u), len(radii) - 2)
            r = lerp(radii[k], radii[k + 1], u - k)
            d = (path[min(i + 1, m - 1)] - path[max(i - 1, 0)]).normalized()
            ref = prev if prev is not None else Vector(up)
            a = ref - d * ref.dot(d)
            a = a.normalized() if a.length > 1e-4 else d.orthogonal().normalized()
            prev = a
            b = d.cross(a)
            if r < 1e-5:
                loops.append([len(verts)])
                verts.append(tuple(p))
                continue
            loops.append(list(range(len(verts), len(verts) + sides)))
            verts += [tuple(p + a * math.cos(TAU * j / sides) * r * squash + b * math.sin(TAU * j / sides) * r) for j in range(sides)]
        faces = []
        for a, b in zip(loops, loops[1:]):
            for j in range(sides):
                k = (j + 1) % sides
                if len(a) == 1:
                    faces.append([a[0], b[k], b[j]])
                elif len(b) == 1:
                    faces.append([a[j], a[k], b[0]])
                else:
                    faces.append([a[j], a[k], b[k], b[j]])
        if len(loops[0]) > 1:
            faces.append(loops[0][::-1])
        if len(loops[-1]) > 1:
            faces.append(loops[-1][:])
        self.add(role, verts, faces, hard)

    def lathe(self, role, profile, sides=10, squash=1.0, at=(0, 0), hard=42):
        """[(r, z)] about z."""
        verts, loops, faces = [], [], []
        for r, z in profile:
            if r < 1e-5:
                loops.append([len(verts)])
                verts.append((at[0], at[1], z))
                continue
            loops.append(list(range(len(verts), len(verts) + sides)))
            verts += [(at[0] + math.cos(TAU * j / sides) * r, at[1] + math.sin(TAU * j / sides) * r * squash, z) for j in range(sides)]
        for a, b in zip(loops, loops[1:]):
            for j in range(sides):
                k = (j + 1) % sides
                if len(a) == 1:
                    faces.append([a[0], b[k], b[j]])
                elif len(b) == 1:
                    faces.append([a[j], a[k], b[0]])
                else:
                    faces.append([a[j], a[k], b[k], b[j]])
        if len(loops[0]) > 1:
            faces.append(loops[0][::-1])
        if len(loops[-1]) > 1:
            faces.append(loops[-1][:])
        self.add(role, verts, faces, hard)

    def gem(self, role, x, z, rx, rz, depth, sides=6):
        """A cut stone standing out of both flats: a bipyramid with a flat table."""
        verts, faces = [], []
        loops = []
        for k, y in ((.5, depth), (1.0, depth * .5), (1.0, -depth * .5), (.5, -depth)):
            loops.append(list(range(len(verts), len(verts) + sides)))
            verts += [(x + math.cos(TAU * j / sides + math.pi / 2) * rx * k, y, z + math.sin(TAU * j / sides + math.pi / 2) * rz * k)
                      for j in range(sides)]
        for a, b in zip(loops, loops[1:]):
            for j in range(sides):
                m = (j + 1) % sides
                faces.append([a[j], a[m], b[m], b[j]])
        faces += [loops[0][::-1], loops[-1][:]]
        self.add(role, verts, faces, 20)

    def mirrored(self):
        for s in self.solids:
            s["verts"] = [(-x, y, z) for x, y, z in s["verts"]]
            s["faces"] = [f[::-1] for f in s["faces"]]
        return self


# ============================================================================== shared fittings

def along(path, n):
    """A polyline cut into n even lengths."""
    acc = [0.0]
    for a, b in zip(path, path[1:]):
        acc.append(acc[-1] + math.dist(a, b))
    out, k = [], 0
    for i in range(n + 1):
        s = acc[-1] * i / n
        while k < len(path) - 2 and acc[k + 1] < s:
            k += 1
        u = (s - acc[k]) / ((acc[k + 1] - acc[k]) or 1)
        out.append(tuple(lerp(p, q, u) for p, q in zip(path[k], path[k + 1])))
    return out


def profile(values, u):
    x = u * (len(values) - 1)
    k = min(int(x), len(values) - 2)
    return lerp(values[k], values[k + 1], x - k)


def tones(role, path):
    """The facet on the outside of the bend is the lit one, the one inside lies a tone deeper: the ridge between them
    reads at any distance and in any light."""
    (ax, az), (bx, bz) = path[0], path[-1]
    bow = sum((x - ax) * (bz - az) - (z - az) * (bx - ax) for x, z in path)
    return (role, role + "_lo") if bow <= 0 else (role + "_lo", role)


def fang(M, role, pts, w, t, crest=0.0, n=9, hard=34, y=0.0):
    """A horn with a knife's section: two sharp rims w off the curve and a ridge t high on both faces. crest: where the
    ridge runs, -1 one rim to +1 the other. Ends in a point."""
    path = along(spline(pts, 8), n)
    side = tones(role, path)
    verts, faces, loops = [], [], []
    for i, (x, z) in enumerate(path):
        u = i / n
        a, b = path[max(i - 1, 0)], path[min(i + 1, n)]
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, nz = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
        if i == n:
            loops.append([len(verts)])
            verts.append((x, y, z))
            break
        ww, tt = profile(w, u), profile(t, u)
        loops.append(list(range(len(verts), len(verts) + 4)))
        for k, h in ((1, 0), (crest, tt), (-1, 0), (crest, -tt)):
            verts.append((x + nx * ww * k, y + h, z + nz * ww * k))
    for a, b in zip(loops, loops[1:]):
        for j in range(4):
            k = (j + 1) % 4
            faces.append([a[j], a[k], b[0]] if len(b) == 1 else [a[j], a[k], b[k], b[j]])
    roles = [side[j] for _ in range(n) for j in (0, 1, 1, 0)] + [role + "_lo"]
    faces.append(loops[0][::-1])
    M.add(role, verts, faces, hard, roles)


def horn(M, role, pts, w, t, crest=0.0, n=12, cuffs=(), cuff="trim"):
    """A fang with sleeves of metal lapped over its root, each ending in a lip drawn to a point along the ridge.
    cuffs: (from, to) along its length, the hindmost first so the next one comes out from under it."""
    fang(M, role, pts, w, t, crest, n)
    path = along(spline(pts, 8), n)
    for a, b in cuffs:
        i, j = round(a * n), round(b * n)
        verts, faces, loops = [], [], []
        for m in range(i, j + 1):
            u, k = m / n, (m - i) / (j - i)
            p, q = path[max(m - 1, 0)], path[min(m + 1, n)]
            l = math.dist(p, q) or 1
            tx, tz = (q[0] - p[0]) / l, (q[1] - p[1]) / l
            ww, tt = profile(w, u) + .003 + .013 * k, profile(t, u) + .006 + .014 * k
            x, z = path[m]
            loops.append(list(range(len(verts), len(verts) + 4)))
            for c, h in ((1, 0), (crest, tt), (-1, 0), (crest, -tt)):
                lead = .035 if m == j and h else 0
                verts.append((x - tz * ww * c + tx * lead, h, z + tx * ww * c + tz * lead))
        for p, q in zip(loops, loops[1:]):
            faces += [[p[c], p[(c + 1) % 4], q[(c + 1) % 4], q[c]] for c in range(4)]
        side = tones(cuff, path)
        roles = [side[c] for _ in loops[1:] for c in (0, 1, 1, 0)] + [cuff + "_lo"] * 2
        faces += [loops[0][::-1], loops[-1][:]]
        M.add(cuff, verts, faces, 30, roles)


def boss(M, role, x, z0, z1, wide, thick, d=.06, name=""):
    """The faceted block every limb of the guard grows out of."""
    mid = lerp(z0, z1, .42)
    M.plate([(x, z0), (x + wide * .7, lerp(z0, mid, .35)), (x + wide, mid), (x + wide * .45, lerp(mid, z1, .5)), (x, z1),
             (x - wide * .45, lerp(mid, z1, .5)), (x - wide, mid), (x - wide * .7, lerp(z0, mid, .35))], thick, d, role, name=name)


def line(M, role, t, pts, width, name, proud=.008):
    """An inlay lying just proud of both flats, pointed at both ends."""
    mid = along(spline(pts, 6), max(6, int(2 + sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) * 9)))
    n = len(mid) - 1
    left, right = [], []
    for i, (x, z) in enumerate(mid):
        a, b = mid[max(i - 1, 0)], mid[min(i + 1, n)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz) or 1
        w = width * math.sin(math.pi * (.05 + .9 * i / n)) ** .7
        left.append((x - dz / l * w, z + dx / l * w))
        right.append((x + dz / l * w, z - dx / l * w))
    M.plate(left + right[::-1], (t[0], t[1] + proud, t[2], t[3] + proud), .005, role, name=name)


def grip(M, role, z0, z1, r, bands, bow=.03, squash=.78, tilt=.5, sides=10):
    """Leather wound in slanting turns, each lapping over the last: one closed skin with a saw-tooth side."""
    rings = [(.3, z0)]
    step = (z1 - z0) / bands
    for i in range(bands):
        a = z0 + i * step
        rings += [(1.1, a + step * .04), (.94, a + step * .96)]
    rings.append((.3, z1))
    verts, loops, faces = [], [], []
    for k, z in rings:
        u = (z - z0) / (z1 - z0)
        cx = bow * math.sin(math.pi * 2 * u)
        swell = 1 + .1 * math.sin(math.pi * u)
        loops.append(list(range(len(verts), len(verts) + sides)))
        for j in range(sides):
            a = TAU * j / sides
            lean = tilt * r * math.cos(a) * min(1, u * 8, (1 - u) * 8)
            verts.append((cx + math.cos(a) * r * k * swell, math.sin(a) * r * k * swell * squash, z + lean))
    for a, b in zip(loops, loops[1:]):
        for j in range(sides):
            m = (j + 1) % sides
            faces.append([a[j], a[m], b[m], b[j]])
    faces += [loops[0][::-1], loops[-1][:]]
    M.add(role, verts, faces, 38)


def bender(belly, sweep, power=2.2, z0=.45, z1=2.55):
    """The blade's curve: everything drawn about a straight middle is moved sideways by this."""
    def f(p):
        u = min(max((p[1] - z0) / (z1 - z0), 0), 1)
        return p[0] + belly * math.sin(math.pi * u ** .9) - sweep * u ** power, p[1]
    return f


def blade(M, front, back, bend, t, rings, name, hone=.1, spine=.045, root=.03, flat="flat", n=6):
    """front: the sharp side's curves from the root to the tip, back: the spine's from the tip to the root. hone and
    spine: how broad the ground bevel is on each. rings: (width, height factor, role) inside the bevel."""
    poly, widths, tone = [], [], []
    for chains, d, metal in ((front, hone, "edge"), (back, spine, "edge_lo")):
        for chain in chains:
            pts = [bend(p) for p in spline(chain, n)]
            for q in pts:
                if not poly or math.dist(q, poly[-1]) > .004:
                    poly.append(q)
                    widths.append(d)
                    tone.append(metal)
                else:
                    widths[-1], tone[-1] = d, metal
    if math.dist(poly[0], poly[-1]) < .004:
        poly.pop()
        widths.pop()
        tone.pop()
    widths[-1] = root
    M.plate(poly, t, widths, flat, tone, name, rings)


def sym(points):
    return [(-x, z) for x, z in points]


# ============================================================================== daggers
# x: + the sharp side, z: up the blade. Guard at .45, tip at 2.55, pommel end at -.75. The fist hides z < .5, so the
# ornament of the guard stands above it and the pommel hook below -.5.

T = (.4, .058, 2.5, .03)
SWEEP = dict(wood=.42, iron=.4, fae=.46, warden=.42)     # how far the point is thrown back to the spine side


def dagger(tier, left):
    return dict(wood=dagger_wood, iron=dagger_iron, fae=dagger_fae, warden=dagger_warden)[tier](Model(), left)


def dagger_wood(M, left):
    """Willow: one unbroken S, a single carved barb on each side."""
    name = "wood" + ("_off" if left else "")
    bend = bender(.1, SWEEP["wood"], 3.0)
    if not left:
        front = [[(.07, .4), (.075, .62), (.1, .86), (.18, .84)], [(.18, .84), (.14, 1.1), (.155, 1.45), (.17, 1.72), (.12, 2.1), (.05, 2.37), (0, 2.55)]]
        back = [[(0, 2.55), (-.06, 2.25), (-.1, 1.95), (-.165, 1.62)], [(-.165, 1.62), (-.1, 1.62), (-.09, 1.3), (-.1, .9), (-.075, .4)]]
    else:
        front = [[(.07, .4), (.085, .7), (.115, 1.04), (.2, 1.0)], [(.2, 1.0), (.155, 1.26), (.17, 1.6), (.165, 1.82), (.11, 2.14), (.045, 2.38), (0, 2.55)]]
        back = [[(0, 2.55), (-.06, 2.22), (-.11, 1.72), (-.175, 1.34)], [(-.175, 1.34), (-.1, 1.35), (-.09, 1.1), (-.095, .8), (-.075, .4)]]
    blade(M, front, back, bend, (.4, .058, 2.5, .036), [(.014, .8, "ful")], name, .075, .045)
    wood = (.4, .0464, 2.5, .0288)
    line(M, "ful", wood, [bend(p) for p in ((.0, .8), (.02, 1.2), (.025, 1.6), (.01, 1.95))], .012, name, .005)
    for z in (1.0, 1.22, 1.44):
        for s in (1, -1):
            line(M, "ful", wood, [bend((.018, z)), bend((.018 + s * .02, z + .07)), bend((.018 + s * .034, z + .15))], .008, name, .005)
    fang(M, "fit", [(-.08, .44), (.1, .52), (.3, .5), (.42, .36), (.45, .16)], [.05, .095, .08, .045, 0], [.06, .1, .07, .04, 0], .25, 14)
    fang(M, "fit", [(.06, .46), (-.1, .54), (-.24, .7), (-.28, .96)], [.05, .085, .055, .025, 0], [.06, .095, .065, .035, 0], .25, 12)
    M.lathe("wrap", [(.07, .36), (.115, .4), (.125, .46), (.115, .52), (.125, .58), (.115, .64), (.07, .68)], 10, .72)
    grip(M, "wrap", -.5, .38, .078, 9)
    fang(M, "fit", [(.02, -.44), (.03, -.56), (-.02, -.68), (-.17, -.75)], [.085, .1, .07, .03, 0], [.07, .075, .05, .03, 0], .1)
    return M


def dagger_iron(M, left):
    """Raven: two scalloped steps on the edge, two hooked notches behind."""
    name = "iron" + ("_off" if left else "")
    bend = bender(.09, SWEEP["iron"], 3.0)
    if not left:
        front = [[(.08, .4), (.075, .62), (.1, .8), (.2, .74)], [(.2, .74), (.15, .95), (.12, 1.14), (.14, 1.28), (.245, 1.2)],
                 [(.245, 1.2), (.205, 1.5), (.155, 1.9), (.07, 2.3), (0, 2.55)]]
        back = [[(0, 2.55), (-.045, 2.25), (-.09, 1.95), (-.17, 1.66)], [(-.17, 1.66), (-.09, 1.68), (-.09, 1.5), (-.17, 1.26)],
                [(-.17, 1.26), (-.085, 1.28), (-.075, .9), (-.08, .4)]]
    else:
        front = [[(.08, .4), (.07, .7), (.11, 1.0), (.22, .93)], [(.22, .93), (.165, 1.15), (.135, 1.36), (.155, 1.5), (.245, 1.43)],
                 [(.245, 1.43), (.205, 1.7), (.14, 2.05), (.055, 2.36), (0, 2.55)]]
        back = [[(0, 2.55), (-.05, 2.2), (-.095, 1.84), (-.18, 1.5)], [(-.18, 1.5), (-.09, 1.53), (-.085, 1.3), (-.18, 1.04)],
                [(-.18, 1.04), (-.085, 1.08), (-.075, .8), (-.08, .4)]]
    blade(M, front, back, bend, T, [(.012, .8, "ful")], name, .088, .04)
    # a claw over the knuckles, its spur, and a talon thrown forward along the spine
    horn(M, "fit", [(-.1, .5), (.1, .62), (.3, .6), (.44, .42), (.46, .12)], [.05, .1, .078, .042, 0], [.06, .11, .075, .04, 0], .35, 15)
    fang(M, "fit", [(.2, .61), (.32, .69), (.41, .9)], [.045, .045, .025, 0], [.06, .05, .03, 0], .2, 8)
    fang(M, "fit", [(.06, .44), (-.1, .52), (-.25, .68), (-.3, 1.02)], [.05, .1, .07, .03, 0], [.06, .11, .075, .04, 0], .3, 13)
    fang(M, "fit", [(-.02, .5), (-.2, .52), (-.35, .42), (-.4, .22)], [.06, .075, .045, .02, 0], [.07, .075, .05, .03, 0], .2, 10)
    fang(M, "trim", [(0, .38), (.0, .6), (.005, .82), (.03, 1.16)], [.07, .12, .062, .03, 0], [.085, .122, .09, .07, .05], 0, 12)
    boss(M, "fit", 0, .36, .82, .15, .138, .07, name)
    M.gem("gem", 0, .56, .036, .075, .158)
    M.lathe("fit", [(.06, .32), (.1, .35), (.108, .4), (.07, .46)], 12, .85)
    line(M, "ful", T, [bend(p) for p in ((.0, 1.2), (.018, 1.45), (.026, 1.7), (.012, 1.96))], .015, name)
    grip(M, "core", -.5, .4, .078, 10)
    M.lathe("fit", [(.06, -.44), (.1, -.47), (.105, -.52), (.06, -.56)], 8, .8)
    fang(M, "fit", [(.02, -.48), (.03, -.58), (-.02, -.69), (-.2, -.75)], [.075, .1, .065, .03, 0], [.07, .075, .05, .03, 0], .2)
    fang(M, "fit", [(-.03, -.52), (-.12, -.53), (-.19, -.46)], [.04, .03, 0], [.045, .03, 0], .1, 5)
    return M


def dagger_fae(M, left):
    """New moon: a long crescent whose back runs on past the guard as a second, hanging point."""
    name = "fae" + ("_off" if left else "")
    bend = bender(.15, SWEEP["fae"], 2.6)
    if not left:
        front = [[(.08, .42), (.1, .6), (.2, .66), (.34, .58)], [(.34, .58), (.3, .8), (.18, .96), (.11, 1.16), (.13, 1.36), (.215, 1.33)],
                 [(.215, 1.33), (.175, 1.6), (.13, 1.95), (.055, 2.32), (0, 2.55)]]
        back = [[(0, 2.55), (-.05, 2.2), (-.1, 1.85), (-.13, 1.4), (-.17, 1.06), (-.3, .74), (-.45, .5)],
                [(-.45, .5), (-.28, .58), (-.16, .56), (-.08, .42)]]
    else:
        front = [[(.08, .42), (.1, .62), (.2, .7), (.33, .64)], [(.33, .64), (.28, .86), (.16, 1.06), (.11, 1.3), (.135, 1.55), (.215, 1.53)],
                 [(.215, 1.53), (.17, 1.8), (.11, 2.1), (.045, 2.36), (0, 2.55)]]
        back = [[(0, 2.55), (-.05, 2.2), (-.1, 1.86), (-.185, 1.56)], [(-.185, 1.56), (-.11, 1.56), (-.12, 1.25), (-.18, .98), (-.3, .72), (-.45, .5)],
                [(-.45, .5), (-.28, .58), (-.16, .56), (-.08, .42)]]
    blade(M, front, back, bend, T, [(.022, 1.06, "Glow")], name, .075, .05)
    for s in (1, -1):
        horn(M, "fit", [(s * -.05, .5), (s * .1, .53), (s * .26, .46), (s * .36, .3), (s * .36, .1)], [.04, .09, .065, .035, 0],
             [.06, .105, .07, .035, 0], .25 * -s, 13, ((.23, .46),))
    # gilt feathers laid along the two roots of the blade, and the tongue between them
    fang(M, "fit", [(.02, .5), (-.06, .68), (-.2, .74), (-.36, .58)], [.05, .07, .05, 0], [.095, .094, .088, .074], .3, 11)
    fang(M, "fit", [(-.02, .5), (.08, .68), (.2, .76), (.32, .68)], [.05, .07, .046, 0], [.095, .094, .088, .074], -.3, 11)
    fang(M, "fit", [(.0, .5), (.015, .74), (.04, 1.02), (.08, 1.44)], [.06, .066, .036, 0], [.11, .108, .09, .062], 0, 10)
    # moon script: two fine curves that cross up the flat
    line(M, "Glow", T, [bend(p) for p in ((.0, 1.5), (.04, 1.62), (.0, 1.76), (.012, 1.94))], .012, name)
    boss(M, "fit", 0, .36, .84, .15, .138, .07, name)
    M.gem("Glow", 0, .565, .042, .09, .158)
    grip(M, "core", -.5, .4, .076, 10)
    M.lathe("fit", [(.06, .36), (.11, .39), (.115, .43), (.07, .48)], 8, .8)
    M.lathe("fit", [(.06, -.44), (.1, -.47), (.105, -.52), (.06, -.56)], 8, .8)
    fang(M, "fit", [(.03, -.48), (.05, -.58), (.0, -.69), (-.2, -.75)], [.06, .095, .06, .03, 0], [.07, .075, .05, .03, 0], .2)
    M.gem("Glow", .03, -.58, .026, .045, .088)
    return M


def dagger_warden(M, left):
    """Wyrm: a bat-wing edge in three scallops, plates of bronze climbing the spine and one great horn over the hand."""
    name = "warden" + ("_off" if left else "")
    bend = bender(.09, SWEEP["warden"], 3.0)
    if not left:
        front = [[(.1, .42), (.1, .6), (.13, .7), (.25, .6)], [(.25, .6), (.21, .82), (.15, .98), (.16, 1.12), (.26, 1.03)],
                 [(.26, 1.03), (.2, 1.24), (.15, 1.42), (.155, 1.55), (.235, 1.48)], [(.235, 1.48), (.19, 1.75), (.135, 2.05), (.055, 2.36), (0, 2.55)]]
        back = [[(0, 2.55), (-.045, 2.28), (-.085, 2.06), (-.16, 1.84)], [(-.16, 1.84), (-.09, 1.86), (-.1, 1.66), (-.19, 1.44)],
                [(-.19, 1.44), (-.11, 1.46), (-.12, 1.0), (-.1, .42)]]
    else:
        front = [[(.1, .42), (.09, .7), (.13, .88), (.25, .78)], [(.25, .78), (.2, 1.0), (.15, 1.2), (.165, 1.36), (.265, 1.27)],
                 [(.265, 1.27), (.215, 1.5), (.165, 1.68), (.165, 1.8), (.225, 1.74)], [(.225, 1.74), (.17, 1.98), (.1, 2.24), (.04, 2.42), (0, 2.55)]]
        back = [[(0, 2.55), (-.05, 2.2), (-.09, 1.94), (-.175, 1.68)], [(-.175, 1.68), (-.1, 1.7), (-.12, 1.3), (-.12, .9), (-.1, .42)]]
    blade(M, front, back, bend, T, [(.02, 1.06, "vein")], name, .08, .042)
    # overlapping plates: each is a short fang leaning out over the spine, the upper ones tucked under the lower
    for k, z in enumerate((1.18, .97, .76)):
        g = .8 + .1 * k
        fang(M, "horn", [(.02, z - .32), (-.05, z - .2), (-.14, z - .08), (-.2 - .045 * k, z + .1)],
             [.03, .12 * g, .105 * g, .055, 0], [.09 + .008 * k, .088 + .008 * k, .07, .045, 0], -.3, 8)
    # the head between them: a slit eye in a block of bronze, a beak up the flat
    fang(M, "horn", [(.0, .46), (.005, .7), (.02, .95), (.055, 1.34)], [.07, .1, .05, .025, 0], [.1, .132, .1, .075, .055], 0, 12)
    boss(M, "horn", 0, .36, .84, .15, .146, .075, name)
    M.eye = (.0, .565)
    horn(M, "fit", [(-.1, .48), (.1, .6), (.31, .6), (.46, .4), (.48, .06)], [.05, .11, .086, .046, 0], [.07, .12, .085, .045, 0], .35, 15,
         ((.27, .4), (.4, .534), (.534, .667)), "horn")
    # lit cracks between the scales of the flat
    for a, b, c in (((.0, 1.44), (-.02, 1.54), (.015, 1.66)), ((.02, 1.7), (-.005, 1.78), (.015, 1.9))):
        line(M, "vein", T, [bend(a), bend(b), bend(c)], .012, name)
    fang(M, "horn", [(.22, .61), (.34, .69), (.43, .92)], [.05, .05, .03, 0], [.07, .055, .03, 0], .2, 8)
    fang(M, "fit", [(.08, .5), (-.1, .52), (-.28, .46), (-.41, .28), (-.4, .04)], [.05, .11, .085, .045, 0], [.07, .12, .08, .045, 0], -.3, 13)
    grip(M, "wrap", -.5, .4, .078, 10, sides=14)
    M.lathe("horn", [(.06, .34), (.11, .37), (.115, .42), (.07, .47)], 16, .85)
    M.lathe("horn", [(.06, -.44), (.1, -.47), (.105, -.52), (.06, -.56)], 16, .8)
    fang(M, "fit", [(.02, -.48), (.05, -.58), (.0, -.69), (-.22, -.75)], [.075, .105, .07, .035, 0], [.075, .08, .055, .03, 0], .25)
    fang(M, "horn", [(-.03, -.5), (-.14, -.52), (-.22, -.44)], [.045, .03, 0], [.05, .03, 0], .1, 5)
    fang(M, "horn", [(.05, -.52), (.14, -.54), (.18, -.66)], [.04, .03, 0], [.045, .03, 0], .1, 5)
    return M


# ============================================================================== spear
# butt at -3, tip at 5.5; hands at 0 and 1.95.

SHAFT_R = .1
TS = (3.9, .062, 5.5, .028)


def shaft(M, tier):
    M.lathe("shaft", [(.085, -2.72), (.1, -2.6), (SHAFT_R, -2.3), (SHAFT_R, 3.48)], 16)
    # the butt: a slim spike in a cup
    M.lathe("fit", [(0, -3.0), (.03, -2.9), (.055, -2.76), (.1, -2.7), (.128, -2.62), (.128, -2.54), (.1, -2.48)], 16, hard=30)
    if tier != "wood":
        M.lathe("trim", [(.1, -2.42), (.124, -2.4), (.124, -2.34), (.1, -2.32)], 16)
    for a, b in ((-.6, .6), (1.4, 2.45)):
        grip(M, "wrap" if tier == "wood" else "core", a, b, .108, round((b - a) * 9), 0, 1, .4, 14 if tier == "warden" else 12)
        for z in (a, b):
            M.lathe("fit", [(.1, z - .045), (.13, z - .025), (.13, z + .025), (.1, z + .045)], 16)
    if tier in ("iron", "fae"):
        # metal laid round the bare wood: two steel threads on iron, a climbing gilt vine on fae
        for a, b, turns in ((-2.24, -.72, 2.5), (.7, 1.3, 1.0), (2.56, 3.34, 1.25)):
            for k in (0, 1):
                n = int(turns * 12)
                pts = [(math.cos(TAU * (turns * i / n + k / 2)) * .099, math.sin(TAU * (turns * i / n + k / 2)) * .099, lerp(a, b, i / n))
                       for i in range(n + 1)]
                M.tube("trim", pts, [0, .017, .02, .017, 0], 4, .6, 1, up=(0, 0, 1), smooth=False, hard=70)


def tassel(M, role, z, n, length, r, flare, turn=0.0):
    for i in range(n):
        a = TAU * i / n + turn
        ln = length * (1 - .38 * ((i * 5) % 3) / 2)
        pts = [(math.cos(a + tw) * r * k, math.sin(a + tw) * r * k, h) for k, h, tw in
               ((.95, z, 0), (flare, z - .07, .05), (flare * 1.1, z - ln * .5, .15), (flare * .96, z - ln, .32))]
        M.tube(role, pts, [.022, .032, .024, 0], 4, .62, 2, up=(0, 0, 1))


def langet(M, role, z, top, wide=.1, thick=.1):
    """The pointed tongue that runs from the collar up the flat."""
    M.plate(outline([(0, z), (wide, z + .14)], [(wide, z + .14), (wide * .5, z + .32), (wide * .32, lerp(z, top, .7)), (0, top)],
                    [(0, top), (-wide * .32, lerp(z, top, .7)), (-wide * .5, z + .32), (-wide, z + .14)], [(-wide, z + .14), (0, z)], n=3),
            thick, wide * .45, role)


def spear(tier):
    M = Model()
    shaft(M, tier)
    name = f"spear_{tier}"

    def straight(p):
        return p
    if tier == "wood":
        # willow leaf, one carved barb each side at the waist
        half = [[(.055, 3.86), (.06, 4.08), (.085, 4.26), (.17, 4.2)], [(.17, 4.2), (.13, 4.38), (.15, 4.6), (.135, 4.86), (.08, 5.16), (.03, 5.36), (0, 5.5)]]
        blade(M, half, [sym(c)[::-1] for c in half[::-1]], straight, (3.9, .066, 5.5, .034), [(.014, .8, "ful")], name, .055, .055)
        for s in (1, -1):
            fang(M, "fit", [(0, 3.86), (s * .14, 3.88), (s * .25, 3.78), (s * .28, 3.58)], [.05, .065, .045, .02, 0], [.07, .08, .055, .03, 0], .25 * -s, 9)
        M.lathe("fit", [(.085, 3.44), (.125, 3.52), (.112, 3.66), (.125, 3.84), (.06, 4.06)], 10, .82)
        M.lathe("wrap", [(.1, 3.56), (.134, 3.6), (.12, 3.635), (.134, 3.67), (.12, 3.705), (.134, 3.74), (.1, 3.78)], 10, .86)
        tassel(M, "tassel", 3.48, 12, .36, .1, 1.28)
        return M
    if tier == "iron":
        # partisan: two stepped hooks swept back to the hand
        half = [[(.06, 3.86), (.07, 4.06), (.11, 4.2), (.29, 4.05)], [(.29, 4.05), (.235, 4.26), (.14, 4.42), (.125, 4.54), (.205, 4.47)],
                [(.205, 4.47), (.165, 4.76), (.11, 5.04), (.04, 5.34), (0, 5.5)]]
        blade(M, half, [sym(c)[::-1] for c in half[::-1]], straight, TS, [(.012, .8, "ful")], name, .062, .062)
        for s in (1, -1):
            fang(M, "fit", [(0, 3.72), (s * .12, 3.74), (s * .2, 3.62), (s * .23, 3.4)], [.05, .07, .045, .02, 0], [.07, .09, .06, .035, 0], .3 * -s, 11)
        langet(M, "trim", 3.84, 4.62)
        M.lathe("fit", [(.085, 3.4), (.128, 3.46), (.128, 3.55), (.106, 3.58), (.106, 3.66), (.126, 3.7), (.126, 3.76), (.1, 3.8), (.055, 4.08)], 12, .88, hard=30)
        M.lathe("trim", [(.11, 3.46), (.14, 3.485), (.14, 3.515), (.11, 3.54)], 12)
        M.gem("gem", 0, 3.95, .034, .07, .122)
        tassel(M, "tassel", 3.44, 14, .46, .105, 1.28)
        return M
    if tier == "fae":
        # moon spear: the crescent rises out of the blade's own steel
        half = [[(.06, 3.84), (.16, 3.9), (.29, 4.08), (.34, 4.42)], [(.34, 4.42), (.26, 4.26), (.17, 4.22), (.11, 4.36)],
                [(.11, 4.36), (.12, 4.5), (.21, 4.44)], [(.21, 4.44), (.175, 4.72), (.11, 5.04), (.04, 5.34), (0, 5.5)]]
        blade(M, half, [sym(c)[::-1] for c in half[::-1]], straight, TS, [(.02, 1.06, "Glow")], name, .052, .052)
        for s in (1, -1):
            fang(M, "fit", [(0, 3.68), (s * .12, 3.7), (s * .19, 3.58), (s * .22, 3.36)], [.05, .07, .045, .02, 0], [.07, .09, .06, .035, 0], .3 * -s, 11)
            fang(M, "fit", [(0, 3.78), (s * .1, 3.95), (s * .2, 4.08), (s * .26, 4.24)], [.04, .065, .04, 0], [.095, .095, .08, .06], .3 * -s, 8)
        langet(M, "trim", 3.8, 4.66, .085, .108)
        M.lathe("fit", [(.085, 3.38), (.128, 3.44), (.128, 3.53), (.106, 3.56), (.106, 3.64), (.126, 3.68), (.126, 3.74), (.1, 3.78), (.055, 4.02)], 12, .88, hard=30)
        M.lathe("trim", [(.11, 3.44), (.14, 3.465), (.14, 3.495), (.11, 3.52)], 12)
        M.gem("Glow", 0, 3.94, .038, .075, .128)
        tassel(M, "tassel", 3.42, 14, .4, .105, 1.28)
        for s, ln, y in ((1, .95, .03), (-1, .72, -.03)):
            M.tube("ribbon", [(s * .1, y, 3.44), (s * .22, y * 2, 3.3), (s * .17, y * 3, 3.0), (s * .25, y * 2, 3.44 - ln)],
                   [.03, .045, .04, 0], 6, .22, 6)
        return M
    # ---- warden: the wyrm's glaive, two scallops on the edge, two thorns behind
    front = [[(.07, 3.86), (.08, 4.04), (.13, 4.14), (.34, 3.98)], [(.34, 3.98), (.29, 4.22), (.19, 4.36), (.16, 4.5), (.26, 4.42)],
             [(.26, 4.42), (.225, 4.74), (.14, 5.08), (.045, 5.36), (0, 5.5)]]
    back = [[(0, 5.5), (-.04, 5.24), (-.08, 5.02), (-.18, 4.82)], [(-.18, 4.82), (-.095, 4.84), (-.09, 4.68), (-.2, 4.48)],
            [(-.2, 4.48), (-.1, 4.48), (-.09, 4.2), (-.07, 3.86)]]
    blade(M, front, back, straight, TS, [(.018, 1.06, "vein")], name, .078, .042)
    for k, z in enumerate((4.2, 4.02, 3.84)):
        fang(M, "horn", [(.02, z - .2), (-.05, z - .12), (-.13, z - .03), (-.19 - .04 * k, z + .14)],
             [.03, .085 + .01 * k, .08, .045, 0], [.07, .088 + .008 * k, .07, .045, 0], -.3, 8)
    M.plate(outline([(.0, 3.74), (.12, 3.86)], [(.12, 3.86), (.1, 4.0), (.14, 4.16)], [(.14, 4.16), (.06, 4.14), (.05, 4.3), (.045, 4.6)],
                    [(.045, 4.6), (-.025, 4.36), (-.07, 4.1), (-.1, 3.86)], [(-.1, 3.86), (.0, 3.74)], n=3), .118, .045, "horn", name=name)
    fang(M, "fit", [(-.04, 3.66), (.14, 3.74), (.3, 3.64), (.35, 3.34)], [.05, .095, .07, .035, 0], [.07, .1, .07, .04, 0], .3, 12)
    fang(M, "fit", [(.04, 3.64), (-.12, 3.7), (-.25, 3.6), (-.28, 3.38)], [.05, .085, .06, .03, 0], [.07, .1, .07, .04, 0], -.3, 12)
    M.lathe("fit", [(.085, 3.38), (.13, 3.44), (.13, 3.53), (.108, 3.56), (.108, 3.64), (.128, 3.68), (.128, 3.74), (.1, 3.78), (.055, 4.02)], 18, .9, hard=30)
    M.eye = (.025, 3.96)
    return M


def design(part, tier):
    if part == "spear":
        return spear(tier)
    left = part == "dual_blades_off"
    M = dagger(tier, left)
    low = min(v[2] for s in M.solids for v in s["verts"])
    for s in M.solids:
        s["verts"] = [(x, y, z if z > -.5 else -.5 + (z + .5) * (-.25 / (low + .5))) for x, y, z in s["verts"]]
    if left:
        M.mirrored()
        if hasattr(M, "eye"):
            M.eye = (-M.eye[0], M.eye[1])
    return M


# ============================================================================== wood, iron, fae

H = None
GRIPS = {
    # role -> material of held_weapons.PAL
    "wood": dict(flat="wood_oak", edge="wood_pale", ful="wood_deep", fit="wood_dark", trim="wood_haft", core="wood_haft",
                 wrap="cloth_leather", shaft="wood_haft", tassel="cloth_linen", gem="wood_dark",
                 edge_lo="wood_shade", fit_lo="wood_deep", trim_lo="wood_dark"),
    "iron": dict(flat="metal_night", edge="metal_forgededge", ful="metal_forged", fit="metal_black", trim="metal_forged",
                 core="cloth_leather", wrap="cloth_cord", shaft="wood_dark", tassel="cloth_red", gem="paint_red",
                 edge_lo="metal_forgedlo", fit_lo="metal_blacklo", trim_lo="metal_forgedmid"),
    "fae": dict(flat="paint_shade", edge="metal_edge", ful="metal_fuller", fit="metal_gold", trim="metal_golddeep",
                core="cloth_red", wrap="metal_gold", shaft="wood_dark", tassel="cloth_red", gem="paint_gem",
                ribbon="paint_violet", edge_lo="metal_edgelo", fit_lo="metal_goldlo", trim_lo="metal_golddeep"),
}


def helpers():
    ns = {"__file__": os.path.join(ART, "held_weapons.py"), "__name__": "night_held"}
    sys.path.insert(0, ART)
    exec(compile(open(ns["__file__"]).read(), ns["__file__"], "exec"), ns)
    # the umbral colours of Data/Races.luau, and the training oak two steps paler for the honed line
    ns["PAL"].update({"paint_violet": (128, 108, 214), "paint_shade": (46, 44, 64), "wood_pale": (214, 178, 128),
                      # the same iron, gold and forged flat, a step deeper, so the honed edge has something to shine against
                      "metal_night": (40, 41, 49), "metal_black": (72, 68, 74), "metal_blacklo": (36, 33, 38),
                      "metal_forgedlo": (146, 150, 160), "metal_forgedmid": (92, 94, 104), "metal_edgelo": (148, 162, 186),
                      "metal_gold": (212, 164, 82), "metal_goldlo": (150, 102, 44), "metal_golddeep": (120, 78, 36),
                      "wood_dark": (122, 84, 52), "wood_deep": (78, 51, 32), "wood_shade": (182, 142, 96)})
    return ns


def make_object(M, tier, name, coll):
    """One object for everything solid, one for the glow."""
    import bmesh
    import bpy
    roles = GRIPS[tier]
    objs = []
    for glow in (False, True):
        bm = bmesh.new()
        hard = bm.faces.layers.int.new("hard")
        mats = []
        for s in M.solids:
            part_roles = s["roles"] or [s["role"]] * len(s["faces"])
            keep = [(r == "Glow") == glow for r in part_roles]
            if not any(keep):
                continue
            verts, faces = s["verts"], [f for f, k in zip(s["faces"], keep) if k]
            part_roles = [r for r, k in zip(part_roles, keep) if k]
            if not all(keep):
                verts, faces = closed(verts, faces)
                part_roles += [part_roles[-1]] * (len(faces) - len(part_roles))
            vs = [bm.verts.new(v) for v in verts]
            for i, f in enumerate(faces):
                role = part_roles[i]
                mat = "Glow" if glow else roles[role]
                if mat not in mats:
                    mats.append(mat)
                try:
                    face = bm.faces.new([vs[j] for j in f])
                except ValueError:
                    continue
                face.material_index = mats.index(mat)
                face[hard] = s["hard"]
        if not bm.faces:
            bm.free()
            continue
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        for e in bm.edges:
            f = e.link_faces
            e.smooth = (len(f) == 2 and f[0].material_index == f[1].material_index
                        and math.degrees(e.calc_face_angle(math.pi)) < min(f[0][hard], f[1][hard]))
        full = name + ("_Glow" if glow else "")
        me = bpy.data.meshes.new(full)
        bm.to_mesh(me)
        bm.free()
        for k in mats:
            me.materials.append(H["material"](k))
        ob = bpy.data.objects.new(full, me)
        coll.objects.link(ob)
        for p in me.polygons:
            p.use_smooth = True
        H["kit_check"].degenerate(ob, fix=True)
        H["kit_check"].inside_out(ob, fix=True)
        objs.append(ob)
    return objs


def meta_of(objs):
    from mathutils import Vector
    out = {}
    for ob in objs:
        lo, hi = H["bounds"](ob)
        c, s = (lo + hi) / 2, hi - lo
        mean = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices) - c
        r = H["roblox"]
        out[ob.name] = {"at": [round(x, 4) for x in r(c)], "size": [round(s[1], 4), round(s[0], 4), round(s[2], 4)],
                        "tris": sum(len(q.vertices) - 2 for q in ob.data.polygons), "mean": [round(x, 4) for x in r(mean)],
                        "glow": ob.name.endswith("_Glow")}
    return out


def export_fbx(path):
    import bpy
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, global_scale=1.0, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                             use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE",
                             add_leaf_bones=False, bake_anim=False, path_mode="STRIP")


def main(fast):
    global H
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H = helpers()
    os.makedirs(STD, exist_ok=True)
    coll = H["get_coll"]()
    meta, made, bad = {}, [], 0
    for tier in TIERS:
        for part in PARTS:
            objs = make_object(design(part, tier), tier, f"HW_{part}_{tier}", coll)
            floating = H["kit_check"].floating(objs, grounded=False)
            for ob in objs:
                rep = H["kit_check"].report(ob, grounded=False, alone=False)
                if rep["coplanar_pairs"]:
                    print("!! COPLANAR", ob.name, rep["coplanar_pairs"], [d.get("at") for d in rep["coplanar_top"][:3]])
                if rep["inside_out"] or rep["zero_area_faces"]:
                    print("!! SHADE", ob.name, rep["inside_out"], rep["zero_area_faces"])
                    bad += 1
            if not floating.get("ok"):
                print("!! FLOAT", part, tier, [(f["object"], f["bbox"]) for f in floating["floating_top"][:4]])
                bad += 1
            rows = meta_of(objs)
            for k, v in rows.items():
                print("mob", k, v["tris"], "tris size", v["size"], "at", v["at"])
            meta.update(rows)
            made.append(objs)
    print("mob BAD", bad)
    if not fast:
        for objs in made:
            ob = objs[0]
            r = H["kit_bake"].bake(ob, os.path.join(STD, f"{ob.name}.png"), res=1024, samples=12, ao_distance=0.35, bevel_radius=0.02)
            meta[ob.name]["texels_per_stud"] = r.get("texels_per_stud")
            print("mob bake", ob.name, r.get("texels_per_stud"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(STD, "daggers_std.blend"), compress=True)
    if not fast:
        for ob in coll.objects:
            ob.data.transform(H["TO_EXPORT"])
            ob.select_set(True)
        bpy.context.view_layer.objects.active = next(iter(coll.objects))
        export_fbx(os.path.join(STD, "Daggers2027.fbx"))
    with open(os.path.join(STD, "meta.json"), "w", newline="\n") as f:
        json.dump(meta, f, indent=1)


# ============================================================================== warden

def warden_creature():
    import night_blades_warden as NW
    import pbr
    import warden_set as W
    from pbr import rgb
    pbr.SURFACES["night"] = dict(pbr.SURFACES["forged"] if "forged" in pbr.SURFACES else pbr.SURFACES["iron"], rough=.55, metal=.35)
    pbr.SURFACES["horned"] = dict(pbr.SURFACES["iron"], rough=.38, metal=.45)
    pbr.SURFACES["gilt"] = dict(pbr.SURFACES["gold"], rough=.36, metal=.6)
    W.BUDS.clear()
    c = pbr.Creature("NightWarden", "night_warden", (0, 0, 0), (0, -1, 0))
    for name, surface, colour in (
            ("steel", "iron", W.STEEL), ("nightsteel", "night", rgb(40, 40, 54)), ("nightedge", "night", rgb(176, 188, 210)), ("nightedgelo", "night", rgb(108, 118, 144)),
            ("nightironlo", "horned", rgb(24, 21, 28)), ("nightgoldlo", "gilt", rgb(112, 74, 38)),
            ("iron", "iron", W.IRON), ("bronze", "gold", rgb(150, 112, 66)), ("nightiron", "horned", rgb(62, 56, 68)), ("nightgold", "gilt", rgb(186, 136, 74)), ("nightwrap", "leather", rgb(40, 29, 27)), ("gold", "gold", rgb(168, 122, 66)),
            ("root", "wood", W.WINE), ("heart", "wood", W.HEART), ("leather", "leather", rgb(62, 42, 32)),
            ("wrap", "leather", rgb(34, 26, 24)), ("thorn", "horn", W.THORN), ("bud", "flesh", W.BUD),
            ("tassel", "cloth", rgb(140, 47, 58)), ("vein", "flesh", rgb(150, 30, 42)),
            ("board", "wood", W.BOARD), ("string", "cloth", rgb(214, 204, 178))):
        c.material(name, surface, colour)
    roles = dict(flat="nightsteel", edge="nightedge", fit="nightiron", horn="nightgold", core="nightwrap", wrap="nightwrap", shaft="heart",
                 trim="nightgold", edge_lo="nightedgelo", fit_lo="nightironlo", horn_lo="nightgoldlo", trim_lo="nightgoldlo", vein="vein")
    for part in PARTS:
        M = design(part, "warden")
        for s in M.solids:
            if s["roles"]:
                # every band is its own piece of metal, so the line between two stays clean
                for role in dict.fromkeys(s["roles"]):
                    own = [f for f, r in zip(s["faces"], s["roles"]) if r == role]
                    whole = len(own) == len(s["faces"])
                    c.mesh(part, roles[role], (s["verts"], own) if whole else closed(s["verts"], own), s["hard"])
            else:
                c.mesh(part, roles[s["role"]], (s["verts"], s["faces"]), s["hard"])
        # the eye of the guard: a red bud on each face, and small ones in the thorns
        ex, ez = M.eye
        W.GIRTH[part] = 1.0
        for side in (1, -1):
            W.bud(c, part, (ex, side * (.105 if part == "spear" else .13), ez - .03), (0, side * .5, 1), .04)
        if part == "spear":
            W.root(c, part, W.coil(-2.3, -.7, 2.2, .25, lambda z: .1, lambda z: .1, None, 26), .03, .009, 72, 5, 40, 3, .08)
            W.root(c, part, W.coil(2.55, 3.28, 1.4, .1, lambda z: .103, lambda z: .1, None, 22), .034, .012, 74, 5, 28, 2, .09)
            W.spin(c, part, "tassel", [(0, 3.3), (.11, 3.31), (.125, 3.36), (.11, 3.42), (0, 3.44)], 10)
            one = Model()
            tassel(one, "tassel", 3.36, 15, .5, .105, 1.3)
            for t in one.solids:
                c.mesh(part, "tassel", (t["verts"], t["faces"]), 60)
    return c


def closed(verts, faces):
    """Some faces of a plate as a solid of their own."""
    used = sorted({i for f in faces for i in f})
    at = {v: k for k, v in enumerate(used)}
    verts = [verts[i] for i in used]
    faces = [[at[i] for i in f] for f in faces]
    faces += wall(verts, rim_edges(faces))
    # the two ends of a band that does not run all the way round
    after = {a: b for b, a in rim_edges(faces)}
    while after:
        start, loop = next(iter(after)), []
        at = start
        while at in after:
            loop.append(at)
            at = after.pop(at)
        if at == start and len(loop) > 2:
            faces.append(loop)
    return verts, faces


def rim_edges(faces):
    """The directed edges that only one face uses."""
    seen = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            seen[(a, b)] = True
    return [(a, b) for a, b in seen if (b, a) not in seen]


def wall(verts, rim):
    """Closes an open shell that has a rim at +t and one at -t: quads straight across."""
    def key(i):
        x, y, z = verts[i]
        return round(x, 5), round(z, 5)
    low = {(key(a), key(b)): (a, b) for a, b in rim if verts[a][1] < -1e-6}
    out = []
    for a, b in rim:
        if verts[a][1] > 1e-6:
            other = low.get((key(b), key(a)))
            if other:
                out.append([b, a, other[1], other[0]])
    return out


def warden(fast):
    import bpy
    import pbr
    import warden_bake
    import warden_set as W
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(WAR, exist_ok=True)
    size = 512 if fast else 2048
    c = warden_creature()
    obs = {p: pbr.build_part(c, p, c.parts[p])[0] for p in PARTS}
    m = W.meta(obs)
    for part, row in m.items():
        print(f"mob set {part}: {row['tris']} tris, size {row['size']}, at {row['at']}")
    W.unwrap(obs)
    plain = warden_bake.rgb
    paler = {(46, 21, 22): (92, 44, 36), (80, 40, 32): (146, 82, 52), (114, 66, 48): (188, 122, 78), (156, 108, 80): (222, 168, 112)}
    warden_bake.rgb = lambda *v: plain(*paler.get(v, v))
    # the red vein down each blade glows with the buds: laid on after the bake, over its texels
    wear, asked = warden_bake.edge_wear, []
    warden_bake.edge_wear = lambda *a, **k: asked.append(wear(*a, **k)) or asked[-1]
    images, fill = warden_bake.bake(c, obs, size, WAR, "daggers_warden", W.BUDS, PARTS, warden_bake.sources())
    warden_bake.rgb, warden_bake.edge_wear = plain, wear
    rim_light(c, obs, size, images, asked[0])
    vein_glow(c, obs, size, images)
    area_ = sum(f.area for o in obs.values() for f in o.data.polygons)
    print(f"mob set atlas {size}: {fill:.0%} full, {size * math.sqrt(fill / area_):.0f} texels a stud")
    mat = pbr.pbr_material("daggers_warden", images)
    for part, o in obs.items():
        o.data.materials.clear()
        o.data.materials.append(mat)
        for f in o.data.polygons:
            f.material_index = 0
    for im in images.values():
        im.pack()
    copies = []
    for part, o in obs.items():
        o.name = part + "_design"
        me = o.data.copy()
        me.transform(W.TO_EXPORT)
        ob = bpy.data.objects.new(f"HW_{part}_warden", me)
        bpy.context.scene.collection.objects.link(ob)
        copies.append(ob)
    pbr.select(copies)
    if not fast:
        export_fbx(os.path.join(WAR, "Daggers2027Warden.fbx"))
    for ob in copies:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    for part, o in obs.items():
        o.name = f"HW_{part}_warden"
    with open(os.path.join(WAR, "meta.json"), "w", newline="\n") as f:
        json.dump(m, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WAR, "warden.blend"), compress=True)


def rim_light(c, obs, size, images, edge):
    """A fine pale line on every hard edge of the dark horn, the night steel and the grip."""
    import numpy as np
    import pbr
    _, K, _, _ = pbr.texels(c, obs, size)
    on = K >= 0
    mats = list(c.colour)
    px = np.empty(size * size * 4, np.float32)
    images["color"].pixels.foreach_get(px)
    px = px.reshape(size, size, 4)[..., :3].copy()
    flat, kind = px[on], K[on]
    for name, value, amount in (("nightiron", (150, 142, 158), .85), ("nightgold", (250, 216, 152), .85), ("nightgoldlo", (222, 176, 108), .7), ("nightironlo", (120, 112, 130), .7),
                                 ("nightedgelo", (214, 222, 240), .7), ("nightwrap", (104, 78, 66), .6), ("nightedge", (236, 242, 252), .8)):
        a = (np.clip((edge - .25) / .5, 0, 1) * amount * (kind == mats.index(name)))[:, None]
        flat = flat * (1 - a) + np.array(value, np.float32) / 255 * a
    px[on] = flat
    px = pbr.bleed(px, on, 8)
    images["color"] = pbr.save_png(os.path.join(WAR, "daggers_warden_color.png"), px)


def vein_glow(c, obs, size, images):
    """Writes the vein texels into the emissive map."""
    import bpy
    import numpy as np
    import pbr
    mats = list(c.colour)
    _, K, _, _ = pbr.texels(c, obs, size)
    on = K == mats.index("vein")
    path = os.path.join(WAR, "daggers_warden_emissive.png")
    if "emissive" in images:
        px = np.empty(size * size * 4, np.float32)
        images["emissive"].pixels.foreach_get(px)
        px = px.reshape(size, size, 4)[..., :3].copy()
    else:
        px = np.zeros((size, size, 3), np.float32)
    px[on] = (205 / 255, 34 / 255, 46 / 255)
    px = pbr.bleed(px, K >= 0, 8)
    px[px.max(-1) < 60 / 255] = 0
    images["emissive"] = pbr.save_png(path, px)


# ============================================================================== renders

def shoot(tiers):
    import bpy
    from mathutils import Matrix, Vector
    import night_blades_look as L
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    objs = {}
    for path in (os.path.join(STD, "daggers_std.blend"), os.path.join(WAR, "warden.blend")):
        if not os.path.exists(path):
            continue
        with bpy.data.libraries.load(path) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith("HW_")]
        for o in dst.objects:
            objs[o.name] = o
            o.location = (0, 0, 0)
            # as Roblox draws them: a face seen from behind is not there
            for m in o.data.materials:
                m.use_backface_culling = True

    def B(v):
        return Vector((v[0], -v[2], v[1]))
    conv = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()
    kit = Matrix(((0, 1, 0, 0), (1, 0, 0, -0.05), (0, 0, -1, 0), (0, 0, 0, 1)))

    def place(cf):
        cols = [B(cf.x), B(cf.y), B(cf.z)]
        rot = Matrix((cols[0], cols[1], cols[2])).transposed() @ conv.to_3x3().transposed()
        m = rot.to_4x4()
        m.translation = B(cf.p)
        return m

    def held(cf):
        return place(cf) @ conv @ kit

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = [(v / 255) ** 2.2 for v in rgb] + [1]
        b.inputs["Roughness"].default_value = .8
        return m
    skin, cloth, dark, floor = (mat("skin", (226, 182, 148)), mat("cloth", (62, 60, 78)), mat("dark", (44, 40, 46)),
                                mat("floor", (150, 146, 138)))
    frames = L.poses()
    import body6
    import rigmath as R
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            continue
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.3, 0.36, 0.45, 1)
    bg.inputs[1].default_value = 0.85
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    for energy, rot in ((2.6, (50, 0, 30)), (1.0, (60, 0, -110)), (1.4, (75, 0, 170))):
        sun = bpy.data.lights.new("s", "SUN")
        sun.energy = energy
        o = bpy.data.objects.new("s", sun)
        o.rotation_euler = [math.radians(a) for a in rot]
        scene.collection.objects.link(o)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    scene.collection.objects.link(cam)
    scene.camera = cam

    def look(at, azim, elev, dist, vfov, res, ortho=None):
        a, e = math.radians(azim), math.radians(elev)
        d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = Vector(at) + d * dist
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.sensor_fit = "VERTICAL"
        cam.data.type = "ORTHO" if ortho else "PERSP"
        if ortho:
            cam.data.ortho_scale = ortho
        cam.data.angle = math.radians(vfov)
        scene.render.resolution_x, scene.render.resolution_y = res

    def render(name):
        scene.render.filepath = os.path.join(SHOTS, name + ".png")
        bpy.ops.render.render(write_still=True)
    made = []

    def clear():
        for o in made:
            bpy.data.objects.remove(o)
        made.clear()

    def put(name, m4):
        for n in (name, name + "_Glow"):
            if n in objs:
                o = objs[n].copy()
                scene.collection.objects.link(o)
                o.matrix_world = m4
                made.append(o)

    def box(size, m4, m):
        sx, sy, sz = (s / 2 for s in size)
        vs = [B((x, y, z)) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me = bpy.data.meshes.new("b")
        me.from_pydata(vs, [], faces)
        me.materials.append(m)
        o = bpy.data.objects.new("body", me)
        scene.collection.objects.link(o)
        o.matrix_world = m4
        o.modifiers.new("bv", "BEVEL").width = 0.06
        made.append(o)

    def body(parts):
        for name in body6.PARTS:
            box(body6.SIZES[name], place(parts[name]), skin if name in ("Head", "RA", "LA") else cloth if name == "Torso" else dark)
        h = parts["Head"]
        for x in (-0.22, 0.22):
            box((0.14, 0.22, 0.06), place(h.at(h.point((x, 0.05, -0.62)))), dark)
    side = Matrix.Rotation(0, 4, "Z")
    for tier in tiers:
        if f"HW_spear_{tier}" not in objs:
            continue
        # flat to the camera (it looks along -y), edge to the right
        clear()
        put(f"HW_dual_blades_off_{tier}", Matrix.Translation((-.62, 0, 0)) @ side)
        put(f"HW_dual_blades_{tier}", Matrix.Translation((.62, 0, 0)) @ side)
        look((0, 0, .9), 0, 0, 20, 30, (760, 1100), 3.55)
        render(f"side_daggers_{tier}")
        look((.62, 0, .78), -14, 10, 20, 30, (900, 900), 1.15)
        render(f"guard_daggers_{tier}")
        # three quarters, to read the thickness
        clear()
        put(f"HW_dual_blades_off_{tier}", Matrix.Translation((-.62, 0, 0)) @ Matrix.Rotation(math.radians(55), 4, "Z"))
        put(f"HW_dual_blades_{tier}", Matrix.Translation((.62, 0, 0)) @ Matrix.Rotation(math.radians(-55), 4, "Z"))
        look((0, 0, .9), 0, 8, 20, 30, (760, 1100), 3.55)
        render(f"turn_daggers_{tier}")
        clear()
        put(f"HW_spear_{tier}", side)
        look((0, 0, 1.25), 0, 0, 20, 30, (300, 1600), 8.9)
        render(f"side_spear_{tier}")
        look((0, 0, 4.3), 0, 0, 20, 30, (700, 1100), 2.7)
        render(f"head_spear_{tier}")
        for kind, short in (("dual_blades", "daggers"), ("spear", "spear")):
            parts = frames[kind]
            clear()
            body(parts)
            box((60, 0.4, 60), place(R.CF((0, R.FLOOR - 0.2, 0))), floor)
            put(f"HW_{kind}_{tier}", held(parts["RW"]))
            if kind == "dual_blades":
                put(f"HW_dual_blades_off_{tier}", held(parts["LW"]))
            look((0.4, 0.3, 0.3), 28, 16, 14, 40, (700, 700))
            render(f"hold_{short}_{tier}")
            # 30 studs on a 1080p screen at the game's 70 degrees, the middle of the picture as it is
            vf = math.degrees(2 * math.atan(math.tan(math.radians(35)) * 270 / 1080))
            look((0, 0, -0.2), 28, 12, 30, vf, (270, 270))
            render(f"far_{short}_{tier}")


# ============================================================================== data and pictures

def meta_all():
    meta = {}
    with open(os.path.join(STD, "meta.json")) as f:
        meta.update(json.load(f))
    with open(os.path.join(WAR, "meta.json")) as f:
        for base, row in json.load(f).items():
            meta[f"HW_{base}_warden"] = row
    return meta


def write_json():
    meta = meta_all()

    def rel(p):
        return os.path.relpath(p, os.path.dirname(ART)).replace("\\", "/")
    points = {"dual_blades": dict(grip=[0.0], tip=2.55, side=-1, edge=[.5, 2.55]),
              "dual_blades_off": dict(grip=[0.0], tip=2.55, side=1, edge=[.5, 2.55]),
              "spear": dict(grip=[0.0, 1.95], tip=5.5, side=0, edge=[3.6, 5.5])}
    warden_maps = {k: rel(os.path.join(WAR, f"daggers_warden_{f}.png")) for k, f in (
        ("color", "colorglow"), ("normal", "normal"), ("roughness", "roughness"), ("metalness", "metalness"), ("glow", "glowmask"))}
    meshes = {}
    for tier in ALL:
        for part in PARTS:
            for name in (f"HW_{part}_{tier}", f"HW_{part}_{tier}_Glow"):
                if name not in meta:
                    continue
                row, pt = meta[name], points[part]
                glow = name.endswith("_Glow")
                e = dict(type=part, tier=tier,
                         file=rel(os.path.join(WAR, "Daggers2027Warden.fbx") if tier == "warden" else os.path.join(STD, "Daggers2027.fbx")),
                         size=row["size"], at=row["at"], pivot=[0, 0, 0], tip=[0, SWEEP[tier] * pt["side"], -pt["tip"]],
                         grip=[[0, 0, -g] for g in pt["grip"]], tris=row["tris"], mean=row["mean"],
                         maps={} if glow else warden_maps if tier == "warden" else {"color": rel(os.path.join(STD, f"{name}.png"))})
                if glow:
                    e["glow"] = True
                meshes[name] = e
    doc = {"space": "weapon space of Looks.luau: hand at 0, tip to -z, right blade's sharp edge +y. The left dagger is "
                    "mirrored (sharp edge -y), as the night 31 left mesh is.",
           "looks_edge": {"dual_blades": points["dual_blades"]["edge"], "spear": points["spear"]["edge"]}, "meshes": meshes}
    with open(JSON, "w", newline="\n") as f:
        json.dump(doc, f, indent=1)
    write_rows(meshes)
    sheets()


def write_rows(meshes):
    def num(x):
        s = f"{x:.4f}".rstrip("0").rstrip(".")
        return "0" if s in ("-0", "") else s

    def nums(v):
        return "{ " + ", ".join(num(a) for a in v) + " }"
    files = []

    def up(kind, path):
        if (kind, path) not in files:
            files.append((kind, path))
    up("Model", "art/out/dagger_weapons/std/Daggers2027.fbx")
    up("Model", "art/out/dagger_weapons/warden/Daggers2027Warden.fbx")
    for tier in TIERS:
        for name, m in meshes.items():
            if m["tier"] == tier and m["maps"]:
                up("Image", m["maps"]["color"])
    for p in next(m for m in meshes.values() if m["tier"] == "warden")["maps"].values():
        up("Image", p)

    def row(name, m):
        parts = [f'mesh = "{name}_d27"', f"size = {nums(m['size'])}", f"at = {nums(m['at'])}"]
        if m.get("glow"):
            parts.append("glow = true")
        elif m["tier"] != "warden":
            parts.append(f'texture = "rbxassetid://<{os.path.basename(m["maps"]["color"])}>"')
        if m["type"] == "dual_blades_off":
            parts.append("left = true")
        parts.append("full = true")
        return "{ " + ", ".join(parts) + " },"
    out = ["# Rows for the 2027-01-01 daggers and spear", "",
           "Not uploaded. Mesh templates take the suffix `_d27` so the night 31 ones stay. `size` and `at` are studs, weapon",
           "space (hand at 0, tip -Z). Right dagger: sharp edge +Y, spine -Y. Left dagger: mirrored, sharp edge -Y, spine +Y",
           "(the convention of the night 31 left mesh). Animator sizes: dagger pommel z +0.75, guard about -0.45, tip -2.55;",
           "spear butt +3.0, tip -5.5, hands at 0 and -1.95.", "", "## edges (replace the night 31 values)", "",
           "```lua", "HeldWeapons.edges.dual_blades = { 0.5, 2.55 }", "HeldWeapons.edges.spear = { 3.6, 5.5 }", "```", "",
           "## HeldWeapons.night (wood, iron, fae)", "", "```lua"]
    for kind, parts in (("dual_blades", ("dual_blades", "dual_blades_off")), ("spear", ("spear",))):
        out.append(f"HeldWeapons.night.{kind} = {{")
        for tier in TIERS:
            out.append(f"\t{tier} = {{")
            for part in parts:
                for name in (f"HW_{part}_{tier}", f"HW_{part}_{tier}_Glow"):
                    if name in meshes:
                        line = row(name, meshes[name])
                        if part == "dual_blades_off" and "left = true" not in line:
                            line = line.replace("full = true", "left = true, full = true")
                        out.append("\t\t" + line)
            out.append("\t},")
        out.append("}")
    out += ["```", "", "## SetWeapons.night (warden)", "", "```lua"]
    for kind, parts in (("dual_blades", ("dual_blades", "dual_blades_off")), ("spear", ("spear",))):
        out += [f"SetWeapons.night.{kind} = {{", "\twarden = {"]
        out += ["\t\t" + row(f"HW_{p}_warden", meshes[f"HW_{p}_warden"]) for p in parts]
        out += ["\t},", "}"]
    out += ["```", "", "In `SetWeapons`' sheet table the three warden `_d27` names need a sheet key of their own (these use the",
            "`daggers_warden_*` maps, not the night 31 `warden_blades_*` ones). `tools/night_weapons.py` reads only the",
            "night_*.json notes: these meshes are listed in `art/weapons/daggers_2027.json` in the same format.",
            "", "## Upload, in this order", ""]
    out += [f"{i}. {kind}: `{path}`" for i, (kind, path) in enumerate(files, 1)]
    with open(os.path.join(OUT, "ROWS.md"), "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")


def shot(n):
    """A render over its backdrop: dark for the studio views, so bright edges show, sky for the ones in the field."""
    from PIL import Image
    im = Image.open(os.path.join(SHOTS, n + ".png")).convert("RGBA")
    out = Image.new("RGBA", im.size, (137, 147, 163, 255) if n.startswith(("hold", "far")) else (38, 41, 50, 255))
    out.alpha_composite(im)
    return out.convert("RGB")


def sheets():
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("/mnt/c/Windows/Fonts/segoeuib.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    load = shot
    names = dict(wood="Wood", iron="Iron", fae="Fae", warden="Warden")
    # daggers: a column a tier: flats, turned, in hand, at play distance (true size)
    w = 700
    out = Image.new("RGB", (w * 4, 1013 + 700 + 270), (40, 40, 46))
    d = ImageDraw.Draw(out)
    for c, tier in enumerate(ALL):
        out.paste(load(f"side_daggers_{tier}").resize((w, 1013), Image.LANCZOS), (c * w, 0))
        out.paste(load(f"hold_daggers_{tier}"), (c * w, 1013))
        out.paste(load(f"far_daggers_{tier}"), (c * w + 215, 1713))
        d.text((c * w + 16, 12), names[tier], fill=(255, 255, 255), font=font)
        d.text((c * w + 16, 1725), "play distance, true size", fill=(210, 210, 215), font=font) if c == 0 else None
    out.save(os.path.join(OUT, "daggers_overview.png"))
    out = Image.new("RGB", (700 * 4, 1600 + 700 + 270), (40, 40, 46))
    d = ImageDraw.Draw(out)
    for c, tier in enumerate(ALL):
        cell = Image.new("RGB", (700, 1600), load(f"side_spear_{tier}").getpixel((2, 2)))
        cell.paste(load(f"side_spear_{tier}"), (0, 0))
        cell.paste(load(f"head_spear_{tier}").resize((400, 629), Image.LANCZOS), (300, 0))
        out.paste(cell, (c * 700, 0))
        out.paste(load(f"hold_spear_{tier}"), (c * 700, 1600))
        out.paste(load(f"far_spear_{tier}"), (c * 700 + 215, 2300))
        d.text((c * 700 + 16, 12), names[tier], fill=(255, 255, 255), font=font)
    d.text((16, 2312), "play distance, true size", fill=(210, 210, 215), font=font)
    out.save(os.path.join(OUT, "spear_overview.png"))


if __name__ == "__main__":
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if "--look" in args:
            os.makedirs(SHOTS, exist_ok=True)
            shoot(ALL)
        elif "--warden" in args:
            warden("--fast" in args)
        else:
            main("--fast" in args)
    elif "--json" in sys.argv:
        write_json()
    else:
        import build as B
        B.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!"))
        if "--warden" in sys.argv:
            import glob
            import subprocess
            subprocess.run(["/mnt/e/tools/fae-py/bin/python3", "-B", "-c",
                            "import sys,runpy; sys.argv=['glow.py','../dagger_weapons/warden']; runpy.run_path(sys.argv_path, run_name='__main__')"
                            .replace("sys.argv_path", repr(os.path.join(ART, "mobs", "glow.py")))], check=True)
