import math, random
from mathutils import Vector

# Collider tuple: (cx, cy, cz, sx, sy, sz, rz, ry), piece-local Blender units, rotation = Rz @ Ry.
COLLIDERS = globals().get("COLLIDERS", {})

DOOR_W, DOOR_TOP = 3.0, 4.75
FLOOR0 = 0.3
STAIR_W = 2.8


def house(name, seed, w, d, floors, roofmat):
    p = Piece(name)
    r = random.Random(seed)
    col = COLLIDERS[name] = []

    def solid(size, pos, rz=0.0, ry=0.0):
        col.append(tuple(round(float(v), 4) for v in (*pos, *size, rz, ry)))

    def span(x0, x1, y0, y1, z0, z1, mat=None, bevel=0.0, collide=True):
        size, pos = (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        if mat:
            p.box(mat, size, pos, bevel=bevel)
        if collide:
            solid(size, pos)

    base, h = 5.0, 4.6
    dx = -w / 5
    gl, gr = dx - DOOR_W / 2, dx + DOOR_W / 2
    ix, iy = w / 2 - 0.6, d / 2 - 0.6

    # levels[L] = (floor top z, inner half x, inner half y)
    levels = [(FLOOR0, ix, iy)]
    for f in range(floors):
        fw, fd = w + 1.2 - f * 0.2, d + 1.2 - f * 0.2
        levels.append((base + f * h, fw / 2 - 0.6, fd / 2 - 0.6))

    # stairs: (foot x, top x, y0, y1); even ones run +X along the back, odd ones -X along the front
    stairs = []
    for f in range(floors):
        if f % 2 == 0:
            x0 = -ix + (1.6 if w < 12 else 1.9)
            run = min(7.0, levels[f + 1][1] - 2.9 - x0)
            stairs.append((x0, x0 + run, levels[f][2] - STAIR_W, levels[f][2]))
        else:
            x0 = levels[f][1] - 3.0
            run = min(6.5, x0 + levels[f + 1][1] - 3.2)
            stairs.append((x0, x0 - run, -levels[f][2], -levels[f][2] + STAIR_W))

    # ---------------- ground storey walls ----------------
    for x0, x1 in ((-w / 2 + 0.15, gl), (gr, w / 2 - 0.15)):
        span(x0, x1, -d / 2 + 0.15, -iy, 0, base, "StoneDark", collide=False)
    span(-w / 2 + 0.15, w / 2 - 0.15, iy, d / 2 - 0.15, 0, base, "StoneDark", collide=False)
    for s in (-1, 1):
        a, b = sorted((s * ix, s * (w / 2 - 0.15)))
        span(a, b, -iy, iy, 0, base, "StoneDark", collide=False)
    for s in (-1, 1):
        a, b = sorted((s * ix, s * (w / 2 + 0.35)))
        span(a, b, -iy, iy, 0, base)
    span(-w / 2 - 0.35, gl, -d / 2 - 0.35, -iy, 0, base)
    span(gr, w / 2 + 0.35, -d / 2 - 0.35, -iy, 0, base)
    span(gl, gr, -d / 2 - 0.35, -iy, DOOR_TOP, base)
    span(-w / 2 - 0.35, w / 2 + 0.35, iy, d / 2 + 0.35, 0, base)

    for y in (-d / 2, d / 2):
        for row in range(4):
            x = -w / 2
            while x < w / 2 - 0.1:
                s = min(r.uniform(1.5, 3.0), w / 2 - x)
                pieces = [(x, x + s)]
                if y < 0:
                    pieces = [(x, min(x + s, gl - 0.05)), (max(x, gr + 0.05), x + s)]
                for a, b in pieces:
                    if b - a > 0.45:
                        p.box("Stone", (b - a - 0.08, 0.7, 1.19), ((a + b) / 2, y, 0.62 + row * 1.25), bevel=0.12, jitter=0.04, rng=r)
                x += s
    for x in (-w / 2, w / 2):
        for row in range(4):
            y = -d / 2 + 0.4
            while y < d / 2 - 0.5:
                s = min(r.uniform(1.5, 3.0), d / 2 - 0.4 - y)
                p.box("Stone", (0.7, s - 0.08, 1.19), (x, y + s / 2, 0.62 + row * 1.25), bevel=0.12, jitter=0.04, rng=r)
                y += s

    # ---------------- doorway ----------------
    for x in (gl - 0.2, gr + 0.2):
        p.box("Timber", (0.4, 1.15, DOOR_TOP), (x, -d / 2 + 0.05, DOOR_TOP / 2), bevel=0.08)
    p.box("Timber", (DOOR_W + 1.0, 1.2, 0.3), (dx, -d / 2 + 0.05, DOOR_TOP + 0.15), bevel=0.08)
    p.box("Cobble", (DOOR_W + 0.6, 1.2, 0.3), (dx, -d / 2 - 0.55, 0.0), bevel=0.1)
    # open leaf rests against the inner face, clear of the opening
    leaf_x = gl - 1.2
    span(max(-ix, leaf_x - 1.2), gl - 0.05, -iy, -iy + 0.22, FLOOR0, 4.5, "Plank", collide=False)
    for z in (1.1, 2.6, 3.9):
        p.box("Timber", (gl - 0.1 - max(-ix, leaf_x - 1.2), 0.1, 0.25), ((gl - 0.05 + max(-ix, leaf_x - 1.2)) / 2, -iy + 0.26, z))
    p.lantern((dx + 2.4, -d / 2 - 1.1, 3.6), 0.8)
    window(p, w / 4, -d / 2 - 0.4, 2.8, 0, 1.8, 2.0, True, r)

    def pane(x, y, z, face, ww=1.5, hh=1.9):
        n = Vector((math.sin(face), -math.cos(face), 0))
        t = Vector((math.cos(face), math.sin(face), 0))
        c = Vector((x, y, z))
        p.box("Glow", (ww, 0.08, hh), c + n * 0.05, rz=face)
        for o in (-ww / 2, 0, ww / 2):
            p.box("Timber", (0.2 if o else 0.1, 0.16, hh + 0.2), c + t * o + n * 0.1, rz=face)
        for o in (-hh / 2, hh / 2):
            p.box("Timber", (ww + 0.45, 0.3, 0.2), c + Vector((0, 0, o)) + n * 0.12, rz=face)

    pane(w / 4, -iy, 2.8, math.pi)

    # ---------------- upper storeys ----------------
    z = base
    for f in range(floors):
        fw, fd = w + 1.2 - f * 0.2, d + 1.2 - f * 0.2
        _, ux, uy = levels[f + 1]
        ox, oy = fw / 2 - 0.2, fd / 2 - 0.2
        for s in (-1, 1):
            a, b = sorted((s * ux, s * ox))
            span(a, b, -oy, oy, z, z + h, "Plaster", collide=False)
            span(-ux, ux, min(s * uy, s * oy), max(s * uy, s * oy), z, z + h, "Plaster", collide=False)
            a, b = sorted((s * ux, s * (fw / 2 + 0.15)))
            span(a, b, -uy, uy, z, z + h)
            span(-fw / 2 - 0.15, fw / 2 + 0.15, min(s * uy, s * (fd / 2 + 0.15)), max(s * uy, s * (fd / 2 + 0.15)), z, z + h)
        for k in range(int(fd / 1.6)):
            y = -fd / 2 + 0.6 + k * 1.6
            for s in (-1, 1):
                p.box("Timber", (0.9, 0.45, 0.45), (s * (fw / 2 - 0.2), y, z - 0.15))
        for zz in (z + 0.25, z + h - 0.2):
            for y in (-fd / 2 + 0.1, fd / 2 - 0.1):
                p.box("Timber", (fw + 0.15, 0.5, 0.5), (0, y, zz), bevel=0.06)
            for x in (-fw / 2 + 0.1, fw / 2 - 0.1):
                p.box("Timber", (0.5, fd + 0.15, 0.5), (x, 0, zz), bevel=0.06)
        for x in (-fw / 2 + 0.1, -fw / 6, fw / 6, fw / 2 - 0.1):
            for y in (-fd / 2 + 0.1, fd / 2 - 0.1):
                p.box("Timber", (0.45, 0.45, h), (x, y, z + h / 2))
        for y in (-fd / 2 + 0.1, 0, fd / 2 - 0.1):
            for x in (-fw / 2 + 0.1, fw / 2 - 0.1):
                p.box("Timber", (0.45, 0.45, h), (x, y, z + h / 2))
        for s in (-1, 1):
            p.beam("Timber", (s * (fw / 2 - 0.3), -fd / 2 + 0.05, z + 0.4), (s * (fw / 6 + 0.2), -fd / 2 + 0.05, z + h - 0.4), 0.35)
            window(p, s * fw / 3, -fd / 2 + 0.05, z + 2.4, 0, 1.5, 2.1, f == 0, r)
            window(p, s * (fw / 2 - 0.05), fd / 4, z + 2.4, s * math.pi / 2, 1.5, 2.0, False, r)
            window(p, s * (fw / 2 - 0.05), -fd / 4, z + 2.4, s * math.pi / 2, 1.5, 2.0, False, r)
            pane(s * fw / 3, -uy, z + 2.4, math.pi)
            pane(s * ux, -fd / 4, z + 2.4, -s * math.pi / 2)
        window(p, 0, -fd / 2 + 0.05, z + 2.4, 0, 1.6, 2.3, False, r)
        pane(0, -uy, z + 2.4, math.pi)
        z += h

    # ---------------- floors ----------------
    def boards(x0, x1, y0, y1, top):
        n = max(1, round((y1 - y0) / 1.15))
        bw = (y1 - y0) / n
        for i in range(n):
            cut = x0 + (x1 - x0) * r.uniform(0.3, 0.7)
            for a, b in ((x0, cut), (cut, x1)):
                p.box("Plank", (b - a - 0.04, bw - 0.05, 0.3), ((a + b) / 2, y0 + (i + 0.5) * bw, top - 0.15 + r.uniform(-0.012, 0.012)))

    # backing so nothing shows through the gaps between boards
    p.box("Timber", (ix * 2, iy * 2, 0.06), (0, 0, 0.0))
    boards(-ix, ix, -iy, iy, FLOOR0)
    span(-ix, ix, -iy, iy, 0, FLOOR0)
    span(gl, gr, -d / 2 - 0.35, -iy, 0, FLOOR0, "Plank")
    for L in range(1, len(levels)):
        top, ux, uy = levels[L]
        x0, x1, y0, y1 = stairs[L - 1]
        lo, hi = min(x0, x1), max(x0, x1)
        back = y0 + y1 > 0
        hy0, hy1 = (y0, uy) if back else (-uy, y1)
        for a, b, c, e in ((-ux, ux, -uy, hy0), (-ux, ux, hy1, uy), (-ux, lo, hy0, hy1), (hi, ux, hy0, hy1)):
            if b - a > 0.05 and e - c > 0.05:
                boards(a, b, c, e, top)
                span(a, b, c, e, top - 0.3, top)

        # trim and railing round the open sides of the well
        edge = hy0 if back else hy1
        out = -0.12 if back else 0.12
        p.box("Timber", (hi - lo, 0.22, 0.4), ((lo + hi) / 2, edge + out, top - 0.2))
        low = x0 + (-0.12 if x1 > x0 else 0.12)
        span(lo, hi, edge + out - 0.1, edge + out + 0.1, top + 1.55, top + 1.75, "Timber")
        span(low - 0.1, low + 0.1, hy0, hy1, top + 1.55, top + 1.75, "Timber")
        for i in range(6):
            p.box("Timber", (0.16, 0.16, 1.6), (lo + (hi - lo) * i / 5, edge + out, top + 0.8))
        for i in range(3):
            p.box("Timber", (0.16, 0.16, 1.6), (low, hy0 + (hy1 - hy0 - 0.2) * i / 2 + 0.1, top + 0.8))
        solid((hi - lo, 0.2, 1.6), ((lo + hi) / 2, edge + out, top + 0.8))
        solid((0.2, hy1 - hy0, 1.6), (low, (hy0 + hy1) / 2, top + 0.8))

        for y in (uy * 0.02, -uy * 0.3 if back else uy * 0.3):
            if not hy0 - 0.3 < y < hy1 + 0.3:
                p.box("Timber", (ux * 2, 0.3, 0.25), (0, y, top - 0.42))

    # ---------------- stairs ----------------
    for f, (x0, x1, y0, y1) in enumerate(stairs):
        z0, z1 = levels[f][0], levels[f + 1][0]
        rise, run = z1 - z0, abs(x1 - x0)
        sign = 1 if x1 > x0 else -1
        length = math.hypot(run, rise)
        ang = math.atan2(rise, run)
        ym = (y0 + y1) / 2
        n = math.ceil(rise / 0.48)
        for i in range(n):
            t = (i + 0.5) / n
            p.box("Plank", (run / n + 0.18, y1 - y0 - 0.2, 0.2), (x0 + (x1 - x0) * t, ym, z0 + rise * t - 0.06), bevel=0.04)
        for y in (y0 + 0.08, y1 - 0.08):
            p.beam("Timber", (x0, y, z0 - 0.05), (x1, y, z1 - 0.3), 0.18, 0.55)
        nx, nz = -sign * math.sin(ang), math.cos(ang)
        solid((length, y1 - y0, 0.4), ((x0 + x1) / 2 - nx * 0.2, ym, (z0 + z1) / 2 - nz * 0.2), ry=-sign * ang)

    # ---------------- furniture ----------------
    def table(x, y, top, sx=2.6, sy=1.7):
        p.box("Plank", (sx, sy, 0.22), (x, y, top + 1.45), bevel=0.06)
        for a in (-1, 1):
            for b in (-1, 1):
                p.box("Timber", (0.22, 0.22, 1.35), (x + a * (sx / 2 - 0.25), y + b * (sy / 2 - 0.25), top + 0.68))
        solid((sx, sy, 1.55), (x, y, top + 0.78))
        for a, b in ((-0.5, 0.1), (0.55, -0.2)):
            p.tube("Stone", [(x + a, y + b, top + 1.55), (x + a, y + b, top + 1.95)], [0.16, 0.2], 8)
        p.tube("Plank", [(x, y + 0.25, top + 1.55), (x, y + 0.25, top + 1.68)], [0.42, 0.45], 9)
        p.box("Glow", (0.12, 0.12, 0.2), (x + 0.15, y - 0.35, top + 2.0))
        p.box("Sail", (0.14, 0.14, 0.36), (x + 0.15, y - 0.35, top + 1.74))

    def chair(x, y, top, face):
        """face: direction the sitter looks, 0 = +Y"""
        ca, sa = math.cos(face), math.sin(face)
        def at(lx, ly, lz):
            return (x + lx * ca - ly * sa, y + lx * sa + ly * ca, top + lz)
        p.box("Plank", (0.95, 0.95, 0.18), at(0, 0, 0.9), rz=face, bevel=0.04)
        for a in (-0.36, 0.36):
            p.box("Timber", (0.16, 0.16, 0.85), at(a, 0.36, 0.43), rz=face)
            p.box("Timber", (0.16, 0.16, 2.0), at(a, -0.38, 1.0), rz=face)
        for zz in (1.55, 1.95):
            p.box("Plank", (0.9, 0.12, 0.22), at(0, -0.4, zz), rz=face)
        solid((0.95, 0.95, 0.99), at(0, 0, 0.5), rz=face)

    def rug(x, y, top, sx, sy):
        p.box("SlateRed", (sx, sy, 0.05), (x, y, top + 0.03))
        p.box("Sail", (sx - 0.45, sy - 0.45, 0.05), (x, y, top + 0.05))
        p.box("RockFar", (sx - 1.3, sy - 1.3, 0.05), (x, y, top + 0.065))
        k = min(sx, sy) * 0.3
        p.box("Sail", (k, k, 0.05), (x, y, top + 0.08), rz=math.pi / 4)

    def hearth(side, y, top, ceil):
        xw = side * (levels_x[0] - 0.0)
        def bx(mat, depth, width, height, off, yy, zz, bevel=0.0):
            p.box(mat, (depth, width, height), (xw - side * off, y + yy, top + zz), bevel=bevel)
        for yy in (-1.15, 1.15):
            for i in range(3):
                bx("Stone", 1.0, 0.6, 0.66, 0.5, yy, 0.34 + i * 0.68, 0.1)
        bx("StoneDark", 0.3, 1.8, 2.0, 0.15, 0, 1.0)
        bx("Cobble", 1.5, 3.1, 0.12, 0.75, 0, 0.06)
        bx("Timber", 1.25, 3.2, 0.32, 0.55, 0, 2.2, 0.07)
        bx("StoneDark", 0.8, 2.0, ceil - 2.36, 0.4, 0, (ceil + 2.36) / 2, 0.1)
        for yy, a in ((-0.3, 0.25), (0.3, -0.3)):
            p.beam("Bark", (xw - side * 0.85, y + yy - a, top + 0.3), (xw - side * 0.35, y + yy + a, top + 0.45), 0.28)
        for yy, s in ((-0.42, 0.65), (0.0, 1.05), (0.45, 0.55)):
            p.box("Glow", (0.3, 0.32, s), (xw - side * 0.55, y + yy, top + 0.35 + s / 2), ry=0.0, rz=0.5)
        for yy, mat in ((-1.1, "Stone"), (0.9, "Plank")):
            p.tube(mat, [(xw - side * 0.6, y + yy, top + 2.36), (xw - side * 0.6, y + yy, top + 2.85)], [0.2, 0.15], 8)
        if ceil > 4.0:
            swords(xw - side * 0.8, y, top + 3.3, -side * math.pi / 2)
        solid((1.15, 3.0, 2.4), (xw - side * 0.58, y, top + 1.2))

    def shelf(side, y, top, width=2.4):
        xw = side * levels_x[0]
        x = xw - side * 0.35
        for yy in (-width / 2, width / 2):
            p.box("Timber", (0.7, 0.16, 3.3), (x, y + yy, top + 1.65))
        for i, zz in enumerate((0.25, 1.25, 2.25, 3.25)):
            p.box("Plank", (0.68, width, 0.12), (x, y, top + zz))
            if i == 3:
                break
            yy = -width / 2 + 0.3
            while yy < width / 2 - 0.3:
                hh = r.uniform(0.45, 0.82)
                mat = r.choice(["SlateRed", "Slate", "Sail", "Timber", "Stone"])
                if r.random() < 0.2:
                    p.tube("Stone", [(x, y + yy + 0.1, top + zz + 0.06), (x, y + yy + 0.1, top + zz + 0.55)], [0.2, 0.13], 7)
                    yy += 0.5
                else:
                    p.box(mat, (0.45, 0.2, hh), (x, y + yy, top + zz + 0.06 + hh / 2))
                    yy += 0.25
        solid((0.72, width + 0.16, 3.3), (x, y, top + 1.65))

    def bed(x, y, top, axis, head, cover="RockFar"):
        """axis: 0 lies along X, 1 along Y; head: sign of the headboard end"""
        def bx(mat, ln, wd, ht, u, v, zz, bevel=0.0):
            size, pos = ((ln, wd, ht), (x + u * head, y + v, top + zz)) if axis == 0 else ((wd, ln, ht), (x + v, y + u * head, top + zz))
            p.box(mat, size, pos, bevel=bevel)
        bx("Plank", 3.8, 2.2, 0.35, 0, 0, 0.5, 0.05)
        for u in (-1.8, 1.8):
            for v in (-1.0, 1.0):
                bx("Timber", 0.28, 0.28, 2.0 if u > 0 else 1.25, u, v, 1.0 if u > 0 else 0.62)
        bx("Plank", 0.18, 1.9, 0.9, 1.82, 0, 1.3, 0.04)
        bx("Sail", 3.5, 1.95, 0.35, 0, 0, 0.85, 0.1)
        bx(cover, 2.45, 2.12, 0.22, -0.6, 0, 1.08, 0.08)
        bx("Sail", 0.75, 1.5, 0.3, 1.25, 0, 1.15, 0.12)
        size = (3.9, 2.3, 1.1) if axis == 0 else (2.3, 3.9, 1.1)
        solid(size, (x, y, top + 0.55))

    def keg(x, y, top, s=0.75):
        p.tube("Plank", [(x, y, top), (x, y, top + 0.55 * s), (x, y, top + 1.5 * s), (x, y, top + 2.45 * s), (x, y, top + 3 * s)],
               [0.95 * s, 1.14 * s, 1.22 * s, 1.14 * s, 0.95 * s], 10)
        for zz in (0.5, 2.3):
            p.tube("Timber", [(x, y, top + zz * s), (x, y, top + (zz + 0.22) * s)], [1.19 * s, 1.19 * s], 10)
        solid((2.1 * s, 2.1 * s, 3 * s), (x, y, top + 1.5 * s))

    def chest(x, y, top, rz=0.0):
        p.box("Plank", (1.7, 1.0, 0.85), (x, y, top + 0.43), rz=rz, bevel=0.06)
        p.box("Timber", (1.78, 1.08, 0.2), (x, y, top + 0.92), rz=rz, bevel=0.08)
        for a in (-0.55, 0.55):
            p.box("Timber", (0.18, 1.1, 1.0), (x + a * math.cos(rz), y + a * math.sin(rz), top + 0.5), rz=rz)
        solid((1.7, 1.0, 1.0), (x, y, top + 0.5), rz=rz)

    def crate(x, y, top, s=1.3, rz=0.15):
        p.box("Plank", (s, s, s), (x, y, top + s / 2), rz=rz, bevel=0.05)
        for zz in (0.08, s - 0.08):
            p.box("Timber", (s + 0.08, s + 0.08, 0.16), (x, y, top + zz), rz=rz)
        solid((s, s, s), (x, y, top + s / 2), rz=rz)

    def swords(x, y, z, face):
        """crossed swords over a shield on a wall; face as in window()"""
        n = Vector((math.sin(face), -math.cos(face), 0))
        t = Vector((math.cos(face), math.sin(face), 0))
        c = Vector((x, y, z))
        up = Vector((0, 0, 1))
        for k, s in enumerate((-1, 1)):
            off = n * (0.1 + 0.07 * k)
            d = (t * s * 0.6 + up * 0.8).normalized()
            side = d.cross(n).normalized()
            p.beam("RockFar", c - d * 0.3 + off, c + d * 1.15 + off, 0.07, 0.22)
            p.beam("Timber", c - d * 0.3 - side * 0.3 + off, c - d * 0.3 + side * 0.3 + off, 0.12)
            p.beam("Timber", c - d * 0.75 + off, c - d * 0.3 + off, 0.13)
        p.tube("SlateRed", [c + n * 0.02, c + n * 0.1], [0.45, 0.42], 8)

    def banner(x, y, z, face):
        n = Vector((math.sin(face), -math.cos(face), 0))
        t = Vector((math.cos(face), math.sin(face), 0))
        c = Vector((x, y, z))
        p.box("Timber", (1.35, 0.14, 0.14), c + n * 0.14 + Vector((0, 0, 1.05)), rz=face)
        p.box("SlateRed", (1.1, 0.07, 1.9), c + n * 0.08, rz=face)
        p.box("Sail", (0.45, 0.07, 0.45), c + n * 0.13 + Vector((0, 0, 0.2)), rz=face, ry=math.pi / 4)
        for o in (-0.28, 0.28):
            p.box("SlateRed", (0.42, 0.07, 0.42), c + t * o + n * 0.08 + Vector((0, 0, -0.95)), rz=face, ry=math.pi / 4)

    def sideboard(x, y, top, rz=0.0):
        ca, sa = math.cos(rz), math.sin(rz)
        def at(lx, ly, lz):
            return (x + lx * ca - ly * sa, y + lx * sa + ly * ca, top + lz)
        p.box("Timber", (2.4, 0.9, 1.3), at(0, 0, 0.65), rz=rz, bevel=0.06)
        p.box("Plank", (2.6, 1.05, 0.18), at(0, 0, 1.39), rz=rz, bevel=0.05)
        for lx in (-0.58, 0.58):
            p.box("Plank", (0.95, 0.06, 0.95), at(lx, -0.47, 0.68), rz=rz)
        for lx, rr, hh, mat in ((-0.85, 0.24, 0.6, "SlateRed"), (-0.2, 0.33, 0.35, "Plank"), (0.45, 0.17, 0.75, "Stone"), (0.95, 0.2, 0.3, "Slate")):
            p.tube(mat, [at(lx, 0, 1.48), at(lx, 0, 1.48 + hh * 0.7), at(lx, 0, 1.48 + hh)], [rr * 0.8, rr, rr * 0.55], 8)
        solid((2.6, 1.05, 1.48), at(0, 0, 0.74), rz=rz)

    def lamp(x, y, ceil):
        p.box("Timber", (0.1, 0.1, 0.5), (x, y, ceil - 0.25))
        p.lantern((x, y, ceil - 0.9), 0.6)

    levels_x = [0.0]
    for L, (top, ux, uy) in enumerate(levels):
        levels_x[0] = ux
        ceil = levels[L + 1][0] - 0.3 if L < floors else top + h
        clear = ceil - top
        if L == 0:
            hy = max(-uy + 2.2, min(-0.4, uy - STAIR_W - 1.7))
            hearth(1, hy, top, clear)
            tx, ty = (1.0, -1.4) if w > 12 else (0.6, -1.3 if d < 10 else -1.2)
            table(tx, ty, top, 3.2 if w > 12 else 2.3, 1.7)
            rug(tx, ty, top, 4.4 if w > 12 else 3.4, 3.8 if d > 10 else 3.4)
            for a in ((-0.75, 0.75) if w > 12 else (0.0,)):
                chair(tx + a, ty - 1.35, top, 0.0)
                chair(tx + a, ty + 1.35, top, math.pi)
            shelf(-1, -0.4 if d < 10 else -0.8, top, 2.0 if d < 10 else 2.8)
            fx0, fx1 = stairs[0][0], stairs[0][1]
            keg(fx1 - 0.9, uy - 0.85, top, 0.72)
            if fx1 + 1.0 < ux - 1.6:
                keg(ux - 0.85, uy - 0.85, top, 0.72)
                crate(ux - 0.75, uy - 2.3, top, 1.15)
            else:
                crate(fx1 + 0.75, uy - 0.75, top, 1.2)
            banner(-ux, -uy + 2.6 if d > 11 else 1.0, top + 2.4, math.pi / 2)
            if w >= 12:
                sideboard(ux - 0.6, -uy + 1.55, top, -math.pi / 2)
            else:
                chest(ux - 0.6, -uy + 0.95, top, math.pi / 2)
            lamp(tx, ty, ceil)
        elif L < floors:
            hearth(1, 0.0, top, clear)
            table(-1.0, -0.2, top, 2.8, 1.6)
            chair(-1.0, -1.45, top, 0.0)
            chair(-1.0, 1.05, top, math.pi)
            chair(2.9, -0.2, top, -math.pi / 2 - 0.35)
            rug(0.0, -0.2, top, 7.0, 4.2)
            shelf(-1, -1.0, top, 2.2)
            shelf(-1, 1.5, top, 2.2)
            keg(-ux + 0.9, -uy + 0.9, top, 0.7)
            banner(2.5, uy, top + 2.3, 0.0)
            banner(-4.5, uy, top + 2.3, 0.0)
            lamp(-1.0, -0.2, ceil)
        elif floors % 2 == 0:
            bed(0.6, uy - 2.0, top, 1, 1)
            bed(4.4, uy - 2.0, top, 1, 1, "Moss")
            chest(2.5, uy - 0.6, top)
            chest(-2.6, uy - 0.6, top)
            shelf(-1, 2.2, top, 2.8)
            table(ux - 0.9, -0.6, top, 1.5, 2.2)
            chair(ux - 2.3, -0.6, top, -math.pi / 2)
            rug(0.0, 0.0, top, 5.5, 3.2)
            swords(-1.0, uy, top + 2.7, 0.0)
            banner(ux, 2.6, top + 2.3, -math.pi / 2)
            lamp(-1.0, 0.0, ceil)
        else:
            bed(-ux + 1.95, -uy + 1.2, top, 0, -1)
            chest(-ux + 4.7, -uy + 0.6, top)
            shelf(1, -uy + 1.9, top, 2.4)
            if w >= 12:
                bed(-ux + 1.95, -uy + 4.3, top, 0, -1, "Moss")
                sideboard(ux - 0.6, 1.4, top, -math.pi / 2)
                swords(ux, -1.0 - 0.3, top + 3.0, -math.pi / 2)
                table(1.8, -1.6, top, 2.0, 1.6)
                chair(1.8, -2.8, top, 0.0)
                chair(1.8, -0.35, top, math.pi)
                rug(0.8, -1.4, top, 4.2, 4.6)
                lamp(1.8, -1.6, ceil)
            else:
                table(1.9, -uy + 0.9, top, 1.5, 1.2)
                chair(1.9, -uy + 2.2, top, math.pi)
                rug(0.0, -1.0, top, 4.6, 3.0)
                banner(-ux, -uy + 1.3, top + 2.4, math.pi / 2)
                lamp(0.6, -1.2, ceil)
            chest(-ux + 0.6, uy - 1.2, top, math.pi / 2)

    # ---------------- roof ----------------
    fw, fd = w + 1.2 - (floors - 1) * 0.2, d + 1.2 - (floors - 1) * 0.2
    rise = fw * 0.62
    for y in (-fd / 2 + 0.25, fd / 2 - 0.25):
        v = [(-fw / 2, y - 0.2, z), (fw / 2, y - 0.2, z), (0, y - 0.2, z + rise), (-fw / 2, y + 0.2, z), (fw / 2, y + 0.2, z), (0, y + 0.2, z + rise)]
        p.add("Plaster", v, [[0, 1, 2], [3, 5, 4], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]])
        solid((fw * 0.72, 0.4, rise * 0.4), (0, y, z + rise * 0.2))
        solid((fw * 0.36, 0.4, rise * 0.4), (0, y, z + rise * 0.6))
    for y in (-fd / 4, fd / 4):
        p.box("Timber", (fw - 1.2, 0.35, 0.35), (0, y, z + 0.1))
    p.box("Timber", (0.4, 0.4, rise - 0.3), (0, -fd / 2, z + rise / 2))
    p.box("Timber", (fw * 0.55, 0.4, 0.4), (0, -fd / 2, z + rise * 0.45))
    window(p, 0, -fd / 2, z + rise * 0.23, 0, 1.5, 1.7, False, r)
    roof(p, r, roofmat, fw, fd, z, rise)
    half = fw / 2 + 1.0
    slope = math.atan2(rise, half)
    for s in (-1, 1):
        solid((math.hypot(half, rise), fd + 1.8, 0.3), (s * half / 2, 0, z + rise / 2 + 0.15), ry=s * slope)
        # lining under the slates, otherwise sky shows through from the attic
        xm = s * (half - 0.1) / 2
        p.box("Plank", ((half - 0.1) / math.cos(slope), fd - 0.1, 0.08), (xm, 0, z + rise * (1 - abs(xm) / half) - 0.26), ry=s * slope)
    cx, cz = fw / 4, z + rise * 0.75
    for i in range(5):
        p.box("StoneDark", (1.9, 1.9, 1.0), (cx, fd / 5, cz + i * 0.98), bevel=0.15, jitter=0.07, rng=r)
    p.box("Stone", (2.4, 2.4, 0.5), (cx, fd / 5, cz + 5), bevel=0.12)
    solid((2.0, 2.0, 5.6), (cx, fd / 5, cz + 2.4))
    p.smoke.append((cx, fd / 5, cz + 5.8))
    return p
