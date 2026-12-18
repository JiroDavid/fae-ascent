"""Forge homeland: five enterable building types for the Forge town streets.
FForgeHall (open furnace front, upper living over a street loggia), FTerrace (3 storeys, outside stone stair to its own
upper door), FShop (shopfront, awning, goods), FBellTower (square landmark, stacked flights to an open bell deck),
FWarehouse (ore merchant, double doors, hoist beam, loft).
Loaded by art/forge_street_scene.py after forge_kit.py and forge_street_kit.py; build_buildings() returns the pieces.
Blender units, z up, origin on the ground at the footprint centre, fronts face -Y. Ground floor walking surface z = 0.3.
Marks: rz is the facing direction, 0 = facing -Y (out of the front), pi/2 = facing +X, -pi/2 = facing -X, pi = facing +Y.
"""
import math, random
from mathutils import Vector

FB_F0 = 0.3


def fb_at(x, y, rz):
    c, s = math.cos(rz), math.sin(rz)

    def at(lx, ly, lz=0.0):
        return Vector((x + lx * c - ly * s, y + lx * s + ly * c, lz))
    return at


def fb_quoins(p, r, x, y, z0, z1, t, hr=(1.3, 1.8)):
    ix, iy = -math.copysign(1, x), -math.copysign(1, y)
    z, k = z0, 0
    s = t + 0.3
    while z < z1 - 0.1:
        h = min(r.uniform(*hr), z1 - z)
        if z1 - z - h < 0.4:
            h = z1 - z
        if k % 2:
            size, off = (s + 0.9, s, h - 0.06), (ix * 0.45, 0)
        else:
            size, off = (s, s + 0.9, h - 0.06), (0, iy * 0.45)
        p.box("AshlarDark" if k % 3 else "Ashlar", size, (x + off[0], y + off[1], z + h / 2), bevel=0.13, jitter=0.03, rng=r)
        z += h
        k += 1
    p.solid((s, s, z1 - z0), (x, y, (z0 + z1) / 2))


def fb_shell(p, r, x0, x1, y0, y1, z0, z1, t, mats, holes=None, ch=(1.1, 1.6), bw=(2.2, 3.8), quoins=True, qh=(1.3, 1.8)):
    """four ashlar walls whose OUTER faces are x0..x1, y0..y1; walls 0 front, 1 right, 2 back, 3 left.
    hole u: front x - (x0 + t/2), right y - (y0 + t/2), back (x1 - t/2) - x, left (y1 - t/2) - y"""
    holes = holes or {}
    a, b, c, d = x0 + t / 2, x1 - t / 2, y0 + t / 2, y1 - t / 2
    cs = [(a, c), (b, c), (b, d), (a, d)]
    walls = []
    for i in range(4):
        W = Wall(cs[i], cs[(i + 1) % 4])
        if mats[i]:
            ashlar(p, r, mats[i], W, z0, z1, t, holes.get(i, ()), ch=ch, bw=bw, back="StoneDark")
        walls.append(W)
    if quoins:
        for x, y in cs:
            fb_quoins(p, r, x, y, z0, z1, t, qh)
    return walls


def fb_band(p, r, x0, x1, y0, y1, z, h=0.55, out=0.25, mat="AshlarDark", bevel=0.08):
    """projecting string course round a rectangle of outer faces"""
    for (xa, ya), (xb, yb) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        W = Wall((xa, ya), (xb, yb))
        u = -out
        while u < W.L + out - 0.05:
            w = min(r.uniform(2.6, 4.2), W.L + out - u)
            p.box(mat, (w - 0.05, 0.6, h), W.at(u + w / 2, -0.12, z), rz=W.ang, bevel=bevel)
            u += w


def fb_frame(p, r, W, z0, z1, t, holes=(), bay=2.3, braces=True, inside=True):
    """timber-framed plaster wall along W; holes (u0, u1, z0, z1)"""
    for xa, xb, za, zb in wallrects(W.L, z0, z1, holes):
        p.box("Plaster", (xb - xa, t, zb - za), W.at((xa + xb) / 2, 0, (za + zb) / 2), rz=W.ang)
        p.solid((xb - xa, t + 0.1, zb - za), W.at((xa + xb) / 2, 0, (za + zb) / 2), rz=W.ang)
    posts = [0.22, W.L - 0.22]
    for h in holes:
        posts += [h[0] - 0.2, h[1] + 0.2]
    for k in range(1, int(W.L / bay) + 1):
        u = k * W.L / (int(W.L / bay) + 1)
        if all(abs(u - q) > 0.9 for q in posts):
            posts.append(u)
    posts = sorted(u for u in posts if 0.2 <= u <= W.L - 0.2 and not any(h[0] - 0.1 < u < h[1] + 0.1 for h in holes))
    faces = (-1, 1) if inside else (-1,)
    zm = z0 + (z1 - z0) * 0.46
    for f in faces:
        v = f * (t / 2 + 0.1)
        for u in posts:
            p.box("Timber", (0.42, 0.24, z1 - z0), W.at(u, v, (z0 + z1) / 2), rz=W.ang)
        for zz, hh in ((z0 + 0.2, 0.4), (z1 - 0.2, 0.4), (zm, 0.3)):
            segs = [(0.0, W.L)]
            for h in holes:
                if h[2] - 0.2 < zz < h[3] + 0.2:
                    segs = [s for a, b in segs for s in ((a, min(b, h[0] - 0.05)), (max(a, h[1] + 0.05), b)) if s[1] - s[0] > 0.2]
            for a, b in segs:
                p.box("Timber", (b - a, 0.26, hh), W.at((a + b) / 2, v, zz), rz=W.ang)
        for h in holes:
            p.box("Timber", (h[1] - h[0] + 0.6, 0.28, 0.3), W.at((h[0] + h[1]) / 2, v, h[3] + 0.12), rz=W.ang)
            if h[2] > z0 + 0.3:
                p.box("Timber", (h[1] - h[0] + 0.6, 0.32, 0.26), W.at((h[0] + h[1]) / 2, v, h[2] - 0.1), rz=W.ang)
    if braces:
        v = -(t / 2 + 0.08)
        for k, (ua, ub) in enumerate(zip(posts, posts[1:])):
            if ub - ua < 1.0 or any(h[0] < ub and h[1] > ua for h in holes):
                continue
            if k % 2:
                p.beam("Timber", W.at(ua + 0.15, v, z0 + 0.35), W.at(ub - 0.15, v, zm - 0.1), 0.3, 0.22)
                p.beam("Timber", W.at(ua + 0.15, v, z1 - 0.35), W.at(ub - 0.15, v, zm + 0.1), 0.3, 0.22)
            else:
                p.beam("Timber", W.at(ub - 0.15, v, z0 + 0.35), W.at(ua + 0.15, v, zm - 0.1), 0.3, 0.22)
                p.beam("Timber", W.at(ub - 0.15, v, z1 - 0.35), W.at(ua + 0.15, v, zm + 0.1), 0.3, 0.22)


def fb_pane(p, W, u, z0, w, h, t, mullion=True):
    """glowing leaded pane set in the middle of a wall opening"""
    p.box("Glow", (w, 0.12, h), W.at(u, 0, z0 + h / 2), rz=W.ang)
    if mullion:
        p.box("Iron", (0.12, 0.22, h), W.at(u, -0.04, z0 + h / 2), rz=W.ang)
        p.box("Iron", (w, 0.22, 0.12), W.at(u, -0.04, z0 + h * 0.58), rz=W.ang)
    for f in (-1, 1):
        p.box("Timber", (w + 0.3, 0.2, 0.18), W.at(u, f * 0.12, z0 + h + 0.02), rz=W.ang)
        p.box("Timber", (w + 0.3, 0.2, 0.18), W.at(u, f * 0.12, z0 - 0.02), rz=W.ang)


def fb_window(p, r, W, u, z0, w, h, hood=False, t=1.0):
    opening(p, r, W, u, z0, w, h, mat="StoneDark", pane="Glow", hood=hood)
    p.box("Timber", (w + 0.5, 0.35, 0.22), W.at(u, t / 2 + 0.08, z0 - 0.08), rz=W.ang)


def fb_arch(p, r, W, u, spring, half, rise, t, top, mat="AshlarDark", key=True, ring=0.75, collide=True):
    """voussoir ring and spandrel fill for an opening already cut as (u - half, u + half, ..., top)"""
    n = 9
    A, B = half + ring / 2, rise + ring / 2
    for k in range(n):
        a = math.pi * (k + 0.5) / n
        x, z = math.cos(a) * A, spring + math.sin(a) * B
        tang = math.atan2(math.cos(a) * B, -math.sin(a) * A)
        big = key and k == n // 2
        p.box(mat, (math.pi * (A + B) / 2 / n * 0.93 + (0.2 if big else 0.0), t + (0.5 if big else 0.25), ring + (0.35 if big else 0.0)),
              W.at(u + x, -0.05, z + (0.12 if big else 0.0)), rz=W.ang, ry=-tang, bevel=0.1)
    if key:
        p.box("Rune", (0.36, 0.1, 0.5), W.at(u, -(t / 2 + 0.33), spring + rise + ring / 2 + 0.1), rz=W.ang, ry=0.785)
    k = 14
    for i in range(k):
        x0, x1 = -half + 2 * half * i / k, -half + 2 * half * (i + 1) / k
        xm = (x0 + x1) / 2
        under = spring + rise * math.sqrt(max(0.0, 1 - (xm / half) ** 2))
        if top - under > 0.04:
            p.box(mat, (x1 - x0 + 0.02, t * 0.9, top - under), W.at(u + xm, 0, (top + under) / 2), rz=W.ang)
    if collide:
        for s in (-1, 1):
            for f0, f1 in ((1.0, 0.82), (0.82, 0.55), (0.55, 0.3)):
                xi = half * f1
                under = spring + rise * math.sqrt(max(0.0, 1 - f1 * f1))
                if top - under > 0.05:
                    p.solid((half * (f0 - f1), t + 0.1, top - under), W.at(u + s * half * (f0 + f1) / 2, 0, (top + under) / 2), rz=W.ang)


def fb_boards(p, r, x0, x1, y0, y1, top, thick=0.4, joists=True):
    n = max(1, round((y1 - y0) / 1.1))
    bw = (y1 - y0) / n
    for i in range(n):
        cut = x0 + (x1 - x0) * r.uniform(0.3, 0.7)
        for a, b in ((x0, cut), (cut, x1)):
            if b - a > 0.12:
                p.box("Plank", (b - a - 0.04, bw - 0.05, 0.3), ((a + b) / 2, y0 + (i + 0.5) * bw, top - 0.15 + r.uniform(-0.012, 0.012)))
    p.box("Timber", (x1 - x0, y1 - y0, 0.08), ((x0 + x1) / 2, (y0 + y1) / 2, top - 0.31))
    if joists and x1 - x0 > 1.0:
        k = max(1, int((x1 - x0) / 2.2))
        for i in range(k):
            x = x0 + (x1 - x0) * (i + 0.5) / k
            p.box("Timber", (0.45, y1 - y0, 0.4), (x, (y0 + y1) / 2, top - 0.55))
    p.solid((x1 - x0, y1 - y0, thick), ((x0 + x1) / 2, (y0 + y1) / 2, top - thick / 2))


def fb_flags(p, r, x0, x1, y0, y1, top, mat="Cobble"):
    y = y0
    while y < y1 - 0.05:
        d = min(r.uniform(1.7, 2.7), y1 - y)
        if y1 - y - d < 0.9:
            d = y1 - y
        slabs(p, r, mat, x0, x1, y + d / 2, d, top, 0.3, joint=0.09, wmin=1.7, wmax=3.0, bevel=0.08)
        y += d
    p.box("StoneDark", (x1 - x0, y1 - y0, 0.5), ((x0 + x1) / 2, (y0 + y1) / 2, top - 0.5))
    p.solid((x1 - x0, y1 - y0, 0.6), ((x0 + x1) / 2, (y0 + y1) / 2, top - 0.3))


def fb_block(p, r, x0, x1, y0, y1, zb, top, mat="StoneDark", topmat="Cobble"):
    """solid masonry mass (stair landing) with a paved top"""
    p.box(mat, (x1 - x0, y1 - y0, top - 0.25 - zb), ((x0 + x1) / 2, (y0 + y1) / 2, (top - 0.25 + zb) / 2))
    fb_paving(p, r, x0, x1, y0, y1, top, topmat)
    p.solid((x1 - x0, y1 - y0, top - zb), ((x0 + x1) / 2, (y0 + y1) / 2, (top + zb) / 2))


def fb_paving(p, r, x0, x1, y0, y1, top, mat="Cobble"):
    y = y0
    while y < y1 - 0.05:
        d = min(r.uniform(1.4, 2.2), y1 - y)
        if y1 - y - d < 0.7:
            d = y1 - y
        slabs(p, r, mat, x0, x1, y + d / 2, d, top, 0.3, joint=0.08, wmin=1.4, wmax=2.4, bevel=0.07)
        y += d


def fb_stair(p, r, x, y, dirn, run, z0, z1, width, base=None, rails=(), rail_from=1.2, rail_mat="Iron", closed=(), tb=0.07):
    """straight flight; (x, y) centre of the foot edge; dirn 0 +X, 1 +Y, 2 -X, 3 -Y; base: bottom z of a solid masonry body
    (None = open timber flight). rails / closed: sides (+1 left, -1 right of the climbing direction)"""
    ang = dirn * math.pi / 2
    d = Vector((round(math.cos(ang)), round(math.sin(ang)), 0))
    sd = Vector((-d.y, d.x, 0))
    o = Vector((x, y, 0))
    n = max(2, round((z1 - z0) / 0.46))
    rise, step = (z1 - z0) / n, run / n
    for i in range(n):
        top = z0 + (i + 1) * rise
        c = o + d * (i + 0.5) * step
        if base is not None:
            h = top - 0.26 - base
            if h > 0.05:
                p.box("StoneDark", (step + 0.02, width - 0.12, h), c + Vector((0, 0, base + h / 2)), rz=ang)
            p.box("Stone", (step + 0.16, width, 0.3), c - d * 0.07 + Vector((0, 0, top - 0.15)), rz=ang, bevel=tb, jitter=0.02, rng=r)
            p.box("BasaltLight", (0.14, width - 0.1, 0.1), o + d * (i * step - 0.1) + Vector((0, 0, top - 0.02)), rz=ang)
        else:
            p.box("Plank", (step + 0.16, width - 0.3, 0.22), c - d * 0.05 + Vector((0, 0, top - 0.11)), rz=ang, bevel=0.04)
    if base is None:
        for s in (-1, 1):
            q = sd * s * (width / 2 - 0.12)
            p.beam("Timber", o + q + Vector((0, 0, z0 - 0.1)), o + d * run + q + Vector((0, 0, z1 - 0.35)), 0.2, 0.6)
    slope = math.atan2(rise, step)
    L = (n - 0.5) * math.hypot(step, rise)
    a = o + Vector((0, 0, z0 + rise * 0.5))
    b = o + d * (run - step / 2) + Vector((0, 0, z1))
    nrm = -d * math.sin(slope) + Vector((0, 0, math.cos(slope)))
    p.solid((L, width, 0.4), (a + b) / 2 - nrm * 0.2, ang, -slope)
    p.solid((step / 2 + 0.05, width, 0.4), o + d * (run - step / 4) + Vector((0, 0, z1 - 0.2)), ang)

    def line(u):
        return z0 + rise * 0.5 + u * rise / step

    if base is not None:
        for k in range(4):
            u0, u1 = run * k / 4, run * (k + 1) / 4
            tk = line(u0) - 0.45
            if tk - base > 0.2:
                p.solid((u1 - u0, width, tk - base), o + d * (u0 + u1) / 2 + Vector((0, 0, (tk + base) / 2)), ang)
    for s in closed:
        k = max(2, int(run / 1.0))
        for i in range(k):
            u0, u1 = run * i / k, run * (i + 1) / k
            tk = line(u0) - 0.35
            if tk - z0 > 0.25:
                q = o + sd * s * (width / 2 - 0.1) + d * (u0 + u1) / 2
                p.box("Plank", (u1 - u0 + 0.02, 0.14, tk - z0), q + Vector((0, 0, (tk + z0) / 2)), rz=ang)
                p.box("Timber", (0.2, 0.2, tk - z0), q - d * (u1 - u0) / 2 + sd * s * 0.05 + Vector((0, 0, (tk + z0) / 2)), rz=ang)
                p.solid((u1 - u0, width - 0.2, tk - z0), o + d * (u0 + u1) / 2 + Vector((0, 0, (tk + z0) / 2)), ang)
    for s in rails:
        q = sd * s * (width / 2 - 0.15)
        posts = []
        u = rail_from
        while u < run - 0.2:
            posts.append(u)
            u += 1.5
        posts.append(run - 0.15)
        tops = []
        for u in posts:
            zb = min(z1, line(u))
            p.box("StoneDark" if rail_mat == "Iron" else "Timber", (0.42, 0.42, 0.4), o + q + d * u + Vector((0, 0, zb + 0.15)), rz=ang, bevel=0.06)
            p.box(rail_mat, (0.2, 0.2, 2.2), o + q + d * u + Vector((0, 0, zb + 1.2)), rz=ang)
            tops.append(o + q + d * u + Vector((0, 0, zb + 2.3)))
        p.beam(rail_mat, tops[0], tops[-1], 0.2, 0.16)
        p.beam(rail_mat, tops[0] - Vector((0, 0, 1.1)), tops[-1] - Vector((0, 0, 1.1)), 0.12, 0.12)
        if rail_mat == "Iron":
            p.beam("Brass", tops[0] + Vector((0, 0, 0.12)), tops[-1] + Vector((0, 0, 0.12)), 0.14, 0.08)
        u0, u1 = posts[0], posts[-1]
        za, zb2 = line(u0), min(z1, line(u1))
        La = math.hypot(u1 - u0, zb2 - za)
        sl = math.atan2(zb2 - za, u1 - u0)
        mid = o + q + d * (u0 + u1) / 2 + Vector((0, 0, (za + zb2) / 2 + 1.25))
        p.solid((La, 0.3, 2.4), mid, ang, -sl)


def fb_rail(p, a, b, z, h=2.3, mat="Timber", step=1.4, collide=True):
    a, b = Vector((a[0], a[1], z)), Vector((b[0], b[1], z))
    L = (b - a).length
    d = (b - a) / L
    n = max(1, round(L / step))
    for k in range(n + 1):
        q = a + d * (L * k / n)
        p.box(mat, (0.24, 0.24, h), q + Vector((0, 0, h / 2)))
        if mat == "Iron":
            p.box("Brass", (0.34, 0.34, 0.14), q + Vector((0, 0, h + 0.05)))
    p.beam(mat, a + Vector((0, 0, h)), b + Vector((0, 0, h)), 0.22, 0.18)
    p.beam(mat, a + Vector((0, 0, h * 0.45)), b + Vector((0, 0, h * 0.45)), 0.14)
    if mat == "Timber":
        for k in range(int(L / 0.55)):
            q = a + d * (0.3 + k * 0.55)
            p.box("Timber", (0.12, 0.12, h * 0.55), q + Vector((0, 0, h * 0.72)))
    if collide:
        p.solid((L + 0.2, 0.3, h + 0.1), (a + b) / 2 + Vector((0, 0, (h + 0.1) / 2)), math.atan2(d.y, d.x))


def fb_slope(p, r, mat, axis, a0, a1, e, ze, g, zg, row=1.25, tile=(1.3, 2.4), lining=True, collide=True, fascia=True):
    """one roof plane; axis 'x' ridge runs along X (plane varies in y), 'y' ridge along Y.
    a0..a1 along the ridge; eave at perpendicular coord e (height ze), ridge at g (height zg)"""
    sig = 1 if g > e else -1
    run, rise = abs(g - e), zg - ze
    slope = math.atan2(rise, run)
    L = math.hypot(run, rise)
    th = -sig * slope
    rz = 0.0 if axis == "y" else math.pi / 2

    def world(a, q, z):
        return Vector((q, a, z)) if axis == "y" else Vector((a, q, z))

    nq = -sig * math.sin(slope)
    nrm = world(0, nq, math.cos(slope))
    rows = max(2, int(L / row) + 1)
    for i in range(rows):
        t = (i + 0.5) / rows
        q = e + (g - e) * t
        z = ze + rise * t
        a = a0 + (0.0 if i % 2 else -r.uniform(0.2, 0.6))
        a = max(a0, a)
        while a < a1 - 0.05:
            s = min(r.uniform(*tile), a1 - a)
            if a1 - a - s < 0.45:
                s = a1 - a
            pos = world(a + s / 2, q, z) + nrm * (0.2 + r.uniform(-0.03, 0.05))
            p.box(mat, (L / rows * 1.32, s - 0.08, 0.24), pos, rz=rz, ry=th + r.uniform(-0.015, 0.015))
            a += s
    mid = world((a0 + a1) / 2, (e + g) / 2, (ze + zg) / 2)
    if lining:
        p.box("Plank", (L, a1 - a0, 0.1), mid - nrm * 0.06, rz=rz, ry=th)
    if fascia:
        p.box("Timber", (0.4, a1 - a0, 0.5) if axis == "y" else (a1 - a0, 0.4, 0.5), world((a0 + a1) / 2, e, ze - 0.05), bevel=0.05)
    if collide:
        p.solid((L, a1 - a0, 0.45), mid + nrm * 0.15, rz, th)


def fb_ridge(p, r, axis, a0, a1, q, z):
    if axis == "x":
        p.beam("Iron", (a0, q, z + 0.45), (a1, q, z + 0.45), 0.45, 0.4)
    else:
        p.beam("Iron", (q, a0, z + 0.45), (q, a1, z + 0.45), 0.45, 0.4)
    a = a0
    while a < a1 - 0.3:
        s = min(r.uniform(1.6, 2.4), a1 - a)
        pos = (a + s / 2, q, z + 0.72) if axis == "x" else (q, a + s / 2, z + 0.72)
        size = (s - 0.06, 0.8, 0.32) if axis == "x" else (0.8, s - 0.06, 0.32)
        p.box("StoneDark", size, pos, bevel=0.08)
        a += s


def fb_gable(p, r, mat, W, zb, zs, apex, t, courses=True, collide=True):
    """gable over wall W from zb to the roof line: heights zs = (at u 0, at apex, at u L)"""
    L = W.L
    pts = [(0, zb), (L, zb), (L, zs[2]), (apex, zs[1]), (0, zs[0])]
    vs = [W.at(u, v, z) for v in (-t * 0.36, t * 0.36) for u, z in pts]
    fs = [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[k, (k + 1) % 5, (k + 1) % 5 + 5, k + 5] for k in range(5)]
    p.add("StoneDark" if courses else mat, vs, fs)

    def span(z):
        ul = 0.0 if z <= zs[0] else apex * (z - zs[0]) / (zs[1] - zs[0])
        ur = L if z <= zs[2] else apex + (L - apex) * (zs[1] - z) / (zs[1] - zs[2])
        return ul, ur

    if courses:
        z = zb
        while z < zs[1] - 0.45:
            h = min(r.uniform(0.95, 1.35), zs[1] - z)
            ul, ur = span(z + h)
            if ur - ul < 0.7:
                break
            u = ul
            while u < ur - 0.05:
                w = min(r.uniform(1.7, 3.2), ur - u)
                if ur - u - w < 0.55:
                    w = ur - u
                p.box(mat, (w - 0.07, t + r.uniform(-0.05, 0.1), h - 0.07), W.at(u + w / 2, r.uniform(-0.04, 0.04), z + h / 2),
                      rz=W.ang, bevel=0.1, jitter=0.03, rng=r)
                u += w
            z += h
    if collide:
        H = zs[1] - zb
        for k in range(3):
            z0, z1 = zb + H * k / 3, zb + H * (k + 1) / 3
            ul, ur = span(z1)
            if ur - ul > 0.3:
                p.solid((ur - ul, t + 0.1, z1 - z0), W.at((ul + ur) / 2, 0, (z0 + z1) / 2), rz=W.ang)


def fb_seal(p, mat, x0, x1, y0, y1, zb, zf, axis="x"):
    """closes the gap between a wall top zb and the roof plane zf over a wall strip"""
    quad = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    q = (lambda x, y: zf(y)) if axis == "x" else (lambda x, y: zf(x))
    vs = [Vector((x, y, zb)) for x, y in quad] + [Vector((x, y, q(x, y))) for x, y in quad]
    p.add(mat, vs, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])


def fb_stack(p, r, x, y, z0, z1, sx, sy, smoke=True):
    """masonry chimney stack with a cap and an ember mouth"""
    z = z0
    while z < z1 - 0.1:
        h = min(r.uniform(0.9, 1.2), z1 - z)
        p.box("StoneDark" if r.random() < 0.6 else "AshlarDark", (sx + r.uniform(-0.05, 0.08), sy + r.uniform(-0.05, 0.08), h - 0.05),
              (x + r.uniform(-0.04, 0.04), y, z + h / 2), bevel=0.13, jitter=0.04, rng=r)
        z += h
    p.box("Ashlar", (sx + 0.6, sy + 0.6, 0.45), (x, y, z1 + 0.22), bevel=0.1)
    p.box("StoneDark", (sx - 0.2, sy - 0.2, 0.5), (x, y, z1 + 0.65), bevel=0.08)
    p.box("Glow", (sx - 0.9, sy - 0.9, 0.12), (x, y, z1 + 0.92))
    p.solid((sx, sy, z1 + 0.9 - z0), (x, y, (z0 + z1 + 0.9) / 2))
    if smoke:
        p.smoke.append((x, y, z1 + 1.6))


def fb_hang(p, x, y, z, ceil, s=0.7):
    ilantern(p, (x, y, z), s, max(0.0, ceil - z - 1.1 * s))


def fb_wall_lamp(p, x, y, z, rz, out=1.3, s=0.6):
    """(x, y) on the wall face; rz = facing out"""
    at = fb_at(x, y, rz)
    p.box("Iron", (0.5, 0.16, 1.0), at(0, -0.08, z), rz=rz)
    p.beam("Iron", at(0, -0.1, z + 0.35), at(0, -out - 0.1, z + 0.35), 0.14)
    p.beam("Iron", at(0, -0.1, z - 0.35), at(0, -out * 0.7, z + 0.3), 0.09)
    p.box("Iron", (0.06, 0.06, 0.3), at(0, -out, z + 0.15))
    ilantern(p, tuple(at(0, -out, z - 0.62)), s, 0.0)


def fb_sign(p, x, y, z, rz, out=2.4):
    """iron bracket sign with a sword on its plate, hung from a wall point; rz = facing out"""
    at = fb_at(x, y, rz)
    p.beam("Iron", at(0, -0.1, z), at(0, -out, z), 0.18)
    p.beam("Iron", at(0, -0.1, z - 1.1), at(0, -out * 0.75, z - 0.05), 0.12)
    for k in range(5):
        a = k / 4 * math.pi
        p.box("Iron", (0.08, 0.3, 0.08), at(0, -out * 0.45 + math.cos(a) * 0.4, z - 0.45 + math.sin(a) * 0.35), rz=rz)
    p.box("Iron", (0.12, 2.0, 1.4), at(0, -out + 0.95, z - 1.1), rz=rz, bevel=0.04)
    p.box("Brass", (0.16, 2.1, 0.12), at(0, -out + 0.95, z - 0.4), rz=rz)
    for f in (-1, 1):
        sword(p, at(f * 0.12, -out + 0.95, z - 1.72), Vector((0, 0, 1)), Vector((math.sin(rz), -math.cos(rz), 0)), 1.6, 0.16, gem=True)
    for k in (-1, 1):
        p.beam("Iron", at(0, -out + 0.95 + k * 0.8, z - 0.4), at(0, -out + 0.95 + k * 0.8, z), 0.05)


def fb_table(p, x, y, top, sx, sy, rz=0.0, cups=True):
    at = fb_at(x, y, rz)
    p.box("Plank", (sx, sy, 0.24), at(0, 0, top + 1.55), rz=rz, bevel=0.06)
    for a in (-1, 1):
        for b in (-1, 1):
            p.box("Timber", (0.28, 0.28, 1.45), at(a * (sx / 2 - 0.32), b * (sy / 2 - 0.32), top + 0.72), rz=rz)
    p.box("Timber", (sx - 0.6, 0.18, 0.24), at(0, 0, top + 0.45), rz=rz)
    p.solid((sx, sy, 1.67), at(0, 0, top + 0.835), rz=rz)
    if cups:
        for lx, ly in ((-sx * 0.25, sy * 0.15), (sx * 0.2, -sy * 0.2)):
            q = at(lx, ly, top + 1.67)
            p.tube("Brass", [q, q + Vector((0, 0, 0.42))], [0.17, 0.2], 8)
        q = at(sx * 0.05, sy * 0.1, top + 1.67)
        p.tube("Plank", [q, q + Vector((0, 0, 0.14))], [0.45, 0.48], 9)
        q = at(-sx * 0.05, -sy * 0.18, top + 1.67)
        p.box("Sail", (0.15, 0.15, 0.36), q + Vector((0, 0, 0.18)))
        p.box("Glow", (0.12, 0.12, 0.16), q + Vector((0, 0, 0.44)))


def fb_bench(p, x, y, top, L, rz=0.0, face=None, seats=True):
    """seat 1.0 above the floor along local X; face = sitter facing (mark rz)"""
    at = fb_at(x, y, rz)
    p.box("Plank", (L, 0.95, 0.22), at(0, 0, top + 0.92), rz=rz, bevel=0.05)
    for a in (-1, 1):
        p.box("Timber", (0.24, 0.8, 0.84), at(a * (L / 2 - 0.3), 0, top + 0.42), rz=rz)
    p.box("Timber", (L - 0.6, 0.14, 0.18), at(0, 0, top + 0.35), rz=rz)
    p.solid((L, 0.95, 1.03), at(0, 0, top + 0.515), rz=rz)
    if seats:
        n = max(1, int(L / 1.5))
        for k in range(n):
            q = at(-L / 2 + L * (k + 0.5) / n, 0, top + 1.03)
            p.mark("Seat", round(q.x, 3), round(q.y, 3), round(q.z, 3), rz if face is None else face)


def fb_chair(p, x, y, top, face):
    """armchair; face = direction the sitter looks (mark convention)"""
    rz = face
    at = fb_at(x, y, rz)
    p.box("Plank", (1.2, 1.2, 0.22), at(0, 0, top + 0.95), rz=rz, bevel=0.05)
    p.box("Cloth", (1.0, 1.0, 0.16), at(0, 0.02, top + 1.12), rz=rz, bevel=0.05)
    for a in (-0.48, 0.48):
        p.box("Timber", (0.2, 0.2, 0.92), at(a, -0.46, top + 0.46), rz=rz)
        p.box("Timber", (0.2, 0.2, 2.4), at(a, 0.48, top + 1.2), rz=rz)
        p.box("Timber", (0.18, 1.1, 0.16), at(a, 0, top + 1.6), rz=rz)
    for zz in (1.6, 2.1):
        p.box("Plank", (1.1, 0.14, 0.26), at(0, 0.5, top + zz), rz=rz)
    p.solid((1.2, 1.2, 1.05), at(0, 0, top + 0.525), rz=rz)
    q = at(0, 0, top + 1.2)
    p.mark("Seat", round(q.x, 3), round(q.y, 3), round(q.z, 3), face)


def fb_bed(p, x, y, top, rz=0.0, cover="Cloth"):
    """3.9 long along local X, headboard at +X"""
    at = fb_at(x, y, rz)
    p.box("Plank", (3.9, 2.3, 0.4), at(0, 0, top + 0.55), rz=rz, bevel=0.05)
    for a in (-1.8, 1.8):
        for b in (-0.98, 0.98):
            hh = 2.1 if a > 0 else 1.3
            p.box("Timber", (0.3, 0.3, hh), at(a, b, top + hh / 2), rz=rz)
    p.box("Plank", (0.2, 2.0, 1.1), at(1.85, 0, top + 1.45), rz=rz, bevel=0.04)
    p.box("Sail", (3.6, 2.05, 0.35), at(0, 0, top + 0.92), rz=rz, bevel=0.1)
    p.box(cover, (2.5, 2.2, 0.24), at(-0.6, 0, top + 1.15), rz=rz, bevel=0.08)
    p.box("Sail", (0.8, 1.6, 0.32), at(1.3, 0, top + 1.22), rz=rz, bevel=0.12)
    p.solid((3.9, 2.3, 1.2), at(0, 0, top + 0.6), rz=rz)


def fb_chest(p, x, y, top, rz=0.0):
    at = fb_at(x, y, rz)
    p.box("Plank", (1.8, 1.1, 0.9), at(0, 0, top + 0.45), rz=rz, bevel=0.06)
    p.box("Timber", (1.88, 1.18, 0.22), at(0, 0, top + 0.96), rz=rz, bevel=0.08)
    for a in (-0.6, 0.6):
        p.box("Iron", (0.14, 1.2, 1.05), at(a, 0, top + 0.52), rz=rz)
    p.box("Brass", (0.3, 0.1, 0.3), at(0, -0.58, top + 0.75), rz=rz)
    p.solid((1.8, 1.1, 1.07), at(0, 0, top + 0.535), rz=rz)


def fb_crate(p, x, y, top, s=1.4, rz=0.0, collide=True):
    p.box("Plank", (s, s, s), (x, y, top + s / 2), rz=rz, bevel=0.05)
    at = fb_at(x, y, rz)
    for zz in (0.1, s - 0.1):
        p.box("Timber", (s + 0.08, s + 0.08, 0.18), (x, y, top + zz), rz=rz)
    for a in (-1, 1):
        p.beam("Timber", at(-s / 2, a * (s / 2 + 0.03), top + 0.2), at(s / 2, a * (s / 2 + 0.03), top + s - 0.2), 0.16)
    if collide:
        p.solid((s, s, s), (x, y, top + s / 2), rz=rz)


def fb_barrel(p, x, y, top, s=0.8, collide=True):
    p.tube("Plank", [(x, y, top), (x, y, top + 0.55 * s), (x, y, top + 1.5 * s), (x, y, top + 2.45 * s), (x, y, top + 3 * s)],
           [0.95 * s, 1.14 * s, 1.22 * s, 1.14 * s, 0.95 * s], 10)
    for zz in (0.45, 2.35):
        p.tube("Iron", [(x, y, top + zz * s), (x, y, top + (zz + 0.2) * s)], [1.19 * s, 1.19 * s], 10)
    if collide:
        p.solid((2.3 * s, 2.3 * s, 3 * s), (x, y, top + 1.5 * s))


def fb_rug(p, x, y, top, sx, sy, rz=0.0):
    p.box("Cloth", (sx, sy, 0.05), (x, y, top + 0.03), rz=rz)
    p.box("Sail", (sx - 0.4, sy - 0.4, 0.05), (x, y, top + 0.05), rz=rz)
    p.box("ClothBlue", (sx - 1.1, sy - 1.1, 0.05), (x, y, top + 0.065), rz=rz)
    k = min(sx, sy) * 0.28
    p.box("Gold", (k, k, 0.05), (x, y, top + 0.08), rz=rz + math.pi / 4)


def fb_shelf(p, r, x, y, top, width, rz, h=3.4, kind="jars"):
    """standing shelf unit, back on the wall at (x, y), front facing rz"""
    at = fb_at(x, y, rz)
    for sx in (-1, 1):
        p.box("Timber", (0.18, 0.78, h), at(sx * width / 2, -0.39, top + h / 2), rz=rz)
    p.box("Plank", (width, 0.08, h), at(0, -0.04, top + h / 2), rz=rz)
    levels = (0.3, 1.3, 2.3, 3.3)
    for i, zz in enumerate(levels):
        p.box("Plank", (width + 0.1, 0.76, 0.12), at(0, -0.39, top + zz), rz=rz)
        if i == 3:
            break
        u = -width / 2 + 0.35
        while u < width / 2 - 0.35:
            k = r.random()
            base = at(u, -0.4, top + zz + 0.06)
            if kind == "jars" and k < 0.45:
                hh = r.uniform(0.4, 0.7)
                p.tube(r.choice(["Brass", "Plank", "Stone"]), [base, base + Vector((0, 0, hh * 0.7)), base + Vector((0, 0, hh))], [0.22, 0.24, 0.12], 8)
                u += 0.55
            elif kind == "goods" and k < 0.5:
                p.box(r.choice(["Iron", "Steel", "Gold"]), (0.7, 0.3, 0.22), base + Vector((0, 0, 0.11)), rz=rz + r.uniform(-0.2, 0.2), bevel=0.04)
                p.box(r.choice(["Iron", "Steel"]), (0.7, 0.3, 0.22), base + Vector((0, 0, 0.33)), rz=rz + r.uniform(-0.2, 0.2), bevel=0.04)
                u += 0.8
            else:
                hh = r.uniform(0.45, 0.8)
                p.box(r.choice(["Cloth", "ClothBlue", "Sail", "Timber", "Plank"]), (0.22, 0.5, hh), base + Vector((0, 0, hh / 2)), rz=rz + r.uniform(-0.15, 0.15))
                u += 0.3
    p.solid((width + 0.1, 0.8, h), at(0, -0.4, top + h / 2), rz=rz)


def fb_hearth(p, r, x, y, top, rz, ceil, fire=True, light=True):
    """wall fireplace; (x, y) on the wall face, rz = facing into the room"""
    at = fb_at(x, y, rz)
    for sx in (-1, 1):
        for k in range(3):
            p.box("Stone", (0.75, 1.15, 0.78), at(sx * 1.4, -0.58, top + 0.4 + k * 0.8), rz=rz, bevel=0.1, jitter=0.03, rng=r)
    p.box("StoneDark", (2.2, 0.3, 2.3), at(0, -0.15, top + 1.15), rz=rz)
    p.box("Cobble", (3.8, 1.8, 0.14), at(0, -0.85, top + 0.07), rz=rz, bevel=0.04)
    p.box("Timber", (4.0, 1.45, 0.36), at(0, -0.62, top + 2.58), rz=rz, bevel=0.07)
    hh = ceil - top - 2.76
    if hh > 0.1:
        p.box("StoneDark", (3.2, 1.1, hh), at(0, -0.5, top + 2.76 + hh / 2), rz=rz, bevel=0.1)
    for lx, a in ((-0.3, 0.25), (0.3, -0.3)):
        p.beam("Bark", at(lx - a, -0.45, top + 0.3), at(lx + a, -0.85, top + 0.42), 0.28)
    p.box("Coals", (1.6, 0.9, 0.18), at(0, -0.55, top + 0.2), rz=rz)
    if fire:
        for lx, s in ((-0.4, 0.6), (0.05, 1.0), (0.45, 0.5)):
            p.box("Glow", (0.3, 0.3, s), at(lx, -0.6, top + 0.35 + s / 2), rz=rz + 0.5)
        p.fires.append(tuple(at(0, -0.6, top + 0.8)))
    if light:
        p.lights.append(tuple(at(0, -1.4, top + 1.5)))
    for lx, m in ((-1.2, "Brass"), (0.9, "Plank"), (1.4, "Stone")):
        q = at(lx, -0.6, top + 2.76)
        p.tube(m, [q, q + Vector((0, 0, 0.5))], [0.2, 0.15], 8)
    p.solid((4.0, 1.25, 2.8), at(0, -0.62, top + 1.4), rz=rz)


def fb_shield(p, c, n, rad=0.75, mat="Cloth"):
    p.tube(mat, [c + n * 0.06, c + n * 0.16], [rad, rad * 0.95], 12)
    p.tube("Brass", [c + n * 0.02, c + n * 0.08], [rad + 0.08, rad + 0.08], 12)
    p.tube("Iron", [c + n * 0.16, c + n * 0.3], [rad * 0.3, rad * 0.18], 8)


def fb_swords(p, x, y, z, rz, L=3.4, mat="Cloth"):
    """crossed swords over a shield on a wall; rz = facing out of the wall"""
    n = Vector((math.sin(rz), -math.cos(rz), 0))
    t = Vector((math.cos(rz), math.sin(rz), 0))
    c = Vector((x, y, z))
    for s in (-1, 1):
        up = (Vector((0, 0, 1)) + t * s * 0.8).normalized()
        side = up.cross(n).normalized()
        sword(p, c - up * L * 0.5 + n * (0.1 + 0.06 * s), up, side, L, 0.26, gem=False)
    fb_shield(p, c + n * 0.18, n, 0.75, mat)


def fb_tools(p, x, y, z, rz, w=2.4):
    """wall board of hammers and tongs; (x, y) on the wall, rz facing out"""
    at = fb_at(x, y, rz)
    p.box("Plank", (w, 0.12, 1.8), at(0, -0.06, z), rz=rz)
    p.box("Timber", (w + 0.2, 0.22, 0.2), at(0, -0.15, z + 0.7), rz=rz)
    for k in range(int(w / 0.55)):
        u = -w / 2 + 0.35 + k * 0.55
        if k % 2:
            p.beam("Timber", at(u, -0.25, z + 0.65), at(u, -0.25, z - 0.6), 0.1)
            p.box("Iron", (0.45, 0.2, 0.25), at(u, -0.25, z - 0.65), rz=rz)
        else:
            p.beam("Iron", at(u - 0.08, -0.25, z + 0.65), at(u - 0.12, -0.25, z - 0.7), 0.07)
            p.beam("Iron", at(u + 0.08, -0.25, z + 0.65), at(u + 0.12, -0.25, z - 0.7), 0.07)


def fb_heap(p, r, x, y, top, rad, mats, n=26, collide=True):
    """ore heap of chunky blocks"""
    for k in range(n):
        a = r.uniform(0, math.tau)
        d = rad * math.sqrt(r.random())
        s = r.uniform(0.45, 0.95) * (1.25 - d / rad * 0.5)
        hz = (rad - d) * 0.55
        p.box(mats[k % len(mats)], (s * r.uniform(0.9, 1.4), s, s * 0.8), (x + math.cos(a) * d, y + math.sin(a) * d, top + hz + s * 0.25),
              rz=r.uniform(0, 3), rx=r.uniform(-0.4, 0.4), bevel=0.07)
    if collide:
        p.solid((rad * 1.6, rad * 1.6, rad * 0.45), (x, y, top + rad * 0.22))
        p.solid((rad * 0.9, rad * 0.9, rad * 0.6), (x, y, top + rad * 0.3))


def fb_crystal(p, r, x, y, top, size, count=5):
    for k in range(count):
        a = r.uniform(0, math.tau)
        lean = r.uniform(0.1, 0.6) * (k > 0)
        L = size * r.uniform(1.0, 2.2) * (1.3 if k == 0 else 1.0)
        rad = size * r.uniform(0.18, 0.3)
        base = Vector((x + math.cos(a) * r.uniform(0, size * 0.4), y + math.sin(a) * r.uniform(0, size * 0.4), top))
        axis = Vector((math.cos(a) * math.sin(lean), math.sin(a) * math.sin(lean), math.cos(lean)))
        side = axis.orthogonal().normalized()
        other = axis.cross(side)
        ring0 = [base + (side * math.cos(j / 6 * math.tau) + other * math.sin(j / 6 * math.tau)) * rad * 0.8 for j in range(6)]
        ring1 = [base + axis * L * 0.78 + (side * math.cos(j / 6 * math.tau) + other * math.sin(j / 6 * math.tau)) * rad for j in range(6)]
        faces = [[5, 4, 3, 2, 1, 0]]
        for j in range(6):
            nn = (j + 1) % 6
            faces.append([j, nn, 6 + nn, 6 + j])
            faces.append([6 + j, 6 + nn, 12])
        p.add("Crystal", ring0 + ring1 + [base + axis * L], faces)


def fb_forge_hall():
    p = FSPiece("FForgeHall")
    r = random.Random(611)
    X0, X1, Y0, Y1, T = -10.0, 10.0, -5.3, 6.5, 1.2
    Z1, ZW = 6.2, 11.2
    YF, ZR, SF, SB = -1.6, 16.0, 0.7, 0.56

    def roofz(y):
        return ZR - (YF - y) * SF if y < YF else ZR - (y - YF) * SB

    a, c, d = X0 + T / 2, Y0 + T / 2, Y1 - T / 2
    ix0, ix1, iy0, iy1 = X0 + T, X1 - T, Y0 + T, Y1 - T
    AW, AS, AR = 3.6, 4.4, 1.0
    FX = -3.4

    walls = fb_shell(p, r, X0, X1, Y0, Y1, -1.5, Z1, T, [None, "Stone", "Stone", "Stone"], ch=(1.15, 1.6), bw=(2.4, 3.9))
    front = walls[0]
    fh = [(-AW - a, AW - a, 0.0, AS + AR), (-7.2 - a - 0.7, -7.2 - a + 0.7, 2.0, 4.2), (7.2 - a - 0.7, 7.2 - a + 0.7, 2.0, 4.2)]
    ashlar(p, r, "Ashlar", front, -1.5, Z1 - 0.3, T, fh, ch=(1.15, 1.6), bw=(2.4, 3.9), back="StoneDark")
    fb_arch(p, r, front, -a, AS, AW, AR, T, AS + AR)
    for s in (-1, 1):
        z = 0.0
        while z < AS - 0.1:
            h = min(r.uniform(1.0, 1.4), AS - z)
            p.box("AshlarDark", (1.0 + r.uniform(0, 0.4), T + 0.3, h - 0.06), front.at(-a + s * (AW + 0.45), -0.1, z + h / 2), rz=front.ang, bevel=0.12, jitter=0.03, rng=r)
            z += h
    for x in (-7.2, 7.2):
        fb_window(p, r, front, x - a, 2.0, 1.4, 2.2, hood=True, t=T)
    upper_holes = {2: [(9.4 - 4.0 - 0.8, 9.4 - 4.0 + 0.8, 7.6, 9.8), (9.4 + 5.6 - 0.8, 9.4 + 5.6 + 0.8, 7.6, 9.8)]}
    up = fb_shell(p, r, X0, X1, Y0, Y1, Z1, ZW, T, [None, "Stone", "Stone", "Stone"], upper_holes, ch=(1.15, 1.6), bw=(2.4, 3.9))
    for u0, u1, z0, z1 in upper_holes[2]:
        fb_window(p, r, up[2], (u0 + u1) / 2, z0, u1 - u0, z1 - z0, hood=False, t=T)
    fb_band(p, r, X0, X1, Y0, Y1, Z1 - 0.1, h=0.5, out=0.2)
    for x, ya, yb in ((a, d, c), (-a, c, d)):
        W = Wall((x, ya), (x, yb))
        apex = abs(YF - ya)
        fb_gable(p, r, "Stone", W, ZW, (roofz(ya) - 0.15, ZR - 0.15, roofz(yb) - 0.15), apex, T)
    fb_seal(p, "StoneDark", X0, X1, d - T / 2, Y1, ZW, lambda y: roofz(y) - 0.12)
    fb_slope(p, r, "Slate", "x", X0 - 0.35, X1 + 0.35, -6.9, roofz(-6.9), YF, ZR)
    fb_slope(p, r, "Slate", "x", X0 - 0.35, X1 + 0.35, 6.9, roofz(6.9), YF, ZR)
    fb_ridge(p, r, "x", X0 - 0.35, X1 + 0.35, YF, ZR)
    fb_flags(p, r, ix0, ix1, iy0, iy1, FB_F0)
    fb_flags(p, r, -AW, AW, Y0, iy0, FB_F0)
    p.box("Cobble", (2 * AW + 1.2, 0.8, 0.3), (0, Y0 - 0.4, 0.0), bevel=0.08)
    p.solid((2 * AW + 1.2, 0.8, 0.3), (0, Y0 - 0.4, 0.0))
    p.mark("Door", 0.0, Y0 - 0.6, 0.0, 0.0)
    fy = iy1 - 1.55
    p.box("StoneDark", (6.4, 3.1, 1.0), (FX, fy, 0.8), bevel=0.14, jitter=0.03, rng=r)
    for s in (-1, 1):
        for k in range(3):
            p.box("Ashlar", (1.3, 3.0, 0.95), (FX + s * 2.55, fy, 1.78 + k * 0.97), bevel=0.12, jitter=0.04, rng=r)
    p.box("Coals", (3.8, 0.25, 2.7), (FX, iy1 - 0.15, 2.65))
    for k in range(4):
        p.box("Magma", (r.uniform(0.5, 1.1), 0.12, 0.14), (FX + r.uniform(-1.3, 1.3), iy1 - 0.3, r.uniform(1.8, 3.4)), ry=r.uniform(-0.5, 0.5))
    p.box("Coals", (3.7, 2.6, 0.3), (FX, fy, 1.45))
    for k in range(7):
        p.box("Glow", (r.uniform(0.4, 0.8), r.uniform(0.4, 0.8), r.uniform(0.3, 0.7)), (FX + r.uniform(-1.4, 1.4), fy + r.uniform(-0.8, 0.8), 1.75),
              rz=r.uniform(0, 3), ry=r.uniform(-0.4, 0.4))
    p.box("Ember", (3.4, 0.12, 0.12), (FX, fy - 1.5, 1.35))
    p.box("AshlarDark", (6.9, 3.5, 1.1), (FX, fy - 0.1, 4.75), bevel=0.15, jitter=0.03, rng=r)
    p.box("Iron", (3.9, 0.3, 0.3), (FX, fy - 1.45, 4.08))
    p.box("StoneDark", (5.6, 3.0, 0.8), (FX, fy + 0.1, 5.6), bevel=0.12)
    for k in range(7):
        p.box("Rune", (0.32, 0.1, 0.32), (FX - 2.4 + k * 0.8, fy - 1.9, 4.75), ry=0.785)
    p.fires.append((FX, fy, 2.0))
    p.lights.append((FX, fy - 2.4, 2.6))
    p.solid((6.9, 3.5, 5.9), (FX, fy - 0.1, 3.25))
    bx, by = -7.6, 4.2
    p.box("Plank", (2.0, 2.0, 0.22), (bx, by, 1.45), ry=0.12, bevel=0.04)
    p.box("Plank", (2.0, 2.0, 0.22), (bx, by, 2.45), ry=-0.12, bevel=0.04)
    p.box("Cloth", (1.7, 1.8, 0.9), (bx, by, 1.95))
    p.box("Timber", (0.4, 0.4, 1.2), (bx - 0.5, by, 0.9))
    p.box("Timber", (0.4, 0.4, 1.2), (bx + 0.5, by, 0.9))
    p.beam("Brass", (bx + 1.0, by, 1.95), (FX - 3.3, fy, 1.6), 0.3)
    p.beam("Timber", (bx - 1.0, by, 2.6), (bx - 1.0, by - 1.4, 3.6), 0.16)
    p.solid((2.2, 2.2, 2.6), (bx, by, 1.6))
    fb_tools(p, 0.6, iy1, 3.0, math.pi, 2.0)
    fb_tools(p, ix0, -2.6, 3.6, -math.pi / 2, 2.2)
    SW = 3.2
    fb_stair(p, r, ix1 - SW / 2, -2.6, 1, 4.0, FB_F0, 3.25, SW, base=0.0, rails=(1,), rail_from=1.0)
    fb_block(p, r, ix1 - SW, ix1, 1.4, iy1, 0.0, 3.25)
    fb_stair(p, r, ix1 - SW, iy1 - SW / 2, 2, 4.0, 3.25, Z1, SW, base=0.0, rails=(1,), rail_from=0.3)
    fb_rail(p, (ix1 - SW, 1.4), (ix1 - SW, iy1 - SW), 3.25, mat="Iron")
    for x0, x1, y0, y1 in ((-8.8, 8.8, YF - 0.3, 0.2), (-8.8, 5.6, 0.2, 2.1), (-8.8, 1.6, 2.1, iy1)):
        fb_boards(p, r, x0, x1, y0, y1, Z1, joists=False)
    fb_boards(p, r, ix0, ix1, iy0, YF - 0.3, Z1, joists=False)
    fb_boards(p, r, X0 + 0.2, X1 - 0.2, -6.5, Y0, Z1, joists=False)
    for y in (-3.4, -1.0, 1.2, 3.4):
        x1 = ix1 if y < 0.2 else (5.6 if y < 2.1 else 1.6)
        p.box("Timber", (x1 - ix0, 0.55, 0.5), ((ix0 + x1) / 2, y, Z1 - 0.62), bevel=0.05)
    fb_rail(p, (5.6, 0.2), (ix1, 0.2), Z1)
    fb_rail(p, (5.6, 0.2), (5.6, 2.1), Z1)
    for x in (-9.2, -6.6, -4.9, 4.9, 6.6, 9.2):
        for k, (dy, zz, hh) in enumerate(((0.45, 5.05, 0.5), (0.85, 5.45, 0.4))):
            p.box("AshlarDark", (0.9, dy * 2, hh), (x, Y0 - dy + 0.05, zz), bevel=0.08)
    for k in range(13):
        x = -9.6 + k * 1.6
        p.box("Timber", (0.4, 1.3, 0.4), (x, -5.95, 5.72))
    p.box("Timber", (20.0, 0.55, 0.6), (0, -6.3, 5.6), bevel=0.06)
    fb_rail(p, (-9.8, -6.3), (9.8, -6.3), Z1, h=1.7)
    for s in (-1, 1):
        fb_rail(p, (s * 9.8, -6.3), (s * 9.8, Y0), Z1, h=1.7)
    for x in (-9.6, -4.8, 0.0, 4.8, 9.6):
        zt = roofz(-6.3)
        p.box("Timber", (0.55, 0.55, zt - Z1), (x, -6.3, (Z1 + zt) / 2), bevel=0.06)
        p.beam("Timber", (x - 0.9 if x > -9 else x, -6.3, zt - 1.0), (x + 0.9 if x < 9 else x, -6.3, zt - 1.0), 0.3)
        p.solid((0.6, 0.6, zt - Z1 - 1.8), (x, -6.3, Z1 + 1.8 + (zt - Z1 - 1.8) / 2))
    p.box("Timber", (20.4, 0.6, 0.6), (0, -6.3, roofz(-6.3) - 0.35), bevel=0.06)
    SP = Wall((ix0, YF), (ix1, YF))
    sh = [(-2.6 - ix0, 0.6 - ix0, Z1, Z1 + 4.7), (-6.4 - ix0 - 0.8, -6.4 - ix0 + 0.8, Z1 + 1.2, Z1 + 3.6),
          (3.6 - ix0 - 0.8, 3.6 - ix0 + 0.8, Z1 + 1.2, Z1 + 3.6), (-4.0 - ix0 - 0.7, -4.0 - ix0 + 0.7, 12.0, 13.6), (4.0 - ix0 - 0.7, 4.0 - ix0 + 0.7, 12.0, 13.6)]
    ZS = ZR - 0.55
    fb_frame(p, r, SP, Z1, ZS, 0.6, sh)
    for h in sh[1:]:
        fb_pane(p, SP, (h[0] + h[1]) / 2, h[2], h[1] - h[0], h[3] - h[2], 0.6)
    fb_seal(p, "Timber", ix0, ix1, YF - 0.35, YF + 0.35, ZS, lambda y: roofz(y) - 0.12)
    sword(p, (6.9, YF - 0.5, Z1 + 0.6), Vector((0, 0, 1)), Vector((1, 0, 0)), 7.2, 0.55, gem=True)
    for k in range(10):
        an = k / 10 * math.tau
        p.box("Rune", (0.36, 0.1, 0.36), (6.9 + math.cos(an) * 1.35, YF - 0.42, Z1 + 0.6 + 7.2 * 0.72 + math.sin(an) * 1.35), ry=-an)
    for s in (-1, 1):
        p.box("Plank", (1.6, 0.25, 4.5), (-1.0 + s * 2.4, YF + 0.9, Z1 + 2.35), rz=s * 0.5)
    by0 = iy1 - 1.2
    z = Z1
    while z < roofz(by0) - 0.2:
        h = min(r.uniform(1.0, 1.3), roofz(by0) - z)
        p.box("StoneDark", (2.8, 1.25, h - 0.05), (FX, iy1 - 0.6, z + h / 2), bevel=0.1, jitter=0.03, rng=r)
        z += h
    p.solid((2.8, 1.2, roofz(by0) - Z1), (FX, iy1 - 0.6, (Z1 + roofz(by0)) / 2))
    fb_stack(p, r, FX, iy1 - 0.4, roofz(by0) - 0.6, ZR + 1.6, 2.6, 1.9)
    fb_hearth(p, r, FX, by0, Z1, 0.0, Z1 + 3.6, fire=True, light=True)
    fb_bed(p, -6.8, 3.75, Z1, math.pi, "Cloth")
    fb_bed(p, -6.8, 0.15, Z1, math.pi, "ClothBlue")
    fb_chest(p, -4.15, 3.75, Z1, math.pi / 2)
    fb_chest(p, -4.15, 0.15, Z1, math.pi / 2)
    fb_table(p, 3.2, 0.6, Z1, 1.8, 3.2)
    fb_bench(p, 1.45, 0.6, Z1, 3.0, math.pi / 2, face=math.pi / 2)
    fb_bench(p, 4.95, 0.6, Z1, 3.0, math.pi / 2, face=-math.pi / 2)
    fb_chair(p, FX + 1.4, 1.6, Z1, math.pi)
    fb_rug(p, -2.0, 1.4, Z1, 4.2, 3.0)
    fb_shelf(p, r, -0.25, iy1, Z1, 2.6, 0.0)
    fb_swords(p, -6.8, iy1, Z1 + 3.4, 0.0)
    fb_hang(p, 3.2, 0.6, Z1 + 3.9, roofz(0.6) - 0.3, 0.7)
    fb_hang(p, -5.6, 1.95, Z1 + 3.9, roofz(1.95) - 0.3, 0.6)
    p.prop("FAnvil", FX, -0.3, FB_F0, 0.15)
    p.prop("FAnvil", 1.2, -1.7, FB_F0, -0.5)
    p.prop("FTrough", 3.4, 0.6, FB_F0, 0.0)
    p.prop("FGrind", -5.1, -2.5, FB_F0, 0.5)
    p.prop("FRack", -8.3, 0.7, FB_F0, math.pi / 2)
    p.prop("FCoal", -7.3, -2.9, FB_F0, 0.0)
    fb_hang(p, 1.6, -2.2, 4.4, Z1 - 0.45, 0.7)
    fb_hang(p, -6.0, -0.6, 4.4, Z1 - 0.45, 0.65)
    fb_wall_lamp(p, 5.0, Y0, 3.9, 0.0)
    fb_hang(p, -5.6, -4.6, 10.2, roofz(-4.6) - 0.3, 0.75)
    fb_sign(p, -5.4, Y0, 5.0, 0.0)
    p.mark("Npc", FX, -1.6, FB_F0, math.pi)
    p.mark("Npc", -6.6, 2.4, FB_F0, math.pi / 2)
    p.mark("Npc", 2.6, -3.0, FB_F0, math.pi * 0.75)
    p.mark("Npc", -1.6, -0.2, Z1, math.pi)
    return p


def fb_terrace():
    p = FSPiece("FTerrace")
    r = random.Random(612)
    X0, X1, Y0, Y1, T = -6.6, 3.0, -4.8, 5.4, 0.9
    Z1, Z2, ZE = 5.3, 10.4, 14.8
    JY = -5.4
    RX, S = -1.8, 1.25
    ZR = ZE + (RX - X0) * S

    def roofz(x):
        return ZR - abs(x - RX) * S

    a, b, c, d = X0 + T / 2, X1 - T / 2, Y0 + T / 2, Y1 - T / 2
    ix0, ix1, iy0, iy1 = X0 + T, X1 - T, Y0 + T, Y1 - T
    holes = {
        0: [(-3.4 - a, -0.2 - a, 0.0, 4.6), (1.1 - a - 0.6, 1.1 - a + 0.6, 2.0, 3.9), (-3.6 - a - 0.8, -3.6 - a + 0.8, 6.6, 9.0),
            (0.9 - a - 0.7, 0.9 - a + 0.7, 6.9, 9.1)],
        1: [(1.2 - c, 4.4 - c, Z1, Z1 + 4.6)],
        2: [(b + 3.0 - 0.7, b + 3.0 + 0.7, 2.0, 4.0), (b + 2.0 - 0.8, b + 2.0 + 0.8, 6.6, 8.8)],
    }
    walls = fb_shell(p, r, X0, X1, Y0, Y1, -1.5, Z2, T, ["Ashlar", "Stone", "Stone", "Stone"], holes, ch=(1.0, 1.45), bw=(1.9, 3.3))
    for i, hs in holes.items():
        for k, (u0, u1, z0, z1) in enumerate(hs):
            if z0 <= Z1 + 0.01 and (i == 1 or (i == 0 and k == 0)):
                continue
            fb_window(p, r, walls[i], (u0 + u1) / 2, z0, u1 - u0, z1 - z0, hood=(i == 0 and z0 > 5), t=T)
    fb_arch(p, r, walls[0], -1.8 - a, 3.6, 1.6, 1.0, T, 4.6, ring=0.6)
    fb_arch(p, r, walls[1], 2.8 - c, Z1 + 3.6, 1.6, 1.0, T, Z1 + 4.6, ring=0.6)
    fb_band(p, r, X0, X1, Y0, Y1, Z1 - 0.15, h=0.45, out=0.15)
    fy0 = JY
    fcs = [(X0 + 0.25, fy0 + 0.25), (X1 - 0.25, fy0 + 0.25), (X1 - 0.25, Y1 - 0.25), (X0 + 0.25, Y1 - 0.25)]
    fh = {0: [(-4.0 - fcs[0][0] - 0.75, -4.0 - fcs[0][0] + 0.75, Z2 + 1.2, Z2 + 3.4), (0.6 - fcs[0][0] - 0.75, 0.6 - fcs[0][0] + 0.75, Z2 + 1.2, Z2 + 3.4)],
          1: [(1.8 - fcs[1][1] - 0.7, 1.8 - fcs[1][1] + 0.7, Z2 + 1.3, Z2 + 3.3)],
          2: [(fcs[2][0] + 1.8 - 0.75, fcs[2][0] + 1.8 + 0.75, Z2 + 1.2, Z2 + 3.4)]}
    fws = []
    for i in range(4):
        W = Wall(fcs[i], fcs[(i + 1) % 4])
        fb_frame(p, r, W, Z2, ZE, 0.5, fh.get(i, ()))
        for u0, u1, z0, z1 in fh.get(i, ()):
            fb_pane(p, W, (u0 + u1) / 2, z0, u1 - u0, z1 - z0, 0.5)
        fws.append(W)
    for x, y in fcs:
        p.box("Timber", (0.6, 0.6, ZE - Z2 + 0.3), (x, y, (Z2 + ZE) / 2), bevel=0.06)
    for k in range(7):
        x = X0 + 0.5 + k * (X1 - X0 - 1.0) / 6
        p.box("Timber", (0.4, 1.0, 0.45), (x, Y0 - 0.25, Z2 - 0.2))
    p.box("Timber", (X1 - X0 + 0.2, 0.5, 0.5), (RX, JY + 0.3, Z2 - 0.1), bevel=0.05)
    for x in (X0 + 0.5, X1 - 0.5):
        p.beam("Timber", (x, Y0 + 0.05, Z2 - 1.6), (x, JY + 0.35, Z2 - 0.35), 0.3)
    fb_slope(p, r, "Slate", "y", JY - 0.3, Y1 + 0.3, X0 - 0.4, roofz(X0 - 0.4), RX, ZR, row=1.2)
    fb_slope(p, r, "Slate", "y", JY - 0.3, Y1 + 0.3, X1 + 0.4, roofz(X1 + 0.4), RX, ZR, row=1.2)
    fb_ridge(p, r, "y", JY - 0.3, Y1 + 0.3, RX, ZR)
    for W, yy in ((fws[0], fcs[0][1]), (fws[2], fcs[2][1])):
        apex = abs(RX - W.a.x)
        fb_gable(p, r, "Plaster", W, ZE, (roofz(W.a.x) - 0.15, ZR - 0.15, roofz(W.at(W.L).x) - 0.15), apex, 0.5, courses=False)
    for yy, f in ((fcs[0][1] - 0.32, -1), (fcs[2][1] + 0.32, 1)):
        p.box("Timber", (0.4, 0.22, ZR - ZE - 0.6), (RX, yy, (ZE + ZR - 0.6) / 2))
        p.box("Timber", (X1 - X0 - 0.6, 0.24, 0.4), (RX, yy, ZE + 0.2))
        p.box("Timber", (4.4, 0.24, 0.32), (RX, yy, ZE + 2.6))
        for s in (-1, 1):
            p.beam("Timber", (RX + s * 4.4, yy, ZE + 0.3), (RX + s * 0.25, yy, ZR - 1.4), 0.3, 0.24)
    p.box("Glow", (1.2, 0.12, 1.4), (RX, fcs[0][1] - 0.3, ZE + 3.8))
    for k in range(8):
        an = k / 8 * math.tau
        p.box("Rune", (0.3, 0.1, 0.3), (RX + math.cos(an) * 1.1, fcs[0][1] - 0.34, ZE + 3.8 + math.sin(an) * 1.1), ry=-an)
    for x0, x1 in ((X0, X0 + 0.5), (X1 - 0.5, X1)):
        fb_seal(p, "Plaster", x0, x1, JY, Y1, ZE, lambda x: roofz(x) - 0.12, axis="y")
    SX0, SX1 = X1, X1 + 3.6
    sw = 3.2
    fb_stair(p, r, SX0 + sw / 2, JY, 1, 1.0 - JY, 0.0, Z1, sw, base=-1.0, rails=(-1,), rail_from=0.9)
    fb_block(p, r, SX0, SX1, 1.0, Y1, -1.0, Z1)
    run = 1.0 - JY
    z = -1.0
    u = 0.0
    while u < run - 0.05:
        w = min(r.uniform(1.4, 2.2), run - u)
        if run - u - w < 0.6:
            w = run - u
        zt = (u + 0.2) / run * Z1 - 0.1
        if zt > z + 0.3:
            p.box("Ashlar", (0.45, w - 0.06, zt - z), (SX0 + sw + 0.2, JY + u + w / 2, (zt + z) / 2), bevel=0.08, jitter=0.03, rng=r)
            p.solid((0.45, w, zt - z), (SX0 + sw + 0.2, JY + u + w / 2, (zt + z) / 2))
        u += w
    ashlar(p, r, "Ashlar", Wall((SX1 - 0.25, 1.0), (SX1 - 0.25, Y1)), -1.0, Z1 - 0.25, 0.5, collide=False, ch=(0.9, 1.3), bw=(1.4, 2.4))
    ashlar(p, r, "Ashlar", Wall((SX1, Y1 - 0.25), (SX0, Y1 - 0.25)), -1.0, Z1 - 0.25, 0.5, collide=False, ch=(0.9, 1.3), bw=(1.4, 2.4))
    fb_rail(p, (SX1 - 0.25, 1.0), (SX1 - 0.25, Y1 - 0.25), Z1, mat="Iron")
    fb_rail(p, (SX1 - 0.25, Y1 - 0.25), (SX0 + 0.1, Y1 - 0.25), Z1, mat="Iron")
    fb_slope(p, r, "Slate", "y", 0.7, Y1 + 0.1, SX1 + 0.15, Z2 - 0.85, SX0, Z2 - 0.15, row=1.0, tile=(1.0, 1.8), lining=True)
    for y in (0.9, Y1 - 0.2):
        p.beam("Iron", (SX0, y, Z2 - 2.2), (SX1 - 0.4, y, Z2 - 0.65), 0.14)
    fb_wall_lamp(p, SX0, 0.55, Z1 + 3.4, math.pi / 2, out=1.0, s=0.55)
    for k in range(6):
        an = k / 6 * math.pi
        p.box("Rune", (0.26, 0.1, 0.26), (SX0 + 0.62, 2.8 + math.cos(an) * 1.25, Z1 + 5.05 + math.sin(an) * 0.35), rz=math.pi / 2, ry=0.785)
    p.mark("Door2", SX0 + 0.6 + 1.0, 2.8, Z1, math.pi / 2)
    sword(p, (SX0 + sw + 0.47, -2.2, 1.2), Vector((0, 0.62, 1)), Vector((0, 1, -0.62)), 4.8, 0.36, gem=True)
    fb_flags(p, r, ix0, ix1, iy0, iy1, FB_F0)
    fb_flags(p, r, -3.4, -0.2, Y0, iy0, FB_F0)
    p.box("Cobble", (4.0, 0.8, 0.3), (-1.8, Y0 - 0.4, 0.0), bevel=0.08)
    p.solid((4.0, 0.8, 0.3), (-1.8, Y0 - 0.4, 0.0))
    p.mark("Door", -1.8, Y0 - 0.6, 0.0, 0.0)
    for s in (-1, 1):
        p.box("Plank", (0.3, 1.6, 4.3), (-1.8 + s * 2.4, iy0 + 0.9, 2.45), rz=s * 0.35)
    fb_hearth(p, r, ix0, 0.5, FB_F0, -math.pi / 2, Z1 - 0.4)
    fb_table(p, -1.2, 1.3, FB_F0, 2.8, 1.6)
    fb_bench(p, -1.2, 0.05, FB_F0, 2.6, 0.0, face=math.pi)
    fb_bench(p, -1.2, 2.55, FB_F0, 2.6, 0.0, face=0.0)
    fb_shelf(p, r, -2.6, iy1, FB_F0, 2.6, 0.0)
    fb_barrel(p, 1.1, 3.6, FB_F0, 0.7)
    fb_barrel(p, 1.25, -2.9, FB_F0, 0.65)
    fb_crate(p, -4.8, 3.6, FB_F0, 1.3, 0.2)
    fb_rug(p, -1.2, 1.3, FB_F0, 4.4, 3.8)
    fb_hang(p, -1.2, 1.3, 3.5, Z1 - 0.4, 0.6)
    p.mark("Npc", 0.7, -1.4, FB_F0, -math.pi / 2)
    SX = 1.9
    fb_boards(p, r, ix0, ix1, iy0, iy1, Z1)
    fb_stair(p, r, SX, iy0 + 1.6, 2, 6.4, Z1, Z2, 3.2, rails=(-1,), rail_from=1.6, rail_mat="Timber", closed=(-1,))
    fb_hearth(p, r, ix0, 0.5, Z1, -math.pi / 2, Z2 - 0.4, fire=True, light=False)
    fb_table(p, -2.0, 2.6, Z1, 2.6, 1.6)
    fb_bench(p, -2.0, 1.4, Z1, 2.4, 0.0, face=math.pi)
    fb_bench(p, -2.0, 3.8, Z1, 2.4, 0.0, face=0.0)
    fb_chair(p, -3.6, -0.2, Z1, -math.pi * 0.6)
    fb_chest(p, 1.3, -0.1, Z1, -math.pi / 2)
    fb_rug(p, -1.6, 1.8, Z1, 4.6, 3.4)
    fb_swords(p, ix1, 0.0 - 0.2, Z1 + 2.9, math.pi / 2)
    fb_hang(p, -2.0, 2.6, Z1 + 3.4, Z2 - 0.4, 0.6)
    p.mark("Npc", 0.4, 2.8, Z1, -math.pi / 2)
    well = (SX - 6.4, 0.3)
    fx0, fx1, fy0, fy1 = X0 + 0.5, X1 - 0.5, JY + 0.5, Y1 - 0.5
    for x0, x1, y0, y1 in ((fx0, fx1, iy0 + 3.2, fy1), (fx0, well[0], fy0, iy0 + 3.2), (well[1], fx1, fy0, iy0 + 3.2), (well[0], well[1], fy0, iy0)):
        fb_boards(p, r, x0, x1, y0, y1, Z2, joists=False)
    fb_rail(p, (well[0] + 0.6, iy0 + 3.2), (well[1], iy0 + 3.2), Z2)
    fb_rail(p, (well[1], iy0), (well[1], iy0 + 3.2), Z2)
    fb_bed(p, 0.45, 3.6, Z2, 0.0, "Cloth")
    fb_bed(p, 0.45, 0.6, Z2, 0.0, "ClothBlue")
    fb_chest(p, -2.1, 3.6, Z2, math.pi / 2)
    fb_shelf(p, r, fx0, 3.2, Z2, 2.4, -math.pi / 2)
    fb_rug(p, -1.4, 2.0, Z2, 3.6, 3.0)
    for y in (-2.0, 2.2):
        p.box("Timber", (fx1 - fx0, 0.45, 0.45), (RX, y, ZE + 0.15))
    fb_hang(p, -1.6, 2.0, Z2 + 3.6, ZE - 0.1, 0.6)
    p.box("StoneDark", (1.2, 2.4, ZE - Z2), (fx0 + 0.6, 0.5, (Z2 + ZE) / 2), bevel=0.08)
    p.solid((1.2, 2.4, ZE - Z2), (fx0 + 0.6, 0.5, (Z2 + ZE) / 2))
    fb_stack(p, r, X0 + 1.4, 0.5, roofz(X0 + 1.4) - 0.8, ZR + 0.9, 1.9, 2.3)
    fb_wall_lamp(p, 0.75, Y0, 3.9, 0.0)
    fb_sign(p, -4.4, Y0, 5.0, 0.0, out=2.0)
    return p


def fb_shop():
    p = FSPiece("FShop")
    r = random.Random(613)
    X0, X1, Y0, Y1, T = -7.0, 7.0, -5.5, 5.5, 1.0
    Z1, ZE = 6.0, 10.8
    JY = -6.3
    YR, S = -0.4, 0.8
    ZR = ZE + 0.2 + (YR - JY) * S

    def roofz(y):
        return ZR - abs(y - YR) * S

    a, b, c, d = X0 + T / 2, X1 - T / 2, Y0 + T / 2, Y1 - T / 2
    ix0, ix1, iy0, iy1 = X0 + T, X1 - T, Y0 + T, Y1 - T
    holes = {0: [(-4.6 - a, -0.6 - a, 0.0, 5.0), (1.4 - a, 5.0 - a, 1.8, 4.6)]}
    walls = fb_shell(p, r, X0, X1, Y0, Y1, -1.5, Z1 - 0.3, T, ["Ashlar", "Stone", "Stone", "Stone"], holes, ch=(1.05, 1.5), bw=(2.0, 3.6))
    fb_arch(p, r, walls[0], -2.6 - a, 4.0, 2.0, 1.0, T, 5.0, ring=0.65)
    W0 = walls[0]
    opening(p, r, W0, 3.2 - a, 1.8, 3.6, 2.8, mat="StoneDark", pane=None, hood=False)
    p.box("Ashlar", (4.2, 1.8, 0.35), (3.2, Y0 + 0.2, 1.65), bevel=0.08)
    p.solid((4.2, 1.8, 0.35), (3.2, Y0 + 0.2, 1.65))
    for s in (-1, 1):
        p.box("Plank", (1.75, 0.18, 2.6), (3.2 + s * 2.75, Y0 - 0.6, 3.25), rz=s * 0.9)
    for k in range(3):
        x = 2.0 + k * 1.2
        p.box(["Gold", "Steel", "Iron"][k], (0.9, 0.35, 0.25), (x, Y0 - 0.25, 1.95), rz=0.2 * k, bevel=0.04)
    sword(p, (4.4, Y0 - 0.35, 1.85), Vector((0, 0.15, 1)), Vector((1, 0, 0)), 2.4, 0.2, gem=True)
    fcs = [(X0 + 0.25, JY + 0.25), (X1 - 0.25, JY + 0.25), (X1 - 0.25, Y1 - 0.25), (X0 + 0.25, Y1 - 0.25)]
    u0f = fcs[0][0]
    fh = {0: [(x - u0f - 0.8, x - u0f + 0.8, Z1 + 1.3, Z1 + 3.5) for x in (-4.4, 0.0, 4.4)],
          2: [(fcs[2][0] - x - 0.8, fcs[2][0] - x + 0.8, Z1 + 1.3, Z1 + 3.4) for x in (-3.0, 3.6)]}
    fws = []
    for i in range(4):
        W = Wall(fcs[i], fcs[(i + 1) % 4])
        fb_frame(p, r, W, Z1 - 0.3, ZE, 0.5, fh.get(i, ()))
        for u0, u1, z0, z1 in fh.get(i, ()):
            fb_pane(p, W, (u0 + u1) / 2, z0, u1 - u0, z1 - z0, 0.5)
        fws.append(W)
    for x, y in fcs:
        p.box("Timber", (0.6, 0.6, ZE - Z1 + 0.6), (x, y, (Z1 - 0.3 + ZE) / 2), bevel=0.06)
    for k in range(9):
        x = X0 + 0.5 + k * (X1 - X0 - 1.0) / 8
        p.box("Timber", (0.42, 1.0, 0.45), (x, Y0 - 0.3, Z1 - 0.5))
    p.box("Timber", (X1 - X0 + 0.2, 0.5, 0.55), (0, JY + 0.3, Z1 - 0.55), bevel=0.05)
    fb_slope(p, r, "Slate", "x", X0 - 0.35, X1 + 0.35, JY - 0.45, roofz(JY - 0.45), YR, ZR)
    fb_slope(p, r, "Slate", "x", X0 - 0.35, X1 + 0.35, Y1 + 0.35, roofz(Y1 + 0.35), YR, ZR)
    fb_ridge(p, r, "x", X0 - 0.35, X1 + 0.35, YR, ZR)
    for W in (fws[1], fws[3]):
        ya, yb = W.a.y, W.at(W.L).y
        apex = abs(YR - ya)
        fb_gable(p, r, "Plaster", W, ZE, (roofz(ya) - 0.15, ZR - 0.15, roofz(yb) - 0.15), apex, 0.5, courses=False)
    for y0, y1 in ((JY, JY + 0.5), (Y1 - 0.5, Y1)):
        fb_seal(p, "Plaster", X0, X1, y0, y1, ZE, lambda y: roofz(y) - 0.12)
    DW, DZ, DR = 2.4, 13.0, 15.0
    dy = JY + 0.25
    DWl = Wall((-DW, dy), (DW, dy))
    fb_frame(p, r, DWl, ZE, DZ, 0.5, [(DW - 1.0, DW + 1.0, ZE + 0.5, DZ - 0.4)], braces=False, inside=False)
    fb_pane(p, DWl, DW, ZE + 0.5, 2.0, DZ - ZE - 0.9, 0.5)
    fb_gable(p, r, "Plaster", DWl, DZ - 0.05, (DZ, DR - 0.15, DZ), DW, 0.5, courses=False, collide=False)
    ytop = YR - (ZR - DZ) / S
    for s in (-1, 1):
        x = s * DW
        vs = [Vector((x - 0.25, dy, roofz(dy) - 0.2)), Vector((x + 0.25, dy, roofz(dy) - 0.2)), Vector((x + 0.25, ytop, DZ)), Vector((x - 0.25, ytop, DZ)),
              Vector((x - 0.25, dy, DZ)), Vector((x + 0.25, dy, DZ))]
        p.add("Plaster", vs, [[0, 1, 5, 4], [3, 2, 1, 0], [4, 5, 2, 3], [0, 4, 3], [1, 2, 5]])
    fb_slope(p, r, "Slate", "y", dy - 0.5, ytop + 0.3, -DW - 0.45, DZ - 0.3, 0.0, DR, row=1.0, tile=(1.0, 1.8), lining=False, collide=False)
    fb_slope(p, r, "Slate", "y", dy - 0.5, ytop + 0.3, DW + 0.45, DZ - 0.3, 0.0, DR, row=1.0, tile=(1.0, 1.8), lining=False, collide=False)
    p.beam("Iron", (0, dy - 0.5, DR + 0.4), (0, ytop + 0.3, DR + 0.4), 0.35)
    sword(p, (0, dy - 0.45, ZE + 0.2), Vector((0, 0, 1)), Vector((1, 0, 0)), 4.6, 0.38, gem=True)
    for k in range(8):
        an = k / 8 * math.tau
        p.box("Rune", (0.28, 0.1, 0.28), (math.cos(an) * 0.95, dy - 0.42, DZ + 0.75 + math.sin(an) * 0.95), ry=-an)
    fb_stack(p, r, X0 + 1.2, -2.4, roofz(-2.4) - 0.8, ZR + 1.0, 1.9, 2.3)
    AY0, AY1, AZ0, AZ1 = JY, -8.0, Z1 - 0.65, 4.75
    al = math.hypot(AY0 - AY1, AZ0 - AZ1)
    an = math.atan2(AZ0 - AZ1, AY0 - AY1)
    n = 15
    for k in range(n):
        x = X0 + 0.1 + (k + 0.5) * (X1 - X0 - 0.2) / n
        p.box("Cloth" if k % 2 else "Sail", ((X1 - X0 - 0.2) / n + 0.01, al, 0.1), (x, (AY0 + AY1) / 2, (AZ0 + AZ1) / 2), rx=an)
        p.box("Cloth" if k % 2 else "Sail", ((X1 - X0 - 0.2) / n * 0.92, 0.08, 0.6), (x, AY1 - 0.02, AZ1 - 0.3))
    p.beam("Iron", (X0 + 0.1, AY1, AZ1 + 0.02), (X1 - 0.1, AY1, AZ1 + 0.02), 0.14)
    p.beam("Timber", (X0 + 0.1, AY0 + 0.05, AZ0 + 0.05), (X1 - 0.1, AY0 + 0.05, AZ0 + 0.05), 0.3)
    for x in (X0 + 0.3, 0.4, X1 - 0.3):
        p.beam("Iron", (x, Y0, 3.4), (x, AY1 + 0.1, AZ1 - 0.05), 0.14)
        p.beam("Iron", (x, AY0, AZ0), (x, AY1 + 0.1, AZ1 + 0.05), 0.1)
    p.solid((al, X1 - X0, 0.2), (0, (AY0 + AY1) / 2, (AZ0 + AZ1) / 2 + 0.05), math.pi / 2, -an)
    for x in (X0 + 0.8, X1 - 0.8):
        ilantern(p, (x, AY1 + 0.25, AZ1 - 1.05), 0.55, 0.45)
    fb_barrel(p, -6.1, -6.75, 0.0, 0.7)
    for k in range(5):
        an = k / 5 * math.tau
        sword(p, (-6.1 + math.cos(an) * 0.4, -6.75 + math.sin(an) * 0.4, 1.4), Vector((math.cos(an) * 0.15, math.sin(an) * 0.15, 1)), Vector((-math.sin(an), math.cos(an), 0)), 2.8, 0.2, gem=k == 2)
    for k, (zz, m) in enumerate(((1.6, "Cloth"), (3.0, "ClothBlue"))):
        c0 = Vector((-5.0, Y0 - 0.12, zz))
        fb_shield(p, c0, Vector((0, -1, 0)), 0.62, m)
    fb_crate(p, 6.1, -6.5, 0.0, 1.3, 0.1)
    fb_crate(p, 6.05, -6.5, 1.3, 1.0, -0.3)
    p.prop("FIngots", 3.6, -7.0, 0.0, 0.08)
    fb_flags(p, r, ix0, ix1, iy0, iy1, FB_F0)
    fb_flags(p, r, -4.6, -0.6, Y0, iy0, FB_F0)
    p.box("Cobble", (4.6, 0.8, 0.3), (-2.6, Y0 - 0.4, 0.0), bevel=0.08)
    p.solid((4.6, 0.8, 0.3), (-2.6, Y0 - 0.4, 0.0))
    p.mark("Door", -2.6, Y0 - 0.6, 0.0, 0.0)
    for s in (-1, 1):
        p.box("Plank", (0.3, 2.0, 4.7), (-2.6 + s * 2.95, iy0 + 1.1, 2.65), rz=s * 0.3)
    cx0, cx1, cy = -2.2, 2.0, -0.4
    p.box("AshlarDark", (cx1 - cx0, 1.1, 1.45), ((cx0 + cx1) / 2, cy, FB_F0 + 0.72), bevel=0.1, jitter=0.02, rng=r)
    p.box("Plank", (cx1 - cx0 + 0.3, 1.4, 0.24), ((cx0 + cx1) / 2, cy, FB_F0 + 1.56), bevel=0.06)
    p.box("Brass", (cx1 - cx0, 0.08, 0.16), ((cx0 + cx1) / 2, cy - 0.58, FB_F0 + 1.2))
    p.solid((cx1 - cx0 + 0.3, 1.4, 1.68), ((cx0 + cx1) / 2, cy, FB_F0 + 0.84))
    top = FB_F0 + 1.68
    p.tube("Brass", [(1.2, cy, top), (1.2, cy, top + 0.9)], [0.12, 0.1], 6)
    p.beam("Brass", (0.5, cy, top + 0.9), (1.9, cy, top + 0.9), 0.1)
    for x in (0.5, 1.9):
        p.tube("Brass", [(x, cy, top + 0.35), (x, cy, top + 0.45)], [0.35, 0.38], 8)
    for k in range(3):
        p.box(["Gold", "Steel", "Iron"][k], (0.8, 0.32, 0.22), (-1.4 + k * 0.4, cy + 0.1, top + 0.11 + k * 0.22), rz=0.3 * k, bevel=0.04)
    sword(p, (-0.4, cy - 0.2, top + 0.15), Vector((1, 0.1, 0)), Vector((0, 1, 0)), 2.6, 0.22, gem=True)
    p.mark("Counter", -0.1, 0.75, FB_F0, 0.0)
    p.mark("Npc", -0.1, 0.75, FB_F0, 0.0)
    p.box("AshlarDark", (3.8, 0.7, 1.5), (3.2, iy0 + 0.35, FB_F0 + 0.75), bevel=0.08)
    p.solid((3.8, 0.7, 1.5), (3.2, iy0 + 0.35, FB_F0 + 0.75))
    SY = iy1 - 1.6
    fb_stair(p, r, ix1 - 0.4, SY, 2, 8.0, FB_F0, Z1, 3.2, base=0.0, rails=(1,), rail_from=1.4)
    for x in (-1.0, 1.4, 3.6):
        fb_shield(p, Vector((x, iy1 - 3.25, 2.6 + (x + 1.0) * 0.15)), Vector((0, -1, 0)), 0.7, "ClothBlue" if x > 0 else "Cloth")
    p.prop("FRack", -5.5, -2.1, FB_F0, math.pi / 2)
    p.prop("FIngots", -4.3, 2.9, FB_F0, 0.15)
    fb_crate(p, -5.4, 4.0, FB_F0, 1.1, 0.25)
    fb_shelf(p, r, ix1, -2.1, FB_F0, 2.4, -math.pi / 2, kind="goods")
    fb_swords(p, ix0, 2.5, 3.2, math.pi / 2)
    fb_hang(p, -0.1, -0.4, 4.3, Z1 - 0.45, 0.65)
    fb_hang(p, -3.9, -2.4, 4.3, Z1 - 0.45, 0.6)
    p.mark("Npc", -3.5, -2.6, FB_F0, -math.pi / 2)
    p.mark("Npc", -3.4, 0.9, FB_F0, math.pi)
    fx0, fx1, fy0, fy1 = X0 + 0.5, X1 - 0.5, JY + 0.5, Y1 - 0.5
    wx0, wx1 = -2.4, 2.9
    for x0, x1, y0, y1 in ((fx0, fx1, fy0, SY - 1.6), (fx0, wx0, SY - 1.6, fy1), (wx1, fx1, SY - 1.6, fy1), (wx0, wx1, iy1, fy1)):
        fb_boards(p, r, x0, x1, y0, y1, Z1, joists=False)
    fb_rail(p, (wx0 + 0.6, SY - 1.6), (wx1, SY - 1.6), Z1)
    fb_rail(p, (wx1, SY - 1.6), (wx1, iy1), Z1)
    fb_hearth(p, r, fx0, -2.4, Z1, -math.pi / 2, ZE - 0.1)
    fb_chair(p, -4.2, -2.4, Z1, -math.pi / 2)
    fb_table(p, 0.6, -3.5, Z1, 3.0, 1.6)
    fb_bench(p, 0.6, -4.8, Z1, 2.8, 0.0, face=math.pi)
    fb_bench(p, 0.6, -2.2, Z1, 2.8, 0.0, face=0.0)
    fb_bed(p, 5.2, 2.9, Z1, math.pi / 2, "Cloth")
    fb_bed(p, 5.2, -1.4, Z1, math.pi / 2, "ClothBlue")
    fb_chest(p, 3.6, 4.2, Z1, 0.0)
    fb_shelf(p, r, -4.6, fy1, Z1, 2.6, 0.0)
    fb_rug(p, 0.6, -3.4, Z1, 4.6, 3.2)
    fb_hang(p, 0.6, -3.5, Z1 + 3.4, roofz(-3.5) - 0.3, 0.6)
    p.mark("Npc", -4.2, 1.6, Z1, math.pi / 2)
    return p


def fb_bell_tower():
    p = FSPiece("FBellTower")
    r = random.Random(614)
    H, T = 5.3, 0.9
    X0, X1 = -H, H
    a = X0 + T / 2
    I = H - T
    L1, L2, L3, ZT = 5.6, 10.9, 16.2, 24.4
    SW, RUN = 3.2, 6.6
    arch = (a * -1 - 2.0, -a + 2.0, 17.6, 22.6)
    holes = {
        0: [(-1.6 - a, 1.6 - a, 0.0, 5.0), (-2.8 - a - 0.6, -2.8 - a + 0.6, 7.0, 9.4), (3.0 - a - 0.6, 3.0 - a + 0.6, 12.2, 14.6), arch],
        1: [(0 - a - 0.6, 0 - a + 0.6, 7.0, 9.4), arch],
        2: [(0 - a - 0.6, 0 - a + 0.6, 12.2, 14.6), arch],
        3: [(0 - a - 0.6, 0 - a + 0.6, 12.2, 14.6), (0 - a - 0.6, 0 - a + 0.6, 2.2, 4.4), arch],
    }
    walls = fb_shell(p, r, X0, X1, X0, X1, -1.5, ZT, T, ["Ashlar", "Stone", "Stone", "Stone"], holes, ch=(1.8, 2.5), bw=(3.2, 5.0), qh=(1.9, 2.5))
    for i, hs in holes.items():
        for u0, u1, z0, z1 in hs:
            if z0 < 1.0:
                continue
            if z0 > 17.0:
                fb_arch(p, r, walls[i], (u0 + u1) / 2, 20.6, 2.0, 2.0, T, 22.6, ring=0.7)
                for k in range(5):
                    p.box("Iron", (0.12, 0.16, 1.1), walls[i].at(u0 + 0.4 + k * 0.8, 0.0, z0 + 0.55), rz=walls[i].ang)
                p.box("Iron", (u1 - u0, 0.2, 0.16), walls[i].at((u0 + u1) / 2, 0.0, z0 + 1.1), rz=walls[i].ang)
                p.solid((u1 - u0, 0.3, 1.0), walls[i].at((u0 + u1) / 2, 0.0, z0 + 0.6), rz=walls[i].ang)
            else:
                fb_window(p, r, walls[i], (u0 + u1) / 2, z0, u1 - u0, z1 - z0, hood=True, t=T)
    fb_arch(p, r, walls[0], -a, 4.0, 1.6, 1.0, T, 5.0, ring=0.7)
    for z, bv in ((L1 - 0.1, 0.08), (L3 - 0.2, 0)):
        fb_band(p, r, X0, X1, X0, X1, z, h=0.5, out=0.2, bevel=bv)
    fb_band(p, r, X0 - 0.3, X1 + 0.3, X0 - 0.3, X1 + 0.3, ZT - 0.2, h=0.8, out=0.3, mat="StoneDark")
    for W in walls:
        for k in range(int(W.L / 1.4) + 1):
            u = 0.3 + k * 1.4
            if u < W.L:
                p.box("StoneDark", (0.6, 0.9, 0.6), W.at(u, -0.65, ZT - 0.9), rz=W.ang)
        for k in range(int((W.L + 1) / 2.0) + 1):
            u = -0.2 + k * 2.0
            if u < W.L + 0.2 and k % 2 == 0:
                p.box("Ashlar", (1.3, T + 0.3, 1.3), W.at(u, -0.15, ZT + 0.65), rz=W.ang, bevel=0.12, jitter=0.03, rng=r)
        p.solid((W.L + T, T, 1.3), W.at(W.L / 2, 0, ZT + 0.65), rz=W.ang)
    for sx in (-1, 1):
        for sy in (-1, 1):
            spire(p, r, "Slate", sx * (H - 0.5), sy * (H - 0.5), ZT + 0.3, 0.75, 3.6, sides=4, finial=False)
            p.tube("Iron", [(sx * (H - 0.5), sy * (H - 0.5), ZT + 3.5), (sx * (H - 0.5), sy * (H - 0.5), ZT + 4.6)], [0.12, 0.06], 5)
    p.box("StoneDark", (2 * I + 0.4, 2 * I + 0.4, 0.6), (0, 0, ZT + 0.1))
    spire(p, r, "Slate", 0, 0, ZT + 0.4, 4.2, 13.0, sides=4)
    p.solid((2 * I, 2 * I, 0.8), (0, 0, ZT))
    for k, (s, h) in enumerate(((7.4, 3.0), (5.0, 3.5), (3.0, 3.5))):
        z0 = ZT + 0.4 + sum((3.0, 3.5, 3.5)[:k])
        p.solid((s, s, h), (0, 0, z0 + h / 2))
    sword(p, (0, X0 - 0.42, 5.9), Vector((0, 0, 1)), Vector((1, 0, 0)), 9.4, 0.72, gem=True)
    gz = 5.9 + 9.4 * 0.72
    for k in range(14):
        an = k / 14 * math.tau
        p.box("Rune", (0.36, 0.1, 0.36), (math.cos(an) * 1.9, X0 - 0.26, gz + math.sin(an) * 1.9), ry=-an)
    fb_flags(p, r, -I, I, -I, I, FB_F0)
    fb_flags(p, r, -1.6, 1.6, X0, -I, FB_F0)
    p.box("Cobble", (4.4, 0.8, 0.3), (0, X0 - 0.4, 0.0), bevel=0.08)
    p.solid((4.4, 0.8, 0.3), (0, X0 - 0.4, 0.0))
    p.mark("Door", 0.0, X0 - 0.6, 0.0, 0.0)
    for s in (-1, 1):
        p.box("Plank", (0.3, 1.6, 4.6), (s * 2.5, -I + 0.85, 2.6), rz=s * 0.4)
        for k in range(3):
            p.box("Iron", (0.32, 1.65, 0.12), (s * 2.5, -I + 0.85, 1.2 + k * 1.3), rz=s * 0.4)
    fb_stair(p, r, I - 0.2, I - SW / 2, 2, RUN, FB_F0, L1, SW, base=0.0, rails=(1,), rail_from=1.2, tb=0)
    fb_stair(p, r, -I + 0.2, -I + SW / 2, 0, RUN, L1, L2, SW, base=L1 - 0.3, rails=(1,), rail_from=1.2, tb=0)
    fb_stair(p, r, I - 0.2, I - SW / 2, 2, RUN, L2, L3, SW, base=L2 - 0.3, rails=(1,), rail_from=1.2, tb=0)
    wb = I - 0.2 - RUN
    hd = 1.85
    for z, back in ((L1, True), (L2, False), (L3, True)):
        if back:
            w0, w1 = wb, I - 0.2 - hd
            rects = ((-I, I, -I, I - SW), (-I, w0, I - SW, I), (w1, I, I - SW, I))
            fb_rail(p, (w1, I - SW), (w1, I), z)
        else:
            w0, w1 = -I + 0.2 + hd, -wb
            rects = ((-I, I, -I + SW, I), (-I, w0, -I, -I + SW), (w1, I, -I, -I + SW))
            fb_rail(p, (w0, -I), (w0, -I + SW), z)
        for x0, x1, y0, y1 in rects:
            if z == L3:
                fb_paving(p, r, x0, x1, y0, y1, z, "Cobble")
                p.box("Timber", (x1 - x0, y1 - y0, 0.25), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.4))
                p.solid((x1 - x0, y1 - y0, 0.5), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.25))
            else:
                fb_boards(p, r, x0, x1, y0, y1, z)
    fb_bench(p, -I + 0.6, -1.4, FB_F0, 3.2, math.pi / 2, face=math.pi / 2)
    p.box("StoneDark", (1.2, 1.2, 1.6), (2.9, -2.6, FB_F0 + 0.8), bevel=0.1)
    p.box("Basalt", (1.5, 1.1, 0.3), (2.9, -2.6, FB_F0 + 1.75), rx=-0.3, bevel=0.06)
    p.box("Rune", (0.9, 0.08, 0.6), (2.9, -2.95, FB_F0 + 1.82), rx=-0.3)
    p.solid((1.5, 1.3, 1.9), (2.9, -2.6, FB_F0 + 0.95))
    for x in (-2.2, 2.2):
        p.box("Cloth" if x < 0 else "ClothBlue", (1.4, 0.08, 2.6), (x, I - SW - 0.05 + 0.0, 3.0))
    p.tube("Sail", [(0.2, -0.4, 0.9), (0.2, -0.4, L1 - 0.3)], [0.07, 0.07], 5)
    p.tube("Cloth", [(0.2, -0.4, 0.9), (0.2, -0.4, 1.6)], [0.14, 0.12], 6)
    fb_rug(p, 0, -1.4, FB_F0, 3.6, 4.0)
    fb_hang(p, 0.0, -1.2, 3.7, L1 - 0.45, 0.7)
    fb_wall_lamp(p, 2.7, X0, 3.8, 0.0)
    p.mark("Npc", -1.2, -1.6, FB_F0, 0.0)
    fb_bench(p, 0.0, -0.3 + 0.0, L1, 2.6, 0.0, face=math.pi)
    fb_chest(p, 3.4, -0.6, L1, -math.pi / 2)
    fb_swords(p, I, 0.0 - 1.9 + 1.9 * 0, L1 + 2.9, math.pi / 2)
    fb_hang(p, 0.0, 0.0, L1 + 3.3, L2 - 0.45, 0.6)
    p.mark("Npc", 1.4, 0.4, L1, math.pi)
    gx = -I + 0.35
    for k, (gy, gz, rad) in enumerate(((0.3, L2 + 2.4, 1.3), (-0.4, L2 + 4.0, 0.8), (1.6, L2 + 3.6, 0.7))):
        p.tube("Brass", [(gx + 0.05 * k, gy, gz), (gx + 0.3 + 0.05 * k, gy, gz)], [rad, rad], 16)
        for j in range(10):
            an = j / 10 * math.tau
            p.box("Brass", (0.3, 0.32, 0.32), (gx + 0.15 + 0.05 * k, gy + math.cos(an) * (rad + 0.12), gz + math.sin(an) * (rad + 0.12)), rx=an)
    p.tube("Iron", [(gx, 0.3, L2 + 2.4), (gx + 1.0, 0.3, L2 + 2.4)], [0.2, 0.2], 8)
    p.solid((1.4, 4.0, 3.0), (gx + 0.5, 0.6, L2 + 3.0))
    fb_chair(p, 1.6, 1.0, L2, math.pi * 0.8)
    fb_hang(p, 0.6, 0.2, L2 + 3.3, L3 - 0.45, 0.6)
    for x0, x1, y0, y1 in ((-I, I, -I, I),):
        p.box("Plank", (x1 - x0, y1 - y0, 0.35), (0, 0, ZT - 0.6))
        for k in range(5):
            p.box("Timber", (x1 - x0, 0.5, 0.45), (0, -I + 0.8 + k * (2 * I - 1.6) / 4, ZT - 0.95))
    p.solid((2 * I, 2 * I, 0.5), (0, 0, ZT - 0.6))
    by = -0.5
    p.box("Timber", (2 * I, 0.9, 1.0), (0, by, ZT - 1.65), bevel=0.08)
    for s in (-1, 1):
        p.beam("Timber", (s * I, by, ZT - 3.6), (s * 1.6, by, ZT - 2.1), 0.5)
    bz = 19.7
    prof = [(0.0, 1.85), (0.25, 1.8), (0.7, 1.45), (1.4, 1.15), (2.2, 1.05), (2.8, 0.9), (3.05, 0.45)]
    p.tube("Brass", [(0, by, bz + h) for h, _ in prof], [rr for _, rr in prof], 18)
    p.tube("Brass", [(0, by, bz - 0.02), (0, by, bz + 0.18)], [1.95, 1.95], 18)
    p.tube("Gold", [(0, by, bz + 0.55), (0, by, bz + 0.72)], [1.62, 1.62], 18)
    for k in range(4):
        an = k / 4 * math.tau + 0.4
        p.box("Rune", (0.3, 0.1, 0.3), (math.cos(an) * 1.3, by + math.sin(an) * 1.3, bz + 1.6), rz=an + math.pi / 2, ry=0.785)
    p.tube("Iron", [(0, by, bz + 3.0), (0, by, ZT - 2.1)], [0.35, 0.3], 8)
    p.tube("Iron", [(0, by, bz + 2.8), (0, by, bz + 0.6)], [0.12, 0.12], 6)
    p.tube("Iron", [(0, by, bz + 0.6), (0, by, bz + 0.2), (0, by, bz)], [0.25, 0.42, 0.2], 8)
    p.solid((3.4, 3.4, 3.4), (0, by, bz + 1.7))
    fb_hang(p, -I + 0.9, -I + 0.9, L3 + 4.2, ZT - 1.0, 0.65)
    fb_hang(p, I - 0.9, -I + 0.9, L3 + 4.2, ZT - 1.0, 0.65)
    p.mark("Npc", 2.4, -2.8, L3, 0.0)
    return p


def fb_warehouse():
    p = FSPiece("FWarehouse")
    r = random.Random(615)
    X0, X1, Y0, Y1, T = -11.0, 11.0, -7.0, 7.0, 1.2
    ZW, LZ = 11.6, 6.3
    S = 0.62
    ZR = ZW + 0.2 + X1 * S

    def roofz(x):
        return ZR - abs(x) * S

    a, b, c, d = X0 + T / 2, X1 - T / 2, Y0 + T / 2, Y1 - T / 2
    ix0, ix1, iy0, iy1 = X0 + T, X1 - T, Y0 + T, Y1 - T
    DW = 2.8
    holes = {
        0: [(-DW - a, DW - a, 0.0, 5.8), (-1.8 - a, 1.8 - a, LZ, LZ + 4.6), (-7.0 - a - 0.7, -7.0 - a + 0.7, 2.4, 4.4), (7.0 - a - 0.7, 7.0 - a + 0.7, 2.4, 4.4),
            (-6.6 - a - 0.7, -6.6 - a + 0.7, 7.6, 9.6), (6.6 - a - 0.7, 6.6 - a + 0.7, 7.6, 9.6)],
        1: [(y - c - 0.7, y - c + 0.7, 7.4, 9.8) for y in (-3.6, 3.4)],
        2: [(b - x - 0.7, b - x + 0.7, 6.8, 9.4) for x in (-5.0, 5.0)],
        3: [(d - y - 0.7, d - y + 0.7, 7.4, 9.8) for y in (-3.6, 3.4)],
    }
    walls = fb_shell(p, r, X0, X1, Y0, Y1, -1.5, ZW, T, ["Ashlar", "Stone", "Stone", "Stone"], holes, ch=(1.7, 2.4), bw=(3.4, 5.2))
    for i, hs in holes.items():
        for k, (u0, u1, z0, z1) in enumerate(hs):
            if i == 0 and k < 2:
                continue
            fb_window(p, r, walls[i], (u0 + u1) / 2, z0, u1 - u0, z1 - z0, hood=(z0 < 5), t=T)
    fb_arch(p, r, walls[0], -a, 4.8, DW, 1.0, T, 5.8, ring=0.8)
    opening(p, r, walls[0], -a, LZ, 3.6, 4.6, mat="StoneDark", pane=None, door=True, hood=False)
    p.box("Timber", (3.6, 0.4, 0.4), (0, c - 0.2, LZ + 1.4))
    p.solid((3.6, 0.4, 1.4), (0, c, LZ + 0.7))
    fb_band(p, r, X0, X1, Y0, Y1, LZ - 0.4, h=0.5, out=0.2)
    fb_band(p, r, X0, X1, Y0, Y1, 0.6, h=0.9, out=0.3, mat="StoneDark", bevel=0)
    for W, yy in ((walls[0], c), (walls[2], d)):
        apex = W.L / 2
        fb_gable(p, r, "Ashlar" if yy < 0 else "Stone", W, ZW, (roofz(a) - 0.15, ZR - 0.15, roofz(a) - 0.15), apex, T)
    for x0, x1 in ((X0, X0 + T), (X1 - T, X1)):
        fb_seal(p, "StoneDark", x0, x1, Y0, Y1, ZW, lambda x: roofz(x) - 0.12, axis="y")
    fb_slope(p, r, "Slate", "y", Y0 - 0.5, Y1 + 0.5, X0 - 0.4, roofz(X0 - 0.4), 0.0, ZR, row=1.45, tile=(1.6, 2.8))
    fb_slope(p, r, "Slate", "y", Y0 - 0.5, Y1 + 0.5, X1 + 0.4, roofz(X1 + 0.4), 0.0, ZR, row=1.45, tile=(1.6, 2.8))
    fb_ridge(p, r, "y", Y0 - 0.5, Y1 + 0.5, 0.0, ZR)
    for y in (-3.0, 1.0, 4.6):
        p.box("Timber", (2 * ix0 * -1, 0.7, 0.8), (0, y, ZW - 0.1), bevel=0.06)
        p.box("Timber", (0.6, 0.6, ZR - ZW - 0.6), (0, y, (ZW + ZR - 0.6) / 2))
        for s in (-1, 1):
            p.beam("Timber", (s * 4.5, y, ZW + 0.2), (s * 0.3, y, ZR - 2.0), 0.4)
    gz = 14.6
    for s in (-1, 1):
        sword(p, (s * 1.9, Y0 - 0.45, gz - 2.2), Vector((-s * 0.55, 0, 1)), Vector((1, 0, s * 0.55)), 5.2, 0.42, gem=False)
    for k in range(10):
        an = k / 10 * math.tau
        p.box("Rune", (0.34, 0.1, 0.34), (math.cos(an) * 1.25, Y0 - 0.3, gz + 0.2 + math.sin(an) * 1.25), ry=-an)
    hz = LZ + 5.6
    p.box("Timber", (0.8, 5.2, 0.85), (0, Y0 - 1.1, hz), bevel=0.08)
    p.beam("Iron", (0, Y0 - 3.3, hz + 0.3), (0, Y0 - 0.2, hz + 2.9), 0.1)
    p.tube("Iron", [(-0.25, Y0 - 3.2, hz - 0.75), (0.25, Y0 - 3.2, hz - 0.75)], [0.55, 0.55], 12)
    p.box("Iron", (0.3, 0.3, 0.5), (0, Y0 - 3.2, hz - 0.3))
    for k in range(int(3.2 / 0.42)):
        p.box("Iron", (0.26, 0.08, 0.5) if k % 2 else (0.08, 0.26, 0.5), (0, Y0 - 3.75, hz - 1.0 - k * 0.42))
    hk = hz - 1.0 - int(3.2 / 0.42) * 0.42
    p.beam("Iron", (0, Y0 - 3.75, hk), (0, Y0 - 3.4, hk - 0.6), 0.14)
    p.box("Iron", (1.6, 0.12, 0.12), (0, Y0 - 3.75, hk - 0.1))
    for s in (-1, 1):
        p.beam("Iron", (s * 0.75, Y0 - 3.75, hk - 0.1), (s * 0.75, Y0 - 3.75, hk - 0.9), 0.06)
    fb_crate(p, 0, Y0 - 3.75, hk - 2.3, 1.4, 0.0, collide=False)
    fb_flags(p, r, ix0, ix1, iy0, iy1, FB_F0, mat="Cobble")
    fb_flags(p, r, -DW, DW, Y0, iy0, FB_F0)
    p.box("Cobble", (2 * DW + 1.0, 0.8, 0.3), (0, Y0 - 0.4, 0.0), bevel=0.08)
    p.solid((2 * DW + 1.0, 0.8, 0.3), (0, Y0 - 0.4, 0.0))
    p.mark("Door", 0.0, Y0 - 0.6, 0.0, 0.0)
    for s in (-1, 1):
        x = s * (DW + 1.45)
        p.box("Plank", (2.8, 0.3, 5.3), (x, iy0 + 0.25, FB_F0 + 2.65), bevel=0.04)
        for zz in (1.3, 4.2):
            p.box("Iron", (2.85, 0.36, 0.2), (x, iy0 + 0.25, FB_F0 + zz))
        p.beam("Timber", (x - s * 1.3, iy0 + 0.42, FB_F0 + 1.4), (x + s * 1.2, iy0 + 0.42, FB_F0 + 4.1), 0.24)
        p.solid((2.8, 0.3, 5.3), (x, iy0 + 0.25, FB_F0 + 2.65))
    ly1 = -0.6
    fb_boards(p, r, ix0, ix1, iy0, ly1, LZ)
    fb_boards(p, r, ix0, -4.0, ly1, 2.6, LZ)
    for x in (4.6, 9.2):
        p.box("Timber", (0.7, 0.7, LZ - 0.5), (x, ly1 - 0.35, (FB_F0 + LZ - 0.5) / 2 + 0.1), bevel=0.06)
        p.solid((0.7, 0.7, LZ - 0.5), (x, ly1 - 0.35, (FB_F0 + LZ - 0.5) / 2 + 0.1))
    for x, y in ((-4.4, 2.3), (-9.4, 2.3)):
        p.box("Timber", (0.7, 0.7, LZ - 0.5), (x, y, (FB_F0 + LZ - 0.5) / 2 + 0.1), bevel=0.06)
        p.solid((0.7, 0.7, LZ - 0.5), (x, y, (FB_F0 + LZ - 0.5) / 2 + 0.1))
    p.box("Timber", (ix1 + 4.0, 0.6, 0.7), ((ix1 - 4.0) / 2, ly1 - 0.35, LZ - 0.75))
    p.box("Timber", (ix0 * -1 - 4.0, 0.6, 0.7), ((ix0 - 4.0) / 2, 2.3, LZ - 0.75))
    fb_stair(p, r, 4.0, ly1 + 1.6, 2, 8.0, FB_F0, LZ, 3.2, base=0.0, rails=(1, -1), rail_from=1.2, tb=0.04)
    fb_rail(p, (-4.0, ly1), (ix1, ly1), LZ)
    fb_rail(p, (ix0, 2.6), (-4.0, 2.6), LZ)
    p.tube("Timber", [(-1.2, iy0 + 1.4, LZ + 1.6), (1.2, iy0 + 1.4, LZ + 1.6)], [0.55, 0.55], 10)
    for s in (-1, 1):
        p.box("Timber", (0.3, 0.9, 1.9), (s * 1.4, iy0 + 1.4, LZ + 0.95))
        p.beam("Iron", (s * 1.6, iy0 + 1.4, LZ + 1.6), (s * 1.6, iy0 + 2.1, LZ + 2.2), 0.08)
    p.solid((3.1, 1.0, 1.9), (0, iy0 + 1.4, LZ + 0.95))
    fb_crate(p, -6.6, -4.4, LZ, 1.5, 0.2)
    fb_crate(p, -6.4, -4.3, LZ + 1.5, 1.2, -0.2)
    fb_crate(p, 5.4, -4.6, LZ, 1.4, 0.1)
    fb_barrel(p, 7.5, -4.6, LZ, 0.75)
    fb_barrel(p, 8.6, -2.2, LZ, 0.75)
    p.prop("FIngots", -7.6, -1.6, LZ, 0.3)
    fb_hang(p, -2.6, -3.8, LZ + 3.6, roofz(-2.6) - 0.6, 0.65)
    dx, dy = 5.6, -3.6
    p.box("Timber", (1.4, 2.6, 1.6), (dx, dy, FB_F0 + 0.8), bevel=0.06)
    p.box("Plank", (1.7, 2.9, 0.22), (dx, dy, FB_F0 + 1.7), bevel=0.05, rx=0.0)
    p.box("Sail", (0.9, 1.2, 0.12), (dx + 0.1, dy + 0.3, FB_F0 + 1.88), rz=0.15)
    p.box("Cloth", (0.9, 0.6, 0.14), (dx + 0.1, dy - 0.3, FB_F0 + 1.88), rz=0.15)
    p.tube("Iron", [(dx - 0.4, dy - 1.0, FB_F0 + 1.8), (dx - 0.4, dy - 1.0, FB_F0 + 2.1)], [0.14, 0.12], 6)
    p.tube("Brass", [(dx - 0.2, dy + 1.0, FB_F0 + 1.8), (dx - 0.2, dy + 1.0, FB_F0 + 2.7)], [0.1, 0.08], 6)
    p.beam("Brass", (dx - 0.2, dy + 0.4, FB_F0 + 2.7), (dx - 0.2, dy + 1.6, FB_F0 + 2.7), 0.08)
    for yy in (0.4, 1.6):
        p.tube("Brass", [(dx - 0.2, dy + yy, FB_F0 + 2.2), (dx - 0.2, dy + yy, FB_F0 + 2.3)], [0.3, 0.32], 8)
    p.solid((1.7, 2.9, 1.8), (dx, dy, FB_F0 + 0.9))
    fb_chair(p, dx + 1.5, dy, FB_F0, -math.pi / 2)
    p.mark("Counter", dx + 1.5, dy + 0.0, FB_F0, -math.pi / 2)
    fb_shelf(p, r, ix1, dy, FB_F0, 2.6, -math.pi / 2, kind="goods")
    fb_hang(p, 3.2, -3.0, 4.4, LZ - 0.45, 0.65)
    fb_heap(p, r, 7.2, 3.9, FB_F0, 2.0, ["Coals", "Ash", "Ash", "Basalt"], n=18)
    fb_heap(p, r, -7.4, 4.2, FB_F0, 1.6, ["Basalt", "BasaltLight", "Ash"], n=15)
    fb_crystal(p, r, -7.4, 4.2, FB_F0 + 0.6, 1.2, 6)
    fb_crystal(p, r, -5.6, 5.0, FB_F0, 0.8, 4)
    p.box("StoneDark", (3.6, 0.5, 1.4), (7.2, iy1 - 3.9 + 1.7, FB_F0 + 0.7), bevel=0.06)
    for k in range(4):
        x = -9.0 + (k % 2) * 1.6
        y = 0.4 + (k // 2) * 1.6
        fb_crate(p, x, y, FB_F0, 1.45, 0.1 * k)
    fb_crate(p, -8.9, 0.5, FB_F0 + 1.45, 1.2, 0.3)
    fb_crate(p, -8.6, -4.6, FB_F0, 1.5, 0.15)
    fb_crate(p, -8.5, -4.5, FB_F0 + 1.5, 1.2, -0.2)
    fb_barrel(p, -6.4, -4.9, FB_F0, 0.7)
    p.prop("FIngots", -6.0, -2.4, FB_F0, 0.1)
    p.prop("FIngots", 8.4, 0.9, FB_F0, math.pi / 2)
    p.prop("FCart", 0.0, 4.4, FB_F0, 0.0)
    p.prop("FBrazierLow", -2.0, -2.6, FB_F0, 0.0)
    fb_hang(p, 0.0, 4.4, 8.6, ZW - 0.5, 0.75)
    for s in (-1, 1):
        fb_wall_lamp(p, s * 4.0, Y0, 4.2, 0.0)
    p.mark("Npc", 2.4, -2.6, FB_F0, math.pi)
    p.mark("Npc", 5.2, 2.6, FB_F0, math.pi / 2)
    p.mark("Npc", -2.0, -4.2, LZ, 0.0)
    return p


def build_buildings():
    return [fb_forge_hall(), fb_terrace(), fb_shop(), fb_bell_tower(), fb_warehouse()]
