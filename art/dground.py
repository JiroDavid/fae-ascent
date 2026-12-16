"""Density pass job 6, set 'dground': the floor layer of the new quarters of the City of Aster, in WORLD coordinates
(one FBX, art/out/dground.fbx, insert at the origin). Reads art/plan/dground_layout.json (python3 art/plan/dground_prep.py).
  DG_<zone>_Stair_*     the three lower flights (treads, landing, foot pad)                       collide
  DG_<zone>_Wall_*      their low walls, copings and newel posts                                  collide
  DG_<zone>_Cobble_*  _Pave_*  _Flag_*  _Brick_*  _Kerb_*  _Court_*  _Dirt_*  _Soil_*             collide
                        lanes (cobble bumps, apron flags, drainage channel), squares (flagstones), herringbone tower aprons,
                        kerb stones, Lamplighters Court (two levels and steps), footpaths and stepping flags, garden soil
  DG_<zone>_Fountain_*  DG_<zone>_Well_*  two tiered heraldry fountains, the wall fountain, two wells    collide
  DG_<zone>_Lawn_Props_*  lawns; DG_*_Props_*  small decoration; DG_*_Glow_*  mana crystals; DG_*_Water_*  water   no collide
Paving sits 0.12 to 0.3 above the island surface and follows its slope; each layer is cut by the ones above it, so no two
surfaces ever share a plane."""
import math
import random
import time

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\dground_lib.py").read(), globals())

t_start = time.time()
B = Bins("DG")
rnd = random.Random(616)
MARGIN = {}
STATS = {}


def noise(i, j, s=1.0):
    v = math.sin(i * 12.9898 * s + j * 78.233 * s) * 43758.5453
    return v - math.floor(v)


def smooth(i, j, cell):
    a, b = i / cell, j / cell
    i0, j0 = math.floor(a), math.floor(b)
    u, v = a - i0, b - j0
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    n00, n10, n01, n11 = noise(i0, j0), noise(i0 + 1, j0), noise(i0, j0 + 1), noise(i0 + 1, j0 + 1)
    return (n00 * (1 - u) + n10 * u) * (1 - v) + (n01 * (1 - u) + n11 * u) * v


# -- draped grid regions ------------------------------------------------------------------------------------------------------
def clip_axis(poly, axis, val, greater):
    out = []
    n = len(poly)
    for k in range(n):
        cur, prev = poly[k], poly[k - 1]
        cin = cur[axis] >= val if greater else cur[axis] <= val
        pin = prev[axis] >= val if greater else prev[axis] <= val
        if cin != pin:
            t = (val - prev[axis]) / (cur[axis] - prev[axis])
            p = [prev[0] + (cur[0] - prev[0]) * t, prev[1] + (cur[1] - prev[1]) * t]
            p[axis] = val
            out.append(tuple(p))
        if cin:
            out.append(cur)
    return out


def area2(poly):
    return 0.5 * sum(poly[k - 1][0] * poly[k][1] - poly[k][0] * poly[k - 1][1] for k in range(len(poly)))


def key(x, y):
    return (round(x * 10000), round(y * 10000))


PALETTES = {
    "Lawn": LAWN + [shade(LAWN[1], 0.9), shade(LAWN[2], 1.05)],
    "Dirt": [TIMBER[2], shade(TIMBER[2], 1.08), TIMBER[0], shade(TIMBER[0], 1.1)],
    "Soil": [TIMBER_D[0], TIMBER_D[1], shade(TIMBER_D[0], 1.12)],
    "Cobble": STONE_D + [PAVE[3], STONE[3], shade(STONE_D[1], 0.92)],
    "Pave": [STONE_D[1], shade(STONE_D[1], 0.95)],
    "Channel": [shade(STONE_D[1], 0.86), shade(STONE_D[0], 0.84)],
}
DEPTH = {"Lawn": 0.7, "Dirt": 0.76, "Soil": 0.82, "Cobble": 0.88, "Apron": 0.94, "Channel": 1.0, "Mortar": 1.06, "FlagBed": 1.12}
GRID_BIN = {"Lawn": "Lawn_Props", "Dirt": "Dirt", "Soil": "Soil", "Cobble": "Cobble", "Apron": "Pave", "Channel": "Pave",
            "Mortar": "Pave", "FlagBed": "Pave"}
GRID_PAL = {"Lawn": "Lawn", "Dirt": "Dirt", "Soil": "Soil", "Cobble": "Cobble", "Apron": "Pave", "Channel": "Channel",
            "Mortar": "Pave", "FlagBed": "Pave"}


def split_bowties(verts, faces):
    """Where two fans of the surface touch at one point only, give each fan its own copy of that point, so the side walls
    built round the outline stay one clean closed surface."""
    inc = {}
    for fi, (f, _) in enumerate(faces):
        for v in f:
            inc.setdefault(v, []).append(fi)
    for v, fl in inc.items():
        if len(fl) < 2:
            continue
        left = set(fl)
        fans = []
        while left:
            stack = [left.pop()]
            fan = set(stack)
            while stack:
                cur = stack.pop()
                cf = faces[cur][0]
                for other in list(left):
                    of = faces[other][0]
                    if len(set(cf) & set(of)) >= 2:
                        left.discard(other)
                        fan.add(other)
                        stack.append(other)
            fans.append(fan)
        for fan in fans[1:]:
            nv = len(verts)
            verts.append(list(verts[v]))
            for fi in fan:
                f, c = faces[fi]
                faces[fi] = (tuple(nv if q == v else q for q in f), c)


def drape(region):
    kind, zone, off, pitch, bump = region["kind"], region["zone"], region["off"], region["pitch"], region["bump"]
    pal = PALETTES[GRID_PAL[kind]]
    verts, vmap, faces = [], {}, []        # verts: [x, y, lift]; faces: (indices, colour)

    def vid(x, y):
        k = key(x, y)
        if k not in vmap:
            vmap[k] = len(verts)
            verts.append([x, y, 0.0])
        return vmap[k]

    def colour(i, j):
        if kind == "Lawn":
            v = smooth(i, j, 4.0) * 0.7 + noise(i, j) * 0.3
            return pal[min(len(pal) - 1, int(v * len(pal)))]
        if kind == "Cobble":
            return pal[int(noise(i, j, 1.3) * len(pal))]
        return pal[int(smooth(i, j, 3.0) * len(pal)) % len(pal)]

    # cut cells: small triangles; their points on a grid line are shared with the whole cell next to them
    edge_pts = {}
    tl = region["tris"]
    for k in range(0, len(tl)):
        t = tl[k]
        tri = [(t[0], t[1]), (t[2], t[3]), (t[4], t[5])]
        if abs(area2(tri)) < 1e-9:
            continue
        cx, cy = sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3
        c = colour(math.floor(cx / pitch), math.floor(cy / pitch))
        ids = [vid(*p) for p in tri]
        if len(set(ids)) < 3:
            continue
        if area2(tri) < 0:
            ids.reverse()
        faces.append((tuple(ids), c))
        for x, y in tri:
            fx, fy = x / pitch, y / pitch
            onx, ony = abs(fx - round(fx)) < 1e-6, abs(fy - round(fy)) < 1e-6
            if onx and not ony:
                i, j = round(fx), math.floor(fy)
                for cell in ((i - 1, j), (i, j)):
                    edge_pts.setdefault(cell, {})[key(x, y)] = (x, y)
            elif ony and not onx:
                i, j = math.floor(fx), round(fy)
                for cell in ((i, j - 1), (i, j)):
                    edge_pts.setdefault(cell, {})[key(x, y)] = (x, y)
    fl = region["full"]
    for k in range(0, len(fl), 2):
        i, j = fl[k], fl[k + 1]
        c = colour(i, j)
        x0, y0, x1, y1 = i * pitch, j * pitch, (i + 1) * pitch, (j + 1) * pitch
        lift = bump * (0.55 + 0.45 * noise(i, j, 0.7)) if bump else 0.0
        if kind == "Lawn":
            lift = bump if noise(i, j, 2.1) > 0.7 else 0.0
        ring = dict(edge_pts.get((i, j), {}))
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            ring[key(x, y)] = (x, y)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        pts = sorted(ring.values(), key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
        if len(pts) == 4 and not lift and kind != "Lawn":
            ids = [vid(*p) for p in pts]
            faces.append(((ids[0], ids[1], ids[2]), c))
            faces.append(((ids[0], ids[2], ids[3]), c))
        else:
            centre = len(verts)
            verts.append([cx, cy, lift])
            ids = [vid(*p) for p in pts]
            for q in range(len(ids)):
                faces.append(((centre, ids[q], ids[(q + 1) % len(ids)]), c))
    if not faces:
        return
    split_bowties(verts, faces)
    # heights, margin check against the island surface, bottom and side walls
    nv = len(verts)
    top = []
    for x, y, lift in verts:
        top.append((x, y, h(x, y) + off + lift))
    worst = MARGIN.get(kind, (9.0, None))
    for f, _ in faces:
        cx = sum(top[v][0] for v in f) / 3
        cy = sum(top[v][1] for v in f) / 3
        cz = sum(top[v][2] for v in f) / 3
        if cz - h(cx, cy) < worst[0]:
            worst = (cz - h(cx, cy), (round(cx, 1), round(cy, 1)))
    MARGIN[kind] = worst
    depth = DEPTH[kind]
    edges = {}
    out_faces, cols = [], []
    for f, c in faces:
        out_faces.append(f)
        cols.append(c)
        for k in range(3):
            a, b = f[k], f[(k + 1) % 3]
            edges[(a, b)] = edges.get((a, b), 0) + 1
    bot = [(x, y, h(x, y) + off - depth) for x, y, _ in verts]
    allv = top + bot
    nbottom = len(out_faces)
    for f, c in faces:
        out_faces.append((f[2] + nv, f[1] + nv, f[0] + nv))
        cols.append(shade(c, 0.6))
    for (a, b), n in edges.items():
        if (b, a) not in edges:
            out_faces.append((a, a + nv, b + nv, b))
            cols.append(shade(pal[0], 0.85))
    # one closed solid: build it in a scratch bmesh, flatten the hidden bottom, then hand it to the zone's mesh
    tmp = bmesh.new()
    tv = [tmp.verts.new(v) for v in allv]
    tf, bottom, failed = [], [], 0
    for k, (f, c) in enumerate(zip(out_faces, cols)):
        try:
            nf = tmp.faces.new([tv[i] for i in f])
        except ValueError:
            failed += 1
            continue
        tf.append((nf, c))
        if nbottom <= k < nbottom + len(faces):
            bottom.append(nf)
    if failed:
        STATS["failed faces"] = STATS.get("failed faces", 0) + failed
    colmap = {f: c for f, c in tf}
    bottom_set = set(bottom)
    inner = {v for f in bottom for v in f.verts if all(lf in bottom_set for lf in v.link_faces)}
    bverts = {v for v in inner if all(e.other_vert(v) in inner for e in v.link_edges)}
    # only edges between two inner points: the bottom ring next to the walls stays in small triangles (no slivers)
    bedges = list({e for f in bottom for e in f.edges if all(lf in bottom_set for lf in e.link_faces) and all(v in inner for v in e.verts)})
    bverts = list(bverts)
    tmp.normal_update()
    if bedges:
        bmesh.ops.dissolve_limit(tmp, angle_limit=math.radians(2.5), use_dissolve_boundaries=False, verts=bverts, edges=bedges)
    loose = [v for v in tmp.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(tmp, geom=loose, context="VERTS")
    tmp.verts.index_update()
    vlist = [tuple(v.co) for v in tmp.verts]
    flist, clist = [], []
    for f in tmp.faces:
        flist.append(tuple(v.index for v in f.verts))
        c = colmap.get(f)
        if c is None:
            c = shade(pal[0], 0.5) if f.normal.z < -0.5 else shade(pal[0], 0.85)
        clist.append(c)
    tmp.free()
    del bottom_set
    tris = sum(len(f) - 2 for f in flist)
    st = STATS.setdefault(kind, [0, 0, 0, 0, 0])
    st[0] += len(faces)
    st[1] += sum(1 for e, n in edges.items() if (e[1], e[0]) not in edges) * 2
    st[2] += tris
    st[3] += sum(len(f) - 2 for f, c in zip(flist, clist) if c is not None and abs(c[0] - shade(pal[0], 0.5)[0]) < 1e-9 or False)
    g = B.get(zone, GRID_BIN[kind], tris)
    g.add(vlist, flist, None, clist)


# -- small closed paving pieces -------------------------------------------------------------------------------------------------
PIECE_BIN = {"Kerb": "Kerb", "Border": "Kerb", "WellKerb": "Kerb", "SquareKerb": "Kerb", "CourtKerb": "Court", "Flag": "Flag",
             "ApronFlag": "Flag", "StepFlag": "Flag", "CourtFlag": "Court", "Brick": "Brick", "CourtSlab": "Court", "CourtStep": "Court"}


def piece_colour(kind):
    if kind in ("Kerb", "WellKerb"):
        return rnd.choice(STONE + TRIM)
    if kind in ("Border", "SquareKerb", "CourtKerb"):
        return rnd.choice(TRIM + STONE[:2])
    if kind in ("Flag", "CourtFlag"):
        return shade(rnd.choice(PAVE), rnd.uniform(0.95, 1.04))
    if kind == "ApronFlag":
        return rnd.choice(STONE)
    if kind == "StepFlag":
        return rnd.choice(STONE_D + [PAVE[3]])
    if kind == "Brick":
        return shade(rnd.choice(TERRA), rnd.uniform(0.94, 1.04))
    if kind in ("CourtSlab", "CourtStep"):
        return rnd.choice(STONE)
    return STONE[0]


def piece(pc):
    ring = [tuple(p) for p in pc["ring"]]
    if area2(ring) < 0:
        ring.reverse()
    idx = {(round(x * 1000), round(y * 1000)): k for k, (x, y) in enumerate(ring)}
    n = len(ring)
    flat = pc["flat"]
    if flat:
        tz = [pc["top"]] * n
        bz = [pc["bot"]] * n
    else:
        tz = [h(x, y) + pc["top"] for x, y in ring]
        bz = [h(x, y) + pc["bot"] for x, y in ring]
    # the sides lean in a little (bottom ring scaled about the middle), so a stone never shares a plane with the upright
    # wall of the layer around it
    cx, cy = sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n
    R = max(math.hypot(x - cx, y - cy) for x, y in ring)
    k = 1.0 - 0.05 / max(R, 0.5)
    verts = [(x, y, z) for (x, y), z in zip(ring, tz)] + [(cx + (x - cx) * k, cy + (y - cy) * k, z) for (x, y), z in zip(ring, bz)]
    faces = []
    for t in pc["tris"]:
        ids = []
        for k in range(3):
            q = (round(t[2 * k] * 1000), round(t[2 * k + 1] * 1000))
            if q not in idx:
                return 0
            ids.append(idx[q])
        if area2([ring[i] for i in ids]) < 0:
            ids.reverse()
        faces.append(tuple(ids))
    if not faces:
        return 0
    c = piece_colour(pc["kind"])
    fc = [c] * len(faces)
    for f in list(faces):
        faces.append((f[2] + n, f[1] + n, f[0] + n))
        fc.append(shade(c, 0.6))
    side = shade(c, 0.9)
    for k in range(n):
        a, b = k, (k + 1) % n
        faces.append((a, a + n, b + n, b))
        fc.append(side)
    g = B.get(pc["zone"], PIECE_BIN[pc["kind"]], sum(len(f) - 2 for f in faces))
    g.add(verts, faces, None, fc)
    if not flat:
        worst = MARGIN.get("piece " + pc["kind"], (9.0, None))
        for f in faces[:len(pc["tris"])]:
            cx, cy = sum(verts[i][0] for i in f) / 3, sum(verts[i][1] for i in f) / 3
            m_ = sum(verts[i][2] for i in f) / 3 - h(cx, cy)
            if m_ < worst[0]:
                worst = (m_, (round(cx, 1), round(cy, 1)))
        MARGIN["piece " + pc["kind"]] = worst
    return 1


# -- the lower flights ----------------------------------------------------------------------------------------------------------
def P(a, d, s, t):
    n = (-d[1], d[0])
    return (a[0] + d[0] * s + n[0] * t, a[1] + d[1] * s + n[1] * t)


def stairs():
    S = LAYOUT["stairs"]
    for k, bx in enumerate(S["boxes"]):
        ring = [tuple(p) for p in bx["poly"]]
        if area2(ring) < 0:
            ring.reverse()
        topc = rnd.choice(STONE) if "pad" not in bx["name"] else PAVE[0]
        sidec = rnd.choice(STONE_D)
        prism_xy(B.get(bx["zone"], "Stair", 12), ring, bx["bot"], bx["top"], topc, [shade(sidec, 0.6), topc] + [sidec] * 4)
    for wi, w in enumerate(S["walls"]):
        a, d, (t0, t1) = w["a"], w["d"], w["band"]
        lowz = min(p[1] for p in w["prof"])
        wk = wi % 3
        prof = [(p[0], p[1] - 0.12 if p[1] <= lowz + 1e-6 else p[1] - 0.03 * wk) for p in w["prof"]]
        if area2(prof) < 0:
            prof.reverse()
        m = len(prof)
        verts = [(*P(a, d, s, t0), z) for s, z in prof] + [(*P(a, d, s, t1), z) for s, z in prof]
        faces = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)]
        c = rnd.choice(STONE)
        B.get(w["zone"], "Wall", 4 * m).add(verts, faces, c)
        # a coping along the sloped and flat tops, a little wider than the wall
        tops = sorted([(p[0], p[1] + 0.06 * wk) for p in prof if p[1] > min(q[1] for q in prof) + 0.5])
        s0, s1 = tops[0][0] + 0.08, tops[-1][0] + 0.1
        pts = [(s0, None)] + [(s, z) for s, z in tops if s0 < s < s1] + [(s1, None)]

        def ztop(s):
            for (sa, za), (sb, zb) in zip(tops, tops[1:]):
                if sa - 1e-6 <= s <= sb + 1e-6:
                    return za + (zb - za) * (s - sa) / ((sb - sa) or 1)
            return tops[-1][1]
        line = [(s, ztop(s)) for s, _ in pts]
        cp = [(s, z + 0.28) for s, z in line] + [(s, z - 0.16) for s, z in reversed(line)]
        if area2(cp) < 0:
            cp.reverse()
        m2 = len(cp)
        verts = [(*P(a, d, s, t0 - 0.13 - 0.015 * wk), z) for s, z in cp] + [(*P(a, d, s, t1 + 0.13 + 0.015 * wk), z) for s, z in cp]
        faces = [tuple(range(m2)), tuple(range(2 * m2 - 1, m2 - 1, -1))] + [(i, (i + 1) % m2, (i + 1) % m2 + m2, i + m2) for i in range(m2)]
        B.get(w["zone"], "Wall", 4 * m2).add(verts, faces, rnd.choice(TRIM))
    for p in S["posts"]:
        x, y = p["c"]
        g = B.get(p["zone"], "Wall", 40)
        box(g, (x, y, (p["bot"] - 0.2 + p["top"]) / 2), (p["size"], p["size"], p["top"] - p["bot"] + 0.2), STONE_D[0])
        box(g, (x, y, p["top"] + 0.1), (p["size"] + 0.36, p["size"] + 0.36, 0.42), TRIM[0])
        revolve(g, [(0, p["top"] + 0.3), (0.42, p["top"] + 0.3), (0.42, p["top"] + 0.55), (0.25, p["top"] + 0.7), (0, p["top"] + 0.7)], GOLD, 8, x, y)
        crystal(B.get(p["zone"], "Wall_Glow", 12), (x, y, p["top"] + 1.15), 0.26, 1.3, CRYSTAL, rnd.uniform(0, 1))


# -- fountains and wells ----------------------------------------------------------------------------------------------------------
def ground_span(x, y, r):
    zs = [h(x + math.cos(a) * rr, y + math.sin(a) * rr) for rr in (0.0, r * 0.5, r) for a in [k * PI / 6 for k in range(12)]]
    return min(zs), max(zs)


def shield(g, x, y, z, out, colour, trim):
    """A small heraldic shield with crossed swords, standing on a wall face that looks along out."""
    ox, oy = out
    sx, sy = -oy, ox
    outline = [(-0.55, 0.6), (0.55, 0.6), (0.55, -0.05), (0.0, -0.75), (-0.55, -0.05)]
    m = len(outline)
    verts = [(x + sx * u + ox * dd, y + sy * u + oy * dd, z + w) for dd in (-0.08, 0.18) for u, w in outline]
    faces = [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)]
    g.add(verts, faces, colour)
    for sgn in (-1, 1):
        a = (x + sx * 0.42 * sgn + ox * 0.24, y + sy * 0.42 * sgn + oy * 0.24, z - 0.5)
        b = (x - sx * 0.42 * sgn + ox * 0.24, y - sy * 0.42 * sgn + oy * 0.24, z + 0.5)
        beam(g, a, b, 0.09, 0.07 + 0.02 * (sgn > 0), trim, (ox, oy, 0))
    box(g, (x + ox * 0.27, y + oy * 0.27, z + 0.02), (0.16, 0.16, 0.16), trim, math.atan2(oy, ox) + PI / 4)


def heraldry_fountain(f, zone, base_z=None):
    x, y = f["at"]
    lo, hi = ground_span(x, y, 6.6)
    s = (base_z + 0.35) if base_z is not None else hi + 0.45
    bot = (base_z - 0.6) if base_z is not None else lo - 0.8
    S = B.get(zone, "Fountain", 2600)
    Wt = B.get(zone, "Fountain_Water", 900)
    Gl = B.get(zone, "Fountain_Glow", 40)
    Pr = B.get(zone, "Fountain_Props", 600)
    ph = PI / 8
    revolve(S, [(0, bot), (6.7, bot), (6.7, s), (6.45, s + 0.12), (0, s + 0.12)], STONE_D[0], 8, x, y, phase=ph)
    revolve(S, [(0, s), (6.0, s), (6.0, s + 1.75), (6.25, s + 1.85), (6.25, s + 2.15), (5.1, s + 2.15), (5.0, s + 2.0), (5.0, s + 0.55), (0, s + 0.55)],
            STONE[0], 8, x, y, phase=ph, cols=[STONE[3], STONE[0], TRIM[0], TRIM[0], TRIM[1], TRIM[1], STONE[1], STONE_D[1]])
    revolve(Wt, [(0, s + 0.5), (5.03, s + 0.5), (5.03, s + 1.55), (0, s + 1.55)], WATER, 8, x, y, phase=ph)
    revolve(S, [(0, s + 0.4), (1.7, s + 0.4), (1.7, s + 1.0), (1.35, s + 1.3), (1.05, s + 2.2), (1.15, s + 3.1), (1.35, s + 3.5), (1.65, s + 3.85), (0, s + 3.85)],
            STONE[2], 12, x, y)
    revolve(S, [(0, s + 3.7), (1.2, s + 3.7), (2.6, s + 4.1), (3.6, s + 4.6), (3.8, s + 4.9), (3.8, s + 5.25), (3.4, s + 5.3), (3.3, s + 4.95), (0, s + 4.8)],
            TRIM[0], 16, x, y)
    revolve(Wt, [(0, s + 4.75), (3.33, s + 4.75), (3.33, s + 5.12), (0, s + 5.12)], WATER, 16, x, y)
    revolve(S, [(0, s + 5.0), (0.8, s + 5.0), (0.62, s + 5.6), (0.5, s + 6.7), (0.78, s + 7.15), (0, s + 7.15)], STONE[2], 10, x, y)
    revolve(S, [(0, s + 7.0), (0.7, s + 7.0), (1.5, s + 7.35), (2.0, s + 7.7), (2.0, s + 7.95), (1.76, s + 8.0), (1.7, s + 7.75), (0, s + 7.6)],
            TRIM[1], 12, x, y)
    revolve(Wt, [(0, s + 7.55), (1.73, s + 7.55), (1.73, s + 7.86), (0, s + 7.86)], WATER, 12, x, y)
    crystal(Gl, (x, y, s + 8.25), 0.48, 2.3, CRYSTAL, 0.3)
    box(Pr, (x, y, s + 10.2), (0.12, 0.12, 1.6), GOLD)
    star(Pr, (x, y, s + 11.25), 0.95, 0.4, 0.2, GOLD, 5, rnd.uniform(0, PI))
    star(Pr, (x, y, s + 11.25), 0.95, 0.4, 0.2, GOLD, 5, rnd.uniform(0, PI) + PI / 2 + 0.3)
    for k in range(6):
        a = 2 * PI * k / 6 + 0.2
        c, sn = math.cos(a), math.sin(a)
        pts = [(x + c * (2.05 + 1.0 * u), y + sn * (2.05 + 1.0 * u), s + 7.9 + 0.15 * u - 2.95 * u * u) for u in (q / 6 for q in range(7))]
        sweep(Wt, pts, 0.32, 0.22, WATER, 5)
    for k in range(8):
        a = 2 * PI * k / 8
        c, sn = math.cos(a), math.sin(a)
        pts = [(x + c * (3.85 + 1.0 * u), y + sn * (3.85 + 1.0 * u), s + 5.1 + 0.2 * u - 3.75 * u * u) for u in (q / 7 for q in range(8))]
        sweep(Wt, pts, 0.45, 0.25, WATER, 5)
    ap = 6.0 * math.cos(PI / 8)
    for k in range(0, 8, 2):
        a = k * PI / 4
        shield(Pr, x + math.cos(a) * (ap + 0.02), y + math.sin(a) * (ap + 0.02), s + 1.0, (math.cos(a), math.sin(a)), NAVY, GOLD)
    return s


def well(f, zone, big):
    x, y = f["at"]
    R = 2.7 if big else 2.1
    lo, hi = ground_span(x, y, R + 0.4)
    s = hi + 0.3
    S = B.get(zone, "Well", 1500)
    Wt = B.get(zone, "Well_Water", 60)
    Pr = B.get(zone, "Well_Props", 900)
    ri = R - 0.75
    revolve(S, [(0, lo - 0.8), (R, lo - 0.8), (R, s + 2.3), (R + 0.25, s + 2.45), (R + 0.25, s + 2.8), (ri, s + 2.8), (ri, s + 0.2), (0, s + 0.2)],
            STONE[1], 12, x, y, cols=[STONE[3], STONE[1], TRIM[0], TRIM[0], TRIM[1], STONE_D[0], STONE_D[1]])
    for k, zz in enumerate((0.55, 1.35, 2.0)):
        revolve(S, [(R - 0.05, s + zz), (R + 0.07, s + zz), (R + 0.07, s + zz + 0.32), (R - 0.05, s + zz + 0.32)], STONE_D[k % 3], 12, x, y,
                phase=0.13 * k, closed=True)
    revolve(Wt, [(0, s + 0.15), (ri + 0.02, s + 0.15), (ri + 0.02, s + 0.6), (0, s + 0.6)], TEAL_D[0], 12, x, y)
    yaw = rnd.uniform(0, PI)
    ax, ay = math.cos(yaw), math.sin(yaw)
    bx_, by_ = -ay, ax
    if big:
        for sg in (-1, 1):
            px, py = x + ax * sg * (R - 0.35), y + ay * sg * (R - 0.35)
            box(S, (px, py, s + 4.45), (0.55, 0.55, 3.4), TIMBER[0], yaw)
        box(S, (x, y, s + 6.25), (2 * R + 0.4, 0.42, 0.5), TIMBER_D[0], yaw)
        for sg in (-1, 1):
            rot = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(sg * 0.62, 3, "X")
            box(S, (x + bx_ * sg * 1.05, y + by_ * sg * 1.05, s + 6.95), (2 * R + 1.4 + 0.12 * (sg > 0), 2.55, 0.22), TERRA[1 + (sg > 0)], rot=rot)
        box(S, (x, y, s + 7.75), (2 * R + 1.5, 0.3, 0.3), TERRA[3], yaw)
        box(Pr, (x, y, s + 5.2), (2 * R - 0.4, 0.22, 0.22), TIMBER_D[1], yaw)
        crank_x, crank_y = x + ax * (R + 0.15), y + ay * (R + 0.15)
        box(Pr, (crank_x, crank_y, s + 5.2), (0.2, 0.2, 0.2), IRON, yaw)
        box(Pr, (crank_x + ax * 0.2, crank_y + ay * 0.2, s + 4.75), (0.14, 0.14, 0.95), IRON, yaw)
        box(Pr, (crank_x + ax * 0.2 + bx_ * 0.28, crank_y + ay * 0.2 + by_ * 0.28, s + 4.24), (0.12, 0.6, 0.12), IRON, yaw)
        box(Pr, (x, y, s + 4.3), (0.06, 0.06, 1.8), TIMBER[2], yaw)
        revolve(Pr, [(0, s + 2.85), (0.42, s + 2.85), (0.5, s + 3.45), (0.38, s + 3.45), (0.33, s + 3.0), (0, s + 3.0)], TIMBER[1], 8, x, y)
        a = math.atan2(by_, bx_)
        shield(Pr, x + bx_ * (R + 0.27), y + by_ * (R + 0.27), s + 2.0, (bx_, by_), NAVY, GOLD)
    else:
        pts = [(x + ax * (R - 0.3) * math.cos(PI * k / 10), y + ay * (R - 0.3) * math.cos(PI * k / 10), s + 2.7 + 2.6 * math.sin(PI * k / 10)) for k in range(11)]
        sweep(S, pts, 0.22, 0.22, IRON, 6)
        revolve(Pr, [(0, s + 4.9), (0.35, s + 4.9), (0.35, s + 5.15), (0, s + 5.15)], IRON, 8, x, y)
        box(Pr, (x, y, s + 4.0), (0.06, 0.06, 1.8), TIMBER[2], yaw)
        revolve(Pr, [(0, s + 2.95), (0.38, s + 2.95), (0.45, s + 3.5), (0.34, s + 3.5), (0.3, s + 3.1), (0, s + 3.1)], TIMBER[1], 8, x, y)
        shield(Pr, x + bx_ * (R + 0.27), y + by_ * (R + 0.27), s + 1.5, (bx_, by_), NAVY, GOLD)


def wall_fountain(f, zone):
    x, y = f["at"]
    ux, uy = f["out"]
    vx, vy = -uy, ux
    g = f["z"]
    yaw = math.atan2(uy, ux)

    def L(u, v, z=0.0):
        return (x + ux * u + vx * v, y + uy * u + vy * v, z)
    S = B.get(zone, "Fountain", 1600)
    Wt = B.get(zone, "Fountain_Water", 300)
    Pr = B.get(zone, "Fountain_Props", 600)
    box(S, L(-0.15, 0, g + 4.3), (1.3, 7.6, 10.6), STONE[2], yaw)
    box(S, L(0.42, 0, g + 4.3), (0.34, 4.4, 4.9), STONE_D[1], yaw)
    for sg in (-1, 1):
        box(S, L(0.85, sg * 3.0, g + 4.25), (1.1, 1.15, 6.3), TRIM[0], yaw)
        box(S, L(0.9, sg * 3.0, g + 7.55), (1.35, 1.45, 0.5), TRIM[1], yaw)
    n = 9
    for k in range(n):
        a = PI * (k + 0.5) / n
        rot = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(-(a - PI / 2), 3, "X")
        box(S, L(0.85, -math.cos(a) * 2.95, g + 7.8 + math.sin(a) * 2.95), (1.05 + 0.08 * (k % 2), 1.05, 1.0 + 0.04 * (k % 2)), TRIM[k % 2], rot=rot)
    star(Pr, L(0.85, 0, g + 11.2), 0.9, 0.38, 0.22, GOLD, 5, yaw)
    revolve(S, [(0, g - 0.8), (2.6, g - 0.8), (2.6, g + 1.2), (2.82, g + 1.3), (2.82, g + 1.6), (2.12, g + 1.6), (2.02, g + 1.42), (2.02, g + 0.45), (0, g + 0.45)],
            STONE[0], 12, *L(0.75, 0)[:2], cols=[STONE[1], STONE[0], TRIM[0], TRIM[0], TRIM[1], TRIM[1], STONE[1], STONE_D[1]])
    revolve(Wt, [(0, g + 0.4), (2.04, g + 0.4), (2.04, g + 1.3), (0, g + 1.3)], WATER, 12, *L(0.75, 0)[:2])
    # the lion's head spout
    box(Pr, L(0.95, 0, g + 4.6), (0.9, 1.25, 1.3), GOLD, yaw)
    blob(Pr, L(0.85, 0, g + 4.75), 0.95, shade(GOLD, 0.85), 1.0, 1)
    box(Pr, L(1.55, 0, g + 4.3), (0.6, 0.62, 0.5), GOLD, yaw)
    for sg in (-1, 1):
        box(Pr, L(1.38, sg * 0.32, g + 4.88), (0.2, 0.2, 0.2), IRON, yaw)
    pts = [L(1.85 + 0.75 * u, 0, g + 4.2 + 0.1 * u - 2.85 * u * u) for u in (q / 7 for q in range(8))]
    sweep(Wt, pts, 0.36, 0.26, WATER, 6)
    for sg in (-1, 1):
        for k in range(4):
            box(Pr, L(2.85, sg * (0.35 + 0.42 * k), g + 0.95), (0.1, 0.1, 1.0), IRON, yaw)


# -- build ---------------------------------------------------------------------------------------------------------------------
stairs()
print("stairs", round(time.time() - t_start, 1), "s")
for k, region in enumerate(LAYOUT["grid"]):
    drape(region)
print("grid regions", len(LAYOUT["grid"]), round(time.time() - t_start, 1), "s")
made = sum(piece(pc) for pc in LAYOUT["pieces"])
print("pieces", made, "of", len(LAYOUT["pieces"]), round(time.time() - t_start, 1), "s")
COURT = LAYOUT["court"]
FOUNTAIN_TOPS = {}
for f in LAYOUT["furniture"]:
    if f["kind"] == "mini fountain":
        base = None
        if f.get("surf") == "court":
            base = COURT["zU"] if f["at"][0] < COURT["x"] else COURT["zL"]
        FOUNTAIN_TOPS[f["square"]] = heraldry_fountain(f, f["zone"], base)
    elif f["kind"] == "well":
        well(f, f["zone"], f.get("square") == "Weavers Square")
    elif f["kind"] == "wall fountain":
        wall_fountain(f, f["zone"])

ASSETS = []
SOLIDS = None
objs, total = B.publish()
for k in sorted(MARGIN):
    print(f"MARGIN {k}: lowest point of the surface stands {MARGIN[k][0]:.3f} above the island (at {MARGIN[k][1]})")
per, perk = {}, {}
for o in objs:
    kk = "_".join(o.name.split("_")[2:-1])
    perk[kk] = perk.get(kk, 0) + len(o.data.loop_triangles)
    z = o.name.split("_")[1]
    per[z] = per.get(z, 0) + len(o.data.loop_triangles)
print("per kind", perk)
print("grid stats top, side, total", {k: (v[:3] if isinstance(v, list) else v) for k, v in STATS.items()})
print(f"DGROUND {len(objs)} meshes, {total} triangles, per zone {per}, {round(time.time() - t_start, 1)} s")
