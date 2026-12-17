SHIP_LOCAL = Vector((-12.3, 6.2, 0.0))
SHIP_YAW = -0.32

PROFILE = [(1.0, 1.0), (1.07, 0.82), (1.12, 0.6), (1.06, 0.38), (0.88, 0.17), (0.5, 0.03), (0.0, 0.0)]

def _loft(p, mat, rings):
    n = len(rings[0])
    verts = [v for r in rings for v in r]
    faces = []
    for i in range(len(rings) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces.append([a, b, b + n, a + n])
    faces.append(list(range(n - 1, -1, -1)))
    faces.append([(len(rings) - 1) * n + k for k in range(n)])
    p.add(mat, verts, faces)

def _width_at(f):
    for (w0, f0), (w1, f1) in zip(PROFILE, PROFILE[1:]):
        if f1 <= f <= f0:
            return w1 + (w0 - w1) * (f - f1) / (f0 - f1)
    return PROFILE[0][0]

def _hull(p, x0, x1, n, half, keel, sheer, wall, depth):
    rings, xs = [], [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for x in xs:
        h, k, s = half(x), keel(x), sheer(x)
        ring = [Vector((x, -w * h, k + (s - k) * f)) for w, f in PROFILE]
        ring += [Vector((x, w * h, k + (s - k) * f)) for w, f in reversed(PROFILE[:-1])]
        inner = max(h - wall, h * 0.55)
        ring += [Vector((x, inner, s)), Vector((x, inner, s - depth)), Vector((x, -inner, s - depth)), Vector((x, -inner, s))]
        rings.append(ring)
    _loft(p, "Timber", rings)
    return xs

def _strakes(p, xs, half, keel, sheer, levels):
    for f, mat, thick, tall in levels:
        for side in (-1, 1):
            pts = [Vector((x, side * (_width_at(f) * half(x) + 0.04), keel(x) + (sheer(x) - keel(x)) * f)) for x in xs]
            for a, b in zip(pts, pts[1:]):
                d = (b - a).normalized() * 0.04
                p.beam(mat, a - d, b + d, thick, tall)

def _rail(p, pts, height=1.5, mat="Plank", post=0.3):
    pts = [Vector(v) for v in pts]
    up = Vector((0, 0, height))
    for a, b in zip(pts, pts[1:]):
        p.beam(mat, a + up, b + up, 0.34, 0.26)
        n = max(1, int((b - a).length / 1.05))
        for i in range(n):
            q = a.lerp(b, (i + 0.5) / n)
            p.box("Timber", (0.17, 0.17, height), q + up * 0.5)
    for a in pts:
        p.box("Timber", (post, post, height + 0.45), a + Vector((0, 0, (height + 0.45) / 2)))
        p.box("Plank", (post + 0.18, post + 0.18, 0.18), a + Vector((0, 0, height + 0.5)))

def _barrel(p, x, y, z, s=1.0):
    p.tube("Plank", [(x, y, z), (x, y, z + 0.45 * s), (x, y, z + 1.0 * s), (x, y, z + 1.45 * s)], [0.5 * s, 0.65 * s, 0.65 * s, 0.5 * s], 9)
    for dz in (0.28, 1.05):
        p.tube("Bark", [(x, y, z + dz * s), (x, y, z + (dz + 0.14) * s)], [0.67 * s, 0.67 * s], 9)

def _crate(p, x, y, z, s, rz=0.0):
    p.box("Plank", (s, s, s), (x, y, z + s / 2), rz=rz, bevel=0.06)
    for dz in (0.1, s - 0.1):
        p.box("Timber", (s + 0.12, s + 0.12, 0.2), (x, y, z + dz), rz=rz)
    p.box("Timber", (s * 1.25, s + 0.1, 0.16), (x, y, z + s / 2), rz=rz, ry=0.72)

def _coil(p, x, y, z, r):
    for j, rr in enumerate((r, r * 0.7, r * 0.4)):
        pts = [(x + math.cos(i / 9 * math.tau) * rr, y + math.sin(i / 9 * math.tau) * rr, z + 0.12 + j * 0.1) for i in range(10)]
        p.tube("Bark", pts, [0.12] * 10, 4)

def _window(p, c, face, w=1.0, h=1.35):
    n = Vector((math.sin(face), -math.cos(face), 0))
    t = Vector((math.cos(face), math.sin(face), 0))
    c = Vector(c)
    p.box("Glow", (w, 0.16, h), c + n * 0.04, rz=face)
    for dx in (-w / 2, 0, w / 2):
        p.box("Timber", (0.18 if dx else 0.09, 0.22, h + 0.1), c + t * dx + n * 0.12, rz=face)
    for dz in (-h / 2, h * 0.14, h / 2):
        p.box("Plank", (w + 0.36, 0.34 if dz else 0.2, 0.18 if dz else 0.09), c + n * 0.14 + Vector((0, 0, dz)), rz=face)
    p.box("Plank", (w * 0.5, 0.3, 0.2), c + n * 0.14 + Vector((0, 0, h / 2 + 0.2)), rz=face)

def _ship(p):
    L, B = 38.0, 6.3
    X0, X1 = -L / 2, L / 2

    def t_of(x):
        return max(-1.0, min(1.0, x / (L / 2)))
    def half(x):
        t = t_of(x)
        return B * (1 - 0.27 * abs(t) ** 2.4) if t < 0 else B * max(0.13, 1 - t ** 2.5)
    def keel(x):
        t = t_of(x)
        return -2.0 + (3.6 * t ** 4 if t > 0 else 3.0 * t ** 6)
    def sheer(x):
        t = t_of(x)
        return 6.0 + (2.2 if t > 0 else 1.0) * t * t

    def deck_z(x):
        return sheer(x) - 1.3

    xs = _hull(p, X0, X1, 24, half, keel, sheer, 0.55, 1.3)
    _strakes(p, xs, half, keel, sheer, [
        (1.0, "Plank", 0.95, 0.42), (0.9, "Plank", 0.34, 0.7), (0.79, "Bark", 0.62, 0.5), (0.68, "Plank", 0.34, 0.8),
        (0.55, "Plank", 0.3, 0.7), (0.44, "Bark", 0.55, 0.44), (0.32, "Plank", 0.24, 0.7), (0.2, "Timber", 0.3, 0.6)])

    for side in (-1, 1):
        for x in [-14 + 3.3 * i for i in range(9)]:
            f = 0.62
            y = side * (_width_at(f) * half(x) + 0.2)
            z = keel(x) + (sheer(x) - keel(x)) * f
            p.box("Timber", (1.35, 0.4, 1.25), (x, y, z))
            p.box("Bark", (0.9, 0.42, 0.8), (x, y + side * 0.04, z))
            p.tube("StoneDark", [(x, y, z - 0.05), (x, y + side * 0.95, z - 0.05)], [0.3, 0.24], 8)
            p.tube("Bark", [(x, y + side * 0.95, z - 0.05), (x, y + side * 1.0, z - 0.05)], [0.13, 0.13], 6)
            p.box("Plank", (1.35, 0.7, 0.18), (x, y + side * 0.3, z + 0.82), rx=-side * 0.55)
        for x in [-15.6 + 3.3 * i for i in range(11)]:
            y = side * (half(x) * 1.07 + 0.12)
            p.beam("Bark", (x, side * (_width_at(0.45) * half(x) + 0.2), keel(x) + (sheer(x) - keel(x)) * 0.45), (x, y, sheer(x) + 0.1), 0.34, 0.34)

    x = X0 + 0.6
    while x < X1 - 1.6:
        w = max(half(x + 0.5) - 0.55, half(x + 0.5) * 0.55)
        p.box("Plank", (0.92, 2 * w - 0.1, 0.2), (x + 0.5, 0, deck_z(x + 0.5) + 0.06))
        x += 1.0

    main_rail = [-6.5, -3.5, -0.5, 2.5, 5.5, 8.0]
    for side in (-1, 1):
        _rail(p, [(x, side * (half(x) - 0.2), sheer(x)) for x in main_rail], 1.15)

    def castle(x0, x1, z0, z1, k, out=0.0, n=8):
        hw = lambda x: half(x) * k + out
        px = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        _loft(p, "Plank", [[Vector((x, -hw(x), z0(x))), Vector((x, -hw(x), z1)), Vector((x, hw(x), z1)), Vector((x, hw(x), z0(x)))] for x in px])
        x = x0
        while x < x1 - 0.05:
            s = min(1.0, x1 - x)
            p.box("Plank", (s - 0.06, 2 * hw(x + s / 2) - 0.2, 0.18), (x + s / 2, 0, z1 + 0.07))
            x += s
        for a, b in zip(px, px[1:]):
            for side in (-1, 1):
                p.beam("Timber", (a, side * (hw(a) + 0.12), z1 - 0.08), (b, side * (hw(b) + 0.12), z1 - 0.08), 0.42, 0.42)
                p.beam("Timber", (a, side * (hw(a) + 0.08), z1 - 3.0), (b, side * (hw(b) + 0.08), z1 - 3.0), 0.3, 0.3)
        for x in (x0, x1):
            p.box("Timber", (0.42, 2 * hw(x) + 0.5, 0.42), (x, 0, z1 - 0.08))
            for side in (-1, 1):
                p.box("Timber", (0.5, 0.5, z1 - z0(x)), (x, side * hw(x), (z1 + z0(x)) / 2), bevel=0.08)
        return hw

    def side_windows(hw, positions, z, w=1.0, h=1.35):
        for x in positions:
            d = (hw(x + 0.2) - hw(x - 0.2)) / 0.4
            for side in (-1, 1):
                face = math.atan(-d) if side < 0 else math.pi + math.atan(d)
                _window(p, (x, side * hw(x), z), face, w, h)
                for dx in (-w / 2 - 0.55, w / 2 + 0.55):
                    p.box("Timber", (0.24, 0.3, h + 0.9), (x + dx, side * (hw(x + dx) + 0.08), z), rz=face)

    low = lambda x: sheer(x) - 0.25
    quarter = castle(X0 - 0.3, -6.5, low, 10.2, 1.03)
    poop = castle(X0 - 1.1, -12.0, lambda x: 10.1, 13.9, 0.99, n=6)
    fore = castle(8.0, 14.6, low, sheer(14.6) + 2.0, 0.96, 0.12, n=6)
    fz = sheer(14.6) + 2.0

    side_windows(quarter, (-16.6, -13.9, -11.2, -8.5), 8.65)
    side_windows(poop, (-18.2, -15.9, -13.6), 12.05)
    side_windows(fore, (9.8, 12.4), fz - 1.05, 0.85, 1.05)

    for x, z, ys, hh in ((X0 - 0.3, 8.6, (-3.4, -1.15, 1.15, 3.4), 1.6), (X0 - 1.1, 12.05, (-3.1, -1.05, 1.05, 3.1), 1.7), (X0 - 0.1, 4.6, (-2.4, 0, 2.4), 1.3)):
        for y in ys:
            _window(p, (x, y, z), -math.pi / 2, 1.3, hh)
        for i in range(len(ys) + 1):
            y = (ys[0] - 1.15) + i * (ys[-1] - ys[0] + 2.3) / len(ys)
            p.box("Timber", (0.3, 0.26, hh + 0.8), (x - 0.12, y, z), bevel=0.05)
    for y in (-2.4, 0, 2.4):
        _window(p, (-6.5, y, deck_z(-6.5) + 1.7 if y else deck_z(-6.5) + 1.9), math.pi / 2, 1.1 if y else 1.4, 1.5 if y else 2.5)
    for y in (-1.6, 1.6):
        _window(p, (8.0, y, deck_z(8) + 1.45), -math.pi / 2, 0.95, 1.15)

    gz = 10.2
    gx = X0 - 1.0
    p.box("Plank", (1.7, 2 * quarter(gx) - 0.2, 0.35), (gx - 0.3, 0, gz - 0.1), bevel=0.08)
    _rail(p, [(gx - 0.95, y, gz) for y in (-4.4, -2.2, 0, 2.2, 4.4)], 1.2)
    for y in (-4.1, -1.4, 1.4, 4.1):
        p.beam("Timber", (X0, y, 7.2), (gx - 0.8, y, gz - 0.3), 0.45)

    _rail(p, [(x, s * (quarter(x) - 0.15), 10.3) for s, x in ((-1, -12.0), (-1, -9.2), (-1, -6.7))], 1.35)
    _rail(p, [(x, quarter(x) - 0.15, 10.3) for x in (-12.0, -9.2, -6.7)], 1.35)
    _rail(p, [(-6.7, y, 10.3) for y in (-quarter(-6.7) + 0.15, -3.2, -1.7)], 1.35)
    _rail(p, [(-6.7, y, 10.3) for y in (1.7, 3.2, quarter(-6.7) - 0.15)], 1.35)
    for side in (-1, 1):
        _rail(p, [(x, side * (poop(x) - 0.15), 14.0) for x in (-19.9, -17.3, -14.7, -12.2)], 1.3)
        _rail(p, [(x, side * (fore(x) - 0.15), fz + 0.1) for x in (8.2, 10.4, 12.5, 14.4)], 1.15)
    for x, z in ((-19.9, 14.0), (-12.2, 14.0)):
        w = poop(x) - 0.15
        _rail(p, [(x, y, z) for y in (-w, -w / 2, 0, w / 2, w)], 1.3)
    _rail(p, [(8.2, y, fz + 0.1) for y in (-fore(8.2) + 0.15, -2.6, -1.3)], 1.15)
    _rail(p, [(8.2, y, fz + 0.1) for y in (1.3, 2.6, fore(8.2) - 0.15)], 1.15)

    for x in (-19.0, -16.4, -13.8):
        for side in (-1, 1):
            y = side * (poop(x) + 0.5)
            p.beam("Timber", (x, side * (quarter(x) - 0.3), 9.6), (x, y, 10.6), 0.35)

    def stairs(x_top, z_top, z_bot, y, direction, width):
        n = int((z_top - z_bot) / 0.55)
        for i in range(n):
            z = z_top - (i + 0.5) * (z_top - z_bot) / n
            x = x_top + direction * (i + 0.5) * 0.55
            p.box("Plank", (0.65, width, 0.22), (x, y, z))
        for dy in (-width / 2, width / 2):
            a, b = Vector((x_top, y + dy, z_top)), Vector((x_top + direction * n * 0.55, y + dy, z_bot))
            p.beam("Timber", a, b, 0.22, 0.45)
            p.beam("Timber", a + Vector((0, 0, 1.2)), b + Vector((0, 0, 1.2)), 0.2, 0.2)
            p.box("Timber", (0.3, 0.3, 1.5), b + Vector((0, 0, 0.7)))
    for y in (-3.8, 3.8):
        stairs(-6.4, 10.2, deck_z(-2), y, 1, 1.8)
    stairs(7.9, fz, deck_z(5), 2.9, -1, 1.6)
    stairs(-11.9, 14.0, 10.3, -2.6, 1, 1.5)

    d = deck_z(0) + 0.15
    p.box("Timber", (3.6, 3.4, 0.5), (3.4, 0, d + 0.2), bevel=0.08)
    for i in range(5):
        p.box("Plank", (0.22, 3.1, 0.14), (2.1 + i * 0.65, 0, d + 0.5))
        p.box("Plank", (3.3, 0.18, 0.12), (3.4, -1.4 + i * 0.7, d + 0.55))
    p.tube("Timber", [(-3.4, 0, d), (-3.4, 0, d + 1.5)], [0.7, 0.55], 10)
    p.tube("Plank", [(-3.4, 0, d + 1.5), (-3.4, 0, d + 1.85)], [0.9, 0.75], 10)
    for i in range(4):
        a = i * math.pi / 4
        v = Vector((math.cos(a), math.sin(a), 0)) * 1.8
        p.beam("Bark", Vector((-3.4, 0, d + 1.25)) - v, Vector((-3.4, 0, d + 1.25)) + v, 0.2)
    for x, y, s in ((5.8, -4.2, 1.1), (6.6, -3.1, 0.95), (5.6, -2.9, 0.9), (-4.6, -4.4, 1.0), (-1.6, 4.4, 1.0), (-0.4, 4.6, 0.95),
                    (-8.2, 3.5, 1.0), (10.4, -2.0, 0.9)):
        _barrel(p, x, y, deck_z(x) + 0.1 if -6.5 < x < 8 else (10.3 if x < 0 else fz + 0.1), s)
    for x, y, s, rz in ((-2.2, -4.2, 1.7, 0.2), (-0.4, -4.4, 1.4, -0.3), (-2.1, -4.2, 1.1, 0.7), (5.6, 3.8, 1.8, -0.15), (-9.0, -3.6, 1.4, 0.4)):
        z = deck_z(x) + 0.1 if x > -6.5 else 10.3
        _crate(p, x, y, z + (1.7 if (x, s) == (-2.1, 1.1) else 0), s, rz)
    for x, y in ((1.4, -4.6), (6.4, 1.8), (-5.0, 2.4)):
        _coil(p, x, y, d, 0.75)
    _coil(p, 12.6, 1.2, fz + 0.05, 0.65)
    for x, y in ((-5.2, -2.6), (1.2, 3.9), (1.9, 4.5)):
        p.tube("Sail", [(x, y, d), (x, y, d + 0.6), (x + 0.1, y, d + 1.05), (x + 0.15, y, d + 1.25)], [0.6, 0.55, 0.2, 0.3], 7)

    wx, wz = -8.4, 10.3
    p.box("Timber", (0.5, 0.6, 1.7), (wx, 0, wz + 0.8), bevel=0.08)
    ring = [(wx - 0.4, math.cos(i / 12 * math.tau) * 1.05, wz + 1.7 + math.sin(i / 12 * math.tau) * 1.05) for i in range(13)]
    p.tube("Plank", ring, [0.13] * 13, 5)
    for i in range(4):
        a = i * math.pi / 4
        v = Vector((0, math.cos(a), math.sin(a))) * 1.35
        p.beam("Plank", Vector((wx - 0.4, 0, wz + 1.7)) - v, Vector((wx - 0.4, 0, wz + 1.7)) + v, 0.14)

    brace = -0.62
    fwd = Vector((math.cos(brace), math.sin(brace), 0))
    across = Vector((-math.sin(brace), math.cos(brace), 0))
    ringz = lambda c, r, z, mat="Bark", h=0.3: p.tube(mat, [(c[0], c[1], z), (c[0], c[1], z + h)], [r, r], 9)

    def sail(x, top, bot, wt, wb, belly):
        nu, nv = 14, 10
        sv = []
        for i in range(nu + 1):
            u = i / nu
            for k in range(nv + 1):
                v = k / nv
                width = wt + (wb - wt) * v
                bulge = math.sin(math.pi * min(1, v * 0.82 + 0.05)) * (0.35 + 0.65 * math.sin(math.pi * u) ** 0.6) * belly
                bulge += 0.14 * math.sin(u * math.pi * 7) * v + 0.45
                z = top - v * (top - bot) + math.sin(math.pi * u) ** 0.8 * v ** 3 * (top - bot) * 0.17
                sv.append(Vector((x, 0, z)) + across * (u - 0.5) * width + fwd * bulge)
        faces = [[i * (nv + 1) + k, i * (nv + 1) + k + 1, (i + 1) * (nv + 1) + k + 1, (i + 1) * (nv + 1) + k] for i in range(nu) for k in range(nv)]
        p.add("Sail", sv, faces)
        for k in (0, nv):
            for i in range(nu):
                p.beam("Bark", sv[i * (nv + 1) + k], sv[(i + 1) * (nv + 1) + k], 0.14)
        for i in (0, nu):
            for k in range(nv):
                p.beam("Bark", sv[i * (nv + 1) + k], sv[i * (nv + 1) + k + 1], 0.14)
        for k in (3, 6):
            for i in range(nu):
                for o in (0.05, -0.05):
                    p.beam("Plaster", sv[i * (nv + 1) + k] + fwd * o, sv[(i + 1) * (nv + 1) + k] + fwd * o, 0.04, 0.22)

    def yard(x, z, w, furled):
        c = Vector((x, 0, z)) + fwd * 0.45
        a, b = c - across * (w / 2 + 0.7), c + across * (w / 2 + 0.7)
        p.tube("Bark", [a, c, b], [0.17, 0.34, 0.17], 8)
        ringz((x, 0), 0.75, z - 0.25, "Timber", 0.5)
        if furled:
            pts, rad = [], []
            for i in range(17):
                u = i / 16
                pts.append(c + across * (u - 0.5) * w * 0.96 + Vector((0, 0, -0.55 - 0.2 * abs(math.sin(u * math.pi * 4)))) + fwd * 0.15)
                rad.append(0.3 + 0.4 * abs(math.sin(u * math.pi * 4)) ** 0.6)
            p.tube("Sail", pts, rad, 8)
            for i in (0, 4, 8, 12, 16):
                p.beam("Bark", pts[i] + Vector((0, 0, -0.45)), pts[i] + Vector((0, 0, 0.8)), 0.2, 0.2)
                for o in (-0.42, 0.42):
                    p.beam("Bark", pts[i] + Vector((0, 0, 0.6)), pts[i] + fwd * o + Vector((0, 0, -0.3)), 0.14)
        return a, b

    masts = ((9.6, 40.0, 0.92), (-1.2, 46.0, 1.0), (-11.0, 35.0, 0.76))
    for x, H, s in masts:
        base = deck_z(x) - 0.2 if x > -6 else 10.0
        r = 0.85 * (0.75 + 0.25 * s)
        y1 = base + (H - base) * 0.44
        y2 = base + (H - base) * 0.70
        y3 = base + (H - base) * 0.89
        p.tube("Bark", [(x, 0, base), (x, 0, y1), (x, 0, y2), (x, 0, H)], [r, r * 0.8, r * 0.55, 0.16], 10)
        for k in range(1, 6):
            z = base + (y1 - base) * k / 5.5
            ringz((x, 0), r * 1.04, z, "Timber", 0.22)
        nz = y1 + 0.8
        p.tube("Plank", [(x, 0, nz), (x, 0, nz + 0.3)], [1.7 * s, 1.8 * s], 10)
        pts = [Vector((x + math.cos(i / 10 * math.tau) * 1.65 * s, math.sin(i / 10 * math.tau) * 1.65 * s, nz + 0.3)) for i in range(11)]
        for a, b in zip(pts, pts[1:]):
            p.box("Timber", (0.18, 0.18, 1.1), a + Vector((0, 0, 0.55)))
            p.beam("Plank", a + Vector((0, 0, 1.1)), b + Vector((0, 0, 1.1)), 0.22)
        for i in range(4):
            a = i * math.pi / 2 + math.pi / 4
            p.beam("Timber", (x, 0, nz - 1.4), (x + math.cos(a) * 1.5 * s, math.sin(a) * 1.5 * s, nz), 0.25)

        low_furled = x != -1.2
        yard(x, y1 - 0.4, 18 * s, low_furled)
        if not low_furled:
            sail(x, y1 - 0.75, base + 5.6, 17.4 * s, 17.8 * s, 2.7)
        yard(x, y2, 13.6 * s, False)
        sail(x, y2 - 0.3, nz + 2.0, 13.0 * s, 16.4 * s, 2.3)
        yard(x, y3, 9.2 * s, x == -11.0)
        if x != -11.0:
            sail(x, y3 - 0.3, y2 + 1.0, 8.7 * s, 12.0 * s, 1.6)

        for side in (-1, 1):
            foot = []
            for j in range(4):
                xx = x - 0.4 - j * 1.15
                z = sheer(xx) + 0.1 if xx > -6.5 else 10.3
                out = half(xx) * 1.08 + 0.35 if xx > -6.5 else quarter(xx) + 0.25
                a = Vector((xx, side * out, z))
                b = Vector((x - 0.1 - j * 0.16, side * 0.75 * s, nz - 0.1))
                foot.append((a, b))
                p.beam("Bark", a, b, 0.16)
                p.box("Timber", (0.32, 0.32, 0.55), a.lerp(b, 0.07))
            p.beam("Timber", foot[0][0], foot[-1][0], 0.55, 0.3)
            n = int((nz - foot[0][0].z) / 0.95)
            for k in range(1, n):
                p.beam("Bark", foot[0][0].lerp(foot[0][1], k / n), foot[3][0].lerp(foot[3][1], k / n), 0.11)
            for off in (-1.0, 1.0):
                p.beam("Bark", (x + off * 0.3, side * 1.5 * s, nz + 0.2), (x + off * 0.2, side * 0.2, y3 + 0.6), 0.1)

        p.beam("Timber", (x, 0, H - 0.2), (x, 0, H + 1.6), 0.16)
        fv = []
        for i in range(11):
            u = i / 10
            wave = math.sin(u * 7) * 0.55 * u
            for dz in (0.75 * (1 - u * 0.85), -0.75 * (1 - u * 0.85)):
                fv.append((x - u * 5.6 * s, wave, H + 0.85 + dz - u * u * 1.1))
        p.add("SlateRed", fv, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(10)])

    bow0, tip = Vector((15.0, 0, fz - 0.4)), Vector((26.0, 0, 16.2))
    p.tube("Bark", [bow0, bow0.lerp(tip, 0.55), tip], [0.7, 0.48, 0.2], 9)
    for f in (0.2, 0.4, 0.62):
        c = bow0.lerp(tip, f)
        p.tube("Timber", [c, c + (tip - bow0).normalized() * 0.4], [0.72 - f * 0.4] * 2, 9)
    for x, H, s in ((9.6, 40.0, 0.92),):
        for z, f in ((H - 1.0, 1.0), (33.0, 0.78), (24.0, 0.55)):
            p.beam("Bark", (x, 0, z), bow0.lerp(tip, f), 0.12)
    for a, b in (((-1.2, 0, 45), (9.6, 0, 33.5)), ((-1.2, 0, 34), (9.6, 0, 22)), ((-11, 0, 34), (-1.2, 0, 32)),
                 ((-11, 0, 34.5), (-19.9, 0, 15.4)), ((-11, 0, 27), (-1.2, 0, 21))):
        p.beam("Bark", a, b, 0.12)

    jib = [bow0.lerp(tip, 0.93), bow0.lerp(tip, 0.3) + Vector((0, 0, 0.9)), Vector((10.6, 0, 31.0))]
    n = 9
    jv, jf, idx = [], [], {}
    for i in range(n + 1):
        for k in range(n + 1 - i):
            u, v = i / n, k / n
            q = jib[0] + (jib[1] - jib[0]) * u + (jib[2] - jib[0]) * v
            idx[i, k] = len(jv)
            jv.append(q + Vector((0, -6.5 * u * v - 3.2 * u * max(0, 1 - u - v), 0)))
    for i in range(n):
        for k in range(n - i):
            jf.append([idx[i, k], idx[i + 1, k], idx[i, k + 1]])
            if k < n - i - 1:
                jf.append([idx[i + 1, k], idx[i + 1, k + 1], idx[i, k + 1]])
    p.add("Sail", jv, jf)
    for k in (3, 6):
        for i in range(n - k):
            for o in (-0.05, 0.05):
                p.beam("Plaster", jv[idx[i, k]] + Vector((0, o, 0)), jv[idx[i + 1, k]] + Vector((0, o, 0)), 0.04, 0.22)
    for i in range(n):
        p.beam("Bark", jv[idx[i, 0]], jv[idx[i + 1, 0]], 0.13)
        p.beam("Bark", jv[idx[i, n - i]], jv[idx[i + 1, n - i - 1]], 0.13)

    keelx = lambda x: Vector((x, 0, keel(x)))
    for a, b in zip(xs, xs[1:]):
        p.beam("Bark", keelx(a), keelx(b), 0.7, 0.6)
    stem = [keelx(X1 - 2.4), Vector((X1 - 0.2, 0, 2.6)), Vector((X1 + 0.9, 0, 6.2)), Vector((X1 + 1.0, 0, 8.6)), Vector((X1 - 0.2, 0, 10.2))]
    p.tube("Bark", stem, [0.55, 0.6, 0.55, 0.45, 0.3], 8)
    head = [Vector((X1 + 0.5, 0, 5.2)), Vector((X1 + 2.0, 0, 6.4)), Vector((X1 + 2.9, 0, 8.0)), Vector((X1 + 3.0, 0, 9.0))]
    p.tube("Plaster", head, [0.35, 0.75, 0.55, 0.4], 8)
    p.tube("Plaster", [head[3] + Vector((0, 0, -0.2)), head[3] + Vector((0.35, 0, 0.5)), head[3] + Vector((0.6, 0, 1.0))], [0.5, 0.62, 0.3], 8)
    p.tube("Plank", [head[3] + Vector((0.1, 0, 0.9)), head[3] + Vector((-0.8, 0, 0.6)), head[3] + Vector((-1.6, 0, -0.9))], [0.5, 0.4, 0.12], 7)
    for side in (-1, 1):
        p.tube("Plaster", [head[2], head[2] + Vector((0.8, side * 0.8, -0.2)), head[2] + Vector((1.6, side * 0.35, 0.5))], [0.24, 0.18, 0.14], 6)
        for j in range(5):
            a = head[2] + Vector((-0.4 - j * 0.25, side * 0.55, 0.2 - j * 0.3))
            p.beam("Sail", a, a + Vector((-2.6 + j * 0.3, side * (1.1 - j * 0.1), 1.5 - j * 0.45)), 0.2, 0.42)

        pts = [Vector((x, side * (half(x) * 1.07 + 0.35), sheer(x) - 0.75)) for x in (11.5, 13.5, 15.5, 17.2, 18.6)]
        p.tube("Plank", pts + [Vector((X1 + 1.2, side * 0.5, 8.9))], [0.22] * 6, 6)

        ax, ay = 13.2, side * (half(13.2) * 1.12 + 0.55)
        p.beam("StoneDark", (ax, ay, 0.9), (ax, ay, 5.6), 0.42)
        p.beam("Timber", (ax - 1.5, ay, 5.1), (ax + 1.5, ay, 5.1), 0.4)
        arm = [(ax - 1.6, ay, 2.5), (ax - 1.1, ay, 1.3), (ax, ay, 0.8), (ax + 1.1, ay, 1.3), (ax + 1.6, ay, 2.5)]
        p.tube("StoneDark", arm, [0.12, 0.28, 0.36, 0.28, 0.12], 6)
        p.beam("Bark", (ax, ay, 5.5), (ax - 0.3, side * (half(ax) + 0.1), sheer(ax) + 0.2), 0.2)

    p.box("Timber", (1.6, 0.55, 7.6), (X0 - 0.55, 0, 2.0), bevel=0.12)
    for z in (-0.5, 1.8, 4.1):
        p.box("StoneDark", (1.75, 0.7, 0.35), (X0 - 0.55, 0, z))

    for side in (-1, 1):
        x, out = 4.0, half(4.0) * 1.12 + 0.4
        for dy in (0.0, 1.1):
            pts = [Vector((x - 0.55 + dy, side * (out + 0.25), 0.6)), Vector((x - 0.55 + dy, side * (half(x) + 0.2), sheer(x) + 0.35))]
            p.beam("Bark", pts[0], pts[1], 0.16)
        for k in range(1, 8):
            a = Vector((x - 0.55, side * (out + 0.25), 0.6)).lerp(Vector((x - 0.55, side * (half(x) + 0.2), sheer(x) + 0.35)), k / 8)
            p.beam("Plank", a, a + Vector((1.1, 0, 0)), 0.2)

    for x, y in ((-19.9, -3.9), (-19.9, 3.9)):
        p.box("Timber", (0.35, 0.35, 2.4), (x, y, 15.1))
        p.lantern((x, y, 17.2), 1.15)
    p.box("Timber", (0.4, 0.4, 2.8), (-20.3, 0, 15.2))
    p.lantern((-20.3, 0, 17.9), 1.5)
    for y in (-fore(14.4) + 0.2, fore(14.4) - 0.2):
        p.box("Timber", (0.3, 0.3, 1.8), (14.5, y, fz + 1.0))
        p.lantern((14.5, y, fz + 2.6), 0.8)
    for side in (-1, 1):
        p.beam("Timber", (-6.3, side * (quarter(-6.3) - 0.2), 9.0), (-5.4, side * (quarter(-6.3) - 0.2), 9.0), 0.25)
        p.lantern((-5.4, side * (quarter(-6.3) - 0.2), 7.9), 0.7)

    m = Matrix.Translation(SHIP_LOCAL) @ Matrix.Rotation(SHIP_YAW, 4, "Z")
    for bm in p.bms.values():
        bm.transform(m)
    p.lights = [tuple(m @ Vector(l)) for l in p.lights]

def _skiff(p):
    L, B = 10.0, 1.95

    def half(x):
        t = x / (L / 2)
        return B * (1 - 0.35 * abs(t) ** 2.5) if t < 0 else B * max(0.1, 1 - t ** 2.2)
    def keel(x):
        t = x / (L / 2)
        return -0.55 + (1.1 if t > 0 else 0.7) * t ** 4
    def sheer(x):
        t = x / (L / 2)
        return 1.45 + (0.9 if t > 0 else 0.45) * t * t

    xs = _hull(p, -L / 2, L / 2, 14, half, keel, sheer, 0.34, 1.05)
    _strakes(p, xs, half, keel, sheer, [(1.0, "Plank", 0.55, 0.26), (0.77, "Plank", 0.2, 0.34), (0.55, "Bark", 0.2, 0.24), (0.34, "Plank", 0.18, 0.34)])
    for x in (-3.4, -1.7, 0.0, 1.7, 3.4):
        for side in (-1, 1):
            p.beam("Timber", (x, side * (half(x) - 0.38), sheer(x) - 1.0), (x, side * (half(x) - 0.36), sheer(x) + 0.05), 0.2)
    for x in (-3.0, -0.6, 2.0):
        p.box("Plank", (0.85, 2 * half(x) - 0.4, 0.2), (x, 0, sheer(x) - 0.42), bevel=0.05)
    for a, b in zip(xs, xs[1:]):
        p.beam("Bark", (a, 0, keel(a)), (b, 0, keel(b)), 0.24, 0.24)
    p.tube("Bark", [(4.3, 0, keel(4.3)), (5.15, 0, 1.3), (5.3, 0, 2.55), (5.0, 0, 3.0)], [0.2, 0.22, 0.2, 0.12], 6)
    p.box("Timber", (0.4, 0.4, 2.2), (-5.05, 0, 1.3), bevel=0.06)
    for side in (-1, 1):
        a, b = Vector((-2.6, side * 0.75, 1.25)), Vector((3.3, side * 1.6, 1.85))
        p.beam("Plank", a, b, 0.17)
        p.beam("Plank", b, b + (b - a).normalized() * 1.5, 0.12, 0.62)
        p.box("Bark", (0.22, 0.2, 0.55), (0.4, side * (half(0.4) - 0.05), sheer(0.4) + 0.3))
    _barrel(p, -3.9, -0.55, 0.45, 0.75)
    _crate(p, -3.8, 0.65, 0.45, 0.85, 0.3)
    _coil(p, 3.2, 0, 0.55, 0.45)
    p.tube("Sail", [(0.8, 0.5, 0.45), (0.8, 0.5, 1.0), (0.9, 0.5, 1.3)], [0.48, 0.42, 0.15], 7)
    p.box("Timber", (0.22, 0.22, 2.0), (-4.7, 0, 2.3))
    p.lantern((-4.7, 0, 3.65), 0.55)

def boat(name, small):
    p = Piece(name)
    (_skiff if small else _ship)(p)
    if small:
        for bm in p.bms.values():
            bm.transform(Matrix.Scale(0.9, 4))
        p.lights = [tuple(Vector(l) * 0.9) for l in p.lights]
    return p
