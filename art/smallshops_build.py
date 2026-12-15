"""The four Tier 2 small buildings for smallshops.py. Local frame of each plot: origin at the plot centre on the plot floor,
front door towards local -Y, z up; the building floor inside is FL = 1.5 over the plot floor."""


def teal_spire(cx, cy, z0, half, h, courses=6, finial=True):
    """A square copper spire: a core pyramid under flared, overlapping teal courses, ribs and a gold finial."""
    r = A.roof
    rot = M @ frame(cx, cy, 0, PI / 4)
    R = half * math.sqrt(2)
    A.tube(r, rot, 0, 0, z0, z0 + h, R, 0.12, TEALD[0], 4)
    for k in range(courses):
        t0, t1 = k / courses, min(1.0, (k + 1.35) / courses)
        A.tube(r, rot, 0, 0, z0 + h * t0 - 0.05, z0 + h * t1, R * (1 - t0) + 0.32, R * (1 - t1) + 0.06, TEAL[k % 5], 4)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        A.beam(M, (cx + sx * (half + 0.25), cy + sy * (half + 0.25), z0 + 0.1), (cx, cy, z0 + h + 0.1), 0.35, 0.35, TEALD[1], (sx, sy, 0), r)
    if finial:
        A.box(r, M, (cx, cy, z0 + h + 0.6), (0.35, 0.35, 1.4), IRON)
        A.roof.blob(W(cx, cy, z0 + h + 1.5), 0.45, GOLD)
    return z0 + h + 1.9


def timber_storey(OUT, Z2, Z3, bays, inside=True):
    """The workshop's half-timbered upper storey on every edge of OUT (plaster, frames, shutters), with posts and
    window panes on the inside when the room below is open to the roof."""
    H2 = Z3 - Z2
    for i in range(len(OUT)):
        F = Face(OUT[i], OUT[(i + 1) % len(OUT)], Z2)
        side = i in (1, 3)
        L = F.L - (2.3 if side else 0.0)
        A.box(A.body, F.f, (0, 0.65, H2 / 2), (L, 1.0, H2), PLASTERS[0])
        A.timber(F.f, F.L, H2, bays[i], SHUT["teal"], i == 0, side)
        if not inside:
            continue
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
                    A.box(A.R["Body_Interior"], F.f, (x + s * (w / 2 + 0.2), 1.31, H2 * 0.57), (0.4, 0.22, tall + 0.8), OAK2)
                    A.box(A.R["Body_Interior"], F.f, (x, 1.29, H2 * 0.57 + s * (tall / 2 + 0.2)), (w, 0.26, 0.4), OAK2)


def tie_beams(ys, half, Z3, rz, bundles=0):
    """Tie beams across local x at each y with a king post, struts and (optionally) bundles of herbs hanging below."""
    b = A.R["Body_Interior"]
    for y in ys:
        A.box(b, M, (0, y, Z3 - 0.2), (2 * half + 0.9, 1.0, 1.2), OAK)
        A.box(b, M, (0, y, (Z3 + 0.4 + rz - 0.7) / 2), (0.8, 0.8, rz - 0.7 - Z3 - 0.4), OAK)
        for s in (-1, 1):
            A.beam(M, (s * 0.3, y, Z3 + 0.6), (s * half * 0.55, y, Z3 + 0.4 + (rz - Z3) * 0.42), 0.55, 0.55, OAK2, (0, 1, 0), b)
            A.beam(M, (s * (half - 0.6), y, Z3 - 3.2), (s * (half - 2.6), y, Z3 - 0.85), 0.5, 0.5, OAK2, (0, 1, 0), b)
        for k in range(bundles):
            herb_bundle(M, -half + 1.6 + k * (2 * half - 3.2) / max(1, bundles - 1), y + 0.15 * (k % 2), Z3 - 0.8, rng.uniform(1.3, 2.0))


# =========================================================================================================================
# #14 APOTHECARY: a narrow, tall limestone shop with a half-timbered upper storey and a steep street gable, a round herb
# tower with a teal cone, bottle-filled arched windows, a glowing potion lantern and a walled herb garden in front
# =========================================================================================================================
def apothecary():
    start("Apothecary", 14, 1414)
    MT, Z2, Z3 = 18.5, 19.7, 29.9
    OUT = rect(-12, -6, 12, 14)
    DX = 3.2
    OPEN = [((DX, -6), "door", 5.6, 1.02, 10.9, 1.8),
            ((-12, 0.5), "arch", 4.0, 5.52, 11.02, 1.8), ((-12, 9.0), "arch", 4.0, 5.52, 11.02, 1.8)]
    BW, BSILL, BSPRING, BRAD = 4.4, 3.52, 10.02, 1.5

    def bw_hole(lx):
        return (lx - BW / 2 - 0.15, lx + BW / 2 + 0.15, BSILL, BSPRING + BW / 2 + 0.15)

    BWIN = ((0, -6.0), (1, -1.0))
    plinth(OUT)
    A.use("Stone_Walls", "Body_Frame")
    walls(OUT, OPEN, 1.0, MT, big=3.2, courses=(1.5, 1.75, 2.0), extra_holes={e: [bw_hole(lx)] for e, lx in BWIN})
    ring(A.stonework, OUT, 1.4, 2.5, MT - 0.5, MT, LIMED)
    ring(A.stonework, OUT, -0.3, 2.1, MT, Z2, TRIM)

    # bottle windows: open arches with shelves of potion bottles in the reveal and a lit pane behind them
    for e, lx in BWIN:
        F = Face(OUT[e], OUT[(e + 1) % 4])
        arch_dress(F.f, lx, BSILL, BSPRING, BW, BRAD, glass=False, tracery=False, base=1.0)
        half = BW / 2
        pts = [(lx - half, BSILL), (lx + half, BSILL)] + [(lx + half * math.cos(PI * i / 10), BSPRING + half * math.sin(PI * i / 10)) for i in range(11)]
        extrude(A.glow, F.f, pts, "y", 0.9, 1.05, GLOW)
        for k, z in enumerate((BSILL, BSILL + 2.15, BSILL + 4.3)):
            if k:
                A.box(A.R["Body_Frame"], F.f, (lx, -0.35, z - 0.125), (BW - 0.1, 1.9, 0.25), OAK2)
            xx, i = lx - half + 0.5, 0
            while xx < lx + half - 0.45:
                s = rng.uniform(0.8, 1.1)
                bottle(A.glow if i % 2 == 0 else A.props, F.f, xx, -0.6 + rng.uniform(-0.3, 0.3), z, s, None, rng.choice((0, 1, 1, 2)))
                xx += 0.85 * s + 0.12
                i += 1
        A.box(A.props, F.f, (lx, -2.6, BSILL - 1.25), (BW + 1.2, 1.3, 0.9), LIGHTWOOD)
        for k in range(7):
            A.props.blob(F.f @ Vector((lx - half - 0.1 + k * (BW + 0.2) / 6, -2.6, BSILL - 0.55)), rng.uniform(0.4, 0.55), rng.choice(LEAF), 0.85)
            if k % 2:
                A.props.blob(F.f @ Vector((lx - half + k * (BW + 0.2) / 6, -2.9, BSILL - 0.2)), 0.24, rng.choice(FLOWER))

    # the half-timbered upper storey, the steep street gable, the round herb tower
    A.use("Stone_Walls", "Body_Frame")
    timber_storey(OUT, Z2, Z3, {0: "wbwbw", 1: "bwwb", 2: "bwbwb", 3: "bwwb"})
    RISE = 12.5
    A.roofing(M, 0, 4, Z3, 24, 20, RISE, TERRA, "y", 1.8, 1.2, PLASTERS[1])
    rz = Z3 - 0.5 + RISE
    A.gable_front(M, 0, -6, Z3, 24, RISE, 1)
    A.gable_front(M, 0, 14, Z3, 24, RISE, 1, PI)
    gf = M @ frame(0, -6, Z3)
    for s in (-1, 1):
        A.box(A.body, gf, (s * 6.5, -0.45, 2.2), (0.6, 0.5, 4.4), OAK)
    A.box(A.body, gf, (0, -0.45, 6.4), (10.0, 0.5, 0.6), OAK)
    for k in range(4):
        herb_bundle(gf, -4.5 + k * 3.0, -1.4, 6.0, 1.4)
    A.box(A.props, gf, (0, -1.4, 6.05), (10.4, 0.25, 0.25), OAK2)
    sword_vane(M, 0, -6.9, rz + 0.3, 0.55)

    TX, TY, TR, TT = 14.2, -8.0, 4.2, 31.0
    A.use("Stone_Base")
    A.tube(A.stonework, M, TX, TY, -1.5, 0.6, TR + 1.4, TR + 1.4, LIMED[0], 24)
    A.tube(A.stonework, M, TX, TY, 0.6, 1.15, TR + 0.95, TR + 0.85, TRIM[1], 24)
    A.use("Stone_Walls")
    A.tube(A.stonework, M, TX, TY, 0.9, TT - 0.05, TR, TR, LIME[1], 24)
    slits = (-PI / 2, -PI / 4, 0.0, PI / 4)
    bands = ((8.5, 11.5), (16.5, 19.5), (24.0, 27.0))
    n = 22
    chord = 2 * (TR + 1.3) * math.tan(PI / n) * 1.02
    z, row = 1.15, 0
    while z < TT - 1.4:
        h = min(rng.choice((1.75, 2.0, 2.25)), TT - 1.0 - z)
        for i in range(n):
            t = (i + 0.5 * (row % 2)) * 2 * PI / n
            if any(abs(math.atan2(math.sin(t - a), math.cos(t - a))) * TR < 1.4 and z0 < z + h and z < z1 for a in slits for z0, z1 in bands):
                continue
            o = rng.uniform(0.0, 0.3)
            A.box(A.stonework, M @ frame(TX, TY, 0, t), (TR + 0.5 + o / 2, 0, z + h / 2), (1.3 + o, chord, h - 0.14 - 0.08 * (i % 2)), rng.choice(LIME), 0.1)
        z += h
        row += 1
    for a in slits:
        tf = M @ frame(TX, TY, 0, a)
        for z0, z1 in bands:
            A.box(A.glow, tf, (TR + 0.1, 0, (z0 + z1) / 2 + 0.2), (0.3, 0.7, z1 - z0 - 0.6), GLOW)
            A.box(A.stonework, tf, (TR + 0.7, 0, z1 + 0.1), (1.6, 2.6, 0.7), TRIM[0], 0.1)
            A.box(A.stonework, tf, (TR + 0.7, 0, z0 - 0.3), (1.8, 2.4, 0.6), TRIM[1], 0.1)
    annulus(A.stonework, TX, TY, TR - 0.3, TR + 2.2, TT - 1.0, TT, TRIM[0], 24)
    for k in range(16):
        A.box(A.stonework, M @ frame(TX, TY, 0, 2 * PI * k / 16), (TR + 1.4, 0, TT - 1.7), (1.6, 1.0, 1.4), LIMED[k % 2], 0.1)
    annulus(A.stonework, TX, TY, TR + 1.1, TR + 2.1, TT, TT + 1.2, LIME[2], 24)
    for k in range(12):
        A.box(A.stonework, M @ frame(TX, TY, 0, 2 * PI * (k + 0.5) / 12), (TR + 1.6, 0, TT + 2.05), (1.0, 1.8, 1.7), rng.choice(LIME), 0.1)
    A.cone(M, TX, TY, TT + 0.2, TR + 1.2, 9.5, TEAL, 9, 26, False)
    sword_vane(M, TX, TY, TT + 0.2 + 9.5 + 3.35, 0.6)

    # -- inside: a tall shop open to the roof, a teal medallion floor, the counter and the great potion cabinet
    A.use("Stone_Base", "Body_Interior")
    linings(OUT, OPEN, FL, MT, PLASTER_IN, skip_holes={e: [bw_hole(lx)] for e, lx in BWIN})
    tiles(A.stonework, -10, 10, -4, 12, 2.0, FL, [TRIM[0], LIMED[1]], 0.35)
    for r, c, top in ((3.1, GOLD, 0.06), (2.7, TEALD[0], 0.09)):
        extrude(A.props, M, circle(-1.0, 0.0, r, 24), "z", FL - 0.05, FL + top, c)
    for k in range(4):
        A.box(A.props, M, (-1.0, 0.0, FL + 0.06 + 0.03 * k), (4.6, 0.55, 0.12), (TEAL[1], GOLD)[k % 2], 0.0, Matrix.Rotation(k * PI / 4, 3, "Z"))
    octa(A.glow, M, -1.0, 0.0, FL + 0.2, 0.5, 0.12, MANA, 0.5)
    A.box(A.stonework, M, (DX, -6.05, 1.325), (5.4, 3.9, 0.35), TRIM[0])
    door_leaves(DX, -4.0, 5.4, 9.0)
    ring(A.R["Body_Interior"], OUT, -2.35, -0.35, MT - 0.45, Z2 - 0.3, [OAK])
    tie_beams((-2.5, 4.0, 10.5), 10.85, Z3, rz, 6)
    chandelier(-1.0, 4.0, 13.5, Z3 - 0.8, 2.4, 8)
    A.box(A.props, M, (-1.0, 4.0, 15.0), (0.12, 0.12, 1.5), IRON)
    octa(A.glow, M, -1.0, 4.0, 14.2, 0.55, 0.9, MANA, 1.0)

    # counter with the scales, a mortar and pestle, a few bottles and the recipe book
    g, f = counter(-1.0, 5.4, 9.0, 2.6, FL, 0.0)
    A.tube(A.props, f, -2.8, 0.2, 4.0, 4.7, 0.55, 0.8, TRIM[0], 10)
    A.beam(f, (-2.8, 0.2, 4.3), (-2.3, 0.6, 5.6), 0.3, 0.3, LIGHTWOOD, (1, 0, 0), A.props)
    A.box(A.props, f, (1.6, 0.3, 4.1), (2.2, 1.6, 0.2), PAPER)
    A.box(A.props, f, (1.6, 0.3, 4.22), (0.1, 1.6, 0.1), WINE)
    A.box(A.props, f, (-0.6, 0.4, 4.3), (0.2, 0.2, 1.6), GOLD)
    A.box(A.props, f, (-0.6, 0.4, 5.1), (2.2, 0.16, 0.16), GOLD)
    for s in (-1, 1):
        A.tube(A.props, f, -0.6 + s * 1.0, 0.4, 4.35, 4.5, 0.45, 0.45, GOLD, 10)
    for k in range(4):
        bottle(A.glow if k % 2 else A.props, f, 3.0 + k * 0.6, 0.2 + 0.1 * (k % 2), 4.0, 0.8, None, k % 3)
    npc(-1.0, 8.4)

    # the back wall: a drawer chest under four shelves of bottles, a rolling ladder
    bf = M @ frame(0, 12.0, FL)
    bI = A.R["Body_Interior"]
    A.box(bI, bf, (0, -0.7, 1.7), (18.6, 1.4, 3.4), OAK2)
    A.box(bI, bf, (0, -0.8, 3.55), (19.0, 1.7, 0.3), LIGHTWOOD)
    for c in range(7):
        for r in range(3):
            x = -8.0 + c * 16.0 / 6
            A.box(A.props, bf, (x, -1.45, 0.65 + r * 1.0), (2.3, 0.12, 0.8), LIGHTWOOD)
            A.box(A.props, bf, (x, -1.57, 0.65 + r * 1.0), (0.3, 0.12, 0.2), GOLD)
    bottle_shelves(bf, -9.0, 9.0, 5.4, 4, 2.0, 1.3, 3)
    A.box(bI, bf, (0, -0.5, 13.6), (19.0, 1.0, 0.4), OAK)
    for s in (-1, 1):
        A.beam(bf, (6.0 + s * 0.6, -2.6, 0.0), (6.0 + s * 0.6, -1.1, 12.6), 0.25, 0.25, OAK, (0, -1, 0), A.props)
    for k in range(10):
        z = 1.0 + k * 1.2
        A.box(A.props, bf, (6.0, -2.6 + 1.5 * z / 12.6, z), (1.45, 0.2, 0.2), LIGHTWOOD)

    # the brewing cauldron on its hearth, simmering with a teal brew
    g = A.piece("Station")
    cf = F_(7.0, 8.4)
    A.tube(g, cf, 0, 0, 0, 0.6, 2.3, 2.2, LIMED[1], 12)
    A.tube(A.glow, cf, 0, 0, 0.6, 0.8, 1.95, 1.95, EMBER, 12)
    A.tube(g, cf, 0, 0, 0.62, 1.5, 1.2, 1.7, IRON, 12)
    A.tube(g, cf, 0, 0, 1.5, 3.0, 1.7, 1.5, IRON, 12)
    A.tube(A.props, cf, 0, 0, 2.9, 3.2, 1.62, 1.62, IRON, 12)
    A.tube(A.glow, cf, 0, 0, 2.6, 3.06, 1.35, 1.35, MANA, 12)
    for k in range(5):
        A.glow.blob(cf @ Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), 3.15 + 0.08 * k)), rng.uniform(0.18, 0.32), MANA2)
    A.beam(cf, (0.6, -0.4, 2.6), (1.9, -1.0, 4.6), 0.22, 0.22, LIGHTWOOD, (0, 0, 1), A.props)
    npc(4.4, 8.4)

    # the distilling bench: retorts, a glass coil, flasks over a little burner
    g, f = workbench(-8.3, 8.4, 4.0, 2.6, FL, PI / 2, vise=False, tools=False)
    A.box(A.props, f, (-1.2, 0.2, 4.2), (0.9, 0.9, 0.7), IRON)
    A.box(A.glow, f, (-1.2, 0.2, 4.6), (0.5, 0.5, 0.15), EMBER)
    bottle(A.glow, f, -1.2, 0.2, 4.7, 1.2, MANA, 1)
    A.beam(f, (-1.2, 0.2, 5.8), (0.6, 0.4, 6.5), 0.16, 0.16, BLADE, (0, -1, 0), A.props)
    A.tube(A.props, f, 0.9, 0.4, 4.0, 6.4, 0.18, 0.18, IRON, 6)
    for k in range(5):
        A.tube(A.glow, f, 0.9, 0.4, 4.4 + k * 0.42, 4.55 + k * 0.42, 0.55, 0.55, MANA2, 10)
    bottle(A.glow, f, 1.5, -0.4, 3.8, 0.9, WINE, 0)
    bottle(A.props, f, -0.2, -0.6, 3.8, 0.8, GOLD, 1)
    npc(-5.8, 9.4)

    # front of the shop: a bench for customers, a tiered potion stand, a little table by the east window
    bench_seat(-9.0, 1.0, 5.0, FL, PI / 2, back=True)
    g = A.R["Body_Interior"]
    sf = F_(-5.6, -1.4)
    for k, (r, z0, z1) in enumerate(((1.3, 0.0, 1.6), (1.0, 1.6, 2.9), (0.7, 2.9, 4.0))):
        A.tube(g, sf, 0, 0, z0, z1, r, r - 0.05, OAK2 if k % 2 == 0 else LIGHTWOOD, 12)
    for k in range(8):
        t = 2 * PI * k / 8
        bottle(A.glow if k % 2 else A.props, sf, math.cos(t) * 1.0, math.sin(t) * 1.0, 1.6, 0.7, None, k % 3)
    for k in range(5):
        t = 2 * PI * k / 5
        bottle(A.glow, sf, math.cos(t) * 0.65, math.sin(t) * 0.65, 2.9, 0.6, None, 0)
    octa(A.glow, sf, 0, 0, 4.7, 0.35, 0.6, MANA)
    tf = F_(7.8, -0.5)
    A.tube(g, tf, 0, 0, 0, 0.3, 0.9, 0.9, OAK, 10)
    A.tube(g, tf, 0, 0, 0.3, 3.0, 0.3, 0.3, OAK, 8)
    A.tube(g, tf, 0, 0, 3.0, 3.35, 1.3, 1.3, LIGHTWOOD, 14)
    bottle(A.props, tf, 0.3, 0.2, 3.35, 0.7, WINE, 1)
    A.tube(A.props, tf, -0.4, -0.3, 3.35, 3.8, 0.3, 0.3, TRIM[0], 8)
    round_stool(7.8, 1.7)
    round_stool(7.8, -2.7)
    for k in range(3):
        A.crate(M @ frame(-8.4, 5.0, FL + k * 1.8), 0, 0, 1.8 - 0.25 * k, 0.0)

    # -- outside: steps, rune band, potion lantern, mortar sign, the herb garden with its gate lamps
    landing(DX, -8.0, 8.4, FL, 3.0, 2)
    Ff = Face(OUT[0], OUT[1])
    rune_band(Ff.f, Ff.lx((DX, -6)), 16.9, 7.0)
    lx = Ff.lx((-1.85, -6))
    A.box(A.props, Ff.f, (lx, -1.95, 13.0), (0.9, 0.6, 2.4), IRON)
    A.beam(Ff.f, (lx, -1.95, 13.9), (lx, -3.7, 13.9), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    A.beam(Ff.f, (lx, -1.95, 12.2), (lx, -2.8, 13.8), 0.22, 0.22, IRON, (1, 0, 0), A.props)
    A.box(A.props, Ff.f, (lx, -3.4, 13.35), (0.12, 0.12, 1.0), IRON)
    zl = 12.5
    A.tube(A.props, Ff.f, lx, -3.4, zl - 0.1, zl + 0.35, 0.35, 0.35, GOLD, 8)
    A.tube(A.glow, Ff.f, lx, -3.4, zl - 0.9, zl - 0.1, 0.28, 0.28, MANA, 8)
    A.tube(A.glow, Ff.f, lx, -3.4, zl - 1.6, zl - 0.9, 1.05, 0.3, MANA, 12)
    A.tube(A.glow, Ff.f, lx, -3.4, zl - 3.2, zl - 1.6, 0.9, 1.05, MANA, 12)
    A.tube(A.props, Ff.f, lx, -3.4, zl - 2.5, zl - 2.25, 1.09, 1.09, IRON, 12)
    A.tube(A.props, Ff.f, lx, -3.4, zl - 3.4, zl - 3.2, 0.8, 0.8, IRON, 12)
    shop_sign(M, -10.4, -7.6, 15.6, "mortar")
    A.use("Stone_Base")
    flags(A.stonework, DX - 2.6, DX + 2.6, -17.7, -14.05, 0.15, PAVE, 2.2, 0.3)
    herb_bed(-21.0, -17.2, -12.6, -10.2, 0.0, 1.4)
    herb_bed(-11.4, -17.2, -3.8, -10.2, 0.0, 1.4, glow=True)
    herb_bed(9.6, -17.2, 21.0, -14.8, 0.0, 1.2)
    for s in (-1, 1):
        crystal_lamp(M, DX + s * 3.5, -16.9, 0.0, 6.0)
    iron_rail(-21.0, -17.55, -3.8, -17.55, 0.0, 2.2)
    iron_rail(9.6, -17.55, 21.0, -17.55, 0.0, 2.0)
    for k in range(4):
        x = -20.2 + k * 1.3
        A.tube(A.props, M, x, -9.6, 0.0, 1.1, 0.55, 0.7, TERRA[k % 5], 10)
        A.props.blob(W(x, -9.6, 1.5), 0.6, rng.choice(LEAF), 0.9)
    npc(DX - 1.6, -15.6, 0.15)


# =========================================================================================================================
# #16 TAILOR AND OUTFITTER: a broad shop on its own coursed podium (the ground falls away), stone piers with a timber
# shopfront of tall display windows full of dressed mannequins, striped awnings, a jettied half-timbered storey and a
# central street gable carrying the spool emblem
# =========================================================================================================================
def tailor():
    start("Tailor", 16, 1616)
    MT, Z2, Z3 = 16.0, 17.2, 28.0
    OUT = rect(-17, -7, 17, 13.4)
    OUT2 = rect(-17, -8.2, 17, 13.4)
    PX0, PX1, PY0, PY1 = -21.5, 21.5, -14.0, 16.8

    # -- the podium: the plot falls 2.4 to the west, so the shop stands on a coursed terrace with steps to the street
    A.use("Stone_Base")
    A.box(A.stonework, M, (0, (PY0 + PY1) / 2, -1.85), (PX1 - PX0 - 0.4, PY1 - PY0 - 0.4, 2.7), CORE_C)
    pod = rect(PX0, PY0, PX1, PY1)
    for i in (1, 2, 3):
        F = Face(pod[i], pod[(i + 1) % 4])
        masonry(F.f, -F.L / 2, F.L / 2, -3.3 + 0.04 * (i % 2), -0.55, thick=1.0, big=3.6, courses=(1.25, 1.5), colours=LIME + LIMED, out_max=0.25)
    ring(A.stonework, pod, -0.7, 0.9, -0.55, 0.05, TRIM, skip=(0,))
    A.box(A.stonework, M, (0, PY0 + 0.4, -0.275), (PX1 - PX0 + 0.6, 0.8, 0.65), TRIM[1], 0.1)
    for k in range(3):
        top = -0.6 * (k + 1)
        A.box(A.stonework, M, (0, PY0 - 0.6 - 1.2 * k, (top - 3.3) / 2), (PX1 - PX0 + 0.4, 1.2, top + 3.3), (TRIM[0], LIMED[0], TRIM[1])[k], 0.1)
    flags(A.stonework, PX0 + 0.75, PX1 - 0.75, PY0 + 0.85, -9.8, 0.0, PAVE, 3.2)
    for x0, x1 in ((PX0 + 0.75, -19.8), (19.8, PX1 - 0.75)):
        flags(A.stonework, x0, x1, -9.8, PY1 - 0.75, 0.0, PAVE, 2.4)

    # -- the ground storey: stone piers and a timber shopfront
    DOORH, WINL, WINR = (-3.2, 3.2, 1.0, 12.0), (-13.2, -5.0, 3.6, 12.6), (5.0, 13.2, 3.6, 12.6)
    OPEN = [((17, 3.2), "arch", 4.0, 5.52, 11.02, 1.8), ((-17, 3.2), "arch", 4.0, 5.52, 11.02, 1.8)]
    plinth(OUT)
    A.use("Stone_Walls", "Body_Frame")
    walls(OUT, OPEN, 1.0, MT, big=3.0, courses=(1.5, 1.75, 2.0), extra_holes={0: [DOORH, WINL, WINR]})
    ring(A.stonework, OUT, 1.4, 2.5, MT - 0.5, MT, LIMED)
    ring(A.stonework, OUT, -0.3, 2.1, MT, Z2, TRIM)
    Ff = Face(OUT[0], OUT[1])
    casing(Ff.f, DOORH[0], DOORH[1], DOORH[2], DOORH[3], sill=0)
    for hx0, hx1, hz0, hz1 in (WINL, WINR):
        casing(Ff.f, hx0, hx1, hz0, hz1)
        w = hx1 - hx0 - 1.2
        for k in (1, 2):
            A.box(A.body, Ff.f, (hx0 + 0.6 + k * w / 3, -1.7, (hz0 + 10.6) / 2), (0.35, 0.4, 10.6 - hz0), OAK)
        A.box(A.body, Ff.f, ((hx0 + hx1) / 2, -1.7, 10.75), (w, 0.4, 0.3), OAK)
        for k in range(3):
            A.box(A.glow, Ff.f, (hx0 + 0.6 + (k + 0.5) * w / 3, -1.45, (10.9 + hz1 - 0.6) / 2), (w / 3 - 0.4, 0.1, hz1 - 0.6 - 10.9 - 0.1), GLOW)
        cx = (hx0 + hx1) / 2
        A.box(A.props, Ff.f, (cx, -2.7, hz0 - 0.7), (hx1 - hx0, 1.3, 0.9), LIGHTWOOD)
        for k in range(9):
            A.props.blob(Ff.f @ Vector((hx0 + 0.4 + k * (hx1 - hx0 - 0.8) / 8, -2.7, hz0)), rng.uniform(0.4, 0.55), rng.choice(LEAF), 0.85)
            if k % 2:
                A.props.blob(Ff.f @ Vector((hx0 + 0.4 + k * (hx1 - hx0 - 0.8) / 8, -3.0, hz0 + 0.35)), 0.25, rng.choice(FLOWER))
        awning(Ff.f @ frame(0, -1.8, 0), cx, 13.7, hx1 - hx0 + 0.6, 4.0, [TEAL[1], TRIM[0]])
    # corbels under the jetty
    for x in (-15.4, -4.1, 4.1, 15.4):
        A.box(A.stonework, M, (x, -8.5, MT - 0.9), (1.0, 1.8, 1.8), TRIM[1], 0.1)

    # the jettied timber storey, the main roof with gable ends east and west, the central street gable
    A.use("Stone_Walls", "Body_Frame")
    timber_storey(OUT2, Z2, Z3, {0: "wbwxwbw", 1: "bwwb", 2: "bwbxbwb", 3: "bwwb"}, inside=False)
    A.roofing(M, 0, 2.6, Z3, 34, 21.6, 11, TERRA, "x", 1.8, 1.2, PLASTERS[1])
    rz = Z3 - 0.5 + 11
    A.gable_front(M, 17, 2.6, Z3, 21.6, 11, 1, PI / 2)
    A.gable_front(M, -17, 2.6, Z3, 21.6, 11, 1, -PI / 2)
    A.roofing(M, 0, -2.6, Z3, 12, 11.2, 7.5, TERRA, "y", 1.4, 0.8, PLASTERS[1])
    A.gable_front(M, 0, -8.2, Z3, 12, 7.5, 0)
    gf = M @ frame(0, -8.2, Z3)
    extrude(A.body, gf, circle(0, 3.2, 1.9, 16), "y", -0.7, -0.3, OAK)
    extrude(A.glow, gf, circle(0, 3.2, 1.4, 16), "y", -0.85, -0.6, GLOW)
    for k in range(4):
        A.box(A.body, gf, (0, -0.95, 3.2), (0.25, 0.25, 2.9), OAK, 0.0, Matrix.Rotation(k * PI / 4 + 0.01 * k, 3, "Y"))
    sp = gf @ frame(0, -0.62, 0.9)
    A.box(A.props, sp, (0, -0.4, 0.0), (2.6, 0.5, 0.45), OAK)
    A.box(A.props, sp, (0, -0.4, 1.4), (2.6, 0.5, 0.45), OAK)
    A.box(A.props, sp, (0, -0.35, 0.7), (1.8, 0.5, 0.95), WINE)
    sword_vane(M, 0, -9.0, Z3 - 0.5 + 7.5 + 0.4, 0.55)
    sword_vane(M, 0, 2.6, rz + 0.4, 0.6)

    # -- the shop floor: plank floor, panelled ceiling on joists, display windows with mannequins in the deep reveals
    A.use("Stone_Base", "Body_Interior")
    linings(OUT, OPEN, FL, MT, PLASTER_IN, skip_holes={0: [DOORH, WINL, WINR]})
    for k in range(25):
        x = -15.0 + (k + 0.5) * 30.0 / 25
        cut = [-5.0] + sorted({rng.uniform(-1, 3) + (k % 3) * 2.0, rng.uniform(7, 9.6)}) + [11.4]
        for j, (a, b) in enumerate(zip(cut, cut[1:])):
            A.box(A.stonework, M, (x, (a + b) / 2, 1.33), (30.0 / 25 - 0.1, b - a - 0.1, 0.34), (LIGHTWOOD, OAK2, TIMBER)[(k + j) % 3])
    A.box(A.stonework, M, (0, -7.05, 1.325), (5.2, 3.9, 0.35), TRIM[0])
    door_leaves(0.0, -5.0, 5.2, 9.6)
    bI = A.R["Body_Interior"]
    A.box(bI, M, (0, 3.2, MT + 0.2), (30.0, 16.4, 0.8), LIGHTWOOD)
    for k in range(12):
        A.box(bI, M, (-13.75 + k * 2.5, 3.2, MT - 0.55), (0.6, 16.4, 0.9), OAK)
    A.box(bI, M, (0, 3.2, MT - 1.35), (30.0, 1.2, 1.0), OAK)
    for cx in (-9.1, 9.1):
        for dx in (-2.1, 2.1):
            mannequin(cx + dx, -6.9, 4.05, 0.0, None, None, enchanted=(cx > 0 and dx < 0))
        A.tube(A.props, M, cx - 0.45, -5.7, 4.05, 6.9, 0.3, 0.3, rng.choice(FABRICS), 8)
        A.tube(A.props, M, cx + 0.45, -5.6, 4.05, 7.5, 0.3, 0.3, rng.choice(FABRICS), 8)
    for x in (-7.0, 7.0):
        chandelier(x, 3.2, 11.0, MT - 1.85, 2.2, 8)
    rug(0, -0.5, 9.0, 6.0, NAVY)

    # the counter, the great wall of cloth bolts behind it
    g, f = counter(0, 5.0, 10.0, 2.4, FL, 0.0)
    for k in range(4):
        A.box(A.props, f, (-3.6 + k * 0.1, 0.2, 4.15 + k * 0.32), (2.4, 1.6, 0.3), FABRICS[k * 2])
    A.box(A.props, f, (1.0, 0.1, 4.06), (4.0, 0.2, 0.1), GOLD)
    for s in (-1, 1):
        A.beam(f, (3.0, 0.3, 4.1), (3.0 + s * 0.6, -0.5, 4.1), 0.12, 0.3, BLADE, (0, 0, 1), A.props)
    for k in range(5):
        spool(f, 2.0 + k * 0.55, 0.7, 4.0, 0.7)
    npc(0, 8.5)
    bolt_wall(M @ frame(0, 11.4, FL), -13.5, 13.5, 0.4, 5, 2.0, 1.2)

    # west: the fitting dais before a tall mirror, a folding screen, a chair
    g = A.piece("Station")
    A.tube(g, M, -11.0, 7.6, FL, FL + 0.6, 2.3, 2.3, OAK2, 16)
    A.tube(g, M, -11.0, 7.6, FL + 0.6, FL + 0.9, 2.0, 2.0, WINE, 16)
    A.box(bI, M, (-14.6, 7.9, FL + 5.0), (0.4, 3.6, 8.4), OAK)
    A.box(A.glow, M, (-14.35, 7.9, FL + 5.0), (0.12, 2.8, 7.4), MIRROR)
    A.box(A.props, M, (-14.5, 7.9, FL + 9.4), (0.5, 2.4, 0.6), GOLD)
    npc(-8.0, 6.0)
    stool(-7.4, 9.2)
    for k in range(3):
        a = (0.5 if k % 2 else -0.5)
        A.box(A.props, M @ frame(-12.4 + k * 1.55, 1.4 + (k % 2) * 0.5, FL) @ Matrix.Rotation(a, 4, "Z"), (0, 0, 3.6), (1.7, 0.2, 7.2), (OAK2, LIGHTWOOD, OAK2)[k])
        A.box(A.props, M @ frame(-12.4 + k * 1.55, 1.4 + (k % 2) * 0.5, FL) @ Matrix.Rotation(a, 4, "Z"), (0, -0.15, 4.2), (1.3, 0.1, 5.4), FABRICS[k + 1])
    bench_seat(-13.6, -2.6, 4.0, FL, PI / 2, back=True)

    # east: the cutting table, a spinning wheel, a rack of thread spools, two more dress forms
    g, f = counter(11.0, 6.0, 6.0, 2.6, FL, -PI / 2)
    A.box(A.props, f, (0.4, 0.0, 4.06), (4.6, 2.0, 0.1), FABRICS[2])
    A.box(A.props, f, (-1.6, -0.6, 4.15), (0.9, 0.12, 0.1), PAPER)
    npc(13.6, 6.0)
    g = A.piece("Station")
    wf = F_(11.5, -1.5)
    A.box(g, wf, (0, 0, 1.2), (3.6, 1.0, 0.4), OAK2)
    legs(g, wf, 3.6, 1.0, 1.0, 0.35, 0.3)
    for s in (-1, 1):
        A.box(g, wf, (0.6, s * 0.35, 2.7), (0.3, 0.25, 2.8), OAK)
    whl = wf @ frame(0.6, 0, 3.5) @ Matrix.Rotation(PI / 2, 4, "X")
    A.tube(g, whl, 0, 0, -0.12, 0.12, 1.7, 1.7, LIGHTWOOD, 16)
    A.tube(A.props, whl, 0, 0, -0.4, 0.4, 0.25, 0.25, IRON, 8)
    A.box(g, wf, (-1.2, 0, 3.0), (0.3, 0.3, 2.0), OAK)
    spool(wf, -1.2, 0, 4.0, 0.8, WINE)
    npc(11.5, 0.6)
    stool(9.0, -1.5)
    rf = M @ frame(15.0, -2.0, FL, -PI / 2)
    A.box(bI, rf, (0, -0.2, 6.5), (5.4, 0.4, 5.0), OAK2)
    for r in range(4):
        A.box(A.props, rf, (0, -0.55, 4.6 + r * 1.25), (5.0, 0.4, 0.15), OAK)
        for c in range(6):
            spool(rf, -2.1 + c * 0.84, -0.6, 4.7 + r * 1.25, 0.8)
    for x, y in ((6.6, -2.8), (-6.6, -2.8)):
        mannequin(x, y, FL, 0.0)

    # -- outside: rune band, crystal lamp, the spool sign, lamps and a bench on the podium
    rune_band(Ff.f, 0.0, 13.3, 6.6)
    wall_crystal(Ff.f, -4.1, 10.6)
    shop_sign(M, 4.1, -8.6, 16.6, "spool")
    for s in (-1, 1):
        crystal_lamp(M, s * 20.0, -12.2, 0.0, 6.5)
    bench_seat(17.2, -11.8, 3.6, 0.0, 0.0, back=True)
    for k, x in enumerate((-19.0, -17.4)):
        A.tube(A.props, M, x, -11.6, 0.0, 1.2, 0.6, 0.75, TERRA[k], 10)
        A.props.blob(W(x, -11.6, 1.6), 0.65, rng.choice(LEAF), 0.9)
    npc(-9.0, -11.8, 0.0)


# =========================================================================================================================
# #27 STABLES: a long stable block of limestone with a half-timbered hay loft, six stalls along the back, a ridge cupola
# with a teal spire, a hoist over the paddock door, and a fenced grass paddock with a wide gate, trough and feeder
# =========================================================================================================================
def stall(i, x0, x1, y0, y1):
    g = A.piece("Stall")
    cx = (x0 + x1) / 2
    w = x1 - x0
    if i > 0:
        yc, L = (y0 + y1) / 2 + 0.2, y1 - y0 - 0.4
        A.box(g, M, (x0, yc, FL + 2.6), (0.5, L, 5.2), OAK2)
        A.box(g, M, (x0, yc, FL + 5.45), (0.7, L + 0.1, 0.5), OAK)
        A.box(g, M, (x0, yc, FL + 8.25), (0.5, L, 0.3), OAK)
        for k in range(int((L - 0.6) / 0.75)):
            A.box(g, M, (x0, y0 + 1.0 + k * 0.75, FL + 6.9), (0.16, 0.16, 2.6), IRON)
        for k in range(int(L / 1.2)):
            A.box(A.props, M, (x0 - 0.27, y0 + 0.9 + k * 1.2, FL + 2.6), (0.06, 0.12, 4.8), OAK)
    A.box(g, M, (cx, (y0 + y1) / 2, FL + 0.12), (w - 0.7, y1 - y0 - 0.2, 0.24), HAY[1])
    for k in range(5):
        A.props.blob(W(cx + rng.uniform(-w * 0.3, w * 0.3), rng.uniform(y0 + 1.5, y1 - 2.0), FL + 0.25), rng.uniform(0.5, 0.8), rng.choice(HAY), 0.4)
    A.box(g, M, (cx, y1 - 0.8, FL + 2.9), (w - 1.4, 1.4, 1.2), OAK2)
    A.box(A.props, M, (cx, y1 - 0.8, FL + 3.45), (w - 1.8, 1.0, 0.2), HAY[0])
    for s in (-1, 1):
        A.box(g, M, (cx + s * (w / 2 - 1.0), y1 - 0.8, FL + 1.15), (0.4, 0.4, 2.3), OAK)
    for k in range(5):
        A.beam(M, (cx - 1.4 + k * 0.7, y1 - 0.25, FL + 3.8), (cx - 1.4 + k * 0.7, y1 - 1.5, FL + 5.5), 0.18, 0.18, OAK, (0, -1, 0), g)
    A.box(g, M, (cx, y1 - 1.5, FL + 5.6), (3.4, 0.3, 0.3), OAK)
    for k in range(4):
        A.props.blob(W(cx - 1.1 + k * 0.75, y1 - 0.8, FL + 4.9), 0.45, HAY[k % 3], 1.2)
    A.box(g, M, (x0 + 0.55, y0 + 1.45, FL + 2.3), (0.3, 2.4, 3.8), LIGHTWOOD)
    A.box(A.props, M, (x0 + 0.75, y0 + 1.45, FL + 3.4), (0.12, 2.0, 0.3), IRON)
    bf = F_(x1 - 1.0, y0 + 1.0)
    A.tube(A.props, bf, 0, 0, 0, 1.3, 0.55, 0.65, LIGHTWOOD, 10)
    for zz in (0.25, 1.0):
        A.tube(A.props, bf, 0, 0, zz - 0.08, zz + 0.08, 0.66, 0.66, IRON, 10)
    A.tube(A.props, bf, 0, 0, 1.1, 1.22, 0.56, 0.56, WATER, 10)
    A.box(A.props, M, (x1 - 0.35, y1 - 3.0, FL + 4.6), (0.2, 0.3, 0.3), IRON)
    A.tube(A.props, M @ frame(x1 - 0.42, y1 - 3.0, FL + 4.0) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -0.08, 0.08, 0.5, 0.5, IRON, 10)
    A.box(A.props, M, (cx, y0 - 0.55, FL + 10.2), (1.8, 0.12, 0.8), NAVY)
    A.box(A.props, M, (cx, y0 - 0.63, FL + 10.2), (1.2, 0.08, 0.25), GOLD)


def stables():
    start("Stables", 27, 2727)
    MT, Z2, Z3 = 13.0, 14.2, 20.6
    OUT = rect(-24, -8.6, 9, 12.4)
    BARN = (-4.5, 4.5, 1.0, 11.6)
    EAST = (-3.5, 3.5, 1.0, 11.2)
    xs = [-22.0 + 29.0 * i / 6 for i in range(7)]
    scx = [(xs[i] + xs[i + 1]) / 2 for i in range(6)]
    OPEN = [((-19.5, -8.6), "arch", 3.0, 5.02, 9.02, 1.4), ((4.2, -8.6), "arch", 3.0, 5.02, 9.02, 1.4),
            ((-24, 1.9), "arch", 3.0, 5.02, 9.02, 1.4)] + [((scx[k], 12.4), "arch", 2.6, 7.52, 9.32, 1.2) for k in (1, 4)]
    plinth(OUT, 1.6, 1.0)
    A.use("Stone_Walls", "Body_Frame")
    walls(OUT, OPEN, 1.0, MT, big=3.4, courses=(1.75, 2.0, 2.25), extra_holes={0: [BARN], 1: [EAST]})
    ring(A.stonework, OUT, 1.4, 2.2, MT - 0.5, MT, LIMED)
    ring(A.stonework, OUT, -0.3, 1.9, MT, Z2, TRIM)
    Ff, Fe = Face(OUT[0], OUT[1]), Face(OUT[1], OUT[2])
    casing(Ff.f, *BARN, sill=0)
    casing(Fe.f, *EAST, sill=0)
    rune_band(Ff.f, 0.0, 13.6, 8.4, 9, y=-1.9, plaque=False)
    # sliding barn doors hung on an iron rail, rolled aside
    for x in (-14.4, -0.6):
        A.box(A.body, M, (x, -11.0, 6.4), (4.2, 0.4, 9.6), LIGHTWOOD)
        for z in (2.4, 10.4):
            A.box(A.body, M, (x, -11.27, z), (4.0, 0.14, 0.7), OAK)
        A.beam(M, (x - 1.8, -11.3, 2.8), (x + 1.8, -11.3, 10.0), 0.6, 0.14, OAK, (0, -1, 0))
        for s in (-1, 1):
            A.box(A.props, M, (x + s * 1.4, -11.0, 11.55), (0.5, 0.5, 0.5), IRON)
    A.box(A.props, M, (-7.5, -11.0, 11.95), (19.0, 0.3, 0.3), IRON)

    timber_storey(OUT, Z2, Z3, {0: "wbxbxbw", 1: "bwb", 2: "bxbxbxb", 3: "bwb"})
    RISE = 9.5
    A.roofing(M, -7.5, 2.0, Z3, 33, 21, RISE, TERRA, "x", 1.4, 1.2, PLASTERS[1])
    rz = Z3 - 0.5 + RISE
    A.gable_front(M, -24, 2.0, Z3, 21, RISE, 1, -PI / 2)
    # the east gable: a hay door, a hoist beam with its pulley and a bale on the rope, over the paddock
    gf = M @ frame(9, 2.0, Z3, PI / 2)
    A.gable_front(M, 9, 2.0, Z3, 21, RISE, 0, PI / 2)
    A.box(A.body, gf, (0, -0.4, 2.9), (3.4, 0.4, 4.2), OAK2)
    for s in (-1, 1):
        A.box(A.body, gf, (s * 1.95, -0.55, 2.9), (0.5, 0.55, 4.8), OAK)
    A.box(A.body, gf, (0, -0.55, 5.3), (4.4, 0.55, 0.5), OAK)
    A.beam(gf, (0, 0.5, 6.3), (0, -4.2, 6.3), 0.8, 0.8, OAK, (1, 0, 0))
    A.beam(gf, (0, -0.4, 4.7), (0, -2.6, 6.1), 0.45, 0.45, OAK2, (1, 0, 0))
    A.tube(A.props, gf @ frame(0, -3.7, 5.5) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -0.2, 0.2, 0.5, 0.5, IRON, 10)
    A.box(A.props, gf, (0, -3.7, 1.2), (0.12, 0.12, 8.2), HAY[1])
    hay_bale(gf, 0, -3.7, -4.6, 0.0, 1.0)
    # the ridge cupola: louvred timber lantern, teal spire, the sword vane
    cb = A.R["Body_Frame"]
    A.box(cb, M, (-7.5, 2.0, rz - 0.9), (4.4, 4.4, 3.0), OAK2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(cb, M, (-7.5 + sx * 1.95, 2.0 + sy * 1.95, rz + 1.9), (0.5, 0.5, 2.6), OAK)
    for k in range(4):
        f = M @ frame(-7.5, 2.0, rz + 0.6, k * PI / 2)
        for j in range(5):
            A.box(A.props, f, (0, -1.9 - 0.02 * (j % 2), 0.4 + j * 0.5), (3.3, 0.18, 0.42), LIGHTWOOD, 0.0, Matrix.Rotation(0.5, 3, "X"))
    A.box(cb, M, (-7.5, 2.0, rz + 3.35), (5.0, 5.0, 0.3), OAK)
    top = teal_spire(-7.5, 2.0, rz + 3.5, 2.7, 4.0, 4, False)
    A.box(A.roof, M, (-7.5, 2.0, rz + 8.0), (0.3, 0.3, 1.0), IRON)
    sword_vane(M, -7.5, 2.0, rz + 8.5, 0.6)

    # -- inside: flagged floor, six stalls under the hay loft, an open aisle to the roof
    A.use("Stone_Base", "Body_Interior")
    linings(OUT, OPEN, FL, MT, PLASTER_IN, skip_holes={0: [BARN], 1: [EAST]})
    flags(A.stonework, -22, 7, -6.6, 10.4, FL, LIME + LIMED, 2.6, 0.35)
    A.box(A.props, M, (-7.5, 2.2, FL + 0.03), (28.0, 0.5, 0.12), IRON)
    A.box(A.stonework, M, (-7.5, -8.65, 1.325), (7.8, 3.9, 0.35), TRIM[0])
    A.box(A.stonework, M, (9.05, 1.9, 1.325), (3.9, 5.8, 0.35), TRIM[0])
    ring(A.R["Body_Interior"], OUT, -2.35, -0.35, MT - 0.45, Z2 - 0.3, [OAK])
    for i in range(6):
        stall(i, xs[i], xs[i + 1], 3.4, 10.4)
    DK = 14.2
    bI = A.R["Body_Interior"]
    A.box(bI, M, (-7.5, 6.55, DK - 0.3), (29.0, 7.7, 0.6), OAK2)
    for k in range(13):
        A.box(bI, M, (-21.4 + k * 2.4, 6.55, DK - 1.0), (0.6, 7.7, 0.8), OAK)
    A.box(bI, M, (-7.5, 3.0, DK - 1.1), (29.0, 0.9, 1.0), OAK)
    for x in xs[1:-1]:
        A.box(bI, M, (x, 3.0, (FL + DK - 1.6) / 2), (0.9, 0.9, DK - 1.6 - FL), OAK)
        for s in (-1, 1):
            A.beam(M, (x + s * 0.3, 3.0, DK - 4.2), (x + s * 2.2, 3.0, DK - 1.65), 0.5, 0.5, OAK2, (0, 1, 0), bI)
    for k in range(12):
        x = -17.2 + k * 2.2
        A.box(bI, M, (x, 2.95, DK + 1.5), (0.35 if 0 < k < 11 else 0.7, 0.35 if 0 < k < 11 else 0.7, 3.0), OAK)
    A.box(bI, M, (-5.1, 2.95, DK + 3.15), (24.6, 0.5, 0.4), OAK2)
    A.box(bI, M, (-5.1, 2.95, DK + 1.4), (24.6, 0.3, 0.3), OAK2)
    for s in (-1, 1):
        A.beam(M, (-19.6 + s * 0.7, 0.2, FL), (-19.6 + s * 0.7, 2.7, DK + 2.4), 0.3, 0.3, OAK, (1, 0, 0), A.props)
    for k in range(11):
        t = (k + 0.5) / 11
        A.box(A.props, M, (-19.6, 0.2 + 2.5 * t, FL + (DK + 2.4 - FL) * t), (1.4, 0.2, 0.2), LIGHTWOOD)
    for k, (x, y) in enumerate(((-14.0, 9.0), (-11.2, 9.0), (-8.4, 9.0), (-12.6, 9.0), (-1.0, 9.2), (1.8, 9.2), (4.8, 8.6), (-2.0, 6.2))):
        hay_bale(M, x, y, DK + (1.5 if k == 3 else 0.0), 0.0 if k != 7 else 0.4)
    for k in range(14):
        A.props.blob(W(rng.uniform(-21, 6), rng.uniform(5.0, 10.0), DK), rng.uniform(0.7, 1.1), rng.choice(HAY), 0.45)
    trusses((-19.5, -11.5, -3.5, 4.5), -7.3, 11.3, Z3 - 1.2, 2.0, rz - 0.7)
    for x in (-15.5, -7.5, 0.5):
        A.box(A.props, M, (x, -1.8, 16.0), (0.15, 0.15, 3.2), IRON)
        crystal_cage(M, x, -1.8, 11.3, 0.95)
        A.box(A.props, M, (x, -1.8, 17.5), (1.0, 13.4, 0.4), OAK)

    # tack corner: the stable master's counter, saddles below the window, bridles; feed bins and a bench by the barn door
    g, f = counter(-17.5, -2.4, 5.0, 2.2, FL, PI / 2)
    A.box(A.props, f, (1.0, 0.2, 4.1), (1.6, 1.1, 0.2), PAPER)
    A.box(A.props, f, (-1.4, 0.3, 4.3), (0.8, 0.8, 0.6), LIGHTWOOD)
    npc(-20.3, -2.4)
    for x in (-21.2, -18.4):
        A.box(A.props, M, (x, -5.9, FL + 3.2), (0.5, 1.4, 0.5), OAK)
        sf = M @ frame(x, -5.4, FL + 3.4)
        A.box(A.props, sf, (0, 0, 0.4), (1.8, 2.0, 0.5), LEATHER[0], 0.1)
        for s in (-1, 1):
            A.box(A.props, sf, (s * 0.95, 0, -0.2), (0.15, 1.6, 1.3), LEATHER[2])
        A.box(A.props, sf, (0, 0.8, 0.85), (1.2, 0.4, 0.5), LEATHER[1])
    for k in range(4):
        A.box(A.props, M, (-21.8, -4.6 + k * 1.1, FL + 7.4), (0.6, 0.2, 0.2), IRON)
        A.box(A.props, M, (-21.6, -4.6 + k * 1.1, FL + 6.4), (0.12, 0.6, 1.8), LEATHER[k % 3])
    for x in (-0.6, 1.9):
        A.box(A.props, M, (x, -5.7, FL + 1.2), (2.3, 1.4, 2.4), OAK2, 0.08)
        A.box(A.props, M, (x, -5.7, FL + 2.5), (2.5, 1.6, 0.25), OAK)
    for k in range(3):
        sack(M, -0.4 + k * 1.2, -3.9, FL, 0.8, PAPER)
    bench_seat(5.0, -5.3, 3.6, FL, PI, back=True)
    npc(-9.9, -0.4)
    npc(4.6, 0.6)
    A.box(A.props, M, (-4.4, 1.4, FL + 3.4), (0.2, 0.2, 6.8), LIGHTWOOD, 0.0, Matrix.Rotation(0.2, 3, "X"))
    for k in range(3):
        pf = M @ frame(-22.2 + 0.0 * k, -0.4 + k * 0.9, FL) @ Matrix.Rotation(-0.18, 4, "X")
        A.box(A.props, pf, (0, 0, 3.4), (0.2, 0.2, 6.6), LIGHTWOOD)
        A.box(A.props, pf, (0, 0, 6.8), (0.9, 0.15, 0.25), IRON)
        for j in range(3):
            A.box(A.props, pf, (-0.35 + j * 0.35, 0, 7.4), (0.1, 0.1, 1.1), IRON)
    wb = M @ frame(2.6, 5.0 - 6.0, FL, 0.4)
    A.add(A.props, wb, [(-1.4, -1.0, 1.0), (1.2, -1.0, 1.0), (1.2, 1.0, 1.0), (-1.4, 1.0, 1.0), (-1.8, -1.3, 2.4), (1.6, -1.3, 2.4), (1.6, 1.3, 2.4), (-1.8, 1.3, 2.4)],
          [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], OAK2)
    A.tube(A.props, wb @ frame(2.0, 0, 0.8) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.2, 0.2, 0.8, 0.8, OAK, 10)
    for sy in (-1, 1):
        A.beam(wb, (1.6, sy * 0.9, 1.2), (-3.4, sy * 1.0, 2.2), 0.25, 0.25, OAK)
        A.box(A.props, wb, (-0.8, sy * 0.9, 0.5), (0.25, 0.25, 1.0), OAK)
    for k in range(5):
        A.props.blob(wb @ Vector((rng.uniform(-1, 1), rng.uniform(-0.6, 0.6), 2.4)), 0.6, rng.choice(HAY), 0.6)

    # -- the street side: landing, trough and hitching rail, lamps, horseshoe sign, banners
    landing(-7.5, -10.2, 11.0, FL, 1.8, 2)
    trough(-18.5, -13.9, 5.6, 2.0, 0.0, 0.0)
    pf = M @ frame(-21.9, -13.9, 0)
    A.box(A.props, pf, (0, 0, 2.2), (0.7, 0.7, 4.4), IRON)
    A.box(A.props, pf, (0, 0, 4.5), (1.0, 1.0, 0.3), GOLD)
    A.beam(pf, (0, 0, 4.1), (0.0, 1.9, 5.0), 0.25, 0.25, IRON, (1, 0, 0), A.props)
    A.beam(pf, (0.3, 0, 3.2), (1.5, 0, 2.9), 0.3, 0.3, IRON, (0, 1, 0), A.props)
    for x in (-22.0, -15.0):
        A.box(A.body, M, (x, -12.0, 2.0), (0.6, 0.6, 4.0), OAK)
    A.box(A.body, M, (-18.5, -12.0, 3.7), (7.6, 0.45, 0.45), LIGHTWOOD)
    for x in (-14.0, -1.0):
        crystal_lamp(M, x, -11.0, 0.0, 6.0)
    shop_sign(M, -13.8, -10.1, 12.4, "horseshoe")
    for nm, x in (("West", -19.5), ("East", 4.2)):
        banner(nm, M, x, -9.7, Z3 - 0.8, 2.6, 5.2, NAVY)
    cf = M @ frame(3.6, -13.0, 0, 0.12)
    A.box(A.props, cf, (0, 0, 2.2), (5.2, 2.8, 1.2), LIGHTWOOD)
    for s in (-1, 1):
        whl = cf @ frame(0.6, s * 1.6, 1.5) @ Matrix.Rotation(PI / 2, 4, "X")
        A.tube(A.props, whl, 0, 0, -0.2, 0.2, 1.5, 1.5, OAK2, 12)
        A.beam(cf, (-2.6, s * 0.7, 2.0), (-4.6, s * 0.7, 0.4), 0.3, 0.3, OAK)
    for k in range(4):
        hay_bale(cf, -1.2 + (k % 2) * 2.4, 0, 2.8 + (k // 2) * 1.5, 0.0, 0.85)

    # -- the paddock: grass, a post-and-rail fence with a wide gate, a stone ramp to the stable door, trough, feeder
    A.use("Stone_Base")
    tiles(A.stonework, 10.8, 25.6, -12.6, 12.8, 2.9, 0.15, LEAF, 0.3, pattern="rand")
    A.box(A.stonework, M, (11.4, 1.9, 0.25), (2.4, 7.6, 1.3), TRIM[1], 0.1)
    fence(10.8, -13.0, 14.8, -13.0)
    fence(23.2, -13.0, 26.0, -13.0)
    fence(26.0, -13.0, 26.0, 13.2)
    fence(26.0, 13.2, 10.8, 13.2)
    fence(10.8, -13.0, 10.8, -10.3)
    for x in (14.8, 23.2):
        A.box(A.stonework, M, (x, -13.0, 2.8), (1.6, 1.6, 5.6), LIME[1], 0.1)
        A.box(A.stonework, M, (x, -13.0, 5.8), (2.0, 2.0, 0.4), TRIM[0], 0.1)
        crystal_cage(M, x, -13.0, 6.0, 0.8)
    for x, s in ((15.6, 1), (22.4, -1)):
        A.box(A.body, M, (x + s * 0.0, -10.8, 2.3), (0.4, 4.0, 0.5), LIGHTWOOD)
        A.box(A.body, M, (x, -10.8, 3.8), (0.4, 4.0, 0.5), LIGHTWOOD)
        A.box(A.body, M, (x, -9.0, 2.2), (0.5, 0.5, 3.4), OAK)
        A.beam(M, (x, -12.6, 1.4), (x, -9.2, 3.9), 0.4, 0.3, OAK, (1, 0, 0))
    trough(21.5, 6.0, 6.0, 2.6, 0.15, PI / 2)
    hf = M @ frame(21.5, -4.5, 0.15)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.body, hf, (sx * 1.8, sy * 0.9, 2.2), (0.45, 0.45, 4.4), OAK)
    for k in range(6):
        A.beam(hf, (-1.6 + k * 0.64, -0.9, 4.2), (-1.6 + k * 0.64, 0.0, 1.6), 0.15, 0.15, OAK2, (1, 0, 0), A.props)
        A.beam(hf, (-1.6 + k * 0.64, 0.9, 4.2), (-1.6 + k * 0.64, 0.0, 1.6), 0.15, 0.15, OAK2, (1, 0, 0), A.props)
    A.box(A.body, hf, (0, 0, 4.5), (4.2, 2.4, 0.3), OAK)
    for k in range(6):
        A.props.blob(hf @ Vector((-1.5 + k * 0.6, 0, 3.6)), 0.6, rng.choice(HAY), 1.1)
    for k in range(2):
        A.box(A.stonework, M, (13.2 + k * 0.0, -8.0 - k * 1.2, (1.2 - 0.6 * k) / 2 + 0.15), (2.4, 1.2, 1.2 - 0.6 * k), LIME[k + 1], 0.1)
    npc(18.0, 1.0, 0.15)


# =========================================================================================================================
# #26 GATE GUARD BARRACKS: a sturdy stone hall of the city guard with a crenellated corner tower and teal spire, a stone
# crest pediment with crossed swords, bunk rooms and a mess, and a walled drill yard with dummies, targets and racks
# =========================================================================================================================
def bunk(x, y, yaw=0.0):
    """A two-tier bunk, head at local -x; each tier is its own Bed mesh."""
    f = F_(x, y, FL, yaw)
    L, Wd = 7.0, 3.4
    b = A.R["Body_Interior"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(b, f, (sx * (L / 2 - 0.25), sy * (Wd / 2 - 0.25), 4.3), (0.5, 0.5, 8.6), OAK)
    for zb in (1.0, 5.2):
        g = A.piece("Bed")
        A.box(g, f, (0, 0, zb), (L - 1.0, Wd - 1.0, 0.4), OAK2)
        for sy in (-1, 1):
            A.box(g, f, (0, sy * (Wd / 2 - 0.25), zb + 0.1), (L - 1.0, 0.4, 0.8), OAK)
        A.box(g, f, (0, 0, zb + 0.5), (L - 1.2, Wd - 1.2, 0.6), PLASTERS[0])
        A.box(g, f, (0.9, 0, zb + 0.85), (L - 3.2, Wd - 1.0, 0.25), NAVY)
        A.box(g, f, (0.9, 0, zb + 0.99), (0.5, Wd - 0.95, 0.06), GOLD)
        A.box(g, f, (-(L / 2) + 1.3, 0, zb + 0.95), (1.2, Wd - 1.8, 0.45), TRIM[0])
    for k in range(4):
        A.box(A.props, f, (L / 2 + 0.05, 0, 1.6 + k * 1.1), (0.15, Wd - 1.0, 0.25), LIGHTWOOD)


def barracks():
    start("Barracks", 26, 2626)
    MT = 20.0
    OUT = rect(-16, -2, 16, 25)
    OPEN = [((0, -2), "door", 7.0, 1.02, 11.02, 2.0)] \
        + [((16, y), "lancet", 3.0, 11.02, 15.52, 1.4) for y in (4.5, 12.0, 19.5)] \
        + [((-16, y), "lancet", 3.0, 11.02, 15.52, 1.4) for y in (4.5, 12.0, 19.5)]
    plinth(OUT)
    A.use("Stone_Walls", "Body_Frame")
    walls(OUT, OPEN, 1.0, MT, big=3.8, courses=(2.0, 2.25, 2.5))
    ring(A.stonework, OUT, 1.4, 2.5, MT - 0.5, MT, LIMED)
    ring(A.stonework, OUT, -0.3, 2.1, MT, MT + 1.2, TRIM)
    # buttresses on the back wall
    Fb = Face(OUT[2], OUT[3])
    for X in (-8.0, 0.0, 8.0):
        gb = Fb.f @ frame(Fb.lx((X, 25)), 0, 0)
        for i, (wid, dep, z0, z1, rise, nxt) in enumerate(((4.0, 2.6, -0.5, 7.52, 1.125, 2.0), (3.4, 2.0, 8.645, 13.27, 1.125, 1.4), (2.8, 1.4, 14.395, 17.52, 1.0, 0.5))):
            A.box(A.stonework, gb, (0, -dep / 2, (z0 + z1) / 2), (wid, dep, z1 - z0), LIME[(i + 1) % 5], 0.15)
            extrude(A.stonework, gb, [(-dep, z1), (0.0, z1), (0.0, z1 + rise), (-nxt, z1 + rise)], "x", -wid / 2, wid / 2, TRIM[i % 2])
    A.roofing(M, 0, 11.5, MT + 1.2, 32, 27, 11, TERRA, "x", 1.4, 1.0, LIME[0])
    rz = MT + 1.2 - 0.5 + 11
    for s in (-1, 1):
        sword_vane(M, s * 16.7, 11.5, rz + 0.3, 0.6)
        gf = M @ frame(s * 16.0, 11.5, MT + 1.2, PI / 2 if s > 0 else -PI / 2)
        extrude(A.body, gf, circle(0, 4.6, 1.6, 12), "y", -0.75, -0.45, OAK)
        extrude(A.glow, gf, circle(0, 4.6, 1.1, 12), "y", -0.6, -0.35, GLOW)

    # the crest pediment over the door: a stone gable with crossed swords behind the city shield
    A.use("Stone_Walls")
    ped = [(-6.0, MT + 1.2), (6.0, MT + 1.2), (0.0, MT + 6.6)]
    extrude(A.stonework, M, ped, "y", -3.9, -1.2, LIME[2])
    for s in (-1, 1):
        A.beam(M, (s * 6.6, -4.0, MT + 1.0), (0, -4.0, MT + 7.4), 0.8, 1.2, TRIM[0], (0, -1, 0), A.stonework)
    A.box(A.stonework, M, (0, -3.95, MT + 1.45), (13.4, 1.3, 0.5), TRIM[1], 0.1)
    crossed_swords(M, 0, -3.9, MT + 3.4, 4.6, NAVY)
    A.box(A.props, M, (0, -4.0, MT + 7.6), (0.7, 0.7, 0.7), GOLD)
    octa(A.glow, M, 0, -4.0, MT + 8.6, 0.4, 0.8, MANA)

    # -- the corner tower: core, coursed faces with glowing slits, corbelled crenellated parapet, teal spire, a flag
    A.use("Stone_Base")
    tw = rect(-17.5, -11.5, -9.5, -2.5)
    TT = 31.0
    extrude(A.stonework, M, offset(tw, 1.6), "z", -1.5, 0.5, LIMED[0])
    extrude(A.stonework, M, offset(tw, 0.9), "z", 0.4, 1.0, TRIM[1])
    A.use("Stone_Walls")
    A.box(A.stonework, M, (-13.5, -7.0, (TT - 1.5) / 2), (7.6, 8.6, TT + 1.5), CORE_C)
    bands = ((9.0, 12.0), (17.0, 20.0), (24.5, 27.5))
    for i in range(4):
        F = Face(tw[i], tw[(i + 1) % 4])
        holes = [(-0.45, 0.45, z0, z1) for z0, z1 in bands] if i != 2 else []
        masonry(F.f, -F.L / 2, F.L / 2, 1.0 + 0.04 * (i % 2), TT - 1.0, holes, thick=1.2, big=3.0, courses=(1.75, 2.0, 2.25), colours=LIME + LIMED)
        for z0, z1 in (bands if i != 2 else ()):
            A.box(A.glow, F.f, (0, 0.1, (z0 + z1) / 2), (0.9, 0.15, z1 - z0), GLOW)
            A.box(A.stonework, F.f, (0, -1.0, z1 + 0.3), (2.0, 1.4, 0.6), TRIM[0], 0.1)
            A.box(A.stonework, F.f, (0, -1.0, z0 - 0.3), (2.2, 1.4, 0.6), TRIM[1], 0.1)
    for i in range(4):
        a, v, c = tw[i - 1], tw[i], tw[(i + 1) % 4]
        quoins(v, Face(a, v).n, Face(v, c).n, 1.0, TT - 1.0, 2.6, 1.8, 1.4)
    extrude(A.stonework, M, offset(tw, 1.3), "z", TT - 1.0, TT, TRIM[0])
    for i in range(4):
        F = Face(tw[i], tw[(i + 1) % 4])
        n = int(F.L / 1.6)
        for k in range(n + 1):
            A.box(A.stonework, F.f, (-F.L / 2 + k * F.L / n, -1.6, TT - 1.6), (0.9, 1.2, 1.2), LIMED[k % 2], 0.1)
    ring(A.stonework, tw, 0.5, 1.9, TT, TT + 2.6, LIME)
    for i in range(4):
        F = Face(tw[i], tw[(i + 1) % 4])
        n = int((F.L + 3.0) / 2.6)
        for k in range(n):
            x = -(F.L + 3.0) / 2 + 1.0 + k * (F.L + 1.0) / (n - 1)
            A.box(A.stonework, F.f, (x, -1.2 - 0.03 * (k % 2), TT + 3.5), (1.6, 1.4, 1.8), rng.choice(LIME), 0.1)
    teal_spire(-13.5, -7.0, TT + 0.3, 4.2, 9.0, 6)
    sword_vane(M, -13.5, -7.0, TT + 0.3 + 9.0 + 1.9, 0.6)
    A.box(A.props, M, (-17.6, -11.6, TT + 7.0), (0.4, 0.4, 9.0), IRON)
    A.props.blob(W(-17.6, -11.6, TT + 11.6), 0.45, GOLD)
    flag = A.cloth("Flag")
    extrude(flag, M @ frame(-17.6, -11.6, 0, PI / 2 + 0.3), [(0.25, TT + 10.9), (5.2, TT + 10.6), (4.2, TT + 9.4), (5.2, TT + 8.2), (0.25, TT + 7.9)], "y", -0.08, 0.08, NAVY)
    banner("Tower", M, -13.5, -13.55, TT - 2.2, 3.2, 9.0, NAVY)

    # -- the hall inside: flagged floor, a long runner, trusses, bunks, the mess table, racks and armour
    A.use("Stone_Base", "Body_Interior")
    linings(OUT, OPEN, FL, MT, PLASTER_IN)
    flags(A.stonework, -14, 14, 0, 23, FL, LIME + LIMED, 3.0, 0.35)
    A.box(A.stonework, M, (0, -2.05, 1.325), (6.8, 3.9, 0.35), TRIM[0])
    door_leaves(0, 0.0, 6.6, 9.4)
    bI = A.R["Body_Interior"]
    for x in (-10.0, -3.5, 3.5, 10.0):
        A.box(bI, M, (x, 11.5, MT + 0.3), (1.0, 26.4, 1.2), OAK)
        A.box(bI, M, (x, 11.5, (MT + 1.5 + rz - 0.7) / 2), (0.8, 0.8, rz - 0.7 - MT - 1.5), OAK)
        for y, s in ((0.0, 1), (23.0, -1)):
            A.box(A.stonework, M, (x, y + s * 0.6, MT - 1.1), (1.4, 1.2, 1.6), TRIM[0], 0.1)
            A.beam(M, (x, y + s * 0.4, MT - 2.4), (x, y + s * 3.0, MT - 0.05), 0.6, 0.6, OAK2, (1, 0, 0), bI)
            A.beam(M, (x, 11.5 - s * 0.3, MT + 1.6), (x, 11.5 - s * 6.8, MT + 1.6 + (rz - MT) * 0.4), 0.55, 0.55, OAK2, (1, 0, 0), bI)
    A.box(bI, M, (0, 11.5, MT + 0.35), (0.9, 23.6, 1.0), OAK)
    for y in (7.5, 15.5):
        chandelier(0, y, 13.5, MT - 0.15, 2.6, 8)
        octa(A.glow, M, 0, y, 14.6, 0.45, 0.8, MANA, 1.0)
    rug(0, 9.5, 4.4, 15.0, NAVY)
    for k, y in enumerate((6.4, 11.0, 15.6)):
        bunk(-10.4, y, 0.0)
        bunk(10.4, y, PI)
        chest(-6.0, y, FL, PI / 2, 2.4, 1.5, 1.5, (OAK2, LIGHTWOOD)[k % 2])
        chest(6.0, y, FL, -PI / 2, 2.4, 1.5, 1.5, (LIGHTWOOD, OAK2)[k % 2])
    npc(-3.0, 9.0)
    # the mess: a long table, benches each side, bread, bowls and mugs, a crest on the back wall
    tf = table(0, 20.0, 14.0, 3.2, FL, 0.0, 3.4)
    for k in range(7):
        x = -6.0 + k * 2.0
        for s in (-1, 1):
            A.tube(A.props, tf, x + 0.3 * s, s * 0.8, 3.4, 3.75, 0.45, 0.55, LIGHTWOOD, 8)
        if k % 2 == 0:
            A.tube(A.props, tf, x + 0.8, 0.0, 3.4, 4.2, 0.3, 0.3, GOLD, 8)
        else:
            A.props.blob(tf @ Vector((x, 0.0, 3.75)), 0.5, HAY[0], 0.6)
    crystal_cage(tf, 0.0, 0.0, 3.4, 0.6)
    bench_seat(0, 18.2, 13.0, FL, 0.0)
    bench_seat(0, 21.8, 13.0, FL, PI)
    npc(3.0, 16.9)
    bw = M @ frame(0, 23.0, FL)
    weapon_wall(bw, -13.6, -8.2, 4.0, 10.5, "sxas")
    weapon_wall(bw, 8.2, 13.6, 4.0, 10.5, "asxs")
    banner("Hall", M, 0, 22.75, 16.0, 3.2, 7.4, NAVY)
    crossed_swords(M @ frame(0, 23.0, 0), 0, 0, 18.0, 4.2, None)
    for s in (-1, 1):
        armour_stand(s * 11.0, 19.0, FL, 0.0, STEEL[(s + 1) // 2], NAVY)
    # the captain's desk by the door, a notice board, a spear stand
    g, f = counter(9.5, 2.6, 3.4, 2.2, FL, -PI / 2)
    A.box(A.props, f, (0.4, 0.2, 4.1), (1.8, 1.2, 0.15), PAPER)
    A.box(A.props, f, (-0.9, 0.3, 4.35), (0.2, 0.2, 0.7), GOLD)
    A.beam(f, (-0.9, 0.3, 4.7), (-1.3, 0.6, 5.6), 0.08, 0.2, PAPER, (1, 0, 0), A.props)
    npc(12.2, 2.6)
    stool(6.6, 2.6)
    nf = M @ frame(-14.0, 2.6, FL, PI / 2)
    A.box(bI, nf, (0, -0.2, 7.0), (4.6, 0.4, 3.4), LIGHTWOOD)
    for k in range(5):
        A.box(A.props, nf, (-1.6 + k * 0.8, -0.45, 7.2 + 0.4 * ((k * 3) % 2)), (0.7, 0.08, 1.0), PAPER)
    for k in range(5):
        spear(M, -12.0 + 0.5 * k, 1.0, FL, 9.0)
    A.box(A.props, M, (-11.0, 1.0, FL + 0.3), (3.4, 1.2, 0.6), OAK2)
    A.box(A.props, M, (-11.0, 1.0, FL + 4.5), (3.0, 0.5, 0.4), OAK)

    # -- the drill yard: paving, a low crenellated wall with a gate, crests and crystal lamps, dummies, targets and racks
    landing(0, -4.0, 12.0, FL, 2.0, 2)
    Ff = Face(OUT[0], OUT[1])
    rune_band(Ff.f, 0.0, 18.2, 8.0)
    banner("East", M, 9.0, -4.0, 18.6, 3.2, 8.0, NAVY)
    wall_crystal(Ff.f, 13.2, 10.0)
    A.use("Stone_Base")
    flags(A.stonework, -18.4, 18.4, -24.6, -13.6, 0.15, PAVE, 3.0, 0.3)
    flags(A.stonework, -7.4, 18.4, -13.6, -5.2, 0.15, PAVE, 3.0, 0.3)
    for x0, y0, x1, y1 in ((-19.0, -25.3, -7.5, -25.3), (7.5, -25.3, 19.0, -25.3), (-19.0, -25.3, -19.0, -13.4), (19.0, -25.3, 19.0, -5.2)):
        f, L = wall_seg(A.stonework, x0, y0, x1, y1, 0.0, 4.0, 1.2, LIME[1])
        A.box(A.stonework, f, (0, 0, 4.2), (L + 0.6, 1.6, 0.4), TRIM[0], 0.1)
        n = max(1, int(L / 2.4))
        for k in range(n):
            A.box(A.stonework, f, (-L / 2 + (k + 0.5) * L / n, 0, 5.1), (1.2, 1.2, 1.4), rng.choice(LIME), 0.1)
    for s in (-1, 1):
        x = s * 6.3
        A.box(A.stonework, M, (x, -25.3, 3.75), (2.4, 2.4, 7.5), LIME[3], 0.12)
        A.box(A.stonework, M, (x, -25.3, 7.7), (3.0, 3.0, 0.4), TRIM[0], 0.1)
        crystal_cage(M, x, -25.3, 7.9, 1.0)
        crossed_swords(M, x, -26.5, 4.4, 3.6, NAVY)
    for x, y in ((9.5, -21.0), (14.0, -21.0), (11.8, -16.5)):
        training_dummy(x, y, 0.15, 0.0)
    archery_target(-13.5, -21.5, 0.15, 0.25)
    archery_target(-9.0, -22.5, 0.15, 0.1)
    rf = M @ frame(17.4, -16.0, 0.15, PI / 2)
    A.box(A.props, rf, (0, 0, 0.4), (7.0, 1.6, 0.8), OAK2)
    A.box(A.props, rf, (0, 0, 5.2), (7.0, 0.6, 0.5), OAK)
    for s in (-1, 1):
        A.box(A.props, rf, (s * 3.3, 0, 3.0), (0.5, 0.5, 6.0), OAK)
    for k in range(6):
        spear(rf, -2.6 + k * 1.05, 0.0, 0.8, 8.6)
    sr = M @ frame(17.4, -9.0, 0.15, PI / 2)
    A.box(A.props, sr, (0, 0.2, 2.6), (5.0, 0.4, 5.0), OAK2)
    for k in range(4):
        sword(sr, -1.8 + k * 1.2, -0.1, 4.6, 3.0)
    bench_seat(-17.4, -18.0, 5.0, 0.15, PI / 2, back=True)
    for s in (-1, 1):
        brazier(s * 9.5, -7.0, 0.15)
    for k, (x, y) in enumerate(((-17.6, -23.8), (-15.0, -24.1))):
        A.barrel(M @ frame(x, y, 0.15), 0, 0, 1.2, 3.0, 0.0)
    npc(5.0, -17.0, 0.15)
