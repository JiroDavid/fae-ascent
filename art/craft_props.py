import itertools
JIT = itertools.cycle((0, 3, 6, 1, 4, 7, 2, 5))
"""Furniture and props for craft.py. Every helper places itself at local (x, y) on floor z, turned by yaw; its front is
local -Y. Seats, counters and stations are their own named meshes (A.piece)."""


def F_(x, y, z=FL, yaw=0.0):
    return M @ frame(x, y, z, yaw)


def legs(g, f, w, d, h, t=0.45, inset=0.35, colour=None):
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(g, f, (sx * (w / 2 - inset), sy * (d / 2 - inset), h / 2), (t, t, h), colour or OAK)


def stool(x, y, z=FL, yaw=0.0, round_=True):
    g = A.piece("Seat")
    f = F_(x, y, z, yaw)
    if round_:
        A.tube(g, f, 0, 0, 1.92, 2.2, 0.95, 0.9, LIGHTWOOD, 10)
        for k in range(3):
            t = 2 * PI * k / 3 + 0.3
            A.beam(f, (math.cos(t) * 0.95, math.sin(t) * 0.95, 0.02), (math.cos(t) * 0.5, math.sin(t) * 0.5, 1.9), 0.3, 0.3, OAK, (0, 0, 1), g)
        A.tube(g, f, 0, 0, 0.75, 0.95, 0.68, 0.68, OAK2, 8)
    else:
        A.box(g, f, (0, 0, 2.05), (1.8, 1.8, 0.3), LIGHTWOOD)
        legs(g, f, 1.8, 1.8, 1.9, 0.3, 0.3)
    return g


def bench_seat(x, y, length, z=FL, yaw=0.0, back=False, stone=False):
    g = A.piece("Seat")
    f = F_(x, y, z, yaw)
    if stone:
        A.box(g, f, (0, 0, 2.0), (length, 1.9, 0.4), TRIM[0], 0.08)
        for s in (-1, 1):
            A.box(g, f, (s * (length / 2 - 0.8), 0, 0.9), (1.0, 1.5, 1.8), LIME[1], 0.08)
        return g
    A.box(g, f, (0, 0, 2.03), (length, 1.6, 0.34), LIGHTWOOD)
    for s in (-1, 1):
        A.box(g, f, (s * (length / 2 - 0.6), 0, 0.93), (0.45, 1.3, 1.86), OAK)
    A.box(g, f, (0, 0.0, 0.7), (length - 1.6, 0.35, 0.35), OAK2)
    if back:
        A.box(g, f, (0, 0.8, 3.6), (length, 0.3, 1.0), LIGHTWOOD)
        for s in (-1, 1):
            A.box(g, f, (s * (length / 2 - 0.6), 0.75, 3.0), (0.4, 0.35, 2.2), OAK)
    return g


def counter(x, y, length, depth=2.6, z=FL, yaw=0.0, top=4.0, colour=None, wares=()):
    """A shop counter: panelled front towards local -Y, a work shelf on the back."""
    g = A.piece("Counter")
    f = F_(x, y, z, yaw)
    A.box(g, f, (0, 0, (top - 0.4) / 2), (length, depth, top - 0.4), colour or OAK2)
    A.box(g, f, (0, -0.1, top - 0.2), (length + 0.6, depth + 0.6, 0.4), LIGHTWOOD)
    A.box(g, f, (0, -depth / 2 - 0.12, 0.3), (length + 0.3, 0.3, 0.6), OAK)
    n = max(2, round(length / 2.6))
    for k in range(n):
        px = -length / 2 + (k + 0.5) * length / n
        A.box(g, f, (px, -depth / 2 - 0.08, (top - 0.4) / 2 + 0.2), (length / n - 0.6, 0.16, top - 1.8), OAK)
    A.box(A.props, f, (0, -depth / 2 - 0.32, top - 0.55), (length + 0.2, 0.12, 0.25), GOLD)
    A.box(g, f, (0, depth / 2 - 0.3, top * 0.45), (length - 0.8, 0.5, 0.3), OAK)
    return g, f


def anvil(f, g):
    """Stump and anvil, face top about 3.9 over f."""
    A.tube(g, f, 0, 0, 0.0, 2.1, 1.25, 1.1, LIGHTWOOD, 10)
    A.tube(A.props, f, 0, 0, 0.6, 0.85, 1.24, 1.24, IRON, 10)
    A.box(g, f, (0, 0, 2.35), (2.3, 1.5, 0.5), IRON)
    A.box(g, f, (0, 0, 2.95), (1.2, 0.8, 0.8), IRON)
    A.box(g, f, (0, 0, 3.6), (3.0, 1.3, 0.55), STEEL[1])
    A.box(g, f, (-1.75, 0, 3.62), (0.6, 0.95, 0.5), STEEL[0])
    verts = [(1.5, -0.6, 3.33), (1.5, 0.6, 3.33), (1.5, 0.6, 3.87), (1.5, -0.6, 3.87),
             (3.1, -0.1, 3.75), (3.1, 0.1, 3.75), (3.1, 0.1, 3.85), (3.1, -0.1, 3.85)]
    A.add(g, f, verts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], STEEL[1])
    A.box(A.props, f, (0.3, 0.2, 4.02), (1.4, 0.3, 0.3), OAK2)
    A.box(A.props, f, (-0.5, 0.2, 4.07), (0.5, 0.6, 0.5), IRON)


def sword(m, x, y, z, length=4.2, colour=None, ax="z", roll=0.0):
    """A sword standing point down along local z from z (pommel) downwards, flat towards local -Y."""
    p = A.props
    j = next(JIT)
    y -= j * 0.045
    z += j * 0.05
    A.box(p, m, (x, y, z - 0.25), (0.38, 0.38, 0.35), GOLD)
    A.box(p, m, (x, y, z - 0.95), (0.25, 0.2, 1.1), colour or LEATHER[0])
    A.box(p, m, (x, y, z - 1.6), (1.1, 0.3, 0.25), GOLD if roll > 0 else IRON)
    A.box(p, m, (x, y, z - 1.75 - length / 2), (0.45, 0.1, length - 0.3), BLADE)
    A.add(p, m, [(x - 0.225, y - 0.05, z - 1.6 - length), (x + 0.225, y - 0.05, z - 1.6 - length), (x, y - 0.05, z - 2.0 - length),
                 (x - 0.225, y + 0.05, z - 1.6 - length), (x + 0.225, y + 0.05, z - 1.6 - length), (x, y + 0.05, z - 2.0 - length)],
          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], BLADE)


def axe(m, x, y, z, length=4.6, double=False):
    p = A.props
    y -= next(JIT) * 0.045
    A.box(p, m, (x, y, z - length / 2), (0.3, 0.3, length), LIGHTWOOD)
    for s in ((-1, 1) if double else (1,)):
        A.add(p, m, [(x + s * 0.15, y - 0.08, z - 0.3), (x + s * 1.5, y - 0.08, z + 0.2), (x + s * 1.5, y - 0.08, z - 1.9), (x + s * 0.15, y - 0.08, z - 1.2),
                     (x + s * 0.15, y + 0.08, z - 0.3), (x + s * 1.5, y + 0.08, z + 0.2), (x + s * 1.5, y + 0.08, z - 1.9), (x + s * 0.15, y + 0.08, z - 1.2)],
              [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], STEEL[1])


def spear(m, x, y, z0, length=9.0):
    p = A.props
    A.box(p, m, (x, y, z0 + length / 2), (0.25, 0.25, length), LIGHTWOOD)
    A.add(p, m, [(x - 0.3, y, z0 + length), (x + 0.3, y, z0 + length), (x, y, z0 + length + 1.6), (x, y - 0.12, z0 + length + 0.4), (x, y + 0.12, z0 + length + 0.4)],
          [(0, 3, 1), (1, 3, 2), (0, 2, 3), (1, 4, 0), (2, 4, 1), (0, 4, 2)], STEEL[0])
    A.box(p, m, (x, y, z0 + length - 0.1), (0.45, 0.45, 0.35), GOLD)


def shield(m, x, y, z, size=2.6, colour=NAVY, kind="heater", y_dir=-1):
    """A shield hung flat on a wall (wall face behind it at local y, the shield in front towards y_dir)."""
    p = A.props
    s = size
    y += next(JIT) * 0.04 * y_dir
    if kind == "round":
        outline = circle(x, z, s * 0.55, 14)
    else:
        outline = [(x - s / 2, z + s * 0.45), (x + s / 2, z + s * 0.45), (x + s / 2, z - s * 0.05), (x + s * 0.3, z - s * 0.45), (x, z - s * 0.7),
                   (x - s * 0.3, z - s * 0.45), (x - s / 2, z - s * 0.05)]
    a, b = (y + y_dir * 0.05, y + y_dir * 0.35)
    extrude(p, m, outline, "y", min(a, b), max(a, b), colour)
    yy = y + y_dir * 0.42
    if kind == "round":
        A.box(p, m, (x, yy, z), (0.8, 0.2, 0.8), GOLD)
        A.box(p, m, (x, yy + y_dir * 0.02, z), (s * 1.0, 0.12, 0.22), IRON)
    else:
        A.box(p, m, (x, yy, z + 0.1), (0.3, 0.12, s * 0.95), GOLD)
        A.box(p, m, (x, yy + y_dir * 0.09, z + s * 0.12), (s * 0.85, 0.12, 0.3), GOLD)


def weapon_wall(f, x0, x1, z0=5.0, z1=11.5, seed_kinds="sasx"):
    """Iron-banded racks on a wall (f: wall face, local -Y into the room): swords, axes, spears, shields above."""
    b = A.R["Body_Interior"]
    L = x1 - x0
    cx = (x0 + x1) / 2
    A.box(b, f, (cx, -0.15, (z0 + z1) / 2), (L, 0.3, z1 - z0), OAK2)
    for z in (z0 + 0.4, z1 - 0.4, (z0 + z1) / 2):
        A.box(A.props, f, (cx, -0.38, z), (L - 0.4, 0.18, 0.35), IRON)
    A.box(b, f, (cx, -0.75, z0 - 0.4), (L + 0.6, 1.5, 0.4), OAK)
    n = max(2, int(L / 1.6))
    for k in range(n):
        x = x0 + (k + 0.5) * L / n
        kind = seed_kinds[k % len(seed_kinds)]
        if kind == "s":
            sword(f, x, -0.6, z1 - 0.9, rng.uniform(3.2, 4.0), rng.choice(LEATHER + [NAVY]))
        elif kind == "a":
            axe(f, x, -0.6, z1 - 1.0, z1 - z0 - 1.5, rng.random() < 0.4)
        elif kind == "x":
            spear(f, x, -0.6, z0 + 0.4, z1 - z0 - 1.6)
        else:
            sword(f, x, -0.6, z1 - 0.9, 3.0, GOLD, roll=1.0)
    for k in range(max(1, int(L / 3.4))):
        x = x0 + 1.7 + k * 3.4
        if x > x1 - 1.0:
            break
        shield(f, x, -0.3, z1 + 1.9, 2.6, rng.choice(CLOTHS), "round" if k % 2 else "heater")


def tool_wall(f, x0, x1, z0=5.0, z1=10.0):
    """A pegboard with saws, hammers, chisels, squares and coils of rope (f: wall face, -Y into the room)."""
    b = A.R["Body_Interior"]
    L = x1 - x0
    cx = (x0 + x1) / 2
    A.box(b, f, (cx, -0.15, (z0 + z1) / 2), (L, 0.3, z1 - z0), LIGHTWOOD)
    A.box(b, f, (cx, -0.3, z1 + 0.15), (L + 0.4, 0.6, 0.3), OAK)
    A.box(b, f, (cx, -0.3, z0 - 0.15), (L + 0.4, 0.6, 0.3), OAK)
    x = x0 + 0.8
    k = 0
    p = A.props
    while x < x1 - 0.8:
        kind = k % 5
        if kind == 0:  # hammer
            A.box(p, f, (x, -0.45, z1 - 2.3), (0.25, 0.25, 2.6), LIGHTWOOD)
            A.box(p, f, (x, -0.45, z1 - 1.0), (1.2, 0.4, 0.5), IRON)
            x += 1.6
        elif kind == 1:  # saw
            A.add(p, f, [(x - 0.2, -0.38, z1 - 0.8), (x + 0.4, -0.38, z1 - 0.8), (x + 0.4, -0.38, z0 + 0.8), (x - 0.2, -0.38, z0 + 1.6),
                         (x - 0.2, -0.46, z1 - 0.8), (x + 0.4, -0.46, z1 - 0.8), (x + 0.4, -0.46, z0 + 0.8), (x - 0.2, -0.46, z0 + 1.6)],
                  [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], STEEL[1])
            A.box(p, f, (x + 0.1, -0.5, z1 - 0.5), (1.0, 0.3, 0.9), LIGHTWOOD)
            x += 1.6
        elif kind == 2:  # chisels
            for j in range(3):
                A.box(p, f, (x + j * 0.45, -0.42, z1 - 1.6), (0.22, 0.2, 1.1), LEATHER[j % 3])
                A.box(p, f, (x + j * 0.45, -0.42, z1 - 2.6), (0.18, 0.12, 0.9), STEEL[0])
            x += 1.8
        elif kind == 3:  # square and rope
            A.box(p, f, (x, -0.42, z0 + 2.0), (0.25, 0.15, 2.2), STEEL[2])
            A.box(p, f, (x + 0.65, -0.42, z0 + 1.0), (1.5, 0.15, 0.25), STEEL[2])
            A.tube(p, f @ frame(x + 0.6, -0.5, z1 - 1.3) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.2, 0.2, 0.75, 0.75, hexc("C9B07A"), 10)
            x += 2.0
        else:  # tongs or pliers
            for s in (-1, 1):
                A.beam(f, (x, -0.42, z1 - 0.7), (x + s * 0.35, -0.42, z0 + 0.7), 0.18, 0.15, IRON, (0, -1, 0), p)
            x += 1.3
        k += 1


def shelf(f, x, length, z0, levels=3, depth=1.4, gap=2.0, goods="mixed"):
    b = A.R["Body_Interior"]
    for k in range(levels):
        z = z0 + k * gap
        A.box(b, f, (x, -depth / 2, z), (length, depth, 0.25), OAK2)
        xx = x - length / 2 + 0.3
        while xx < x + length / 2 - 0.6:
            wd = rng.uniform(0.6, 1.3)
            if xx + wd > x + length / 2 - 0.2:
                break
            if goods == "mixed":
                kind = rng.random()
                if kind < 0.35:
                    A.tube(A.props, f, xx + wd / 2, -depth / 2, z + 0.13, z + 0.13 + rng.uniform(0.8, 1.4), wd * 0.4, wd * 0.33, rng.choice(LEATHER + [hexc("C9B07A")]), 8)
                elif kind < 0.7:
                    A.box(A.props, f, (xx + wd / 2, -depth / 2, z + 0.13 + 0.45), (wd - 0.1, depth - 0.4, 0.9), rng.choice(LEATHER + [LIGHTWOOD]))
                else:
                    A.box(A.props, f, (xx + wd / 2, -depth / 2, z + 0.13 + 0.2), (wd - 0.1, depth - 0.3, 0.4), rng.choice(STEEL))
            elif goods == "helms":
                A.tube(A.props, f, xx + wd / 2, -depth / 2, z + 0.13, z + 0.95, 0.55, 0.48, rng.choice(STEEL), 10)
                A.props.blob(f @ Vector((xx + wd / 2, -depth / 2, z + 0.95)), 0.48, rng.choice(STEEL), 0.7)
                wd = 1.3
            xx += wd + rng.uniform(0.1, 0.35)
    for s in (-1, 1):
        A.box(b, f, (x + s * (length / 2 + 0.15), -depth / 2, z0 + (levels - 1) * gap / 2 + 0.2), (0.3, depth, (levels - 1) * gap + 1.2), OAK)


def rug(x, y, w, d, colour, border=GOLD, z=FL):
    A.box(A.props, M, (x, y, z + 0.04), (w, d, 0.07), border)
    A.box(A.props, M, (x, y, z + 0.09), (w - 0.8, d - 0.8, 0.07), colour)


def workbench(x, y, length=7.0, depth=2.8, z=FL, yaw=0.0, vise=True, tools=True, g=None):
    g = g or A.piece("Station")
    f = F_(x, y, z, yaw)
    A.box(g, f, (0, 0, 3.55), (length, depth, 0.5), LIGHTWOOD)
    legs(g, f, length, depth, 3.3, 0.55, 0.45)
    A.box(g, f, (0, 0, 1.0), (length - 0.9, depth - 0.9, 0.3), OAK2)
    for s in (-1, 1):
        A.box(g, f, (s * (length / 2 - 0.45), 0, 0.6), (0.4, depth - 0.6, 0.35), OAK)
    if vise:
        A.box(g, f, (length / 2 - 1.0, -depth / 2 - 0.35, 3.55), (1.2, 0.6, 0.8), IRON)
        A.box(A.props, f, (length / 2 - 1.0, -depth / 2 - 0.85, 3.4), (0.15, 0.6, 0.15), IRON)
    if tools:
        A.box(A.props, f, (-1.5, 0.2, 3.9), (2.4, 0.9, 0.2), PLASTERS[1])
        A.box(A.props, f, (0.8, -0.2, 3.95), (0.25, 1.6, 0.25), LIGHTWOOD)
        A.box(A.props, f, (0.8, -0.9, 3.95), (0.9, 0.35, 0.35), IRON)
        for k in range(3):
            A.box(A.props, f, (1.8 + k * 0.45, 0.6, 3.92), (0.2, 0.9, 0.2), rng.choice(LEATHER))
        A.box(A.props, f, (-length / 2 + 1.0, 0.4, 4.1), (1.0, 1.0, 0.8), LIGHTWOOD)
    return g, f


def grindstone(x, y, z=FL, yaw=0.0, g=None):
    g = g or A.piece("Station")
    f = F_(x, y, z, yaw)
    for s in (-1, 1):
        A.box(g, f, (s * 0.9, 0, 1.6), (0.45, 1.6, 3.2), OAK)
        A.box(g, f, (s * 0.9, 0, 0.2), (0.6, 2.6, 0.4), OAK2)
    A.box(g, f, (0, 0, 0.25), (1.9, 0.5, 0.5), OAK2)
    w = f @ frame(0, 0, 2.6) @ Matrix.Rotation(PI / 2, 4, "Y")
    A.tube(g, w, 0, 0, -0.35, 0.35, 1.6, 1.6, GRIT[2], 16)
    A.tube(A.props, w, 0, 0, -1.4, 1.4, 0.15, 0.15, IRON, 6)
    A.box(A.props, f, (1.45, -0.4, 2.6), (0.2, 0.8, 0.2), IRON)
    A.box(A.props, f, (1.45, -0.8, 2.1), (0.2, 0.25, 1.0), LIGHTWOOD)
    A.box(g, f, (0, -1.5, 1.0), (1.4, 1.0, 1.2), LIGHTWOOD)
    A.box(A.props, f, (0, -1.5, 1.66), (1.1, 0.7, 0.1), WATER)
    return g


def trough(x, y, length=5.6, depth=2.6, z=FL, yaw=0.0, g=None, h=2.6):
    g = g or A.piece("Station")
    f = F_(x, y, z, yaw)
    t = 0.45
    A.box(g, f, (0, 0, 0.3), (length, depth, 0.6), LIME[3], 0.08)
    for s in (-1, 1):
        A.box(g, f, (0, s * (depth / 2 - t / 2), (h + 0.6) / 2), (length, t, h - 0.6), rng.choice(LIME), 0.06)
        A.box(g, f, (s * (length / 2 - t / 2), 0, (h + 0.6) / 2), (t, depth - 2 * t - 0.02, h - 0.6), rng.choice(LIME), 0.06)
    A.box(A.props, f, (0, 0, h - 0.5), (length - 2 * t - 0.04, depth - 2 * t - 0.04, 0.12), WATER)
    return g, f


def sack(m, x, y, z, s=1.0, colour=None):
    A.props.blob(m @ Vector((x, y, z + 0.7 * s)), 0.9 * s, colour or hexc("C9B07A"), 0.85)
    A.box(A.props, m, (x, y, z + 1.45 * s), (0.45 * s, 0.45 * s, 0.4 * s), colour or hexc("C9B07A"))


def logs(m, x, y, n=9, length=3.4, r=0.5):
    for k in range(n):
        row = 0 if k < 4 else 1 if k < 7 else 2
        i = k if row == 0 else k - 4 if row == 1 else k - 7
        lf = m @ frame(x - 1.5 * r * 2 + i * 2.05 * r + row * r, y, r + row * 1.75 * r)
        A.tube(A.props, lf @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -length / 2 + rng.uniform(-0.1, 0.1), length / 2, r, r, LIGHTWOOD if k % 3 else TIMBER, 7)


def armour_stand(x, y, z=FL, yaw=0.0, metal=None, cloth=None, base_stone=True):
    """A display stand with a full suit: plinth, post, breastplate, pauldrons, belt and tassets, a helm."""
    f = F_(x, y, z, yaw)
    p = A.props
    st = metal or rng.choice(STEEL)
    if base_stone:
        A.tube(p, f, 0, 0, 0.0, 0.6, 1.4, 1.3, OAK2, 10)
    A.box(p, f, (0, 0, 1.9), (0.35, 0.35, 2.6), OAK)
    # legs (greaves)
    for s in (-1, 1):
        A.tube(p, f, s * 0.45, 0, 0.6, 2.7, 0.32, 0.4, st, 8)
    A.tube(p, f, 0, 0, 2.7, 3.5, 1.0, 0.85, cloth or rng.choice(CLOTHS), 10)
    A.tube(p, f, 0, 0, 3.5, 3.8, 0.88, 0.88, LEATHER[0], 10)
    A.box(p, f, (0, -0.9, 3.65), (0.4, 0.12, 0.4), GOLD)
    verts = [(sx * w, sy * d, zz) for zz, w, d in ((3.8, 0.8, 0.55), (5.6, 1.15, 0.7)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    A.add(p, f, verts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], st)
    A.box(p, f, (0, -0.75, 4.9), (0.2, 0.1, 1.2), GOLD)
    for s in (-1, 1):
        A.props.blob(f @ Vector((s * 1.25, 0, 5.45)), 0.62, st, 0.8)
        A.tube(p, f, s * 1.35, 0, 3.4, 5.0, 0.3, 0.36, st, 8)
    A.tube(p, f, 0, 0, 5.6, 5.95, 0.4, 0.4, LEATHER[1], 8)
    A.tube(p, f, 0, 0, 5.95, 6.9, 0.62, 0.66, st, 10)
    A.props.blob(f @ Vector((0, 0, 6.9)), 0.66, st, 0.75)
    A.box(p, f, (0, -0.6, 6.45), (0.9, 0.12, 0.18), IRON)
    A.box(p, f, (0, 0, 7.55), (0.2, 0.9, 0.4), cloth or rng.choice(CLOTHS))


def dummy(x, y, z=0.0, yaw=0.0):
    """A straw training dummy on a post."""
    f = F_(x, y, z, yaw)
    p = A.props
    A.box(p, f, (0, 0, 3.0), (0.5, 0.5, 6.0), LIGHTWOOD)
    A.box(p, f, (0, 0, 4.5), (3.6, 0.4, 0.4), LIGHTWOOD)
    A.props.blob(f @ Vector((0, 0, 4.3)), 1.1, hexc("D9BE73"), 1.3)
    A.props.blob(f @ Vector((0, 0, 6.3)), 0.7, hexc("D9BE73"))
    A.box(p, f, (0, -0.8, 4.4), (1.2, 0.2, 1.2), WINE)
    A.box(p, f, (0, 0, 0.2), (2.0, 2.0, 0.4), OAK2)


def hang_sign(m, x, y, z, kind, out=-1):
    """An iron bracket from a wall at local y (out of the wall towards out * Y) with a two-sided board and its emblem."""
    p = A.props
    f = m @ frame(x, y, z, 0 if out < 0 else PI)
    A.box(p, f, (0, -0.25, -0.6), (0.7, 0.5, 2.0), IRON)
    A.beam(f, (0, -0.3, 0.2), (0, -4.2, 0.2), 0.35, 0.35, IRON, (1, 0, 0), p)
    A.beam(f, (0, -0.3, -1.6), (0, -3.0, 0.1), 0.25, 0.25, IRON, (1, 0, 0), p)
    for dy in (-1.4, -3.4):
        A.box(p, f, (0, dy, -0.5), (0.12, 0.12, 1.2), IRON)
    A.box(p, f, (0, -2.4, -2.5), (0.4, 3.6, 3.0), OAK2, 0.1)
    A.box(p, f, (0, -2.4, -2.5), (0.5, 3.9, 0.3), GOLD)
    for s in (-1, 1):
        g = f @ frame(s * 0.32, -2.4, -2.4)
        if kind == "anvil":
            for c, d in (((0, 0, 0.5), (0.12, 2.4, 0.55)), ((0, 0, -0.1), (0.12, 0.9, 0.7)), ((0, 0, -0.65), (0.12, 1.8, 0.45)), ((0, 1.35, 0.6), (0.12, 0.6, 0.3))):
                A.box(p, g, c, d, STEEL[1])
        elif kind == "saw":
            A.box(p, g, (0, 0, 0.1), (0.12, 2.6, 0.9), STEEL[0])
            A.box(p, g, (0, -1.3, 0.3), (0.14, 0.8, 1.0), LIGHTWOOD)
            A.box(p, g, (0, 0.6, -0.8), (0.13, 0.25, 1.1), LIGHTWOOD)
        else:
            outline = [(-0.8, 0.9), (0.8, 0.9), (0.8, 0.0), (0.45, -0.7), (0.0, -1.1), (-0.45, -0.7), (-0.8, 0.0)]
            extrude(p, g @ Matrix.Rotation(PI / 2, 4, "Z"), outline, "y", -0.06, 0.06, NAVY)
            A.box(p, g, (0, 0, 0.05), (0.14, 0.25, 1.8), GOLD)


def brazier(x, y, z=0.0):
    f = F_(x, y, z)
    p = A.props
    A.tube(p, f, 0, 0, 0.0, 0.4, 1.0, 0.9, IRON, 8)
    A.tube(p, f, 0, 0, 0.4, 3.0, 0.25, 0.25, IRON, 6)
    A.tube(p, f, 0, 0, 3.0, 4.0, 0.6, 1.2, IRON, 8)
    A.tube(A.glow, f, 0, 0, 4.0, 4.4, 1.05, 0.8, EMBER, 8)
