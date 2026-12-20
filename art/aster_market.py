"""Market Square of Aster kit: four different stalls, the mana well and three loose prop clusters. Every object is built at
the origin (pivot at the centre of its base, front facing -Y). <Name>_Glow objects become Neon.
blender.exe -b --factory-startup --python art/build.py -- market"""
ART = r"E:\Roblox Games\anime-fighter\art"
_src = open(ART + r"\aster_monument.py").read()
# only the shared helpers: everything above the monument's own first piece
exec(_src.split("# ---------------------------------------------------------------- dais and steps")[0], globals())

rnd = random.Random(8812)
STEEL, EDGE, FULLER = shade(IRON, 10.0), shade(IRON, 15.0), shade(IRON, 3.5)
ORANGE, TERRA_C = tints(*CITY_ORANGE), TERRA
_shift = [0]
_plain_solid = solid


def solid(g, verts, faces, colour, bevel=0.0, cols=None):
    # every island gets its own sub-hundredth offset so pressed-together faces never share a plane (z-fighting in Studio)
    _shift[0] += 1
    k = _shift[0]
    off = V((((k * 7) % 11 - 5) * 0.0023, ((k * 5) % 13 - 6) * 0.0022, ((k * 3) % 7 - 3) * 0.0024))
    pts = [V(v) for v in verts]
    if min(p.z for p in pts) < 0.03:
        off.z = ((k * 3) % 7) * 0.0024
    _plain_solid(g, [p + off for p in pts], faces, colour, bevel, cols)


def ball(g, c, r, colour, squash=1.0, sub=1, jitter=0.0):
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
    tmp.verts.ensure_lookup_table()
    verts = []
    for v in tmp.verts:
        k = 1 + (rnd.uniform(-jitter, jitter) if jitter else 0.0)
        verts.append(V(c) + V((v.co.x * k, v.co.y * k, v.co.z * k * squash)))
    faces = [tuple(v.index for v in f.verts) for f in tmp.faces]
    tmp.free()
    solid(g, verts, faces, colour)


def rod(g, a, b, r, colour, n=6, bevel=0.0, r1=None):
    a, b = V(a), V(b)
    d = (b - a).normalized()
    s = d.cross(UP)
    s = s.normalized() if s.length > 1e-4 else V((1, 0, 0))
    u = s.cross(d)
    rings = [[p + (s * math.cos(2 * PI * i / n + 0.2) + u * math.sin(2 * PI * i / n + 0.2)) * rr for i in range(n)]
             for p, rr in ((a, r), (b, r if r1 is None else r1))]
    loft(g, rings, colour, bevel)


def rope(g, pts, r, colour, n=4):
    taper(g, pts, [r] * len(pts), colour, n)


def ribbon(g, x0, x1, prof, th, colour, lift=0.0):
    """A thick strip of canvas: prof is (y, z) stations running front to back."""
    loft(g, [[(x0, y, z + lift), (x1, y, z + lift), (x1, y, z + th + lift), (x0, y, z + th + lift)] for y, z in prof], colour)


def tooth(g, x0, x1, y, z, drop, colour, th=0.12):
    xm, w = (x0 + x1) / 2, (x1 - x0)
    plate(g, [(x0, z), (x1, z), (x1, z - drop * 0.55), (xm + w * 0.22, z - drop * 0.92), (xm, z - drop),
              (xm - w * 0.22, z - drop * 0.92), (x0, z - drop * 0.55)], y - th / 2, y + th / 2, colour)


def post(g, x, y, h_, w, colour=None, foot=True, cap=True):
    bx(g, (x, y, h_ / 2), (w, w, h_), colour or TIMBER[1], w * 0.18)
    if foot:
        bx(g, (x, y, 0.22), (w + 0.34, w + 0.34, 0.44), STONE_D[0], 0.1)
    if cap:
        bx(g, (x, y, h_ + 0.08), (w + 0.18, w + 0.18, 0.22), GOLD, 0.05)


def star4(g, x, y, z, r, colour, depth=0.09):
    pts = [(x + math.cos(i * PI / 4 + PI / 2) * (r if i % 2 == 0 else r * 0.34), z + math.sin(i * PI / 4 + PI / 2) * (r if i % 2 == 0 else r * 0.34)) for i in range(8)]
    plate(g, pts, y - depth, y, colour)


def crate(g, c, w, d, h_, yaw=0.0, wood=None, lid=True):
    """c is the centre of the crate's floor."""
    m = Matrix.Rotation(yaw, 3, "Z")
    c = V(c)

    def at(x, y, z):
        return c + m @ V((x, y, z))
    wood = wood or TIMBER[2]
    dark = TIMBER_D[0]
    if lid:
        bx(g, at(0, 0, h_ / 2), (w - 0.14, d - 0.14, h_ - 0.1), wood, 0.05, yaw=yaw)
        for i in range(3):
            bx(g, at((i - 1) * w * 0.3, 0, h_ - 0.02), (w * 0.27, d - 0.26, 0.1), TIMBER[0], 0.0, yaw=yaw)
    else:
        bx(g, at(0, 0, 0.1), (w - 0.24, d - 0.24, 0.2), wood, yaw=yaw)
        for s in (-1, 1):
            bx(g, at(0, s * (d / 2 - 0.13), h_ / 2), (w - 0.1, 0.14, h_ - 0.12), wood, 0.04, yaw=yaw)
            bx(g, at(s * (w / 2 - 0.13), 0, h_ / 2), (0.14, d - 0.3, h_ - 0.1), wood, 0.04, yaw=yaw)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(g, at(sx * (w / 2 - 0.06), sy * (d / 2 - 0.06), h_ / 2), (0.2, 0.2, h_ + 0.02), dark, 0.04, yaw=yaw)
    for sy in (-1, 1):
        for z in (0.15, h_ - 0.135):
            bx(g, at(0, sy * (d / 2 - 0.05), z), (w - 0.3, 0.1, 0.2), dark, 0.0, yaw=yaw)


def heap(g, c, w, d, r, colours, layers=2, squash=0.95, sub=1, stem=None):
    """Round produce packed into a w x d tray; c is the centre of the tray floor."""
    c = V(c)
    for L in range(layers):
        nx, ny = max(1, int((w - L * r * 1.6) / (r * 1.85))), max(1, int((d - L * r * 1.6) / (r * 1.85)))
        for i in range(nx):
            for j in range(ny):
                p = c + V(((i - (nx - 1) / 2) * r * 1.8, (j - (ny - 1) / 2) * r * 1.8, r * squash * 0.72 + L * r * 1.0))
                ball(g, p, r * rnd.uniform(0.93, 1.06), rnd.choice(colours), squash, sub)
                if stem and (L == layers - 1) and (i + j) % 2 == 0:
                    bx(g, p + V((0, 0, r * squash)), (0.07, 0.07, 0.18), stem)


def sack(g, x, y, r, h_, colour, tie=None, z=0.0, lean=0.0):
    rows = ((0.0, 0.72), (0.12, 0.98), (0.42, 1.06), (0.68, 0.86), (0.84, 0.36), (0.9, 0.32), (1.0, 0.52))
    n = 9
    rings = []
    for k, (t, rr) in enumerate(rows):
        rings.append([(x + math.cos(2 * PI * i / n + 0.3) * r * rr * (1 + 0.07 * ((i * 3 + k) % 3 - 1)) + lean * t,
                       y + math.sin(2 * PI * i / n + 0.3) * r * rr * 0.9 * (1 + 0.06 * ((i + k * 2) % 3 - 1)),
                       z + t * h_) for i in range(n)])
    loft(g, rings, colour)
    turned(g, [(r * 0.38, z + h_ * 0.83), (r * 0.42, z + h_ * 0.875), (r * 0.36, z + h_ * 0.92)], tie or TIMBER_D[1], n, x + lean * 0.87, y)


def barrel(g, c, r, h_, axis=(0, 0, 1), wood=None, hoop=IRON):
    """c is the centre of the barrel."""
    c, a = V(c), V(axis).normalized()
    s = a.cross(V((0, 1, 0))) if abs(a.y) < 0.9 else a.cross(V((1, 0, 0)))
    s.normalize()
    u = a.cross(s)
    n = 12

    def ring(t, rr):
        return [c + a * (t * h_) + (s * math.cos(2 * PI * i / n) + u * math.sin(2 * PI * i / n)) * rr for i in range(n)]
    wood = wood or TIMBER[0]
    strip = [wood, shade(wood, 0.82)] * (n // 2)
    loft(g, [ring(t, rr) for t, rr in ((-0.5, r * 0.82), (-0.28, r * 0.97), (0.0, r * 1.04), (0.28, r * 0.97), (0.5, r * 0.82))], wood, 0.0, strip)
    for t, rr in ((-0.4, r * 0.93), (-0.17, r * 1.04), (0.17, r * 1.04), (0.4, r * 0.93)):
        loft(g, [ring(t - 0.035, rr), ring(t + 0.035, rr)], hoop)
    for e in (-1, 1):
        loft(g, [ring(e * 0.47, r * 0.66), ring(e * 0.53, r * 0.66)], TIMBER_D[0])


def sword(g, hilt, tip, width=0.28, face=(0, -1, 0), guard=GOLD, grip=None):
    """hilt is the guard's centre, tip the point."""
    hilt, tip = V(hilt), V(tip)
    d = (tip - hilt).normalized()
    n = V(face).normalized()
    n = (n - d * n.dot(d)).normalized()
    s = d.cross(n)
    ln = (tip - hilt).length
    out = [(0, -width / 2), (ln * 0.8, -width * 0.44), (ln, 0), (ln * 0.8, width * 0.44), (0, width / 2)]
    extrude(g, out, lambda u, v: hilt + d * u + s * v - n * 0.045, lambda u, v: hilt + d * u + s * v + n * 0.045, STEEL)
    rod(g, hilt + d * 0.1 + n * 0.05, hilt + d * ln * 0.66 + n * 0.05, width * 0.08, STONE_D[2], 4)
    rod(g, hilt - s * width * 1.5, hilt + s * width * 1.5, width * 0.28, guard, 6)
    rod(g, hilt, hilt - d * width * 2.4, width * 0.24, grip or TIMBER_D[1], 6)
    ball(g, hilt - d * width * 2.55, width * 0.36, guard)


def shield(g, x, y, z, r, field, rim, kind=0):
    if kind == 0:
        out = [(math.cos(i * PI / 6) * r, math.sin(i * PI / 6) * r) for i in range(12)]
    elif kind == 1:
        out = [(-r * 0.85, r), (r * 0.85, r), (r * 0.85, r * 0.1), (0, -r * 1.3), (-r * 0.85, r * 0.1)]
    else:
        out = [(-r * 0.75, r * 0.7), (0, r * 1.15), (r * 0.75, r * 0.7), (r * 0.75, -r * 0.7), (0, -r * 1.15), (-r * 0.75, -r * 0.7)]
    plate(g, [(x + a, z + b) for a, b in out], y - 0.16, y, rim, 0.04)
    plate(g, [(x + a * 0.78, z + b * 0.78) for a, b in out], y - 0.23, y - 0.1, field)
    if kind == 0:
        ball(g, (x, y - 0.24, z), r * 0.26, STEEL, 1.0, 1)
    elif kind == 1:
        plate(g, [(x - r * 0.12, z - r * 0.75), (x + r * 0.12, z - r * 0.75), (x + r * 0.12, z + r * 0.62), (x - r * 0.12, z + r * 0.62)], y - 0.27, y - 0.2, rim)
        plate(g, [(x - r * 0.55, z + r * 0.12), (x + r * 0.55, z + r * 0.12), (x + r * 0.55, z + r * 0.34), (x - r * 0.55, z + r * 0.34)], y - 0.29, y - 0.2, rim)
    else:
        star4(g, x, y - 0.21, z, r * 0.62, rim)


# ---------------------------------------------------------------- 1. produce
def produce():
    g = group("Stall_Produce")
    for x in (-4.1, 4.1):
        post(g, x, -2.35, 7.45, 0.46)
        post(g, x, 2.35, 8.85, 0.52)
    bar(g, (-4.5, -2.35, 7.3), (4.5, -2.35, 7.3), 0.3, 0.34, TIMBER_D[0], 0.07)
    bar(g, (-4.5, 2.35, 8.65), (4.5, 2.35, 8.65), 0.3, 0.34, TIMBER_D[0], 0.07)
    for x in (-4.1, 4.1):
        bar(g, (x, -2.35, 7.1), (x, 2.35, 8.45), 0.24, 0.26, TIMBER[1], 0.05)
        for y, z, s in ((-2.35, 6.15, 1), (2.35, 7.5, -1)):
            bar(g, (x, y, z), (x, y + s * 1.0, z + 1.0 + s * 0.25), 0.18, 0.2, TIMBER_D[1], 0.0)
    # awning
    prof = [(-3.25, 7.1), (-2.35, 7.51), (-0.8, 7.93), (0.8, 8.4), (2.95, 9.1)]
    n = 9
    for i in range(n):
        x0, x1 = -4.6 + i * 9.2 / n, -4.6 + (i + 1) * 9.2 / n
        col = TERRA[0] if i % 2 == 0 else TRIM[0]
        ribbon(g, x0 - 0.02, x1 + 0.02, prof, 0.16, col, 0.03 if i % 2 else 0.0)
        tooth(g, x0 + 0.02, x1 - 0.02, -3.27, 7.23, 0.74, col)
        rod(g, (x0 - 0.045, -3.36, 7.23), (x1, -3.36, 7.23), 0.09 + 0.012 * (i % 2), GOLD, 6)
    # counter
    bx(g, (0, -2.05, 3.57), (8.5, 1.9, 0.36), TIMBER[2], 0.09)
    bx(g, (0, -2.2, 0.22), (8.0, 1.2, 0.44), STONE_D[1], 0.1)
    bx(g, (0, -2.15, 1.9), (7.7, 0.8, 3.0), TIMBER_D[0], 0.0)
    for i in range(12):
        x = -3.69 + i * 0.67
        bx(g, (x, -2.6, 1.88), (0.62, 0.16, 2.86 + 0.04 * (i % 2)), TIMBER[i % 3], 0.04)
    for z in (0.75, 3.05):
        bx(g, (0, -2.72, z), (8.0, 0.14, 0.26), TIMBER_D[1], 0.05)
    plate(g, [(math.cos(i * PI / 6) * 0.82, 1.9 + math.sin(i * PI / 6) * 0.82) for i in range(12)], -2.86, -2.66, GOLD, 0.05)
    plate(g, [(math.cos(i * PI / 6) * 0.62, 1.9 + math.sin(i * PI / 6) * 0.62) for i in range(12)], -2.92, -2.8, TERRA[1])
    star4(g, 0, -2.9, 1.9, 0.54, TRIM[0])
    # counter trays of produce, tipped toward the buyer
    m = Matrix.Rotation(RAD(14), 3, "X")
    fills = ((ORANGE[0], ORANGE[2], 0.27), (TERRA[1], TERRA[3], 0.25), (GOLD, shade(GOLD, 1.25), 0.23), (LAWN[3], LAWN[0], 0.34))
    for k, (a, b, r) in enumerate(fills):
        cx = -3.05 + k * 2.03
        base = V((cx, -2.05, 3.98))

        def at(x, y, z):
            return base + m @ V((x, y, z))
        bx(g, at(0, 0, 0), (1.9, 1.6, 0.16), TIMBER[0], 0.04, rot=m)
        for s in (-1, 1):
            bx(g, at(s * 0.91, 0, 0.24), (0.13, 1.62, 0.44), TIMBER_D[0], 0.03, rot=m)
            bx(g, at(0, s * 0.76, 0.2 if s < 0 else 0.3), (1.74, 0.13, 0.34 if s < 0 else 0.52), TIMBER[1], 0.03, rot=m)
        bx(g, (cx, -1.6, 3.83), (1.6, 0.3, 0.22), TIMBER_D[1])
        for i in range(int(1.6 / (r * 1.85))):
            for j in range(int(1.3 / (r * 1.85))):
                for L in range(2):
                    nx, ny = int(1.6 / (r * 1.85)), int(1.3 / (r * 1.85))
                    if L and (i >= nx - 1 or j >= ny - 1):
                        continue
                    ball(g, at((i - (nx - 1) / 2 + L * 0.5) * r * 1.8, (j - (ny - 1) / 2 + L * 0.5) * r * 1.8, 0.08 + r * 0.62 + L * r * 1.12),
                         r * rnd.uniform(0.95, 1.07), rnd.choice((a, b)), 0.92)
    # ground crates and pumpkins
    crate(g, (-2.9, -3.64, 0), 2.0, 1.45, 1.05, 0.08, lid=False)
    bx(g, (-2.9, -3.64, 0.42), (1.62, 1.08, 0.5), TIMBER_D[1], 0.0, yaw=0.08)
    heap(g, (-2.9, -3.64, 0.66), 1.8, 1.25, 0.3, [LAWN[0], LAWN[1], LAWN[3]], 2, 0.9)
    crate(g, (2.95, -3.6, 0), 1.8, 1.4, 0.9, -0.12, lid=False)
    bx(g, (2.95, -3.6, 0.36), (1.42, 1.04, 0.4), TIMBER_D[1], 0.0, yaw=-0.12)
    heap(g, (2.95, -3.6, 0.55), 1.6, 1.2, 0.27, [TERRA[0], TERRA[3]], 2)
    for x, y, r, col in ((0.6, -3.55, 0.62, ORANGE[1]), (-0.55, -3.4, 0.45, ORANGE[3]), (1.45, -3.3, 0.36, GOLD)):
        turned(g, [(r * 0.55, 0.0), (r, r * 0.42), (r, r * 0.92), (r * 0.55, r * 1.35)], col, 10, x, y, 0.0, r * 0.14)
        for i in range(5):
            a = i * 2 * PI / 5
            rope(g, [(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, r * 0.04), (x + math.cos(a) * r * 1.03, y + math.sin(a) * r * 1.03, r * 0.67),
                     (x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45, r * 1.38)], r * 0.09, shade(col, 0.82))
        rod(g, (x, y, r * 1.3), (x + 0.08, y, r * 1.72), 0.09, TIMBER_D[0], 5)
    # back shelf with baskets
    for z in (3.2, 5.0):
        bx(g, (0, 2.3, z), (7.8, 1.0, 0.18), TIMBER[0], 0.05)
    bx(g, (0, 2.58, 1.9), (7.8, 0.18, 3.0), TIMBER_D[0], 0.05)
    for i, x in enumerate((-2.9, -0.95, 1.0, 2.9)):
        turned(g, [(0.55, 5.06), (0.72, 5.68), (0.76, 5.8)], TIMBER[2], 10, x, 2.2)
        for a, b in ((-0.25, -0.1), (0.27, -0.18), (0.02, 0.24), (0.0, -0.05)):
            ball(g, (x + a, 2.2 + b, 5.85 + (0.18 if a == 0 else 0)), 0.29, (ORANGE[0], LAWN[2], TERRA[2], GOLD)[i])
    # garlic and pepper strings
    for x, col, r in ((-3.55, TRIM[1], 0.22), (-2.95, TERRA[3], 0.17), (3.5, TRIM[0], 0.22)):
        rod(g, (x, -2.35, 7.2), (x, -2.55, 4.9), 0.035, TIMBER_D[1], 4)
        for i in range(5):
            ball(g, (x + (0.12 if i % 2 else -0.1), -2.39 - i * 0.035, 6.1 - i * 0.27), r, col, 1.2)
    # hanging price board
    bar(g, (1.15, -2.75, 6.25), (3.05, -2.75, 6.25), 0.14, 0.14, IRON)
    for x in (1.35, 2.85):
        rod(g, (x, -2.75, 6.25), (x, -2.75, 5.85), 0.045, IRON, 5)
        bar(g, (x, -2.75, 6.25), (x, -2.35, 7.25), 0.1, 0.1, IRON)
    bx(g, (2.1, -2.75, 5.42), (2.0, 0.2, 1.05), TIMBER[2], 0.07)
    for z in (4.95, 5.91):
        bx(g, (2.1, -2.75, z), (2.14, 0.26, 0.13), TIMBER_D[1], 0.04)
    for k, (col, x) in enumerate(((ORANGE[0], 1.55), (TERRA[1], 1.55), (LAWN[3], 1.55))):
        z = 5.70 - k * 0.3
        ball(g, (x, -2.87, z), 0.12, col)
        for i in range(3):
            diamond(g, (2.15 + i * 0.3, -2.86, z), 0.11, 0.1, 0.05, GOLD)
    bar(g, (-4.1, -2.35, 7.55), (-4.1, -2.35, 8.85), 0.12, 0.12, IRON)
    plate(g, [(-4.1, 8.85), (-3.0, 8.6), (-4.1, 8.3)], -2.4, -2.3, TERRA[1])


# ---------------------------------------------------------------- 2. cloth
def cloth():
    g = group("Stall_Cloth")
    hw, hd, eave, apex = 4.3, 2.9, 7.0, 10.0
    for x in (-hw + 0.2, hw - 0.2):
        for y in (-hd + 0.2, hd - 0.2):
            turned(g, [(0.4, 0.0), (0.4, 0.4), (0.22, 0.62), (0.2, 3.6), (0.3, 3.75), (0.2, 3.9), (0.2, eave + 0.34)], TIMBER_D[0], 8, x, y)
            turned(g, [(0.3, eave - 0.45), (0.33, eave - 0.3), (0.24, eave - 0.2)], GOLD, 8, x, y)
    for y in (-hd + 0.2, hd - 0.2):
        bar(g, (-hw - 0.1, y, eave - 0.05), (hw + 0.1, y, eave - 0.05), 0.24, 0.24, TIMBER[1], 0.05)
    for x in (-hw + 0.2, hw - 0.2):
        bar(g, (x, -hd, eave - 0.1), (x, hd, eave - 0.1), 0.22, 0.22, TIMBER[1], 0.05)
    # tent canopy: sagging panels from a high peak to scalloped eaves
    corners = [V((-hw - 0.35, -hd - 0.35, eave)), V((hw + 0.35, -hd - 0.35, eave)), V((hw + 0.35, hd + 0.35, eave)), V((-hw - 0.35, hd + 0.35, eave))]
    top = V((0, 0, apex))
    idx = 0
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        cnt = 6 if k % 2 == 0 else 4
        for i in range(cnt):
            p, q = a.lerp(b, i / cnt), a.lerp(b, (i + 1) / cnt)
            col = NAVY if idx % 2 == 0 else TRIM[1]
            idx += 1
            rings = []
            for t in (0.0, 0.34, 0.68, 0.96):
                sag = -0.42 * math.sin(PI * min(t, 1.0)) * 1.0
                l, r = p.lerp(top, t), q.lerp(top, t)
                l.z += sag
                r.z += sag
                rings.append([l, r, r + UP * 0.14, l + UP * 0.14])
            loft(g, rings, col)
            # valance
            d = q - p
            m, s = (p + q) / 2, d.normalized()
            out = V((s.y, -s.x, 0))
            pts = lambda u, dz, off: p + s * u + out * off + UP * dz
            L = d.length
            extrude(g, [(0.17, 0.12), (L - 0.17, 0.12), (L - 0.17, -0.35), (L * 0.5, -0.82), (0.17, -0.35)],
                    lambda u, v: pts(u, v, 0.02), lambda u, v: pts(u, v, 0.15), col)
            ball(g, m + out * 0.09 + UP * -0.9, 0.14, GOLD)
        rope(g, [a.lerp(top, t) + UP * (0.13 - 0.42 * math.sin(PI * t)) for t in (0.0, 0.17, 0.34, 0.51, 0.68, 0.84, 0.97)], 0.1, GOLD, 5)
        bar(g, a + UP * (0.14 + 0.045 * (k % 2)) - (b - a).normalized() * (0.03 + 0.1 * (k % 2)), b + UP * (0.14 + 0.045 * (k % 2)) + (b - a).normalized() * (0.03 + 0.1 * (k % 2)), 0.14, 0.16, GOLD)
    turned(g, [(0.55, apex - 0.35), (0.3, apex + 0.1), (0.42, apex + 0.35), (0.12, apex + 0.55), (0.1, apex + 1.9)], GOLD, 8)
    diamond(g, (0, 0, apex + 2.05), 0.22, 0.42, 0.22, GOLD)
    plate(g, [(0.05, apex + 1.75), (1.7, apex + 1.45), (1.15, apex + 1.2), (1.7, apex + 0.9), (0.05, apex + 1.05)], -0.04, 0.04, WINE)
    # back rack of bolts
    for x in (-3.3, 0.0, 3.3):
        bx(g, (x, 2.35, 2.9), (0.22, 0.5, 5.8), TIMBER[0], 0.05)
    for z in (0.5, 2.2, 3.9, 5.6):
        bx(g, (0, 2.35, z), (6.9, 1.0, 0.2), TIMBER[1], 0.05)
    cols = [WINE, NAVY, GOLD, TRIM[0], shade(WINE, 0.7), TERRA[1]]
    k = 0
    for z in (0.6, 2.3, 4.0):
        x = -3.0
        for i in range(8):
            x = -2.85 + i * 0.81
            if abs(x) < 0.3 or abs(abs(x) - 3.3) < 0.2:
                x += 0.22
            r = 0.34 + 0.05 * ((i + k) % 3)
            col = cols[(i * 5 + k * 2) % 6]
            rod(g, (x, 1.75, z + r - 0.045), (x, 2.95, z + r - 0.045), r, col, 9)
            rod(g, (x, 1.66, z + r), (x, 1.8, z + r), r * 0.35, TIMBER[2], 6)
            bx(g, (x, 2.0, z + r), (r * 2.06, 0.18, 0.12), GOLD if col != GOLD else WINE)
        k += 1
    # counter table with folded stacks and a draped runner
    bx(g, (-0.7, -2.0, 3.6), (5.4, 1.9, 0.3), TIMBER[2], 0.08)
    for x in (-3.15, 1.75):
        for y in (-2.75, -1.25):
            rod(g, (x, y, 0), (x, y, 3.5), 0.17, TIMBER_D[0], 6)
        bar(g, (x, -2.75, 1.1), (x, -1.25, 1.1), 0.16, 0.16, TIMBER[0])
    bar(g, (-3.15, -2.0, 1.15), (1.75, -2.0, 1.15), 0.16, 0.18, TIMBER[0])
    drape = [(-1.04, 3.7), (-2.9, 3.78), (-3.0, 3.7), (-3.08, 2.6), (-3.02, 1.5)]
    loft(g, [[(-1.6, y, z), (0.2, y, z), (0.2, y - (0.1 if i > 1 else 0), z + (0.1 if i < 3 else 0)), (-1.6, y - (0.1 if i > 1 else 0), z + (0.1 if i < 3 else 0))]
             for i, (y, z) in enumerate(drape)], WINE)
    plate(g, [(-1.6, 1.55), (0.2, 1.55), (0.2, 1.3), (-0.7, 0.95), (-1.6, 1.3)], -3.14, -3.0, GOLD)
    star4(g, -0.7, -3.19, 2.3, 0.55, GOLD)
    for x, names in ((-2.55, (NAVY, TRIM[0], WINE, GOLD)), (1.0, (GOLD, WINE, NAVY))):
        for i, col in enumerate(names):
            bx(g, (x + 0.05 * (i % 2), -2.05, 3.88 + i * 0.25), (1.4 - i * 0.09, 1.3 - i * 0.07, 0.27), col, 0.09)
    # side drapes hanging from a rail, gathered folds
    bar(g, (-4.1, -2.7, 6.3), (-4.1, 2.7, 6.3), 0.16, 0.16, GOLD)
    for j, (col, low) in enumerate(((GOLD, 2.6), (WINE, 1.2))):
        y0 = -0.6 + j * 1.55
        rings = []
        for z, pinch in ((6.42, 1.0), (4.9, 0.78), (3.5, 0.95), (low, 1.0)):
            pts = [(-4.1 + 0.2 * (1 if i % 2 else -1) * (0.5 if z > 6 else 1), y0 + 0.78 + (i * 0.26 - 0.78) * pinch) for i in range(7)]
            rings.append([(x - 0.06, y, z) for x, y in pts] + [(x + 0.06, y, z) for x, y in reversed(pts)])
        loft(g, rings, col)
    # dress form with a cloak
    turned(g, [(0.75, 0.0), (0.7, 0.2), (0.14, 0.45), (0.12, 2.2)], TIMBER_D[0], 8, 3.0, -2.5)
    turned(g, [(1.15, 0.9), (0.85, 2.6), (0.7, 3.8), (0.82, 4.35), (0.45, 4.7)], shade(NAVY, 1.0), 9, 3.0, -2.5, 0.2)
    turned(g, [(0.5, 4.6), (0.6, 4.78), (0.3, 4.9), (0.2, 5.25)], GOLD, 9, 3.0, -2.5, 0.2)
    ball(g, (3.0, -2.5, 5.42), 0.24, TIMBER[2])
    diamond(g, (3.0, -3.33, 4.2), 0.26, 0.36, 0.14, GOLD)
    # basket of rolled cloth
    turned(g, [(0.55, 0.0), (0.75, 1.0), (0.82, 1.15)], TIMBER[2], 10, -2.9, -3.25)
    for i, (a, b, col) in enumerate(((-0.25, -0.1, WINE), (0.28, -0.15, GOLD), (0.05, 0.28, TRIM[0]))):
        rod(g, (-2.9 + a, -3.25 + b, 0.9), (-2.9 + a * 2.1, -3.25 + b * 2.1, 2.45 + i * 0.12), 0.24, col, 8)


# ---------------------------------------------------------------- 3. potions
def bottle(g, liq, x, y, z, r, h_, kind):
    if kind == 0:
        ball(liq, (x, y, z + r * 0.74), r, CRYSTAL, 0.95, 1)
        nz = z + r * 1.3
    elif kind == 1:
        turned(liq, [(r * 0.75, z), (r * 0.75, z + h_ * 0.62), (r * 0.4, z + h_ * 0.75)], CRYSTAL, 6, x, y)
        nz = z + h_ * 0.7
    else:
        turned(liq, [(r * 1.05, z), (r * 0.3, z + h_ * 0.78)], CRYSTAL, 8, x, y)
        nz = z + h_ * 0.7
    turned(g, [(r * 0.34, nz), (r * 0.32, nz + h_ * 0.24), (r * 0.46, nz + h_ * 0.28)], TRIM[1], 6, x, y)
    turned(g, [(r * 0.28, nz + h_ * 0.27), (r * 0.36, nz + h_ * 0.42)], TIMBER[1], 6, x, y)


def potions():
    g, liq = group("Stall_Potions"), group("Stall_Potions_Glow")
    # faceted counter: a half octagon swelling toward the buyer
    foot = [(-3.7, -1.3), (-2.2, -2.75), (2.2, -2.75), (3.7, -1.3), (3.7, -0.7), (-3.7, -0.7)]
    cx, cy = 0.0, -1.4
    grow = lambda k: [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in foot]
    slab(g, grow(1.04), 0.0, 0.42, STONE_D[0], 0.1)
    slab(g, grow(0.95), 0.34, 3.4, TEAL_D[2], 0.08)
    slab(g, grow(1.0), 0.6, 0.86, GOLD, 0.06)
    slab(g, grow(1.0), 2.95, 3.14, GOLD, 0.05)
    slab(g, grow(1.09), 3.34, 3.75, TRIM[0], 0.12)
    for x, y in grow(0.96)[:4]:
        turned(g, [(0.26, 0.385), (0.18, 0.7), (0.16, 3.05), (0.28, 3.36)], TRIM[1], 8, x, y)
    fy = cy + (-2.75 - cy) * 0.95
    plate(g, [(-1.3, 0.98), (1.3, 0.98), (1.6, 1.9), (1.3, 2.83), (-1.3, 2.83), (-1.6, 1.9)], fy - 0.12, fy + 0.05, NAVY, 0.04)
    star4(g, 0, fy - 0.1, 1.9, 0.82, GOLD, 0.12)
    for i in range(8):
        a = i * PI / 4 + PI / 8
        diamond(g, (math.cos(a) * 0.78, fy - 0.16, 1.9 + math.sin(a) * 0.78), 0.07, 0.11, 0.05, GOLD)
    for s in (-1, 1):
        x = s * 1.92
        for seg in (((0, -0.6), (0, 0.6)), ((0, 0.6), (s * 0.22, 0.25)), ((0, 0.1), (s * 0.22, -0.28)), ((-s * 0.2, -0.35), (0, -0.05))):
            bar(g, (x + seg[0][0], fy - 0.04, 1.9 + seg[0][1]), (x + seg[1][0], fy - 0.04, 1.9 + seg[1][1]), 0.1, 0.12, GOLD, 0.0, (0, 1, 0))
    # slanted side runes
    for s in (-1, 1):
        p0, p1 = V((*grow(0.95)[0 if s < 0 else 3], 0)), V((*grow(0.95)[1 if s < 0 else 2], 0))
        mid = (p0 + p1) / 2
        nrm = V((s * 0.695, -0.72, 0))
        diamond(g, mid + nrm * 0.04 + UP * 1.9, 0.44, 0.7, 0.09, GOLD, nrm)
        diamond(g, mid + nrm * 0.13 + UP * 1.9, 0.2, 0.34, 0.08, NAVY, nrm)
    # slim posts with curled brackets
    for s in (-1, 1):
        for y, x in ((-0.9, 3.75), (2.3, 3.55)):
            turned(g, [(0.42, 0.013), (0.42, 0.5), (0.2, 0.85), (0.17, 7.3), (0.3, 7.6), (0.3, 7.8)], TRIM[0], 8, s * x, y)
            turned(g, [(0.26, 3.95), (0.3, 4.1), (0.2, 4.2)], GOLD, 8, s * x, y)
            turned(g, [(0.22, 6.85), (0.34, 7.05), (0.2, 7.15)], GOLD, 8, s * x, y)
        rope(g, [(s * 3.75, -0.9, 5.7), (s * 3.2, -0.9, 6.3), (s * 2.55, -0.9, 6.5), (s * 2.25, -0.9, 6.85), (s * 2.55, -0.9, 7.1), (s * 2.8, -0.9, 6.88)], 0.1, GOLD, 5)
        rope(g, [(s * 3.72, -0.9, 6.9), (s * 3.2, -0.9, 7.5), (s * 2.4, -0.9, 7.62)], 0.09, GOLD, 5)
        bar(g, (s * 3.75, -1.1, 7.75), (s * 3.55, 2.5, 7.75), 0.2, 0.24, GOLD)
    for y, x in ((-0.9, 3.9), (2.3, 3.7)):
        bar(g, (-x, y, 7.72), (x, y, 7.72), 0.24, 0.28, GOLD, 0.05)
    # ogee dome canopy
    n = 12
    prof = [(1.0, 7.8), (0.93, 8.25), (0.72, 8.75), (0.5, 9.1), (0.33, 9.55), (0.2, 10.05), (0.07, 10.55)]

    def pt(i, k, z):
        a = 2 * PI * i / n + PI / n
        return (math.cos(a) * 4.45 * k, 0.6 + math.sin(a) * 2.85 * k, z)
    for i in range(n):
        col = TEAL[0] if i % 2 == 0 else TEAL_D[0]
        loft(g, [[pt(i, k, z), pt(i + 1, k, z), pt(i + 1, k * 0.9, z - 0.04), pt(i, k * 0.9, z - 0.04)] for k, z in prof], col)
        rope(g, [pt(i, k * 1.012, z + 0.02) for k, z in prof], 0.075, GOLD, 5)
        rod(g, pt(i, 1.02, 7.8 + 0.008 * (i % 2)), pt(i + 1, 1.02, 7.8 + 0.008 * (i % 2)), 0.13, GOLD, 6)
        a, b = V(pt(i, 1.02, 7.75)), V(pt(i + 1, 1.02, 7.75))
        mid = (a + b) / 2
        extrude(g, [(0.0, 0.0), (1.0, 0.0), (0.5, -0.66)], lambda u, v: a.lerp(b, u) + UP * v, lambda u, v: a.lerp(b, u) * 0.975 + V((0, 0.015, 0.194)) + UP * v, col)
        diamond(g, mid + UP * -0.82, 0.11, 0.2, 0.11, GOLD)
    turned(g, [(0.5, 10.45), (0.2, 10.75), (0.4, 11.0), (0.14, 11.25), (0.07, 11.95)], GOLD, 8, 0, 0.6)
    plate(g, [(0.45 * math.cos(RAD(a)), 12.3 + 0.45 * math.sin(RAD(a))) for a in (130, 180, 230, 270, 310, 360, 410)] +
          [(0.28 * math.cos(RAD(a)) + 0.04, 12.36 + 0.28 * math.sin(RAD(a))) for a in (405, 350, 290, 240, 190, 135)], 0.54, 0.66, GOLD)
    # apothecary cabinet
    bx(g, (0, 2.45, 3.5), (6.6, 0.24, 6.6), TIMBER_D[1], 0.05)
    bx(g, (0, 2.05, 0.3), (6.9, 1.1, 0.6), STONE_D[1], 0.1)
    for s in (-1, 1):
        bx(g, (s * 3.3, 2.05, 3.6), (0.3, 1.0, 6.4), TIMBER[0], 0.08)
    for z in (2.2, 3.85, 5.35):
        bx(g, (0, 2.0, z), (6.5, 0.95, 0.18), TIMBER[2], 0.05)
    plate(g, [(-3.55, 6.7), (3.55, 6.7), (2.6, 7.25), (0, 7.55), (-2.6, 7.25)], 1.6, 2.5, TIMBER[0], 0.08)
    star4(g, 0, 1.64, 7.05, 0.42, GOLD)
    for j, z in enumerate((2.29, 3.94, 5.44)):
        for i in range(8):
            x = -2.75 + i * 0.79
            kind = (i + j * 2) % 3
            bottle(g, liq, x, 1.85 + 0.1 * ((i + j) % 2), z - 0.035, (0.32, 0.27, 0.34)[kind], (0.9, 1.05, 0.95)[kind], kind)
    bx(g, (0, 2.02, 1.35), (6.4, 0.5, 0.95), TIMBER_D[0])
    for i in range(6):
        x = -2.6 + i * 1.04
        bx(g, (x, 1.75, 1.35), (0.92, 0.3, 0.7), TIMBER[i % 3], 0.06)
        ball(g, (x, 1.56, 1.35), 0.1, GOLD)
    # counter goods
    for i, (x, y, kind, r) in enumerate(((-2.75, -1.55, 2, 0.36), (-2.1, -2.0, 0, 0.3), (-1.45, -2.25, 1, 0.24), (2.7, -1.6, 0, 0.42), (2.05, -2.15, 1, 0.26))):
        bottle(g, liq, x, y, 3.75, r, r * 3.1, kind)
    bx(g, (0.75, -2.1, 3.87), (1.5, 1.0, 0.26), WINE, 0.07, yaw=0.12)
    bx(g, (0.75, -2.1, 3.89), (1.34, 0.9, 0.19), TRIM[0], yaw=0.12)
    turned(g, [(0.3, 3.74), (0.5, 4.0), (0.62, 4.35), (0.66, 4.45)], STONE_D[1], 10, -0.55, -1.95)
    rod(g, (-0.5, -1.95, 4.25), (-0.05, -2.3, 5.05), 0.1, TRIM[1], 6)
    # hanging crystal lamp
    rod(g, (0, -0.9, 7.75), (0, -0.9, 6.95), 0.045, IRON, 5)
    turned(g, [(0.55, 6.72), (0.5, 6.88), (0.12, 7.08)], GOLD, 8, 0, -0.9)
    turned(g, [(0.1, 5.3), (0.36, 5.5), (0.3, 5.62)], GOLD, 8, 0, -0.9)
    for i in range(4):
        a = i * PI / 2 + PI / 4
        rope(g, [(math.cos(a) * r, -0.9 + math.sin(a) * r, z) for r, z in ((0.48, 6.8), (0.62, 6.15), (0.24, 5.52))], 0.05, GOLD, 4)
    gem(liq, (0, -0.9, 6.02), 0.4, 1.15, CRYSTAL, 6)
    # side plants and a standing cauldron
    turned(g, [(0.45, 0.0), (0.85, 0.35), (0.9, 0.9), (0.62, 1.3), (0.75, 1.45)], IRON, 10, -3.75, -2.55, 0.0, 0.05)
    turned(liq, [(0.6, 1.36), (0.56, 1.52)], CRYSTAL, 10, -3.75, -2.55)
    for a, b, r in ((-0.2, 0.1, 0.18), (0.22, -0.12, 0.13)):
        ball(liq, (-3.75 + a, -2.55 + b, 1.55 + r * 0.6), r, CRYSTAL)
    turned(g, [(0.45, 0.0), (0.66, 0.8), (0.72, 1.0)], TERRA[3], 8, 3.85, -2.45)
    for i in range(7):
        a = i * 2 * PI / 7
        taper(g, [(3.85, -2.45, 0.9), (3.85 + math.cos(a) * 0.45, -2.45 + math.sin(a) * 0.45, 1.75 + 0.2 * (i % 2)), (3.85 + math.cos(a) * 0.85, -2.45 + math.sin(a) * 0.85, 1.6)],
              [0.14, 0.2, 0.03], LAWN[(i % 2) * 3], 4, 0.45)


# ---------------------------------------------------------------- 4. blades
def blades():
    g = group("Stall_Blades")
    for x in (-4.6, 4.6):
        for y in (-2.4, 2.7):
            post(g, x, y, 7.75, 0.72, TIMBER_D[0], True, False)
            for z in (1.0, 6.4):
                bx(g, (x, y, z), (0.82, 0.82, 0.24), IRON, 0.04)
    for y in (-2.4, 2.7):
        bar(g, (-5.15, y, 7.75), (5.15, y, 7.75), 0.5, 0.55, TIMBER[1], 0.1)
    for x in (-4.6, 4.6):
        bar(g, (x, -2.4, 7.45), (x, 2.7, 7.45), 0.4, 0.4, TIMBER[1], 0.08)
        bar(g, (x, -2.4, 6.15), (x - (1 if x > 0 else -1) * 1.5, -2.4, 7.6), 0.3, 0.3, TIMBER_D[1], 0.05)
    # pitched shingle roof, ridge along x
    ridge_z, ridge_y = 10.45, 0.15
    for side in (-1, 1):
        run = 3.2 if side < 0 else 3.6
        ye = ridge_y + side * run
        slope = V((0, ye - ridge_y, 7.7 - ridge_z))
        nrm = V((0, side * (ridge_z - 7.7), run)).normalized()
        for row in range(5):
            t0, t1 = row / 5, (row + 1) / 5 + 0.045
            a = V((0, ridge_y, ridge_z)) + slope * t0
            b = V((0, ridge_y, ridge_z)) + slope * t1
            cnt = 8 if row % 2 else 7
            w = 11.0 / cnt
            for i in range(cnt):
                x = -5.5 + (i + 0.5) * w
                col = ORANGE[(i * 2 + row + (side > 0)) % 5]
                lift0, lift1 = nrm * 0.1, nrm * (0.22 + 0.012 * (i % 2))
                loft(g, [[a + V((x - w / 2 + 0.03, 0, 0)), a + V((x + w / 2 - 0.03, 0, 0)), a + V((x + w / 2 - 0.03, 0, 0)) + lift0, a + V((x - w / 2 + 0.03, 0, 0)) + lift0],
                         [b + V((x - w / 2 + 0.03, 0, 0)), b + V((x + w / 2 - 0.03, 0, 0)), b + V((x + w / 2 - 0.03, 0, 0)) + lift1, b + V((x - w / 2 + 0.03, 0, 0)) + lift1]], col)
        for x in (-5.55, 5.55):
            bar(g, (x, ridge_y, ridge_z + 0.12), (x, ye + side * 0.12, 7.67), 0.3, 0.42, WINE, 0.06, (1, 0, 0))
        bar(g, (-5.5, ye, 7.69), (5.5, ye, 7.69), 0.26, 0.28, TIMBER_D[1], 0.05)
    bar(g, (-5.75, ridge_y, ridge_z + 0.2), (5.75, ridge_y, ridge_z + 0.2), 0.55, 0.42, WINE, 0.12)
    for x in (-5.8, 5.8):
        diamond(g, (x, ridge_y, ridge_z + 0.55), 0.3, 0.75, 0.3, GOLD, (0, 1, 0))
    # gable ends and the crossed-swords sign
    for x in (-4.75, 4.75):
        extrude(g, [(-2.6, 7.85), (2.9, 7.85), (ridge_y, 10.1)], lambda y, z: (x - 0.14, y, z), lambda y, z: (x + 0.14, y, z), TIMBER[0], 0.04)
    bar(g, (-1.6, -2.4, 7.85), (-1.6, -2.4, 6.55), 0.07, 0.07, IRON)
    bar(g, (1.6, -2.4, 7.85), (1.6, -2.4, 6.55), 0.07, 0.07, IRON)
    sy = -3.05
    for x in (-1.5, 1.5):
        rod(g, (x, sy + 0.1, 7.55), (x, sy + 0.1, 7.05), 0.05, IRON, 5)
        bar(g, (x, sy + 0.1, 7.55), (x, -2.4, 7.95), 0.12, 0.12, IRON)
    plate(g, [(-2.0, 7.15), (2.0, 7.15), (2.0, 6.2), (0, 5.7), (-2.0, 6.2)], sy, sy + 0.24, WINE, 0.07)
    bar(g, (-2.15, sy + 0.12, 7.21), (2.15, sy + 0.12, 7.21), 0.34, 0.2, GOLD, 0.05)
    sword(g, (-0.8, sy - 0.035, 6.2), (1.25, sy - 0.035, 6.9), 0.22, guard=GOLD)
    sword(g, (0.8, sy - 0.095, 6.2), (-1.25, sy - 0.095, 6.9), 0.22, guard=GOLD)
    # shield wall
    bx(g, (0, 2.75, 3.4), (8.9, 0.3, 6.2), TIMBER[0], 0.05)
    for z in (0.5, 3.45, 6.4):
        bx(g, (0, 2.55, z), (8.9, 0.14, 0.3), IRON, 0.04)
    for i in range(11):
        bx(g, (-4.0 + i * 0.8, 2.575, 3.4), (0.07, 0.06, 5.9), TIMBER_D[1])
    shield(g, -3.0, 2.642, 5.0, 0.95, WINE, GOLD, 1)
    shield(g, -0.95, 2.642, 4.95, 1.02, ORANGE[1], IRON, 0)
    shield(g, 1.15, 2.642, 5.0, 0.9, NAVY, GOLD, 2)
    shield(g, 3.15, 2.642, 4.95, 0.92, IRON, STEEL, 0)
    shield(g, -2.05, 2.642, 2.2, 0.72, TRIM[1], WINE, 0)
    shield(g, 0.1, 2.642, 2.25, 0.82, WINE, STEEL, 2)
    shield(g, 2.2, 2.642, 2.25, 0.78, ORANGE[0], GOLD, 1)
    # counter with blades laid out, left side
    bx(g, (-1.9, -2.25, 3.57), (4.4, 1.7, 0.36), TIMBER[2], 0.09)
    bx(g, (-1.9, -2.25, 1.75), (3.9, 1.2, 3.4), TIMBER_D[0], 0.1)
    for i in range(4):
        bx(g, (-3.35 + i * 0.97, -2.9, 1.75), (0.86, 0.16, 2.7), TIMBER[i % 3], 0.04)
    for z in (0.55, 2.95):
        bx(g, (-1.9, -3.0, z), (4.1, 0.14, 0.3), IRON, 0.05)
        for x in (-3.6, -2.4, -1.4, -0.2):
            ball(g, (x, -3.09, z), 0.09, STEEL)
    bx(g, (-1.9, -2.25, 3.77), (3.8, 1.35, 0.1), WINE, 0.03)
    for i, (ln, w) in enumerate(((2.6, 0.24), (1.9, 0.2), (3.0, 0.3))):
        y = -2.7 + i * 0.45
        sword(g, (-3.0, y, 3.88), (-3.0 + ln, y, 3.88), w, (0, 0, 1), GOLD if i != 1 else IRON)
    # spear and sword rack, right side
    for x in (1.35, 4.0):
        bx(g, (x, -2.45, 1.9), (0.26, 0.3, 3.8), TIMBER[1], 0.06)
        bx(g, (x, -2.45, 0.17), (0.4, 1.3, 0.34), TIMBER_D[1], 0.08)
    for z, y in ((0.6, -2.45), (3.55, -2.45)):
        bar(g, (1.2, y, z), (4.15, y, z), 0.34, 0.24, TIMBER_D[0], 0.06)
    for i in range(4):
        x = 1.75 + i * 0.6
        if i % 2 == 0:
            sword(g, (x, -2.66, 3.62), (x, -2.66, 0.7), 0.3, guard=GOLD if i == 0 else IRON, grip=WINE)
        else:
            rod(g, (x, -2.66, 0.7), (x, -2.66, 6.1), 0.09, TIMBER[2], 6)
            diamond(g, (x, -2.66, 6.5), 0.24, 0.55, 0.09, STEEL)
            turned(g, [(0.13, 5.9), (0.15, 6.14)], GOLD, 6, x, -2.66)
            plate(g, [(x + 0.05, 5.85), (x + 0.6, 5.7), (x + 0.05, 5.35)], -2.69, -2.63, WINE)
            bar(g, (x, -2.66, 3.55), (x, -2.5, 3.55), 0.2, 0.14, IRON)
    # anvil on a stump
    turned(g, [(0.82, 0.0), (0.66, 0.2), (0.62, 1.25)], TIMBER[1], 9, 3.45, -4.1, 0.1, 0.05)
    turned(g, [(0.5, 1.24), (0.5, 1.3)], TIMBER[2], 9, 3.45, -4.1, 0.1)
    bx(g, (3.45, -4.1, 1.42), (1.0, 0.72, 0.28), IRON, 0.07)
    bx(g, (3.45, -4.1, 1.66), (0.56, 0.46, 0.36), IRON, 0.05)
    bx(g, (3.55, -4.1, 2.02), (1.45, 0.72, 0.42), shade(IRON, 1.35), 0.09)
    taper(g, [(2.88, -4.1, 2.04), (2.45, -4.1, 2.06), (1.95, -4.1, 2.12)], [0.3, 0.19, 0.04], shade(IRON, 1.35), 8)
    rod(g, (3.3, -4.35, 2.3), (4.15, -3.85, 2.3), 0.08, TIMBER[2], 6)
    bx(g, (3.3, -4.35, 2.39), (0.34, 0.66, 0.34), STEEL, 0.07, yaw=RAD(-60))
    # grindstone
    gx, gy = -5.25, -3.35
    for s in (-1, 1):
        for t in (-1, 1):
            bar(g, (gx + t * 0.85, gy + s * 0.46, 0.0 + 0.1), (gx + t * 0.12, gy + s * 0.46, 1.75), 0.24, 0.2, TIMBER[0], 0.04, (0, 1, 0))
        bar(g, (gx - 0.6, gy + s * 0.46, 0.65), (gx + 0.6, gy + s * 0.46, 0.65), 0.14, 0.2, TIMBER_D[0])
    for y0, y1, r, col in ((-0.22, 0.22, 0.98, STONE_D[1]), (-0.26, 0.26, 0.34, STONE_D[2])):
        plate(g, [(gx + math.cos(i * PI / 8) * r, 1.72 + math.sin(i * PI / 8) * r) for i in range(16)], gy + y0, gy + y1, col, 0.06)
    rod(g, (gx, gy - 0.72, 1.72), (gx, gy + 0.6, 1.72), 0.11, IRON, 7)
    rod(g, (gx, gy - 0.68, 1.72), (gx + 0.35, gy - 0.68, 1.3), 0.08, IRON, 5)
    rod(g, (gx + 0.35, gy - 1.0, 1.3), (gx + 0.35, gy - 0.62, 1.3), 0.11, TIMBER[2], 6)
    # quench tub with blades
    barrel(g, (5.35, -2.9, 0.85), 0.7, 1.7)
    for x, y, lx in ((5.2, -2.9, -0.3), (5.55, -2.75, 0.3)):
        sword(g, (x + lx, y, 2.7), (x, y, 1.2), 0.26, guard=IRON)
    # pennant
    rod(g, (-5.5, ridge_y, 10.37), (-5.5, ridge_y, 12.15), 0.08, IRON, 5)
    plate(g, [(-5.45, 12.1), (-3.9, 11.8), (-4.5, 11.55), (-3.9, 11.3), (-5.45, 11.2)], ridge_y - 0.05, ridge_y + 0.05, WINE)


# ---------------------------------------------------------------- 5. well
def well():
    g, glow = group("Market_Well"), group("Market_Well_Glow")
    annulus(g, 2.55, 3.55, 0.0, 0.34, STONE_D[0], 24, 0.0, 0.08)
    for row, (z0, z1) in enumerate(((0.3, 1.02), (1.0, 1.72), (1.7, 2.42))):
        for i in range(12):
            a = 2 * PI * (i + 0.5 * (row % 2)) / 12
            arc(g, 2.32, 3.14 + 0.05 * ((i + row) % 3), a + 0.012, a + 2 * PI / 12 - 0.012, z0, z1, (STONE + STONE_D)[(i * 3 + row) % 8], 0.11, 2)
    annulus(g, 2.39, 2.95, 0.22, 2.38, shade(STONE_D[1], 0.55), 24)
    for i in range(10):
        a = 2 * PI * i / 10
        arc(g, 2.14, 3.45, a + 0.012, a + 2 * PI / 10 - 0.012, 2.38, 2.88, TRIM[i % 2], 0.13, 3)
    slab(g, [(p[0], p[1]) for p in ngon(2.45, 24, 0)], 0.26, 1.9, TEAL_D[2])
    annulus(g, 1.2, 1.3, 1.85, 1.93, TEAL[3], 20)
    for i in range(10):
        a = 2 * PI * (i + 0.5) / 10
        if abs(math.sin(a)) < 0.35:
            continue
        c, s = math.cos(a), math.sin(a)
        turned(g, [(0.34, 2.84), (0.36, 3.0), (0.24, 3.08)], GOLD, 8, c * 2.82, s * 2.82)
        gem(glow, (c * 2.82, s * 2.82, 3.3), 0.22, 0.78, CRYSTAL, 6, a)
        for t in (-1, 1):
            gem(glow, (c * 2.82 - s * 0.3 * t, s * 2.82 + c * 0.3 * t, 3.06), 0.1, 0.4, CRYSTAL, 5, a)
    for k in range(6):
        a = -PI / 2 + (k - 2.5) * 0.42
        diamond(glow, (math.cos(a) * 3.19, math.sin(a) * 3.19, 1.36), 0.14, 0.28, 0.08, CRYSTAL, (math.cos(a), math.sin(a), 0))
    # timber frame
    for s in (-1, 1):
        bx(g, (s * 2.95, 0, 4.9), (0.56, 0.62, 5.4), TIMBER[1], 0.11)
        bx(g, (s * 2.95, 0, 2.95), (0.86, 0.92, 0.42), STONE[1], 0.1)
        bar(g, (s * 2.95, 0, 6.2), (s * 1.9, 0, 7.45), 0.24, 0.3, TIMBER_D[0], 0.05, (0, 1, 0))
        for y in (-1, 1):
            bar(g, (s * 2.95, 0, 6.5), (s * 2.95, y * 1.35, 7.5), 0.3, 0.24, TIMBER_D[0], 0.05, (1, 0, 0))
    bar(g, (-3.5, 0, 7.55), (3.5, 0, 7.55), 0.5, 0.42, TIMBER_D[0], 0.09)
    for x in (-2.95, 2.95):
        bx(g, (x, 0, 8.45), (0.3, 0.34, 1.7), TIMBER[0], 0.06)
    for side in (-1, 1):
        for x in (-2.95, 2.95):
            bar(g, (x, side * 2.1, 7.4), (x, 0, 9.15), 0.3, 0.24, TIMBER[0], 0.05, (1, 0, 0))
        nrm = V((0, side * 1.85, 2.3)).normalized()
        top, low = V((0, 0, 9.3)), V((0, side * 2.45, 7.32))
        for row in range(4):
            a = top.lerp(low, row / 4)
            b = top.lerp(low, (row + 1) / 4 + 0.05)
            cnt = 8 if row % 2 else 7
            w = 7.4 / cnt
            for i in range(cnt):
                x = -3.7 + (i + 0.5) * w
                l, r = V((x - w / 2 + 0.03, 0, 0)), V((x + w / 2 - 0.03, 0, 0))
                loft(g, [[a + l, a + r, a + r + nrm * 0.09, a + l + nrm * 0.09],
                         [b + l, b + r, b + r + nrm * (0.22 + 0.012 * (i % 2)), b + l + nrm * (0.22 + 0.012 * (i % 2))]], TERRA[(i * 2 + row) % 5])
        for x in (-3.75, 3.75):
            bar(g, (x, 0, 9.42), (x, side * 2.55, 7.34), 0.24, 0.34, TIMBER_D[1], 0.05, (1, 0, 0))
    bar(g, (-3.9, 0, 9.46), (3.9, 0, 9.46), 0.46, 0.36, TIMBER_D[1], 0.1)
    for x in (-3.9, 3.9):
        diamond(g, (x, 0, 9.8), 0.26, 0.5, 0.26, GOLD)
    # windlass, rope and bucket
    rod(g, (-3.25, 0, 5.5), (3.25, 0, 5.5), 0.17, TIMBER[2], 8)
    rod(g, (-1.3, 0, 5.5), (1.3, 0, 5.5), 0.34, TIMBER[0], 10, 0.05)
    for i in range(9):
        x = -0.6 + i * 0.15
        rod(g, (x, 0, 5.5), (x + 0.11, 0, 5.5), 0.4 + 0.012 * (i % 2), TRIM[1], 10)
    rod(g, (3.2, 0, 5.5), (3.55, 0, 5.5), 0.12, IRON, 6)
    bar(g, (3.55, 0, 5.56), (3.55, -0.55, 4.8), 0.18, 0.14, IRON, 0.0, (1, 0, 0))
    rod(g, (3.45, -0.55, 4.8), (4.05, -0.55, 4.8), 0.11, TIMBER[2], 6)
    rope(g, [(0.0, -0.38, 5.5), (0.0, -0.4, 4.4)], 0.06, TRIM[1], 5)
    turned(g, [(0.44, 3.25), (0.56, 4.05)], TIMBER[1], 10, 0, -0.4)
    for z in (3.4, 3.88):
        turned(g, [(0.5 if z < 3.6 else 0.58, z), (0.52 if z < 3.6 else 0.6, z + 0.1)], IRON, 10, 0, -0.4)
    rope(g, [(-0.54, -0.4, 3.98), (-0.34, -0.4, 4.36), (0, -0.4, 4.48), (0.34, -0.4, 4.36), (0.54, -0.4, 3.98)], 0.05, IRON, 4)


# ---------------------------------------------------------------- 6. loose clusters
def clusters():
    g = group("Market_Crates_1")
    crate(g, (-0.75, 0.15, 0), 1.9, 1.8, 1.7, 0.1)
    crate(g, (1.25, 0.35, 0), 1.6, 1.6, 1.35, -0.18, TIMBER[0])
    crate(g, (-0.55, 0.3, 1.72), 1.35, 1.3, 1.15, 0.5)
    sack(g, 0.75, -1.05, 0.62, 1.45, TRIM[1], lean=0.15)
    for x, z, col in ((-0.75, 0.85, WINE),):
        diamond(g, V((x, 0.15, z)) + Matrix.Rotation(0.1, 3, 'Z') @ V((0, -0.83, 0)), 0.34, 0.42, 0.09, col, (0.1, -1, 0))

    g = group("Market_Crates_2")
    crate(g, (0.4, 0.35, 0), 2.6, 1.7, 1.1, -0.08, TIMBER[1], False)
    for i in range(14):
        x, y = -0.6 + rnd.random() * 2.0, -0.1 + rnd.random() * 0.9
        rod(g, (x - 0.35, y, 0.3 + rnd.random() * 0.2), (x + 0.35, y + rnd.uniform(-0.3, 0.3), 0.85 + rnd.random() * 0.2), 0.05, shade(GOLD, 1.3), 4)
    heap(g, (0.4, 0.35, 0.18), 2.3, 1.4, 0.34, [TERRA[1], ORANGE[0], GOLD], 2)
    sack(g, -1.55, -0.1, 0.72, 1.7, TRIM[1], WINE, z=0.022, lean=-0.12)
    sack(g, -0.75, -1.0, 0.56, 1.15, shade(TRIM[1], 0.85), z=0.011)
    for y, z, x, r, col in ((-1.05, 0.3, 1.0, 0.3, NAVY), (-1.45, 0.24, 1.15, 0.24, WINE), (-1.18, 0.74, 1.05, 0.22, GOLD)):
        rod(g, (x - 0.9, y - 0.08, z), (x + 0.9, y + 0.06, z), r, col, 9)
        for t in (-0.55, 0.55):
            rod(g, (x + t, y + t * 0.08 - 0.01, z), (x + t + 0.12, y + t * 0.08, z), r + 0.03, TIMBER_D[0], 9)

    g = group("Market_Barrels_1")
    barrel(g, (-0.95, 0.45, 1.3), 0.92, 2.5)
    barrel(g, (0.95, 0.6, 1.02), 0.76, 1.95, wood=TIMBER[2])
    barrel(g, (0.35, -1.0, 0.85), 0.66, 1.9, (1, -0.12, 0), TIMBER[1])
    for x in (-0.25, 0.95):
        for s in (-1, 1):
            extrude(g, [(-1.0 + s * 0.62 - 0.26, 0.0), (-1.0 + s * 0.62 + 0.26, 0.0), (-1.0 + s * 0.44, 0.44)], lambda y, z: (x - 0.14, y - 0.02, z), lambda y, z: (x + 0.14, y - 0.02, z), TIMBER_D[0])
    turned(g, [(0.34, 2.02), (0.45, 2.55)], TIMBER[0], 10, 0.95, 0.6)
    turned(g, [(0.42, 2.25), (0.45, 2.36)], IRON, 10, 0.95, 0.6)
    rope(g, [(0.52, 0.6, 2.5), (0.7, 0.6, 2.85), (0.95, 0.6, 2.95), (1.2, 0.6, 2.85), (1.38, 0.6, 2.5)], 0.045, IRON)
    rod(g, (-0.95, -0.45, 1.0), (-0.95, -0.75, 0.95), 0.09, GOLD, 6)
    rod(g, (-0.95, -0.68, 0.98), (-0.95, -0.68, 1.22), 0.06, GOLD, 5)


PIECES = [["Stall_Produce"], ["Stall_Cloth"], ["Stall_Potions", "Stall_Potions_Glow"], ["Stall_Blades"],
          ["Market_Well", "Market_Well_Glow"], ["Market_Crates_1"], ["Market_Crates_2"], ["Market_Barrels_1"]]
for f in (produce, cloth, potions, blades, well, clusters):
    f()

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit") or bpy.data.collections.new("fae_kit")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
OBJS = {}
for name, g in MADE.items():
    bmesh.ops.dissolve_degenerate(g.bm, dist=0.0005, edges=g.bm.edges[:])
    OBJS[name] = g.build(coll)

import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("kit_check", ART + r"\kit_check.py")
kc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kc)

FAILED, total = [], 0
for o in OBJS.values():
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    total += tris
    co = [v.co for v in o.data.vertices]
    size = [max(c[i] for c in co) - min(c[i] for c in co) for i in range(3)]
    flipped, closed = kc.inside_out(o)
    faces, edges = kc.degenerate(o)
    cop, islands = kc.coplanar(o)
    opened = kc.open_edges(o)["open_edges"]
    print(f"CHECK {o.name} tris={tris} size={size[0]:.2f},{size[1]:.2f},{size[2]:.2f} zmin={min(c.z for c in co):.3f} "
          f"islands={islands} insideout={flipped}/{closed} zero={faces},{edges} coplanar={len(cop)} open={opened}")
    for d in sorted(cop.values(), key=lambda d: -d["area"])[:6]:
        print("   coplanar at", d["at"], round(d["area"], 3))
    if tris >= 8000 or flipped or faces or edges or cop or opened:
        FAILED.append(o.name)
for names in PIECES:
    r = kc.floating([OBJS[n] for n in names])
    print("GROUND", names[0], "floating", r["floating"], "ground_z", r.get("ground_z"), [(t["object"], t["bbox"]) for t in r["floating_top"][:5]])
    if not r["ok"]:
        FAILED.append(names[0] + " floating")
if total >= 45000:
    FAILED.append("kit total")
print("CHECK total tris", total, "FAILED", FAILED)
SOLIDS = None
