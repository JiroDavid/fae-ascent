"""The sixteen house designs for eastfill.py. Each takes a lot from eastfill_lots.json, builds in the lot frame (origin at
the lot centre on the lot floor, front door towards local -Y) and keeps everything inside the lot by MARG."""


def pick(*opts):
    return rng.choice(opts)


SHUTS = [WINE, OAK2, TEAL[2], NAVY]


def shutter_colour():
    if A.kind == "brown":
        return pick(OAK2, None, OAK2)
    return pick(*(SHUTS + [None]))


def bays_for(L, want=4.6, door=None, kinds="w", ends="-"):
    """A bay string for a face of length L: about one bay every `want` studs, windows in the middle bays, the door bay at
    index door (or none)."""
    n = max(2, round(L / want))
    s = [kinds[k % len(kinds)] for k in range(n)]
    if n >= 4:
        s[0], s[-1] = ends, ends
    if door is not None:
        s[min(n - 1, max(0, door if door >= 0 else n + door))] = "d"
    return "".join(s)


def core(x0, yf, x1, yb, zb, gbays, ubays=None, t=0.8, storeys=2, ground="plaster", jetty=0.0, sj=0.0, door_w=5.0, door_h=8.4,
         H2=8.6, one_top=12.6, shutters=None, gflowers=(), uflowers=(), floor="flags", style="home", beds=1,
         hearth_pref=("back", "left", "right"), kitchen_=True, furnish_=True, steps_=True, upper="timber"):
    fl = FLD
    z0 = fl - 0.25
    OUT = rect(x0, yf, x1, yb)
    cx = (x0 + x1) / 2
    footing(OUT, zb, fl, floor, t)
    top1 = fl + CEIL if storeys >= 2 else fl + one_top
    fb = gbays[0]
    step = (x1 - x0) / len(fb)
    k = fb.index("d")
    door_x = x0 + (k + 0.5) * step
    dw = min(door_w, step - 1.0)
    holes = windows(OUT, z0, top1 - z0, gbays, (1, 2, 3, 0), shutters, gflowers, cut=True, sill=fl + 3.0 - z0)
    holes.setdefault(0, []).append((door_x - cx - dw / 2 - 0.1, door_x - cx + dw / 2 + 0.1, z0 - 0.3, fl + door_h))
    A.use("Stone_Walls", "Body_Frame")
    if ground == "stone":
        shell(OUT, z0, top1, t, holes, CORE_C, "Stone_Walls")
        stone_skin(OUT, z0, top1, holes, bevel=0.05)
        face_out = yf - 0.68
    else:
        shell(OUT, z0, top1, t, holes)
        if ground == "timber":
            timbering(OUT, z0, top1 - z0, gbays, gap=(door_x - cx - dw / 2 - 0.5, door_x - cx + dw / 2 + 0.5))
            face_out = yf - 0.72
        else:
            A.use("Stone_Walls")
            for i in range(4):
                a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % 4]
                corner(v, Face(a, v).n, Face(v, c).n, z0, top1)
            ring(A.stonework, OUT, -0.15, 0.3, z0, z0 + 1.6, LIMED)
            face_out = yf - 0.78
    front_door(door_x, yf, dw, door_h, fl, t, 0.5 if ground == "stone" else 0.0)
    threshold_at(door_x, yf, dw, t)
    if steps_:
        front_steps(door_x, face_out, dw + 2.0)
    info = {"OUT": OUT, "cx": cx, "door_x": door_x, "dw": dw, "fl": fl, "yf": yf, "yb": yb, "x0": x0, "x1": x1, "face_out": face_out,
            "door_h": door_h, "t": t, "top1": top1, "ground": ground}
    if storeys >= 2:
        Z2 = top1
        Z3 = Z2 + H2
        OUT2 = rect(x0 - sj, yf - jetty, x1 + sj, yb)
        floor_deck(x0 + t, yf + t, x1 - t, yb - t, Z2)
        if jetty > 0 or sj > 0:
            A.box(A.R["Body_Frame"], M, (cx, yf - jetty / 2 + 0.1, Z2 - 0.37), (x1 - x0 + 2 * sj, jetty + 0.2, 0.7), OAK)
            xs = [x0 + 0.6 + k * (x1 - x0 - 1.2) / max(1, round((x1 - x0) / 4.5)) for k in range(round((x1 - x0) / 4.5) + 1)]
            if jetty > 0:
                jetty_brackets(xs, yf - (0.68 if ground == "stone" else 0.0), Z2 - 0.7, jetty)
                for x in xs:
                    A.box(A.R["Body_Frame"], M, (x, yf - jetty - 0.15, Z2 - 0.4), (0.7, 0.5, 0.6), OAK2)
            if sj > 0:
                for sx in (-1, 1):
                    xe = x1 if sx > 0 else x0
                    A.box(A.R["Body_Frame"], M, (xe + sx * (sj / 2 - 0.1), (yf + yb) / 2, Z2 - 0.4), (sj + 0.2, yb - yf - 0.2, 0.68), OAK)
        elif ground == "stone":
            A.use("Stone_Walls")
            ring(A.stonework, OUT, -0.1, 0.85, Z2 - 0.55, Z2 - 0.02, TRIM)
        ub = ubays or [bays_for(F.L, 4.4, None, "wb" if i % 2 else "w") for i, F in enumerate(faces_of(OUT2))]
        if upper == "timber":
            shell(OUT2, Z2, Z3, 0.6)
            timbering(OUT2, Z2, H2, ub)
            windows(OUT2, Z2, H2, ub, (0, 1, 2, 3), shutters, uflowers)
        elif upper == "stone":
            shell(OUT2, Z2, Z3, 0.6, None, CORE_C, "Stone_Walls")
            stone_skin(OUT2, Z2, Z3, None)
            windows(rect(OUT2[0][0], OUT2[0][1] - 0.6, OUT2[2][0], OUT2[2][1]), Z2, H2, ub, (0,), shutters, uflowers)
            windows(OUT2, Z2, H2, ub, (1, 2, 3), shutters, uflowers)
        else:
            Z3 = Z2
        info.update(OUT2=OUT2, Z2=Z2, top=Z3, ceil=Z2 - 0.55, ub=ub)
    else:
        info.update(OUT2=OUT, Z2=None, top=top1, ceil=top1, ub=None)
        for y, s in ((yf + t, 1), (yb - t, -1)):
            A.box(A.R["Body_Interior"], M, (cx, y + s * 0.3, top1 - 0.1), (x1 - x0 - 2 * t, 0.6, 1.0), OAK)
        for x, s in ((x0 + t, 1), (x1 - t, -1)):
            A.box(A.R["Body_Interior"], M, (x + s * 0.3, (yf + yb) / 2, top1 - 0.17), (0.6, yb - yf - 2 * t - 1.3, 0.9), OAK)
    if furnish_:
        R = Room(x0 + t, yf + t, x1 - t, yb - t, fl, info["ceil"], door_x, dw)
        wainscot(R, [(door_x - dw / 2 - 0.25, door_x + dw / 2 + 0.25)])
        A.hearth_at = None
        furnish(R, style, hearth_pref, beds, kitchen_)
        info["R"] = R
    return info


def chimney(info, ridge):
    """Carry the hearth's breast up as a stack through the roof to a little over the ridge."""
    if not getattr(A, "hearth_at", None):
        return
    wname, x, y = A.hearth_at
    yaw, inw, along = WALLS[wname]
    w = 3.6
    t = info["t"]
    ax, ay = along
    c0 = (x + inw[0] * 0.2, y + inw[1] * 0.2)
    c1 = (x + inw[0] * 2.0, y + inw[1] * 2.0)
    pts = [(c0[0] + ax * w / 2, c0[1] + ay * w / 2), (c1[0] - ax * w / 2, c1[1] - ay * w / 2)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    stack(min(xs), min(ys), max(xs), max(ys), info["ceil"] - 0.3, ridge + 1.6)


def mark_house(info, z_sign=None):
    """The theme marks by roof kind: orange swordsmen houses a red crossed-swords banner and a sword vane; red houses
    sometimes a rune plaque; brown houses nothing."""
    x0, x1, yf = info["x0"], info["x1"], info["face_out"] + 0.2
    if A.kind == "orange":
        bx = info["door_x"] + (3.4 if info["door_x"] < info["cx"] else -3.4)
        bx = max(x0 + 1.6, min(x1 - 1.6, bx))
        swords_banner(bx, yf, info["fl"] + info["door_h"] + 2.6, 2.4, 4.2)
    elif A.kind == "red" and rng.random() < 0.45:
        rune_plaque(wf(0, yf + 1.1, 0), info["door_x"], info["fl"] + info["door_h"] + 1.4, 3.6, 0.9)


def front_props(info, n=2, bench=True):
    """Outside dressing along the front: a lamp by the door, a flower box, barrels or crates, a bench."""
    x0, x1, yf, fl = info["x0"], info["x1"], info["face_out"] + 0.1, info["fl"]
    dx, dw = info["door_x"], info["dw"]
    side = 1 if dx - x0 < x1 - dx else -1
    lx = dx + side * (dw / 2 + 1.0)
    if x0 + 0.8 < lx < x1 - 0.8:
        lamp(lx, yf, fl + 6.8, 0.2)
    space = (x1 - dx - dw / 2) if side > 0 else (dx - dw / 2 - x0)
    if bench and space > 6.0:
        bx = dx + side * (dw / 2 + 1.5 + 2.2)
        bench_seat(bx, yf - 1.3, 3.8, 0.0, 0.0, back=False)
    elif n:
        yard_bits(dx + side * (dw / 2 + 2.6) - (2.5 * (n - 1) if side < 0 else 0), yf - 1.2, min(n, max(1, int(space // 2.6))))


# =========================================================================================================================
# 1 COTTAGE: one storey and a tall roof, the gable to the street, half timber on a stone plinth, a side hearth
# =========================================================================================================================
def d_cottage(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    narrow = W < 12.6
    over = 0.45 if narrow else 1.1
    t = 0.55 if narrow else 0.8
    hx = W / 2 - MARG - over - 0.35
    yf, yb = -D / 2 + setback(), D / 2 - MARG - 1.4
    ground = pick("timber", "timber", "plaster")
    fb = "dw" if sx > 0 else "wd"
    sides = bays_for(yb - yf, 5.0, None, "w-" if pick(0, 1) else "-w")
    info = core(-hx, yf, hx, yb, zb, [fb, sides, bays_for(2 * hx, 5.0, None, "-w"), sides], t=t, storeys=1, ground=ground,
                door_w=4.6, one_top=pick(11.8, 12.2, 12.6), shutters=shutter_colour(), gflowers={(0, 1 if sx > 0 else 0)},
                hearth_pref=("right", "left", "back") if sx > 0 else ("left", "right", "back"), floor=pick("flags", "planks"))
    rise = 2 * hx * pick(0.85, 0.95, 1.05)
    ridge = gable_roof(0, (yf + yb) / 2, info["top"], 2 * hx, yb - yf, rise, "y", over, 1.0)
    A.gable_front(M, 0, yf - 0.05, info["top"], 2 * hx, rise, 1, 0.0)
    chimney(info, ridge)
    mark_house(info)
    front_props(info, 2)
    if A.kind != "brown" and rng.random() < 0.5:
        sword_vane(0, yb - 1.5, ridge + 0.4, 0.3)


# =========================================================================================================================
# 2 NARROW TOWNHOUSE: tall and thin, stone ground storey, a jettied timber storey, a steep street gable with a hoist beam
# =========================================================================================================================
def d_narrow(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    narrow = W < 12.6
    over = 0.45 if narrow else 0.9
    t = 0.55 if narrow else 0.75
    jet = 0.0 if narrow else 0.8
    hx = W / 2 - MARG - over - 0.35
    yf, yb = -D / 2 + max(setback(), 2.9) + jet, D / 2 - MARG - 1.4
    ground = "plaster" if narrow else pick("stone", "stone", "plaster")
    fb = "d" + pick("w", "s") if sx > 0 else pick("w", "s") + "d"
    info = core(-hx, yf, hx, yb, zb, [fb, bays_for(yb - yf, 5.5, None, "-w"), "-w", bays_for(yb - yf, 5.5, None, "w-")], t=t, ground=ground,
                jetty=jet, door_w=4.6, H2=pick(8.6, 9.2), shutters=shutter_colour(), uflowers={(0, 0), (0, 1)} if rng.random() < 0.5 else set(),
                ubays=["ww", bays_for(yb - yf, 4.6, None, "bw"), "ss", bays_for(yb - yf, 4.6, None, "wb")])
    O2 = info["OUT2"]
    yf2 = O2[0][1]
    rise = 2 * hx * pick(1.0, 1.15)
    ridge = gable_roof(0, (yf2 + yb) / 2, info["top"], 2 * hx, yb - yf2, rise, "y", over, 1.0)
    A.gable_front(M, 0, yf2 - 0.05, info["top"], 2 * hx, rise, 1, 0.0)
    # the hoist beam out of the gable with a pulley, rope and a hanging crate
    zh = info["top"] + rise * 0.62
    A.box(A.body, M, (0, yf2 - 1.0, zh), (0.8, 2.6, 0.8), OAK)
    A.beam(M, (0, yf2 - 0.1, zh - 2.0), (0, yf2 - 1.6, zh - 0.4), 0.5, 0.5, OAK2, (1, 0, 0))
    A.tube(A.props, wf(0, yf2 - 2.0, zh - 0.9) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -0.25, 0.25, 0.5, 0.5, IRON, 8)
    A.box(A.props, M, (0, yf2 - 2.0, zh - 3.4), (0.12, 0.12, 4.4), hexc(CITY_PLASTER[1]))
    A.crate(wf(0, yf2 - 2.0, zh - 7.0), 0, 0, 1.4, 0.0)
    chimney(info, ridge)
    mark_house(info)
    front_props(info, 1, bench=False)


# =========================================================================================================================
# 3 ROW HOUSE: plaster ground storey with stone quoins, a half-timbered storey, a side gable with dormers
# =========================================================================================================================
def d_rowhouse(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    side = 0.6
    hx = W / 2 - MARG - side - 0.5
    over = 1.3
    yf, yb = -D / 2 + max(setback(), over + 0.4), D / 2 - MARG - over - 0.35
    n = max(3, round(2 * hx / 4.6))
    door = 1 if sx > 0 else n - 2
    fb = "".join("d" if k == door else "w" for k in range(n))
    info = core(-hx, yf, hx, yb, zb, [fb, "-w", "w" * max(2, n - 1), "w-"], ground=pick("plaster", "timber"), shutters=shutter_colour(),
                gflowers={(0, 0), (0, n - 1)} if rng.random() < 0.6 else set(), uflowers={(0, 1)} if rng.random() < 0.4 else set(),
                ubays=[bays_for(2 * hx, 4.2, None, "wx" if rng.random() < 0.5 else "w"), "bb", bays_for(2 * hx, 4.6, None, "wb"), "bb"],
                H2=pick(8.0, 8.6), hearth_pref=("left", "right", "back") if sx > 0 else ("right", "left", "back"))
    rise = (yb - yf) * pick(0.42, 0.5)
    ridge = gable_roof(0, (yf + yb) / 2, info["top"], 2 * hx, yb - yf, rise, "x", over, side)
    nd = 2 if 2 * hx >= 17 else 1
    for k in range(nd):
        x = 0 if nd == 1 else (-1 + 2 * k) * hx * 0.45
        A.dormer(M, x, yf + 2.0, info["top"] + 0.3, A.roofc)
    chimney(info, ridge)
    mark_house(info)
    front_props(info, 2)


# =========================================================================================================================
# 4 JETTIED HOUSE: coursed stone below, a timber storey jettied out on carved brackets to the front and both sides,
# a street gable with a second small jetty in the gable
# =========================================================================================================================
def d_jettied(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    over = 1.0
    sj = 0.7 if W >= 16 else 0.0
    hx = W / 2 - MARG - over - 0.35 - sj
    jet = 1.2
    yf, yb = -D / 2 + setback() + jet + 0.7, D / 2 - MARG - 1.9
    n = 3 if 2 * hx >= 13 else 2
    fb = ("wdw" if n == 3 else ("dw" if sx > 0 else "wd"))
    info = core(-hx, yf, hx, yb, zb, [fb, bays_for(yb - yf, 5.5, None, "w-"), bays_for(2 * hx, 5, None, "-w"), bays_for(yb - yf, 5.5, None, "-w")],
                ground="stone", jetty=jet, sj=sj, shutters=shutter_colour(), H2=pick(8.8, 9.4),
                ubays=[bays_for(2 * hx + 2 * sj, 3.8, None, "wx"), bays_for(yb - yf + jet, 4.4, None, "wb"), "bwb", bays_for(yb - yf + jet, 4.4, None, "bw")],
                uflowers={(0, 0)} if rng.random() < 0.5 else set())
    O2 = info["OUT2"]
    yf2 = O2[0][1]
    w2 = O2[1][0] - O2[0][0]
    rise = w2 * pick(0.8, 0.9)
    # the gable jetty: a deeper timber band at the eaves under the front gable
    A.box(A.R["Body_Frame"], M, (0, yf2 - 0.4, info["top"] - 0.3), (w2 + 0.4, 1.0, 0.7), OAK)
    jetty_brackets([-w2 / 2 + 0.6, 0.0, w2 / 2 - 0.6], yf2 - 0.6, info["top"] - 0.3, 0.6)
    ridge = gable_roof(0, (yf2 + yb) / 2, info["top"], w2, yb - yf2, rise, "y", over, 1.4)
    A.gable_front(M, 0, yf2 - 1.0, info["top"], w2, rise, 1, 0.0)
    chimney(info, ridge)
    mark_house(info)
    if A.kind != "brown":
        sword_vane(0, yf2 + 0.6, ridge + 0.3, 0.5)
    front_props(info, 2)


# =========================================================================================================================
# 5 CORNER HOUSE: a side-gabled main block and a two-storey cross wing standing forward over the door with its own
# street gable
# =========================================================================================================================
def d_corner(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    side, over = 0.6, 1.2
    hx = W / 2 - MARG - side - 0.5
    wing = 3.0
    yf, yb = -D / 2 + setback() + wing, D / 2 - MARG - over - 0.35
    n = max(3, round(2 * hx / 4.6))
    fb = "w" * n
    # the door is in the wing: the main front gets windows only, the wing its own front wall and door
    ww = min(8.6, 2 * hx * 0.45)
    wx = sx * (hx - ww / 2 - 1.2)
    wk = int((wx + hx) / (2 * hx / n))
    fb = "".join("d" if k == wk else "w" for k in range(n))
    info = core(-hx, yf, hx, yb, zb, [fb, "-w", "w" * (n - 1), "w-"], ground=pick("stone", "plaster"), shutters=shutter_colour(),
                ubays=[fb.replace("d", "-"), "bb", bays_for(2 * hx, 4.6, None, "wb"), "bb"], H2=8.4, steps_=False)
    rise = (yb - yf) * 0.45
    ridge = gable_roof(0, (yf + yb) / 2, info["top"], 2 * hx, yb - yf, rise, "x", over, side)
    # the cross wing: walls round the door bay, an upper storey and a gable to the street
    dx = info["door_x"]
    a, b = dx - ww / 2, dx + ww / 2
    yw = yf - wing
    A.use("Stone_Walls", "Body_Frame")
    zw0 = FLD - 0.25
    for xx in (a + 0.3, b - 0.3):
        A.box(A.R["Body_Frame"], M, (xx, (yw + 0.6 + yf + 0.1) / 2, (zw0 + info["top"]) / 2), (0.6, yf + 0.1 - yw - 0.6, info["top"] - zw0), PLASTERS[1])
    F = Face((a - 0.03, yw), (b + 0.03, yw))
    holed_wall(A.R["Body_Frame"], F.f, -F.L / 2, F.L / 2, 0.0, 0.6, zw0, info["top"],
               [(-info["dw"] / 2 - 0.1, info["dw"] / 2 + 0.1, FLD - 0.6, FLD + info["door_h"])], PLASTERS[0])
    extrude(A.R["Stone_Base"], M, offset(rect(a, yw, b, yf - 0.1), 0.35), "z", zb, FLD - 0.55, LIMED[0])
    A.box(A.R["Stone_Base"], M, ((a + b) / 2, (yw + yf) / 2, FLD - 0.17), (b - a - 1.2, wing + 0.6, 0.34), LIME[1])
    timbering(rect(a, yw, b, yf + 0.6), FLD - 0.25, info["top1"] - FLD + 0.25, ["-d-", "b", "-", "b"], faces=(0,), gap=(-info["dw"] / 2 - 0.5, info["dw"] / 2 + 0.5))
    timbering(rect(a, yw, b, yf + 0.6), info["Z2"], info["top"] - info["Z2"], ["wx" if ww > 7.5 else "w", "", "", ""], faces=(0,))
    windows(rect(a, yw, b, yf + 0.6), info["Z2"], info["top"] - info["Z2"], ["w", "", "", ""], (0,), None)
    A.box(A.R["Body_Frame"], M, (dx, yw + 0.3, info["Z2"] - 0.3), (ww - 0.2, 0.9, 0.7), OAK)
    front_door(dx, yw, info["dw"], info["door_h"], FLD, 0.6, 0.0)
    threshold_at(dx, yw, info["dw"], 0.6)
    front_steps(dx, yw - 0.75, info["dw"] + 1.8)
    wrise = ww * 0.75
    gable_roof(dx, yw + (wing + 2.0) / 2 - 0.2, info["top"], ww, wing + 2.0, wrise, "y", 0.7, 0.9)
    A.gable_front(M, dx, yw - 0.05, info["top"], ww, wrise, 1, 0.0)
    info["face_out"] = yw - 0.7
    chimney(info, ridge)
    mark_house(info)
    front_props(info, 2)


# =========================================================================================================================
# 6 SHOP HOUSE: a timber shopfront with a wide display window under a striped awning, a hanging sign, a counter and
# goods shelves inside, a jettied storey and a side gable with one dormer
# =========================================================================================================================
def d_shophouse(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    side, over = 0.6, 1.2
    hx = W / 2 - MARG - side - 0.5
    yf, yb = -D / 2 + max(setback() + 0.4, 5.7), D / 2 - MARG - over - 0.35
    fb = "dw" if sx > 0 else "wd"
    info = core(-hx, yf, hx, yb, zb, [fb, "-w", bays_for(2 * hx, 5.0, None, "w-"), "w-"], ground="timber", jetty=0.8,
                shutters=shutter_colour(), H2=8.6, style="shop", beds=0, door_w=5.0,
                ubays=[bays_for(2 * hx, 4.0, None, "w"), "bb", bays_for(2 * hx, 4.6, None, "wb"), "bb"], uflowers={(0, 0)})
    # the display window: a wide glazed bay over a sill board with goods behind the glass
    wbx = info["x0"] + (2 * hx) * (0.75 if sx > 0 else 0.25)
    rise = (yb - yf + 0.8) * 0.45
    O2 = info["OUT2"]
    ridge = gable_roof(0, (O2[0][1] + yb) / 2, info["top"], 2 * hx, yb - O2[0][1], rise, "x", over, side)
    A.dormer(M, -sx * hx * 0.35, O2[0][1] + 2.0, info["top"] + 0.3, A.roofc)
    if A.kind != "brown":
        awning(wbx, yf - 0.6, FLD + 9.6, hx - 1.4, 2.1, 1.5)
        board_sign(M, info["door_x"] - sx * (info["dw"] / 2 + 1.0), yf - 0.7, FLD + 10.6, pick("wheel", "coin", "saw", "swords"))
        if A.kind == "red":
            vendor_banner(info["x0"] + 1.6 if sx > 0 else info["x1"] - 1.6, O2[0][1] + 0.1, info["Z2"] + 6.6, 2.0, 3.6, pick(GOLD, hexc(CITY_PLASTER[1]), WINE))
    for k in range(3):
        if k % 2 == 0:
            crate(wbx - 2.0 + k * 2.0, yf - 2.0, 0.0, 1.5, rng.uniform(-0.2, 0.2))
        else:
            barrel(wbx - 2.0 + k * 2.0, yf - 2.0, 0.0, 0.75, 2.2)
    chimney(info, ridge)
    if A.kind == "orange":
        mark_house(info)
    lamp(info["door_x"] + sx * (info["dw"] / 2 + 0.9), yf - 0.7, FLD + 7.0, 0.2)


# =========================================================================================================================
# 7 HALL HOUSE: one tall stone hall with buttresses, a street gable, a pentice roof over the door, trusses inside
# =========================================================================================================================
def d_hallhouse(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    over = 1.0
    hx = W / 2 - MARG - over - 0.35 - 0.7
    yf, yb = -D / 2 + setback() + 0.6, D / 2 - MARG - 1.4
    n = 3 if 2 * hx >= 13 else 2
    fb = "wdw" if n == 3 else ("dw" if sx > 0 else "wd")
    top = pick(13.6, 14.2)
    info = core(-hx, yf, hx, yb, zb, [fb, bays_for(yb - yf, 5.0, None, "ws"), "-w-" if 2 * hx > 12 else "w-", bays_for(yb - yf, 5.0, None, "sw")],
                storeys=1, ground="stone", one_top=top, shutters=None, beds=2, floor="flags")
    rise = 2 * hx * 0.75
    yc = (yf + yb) / 2
    ridge = gable_roof(0, yc, info["top"], 2 * hx, yb - yf, rise, "y", over, 1.0)
    A.gable_front(M, 0, yf - 0.7, info["top"], 2 * hx, rise, 1, 0.0)
    for f in (0.36, 0.7):
        y = yf + (yb - yf) * f
        A.box(A.R["Body_Interior"], M, (0, y, info["top"] - 0.4), (2 * hx - 1.4, 0.9, 1.0), OAK)
        A.box(A.R["Body_Interior"], M, (0, y, (info["top"] + ridge - 1.6) / 2), (0.7, 0.7, ridge - 1.6 - info["top"]), OAK)
        if A.kind != "brown":
            mana_lantern(M, 0, y - 1.0, info["top"] - 0.9, 0.55, hang=True)
        else:
            lantern(M, 0, y - 1.0, info["top"] - 1.2, 0.6)
    # buttresses on the long sides
    A.use("Stone_Walls")
    for s in (-1, 1):
        for f in (0.36, 0.7):
            y = yf + (yb - yf) * f
            A.box(A.stonework, M, (s * (hx + 0.55), y, (zb + info["top"] - 2.5) / 2), (1.1, 1.5, info["top"] - 2.5 - zb), LIMED[0])
            A.box(A.stonework, M, (s * (hx + 0.35), y, info["top"] - 2.0), (0.7, 1.3, 1.0), TRIM[0], 0.0, Matrix.Rotation(-s * 0.5, 3, "Y"))
    # the pentice over the door
    dx = info["door_x"]
    lean_roof(dx, yf - 2.8, info["dw"] + 3.4, 2.5, FLD + info["door_h"] + 1.4, 1.2)
    for s in (-1, 1):
        A.beam(M, (dx + s * (info["dw"] / 2 + 1.0), yf - 0.7, FLD + info["door_h"] - 1.4), (dx + s * (info["dw"] / 2 + 1.0), yf - 2.5, FLD + info["door_h"] + 1.1), 0.5, 0.5, OAK, (1, 0, 0))
    chimney(info, ridge)
    mark_house(info)
    front_props(info, 2)


# =========================================================================================================================
# 8 HOUSE WITH A LEAN-TO: a two-storey block and a single-pitched open woodshed on one side with a log pile and a bench
# =========================================================================================================================
def d_leanto(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    side, over = 0.6, 1.2
    lw = min(6.4, W * 0.3)
    full = W / 2 - MARG
    yf, yb = -D / 2 + max(setback(), over + 0.4), D / 2 - MARG - over - 0.35
    if sx > 0:
        x0, x1 = -full + side + 0.5, full - lw
    else:
        x0, x1 = -full + lw, full - side - 0.5
    n = max(2, round((x1 - x0) / 4.6))
    door = 0 if sx > 0 else n - 1
    fb = "".join("d" if k == door else "w" for k in range(n))
    info = core(x0, yf, x1, yb, zb, [fb, "w-" if sx < 0 else "-", "w" * n, "-" if sx < 0 else "-w"], ground=pick("plaster", "stone"),
                shutters=shutter_colour(), H2=8.4, ubays=[bays_for(x1 - x0, 4.4, None, "w"), "bwb", bays_for(x1 - x0, 4.4, None, "wb"), "bwb"],
                hearth_pref=("back", "left" if sx < 0 else "right"))
    rise = (yb - yf) * 0.45
    cx = (x0 + x1) / 2
    ridge = gable_roof(cx, (yf + yb) / 2, info["top"], x1 - x0, yb - yf, rise, "x", over, side)
    # the lean-to: posts on stone pads, a paved floor, a roof falling away from the house wall
    xe = x1 if sx > 0 else x0
    xo = xe + sx * (lw - 1.5)
    ya, yb2 = yf + 0.6, yb - 0.6
    pad(min(xe, xo + sx * 0.4) + 0.05, ya, max(xe, xo + sx * 0.4) - 0.05, yb2, zb, 0.35, edge=True)
    zt = FLD + 10.6
    zl = FLD + 7.6
    slope_roof(wf(xo + sx * 0.5, (ya + yb2) / 2, 0, sx * PI / 2), yb2 - ya + 1.6, abs(xo - xe) + 0.5, zl, zt - zl, A.roofc, 2.4)
    for y in (ya + 0.6, (ya + yb2) / 2, yb2 - 0.6):
        A.box(A.R["Body_Frame"], M, (xo, y, (0.35 + zl) / 2), (0.8, 0.8, zl - 0.35), OAK)
        A.box(A.R["Stone_Base"], M, (xo, y, 0.6), (1.4, 1.4, 0.5), LIMED[0], 0.08)
    A.box(A.R["Body_Frame"], M, (xo, (ya + yb2) / 2, zl - 0.2), (0.9, yb2 - ya, 0.8), OAK)
    logs(wf((xe + xo) / 2, yb2 - 2.4, 0.35, PI / 2), 0, 0, 9, min(3.4, lw - 2.0), 0.55)
    A.box(A.props, M, ((xe + xo) / 2, ya + 2.6, 0.35 + 1.3), (lw - 2.2, 1.6, 2.6), LIGHTWOOD)
    cb = wf((xe + xo) / 2, (ya + yb2) / 2, 0.35)
    A.tube(A.props, cb, 0, 0, 0, 2.0, 1.0, 0.95, LIGHTWOOD, 10)
    axe(cb @ Matrix.Rotation(0.5, 4, "Y"), 0.5, 0, 3.6, 2.8)
    chimney(info, ridge)
    mark_house(info)
    front_props(info, 1)


# =========================================================================================================================
# 9 COURTYARD HOUSE: a hipped house at the back of a walled front yard, a gate arch to the street, a well and planters
# =========================================================================================================================
def d_courtyard(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    over = 1.1
    hx = W / 2 - MARG - over - 0.4
    yard = max(5.0, min(8.0, D - 14.0))
    yb = D / 2 - MARG - over - 0.4
    yf = -D / 2 + 1.0 + yard
    n = max(3, round(2 * hx / 4.6))
    fb = "".join("d" if k == n // 2 else "w" for k in range(n))
    A.drop = 0.0
    info = core(-hx, yf, hx, yb, zb, [fb, "-w", "w" * (n - 1), "w-"], ground="stone", shutters=shutter_colour(), H2=8.4,
                ubays=["w" * n, "bwb" if yb - yf > 12 else "bb", "w" * (n - 1), "bwb" if yb - yf > 12 else "bb"], beds=2)
    ridge = hip_roof(wf(0, (yf + yb) / 2, 0), 2 * hx, yb - yf, info["top"], (yb - yf) * 0.42, None, over)
    # the yard: paving, a low coursed wall with coping, the gate piers and an oak lintel, a well and planters
    A.drop = max(0.0, lot["floor"] - lot["street_z"])
    yl = -D / 2 + MARG + 0.8
    xl, xr = -W / 2 + MARG + 0.5, W / 2 - MARG - 0.5
    pad(xl + 0.6, yl + 0.6, xr - 0.6, yf - 0.6, zb, 0.3, edge=False)
    A.use("Stone_Walls")
    gw = 5.6
    for k, (p, q) in enumerate((((xl, yl), (-gw / 2, yl)), ((gw / 2, yl), (xr, yl)), ((xr, yl + 1.0), (xr, yf - 0.5)), ((xl, yf - 0.5), (xl, yl + 1.0)))):
        F = Face(p, q)
        if F.L < 0.8:
            continue
        ext = 1.0 if k < 2 else 0.0
        A.box(A.stonework, F.f, (0, 0.5, (zb + 4.6) / 2), (F.L + ext, 1.0, 4.6 - zb), LIME[rng.randint(0, 4)])
        A.box(A.stonework, F.f, (0, 0.5, 4.85 + 0.04 * (k >= 2)), (F.L + (1.3 if k < 2 else -1.4), 1.5, 0.5), TRIM[0])
    for s in (-1, 1):
        A.box(A.stonework, M, (s * (gw / 2 + 0.6), yl + 0.5, (zb + 9.2) / 2), (1.6, 1.6, 9.2 - zb), LIMED[0], 0.08)
        A.box(A.stonework, M, (s * (gw / 2 + 0.6), yl + 0.5, 9.45), (2.0, 2.0, 0.5), TRIM[0])
    A.box(A.R["Body_Frame"], M, (0, yl + 0.5, 8.7), (gw + 3.2, 1.0, 1.0), OAK)
    A.box(A.R["Stone_Base"], M, (0, yl + 0.5, (zb + 0.42) / 2), (gw, 1.6, 0.42 - zb), TRIM[1])
    if A.kind == "red":
        rune_plaque(wf(0, yl + 1.3, 0), 0, 8.7, 3.4, 0.8)
    elif A.kind == "orange":
        swords_banner(gw / 2 + 0.6, yl - 0.35, 8.6, 1.6, 3.2, "Gate")
    # the well
    wx = sx * hx * 0.55
    wy = (yl + yf) / 2
    A.tube(A.R["Stone_Base"], M, wx, wy, 0.2, 2.6, 1.6, 1.6, LIME[1], 12)
    A.tube(A.props, M, wx, wy, 2.6, 2.7, 1.2, 1.2, WATERD, 10)
    for s in (-1, 1):
        A.box(A.props, M, (wx + s * 1.5, wy, 4.4), (0.35, 0.35, 3.6), OAK)
    A.box(A.props, M, (wx, wy, 6.2), (3.6, 0.4, 0.4), OAK)
    A.box(A.props, M, (wx, wy, 6.9), (3.8, 2.6, 0.3), A.roofc[0], 0.0, Matrix.Rotation(0.0, 3, "Z"))
    if A.kind != "brown":
        planter_glow(-wx, wy, 0.3, 3.0, 1.6)
    else:
        bench_seat(-wx, wy, 3.6, 0.3, 0.0)
    npc(0, (yl + yf) / 2 - 0.6, 0.3)
    chimney(info, ridge)


# =========================================================================================================================
# 10 TOWER HOUSE: a slim three-storey stone tower house with small windows, a corbelled band and a steep hip roof
# =========================================================================================================================
def d_towerhouse(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    over = 1.7
    hx = W / 2 - MARG - over - 0.4
    yf, yb = -D / 2 + setback(), D / 2 - MARG - over - 0.4
    hy = (yb - yf) / 2
    n = 3 if 2 * hx >= 12 else 2
    fb = "sds" if n == 3 else ("ds" if sx > 0 else "sd")
    info = core(-hx, yf, hx, yb, zb, [fb, "s-" if hy > 6 else "s", "-s-" if 2 * hx > 12 else "s", "-s" if hy > 6 else "s"], ground="stone",
                storeys=2, H2=8.6, shutters=None, ubays=["s" * n, "ss", "s" * n, "ss"], upper="stone")
    # the third storey: stone again, over a corbel table
    Z3 = info["top"]
    Z4 = Z3 + 8.4
    OUT3 = rect(-hx, yf, hx, yb)
    A.use("Stone_Walls")
    ring(A.stonework, OUT3, -0.2, 1.05, Z3 - 0.6, Z3 + 0.05, TRIM)
    shell(OUT3, Z3 + 0.05, Z4, 0.7, None, CORE_C, "Stone_Walls")
    stone_skin(OUT3, Z3 + 0.05, Z4, None, bevel=0.0, quoin=True)
    windows(rect(-hx, yf - 0.6, hx, yb + 0.6), Z3 + 0.05, Z4 - Z3, ["s" * n, "", "s" * n, ""], (0, 2), None, ())
    windows(rect(-hx - 0.6, yf, hx + 0.6, yb), Z3 + 0.05, Z4 - Z3, ["", "s", "", "s"], (1, 3), None, ())
    for i, F in enumerate(faces_of(OUT3, Z3)):
        m = int(F.L // 2.2)
        for k in range(m):
            x = -F.L / 2 + 1.1 + k * (F.L - 2.2) / max(1, m - 1)
            A.box(A.stonework, F.f, (x, -1.1, -1.0), (0.8, 0.9, 0.8), LIMED[k % 3])
    ridge = hip_roof(wf(0, (yf + yb) / 2, 0), 2 * hx, yb - yf, Z4, max(2 * hx, yb - yf) * 0.55, None, over)
    info["top"] = Z4
    chimney(info, ridge)
    mark_house(info)
    if A.kind != "brown" and rng.random() < 0.7:
        sword_vane(0, (yf + yb) / 2, ridge + 0.6, 0.2)
    front_props(info, 1, bench=False)


# =========================================================================================================================
# 11 HIPPED HOUSE: a symmetric two-storey house, stone below and plaster above, a hip roof, a hooded door
# =========================================================================================================================
def d_hiphouse(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    over = 1.2
    hx = W / 2 - MARG - over - 0.4
    yf, yb = -D / 2 + max(setback(), over + 0.5), D / 2 - MARG - over - 0.4
    n = max(3, round(2 * hx / 4.4))
    n += 1 - n % 2
    fb = "".join("d" if k == n // 2 else "w" for k in range(n))
    info = core(-hx, yf, hx, yb, zb, [fb, "-w-" if yb - yf > 13 else "w", "w" * (n - 1), "-w-" if yb - yf > 13 else "w"], ground=pick("stone", "plaster"),
                shutters=shutter_colour(), H2=8.6, ubays=["w" * n, "bwb" if yb - yf > 13 else "ww", "w" * n, "bwb" if yb - yf > 13 else "ww"],
                uflowers={(0, 0), (0, n - 1)} if rng.random() < 0.5 else set(), beds=2)
    ridge = hip_roof(wf(0, (yf + yb) / 2, 0), 2 * hx, yb - yf, info["top"], (yb - yf) * 0.4, None, over)
    # the door hood on brackets
    dx, dw = info["door_x"], info["dw"]
    zh = FLD + info["door_h"] + 1.1
    hood = wf(dx, yf - (0.6 if info["ground"] == "stone" else 0.0), zh)
    A.box(A.roof, hood, (0, -1.05, 0.45), (dw + 2.0, 2.2, 0.3), A.roofc[0], 0.0, Matrix.Rotation(-0.35, 3, "X"))
    A.box(A.roof, hood, (0, -1.05, 0.2), (dw + 2.2, 2.3, 0.18), TIMBER, 0.0, Matrix.Rotation(-0.35, 3, "X"))
    for s in (-1, 1):
        A.beam(hood, (s * (dw / 2 + 0.6), 0.0, -1.6), (s * (dw / 2 + 0.6), -1.8, 0.2), 0.45, 0.45, OAK, (1, 0, 0))
    chimney(info, ridge)
    mark_house(info)
    front_props(info, 2)


# =========================================================================================================================
# 12 TWIN-GABLED HOUSE: one wide front with two street gables side by side, the door between them
# =========================================================================================================================
def d_twingable(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    over = 0.9
    hx = W / 2 - MARG - over - 0.35
    yf, yb = -D / 2 + setback(), D / 2 - MARG - 1.4
    fb = "wdw" if 2 * hx < 18 else "wwdww"
    info = core(-hx, yf, hx, yb, zb, [fb, "-w", bays_for(2 * hx, 4.8, None, "w-"), "w-"], ground=pick("timber", "plaster"), shutters=shutter_colour(),
                H2=8.2, ubays=["ww" * (len(fb) // 2 + 0) or "ww", "bb", "wbbw", "bb"], gflowers={(0, 0), (0, len(fb) - 1)}, beds=2)
    rise = hx * 0.95
    for s in (-1, 1):
        ridge = gable_roof(s * hx / 2, (yf + yb) / 2, info["top"], hx, yb - yf, rise, "y", over, 1.0)
        A.gable_front(M, s * hx / 2, yf - 0.05, info["top"], hx, rise, 1, 0.0)
    A.box(A.roof, M, (0, (yf + yb) / 2, info["top"] + 0.4), (1.4, yb - yf + 2.0, 0.6), TIMBER_DARK)
    chimney(info, ridge)
    mark_house(info)
    front_props(info, 2)


# =========================================================================================================================
# 13 PORCH HOUSE: a one-and-a-half storey house with a timber veranda along the front, a bench and rails on it,
# two dormers in a side-gabled roof
# =========================================================================================================================
def d_porch(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    side, over = 0.6, 1.2
    hx = W / 2 - MARG - side - 0.5
    pd = 4.2
    yf, yb = -D / 2 + setback() + pd, D / 2 - MARG - over - 0.4
    n = max(3, round(2 * hx / 4.8))
    door = n // 2 if n % 2 else (n // 2 - (1 if sx > 0 else 0))
    fb = "".join("d" if k == door else "w" for k in range(n))
    info = core(-hx, yf, hx, yb, zb, [fb, "-w", "w" * (n - 1), "w-"], ground=pick("timber", "plaster"), storeys=2, H2=3.4,
                shutters=shutter_colour(), ubays=["-" * n, "-", "-" * n, "-"], beds=1, steps_=False)
    rise = (yb - yf) * 0.62
    ridge = gable_roof(0, (yf + yb) / 2, info["top"], 2 * hx, yb - yf, rise, "x", over, side)
    nd = 2 if 2 * hx >= 15 else 1
    for k in range(nd):
        x = 0 if nd == 1 else (-1 + 2 * k) * hx * 0.48
        A.dormer(M, x, yf + 1.6, info["top"] + 0.2, A.roofc)
    # the veranda: a plank deck on a stone kerb, posts, a rail with a gap at the door, a lean roof under the eaves
    y0 = yf - pd
    A.use("Stone_Base")
    A.box(A.stonework, M, (0, (y0 + yf) / 2, (zb + FLD - 0.4) / 2), (2 * hx + 0.6, pd, FLD - 0.4 - zb), LIMED[0])
    for k in range(int(2 * hx / 1.2)):
        x = -hx + 0.6 + k * 1.2
        A.box(A.R["Body_Frame"], M, (x, (y0 + yf) / 2 + 0.05, FLD - 0.17), (1.1, pd - 0.1, 0.34), (LIGHTWOOD, OAK2)[k % 2])
    zt = info["top1"] - 0.2
    lean_roof(0, y0 - 0.8, 2 * hx + 1.0, pd + 0.6, zt - 2.2, 2.0, 0.0)
    xs = [-hx + 0.5 + k * (2 * hx - 1.0) / max(1, n) for k in range(n + 1)]
    for x in xs:
        A.box(A.R["Body_Frame"], M, (x, y0 + 0.5, (FLD + zt - 2.2) / 2), (0.7, 0.7, zt - 2.2 - FLD), OAK)
        A.beam(M, (x, y0 + 0.5, zt - 4.2), (x + (1.2 if x < 0 else -1.2), y0 + 0.5, zt - 2.6), 0.4, 0.4, OAK2, (0, -1, 0))
    A.box(A.R["Body_Frame"], M, (0, y0 + 0.5, zt - 2.55), (2 * hx - 0.6, 0.8, 0.7), OAK)
    dx, dw = info["door_x"], info["dw"]
    for a, b in ((-hx + 0.5, dx - dw / 2 - 0.6), (dx + dw / 2 + 0.6, hx - 0.5)):
        if b - a > 1.0:
            rail_run((a, y0 + 0.5), (b, y0 + 0.5), FLD, 2.2, OAK, A.R["Body_Frame"], 0.03)
    bench_seat(dx + (3.8 if dx < 0 else -3.8), yf - 1.3, 3.4, FLD, 0.0, back=True)
    for k in range(2):
        px = dx + (-1 if dx > 0 else 1) * (4.0 + k * 3.6)
        if abs(px) > hx - 1.6:
            continue
        if A.kind != "brown":
            planter_glow(px, y0 + 1.6, FLD, 2.4, 1.2)
        else:
            barrel(px, y0 + 1.6, FLD, 0.9, 2.4)
    stoop(dx, y0 + 0.1, dw + 1.6, FLD, -A.drop - 1.6, 0.4, max(1, min(4, round((FLD + A.drop) / 0.85))), 0.95, None, -A.drop)
    info["face_out"] = y0
    chimney(info, ridge)
    mark_house(info)


# =========================================================================================================================
# 14 CATSLIDE HOUSE: a two-storey front under a short steep pitch, the back pitch running long and low over a rear
# outshot to a single-storey eave
# =========================================================================================================================
def d_catslide(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    side, over = 0.7, 1.1
    hx = W / 2 - MARG - side - 1.0
    yf, yb = -D / 2 + max(setback(), over + 0.4), D / 2 - MARG - over - 0.4
    n = max(2, round(2 * hx / 4.8))
    door = 0 if sx > 0 else n - 1
    fb = "".join("d" if k == door else "w" for k in range(n))
    sh = shutter_colour()
    info = core(-hx, yf, hx, yb, zb, [fb, "-w", "w" * n, "w-"], ground=pick("stone", "timber"), storeys=2, upper=None,
                shutters=sh, beds=1)
    Z2 = info["Z2"]
    Zf = Z2 + 8.4
    Zb = Z2 + 0.9
    yr = yf + (yb - yf) * 0.36
    kf = 1.05
    rz = Zf + (yr - yf) * kf
    kb = (rz - Zb) / (yb - yr)
    g = A.R["Body_Frame"]
    # the front storey wall, a low back wall, and the gable ends following the two pitches
    F = Face((-hx, yf), (hx, yf))
    holed_wall(g, F.f, -F.L / 2 - 0.03, F.L / 2 + 0.03, 0.0, 0.6, Z2, Zf, [], PLASTERS[0])
    F = Face((hx, yb), (-hx, yb))
    holed_wall(g, F.f, -F.L / 2 - 0.03, F.L / 2 + 0.03, 0.0, 0.6, Z2, Zb, [], PLASTERS[1])
    fbays = [bays_for(2 * hx, 4.4, None, "wx") if 2 * hx > 13 else "w", "", "", ""]
    timbering(rect(-hx, yf, hx, yb), Z2, Zf - Z2, fbays, faces=(0,))
    windows(rect(-hx, yf, hx, yb), Z2, Zf - Z2, fbays, (0,), sh, {(0, 0)})
    ya, yz = yf + 0.6, yb - 0.6
    for s in (-1, 1):
        x = s * hx
        pts = [(ya, Z2), (ya, Zf + 0.6 * kf), (yr, rz), (yz, Zb + 0.6 * kb), (yz, Z2)]
        extrude(g, M, pts, "x", x - (0.6 if s > 0 else 0.0), x + (0.0 if s > 0 else 0.6), PLASTERS[1])
        A.beam(M, (x + s * 0.3, ya, Z2 + 0.6), (x + s * 0.3, yr, rz - 1.0), 0.7, 0.6, OAK, (s, 0, 0))
        A.beam(M, (x + s * 0.3, yz, Z2 + 0.6), (x + s * 0.3, yr + 0.6, rz - 1.4), 0.7, 0.6, OAK, (s, 0, 0))
        A.box(g, M, (x + s * 0.3, (ya + yz) / 2, Z2 + 0.4), (0.6, yz - ya, 0.8), OAK)
        A.win(wf(x, yr, Z2, -PI / 2 if s < 0 else PI / 2), 0, 4.6, 2.4, 2.8)
    zf0 = Zf - kf * over
    slope_roof(wf(0, yf - over, 0, 0), 2 * hx + 2 * side, yr - yf + over, zf0, rz - zf0, A.roofc, 2.5)
    zb0 = Zb - kb * over
    slope_roof(wf(0, yb + over, 0, PI), 2 * hx + 2 * side, yb + over - yr, zb0, rz - zb0, A.roofc, 2.5)
    info["top"] = Zf
    chimney(info, rz)
    mark_house(info)
    front_props(info, 2)


# =========================================================================================================================
# 15 BAY-WINDOW HOUSE: an oriel bay on carved brackets over the door, glazed on three sides under its own little roof
# =========================================================================================================================
def d_baywindow(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    side, over = 0.6, 1.2
    hx = W / 2 - MARG - side - 0.5
    bay = 1.6
    yf, yb = -D / 2 + max(setback(), 3.0) + bay - 0.4, D / 2 - MARG - over - 0.35
    n = 3 if 2 * hx < 16 else 5
    fb = "".join("d" if k == n // 2 else "w" for k in range(n))
    info = core(-hx, yf, hx, yb, zb, [fb, "-w", "w" * n, "w-"], ground=pick("plaster", "stone"), shutters=shutter_colour(), H2=8.8,
                ubays=["".join("-" if k == n // 2 else "w" for k in range(n)), "bb", "w" * n, "bb"], uflowers={(0, 0), (0, n - 1)})
    rise = (yb - yf) * 0.45
    ridge = gable_roof(0, (yf + yb) / 2, info["top"], 2 * hx, yb - yf, rise, "x", over, side)
    # the oriel: a timber box on brackets, glazed front and cheeks, a hipped cap
    Z2 = info["Z2"]
    bw = min(7.0, 2 * hx / n + 2.6)
    dx = info["door_x"]
    bf = wf(dx, yf - 0.6, 0)
    z0, z1 = Z2 + 0.6, info["top"] - 1.0
    A.box(A.R["Body_Frame"], bf, (0, -bay / 2 + 0.2, z0 - 0.3), (bw + 0.6, bay + 0.4, 0.6), OAK)
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], bf, (s * (bw / 2 - 0.3), -bay / 2 + 0.2, (z0 + z1) / 2), (0.6, bay + 0.4, z1 - z0), OAK)
        A.win(bf @ frame(s * bw / 2, -bay / 2 + 0.2, 0, s * PI / 2), 0, (z0 + z1) / 2, 1.2, (z1 - z0) * 0.6)
        A.beam(bf, (s * (bw / 2 - 0.6), 0.4, z0 - 3.4), (s * (bw / 2 - 0.6), -bay + 0.2, z0 - 0.5), 0.6, 0.6, OAK2, (1, 0, 0))
    A.box(A.R["Body_Frame"], bf, (0, -bay + 0.4, (z0 + z1) / 2), (bw, 0.6, z1 - z0), PLASTERS[2])
    A.win(bf @ frame(0, -bay + 0.1, 0), 0, (z0 + z1) / 2, bw - 2.0, (z1 - z0) * 0.62)
    A.box(A.R["Body_Frame"], bf, (0, -bay / 2 + 0.2, z1 + 0.25), (bw + 0.8, bay + 0.6, 0.5), OAK)
    hip_roof(bf @ frame(0, -bay / 2 + 0.6, 0), bw + 0.2, bay + 1.6, z1 + 0.4, 1.6, None, 0.5, 1.6)
    chimney(info, ridge)
    mark_house(info)
    front_props(info, 2)


# =========================================================================================================================
# 16 SWORDSMEN'S BARRACK HOUSE (orange): a long stone house with bunks, a weapon wall and an armour stand inside,
# spear racks and a training post outside, red sword banners and a sword vane
# =========================================================================================================================
def d_barrack(lot):
    W, D = lot["w"], lot["d"]
    zb = lot_start(lot)
    sx = -1 if lot["mirror"] else 1
    side, over = 0.6, 1.2
    hx = W / 2 - MARG - side - 0.5
    yf, yb = -D / 2 + max(setback(), 3.2), D / 2 - MARG - over - 0.4
    n = max(3, round(2 * hx / 4.6))
    fb = "".join("d" if k == n // 2 else "s" for k in range(n))
    info = core(-hx, yf, hx, yb, zb, [fb, "-s-" if yb - yf > 12 else "s", "s" * n, "-s-" if yb - yf > 12 else "s"], storeys=1, ground="stone",
                one_top=12.8, style="barrack", beds=0, kitchen_=False)
    rise = (yb - yf) * 0.38
    ridge = gable_roof(0, (yf + yb) / 2, info["top"], 2 * hx, yb - yf, rise, "x", over, side)
    for s in (-1, 1):
        bx = info["door_x"] + s * (info["dw"] / 2 + 2.4)
        if -hx + 1.4 < bx < hx - 1.4:
            swords_banner(bx, info["face_out"] + 0.2, FLD + 10.8, 2.2, 4.4, "Swords%d" % (s + 1))
    sword_vane(0, (yf + yb) / 2, ridge + 0.5, 0.0)
    # a spear rack and a training post in front
    rx = info["door_x"] + sx * (info["dw"] / 2 + 3.2)
    if -hx + 2.0 < rx < hx - 2.0:
        rf = wf(rx, yf - 1.6, 0)
        A.box(A.props, rf, (0, 0, 2.6), (3.2, 0.4, 0.4), OAK2)
        A.box(A.props, rf, (0, 0, 0.6), (3.2, 0.9, 0.4), OAK2)
        for s in (-1, 1):
            A.box(A.props, rf, (s * 1.5, 0, 2.0), (0.4, 0.4, 4.0), OAK)
        for k in range(4):
            spear(rf, -1.1 + k * 0.75, 0.0, 0.8, 7.2)
    chimney(info, ridge)


DESIGNS = {"cottage": d_cottage, "narrow": d_narrow, "rowhouse": d_rowhouse, "jettied": d_jettied, "corner": d_corner,
           "shophouse": d_shophouse, "hallhouse": d_hallhouse, "leanto": d_leanto, "courtyard": d_courtyard,
           "towerhouse": d_towerhouse, "hiphouse": d_hiphouse, "twingable": d_twingable, "porch": d_porch,
           "catslide": d_catslide, "baywindow": d_baywindow, "barrack": d_barrack}
