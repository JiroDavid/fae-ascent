"""Foundation layer of the City of Aster: everything that is not a building, in TRUE WORLD COORDINATES on the island
(one FBX, insert at the world origin like the island). Reads art/plan/foundation_layout.json (python3 art/plan/layout.py).
Mesh groups (one set per 250-stud sector, split again before 15000 triangles):
  AsterFloor_*  collide  floors, streets, squares, terraces, stairs, bridge deck, quays and piers
  AsterWall_*   collide  city wall, curtain, towers, gates, bridge body, rails and parapets
  AsterTrim_*   no collide  string courses, corbels, arrow slits, portcullis, drains, lamp bases
  AsterPlots_*  no collide  plot outlines, numbers, door arrows, open-space outlines, street centre lines, keep-out lines
Blender x, y; Roblox position = (-x, z, y)."""
import json
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
sys.path.insert(0, ART + r"\plan")
import fterrain as T  # noqa: E402

LAY = json.load(open(ART + r"\plan\foundation_layout.json"))
RND = random.Random(7)
SEABED = LAY["seabed"]

exec(open(ART + r"\city_palette.py").read(), globals())


def fit(family, n):
    """n tints cycled from one CITY_* family: list lengths stay as before so rng.choice draws (and geometry) do not change."""
    return tints(*(family[i % len(family)] for i in range(n)))


WALLC = fit(CITY_STONE, 4)
WALLD = fit(CITY_STONE_DARK, 2)
COPE = fit(CITY_TRIM, 2)
PAVEC = fit(CITY_PAVE, 5)
COBC = fit(CITY_STONE_DARK[2:] + CITY_STONE_DARK[:2], 5)
GUTC = hexc("A89F8E")
KERBC = hexc(CITY_STONE_DARK[1])
STEPC = fit(CITY_STONE, 2)
LAWNC = fit(CITY_LAWN, 4)
BEDC = hexc("8C7A5C")
WOODC = fit(CITY_TIMBER, 3)
POSTC = hexc(CITY_TIMBER_DARK[0])
DARKC = hexc("4E4943")
IRONC = hexc(CITY_IRON)
MARK = {"t1": hexc("FF2A2A"), "t2": hexc("FF9A00"), "t3": hexc("1E7BFF"), "open": hexc("1FD94B"), "line": hexc("FFFFFF"),
        "keep": hexc("FF33CC"), "join": hexc("FFE600")}
TIERC = {1: MARK["t1"], 2: MARK["t2"], 3: MARK["t3"]}


# -- groups: per category and sector, rolling to a new mesh before the triangle limit ----------------------------------------
class Bin:
    LIMIT = 15000

    def __init__(self):
        self.parts = {}
        self.count = {}

    def get(self, cat, x, y, tris):
        xb = max(0, min(15, int((x + 1400) // 250)))
        key = (cat, xb, "N" if y < 0 else "S")
        lst = self.parts.setdefault(key, [Group(f"Aster{cat}_{xb:02d}{key[2]}")])
        if self.count.get(key, 0) + tris > self.LIMIT and self.count.get(key, 0) > 0:
            lst.append(Group(f"Aster{cat}_{xb:02d}{key[2]}_{len(lst) + 1}"))
            self.count[key] = 0
        self.count[key] = self.count.get(key, 0) + tris
        return lst[-1]

    def groups(self):
        return [g for k in sorted(self.parts) for g in self.parts[k]]


BIN = Bin()
LABEL = [""]
CHECK = []      # (name, top polygons, bottom z or None, footprint, mode)


DEBUG = []


def solid(cat, verts, faces, cols, name=None, bottom=None, mode="on", tops=None):
    """One closed solid with per-face colours. Records its top faces for the terrain check."""
    DEBUG.append((name or LABEL[0], [round(min(v[i] for v in verts), 2) for i in range(3)], [round(max(v[i] for v in verts), 2) for i in range(3)]))
    c = [sum(v[i] for v in verts) / len(verts) for i in range(3)]
    tris = sum(len(f) - 2 for f in faces)
    g = BIN.get(cat, c[0], c[1], tris)
    vs = [g.bm.verts.new(v) for v in verts]
    fs = []
    for f, col in zip(faces, cols):
        face = g.bm.faces.new([vs[i] for i in f])
        fs.append((face, col))
    bmesh.ops.recalc_face_normals(g.bm, faces=[f for f, _ in fs])
    for f, col in fs:
        for loop in f.loops:
            loop[g.col] = col
    if name is not None:
        if tops is None:
            tops = [[verts[i] for i in f] for f, (face, _) in zip(faces, fs) if face.normal.z > 0.7]
        CHECK.append((name, tops, bottom, mode))


def box(cat, centre, size, col, yaw=0.0, name=None, mode="on", cols=None):
    cx, cy, cz = centre
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    c, s = math.cos(yaw), math.sin(yaw)
    verts = [(cx + c * x - s * y, cy + s * x + c * y, cz + z) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    solid(cat, verts, faces, cols or [col] * 6, name, cz - hz, mode)


def sweep(cat, rows, cols, closed=False, caps=(None, None), name=None, bottom=None, mode="on"):
    """Rows of cross-section points (same count, same order); side faces between rows, caps at the ends.
    cols[k] is the colour of the strip between cross-section points k and k+1."""
    n, m = len(rows), len(rows[0])
    verts = [p for r in rows for p in r]
    faces, fc = [], []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(m):
            k2 = (k + 1) % m
            faces.append((i * m + k, i * m + k2, j * m + k2, j * m + k))
            fc.append(cols[k])
    if not closed:
        faces.append(tuple(range(m)))
        fc.append(caps[0] or cols[0])
        faces.append(tuple((n - 1) * m + k for k in range(m - 1, -1, -1)))
        fc.append(caps[1] or cols[0])
    solid(cat, verts, faces, fc, name, bottom, mode)


def ccw(poly):
    a = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))
    return poly if a > 0 else poly[::-1]


def top_solid(cat, polys, cols, zb, side, name=None, mode="ground", bottom_col=None):
    """A closed solid from a tessellated top (polygons sharing vertices) dropped to a flat bottom at zb."""
    key = lambda v: (round(v[0], 3), round(v[1], 3))  # noqa: E731
    idx, verts, faces, fc = {}, [], [], []
    for poly, col in zip(polys, cols):
        poly = ccw(poly)
        f = []
        for v in poly:
            k = key(v)
            if k not in idx:
                idx[k] = len(verts)
                verts.append(tuple(v))
            if not f or f[-1] != idx[k]:
                f.append(idx[k])
        if len(f) > 2 and f[0] == f[-1]:
            f.pop()
        if len(f) >= 3 and len(set(f)) == len(f):
            faces.append(tuple(f))
            fc.append(col)
    ntop = len(faces)
    use = {}
    for f in faces:
        for i in range(len(f)):
            e = (f[i], f[(i + 1) % len(f)])
            use[(min(e), max(e))] = use.get((min(e), max(e)), 0) + 1
    nxt = {}
    for f in faces:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            if use[(min(a, b), max(a, b))] == 1:
                nxt[a] = b
    start = next(iter(nxt))
    loop, cur = [start], nxt[start]
    while cur != start and len(loop) <= len(nxt):
        loop.append(cur)
        cur = nxt[cur]
    if len(loop) != len(nxt):
        raise RuntimeError(f"{name}: top surface is not one simple patch ({len(loop)} of {len(nxt)} edges)")
    bot = {}
    for v in loop:
        bot[v] = len(verts)
        verts.append((verts[v][0], verts[v][1], zb))
    for i in range(len(loop)):
        a, b = loop[i], loop[(i + 1) % len(loop)]
        faces.append((b, a, bot[a], bot[b]))
        fc.append(side)
    faces.append(tuple(bot[v] for v in reversed(loop)))
    fc.append(bottom_col or DARKC)
    solid(cat, verts, faces, fc, name, zb, mode, tops=[[verts[i] for i in f] for f in faces[:ntop]])


def grid_solid(cat, V, cols, zb, side, name=None, mode="ground"):
    """Closed solid from a rows x columns grid of top points (cols[i][k] colours quad i, k) dropped to a flat bottom at zb."""
    n, m = len(V), len(V[0])
    verts = [p for row in V for p in row]
    B = len(verts)
    for i in range(n):
        for k in (0, m - 1):
            verts.append((V[i][k][0], V[i][k][1], zb))
    bl = lambda i: B + 2 * i  # noqa: E731
    br = lambda i: B + 2 * i + 1  # noqa: E731
    faces, fc = [], []
    for i in range(n - 1):
        for k in range(m - 1):
            faces.append((i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1))
            fc.append(cols[i][k])
    ntop = len(faces)
    for i in range(n - 1):
        faces.append((i * m, bl(i), bl(i + 1), (i + 1) * m))
        faces.append((i * m + m - 1, (i + 1) * m + m - 1, br(i + 1), br(i)))
        faces.append((bl(i), br(i), br(i + 1), bl(i + 1)))
        fc += [side, side, DARKC]
    faces.append(tuple(range(m)) + (br(0), bl(0)))
    faces.append(tuple((n - 1) * m + k for k in range(m - 1, -1, -1)) + (bl(n - 1), br(n - 1)))
    fc += [side, side]
    solid(cat, verts, faces, fc, name, zb, mode, tops=[[verts[i] for i in f] for f in faces[:ntop]])


def clip(poly, clipper):
    out = poly
    for i in range(len(clipper)):
        a, b = clipper[i - 1], clipper[i]
        inp, out = out, []
        if not inp:
            break
        side = lambda q: (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])  # noqa: E731
        for j in range(len(inp)):
            cur, prev = inp[j], inp[j - 1]
            sc, sp = side(cur), side(prev)
            if sc >= 0:
                if sp < 0:
                    f = sp / (sp - sc)
                    out.append((prev[0] + (cur[0] - prev[0]) * f, prev[1] + (cur[1] - prev[1]) * f))
                out.append(cur)
            elif sp >= 0:
                f = sp / (sp - sc)
                out.append((prev[0] + (cur[0] - prev[0]) * f, prev[1] + (cur[1] - prev[1]) * f))
    return out


def tiles(poly, size, zfun, pick, rot=0.0, origin=None):
    """Square tiles of a convex polygon, clipped at its edges; zfun gives each corner's height."""
    poly = ccw([tuple(p) for p in poly])
    ox, oy = origin or poly[0]
    c, s = math.cos(rot), math.sin(rot)
    loc = [((p[0] - ox) * c + (p[1] - oy) * s, -(p[0] - ox) * s + (p[1] - oy) * c) for p in poly]
    x0, x1 = min(p[0] for p in loc), max(p[0] for p in loc)
    y0, y1 = min(p[1] for p in loc), max(p[1] for p in loc)
    polys, cols = [], []
    i = math.floor(x0 / size)
    while i * size < x1:
        j = math.floor(y0 / size)
        while j * size < y1:
            cell = [(i * size, j * size), ((i + 1) * size, j * size), ((i + 1) * size, (j + 1) * size), (i * size, (j + 1) * size)]
            cl = clip(cell, loc)
            if len(cl) >= 3:
                world = [(ox + x * c - y * s, oy + x * s + y * c) for x, y in cl]
                polys.append([(x, y, zfun(x, y)) for x, y in world])
                cm = (sum(p[0] for p in world) / len(world), sum(p[1] for p in world) / len(world))
                cols.append(pick(i, j, cm))
            j += 1
        i += 1
    return polys, cols


def hz(x, y):
    return T.h(x, y)


def lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def resample(pts, step):
    out = [tuple(pts[0])]
    for i in range(1, len(pts)):
        a, b = pts[i - 1], pts[i]
        n = max(1, int(math.ceil(math.dist(a, b) / step)))
        for k in range(1, n + 1):
            out.append(lerp2(a, b, k / n))
    return out


def tangents(pts, closed=False):
    out = []
    n = len(pts)
    for i in range(n):
        a = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        b = pts[(i + 1) % n] if closed or i < n - 1 else pts[i]
        ln = math.dist(a, b) or 1
        out.append(((b[0] - a[0]) / ln, (b[1] - a[1]) / ln))
    return out


def chunks(n, size, breaks=()):
    """Index ranges [a, b] covering 0..n-1 with shared ends, at most size apart, cut at break indices."""
    cuts = sorted(set([0, n - 1] + [b for b in breaks if 0 < b < n - 1]))
    out = []
    for a, b in zip(cuts, cuts[1:]):
        k = max(1, math.ceil((b - a) / size))
        for j in range(k):
            out.append((a + (b - a) * j // k, a + (b - a) * (j + 1) // k))
    return out


# -- streets -------------------------------------------------------------------------------------------------------------
def street(s):
    w, off = s["w"], s["off"]
    pts = resample(s["pts"], 4.0)
    tg = tangents(pts)
    nrm = [(-t[1], t[0]) for t in tg]
    kerb = s["kerb"]
    ku = [-w / 2, -w / 2 + 1.3, -w / 2 + 2.5] if kerb else [-w / 2]
    inner = max(1, round((w - (5.0 if kerb else 0.0)) / 4.6))
    us = ku + [(-w / 2 + (2.5 if kerb else 0)) + (w - (5.0 if kerb else 0)) * k / inner for k in range(1, inner)] + [-u for u in reversed(ku)]
    us = sorted(set(round(u, 4) for u in us))
    for a, b in chunks(len(pts), 25):
        V, cols = [], []
        for i in range(a, b + 1):
            row = []
            for uu in us:
                x, y = pts[i][0] + nrm[i][0] * uu, pts[i][1] + nrm[i][1] * uu
                row.append((x, y, hz(x, y) + off))
            V.append(row)
            if i < b:
                cr = []
                for k in range(len(us) - 1):
                    mid = (us[k] + us[k + 1]) / 2
                    if kerb and abs(mid) > w / 2 - 2.5:
                        cr.append(GUTC if abs(mid) < w / 2 - 1.3 else KERBC)
                    else:
                        cr.append(COBC[(i * 3 + k * 5 + (i // 3) * k) % len(COBC)])
                cols.append(cr)
        zb = min(p[2] for r in V for p in r) - 3.5
        grid_solid("Floor", V, cols, zb, WALLD[0], name=s["name"])
    if kerb:
        # one kerb per side, its ends pulled in a little so its end faces never share a plane with the street's
        for sgn in (-1, 1):
            for a, b in chunks(len(pts), 100000):
                rows = []
                for i in range(a, b + 1):
                    sh = 0.15 if i == 0 else (-0.15 if i == len(pts) - 1 else 0.0)
                    if i == a and i != 0:
                        sh = 0.0
                    px, py = pts[i][0] + tg[i][0] * sh, pts[i][1] + tg[i][1] * sh
                    r = []
                    for uu, dz in ((w / 2 - 1.3, -0.6), (w / 2 + 0.12, -0.6), (w / 2 + 0.12, 0.5), (w / 2 - 1.3, 0.5)):
                        x, y = px + nrm[i][0] * uu * sgn, py + nrm[i][1] * uu * sgn
                        r.append((x, y, hz(px + nrm[i][0] * (w / 2 - 0.6) * sgn, py + nrm[i][1] * (w / 2 - 0.6) * sgn) + off + dz))
                    rows.append(r)
                sweep("Floor", rows, [KERBC] * 4, name=s["name"] + " kerb", mode="on")
    # drains in the gutters and dashed centre line
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.dist(pts[i - 1], pts[i]))
    if kerb:
        d = 15.0
        while d < cum[-1] - 5:
            i = min(range(len(pts)), key=lambda j: abs(cum[j] - d))
            for sgn in (-1, 1):
                uu = (w / 2 - 1.9) * sgn
                x, y = pts[i][0] + nrm[i][0] * uu, pts[i][1] + nrm[i][1] * uu
                box("Trim", (x, y, hz(x, y) + off + 0.02), (1.8, 0.9, 0.3), DARKC, math.atan2(tg[i][1], tg[i][0]))
            d += 30.0
    def at(dd):
        j = max(1, min(len(pts) - 1, next((k for k in range(len(cum)) if cum[k] >= dd), len(cum) - 1)))
        f = (dd - cum[j - 1]) / max(1e-9, cum[j] - cum[j - 1])
        return lerp2(pts[j - 1], pts[j], max(0.0, min(1.0, f)))

    # dashes start and stop between the street's cross rows so their ends never share a plane with a street face
    d = 3.3
    while d < cum[-1] - 6.5:
        seg = [at(d + k * 1.5) for k in range(5)]
        mark_line(seg, 0.6, off + 0.22, MARK["line"], f"{s['name']} centre line")
        d += 10.0


def mark_line(pts, width, lift, col, name=None, on=None, closed=False, base=None):
    """A thin raised strip following the ground (or a fixed height base) along pts."""
    tg = tangents(pts, closed)
    rows = []
    for p, t in zip(pts, tg):
        n = (-t[1], t[0])
        z = (base if base is not None else hz(p[0], p[1])) + lift
        rows.append([(p[0] - n[0] * width / 2, p[1] - n[1] * width / 2, z - 0.9), (p[0] + n[0] * width / 2, p[1] + n[1] * width / 2, z - 0.9),
                     (p[0] + n[0] * width / 2, p[1] + n[1] * width / 2, z), (p[0] - n[0] * width / 2, p[1] - n[1] * width / 2, z)])
    sweep("Plots", rows, [col] * 4, closed=closed, name=name, mode="on")


# -- squares, gardens, terraces -------------------------------------------------------------------------------------------------
def grow(poly, d):
    c = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
    out = []
    for p in poly:
        v = (p[0] - c[0], p[1] - c[1])
        ln = math.hypot(*v) or 1
        out.append((p[0] + v[0] / ln * d, p[1] + v[1] / ln * d))
    return out


def ring(cat, outer, inner, zfun_out, zfun_in, z_lo, col, name):
    """Closed band between two loops with the same vertex count."""
    n = len(outer)
    verts = [(p[0], p[1], zfun_out(p)) for p in outer] + [(p[0], p[1], zfun_in(p)) for p in inner]
    verts += [(p[0], p[1], z_lo(p)) for p in outer] + [(p[0], p[1], z_lo(p)) for p in inner]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
        faces.append((2 * n + j, 2 * n + i, i, j))
        faces.append((n + i, n + j, 3 * n + j, 3 * n + i))
        faces.append((3 * n + i, 3 * n + j, 2 * n + j, 2 * n + i))
    solid(cat, verts, faces, [col] * len(faces), name, None, "on")


def area(a):
    poly = [tuple(p) for p in a["poly"]]
    off = a["off"]
    garden = a["kind"] == "garden"
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    inner = grow(poly, -1.6)

    def pick(i, j, cm):
        if garden:
            if abs(cm[0] - cx) < 3.2 or abs(cm[1] - cy) < 3.2:
                return PAVEC[(i + j) % len(PAVEC)]
            return LAWNC[(i * 7 + j * 3) % len(LAWNC)]
        return PAVEC[(i * 5 + j * 3 + (i * j) % 3) % len(PAVEC)]

    polys, cols = tiles(inner, 6.0 if not garden else 8.0, lambda x, y: hz(x, y) + off, pick, origin=(cx, cy))
    zb = min(p[2] for q in polys for p in q) - 3.0
    top_solid("Floor", polys, cols, zb, WALLD[1], name=a["name"], mode="ground")
    outer = grow(poly, 0.12)
    ring("Floor", outer, grow(poly, -1.75), lambda p: hz(*p) + off + 0.45, lambda p: hz(*p) + off + 0.45, lambda p: hz(*p) + off - 0.7,
         COPE[0], a["name"] + " border")
    out_line = grow(poly, -3.2)
    mark_line(resample(out_line + [out_line[0]], 3.0)[:-1], 0.9, off + 0.4, MARK["open"], a["name"] + " outline", closed=True)


def terrace(t):
    z = t["z"]
    if "circle" in t:
        cx, cy, r = t["circle"]
        poly = [(cx + r * math.cos(2 * math.pi * k / 40), cy + r * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    else:
        poly = [tuple(p) for p in t["poly"]]
    lo = min(T.span(poly, 2.0)[0], z - 2)
    zb = max(SEABED, lo - 3.0)
    pieces = [poly]
    if t.get("kind") == "landing" and len(poly) == 8:
        # the gate landing is a T: the passage strip and the landing proper, two convex pieces that abut
        pieces = [poly[1:5], [poly[0], poly[5], poly[6], poly[7]]]
    for k, pc in enumerate(pieces):
        cx = sum(p[0] for p in pc) / len(pc)
        cy = sum(p[1] for p in pc) / len(pc)
        polys, cols = tiles(pc, 7.0, lambda x, y: z, lambda i, j, cm: PAVEC[(i * 3 + j * 7) % len(PAVEC)], rot=t.get("yaw", 0.0), origin=(cx, cy))
        top_solid("Floor", polys, cols, zb, WALLC[k % 2], name=f"{t['name']} {k + 1}", mode="ground")
    if t.get("kind") in ("plot", "plinth"):
        ring("Floor", grow(poly, 0.15), grow(poly, -1.0), lambda p: z + 0.35, lambda p: z + 0.35, lambda p: z - 0.8, COPE[1], t["name"] + " coping")
    if t.get("steps"):
        st = t["steps"]
        fx, fy = t["front"]
        fm = ((poly[0][0] + poly[1][0]) / 2, (poly[0][1] + poly[1][1]) / 2)
        yaw = math.atan2(fy, fx) + math.pi / 2
        for k in range(st["n"]):
            top = z - (k + 1) * st["rise"]
            d = (k + 0.5) * st["tread"]
            c = (fm[0] + fx * d, fm[1] + fy * d)
            base = min(T.h(c[0] + fx * u, c[1] + fy * u) for u in (-1, 0, 1)) - 2.5 - 0.09 * k
            box("Floor", (c[0], c[1], (top + base) / 2), (st["w"] - 0.3 * k, st["tread"], top - base), STEPC[k % 2], yaw,
                name=f"{t['name']} step {k + 1}", mode="ground")
    if t.get("rails"):
        rail_poly(poly, z, t["name"])


def rail_poly(poly, z, name):
    """Low parapet on the edges of a raised landing that drop away (skips edges that meet a walkway)."""
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ln = math.dist(a, b)
        if ln < 4:
            continue
        m = lerp2(a, b, 0.5)
        tx, ty = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        nx, ny = -ty, tx
        c = (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n)
        if (m[0] - c[0]) * nx + (m[1] - c[1]) * ny < 0:
            nx, ny = -nx, -ny
        side = T.h(m[0] + nx * 3, m[1] + ny * 3)
        if z - side < 2.5 or OPEN_EDGE(m):
            continue
        p = (m[0] - nx * 0.8, m[1] - ny * 0.8)
        box("Wall", (p[0], p[1], z + 1.4), (ln - 1.0, 1.3, 3.6), COPE[0], math.atan2(ty, tx), name=f"{name} rail {i}", mode="on")


def OPEN_EDGE(m):
    """Edges of a landing where a stair, causeway or gate passage arrives stay open, and no rail stands inside a gate."""
    for g in LAY["gates"]:
        c, s = math.cos(g["yaw"]), math.sin(g["yaw"])
        lx = (m[0] - g["x"]) * c + (m[1] - g["y"]) * s
        ly = -(m[0] - g["x"]) * s + (m[1] - g["y"]) * c
        if abs(lx) < g["block_w"] / 2 + 2 and abs(ly) < g["depth"] / 2 + 1:
            return True
    for w in LAY["walks"]:
        if not w["treads"]:
            continue
        a, b = w["a"], w["b"]
        L = math.dist(a, b)
        tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for s in (w["treads"][0][0], w["treads"][-1][1]):
            p = (a[0] + tx * s, a[1] + ty * s)
            if math.dist(p, m) < w["w"] / 2 + 2:
                return True
    for g in LAY["gates"]:
        c, s = math.cos(g["yaw"]), math.sin(g["yaw"])
        for sg in (-1, 1):
            f = (g["x"] - s * sg * g["depth"] / 2, g["y"] + c * sg * g["depth"] / 2)
            if math.dist(f, m) < g["width"] / 2 + 3:
                return True
    br = LAY["bridge"]
    if abs(m[0] - br["x"]) < br["w"] / 2 + 2 and abs(m[1] - br["y0"]) < 3:
        return True
    return False


# -- stairs, connectors, causeways --------------------------------------------------------------------------------------
def walk(wk):
    a, b, w = wk["a"], wk["b"], wk["w"]
    L = math.dist(a, b)
    tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -ty, tx
    yaw = math.atan2(ty, tx)
    grand = wk["kind"] == "grand"
    rail_side = None
    if wk["kind"] == "wallstair":
        wall = next(x for x in LAY["walls"] if x["name"] == wk["wall"])
        k = min(range(len(wall["pts"])), key=lambda i: math.dist(wall["pts"][i], b))
        n_in = wall["n_in"][k]
        rail_side = 1 if nx * n_in[0] + ny * n_in[1] > 0 else -1
        # stand the stair a hair off the wall face so the two never share a plane
        a = (a[0] + nx * rail_side * 0.2, a[1] + ny * rail_side * 0.2)
    half = w / 2 + (0.7 if wk["rails"] else 0.0)
    last = len(wk["treads"]) - 1
    for idx, (s0, s1, z) in enumerate(wk["treads"]):
        if wk["kind"] == "wallstair" and idx == last:
            # the top tread stops just short of the wall-walk so its end never shares a plane with the wall's cross-section
            s1 -= 0.12
        if s1 - s0 < 0.05:
            continue
        p0 = (a[0] + tx * s0, a[1] + ty * s0)
        p1 = (a[0] + tx * s1, a[1] + ty * s1)
        foot = [(p0[0] + nx * half, p0[1] + ny * half), (p1[0] + nx * half, p1[1] + ny * half),
                (p1[0] - nx * half, p1[1] - ny * half), (p0[0] - nx * half, p0[1] - ny * half)]
        lo = T.span(foot, 2.0)[0]
        zb = max(SEABED, min(lo, z) - 3.0)
        long = s1 - s0 > 6.0
        if long:
            c = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            polys, cols = tiles(foot, 5.0, lambda x, y: z, lambda i, j, cm: PAVEC[(i * 3 + j * 5) % len(PAVEC)], rot=yaw, origin=c)
            top_solid("Floor", polys, cols, zb, WALLC[idx % 2], name=f"{wk['name']} tread {idx}", mode="ground")
        else:
            c = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            box("Floor", (c[0], c[1], (z + zb) / 2), (s1 - s0, 2 * half, z - zb), STEPC[idx % 2], yaw,
                name=f"{wk['name']} tread {idx}", mode="ground", cols=[WALLC[0], STEPC[idx % 2], WALLC[0], WALLC[0], WALLC[1], WALLC[1]])
        if wk["rails"]:
            for sgn in (-1, 1):
                if rail_side is not None and sgn == -rail_side:
                    continue
                q = (c[0] + nx * sgn * (w / 2 + 0.7), c[1] + ny * sgn * (w / 2 + 0.7))
                side = T.h(q[0] + nx * sgn * 3, q[1] + ny * sgn * 3)
                if z - side < 1.8 and not grand:
                    continue
                hgt = 3.4 if not grand else 3.6
                # rails overlap their neighbours a little and alternate in width so no two faces ever share a plane
                ext = 0.06 if idx % 2 == 0 else 0.1
                cr = (a[0] + tx * (s0 + s1) / 2 + nx * sgn * (w / 2 + 0.7), a[1] + ty * (s0 + s1) / 2 + ny * sgn * (w / 2 + 0.7))
                box("Wall", (cr[0], cr[1], z + hgt / 2 - 0.2), (s1 - s0 + 2 * ext, 1.4 if idx % 2 == 0 else 1.5, hgt + 0.4 + (0.02 if idx % 2 else 0)),
                    COPE[idx % 2], yaw, name=f"{wk['name']} rail", mode="on")
                if grand and (s1 - s0) > 8:
                    # newel posts and a lamp base on the landings of the Castle Stair
                    for e in (s0 + 0.9, s1 - 0.9):
                        pp = (a[0] + tx * e + nx * sgn * (w / 2 + 0.7), a[1] + ty * e + ny * sgn * (w / 2 + 0.7))
                        box("Wall", (pp[0], pp[1], z + 2.6), (2.12, 2.12, 5.6), WALLD[0], yaw)
                        box("Trim", (pp[0], pp[1], z + 5.6), (2.5, 2.5, 0.6), COPE[0], yaw)


# -- walls -----------------------------------------------------------------------------------------------------------
def unfold(wl):
    """Indices of a wall line with sharp doubling-back points dropped (an offset line can fold on a tight bend)."""
    keep = list(range(len(wl["pts"])))
    changed = True
    while changed and len(keep) > 3:
        changed = False
        for j in range(1, len(keep) - 1):
            a, b, c = (wl["pts"][keep[j + d]] for d in (-1, 0, 1))
            u = (b[0] - a[0], b[1] - a[1])
            v = (c[0] - b[0], c[1] - b[1])
            lu, lv = math.hypot(*u), math.hypot(*v)
            if lu < 1e-6 or lv < 1e-6 or (u[0] * v[0] + u[1] * v[1]) / (lu * lv) < math.cos(math.radians(40)):
                keep.pop(j)
                changed = True
                break
    return keep


def wall(wl):
    keep = unfold(wl)
    pts = [tuple(wl["pts"][i]) for i in keep]
    walk_z, bot, n_in = [wl["walk"][i] for i in keep], [wl["bot"][i] for i in keep], [wl["n_in"][i] for i in keep]
    Tw = wl["T"]
    PO, PI = wl["para_out"], wl["para_in"]
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.dist(pts[i - 1], pts[i]))
    gaps = wl.get("rail_gaps", [])
    in_gap = lambda s: any(g0 <= s <= g1 for g0, g1 in gaps)  # noqa: E731
    breaks = []
    for g0, g1 in gaps:
        breaks.append(min(range(len(pts)), key=lambda i: abs(cum[i] - g0)))
        breaks.append(min(range(len(pts)), key=lambda i: abs(cum[i] - g1)))

    def xs(i, rail, ck=0):
        p, n = pts[i], n_in[i]
        o = (-n[0], -n[1])
        wz, bz = walk_z[i], bot[i]
        P = lambda u, z: (p[0] + o[0] * u, p[1] + o[1] * u, z)  # noqa: E731
        bz -= 0.05 * (i % 3) + 0.13 * (ck % 2)
        sec = [P(-Tw / 2, bz), P(Tw / 2, bz), P(Tw / 2, wz + PO), P(Tw / 2 - 1.4, wz + PO), P(Tw / 2 - 1.4, wz)]
        if rail:
            sec += [P(-Tw / 2 + 1.3, wz), P(-Tw / 2 + 1.3, wz + PI), P(-Tw / 2, wz + PI)]
        else:
            sec += [P(-Tw / 2 + 1.3, wz), P(-Tw / 2 + 0.65, wz), P(-Tw / 2, wz)]
        return sec

    for ck, (a, b) in enumerate(chunks(len(pts), 12, breaks)):
        mid = (cum[a] + cum[b]) / 2
        rail = not in_gap(mid)
        rows = [xs(i, rail, ck) for i in range(a, b + 1)]
        cols = [DARKC, WALLC[0], COPE[0], WALLC[1], PAVEC[1], PAVEC[1] if not rail else WALLC[1], COPE[1] if rail else PAVEC[1], WALLC[0]]
        sweep("Wall", rows, cols, name=wl["name"], bottom=min(bot[a:b + 1]), mode="ground")
    # merlons on the outer parapet, buttresses and a string course on the outer face
    s = 1.5
    while s < cum[-1] - 1.5:
        i = max(1, min(len(pts) - 1, next(k for k in range(len(cum)) if cum[k] >= s)))
        f = (s - cum[i - 1]) / max(1e-6, cum[i] - cum[i - 1])
        p = lerp2(pts[i - 1], pts[i], f)
        n = n_in[i]
        o = (-n[0], -n[1])
        wz = walk_z[i - 1] * (1 - f) + walk_z[i] * f
        yaw = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
        u = Tw / 2 - 0.7
        box("Wall", (p[0] + o[0] * u, p[1] + o[1] * u, wz + PO + 1.35), (3.0, 1.75, 3.3), WALLC[(int(s) // 6) % 3], yaw)
        s += 5.6
    s = 12.0
    while s < cum[-1] - 6:
        i = max(1, min(len(pts) - 1, next(k for k in range(len(cum)) if cum[k] >= s)))
        p = pts[i]
        n = n_in[i]
        o = (-n[0], -n[1])
        yaw = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
        top = walk_z[i] - 3.0
        lo = min(bot[max(0, i - 1):i + 2])
        u = Tw / 2 + 1.1
        box("Wall", (p[0] + o[0] * u, p[1] + o[1] * u, (top + lo) / 2), (4.2, 2.6, top - lo), WALLD[1], yaw)
        box("Trim", (p[0] + o[0] * (u + 0.2), p[1] + o[1] * (u + 0.2), top + 0.4), (4.8, 3.2, 0.8), COPE[0], yaw)
        s += 24.0
    # string course: one continuous moulding along the outer face, its ends kept off the wall's end faces
    tg = tangents(pts)
    rows = []
    for i, p in enumerate(pts):
        sh = 0.15 if i == 0 else (-0.15 if i == len(pts) - 1 else 0.0)
        q = (p[0] + tg[i][0] * sh, p[1] + tg[i][1] * sh)
        o = (-n_in[i][0], -n_in[i][1])
        z = walk_z[i] - 1.2
        rows.append([(q[0] + o[0] * u, q[1] + o[1] * u, z + dz) for u, dz in ((Tw / 2 - 0.1, -0.4), (Tw / 2 + 0.6, -0.4), (Tw / 2 + 0.6, 0.4), (Tw / 2 - 0.1, 0.4))])
    sweep("Trim", rows, [COPE[1]] * 4)


def link(lk):
    pts = [tuple(p) for p in lk["pts"]]
    n = lk["n_in"]
    o = (-n[0], -n[1])
    Tw = lk["T"]
    rows = []
    for i, p in enumerate(pts):
        P = lambda u, z: (p[0] + o[0] * u, p[1] + o[1] * u, z)  # noqa: E731
        rows.append([P(-Tw / 2, lk["bot"][i]), P(Tw / 2, lk["bot"][i]), P(Tw / 2, lk["walk"][i]), P(-Tw / 2, lk["walk"][i])])
    sweep("Wall", rows, [DARKC, WALLC[0], PAVEC[1], WALLC[1]], name=lk["name"], bottom=min(lk["bot"]), mode="ground")
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        m = lerp2(p, q, 0.5)
        yaw = math.atan2(q[1] - p[1], q[0] - p[0])
        top = (lk["walk"][i] + lk["walk"][i + 1]) / 2
        box("Wall", (m[0] + o[0] * (Tw / 2 - 0.7), m[1] + o[1] * (Tw / 2 - 0.7), top + 1.6), (2.9, 1.6, 3.6), WALLC[(i + 1) % 3], yaw)


# -- towers ----------------------------------------------------------------------------------------------------------
def cyl(cat, cx, cy, r0, r1, z0, z1, col, n=20, name=None, mode="on", top_col=None, phase=0.0):
    verts = [(cx + math.cos(phase + 2 * math.pi * k / n) * r, cy + math.sin(phase + 2 * math.pi * k / n) * r, z) for z, r in ((z0, r0), (z1, r1)) for k in range(n)]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    solid(cat, verts, faces, [col] * n + [DARKC, top_col or col], name, z0, mode)


def annulus(cat, cx, cy, ro, ri, z0, z1, col, n=20, square=False):
    if square:
        sq = lambda r: [(cx + r * x, cy + r * y) for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))]  # noqa: E731
        outer, inner, n = sq(ro), sq(ri), 4
    else:
        outer = [(cx + ro * math.cos(2 * math.pi * k / n), cy + ro * math.sin(2 * math.pi * k / n)) for k in range(n)]
        inner = [(cx + ri * math.cos(2 * math.pi * k / n), cy + ri * math.sin(2 * math.pi * k / n)) for k in range(n)]
    ring(cat, outer, inner, lambda p: z1, lambda p: z1, lambda p: z0, col, None)


def crown(cx, cy, r, z, square, big):
    """Overhanging crenellated parapet ring at the top of a tower; its floor is the tower top at z."""
    annulus("Wall", cx, cy, r + 1.3, r - 0.45, z - 1.2, z + 3.4, COPE[0], 24, square)
    if square:
        k = max(2, round(2 * (r + 0.5) / 5.4))
        for side in range(4):
            for j in range(k):
                t = -(r + 0.4) + (2 * (r + 0.4)) * (j + 0.5) / k
                x, y = [(r + 0.3, t), (-t, r + 0.3), (-(r + 0.3), -t), (t, -(r + 0.3))][side]
                box("Wall", (cx + x, cy + y, z + 4.95), (1.4 if side % 2 == 0 else 2.9, 2.9 if side % 2 == 0 else 1.4, 3.3), WALLC[j % 3])
        for side in range(4):
            for j in range(max(2, round(2 * r / 3))):
                t = -r + 2 * r * (j + 0.5) / max(2, round(2 * r / 3))
                x, y = [(r + 0.35, t), (-t, r + 0.35), (-(r + 0.35), -t), (t, -(r + 0.35))][side]
                box("Trim", (cx + x, cy + y, z - 1.9), (1.2 if side % 2 == 0 else 1.0, 1.0 if side % 2 == 0 else 1.2, 1.4), WALLD[0])
    else:
        k = max(8, round(2 * math.pi * (r + 0.4) / 5.6))
        for j in range(k):
            a = 2 * math.pi * (j + 0.5) / k
            box("Wall", (cx + math.cos(a) * (r + 0.3), cy + math.sin(a) * (r + 0.3), z + 4.95), (1.4, 2.9, 3.3), WALLC[j % 3], a)
        k2 = max(10, round(2 * math.pi * r / 2.6))
        for j in range(k2):
            a = 2 * math.pi * j / k2
            box("Trim", (cx + math.cos(a) * (r + 0.35), cy + math.sin(a) * (r + 0.35), z - 1.9), (1.0, 1.1, 1.4), WALLD[0], a)


def tower(t):
    cx, cy, r = t["x"], t["y"], t["r"]
    base, top, grd = t["base"], t["top"], t["ground"]
    sq = t["shape"] == "square"
    name = f"Tower {t['id']}"
    if sq:
        base -= 1.37
        box("Wall", (cx, cy, (base + top) / 2), (2 * r, 2 * r, top - base), WALLC[t["id"] % 3], 0.0, name=name, mode="ground",
            cols=[WALLC[0], WALLC[1], WALLC[0], WALLC[1], DARKC, PAVEC[0]])
        box("Wall", (cx, cy, (base - 0.5 + grd + 3) / 2), (2 * r + 2.4, 2 * r + 2.4, grd + 3 - base + 0.5), WALLD[0])
    else:
        base -= 1.37
        cyl("Wall", cx, cy, r, r, base, top, WALLC[t["id"] % 3], 24, name=name, mode="ground", top_col=PAVEC[0])
        cyl("Wall", cx, cy, r + 1.6, r + 0.5, base - 0.5, grd + 3.0, WALLD[0], 24, phase=0.13)
    crown(cx, cy, r, top, sq, t["big"])
    if t["big"] and not sq:
        rr = r * 0.5
        cyl("Wall", cx + r * 0.25, cy + r * 0.25, rr, rr, top - 0.5, top + 9.0, WALLC[1], 16, top_col=PAVEC[1], phase=0.2)
        crown(cx + r * 0.25, cy + r * 0.25, rr, top + 9.0, False, False)
    # arrow slits facing out
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.4
        for z in (grd + 8, (grd + top) / 2 + 2):
            if z > top - 4:
                continue
            u = (r + 0.12) if not sq else r + 0.12
            if sq:
                x, y = [(u, 0), (0, u), (-u, 0), (0, -u)][k]
                box("Trim", (cx + x, cy + y, z), (0.5 if k % 2 == 0 else 1.0, 1.0 if k % 2 == 0 else 0.5, 4.0), DARKC)
            else:
                box("Trim", (cx + math.cos(a) * u, cy + math.sin(a) * u, z), (0.5, 1.0, 4.0), DARKC, a)


# -- gates -------------------------------------------------------------------------------------------------------------
def gate(g):
    cx, cy, yaw = g["x"], g["y"], g["yaw"]
    c, s = math.cos(yaw), math.sin(yaw)
    W = lambda x, y, z: (cx + c * x - s * y, cy + s * x + c * y, z)  # noqa: E731
    fz, hw, D, B = g["floor"], g["width"] / 2, g["depth"], g["block_w"] / 2
    foot = [W(x, y, 0)[:2] for x, y in ((-B - 14, -D / 2), (B + 14, -D / 2), (B + 14, D / 2), (-B - 14, D / 2))]
    lo = T.span(foot, 2.0)[0]
    base = max(SEABED, min(lo, fz) - 6.0)
    top = g["top"]
    spring = fz + g["spring"]
    arc = [(hw * math.cos(math.pi * k / 14), spring + hw * math.sin(math.pi * k / 14)) for k in range(14, -1, -1)]
    outline = [(-B, base), (-hw, base)] + arc + [(hw, base), (B, base), (B, top), (-B, top)]
    m = len(outline)
    verts = [W(x, -D / 2, z) for x, z in outline] + [W(x, D / 2, z) for x, z in outline]
    faces = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)]
    cols = [WALLC[0], WALLC[0]] + [WALLC[1] if 2 <= k < 2 + len(arc) else WALLC[0] for k in range(m)]
    cols[2 + m - 2] = PAVEC[0]
    solid("Wall", verts, faces, cols, g["name"], base, "ground")
    # voussoir ring and keystone on both faces, a string course and merlons on the block
    for sgn in (-1, 1):
        y = sgn * (D / 2 + 0.3)
        for k in range(11):
            a = math.pi * (k + 0.5) / 11
            x, z = (hw + 1.0) * math.cos(a), spring + (hw + 1.0) * math.sin(a)
            p = W(x, y, z)
            box("Trim", p, (1.6, 0.8 if k % 2 == 0 else 0.9, 2.0), COPE[k % 2], yaw)
        box("Trim", W(0, y, spring + hw + 1.2), (2.4, 1.0, 2.8), COPE[0], yaw)
        box("Trim", W(0, y, top - 4.0), (2 * B + 0.6, 0.7, 0.9), COPE[1], yaw)
        k = max(3, round(2 * B / 5.6))
        for j in range(k):
            x = -B + 2 * B * (j + 0.5) / k
            box("Wall", W(x, sgn * (D / 2 - 0.95), top + 1.5), (3.0, 1.8, 3.4), WALLC[j % 3], yaw)
    # floor through the passage (the main gate's floor is part of its landing)
    if g["name"] != "Main Gate":
        extra = 2.0 if g["name"] == "Castle Gatehouse" else 0.0
        e0, e1 = -D / 2 + 0.06, D / 2 + (extra if extra else -0.06)
        poly = [W(x, y, 0)[:2] for x, y in ((-hw + 0.15, e0), (hw - 0.15, e0), (hw - 0.15, e1), (-hw + 0.15, e1))]
        polys, pcols = tiles(poly, 4.0, lambda x, y: fz, lambda i, j, cm: PAVEC[(i + j) % 3], rot=yaw, origin=(cx, cy))
        top_solid("Floor", polys, pcols, base + 1.0, WALLC[0], name=g["name"] + " passage", mode="ground")
    # portcullis raised into its slot near the outer face, bottom bar high enough to leave the passage clear
    if g.get("portcullis"):
        y = -D / 2 + 4.0
        for sx in (-1, 1):
            box("Trim", W(sx * (hw - 0.35), y, spring / 2 + fz / 2), (0.7, 2.2, spring - fz), DARKC, yaw)
        bottom = fz + 17.6 if g["name"] == "Main Gate" else fz + 16.4
        k = int(hw * 2 / 1.8)
        for j in range(k):
            x = -hw + 0.9 + j * (2 * hw - 1.8) / max(1, k - 1)
            zt = spring + math.sqrt(max(0.0, hw * hw - x * x)) + 0.5
            if zt - bottom > 0.6:
                box("Trim", W(x, y, (bottom + zt) / 2), (0.45, 0.45, zt - bottom), IRONC, yaw)
        for z in (bottom + 0.4, bottom + 2.2):
            half = math.sqrt(max(0.0, hw * hw - max(0.0, z - spring) ** 2)) if z > spring else hw
            box("Trim", W(0, y, z), (2 * half - 0.3, 0.4, 0.4), IRONC, yaw)
    # flanking towers (the Castle Gatehouse keeps only their footings: highset.py builds hollow towers on them)
    if g["name"] == "Castle Gatehouse":
        g = dict(g, tower_top=fz - 0.6)
    for sx in (-1, 1):
        px, py, _ = W(sx * g["tower_dx"], 0, 0)
        if g.get("tower_r"):
            r = g["tower_r"]
            cyl("Wall", px, py, r, r, base - 0.4, g["tower_top"], WALLC[1], 24, name=g["name"] + " tower", mode="ground", top_col=PAVEC[0])
            cyl("Wall", px, py, r + 1.6, r + 0.5, base - 0.5, fz + 4.0, WALLD[0], 24, phase=0.13)
            crown(px, py, r, g["tower_top"], False, True)
        else:
            r = g["tower_side"] / 2
            box("Wall", (px, py, (base - 0.4 + g["tower_top"]) / 2), (2 * r, 2 * r, g["tower_top"] - base + 0.4), WALLC[1], yaw, name=g["name"] + " tower",
                mode="ground", cols=[WALLC[0], WALLC[1], WALLC[0], WALLC[1], DARKC, PAVEC[0]])
            crown(px, py, r, g["tower_top"], True, True) if g["name"] != "Castle Gatehouse" and abs(math.sin(yaw * 2)) < 0.01 else None
            if g["name"] != "Castle Gatehouse" and abs(math.sin(yaw * 2)) >= 0.01:
                for j in range(4):
                    a = yaw + math.pi / 2 * j
                    box("Wall", (px + math.cos(a) * r * 0.7, py + math.sin(a) * r * 0.7, g["tower_top"] + 1.6), (2.6, 2.6, 3.4), WALLC[j % 3], yaw)


# -- bridge -----------------------------------------------------------------------------------------------------------
def bridge(br):
    X, y0, y1, z, w = br["x"], br["y0"], br["y1"], br["z"], br["w"]
    pier, spring = br["pier"], br["spring"]
    R = (50.0 - pier) / 2
    body_top = z - 0.8
    out = [(y0 - 0.25, body_top), (y1 + 0.25, body_top), (y1 + 0.25, SEABED)]
    for ya, yb in reversed(br["bays"]):
        c = (ya + yb) / 2
        out += [(c - R, SEABED), (c - R, spring)]
        out += [(c + R * math.cos(math.pi - math.pi * k / 16), spring + R * math.sin(math.pi - math.pi * k / 16)) for k in range(1, 16)]
        out += [(c + R, spring), (c + R, SEABED)]
    out += [(y0 - 0.25, SEABED)]
    m = len(out)
    hw = 13.0
    verts = [(X - hw, y, zz) for y, zz in out] + [(X + hw, y, zz) for y, zz in out]
    faces = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)]
    solid("Wall", verts, faces, [WALLC[0], WALLC[0]] + [WALLC[1]] * m, br["name"], SEABED, "ground")
    # deck with a cornice, parapets, cutwaters at the piers
    for a, b in chunks(int(abs(y1 - y0) // 6) + 1, 10):
        ya, yb = y0 - (y0 - y1) * a / (int(abs(y1 - y0) // 6)), y0 - (y0 - y1) * b / (int(abs(y1 - y0) // 6))
        poly = [(X - 14.2, ya), (X + 14.2, ya), (X + 14.2, yb), (X - 14.2, yb)]
        polys, cols = tiles(poly, 4.0, lambda x, y: z, lambda i, j, cm: COBC[(i * 3 + j * 5) % len(COBC)] if abs(cm[0] - X) < 12 else KERBC,
                            origin=(X, y0))
        top_solid("Floor", polys, cols, z - 1.6, COPE[0], name=br["name"] + " deck", mode="span")
    for sgn in (-1, 1):
        box("Wall", (X + sgn * 13.25, (y0 + y1) / 2, z + 1.6), (1.5, abs(y1 - y0) - 0.6, 4.0), COPE[0], 0.0, name=br["name"] + " parapet")
    piers = sorted({round(v, 2) for bay in br["bays"] for v in bay})
    for py in piers:
        for sgn in (-1, 1):
            verts = [(X + sgn * 12.9, py - 5.0, SEABED - 0.4), (X + sgn * 12.9, py + 5.0, SEABED - 0.4), (X + sgn * 17.5, py, SEABED - 0.4),
                     (X + sgn * 12.9, py - 5.0, spring - 6), (X + sgn * 12.9, py + 5.0, spring - 6), (X + sgn * 17.5, py, spring - 10)]
            solid("Wall", verts, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], [DARKC, WALLD[0], WALLD[0], WALLD[1], WALLD[1]])
        box("Trim", (X, py, spring + 0.4), (27.4, 11.0, 0.8), COPE[0])
        for sgn in (-1, 1):
            box("Trim", (X + sgn * 13.25, py, z + 4.1), (2.2, 2.2, 1.2), WALLD[0])
    # yellow line where the next viaduct section joins
    box("Plots", (X, y1 + 0.9, z + 0.15), (26.0, 1.6, 0.5), MARK["join"], name="viaduct join mark")


# -- docks -------------------------------------------------------------------------------------------------------------
def dock(dk):
    poly = [tuple(p) for p in dk["poly"]]
    z = dk["z"]
    a, b = poly[0], poly[1]
    yaw = math.atan2(b[1] - a[1], b[0] - a[0])
    cx = sum(p[0] for p in poly) / 4
    cy = sum(p[1] for p in poly) / 4
    if dk["kind"] == "quay":
        polys, cols = tiles(poly, 5.0, lambda x, y: z, lambda i, j, cm: PAVEC[(i * 3 + j) % len(PAVEC)], rot=yaw, origin=(cx, cy))
        top_solid("Floor", polys, cols, SEABED, WALLC[1], name=dk["name"], mode="ground")
        for k in range(4):
            p = poly[k]
            box("Trim", ((p[0] * 0.92 + cx * 0.08), (p[1] * 0.92 + cy * 0.08), z + 0.9), (1.4, 1.4, 1.8), IRONC)
        return
    zt = z + 0.4
    polys, cols = tiles(poly, 1.6, lambda x, y: zt, lambda i, j, cm: WOODC[(i + (j // 6)) % len(WOODC)], rot=dk["heading"], origin=tuple(dk["start"]))
    top_solid("Floor", polys, cols, zt - 0.8, POSTC, name=dk["name"], mode="span")
    hx, hy = math.cos(dk["heading"]), math.sin(dk["heading"])
    nx, ny = -hy, hx
    st = dk["start"]
    d = 4.0
    while d < dk["len"] - 1:
        for sgn in (-1, 1):
            p = (st[0] + hx * d + nx * sgn * 5.6, st[1] + hy * d + ny * sgn * 5.6)
            box("Floor", (p[0], p[1], (SEABED + zt + 1.4) / 2), (1.2, 1.2, zt + 1.4 - SEABED), POSTC, dk["heading"], name=dk["name"] + " post", mode="span")
        d += 10.0


# -- plot markings -------------------------------------------------------------------------------------------------------
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcfgd"}


def digits(text, cx, cy, yaw, size, base_fn, col, name):
    """Seven-segment number lying on the ground, read from the plot's front."""
    c, s = math.cos(yaw), math.sin(yaw)
    W = lambda x, y: (cx + c * x - s * y, cy + s * x + c * y)  # noqa: E731
    h = size
    wd = h * 0.55
    th = max(0.8, h * 0.12)
    gap = wd * 0.45
    total = len(text) * wd + (len(text) - 1) * gap
    zb = max(base_fn(*W(x, y)) for x in (-total / 2, 0, total / 2) for y in (-h / 2, 0, h / 2))
    for k, ch in enumerate(text):
        x0 = -total / 2 + k * (wd + gap)
        vl = h / 2 - 0.4
        seg = {"a": (x0 + wd / 2, h / 2, wd, th), "g": (x0 + wd / 2, 0, wd, th), "d": (x0 + wd / 2, -h / 2, wd, th),
               "f": (x0, h / 4, th, vl), "b": (x0 + wd, h / 4, th, vl), "e": (x0, -h / 4, th, vl), "c": (x0 + wd, -h / 4, th, vl)}
        for key in SEG[ch]:
            x, y, sx, sy = seg[key]
            p = W(x, y)
            z = zb + (0.47 if key in "agd" else 0.54)
            box("Plots", (p[0], p[1], z - 0.45), (sx, sy, 0.9), col, yaw, name=name, mode="on")


def plot_marks(p):
    col = TIERC[p["tier"]]
    floor = p["floor"]
    lev = p.get("levelled") or p["id"] in (4, 10, 5, 6, 7)
    base_fn = (lambda x, y: floor) if lev else (lambda x, y: hz(x, y))
    name = f"Plot {p['id']} marks"
    cx, cy = p["centre"]
    yaw = p["yaw"]
    if p["id"] in (5, 7, 10):
        return
    if p.get("round"):
        r = p["round"]
        pts = [(cx + r * math.cos(2 * math.pi * k / 48), cy + r * math.sin(2 * math.pi * k / 48)) for k in range(48)]
        if p["id"] != 4:
            mark_line(pts, 1.4, 0.4, col, name, base=floor if lev else None, closed=True)
    else:
        c = [tuple(q) for q in p["corners"]]
        for k in range(4):
            a, b = c[k], c[(k + 1) % 4]
            ln = math.dist(a, b)
            tx, ty = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
            # bars stop short of the corners so they never overlap the corner crosses
            pa, pb = (a[0] + tx * 4.5, a[1] + ty * 4.5), (b[0] - tx * 4.5, b[1] - ty * 4.5)
            pts = resample([pa, pb], 6.0)
            inset = [(q[0] - ty * 0.0, q[1] + tx * 0.0) for q in pts]
            mark_line(inset, 1.4, 0.4, col, name + " outline", base=floor if lev else None)
        for k, q in enumerate(c):
            for j, (ux, uy) in enumerate(((math.cos(yaw), math.sin(yaw)), (-math.sin(yaw), math.cos(yaw)))):
                z = base_fn(*q) + (0.55 if j == 0 else 0.62)
                box("Plots", (q[0], q[1], z - 0.45), (7.0, 1.2, 0.9) if j == 0 else (1.2, 7.0, 0.9), col, yaw, name=name + " corner", mode="on")
        # door arrow outside the middle of the front edge
        fx, fy = p["front"]
        fm = ((c[0][0] + c[1][0]) / 2, (c[0][1] + c[1][1]) / 2)
        z = base_fn(*fm) + 0.5
        tip = (fm[0] + fx * 6.5, fm[1] + fy * 6.5)
        l_ = (fm[0] + fx * 1.2 - fy * 4.0, fm[1] + fy * 1.2 + fx * 4.0)
        r_ = (fm[0] + fx * 1.2 + fy * 4.0, fm[1] + fy * 1.2 - fx * 4.0)
        tri = [l_, tip, r_]
        zt = max(base_fn(*q) for q in tri) + 0.5
        verts = [(q[0], q[1], zt - 1.2) for q in tri] + [(q[0], q[1], zt) for q in tri]
        solid("Plots", verts, [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], [col] * 5, name + " arrow", None, "on")
    # centre cross and number
    for j, (ux, uy) in enumerate(((math.cos(yaw), math.sin(yaw)), (-math.sin(yaw), math.cos(yaw)))):
        z = base_fn(cx, cy) + (0.55 if j == 0 else 0.62)
        box("Plots", (cx, cy, z - 0.45), (8.0, 1.2, 0.9) if j == 0 else (1.2, 8.0, 0.9), col, yaw, name=name + " centre", mode="on")
    size = max(8.0, min(36.0, min(p["w"], p["d"]) * 0.22))
    fy_ = -min(p["d"], p["w"]) * 0.22 - size * 0.2
    c_, s_ = math.cos(yaw), math.sin(yaw)
    ncx, ncy = cx - s_ * (-fy_), cy + c_ * (-fy_)
    if p["id"] == 4:
        return
    digits(str(p["id"]), ncx, ncy, yaw, size, base_fn, col, name + " number")


def keepout(k):
    cx, cy, r = k["circle"]
    n = 160
    for j in range(0, n, 2):
        a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
        pts = [(cx + r * math.cos(a0 + (a1 - a0) * t / 3), cy + r * math.sin(a0 + (a1 - a0) * t / 3)) for t in range(4)]
        mark_line(pts, 0.8, 0.4, MARK["keep"], k["name"], base=k["z"])


def wall_clearance():
    """Dashed magenta line 11 studs in from the wall centre: keep buildings behind it."""
    for wl in LAY["walls"]:
        if wl["kind"] == "LAND":
            continue
        pts = [tuple(p) for p in wl["pts"]]
        off = []
        for p, n in zip(pts, wl["n_in"]):
            off.append((p[0] + n[0] * (wl["T"] / 2 + 6), p[1] + n[1] * (wl["T"] / 2 + 6)))
        dense = resample(off, 2.0)
        cum = [0.0]
        for i in range(1, len(dense)):
            cum.append(cum[-1] + math.dist(dense[i - 1], dense[i]))
        d = 2.0
        while d < cum[-1] - 6:
            seg = [q for q, c in zip(dense, cum) if d <= c <= d + 5.0]
            if len(seg) >= 2 and all(T.kind(*q) == 1 for q in seg):
                mark_line(seg, 0.8, 0.4, MARK["keep"], "wall clearance line")
            d += 10.0


def lamp(lp):
    x, y, z = lp
    box("Trim", (x, y, z + 0.2), (2.4, 2.4, 1.6), WALLD[0], name="lamp base", mode="on")
    box("Trim", (x, y, z + 1.3), (1.4, 1.4, 0.6), DARKC)


# -- checks ----------------------------------------------------------------------------------------------------------
def terrain_check():
    """Every recorded solid: its top faces must not have the terrain poking through, and grounded solids must reach the ground."""
    sinks, floats, worst_s, worst_f = [], [], 0.0, 0.0
    soft = 0
    for name, tops, bottom, mode in CHECK:
        for poly in tops:
            n = len(poly)
            pts = list(poly) + [tuple(sum(v[i] for v in poly) / n for i in range(3))]
            pts += [tuple((poly[i][k] + poly[(i + 1) % n][k]) / 2 for k in range(3)) for i in range(n)]
            for v in pts:
                g = T.h(v[0], v[1])
                if g <= SEABED:
                    continue
                d = g - v[2]
                if d > 1.0:
                    sinks.append((name, round(d, 2), (round(v[0], 1), round(v[1], 1))))
                elif d > 0.25:
                    soft += 1
                worst_s = max(worst_s, d)
        if mode == "ground" and bottom is not None:
            for poly in tops:
                for v in poly:
                    g = T.h(v[0], v[1])
                    if g < -2.0:
                        continue
                    d = bottom - g
                    if d > 1.0:
                        floats.append((name, round(d, 2), (round(v[0], 1), round(v[1], 1))))
                    worst_f = max(worst_f, d)
    print(f"TERRAIN CHECK: {len(CHECK)} solids; sinking >1 stud: {len(sinks)}; floating >1 stud: {len(floats)}; "
          f"small dips 0.25-1: {soft}; worst sink {worst_s:.2f}, worst float {worst_f:.2f}")
    by = {}
    for nm, d, p in sinks + floats:
        by.setdefault(nm, []).append((d, p))
    for nm, lst in sorted(by.items(), key=lambda kv: -max(d for d, _ in kv[1]))[:30]:
        print("   ", nm, len(lst), "worst", max(lst)[0], "at", max(lst)[1])
    return len(sinks) + len(floats)


def build():
    a = City("AsterFoundation", 1024)
    for s in LAY["streets"]:
        LABEL[0] = s["name"]
        street(s)
    for ar in LAY["areas"]:
        LABEL[0] = ar["name"]
        area(ar)
    for t in LAY["terraces"]:
        LABEL[0] = t["name"]
        terrace(t)
    for wk in LAY["walks"]:
        LABEL[0] = wk["name"]
        walk(wk)
    for wl in LAY["walls"]:
        LABEL[0] = wl["name"]
        wall(wl)
    for lk in LAY["links"]:
        LABEL[0] = lk["name"]
        link(lk)
    for t in LAY["towers"]:
        LABEL[0] = f"Tower {t['id']}"
        tower(t)
    for g in LAY["gates"]:
        LABEL[0] = g["name"]
        gate(g)
    bridge(LAY["bridge"])
    for dk in LAY["docks"]:
        LABEL[0] = dk["name"]
        dock(dk)
    for p in LAY["plots"]:
        LABEL[0] = f"Plot {p['id']}"
        plot_marks(p)
    for k in LAY["keepout"]:
        keepout(k)
    wall_clearance()
    for lp in LAY["lamps"]:
        lamp(lp)
    groups = BIN.groups()
    a.groups = lambda: tuple((g.name, g) for g in groups)
    return a


ASSETS = [build()]
if "--debug" in sys.argv:
    json.dump(DEBUG, open(ART + r"\out\foundation_debug.json", "w"))
BAD = terrain_check()
SOLIDS = publish(ASSETS, 3000)
