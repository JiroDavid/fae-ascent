"""The three craft buildings for craft.py. Local frame of each plot: origin at the plot centre on the plot floor, front
door towards local -Y, z up; the building floor inside is FL = 1.5 over the plot floor."""


def rect_stack(x0, y0, x1, y1, z0, z1, g=None):
    """A coursed stone chimney stack on a rectangle, quoined corners, a cap and two pots."""
    A.use(g or "Stone_Chimney")
    A.box(A.stonework, M, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0 - 0.5, y1 - y0 - 0.5, z1 - z0), CORE_C)
    o = rect(x0, y0, x1, y1)
    for i in range(4):
        F = Face(o[i], o[(i + 1) % 4])
        masonry(F.f, -F.L / 2, F.L / 2, z0 + 0.04 * (i % 2), z1 - 0.04 * (i % 2), thick=0.8, big=2.4, courses=(1.25, 1.5, 1.75), colours=LIME + LIMED)
    for i in range(4):
        a, v, c = o[i - 1], o[i], o[(i + 1) % 4]
        quoins(v, Face(a, v).n, Face(v, c).n, z0, z1, 1.8, 1.2, 1.0)
    extrude(A.stonework, M, offset(o, 1.5), "z", z1, z1 + 0.8, TRIM[0])
    extrude(A.stonework, M, offset(o, 0.9), "z", z1 + 0.8, z1 + 1.2, TRIM[1])
    for s in (-1, 1):
        cx, cy = (x0 + x1) / 2 + s * (x1 - x0) * 0.22, (y0 + y1) / 2
        A.tube(A.roof, M, cx, cy, z1 + 1.2, z1 + 2.6, 0.75, 0.6, TEAL[s % 3], 10)
        A.tube(A.roof, M, cx, cy, z1 + 2.6, z1 + 2.9, 0.85, 0.85, TEALD[0], 10)


def landing(x, y_wall, w, z_top=FL, depth=3.0, steps=2):
    """A stone landing in front of a door (door wall outer edge at y_wall, front towards -y) and steps down to 0."""
    A.use("Stone_Base")
    A.box(A.stonework, M, (x, y_wall - depth / 2, (z_top - 0.6) / 2), (w, depth, z_top + 0.6), TRIM[1], 0.12)
    y = y_wall - depth
    for k in range(steps):
        top = z_top - (k + 1) * z_top / (steps + 1)
        A.box(A.stonework, M, (x, y - 0.75, (top - 0.6) / 2), (w + 2 + 2 * k, 1.5, top + 0.6), TRIM[0] if k % 2 else LIMED[0], 0.1)
        y -= 1.5


def door_leaves(x, y_in, w, h, depth_dir=1):
    """Two plank leaves standing open against the inside of the wall (y_in = inner face, the room towards +depth_dir)."""
    for s in (-1, 1):
        cx = x + s * (w / 2 + 0.25)
        A.box(A.R["Body_Interior"], M, (cx, y_in + depth_dir * w / 4, FL + h / 2), (0.4, w / 2 - 0.1, h), OAK2)
        for z in (FL + 1.6, FL + h - 1.4):
            A.box(A.props, M, (cx - s * 0.27, y_in + depth_dir * w / 4, z), (0.12, w / 2 - 0.4, 0.4), IRON)


def trusses(xs, y0, y1, z, cy, ridge_z, colour=OAK):
    """Tie beams across the hall at z with a king post to the ridge and raking struts."""
    b = A.R["Body_Interior"]
    for x in xs:
        A.box(b, M, (x, (y0 + y1) / 2, z + 0.6), (1.0, y1 - y0, 1.2), colour)
        A.box(b, M, (x, cy, (z + 1.2 + ridge_z) / 2), (0.8, 0.8, ridge_z - z - 1.2), colour)
        for s in (-1, 1):
            A.beam(M, (x, cy + s * 0.3, z + 1.4), (x, cy + s * (y1 - y0) * 0.26, z + 1.2 + (ridge_z - z) * 0.42), 0.55, 0.55, OAK2, (1, 0, 0), b)
            A.beam(M, (x, y0 + 0.3 if s < 0 else y1 - 0.3, z - 2.6), (x, y0 + 2.6 if s < 0 else y1 - 2.6, z + 0.05), 0.5, 0.5, OAK2, (1, 0, 0), b)


# =========================================================================================================================
# #19 SMITHY: a stone forge hall with an open timber forge shed, a huge chimney, a raised forge yard on its own podium
# =========================================================================================================================
def smithy():
    start("Smithy", 19, 1919)
    MT = 15.0
    OUT = rect(-31, -6, 12, 22)
    OPEN = [((-12, -6), "door", 6.6, 1.02, 8.52, 2.0),
            ((-24, -6), "arch", 4.4, 5.02, 10.27, 1.8), ((2, -6), "arch", 4.4, 5.02, 10.27, 1.8),
            ((-24, 22), "arch", 4.0, 5.52, 10.52, 1.8), ((-12, 22), "arch", 4.0, 5.52, 10.52, 1.8), ((2, 22), "arch", 4.0, 5.52, 10.52, 1.8),
            ((12, 7), "open", 11.0, 1.02, 6.52, 2.0)]
    PX0, PX1, PY0, PY1 = -34.6, 34.6, -21.5, 25.0

    # -- the podium: the plot is open ground falling 3 to the west, so the smithy stands on its own coursed terrace
    A.use("Stone_Base")
    A.box(A.stonework, M, (0, (PY0 + PY1) / 2, -2.6), (PX1 - PX0 - 0.4, PY1 - PY0 - 0.4, 4.5), CORE_C)
    pod = rect(PX0, PY0, PX1, PY1)
    for i in range(4):
        F = Face(pod[i], pod[(i + 1) % 4])
        holes = [(-21.4 - 0.0, -2.6, -6.0, 1.0)] if i == 0 else []
        masonry(F.f, -F.L / 2, F.L / 2, -4.85 + 0.04 * (i % 2), -0.55, holes, thick=1.0, big=3.8, courses=(1.25, 1.5, 1.75), colours=LIME + LIMED, out_max=0.25)
    ring(A.stonework, pod, -0.7, 0.9, -0.55, 0.05, TRIM, skip=(0,))
    A.box(A.stonework, M, (0, PY0 - 0.35, -0.3), (PX1 - PX0 + 1.8, 1.4, 0.5), TRIM[1])
    flags(A.stonework, PX0 + 0.75, PX1 - 0.75, PY0 + 0.3, -9.2, 0.0, PAVE, 3.4)
    for k, (y, top) in enumerate(((-22.25, -0.65), (-23.75, -1.3), (-25.25, -1.95))):
        A.box(A.stonework, M, (-12.0, y, (top - 4.9) / 2), (18.0 - 0.6 * k, 1.5, top + 4.9), TRIM[k % 2] if k < 2 else LIMED[1], 0.1)
    for s in (-1, 1):
        x = -12.0 + s * 9.9
        A.box(A.stonework, M, (x, -23.0, -1.2), (1.6, 3.0, 2.6), LIME[3], 0.12)
        A.box(A.stonework, M, (x, -23.0, 0.25), (2.0, 3.4, 0.4), TRIM[0], 0.1)

    # -- the forge hall
    plinth(OUT)
    A.use("Stone_Walls", "Body_Frame")
    walls(OUT, OPEN, 1.0, MT, big=3.6)
    ring(A.stonework, OUT, 1.4, 2.5, MT - 0.5, MT, LIMED)
    ring(A.stonework, OUT, -0.3, 2.1, MT, MT + 1.2, TRIM)
    A.roofing(M, -9.5, 8, MT + 1.2, 43, 28, 13.5, TERRA, "x", 2.0, 1.2, PLASTERS[0])
    # a louvred smoke vent riding the ridge
    rz = MT + 1.2 - 0.5 + 13.5
    A.box(A.body, M, (-9.5, 8, rz + 0.9), (7.0, 2.8, 2.2), OAK2)
    for k in range(6):
        for s in (-1, 1):
            A.box(A.body, M, (-12.3 + k * 1.12, 8 + s * 1.5, rz + 0.9), (0.7, 0.3, 1.8), OAK, 0.0, Matrix.Rotation(s * 0.5, 3, "X"))
    A.gable(M, -9.5, 8, rz + 2.0, 7.4, 3.0, 1.5, TERRA, 0.6, 0.4, None, 2.0, False)
    # the gable ends get a round vent and heavy beams
    for x, s in ((-31.0, -1), (12.0, 1)):
        gf = M @ frame(x, 8, MT + 1.2, PI / 2 if s > 0 else -PI / 2)
        extrude(A.body, gf, circle(0, 5.6, 1.5, 12), "y", -0.75, -0.45, OAK)
        extrude(A.glow, gf, circle(0, 5.6, 1.0, 12), "y", -0.6, -0.35, GLOW)

    A.use("Stone_Base", "Body_Interior")
    ROOM = linings(OUT, OPEN, FL, MT, PLASTER_IN)
    flags(A.stonework, -29.0, 10.0, -4.0, 20.0, FL, LIME + LIMED, 3.0, 0.35)
    A.box(A.stonework, M, (-12.0, -6.05, 1.325), (6.4, 3.9, 0.35), TRIM[0])
    A.box(A.stonework, M, (12.0 - 0.05, 7.0, 1.325), (3.9, 10.8, 0.35), TRIM[1])
    door_leaves(-12.0, -4.0, 6.0, 7.8)
    trusses((-25, -17, -9, -1, 7), -5.2, 21.2, 15.9, 8.0, rz - 0.7)
    for y, s in ((-4.6, 1), (20.6, -1)):
        A.box(A.R["Body_Interior"], M, (-9.5, y, MT - 0.4), (39.0, 0.9, 0.8), OAK)
    chandelier(-9.0, 8.0, 11.6, 15.9, 2.6)
    for x in (-21.0, 3.0):
        A.box(A.props, M, (x, 8.0, 15.0), (0.2, 0.2, 1.8), IRON)
        lantern(M, x, 8.0, 14.2, 1.0)

    # shop corner: the counter facing the room, the weapon wall behind it, stools for customers
    counter(-21.0, 4.0, 11.0, 2.6, FL, PI / 2)
    A.box(A.props, M, (-21.0, 1.0, FL + 4.15), (1.6, 2.2, 0.1), hexc("F2E6C8"))
    A.box(A.props, M, (-21.0, 7.0, FL + 4.3), (0.9, 0.9, 0.5), IRON)
    sword(M @ frame(-20.8, 5.2, FL + 4.3) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, 0, 3.0)
    npc(-25.0, 4.0)
    weapon_wall(M @ frame(-29.0, 6.0, FL, PI / 2), -9.0, 9.0, 4.8, 11.2, "sasxs")
    stool(-17.3, 1.0)
    stool(-17.3, 7.5)
    rug(-17.5, 4.2, 4.2, 12.0, WINE)
    A.barrel(M @ frame(-17.5, -2.2, FL), 0, 0, 1.3, 3.0, 0.0)
    for k in range(5):
        sword(M @ frame(-17.5 + math.cos(k * 1.3) * 0.6, -2.2 + math.sin(k * 1.3) * 0.6, FL + 6.4), 0, 0, 0, 3.4, rng.choice(LEATHER))
    # the back of the hall: workbench under a tool wall, a resting bench, ore crates, a display of finished blades
    workbench(-6.0, 18.4, 7.4, 2.8, FL, 0.0)
    npc(-6.0, 15.6)
    stool(-1.2, 15.2)
    tool_wall(M @ frame(-6.0, 20.0, FL, 0.0), -3.5, 3.5, 6.0, 9.8)
    bench_seat(-25.5, 18.5, 6.0, FL, 0.0, back=True)
    A.crate(M @ frame(7.2, 18.2, FL), 0, 0, 2.6, 0.0)
    A.crate(M @ frame(7.2, 18.2, FL + 2.6), 0, 0, 2.0, 0.0)
    A.crate(M @ frame(7.6, 14.9, FL), 0, 0, 2.2, 0.0)
    for k in range(7):
        A.props.blob(W(7.2 + rng.uniform(-0.8, 0.8), 18.2 + rng.uniform(-0.8, 0.8), FL + 4.7), rng.uniform(0.35, 0.55), rng.choice(GRIT + [COAL]))

    # -- the forge shed: a lean-to of heavy timber against the hall, open to the yard, the great forge at the back
    A.use("Stone_Base", "Body_Frame")
    A.box(A.stonework, M, (23.1, 6.7, -0.2), (22.2, 31.4, 2.6), CORE_C)
    flags(A.stonework, 13.95, 33.4, -7.8, 21.7, FL, LIMED + GRIT[:2], 2.8, 0.4)
    A.box(A.stonework, M, (23.5, -9.7, 0.2), (19.0, 1.5, 1.0), TRIM[1], 0.1)
    A.use("Stone_Walls")
    Fb = Face((33.8, 22.0), (12.0, 22.0))
    masonry(Fb.f, -Fb.L / 2, Fb.L / 2, 1.0, 10.5, big=3.4)
    Fe = Face((33.8, -1.0), (33.8, 22.0))
    masonry(Fe.f, -Fe.L / 2, Fe.L / 2, 1.0, 4.4, thick=1.2, big=2.8)
    A.box(A.stonework, M, (34.0, 10.5, 4.65), (2.0, 23.6, 0.5), TRIM[0], 0.1)
    quoins((33.8, 22.0), Face((33.8, -1.0), (33.8, 22.0)).n, Fb.n, 1.0, 10.5, 2.6, 1.8, 1.6)
    ZE, RISE, EX = 11.5, 5.0, 34.9

    def zr(x):
        return ZE + RISE * (EX - x) / (EX - 12.0) - 0.55

    # the gable fill over the back wall, plastered with timbers
    extrude(A.body, M @ frame(0, 0, 0), [(12.4, 10.5), (33.6, 10.5), (33.6, zr(33.6) - 0.1), (12.4, zr(12.4) - 0.1)], "y", 21.9, 22.5, PLASTERS[0])
    for x in (16.0, 22.0, 28.0):
        A.box(A.body, M, (x, 22.65, (10.5 + zr(x)) / 2), (0.7, 0.4, zr(x) - 10.6), OAK)
    A.beam(M, (12.4, 22.7, 10.9), (33.6, 22.7, 10.9), 0.7, 0.45, OAK2, (0, 1, 0))
    slope_roof(M @ frame(EX, 7.0, 0, PI / 2), 33.4, EX - 11.4, ZE, RISE * (EX - 11.4) / (EX - 12.0), TERRA)
    for x, y in ((14.4, -8.0), (23.6, -8.0), (33.0, -8.0), (33.0, 3.0), (33.0, 13.0)):
        top = zr(x) - 1.0
        z0 = 4.9 if y > 0 else FL
        A.box(A.body, M, (x, y, (z0 + top) / 2), (1.3, 1.3, top - z0), OAK)
        A.box(A.stonework, M, (x, y, z0 + 0.35), (1.9, 1.9, 0.7), LIMED[0], 0.1)
        for s in ((-1, 1) if y < 0 else (-1,)):
            if y < 0:
                A.beam(M, (x + s * 0.4, y, top - 2.6), (x + s * 2.6, y, top - 0.1), 0.55, 0.55, OAK2, (0, 1, 0))
    A.beam(M, (12.6, -8.0, zr(12.6) - 0.6), (34.2, -8.0, zr(34.2) - 0.6), 1.0, 1.0, OAK, (0, -1, 0))
    A.beam(M, (33.0, -8.6, zr(33.0) - 0.75), (33.0, 22.0, zr(33.0) - 0.75), 0.9, 0.9, OAK, (1, 0, 0))
    for k in range(10):
        y = -6.2 + k * 3.0
        A.beam(M, (12.4, y, zr(12.4) - 0.42), (34.6, y, zr(34.6) - 0.42), 0.6, 0.6, OAK2, (0, -1, 0))

    # the great forge: a stone hearth with an ember bed, a copper hood, the chimney stack through the roof
    g = A.piece("Station")
    A.box(g, M, (23.0, 18.6, 2.85), (13.0, 6.2, 2.7), LIMED[1], 0.12)
    for x0, x1, y0, y1 in ((16.6, 29.4, 15.6, 16.6), (16.6, 29.4, 20.6, 21.6), (16.6, 17.6, 16.6, 20.6), (28.4, 29.4, 16.6, 20.6)):
        A.box(g, M, ((x0 + x1) / 2, (y0 + y1) / 2, 4.6), (x1 - x0, y1 - y0, 0.9), TRIM[0], 0.1)
    A.box(A.props, M, (23.0, 18.6, 4.35), (10.6, 3.8, 0.3), COAL)
    A.box(A.glow, M, (23.0, 18.4, 4.55), (5.0, 2.2, 0.35), EMBER)
    for k in range(10):
        A.props.blob(W(23.0 + rng.uniform(-4.5, 4.5), 18.6 + rng.uniform(-1.4, 1.4), 4.6), rng.uniform(0.3, 0.5), COAL)
    for x in (19.5, 26.5):
        A.box(g, M, (x, 15.4, 2.4), (2.4, 0.3, 1.6), COAL)
    hood = [(16.4, 15.4, 9.0), (29.6, 15.4, 9.0), (29.6, 21.8, 9.0), (16.4, 21.8, 9.0),
            (19.8, 17.0, 13.0), (26.2, 17.0, 13.0), (26.2, 21.8, 13.0), (19.8, 21.8, 13.0)]
    A.add(g, M, hood, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], TEALD[0])
    A.box(g, M, (23.0, 18.6, 8.75), (13.6, 6.8, 0.5), TEAL[2])
    for x in (16.8, 29.2):
        A.box(g, M, (x, 15.8, 6.9), (0.5, 0.5, 3.8), IRON)
    A.box(A.props, M, (23.0, 15.05, 7.9), (12.0, 0.25, 0.3), IRON)
    for k in range(6):
        x = 18.4 + k * 1.8
        for s in (-1, 1):
            A.beam(M, (x, 14.85, 7.8), (x + s * 0.35, 14.85, 4.9 + 0.3 * (k % 2)), 0.16, 0.14, IRON, (0, -1, 0), A.props)
    npc(23.0, 13.2)
    rect_stack(19.6, 17.0, 26.4, 23.0, 13.0, 37.0)
    A.use("Stone_Walls", "Body_Frame")
    # bellows on a frame beside the hearth
    bf = M @ frame(31.2, 18.4, FL + 2.2)
    A.box(A.props, bf, (0, 0, 1.0), (2.6, 3.4, 0.3), LIGHTWOOD)
    A.box(A.props, bf, (0, 0, 2.2), (2.6, 3.4, 0.3), LIGHTWOOD)
    A.add(A.props, bf, [(-1.2, -1.6, 1.15), (1.2, -1.6, 1.15), (1.2, 1.6, 1.15), (-1.2, 1.6, 1.15), (-1.0, -1.4, 2.05), (1.0, -1.4, 2.05), (1.0, 1.4, 2.05), (-1.0, 1.4, 2.05)],
          [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], LEATHER[0])
    A.beam(bf, (-1.3, 0, 1.6), (-3.0, 0, 1.0), 0.4, 0.4, IRON, (0, 1, 0), A.props)
    for s in (-1, 1):
        A.box(A.props, bf, (0.8, s * 1.4, -1.1), (0.4, 0.4, 2.2), OAK)
    A.beam(bf, (1.3, 0, 2.4), (2.4, 0, 4.4), 0.3, 0.3, OAK, (0, 1, 0), A.props)
    # coal bin
    A.box(A.props, M, (14.2, 18.8, FL + 1.1), (3.2, 4.6, 2.2), OAK2)
    for k in range(9):
        A.props.blob(W(14.2 + rng.uniform(-1.0, 1.0), 18.8 + rng.uniform(-1.6, 1.6), FL + 2.3), rng.uniform(0.4, 0.6), COAL)
    # anvils, the quench trough, the grindstone and a bench for the smiths
    for x, y, yaw in ((19.6, 8.6, 0.15), (25.8, 6.0, -0.25)):
        g = A.piece("Station")
        anvil(M @ frame(x, y, FL, yaw), g)
        npc(x - 0.6, y - 3.0)
    trough(32.0, 12.4, 5.8, 2.6, FL, PI / 2)
    A.beam(M, (32.2, 11.2, FL + 2.9), (31.0, 10.0, FL + 3.6), 0.2, 0.2, IRON, (0, 0, 1), A.props)
    grindstone(16.2, -3.4, FL, 0.0)
    bench_seat(32.0, 3.0, 5.4, FL, -PI / 2)
    tool_wall(M @ frame(31.6, 21.75, FL, 0.0), -1.6, 1.6, 6.0, 9.6)

    # -- the forge yard in front
    landing(-12.0, -8.0, 10.0, FL, 3.4, 2)
    hang_sign(M, -4.0, -7.6, 12.5, "anvil")
    banner("Emblem", M, -18.8, -8.05, 14.2, 3.6, 7.8)
    Ff = Face(OUT[0], OUT[1])
    for x in (-16.6, -7.4):
        wall_lantern(Ff.f, Ff.lx((x, -6)), 8.6)
    bench_seat(8.0, -10.4, 5.0, 0.0, 0.0, back=False)
    for x, y in ((-31.6, -12.0), (-28.8, -11.4)):
        A.barrel(M @ frame(x, y, 0), 0, 0, 1.4, 3.4, 0.0)
    A.crate(M @ frame(-31.6, -15.4, 0), 0, 0, 2.6, 0.0)
    A.crate(M @ frame(-31.6, -15.4, 2.6), 0, 0, 2.0, 0.0)
    # an ore cart
    cf = M @ frame(-25.0, -17.0, 0, 0.3)
    A.box(A.props, cf, (0, 0, 2.6), (5.2, 3.0, 1.8), LIGHTWOOD)
    A.box(A.props, cf, (0, 0, 1.6), (5.6, 3.2, 0.3), OAK)
    for s in (-1, 1):
        w = cf @ frame(0.6, s * 1.75, 1.7) @ Matrix.Rotation(PI / 2, 4, "X")
        A.tube(A.props, w, 0, 0, -0.25, 0.25, 1.7, 1.7, OAK2, 12)
        A.tube(A.props, w, 0, 0, -0.35, 0.35, 0.4, 0.4, IRON, 8)
    A.beam(cf, (-2.6, -0.6, 2.2), (-5.4, -0.6, 1.0), 0.3, 0.3, OAK)
    A.beam(cf, (-2.6, 0.6, 2.2), (-5.4, 0.6, 1.0), 0.3, 0.3, OAK)
    for k in range(10):
        A.props.blob(cf @ Vector((rng.uniform(-2, 2), rng.uniform(-1, 1), 3.6)), rng.uniform(0.5, 0.75), rng.choice(GRIT + [COAL, hexc("A0603A")]))
    # an outdoor anvil and a cooling rack of fresh blades
    anvil(M @ frame(20.0, -14.6, 0, 0.4), A.props)
    rf = M @ frame(4.0, -14.0, 0)
    for s in (-1, 1):
        A.beam(rf, (s * 3.0, -0.9, 0), (s * 3.0, 0, 5.0), 0.4, 0.4, OAK)
        A.beam(rf, (s * 3.0, 0.9, 0), (s * 3.0, 0, 5.0), 0.4, 0.4, OAK)
    A.box(A.props, rf, (0, 0, 4.8), (6.8, 0.4, 0.4), OAK2)
    for k in range(5):
        sword(rf, -2.5 + k * 1.25, -0.35, 4.6, 2.9, rng.choice(LEATHER))
    # coal heap in a stone bin, a log stack
    A.box(A.stonework, M, (28.5, -16.5, 0.6), (6.0, 0.8, 1.6), LIME[3], 0.1)
    for s in (-1, 1):
        A.box(A.stonework, M, (28.5 + s * 2.6, -14.6, 0.6), (0.8, 3.0, 1.6), LIME[1], 0.1)
    for k in range(16):
        A.props.blob(W(28.5 + rng.uniform(-2, 2), -14.4 + rng.uniform(-1.4, 1.4), 0.5 + rng.uniform(0, 1.0)), rng.uniform(0.6, 0.9), COAL, 0.62 + 0.03 * k)
    logs(M @ frame(-31.6, -19.5, 0), 0, 0, 9, 3.6, 0.55)
    defight()


# =========================================================================================================================
# #20 ARTISANS' WORKSHOP: stone ground storey, half-timbered upper storey with its gable to the street, a big workroom
# with a loft and stair, a water wheel fed from a cistern tower, and an open work yard under a lean-to
# =========================================================================================================================
def workshop():
    start("Workshop", 20, 2020)
    MT, Z2, Z3 = 13.0, 14.2, 26.4
    OUT = rect(-14, -14, 22, 20)
    OPEN = [((4, -14), "door", 7.0, 1.02, 7.52, 1.8), ((-7, -14), "arch", 4.4, 4.52, 8.52, 1.8), ((15, -14), "arch", 4.4, 4.52, 8.52, 1.8),
            ((22, -9), "arch", 4.0, 4.52, 8.52, 1.8), ((22, 13), "arch", 4.0, 4.52, 8.52, 1.8),
            ((-4, 20), "arch", 4.0, 4.52, 8.52, 1.8), ((12, 20), "arch", 4.0, 4.52, 8.52, 1.8),
            ((-14, -4), "arch", 4.0, 4.52, 8.52, 1.8), ((-14, 13.5), "door", 5.4, 1.02, 7.82, 1.6)]
    plinth(OUT)
    A.use("Stone_Walls", "Body_Frame")
    walls(OUT, OPEN, 1.0, MT, big=3.2, courses=(1.5, 1.75, 2.0))
    ring(A.stonework, OUT, 1.4, 2.5, MT - 0.5, MT, LIMED)
    ring(A.stonework, OUT, -0.3, 2.1, MT, Z2, TRIM)
    # the timber storey: plastered walls with half timbering outside and posts inside
    H2 = Z3 - Z2
    bays = {0: "bwxwb", 1: "bwbwb", 2: "wbxbw", 3: "bwbwb"}
    for i in range(4):
        F = Face(OUT[i], OUT[(i + 1) % 4], Z2)
        side = i in (1, 3)
        L = F.L - (2.3 if side else 0.0)
        A.box(A.body, F.f, (0, 0.65, H2 / 2), (L, 1.0, H2), PLASTERS[0])
        A.timber(F.f, F.L, H2, bays[i], SHUT["teal"], i == 0, side)
        n = len(bays[i])
        step = F.L / n
        for k in range(n + 1):
            x = -F.L / 2 + k * step
            if side and k in (0, n):
                continue
            A.box(A.R["Body_Interior"], F.f, (max(-L / 2 + 0.4, min(L / 2 - 0.4, x)), 1.32, H2 / 2), (0.7, 0.34, H2 - 0.2), OAK)
        for k, kind in enumerate(bays[i]):
            if kind == "w":
                x = -F.L / 2 + (k + 0.5) * step
                w = min(step - 2.0, 4.4)
                tall = H2 * 0.46
                A.box(A.glow, F.f, (x, 1.21, H2 * 0.57), (w, 0.1, tall), GLOW)
                for s in (-1, 1):
                    A.box(A.R["Body_Interior"], F.f, (x + s * (w / 2 + 0.2), 1.27, H2 * 0.57), (0.4, 0.22, tall + 0.8), OAK2)
                    A.box(A.R["Body_Interior"], F.f, (x, 1.29, H2 * 0.57 + s * (tall / 2 + 0.2)), (w, 0.26, 0.4), OAK2)
    A.roofing(M, 4, 3, Z3, 36, 34, 16, TERRA, "y", 2.0, 1.2, PLASTERS[1])
    rz = Z3 - 0.5 + 16
    # front gable: loading door, hoist beam with a pulley and a crate on the rope, two small windows
    gf = M @ frame(4, -14, Z3)
    A.gable_front(M, 4, -14, Z3, 36, 16, 0)
    A.box(A.body, gf, (0, -0.4, 4.4), (3.8, 0.4, 5.0), OAK2)
    for s in (-1, 1):
        A.box(A.body, gf, (s * 2.15, -0.55, 4.4), (0.5, 0.55, 5.6), OAK)
        A.win(gf, s * 7.0, 2.6, 2.4, 2.8, None, False, -0.15)
    A.box(A.body, gf, (0, -0.55, 7.15), (4.8, 0.55, 0.5), OAK)
    A.beam(gf, (0, 0.5, 9.4), (0, -5.0, 9.4), 0.9, 0.9, OAK, (1, 0, 0))
    A.beam(gf, (0, -0.4, 7.6), (0, -3.0, 9.2), 0.5, 0.5, OAK2, (1, 0, 0))
    hook = gf @ frame(0, -4.4, 8.5) @ Matrix.Rotation(PI / 2, 4, "Y")
    A.tube(A.props, hook, 0, 0, -0.2, 0.2, 0.6, 0.6, IRON, 10)
    A.box(A.props, gf, (0, -4.4, 3.4), (0.12, 0.12, 9.8), hexc("C9B07A"))
    A.crate(gf, 0, -4.4, 2.0, -3.6)
    A.box(A.body, gf, (0, -0.25, 13.0), (1.8, 0.4, 1.8), OAK2)

    # -- inside: the workroom, plank floor, linings, the loft and its stair
    A.use("Stone_Base", "Body_Interior")
    ROOM = linings(OUT, OPEN, FL, MT, PLASTER_IN)
    for k in range(27):
        x = -12.0 + (k + 0.5) * 32.0 / 27
        y, j = -12.0, 0
        cut = [-12.0] + sorted({rng.uniform(-6, 0) + (k % 3) * 3.0, rng.uniform(6, 12)}) + [18.0]
        for a, b in zip(cut, cut[1:]):
            A.box(A.stonework, M, (x, (a + b) / 2, 1.33), (32.0 / 27 - 0.1, b - a - 0.1, 0.34), (LIGHTWOOD, OAK2, TIMBER)[(k + j) % 3])
            j += 1
    A.box(A.stonework, M, (4.0, -14.05, 1.325), (6.8, 3.9, 0.35), TRIM[0])
    A.box(A.stonework, M, (-14.0 + 0.05, 13.5, 1.325), (3.9, 5.2, 0.35), TRIM[0])
    door_leaves(4.0, -12.0, 6.6, 8.0)
    ring(A.R["Body_Interior"], OUT, -2.35, -0.35, 12.55, 13.9, [OAK])
    # loft deck on joists and a beam with two posts, a railing, an eleven-step stair along the east wall
    b = A.R["Body_Interior"]
    DK = 14.25
    A.box(b, M, (4.0, 13.9, DK - 0.3), (34.0, 9.8, 0.6), OAK2)
    for k in range(14):
        A.box(b, M, (-11.4 + k * 2.4, 13.9, DK - 1.0), (0.6, 9.8, 0.8), OAK)
    A.box(b, M, (2.0, 9.4, DK - 1.05), (28.0, 1.0, 0.9), OAK)
    for x in (-4.5, 9.5):
        A.box(b, M, (x, 9.4, (FL + DK - 1.5) / 2), (1.0, 1.0, DK - 1.5 - FL), OAK)
        for s in (-1, 1):
            A.beam(M, (x + s * 0.3, 9.4, DK - 4.2), (x + s * 2.4, 9.4, DK - 1.55), 0.55, 0.55, OAK2, (0, 1, 0), b)
    for k in range(13):
        x = -11.6 + k * 2.25
        A.box(b, M, (x, 9.25, DK + 1.5), (0.35 if 0 < k < 12 else 0.7, 0.35 if 0 < k < 12 else 0.7, 3.0), OAK)
    A.box(b, M, (2.0, 9.25, DK + 3.15), (27.6, 0.5, 0.4), OAK2)
    A.box(b, M, (2.0, 9.25, DK + 1.4), (27.6, 0.3, 0.3), OAK2)
    steps, tread = 11, 1.75
    rise = (DK - FL) / steps
    y0 = 9.0 - steps * tread
    for k in range(steps):
        top = FL + (k + 1) * rise
        A.box(b, M, (18.1, y0 + (k + 0.5) * tread, (1.25 + top) / 2), (3.8, tread, top - 1.25), LIGHTWOOD if k % 2 else OAK2)
        if k % 2 == 0:
            A.box(b, M, (16.35, y0 + (k + 0.5) * tread, top + 1.6), (0.3, 0.3, 3.2), OAK)
    A.beam(M, (16.35, y0, FL + rise + 3.1), (16.35, 9.0, DK + 3.1), 0.4, 0.45, OAK2, (1, 0, 0), b)
    A.beam(M, (16.3, y0, FL + 0.3), (16.3, 9.0, DK - 0.3), 1.2, 0.3, OAK, (1, 0, 0), b)
    for y in (-6.0, 2.0, 10.0, 18.0):
        A.box(b, M, (4.0, y, Z3 - 0.2), (34.6, 1.0, 1.2), OAK)
        A.box(b, M, (4.0, y, (Z3 + 0.4 + rz - 0.7) / 2), (0.8, 0.8, rz - 0.7 - Z3 - 0.4), OAK)
        for s in (-1, 1):
            A.beam(M, (4.0 + s * 0.3, y, Z3 + 0.6), (4.0 + s * 9.0, y, Z3 + 0.4 + (rz - Z3) * 0.42), 0.55, 0.55, OAK2, (0, 1, 0), b)
            A.beam(M, (4.0 + s * 15.4, y, Z3 - 3.2), (4.0 + s * 13.0, y, Z3 - 0.85), 0.5, 0.5, OAK2, (0, 1, 0), b)
    for x, y in ((4.0, -6.0), (-5.0, 2.0)):
        A.box(A.props, M, (x, y, 23.6), (0.2, 0.2, 2.0), IRON)
        lantern(M, x, y, 22.6, 1.0)
    chandelier(4.0, 3.0, 17.0, Z3 - 0.8, 2.4, 8)

    # front left: the shop counter with shelves of finished goods behind it
    counter(-5.6, -7.6, 7.0, 2.4, FL, PI / 2)
    npc(-8.8, -8.0)
    shelf(M @ frame(-12.0, -9.2, FL, PI / 2), 0.0, 5.2, 0.8, 3, 1.4, 2.1)
    for k in range(3):
        A.tube(A.props, M, -5.6, -9.6 + k * 1.3, FL + 4.2, FL + 4.2 + 0.6 + 0.3 * k, 0.45, 0.35, rng.choice(LEATHER), 8)
    # west: a long bench under the big tool wall
    g, _ = workbench(-10.2, 2.4, 7.2, 2.8, FL, PI / 2)
    npc(-7.2, 1.0)
    stool(-7.0, 5.4)
    tool_wall(M @ frame(-12.0, 3.6, FL, PI / 2), -4.6, 4.6, 5.0, 10.4)
    # east: a pole lathe and an assembly table with a chair half built
    g = A.piece("Station")
    lf = M @ frame(9.75, -1.0, FL, PI / 2)
    for s in (-1, 1):
        A.box(g, lf, (0, s * 0.5, 3.0), (6.0, 0.5, 0.6), OAK2)
        for x in (-2.6, 2.6):
            A.box(g, lf, (x, s * 0.5, 1.35), (0.5, 0.5, 2.7), OAK)
    A.box(g, lf, (-2.4, 0, 3.9), (1.0, 1.4, 1.2), OAK)
    A.box(g, lf, (2.2, 0, 3.8), (0.8, 1.2, 1.0), OAK)
    A.tube(A.props, lf @ frame(0, 0, 4.0) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -1.9, 1.8, 0.35, 0.35, LIGHTWOOD, 8)
    A.box(A.props, lf, (0, -0.6, 3.5), (3.6, 0.3, 0.3), IRON)
    A.box(g, lf, (0.5, -0.4, 0.3), (2.0, 1.0, 0.25), OAK2)
    A.beam(lf, (-2.6, 0.9, 3.0), (2.6, 0.9, 9.0), 0.3, 0.3, LIGHTWOOD, (0, 1, 0), A.props)
    npc(13.0, -1.0)
    g = A.piece("Station")
    tf = M @ frame(10.25, 6.0, FL)
    A.box(g, tf, (0, 0, 3.3), (3.5, 4.0, 0.45), LIGHTWOOD)
    legs(g, tf, 3.5, 4.0, 3.1, 0.5, 0.4)
    A.box(A.props, tf, (0.2, 0.3, 3.8), (1.6, 1.6, 0.25), LIGHTWOOD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.props, tf, (0.2 + sx * 0.65, 0.3 + sy * 0.65, 4.4), (0.22, 0.22, 1.0), OAK)
    A.box(A.props, tf, (-1.1, -1.3, 3.65), (0.9, 0.5, 0.25), IRON)
    # under the loft: the carving bench on the back wall, a potter's wheel, materials
    g, _ = workbench(0.0, 16.6, 8.0, 2.6, FL, 0.0)
    for k in range(3):
        A.tube(A.props, M, -2.5 + k * 1.4, 16.6, FL + 3.8, FL + 3.8 + 1.0 + 0.4 * k, 0.4, 0.2, LIGHTWOOD, 7)
    npc(0.0, 14.0)
    tool_wall(M @ frame(0.0, 18.0, FL, 0.0), -3.0, 3.0, 5.2, 9.8)
    g = A.piece("Station")
    pf = M @ frame(11.0, 14.2, FL)
    A.box(g, pf, (0, 0, 1.0), (3.6, 3.6, 2.0), OAK2)
    A.tube(g, pf, 0, 0, 2.0, 2.3, 1.3, 1.3, LIGHTWOOD, 14)
    A.props.blob(pf @ Vector((0, 0, 2.8)), 0.6, hexc("B8765A"), 1.2)
    A.box(A.R["Body_Interior"], M, (16.4, 16.4, FL + 1.7), (2.4, 2.6, 3.4), OAK2)
    for k in range(5):
        A.tube(A.props, M, 15.6 + (k % 3) * 0.6, 16.0 + (k // 3) * 0.8, FL + 3.4, FL + 4.1, 0.3, 0.25, hexc("B8765A"), 8)
    stool(11.0, 11.6)
    shelf(M @ frame(-8.0, 18.0, FL, 0.0), 0.0, 6.0, 0.9, 3, 1.4, 2.2)
    for k in range(6):
        A.box(A.props, M, (-11.2 + (k % 2) * 0.9, 12.4 + (k // 2) * 0.1, FL + 4.5), (0.6, 0.6, 9.0 - k * 0.3), (LIGHTWOOD, OAK2, TIMBER)[k % 3], 0.0,
              Matrix.Rotation(0.06 * (k - 2.5), 3, "Y"))
    rug(4.0, -4.0, 6.0, 7.0, NAVY)
    bench_seat(11.8, -10.8, 5.0, FL, PI, back=True)
    # the loft: drafting desk, stool, stores
    g = A.piece("Station")
    df = M @ frame(-6.0, 15.4, DK)
    A.box(g, df, (0, 0, 3.6), (4.6, 2.8, 0.35), LIGHTWOOD, 0.0, Matrix.Rotation(-0.25, 3, "X"))
    legs(g, df, 4.2, 2.4, 3.3, 0.4, 0.3)
    A.box(A.props, df, (0, -0.1, 3.95), (3.0, 2.0, 0.06), hexc("F2E6C8"), 0.0, Matrix.Rotation(-0.25, 3, "X"))
    stool(-6.0, 12.6, DK)
    npc(5.0, 12.6, DK)
    for k, (x, y) in enumerate(((9.0, 16.8), (11.8, 16.8), (9.6, 14.2), (-10.0, 16.6))):
        A.crate(M @ frame(x, y, DK), 0, 0, 2.4 - 0.2 * (k % 2), 0.0)
    for k in range(4):
        sack(M, 1.0 + k * 1.6, 17.0, DK, 0.9)
    A.barrel(M @ frame(14.8, 15.8, DK), 0, 0, 1.2, 3.0, 0.0)

    # -- the water wheel on the east, fed by a flume from a cistern tower
    A.use("Stone_Base", "Body_Frame")
    A.box(A.stonework, M, (28.0, 2.75, -0.3), (6.0, 30.5, 1.4), LIMED[0], 0.1)
    for x in (24.9, 31.1):
        A.box(A.stonework, M, (x, 2.75, 1.05), (1.0, 30.5, 4.1), rng.choice(LIME), 0.1)
    for y in (-12.05, 17.55):
        A.box(A.stonework, M, (28.0, y, 1.05), (5.2, 0.9, 4.1), LIME[2], 0.1)
    A.box(A.props, M, (28.0, 2.75, 2.3), (5.1, 28.6, 0.3), WATER)
    for y in (-12.05, 17.55):
        A.box(A.stonework, M, (28.0, y, 3.25), (7.4, 1.2, 0.3), TRIM[0])
    for x in (24.9, 31.1):
        A.box(A.stonework, M, (x, 2.75, 3.25), (1.4, 29.2, 0.3), TRIM[1])
    WZ, WY, R = 9.6, 3.0, 8.2
    A.box(A.stonework, M, (32.9, WY, (0.3 + WZ - 0.8) / 2), (1.8, 2.8, WZ - 1.1), LIME[1], 0.1)
    A.box(A.stonework, M, (32.9, WY, WZ - 0.5), (2.2, 3.2, 0.6), TRIM[0], 0.1)
    A.box(A.props, M, (24.3, WY, WZ), (1.4, 2.0, 2.0), IRON)
    wf = M @ frame(28.0, WY, WZ)
    ax = wf @ Matrix.Rotation(PI / 2, 4, "Y")
    A.tube(A.props, ax, 0, 0, -4.2, 5.0, 0.55, 0.55, IRON, 10)
    A.tube(A.props, ax, 0, 0, -1.9, 1.9, 1.5, 1.5, OAK, 12)
    n = 20
    seg = 2 * PI * R / n * 1.04
    for xr in (-1.5, 1.5):
        for k in range(n):
            t = 2 * PI * k / n
            A.box(A.props, wf, (xr, (R + 0.08 * (k % 2)) * math.cos(t), (R + 0.08 * (k % 2)) * math.sin(t)), (0.45 + 0.12 * (k % 2), 0.8, seg), OAK2, 0.0, Matrix.Rotation(t, 3, "X"))
        for k in range(8):
            t = 2 * PI * (k + 0.25) / 8 + (0.2 if xr > 0 else 0.0)
            A.beam(wf, (xr, 1.3 * math.cos(t), 1.3 * math.sin(t)), (xr, (R - 0.3) * math.cos(t), (R - 0.3) * math.sin(t)), 0.4, 0.4, OAK, (1, 0, 0), A.props)
    for k in range(n):
        t = 2 * PI * (k + 0.5) / n
        A.box(A.props, wf, (0, (R - 0.8) * math.cos(t), (R - 0.8) * math.sin(t)), (3.4, 1.8, 0.25), LIGHTWOOD, 0.0, Matrix.Rotation(t, 3, "X"))
    # cistern tower: a coursed stone base, a staved tank with iron hoops, a little cap roof
    TX, TY = 29.0, 20.7
    tb = rect(TX - 3.2, TY - 3.0, TX + 3.2, TY + 3.0)
    A.box(A.stonework, M, (TX, TY, 7.4), (5.9, 5.5, 14.8), CORE_C)
    A.use("Stone_Walls")
    for i in range(4):
        F = Face(tb[i], tb[(i + 1) % 4])
        masonry(F.f, -F.L / 2, F.L / 2, 0.0 + 0.04 * (i % 2), 14.8, thick=0.9, big=2.6, courses=(1.5, 1.75), colours=LIME + LIMED)
    for i in range(4):
        a, v, c = tb[i - 1], tb[i], tb[(i + 1) % 4]
        quoins(v, Face(a, v).n, Face(v, c).n, 0.0, 14.8, 1.8, 1.2, 1.1)
    extrude(A.stonework, M, offset(tb, 1.0), "z", 14.8, 15.4, TRIM[0])
    A.tube(A.body, M, TX, TY, 15.4, 21.4, 3.0, 3.0, LIGHTWOOD, 16)
    for z in (16.2, 18.4, 20.6):
        A.tube(A.props, M, TX, TY, z - 0.2, z + 0.2, 3.08, 3.08, IRON, 16)
    A.tube(A.props, M, TX, TY, 21.0, 21.25, 2.8, 2.8, WATER, 16)
    A.cone(M, TX, TY, 21.8, 3.8, 4.2, TERRA, 4, 14, False)
    for s in (-1, 1):
        A.box(A.body, M, (TX + s * 2.6, TY, 21.6), (0.4, 0.4, 0.8), OAK)
    # the flume on two trestles, overshooting the wheel
    za, zb, ya, yb = 19.6, 18.6, 18.0, 4.4
    fl = A.props
    A.beam(M, (28.0, ya, za), (28.0, yb, zb), 2.2, 0.3, OAK2, (0, 0, 1), fl)
    for s in (-1, 1):
        A.beam(M, (28.0 + s * 1.2, ya, za + 0.65), (28.0 + s * 1.2, yb, zb + 0.65), 1.3, 0.25, OAK, (s, 0, 0), fl)
    A.beam(M, (28.0, ya, za + 0.55), (28.0, yb, zb + 0.55), 2.0, 0.12, WATER, (0, 0, 1), fl)
    A.box(fl, M, (28.0, 3.6, 17.95), (1.8, 0.9, 1.1), WATERD)
    for y in (13.4, 8.6):
        top = zb + (za - zb) * (y - yb) / (ya - yb) - 0.2
        for s in (-1, 1):
            A.box(A.body, M, (28.0 + s * 1.5, y, (3.0 + top) / 2), (0.7, 0.7, top - 3.0), OAK)
        A.box(A.body, M, (28.0, y, top - 0.4), (3.8, 0.8, 0.6), OAK2)
        A.beam(M, (26.6, y, 4.0), (29.4, y, top - 1.0), 0.4, 0.4, OAK2, (0, 1, 0))

    # -- the work yard on the west under a lean-to, walled at the back and west
    A.use("Stone_Base", "Body_Frame")
    EX0, ZE, RISE = -29.6, 9.0, 3.4
    slope_roof(M @ frame(EX0, 5.0, 0, -PI / 2), 29.2, -15.9 - EX0, ZE, RISE, TERRA)

    def zr(x):
        return ZE + RISE * (x - EX0) / (-15.9 - EX0) - 0.55

    for y in (-8.4, 1.0, 10.0, 18.6):
        top = zr(-28.6) - 0.9
        A.box(A.body, M, (-28.6, y, top / 2), (1.0, 1.0, top), OAK)
        A.box(A.stonework, M, (-28.6, y, 0.3), (1.6, 1.6, 0.6), LIMED[0], 0.1)
    A.box(A.body, M, (-28.6, 5.1, zr(-28.6) - 0.5), (1.1, 28.8, 0.9), OAK)
    for k in range(9):
        y = -8.4 + k * 3.375
        A.beam(M, (-29.3, y, zr(-29.3) - 0.4), (-16.2, y, zr(-16.2) - 0.4), 0.55, 0.55, OAK2, (0, -1, 0))
    for x0, y0, x1, y1 in ((-32.8, -22.0, -32.8, 23.2), (-32.8, 23.2, -16.6, 23.2)):
        L = math.hypot(x1 - x0, y1 - y0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        yaw = math.atan2(y1 - y0, x1 - x0)
        f = M @ frame(cx, cy, 0, yaw)
        A.box(A.stonework, f, (0, 0, 0.9), (L, 1.2, 2.4), LIME[1], 0.1)
        A.box(A.stonework, f, (0, 0, 2.3), (L + 0.4, 1.5, 0.4), TRIM[0], 0.1)
        for k in range(int(L / 2.2) + 1):
            A.box(A.body, f, (-L / 2 + 0.2 + k * (L - 0.4) / int(L / 2.2), 0, 3.9), (0.35, 0.3, 2.8), OAK)
        A.box(A.body, f, (0, -0.25, 4.6), (L, 0.25, 0.4), OAK2)
        A.box(A.body, f, (0, -0.25, 3.3), (L, 0.25, 0.4), OAK2)
    # sawbench, lumber rack, chopping block, a handcart, a yard bench
    g = A.piece("Station")
    sf = M @ frame(-22.5, 0.5, 0)
    for x in (-2.0, 2.0):
        for s in (-1, 1):
            A.beam(sf, (x, s * 0.9, 0.0), (x, 0, 2.9), 0.35, 0.35, OAK, (1, 0, 0), g)
        A.box(g, sf, (x, 0, 2.95), (0.5, 1.2, 0.35), OAK2)
    A.box(g, sf, (0, 0, 3.35), (7.5, 1.6, 0.45), LIGHTWOOD)
    A.box(A.props, sf, (1.6, -0.2, 4.0), (0.12, 2.4, 0.9), STEEL[1])
    A.box(A.props, sf, (1.6, -1.6, 4.1), (0.3, 0.8, 0.8), LIGHTWOOD)
    npc(-22.5, -2.4, 0.0)
    rf = M @ frame(-26.0, 12.5, 0)
    for y in (-3.6, 0.0, 3.6):
        A.box(A.props, rf, (0, y, 3.0), (2.4, 0.5, 6.0), OAK)
        for z in (1.4, 3.4, 5.4):
            A.box(A.props, rf, (0, y, z), (3.0, 0.6, 0.3), OAK2)
    for z in (1.4, 3.4, 5.4):
        for k in range(3):
            A.box(A.props, rf, (-0.9 + k * 0.9, 0, z + 0.4), (0.8, 9.0 - k * 0.4, 0.5), (LIGHTWOOD, TIMBER, OAK2)[(k + int(z)) % 3])
    cb = M @ frame(-20.0, 9.5, 0)
    A.tube(A.props, cb, 0, 0, 0, 2.2, 1.2, 1.1, LIGHTWOOD, 10)
    axe(cb @ Matrix.Rotation(0.5, 4, "Y"), 0.6, 0, 4.0, 3.0)
    logs(M @ frame(-31.0, -14.0, 0) @ Matrix.Rotation(PI / 2, 4, "Z"), 0, 0, 9, 3.6, 0.55)
    bench_seat(-30.6, -3.0, 5.0, 0.0, PI / 2, back=True)
    hf = M @ frame(-21.0, -12.0, 0, 0.6)
    A.box(A.props, hf, (0, 0, 2.2), (4.6, 2.8, 1.4), LIGHTWOOD)
    w = hf @ frame(0.8, 0, 1.4) @ Matrix.Rotation(PI / 2, 4, "X")
    A.tube(A.props, w, 0, 0, -1.7, 1.7, 1.4, 1.4, OAK2, 12)
    for s in (-1, 1):
        A.beam(hf, (-2.2, s * 1.0, 1.8), (-4.8, s * 1.0, 1.0), 0.3, 0.3, OAK)
    for k in range(4):
        A.box(A.props, hf, (rng.uniform(-1, 1), rng.uniform(-0.5, 0.5), 3.1 + k * 0.4), (4.0, 0.6, 0.35), LIGHTWOOD)

    # -- the front: landing and steps, sign, banners on the timber storey, lanterns, wares outside
    landing(4.0, -16.0, 11.0, FL, 3.0, 2)
    A.use("Stone_Base")
    A.box(A.stonework, M, (-17.9, 13.5, 0.45), (3.4, 6.4, 2.1), TRIM[1], 0.12)
    A.box(A.stonework, M, (-20.35, 13.5, 0.2), (1.5, 7.4, 1.6), LIMED[0], 0.1)
    hang_sign(M, -1.4, -15.6, 12.0, "saw")
    for nm, x in (("West", -10.4), ("East", 18.4)):
        banner(nm, M, x, -15.15, Z3 - 1.0, 3.6, 8.0, NAVY)
    Ff = Face(OUT[0], OUT[1])
    for x in (-0.6, 8.6):
        wall_lantern(Ff.f, Ff.lx((x, -14)), 8.0)
    A.table(M @ frame(-8.0, -20.0, 0), 0, 0, 6.0, 2.6, True, 3.0)
    A.crate(M @ frame(16.0, -19.0, 0), 0, 0, 2.6, 0.0)
    A.barrel(M @ frame(19.0, -19.6, 0), 0, 0, 1.3, 3.2, 0.0)
    defight()


# =========================================================================================================================
# #21 ARMOURY: a martial stone hall with a crenellated gate porch, a round corner tower with a copper cone, buttresses,
# lancet windows and a display hall of armour stands, racks and shields
# =========================================================================================================================
def armoury():
    start("Armoury", 21, 2121)
    MT = 18.0
    OUT = rect(-16, -8, 20, 18)
    OPEN = [((2, -8), "door", 6.0, 1.02, 8.52, 1.8), ((14, -8), "lancet", 3.4, 6.02, 13.02, 1.6)] \
        + [((x, 18), "lancet", 3.4, 6.02, 13.02, 1.6) for x in (-2, 6, 14)] \
        + [((-16, 12), "lancet", 3.4, 6.02, 13.02, 1.6)] + [((20, y), "lancet", 3.4, 6.02, 13.02, 1.6) for y in (-3, 14)]
    TX, TY, TR = -16.0, -8.0, 5.4
    plinth(OUT)
    A.use("Stone_Walls", "Body_Frame")
    walls(OUT, OPEN, 1.0, MT, big=3.8, courses=(2.0, 2.25, 2.5), extra_holes={0: [(-18.5, -12.4, 0.0, 30.0)], 3: [(7.4, 13.5, 0.0, 30.0)]})
    ring(A.stonework, OUT, 1.4, 2.5, MT - 0.5, MT, LIMED)
    ring(A.stonework, OUT, -0.3, 2.1, MT, MT + 1.2, TRIM)
    # buttresses on the back, east and west
    for a, b, xs in ((OUT[2], OUT[3], (-8.0, 2.0, 10.0)), (OUT[1], OUT[2], (5.5,)), (OUT[3], OUT[0], (4.0,))):
        F = Face(a, b)
        for p in xs:
            x = F.lx((p, 18)) if a == OUT[2] else F.lx((20, p)) if a == OUT[1] else F.lx((-16, p))
            g = F.f @ frame(x, 0, 0)
            for i, (wid, dep, z0, z1, rise, nxt) in enumerate(((4.4, 2.8, -0.5, 6.52, 1.125, 2.2), (3.8, 2.2, 7.645, 12.27, 1.125, 1.5), (3.2, 1.5, 13.395, 16.52, 1.0, 0.5))):
                A.box(A.stonework, g, (0, -dep / 2, (z0 + z1) / 2), (wid, dep, z1 - z0), LIME[(i + 1) % 5], 0.15)
                extrude(A.stonework, g, [(-dep, z1), (0.0, z1), (0.0, z1 + rise), (-nxt, z1 + rise)], "x", -wid / 2, wid / 2, TRIM[i % 2])
    A.roofing(M, 2, 5, MT + 1.2, 36, 26, 12, GREENR, "x", 1.6, 1.0, LIME[0])
    rz = MT + 1.2 - 0.5 + 12

    # -- the round corner tower: core, coursed drum with slit windows, corbelled parapet, copper cone
    A.use("Stone_Walls")
    A.tube(A.stonework, M, TX, TY, -1.5, 26.0, TR, TR, LIME[1], 24)
    slits = (-2.2, -1.4, PI - 0.4, -0.6)
    n = 22
    chord = 2 * (TR + 1.3) * math.tan(PI / n) * 1.02
    z, row = 1.0, 0
    while z < 24.6:
        h = min(rng.choice((1.75, 2.0, 2.25)), 25.0 - z)
        for i in range(n):
            t = (i + 0.5 * (row % 2)) * 2 * PI / n
            if -0.1 < math.atan2(math.sin(t), math.cos(t)) < PI / 2 + 0.1:
                continue
            cut = any(abs(math.atan2(math.sin(t - a), math.cos(t - a))) * TR < 1.4 and (8.0 < z + h and z < 11.0 or 16.0 < z + h and z < 19.0) for a in slits)
            if cut:
                continue
            o = rng.uniform(0.0, 0.3)
            A.box(A.stonework, M @ frame(TX, TY, 0, t), (TR + 0.5 + o / 2, 0, z + h / 2), (1.3 + o, chord, h - 0.14), rng.choice(LIME), 0.1)
        z += h
        row += 1
    for a in slits:
        for z0, z1 in ((8.0, 11.0), (16.0, 19.0)):
            tf = M @ frame(TX, TY, 0, a)
            A.box(A.glow, tf, (TR + 0.1, 0, (z0 + z1) / 2 + 0.2), (0.3, 0.7, z1 - z0 - 0.6), GLOW)
            A.box(A.stonework, tf, (TR + 0.7, 0, z1 + 0.1), (1.6, 2.6, 0.7), TRIM[0], 0.1)
            A.box(A.stonework, tf, (TR + 0.7, 0, z0 - 0.3), (1.8, 2.4, 0.6), TRIM[1], 0.1)
    annulus(A.stonework, TX, TY, TR - 0.3, TR + 2.2, 25.0, 26.0, TRIM[0], 24)
    for k in range(16):
        t = 2 * PI * k / 16
        A.box(A.stonework, M @ frame(TX, TY, 0, t), (TR + 1.4, 0, 24.3), (1.6, 1.0, 1.4), LIMED[k % 2], 0.1)
    annulus(A.stonework, TX, TY, TR + 1.1, TR + 2.1, 26.0, 27.2, LIME[2], 24)
    for k in range(12):
        t = 2 * PI * (k + 0.5) / 12
        A.box(A.stonework, M @ frame(TX, TY, 0, t), (TR + 1.6, 0, 28.05), (1.0, 1.8, 1.7), rng.choice(LIME), 0.1)
    A.cone(M, TX, TY, 26.2, 6.6, 13.5, TEAL, 9, 26, False)

    # -- the gate porch: a short vaulted passage with a crenellated roof, a crest over the arch
    PO = rect(-4, -14, 8, -8)
    A.use("Stone_Base")
    extrude(A.stonework, M, offset(PO, 2.6), "z", -1.5, 0.45, LIMED[1])
    extrude(A.stonework, M, offset(PO, 1.9), "z", -1.0, 1.1, LIMED[0])
    A.use("Stone_Walls")
    PO_OPEN = [((2, -14), "door", 7.0, 1.02, 8.02, 1.8), ((8, -11), "lancet", 2.4, 5.02, 9.52, 1.4), ((-4, -11), "lancet", 2.4, 5.02, 9.52, 1.4)]
    walls(PO, PO_OPEN, 1.0, 14.0, big=3.4, courses=(1.75, 2.0, 2.25), edges={0, 1, 3})
    A.box(A.stonework, M, (2.0, -11.9, 14.4), (15.6, 7.8, 0.8), TRIM[1], 0.1)
    for k in range(7):
        x = -4.8 + k * 2.27
        A.box(A.stonework, M, (x, -15.6, 13.6), (1.0, 1.4, 1.0), LIMED[0], 0.1)
    for side in ((-5.8, -15.8, 9.8, -15.8), (9.8, -15.8, 9.8, -8.2), (-5.8, -8.2, -5.8, -15.8)):
        x0, y0, x1, y1 = side
        L = math.hypot(x1 - x0, y1 - y0)
        f = M @ frame((x0 + x1) / 2, (y0 + y1) / 2, 0, math.atan2(y1 - y0, x1 - x0))
        A.box(A.stonework, f, (0, 0.5, 15.35), (L, 1.0, 1.1), LIME[3], 0.1)
        for k in range(int(L / 2.4) + 1):
            if k % 2 == 0:
                A.box(A.stonework, f, (-L / 2 + 0.5 + k * (L - 1.0) / int(L / 2.4), 0.5, 16.75), (1.0 + 0.5, 1.0, 1.7), rng.choice(LIME), 0.1)
    linings(PO, PO_OPEN, FL, 13.2, LIME[2], edges={0, 1, 3}, wains=False)
    A.use("Stone_Base", "Body_Interior")
    A.box(A.stonework, M, (2.0, -11.0, 13.6), (8.6, 4.8, 0.8), LIME[3])
    for x in (-1.0, 2.0, 5.0):
        A.box(A.R["Body_Interior"], M, (x, -11.0, 12.9), (0.6, 4.6, 0.6), OAK)
    A.box(A.stonework, M, (2.0, -10.95, 1.325), (8.0, 9.9, 0.35), TRIM[0])
    lantern(M, 2.0, -11.0, 12.6, 0.9)
    shield(M, 2.0, -15.9, 16.0, 3.4, NAVY, "heater")
    for s in (-1, 1):
        A.box(A.props, M @ frame(2.0, -15.95, 16.2) @ Matrix.Rotation(s * PI / 4, 4, "Y"), (0, 0, 0), (0.35, 0.12, 5.4), BLADE)
    landing(2.0, -16.0, 11.0, FL, 1.9, 2)
    for x in (-6.4, 10.4):
        brazier(x, -18.4)

    # -- the display hall
    A.use("Stone_Base", "Body_Interior")
    ROOM = linings(OUT, OPEN, FL, MT, LIME[2], wains=False, skip_holes={0: [(-17.0, -12.6, 0.0, 30.0)], 3: [(7.6, 13.5, 0.0, 30.0)]})
    tiles(A.stonework, -14.0, 18.0, -6.0, 16.0, 2.75, FL, [LIME[2], LIMED[0]], 0.35)
    door_leaves(2.0, -6.0, 5.6, 7.6)
    rug(2.0, 3.4, 4.6, 18.0, WINE)
    for x in (-10.0, -2.0, 6.0, 14.0):
        A.box(A.R["Body_Interior"], M, (x, 5.0, MT + 0.3), (1.0, 25.4, 1.2), OAK)
        A.box(A.R["Body_Interior"], M, (x, 5.0, (MT + 1.5 + rz - 0.7) / 2), (0.8, 0.8, rz - 0.7 - MT - 1.5), OAK)
        for y, s in ((-6.0, 1), (16.0, -1)):
            A.box(A.stonework, M, (x, y + s * 0.6, MT - 1.1), (1.4, 1.2, 1.6), TRIM[0], 0.1)
            A.beam(M, (x, y + s * 0.4, MT - 2.4), (x, y + s * 3.0, MT - 0.05), 0.6, 0.6, OAK2, (1, 0, 0), A.R["Body_Interior"])
            A.beam(M, (x, 5.0 - s * 0.3, MT + 1.6), (x, 5.0 - s * 6.5, MT + 1.6 + (rz - MT) * 0.4), 0.55, 0.55, OAK2, (1, 0, 0), A.R["Body_Interior"])
    for cx in (-6.0, 10.0):
        chandelier(cx, 5.0, 12.2, MT - 0.1, 2.6)
    # west: weapon racks, a waiting bench below them, three armour stands facing the aisle
    weapon_wall(M @ frame(-14.0, 1.5, FL, PI / 2), -6.5, 6.5, 5.0, 11.5, "sxas")
    bench_seat(-12.9, 1.5, 5.0, FL, PI / 2)
    for k, y in enumerate((-3.5, 1.0, 5.5)):
        armour_stand(-7.5, y, FL, PI / 2, STEEL[k % 3], CLOTHS[k])
    npc(-10.4, -4.6)
    # the fitting corner: a round dais before a tall mirror, a tailor's stand, the measuring table
    g = A.piece("Station")
    A.tube(g, M, -9.5, 13.6, FL, FL + 0.6, 2.3, 2.3, OAK2, 16)
    A.tube(g, M, -9.5, 13.6, FL + 0.6, FL + 0.9, 2.0, 2.0, WINE, 16)
    A.box(A.R["Body_Interior"], M, (-9.5, 15.7, FL + 5.0), (3.4, 0.4, 8.0), OAK)
    A.box(A.glow, M, (-9.5, 15.45, FL + 5.0), (2.6, 0.12, 7.0), hexc("D6E2EA"))
    npc(-6.6, 12.6)
    armour_stand(-4.2, 14.2, FL, 0.0, None, NAVY, False)
    A.box(A.props, M, (-13.2, 12.0, FL + 1.6), (1.2, 3.0, 3.2), OAK2)
    A.box(A.props, M, (-13.2, 12.0, FL + 3.25), (1.4, 3.2, 0.1), hexc("F2E6C8"))
    # east: the counter with helm shelves behind it, stools, the repair bench, the whetstone
    counter(11.0, 6.0, 10.0, 2.6, FL, -PI / 2)
    for k in range(3):
        A.tube(A.props, M, 11.0, 3.0 + k * 2.4, FL + 4.0, FL + 4.9, 0.55, 0.48, STEEL[k], 10)
        A.props.blob(W(11.0, 3.0 + k * 2.4, FL + 4.9), 0.48, STEEL[k], 0.7)
    npc(14.6, 6.0)
    stool(8.6, 3.5)
    stool(8.6, 8.5)
    shelf(M @ frame(18.0, 6.0, FL, -PI / 2), 0.0, 9.0, 0.9, 4, 1.4, 2.0, "helms")
    workbench(12.5, -4.6, 6.0, 2.6, FL, PI)
    npc(12.5, -1.6)
    grindstone(15.4, 13.8, FL, PI / 2)
    # the back wall: the hall banner over a sword in stone, a frieze of shields above the windows
    banner("Hall", M @ frame(0, 0, 0), 2.0, 15.6, 15.0, 3.2, 8.4, NAVY)
    A.box(A.R["Body_Interior"], M, (2.0, 13.6, FL + 1.0), (2.6, 2.6, 2.0), LIME[3], 0.1)
    sword(M, 2.0, 13.6, FL + 5.6, 3.0, NAVY, roll=1.0)
    bf = M @ frame(0, 16.0, 0)
    for k in range(11):
        x = -12.5 + k * 3.0
        shield(bf, x, 0, 16.4, 1.9, CLOTHS[k % 5], "round" if k % 3 == 1 else "heater")
    ff = M @ frame(0, -6.0, 0, PI)
    for k in range(5):
        shield(ff, -(6.5 + k * 2.6), 0, 16.0, 1.8, CLOTHS[(k + 2) % 5], "heater")

    # -- outside: banners, sign, dummies, a spear rack, barrels
    for nm, x in (("West", 9.8), ("East", 18.2)):
        banner(nm, M, x, -10.0, 16.8, 3.0, 8.4, NAVY)
    hang_sign(M @ frame(0, 0, 0, PI / 2), -11.0, -9.85, 12.4, "shield")
    for x, y, yaw in ((15.0, -15.5, 0.3), (21.5, -14.0, -0.4)):
        dummy(x, y, 0.0, yaw)
    rf = M @ frame(25.2, -4.0, 0, PI / 2)
    A.box(A.props, rf, (0, 0, 0.4), (7.0, 1.6, 0.8), OAK2)
    A.box(A.props, rf, (0, 0, 5.2), (7.0, 0.6, 0.5), OAK)
    for s in (-1, 1):
        A.box(A.props, rf, (s * 3.3, 0, 3.0), (0.5, 0.5, 6.0), OAK)
    for k in range(6):
        spear(rf, -2.6 + k * 1.05, 0.0, 0.8, 8.6)
    for x, y in ((25.0, 10.0), (25.4, 13.0)):
        A.barrel(M @ frame(x, y, 0), 0, 0, 1.3, 3.2, 0.0)
    A.crate(M @ frame(25.0, 16.4, 0), 0, 0, 2.6, 0.0)
    A.barrel(M @ frame(-23.4, 6.0, 0), 0, 0, 1.3, 3.2, 0.0)
    A.crate(M @ frame(-23.6, 9.2, 0), 0, 0, 2.4, 0.0)
    defight()
