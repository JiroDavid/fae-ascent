"""Geometry of the umbrella (moon canopy) and the war fan (song fan), closed and open. Kit space of held_weapons.py:
the hand at the origin (also the pivot of both states), the weapon along +z, a fan spreads in x, its flats face y."""
import math

from mathutils import Matrix, Vector

import held_weapons as H
from held_weapons import Piece, V, T, rotx, roty, rotz, bez, lerp, TAU

# the race hues (Races.luau), only on tassels and feather tips
H.PAL["cloth_rose"] = (232, 124, 172)
H.PAL["cloth_tide"] = (62, 138, 220)

# ---------------------------------------------------------------- the canopy

APEX, DROP, RADIUS, RIBS, SEGS = 4.78, 1.3, 2.12, 8, 4


def canopy(theta, t, scallop=0.2):
    """A point of the open canopy: theta round the shaft, t 0 at the apex and 1 at the rim; ribs at k * 45 degrees."""
    sag = math.sin(math.pi * ((theta / TAU * RIBS) % 1.0))
    r = RADIUS * math.sin(t * 1.36) / math.sin(1.36)
    r *= 1 - scallop * sag * t ** 3 - 0.035 * sag * t
    z = APEX - DROP * (1 - math.cos(t * 1.36)) / (1 - math.cos(1.36)) - 0.11 * sag * math.sin(math.pi * min(t, 1)) \
        + 0.09 * sag * t ** 5
    return Vector((r * math.cos(theta), r * math.sin(theta), z))


def canopy_normal(theta, t):
    e = 1e-3
    a = canopy(theta + e, t) - canopy(theta - e, t)
    b = canopy(theta, t + e) - canopy(theta, max(t - e, 0.02))
    n = a.cross(b).normalized()
    return n if n.z > 0 else -n


def slab(grid, normals, thick, loop=False):
    """A closed skin over a grid of points [row][col] and its copy pushed back along the normals. loop: the columns
    close on themselves."""
    R, C = len(grid), len(grid[0])
    verts = [p for row in grid for p in row] + [grid[i][j] - normals[i][j] * thick for i in range(R) for j in range(C)]
    N = R * C
    at = lambda i, j, side=0: side * N + i * C + j % C
    faces = []
    last = C if loop else C - 1
    for i in range(R - 1):
        for j in range(last):
            faces.append((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)))
            faces.append((at(i, j, 1), at(i, j + 1, 1), at(i + 1, j + 1, 1), at(i + 1, j, 1)))
    for j in range(last):
        faces.append((at(0, j), at(0, j + 1), at(0, j + 1, 1), at(0, j, 1)))
        faces.append((at(R - 1, j), at(R - 1, j, 1), at(R - 1, j + 1, 1), at(R - 1, j + 1)))
    if not loop:
        for i in range(R - 1):
            faces.append((at(i, 0), at(i, 0, 1), at(i + 1, 0, 1), at(i + 1, 0)))
            faces.append((at(i, C - 1), at(i + 1, C - 1), at(i + 1, C - 1, 1), at(i, C - 1, 1)))
    return verts, faces


RIM = 0.76


def dome(t0, t1, rows, thick, lift=0.0, scallop=0.2, cols=RIBS * SEGS):
    ts = [lerp(t0, t1, i / rows) for i in range(rows + 1)]
    grid, ns = [], []
    for t in ts:
        ns.append([canopy_normal(j / cols * TAU, t) for j in range(cols)])
        grid.append([canopy(j / cols * TAU, t, scallop) + ns[-1][j] * lift for j in range(cols)])
    return slab(grid, ns, thick, True)


def crescent_patch(theta0, t0, size, thick, lift, inside=False, n=14):
    """A crescent lying on the canopy."""
    grid, ns = [], []
    rows = []
    for i in range(n + 1):
        a = math.radians(lerp(-128, 128, i / n))
        fat = max(math.cos(a * 90 / 128 * math.pi / 180 * 180 / 90 / 1.0), 0.0) if False else max(math.cos(a / math.radians(128) * math.pi / 2), 0.04)
        outer = (math.sin(a) * size, -math.cos(a) * size)
        inner = (math.sin(a) * size * (1 - 0.5 * fat), -math.cos(a) * size * (1 - 0.5 * fat))
        rows.append((inner, outer))
    for i, (a, b) in enumerate(rows):
        row, nr = [], []
        for u, v in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b):
            th = theta0 + u / max(canopy(0, t0).x, 0.5)
            t = t0 + v / 2.55
            no = canopy_normal(th, t)
            if inside:
                no = -no
            row.append(canopy(th, t) + no * lift)
            nr.append(no)
        grid.append(row)
        ns.append(nr)
    return slab(grid, ns, thick)


def rib_path(k, under=0.075, t1=1.0, n=7):
    th = k / RIBS * TAU
    return [canopy(th, lerp(0.07, t1, i / n)) - canopy_normal(th, lerp(0.07, t1, i / n)) * under for i in range(n + 1)]


def leaf_shape(length, half, n=7):
    """(x, z) outline of a leaf from z 0 to its point at z = length."""
    side = [(half * math.sin(math.pi * (0.08 + 0.84 * i / n)) ** 0.9 * (1 - (i / n) ** 4 * 0.5), length * i / n * 0.92)
            for i in range(n)]
    return side + [(0.0, length)] + [(-x, z) for x, z in reversed(side)]


def along(base, way, face=None):
    """A matrix that takes a prism's z to `way` and its thickness (y) to `face` as near as it can."""
    z = way.normalized()
    y = face if face is not None else Vector((0, 0, 1))
    y = (y - z * y.dot(z))
    y = y.normalized() if y.length > 1e-4 else z.orthogonal().normalized()
    x = y.cross(z)
    M = T(0, 0, 0)
    for i in range(3):
        M[i][0], M[i][1], M[i][2], M[i][3] = x[i], y[i], z[i], base[i]
    return M


def tassel(p, top, mat, length=0.55, cord="cloth_cord"):
    x, y, z = top
    p.tube(cord, [(x, y, z), (x, y, z - 0.2)], [0.022, 0.022], 5)
    p.gem("metal_gold", 0.085, 0.08, 6, T(x, y, z - 0.22))
    p.lathe(mat, [(0.05, z - length - 0.25), (0.13, z - length - 0.2), (0.1, z - 0.42), (0.065, z - 0.26)], 8, T(x, y, 0))


# ---------------------------------------------------------------- umbrella

def umbrella_handle(p, tier):
    """The same in both states: hooked grip, shaft, ferrule."""
    m = H.MATS[tier]
    wood = tier == "wood"
    r = 0.155 if wood else 0.125
    shaft = "wood_oak" if wood else m["shaft"]
    p.lathe(shaft, [(r, -0.74), (r, 0.7), (r * 0.9, 2.5), (r * 0.8, 4.75)], 10)
    H.grip(p, tier, -0.66, 0.66, r + 0.015, 3 if tier == "iron" else 4)
    for z in (-0.7, 0.71):
        H.collar(p, m["fit"], z, r + 0.045, 0.06)
    # the crescent hook under the hand
    hook = bez((0, 0, -0.72), (0.0, 0, -1.5), (0.45, 0, -1.34), 9) + bez((0.45, 0, -1.34), (0.72, 0, -1.2), (0.6, 0, -0.88), 6)[1:]
    mat = "wood_dark" if wood else m["fit"]
    n = len(hook)
    p.tube(mat, hook, [lerp(r + 0.02, 0.055 if not wood else 0.11, i / (n - 1)) for i in range(n)], 8)
    if wood:
        p.gem("wood_oak", 0.16, 0.14, 8, T(0.6, 0, -0.85))
    elif tier == "iron":
        p.torus("metal_iron", 0.15, 0.04, 14, 6, T(0.6, 0, -0.77) @ rotx(math.pi / 2))
    else:
        p.star("metal_gold", 0.22, 0.075, 4, 0.09, 0.05, T(0.6, 0, -0.78))
    tassel(p, (0.17, 0, -1.34), "cloth_red" if wood else "cloth_tide", 0.45 if wood else 0.62)


def umbrella_tip(p, tier):
    m = H.MATS[tier]
    p.lathe("wood_dark" if tier == "wood" else m["fit"], [(0.12, 4.66), (0.24, 4.78), (0.2, 4.9), (0.1, 4.98)], 10)
    if tier == "wood":
        p.lathe("wood_oak", [(0.1, 4.96), (0.13, 5.2), (0.15, 5.4), (0.1, 5.52), (0.0, 5.56)], 8)
    elif tier == "iron":
        p.lathe(m["flat"], [(0.1, 4.96), (0.07, 5.2), (0.0, 5.75)], 6)
    else:
        p.prism("metal_edge", leaf_shape(0.85, 0.16), 0.07, T(0, 0, 4.96), dome=0.03)
        H.collar(p, "metal_cream", 5.0, 0.13, 0.05)


def point(p, tier, base, way, face):
    """the little leaf at the end of a rib"""
    if tier == "wood":
        p.gem("wood_dark", 0.11, 0.1, 8, along(base + way.normalized() * 0.06, way))
    else:
        mat = "metal_forged" if tier == "iron" else "metal_gold"
        p.prism(mat, leaf_shape(0.58 if tier == "iron" else 0.66, 0.15 if tier == "iron" else 0.18), 0.07,
                along(base, way, face), dome=0.02)


def umbrella_open(tier):
    p = Piece(f"HW_umbrella_{tier}_open")
    m = H.MATS[tier]
    wood = tier == "wood"
    umbrella_handle(p, tier)
    umbrella_tip(p, tier)
    scallop = 0.12 if wood else 0.22
    # the canopy and its rim band are one skin in two colours, so the band can never cut through the cloth
    p.add("cloth_linen", *dome(0.07, RIM, 5, 0.05, scallop=scallop))
    p.add("wood_dark" if wood else "cloth_red", *dome(RIM, 1.0, 2, 0.05, scallop=scallop))
    if tier == "fae":
        p.add("metal_gold", *dome(RIM - 0.03, RIM + 0.012, 1, 0.03, lift=0.028, scallop=scallop))
        for inside in (False, True):
            p.add("metal_gold", *crescent_patch(math.radians(-112), 0.5, 0.48, 0.02, 0.07 if inside else 0.028, inside))
        p.add("cloth_red", *dome(0.1, 0.24, 2, 0.022, lift=0.018, scallop=scallop))
    else:
        # one crescent off centre, outside and in, so the plain tiers are still this umbrella and no other
        moon = "wood_dark" if wood else "cloth_red"
        for inside in (False, True):
            p.add(moon, *crescent_patch(math.radians(-112), 0.5, 0.52, 0.02, 0.07 if inside else 0.028, inside))
        p.add(moon, *dome(0.08, 0.2, 2, 0.022, lift=0.018, scallop=scallop))
    ribmat = "wood_haft" if wood else m["fit"]
    rr = 0.055 if wood else 0.035
    for k in range(RIBS):
        th = k / RIBS * TAU
        path = rib_path(k, under=0.06 + rr * 0.3)
        p.tube(ribmat, path, [rr] * len(path), 4)
        top = [canopy(th, lerp(0.09, 0.79, i / 8)) + canopy_normal(th, lerp(0.09, 0.79, i / 8)) * 0.012 for i in range(9)]
        p.tube(ribmat, top, [rr * 0.8] * len(top), 4)
        tip = path[-1]
        way = (path[-1] - path[-2])
        out = Vector((math.cos(th), math.sin(th), 0))
        point(p, tier, tip - way.normalized() * 0.09 - Vector((0, 0, 0.02)), out * 0.75 + Vector((0, 0, -0.66)),
              canopy_normal(th, 1.0))
        # stretcher from the runner to the middle of the rib
        mid = path[4]
        p.tube(ribmat, [(0.14 * math.cos(th), 0.14 * math.sin(th), 2.75), mid], [rr * 0.75, rr * 0.75], 5)
    H.collar(p, m["fit"], 2.75, 0.22, 0.11)
    return p


def bud_radius(u):
    """closed canopy from its rim (u 0, towards the hand) to the apex (u 1)"""
    pts = [(0, 0.27), (0.08, 0.38), (0.3, 0.52), (0.55, 0.43), (0.8, 0.27), (1.0, 0.15)]
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if u <= b:
            return lerp(x, y, (u - a) / (b - a))
    return pts[-1][1]


Z0, Z1 = 1.35, 4.72
TWIST = 1.9     # radians the pleats turn from rim to apex


def furled(u, theta, lift=0.0):
    ridge = abs(math.cos(4 * (theta - TWIST * u)))
    r = bud_radius(u) * (0.76 + 0.3 * ridge ** 1.6) + lift
    return Vector((r * math.cos(theta), r * math.sin(theta), lerp(Z0, Z1, u)))


def furled_shell(u0, u1, rows, lift=0.0, scale=1.0, cols=32):
    rings = []
    for i in range(rows + 1):
        u = lerp(u0, u1, i / rows)
        rings.append([furled(u, j / cols * TAU + TWIST * u, lift) for j in range(cols)])
    return rings


def umbrella_closed(tier):
    p = Piece(f"HW_umbrella_{tier}")
    m = H.MATS[tier]
    wood = tier == "wood"
    umbrella_handle(p, tier)
    umbrella_tip(p, tier)
    band = "wood_dark" if wood else "cloth_red"
    top = 0.86 if tier != "wood" else 1.0
    p.rings(band, furled_shell(0.0, 0.17, 3))
    p.rings("cloth_linen", furled_shell(0.17, top, 9))
    if tier != "wood":
        p.rings("cloth_red", furled_shell(top, 1.0, 2))
    if tier == "fae":
        p.rings("metal_gold", furled_shell(0.18, 0.205, 1, lift=0.02))
    ribmat = "wood_haft" if wood else m["fit"]
    rr = 0.05 if wood else 0.034
    for k in range(RIBS):
        a = k / RIBS * TAU
        line = [furled(i / 14, a + TWIST * i / 14, 0.008) for i in range(15)]
        p.tube(ribmat, line, [rr] * 14 + [rr * 0.5], 4)
        out = Vector((math.cos(a), math.sin(a), 0))
        base = furled(0.02, a, 0.0)
        point(p, tier, base - out * 0.02, Vector((out.x * 0.66, out.y * 0.66, -0.75)), out)
    # the tie: two turns of cord at the widest part and its knot
    for du, mat in ((0.33, "cloth_leather" if wood else "cloth_red"), (0.37, "cloth_leather" if wood else "cloth_cord")):
        ring = [furled(du, j / 40 * TAU, 0.0) for j in range(41)]
        R = max(Vector((q.x, q.y)).length for q in ring) + 0.01
        p.torus(mat, R, 0.04, 20, 4, T(0, 0, lerp(Z0, Z1, du)))
    if tier == "fae":
        R = max(Vector((q.x, q.y)).length for q in [furled(0.35, j / 40 * TAU) for j in range(40)]) + 0.04
        p.star("metal_gold", 0.2, 0.07, 4, 0.07, 0.05, T(0, -R, lerp(Z0, Z1, 0.35)))
        p.star("metal_gold", 0.2, 0.07, 4, 0.07, 0.05, T(0, R, lerp(Z0, Z1, 0.35)))
    H.collar(p, m["fit"], 1.3, 0.24, 0.1)
    return p


def add_cap_gem(p, tier):
    if tier == "fae":
        for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
            p.gem("Glow", 0.085, 0.06, 6, T(0, y * 0.235, 4.8) @ rotx(a))


# ---------------------------------------------------------------- fan

STICKS = 9
SPREAD = 75.0       # degrees either side
TIP = 3.1           # the same reach open and shut
LEAF_FOOT = 1.42    # the leaves start here: bare harp strings below
RIVET = 0.5         # every stick turns about this point, in both states
LEAF_STEP = 19.0    # degrees between the leaves of the open fan


def swung(a, y=0.0):
    """A stick turned `a` radians about the rivet, its layer `y` off the middle plane."""
    return T(0, y, RIVET) @ roty(a) @ T(0, 0, -RIVET)


def guard_z(z):
    """The guard sticks' heights: from just under the rivet, so no tails cross over the grip, to TIP."""
    return lerp(0.22, TIP - 0.04, (z + 0.55) / 3.8)


def quill(r0, r1, half, u0=0.0, n=14):
    """A long leaf from r0 to its point at r1, widest near 0.7: neighbours close into one crescent at the top."""
    def width(u):
        if u < 0.7:
            return half * (0.2 + 0.8 * math.sin(u / 0.7 * math.pi / 2) ** 1.4)
        return half * max(1 - ((u - 0.7) / 0.3) ** 1.7, 0.0) ** 0.8
    us = [lerp(u0, 1.0, i / n) for i in range(n)]
    side = [(width(u), lerp(r0, r1, u)) for u in us]
    return side + [(0.0, r1)] + [(-x, z) for x, z in reversed(side)]


def feather(r0, r1, half, blunt=False, n=9):
    side = []
    for i in range(n):
        u = i / n
        w = half * math.sin(math.pi * (0.1 + 0.78 * u)) ** 0.75
        if u < 0.3:
            w *= 0.35 + 0.65 * u / 0.3
        side.append((w, lerp(r0, r1, u * (0.95 if blunt else 0.9))))
    if blunt:
        end = [(half * 0.5, r1 - 0.07), (0.0, r1), (-half * 0.5, r1 - 0.07)]
    else:
        end = [(0.0, r1)]
    return side + end + [(-x, z) for x, z in reversed(side)]


def guard_blade(p, tier, M, mirror, closed):
    """The two outer sticks: blades. mirror: which side the edge is on (+1 to +x)."""
    m = H.MATS[tier]
    s = mirror
    if tier == "wood":
        out = [(-0.11, -0.5), (0.11, -0.5), (0.14, 0.6), (0.16, 2.2), (0.19, 2.8), (0.13, 3.02), (0.0, 3.08), (-0.13, 3.02),
               (-0.16, 2.6), (-0.11, 0.6)]
        p.prism("wood_oak", [(x, guard_z(z)) for x, z in out], 0.11, M, bevel=0.12)
        for z in (1.3, 2.2):
            p.box("cloth_leather", (0.36, 0.15, 0.1), (0, 0, z), M, bevel=0.02)
        return
    body = [(-0.1, -0.55), (0.1, -0.55), (0.12, 0.6), (0.11, 1.6), (0.17, 2.45), (0.14, 2.85), (0.0, TIP + 0.05), (-0.1, 2.8),
            (-0.1, 0.6)]
    edge = [(0.075, 1.55), (0.11, 1.6), (0.23, 2.42), (0.19, 2.9), (0.015, TIP + 0.12), (0.14, 2.8), (0.14, 2.4)]
    main = "metal_forged" if tier == "iron" else "metal_gold"
    p.prism(main, [(x * s, guard_z(z)) for x, z in body], 0.1, M, bevel=0.1)
    p.prism("metal_forgededge" if tier == "iron" else "metal_edge", [(x * s, guard_z(z)) for x, z in edge], 0.055, M, bevel=0.2)
    for y in (-0.06, 0.06):
        if tier == "fae":
            p.tube("metal_cream", [M @ V(0, y * 0.9, 0.9), M @ V(0.04 * s, y * 0.9, 2.35)], [0.026, 0.012], 4)
            p.star("metal_gold", 0.13, 0.045, 4, 0.035, 0.02, M @ T(0.04 * s, y * 0.95, 2.4))
        else:
            p.tube("metal_forgedful", [M @ V(0, y * 0.85, 0.95), M @ V(0.03 * s, y * 0.85, 2.3)], [0.024, 0.012], 4)


def fan(tier, is_open):
    p = Piece(f"HW_fan_{tier}" + ("_open" if is_open else ""))
    m = H.MATS[tier]
    wood = tier == "wood"
    mid = (STICKS - 1) / 2
    step = SPREAD * 2 / (STICKS - 1)
    for i in range(STICKS):
        k = i - mid
        outer = i in (0, STICKS - 1)
        a = math.radians((k * step if outer else k * LEAF_STEP) if is_open else k * 0.35)
        # every stick a layer of its own: what overlaps never shares a plane
        y = k * 0.018 if is_open else k * 0.056
        M = swung(a, y)
        if outer:
            sign = -1 if i == 0 else 1
            # folded, the blades show their whole width: broader, so the shut fan reads at a distance
            guard_blade(p, tier, swung(a, y * (1 if is_open else 1.18)) @ Matrix.Diagonal((1 if is_open else 1.25, 1, 1, 1)), sign, not is_open)
            continue
        half = 0.37 if is_open else 0.2
        r0, r1 = LEAF_FOOT, TIP if is_open else TIP + 0.1 - 0.07 * abs(k)
        rib = "wood_haft" if wood else m["fit"]
        p.tube(rib, [M @ V(0, 0, RIVET - 0.1), M @ V(0, 0, r0 + 0.3)], [0.062 if wood else 0.045, 0.042 if wood else 0.032], 5)
        p.prism("cloth_linen", quill(r0, r1, half), 0.03, M)
        # the outer third of each leaf dyed: red on the training fan, rose above it
        p.prism("cloth_red" if wood else "cloth_rose", [(x * 1.06, z) for x, z in quill(r0, r1 + 0.05, half, 0.56, 8)], 0.044, M)
        if not wood:
            vein = "metal_gold" if tier == "fae" else "metal_iron"
            for s in (-1, 1) if is_open else ():
                p.tube(vein, [M @ V(0, s * 0.026, r0), M @ V(0, s * 0.026, r1 - 0.4)], [0.024, 0.01], 4)
            if tier == "fae":
                p.gem("metal_gold", 0.075, 0.07, 6, M @ T(0, 0, r1 + 0.04))
    # harp bands: cords that cross the open ribs under the leaves
    if is_open:
        for R, mat, rad in ((0.5, "cloth_cord" if wood else m["trim"], 0.03), (0.78, "cloth_red", 0.04)):
            pts = [V(math.sin(math.radians(q)) * R, 0, RIVET + math.cos(math.radians(q)) * R)
                   for q in (lerp(-SPREAD, SPREAD, j / 24) for j in range(25))]
            p.tube(mat, pts, [rad] * len(pts), 4)
    else:
        p.torus("cloth_red", 0.3, 0.04, 20, 5, T(0, 0, 1.45))
    # the handle and the rivet: identical in both states
    p.lathe(m["core"], [(0.13, -0.6), (0.155, -0.5), (0.155, 0.42), (0.12, 0.5)], 10, squash=1.45)
    H.grip(p, tier, -0.52, 0.42, 0.165, 3, squash=1.4)
    H.collar(p, m["fit"], -0.56, 0.2, 0.06)
    d = 0.27 if is_open else 0.36
    disc = [(0.0, -d), (0.17, -d + 0.02), (0.21, 0.0), (0.17, d - 0.02), (0.0, d)]
    p.lathe(m["fit"], disc, 12, T(0, 0, RIVET) @ rotx(math.pi / 2))
    for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
        if tier == "fae":
            p.star("metal_gold", 0.34, 0.11, 4, 0.04, 0.03, T(0, y * d, RIVET))
            p.gem("Glow", 0.085, 0.06, 6, T(0, y * (d + 0.06), RIVET) @ rotx(a))
        elif tier == "iron":
            p.gem("metal_iron", 0.1, 0.07, 8, T(0, y * (d + 0.015), RIVET) @ rotx(a))
        else:
            p.gem("wood_oak", 0.1, 0.08, 8, T(0, y * (d + 0.015), RIVET) @ rotx(a))
    p.torus(m["fit"], 0.11, 0.035, 14, 5, T(0, 0, -0.7) @ rotx(math.pi / 2))
    tassel(p, (0, 0, -0.8), "cloth_red" if wood else "cloth_rose", 0.6 if wood else 0.8)
    return p


def build_tier(tier):
    a, b = umbrella_closed(tier), umbrella_open(tier)
    add_cap_gem(a, tier)
    add_cap_gem(b, tier)
    return [a, b, fan(tier, False), fan(tier, True)]
