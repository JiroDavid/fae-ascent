"""The Magic Academy of the City of Aster (east side, job M), in TRUE WORLD COORDINATES: one FBX (out/magicacad.fbx), insert at
the world origin. Built from Jiro's design sheet (NEW/academies_design_sheet.png, left half) and the east side targets.
Local frame: origin at the compound centre (Blender 294.0, 107.8) on the terrace floor (world z 137.6), turned -22 degrees,
the main gate towards local -Y (Main Street side). Plan (local studs, square 158 x 158):
  curtain wall with four round teal-capped corner towers, a gatehouse with twin spired turrets and an iron gate (front, -Y)
  entry courtyard behind the gate closed by a decorative gateway (pinnacled piers, an iron arch with a star)
  grand courtyard: an enchanted fountain with a sword monument, four formal parterres with small fountains, blade lanterns
  dormitory cloisters: arcaded wings along the west and east walls (west: two dormitories and a common room with a drinks
  counter; east: a dormitory and the alchemy and potions classroom)
  back row: the cathedral lecture hall with twin spires (west), the Great Hall with the celestial clock tower and its golden
  armillary sphere (centre), the Library of Arcana (east) and the teal-domed observatory with its orrery (north-east)
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  MagicAcad_Stone_*  MagicAcad_Body_*      collide   walls, towers, floors, steps, terrace, linings, hedges, trunks, roof cores
  MagicAcad_Roof*  MagicAcad_Props*  MagicAcad_Glow*   no collide (Props_Floating / Glow_Floating: floating books and lanterns)
  MagicAcad_Props_<name>_Banner   blue star-and-crystal banners, separate so they can be swapped
  MagicAcad_Seat_<n>  MagicAcad_Bed_<n>  MagicAcad_Counter_<n>  MagicAcad_NPC_<n> (0.5 stud markers, no collide)
Colours come only from city_palette.py."""
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
sys.stdout = open(ART + r"\out\magicacad_build.log", "w", buffering=1)
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())
exec(open(ART + r"\magicacad_lib.py").read(), globals())

_masonry = masonry
_quoins = quoins


def quoins(v, n1, n2, base, z1, long=3.4, short=2.2, p=2.05, colours=None):
    # shorter legs: the long leg of the house quoin reaches through these walls and shows inside the halls
    _quoins(v, n1, n2, base, z1, min(long, 1.6), min(short, 1.0), p, colours)
SS = 1.65          # larger dressed stones keep the whole compound inside the 400k triangle budget


def masonry(f, x0, x1, z0, z1, holes=(), thick=1.7, big=3.0, courses=(1.5, 1.75, 2.0, 2.25), **kw):
    # bevel only where it reads: round towers (already faceted) and dorm backs hidden by the curtain get plain stones
    lp = M.inverted() @ f.translation
    if sys._getframe(1).f_code.co_name == "round_walls" or (abs(abs(lp.x) - 67.0) < 1.5 and -60 < lp.y < 0):
        kw["bevel"] = 0.0
    FRONT[0] = f.to_3x3() @ Vector((0.0, -1.0, 0.0))
    try:
        _masonry(f, x0, x1, z0, z1, holes, thick=thick, big=big * SS, courses=tuple(c * SS for c in courses), **kw)
    finally:
        FRONT[0] = None

CX, CY, FZ, YAW = 294.0, 107.8, 137.6, math.radians(-22.0)
M = frame(CX, CY, FZ, YAW)
A = Acad("MagicAcad")
BUILT.append(A)
rng.seed(4242)

ZB = -5.8          # terrace footing (lowest ground under the compound is local -4.3)
H = 79.0           # half side of the compound
WI = 71.0          # inner face line of the curtain wall (stones from 70.75 to 76)
WT = 20.0          # curtain wall walk height
FB = 1.5           # building floors
SKIP = []          # rectangles (x0, y0, x1, y1) the courtyard paving leaves out


def part(key):
    """Send the shared wall helpers (which write to Stone_Walls) into this building's own Stone mesh."""
    A.R["Stone_Walls"] = A.R[key]
    A.use(key)


def _groups():
    seen, out = set(), []
    for r in A.R.values():
        if id(r) in seen:
            continue
        seen.add(id(r))
        out += [(g.name, g) for g in r.parts]
    return out + [(g.name, g) for g in A.extra]


A.groups = _groups
WALLS_ROLL = A.R["Stone_Walls"]


def outer_face(F, thick):
    return F.f @ frame(0, -(thick - 0.25), 0)


def face_out(F, thick):
    """A face frame shifted so the house helpers (rune plaques, wall lanterns, made for 1.2 walls) sit on a thicker wall."""
    return F.f @ frame(0, -(thick - 1.2), 0)


def rotunda(cx, cy, r, z0, z1, n, thick, holes):
    """Coursed round walls with no core (an enterable rotunda) and a plaster lining with the holes cut."""
    A.use("Stone_Obs")
    poly = [(cx + (r - 0.8) * math.cos(2 * PI * (i + 0.5) / n), cy + (r - 0.8) * math.sin(2 * PI * (i + 0.5) / n)) for i in range(n)]
    for i in range(n):
        F = Face(poly[i], poly[(i + 1) % n])
        masonry(F.f, -F.L / 2 - 0.25, F.L / 2 + 0.25, z0 + 0.06 * (i % 2), z1 - 0.06 * (i % 2), holes.get(i, []), thick=thick,
                big=2.8, courses=(1.75, 2.0, 2.25), colours=LIME, out_max=0.15)
        holed_wall(A.R["Body_Interior"], F.f, -F.L / 2 + 0.6, F.L / 2 - 0.6, 0.35, 0.85, z0 + 0.4, z1 - 0.4,
                   [(h[0] - 0.1, h[1] + 0.1, h[2], h[3] + 0.1) for h in holes.get(i, [])], PLASTER_IN)
    return poly


def floor_slab(OUT, thick, fl, colours=None, size=4.0, pattern="check"):
    """Footing under a building and a tiled floor with its top at fl."""
    A.use("Stone_Base")
    xs, ys = [p[0] for p in OUT], [p[1] for p in OUT]
    extrude(A.stonework, M, offset(OUT, thick - 0.3), "z", -1.0, fl - 0.38, LIMED[0])
    tiles(A.R["Stone_Base"], min(xs) - 0.2, max(xs) + 0.2, min(ys) - 0.2, max(ys) + 0.2, size, fl, colours or [TRIM[0], LIMED[1]], 0.36, (), pattern)
    SKIP.append((min(xs) - thick + 1.0, min(ys) - thick + 1.0, max(xs) + thick - 1.0, max(ys) + thick - 1.0))


def ceiling(OUT, z, inset=0.6):
    xs, ys = [p[0] for p in OUT], [p[1] for p in OUT]
    A.box(A.R["Body_Interior"], M, ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, z + 0.35), (max(xs) - min(xs) - 2 * inset, max(ys) - min(ys) - 2 * inset, 0.7), PLASTER_IN)


def steps_down(x, y_edge, w, top, n=3, tread=1.8, direction=(0, -1), zb=-1.0):
    """Stone steps from a door at height top down to the courtyard paving (0)."""
    A.use("Stone_Base")
    dx, dy = direction
    for k in range(n):
        t = top - 0.02 - (k + 1) * top / (n + 1)
        c = (x + dx * (k + 0.5) * tread, y_edge + dy * (k + 0.5) * tread)
        size = (w + 0.6 * k, tread + 0.02, t - zb) if dx == 0 else (tread + 0.02, w + 0.6 * k, t - zb)
        A.box(A.stonework, M, (c[0], c[1], (t + zb) / 2), size, TRIM[k % 2] if k % 2 else LIMED[0], 0.08)


def wall_frame(x, y, z, side):
    """A frame on an inner wall face with -y into the room. side: the wall the frame sits on ('w', 'e', 's', 'n')."""
    return wf(x, y, z, {"w": PI / 2, "e": -PI / 2, "s": PI, "n": 0.0}[side])


def buttress(F, x, thick, z0, z1, out=2.6, wid=2.6, pin=True):
    f = outer_face(F, thick)
    A.box(A.stonework, f, (x, -out / 2 + 0.3, (z0 + z1) / 2), (wid, out + 0.6, z1 - z0), rng.choice(LIME), 0.1)
    A.box(A.stonework, f, (x, -out / 2 + 0.1, z1 - 4.0), (wid + 0.6, out + 0.9, 0.7), TRIM[0])
    A.box(A.stonework, f, (x, -out + 0.2, z0 + 3.0), (wid + 0.8, 1.2, 6.0), LIMED[0], 0.1)
    if pin:
        p = f @ Vector((x, -out / 2 + 0.3, z1))
        q = M.inverted() @ p
        pinnacle(q.x, q.y, z1, 0.9, 7.0)


# =========================================================================================================================
# THE TERRACE: a coursed retaining plinth from the ground to the floor, a coping round the edge, steps at the gate
# =========================================================================================================================
def terrace():
    part("Stone_Base")
    SQ = rect(-H, -H, H, H)
    A.box(A.stonework, M, (0, 0, (ZB - 0.4) / 2), (2 * H - 0.6, 2 * H - 0.6, -0.4 - ZB), CORE_C)
    for i in range(4):
        F = Face(SQ[i], SQ[(i + 1) % 4])
        hl = [(-6.8, 6.8, ZB, 1.0)] if i == 0 else []
        masonry(F.f, -F.L / 2, F.L / 2, ZB + 0.04 * (i % 2), -0.05, hl, thick=1.6, big=4.2, courses=(1.25, 1.5, 1.75), colours=LIMED + LIME[:2], out_max=0.12)
    ring(A.stonework, SQ, -4.6, 0.55, -0.05, 0.3, TRIM, skip=())
    # gate steps out to the street (ground there is about local -1.4)
    for k in range(4):
        t = -0.05 - (k + 1) * 0.42
        A.box(A.stonework, M, (0, -H - 0.9 - k * 1.7, (t + ZB) / 2), (13.0 + 1.0 * k, 1.72, t - ZB), TRIM[k % 2], 0.08)
    for s in (-1, 1):
        A.box(A.stonework, M, (s * 7.6, -H - 3.6, (1.4 + ZB) / 2), (1.6, 7.2, 1.4 - ZB), LIME[2], 0.1)
        A.box(A.stonework, M, (s * 7.6, -H - 3.6, 1.6), (2.0, 7.6, 0.4), TRIM[0])
        mana_lantern(M, s * 7.6, -H - 6.2, 1.8, 0.7, stand=True)


# =========================================================================================================================
# THE CURTAIN WALL: coursed, buttressed, crenellated; rune bands near the gate; four round corner towers with teal spires
# =========================================================================================================================
def curtain():
    part("Stone_Wall")
    T = 5.0
    runs = [((-62, -WI), (-17, -WI)), ((17, -WI), (62, -WI)), ((WI, -62), (WI, 62)), ((62, WI), (-62, WI)), ((-WI, 62), (-WI, -62))]
    for a, b in runs:
        F = Face(a, b)
        masonry(F.f, -F.L / 2, F.L / 2, -0.4, 9.0, thick=T, big=4.6, courses=(2.0, 2.25, 2.5), colours=LIME, bevel=0.1, out_max=0.15)
        masonry(F.f, -F.L / 2, F.L / 2, 9.0, WT, thick=T, big=4.8, courses=(2.25, 2.5), colours=LIME, bevel=0.0, out_max=0.15)
        f = outer_face(F, T)
        A.box(A.stonework, f, (0, -0.35, 11.2), (F.L, 1.0, 0.8), TRIM[0])
        A.box(A.stonework, F.f, (0, -T / 2 + 0.25, WT + 0.3), (F.L + 0.2, T + 0.5, 0.6), TRIM[1])
        A.box(A.stonework, f, (0, -0.7, WT + 0.2), (F.L + 0.4, 1.4, 1.2), TRIM[0])
        k = int(F.L // 4.6)
        for q in range(k):
            x = -F.L / 2 + (q + 0.5) * F.L / k
            A.box(A.stonework, f, (x, -0.1, WT + 2.0 + 0.04 * (q % 2)), (2.8, 1.4, 2.6), rng.choice(LIME), 0.08)
        n = max(2, round(F.L / 15))
        for q in range(1, n):
            x = -F.L / 2 + q * F.L / n
            A.box(A.stonework, f, (x, -0.9, (ZB + 16.0) / 2), (2.6, 2.0, 16.0 - ZB), rng.choice(LIME), 0.1)
            A.box(A.stonework, f, (x, -1.0, 16.3), (3.0, 2.2, 0.6), TRIM[0])
            A.box(A.stonework, f, (x, -0.8, 2.0), (3.4, 2.6, 4.0), LIMED[0], 0.1)
        wall_rune_band(type("X", (), {"f": f})(), -F.L / 2 + 3, F.L / 2 - 3, 13.0, max(4, int(F.L / 6)))
        if abs(a[1] - b[1]) < 1:
            k = max(1, int(F.L / 22))
            for q in range(k):
                x = -F.L / 2 + (q + 0.5) * F.L / k
                wall_lantern(F.f @ Matrix.Rotation(PI, 4, "Z") @ frame(0, 1.7, 0), -x, 7.5, 3.2)
    part("Stone_Towers")
    for sx in (-1, 1):
        for sy in (-1, 1):
            corner_tower(sx * 70.0, sy * 70.0, sx, sy)


def corner_tower(cx, cy, sx, sy):
    r, TT = 8.6, 36.0
    A.use("Stone_Towers")
    A.tube(A.stonework, M, cx, cy, ZB, 2.5, r + 1.2, r + 0.6, LIMED[0], 20)
    holes = {}
    for i in range(16):
        nx_, ny_ = math.cos(2 * PI * (i + 1) / 16), math.sin(2 * PI * (i + 1) / 16)
        if nx_ * sx + ny_ * sy > 0.2:
            holes[i] = [(-0.55, 0.55, 8.0, 11.0), (-0.7, 0.7, 18.0, 22.5), (-0.7, 0.7, 26.5, 30.5)]
    poly = round_walls(cx, cy, r, 2.5, TT, 16, 1.4, holes)
    for i, hl in holes.items():
        F = Face(poly[i], poly[(i + 1) % 16])
        for (_, _, z0, z1) in hl:
            extrude(A.glow, F.f, [(-0.5, z0), (0.5, z0), (0.5, z1 - 0.5), (0, z1), (-0.5, z1 - 0.5)], "y", -0.5, -0.3, GLOW)
            A.box(A.stonework, F.f, (0, -0.95, z0 - 0.25), (1.8, 1.0, 0.5), TRIM[1])
    for z in (12.5, 24.5):
        A.tube(A.stonework, M, cx, cy, z, z + 0.8, r + 0.35, r + 0.35, TRIM[0], 20)
    # rune ring and corbelled parapet
    for k in range(24):
        t = 2 * PI * (k + 0.5) / 24
        A.box(A.glow, M, (cx + math.cos(t) * (r + 0.42), cy + math.sin(t) * (r + 0.42), 15.0 + 0.3 * (k % 2)), (0.5, 0.12, 0.9), MANA, 0.0,
              Matrix.Rotation(t + PI / 2, 3, "Z") @ Matrix.Rotation(0.4 * (1 if k % 2 else -1), 3, "Y"))
        A.box(A.stonework, M, (cx + math.cos(t) * (r + 0.6), cy + math.sin(t) * (r + 0.6), TT - 2.0), (1.4, 1.0, 2.2), TRIM[k % 2], 0.06,
              Matrix.Rotation(t, 3, "Z"))
    A.tube(A.stonework, M, cx, cy, TT - 0.8, TT + 1.6, r + 1.3, r + 1.3, LIME[2], 20)
    A.tube(A.stonework, M, cx, cy, TT + 1.6, TT + 2.1, r + 1.6, r + 1.6, TRIM[0], 20)
    for k in range(14):
        t = 2 * PI * (k + 0.5) / 14
        A.box(A.stonework, M, (cx + math.cos(t) * (r + 1.0), cy + math.sin(t) * (r + 1.0), TT + 3.1), (1.6, 1.0, 2.0), rng.choice(LIME), 0.06,
              Matrix.Rotation(t, 3, "Z"))
    A.tube(A.R["Body_Roofs"], M, cx, cy, TT + 1.0, TT + 4.6, r - 0.4, r - 0.4, LIMED[1], 16)
    spire(cx, cy, TT + 4.4, r + 0.6, 26.0, TEAL, 0, lambda t: (1 - t) ** 1.35, 0.0, 2.4)
    # little lucarnes on the spire facing out
    for k in range(4):
        t = 2 * PI * k / 4 + PI / 4
        if math.cos(t) * sx + math.sin(t) * sy < 0:
            continue
        lf = wf(cx + math.cos(t) * (r - 1.6), cy + math.sin(t) * (r - 1.6), TT + 6.0, t - PI / 2)
        A.box(A.roof, lf, (0, 0.6, 1.6), (2.4, 2.6, 3.2), TRIM[1])
        A.box(A.glow, lf, (0, -0.75, 1.5), (1.1, 0.12, 1.8), GLOW)
        extrude(A.roof, lf, [(-1.7, 3.2), (1.7, 3.2), (0, 5.2)], "y", -0.9, 1.9, TEAL[2])


# =========================================================================================================================
# THE GATEHOUSE: a vaulted gate hall with an iron gate, twin spired turrets, a star crest, banners; the decorative gateway
# =========================================================================================================================
def gatehouse():
    part("Stone_Gate")
    T = 2.2
    OUT = rect(-14.0, -76.8, 14.0, -64.2)
    GZ = 30.0
    OPEN = [((0, -76.8), "door", 10.0, 0.0, 10.5, 2.2), ((0, -64.2), "door", 10.0, 0.0, 10.5, 2.2),
            ((-8.5, -76.8), "arch", 2.6, 17.0, 21.0, 1.2), ((8.5, -76.8), "arch", 2.6, 17.0, 21.0, 1.2),
            ((-8.5, -64.2), "arch", 2.6, 17.0, 21.0, 1.2), ((8.5, -64.2), "arch", 2.6, 17.0, 21.0, 1.2)]
    A.box(A.R["Stone_Base"], M, (0, -70.5, -0.5), (28.4, 13.2, 1.0), LIMED[0])
    tiles(A.R["Stone_Base"], -13.6, 13.6, -76.4, -64.6, 3.4, 0.02, [TRIM[0], LIMED[1]], 0.4)
    SKIP.append((-15, -78, 15, -63))
    stone_walls(OUT, OPEN, -0.4, GZ, thick=T, big=4.0, courses=(2.0, 2.25, 2.5))
    cornice(OUT, GZ)
    crenels(OUT, GZ + 0.6, 1.4, 1.2, 2.4, 1.8, 2.2)
    lining(OUT, OPEN, 0.02, 21.0, 0.85, wains=False)
    ceiling(OUT, 21.0, 0.85)
    for yy, face in ((-76.8, PI), (-64.2, 0.0)):
        F = Face((-14, yy), (14, yy)) if face == PI else Face((14, yy), (-14, yy))
        f = outer_face(F, T)
        clock_like_crest(f)
        rune_plaque(face_out(F, T), 0, 17.6, 7.0, 1.4)
        for s in (-1, 1):
            magic_banner(f"Gate{'Out' if face == PI else 'In'}{'W' if s < 0 else 'E'}", f, s * 10.4, -0.6, 14.5, 2.8, 8.0)
            if face == 0.0:
                wall_lantern(face_out(F, T), s * 12.6, 8.5, 3.4)
    # iron gate leaves standing open against the passage walls, a raised portcullis
    for s in (-1, 1):
        g = wf(s * 9.0, -71.0, 0.0, 0.0)
        A.box(A.R["Body_Interior"], g, (0, 0, 0.3), (0.5, 5.0, 0.6), IRON)
        for k in range(6):
            A.box(A.props, g, (0, -2.2 + k * 0.88, 6.5), (0.3, 0.25, 12.6), IRON)
        for z in (2.0, 7.0, 12.4):
            A.box(A.props, g, (0, 0, z), (0.36, 5.2, 0.4), IRON)
        octa(A.props, g, (0, 0, 13.4), 0.5, GOLD)
    for k in range(9):
        A.box(A.props, M, (-4.4 + k * 1.1, -66.0, 18.5), (0.3, 0.6, 5.0), IRON)
    A.box(A.props, M, (0, -66.0, 16.2), (10.4, 0.7, 0.5), IRON)
    # porter's desk and benches in the gate hall
    counter(-10.6, -70.5, 6.0, 2.2, 0.02, PI / 2, 4.0)
    npc(-8.0, -70.5, 0.02)
    npc(9.5, -67.5, 0.02)
    bench_seat(11.8, -72.5, 5.0, 0.02, PI / 2, back=True)
    for x in (-4.0, 4.0):
        mana_lantern(M, x, -70.5, 20.9, 0.7, hang=True)
    spell_circle(0, -70.5, 0.05, 4.2, 0.0, 2, 6)
    # twin turrets
    for s in (-1, 1):
        cx, cy = s * 18.5, -74.0
        A.use("Stone_Gate")
        A.tube(A.stonework, M, cx, cy, ZB, 1.5, 7.4, 7.0, LIMED[0], 16)
        holes = {i: [(-0.5, 0.5, 14.0, 17.5), (-0.6, 0.6, 26.0, 30.0)] for i in range(12) if i % 3 == 0}
        poly = round_walls(cx, cy, 6.4, 1.5, 40.0, 12, 1.3, holes)
        for i, hl in holes.items():
            F = Face(poly[i], poly[(i + 1) % 12])
            for (_, _, z0, z1) in hl:
                extrude(A.glow, F.f, [(-0.45, z0), (0.45, z0), (0.45, z1 - 0.45), (0, z1), (-0.45, z1 - 0.45)], "y", -0.45, -0.28, GLOW)
        for z in (GZ - 0.4, 34.0):
            A.tube(A.stonework, M, cx, cy, z, z + 0.7, 6.75, 6.75, TRIM[0], 16)
        A.tube(A.stonework, M, cx, cy, 39.5, 41.6, 7.5, 7.5, LIME[1], 16)
        A.tube(A.R["Body_Roofs"], M, cx, cy, 40.5, 43.5, 5.6, 5.6, LIMED[1], 12)
        for k in range(16):
            t = 2 * PI * (k + 0.5) / 16
            A.box(A.stonework, M, (cx + math.cos(t) * 7.2, cy + math.sin(t) * 7.2, 38.6), (1.2, 0.9, 1.8), TRIM[k % 2], 0.06, Matrix.Rotation(t, 3, "Z"))
        spire(cx, cy, 41.4, 7.6, 24.0, TEAL, 8, lambda t: (1 - t) ** 1.25, PI / 8, 2.4, crockets=3)
    # roof of the gatehouse behind the parapet
    hip(0, -70.5, GZ + 0.2, 28.0, 13.0, 7.0, TEAL, 0.0, 3.4)


def clock_like_crest(f):
    """The academy crest over the gate arch: a gold star in a stone ring, a mana crystal at its heart, crossed swords below."""
    extrude(A.stonework, f, circle(0, 22.6, 3.2, 20), "y", -0.6, 0.3, TRIM[0])
    extrude(A.props, f, star(0, 22.6, 2.8, 1.1, 8), "y", -0.85, -0.6, GOLD)
    extrude(A.glow, f, [(0, 23.9), (0.7, 22.6), (0, 21.3), (-0.7, 22.6)], "y", -1.2, -0.85, MANA)


def entry_gateway():
    """The decorative inner gateway closing the entry courtyard: two pinnacled piers, an iron arch with a star, balustrades."""
    part("Stone_Grounds")
    Y = -54.0
    for s in (-1, 1):
        x = s * 7.0
        A.box(A.stonework, M, (x, Y, 0.6), (3.6, 3.6, 1.2), LIMED[0], 0.1)
        A.box(A.stonework, M, (x, Y, 6.0), (2.6, 2.6, 9.6), rng.choice(LIME), 0.1)
        A.box(A.stonework, M, (x, Y, 11.1), (3.2, 3.2, 0.6), TRIM[0])
        f = wf(x, Y - 1.35, 0)
        A.box(A.glow, f, (0, -0.02, 6.5), (0.5, 0.1, 4.0), MANA)
        pinnacle(x, Y, 11.4, 1.1, 8.5)
        # balustrade walls out to the parterres
        for k in range(2):
            x0, x1 = (x + s * 1.8, x + s * 30.0) if k == 0 else (0, 0)
            if k:
                continue
            A.box(A.stonework, M, ((x0 + x1) / 2, Y, 0.5), (abs(x1 - x0), 1.6, 1.0), LIMED[0])
            A.box(A.stonework, M, ((x0 + x1) / 2, Y, 3.25), (abs(x1 - x0), 1.8, 0.5), TRIM[0])
            n = int(abs(x1 - x0) / 0.9)
            for q in range(n):
                px = min(x0, x1) + (q + 0.5) * abs(x1 - x0) / n
                A.tube(A.stonework, M, px, Y, 1.0, 3.0, 0.3, 0.25, TRIM[q % 2], 6)
            for q in range(1, 4):
                px = x + s * (1.8 + q * 7.0)
                A.box(A.stonework, M, (px, Y, 2.0), (1.6, 1.9, 4.0), LIME[2], 0.08)
                octa(A.props, M, (px, Y, 4.6), 0.5, GOLD)
    # the iron arch between the piers, a star at its crown
    f = wf(0, Y, 0)
    n = 16
    for i in range(n):
        a0, a1 = PI * i / n, PI * (i + 1) / n
        A.beam(f, (math.cos(a0) * 5.4, 0, 11.6 + math.sin(a0) * 4.0), (math.cos(a1) * 5.4, 0, 11.6 + math.sin(a1) * 4.0), 0.4, 0.4, IRON, (0, -1, 0), A.props)
        A.beam(f, (math.cos(a0) * 4.6, 0, 11.6 + math.sin(a0) * 3.0), (math.cos(a1) * 4.6, 0, 11.6 + math.sin(a1) * 3.0), 0.25, 0.25, GOLD, (0, -1, 0), A.props)
    extrude(A.props, f, star(0, 16.6, 1.8, 0.7, 4), "y", -0.12, 0.12, GOLD)
    crystal(A.glow, f, 0, 0, 16.6, 0.5, 0.9, MANA)
    for s in (-1, 1):
        A.box(A.props, f, (s * 4.4, 0, 11.6), (2.0, 0.3, 0.3), IRON)
    # the gates folded back against the piers
    for s in (-1, 1):
        g = wf(s * 5.3, Y + 2.3, 0)
        for k in range(5):
            A.box(A.props, g, (0, -1.6 + k * 0.8, 4.6), (0.25, 0.22, 9.0), IRON)
        for z in (1.0, 5.0, 8.8):
            A.box(A.props, g, (0, 0, z), (0.3, 3.6, 0.3), IRON)
        octa(A.props, g, (0, 0, 9.6), 0.35, GOLD)


# =========================================================================================================================
# THE GRAND COURTYARD: the enchanted fountain with a sword monument, four parterres, blade lanterns, trees, benches
# =========================================================================================================================
def courtyard():
    part("Stone_Grounds")
    fx, fy = 0.0, -22.0
    g = A.R["Stone_Grounds"]
    # raised round plaza with three steps and an inlaid star
    for k, (r, z) in enumerate(((19.0, 0.3), (17.2, 0.6))):
        A.tube(g, M, fx, fy, -0.4, z, r, r, (TRIM[0], LIMED[1])[k], 32)
    SKIP.append((-18.5, -40.5, 18.5, -3.5))
    spell_circle(fx, fy, 0.6, 16.4, 0.0, 2, 8, A.glow)
    # basin: an outer ring and two tiers
    annulus(g, fx, fy, 10.8, 12.0, 0.6, 2.4, LIME[2], 24)
    annulus(g, fx, fy, 11.9, 12.8, 2.4, 2.8, TRIM[0], 24)
    A.tube(g, M, fx, fy, 0.6, 1.4, 10.85, 10.85, LIMED[0], 24)
    A.tube(A.glow, M, fx, fy, 1.4, 1.9, 10.8, 10.8, WATER, 24)
    for k in range(8):
        t = 2 * PI * k / 8
        A.box(A.glow, M, (fx + math.cos(t) * 6.5, fy + math.sin(t) * 6.5, 1.95), (0.6, 0.6, 0.08), MANA2)
    A.tube(g, M, fx, fy, 1.4, 6.5, 2.4, 1.6, TRIM[1], 12)
    A.tube(g, M, fx, fy, 6.5, 7.2, 5.6, 5.8, LIME[1], 16)
    A.tube(A.glow, M, fx, fy, 7.2, 7.5, 5.2, 5.2, WATER, 16)
    for k in range(8):
        t = 2 * PI * (k + 0.5) / 8
        A.box(A.props, M, (fx + math.cos(t) * 5.9, fy + math.sin(t) * 5.9, 6.9), (0.6, 0.6, 0.6), GOLD)
        A.beam(M, (fx + math.cos(t) * 5.9, fy + math.sin(t) * 5.9, 6.6), (fx + math.cos(t) * 7.6, fy + math.sin(t) * 7.6, 1.95), 0.5, 0.25, MANA2,
               (0, 0, 1), A.glow)
    A.tube(g, M, fx, fy, 7.2, 12.0, 1.2, 0.9, TRIM[0], 10)
    A.tube(g, M, fx, fy, 12.0, 12.8, 2.8, 3.0, TRIM[1], 12)
    A.tube(A.glow, M, fx, fy, 12.8, 13.0, 2.6, 2.6, WATER, 12)
    # the sword monument rising from the top bowl, point down, a mana crystal at the pommel, a gold star ring round it
    f = wf(fx, fy, 0, 0.3)
    A.box(A.props, f, (0, 0, 18.0), (1.3, 0.45, 9.4), BLADE)
    A.add(A.props, f, [(-0.65, -0.22, 13.3), (0.65, -0.22, 13.3), (0, -0.22, 12.0), (-0.65, 0.22, 13.3), (0.65, 0.22, 13.3), (0, 0.22, 12.0)],
          [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], BLADE)
    A.box(A.props, f, (0, 0, 23.0), (6.0, 1.0, 0.9), GOLD)
    A.box(A.props, f, (0, 0, 25.0), (0.7, 0.7, 3.2), LEATHER[0])
    crystal(A.glow, f, 0, 0, 27.6, 1.0, 1.6, MANA)
    armring = f @ frame(0, 0, 21.0)
    for i in range(20):
        a0, a1 = 2 * PI * i / 20, 2 * PI * (i + 1) / 20
        A.beam(armring, (math.cos(a0) * 3.4, math.sin(a0) * 3.4, 0), (math.cos(a1) * 3.4, math.sin(a1) * 3.4, 0), 0.3, 0.3, GOLD, (0, 0, 1), A.R["Props_Floating"])
    for k in range(5):
        t = 2 * PI * k / 5
        crystal(A.R["Glow_Floating"], armring, math.cos(t) * 3.4, math.sin(t) * 3.4, 0.6, 0.35, 0.7, MANA)
    # parterres, the decorative path borders, benches and blade lanterns
    for sx in (-1, 1):
        for y0, y1 in ((-48.5, -30.5), (-14.0, 4.0)):
            x0, x1 = sorted((sx * 17.0, sx * 37.0))
            parterre(x0, y0, x1, y1, 0.0, True)
            SKIP.append((x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3))
        for y in (-44.0, -34.0, -10.0, 0.0):
            blade_post(sx * 13.5, y, 0.0, 11.0, 0.0)
        for y in (-39.5, -5.0):
            bench_seat(sx * 14.0, y, 6.0, 0.0, -sx * PI / 2, back=True)
    for y in (-60.0, -50.0):
        for sx in (-1, 1):
            topiary(sx * 9.6, y, 0.0, 5.5, 1.3)
    # floating lanterns over the court
    for k in range(18):
        floating_lantern(rng.uniform(-30, 30), rng.uniform(-50, 2), rng.uniform(14, 24), rng.uniform(0.8, 1.2))
    # trees along the back and the side lanes
    for x, y in ((-26.0, 9.0), (27.0, 9.5), (-26.0, 64.5), (26.0, 65.0), (-41.0, -63.5), (41.0, -63.5), (-75.0, 0.0)):
        if abs(x) < 70:
            tree(x, y)
            SKIP.append((x - 2.4, y - 2.4, x + 2.4, y + 2.4))


def paving():
    def keep(x, y):
        if abs(x) > WI - 0.4 or abs(y) > WI - 0.4:
            return False
        for (a, b, c, d) in SKIP:
            if a <= x <= c and b <= y <= d:
                return False
        if any(math.hypot(x - sx * 70, y - sy * 70) < 9.5 for sx in (-1, 1) for sy in (-1, 1)):
            return False
        return True
    flags_grid(-WI + 0.3, -WI + 0.3, WI - 0.3, WI - 0.3, 0.0, keep, 4.8, 0.36)


# =========================================================================================================================
# THE DORMITORY CLOISTERS: two arcaded wings along the side walls, steep teal roofs with turrets, rooms inside
# =========================================================================================================================
def dorm_wing(s):
    """s = -1 west wing, +1 east wing. Rooms run along local y; the arcade faces the courtyard."""
    part("Stone_Dorms")
    T = 1.8
    xo, xi = s * 67.0, s * 50.0            # outer (against the curtain) and inner wall lines
    y0, y1 = -58.0, -3.0
    x0, x1 = min(xo, xi), max(xo, xi)
    OUT = rect(x0, y0, x1, y1)
    MT, UT = 13.0, 23.0
    doors = [-44.0, -23.0, -7.0] if s < 0 else [-44.0, -16.0]
    parts_y = [-30.5, -17.0] if s < 0 else [-30.5]
    OPEN = [((xi, y), "door", 5.4, FB, FB + 6.8, 1.6) for y in doors]
    wins = [y for y in range(-54, -5, 9) if all(abs(y - d) > 4.5 for d in doors) and all(abs(y - p) > 3.0 for p in parts_y)]
    OPEN += [((xi, y), "arch", 3.0, FB + 3.2, FB + 7.6, 1.3) for y in wins]
    OPEN += [((xo, y), "arch", 3.0, FB + 3.2, FB + 7.6, 1.3) for y in (-50.0, -37.0, -11.0)]
    OPEN += [((x0 + 8.5, y0), "arch", 3.0, FB + 3.2, FB + 7.6, 1.3), ((x0 + 8.5, y1), "arch", 3.0, FB + 3.2, FB + 7.6, 1.3)]
    OPEN2 = [((xi, y), "arch", 2.8, MT + 2.6, MT + 6.4, 1.2) for y in range(-52, -5, 8)]
    floor_slab(OUT, T, FB, [TRIM[0], LIMED[1]], 3.4)
    stone_walls(OUT, OPEN, FB - 0.36, MT, thick=T, big=3.8, courses=(1.75, 2.0, 2.25))
    cornice(OUT, MT)
    stone_walls(OUT, OPEN2, MT + 0.6, UT, thick=T, big=4.0, courses=(2.0, 2.25, 2.5))
    cornice(OUT, UT)
    lining(OUT, OPEN, FB, MT - 0.3, 0.85, wains=True)
    ceiling(OUT, MT - 0.3, 0.6)
    # the closed upper floor: lit panes behind its windows
    for (pt, kind, w, sill, spring, rad) in OPEN2:
        inward = s if abs(pt[0] - xi) < 0.1 else -s
        A.box(A.glow, M, (pt[0] + inward * 0.9, pt[1], (sill + spring + w / 2) / 2), (0.12, w + 0.6, spring + w / 2 - sill + 0.4), GLOW)
    A.box(A.R["Body_Interior"], M, ((x0 + x1) / 2, (y0 + y1) / 2, UT - 0.6), (x1 - x0 - 1.2, y1 - y0 - 1.2, 0.8), PLASTER_IN)
    hip((x0 + x1) / 2, (y0 + y1) / 2, UT + 0.4, x1 - x0 + 2 * T, y1 - y0 + 2 * T, 15.0, TEAL, 1.2, 3.4)
    # turrets on the courtyard corners, little stone lanterns with spirelets on the roof
    for y in (y0 - 1.0, y1 + 1.0):
        tx = xi - s * 0.2
        A.use("Stone_Dorms")
        A.tube(A.stonework, M, tx, y, -0.4, UT + 4.0, 3.2, 3.0, rng.choice(LIME), 14)
        A.tube(A.stonework, M, tx, y, UT + 1.0, UT + 1.6, 3.6, 3.6, TRIM[0], 14)
        A.tube(A.stonework, M, tx, y, UT + 4.0, UT + 4.6, 3.6, 3.6, TRIM[1], 14)
        for z in (MT + 3.0, UT - 1.5):
            for k in range(3):
                t = PI / 2 * (1 + s) + (k - 1) * 0.9
                A.box(A.glow, M, (tx + math.cos(t) * 3.05, y + math.sin(t) * 3.05, z), (0.5, 0.5, 2.4), GLOW, 0.0, Matrix.Rotation(t, 3, "Z"))
        spire(tx, y, UT + 4.4, 3.9, 13.0, TEAL, 0, lambda t: (1 - t) ** 1.3, 0.0, 2.0, finial="ball")
    lx = (xo + xi) / 2
    for k in range(3):
        yy = -47.0 + k * 17.0
        A.box(A.R["Stone_Dorms"], M, (lx, yy, UT + 13.0), (3.4, 3.4, 6.0), rng.choice(LIME))
        for q in range(4):
            fq = wf(lx, yy, UT + 13.0, q * PI / 2)
            A.box(A.glow, fq, (0, -1.75, 0.4), (1.2, 0.12, 2.6), GLOW)
        spire(lx, yy, UT + 16.0, 2.6, 8.0, TEAL, 4, None, PI / 4, 2.0, finial="ball")
    # the cloister arcade
    xa = xi - s * 7.5
    if s > 0:
        ARC = [(xi, y1 + 0.4), (xa, y1 + 0.4), (xa, y0 - 0.4), (xi, y0 - 0.4)]
    else:
        ARC = [(xi, y0 - 0.4), (xa, y0 - 0.4), (xa, y1 + 0.4), (xi, y1 + 0.4)]
    AOP = [((xa, y), "open", 4.6, 0.45, 6.6, 1.3) for y in range(-53, -7, 6)]
    AOP += [(((xa + xi) / 2, y0 - 0.4), "open", 4.2, 0.45, 6.6, 1.2), (((xa + xi) / 2, y1 + 0.4), "open", 4.2, 0.45, 6.6, 1.2)]
    A.box(A.R["Stone_Base"], M, ((xi + xa) / 2, (y0 + y1) / 2, -0.4), (abs(xa - xi) + 1.0, y1 - y0 + 1.6, 1.0), LIMED[0])
    tiles(A.R["Stone_Base"], min(xi, xa) + 0.2, max(xi, xa) - 0.2, y0, y1, 3.0, 0.45, [TRIM[1], LIMED[0]], 0.34, (), "check")
    SKIP.append((min(xi, xa) - 1.8, y0 - 1.8, max(xi, xa) + 0.5, y1 + 1.8))
    stone_walls(ARC, AOP, -0.4, 10.0, thick=1.4, big=3.6, courses=(1.75, 2.0), closed=False)
    A.use("Stone_Dorms")
    rf = wf(xa - s * 1.6, (y0 + y1) / 2, 0, PI / 2 if s < 0 else -PI / 2)
    slope_roof(rf, y1 - y0 + 3.4, abs(xa - xi) + 1.4, 10.6, 3.0, TEAL, 2.6)
    for y in range(-52, -7, 12):
        mana_lantern(M, (xi + xa) / 2, y, 9.8, 0.55, hang=True)
    for y in range(-56, -4, 12):
        bench_stone((xi + xa) / 2 - s * 1.5, y + 3.0, PI / 2, 4.0, 0.45)
    # thresholds from the arcade up into the rooms, open doors
    for y in doors:
        A.box(A.R["Stone_Base"], M, (xi - s * 1.0, y, (FB - 0.06) / 2), (2.8, 6.0, FB - 0.06), TRIM[0], 0.06)
        door_open(xi + s * 0.85, y, 5.0, 7.8, FB, -s * PI / 2)
    # rooms
    xin_o, xin_i = xo - s * 0.85, xi + s * 0.85
    yin0, yin1 = y0 + 0.85, y1 - 0.85
    if s < 0:
        dorm_room(s, xin_o, xin_i, yin0, -31.1, "WestA")
        partition(s, xo, xi, -30.5, s * 62.5)
        common_room(s, xin_o, xin_i, -29.9, -17.6)
        partition(s, xo, xi, -17.0, s * 55.0)
        dorm_room(s, xin_o, xin_i, -16.4, yin1, "WestB")
    else:
        dorm_room(s, xin_o, xin_i, yin0, -31.1, "East")
        partition(s, xo, xi, -30.5, s * 62.0)
        potions_room(s, xin_o, xin_i, -29.9, yin1)


def partition(s, xo, xi, y, dx):
    """An inner stone wall across the wing with a doorway 6 wide at x = dx."""
    A.use("Stone_Dorms")
    x0, x1 = min(xo, xi) + 0.5, max(xo, xi) - 0.5
    for a, b in ((x0, dx - 3.0), (dx + 3.0, x1)):
        if b - a > 0.3:
            A.box(A.stonework, M, ((a + b) / 2, y, (FB + 12.7) / 2), (b - a, 1.2, 12.7 - FB), LIME[1])
    A.box(A.stonework, M, (dx, y, (FB + 9.0 + 12.7) / 2), (6.0, 1.2, 12.7 - FB - 9.0), LIME[2])
    A.box(A.stonework, M, (dx, y, FB + 9.2), (7.0, 1.6, 0.6), TRIM[0])


def dorm_room(s, xo, xi, ya, yb, tag):
    """A dormitory: beds with their heads to the outer wall, chests at their feet, desks under the windows, rugs, a book
    shelf, floating books and lanterns."""
    n = int((yb - ya - 1.0) // 6.0)
    cover = [NAVY, TEAL[2], WINE, NAVY, TEAL[2], WINE, NAVY, TEAL[2]]
    pad_ = (yb - ya - n * 6.0) / 2
    for k in range(n):
        y = ya + pad_ + 3.0 + k * 6.0
        bed(xo - s * 4.6, y, FB, PI / 2 if s < 0 else -PI / 2, 4.4, 8.0, cover[(k + len(tag)) % len(cover)])
        chest(xo - s * 9.7, y, FB, -PI / 2 if s < 0 else PI / 2, 3.0, 1.8)
        if k % 2 == 0 and k < n - 1:
            mana_lantern(M, xo - s * 1.0, y + 3.0, FB, 0.5, stand=True)
    for k in range(2):
        y = ya + 4.0 + k * 15.0
        if y + 3.0 > yb:
            continue
        desk(xi + s * 1.6, y, FB, s * PI / 2, 4.6, 2.4)
        chair(xi + s * 3.6, y, FB, -s * PI / 2)
    rug((xo + xi) / 2 + s * 0.5, (ya + yb) / 2, 3.6, yb - ya - 6.0, NAVY if s < 0 else TEAL[2], GOLD, FB)
    f = wall_frame((xo + xi) / 2 - s * 2.0, yb, FB, "n")
    shelf_rack(f, 0, 5.0, 2.4, 4, 1.3, 2.1, ("book", "jar", "book"))
    wardrobe(xi + s * 1.6, yb - 3.0, FB, s * PI / 2, 4.0, 2.0, 7.4)
    for k in range(int((yb - ya) / 3.0)):
        floating_book((xo + xi) / 2 + rng.uniform(-3, 3), ya + 2 + k * 3.0, FB + rng.uniform(7.0, 10.0), rng.uniform(0, PI), rng.uniform(-0.4, 0.4), None, 0.8)
    for k in range(int((yb - ya) / 5.0)):
        floating_lantern((xo + xi) / 2 + rng.uniform(-2, 2), ya + 2.5 + k * 5.0, FB + rng.uniform(9.0, 10.6), 0.6)
    npc((xo + xi) / 2 + s * 0.5, ya + 2.0, FB)
    npc((xo + xi) / 2 - s * 1.5, (ya + yb) / 2, FB)


def common_room(s, xo, xi, ya, yb):
    """The common room: a fireplace with crossed swords, armchairs round a lamp table, a tea and drinks counter with stools
    and a shelf of potions behind it, floating lanterns."""
    xc = (xo + xi) / 2
    ym = (ya + yb) / 2 + 1.2
    hearth(wall_frame(xo, ym, FB, "w" if s < 0 else "e"), 0, 0, 7.0, 7.0, 11.4)
    rug(xc + s * 2.5, ym, 6.0, 9.0, WINE, GOLD, FB)
    for dy in (-3.4, 3.4):
        armchair(xc + s * 2.0, ym + dy, FB, s * PI / 2, NAVY if dy < 0 else TEAL[2])
    g, f = table(xc + s * 1.4, ym, FB, 2.4, 2.4, 0.0, 2.4, None, None)
    mana_lantern(f, 0, 0, 2.4, 0.4, stand=True)
    cx = xc - s * 3.2
    g, f = counter(cx, ya + 1.6, 6.0, 2.4, FB, PI, 4.0)
    for k in range(5):
        potion(f, -2.4 + k * 1.2, 0.3, 4.0, k % 3)
    for k in range(3):
        stool(cx - 2.2 + k * 2.2, ya + 4.4, FB)
    potion_shelf(wall_frame(cx, ya, FB, "s"), 0, 6.0, 4.8, 3, 1.9, 1.1)
    npc(cx, ya + 0.6, FB)
    npc(xc + s * 0.5, ym - 1.0, FB)
    crossed_swords(wall_frame(xi, ym + 4.0, FB, "e" if s < 0 else "w"), 0, -0.2, 7.0, 3.2, NAVY)
    for k in range(5):
        floating_lantern(xc + rng.uniform(-3, 3), rng.uniform(ya + 2, yb - 2), FB + rng.uniform(8.5, 10.5), 0.7)


def potions_room(s, xo, xi, ya, yb):
    """The alchemy and potions classroom: four bubbling cauldrons with stools, a master cauldron over a spell circle, the
    teacher's bench, potion shelves on the walls, drying herbs overhead, floating sparks."""
    xc = (xo + xi) / 2
    for k, (dx, y) in enumerate(((-3.0, -24.6), (3.0, -24.6), (-3.0, -18.8), (3.0, -18.8))):
        cauldron(xc + dx, y, FB, 1.4, (MANA, GOLD, MANA2, WINE)[k])
        stool(xc + dx + (2.3 if dx > 0 else -2.3), y, FB)
    spell_circle(xc, -12.6, FB, 3.6, 0.0, 2, 5)
    cauldron(xc, -12.6, FB, 2.0, MANA)
    g, f = table(xc, -7.6, FB, 8.0, 2.6, 0.0, 3.4, NAVY, "Counter")
    for k in range(6):
        potion(f, -3.0 + k * 1.2, 0.2, 3.4, k % 3)
    A.box(A.props, f, (2.9, -0.4, 3.5), (1.4, 1.8, 0.2), OAK2)
    chair(xc, -5.4, FB, 0.0)
    potion_shelf(wall_frame(xo, (ya + yb) / 2, FB, "w" if s < 0 else "e"), 0, 20.0, 2.4, 5, 1.9, 1.3)
    potion_shelf(wall_frame(xc + s * 3.5, ya, FB, "s"), 0, 5.0, 2.4, 5, 1.9, 1.3)
    for y in (-24.0, -8.0):
        herb_rack(wall_frame(xi, y, FB, "e" if s < 0 else "w"), 0, 5.0, 9.6)
    for k in range(4):
        herb_rack(wf(xc + rng.uniform(-2.5, 2.5), -26.0 + k * 5.5, FB, PI / 2), 0, 6.0, 10.6)
    npc(xc + 1.6, -5.6, FB)
    npc(xc, -21.7, FB)
    npc(xc - s * 4.6, -12.6, FB)
    for k in range(12):
        A.R["Glow_Floating"].blob(W(xc + rng.uniform(-4, 4), rng.uniform(ya + 2, yb - 4), FB + rng.uniform(5.5, 9.5)), rng.uniform(0.18, 0.35),
                                  rng.choice([MANA, GOLD, MANA2]))
    for k in range(5):
        floating_book(xc + rng.uniform(-4, 4), rng.uniform(ya + 2, yb - 3), FB + rng.uniform(7.0, 10.0), rng.uniform(0, PI), 0.3, True, 0.8)


# =========================================================================================================================
# THE GREAT HALL and the CELESTIAL CLOCK TOWER with its golden armillary sphere
# =========================================================================================================================
def great_hall():
    part("Stone_Hall")
    T = 2.2
    OUT = rect(-20.0, 24.0, 20.0, 62.0)
    MT = 26.0
    OPEN = [((0, 24.0), "door", 8.0, FB, FB + 8.0, 2.2)]
    OPEN += [((x, 62.0), "arch", 4.4, 8.0, 18.0, 1.6) for x in (-12.0, 12.0)]
    for y in (31.0, 39.0, 47.0, 55.0):
        OPEN += [((20.0, y), "arch", 4.6, 7.0, 17.5, 1.6), ((-20.0, y), "arch", 4.6, 7.0, 17.5, 1.6)]
    OPEN += [((x, 24.0), "arch", 3.6, 9.0, 16.0, 1.4) for x in (-14.0, 14.0)]
    floor_slab(OUT, T, FB, [TRIM[0], hexc(CITY_NAVY)], 3.8)
    stone_walls(OUT, OPEN, FB - 0.36, MT, thick=T, big=4.4, courses=(2.0, 2.25, 2.5))
    cornice(OUT, MT)
    lining(OUT, OPEN, FB, MT - 0.6, 0.85, wains=True)
    hip(0, 43.0, MT + 0.4, 40.0 + 2 * T, 38.0 + 2 * T, 19.0, TEAL, 1.2, 3.6)
    # flèche on the ridge
    A.box(A.R["Stone_Hall"], M, (0, 52.0, MT + 17.0), (3.0, 3.0, 6.0), TRIM[0])
    spire(0, 52.0, MT + 20.0, 2.6, 12.0, TEAL, 8, None, PI / 8, 2.0, crockets=2)
    # buttresses with pinnacles on the long sides and the back corners
    for side, F in ((1, Face((20, 24), (20, 62))), (-1, Face((-20, 62), (-20, 24)))):
        for y in (27.0, 35.0, 43.0, 51.0, 59.0):
            buttress(F, F.lx((F.a.x, y)), T, -0.4, MT + 1.0, 1.8, 2.4)
        wall_rune_band(type("X", (), {"f": outer_face(F, T)})(), -F.L / 2 + 2, F.L / 2 - 2, 20.5, 14)
    Fb = Face((20, 62), (-20, 62))
    for x in (-19.0, -7.0, 7.0, 19.0):
        buttress(Fb, Fb.lx((x, 62)), T, -0.4, MT + 1.0, 2.2, 2.4)
    clock_face(outer_face(Fb, T), 0, 15.0, 3.2)
    # front steps up to the tower porch
    steps_down(0, 10.0, 12.0, FB, 3, 1.4, (0, -1))
    A.box(A.R["Stone_Base"], M, (0, 22.9, (FB - 0.06) / 2), (8.6, 2.6, FB - 0.06), TRIM[0], 0.06)
    # interior: long tables, the dais and high table, chandeliers, floating candles, banners, a fireplace
    rug(0, 42.0, 7.0, 30.0, NAVY, GOLD, FB)
    spell_circle(0, 41.0, FB + 0.2, 3.2, 0.0, 2, 8)
    for x in (-7.5, 7.5):
        for k, y in enumerate((30.5, 37.5, 44.5)):
            g, f = table(x, y, FB, 3.0, 6.6, 0.0, 3.2, None, "Counter")
            for j in range(3):
                A.tube(A.props, f, (j - 1) * 0.9, -2.0 + j * 1.8, 3.2, 3.4, 0.55, 0.55, TRIM[j % 2], 10)
                A.box(A.glow, f, ((1 - j) * 0.6, -1.0 + j * 1.4, 3.75), (0.25, 0.25, 0.7), GLOW)
            for sx in (-1, 1):
                bench_seat(x + sx * 2.5, y, 6.4, FB, PI / 2 * sx, back=False)
    A.use("Stone_Base")
    A.box(A.stonework, M, (0, 56.6, FB + 0.6), (38.0, 9.0, 1.2), TRIM[1], 0.06)
    steps = (0, 51.6)
    A.box(A.stonework, M, (0, 51.5, FB + 0.3), (14.0, 1.4, 0.6), TRIM[0], 0.06)
    g, f = table(0, 57.0, FB + 1.2, 20.0, 3.2, 0.0, 3.3, NAVY, "Counter")
    for k in range(5):
        chair(-8.0 + k * 4.0, 59.4, FB + 1.2, 0.0)
    armchair(0, 59.6, FB + 1.2, 0.0, NAVY)
    lectern(0, 53.2, FB + 1.2)
    npc(0, 58.6, FB + 1.2)
    npc(-6.0, 53.5, FB + 1.2)
    npc(4.0, 34.0, FB)
    npc(-4.0, 28.0, FB)
    hearth(wall_frame(19.15, 57.0, FB + 1.2, "e"), 0, 0, 6.6, 7.0, 14.0)
    hearth(wall_frame(-19.15, 57.0, FB + 1.2, "w"), 0, 0, 6.6, 7.0, 14.0)
    for y in (31.0, 41.0, 51.0):
        chandelier(0, y, 17.0, MT - 0.6, 3.0, 10)
        crystal(A.glow, M, 0, y, 16.0, 0.6, 1.2, MANA)
    for k in range(46):
        floating_lantern(rng.uniform(-16, 16), rng.uniform(27, 58), rng.uniform(14.5, 22.5), 0.55)
    for side in ("w", "e"):
        for y in (35.0, 43.0, 51.0):
            sx = -19.15 if side == "w" else 19.15
            magic_banner(f"Hall{side.upper()}{int(y)}", wall_frame(sx, y, 0, side), 0, -0.2, 24.0, 3.0, 7.5)
    magic_banner("HallBack", wall_frame(0, 61.15, 0, "n"), 0, -0.2, 24.5, 6.0, 11.0)
    clock_tower()


def lectern(x, y, z, yaw=0.0):
    g = A.piece("Counter")
    f = wf(x, y, z, yaw)
    A.tube(g, f, 0, 0, 0, 0.5, 1.2, 1.2, OAK2, 8)
    A.tube(g, f, 0, 0, 0.5, 3.4, 0.4, 0.4, OAK, 8)
    A.box(g, f, (0, 0, 3.8), (2.6, 1.8, 0.4), OAK2, 0.0, Matrix.Rotation(-0.35, 3, "X"))
    A.box(A.glow, f, (0, 0, 4.15), (2.0, 1.4, 0.12), PARCH, 0.0, Matrix.Rotation(-0.35, 3, "X"))
    floating_book(x + 0.8, y - 0.4, z + 6.0, yaw, 0.3, True, 0.9, NAVY)


def clock_tower():
    """The Celestial Clock Tower: a porch with the main door, three stages, clock faces on four sides, a belfry, a pinnacled
    parapet, an open octagonal lantern under a teal cupola, and the golden armillary sphere on top."""
    part("Stone_Hall")
    T = 2.0
    OUT = rect(-6.5, 12.0, 6.5, 21.8)
    TT = 56.0
    OPEN = [((0, 12.0), "door", 8.0, FB, FB + 8.0, 2.0), ((-6.5, 17.0), "open", 4.6, FB, FB + 7.0, 1.4), ((6.5, 17.0), "open", 4.6, FB, FB + 7.0, 1.4),
            ((0, 21.8), "door", 8.0, FB, FB + 8.0, 2.0)]
    for z in (22.6, 43.0):
        OPEN += [((0, 12.0), "arch", 3.2, z, z + 4.6, 1.3), ((-6.5, 16.9), "arch", 3.2, z, z + 4.6, 1.3), ((6.5, 16.9), "arch", 3.2, z, z + 4.6, 1.3)]
    floor_slab(OUT, T, FB, [TRIM[0], LIMED[1]], 3.2)
    stone_walls(OUT, OPEN, FB - 0.36, TT, thick=T, big=3.6, courses=(1.75, 2.0, 2.25), key=GOLD)
    for z in (19.0, 31.2, 49.8):
        course_ring(OUT, z, 0.8, 1.6, T + 0.6)
    cornice(OUT, TT)
    lining(OUT, OPEN, FB, 18.0, 0.85, wains=False)
    ceiling(OUT, 18.0, 0.8)
    door_open(0, 12.85, 7.6, 11.6, FB, 0.0)
    for side, F in (("s", Face((-6.5, 12.0), (6.5, 12.0))), ("e", Face((6.5, 12.0), (6.5, 21.8))), ("w", Face((-6.5, 21.8), (-6.5, 12.0))),
                    ("n", Face((6.5, 21.8), (-6.5, 21.8)))):
        clock_face(outer_face(F, T), 0, 37.0, 3.4)
        if side == "s":
            rune_plaque(face_out(F, T), 0, FB + 14.2, 5.0, 1.0)
            for q in (-1, 1):
                magic_banner(f"Clock{'W' if q < 0 else 'E'}", outer_face(F, T), q * 5.2, -0.6, 30.0, 2.2, 6.5)
    # parapet with corner pinnacles
    for sx in (-1, 1):
        for sy in (12.0, 21.8):
            A.box(A.R["Stone_Hall"], M, (sx * 7.6, sy + (-1.1 if sy < 17 else 1.1), TT + 1.6), (2.6, 2.6, 3.2), TRIM[0], 0.1)
            pinnacle(sx * 7.6, sy + (-1.1 if sy < 17 else 1.1), TT + 3.2, 1.0, 9.0)
    crenels(OUT, TT + 0.6, 1.4, 1.0, 1.8, 1.4, 1.8)
    # the open lantern: eight columns on a round plinth, a cupola, the armillary
    lz = TT + 0.6
    A.tube(A.R["Stone_Hall"], M, 0, 16.9, lz, lz + 1.2, 5.6, 5.6, LIME[2], 16)
    for k in range(8):
        t = 2 * PI * (k + 0.5) / 8
        A.tube(A.R["Stone_Hall"], M, math.cos(t) * 4.6, 16.9 + math.sin(t) * 4.6, lz + 1.2, lz + 8.6, 0.55, 0.45, TRIM[k % 2], 8)
    A.tube(A.R["Stone_Hall"], M, 0, 16.9, lz + 8.6, lz + 9.6, 5.8, 5.8, TRIM[0], 16)
    crystal(A.glow, M, 0, 16.9, lz + 4.4, 1.2, 2.2, MANA)
    dome(0, 16.9, lz + 9.6, 5.4, 4.2, TEAL, 8, 4, GOLD)
    armillary(0, 16.9, lz + 13.6, 4.6)


# =========================================================================================================================
# THE CATHEDRAL LECTURE HALL with twin spires (west of the Great Hall)
# =========================================================================================================================
def lecture_hall():
    part("Stone_Lecture")
    T = 2.2
    x0, x1, y0, y1 = -63.5, -32.5, 22.0, 60.0
    xc = (x0 + x1) / 2
    OUT = rect(x0, y0, x1, y1)
    MT = 24.0
    OPEN = [((xc, y0), "door", 8.0, FB, FB + 8.0, 2.2), ((xc - 10.5, y1), "arch", 3.6, 9.0, 17.0, 1.4), ((xc + 10.5, y1), "arch", 3.6, 9.0, 17.0, 1.4)]
    for y in (32.0, 40.0, 48.0, 55.0):
        OPEN += [((x0, y), "arch", 4.2, 7.0, 17.0, 1.5), ((x1, y), "arch", 4.2, 7.0, 17.0, 1.5)]
    floor_slab(OUT, T, FB, [TRIM[0], LIMED[1]], 3.6)
    stone_walls(OUT, OPEN, FB - 0.36, MT, thick=T, big=4.2, courses=(2.0, 2.25, 2.5))
    cornice(OUT, MT)
    lining(OUT, OPEN, FB, MT - 0.6, 0.85, wains=True)
    hip(xc, (y0 + y1) / 2, MT + 0.4, x1 - x0 + 2 * T, y1 - y0 + 2 * T, 17.0, TEAL, 1.2, 3.6)
    # the front gable, a rose window, the twin towers and spires
    A.use("Stone_Lecture")
    hw = (x1 - x0) / 2 + T + 1.2
    f = wf(xc, y0 - T + 0.25, 0, 0)
    extrude(A.stonework, f, [(-hw, MT), (hw, MT), (0, MT + 17.6)], "y", -0.9, 1.0, LIME[1])
    extrude(A.stonework, f, [(-hw - 0.6, MT - 0.2), (-hw + 0.6, MT - 0.2), (0.0, MT + 18.4), (0.0, MT + 19.4)], "y", -1.3, -0.85, TRIM[0])
    extrude(A.stonework, f, [(hw - 0.6, MT - 0.2), (hw + 0.6, MT - 0.2), (0.0, MT + 19.4), (0.0, MT + 18.4)], "y", -1.35, -0.86, TRIM[1])
    extrude(A.stonework, f, circle(0, MT + 6.5, 4.4, 20), "y", -1.4, -0.9, TRIM[0])
    extrude(A.glow, f, circle(0, MT + 6.5, 3.6, 20), "y", -1.55, -1.4, GLOW)
    for k in range(8):
        t = 2 * PI * k / 8
        A.box(A.stonework, f, (math.cos(t) * 1.8, -1.75, MT + 6.5 + math.sin(t) * 1.8), (3.6, 0.3, 0.35), TRIM[1], 0.0, Matrix.Rotation(-t, 3, "Y"))
    extrude(A.props, f, star(0, MT + 6.5, 1.3, 0.5, 8), "y", -1.95, -1.75, GOLD)
    pinnacle(xc, y0 - T - 0.2, MT + 18.6, 0.8, 6.0)
    Ffr = Face((x0, y0), (x1, y0))
    rune_plaque(face_out(Ffr, T), Ffr.lx((xc, y0)), FB + 13.6, 7.0, 1.3)
    for tx, tag in ((x0 + 2.2, "W"), (x1 - 2.2, "E")):
        twin_tower(tx, y0 - 5.2, tag)
    F = Face((x0, y1), (x0, y0))
    for y in (28.0, 36.0, 44.0, 51.5):
        buttress(F, F.lx((F.a.x, y)), T, -0.4, MT + 1.0, 2.8, 2.2)
    # interior: tiered benches with desks facing the dais, a great board of glowing runes, the master's lectern,
    # a summoning circle, floating spell orbs and books, chandeliers; the apse shrine at the back is the chapel
    aisle = 4.6
    for k in range(5):
        y = 27.5 + k * 3.6
        for sx in (-1, 1):
            bx = xc + sx * 9.6
            bench_seat(bx, y, 9.0, FB, PI, back=True)
            g, f2 = table(bx, y + 1.65, FB, 9.0, 1.3, 0.0, 3.0, None, "Counter")
            for j in range(3):
                if rng.random() < 0.6:
                    A.box(A.props, f2, (-3.0 + j * 3.0, 0, 3.05), (1.6, 1.1, 0.1), PARCH)
                    potion(f2, -2.2 + j * 3.0, 0.2, 3.0, rng.randrange(3))
    A.use("Stone_Base")
    A.box(A.stonework, M, (xc, 54.8, FB + 0.5), (28.0, 9.0, 1.0), TRIM[1], 0.06)
    lectern(xc, 51.5, FB + 1.0, 0.0)
    spell_circle(xc, 46.4, FB, 4.4, 0.0, 3, 7)
    bf = wall_frame(xc, y1 - 0.85, FB + 1.0, "n")
    A.box(A.R["Body_Interior"], bf, (0, -0.3, 8.2), (16.0, 0.4, 7.0), OAK)
    A.box(A.props, bf, (0, -0.55, 8.2), (15.0, 0.12, 6.2), NAVY)
    for k in range(22):
        A.box(A.glow, bf, (-6.8 + (k % 11) * 1.36, -0.66, 10.0 - (k // 11) * 2.6 + rng.uniform(-0.4, 0.4)), (rng.uniform(0.5, 1.1), 0.08, 0.16), MANA,
              0.0, Matrix.Rotation(rng.uniform(-0.6, 0.6), 3, "Y"))
    extrude(A.glow, bf, circle(-4.0, 6.6, 1.2, 12), "y", -0.72, -0.66, STARW) if False else None
    shrine(xc - 10.5, 56.5, FB + 1.0)
    npc(xc, 53.2, FB + 1.0)
    npc(xc + 6.0, 56.0, FB + 1.0)
    npc(xc - 6.0, 30.0, FB)
    for y in (30.0, 40.0, 50.0):
        chandelier(xc, y, 15.5, MT - 0.6, 2.8, 8)
    for k in range(8):
        t = 2 * PI * k / 8
        A.R["Glow_Floating"].blob(W(xc + math.cos(t) * 3.0, 46.4 + math.sin(t) * 3.0, FB + 6.0 + 0.4 * (k % 3)), 0.45, MANA if k % 2 else GOLD)
    for k in range(14):
        floating_book(xc + rng.uniform(-12, 12), rng.uniform(27, 50), FB + rng.uniform(9, 15), rng.uniform(0, PI), rng.uniform(-0.5, 0.5))
    for side, sx in (("w", x0 + 0.85), ("e", x1 - 0.85)):
        for y in (36.0, 44.0, 51.5):
            magic_banner(f"Lecture{side.upper()}{int(y)}", wall_frame(sx, y, 0, side), 0, -0.2, MT - 2.0, 2.8, 6.5)


def shrine(x, y, z):
    """The chapel corner of the lecture hall: an altar under the back window, a floating star crystal, kneelers, candles."""
    g = A.piece("Counter")
    f = wf(x, y, z)
    A.box(g, f, (0, 0, 1.6), (5.0, 2.4, 3.2), TRIM[0], 0.08)
    A.box(g, f, (0, 0, 3.35), (5.6, 2.8, 0.3), GOLD)
    for k in range(5):
        A.tube(A.props, f, -2.0 + k * 1.0, 0.6, 3.5, 3.5 + 0.6 + 0.3 * (k % 2), 0.18, 0.18, STARW, 6)
        A.box(A.glow, f, (-2.0 + k * 1.0, 0.6, 4.3 + 0.3 * (k % 2)), (0.15, 0.15, 0.4), GOLD)
    crystal(A.R["Glow_Floating"], f, 0, 0, 7.0, 1.0, 1.8, MANA)
    extrude(A.R["Props_Floating"], f @ frame(0, 0, 0), star(0, 7.0, 2.4, 1.0, 4), "y", -0.1, 0.1, GOLD)
    for k in range(3):
        bench_seat(x - 2.5 + k * 2.5, y - 4.5, 2.0, z, 0.0, back=False)


def twin_tower(cx, cy, tag):
    """One of the two west-front towers of the lecture hall: four stages, belfry lancets, a pinnacled crown and a tall
    octagonal teal spire with crockets and a star."""
    A.use("Stone_Lecture")
    T = 1.8
    OUT = rect(cx - 4.4, cy - 4.4, cx + 4.4, cy + 4.4)
    TT = 50.0
    OPEN = []
    for z, w, h in ((10.0, 2.2, 4.4), (24.0, 2.6, 5.4), (38.0, 3.0, 6.4)):
        OPEN += [((cx, cy - 4.4), "arch", w, z, z + h, 1.2), ((cx - 4.4, cy), "arch", w, z, z + h, 1.2), ((cx + 4.4, cy), "arch", w, z, z + h, 1.2)]
    A.box(A.stonework, M, (cx, cy, (ZB + 0.0) / 2 - 0.5), (12.0, 12.0, -ZB - 0.2), LIMED[0])
    SKIP.append((cx - 6.0, cy - 6.0, cx + 6.0, cy + 6.0))
    stone_walls(OUT, OPEN, -0.4, TT, thick=T, big=3.4, courses=(1.75, 2.0, 2.25))
    A.box(A.stonework, M, (cx, cy, TT - 0.5), (8.4, 8.4, 1.0), LIMED[1])
    for z in (17.0, 31.0, 45.0):
        course_ring(OUT, z, 0.7, 1.4, T + 0.5)
    cornice(OUT, TT)
    for z, w, h in ((10.0, 2.2, 4.4), (24.0, 2.6, 5.4), (38.0, 3.0, 6.4)):
        pass
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.stonework, M, (cx + sx * 5.6, cy + sy * 5.6, (-0.4 + TT) / 2), (2.0, 2.0, TT + 0.4), rng.choice(LIME), 0.1)
            pinnacle(cx + sx * 5.6, cy + sy * 5.6, TT + 0.4, 1.0, 9.0)
    spire(cx, cy, TT + 0.6, 5.6, 36.0, TEAL, 8, lambda t: (1 - t) ** 1.08, PI / 8, 2.4, crockets=4)
    Ft = Face((cx - 4.4, cy - 4.4), (cx + 4.4, cy - 4.4))
    magic_banner("Lecture" + tag, outer_face(Ft, T), 0, -0.6, 23.0, 2.6, 6.5)
    wall_rune_band(type("X", (), {"f": outer_face(Ft, T)})(), -3.6, 3.6, 31.8, 4)


# =========================================================================================================================
# THE LIBRARY OF ARCANA (east of the Great Hall): towering shelves, a vortex of floating books, reading tables
# =========================================================================================================================
def library():
    part("Stone_Library")
    T = 2.2
    x0, x1, y0, y1 = 32.5, 64.0, 10.0, 39.0
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    OUT = rect(x0, y0, x1, y1)
    MT = 30.0
    OPEN = [((xc, y0), "door", 8.0, FB, FB + 8.0, 2.2)]
    for z in (6.0, 18.0):
        OPEN += [((x, y0), "arch", 3.6, z, z + 6.5, 1.4) for x in (xc - 9.0, xc + 9.0)]
        OPEN += [((x0, y), "arch", 3.6, z, z + 6.5, 1.4) for y in (17.0, 31.0)]
        OPEN += [((x1, y), "arch", 3.6, z, z + 6.5, 1.4) for y in (17.0, 31.0)]
        OPEN += [((x, y1), "arch", 3.6, z, z + 6.5, 1.4) for x in (xc - 8.0, xc + 8.0)]
    floor_slab(OUT, T, FB, [hexc(CITY_TIMBER[1]), hexc(CITY_TIMBER[2])], 2.4, "rand")
    stone_walls(OUT, OPEN, FB - 0.36, MT, thick=T, big=4.2, courses=(2.0, 2.25, 2.5))
    course_ring(OUT, 14.5, 0.8, 1.4, T + 0.6)
    cornice(OUT, MT)
    lining(OUT, OPEN, FB, MT - 0.6, 0.85, wains=False)
    hip(xc, yc, MT + 0.4, x1 - x0 + 2 * T, y1 - y0 + 2 * T, 16.0, TEAL, 1.2, 3.6)
    for sx in (x0 - T - 0.6, x1 + T + 0.6):
        for sy in (y0 - T - 0.6, y1 + T + 0.6):
            px, py = sx + (1.6 if sx < xc else -1.6), sy + (1.6 if sy < yc else -1.6)
            A.box(A.R["Stone_Library"], M, (px, py, (MT + 3.0 - 0.4) / 2), (2.6, 2.6, MT + 3.4), rng.choice(LIME), 0.1)
            pinnacle(px, py, MT + 3.0, 1.1, 9.0)
    Ff = Face((x0, y0), (x1, y0))
    rune_plaque(face_out(Ff, T), Ff.lx((xc, y0)), FB + 13.6, 8.0, 1.4)
    fo = outer_face(Ff, T)
    for s in (-1, 1):
        magic_banner(f"Library{'W' if s < 0 else 'E'}", fo, Ff.lx((xc, y0)) + s * 5.2, -0.6, 13.0, 2.6, 7.0)
        wall_lantern(face_out(Ff, T), Ff.lx((xc, y0)) + s * 7.2, 9.0, 3.2)
    steps_down(xc, y0 - T, 12.0, FB, 2, 1.6, (0, -1))
    # towering shelves on every wall, rolling ladders, freestanding stacks
    xi0, xi1, yi0, yi1 = x0 + 0.85, x1 - 0.85, y0 + 0.85, y1 - 0.85
    for side, (a, b, fixed) in (("w", (yi0 + 1.0, yi1 - 1.0, xi0)), ("e", (yi0 + 1.0, yi1 - 1.0, xi1)), ("n", (xi0 + 1.0, xi1 - 1.0, yi1))):
        L = b - a
        n = int(L // 6.5)
        for k in range(n):
            c = a + (k + 0.5) * L / n
            if side in ("w", "e") and any(abs(c - wy) < 3.0 for wy in (17.0, 31.0)):
                f = wall_frame(fixed, c, FB, side)
                shelf_rack(f, 0, 4.2, 0.6, 3, 1.6, 2.0, ("book", "book", "jar"))
                continue
            if side == "n" and any(abs(c - wx) < 3.0 for wx in (xc - 8.0, xc + 8.0)):
                f = wall_frame(c, fixed, FB, side)
                shelf_rack(f, 0, 4.2, 0.6, 3, 1.6, 2.0, ("book", "book", "jar"))
                continue
            f = wall_frame(fixed, c, FB, side) if side in ("w", "e") else wall_frame(c, fixed, FB, side)
            shelf_rack(f, 0, L / n - 0.6, 0.6, 12, 1.8, 2.05, ("book", "book", "book", "box"))
            if k % 2 == 0:
                A.beam(f, (1.0, -2.6, 0.0), (1.0, -1.0, 21.0), 0.3, 0.3, OAK, (1, 0, 0), A.props)
                A.beam(f, (-0.6, -2.6, 0.0), (-0.6, -1.0, 21.0), 0.3, 0.3, OAK, (1, 0, 0), A.props)
                for j in range(12):
                    A.box(A.props, f, (0.2, -2.6 + 1.6 * j / 12, 1.0 + j * 1.75), (1.8, 0.3, 0.25), OAK2)
    for sx in (-1, 1):
        for y in (yc + 8.0,):
            f = wf(xc + sx * 9.0, y, FB, 0.0)
            shelf_rack(f @ frame(0, 0.9, 0), 0, 6.0, 0.6, 7, 1.6, 2.05, ("book", "book", "box"))
            shelf_rack(f @ frame(0, -0.9, 0, PI), 0, 6.0, 0.6, 7, 1.6, 2.05, ("book", "book", "jar"))
            A.box(A.R["Body_Interior"], f, (0, 0, 7.6), (6.4, 0.3, 15.0), OAK2)
            A.box(A.props, f, (0, 0, 15.2), (6.8, 3.8, 0.5), OAK)
    # the reading tables, the librarian's desk, a great globe
    for tx in (xc - 9.0, xc + 9.0):
        y = 19.0
        g, f = table(tx, y, FB, 3.0, 6.8, 0.0, 3.2, None, "Counter")
        for sx in (-1, 1):
            for dy in (-2.0, 2.0):
                chair(tx + sx * 2.6, y + dy, FB, -sx * PI / 2)
        for j in range(3):
            A.box(A.props, f, (rng.uniform(-0.6, 0.6), -2.4 + j * 2.4, 3.25), (1.6, 1.2, 0.1), PARCH)
        mana_lantern(f, 0, 0, 3.2, 0.45, stand=True)
    counter(xc, y1 - 4.3, 6.0, 2.4, FB, PI, 4.0)
    chair(xc, y1 - 2.6, FB, 0.0)
    npc(xc + 1.6, y1 - 2.4, FB)
    npc(xc + 3.0, yc, FB)
    npc(xc - 3.5, y1 - 4.0, FB)
    g = A.piece("Counter")
    gf = wf(x0 + 4.6, y0 + 3.6, FB)
    A.tube(g, gf, 0, 0, 0, 3.0, 1.2, 0.6, OAK2, 10)
    A.props.blob(gf @ Vector((0, 0, 4.8)), 1.8, TEAL[2], 1.0)
    for i in range(16):
        a0, a1 = 2 * PI * i / 16, 2 * PI * (i + 1) / 16
        A.beam(gf, (math.cos(a0) * 2.1, 0, 4.8 + math.sin(a0) * 2.1), (math.cos(a1) * 2.1, 0, 4.8 + math.sin(a1) * 2.1), 0.25, 0.25, GOLD, (0, -1, 0), A.props)
    # the vortex: a spell circle on the floor and a spiral of floating books up to the ceiling
    spell_circle(xc, yc, FB, 5.0, 0.0, 3, 8)
    crystal(A.R["Glow_Floating"], M, xc, yc, FB + 5.0, 0.9, 1.6, MANA)
    for k in range(72):
        t = k * 0.42
        rr = 2.4 + 0.045 * k
        floating_book(xc + math.cos(t) * rr, yc + math.sin(t) * rr, FB + 3.0 + k * 0.3, t + PI / 2, rng.uniform(-0.6, 0.6), None, rng.uniform(0.8, 1.1))
    for k in range(24):
        floating_book(rng.uniform(xi0 + 4, xi1 - 4), rng.uniform(yi0 + 4, yi1 - 4), FB + rng.uniform(16, 26), rng.uniform(0, PI), rng.uniform(-0.6, 0.6))
    for k in range(16):
        floating_lantern(rng.uniform(xi0 + 3, xi1 - 3), rng.uniform(yi0 + 3, yi1 - 3), FB + rng.uniform(18, 25), 0.75)


# =========================================================================================================================
# THE OBSERVATORY (north-east): a stone rotunda under a ribbed teal dome with a telescope, the orrery inside
# =========================================================================================================================
def observatory():
    part("Stone_Obs")
    cx, cy, r = 52.0, 57.0, 10.6
    WT_ = 22.0
    A.box(A.R["Stone_Base"], M, (cx, cy, (FB - 0.38 - 1.0) / 2), (2 * r + 1.0, 2 * r + 1.0, FB - 0.38 + 1.0), LIMED[0])
    A.tube(A.R["Stone_Base"], M, cx, cy, -1.0, FB - 0.38, r + 1.3, r + 1.3, LIMED[0], 20)
    tiles(A.R["Stone_Base"], cx - r + 0.8, cx + r - 0.8, cy - r + 0.8, cy + r - 0.8, 2.8, FB, [hexc(CITY_NAVY), TRIM[0]], 0.36, (), "check")
    SKIP.append((cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1))
    n = 10
    door_face = 5
    holes = {door_face: [(-2.6, 2.6, FB - 0.4, FB + 9.2)]}
    for i in range(n):
        if i != door_face:
            holes[i] = [(-0.9, 0.9, 9.0, 15.0)]
    poly = rotunda(cx, cy, r, FB - 0.36, WT_, n, 1.6, holes)
    for i in range(n):
        F = Face(poly[i], poly[(i + 1) % n])
        if i == door_face:
            arch_dress(F.f @ frame(0, -0.4, 0), 0, FB, FB + 6.6, 5.2, 1.5, glass=False, tracery=False, jamb_from=FB, sill_stone=False, base=FB)
            rune_plaque(F.f @ frame(0, -0.4, 0), 0, FB + 11.6, 5.0, 1.0)
            continue
        extrude(A.glow, F.f, [(-0.8, 9.0), (0.8, 9.0), (0.8, 14.2), (0, 15.0), (-0.8, 14.2)], "y", -0.6, -0.4, GLOW)
        A.box(A.stonework, F.f, (0, -1.3, 8.7), (2.6, 1.0, 0.6), TRIM[1])
        mid = (poly[i][0] + poly[(i + 1) % n][0]) / 2, (poly[i][1] + poly[(i + 1) % n][1]) / 2
        nrm = Vector((mid[0] - cx, mid[1] - cy)).normalized()
    for i in range(n):
        t = 2 * PI * i / n
        bx, by = cx + math.cos(t) * (r + 0.4), cy + math.sin(t) * (r + 0.4)
        A.box(A.stonework, M, (bx, by, (FB + WT_) / 2), (1.8, 1.8, WT_ - FB), rng.choice(LIME), 0.08, Matrix.Rotation(t, 3, "Z"))
    A.tube(A.stonework, M, cx, cy, WT_ - 0.6, WT_ + 0.8, r + 1.0, r + 1.0, TRIM[0], 24)
    A.tube(A.stonework, M, cx, cy, 12.0, 12.6, r + 0.25, r + 0.25, TRIM[1], 24)
    top = dome(cx, cy, WT_ + 0.8, r + 1.2, 11.0, TEAL, 10, 7, GOLD)
    A.box(A.R["Stone_Obs"], M, (cx, cy, top + 0.6), (2.4, 2.4, 1.4), TRIM[0])
    A.tube(A.props, M, cx, cy, top + 1.3, top + 4.5, 0.3, 0.2, IRON, 6)
    octa(A.props, M, (cx, cy, top + 2.2), 0.9, GOLD, 1.4)
    extrude(A.props, wf(cx, cy, 0, YAW), star(0, top + 5.4, 1.6, 0.6, 4), "y", -0.15, 0.15, GOLD)
    # the slit and the great telescope pointing out of it
    tf = wf(cx, cy, WT_ + 1.0, PI * 0.25)
    A.box(A.props, tf, (0, -(r + 0.6) * 0.55, 6.0), (2.6, 8.0, 0.4), IRON, 0.0, Matrix.Rotation(0.9, 3, "X"))
    A.tube(A.props, tf @ frame(0, -6.5, 6.6) @ Matrix.Rotation(-0.75, 4, "X"), 0, 0, -6.0, 6.0, 0.9, 1.3, GOLD, 10)
    A.tube(A.props, tf @ frame(0, -6.5, 6.6) @ Matrix.Rotation(-0.75, 4, "X"), 0, 0, 6.0, 6.8, 1.5, 1.5, IRON, 10)
    # interior: the orrery under the dome, a telescope on its mount, star charts, desks
    orrery(cx, cy, FB)
    spell_circle(cx, cy, FB, 7.6, 0.0, 2, 8)
    df = wf(cx - 6.5, cy + 3.5, FB, -PI / 3)
    desk(cx - 6.5, cy + 3.5, FB, PI / 2 + 0.6, 5.0, 2.4)
    chair(cx - 4.6, cy + 2.4, FB, PI / 2 + 0.6)
    desk(cx + 6.4, cy + 4.0, FB, -PI / 2 - 0.6, 5.0, 2.4)
    chair(cx + 4.4, cy + 3.0, FB, -PI / 2 - 0.6)
    g = A.piece("Counter")
    sf = wf(cx + 4.0, cy - 5.5, FB, PI * 0.25)
    A.box(g, sf, (0, 0, 1.4), (2.0, 2.0, 2.8), OAK2)
    A.tube(A.props, sf @ frame(0, 0, 4.6) @ Matrix.Rotation(-0.6, 4, "X"), 0, 0, -2.0, 2.6, 0.45, 0.65, GOLD, 8)
    npc(cx - 3.0, cy - 6.0, FB)
    npc(cx + 1.0, cy + 7.0, FB)
    for k in range(10):
        floating_lantern(cx + rng.uniform(-6, 6), cy + rng.uniform(-6, 6), FB + rng.uniform(15, 19), 0.6)
    for k in range(8):
        floating_book(cx + rng.uniform(-6, 6), cy + rng.uniform(-6, 6), FB + rng.uniform(10, 14), rng.uniform(0, PI), 0.3)


def orrery(x, y, z):
    """The orrery: a gold sun on a pedestal, planets on arms at rising heights, rings round the outer ones."""
    g = A.piece("Counter")
    f = wf(x, y, z)
    A.tube(g, f, 0, 0, 0, 1.0, 2.6, 2.6, TRIM[0], 16)
    A.tube(g, f, 0, 0, 1.0, 5.6, 0.7, 0.5, GOLD, 10)
    A.glow.blob(f @ Vector((0, 0, 7.2)), 1.7, GOLD)
    for k, (R_, h, rp, col) in enumerate(((3.0, 6.6, 0.5, LIMED[0]), (4.6, 7.0, 0.7, TEAL[3]), (6.2, 7.6, 0.8, MANA), (7.8, 8.4, 0.6, WINE),
                                          (9.0, 9.4, 1.2, GOLD), (8.2, 10.4, 1.0, NAVY))):
        t = 1.1 * k + 0.4
        px, py = math.cos(t) * R_, math.sin(t) * R_
        A.beam(f, (0, 0, 5.6 + 0.3 * k), (px, py, h), 0.25, 0.25, GOLD, (0, 0, 1), A.props)
        A.R["Props_Floating"].blob(f @ Vector((px, py, h + rp)), rp, col)
        if k in (4, 5):
            for i in range(12):
                a0, a1 = 2 * PI * i / 12, 2 * PI * (i + 1) / 12
                A.beam(f @ frame(px, py, h + rp) @ Matrix.Rotation(0.4, 4, "X"), (math.cos(a0) * rp * 1.8, math.sin(a0) * rp * 1.8, 0),
                       (math.cos(a1) * rp * 1.8, math.sin(a1) * rp * 1.8, 0), 0.12, 0.25, GOLD, (0, 0, 1), A.R["Props_Floating"])
        for i in range(24):
            a0 = 2 * PI * i / 24
            if i % 2:
                continue
            A.box(A.glow, f, (math.cos(a0) * R_, math.sin(a0) * R_, 0.05 + 0.01 * k), (0.5, 0.15, 0.06), MANA2, 0.0, Matrix.Rotation(a0 + PI / 2, 3, "Z"))


# =========================================================================================================================
ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), None)
STEPS = [("terrace", terrace), ("curtain", curtain), ("gatehouse", gatehouse), ("gateway", entry_gateway), ("court", courtyard),
         ("dormw", lambda: dorm_wing(-1)), ("dorme", lambda: dorm_wing(1)), ("hall", great_hall), ("lecture", lecture_hall),
         ("library", library), ("obs", observatory), ("paving", paving)]
import time
DEFIGHT = "nodefight" not in sys.argv and "diag" not in sys.argv
ALL_GROUPS = A.groups
for key, fn in STEPS:
    if ONLY and key not in ONLY and key != "paving":
        continue
    t0 = time.time()
    before = {id(g) for _, g in ALL_GROUPS()}
    if DEFIGHT:
        for r in {id(r): r for r in A.R.values()}.values():
            if r.cur.bm.faces:
                r.fresh()
    fn()
    A.R["Stone_Walls"] = WALLS_ROLL
    print("BUILT", key, round(time.time() - t0, 1), "s")
    if DEFIGHT:
        t0 = time.time()
        mine = [(n, g) for n, g in ALL_GROUPS() if id(g) not in before]
        A.groups = lambda mine=mine: mine
        defight(60)
        facefix()
        A.groups = ALL_GROUPS
        print("DEFIGHT", key, round(time.time() - t0, 1), "s")
if DEFIGHT:
    t0 = time.time()
    defight(24)          # what sits between steps: paving against beds, glow against the plinth
    facefix()
    print("DEFIGHT all", round(time.time() - t0, 1), "s")
    merge_parts()


def diag():
    """One pass of the defight test, counting same-facing coplanar overlaps by the pair of meshes involved."""
    from mathutils.geometry import tessellate_polygon, intersect_tri_tri_2d
    faces = []
    for name, g in A.groups():
        for f in g.bm.faces:
            if f.calc_area() > 0.002:
                faces.append((f, name.split("MagicAcad_")[1].rstrip("0123456789")))
    buckets = {}
    for k, (f, nm) in enumerate(faces):
        n = f.normal
        buckets.setdefault((round(n.x * 40), round(n.y * 40), round(n.z * 40), math.floor(n.dot(f.verts[0].co) / 0.05)), []).append(k)
    count, where = {}, {}
    for key, items in buckets.items():
        if len(items) < 2 or len(items) > 3000:
            if len(items) > 3000:
                print("BIG BUCKET", key, len(items), faces[items[0]][1])
            continue
        n = faces[items[0]][0].normal.copy()
        u = n.orthogonal().normalized()
        w = n.cross(u)
        flat = []
        for k in items:
            f = faces[k][0]
            pts = [Vector((v.co.dot(u), v.co.dot(w))) for v in f.verts]
            flat.append((k, n.dot(f.verts[0].co), [[pts[i] for i in t] for t in tessellate_polygon([[p.to_3d() for p in pts]])],
                         Vector((min(p.x for p in pts), min(p.y for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts)))))
        for i in range(len(flat)):
            for j in range(i + 1, len(flat)):
                a, b = flat[i], flat[j]
                if abs(a[1] - b[1]) > 0.04 or faces[a[0]][0].normal.dot(faces[b[0]][0].normal) < 0.9995:
                    continue
                if set(faces[a[0]][0].verts) & set(faces[b[0]][0].verts):
                    continue
                if a[3].x >= b[4].x - 0.02 or b[3].x >= a[4].x - 0.02 or a[3].y >= b[4].y - 0.02 or b[3].y >= a[4].y - 0.02:
                    continue
                if not any(intersect_tri_tri_2d(*ta, *tb) for ta in a[2] for tb in b[2]):
                    continue
                pair = tuple(sorted((faces[a[0]][1], faces[b[0]][1])))
                count[pair] = count.get(pair, 0) + 1
                c = M.inverted() @ faces[a[0]][0].calc_center_median()
                where.setdefault(pair, []).append((round(c.x), round(c.y), round(c.z, 1)))
    for pair, c in sorted(count.items(), key=lambda kv: -kv[1])[:25]:
        print("CLASH", pair, c, where[pair][:6])


if PROF is not None:
    for k, v in sorted(PROF.items(), key=lambda kv: -kv[1])[:45]:
        print("PROF", v, k)
    print("PROFTOTAL", sum(PROF.values()), "bevelled", PROFB[0])
    raise SystemExit

if "diag" in sys.argv:
    diag()
    raise SystemExit

ASSETS = BUILT
publish(ASSETS, 0)
SOLIDS = None
_total, _count, _per = 0, 0, {}
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    _k = "_".join(_o.name.split("_")[1:3]).rstrip("0123456789")
    _per[_k] = _per.get(_k, 0) + _t
    assert _t < 15000, (_o.name, _t)
print(f"MAGICACAD {_count} meshes, {_total} triangles, per group {_per}")
