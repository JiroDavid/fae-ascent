"""Helpers for swordacad.py (the Sword Academy). Built on craft_lib / craft_props / craft_build / housesb_lib (exec'd first),
so A is the current part and M its frame. Every colour comes from city_palette.py."""
import sys as _sys

_sys.path.insert(0, ART + r"\plan")
import fterrain as TER  # noqa: E402

FLOOR = 113.5                 # terrace floor (Blender z) of the whole compound
ACX, ACY = 851.0, 15.0        # compound centre (Blender x, y)
MA = frame(ACX, ACY, FLOOR, -PI / 2)   # compound frame: local -Y = world west (main gate), local +X = world south
HX, HY = 51.7, 83.0           # curtain wall centre line (bastion centres at the corners)
WALK = 14.0                   # wall walk top
ORANGE = tints(*CITY_ORANGE)
SAND = tints(CITY_PLASTER[1], CITY_PLASTER[0], CITY_PLASTER[1], CITY_PAVE[1], CITY_PLASTER[0])
STRAW = tints(CITY_PLASTER[1], CITY_PLASTER[0], CITY_GOLD)
FL = 1.5


def gz(x, y, m=None):
    """Ground height under a point of frame m (default the compound frame), relative to FLOOR."""
    w = (m or MA) @ Vector((x, y, 0.0))
    return TER.h(w.x, w.y) - FLOOR


def part(name, seed, cx=0.0, cy=0.0, yaw=0.0):
    """Start a part of the academy in its own frame (origin on the terrace floor, front towards local -Y)."""
    global A, M
    M = MA @ frame(cx, cy, 0.0, yaw)
    A = Bldg("SwordAcad_" + name)
    BUILT.append(A)
    rng.seed(seed)
    return A


def roof_z(dy, z, rise, reach):
    """Height of the tile surface of a gable (A.roofing) at distance dy from its ridge line."""
    t = max(0.0, 1 - abs(dy) / reach)
    return z - 0.5 + rise * (0.55 * t + 0.45 * t * t) + 0.8 * max(0.0, 1 - t / 0.16) ** 2 + 0.05


# -- heraldry -------------------------------------------------------------------------------------------------------------
def sword_banner(name, m, x, y, z, w, h, pole=True):
    """A red banner with gold crossed swords on both sides (its own mesh, to be swapped later), on a gold-tipped iron pole.
    The cloth hangs in the plane of local y from z down; front towards -y."""
    g = A.cloth(name)
    extrude(g, m, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, WINE)
    cz = z - h * 0.45
    L = min(h * 0.55, w * 1.5)
    for side, yy in ((-1, y - 0.14), (1, y + 0.14)):
        for k, s in enumerate((-1, 1)):
            dy = side * 0.05 * k
            f = m @ frame(x, yy + dy, cz) @ Matrix.Rotation(s * 0.6, 4, "Y")
            A.box(g, f, (0, 0, -0.05 * L), (0.16 * w, 0.05, L * 0.82), BLADE)
            A.box(g, f, (0, 0, L * 0.41), (0.42 * w, 0.09, 0.12 * w), GOLD)
            A.box(g, f, (0, 0, L * 0.5), (0.1 * w, 0.07, 0.16 * L), GOLD)
        A.box(g, m, (x, yy + side * 0.1, z - 0.55), (w - 0.3, 0.05, 0.22), GOLD)
        A.box(g, m, (x, yy + side * 0.1, cz - L * 0.55), (w * 0.5, 0.05, 0.18), GOLD)
    if pole:
        A.box(A.props, m, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
        for s in (-1, 1):
            A.props.blob(m @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)


def flag_pole(name, x, y, z, tall=9.0, w=3.2, h=6.0):
    """A standing iron flagpole with a crossbar and a hanging sword banner (frame M)."""
    A.tube(A.props, M, x, y, z, z + tall, 0.28, 0.22, IRON, 8)
    A.props.blob(W(x, y, z + tall + 0.3), 0.5, GOLD)
    sword_banner(name, M, x, y, z + tall - 0.8, w, h)


def big_crest(f, x, z, size=4.0, colour=None):
    """Crossed swords behind a red heater shield on a wall (f: wall frame, local -y outward)."""
    for side in (-1, 1):
        sword(f @ frame(x, -0.25 - 0.2 * (side + 1), z + size * 0.7) @ Matrix.Rotation(side * 0.62, 4, "Y"), 0, 0, 0, size * 1.35, LEATHER[0])
    shield(f, x, -0.8, z, size * 0.8, colour or WINE, "heater", -1)
    A.box(A.props, f, (x, -1.32, z + size * 0.12), (0.3, 0.1, size * 0.55), GOLD)


# -- defence works ------------------------------------------------------------------------------------------------------------
def battlement(f, x0, x1, z, t=1.6, h=2.2, mh=2.6, ml=2.6, gap=2.0, y_out=0.0, colours=None):
    """A breastwork and merlons along local x (f: frame, -y outward), outer face at y_out."""
    cols = colours or LIME
    A.box(A.stonework, f, ((x0 + x1) / 2, y_out + t / 2, z + h / 2), (x1 - x0, t, h), rng.choice(cols))
    A.box(A.stonework, f, ((x0 + x1) / 2, y_out + t / 2, z + h + 0.15), (x1 - x0 + 0.0, t + 0.3, 0.3), TRIM[0])
    n = max(1, round((x1 - x0 + gap) / (ml + gap)))
    step = (x1 - x0) / n
    for k in range(n):
        A.box(A.stonework, f, (x0 + (k + 0.5) * step, y_out + t / 2, z + h + 0.3 + mh / 2), (step - gap, t, mh), rng.choice(cols), 0.08)


def corbels(f, x0, x1, z, y_out, depth=0.7, every=2.4):
    n = max(1, int((x1 - x0) / every))
    for k in range(n):
        A.box(A.stonework, f, (x0 + (k + 0.5) * (x1 - x0) / n, y_out + depth / 2, z - 0.55), (1.0, depth, 1.1), LIMED[k % 2], 0.06)


def crown(o, top, t=1.6, h=2.2, mh=2.6):
    """Corbelled crenellated parapet round a rectangle o (CCW) whose masonry face is at the outline; platform at top."""
    n = len(o)
    for i in range(n):
        F = Face(o[i], o[(i + 1) % n])
        full = i % 2 == 0
        x0, x1 = (-F.L / 2 - 1.35, F.L / 2 + 1.35) if full else (-F.L / 2 + 0.25, F.L / 2 - 0.25)
        battlement(F.f, x0, x1, top - 1.2, t, h, mh, y_out=-1.35)
        corbels(F.f, x0 + (0 if not full else 1.6), x1 - (0 if not full else 1.6), top - 1.2, -1.35, 1.0)
    xs, ys = [p[0] for p in o], [p[1] for p in o]
    flags(A.stonework, min(xs) + 0.26, max(xs) - 0.26, min(ys) + 0.26, max(ys) - 0.26, top, LIMED + LIME[:2], 3.0, 0.35)


def keep(o, zb, top, holes=None, slits=(), core=True, qcol=None):
    """A rectangular stone tower or block on outline o (CCW): mortar core, coursed faces, quoins, arrow slits, a crown."""
    A.use("Stone_Walls")
    xs, ys = [p[0] for p in o], [p[1] for p in o]
    if core:
        A.box(A.stonework, M, ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (zb + top - 0.4) / 2),
              (max(xs) - min(xs) - 0.6, max(ys) - min(ys) - 0.6, top - 0.4 - zb), CORE_C)
    n = len(o)
    for i in range(n):
        F = Face(o[i], o[(i + 1) % n])
        masonry(F.f, -F.L / 2, F.L / 2, zb + 0.07 * (i % 2), top - 1.2, (holes or {}).get(i, []), thick=1.0, big=3.6,
                courses=(1.75, 2.0, 2.25), colours=LIME + LIMED[:1], bevel=0.0, out_max=0.2)
    for i in range(n):
        a, v, c = o[i - 1], o[i], o[(i + 1) % n]
        quoins(v, Face(a, v).n, Face(v, c).n, zb + 0.5, top - 1.3, 2.6, 1.6, 1.1, qcol)
    for i, fx, z in slits:
        F = Face(o[i], o[(i + 1) % n])
        A.box(A.props, F.f, (fx, -1.05, z), (0.7, 0.25, 3.0), IRON)
        A.box(A.stonework, F.f, (fx, -1.1, z + 1.75), (1.8, 0.5, 0.5), TRIM[0])
        A.box(A.stonework, F.f, (fx, -1.1, z - 1.75), (1.8, 0.5, 0.5), TRIM[1])
    crown(o, top)


def stone_stair(x0, y, z_top, run, width, steps, g=None):
    """Solid stone steps from the yard (z 0) along local +x (run > 0) or -x (run < 0) up to z_top, against a wall."""
    A.use("Stone_Base")
    rise = z_top / steps
    tread = abs(run) / steps
    d = 1 if run > 0 else -1
    for k in range(steps):
        top = (k + 1) * rise
        cx = x0 + d * (k + 0.5) * tread
        A.box(A.stonework, M, (cx, y, (top - 0.6) / 2 + 0.0), (tread + 0.02, width, top + 0.6), (LIME[k % 3] if k % 2 else LIMED[k % 3]), 0.06)


# -- the training yard --------------------------------------------------------------------------------------------------------
def fence(pts, z=0.0, post=3.0, gaps=(), h=3.6):
    """A timber post-and-rail fence along a polyline (frame M); gaps = segment indices left open."""
    b = A.R["Body_Frame"]
    for i in range(len(pts) - 1):
        if i in gaps:
            continue
        a, c = pts[i], pts[i + 1]
        L = math.dist(a, c)
        yaw = math.atan2(c[1] - a[1], c[0] - a[0])
        f = M @ frame((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, z, yaw)
        n = max(1, round(L / post))
        for k in range(n + 1):
            if k == 0 and i > 0 and (i - 1) not in gaps:
                continue
            x = -L / 2 + k * L / n
            A.box(b, f, (x, 0, h / 2 - 0.3), (0.55, 0.55, h + 0.6), OAK if k % 2 else OAK2)
            A.box(A.props, f, (x, 0, h + 0.4), (0.7, 0.7, 0.2), TIMBER_DARK)
        for zz, th in ((h * 0.45, 0.42), (h - 0.35, 0.48)):
            A.box(b, f, (0, 0.38, zz + 0.05 * (i % 2)), (L, 0.24, th), LIGHTWOOD)


def quintain(x, y, yaw=0.0, z=0.0):
    """A straw quintain: a stout post, a straw-wrapped body and head, a cross arm with a shield and a sandbag."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    A.tube(p, f, 0, 0, 0.0, 0.5, 1.3, 1.2, OAK2, 10)
    A.tube(p, f, 0, 0, 0.5, 7.2, 0.35, 0.3, LIGHTWOOD, 8)
    A.tube(p, f, 0, 0, 2.4, 5.6, 0.95, 1.05, STRAW[0], 10)
    for zz in (2.9, 4.2, 5.3):
        A.tube(p, f, 0, 0, zz, zz + 0.3, 1.12, 1.12, ROPE, 10)
    A.props.blob(f @ Vector((0, 0, 6.5)), 0.75, STRAW[1], 1.1)
    A.box(p, f, (0, 0, 5.5), (4.6, 0.35, 0.35), LIGHTWOOD)
    shield(f, -2.0, -0.2, 5.0, 1.5, WINE, "round")
    A.box(p, f, (2.1, 0, 4.4), (0.08, 0.08, 2.0), ROPE)
    A.props.blob(f @ Vector((2.1, 0, 3.2)), 0.55, LEATHER[1], 1.3)
    A.box(p, f, (0, -1.08, 3.7), (1.0, 0.15, 0.8), WINE)


def target(x, y, yaw=0.0, z=0.0, r=1.9):
    """An archery butt of bound straw with painted rings on a timber easel, a quiver of arrows in it (front -y)."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    for s in (-1, 1):
        A.beam(f, (s * 1.6, -0.6, 0.0), (s * 0.5, 0.2, 5.4), 0.35, 0.35, OAK, (0, -1, 0), p)
    A.beam(f, (0, 2.0, 0.0), (0, 0.4, 5.0), 0.35, 0.35, OAK, (1, 0, 0), p)
    A.box(p, f, (0, -0.2, 1.8), (3.2, 0.3, 0.3), OAK2)
    tf = f @ frame(0, -0.4, 3.6) @ Matrix.Rotation(PI / 2 - 0.12, 4, "X")
    A.tube(p, tf, 0, 0, -0.45, 0.45, r, r, STRAW[0], 18)
    for k, (rr, col) in enumerate(((r * 0.82, TRIM[0]), (r * 0.6, WINE), (r * 0.38, TRIM[0]), (r * 0.18, GOLD))):
        A.tube(p, tf, 0, 0, 0.45 + 0.09 * k, 0.53 + 0.09 * k, rr, rr, col, 18)
    for k in range(3):
        a = 0.9 + k * 1.7
        q = tf @ frame(math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, 0.5) @ Matrix.Rotation(0.25 * (k - 1), 4, "X")
        A.box(p, q, (0, 0, 1.2), (0.12, 0.12, 2.4), LIGHTWOOD)
        A.box(p, q, (0, 0, 2.3), (0.4, 0.06, 0.5), WINE)


def sword_rack(x, y, yaw=0.0, z=0.0, n=6, length=7.0, spears=False):
    """A free-standing A-frame rack of practice swords (or spears) with a shield on each end."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    for s in (-1, 1):
        for t in (-1, 1):
            A.beam(f, (s * length / 2, t * 1.1, 0.0), (s * length / 2, 0, 4.4), 0.35, 0.35, OAK, (1, 0, 0), p)
    A.box(p, f, (0, 0, 4.3), (length + 0.6, 0.45, 0.4), OAK2)
    A.box(p, f, (0, 0, 1.0), (length, 2.0, 0.3), OAK2)
    for k in range(n):
        xx = -length / 2 + 0.8 + k * (length - 1.6) / max(1, n - 1)
        if spears:
            spear(f, xx, 0.1, 1.15, 8.0)
        else:
            sword(f @ Matrix.Rotation(0.18 * (1 if k % 2 else -1), 4, "X"), xx, 0.0, 5.6, 3.4, rng.choice(LEATHER + [WINE]))
    for s in (-1, 1):
        shield(f @ frame(s * (length / 2 + 0.25), 0, 0, s * PI / 2), 0, 0, 2.6, 1.8, rng.choice([WINE, WINE, NAVY]), "round" if s > 0 else "heater", -1)


def bench_row(x, y, length, yaw=0.0, z=0.0):
    bench_seat(x, y, length, z, yaw, back=False)


def chandelier_ring(cx, cy, z, top, r=3.2, n=10):
    chandelier(cx, cy, z, top, r, n)


def wall_banner(name, f, x, z, w=3.6, h=9.0):
    """A banner on an iron rod set out from a wall (f: wall frame, local -y out of the wall)."""
    A.box(A.props, f, (x - w / 2 - 0.2, -0.45, z + 0.25), (0.35, 0.9, 0.35), IRON)
    A.box(A.props, f, (x + w / 2 + 0.2, -0.45, z + 0.25), (0.35, 0.9, 0.35), IRON)
    sword_banner(name, f, x, -0.9, z, w, h)


def armour_row(pts, yaw, z=FL):
    for k, (x, y) in enumerate(pts):
        armour_stand(x, y, z, yaw, STEEL[k % 3], WINE if k % 2 == 0 else NAVY)


def heavy_dormer(x, y_wall, z_eave, rise, reach, cy=0.0, w=7.0, h=6.5, colours=None, body=None, glass=True):
    """A big gabled dormer on a roof slope (A.roofing in frame M, front towards -y): its front sits just behind the wall
    face y_wall, its base on the tiles, deep enough that its back disappears into the main roof."""
    colours = colours or ORANGE
    yf = y_wall + 0.7
    zb = roof_z(yf - cy, z_eave, rise, reach) - 0.9
    drise = w * 0.5
    depth = 4.0
    while depth < reach - 1.5 and roof_z(yf + depth - cy, z_eave, rise, reach) < zb + h + drise + 0.4:
        depth += 0.5
    A.use("Stone_Walls", "Body_Frame")
    A.box(A.body, M, (x, yf + depth / 2, zb + h / 2), (w, depth, h), body or PLASTERS[0])
    f = M @ frame(x, yf, 0)
    for s in (-1, 1):
        A.box(A.body, f, (s * (w / 2 - 0.3), -0.3, zb + h / 2), (0.8, 0.7, h), OAK)
    A.box(A.body, f, (0, -0.35, zb + 0.4), (w + 0.4, 0.8, 0.8), OAK)
    if glass:
        A.win(f, 0, zb + h * 0.55, w * 0.46, h * 0.5, None, False, -0.65)
    A.gable(M @ frame(x, yf + depth / 2, 0, PI / 2), 0, 0, zb + h, depth, w, drise, colours, 0.9, 0.9, body or PLASTERS[0], 2.4)
    return zb + h + drise
