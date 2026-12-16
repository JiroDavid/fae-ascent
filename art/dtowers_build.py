"""The eight slim towers for dtowers.py. Each builds in its own frame (origin on the base top at the tower centre, door
towards local -Y). One shared kit (dtowers_lib.py); every tower gets its own top, balcony, window pattern and motifs."""


# -- the two enterable stair towers share this core ----------------------------------------------------------------------------
def stair_core(R, Zr, eave, windows=(100, -100, 180), door_hw=2.5, door_spring=6.0, slit_kw=None, slit_every=2):
    """Hollow shaft with an open ground door, a spiral stair (landings every eight steps) up to a top room at Zr with a
    balcony door, a stone newel, a ceiling, openings cut through. Returns the info the tower's dressing needs."""
    r_in, r_new = R - 1.4, 1.8
    ops = []
    door_arch(DOOR, R, door_hw, door_spring, 0.0, inner_y=1.8)
    ops.append(((DOOR, door_hw + 1.9, -0.5, door_spring + door_hw + 1.6), (DOOR, door_hw, -0.6, door_spring, True)))
    sweep(G("Stone_Base"), rect_rz(r_in - 0.15, R + 0.9, -0.9, 0.05), DOOR - (door_hw + 0.2) / r_in, DOOR + (door_hw + 0.2) / r_in, TRIM[1], math.radians(6))
    door_open(0.0, -(r_in - 0.05), 2 * door_hw - 0.4, door_spring + 1.6, 0.0)
    steps, rise = spiral(Zr, r_new, r_in)
    lo, hi = headroom_holes(steps, Zr)
    span = 2 * PI - (hi - lo)
    bd = hi + span / 2
    bhw, bsp = 2.3, Zr + 5.8
    door_arch(bd, R, bhw, bsp, Zr, inner_y=1.8)
    ops.append(((bd, bhw + 1.9, Zr - 0.5, bsp + bhw + 1.6), (bd, bhw, Zr - 0.02, bsp, True)))
    sweep(G("Body_Interior"), rect_rz(r_in - 0.1, R + 0.25, Zr - 0.8, Zr + 0.06), bd - (bhw + 0.2) / r_in, bd + (bhw + 0.2) / r_in, TRIM[0], math.radians(6))
    for d in windows:
        a = bd + math.radians(d)
        ops.append(arch_window(a, R, Zr + 2.6, 2.6, 5.4, None, hollow=True))
    # slits climbing with the stair
    kw = slit_kw or {}
    for k, (a0, a1, top, bot) in enumerate(steps):
        if k % slit_every != 1 or a1 - a0 > 1.0 or top + 7.5 > Zr:
            continue
        a = (a0 + a1) / 2
        if abs(near(a, DOOR) - DOOR) * R < 6.5 and top < 11.0:
            continue
        ops.append(slit(a, R, top + 2.4, 1.1, 3.6, hollow=True, **kw))
    # floors, newel, ceiling, the rail round the stairwell
    gi = G("Body_Interior")
    ring(G("Stone_Base"), 0.0, r_in + 0.2, -1.6, -0.36, CORE_C)
    ring(G("Stone_Base"), 0.0, 2.54, -0.38, -0.01, TRIM[0])
    for j in (1, 2):
        r0, r1 = (0.0, 2.6, 5.1)[j], (2.6, 5.1, r_in + 0.15)[j]
        cnt = (4, 9, 14)[j]
        for k in range(cnt):
            a0 = 2 * PI * (k + 0.5 * (j % 2)) / cnt
            sweep(G("Stone_Base"), rect_rz(r0 + (0.06 if r0 else 0.0), r1 - 0.06, -0.38, -0.004 * (k % 3)), a0 + 0.07 / max(r1, 1), a0 + 2 * PI / cnt - 0.07 / max(r1, 1),
                  rng.choice(LIME + LIMED), math.radians(10))
    ring(G("Stone_Walls"), 0.0, r_new, -0.75, Zr + 10.35, LIME[1])
    for z in (0.0, Zr):
        sweep(G("Stone_Walls"), [(r_new - 0.2, z + 0.05), (r_new + 0.45, z + 0.05), (r_new + 0.45, z + 0.7), (r_new + 0.15, z + 1.1), (r_new - 0.2, z + 1.1)], 0, 2 * PI, TRIM[0])
    sweep(G("Stone_Walls"), [(r_new - 0.2, Zr + 9.0), (r_new + 0.15, Zr + 9.0), (r_new + 0.5, Zr + 9.8), (r_new + 0.5, Zr + 10.25), (r_new - 0.2, Zr + 10.25)], 0, 2 * PI, TRIM[1])
    ring(gi, 0.0, r_new + 0.1, Zr - 0.9, Zr - 0.1, LIMED[0])
    for s0, s1 in cut_ring(None, [(lo, hi)]):
        ring(gi, r_new - 0.3, r_in + 0.15, Zr - 0.8, Zr, TRIM[1], s0, s1)
        n = max(2, round((s1 - s0) * 5.0 / 1.4))
        for k in range(n):
            b0 = s0 + (s1 - s0) * k / n
            sweep(gi, rect_rz(r_new + 0.6, r_in - 0.2, Zr - 0.05, Zr + 0.05 + 0.01 * (k % 2)), b0 + 0.012, b0 + (s1 - s0) / n - 0.012, (LIGHTWOOD, OAK2, TIMBER)[k % 3], math.radians(8))
    ring(gi, 0.0, r_in + 0.2, Zr + 10.2, Zr + 11.0, PLASTER_IN)
    for k in range(6):
        a = 2 * PI * k / 6 + 0.3
        A.box(gi, M, P((r_new + r_in) / 2 + 0.1, a, Zr + 9.75), (r_in - r_new + 0.4, 0.8, 0.9), OAK, 0.0, Matrix.Rotation(a, 3, "Z"))
    rail_run(P(r_new + 0.35, lo)[:2], P(r_in - 0.3, lo)[:2], Zr, 1.6, OAK, gi)
    # sconces with mana crystals up the stairwell
    for k, (a0, a1, top, bot) in enumerate(steps):
        if k % 5 == 3:
            f = wallin((a0 + a1) / 2 + 0.25, r_in)
            A.box(A.props, f, (0, 0.15, top + 4.4), (0.7, 0.5, 1.4), IRON)
            A.beam(f, (0, 0.2, top + 4.9), (0, -1.2, top + 4.9), 0.22, 0.22, IRON, (1, 0, 0), A.props)
            crystal(A.glow, f, 0, -1.2, top + 5.5, 0.35, 0.7, MANA)
    return dict(steps=steps, rise=rise, lo=lo, hi=hi, bd=bd, r_in=r_in, r_new=r_new, ops=ops, span=span)


def top_room(I, Zr, R, motif="map"):
    """Furnish the lookout room: a bench (Seat_1) by the wall, a map table, a telescope at the balcony door, a hanging
    mana lantern, crossed swords on the wall, NPC spots in the room and on the balcony."""
    bd, hi, span, r_in, r_new = I["bd"], I["hi"], I["span"], I["r_in"], I["r_new"]
    a_seat = hi + span * 0.2
    bench_seat(*P(r_in - 0.95, a_seat)[:2], 4.0, Zr, a_seat - PI / 2, back=False)
    a_tab = hi + span * 0.83
    table(*P(4.6, a_tab)[:2], Zr, 4.2, 2.4, a_tab, 3.2, NAVY if motif == "map" else WINE)
    tf = wf(*P(4.6, a_tab)[:2], Zr, a_tab)
    if motif == "map":
        A.box(A.props, tf, (0, 0, 3.25), (3.0, 1.7, 0.06), hexc(CITY_PLASTER[1]))
        A.box(A.props, tf, (0.8, 0.2, 3.35), (0.5, 0.5, 0.2), GOLD)
    else:
        for k in range(3):
            A.box(A.props, tf, (-1.2 + k * 1.1, 0.0, 3.3 + 0.1 * k), (0.9, 1.3, 0.2 + 0.2 * k), (OAK2, WINE, NAVY)[k])
        crystal(A.glow, tf, 1.3, 0.3, 3.9, 0.3, 0.6, MANA)
    f = wf(*P(R + 2.9, bd + 0.5)[:2], Zr, bd + 0.5 + PI / 2)
    for k in range(3):
        a = 2 * PI * k / 3
        A.beam(f, (math.cos(a) * 0.9, math.sin(a) * 0.9, 0.0), (0, 0, 3.6), 0.18, 0.18, OAK, (0, 0, 1), A.props)
    A.beam(f, (0, 0.9, 3.4), (0, -1.6, 4.4), 0.45, 0.45, GOLD, (0, 0, 1), A.props)
    crossed_swords(wallin(hi + span * 0.92, r_in), 0, 0.0, Zr + 5.6, 3.2, WINE)
    crossed_swords(wallin(a_seat, r_in), 0, 0.0, Zr + 6.2, 3.0, None)
    mana_lantern(M, *P(r_new + 2.4, hi + span * 0.5)[:2], Zr + 10.2, 1.0, hang=True)
    npc(*P((r_new + r_in) / 2, hi + span * 0.4)[:2], Zr)
    npc(*P((r_new + r_in) / 2, hi + span * 0.65)[:2], Zr)
    npc(*P(R + 2.2, bd - 0.45)[:2], Zr)


def ground_room(I, motif="watch"):
    """The stair hall: a weapon rack, a chest and a barrel on the free stretch of wall beside the door (under the high
    part of the stair), crystal sconces, an NPC spot inside the door."""
    r_in, steps = I["r_in"], I["steps"]
    a_lo = next(a0 for a0, a1, top, bot in steps if bot > 0)
    door_u = near(DOOR, a_lo + 1.0)
    npc(*P(3.4, door_u + 0.15)[:2], 0.0)
    gap = (door_u - 0.42) - a_lo
    a_rack = a_lo + gap * 0.62
    f = wallin(a_rack, r_in - 0.15)
    A.box(G("Body_Interior"), f, (0, -0.4, 0.3), (3.4, 1.1, 0.6), OAK2)
    A.box(G("Body_Interior"), f, (0, -0.2, 4.0), (3.6, 0.5, 0.4), OAK)
    for s in (-1, 1):
        A.box(G("Body_Interior"), f, (s * 1.6, -0.3, 1.95), (0.35, 0.5, 3.9), OAK)
    for k in range(3):
        sword(f @ frame(-1.0 + k * 1.0, -0.75, 4.6), 0, 0, 0, 3.0, LEATHER[k % 3])
    shield(f, 0, -0.25, 1.4, 1.6, NAVY if motif == "watch" else WINE, "heater" if motif == "watch" else "round", -1)
    a2 = a_lo + gap * 0.18
    chest(*P(r_in - 1.4, a2)[:2], 0.0, a2 - PI / 2)
    f2 = wf(*P(r_in - 1.3, a_lo + gap * 0.95 if gap > 1.2 else a2 + 0.35)[:2], 0.0, a2)
    A.tube(G("Body_Interior"), f2, 0, 0, 0.0, 2.8, 0.9, 1.0, OAK2, 10)
    A.tube(A.props, f2, 0, 0, 0.5, 0.75, 1.04, 1.06, IRON, 10)
    A.tube(A.props, f2, 0, 0, 2.1, 2.35, 1.04, 1.06, IRON, 10)
    CHECKS.append(f"{A.name} ground hall: free wall {gap * r_in:.1f} studs beside the door, stair soffit there from "
                  f"{min(b for a0, a1, t_, b in steps if b > 0):.2f}")


# =================================================================================================================================
# T1 WEAVERS WATCH: the stair tower by Weavers Square. Classic teal cone with dark ribs and a gold star, a wrap-round timber
# balcony on timber struts, slits spiralling up with the stair, a navy banner, crossed-sword relief over the door
# =================================================================================================================================
def t1():
    t = tower("T1", 7101, 50.0)
    R, Zr, eave = t["radius"], 26.0, 38.5
    base_steps(t, R)
    plinth(R, R - 0.72, [(DOOR, 2.5)])
    I = stair_core(R, Zr, eave, windows=(95, -95, 180))
    ops = I["ops"]
    ops.append(sword_plaque(DOOR, R, 11.4, 4.6, 3.2, NAVY))
    shaft(R, -0.6, eave, ops, Zr + 11.0, I["r_in"], line_to=Zr + 10.2)
    band(R, Zr - 5.6, 0.7, 0.5, TRIM[0])
    timber_balcony(R, 4.5, Zr, 14)
    corbels(R, eave - 0.4, 18, 1.5, 2.6)
    band(R + 0.2, eave - 0.2, 0.9, 1.4, TRIM[1])
    tiled_roof(cone_prof(11.4, eave + 0.3, 13.2, 0.22, 14), TEAL, ribs=8, rib_colour=TEALD[1])
    star_finial(eave + 13.3, 0.78)
    hanging_lantern(DOOR, R, eave - 5.5, 3.6, 0.9)
    hanging_lantern(DOOR + PI, R, eave - 5.5, 3.6, 0.9)
    banner("Navy", wallf(DOOR + 0.78, R + 0.55), 0, -0.3, Zr - 6.6, 3.0, 7.2, NAVY)
    ground_room(I, "watch")
    top_room(I, Zr, R, "map")
    A.walk_args = (R, I["steps"], Zr, I["r_new"], I["r_in"])


# =================================================================================================================================
# T5 GUILD CLOSE TOWER: the guild's stair tower. A lantern crown: a low teal roof, an open arcade holding a big glowing mana
# crystal, a small cupola and a gilded sword finial; a stone balustrade balcony; two guild banners; a wine-shield relief
# =================================================================================================================================
def t5():
    t = tower("T5", 7505, 180.0)
    R, Zr, eave = t["radius"], 26.0, 38.5
    base_steps(t, R)
    plinth(R, R - 0.72, [(DOOR, 2.5)])
    I = stair_core(R, Zr, eave, windows=(80, -80, 160, -160), slit_kw=dict(pointed=True), slit_every=3)
    ops = I["ops"]
    ops.append(sword_plaque(DOOR, R, 11.4, 4.2, 3.0, WINE))
    shaft(R, -0.6, eave, ops, Zr + 11.0, I["r_in"], line_to=Zr + 10.2)
    band(R, 13.8, 0.8, 0.45, TRIM[1])
    stone_balcony(R, 4.2, Zr, "balus", 16)
    corbels(R, eave - 0.35, 22, 1.3, 2.2, a0=0.07, bevel=0.0)
    band(R + 0.15, eave - 0.2, 0.9, 1.25, TRIM[0])
    lower = [(11.2, eave + 0.3), (10.0, eave + 1.0), (8.6, eave + 2.0), (7.2, eave + 3.2), (5.8, eave + 4.4)]
    tiled_roof(lower, TEAL, ribs=8, rib_colour=TEALD[0], tile_w=2.6, course=1.9)
    zc = eave + 4.3
    ring(G("Stone_Walls"), 0.0, 6.0, zc - 0.2, zc + 0.55, TRIM[1])
    holes = [(2 * PI * k / 6 + PI / 6, 1.55, zc + 0.5, zc + 4.0, True) for k in range(6)]
    cwall(G("Stone_Walls"), 4.5, 5.5, zc + 0.5, zc + 6.6, holes, TRIM[0])
    for a, hw, z0, zs, _ in holes:
        arch_ring(wallf(a, 5.5), hw, zs, 0.75, y0=-0.35, y1=0.9, key=GOLD, bevel=0.0)
    ring(G("Stone_Walls"), 0.0, 6.2, zc + 6.6, zc + 7.3, TRIM[1])
    sweep(A.props, [(0.0, zc + 0.5), (1.4, zc + 0.5), (1.0, zc + 1.4), (0.7, zc + 2.0), (0.0, zc + 2.0)], 0, 2 * PI, GOLD, math.radians(30))
    crystal(A.glow, M, 0, 0, zc + 3.6, 1.35, 2.0, MANA)
    for k in range(6):
        a = 2 * PI * k / 6
        crystal(A.glow, M, *P(2.6, a, zc + 1.4), 0.4, 0.8, MANA2)
    tiled_roof(cone_prof(6.6, zc + 7.2, 4.6, 0.15, 8), TEAL, ribs=6, rib_colour=TEALD[1], tile_w=1.8, course=1.4)
    sword_finial(zc + 11.7, 0.42)
    for s in (-1, 1):
        banner("Guild" + ("A" if s < 0 else "B"), wallf(DOOR + s * 0.82, R + 0.55), 0, -0.3, 23.0, 3.0, 8.0, NAVY)
        hanging_lantern(DOOR + s * 0.52, R, 6.0, 2.6, 0.75)
    ground_room(I, "guild")
    top_room(I, Zr, R, "ledger")
    A.walk_args = (R, I["steps"], Zr, I["r_new"], I["r_in"])


# =================================================================================================================================
# T2 BELLWRIGHT TOWER: solid. Three columns of stacked slits, a crenellated machicolated stone gallery, an open belfry with a
# bronze bell, a bell-shaped teal roof with a gold collar and a sword finial
# =================================================================================================================================
def t2():
    t = tower("T2", 7202, 166.0)
    R, Zr, top = t["radius"], 21.0, 31.0
    base_steps(t, R)
    plinth(R, R - 0.72, [(DOOR, 2.4)])
    ops = []
    door_arch(DOOR, R, 2.4, 5.8, 0.0, closed=True)
    ops.append(((DOOR, 2.4 + 1.9, -0.5, 5.8 + 2.4 + 1.6), None))
    ops.append(sword_plaque(DOOR, R, 11.1, 4.2, 3.0, NAVY))
    for d in (90, 180, -90):
        for z in (5.5, 11.5):
            ops.append(slit(DOOR + math.radians(d), R, z, 1.0, 3.8))
    for d in (60, 120, 180, 240, 300):
        ops.append(slit(DOOR + math.radians(d), R, Zr + 3.6, 1.0, 3.2))
    ops.append(slit(DOOR, R, 15.0, 1.0, 3.2))
    shaft(R, -0.6, top, ops, big=3.8)
    stone_balcony(R, 3.2, Zr, "machi", 16)
    band(R, top - 0.3, 1.0, 0.6, TRIM[0])
    bops = []
    for k in range(4):
        bops.append(arch_window(DOOR + PI / 4 + k * PI / 2, R, top + 0.6, 3.6, 6.2, None, hollow=True, glass=False))
    cwall(G("Stone_Walls"), R - 2.0, R - 0.72, top, top + 7.6, [o[1] for o in bops], CORE_C)
    ashlar(R - 0.72, top + 0.4, top + 7.6, [o[0] for o in bops], LIME, 2.6, (1.4, 1.6, 1.8))
    ring(G("Stone_Walls"), 0.0, R - 1.8, top - 0.3, top + 0.35, LIMED[0])
    zb = top + 0.35
    sweep(A.props, [(0.0, zb + 1.2), (2.4, zb + 1.2), (2.25, zb + 1.7), (1.7, zb + 2.8), (1.35, zb + 4.4), (1.25, zb + 5.1), (0.0, zb + 5.45)], 0, 2 * PI, GOLD, math.radians(20))
    A.box(A.props, M, (0, 0, zb + 1.5), (0.5, 0.5, 0.8), IRON)
    A.box(A.props, M, (0, 0, zb + 5.9), (2 * R - 3.0, 0.9, 0.9), OAK, 0.0, Matrix.Rotation(PI / 4, 3, "Z"))
    ring(G("Stone_Walls"), 0.0, R + 0.4, top + 7.6, top + 8.4, TRIM[1])
    corbels(R + 0.2, top + 8.3, 16, 1.2, 1.8)
    sweep(G("Stone_Walls"), [(0.0, top + 8.3), (R + 1.6, top + 8.3), (R + 1.6, top + 8.9), (0.0, top + 8.9)], 0, 2 * PI, TRIM[0])
    zr = top + 8.8
    tiled_roof(bell_prof(R + 1.5, zr, 7.0), TEAL, ribs=8, rib_colour=TEALD[2])
    ring(A.props, R + 1.0, R + 1.55, zr + 0.45, zr + 0.9, GOLD)
    sword_finial(zr + 6.9, 0.42)
    hanging_lantern(DOOR + 0.55, R, 6.4, 2.4, 0.7)


# =================================================================================================================================
# T3 TANNERS SPIRE: solid. Staggered pairs of slits, an iron gallery on stone corbels, a tall needle spire with four gabled
# lucarnes, a crystal crown finial, a long wine banner down the shaft
# =================================================================================================================================
def t3():
    t = tower("T3", 7303, -70.0)
    R, Zr, top = t["radius"], 23.0, 32.5
    base_steps(t, R)
    plinth(R, R - 0.72, [(DOOR, 2.5)])
    ops = []
    door_arch(DOOR, R, 2.5, 6.0, 0.0, closed=True)
    ops.append(((DOOR, 2.5 + 1.9, -0.5, 6.0 + 2.5 + 1.6), None))
    ops.append(sword_plaque(DOOR, R, 11.4, 4.4, 3.0, WINE))
    for lv, z in enumerate((5.0, 12.0, 17.5, 26.5)):
        base_a = DOOR + math.radians(70 + lv * 95)
        for s in (-1, 1):
            a = base_a + s * math.radians(7)
            if abs(near(a, DOOR) - DOOR) * R < 6.0 and z < 14:
                continue
            ops.append(slit(a, R, z, 0.95, 3.4, pointed=lv % 2 == 1))
    shaft(R, -0.6, top, ops, big=3.6, colours=LIME + TRIM[:1])
    band(R, 2.6, 0.6, 0.3, TRIM[1])
    stone_balcony(R, 3.6, Zr, "iron", 18)
    band(R, top - 0.35, 1.0, 0.7, TRIM[0])
    corbels(R, top - 0.8, 20, 1.1, 1.8)
    prof = cone_prof(10.6, top + 0.2, 17.0, 0.14, 14)
    tiled_roof(prof, TEAL, ribs=4, rib_colour=TEALD[0], a0=PI / 4)
    for k in range(4):
        lucarne(DOOR + k * PI / 2, 8.3, top + 2.4, 2.4, 3.2)
    crystal_crown(top + 16.9, 1.0)
    banner("Wine", wallf(DOOR + 1.2, R + 0.5), 0, -0.3, Zr - 2.4, 3.4, 11.0, WINE)
    for s in (-1, 1):
        hanging_lantern(DOOR + s * 0.58, R, 6.2, 2.4, 0.7)


# =================================================================================================================================
# T4 SOUTHWALL TOWER: solid. Rings of four slits, a timber gallery under its own flared skirt roof, a pagoda-like double roof
# (a flared skirt, a small windowed drum, a flared cap) and a sword weather vane
# =================================================================================================================================
def t4():
    t = tower("T4", 7404, -102.0)
    R, Zr, top = t["radius"], 20.0, 29.5
    base_steps(t, R)
    plinth(R, R - 0.72, [(DOOR, 2.4)])
    ops = []
    door_arch(DOOR, R, 2.4, 5.6, 0.0, closed=True)
    ops.append(((DOOR, 2.4 + 1.9, -0.5, 5.6 + 2.4 + 1.6), None))
    ops.append(sword_plaque(DOOR, R, 10.8, 4.0, 2.8, WINE))
    for lv, z in enumerate((4.5, 10.5, 15.0, Zr + 0.9)):
        for k in range(4):
            a = DOOR + PI / 4 * (lv % 2) + k * PI / 2
            if abs(near(a, DOOR) - DOOR) * R < 5.5 and z < 14:
                continue
            ops.append(slit(a, R, z, 1.0, 3.0 if lv < 3 else 3.6))
    shaft(R, -0.6, top, ops, big=3.8)
    band(R, 8.6, 0.6, 0.35, TRIM[1])
    timber_balcony(R, 4.0, Zr, 12)
    for k in range(8):
        a = 2 * PI * (k + 0.5) / 8
        A.box(G("Body_Frame"), M, P(R + 3.6, a, Zr + 2.6), (0.55, 0.55, 5.2), OAK, 0.0, Matrix.Rotation(a, 3, "Z"))
    skirt = [(R + 4.8, Zr + 5.2), (R + 3.4, Zr + 5.6), (R + 2.0, Zr + 6.4), (R + 0.6, Zr + 7.4), (R - 0.4, Zr + 8.2)]
    tiled_roof(skirt, TEAL[:3] + TEALD[:1], ribs=0, core=TEALD[0], tile_w=2.8)
    band(R, top - 0.3, 1.0, 0.7, TRIM[0])
    low = [(11.8, top + 0.2), (10.4, top + 0.7), (8.8, top + 1.5), (7.4, top + 2.5), (6.2, top + 3.5)]
    tiled_roof(low, TEAL, ribs=8, rib_colour=TEALD[1], tile_w=2.8)
    zd = top + 3.3
    ring(G("Stone_Walls"), 0.0, 5.4, zd, zd + 3.4, TRIM[0])
    for k in range(4):
        f = wallf(DOOR + PI / 4 + k * PI / 2, 5.4)
        A.box(A.glow, f, (0, -0.05, zd + 1.7), (1.6, 0.12, 2.0), GLOW)
        for s in (-1, 1):
            A.box(G("Body_Frame"), f, (s * 1.05, -0.2, zd + 1.7), (0.4, 0.5, 2.6), OAK)
        A.box(G("Body_Frame"), f, (0, -0.25, zd + 3.0), (2.6, 0.6, 0.4), OAK)
    sweep(G("Stone_Walls"), rect_rz(0.0, 6.0, zd + 3.3, zd + 3.8), 0, 2 * PI, TRIM[1])
    cap = cone_prof(8.6, zd + 3.75, 7.4, 0.38, 12)
    tiled_roof(cap, TEAL, ribs=8, rib_colour=TEALD[1], a0=PI / 8)
    sword_vane(0, 0, zd + 3.75 + 7.3, 0.6)
    hanging_lantern(DOOR - 0.6, R, 6.0, 2.3, 0.7)


# =================================================================================================================================
# T6 LAMPLIGHTER TOWER: solid. Shuttered arched windows, an iron gallery ringed with mana lanterns, an octagonal glazed
# lantern stage that glows at night, a flared teal cone with a gold orb and spike
# =================================================================================================================================
def t6():
    t = tower("T6", 7606, -159.0)
    R, Zr, top = t["radius"], 21.0, 30.0
    base_steps(t, R)
    plinth(R, R - 0.72, [(DOOR, 2.4)])
    ops = []
    door_arch(DOOR, R, 2.4, 5.8, 0.0, closed=True)
    ops.append(((DOOR, 2.4 + 1.9, -0.5, 5.8 + 2.4 + 1.6), None))
    ops.append(sword_plaque(DOOR, R, 11.0, 4.0, 2.8, NAVY))
    sh = hexc(CITY_TEAL[2])
    for d, z in ((120, 5.5), (-120, 5.5), (180, 12.0), (60, 13.5), (-60, 13.5)):
        ops.append(arch_window(DOOR + math.radians(d), R, z, 2.4, 4.4, sh))
    for k in range(4):
        ops.append(arch_window(DOOR + PI / 4 + k * PI / 2, R, Zr + 2.4, 2.2, 3.8, sh))
    shaft(R, -0.6, top, ops, big=3.8)
    band(R, 2.6, 0.6, 0.3, TRIM[1])
    band(R, 18.4, 0.7, 0.4, TRIM[0])
    stone_balcony(R, 3.4, Zr, "iron", 14)
    for k in range(4):
        hanging_lantern(DOOR + k * PI / 2, R, Zr + 4.6, 2.6, 0.75)
    band(R, top - 0.3, 1.0, 0.8, TRIM[0])
    corbels(R, top - 0.8, 16, 1.0, 1.6, a0=0.1)
    zl = top + 0.2
    sweep(G("Stone_Walls"), rect_rz(0.0, 7.4, zl, zl + 0.8), 0, 2 * PI, TRIM[1], 2 * PI / 8)
    ring(G("Stone_Walls"), 0.0, 5.0, zl + 0.75, zl + 6.4, CORE_C, PI / 8, PI / 8 + 2 * PI, 2 * PI / 8)
    for k in range(8):
        a = PI / 8 + 2 * PI * k / 8
        sweep(A.glow, rect_rz(5.25, 5.4, zl + 1.2, zl + 5.9), a + 0.03, a + 2 * PI / 8 - 0.03, GLOW, 2 * PI / 8)
        A.box(G("Stone_Walls"), M, P(5.75, a, zl + 3.6), (1.1, 1.1, 5.7), TRIM[0], 0.08, Matrix.Rotation(a, 3, "Z"))
        A.box(G("Body_Frame"), M, P(5.2, a + PI / 8, zl + 3.6), (0.25, 0.3, 4.6), IRON, 0.0, Matrix.Rotation(a + PI / 8, 3, "Z"))
    sweep(G("Stone_Walls"), rect_rz(0.0, 7.2, zl + 6.35, zl + 7.0), 0, 2 * PI, TRIM[1], 2 * PI / 8)
    tiled_roof(cone_prof(9.8, zl + 6.95, 9.0, 0.32, 12), TEAL, ribs=8, rib_colour=TEALD[0], a0=PI / 8)
    orb_spike(zl + 15.85, 0.92)


# =================================================================================================================================
# T7 DYERS TOWER: solid. Crosslet slits spiralling round, a timber gallery hung with dyed cloths (wine, teal, gold), a helm roof
# with a gold collar and a spear with a teal pennant
# =================================================================================================================================
def t7():
    t = tower("T7", 7707, -28.0)
    R, Zr, top = t["radius"], 19.5, 29.0
    base_steps(t, R)
    plinth(R, R - 0.72, [(DOOR, 2.4)])
    ops = []
    door_arch(DOOR, R, 2.4, 5.6, 0.0, closed=True)
    ops.append(((DOOR, 2.4 + 1.9, -0.5, 5.6 + 2.4 + 1.6), None))
    ops.append(sword_plaque(DOOR, R, 10.8, 4.0, 2.8, hexc(CITY_TEAL[2])))
    a, z = DOOR + math.radians(75), 3.6
    while z < Zr - 5.5:
        ops.append(slit(a, R, z, 0.9, 3.6, cross=True))
        a += math.radians(72)
        z += 3.3
    for d in (40, 160, 280):
        ops.append(slit(DOOR + math.radians(d), R, Zr + 2.6, 0.9, 3.4, cross=True))
    shaft(R, -0.6, top, ops, big=3.4)
    band(R, 2.5, 0.6, 0.3, TRIM[1])
    timber_balcony(R, 3.8, Zr, 10)
    cols = (WINE, hexc(CITY_TEAL[2]), GOLD, WINE, hexc(CITY_TEAL[0]))
    for k in range(5):
        a = DOOR + 0.5 + k * 2 * PI / 5
        banner(f"Dye{k + 1}", wallf(a, R + 3.95), 0, -0.25, Zr + 3.05, 2.6, 5.6 + 0.6 * (k % 2), cols[k])
    band(R, top - 0.3, 1.0, 0.75, TRIM[0])
    zr = top + 0.3
    tiled_roof(cone_prof(10.2, zr, 12.0, 0.06, 14, 0.3), TEAL, ribs=10, rib_colour=TEALD[1])
    ring(A.props, 9.55, 10.25, zr + 0.6, zr + 1.05, GOLD)
    spear_pennant(zr + 11.9, hexc(CITY_TEAL[0]), 0.75)
    hanging_lantern(DOOR + 0.58, R, 6.0, 2.4, 0.7)


# =================================================================================================================================
# T8 CHAPEL TOWER: solid. Pointed lancet slits, a rose window with a mana-crystal heart over the door, a stone balustrade
# gallery, an octagonal faceted spire with four gabled lucarnes and a crystal crown
# =================================================================================================================================
def t8():
    t = tower("T8", 7808, -156.0)
    R, Zr, top = t["radius"], 21.0, 30.5
    base_steps(t, R)
    plinth(R, R - 0.72, [(DOOR, 2.4)])
    ops = []
    door_arch(DOOR, R, 2.4, 5.9, 0.0, closed=True)
    ops.append(((DOOR, 2.4 + 1.9, -0.5, 5.9 + 2.4 + 1.6), None))
    ops.append(sword_plaque(DOOR, R, 10.75, 3.6, 2.4, NAVY))
    ops.append((rose(DOOR, R, 15.6, 2.0), None))
    for d in (72, 144, 216, 288):
        for z in (5.0, 12.0):
            ops.append(slit(DOOR + math.radians(d), R, z, 1.0, 4.0, pointed=True))
    for d in (36, 108, 180, 252, 324):
        ops.append(slit(DOOR + math.radians(d), R, Zr + 2.6, 1.0, 3.6, pointed=True))
    shaft(R, -0.6, top, ops, big=3.8)
    band(R, 2.6, 0.6, 0.35, TRIM[1])
    stone_balcony(R, 3.4, Zr, "balus", 14)
    band(R, top - 0.3, 1.0, 0.8, TRIM[0])
    corbels(R, top - 0.8, 16, 1.2, 1.8)
    tiled_roof(cone_prof(9.8, top + 0.2, 13.4, 0.1, 10), TEAL, sides=8, ribs=8, rib_colour=TEALD[1], a0=DOOR + PI / 8)
    for k in range(4):
        lucarne(DOOR + k * PI / 2, 7.2, top + 2.3, 2.2, 3.0)
    crystal_crown(top + 13.4, 0.95)
    hanging_lantern(DOOR - 0.58, R, 6.0, 2.4, 0.7)
