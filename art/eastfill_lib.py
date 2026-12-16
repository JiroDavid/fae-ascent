"""Kit for the east side filler houses (eastfill.py). Exec'd after craft_lib, craft_props, craft_build and housesb_lib, so
A is the current house and M its lot frame: origin at the lot centre on the lot floor (highest ground under the lot),
front door towards local -Y. Every colour comes from city_palette.py through those libraries."""
import json

LOTS = json.load(open(ART + r"\plan\eastfill_lots.json"))["lots"]
ORANGE = tints(*CITY_ORANGE)
ROOFS = {"red": TERRA, "orange": ORANGE, "brown": tints(*CITY_TIMBER)}
FLD = 0.9          # ground floor top over the lot floor
CEIL = 12.7        # first floor deck top over the ground floor: clear height under the joists is over 11
MARG = 0.45        # nothing comes nearer a lot edge than this
STRIPES = (WINE, hexc(CITY_PLASTER[0]))


def lot_start(lot):
    """Start a house on a planned lot; returns the footing bottom (local z) under the lowest ground of the lot."""
    global A, M
    A = Bldg("EF%03d" % lot["id"])
    M = frame(lot["c"][0], lot["c"][1], lot["floor"], math.radians(lot["yaw"]))
    BUILT.append(A)
    rng.seed(lot["variant"])
    A.lot = lot
    A.kind = lot["kind"]
    A.roofc = ROOFS[lot["kind"]]
    A.drop = max(0.0, lot["floor"] - lot["street_z"])
    return lot["ground_min"] - lot["floor"] - 1.2


def front_steps(x, y_face, w, fl=FLD):
    """A landing in front of the door and as many steps as it takes down to the street level in front of the lot.
    Returns how far in front of y_face the steps reach."""
    bottom = -A.drop
    n = max(1, min(4, round((fl - bottom) / 0.85)))
    tread = 0.95
    room = 2 * (A.lot["w"] / 2 - MARG - abs(x)) - 1.2 * n - 0.1
    w = max(3.0, min(w, room))
    stoop(x, y_face, w, fl, -A.drop - 1.6, 1.2, n, tread, None, bottom)
    return 1.2 + n * tread


def setback():
    n = max(1, min(4, round((FLD + A.drop) / 0.85)))
    return 1.2 + n * 0.95 + 1.25


# -- walls ---------------------------------------------------------------------------------------------------------------
def faces_of(OUT, z=0.0):
    return [Face(OUT[i], OUT[(i + 1) % 4], z) for i in range(4)]


def shell(OUT, z0, z1, t, holes=None, colour=None, group="Body_Frame", skip=()):
    """Four slabs t thick inside the rectangle OUT (outer face on OUT). Front and back run 0.03 past the corners so no
    end face shares a plane with a side face. holes: {face: [(x0, x1, z0, z1) in face-local x]}."""
    if group.startswith("Stone"):
        A.use(group)
        g = A.stonework
    else:
        g = A.R[group]
    for i, F in enumerate(faces_of(OUT)):
        if i in skip:
            continue
        L = F.L
        a, b = (-L / 2 - 0.03, L / 2 + 0.03) if i in (0, 2) else (-L / 2 + t, L / 2 - t)
        holed_wall(g, F.f, a, b, 0.0, t, z0, z1, (holes or {}).get(i, []), colour or PLASTERS[i % 2])


def stone_skin(OUT, z0, z1, holes=None, faces=(0, 1, 2, 3), bevel=0.0, colours=None, quoin=True):
    """Coursed limestone blocks on the outer faces (0.5 proud), quoined corners."""
    A.use("Stone_Walls")
    for i, F in enumerate(faces_of(OUT)):
        if i not in faces:
            continue
        masonry(F.f, -F.L / 2, F.L / 2, z0 + 0.03 * (i % 2), z1 - 0.03 * (i % 2), (holes or {}).get(i, []), thick=0.75, big=2.8,
                courses=(1.5, 1.75, 2.0), colours=colours or LIME, bevel=bevel if i == 0 else 0.0, out_max=0.14)
    if quoin:
        for i in range(4):
            a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % 4]
            corner(v, Face(a, v).n, Face(v, c).n, z0, z1)


def corner(v, n1, n2, z0, z1, p=0.75, long=2.3, short=1.4):
    """Alternating long and short quoin stones on a convex corner, proud of both faces."""
    yaw = math.atan2(n2.y, n2.x)
    q = M @ frame(v[0], v[1], 0, yaw)
    sg = 1 if Vector((-math.sin(yaw), math.cos(yaw))).dot(n1) > 0 else -1
    z, k = z0 + 0.04, 0
    while z < z1 - 0.7:
        top = min(z + 1.6, z1 - 0.06)
        la, lb = (long, short) if k % 2 == 0 else (short, long)
        A.box(A.stonework, q, ((p - la) / 2, sg * (p - lb) / 2, (z + top) / 2), (la + p, lb + p, top - z - 0.1), rng.choice(TRIM + LIME[:2]))
        z = top + 0.04
        k += 1


def timbering(OUT, z0, H, bays, faces=(0, 1, 2, 3), colour=None, brace=OAK2, gap=None):
    """Oak posts, sill and head rails and braces proud of a plastered storey (outer face on OUT). bays: one string per
    face, one letter per bay: w window, s small window, x cross braces, b brace, d door bay, '-' plain."""
    c = colour or OAK
    g = A.R["Body_Frame"]
    for i, F in enumerate(faces_of(OUT, z0)):
        if i not in faces:
            continue
        side = i in (1, 3)
        L, f = F.L, F.f
        n = len(bays[i])
        step = L / n
        for k in range(n + 1):
            if side and k in (0, n):
                continue
            x = -L / 2 + k * step
            A.box(g, f, (x, -0.25, H / 2), (0.8, 0.7, H - 0.05), c)
        lift = 0.07 if side else 0.0
        for z in (0.4 + lift, H - 0.4 - lift):
            spans = [(-L / 2 - (0.0 if side else 0.1) + (0.4 if side else 0.0), L / 2 + (0.0 if side else 0.1) - (0.4 if side else 0.0))]
            if gap and i == 0 and z < H / 2:
                spans = [(spans[0][0], gap[0]), (gap[1], spans[0][1])]
            for a, b in spans:
                if b - a > 0.3:
                    A.box(g, f, ((a + b) / 2, -0.28 - lift, z), (b - a, 0.78, 0.8), c)
        for k, kind in enumerate(bays[i]):
            x0 = -L / 2 + k * step
            x = x0 + step / 2
            if kind == "x":
                A.beam(f, (x0 + 0.5, -0.2, 0.8), (x0 + step - 0.5, -0.2, H - 0.8), 0.6, 0.6, brace, (0, -1, 0), g)
                A.beam(f, (x0 + step - 0.5, -0.32, 0.8), (x0 + 0.5, -0.32, H - 0.8), 0.6, 0.6, brace, (0, -1, 0), g)
            elif kind == "b":
                a, b = (x0 + 0.5, x0 + step - 0.5) if k < n / 2 else (x0 + step - 0.5, x0 + 0.5)
                A.beam(f, (a, -0.22, 0.8), (b, -0.22, H - 0.8), 0.6, 0.6, brace, (0, -1, 0), g)
            elif kind in "ws":
                A.box(g, f, (x, -0.3, H * 0.3), (step - 0.8, 0.7, 0.5), c)


def windows(OUT, z0, H, bays, faces=(0, 1, 2, 3), shutters=None, flower=(), cut=False, sill=None):
    """Glazed windows in the bays marked w or s. cut=True also returns holes to cut through the wall behind."""
    holes = {}
    for i, F in enumerate(faces_of(OUT, z0)):
        if i not in faces:
            continue
        n = len(bays[i])
        step = F.L / n
        for k, kind in enumerate(bays[i]):
            if kind not in "ws":
                continue
            x = -F.L / 2 + (k + 0.5) * step
            w = min(step - 1.8, 3.6 if kind == "w" else 2.4)
            h = min(H * 0.5, 5.0) if kind == "w" else min(H * 0.36, 3.4)
            zc = (sill + h / 2) if sill is not None else H * 0.56
            A.win(F.f, x, zc, w, h, shutters if step > w + 5.0 else None, (i, k) in flower)
            if cut:
                holes.setdefault(i, []).append((x - w / 2 + 0.05, x + w / 2 - 0.05, z0 + zc - h / 2 + 0.05, z0 + zc + h / 2 - 0.05))
    return holes


def footing(OUT, zb, fl=FLD, floor="flags", t=0.8):
    """Plinth from below the lowest ground up to just under the floor (0.35 proud of the walls), a capping course, and
    the ground floor (flags or planks) inside the walls with its top at fl."""
    A.use("Stone_Base", "Body_Interior")
    extrude(A.stonework, M, offset(OUT, 0.35), "z", zb, fl - 0.55, LIMED[0])
    extrude(A.stonework, M, offset(OUT, 0.5), "z", fl - 0.55, fl - 0.25, TRIM[1])
    x0, y0, x1, y1 = OUT[0][0] + t, OUT[0][1] + t, OUT[2][0] - t, OUT[2][1] - t
    if floor == "flags":
        flags(A.stonework, x0, x1, y0, y1, fl, LIME + LIMED, 2.6, 0.32)
    else:
        n = max(4, round((x1 - x0) / 1.25))
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            cut = [y0] + sorted({rng.uniform(y0 + 2, (y0 + y1) / 2), rng.uniform((y0 + y1) / 2 + 1.5, y1 - 2)}) + [y1]
            for j, (a, b) in enumerate(zip(cut, cut[1:])):
                A.box(A.R["Body_Interior"], M, (x, (a + b) / 2, fl - 0.17), ((x1 - x0) / n - 0.08, b - a - 0.08, 0.34), (LIGHTWOOD, OAK2, TIMBER)[(k + j) % 3])


def wainscot(R, holes_front=()):
    """Oak panelling to 3.8 and a rail round the inside of a room (front face holes for the door)."""
    g = A.R["Body_Interior"]
    OUTR = rect(R.x0, R.y0, R.x1, R.y1)
    for i in range(4):
        F = Face(OUTR[(i + 1) % 4], OUTR[i], R.fl)
        L = F.L
        a, b = (-L / 2, L / 2) if i in (0, 2) else (-L / 2 + 0.42, L / 2 - 0.42)
        cx = (R.x0 + R.x1) / 2
        hl = [(-(h1 - cx), -(h0 - cx), -1.0, 9.0) for h0, h1 in holes_front] if i == 0 else []
        # F here runs clockwise, so local -y points into the room and +y into the wall: build from -0.22 to 0
        holed_wall(g, F.f, -b, -a, -0.22, 0.0, 0.0, 3.6, hl, OAK2)
        holed_wall(g, F.f, -b, -a, -0.36, 0.0, 3.6, 4.0, hl, OAK)


def threshold_at(x, y_face, w, t, fl=FLD):
    threshold(x, y_face + t - 0.1, w, fl)


def front_door(x, y_face, w, h, fl=FLD, t=0.8, skin=0.0):
    """Door frame on the front wall (outer face at y_face), the leaves standing open inside, a threshold."""
    f = wf(0, y_face - skin, 0)
    timber_door(f, x, fl, fl + h, w)
    door_open(x, y_face + t + 0.05, w - 0.2, h - 0.3, fl)


def jetty_brackets(xs, y_face, z_top, out=1.0):
    for x in xs:
        A.beam(M, (x, y_face + 0.1, z_top - 2.4), (x, y_face - out + 0.25, z_top - 0.45), 0.7, 0.7, OAK, (1, 0, 0))
        A.box(A.body, M, (x, y_face - 0.25, z_top - 2.7), (0.9, 0.7, 0.8), OAK2)


def floor_deck(x0, y0, x1, y1, top, holes=()):
    deck(x0, y0, x1, y1, top, list(holes))


# -- roofs ---------------------------------------------------------------------------------------------------------------
def gable_roof(cx, cy, z, w, d, rise, axis="x", over=1.4, side=0.9, ends=None):
    """A tiled gable on walls w (along x) by d (along y) whose tops are at z; axis is the way the ridge runs."""
    A.roofing(M, cx, cy, z, w, d, rise, A.roofc, axis, over, side, ends or PLASTERS[0])
    return z - 0.5 + rise


def hip_roof(m, w, d, z, rise, colours=None, over=1.3, tile=2.5):
    """A tiled hip roof in frame m (centred), walls w by d with tops at z: the slopes pass through the wall line at z."""
    colours = colours or A.roofc
    if w < d:
        m = m @ frame(0, 0, 0, PI / 2)
        w, d = d, w
    k = rise / (d / 2)
    W2, D2 = w / 2 + over, d / 2 + over
    ze = z - k * over
    zr = ze + k * D2
    r = A.roof
    L = math.hypot(D2, zr - ze)
    for face, (E, yaw) in enumerate(((W2, 0.0), (D2, PI / 2), (W2, PI), (D2, -PI / 2))):
        # face frame: origin on the eave middle, x along the eave, y up the slope, z out of the roof
        reach = D2 if face % 2 == 0 else W2
        f = m @ frame(0, 0, 0, yaw) @ Matrix.Translation((0, -reach, ze)) @ Matrix.Rotation(math.atan2(zr - ze, D2), 4, "X")
        top = E - D2
        if top > 0.05:
            poly = [(-E, 0.0), (E, 0.0), (top, L), (-top, L)]
        else:
            poly = [(-E, 0.0), (E, 0.0), (0.0, L)]
        n = len(poly)
        verts = [(px, py, -0.42) for px, py in poly] + [(px, py, -0.12) for px, py in poly]
        A.add(r, f, verts, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], TIMBER_DARK)
        rows = max(4, round(L / 2.1))
        for i in range(rows):
            v0 = L * i / rows
            ln = L / rows * 1.35
            half = E - D2 * (i + 0.5) / rows - 0.15
            if half < 0.4:
                continue
            u = -half - (tile * 0.45 if i % 2 else 0)
            while u < half - 0.05:
                wide = tile * rng.uniform(0.85, 1.15)
                a, c = max(u, -half), min(u + wide, half)
                u += wide
                if c - a < 0.4:
                    continue
                hw = (c - a) / 2 - 0.06
                mx = (a + c) / 2
                ln_ = min(ln, L - v0)
                pts = [(-hw, 0.0, 0.3), (hw, 0.0, 0.3), (hw, ln_, 0.04), (-hw, ln_, 0.04)]
                vs = [(mx + px, v0 + py, pz) for px, py, pz in pts] + [(mx + px, v0 + py, pz - 0.2) for px, py, pz in pts]
                A.add(r, f, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], rng.choice(colours))
        A.box(r, f, (0, 0.15, -0.2), (2 * E - 0.2, 0.4, 0.5), TIMBER)
    # hips and ridge
    rl = W2 - D2
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.beam(m, (sx * W2, sy * D2, ze + 0.25), (sx * rl, 0, zr + 0.3), 0.7, 0.55, colours[-1], (sx, sy, 0.0), r)
    if rl > 0.1:
        A.box(r, m, (0, 0, zr + 0.35), (2 * rl + 0.6, 0.9, 0.6), colours[-1])
    for sx in ((-1, 1) if rl > 0.1 else (0,)):
        A.box(r, m, (sx * rl, 0, zr + 1.0), (0.45, 0.45, 1.4), GOLD)
    return zr


def lean_roof(x, y_eave, w, run, z0, rise, yaw=0.0):
    """A single pitch: eave along local x at y_eave (rising towards +y in the turned frame)."""
    slope_roof(wf(x, y_eave, 0, yaw), w, run, z0, rise, A.roofc, 2.5)


def stack(x0, y0, x1, y1, z0, z1, pots=2):
    """A coursed chimney stack (no bevels), a cap and pots."""
    A.use("Stone_Chimney")
    A.box(A.stonework, M, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0 - 0.4, y1 - y0 - 0.4, z1 - z0), CORE_C)
    o = rect(x0, y0, x1, y1)
    for i in range(4):
        F = Face(o[i], o[(i + 1) % 4])
        a, b = (-F.L / 2, F.L / 2) if i % 2 == 0 else (-F.L / 2 + 0.55, F.L / 2 - 0.55)
        masonry(F.f, a, b, z0 + 0.03 * (i % 2), z1 - 0.03 * (i % 2), thick=0.75, big=1.9, courses=(1.0, 1.25), colours=LIME + LIMED, bevel=0.0, out_max=0.08)
    extrude(A.stonework, M, offset(o, 0.75), "z", z1, z1 + 0.6, TRIM[0])
    extrude(A.stonework, M, offset(o, 0.35), "z", z1 + 0.6, z1 + 0.95, TRIM[1])
    for s in ((-1, 1) if pots == 2 else (0,)):
        cx, cy = (x0 + x1) / 2 + s * (x1 - x0) * 0.22, (y0 + y1) / 2
        A.tube(A.roof, M, cx, cy, z1 + 0.95, z1 + 2.2, 0.55, 0.45, TERRA[s % 3], 8)


# -- outside dressing ----------------------------------------------------------------------------------------------------
def awning(x, y_face, z, w, depth=2.6, drop=1.6):
    """A striped canvas awning on iron arms over a shop window."""
    f = wf(x, y_face, z)
    n = max(4, int(w / 1.1))
    for k in range(n):
        u = -w / 2 + (k + 0.5) * w / n
        A.beam(f, (u, -0.1, 0.0), (u, -depth, -drop), w / n - 0.02, 0.2, STRIPES[k % 2], (0, 0, 1), A.props)
        A.box(A.props, f, (u, -depth - 0.05, -drop - 0.45), (w / n - 0.06, 0.12, 0.8), STRIPES[k % 2])
    A.box(A.props, f, (0, -0.15, 0.25), (w + 0.4, 0.3, 0.4), IRON)
    for s in (-1, 1):
        A.beam(f, (s * (w / 2 - 0.2), -0.1, -1.6), (s * (w / 2 - 0.2), -depth + 0.1, -drop - 0.1), 0.2, 0.2, IRON, (1, 0, 0), A.props)


def lamp(x, y_face, z, out=1.0):
    """A wall lantern on an iron bracket, the bracket on the wall face at y_face (out of the wall towards -y)."""
    f = wf(x, y_face, z)
    A.box(A.props, f, (0, -0.2, 0.4), (0.7, 0.4, 2.0), IRON)
    A.beam(f, (0, -0.2, 1.2), (0, -1.2 - out, 1.2), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    A.beam(f, (0, -0.2, -0.3), (0, -0.9 - out, 1.1), 0.2, 0.2, IRON, (1, 0, 0), A.props)
    if A.kind == "brown" or rng.random() < 0.5:
        lantern(f, 0, -1.2 - out, 1.0, 0.6)
    else:
        mana_lantern(f, 0, -1.2 - out, 1.15, 0.5, hang=True)


def flowerbox(x, y_face, z, w):
    flower_box(wf(0, y_face, 0), x, z, w, 0.0)


def swords_banner(x, y_face, z, w=2.6, h=4.6, tag="Swords"):
    """A red banner on an iron pole out of the wall with two crossed blades over it (orange swordsmen houses)."""
    banner(tag, wf(0, y_face - 0.45, 0), x, 0, z, w, h, WINE)
    f = wf(x, y_face - 0.68, z - h * 0.42)
    for s in (-1, 1):
        A.box(A.props, f, (0, 0, 0), (0.3, 0.1, h * 0.62), BLADE, 0.0, Matrix.Rotation(s * 0.6, 3, "Y"))
        A.box(A.props, f, (s * 0.62 * math.sin(0.6) * h * 0.31, -0.02, -math.cos(0.6) * h * 0.31 + 0.05), (0.9, 0.12, 0.2), GOLD, 0.0, Matrix.Rotation(s * 0.6, 3, "Y"))


def vendor_banner(x, y_face, z, w=2.4, h=4.0, colour=None, tag="Vendor"):
    banner(tag, wf(0, y_face - 0.45, 0), x, 0, z, w, h, colour or GOLD)


def marks_allowed():
    return A.kind != "brown"


def yard_bits(x, y, n=3):
    """A few barrels, crates and a sack near a wall."""
    for k in range(n):
        r = rng.random()
        if r < 0.4:
            barrel(x + k * 2.5, y, 0.0, 1.0, 2.6)
        elif r < 0.75:
            crate(x + k * 2.5, y, 0.0, 2.0, rng.uniform(-0.3, 0.3))
        else:
            bag(x + k * 2.5, y, 0.0, 0.9)


# -- interiors -----------------------------------------------------------------------------------------------------------
WALLS = {"back": (0.0, (0, -1), (1, 0)), "left": (PI / 2, (1, 0), (0, 1)), "right": (-PI / 2, (-1, 0), (0, -1)), "front": (PI, (0, 1), (-1, 0))}


class Room:
    """A ground floor room (inner faces rx0..rx1, ry0..ry1) that hands out free spots for furniture and keeps a clear
    path from the door to the middle of the room."""

    def __init__(self, x0, y0, x1, y1, fl, ceil, door_x, door_w):
        self.x0, self.y0, self.x1, self.y1, self.fl, self.ceil = x0, y0, x1, y1, fl, ceil
        self.busy = []
        self.keep = [(door_x - max(2.6, door_w / 2 + 0.6), y0 - 0.5, door_x + max(2.6, door_w / 2 + 0.6), y0 + min(6.5, (y1 - y0) * 0.5))]
        self.door_x = door_x

    def free(self, r, pad=0.35):
        x0, y0, x1, y1 = r
        if x0 < self.x0 - 0.01 or x1 > self.x1 + 0.01 or y0 < self.y0 - 0.01 or y1 > self.y1 + 0.01:
            return False
        for b in self.busy:
            if x0 < b[2] + pad and x1 > b[0] - pad and y0 < b[3] + pad and y1 > b[1] - pad:
                return False
        for b in self.keep:
            if x0 < b[2] and x1 > b[0] and y0 < b[3] and y1 > b[1]:
                return False
        return True

    def wall_spot(self, width, depth, prefer=("back", "left", "right", "front"), step=0.5, centre=None):
        """The first free place against a wall: returns (wall, x, y on the wall line, yaw) or None."""
        for wname in prefer:
            yaw, inw, along = WALLS[wname]
            if wname in ("back", "front"):
                lo, hi = self.x0 + width / 2 + 0.1, self.x1 - width / 2 - 0.1
            else:
                lo, hi = self.y0 + width / 2 + 0.1, self.y1 - width / 2 - 0.1
            if hi < lo:
                continue
            mid = centre if centre is not None and lo <= centre <= hi else (lo + hi) / 2
            cands = sorted({lo, hi, mid} | {lo + k * step for k in range(int((hi - lo) / step) + 1)}, key=lambda v: abs(v - mid))
            for p in cands:
                if wname == "back":
                    r = (p - width / 2, self.y1 - depth, p + width / 2, self.y1)
                    pt = (p, self.y1)
                elif wname == "front":
                    r = (p - width / 2, self.y0, p + width / 2, self.y0 + depth)
                    pt = (p, self.y0)
                elif wname == "left":
                    r = (self.x0, p - width / 2, self.x0 + depth, p + width / 2)
                    pt = (self.x0, p)
                else:
                    r = (self.x1 - depth, p - width / 2, self.x1, p + width / 2)
                    pt = (self.x1, p)
                if self.free(r):
                    self.busy.append(r)
                    return wname, pt[0], pt[1], yaw
        return None

    def open_spot(self, w, d, near=None):
        """The free rectangle nearest `near` (default the middle of the room) for a free-standing piece."""
        near = near or ((self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2 + 1.0)
        best = None
        x = self.x0 + w / 2
        while x <= self.x1 - w / 2 + 1e-6:
            y = self.y0 + d / 2
            while y <= self.y1 - d / 2 + 1e-6:
                r = (x - w / 2, y - d / 2, x + w / 2, y + d / 2)
                if self.free(r, 0.6):
                    dist = math.hypot(x - near[0], y - near[1])
                    if not best or dist < best[0]:
                        best = (dist, x, y, r)
                y += 0.5
            x += 0.5
        if best:
            self.busy.append(best[3])
            return best[1], best[2]
        return None

    def at(self, wname, x, y, out):
        """A point `out` studs into the room from a wall point."""
        _, inw, _ = WALLS[wname]
        return x + inw[0] * out, y + inw[1] * out


def furnish(R, style="home", hearth_pref=("back", "left", "right"), beds=1, with_kitchen=True, extra=()):
    """Furnish a ground floor room: hearth, beds, a dining table with chairs, a kitchen run, storage, a rug, a light,
    wall shelves and 2 to 4 NPC standing spots. Everything that does not fit is skipped, the door path stays clear."""
    fl = R.fl
    rw = R.x1 - R.x0
    hw = 5.6 if rw >= 12 else 4.6
    placed = {}
    s = R.wall_spot(hw + 1.6, 3.9, hearth_pref)
    if s:
        wname, x, y, yaw = s
        hearth(wf(x, y, fl, yaw), 0.0, 0.0, hw, 6.4, R.ceil - fl, swords=marks_allowed() and rng.random() < 0.7 and R.ceil - fl > 13.5)
        placed["hearth"] = s
        A.hearth_at = (wname, x, y)
    bed_l, bed_w = (8.0, 4.6) if rw >= 11 else (7.4, 4.2)
    for k in range(beds):
        s = R.wall_spot(bed_w + 0.6, bed_l + 0.6, ("left", "right", "back") if k == 0 else ("right", "back", "left"))
        if not s:
            s2 = R.wall_spot(bed_l + 0.6, bed_w + 0.6, ("back", "left", "right"))
            if s2:
                wname, x, y, yaw = s2
                cx, cy = R.at(wname, x, y, bed_w / 2 + 0.3)
                bed(cx, cy, fl, yaw + PI / 2, bed_w, bed_l, rng.choice([NAVY, WINE, TEAL[2], hexc(CITY_TIMBER[2])]))
            continue
        wname, x, y, yaw = s
        cx, cy = R.at(wname, x, y, bed_l / 2 + 0.3)
        bed(cx, cy, fl, yaw, bed_w, bed_l, rng.choice([NAVY, WINE, TEAL[2], hexc(CITY_TIMBER[2])]))
        if rng.random() < 0.7:
            s = R.wall_spot(3.6, 2.4, (wname,), centre=None)
            if s:
                chest(*R.at(s[0], s[1], s[2], 1.2), fl, s[3])
    if style == "shop":
        s = R.wall_spot(min(rw - 2.0, 10.0), 3.4, ("back",))
        if s:
            wname, x, y, yaw = s
            L = min(rw - 2.0, 10.0)
            shelf_rack(wf(x, y, fl, yaw), 0.0, L - 0.6, 2.4, 4, 1.4, 2.1, ("jar", "box", "book", "plate"))
        sp = R.open_spot(min(rw - 3.0, 8.0) + 1.0, 4.2, ((R.x0 + R.x1) / 2, R.y0 + (R.y1 - R.y0) * 0.55))
        if sp:
            counter(sp[0], sp[1], min(rw - 3.0, 8.0), 2.6, fl, 0.0, 4.0)
            npc(sp[0], sp[1] + 2.6, fl)
            for k in range(3):
                A.tube(A.props, M, sp[0] - 2.0 + k * 1.6, sp[1], fl + 4.0, fl + 4.9, 0.4, 0.3, rng.choice([TEAL[2], GOLD, WINE, LIMED[0]]), 8)
            mana_lantern(M, sp[0] + min(rw - 3.0, 8.0) / 2 - 0.8, sp[1], fl + 4.0, 0.5, stand=True)
    elif style == "barrack":
        for k in range(2):
            s = R.wall_spot(4.6, 8.6, ("left", "right"))
            if s:
                wname, x, y, yaw = s
                cx, cy = R.at(wname, x, y, 4.3)
                bunk_bed(cx, cy, fl, yaw)
        s = R.wall_spot(7.0, 1.4, ("back", "right", "left"))
        if s:
            weapon_wall(wf(s[1], s[2], fl, s[3]), -3.4, 3.4, 4.6, 10.0, "sasx")
        sp = R.open_spot(3.2, 3.2)
        if sp:
            armour_stand(sp[0], sp[1], fl, rng.uniform(-0.4, 0.4) + PI)
    sp = R.open_spot(8.6 if rw >= 12 else 7.0, 7.6 if rw >= 12 else 6.8)
    if sp:
        tx, ty = sp
        tw = 5.0 if rw >= 12 else 3.8
        table(tx, ty, fl, tw, 3.0, 0.0, 3.2, rng.choice([LINEN, None, WINE]))
        for k, sx in enumerate((-1, 1) if rw >= 12 else (0,)):
            chair(tx + sx * tw / 4, ty + 2.6, fl, 0.0)
            chair(tx + sx * tw / 4 + (0.3 if k else -0.3), ty - 2.6, fl, PI)
        for k in range(3):
            A.tube(A.props, M, tx - 1.2 + k * 1.2, ty + 0.3 * (k % 2), fl + 3.2, fl + 3.4 + 0.5 * (k == 1), 0.45, 0.4, (TRIM[0], TEAL[2], LIGHTWOOD)[k], 8)
        npc(tx + tw / 2 + 1.4, ty, fl)
    if with_kitchen and style != "barrack":
        s = R.wall_spot(6.6, 3.2, ("right", "left", "back", "front"))
        if s:
            kitchen(wf(s[1], s[2], fl, s[3]), -3.2, 3.2, fl, upper=R.ceil - fl > 9)
    if rng.random() < 0.7:
        s = R.wall_spot(3.2, 3.2, ("left", "right", "back"))
        if s and "hearth" in placed:
            cx, cy = R.at(s[0], s[1], s[2], 1.6)
            armchair(cx, cy, fl, s[3], rng.choice([WINE, NAVY, TEAL[2]]))
    s = R.wall_spot(4.6, 2.4, ("right", "left", "back"))
    if s:
        if rng.random() < 0.5:
            wardrobe(*R.at(s[0], s[1], s[2], 1.2), fl, s[3])
        else:
            cx, cy = R.at(s[0], s[1], s[2], 1.3)
            barrel(cx - 1.0 * math.cos(s[3]), cy - 1.0 * math.sin(s[3]), fl, 1.0, 2.6)
            crate(cx + 1.2 * math.cos(s[3]), cy + 1.2 * math.sin(s[3]), fl, 2.0, s[3])
    # wall shelves above head height, a rug, a hanging light and NPC spots
    for wname in ("left", "right"):
        if rng.random() < 0.6:
            yaw, inw, along = WALLS[wname]
            x = R.x0 if wname == "left" else R.x1
            y = R.y0 + (R.y1 - R.y0) * rng.uniform(0.3, 0.6)
            shelf_rack(wf(x, y, fl, yaw), 0.0, 3.6, 8.2, 2, 1.1, 1.9)
    cx, cy = (R.x0 + R.x1) / 2, (R.y0 + R.y1) / 2
    rug(R.door_x, R.y0 + 3.4, min(4.2, rw - 2), 3.6, rng.choice([WINE, NAVY, TEAL[2]]), GOLD, fl)
    if R.ceil - fl > 10:
        if rng.random() < 0.5 or A.kind == "brown":
            chandelier(cx, cy, R.ceil - 3.6, R.ceil - 0.9, 1.6, 6)
        else:
            A.box(A.props, M, (cx, cy, R.ceil - 1.6), (0.2, 0.2, 1.6), IRON)
            mana_lantern(M, cx, cy, R.ceil - 1.6, 0.7, hang=True)
    n = 0
    for pt in ((R.door_x, R.y0 + 4.2), (cx + rng.uniform(-1, 1), cy), ((R.x0 + cx) / 2, (R.y1 + cy) / 2)):
        if R.free((pt[0] - 0.25, pt[1] - 0.25, pt[0] + 0.25, pt[1] + 0.25), 0.4) or n == 0:
            npc(pt[0], pt[1], fl)
            n += 1


def bunk_bed(x, y, z, yaw):
    """Two bunks on oak posts with a ladder: each tier is its own Bed mesh."""
    f = wf(x, y, z, yaw)
    for tier, h in enumerate((1.2, 5.4)):
        g = A.piece("Bed")
        A.box(g, f, (0, 0, h), (4.0, 8.0, 0.5), OAK2)
        A.box(g, f, (0, 0.1, h + 0.55), (3.6, 7.4, 0.6), LINEN)
        A.box(g, f, (0, -1.0, h + 0.9), (3.7, 5.0, 0.2), WINE if tier else NAVY)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.R["Body_Interior"], f, (sx * 1.85, sy * 3.85, 3.6), (0.45, 0.45, 7.2), OAK)
    for k in range(4):
        A.box(A.props, f, (2.15, -2.4, 1.4 + k * 1.3), (0.25, 1.4, 0.25), LIGHTWOOD)


def _overlap2d(P, Q):
    """Area shared by two 2D triangles (clip P by Q), so touching corners do not count as overlap."""
    def ar(poly):
        return 0.5 * sum(poly[i - 1].x * poly[i].y - poly[i].x * poly[i - 1].y for i in range(len(poly)))
    out = list(P)
    Q = list(Q) if ar(Q) > 0 else list(Q)[::-1]
    for i in range(3):
        a, b = Q[i - 1], Q[i]
        inp, out = out, []
        if not inp:
            return 0.0
        side = lambda q: (b.x - a.x) * (q.y - a.y) - (b.y - a.y) * (q.x - a.x)  # noqa: E731
        for j in range(len(inp)):
            cur, prev = inp[j], inp[j - 1]
            sc, sp = side(cur), side(prev)
            if sc >= 0:
                if sp < 0:
                    out.append(prev + (cur - prev) * (sp / (sp - sc)))
                out.append(cur)
            elif sp >= 0:
                out.append(prev + (cur - prev) * (sp / (sp - sc)))
    return abs(ar(out)) if len(out) >= 3 else 0.0


def trifix(passes=12, gap=0.08):
    """Last pass at triangle level, matching zcheck_set: triangulate every mesh, then push the smaller of any two
    same-facing coplanar overlapping triangles out along its normal (quads that are slightly bent escape facefix)."""
    import bmesh
    from mathutils.geometry import intersect_tri_tri_2d
    groups = [g for _, g in A.groups()]
    for g in groups:
        bmesh.ops.triangulate(g.bm, faces=g.bm.faces[:])
        g.bm.normal_update()
    hist = {}
    for step in range(passes):
        faces = [f for g in groups for f in g.bm.faces if f.calc_area() > 0.003]
        isl, isize, members = {}, {}, {}
        for gi, g in enumerate(groups):
            g.bm.verts.index_update()
            parent = list(range(len(g.bm.verts)))

            def root(i):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i
            for e in g.bm.edges:
                ra, rb = root(e.verts[0].index), root(e.verts[1].index)
                if ra != rb:
                    parent[ra] = rb
            for v in g.bm.verts:
                members.setdefault((gi, root(v.index)), []).append(v)
            for f in g.bm.faces:
                k = (gi, root(f.verts[0].index))
                isl[f] = k
                isize[k] = isize.get(k, 0.0) + f.calc_area()
        buckets = {}
        for k, f in enumerate(faces):
            n = f.normal
            buckets.setdefault((round(n.x * 20), round(n.y * 20), round(n.z * 20), math.floor(n.dot(f.verts[0].co) / 0.05)), []).append(k)
        moved, hits = set(), 0
        for key, items in buckets.items():
            group = items + buckets.get(key[:3] + (key[3] + 1,), [])
            if len(group) < 2:
                continue
            n0 = faces[group[0]].normal.copy()
            u = n0.orthogonal().normalized()
            w = n0.cross(u)
            flat = []
            for k in group:
                f = faces[k]
                pts = [Vector((v.co.dot(u), v.co.dot(w))) for v in f.verts]
                flat.append((f, pts, Vector((min(p.x for p in pts), min(p.y for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts)))))
            for i in range(len(flat)):
                for j in range(i + 1, len(flat)):
                    a, b = flat[i], flat[j]
                    fa, fb = a[0], b[0]
                    if fa in moved or fb in moved or fa.normal.dot(fb.normal) < 0.99:
                        continue
                    if max(abs(fa.normal.dot(v.co - fa.verts[0].co)) for v in fb.verts) > 0.035:
                        continue
                    if a[2].x >= b[3].x or b[2].x >= a[3].x or a[2].y >= b[3].y or b[2].y >= a[3].y:
                        continue
                    if len(set(fa.verts) & set(fb.verts)) >= 2:
                        continue
                    if not intersect_tri_tri_2d(*a[1], *b[1]) or _overlap2d(a[1], b[1]) < 0.003:
                        continue
                    if isl[fa] != isl[fb] and step < 4:
                        sm, bg = (fa, fb) if isize[isl[fa]] <= isize[isl[fb]] else (fb, fa)
                        verts, whole = members[isl[sm]], True
                    else:
                        sm, bg = (fa, fb) if fa.calc_area() <= fb.calc_area() else (fb, fa)
                        verts, whole = list(sm.verts), False
                    def need(c):
                        return max(c.normal.dot(c.verts[0].co - v.co) for v in sm.verts) / max(0.5, c.normal.dot(sm.normal))
                    sh = need(bg) + gap
                    sp = a[1] if sm is fa else b[1]
                    for c in flat:
                        if c[0] is sm or c[0] is bg or (whole and isl[c[0]] == isl[sm]) or c[0].normal.dot(sm.normal) < 0.99:
                            continue
                        dc = need(c[0])
                        if -0.035 < dc < 0.4 and _overlap2d(sp, c[1]) > 0.003:
                            sh = max(sh, dc + gap)
                    nn = sm.normal.copy()
                    if whole and hist.get(isl[sm]) is not None and hist[isl[sm]].dot(nn) < -0.9:
                        verts, nn = members[isl[bg]], -nn
                        sm = bg
                    elif whole:
                        hist[isl[sm]] = nn.copy()
                    for v in verts:
                        v.co += nn * sh
                    if False:
                        print("  TRIDBG", whole, isl[sm], isl[bg], round(sh, 3), [[round(c, 2) for c in v.co] for v in sm.verts], [[round(c, 2) for c in v.co] for v in bg.verts], [round(c, 3) for c in sm.normal], [round(c, 3) for c in bg.normal])
                    if whole:
                        moved.update(f for f in faces if isl[f] == isl[sm])
                    else:
                        moved.add(sm)
                    hits += 1
        for g in groups:
            g.bm.normal_update()
        print(A.name, "trifix pass", step, "moved", hits)
        if not hits:
            return
