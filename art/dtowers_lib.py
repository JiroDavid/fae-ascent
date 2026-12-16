"""Shared kit for dtowers.py (the eight slim towers T1 to T8 of the density pass). Built on craft_lib / craft_props /
housesb_lib (exec'd first), so A is the current tower and M its frame. Local frame: origin at the tower centre on the
top of its raised base (the tower's floor), the door towards local -Y. Angles are local, measured from +X; the door is
at -90 degrees. Pieces of revolution come from sweep(): a closed (r, z) outline swept round the tower axis."""
import json

TOWERS = {t["id"]: t for t in json.load(open(ART + r"\plan\density_plots.json"))["towers"]}
SEG = math.radians(7.5)
DOOR = -PI / 2
CHECKS = []


def tower(tid, seed, door_deg):
    """Start a tower; door_deg is the world (Blender) direction the door looks, in degrees from +X."""
    global A, M
    t = TOWERS[tid]
    M = frame(t["centre"][0], t["centre"][1], t["floor"], math.radians(door_deg) + PI / 2)
    A = Bldg(tid)
    A.plot, A.t = tid, t
    A.door_deg = door_deg
    BUILT.append(A)
    rng.seed(seed)
    return t


def G(kind):
    return A.R[kind]


def P(r, a, z=0.0):
    return (r * math.cos(a), r * math.sin(a), z)


def wallf(a, r, z=0.0):
    """A wall frame on the round shaft at angle a and radius r: local X along the wall, -Y outward, Z up."""
    return M @ frame(r * math.cos(a), r * math.sin(a), z, a + PI / 2)


# -- geometry ------------------------------------------------------------------------------------------------------------
def sweep(g, loop, a0, a1, colour, step=SEG, m=None):
    """Sweep a closed (r, z) outline round the local Z axis from angle a0 to a1 (a full turn gives a ring or a solid of
    revolution). Points with r = 0 become poles, so cones, discs and pie slices stay closed."""
    full = a1 - a0 >= 2 * PI - 1e-6
    k = max(3 if full else 1, math.ceil((a1 - a0) / step - 1e-6))
    n = k if full else k + 1
    L = len(loop)
    verts, idx, poles = [], {}, {}
    for i in range(n):
        a = a0 + (a1 - a0) * i / k
        c, s = math.cos(a), math.sin(a)
        for p, (r, z) in enumerate(loop):
            if r < 1e-4:
                if p not in poles:
                    poles[p] = len(verts)
                    verts.append((0.0, 0.0, z))
                idx[i, p] = poles[p]
            else:
                idx[i, p] = len(verts)
                verts.append((r * c, r * s, z))
    faces = []

    def face(q):
        out = []
        for v in q:
            if v not in out:
                out.append(v)
        if len(out) >= 3:
            faces.append(tuple(out))
    for i in range(n if full else n - 1):
        j = (i + 1) % n
        for p in range(L):
            q = (p + 1) % L
            face((idx[i, p], idx[i, q], idx[j, q], idx[j, p]))
    if not full:
        face(tuple(idx[0, p] for p in range(L)))
        face(tuple(idx[n - 1, p] for p in reversed(range(L))))
    A.add(g, m or M, verts, faces, colour)


def rect_rz(r0, r1, z0, z1):
    return [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]


def ring(g, r0, r1, z0, z1, colour, a0=0.0, a1=2 * PI, step=SEG):
    sweep(g, rect_rz(r0, r1, z0, z1), a0, a1, colour, step)


def subtract(spans, c0, c1):
    out = []
    for s0, s1 in spans:
        if c1 <= s0 or c0 >= s1:
            out.append((s0, s1))
            continue
        if c0 > s0:
            out.append((s0, c0))
        if c1 < s1:
            out.append((c1, s1))
    return out


def near(a, ref):
    return a + 2 * PI * round((ref - a) / (2 * PI))


def cut_ring(spans_from, cuts):
    """Free angular spans of a full turn once the (c0, c1) cuts are taken out. Returns [(a0, a1)]."""
    if not cuts:
        return None
    base = cuts[0][1]
    spans = [(base, base + 2 * PI)]
    for c0, c1 in cuts:
        c0 = near(c0, base + PI)
        c1 = c0 + (c1 - c0 if c1 > c0 else c1 - c0 + 2 * PI)
        for shift in (-2 * PI, 0.0, 2 * PI):
            spans = subtract(spans, c0 + shift, c1 + shift)
    return [s for s in spans if s[1] - s[0] > 0.004]


def hole_half(h, za, zb):
    """Half width of an opening (a, hw, z0, spring, arch) inside the band za..zb (its widest point there), or None."""
    a, hw, z0, zs, arch = h
    top = zs + (hw if arch else 0.0)
    if z0 >= zb - 1e-6 or top <= za + 1e-6:
        return None
    if arch and za >= zs - 1e-6:
        d = za - zs
        return math.sqrt(max(0.0, hw * hw - d * d))
    return hw


def cwall(g, r0, r1, z0, z1, holes, colour, step=math.radians(12), jitter=0.06, lift=0.0):
    """A round wall r0..r1 from z0 to z1 with openings (a, hw, z0, spring, arch) cut right through (clear width 2 hw at
    the inner face, arch heads stepped in narrow strips). Built as angular strips, each split only where it meets an
    opening, so a wall with many openings stays light."""
    if not holes:
        ring(g, r0, r1, z0, z1, colour if not isinstance(colour, list) else colour[0], step=step)
        return
    cuts = set()
    for a, hw, hz0, hzs, arch in holes:
        xs = [hw] + ([hw * math.cos(PI / 2 * k / 5) for k in range(1, 5)] if arch else [])
        for x in xs:
            da = math.asin(min(0.99, x / r0))
            cuts.add(a - da)
            cuts.add(a + da)
    base = min(cuts)
    pts = sorted({base + (c - base) % (2 * PI) for c in cuts})
    pts.append(base + 2 * PI)
    for si, (b0, b1) in enumerate(zip(pts, pts[1:])):
        if b1 - b0 < 1e-4:
            continue
        m = (b0 + b1) / 2
        blocked = []
        for a, hw, hz0, hzs, arch in holes:
            ac = near(a, m)
            if abs(m - ac) >= math.asin(min(0.99, hw / r0)):
                continue
            e0, e1 = b0 - ac, b1 - ac
            near_edge = 0.0 if e0 <= 0.0 <= e1 else min(abs(e0), abs(e1))
            x = r0 * math.sin(near_edge)
            top = hzs + (math.sqrt(max(0.0, hw * hw - x * x)) if arch else 0.0)
            blocked.append((hz0, top))
        free = [(z0, z1)]
        for q0, q1 in blocked:
            free = subtract(free, q0, q1)
        j = jitter * (si % 2) + lift
        for f0, f1 in free:
            f0 += (j if f0 > z0 + 1e-6 else -j)
            f1 += (-j if f1 < z1 - 1e-6 else j)
            if f1 - f0 > 0.02:
                ring(g, r0, r1, f0, f1, colour if not isinstance(colour, list) else colour[si % len(colour)], b0, b1, step)


def rect_minus(a0, a1, q0, q1, cuts):
    """The (angle, z) rectangle a0..a1 x q0..q1 less the cut rectangles (c0, c1, s0, s1), as non-overlapping pieces
    (pieces of equal span stacked on each other are merged)."""
    zs = sorted({q0, q1} | {v for c0, c1, s0, s1 in cuts for v in (s0, s1) if q0 + 1e-6 < v < q1 - 1e-6})
    out = []
    for za, zb in zip(zs, zs[1:]):
        spans = [(a0, a1)]
        for c0, c1, s0, s1 in cuts:
            if s0 < zb - 1e-6 and s1 > za + 1e-6:
                spans = subtract(spans, c0, c1)
        for u0, u1 in spans:
            for k, (v0, v1, w0, w1) in enumerate(out):
                if abs(v0 - u0) < 1e-6 and abs(v1 - u1) < 1e-6 and abs(w1 - za) < 1e-6:
                    out[k] = (v0, v1, w0, zb)
                    break
            else:
                out.append((u0, u1, za, zb))
    return out


def ashlar(r, z0, z1, skips=(), colours=None, big=3.6, courses=(1.8, 2.0, 2.2, 2.5), th=0.7, out_max=0.22, g=None,
           a_from=None, a_to=None):
    """Coursed curved ashlar on a round core of radius r (blocks r-0.3 .. r+th): skips are (a, half width, z0, z1)
    regions left open for dressed openings; the block courses fill above and below each skip."""
    g = g or G("Stone_Walls")
    colours = colours or LIME
    z, row = z0, 0
    gap = 0.14
    while z < z1 - 0.2:
        h = min(rng.choice(courses), z1 - z)
        if z1 - z - h < 1.0:
            h = z1 - z
        q0, q1 = z, z + h
        if a_from is None:
            n = max(6, round(2 * PI * r / big))
            ws = [rng.uniform(0.7, 1.3) for _ in range(n)]
            tot = sum(ws)
            a = rng.uniform(0, 2 * PI)
            blocks = []
            for wv in ws:
                da = 2 * PI * wv / tot
                blocks.append((a, a + da))
                a += da
        else:
            n = max(1, round((a_to - a_from) * r / big))
            blocks = [(a_from + (a_to - a_from) * k / n, a_from + (a_to - a_from) * (k + 1) / n) for k in range(n)]
        for b0, b1 in blocks:
            mid = (b0 + b1) / 2
            loc = []
            for sa, hw, s0, s1 in skips:
                if s0 < q1 - 0.01 and s1 > q0 + 0.01:
                    c = near(sa, mid)
                    loc.append((c - hw / r, c + hw / r, s0, s1))
            pieces = rect_minus(b0, b1, q0, q1, loc)
            for p0, p1, z_0, z_1 in pieces:
                if (p1 - p0) * r < 0.45 or z_1 - z_0 < 0.3:
                    continue
                out = rng.uniform(0.0, out_max)
                e = gap / 2 / r
                sweep(g, rect_rz(r - 0.3, r + th + out, z_0 + gap / 2, z_1 - gap / 2), p0 + e, p1 - e, rng.choice(colours), math.radians(12.5))
        z += h
        row += 1


# -- base, plinth, bands, corbels -------------------------------------------------------------------------------------------
def base_steps(t, R, door_gap=None):
    """The raised round base: rings of coursed steps from the low ground up to the tower floor (z = 0), out to the
    plan's base radius, footings down below the lowest ground. door_gap: (a, half width) kept for a door threshold."""
    g = G("Stone_Base")
    BR = t["base_radius"]
    bh = t["floor"] - t["ground_min"]
    zb = t["ground_min"] - t["floor"] - 1.6
    n = max(2, math.ceil(bh / 1.25 - 1e-6))
    rise = bh / n
    tread = (BR - R) / n
    CHECKS.append(f"{A.name} base: {n} steps of rise {rise:.2f} tread {tread:.2f}, base radius {BR}, footing {zb:.2f}")
    for k in range(n):
        top = -k * rise
        ro = R + (k + 1) * tread
        ri = R - 1.2 - 0.11 * k
        ring(g, ri, ro - 0.12, zb - 0.13 * k, top - 0.12, CORE_C)
        cnt = max(8, round(2 * PI * ro / 3.4))
        off = rng.uniform(0, 2 * PI)
        for j in range(cnt):
            a0 = off + 2 * PI * j / cnt + 0.05 / ro
            a1 = off + 2 * PI * (j + 1) / cnt - 0.05 / ro
            sweep(g, rect_rz(ro - tread - 0.25 - 0.07 * (j % 2), ro, top - 0.6 - 0.05 * (j % 3), top - 0.02 * (j % 2)), a0, a1,
                  rng.choice(LIME + LIMED), math.radians(8))


def plinth(R, rc, holes=(), z1=2.2, colour=None):
    """A chamfered plinth course round the shaft foot, open where the door is."""
    g = G("Stone_Base")
    loop = [(rc - 0.2, -0.35), (R + 0.5, -0.35), (R + 0.5, z1 - 1.0), (R + 0.05, z1), (rc - 0.2, z1)]
    cuts = [(a - (hw + 0.9) / R, a + (hw + 0.9) / R) for a, hw in holes]
    spans = cut_ring(None, cuts)
    for s0, s1 in (spans or [(0.0, 2 * PI)]):
        sweep(g, loop, s0, s1, colour or LIMED[1], SEG)
    return z1


def band(R, z, h=0.8, out=0.45, colour=None, holes=(), g=None):
    """A string course (moulded ring) round the shaft at z."""
    g = g or G("Stone_Walls")
    loop = [(R - 0.5, z - h / 2), (R + out * 0.6, z - h / 2), (R + out, z - h / 2 + h * 0.35), (R + out, z + h / 2), (R - 0.5, z + h / 2)]
    cuts = [(a - hw / R, a + hw / R) for a, hw in holes]
    spans = cut_ring(None, cuts)
    for s0, s1 in (spans or [(0.0, 2 * PI)]):
        sweep(g, loop, s0, s1, colour or TRIM[0], math.radians(10))


def corbels(R, z_top, n, out=2.2, depth=3.0, colours=None, a0=0.0, skip=(), g=None, bevel=0.0):
    """A ring of stepped stone corbels under a balcony or parapet (three blocks stepping out, top at z_top)."""
    g = g or G("Stone_Walls")
    for k in range(n):
        a = a0 + 2 * PI * k / n
        if any(abs(near(a, s) - s) < w for s, w in skip):
            continue
        f = wallf(a, R)
        for j in range(3):
            o = out * (j + 1) / 3
            A.box(g, f, (0, -o / 2 + 0.5, z_top - depth + (j + 0.5) * depth / 3 + 0.02 * j), (1.3 - 0.1 * j, o + 1.0, depth / 3 - 0.06),
                  rng.choice(colours or (TRIM + LIMED[:1])), bevel)


# -- openings ------------------------------------------------------------------------------------------------------------------
def arch_ring(f, hw, spring, rad=1.3, colours=None, y0=-0.9, y1=1.2, g=None, key=GOLD, bevel=0.1):
    g = g or G("Stone_Walls")
    rr = hw + rad / 2
    nv = max(7, round(PI * rr / 1.1))
    nv += 1 - nv % 2
    for i in range(nv):
        t0, t1 = PI * i / nv, PI * (i + 1) / nv
        tm = (t0 + t1) / 2
        A.box(g, f, (math.cos(tm) * rr, (y0 + y1) / 2 - 0.08 * (i % 2), spring + math.sin(tm) * rr), (2 * rr * math.sin(PI / nv / 2) - 0.1, y1 - y0 + 0.16 * (i % 2), rad),
              rng.choice(colours or (TRIM + LIME[:2])), bevel, Matrix.Rotation(PI / 2 - tm, 3, "Y"))
    if key:
        A.box(A.props, f, (0, y0 - 0.15, spring + rr + 0.2), (0.6, 0.3, 0.7), key)


def jambs(f, hw, z0, z1, rad=1.2, colours=None, y0=-0.85, y1=1.4, g=None, bevel=0.1):
    g = g or G("Stone_Walls")
    nj = max(1, round((z1 - z0) / 1.6))
    hj = (z1 - z0) / nj
    for s in (-1, 1):
        for k in range(nj):
            wd = rad * (1.15 if (k + (s > 0)) % 2 == 0 else 0.9)
            A.box(g, f, (s * (hw + wd / 2 - 0.05), (y0 + y1) / 2, z0 + (k + 0.5) * hj), (wd, y1 - y0, hj - 0.1), rng.choice(colours or (TRIM + LIME[:2])), bevel)


def door_arch(a, R, hw, spring, zb=0.0, closed=False, inner_y=1.4):
    """An arched doorway in the shaft at angle a (outer face radius R): dressed jambs and voussoirs; closed doors get a
    stone-coloured panelled leaf that does not open."""
    f = wallf(a, R)
    jambs(f, hw, zb, spring, 1.25, y1=inner_y)
    arch_ring(f, hw, spring, 1.4, y1=inner_y - 0.2)
    if closed:
        n = 12
        pts = [(-hw - 0.1, zb), (hw + 0.1, zb)] + [(hw * math.cos(PI * i / n), spring + hw * math.sin(PI * i / n)) for i in range(n + 1)]
        extrude(G("Body_Frame"), f, pts, "y", -0.05, 0.6, LIMED[1])
        for x in (-hw * 0.5, 0.0, hw * 0.5):
            top = spring + math.sqrt(max(0.0, hw * hw - x * x)) - 0.5
            A.box(G("Body_Frame"), f, (x, -0.12, (zb + 0.5 + top) / 2), (0.3, 0.16, top - zb - 0.7), LIMED[0])
        for z in (zb + 1.6, spring - 0.4):
            A.box(A.props, f, (0, -0.2, z), (hw * 1.9, 0.12, 0.4), IRON)
        A.box(A.props, f, (hw * 0.45, -0.3, zb + (spring - zb) * 0.55), (0.6, 0.25, 0.6), GOLD)
        A.box(G("Stone_Base"), f, (0, -0.9, zb + 0.12), (2 * hw + 1.4, 1.6, 0.36), TRIM[1], 0.06)
    return f


def slit(a, R, z, w=1.1, h=3.6, hollow=False, pointed=False, cross=False):
    """A slit window: dressed frame stones, a lit pane (_Glow). Returns the ashlar skip and, for hollow shafts, the
    hole cut through the wall."""
    f = wallf(a, R)
    g = G("Stone_Walls")
    yp = 0.95 if hollow else 0.62
    A.box(A.glow, f, (0, yp, z + h / 2), (w + 0.1, 0.12, h + 0.1), GLOW)
    if cross:
        A.box(A.glow, f, (0, yp, z + h * 0.62), (w * 2.8, 0.12, w * 0.9), GLOW)
        for s in (-1, 1):
            A.box(g, f, (s * (w * 1.4 + 0.35), 0.1, z + h * 0.62), (0.7, 1.4, w * 0.9 + 1.2), TRIM[1], 0.08)
            A.box(g, f, (s * (w * 0.95 + 0.25), 0.1, z + h * 0.62 + (w * 0.45 + 0.3)), (w * 0.9 + 0.1, 1.38, 0.6), TRIM[0], 0.08)
            A.box(g, f, (s * (w * 0.95 + 0.25), 0.1, z + h * 0.62 - (w * 0.45 + 0.3)), (w * 0.9 + 0.1, 1.36, 0.6), TRIM[0], 0.08)
    zc = z + h * 0.62
    for s in (-1, 1):
        if cross:
            lo, hi = zc - w * 0.45 - 0.6, zc + w * 0.45 + 0.6
            A.box(g, f, (s * (w / 2 + 0.35), 0.1, (z - 0.2 + lo) / 2), (0.7, 1.5, lo - z + 0.2), rng.choice(TRIM), 0.08)
            A.box(g, f, (s * (w / 2 + 0.35), 0.1, (hi + z + h + 0.2) / 2), (0.7, 1.5, z + h + 0.2 - hi), rng.choice(TRIM), 0.08)
        else:
            A.box(g, f, (s * (w / 2 + 0.35), 0.1, z + h / 2), (0.7, 1.5, h + 0.4), rng.choice(TRIM), 0.08)
    A.box(g, f, (0, 0.0, z - 0.3), (w + 2.0, 1.75, 0.6), TRIM[1], 0.08)
    if pointed:
        for s in (-1, 1):
            A.box(g, f, (s * w * 0.3, 0.1, z + h + 0.45), (w * 0.9, 1.45, 0.8), TRIM[0], 0.06, Matrix.Rotation(s * 0.55, 3, "Y"))
        A.box(A.glow, f, (0, yp, z + h + 0.2), (w * 0.5, 0.12, 0.5), GLOW, 0.0, Matrix.Rotation(PI / 4, 3, "Y"))
    else:
        A.box(g, f, (0, 0.05, z + h + 0.3), (w + 1.6, 1.6, 0.6), TRIM[0], 0.08)
    hw = (w * 1.4 + 0.75) if cross else (w / 2 + 0.75)
    skip = (a, hw + 0.1, z - 0.65, z + h + (1.0 if pointed else 0.65))
    hole = (a, w / 2, z + 0.07, z + h - 0.07, False)
    return skip, hole


def arch_window(a, R, z, w=3.0, h=5.0, shutters=None, hollow=False, glass=True, sill=True):
    """An arched window: glow pane under a voussoir arch, jambs, sill, optional shutters (CITY_TEAL)."""
    f = wallf(a, R)
    hw = w / 2
    spring = z + h - hw
    if glass:
        n = 10
        pts = [(-hw, z), (hw, z)] + [(hw * math.cos(PI * i / n), spring + hw * math.sin(PI * i / n)) for i in range(n + 1)]
        yp = 0.95 if hollow else 0.62
        extrude(A.glow, f, pts, "y", yp, yp + 0.12, GLOW)
        A.box(G("Body_Frame"), f, (0, yp - 0.1, (z + spring) / 2), (0.22, 0.16, spring - z), OAK)
        A.box(G("Body_Frame"), f, (0, yp - 0.12, z + (spring - z) * 0.55), (w, 0.16, 0.22), OAK)
    jambs(f, hw, z, spring, 0.95, y0=-0.6, y1=1.3, bevel=0.0)
    arch_ring(f, hw, spring, 1.0, y0=-0.65, y1=1.15, key=None, bevel=0.0)
    if sill:
        A.box(G("Stone_Walls"), f, (0, -0.1, z - 0.3), (w + 2.4, 2.1, 0.6), TRIM[1], 0.08)
    if shutters:
        for s in (-1, 1):
            cx = s * (hw + 1.0 + 0.95)
            A.box(G("Body_Frame"), f, (cx, -0.9, z + (h - 0.6) / 2), (1.8, 0.3, h - 0.6), shutters)
            for dz in (0.25, 0.75):
                A.box(A.props, f, (cx, -1.1, z + (h - 0.6) * dz), (1.9, 0.12, 0.35), IRON)
    skip = (a, hw + 1.1, z - 0.65, spring + hw + 1.1)
    hole = (a, hw, z + 0.07, spring, True)
    return skip, hole


def rose(a, R, zc, rad=2.2):
    """A round rose window with a glowing mana-crystal heart."""
    f = wallf(a, R)
    g = G("Stone_Walls")
    w = f @ Matrix.Rotation(PI / 2, 4, "X")
    extrude(A.glow, f, circle(0, zc, rad, 16), "y", 0.55, 0.67, GLOW)
    nv = 12
    for i in range(nv):
        t = 2 * PI * (i + 0.5) / nv
        A.box(g, f, (math.cos(t) * (rad + 0.55), -0.05 + 0.06 * (i % 2), zc + math.sin(t) * (rad + 0.55)), (1.05, 1.5, 2 * (rad + 0.55) * math.sin(PI / nv) - 0.1),
              rng.choice(TRIM), 0.08, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    for k in range(4):
        A.box(G("Body_Frame"), f, (0, 0.45, zc), (2 * rad, 0.16, 0.22), TRIM[0], 0.0, Matrix.Rotation(k * PI / 4, 3, "Y"))
    crystal(A.glow, f, 0, 0.2, zc, 0.55, 0.9, MANA)
    return (a, rad + 1.2, zc - rad - 1.2, zc + rad + 1.2)


# -- motifs ----------------------------------------------------------------------------------------------------------------------
def sword_plaque(a, R, z, w=4.4, h=3.4, shield_colour=NAVY):
    """A carved stone plaque with two crossed swords behind a small shield (the crossed-sword relief over a door)."""
    f = wallf(a, R)
    A.box(G("Stone_Walls"), f, (0, -0.25, z), (w, 1.1, h), TRIM[0], 0.1)
    A.box(G("Stone_Walls"), f, (0, -0.35, z + h / 2 + 0.2), (w + 0.6, 1.3, 0.45), TRIM[1], 0.08)
    for s in (-1, 1):
        sword(f @ frame(0, -0.95 - 0.12 * (s + 1), z + 1.55) @ Matrix.Rotation(s * 0.62, 4, "Y"), 0, 0, 0, 2.6, LEATHER[0])
    if shield_colour:
        shield(f, 0, -1.25, z - 0.2, 1.6, shield_colour, "heater", -1)
    return (a, w / 2 + 0.3, z - h / 2 - 0.1, z + h / 2 + 0.5), None


def hanging_lantern(a, R, z, reach=3.0, s=0.9):
    """A mana-crystal lantern cage on an iron bracket out of the shaft (teal glow)."""
    f = wallf(a, R)
    p = A.props
    A.box(p, f, (0, -0.3, z + 0.4), (0.8, 0.8, 2.2), IRON)
    A.beam(f, (0, -0.4, z + 1.3), (0, -reach, z + 1.3), 0.3, 0.3, IRON, (1, 0, 0), p)
    A.beam(f, (0, -0.4, z - 0.4), (0, -reach + 0.6, z + 1.2), 0.22, 0.22, IRON, (1, 0, 0), p)
    mana_lantern(f, 0, -reach, z + 1.15, s, hang=True)


def sword_finial(z, s=1.0, g=None):
    """A gilded sword standing point up on an orb: the tower's sword finial."""
    p = g or A.props
    A.props.blob(M @ Vector((0, 0, z + 0.6 * s)), 0.8 * s, GOLD)
    A.box(p, M, (0, 0, z + 1.7 * s), (0.45 * s, 0.45 * s, 1.6 * s), LEATHER[0])
    A.box(p, M, (0, 0, z + 2.65 * s), (2.6 * s, 0.4 * s, 0.4 * s), GOLD, 0.0)
    A.box(p, M, (0, 0, z + 2.65 * s), (0.4 * s, 1.4 * s, 0.4 * s), GOLD, 0.0)
    A.box(p, M, (0, 0, z + 4.6 * s), (0.8 * s, 0.22 * s, 3.6 * s), BLADE)
    A.add(p, M, [(-0.4 * s, -0.11 * s, z + 6.4 * s), (0.4 * s, -0.11 * s, z + 6.4 * s), (0, -0.11 * s, z + 7.6 * s),
                 (-0.4 * s, 0.11 * s, z + 6.4 * s), (0.4 * s, 0.11 * s, z + 6.4 * s), (0, 0.11 * s, z + 7.6 * s)],
          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], BLADE)
    A.box(p, M, (0, 0, z + 4.4 * s), (0.2 * s, 0.3 * s, 2.8 * s), GOLD)
    return z + 7.6 * s


def star_finial(z, s=1.0):
    """A gold ball, a spike and an eight-point star (two crossed star plates)."""
    p = A.props
    A.box(p, M, (0, 0, z + 0.9 * s), (0.4 * s, 0.4 * s, 1.8 * s), IRON)
    A.props.blob(M @ Vector((0, 0, z + 1.9 * s)), 0.6 * s, GOLD)
    for k in range(2):
        m = M @ Matrix.Rotation(k * PI / 2 + PI / 4, 4, "Z")
        extrude(p, m, star(0, z + 3.4 * s, 1.35 * s, 0.5 * s, 8), "y", -0.12 * s - 0.03 * k, 0.12 * s + 0.03 * k, GOLD)
    A.box(p, M, (0, 0, z + 4.9 * s), (0.18 * s, 0.18 * s, 0.9 * s), GOLD)
    return z + 5.3 * s


def crystal_crown(z, s=1.0, prongs=6):
    """A gold crown of prongs holding a big glowing mana crystal (_Glow)."""
    g = A.props
    ring(g, 0.9 * s, 1.35 * s, z, z + 0.6 * s, GOLD, step=math.radians(30))
    for k in range(prongs):
        a = 2 * PI * k / prongs
        A.beam(M, P(1.15 * s, a, z + 0.4 * s), P(1.0 * s, a, z + 2.4 * s), 0.25 * s, 0.25 * s, GOLD, (math.cos(a), math.sin(a), 0), g)
        A.props.blob(M @ Vector(P(1.0 * s, a, z + 2.55 * s)), 0.2 * s, GOLD)
    crystal(A.glow, M, 0, 0, z + 2.3 * s, 0.85 * s, 1.9 * s, MANA)
    return z + 4.2 * s


def orb_spike(z, s=1.0):
    p = A.props
    ring(p, 0.0, 0.7 * s, z, z + 0.5 * s, GOLD, step=math.radians(30))
    A.props.blob(M @ Vector((0, 0, z + 1.4 * s)), 0.85 * s, GOLD)
    sweep(p, [(0.0, z + 2.0 * s), (0.3 * s, z + 2.1 * s), (0.0, z + 4.2 * s)], 0, 2 * PI, GOLD, math.radians(45))
    return z + 4.2 * s


def spear_pennant(z, colour, s=1.0):
    p = A.props
    A.box(p, M, (0, 0, z + 2.2 * s), (0.3 * s, 0.3 * s, 4.4 * s), IRON)
    A.props.blob(M @ Vector((0, 0, z + 0.5 * s)), 0.55 * s, GOLD)
    sweep(p, [(0.0, z + 4.3 * s), (0.4 * s, z + 4.5 * s), (0.0, z + 5.8 * s)], 0, 2 * PI, BLADE, math.radians(60))
    g = A.cloth("Pennant")
    extrude(g, M, [(0.2, z + 4.0 * s), (3.6 * s, z + 3.5 * s), (2.6 * s, z + 3.0 * s), (3.6 * s, z + 2.5 * s), (0.2, z + 2.2 * s)], "y", -0.07, 0.07, colour)
    return z + 5.8 * s


# -- roofs -------------------------------------------------------------------------------------------------------------------------
def polyline_at(prof):
    """Arc-length lookup on an (r, z) polyline: returns (total length, at(s) -> (r, z, nr, nz))."""
    segs, tot = [], 0.0
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        L = math.hypot(r1 - r0, z1 - z0)
        segs.append((tot, L, r0, z0, r1, z1))
        tot += L

    def at(s):
        s = max(0.0, min(tot, s))
        for s0, L, r0, z0, r1, z1 in segs:
            if s <= s0 + L or (s0, L) == segs[-1][:2]:
                t = (s - s0) / L if L else 0.0
                dr, dz = (r1 - r0) / L, (z1 - z0) / L
                return r0 + (r1 - r0) * t, z0 + (z1 - z0) * t, dz, -dr
        return prof[-1][0], prof[-1][1], 0.0, 1.0
    return tot, at


def tiled_roof(prof, colours=None, sides=None, ribs=8, rib_colour=None, tile_w=2.2, course=1.75, core=None, soffit=None, stop_r=1.1, a0=0.0):
    """A tiled roof of revolution on an (r, z) profile from the eave to the tip (r falling to 0): a solid core (soffit
    under the eave), staggered fish-scale tile courses (_Roof), and ribs. sides = 8 makes a faceted octagonal spire."""
    g = A.roof
    colours = colours or TEAL
    step = 2 * PI / sides if sides else SEG
    tot, at = polyline_at(prof)
    inner = []
    for i, (r, z) in enumerate(prof):
        rr = r - 0.2 if 0 < i < len(prof) - 1 else r
        inner.append((max(0.0, rr), z))
    loop = [(0.0, prof[0][1] - 0.55), (prof[0][0] - 0.1, prof[0][1] - 0.55)] + inner
    if loop[-1][0] > 1e-4:
        loop.append((0.0, prof[-1][1]))
    sweep(g, loop, a0, a0 + 2 * PI, core or TEALD[0], step)
    sweep(g, rect_rz(prof[0][0] - 0.6, prof[0][0] + 0.3, prof[0][1] - 0.95, prof[0][1] - 0.4), a0, a0 + 2 * PI, soffit or TIMBER, step)
    s, i = 0.0, 0
    while s < tot - 0.6:
        r0, z0, n0r, n0z = at(s)
        r1, z1, n1r, n1z = at(min(tot, s + course + 0.5))
        if (r0 + r1) / 2 < stop_r:
            break
        lift = 0.04 * (i % 2)
        loop = [(r0 + n0r * (0.02 + lift), z0 + n0z * (0.02 + lift)), (r0 + n0r * 0.46, z0 + n0z * 0.46),
                (r1 + n1r * 0.24, z1 + n1z * 0.24), (r1 + n1r * (0.02 + lift), z1 + n1z * (0.02 + lift))]
        rm = (r0 + r1) / 2
        if sides:
            for k in range(sides):
                b0, b1 = a0 + step * k, a0 + step * (k + 1)
                sweep(g, loop, b0 + 0.04 / rm, b1 - 0.04 / rm, rng.choice(colours), step)
        else:
            npc = max(6, round(2 * PI * rm / tile_w))
            da = 2 * PI / npc
            off = a0 + (da / 2 if i % 2 else 0.0)
            for k in range(npc):
                b0 = off + da * k
                sweep(g, loop, b0 + 0.05 / rm, b0 + da - 0.05 / rm, rng.choice(colours), math.radians(16))
        s += course
        i += 1
    if ribs:
        for k in range(ribs):
            a = a0 + 2 * PI * k / ribs
            ca, sa = math.cos(a), math.sin(a)
            pts = [at(min(tot, tot * j / 10)) for j in range(11)]
            for j, ((ra, za, nra, nza), (rb, zb, nrb, nzb)) in enumerate(zip(pts, pts[1:])):
                if ra < 0.6:
                    break
                pa = (ca * (ra + nra * 0.55), sa * (ra + nra * 0.55), za + nza * 0.55)
                pb = (ca * (rb + nrb * 0.55), sa * (rb + nrb * 0.55), zb + nzb * 0.55)
                A.beam(M, pa, pb, 0.5 + 0.12 * (j % 2), 0.5 + 0.08 * (j % 2), rib_colour or TEALD[1], (ca * nra, sa * nra, nza), g)
    return at


def cone_prof(R, z0, rise, flare=0.18, n=12, bulge=0.0):
    """A cone whose eave kicks out flatter (flare), bulge > 0 swells the middle (a helm), < 0 hollows it."""
    out = []
    for i in range(n + 1):
        t = i / n
        r = R * (1 - t) * (1 + bulge * math.sin(PI * t))
        z = z0 + rise * (t - flare * (t - t * t))
        out.append((r, z))
    out[-1] = (0.0, z0 + rise)
    return out


def bell_prof(R, z0, rise):
    pts = [(1.0, 0.0), (0.97, 0.05), (0.92, 0.12), (0.88, 0.22), (0.84, 0.34), (0.76, 0.48), (0.62, 0.62), (0.44, 0.74), (0.27, 0.84), (0.13, 0.92), (0.0, 1.0)]
    return [(R * a, z0 + rise * b) for a, b in pts]


# -- balconies ---------------------------------------------------------------------------------------------------------------------
def deck_ring(R, w, z, th=0.6, plank=1.5, colours=None, g=None):
    """A timber deck ring of radial planks from just inside the shaft face out to R + w, top at z."""
    g = g or G("Body_Frame")
    ro = R + w
    n = max(16, round(2 * PI * (R + w / 2) / plank))
    off = rng.uniform(0, 1)
    ring(g, R - 0.6, ro - 0.25, z - th - 0.5, z - 0.12, OAK, step=SEG)
    for k in range(n):
        a0 = 2 * PI * (k + off) / n + 0.05 / ro
        a1 = 2 * PI * (k + 1 + off) / n - 0.05 / ro
        sweep(g, rect_rz(R - 0.3, ro, z - th, z - 0.015 * (k % 3)), a0, a1, rng.choice(colours or (LIGHTWOOD, OAK2, TIMBER)), math.radians(12))


def rail_ring(Rr, z, h=3.4, posts=2.3, colour=None, skip=(), g=None, mid=True, top_w=0.5):
    """A round railing (collides): posts, a top rail and a mid rail at radius Rr."""
    g = g or G("Body_Frame")
    n = max(12, round(2 * PI * Rr / posts))
    for k in range(n):
        a = 2 * PI * k / n
        A.box(g, M, P(Rr, a, z + h / 2 - 0.1), (0.38, 0.38, h - 0.2), colour or OAK, 0.0, Matrix.Rotation(a, 3, "Z"))
    ring(g, Rr - top_w / 2, Rr + top_w / 2, z + h - 0.25, z + h + 0.15, colour or OAK2)
    if mid:
        ring(g, Rr - 0.15, Rr + 0.15, z + h * 0.45, z + h * 0.45 + 0.3, colour or OAK2)


def timber_balcony(R, w, z, brackets=12, roofed=False):
    deck_ring(R, w, z)
    ro = R + w
    rail_ring(ro - 0.4, z, 3.4)
    for k in range(brackets):
        a = 2 * PI * (k + 0.5) / brackets
        ca, sa = math.cos(a), math.sin(a)
        A.beam(M, P(R - 0.2, a, z - 4.2), P(ro - 0.9, a, z - 0.6), 0.6, 0.6, OAK, (-sa, ca, 0), G("Body_Frame"))
        A.box(G("Body_Frame"), M, P(R + 0.3, a, z - 4.0), (1.2, 0.9, 1.0), OAK2, 0.0, Matrix.Rotation(a, 3, "Z"))


def stone_balcony(R, w, z, kind="balus", n_corbels=14):
    """A stone ring slab on corbels with a balustrade ('balus'), an iron railing ('iron') or a crenellated
    machicolated parapet ('machi')."""
    ro = R + w
    g = G("Stone_Walls")
    ring(g, R - 0.6, ro, z - 1.0, z - 0.05, TRIM[1])
    cnt = max(16, round(2 * PI * (R + w / 2) / 3.0))
    off = rng.uniform(0, 1)
    for k in range(cnt):
        a0 = 2 * PI * (k + off) / cnt + 0.04 / ro
        a1 = 2 * PI * (k + 1 + off) / cnt - 0.04 / ro
        sweep(G("Body_Frame"), rect_rz(R - 0.2, ro - 0.05 * (k % 2), z - 0.3, z), a0, a1, rng.choice(LIME + TRIM), math.radians(10))
    sweep(g, [(ro - 0.3, z - 1.3), (ro + 0.25, z - 1.3), (ro + 0.25, z - 0.5), (ro + 0.15, z + 0.1), (ro - 0.3, z + 0.1)], 0, 2 * PI, TRIM[0])
    corbels(R, z - 1.0, n_corbels, w - 0.4, 3.2 if kind != "machi" else 4.2)
    if kind == "balus":
        rr = ro - 0.75
        ring(G("Body_Frame"), rr - 0.7, rr + 0.7, z + 3.1, z + 3.7, TRIM[0])
        ring(G("Body_Frame"), rr - 0.55, rr + 0.55, z + 0.05, z + 0.55, TRIM[1])
        nb = max(24, round(2 * PI * rr / 1.35))
        for k in range(nb):
            a = 2 * PI * k / nb
            c = P(rr, a, 0)
            sweep(G("Body_Frame"), [(0.0, z + 0.5), (0.32, z + 0.5), (0.45, z + 1.3), (0.22, z + 2.3), (0.36, z + 2.8), (0.26, z + 3.15), (0.0, z + 3.15)], 0, 2 * PI,
                  rng.choice(TRIM), PI / 2, M @ Matrix.Translation(c) @ Matrix.Rotation(a + PI / 4, 4, "Z"))
        for k in range(8):
            a = 2 * PI * (k + 0.5) / 8
            A.box(G("Body_Frame"), M, P(rr, a, z + 1.9), (1.4, 1.4, 3.6), TRIM[1], 0.08, Matrix.Rotation(a, 3, "Z"))
    elif kind == "iron":
        rail_ring(ro - 0.5, z, 3.5, 2.6, IRON, top_w=0.35)
        nb = max(24, round(2 * PI * (ro - 0.5) / 0.9))
        for k in range(nb):
            a = 2 * PI * (k + 0.5) / nb
            A.box(A.props, M, P(ro - 0.5, a, z + 1.7), (0.14, 0.14, 2.9), IRON, 0.0, Matrix.Rotation(a, 3, "Z"))
            if k % 3 == 0:
                A.props.blob(M @ Vector(P(ro - 0.5, a, z + 2.5)), 0.28, GOLD)
    elif kind == "machi":
        rr = ro - 0.55
        ring(g, rr - 0.55, rr + 0.55, z - 0.1, z + 1.8, LIME[0])
        nm = max(12, round(2 * PI * rr / 4.2))
        for k in range(nm):
            a0 = 2 * PI * k / nm + 0.06
            a1 = 2 * PI * (k + 0.55) / nm
            sweep(g, rect_rz(rr - 0.6 + 0.04 * (k % 2), rr + 0.62, z + 1.7, z + 3.6 - 0.05 * (k % 2)), a0, a1, rng.choice(LIME), math.radians(8))
        sweep(g, rect_rz(rr - 0.7, rr + 0.7, z + 1.55, z + 1.95), 0, 2 * PI, TRIM[0])


# -- spiral stair tower interior ------------------------------------------------------------------------------------------------------
def plan_steps(z_top, a_start, rise_max=1.2, step_deg=34.5, landing_every=10, landing_deg=69.0, soffit=1.3):
    n = math.ceil(z_top / rise_max - 1e-6)
    rise = z_top / n
    da = math.radians(step_deg)
    steps, a = [], a_start
    for k in range(n):
        w = math.radians(landing_deg) if landing_every and (k + 1) % landing_every == 0 and k < n - 1 else da
        top = (k + 1) * rise - (0.07 if k == n - 1 else 0.0)
        steps.append((a, a + w, top, 0.0 if top - soffit < 5.8 else top - soffit))
        a += w
    return steps, rise


def door_clash(steps, r_wall, door_a=DOOR, door_top=8.5, door_hw=2.5):
    """How far (studs) the stair soffit dips into the doorway's headroom (0 = clear)."""
    worst = 0.0
    half = (door_hw + 0.6) / r_wall
    for a0, a1, top, bot in steps:
        for shift in (0.0, 2 * PI, 4 * PI, 6 * PI):
            c = door_a + shift
            if a1 > c - half and a0 < c + half:
                worst = max(worst, door_top + 0.4 - bot if bot > 0 else 99.0)
    return worst


def spiral(z_top, r_newel, r_wall, door_a=DOOR, **kw):
    """A spiral stair from the floor (z = 0) to z_top hugging the wall, climbing anticlockwise, with a wide landing every
    eight steps; its start angle is the first one that keeps the doorway's headroom clear. Returns (steps, rise)."""
    g = G("Body_Interior")
    best = None
    for d in range(30, 200, 2):
        steps, rise = plan_steps(z_top, door_a + math.radians(d), **kw)
        c = door_clash(steps, r_wall, door_a)
        if c <= 0:
            best = (steps, rise)
            break
        if best is None or c < best[2]:
            best = (steps, rise, c)
    steps, rise = best[0], best[1]
    walk = (r_newel + r_wall) / 2
    da = steps[0][1] - steps[0][0]
    CHECKS.append(f"{A.name} stair: {len(steps)} steps, rise {rise:.3f} (max 1.25), tread {walk * da:.2f} on the walk line (min 2.8), clear width "
                  f"{r_wall - r_newel:.2f} (min 5), {(steps[-1][1] - steps[0][0]) / 2 / PI:.2f} turns, doorway clash {door_clash(steps, r_wall, door_a):.2f}")
    for k, (a0, a1, top, bot) in enumerate(steps):
        col = (LIME[k % len(LIME)] if k % 2 else TRIM[0])
        sweep(g, rect_rz(r_newel - 0.2 - 0.03 * (k % 2), r_wall + 0.12 + 0.03 * (k % 2), bot - (0.5 + 0.07 * (k % 2) if bot == 0.0 else 0.0), top), a0, a1 + 0.004, col, math.radians(7))
        sweep(g, rect_rz(r_newel + 0.3, r_wall - 0.2, top - 0.42, top - 0.12), a0 - 0.012, a0 + 0.03, LIMED[0], math.radians(10))
    return steps, rise


def stair_height(steps, a):
    """Top of the stair at unwrapped angle a (or None before the first step)."""
    for a0, a1, top, bot in steps:
        if a0 - 1e-6 <= a <= a1 + 1e-6:
            return top
    return None


def headroom_holes(steps, z_floor, clear=6.6, th=0.8):
    """The angular range (unwrapped) of the top floor that must stay open over the last turn of the stair."""
    lo = None
    for a0, a1, top, bot in steps:
        if (z_floor - th) - top < clear:
            lo = a0 if lo is None else min(lo, a0)
    return lo, steps[-1][1]


def wallin(a, r, z=0.0):
    """A wall frame on the inside face of the shaft: local -Y into the room."""
    return M @ frame(r * math.cos(a), r * math.sin(a), z, a - PI / 2)


def shaft(R, z0, z1, ops, hollow_to=None, r_in=None, colours=None, big=3.6, line_to=None, line_from=0.0):
    """The round shaft: a mortar core (solid, or a hollow wall up to hollow_to with every opening cut through and a
    light stone lining inside), wrapped in coursed curved ashlar that leaves each opening's dressing room."""
    rc = R - 0.72
    skips = [o[0] for o in ops if o[0]]
    holes = [o[1] for o in ops if o[1]]
    if hollow_to:
        cwall(G("Stone_Walls"), r_in + 0.32, rc, z0, hollow_to, holes, CORE_C)
        ring(G("Stone_Walls"), 0.0, rc, hollow_to - 0.25, z1 - 0.2, CORE_C)
        cwall(G("Body_Interior"), r_in, r_in + 0.42, line_from, line_to or hollow_to, holes, [TRIM[1], LIME[0], TRIM[0], LIME[2]], lift=0.13)
    else:
        ring(G("Stone_Walls"), 0.0, rc, z0, z1 - 0.2, CORE_C)
    ashlar(rc, z0 + 0.02, z1, skips, colours, big)


def lucarne(a, r, z, w=2.6, h=3.4, roof=None):
    """A small gabled dormer window on a spire (no collision: part of the roof)."""
    f = M @ frame(r * math.cos(a), r * math.sin(a), z, a + PI / 2)
    g = A.roof
    A.box(g, f, (0, 1.0, h / 2), (w + 0.9, 3.6, h), TRIM[0])
    A.box(A.glow, f, (0, -0.86, h * 0.45), (w - 0.7, 0.12, h - 1.3), GLOW)
    for s in (-1, 1):
        A.box(g, f, (s * (w / 2 - 0.1), -0.95, h * 0.45), (0.4, 0.3, h - 0.9), OAK)
    extrude(g, f, [(-w / 2 - 0.85, h - 0.2), (w / 2 + 0.85, h - 0.2), (0, h + 1.9)], "y", -1.25, 2.8, roof or TEALD[0])
    A.props.blob(f @ Vector((0, -1.2, h + 1.95)), 0.3, GOLD)


def walk_check(R, steps, Zr, r_new, r_in, door_a=DOOR):
    """Ray-cast the built collidable meshes (_Stone_*, _Body_*): walk in through the door from the base edge, then up the
    stair's walk line to the top room. Reports the largest rise between samples and the smallest headroom."""
    from mathutils.bvhtree import BVHTree
    trees = [BVHTree.FromBMesh(g.bm) for name, g in A.groups() if ("_Stone" in name or "_Body" in name) and g.bm.faces]

    def down(p, z_from):
        best = None
        found = []
        for dx, dy in ((0, 0), (0.25, 0), (-0.25, 0), (0, 0.25), (0, -0.25)):
            o = M @ Vector((p[0] + dx, p[1] + dy, z_from))
            best = None
            for t in trees:
                hit = t.ray_cast(o, Vector((0, 0, -1)), 40.0)
                if hit[0] is not None and (best is None or hit[0].z > best):
                    best = hit[0].z
            if best is not None:
                found.append(best)
        if len(found) < 3:
            return None
        return sorted(found)[len(found) // 2] - M.translation.z

    def up(p, z):
        best = 99.0
        o = M @ Vector((p[0], p[1], z + 0.15))
        for t in trees:
            hit = t.ray_cast(o, Vector((0, 0, 1)), 99.0)
            if hit[0] is not None:
                best = min(best, hit[0].z - M.translation.z - z)
        return best
    path = []
    BR = A.t["base_radius"]
    for k in range(int((BR - 0.3) * 4), -1, -1):
        r = k / 4
        if r < r_new + 2.2:
            break
        path.append(("door", (r * math.cos(door_a), r * math.sin(door_a)), 3.0))
    walk = (r_new + r_in) / 2
    a = steps[0][0] - 0.25
    while a < steps[-1][1] + 0.35:
        h = stair_height(steps, a) or (Zr if a > steps[-1][1] else 0.0)
        path.append(("stair", (walk * math.cos(a), walk * math.sin(a)), h + 2.5))
        a += math.radians(2)
    worst_rise, worst_head, prev, where, head_at = 0.0, 99.0, None, "", ""
    for kind, p, zf in path:
        z = down(p, zf)
        if z is None:
            CHECKS.append(f"{A.name} WALK no floor at {p}")
            continue
        if prev is not None and z - prev > worst_rise:
            worst_rise, where = z - prev, f"{kind} {p[0]:.1f},{p[1]:.1f} z {prev:.2f} to {z:.2f}"
        hd = up(p, z)
        if hd < worst_head:
            worst_head, head_at = hd, f"{kind} {p[0]:.1f},{p[1]:.1f} z {z:.2f}"
        prev = z
    CHECKS.append(f"{A.name} WALK door to top room: largest rise {worst_rise:.2f} ({where}), smallest headroom {worst_head:.2f} ({head_at}), "
                  f"ends at z {prev:.2f} (room floor {Zr:.2f})")
