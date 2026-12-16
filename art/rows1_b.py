"""Spindle Row (#47-#50) and Castle Mews Row (#97-#99) for rows1.py. Each house builds in its plot's local frame: ground floor
top at z 0, front door towards -Y."""


# =========================================================================================================================
# #47 ROPE-MAKER'S HOUSE: stone ground storey hung with rope coils on wall pegs, a plastered half-timbered upper storey with
# a timber balcony, a half-hipped roof, and a long covered side passage on the free side; inside the twisting jack, hemp
# bales, coils of rope, the counter and the hearth
# =========================================================================================================================
def ropemaker():
    zb = rhouse("R47_Ropemaker", 47, 4747)
    assert A.party == {-1}
    OUT = plan(1.35, 4.8, 2.6, 1.55)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, H2 = 12.2, 12.8, 8.0
    EAVE = Z2 + H2
    DX = -2.0
    OPEN = [O(OUT, 0, DX, "door", 5.0, 0.0, 9.7, 1.5), O(OUT, 0, -8.6, "win", 3.4, 3.0, 8.6), O(OUT, 0, 4.4, "win", 3.4, 3.0, 8.6),
            O(OUT, 1, -3.5, "door", 4.6, 0.0, 9.4, 1.4), O(OUT, 1, 4.0, "timber", 3.0, 3.4, 8.0),
            O(OUT, 2, -6.0, "timber", 3.2, 3.4, 8.0), O(OUT, 2, 3.0, "timber", 3.2, 3.4, 8.0)]
    rbase(OUT, zb, "planks")
    rstone_walls(OUT, OPEN, -0.36, MT, big=3.0)
    rcornice(OUT, MT)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    party_fill(OUT, MT + 0.5, zb)
    front_door(OUT, DX)
    bays = {0: "bwbwbwb", 1: "bwbwb", 2: "bwbwb", 3: "xbx"}
    timber_storey(OUT, Z2, H2, bays, SHUT["teal"], (0,), inner=False)
    curtains_timber(OUT, H2, Z2, bays, (0, 1, 2))
    ceiling(OUT, Z2)

    # -- the half-hipped roof, a chimney, a sword vane
    fy0, fy1 = y0 - 2.4, y1 + 1.35
    rtop = half_hip((x0 + x1) / 2 + 0.15, (fy0 + fy1) / 2, EAVE, x1 - x0 + 1.9, fy1 - fy0, 6.8, 0.55, walls=(x0 - 0.4, x1 + 0.4, y0 - 0.6, y1 + 0.6))
    rect_stack(x0 + 1.0, y1 - 3.6, x0 + 4.0, y1 - 0.8, EAVE - 1.0, rtop - 0.6)
    sword_vane(1.5, (fy0 + fy1) / 2, rtop + 0.3, 0.9)

    # -- the balcony on brackets, with its rail, pots and a coil of rope
    bx0, bx1, by = -7.0, 3.0, y0 - 1.9
    g = A.R["Body_Frame"]
    A.box(g, M, ((bx0 + bx1) / 2, (y0 - 0.7 + by) / 2, Z2 - 0.3), (bx1 - bx0, y0 - 0.7 - by, 0.6), OAK2)
    for x in (bx0 + 0.6, (bx0 + bx1) / 2, bx1 - 0.6):
        A.beam(M, (x, y0 - 0.9, MT - 2.2), (x, by + 0.4, Z2 - 0.65), 0.6, 0.6, OAK, (1, 0, 0), g)
    rail_run((bx0 + 0.3, by + 0.3), (bx1 - 0.3, by + 0.3), Z2, 2.0, OAK, g, 0.0)
    for x in (bx0 + 0.3, bx1 - 0.3):
        rail_run((x, by + 0.3), (x, y0 - 0.8), Z2, 2.0, OAK, g, 0.04)
    for x in (bx0 + 1.4, bx1 - 1.4):
        A.tube(A.props, M, x, by + 1.0, Z2, Z2 + 1.4, 0.6, 0.45, CLAY[1], 8)
        A.props.blob(W(x, by + 1.0, Z2 + 2.0), 0.75, LEAF[1], 0.9)
    rope_coil(M, (bx0 + bx1) / 2, by + 1.2, Z2)

    # -- the covered side passage: paving, posts and a pentice roof against the wall
    px0, px1 = x1 + 1.2, x1 + 4.3
    pad(px0, y0 - 1.6, px1 + 0.2, y1 + 1.0, zb, -0.5, edge=False)
    for y in (y0 - 0.6, -2.0, 3.6, y1 + 0.2):
        A.box(A.R["Body_Frame"], M, (px1 - 0.3, y, (-0.5 + MT - 2.4) / 2), (0.6, 0.6, MT - 1.9), OAK)
        A.box(A.R["Stone_Base"], M, (px1 - 0.3, y, -0.3), (1.0, 1.0, 0.5), LIMED[0], 0.06)
        for q in (-1, 1):
            if (y < y0 and q < 0) or (y > y1 and q > 0):
                continue
            A.beam(M, (px1 - 0.3, y + q * 0.3, MT - 4.2), (px1 - 0.3, y + q * 1.8, MT - 2.5), 0.4, 0.4, OAK2, (1, 0, 0), A.R["Body_Frame"])
    A.box(A.R["Body_Frame"], M, (px1 - 0.3, (y0 + y1) / 2, MT - 2.2), (0.7, y1 - y0 + 1.4, 0.7), OAK)
    slope_roof(wf(px1 + 0.3, (y0 + y1) / 2, 0, PI / 2), y1 - y0 + 1.8, px1 + 0.3 - (x1 + 1.0), MT - 1.8, 2.0, TERRA, 2.2)
    Fs = out_frame(OUT, 1)
    wall_pegs(Fs.f, Fs.lx((x1, 4.6)) - 2.4, Fs.lx((x1, 4.6)) + 2.4, 6.8, 1.9)
    crystal_sconce(Fs.f, Fs.lx((x1, 0.5)), 6.4)

    # -- the front: rope coils on wall pegs, the rope sign, a lantern, the rune plaque on the balcony
    Ff = out_frame(OUT, 0)
    wall_pegs(Ff.f, Ff.lx((-6.6, y0)), Ff.lx((-4.9, y0)), 9.8, 1.6)
    wall_pegs(Ff.f, Ff.lx((1.0, y0)), Ff.lx((2.6, y0)), 9.8, 1.6)
    trade_sign(Ff.f, Ff.lx((4.4, y0)), -1.1, 10.4, "rope")
    bracket_lantern(Ff.f, Ff.lx((-10.4, y0)), 6.0)

    # -- ground floor: the rope jack and a long rope run, hemp bales, coils, the counter, the hearth and a table
    jf = wf(ix1 - 2.4, -1.2, 0.0, -PI / 2)
    A.box(A.R["Body_Interior"], jf, (0, 0, 2.6), (4.4, 0.8, 5.2), OAK)
    for s in (-1, 1):
        A.box(A.R["Body_Interior"], jf, (s * 1.6, 0.0, 0.4), (0.9, 2.6, 0.8), OAK2)
    for k in range(3):
        A.tube(A.props, jf @ frame(-1.2 + k * 1.2, -0.5, 3.6) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.3, 0.3, 0.45, 0.45, GOLD, 8)
        A.box(A.props, M, (ix1 - 2.9 - 5.0, -2.4 + k * 1.2, 3.6), (10.0, 0.18, 0.18), ROPE)
    A.box(A.R["Body_Interior"], M, (ix1 - 13.5, -1.2, 2.0), (1.0, 4.0, 4.0), OAK2)
    npc(ix1 - 4.6, -4.4, 0.0)
    for x, y in ((ix0 + 1.8, iy1 - 1.6), (ix0 + 4.4, iy1 - 1.6), (ix0 + 1.8, iy1 - 4.0)):
        A.box(A.props, M, (x, y, 1.0), (2.4, 2.0, 2.0), ROPE, 0.1)
        for q in (-0.5, 0.5):
            A.box(A.props, M, (x + q, y, 1.0), (0.18, 2.1, 2.1), OAK2)
    for k in range(4):
        rope_coil(M, ix0 + 1.6 + 2.1 * (k % 2), iy0 + 1.6 + 2.0 * (k // 2), 0.0)
    counter(-2.0, -3.0, 5.4, 2.4, 0.0, 0.0, 3.8)
    for k in range(3):
        rope_coil(M, -3.6 + k * 1.6, -3.0, 3.8, 0.7)
    npc(-2.0, -0.8, 0.0)
    hearth(wall_frame(OUT, 2, 2.0), 0, 0.0, 6.6, 6.8, MT - 0.3)
    for x in (-0.4, 4.4):
        armchair(x, iy1 - 4.6, 0.0, face_yaw(0, 1), NAVY if x < 0 else WINE)
    rug(2.0, iy1 - 4.0, 7.0, 4.0, WINE, z=0.0)
    dining(-6.0, 2.6, 4.4, 2.8, 0.0, 2)
    crossed_swords(wall_frame(OUT, 3, 1.0), 0, -0.2, 6.8, 3.0, NAVY)
    mana_lantern(M, -2.0, 1.0, MT - 0.8, 0.55, hang=True)


# =========================================================================================================================
# #48 SCRIBE'S HOUSE: a tall narrow half-timbered block with a steep gable to the lane and a glazed study oriel on the
# upper floor, beside it a low stone wing under a lean-to roof; inside the copying desks, book presses, a lectern and the
# counter where letters are written for the neighbours
# =========================================================================================================================
def scribe():
    zb = rhouse("R48_Scribe", 48, 4848)
    assert A.party == {1}
    OUT = plan(1.3, 1.3, 2.6, 1.3)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, H2 = 12.0, 12.6, 8.0
    EAVE = Z2 + H2
    XU = x1 - 13.5
    CU = (XU + x1) / 2
    DX = (x0 + XU) / 2 - 0.4
    OPEN = [O(OUT, 0, DX, "door", 4.8, 0.0, 9.5, 1.5), O(OUT, 0, CU, "win", 4.2, 2.8, 9.0),
            O(OUT, 3, -2.0, "timber", 3.0, 3.4, 8.0), O(OUT, 2, -6.0, "timber", 3.0, 3.4, 8.0), O(OUT, 2, 3.5, "timber", 3.0, 3.4, 8.0)]
    rbase(OUT, zb, "planks")
    rstone_walls(OUT, OPEN, -0.36, MT, big=2.8, courses=(1.5, 1.75, 2.0))
    rcornice(OUT, MT)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    party_fill(OUT, MT + 0.5, zb)
    front_door(OUT, DX, 4.8, 7.6)
    ceiling(OUT, Z2)

    # -- the narrow tall block: timber storey, steep gable to the lane, the study oriel, chimney
    OUT2 = rect(XU, y0, x1, y1)
    bays = {0: "bwbwb", 1: "xbx", 2: "bwbwb", 3: "bwbwb"}
    timber_storey(OUT2, Z2, H2, bays, SHUT["blue"], (), inner=False)
    curtains_timber(OUT2, H2, Z2, bays, (0, 2, 3))
    span = x1 - XU + 1.4
    A.roofing(M, CU, (y0 + y1) / 2, EAVE, span, y1 - y0 + 0.6, 6.2, TERRA, "y", 0.4, 0.3, PLASTERS[2])
    rtop = EAVE - 0.5 + 6.2
    A.box(A.body, M, (CU, y0 - 0.85, EAVE - 0.3), (span - 0.6, 0.8, 0.8), OAK)
    A.gable_front(M, CU, y0 - 0.65, EAVE, span, 6.2, 0)
    A.win(wf(CU, y0 - 0.65, EAVE), 0, 1.5, 2.4, 2.0, None, False, 0.55)
    rect_stack(x1 - 4.6, y1 - 3.6, x1 - 1.6, y1 - 0.8, EAVE - 1.0, rtop - 2.2)
    of = wf(CU, y0, Z2 - 1.0)
    OW = 6.0
    g = A.R["Body_Frame"]
    A.box(g, of, (0, -1.1, 0.4), (OW + 0.6, 1.4, 0.8), OAK)
    for k in range(3):
        A.beam(of, (-OW / 2 + 0.6 + k * (OW - 1.2) / 2, -0.4, -2.0), (-OW / 2 + 0.6 + k * (OW - 1.2) / 2, -1.6, 0.0), 0.5, 0.5, OAK2, (1, 0, 0))
    A.box(g, of, (0, -1.1, 4.2), (OW, 1.3, 6.8), PLASTERS[1])
    A.box(A.glow, of, (0, -1.8, 4.2), (OW - 1.6, 0.12, 4.2), GLOW)
    for x in (-OW / 2 + 0.3, -0.75, 0.75, OW / 2 - 0.3):
        A.box(g, of, (x, -1.85, 4.2), (0.5, 0.3, 6.8), OAK)
    for z in (1.0, 2.0, 6.4, 7.5):
        A.box(g, of, (0, -1.87, z), (OW, 0.32, 0.4), OAK2)
    A.box(A.props, of, (0, -1.85, 3.0), (OW - 1.8, 0.1, 0.12), GOLD)
    for s in (-1, 1):
        A.box(A.props, of, (s * 1.6, -1.86, 4.2), (0.9, 0.08, 4.0), NAVY)
    extrude(A.roof, of, [(-OW / 2 - 0.3, 7.8), (OW / 2 + 0.3, 7.8), (OW / 2 + 0.3, 8.2), (-OW / 2 - 0.3, 8.2)], "y", -1.95, -0.3, TEALD[0])

    # -- the lean-to over the low wing
    slope_roof(wf(x0 - 1.0, (y0 + y1) / 2, 0, -PI / 2), y1 - y0 + 1.8, XU - 0.85 - (x0 - 1.0), MT + 0.3, 3.4, TERRA, 2.4)

    # -- ground floor: copying desks, the lectern, book presses on the walls, the counter, the hearth, a reading chair
    for k, x in enumerate((CU - 4.0, CU + 2.4)):
        desk(x, -4.6, 0.0, PI, 4.6, 2.2)
        chair(x, -2.3, 0.0, 0.0)
    npc(CU - 2.0, -2.3, 0.0)
    lf = wf(CU - 0.8, 1.6, 0.0, 0.0)
    A.box(A.R["Body_Interior"], lf, (0, 0, 2.0), (0.8, 0.8, 4.0), OAK)
    A.box(A.R["Body_Interior"], lf, (0, 0, 0.2), (2.2, 2.2, 0.4), OAK2)
    A.box(A.props, lf, (0, -0.2, 4.4), (2.4, 1.6, 0.3), OAK2, 0.0, Matrix.Rotation(0.4, 3, "X"))
    A.box(A.props, lf, (0, -0.25, 4.62), (2.2, 1.4, 0.12), LINEN, 0.0, Matrix.Rotation(0.4, 3, "X"))
    for e, t, L in ((2, CU, 9.0), (1, 0.0, 9.0)):
        shelf_rack(wall_frame(OUT, e, t), 0, L, 1.6, 5, 1.3, 1.9, ("book", "book", "box"))
    counter(DX, -1.0, 5.0, 2.4, 0.0, 0.0, 3.8)
    for k in range(4):
        A.box(A.props, M, (DX - 1.6 + k * 1.0, -1.1, 3.88), (0.8, 1.1, 0.06), LINEN)
    A.tube(A.props, M, DX + 2.0, -1.0, 3.8, 4.3, 0.25, 0.22, IRON, 8)
    A.box(A.props, M, (DX + 2.0, -1.0, 4.7), (0.08, 0.08, 0.9), LINEN)
    npc(DX, 1.2, 0.0)
    hearth(wall_frame(OUT, 3, 4.2), 0, 0.0, 6.4, 6.8, MT - 0.3, swords=False)
    armchair(ix0 + 4.6, 5.8, 0.0, face_yaw(-1, 0), NAVY)
    rug(ix0 + 4.2, 4.2, 4.0, 6.0, WINE, z=0.0)
    crossed_swords(wall_frame(OUT, 3, 4.2), 0, -2.2, 9.0, 2.8, WINE)
    for x in (CU - 2.0, DX):
        mana_lantern(M, x, -1.0, MT - 0.8, 0.5, hang=True)

    # -- the front: quill sign, sconce, flowers in the window, the rune plaque
    Ff = out_frame(OUT, 0)
    trade_sign(Ff.f, Ff.lx((DX, y0)), -1.1, 10.9, "quill")
    crystal_sconce(Ff.f, Ff.lx((DX - 3.4, y0)), 6.0)
    flower_sills(OUT, OPEN, (0,))
    rune_plaque(wf(CU, y0 - 0.25, 0), 0, Z2 - 0.4, 4.4, 0.7)


# =========================================================================================================================
# #49 FLETCHER'S HOUSE (full): stone ground storey, half-timbered upper storey, a hipped roof with a plastered and
# timbered corner turret under a teal spire, an open loft hatch gablet with a hoist beam, an arrow-bundle sign; inside the
# fletching bench, arrow racks, a target and the stair up the party wall to the bedrooms
# =========================================================================================================================
def fletcher():
    zb = rhouse("R49_Fletcher", 49, 4949)
    assert A.party == {-1}
    OUT = plan(1.45, 1.55, 2.6, 1.55)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, H2 = 12.2, 12.8, 8.8
    EAVE = Z2 + H2
    DX = 1.0
    OPEN = [O(OUT, 0, DX, "door", 5.0, 0.0, 9.7, 1.5), O(OUT, 0, -6.0, "win", 3.6, 3.0, 8.6), O(OUT, 0, 7.4, "win", 3.6, 3.0, 8.6),
            O(OUT, 1, -1.0, "timber", 3.2, 3.4, 8.0), O(OUT, 1, 4.6, "timber", 3.2, 3.4, 8.0),
            O(OUT, 2, -2.0, "timber", 3.2, 3.4, 8.0), O(OUT, 2, 6.0, "timber", 3.2, 3.4, 8.0)]
    rbase(OUT, zb, "flags")
    rstone_walls(OUT, OPEN, -0.36, MT, big=3.4, courses=(1.75, 2.0, 2.25))
    rcornice(OUT, MT)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    party_fill(OUT, MT + 0.5, zb)
    front_door(OUT, DX)
    bays = {0: "bwbwbwb", 1: "bwbwb", 2: "bwbwbwb", 3: "xbxbx"}
    timber_storey(OUT, Z2, H2, bays, SHUT["red"], (0,))
    sx = ix0 + 1.9
    ceiling(OUT, Z2, [(x0, -0.4, sx + 1.9, y1)])
    rail_run((sx + 1.9, -0.4), (sx + 1.9, 4.0), Z2)
    stair(sx, iy0 + 0.3, 0.0, Z2, 3.8, "+y", 13, 1.05, -1)

    # -- roof: hipped, the timber corner turret with its spire, the loft hatch gablet and hoist, chimney
    rtop = rhip((x0 + x1) / 2 + 0.1, (y0 + y1) / 2, EAVE + 0.3, x1 - x0 + 2.5, y1 - y0 + 2.7, 8.0)
    TX, TY = x1 - 1.9, y0 + 0.85
    turret(TX, TY, 2.2, Z2 + 0.6, EAVE + 2.5, 5.5, slits=(-0.79, -1.57, 0.0), corbel=2.8, wall=[PLASTERS[0], PLASTERS[1]], ring_col=OAK)
    for k in range(8):
        t = 2 * PI * (k + 0.5) / 8
        A.box(A.R["Body_Frame"], M, (TX + math.cos(t) * 2.05, TY + math.sin(t) * 2.05, (Z2 + 0.6 + EAVE + 2.5) / 2), (0.45, 0.45, EAVE + 1.9 - Z2),
              OAK, 0.0, Matrix.Rotation(t, 3, "Z"))
    for z in (Z2 + 1.0, EAVE + 2.2):
        A.tube(A.R["Body_Frame"], M, TX, TY, z - 0.3, z + 0.3, 2.35, 2.35, OAK2, 16)
    HX = -3.0
    hf = wf(HX, y0 + 0.2, EAVE + 0.4)
    A.box(A.R["Body_Frame"], hf, (0, 2.4, 2.6), (6.0, 5.2, 5.2), PLASTERS[1])
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], hf, (s * 2.75, -0.45, 2.6), (0.6, 0.5, 5.3), OAK)
    A.box(A.R["Body_Frame"], hf, (0, -0.45, 5.0), (6.0, 0.5, 0.5), OAK)
    A.box(A.R["Body_Frame"], hf, (0, -0.15, 2.4), (3.4, 0.3, 4.2), TIMBER_DARK)
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], hf, (s * 2.45, -1.4, 2.4), (0.3, 1.8, 4.0), OAK2, 0.0, Matrix.Rotation(s * 0.15, 3, "Z"))
    A.gable(hf @ frame(0, 2.0, 0, PI / 2), 0, 0, 5.2, 5.8, 6.6, 3.0, TERRA, 0.9, 0.9, PLASTERS[1], 1.9, False)
    A.beam(hf, (0, 1.0, 6.2), (0, -2.3, 6.2), 0.8, 0.8, OAK, (1, 0, 0))
    A.tube(A.props, hf @ frame(0, -1.9, 5.6) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -0.3, 0.3, 0.55, 0.55, IRON, 10)
    A.box(A.props, hf, (0, -1.9, 3.0), (0.1, 0.1, 5.0), ROPE)
    for k in range(5):
        A.box(A.props, hf, (-0.4 + k * 0.2, -1.9, 0.4 - 0.05 * k), (0.12, 0.12, 2.4), LIGHTWOOD, 0.0, Matrix.Rotation(0.1 * (k - 2), 3, "Y"))
    A.box(A.props, hf, (0, -1.9, 0.5), (1.2, 0.5, 0.3), LEATHER[1])
    rect_stack(x0 + 0.9, y1 - 4.2, x0 + 3.9, y1 - 1.2, EAVE - 1.0, rtop + 0.4)
    sword_vane((x0 + x1) / 2 + 3.0, (y0 + y1) / 2, rtop + 0.3, -0.7)

    # -- ground floor: fletching bench, arrow racks, a straw target, the hearth, a table, the stair
    workbench(4.0, iy0 + 1.4, 6.6, 2.4, 0.0, PI, tools=False, g=A.piece("Counter"))
    for k in range(9):
        A.box(A.props, M, (1.4 + k * 0.6, iy0 + 1.4, 3.9), (0.1, 2.0, 0.1), LIGHTWOOD)
    stool(2.4, iy0 + 3.6, 0.0)
    stool(5.6, iy0 + 3.6, 0.0)
    npc(4.0, iy0 + 4.4, 0.0)
    rk = wall_frame(OUT, 1, 1.8)
    for z in (2.0, 4.0, 6.0):
        A.box(A.R["Body_Interior"], rk, (0, -0.5, z), (6.0, 1.0, 0.3), OAK2)
        for j in range(12):
            A.box(A.props, rk, (-2.6 + j * 0.47, -0.5, z + 0.4), (0.1, 0.9, 0.5 + 0.1 * (j % 3)), LIGHTWOOD)
    for j in range(5):
        A.beam(rk, (-2.2 + j * 1.1, -0.4, 6.6), (-2.2 + j * 1.1, -0.4, 10.6), 0.2, 0.2, OAK2, (0, -1, 0), A.props)
    tf = wf(ix1 - 1.0, iy1 - 3.6, 0.0, -PI / 2)
    A.tube(A.props, tf @ frame(0, -0.4, 4.6) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.5, 0.5, 2.0, 2.0, ROPE, 16)
    for k, (r, c) in enumerate(((1.4, WINE), (0.85, LINEN), (0.35, GOLD))):
        A.tube(A.props, tf @ frame(0, -0.95 - 0.04 * k, 4.6) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.05, 0.05, r, r, c, 14)
    A.box(A.props, tf, (0, 0.2, 2.0), (0.4, 0.4, 4.0), OAK)
    hearth(wall_frame(OUT, 2, -2.0), 0, 0.0, 6.8, 7.0, MT - 0.3)
    for x in (-4.4, 0.4):
        armchair(x, iy1 - 4.8, 0.0, face_yaw(0, 1), WINE if x < 0 else hexc(CITY_TEAL[2]))
    rug(-2.0, iy1 - 4.2, 7.0, 4.0, NAVY, z=0.0)
    npc(-2.0, iy1 - 7.0, 0.0)
    dining(4.6, 0.6, 4.4, 2.8, 0.0, 2, 0.0, LINEN)
    mana_lantern(M, 1.0, -1.0, MT - 0.8, 0.55, hang=True)

    # -- upper floor (inside the plaster): two beds, a chest, a wardrobe, a desk, quivers, crossed swords
    uy0, uy1, ux1 = y0 + 1.15, y1 - 1.15, x1 - 1.15
    bed(-2.4, uy1 - 4.6, Z2, 0.0, cover=NAVY)
    bed(3.6, uy1 - 4.6, Z2, 0.0, cover=WINE)
    chest(-2.4, uy1 - 10.0, Z2, PI)
    wardrobe(ux1 - 1.25, 2.0, Z2, -PI / 2)
    desk(4.0, uy0 + 1.3, Z2, PI, 4.6, 2.2)
    chair(4.0, uy0 + 3.5, Z2, 0.0)
    for k in range(3):
        A.tube(A.props, M, -5.0 + k * 0.9, uy0 + 0.8, Z2, Z2 + 2.6, 0.35, 0.4, LEATHER[k], 8)
        for j in range(3):
            A.box(A.props, M, (-5.0 + k * 0.9 + 0.1 * (j - 1), uy0 + 0.8, Z2 + 3.0), (0.08, 0.08, 1.2), LIGHTWOOD)
    npc(1.0, -1.0, Z2)
    crossed_swords(wf(0.6, uy1, Z2, 0.0), 0, -0.2, 6.6, 3.2, NAVY)
    ceiling(OUT, EAVE + 0.35)
    for x in (-3.0, 3.0):
        mana_lantern(M, x, 0.0, EAVE - 1.1, 0.5, hang=True)

    # -- the front: arrow sign, lantern, rune plaque, a glowing planter
    Ff = out_frame(OUT, 0)
    trade_sign(Ff.f, Ff.lx((-6.0, y0)), -1.1, 10.9, "arrows")
    bracket_lantern(Ff.f, Ff.lx((DX + 3.6, y0)), 6.0)
    rune_plaque(wf(DX, y0 - 0.25, 0), 0, Z2 - 0.4, 4.4, 0.7)
    planter_glow(DX - 4.0, y0 - 1.9, A.lane + 0.2, 2.0, 0.9)


# =========================================================================================================================
# #50 TINKER'S HOUSE: a stone house of one and a half storeys under a steep roof between crow-stepped gables front and
# back, a timber jetty beam across the front hung with pots, pans and ladles; inside the tinker's bench and little anvil,
# a grindstone, shelves of mended pots and the hearth
# =========================================================================================================================
def tinker():
    zb = rhouse("R50_Tinker", 50, 5050)
    assert A.party == {1}
    OUT = plan(1.1, 1.1, 1.3, 1.0)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, EAVE = 12.0, 12.6, 15.6
    DX = -3.0
    OPEN = [O(OUT, 0, DX, "tdoor", 4.8, 0.0, 8.4), O(OUT, 0, 4.4, "timber", 4.4, 2.8, 7.6), O(OUT, 3, -2.0, "timber", 3.0, 3.4, 8.0),
            O(OUT, 3, 4.2, "timber", 3.0, 3.4, 8.0)]
    base(OUT, zb, 0.0, 0.95, 0.75, "flags")
    rstone_walls(OUT, OPEN, -0.36, EAVE, thick=0.95, big=2.6, qp=0.85, courses=(1.25, 1.5, 1.75))
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    party_fill(OUT, MT + 0.5, zb)
    door_open(DX, y0 + 0.85, 4.6, 8.2, 0.0)
    ceiling(OUT, Z2)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, 0.6, 0.85, EAVE - 0.4, EAVE, LIMED)

    # -- the steep roof between two crow-stepped gables (ridge along y)
    mR = M @ frame(0, 0, 0, PI / 2)
    span = x1 - x0 + 0.7
    rise = 7.6
    A.roofing(M, (x0 + x1) / 2, (y0 + y1) / 2, EAVE, span, y1 - y0 - 0.4, rise, TERRA, "y", 0.3, -0.6, None)
    for yf, s in ((y0 - 0.45, -1), (y1 - 0.3, 1)):
        crow_gable(yf, s, -(x0 + x1) / 2, EAVE, x1 - x0 + 0.1, rise, 0.3, 5, None, mR)
    rect_stack(-4.5, y1 - 3.2, -1.5, y1 - 0.55, EAVE - 1.0, EAVE + rise - 3.4)
    # lit gable windows with curtains (the upper floor is closed)
    for yf, sgn in ((y0 - 0.72, -1), (y1 - 0.03, 1)):
        gf = wf((x0 + x1) / 2, yf, 0, 0.0 if sgn < 0 else PI)
        for k, x in enumerate((-3.4, 3.4, 0.0)):
            z0 = EAVE + (0.6 if k < 2 else 3.6)
            h = 2.6 if k < 2 else 2.0
            A.box(A.glow, gf, (x, -0.05, z0 + h / 2), (2.0, 0.12, h), GLOW)
            for q in (-1, 1):
                A.box(A.R["Body_Frame"], gf, (x + q * 1.15, -0.2, z0 + h / 2), (0.3, 0.3, h + 0.4), OAK)
                A.box(A.props, gf, (x + q * 0.65, -0.14, z0 + h / 2), (0.6, 0.06, h - 0.2), CURT[(k + 1) % len(CURT)])
            A.box(A.R["Body_Frame"], gf, (x, -0.22, z0 - 0.15), (2.6, 0.35, 0.3), OAK2)
            A.box(A.R["Body_Frame"], gf, (x, -0.22, z0 + h + 0.15), (2.6, 0.35, 0.3), OAK2)

    # -- the jetty beam across the front on brackets, hung with pots, pans and ladles
    Ff = out_frame(OUT, 0)
    jb = Ff.f
    A.box(A.R["Body_Frame"], jb, (0, -0.95, MT - 1.2), (x1 - x0 + 1.0, 0.5, 0.6), OAK)
    for x in (-(x1 - x0) / 2 + 0.6, -0.5, (x1 - x0) / 2 - 0.6):
        A.beam(jb, (x, -0.8, MT - 3.2), (x, -0.95, MT - 1.4), 0.5, 0.4, OAK2, (1, 0, 0))
    for k in range(13):
        x = -(x1 - x0) / 2 + 1.6 + k * (x1 - x0 - 3.2) / 12
        if abs(x - Ff.lx((DX, y0))) < 3.0:
            continue
        A.box(A.props, jb, (x, -0.95, MT - 1.9), (0.1, 0.1, 0.9), IRON)
        kind = k % 3
        if kind == 0:
            A.tube(A.props, jb @ frame(x, -0.95, MT - 2.9) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.06, 0.06, 0.6, 0.6, IRON, 10)
        elif kind == 1:
            A.tube(A.props, jb, x, -0.95, MT - 3.3, MT - 2.3, 0.3, 0.26, CLAY[3], 8)
        else:
            A.tube(A.props, jb @ frame(x, -0.95, MT - 2.6) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.05, 0.05, 0.3, 0.3, GOLD, 8)
            A.box(A.props, jb, (x, -0.95, MT - 2.0), (0.1, 0.1, 0.9), GOLD)

    # -- ground floor: the tinker's bench and little anvil, a grindstone, shelves of mended pots, the hearth, a table
    workbench(4.4, iy0 + 1.4, 6.4, 2.4, 0.0, PI, g=A.piece("Counter"))
    stool(4.4, iy0 + 3.6, 0.0)
    npc(2.0, iy0 + 3.8, 0.0)
    af = wf(5.0, -1.2, 0.0)
    A.tube(A.R["Body_Interior"], af, 0, 0, 0.0, 2.0, 0.9, 0.8, OAK2, 10)
    anvil(af @ frame(0, 0, 2.0), A.props)
    grindstone(ix1 - 2.4, 1.6, 0.0, -PI / 2, A.props)
    shelf_rack(wall_frame(OUT, 2, 4.6), 0, 5.6, 1.6, 4, 1.3, 1.9, ("jar", "plate", "jar"))
    hearth(wall_frame(OUT, 2, -3.0), 0, 0.0, 6.4, 6.8, MT - 0.3)
    A.tube(A.props, M, -3.0, iy1 - 2.2, 0.6, 2.4, 1.0, 1.2, IRON, 12)
    armchair(0.2, 2.6, 0.0, face_yaw(-0.6, 1), NAVY)
    dining(-5.0, -1.4, 4.4, 2.6, 0.0, 2, 0.0, NAVY)
    npc(-2.2, -1.4, 0.0)
    crossed_swords(wall_frame(OUT, 1, 4.6), 0, -0.2, 7.2, 2.8, WINE)
    mana_lantern(M, 0.0, 0.0, MT - 0.8, 0.5, hang=True)

    # -- the front: the pans sign, a sconce, the rune plaque over the door
    rune_plaque(wf(DX, y0 + 0.8, 0), 0, 9.6, 3.6, 0.7)


# =========================================================================================================================
# #97 PRINTER'S HOUSE (full, Castle Mews): fine coursed ashlar on both storeys, traceried windows, a hipped roof with a
# round corbelled corner turret under a teal cone and a navy banner, broadsheets pinned by the door; inside the printing
# press, type cases, drying lines of fresh sheets, the counter, and upstairs the printer's rooms
# =========================================================================================================================
def printer():
    zb = rhouse("R97_Printer", 97, 9797)
    OUT = plan(1.8, 1.8, 2.6, 1.6)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, EAVE = 13.0, 13.6, 23.0
    DX = -1.5
    ASH = [LIME[0], LIME[2], TRIM[1]]
    OPEN = [O(OUT, 0, DX, "door", 5.4, 0.0, 10.4, 1.6), O(OUT, 0, -8.4, "arch", 4.0, 2.8, 9.6), O(OUT, 0, 5.4, "arch", 4.0, 2.8, 9.6),
            O(OUT, 3, 1.5, "win", 3.4, 3.2, 9.0), O(OUT, 1, 3.0, "win", 3.4, 3.2, 9.0),
            O(OUT, 2, -6.0, "timber", 3.2, 3.6, 8.4), O(OUT, 2, 4.0, "timber", 3.2, 3.6, 8.4)]
    OPEN2 = [O(OUT, 0, -8.4, "arch", 4.0, Z2 + 2.2, Z2 + 8.0), O(OUT, 0, DX, "arch", 4.0, Z2 + 2.2, Z2 + 8.0), O(OUT, 0, 5.0, "win", 3.0, Z2 + 2.4, Z2 + 7.4),
             O(OUT, 3, 1.5, "win", 3.4, Z2 + 2.4, Z2 + 7.6), O(OUT, 1, 3.0, "win", 3.4, Z2 + 2.4, Z2 + 7.6),
             O(OUT, 2, -6.0, "timber", 3.2, Z2 + 2.6, Z2 + 7.0), O(OUT, 2, 4.0, "timber", 3.2, Z2 + 2.6, Z2 + 7.0)]
    rbase(OUT, zb, "flags")
    rstone_walls(OUT, OPEN, -0.36, MT, big=4.4, courses=(2.0, 2.25), colours=ASH, key=NAVY)
    rcornice(OUT, MT, 0.6)
    rstone_walls(OUT, OPEN2, MT + 0.6, EAVE, big=4.4, courses=(2.0, 2.25), colours=ASH, key=NAVY)
    rcornice(OUT, EAVE, 0.6)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    rlining(OUT, OPEN2, Z2, EAVE - 0.3, wains=False)
    front_door(OUT, DX, 5.4, 8.6)
    sx = ix0 + 1.9
    ceiling(OUT, Z2, [(x0, -0.6, sx + 1.9, y1)])
    rail_run((sx + 1.9, -0.6), (sx + 1.9, 4.2), Z2)
    stair(sx, iy0 + 0.3, 0.0, Z2, 3.8, "+y", 13, 1.05, -1)

    # -- roof: hipped, the round corner turret, a navy banner, chimneys, gilded vane
    rtop = rhip((x0 + x1) / 2, (y0 + y1) / 2, EAVE + 0.6, x1 - x0 + 2.9, y1 - y0 + 2.8, 8.0)
    TX, TY = x1 - 2.4, y0 + 1.3
    turret(TX, TY, 2.5, MT + 0.6, EAVE + 3.0, 6.0, slits=(-0.79, -1.57, 0.0), corbel=3.0, wall=ASH, ring_col=GOLD)
    A.tube(A.R["Stone_Walls"], M, TX, TY, MT + 6.0, MT + 6.5, 2.85, 2.85, TRIM[0], 16)
    banner("Navy", wf(TX - 1.0, TY - 2.85, 0, 0.0), 0, -0.35, EAVE + 1.6, 1.8, 4.2, NAVY)
    rect_stack(x0 + 1.0, y1 - 4.0, x0 + 4.0, y1 - 1.2, EAVE - 1.0, rtop - 0.4)
    rect_stack(x1 - 4.0, y1 - 4.0, x1 - 1.0, y1 - 1.2, EAVE - 1.0, rtop - 0.4)
    sword_vane((x0 + x1) / 2 - 2.0, (y0 + y1) / 2, rtop + 0.3, 0.3)

    # -- ground floor: the press, type cases, drying lines with sheets, the counter, a sitting corner by the fire
    pf = wf(3.4, 1.2, 0.0)
    g = A.piece("Counter")
    for s in (-1, 1):
        A.box(g, pf, (s * 1.8, 0, 4.0), (0.7, 0.9, 8.0), OAK)
    A.box(g, pf, (0, 0, 7.8), (4.4, 1.2, 0.8), OAK2)
    A.box(g, pf, (0, 0, 3.0), (4.6, 3.6, 0.5), OAK2)
    A.box(g, pf, (0, 0, 4.8), (3.0, 1.4, 0.4), LIGHTWOOD)
    A.box(A.props, pf, (0, 0, 6.0), (0.4, 0.4, 2.0), IRON)
    A.box(A.props, pf, (1.3, 0, 6.4), (2.8, 0.25, 0.25), IRON)
    A.box(A.props, pf, (0, -1.2, 3.3), (2.6, 1.0, 0.08), LINEN)
    npc(3.4, -1.6, 0.0)
    for k in range(2):
        cf = wf(-6.0 + k * 4.2, iy0 + 1.3, 0.0, PI)
        g2 = A.piece("Counter")
        A.box(g2, cf, (0, 0, 2.0), (3.6, 2.2, 4.0), OAK2)
        for r in range(3):
            for c in range(4):
                A.box(A.props, cf, (-1.35 + c * 0.9, -1.12, 1.0 + r * 1.2), (0.75, 0.06, 0.9), LIGHTWOOD if (r + c) % 2 else OAK)
        A.box(A.props, cf, (0, -0.4, 4.25), (3.2, 1.2, 0.5), OAK, 0.0, Matrix.Rotation(-0.25, 3, "X"))
    for y in (-2.8, 1.0, 4.6):
        A.box(A.props, M, (0.0, y, 10.2), (18.0, 0.08, 0.08), ROPE)
        for k in range(10):
            A.box(A.props, M, (-8.0 + k * 1.75, y, 9.3), (1.2, 0.05, 1.7), LINEN if k % 3 else SAND)
    counter(ix1 - 2.6, -3.0, 5.0, 2.2, 0.0, face_yaw(-1, 0), 3.8)
    for k in range(4):
        A.box(A.props, M, (ix1 - 2.6, -4.6 + k * 1.1, 3.9), (1.3, 0.9, 0.2 + 0.1 * k), LINEN)
    npc(ix1 - 4.8, -3.0, 0.0)
    hearth(wall_frame(OUT, 2, 4.0), 0, 0.0, 7.2, 7.2, MT - 0.3)
    for x in (1.6, 6.4):
        armchair(x, iy1 - 4.8, 0.0, face_yaw(0, 1), NAVY if x < 3 else WINE)
    rug(4.0, iy1 - 4.2, 7.0, 4.0, WINE, z=0.0)
    chandelier(0.0, 0.6, 9.4, MT - 0.8, 2.2, 8)

    # -- upper floor: the printer's bedroom, a writing desk, a bookcase, a sitting table, the swords of the house guard
    bed(-1.6, iy1 - 4.4, Z2, 0.0, cover=NAVY)
    chest(-1.6, iy1 - 10.0, Z2, PI)
    wardrobe(3.4, iy1 - 1.25, Z2, 0.0)
    desk(ix1 - 1.4, 1.0, Z2, PI / 2, 4.6, 2.2)
    chair(ix1 - 3.7, 1.0, Z2, -PI / 2)
    shelf_rack(wall_frame(OUT, 0, 2.0, Z2), 0, 5.0, 1.6, 4, 1.2, 1.9, ("book", "book", "box"))
    dining(3.4, -1.2, 3.6, 2.6, Z2, 1, 0.0, NAVY)
    npc(5.8, -3.4, Z2)
    crossed_swords(wf(-1.6, iy1, Z2, 0.0), 0, -0.2, 6.6, 3.4, NAVY)
    ceiling(OUT, EAVE + 0.7)
    for x in (-3.0, 4.0):
        mana_lantern(M, x, 0.0, EAVE - 0.75, 0.55, hang=True)

    # -- the front: broadsheets pinned on a board, the press sign, lanterns, glowing planters, the rune plaque
    Ff = out_frame(OUT, 0)
    broadsheets(Ff.f, Ff.lx((1.6, y0)), Ff.lx((3.2, y0)), 3.0, 7.8)
    rune_plaque(wf(DX, y0 + 0.6, 0), 0, MT + 1.8, 4.8, 0.9)
    trade_sign(Ff.f, Ff.lx((-8.4, y0)), -1.1, 11.6, "press")
    crystal_sconce(Ff.f, Ff.lx((DX - 4.2, y0)), 6.4)
    for x in (-11.0, 10.6):
        planter_glow(x, y0 - 1.9, A.lane + 0.2, 2.2, 0.9)


# =========================================================================================================================
# #98 DYE-VAT HOUSE (Castle Mews): coursed stone on both storeys with crow-stepped gables, and on the free side a low wing
# under a lean-to roof, open to the mews through arches, holding the coloured dye vats; inside the vats, a wringer,
# drying lines hung with cloth, the counter and the hearth
# =========================================================================================================================
def dyevat():
    zb = rhouse("R98_Dyevat", 98, 9898)
    OUT = plan(1.2, 1.35, 2.6, 1.6)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, EAVE = 12.2, 12.8, 21.4
    XU = x0 + 5.6
    DX = 3.0
    OPEN = [O(OUT, 0, DX, "door", 5.0, 0.0, 9.7, 1.5), O(OUT, 0, x0 + 2.8, "open", 3.4, 0.0, 8.6, 1.2), O(OUT, 0, 8.4, "timber", 2.8, 3.2, 8.0),
            O(OUT, 3, -2.6, "timber", 3.0, 3.4, 8.0), O(OUT, 3, 3.4, "timber", 3.0, 3.4, 8.0),
            O(OUT, 1, -2.0, "timber", 3.0, 3.4, 8.0), O(OUT, 2, -4.0, "timber", 3.0, 3.4, 8.0), O(OUT, 2, 4.4, "timber", 3.0, 3.4, 8.0)]
    OUT2 = rect(XU, y0, x1, y1)
    OPEN2 = [O(OUT2, 0, XU + 4.0, "win", 3.2, Z2 + 2.2, Z2 + 7.2), O(OUT2, 0, x1 - 4.4, "win", 3.0, Z2 + 2.2, Z2 + 7.2),
             O(OUT2, 2, XU + 5.0, "timber", 3.0, Z2 + 2.6, Z2 + 6.8), O(OUT2, 1, 0.0, "timber", 3.0, Z2 + 2.6, Z2 + 6.8)]
    rbase(OUT, zb, "flags")
    rstone_walls(OUT, OPEN, -0.36, MT, big=3.2, colours=LIME + LIMED[:1])
    rcornice(OUT, MT)
    rstone_walls(OUT2, OPEN2, MT + 0.5, EAVE, big=3.2, colours=LIME + LIMED[:1])
    rcornice(OUT2, EAVE, 0.4)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    curtains_stone(OUT2, OPEN2)
    front_door(OUT, DX)
    ceiling(OUT, Z2)

    # -- roof over the upper block between crow-stepped gables, the lean-to over the wing, a chimney
    cy = (y0 + y1) / 2
    d = y1 - y0 + 1.6
    rise = 6.8
    A.roofing(M, (XU + x1) / 2, cy, EAVE + 0.4, x1 - XU - 0.6, d, rise, TERRA, "x", 0.7, -0.5, None)
    for xf, s in ((XU - 0.3, -1), (x1 + 0.15, 1)):
        crow_gable(xf, s, cy, EAVE + 0.4, d, rise, 0.7, 5, LIME + LIMED[:1])
    slope_roof(wf(x0 - 1.0, cy, 0, -PI / 2), y1 - y0 + 2.0, XU - 0.9 - (x0 - 1.0), MT + 0.4, 3.6, TERRA, 2.4)
    rect_stack(x1 - 6.0, y1 - 3.4, x1 - 3.0, y1 - 0.6, EAVE - 1.0, EAVE + rise - 0.6)

    # -- the vats in the wing, seen through the arch, a wringer, the drying lines
    for x, y, c in ((ix0 + 2.2, -4.2, DYES[0]), (ix0 + 2.2, 0.4, DYES[1]), (ix0 + 2.2, 5.0, DYES[2]), (ix0 + 6.6, 6.0, DYES[3])):
        vat(x, y, 0.0, 1.8, 2.8, c, A.piece("Counter"))
    npc(ix0 + 5.6, -1.6, 0.0)
    for k in range(3):
        A.box(A.props, M, (ix0 + 2.2, -4.2 + k * 4.6, 3.4), (0.15, 0.15, 3.0), OAK2, 0.0, Matrix.Rotation(0.4, 3, "X"))
    wf2 = wf(ix0 + 7.0, 1.6, 0.0)
    for s in (-1, 1):
        A.box(A.R["Body_Interior"], wf2, (s * 1.4, 0, 2.2), (0.5, 0.8, 4.4), OAK)
    for z in (2.6, 3.3):
        A.tube(A.props, wf2 @ frame(0, 0, z) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -1.2, 1.2, 0.3, 0.3, LIGHTWOOD, 8)
    A.box(A.props, wf2, (1.9, 0, 3.0), (0.8, 0.2, 0.2), IRON)
    for y in (-3.0, 2.0):
        A.box(A.props, M, (2.6, y, 9.8), (12.0, 0.2, 0.2), LIGHTWOOD)
        for k in range(7):
            A.box(A.props, M, (-2.4 + k * 1.6, y, 8.4), (1.3, 0.06, 2.6), DYES[(k + int(y)) % len(DYES)])

    # -- the counter, the hearth with its dye pot, a table and chairs
    counter(ix1 - 2.4, -3.4, 4.6, 2.4, 0.0, face_yaw(-1, 0), 3.8)
    for k in range(5):
        A.box(A.props, M, (ix1 - 2.5, -5.0 + k * 0.8, 3.9 + 0.15 * (k % 2)), (1.4, 0.6, 0.3), DYES[k % len(DYES)])
    npc(ix1 - 4.6, -3.4, 0.0)
    hearth(wall_frame(OUT, 2, 4.4), 0, 0.0, 6.6, 6.8, MT - 0.3)
    A.tube(A.props, M, 4.4, iy1 - 2.4, 0.9, 2.6, 1.0, 1.2, IRON, 12)
    A.tube(A.props, M, 4.4, iy1 - 2.4, 2.5, 2.62, 1.15, 1.15, DYES[2], 12)
    dining(2.8, 1.8, 4.4, 2.6, 0.0, 2, 0.0, LINEN)
    crossed_swords(wall_frame(OUT, 1, 3.6), 0, -0.2, 6.6, 3.0, WINE)
    mana_lantern(M, 2.0, -1.0, MT - 0.8, 0.55, hang=True)

    # -- the front: the vat sign, a sconce, flowers, the rune plaque
    Ff = out_frame(OUT, 0)
    trade_sign(Ff.f, Ff.lx((8.4, y0)), -1.1, 10.6, "vat")
    crystal_sconce(Ff.f, Ff.lx((DX + 3.4, y0)), 6.0)
    rune_plaque(wf(DX, y0 + 0.6, 0), 0, MT + 1.6, 4.2, 0.8)
    flower_sills(OUT2, OPEN2, (0,))


# =========================================================================================================================
# #99 SMOKEHOUSE COTTAGE (Castle Mews): a low broad stone cottage under a very steep side-gabled roof, two shed dormers and
# a smoke louvre on the ridge; inside a great smoking hearth under a hood, hams and sausages on rails, salting tables,
# barrels of brine
# =========================================================================================================================
def smokehouse():
    zb = rhouse("R99_Smokehouse", 99, 9999)
    OUT = plan(1.3, 1.3, 2.6, 1.75)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, EAVE = 12.0, 12.6, 15.4
    DX = -2.0
    OPEN = [O(OUT, 0, DX, "door", 5.0, 0.0, 9.6, 1.5), O(OUT, 0, -8.2, "win", 3.4, 3.0, 8.6), O(OUT, 0, 5.2, "win", 3.6, 3.0, 8.6),
            O(OUT, 3, 1.0, "timber", 3.0, 3.4, 8.0), O(OUT, 1, -4.6, "timber", 3.0, 3.4, 8.0), O(OUT, 2, -4.0, "timber", 3.0, 3.4, 8.0),
            O(OUT, 2, 6.0, "timber", 3.0, 3.4, 8.0)]
    rbase(OUT, zb, "flags")
    rstone_walls(OUT, OPEN, -0.36, EAVE, big=3.6, courses=(1.75, 2.0, 2.25), colours=LIME + LIMED)
    rcornice(OUT, EAVE, 0.4)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    front_door(OUT, DX)
    ceiling(OUT, Z2)

    # -- the steep roof, two shed dormers, the smoke louvre, the great chimney
    cy = (y0 + y1) / 2
    d = y1 - y0 + 1.7
    rise = 12.0
    A.roofing(M, 0.0, cy, EAVE + 0.4, x1 - x0 + 1.5, d, rise, TERRA, "x", 0.8, 0.0, LIME[2])
    rtop = EAVE + 0.4 - 0.5 + rise
    for x in (-6.4, 5.4):
        shed_dormer(x, y0 + 1.2, EAVE + 0.8, 5.6, 5.0, 1.0)
    louvre(-1.0, cy, rtop - 1.2, 5.0, 3.4, 2.6)
    rect_stack(x1 - 4.4, -1.6, x1 - 1.0, 1.8, EAVE - 1.0, rtop - 0.6)

    # -- inside: the smoking hearth under a hood, rails of hams and sausages, salting tables, brine barrels, a bench
    hf = wall_frame(OUT, 1, 0.0)
    hearth(hf, 0, 0.0, 8.0, 7.6, MT - 0.3, swords=False)
    A.use("Stone_Chimney")
    A.box(A.stonework, hf, (0, -3.0, 9.2), (10.0, 2.6, 0.8), TRIM[0], 0.08)
    A.use("Stone_Walls")
    for y in (-3.0, 0.4, 3.8):
        A.box(A.props, M, (-1.0, y, 9.6), (16.0, 0.25, 0.25), OAK)
        for k in range(8):
            x = -8.0 + k * 2.0
            if k % 2:
                A.props.blob(W(x, y, 8.2), 0.75, CLAY[3], 1.3)
                A.box(A.props, M, (x, y, 9.0), (0.1, 0.1, 1.0), ROPE)
            else:
                for j in range(3):
                    A.tube(A.props, M, x - 0.4 + j * 0.4, y, 7.4 - 0.2 * j, 9.4, 0.18, 0.18, TERRA[3], 6)
    for x in (-6.0, 1.0):
        g, f = table(x, iy0 + 2.4, 0.0, 5.0, 2.6, 0.0, 3.2, None)
        A.box(A.props, f, (0, 0, 3.3), (2.0, 1.2, 0.3), CLAY[3])
        A.box(A.props, f, (1.6, 0.3, 3.3), (0.9, 0.9, 0.5), LINEN)
    npc(-3.0, iy0 + 4.8, 0.0)
    for y in (iy1 - 1.6, iy1 - 4.4):
        barrel(ix0 + 1.5, y, 0.0, 1.2, 3.0)
    barrel(ix0 + 4.2, iy1 - 1.6, 0.0, 1.2, 3.0)
    bench_seat(-1.0, iy1 - 1.6, 6.0, 0.0, PI, back=True)
    dining(-3.0, 1.2, 4.4, 2.6, 0.0, 2, 0.0, WINE)
    npc(3.4, 2.4, 0.0)
    crossed_swords(wall_frame(OUT, 3, -4.0), 0, -0.2, 6.6, 3.0, NAVY)
    mana_lantern(M, -3.0, -2.0, MT - 0.8, 0.55, hang=True)

    # -- the front: the ham sign, lanterns, flowers, the rune plaque
    Ff = out_frame(OUT, 0)
    trade_sign(Ff.f, Ff.lx((5.2, y0)), -1.1, 11.2, "ham")
    for x in (DX - 3.6, DX + 3.6):
        bracket_lantern(Ff.f, Ff.lx((x, y0)), 6.0)
    flower_sills(OUT, OPEN, (0,))
    rune_plaque(wf(DX, y0 + 0.6, 0), 0, 12.6, 4.2, 0.8)
