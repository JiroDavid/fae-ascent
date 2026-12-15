"""Scale test building: the Aster Guild Hall, built to feel heavy. Deep reveals, buttresses, quoins, a jettied timber storey,
an oriel, a porch, cross gables, a turret and small props at the player's size. Door faces -Y, origin at the foot."""
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())

W, D = 60.0, 44.0
H1, H2 = 16.0, 13.0


def masonry(a, f, x0, x1, z0, z1, holes=(), thick=1.7, big=2.6):
    """Coursed blocks as deep as `thick`, so every opening is a real reveal. Courses vary in height and the joints stagger."""
    z, row = z0, 0
    while z < z1 - 0.2:
        h = min(rng.choice((1.25, 1.5, 1.75, 2.0)), z1 - z)
        if z1 - z - h < 1.0:
            h = z1 - z
        spans = [(x0, x1)]
        for hx0, hx1, hz0, hz1 in holes:
            if hz0 < z + h - 0.2 and hz1 > z + 0.2:
                spans = [p for s0, s1 in spans for p in ((s0, min(s1, hx0)), (max(s0, hx1), s1)) if p[1] - p[0] > 0.3]
        for s0, s1 in spans:
            x = s0 - (big * 0.5 if row % 2 else 0)
            while x < s1 - 0.05:
                w = big * rng.uniform(0.7, 1.4)
                a0, a1 = max(x, s0), min(x + w, s1)
                x += w
                if a1 - a0 < 0.4:
                    continue
                out = rng.uniform(0.0, 0.35)
                a.box(a.stonework, f, ((a0 + a1) / 2, -out / 2 + 0.25 - thick / 2, z + h / 2), (a1 - a0 - 0.14, thick + out, h - 0.14), rng.choice(STONES), 0.1)
        z += h
        row += 1


def reveal_window(a, f, x, z, w, h, shutter=None):
    """A deep stone-framed window: pane set back, jambs, sill, lintel with keystone, mullion and transom."""
    a.box(a.glow, f, (x, 0.2, z + h / 2), (w, 0.1, h), GLOW)
    for s in (-1, 1):
        a.box(a.stonework, f, (x + s * (w / 2 + 0.1), -0.8, z + h / 2), (0.3, 1.6, h), STONES[2], 0.05)
        a.box(a.stonework, f, (x + s * (w / 2 + 0.85), -1.1, z + h / 2 + 0.2), (1.3, 1.9, h + 0.6), STONES[(s + 3) % 5], 0.15)
    a.box(a.stonework, f, (x, -1.1, z + h + 0.45), (w + 3.4, 2.0, 0.9), STONES[1], 0.15)
    a.box(a.stonework, f, (x, -1.2, z + h + 1.2), (1.5, 2.1, 1.0), STONES[4], 0.15)
    a.box(a.stonework, f, (x, -1.35, z - 0.45), (w + 3.0, 2.4, 0.9), STONES[2], 0.15)
    a.box(a.body, f, (x, -0.15, z + h / 2), (0.3, 0.3, h), OAK)
    a.box(a.body, f, (x, -0.15, z + h * 0.62), (w, 0.3, 0.3), OAK)
    if shutter:
        for s in (-1, 1):
            a.box(a.body, f, (x + s * (w / 2 + 2.2), -0.5, z + h / 2), (1.5, 0.3, h + 0.4), shutter)
            for dz in (0.3, 0.7):
                a.box(a.props, f, (x + s * (w / 2 + 2.2), -0.72, z + h * dz), (1.5, 0.12, 0.35), IRON)


def buttress(a, m, x, y, face):
    """Stepped buttress against a wall; face is the yaw of the wall it leans on."""
    g = m @ frame(x, y, 0, face)
    for i, (wid, dep, top) in enumerate(((4.0, 3.6, 7.0), (3.4, 2.7, 11.5), (2.8, 1.9, 15.2))):
        a.box(a.stonework, g, (0, -dep / 2, top / 2 if i == 0 else top - 2.2), (wid, dep, 4.4 if i else top), STONES[i + 1], 0.2)
    a.box(a.stonework, g, (0, -1.0, 16.2), (3.4, 2.4, 0.8), STONES[3], 0.15)
    a.solid(g, (0, -1.8, 8), (4.0, 3.6, 16))


def building():
    a = City("AsterGuild", 1024)
    base = HERE
    # footing and core
    a.box(a.stonework, base, (0, 0, -2), (W + 3.2, D + 3.2, 4.0), STONES[3], 0.3)
    a.box(a.stonework, base, (0, 0, 0.4), (W + 1.8, D + 1.8, 1.2), STONES[2], 0.3)
    a.box(a.stonework, base, (0, 0, H1 / 2 - 1), (W - 2.0, D - 2.0, H1 + 2), MORTAR)
    faces = a.faces(base, 0, 0, 0, W, D)
    door_half = 5.0
    for key, (f, length) in faces.items():
        holes = []
        if key == "f":
            holes = [(-door_half - 0.2, door_half + 0.2, 0, 13.0)] + [(x - 3.3, x + 3.3, 5.0, 12.6) for x in (-20, -11, 11, 20)]
        elif key in "lr":
            holes = [(x - 3.0, x + 3.0, 5.0, 12.0) for x in (-11, 0, 11)]
        else:
            holes = [(x - 3.0, x + 3.0, 5.0, 12.0) for x in (-18, -6, 6, 18)]
        masonry(a, f, -length / 2, length / 2, 1.0, H1, holes)
        for x0, x1, z0, z1 in holes:
            if key == "f" and z0 == 0:
                continue
            reveal_window(a, f, (x0 + x1) / 2, z0, x1 - x0, z1 - z0, SHUT["red"] if key == "f" else None)
        a.box(a.stonework, f, (0, -0.9, H1 - 0.5), (length + 2.6, 2.4, 1.2), STONES[2], 0.2)
        a.box(a.stonework, f, (0, -1.9, H1 - 1.3), (length + 3.0, 0.8, 0.5), STONES[4], 0.1)
    # quoins up each corner
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(8):
                long = k % 2
                a.box(a.stonework, base, (sx * (W / 2 + 0.2 - (0.0 if long else 0.9)), sy * (D / 2 + 0.2 - (0.9 if long else 0.0)), 2.0 + k * 1.95),
                      (2.6 if long else 1.6, 1.6 if long else 2.6, 1.8), STONES[(k + sx + 2) % 5], 0.15)
    for x in (-W / 2 + 6, W / 2 - 6):
        buttress(a, base, x, -D / 2, 0)
    for y in (-8, 8):
        buttress(a, base, W / 2, y, PI / 2)
        buttress(a, base, -W / 2, y, -PI / 2)
    # the entrance: a double ring of voussoirs, plank doors and a gabled porch on stout piers
    f0 = faces["f"][0]
    a.archdoor(f0, 0, door_half - 0.6, 10.5, 0.6, steps=False)
    n = 18
    for ring, rr in enumerate((door_half + 1.5, door_half + 3.4)):
        for i in range(n + 1):
            t = PI * i / n
            a.box(a.stonework, f0, (math.cos(t) * rr, -0.9 - ring * 0.5, 11.0 + math.sin(t) * (rr * 0.82)), (2.0, 1.9 + ring * 0.7, 2.0 + ring * 0.4), STONES[(i + ring) % 5], 0.18, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    for s in (-1, 1):
        for j in range(7):
            a.box(a.stonework, f0, (s * (door_half + 1.5), -0.9, 0.9 + j * 1.6), (2.0, 1.9, 1.5), STONES[(j + 1) % 5], 0.15)
    for k in range(4):
        a.box(a.stonework, base, (0, -D / 2 - 1.8 - k * 1.5, 0.2 - 0.5 + (3 - k) * 0.5), (door_half * 2 + 6 + k * 2.5, 1.6, 1.0 + (3 - k) * 1.0), STONES[k], 0.2)
        a.solid(base, (0, -D / 2 - 1.8 - k * 1.5, 0.2 + (3 - k) * 0.5), (door_half * 2 + 6 + k * 2.5, 1.6, 1.0 + (3 - k) * 1.0))
    py = -D / 2 - 9.0
    for s in (-1, 1):
        a.box(a.stonework, base, (s * 9.5, py, 2.2), (3.4, 3.4, 4.4), STONES[2], 0.2)
        a.box(a.body, base, (s * 9.5, py, 11.5), (1.8, 1.8, 14), OAK)
        a.box(a.body, base, (s * 9.5, py, 18.8), (3.0, 3.0, 0.6), OAK2)
        a.beam(base, (s * 9.5, py, 14.0), (s * 5.5, py, 18.0), 0.9, 0.9, OAK2, (0, 1, 0))
        a.solid(base, (s * 9.5, py, 6), (3.4, 3.4, 12))
    a.box(a.body, base, (0, py, 18.8), (22, 1.6, 1.4), OAK)
    a.roofing(base, 0, py + 0.5, 19.4, 22, 11, 6.5, SLATEB, "x", 1.1, 1.1, PLASTERS[0])
    a.box(a.glow, base, (0, py + 1.0, 17.2), (1.6, 1.6, 2.4), GLOW, 0.3)
    # jettied timber storey, then the attic with its cross gables
    z2 = H1 + 1.2
    a.upper(base, 0, 0, z2, W + 4.0, D + 4.0, H2, {"f": "bwwwxwwwb", "b": "xwbwwbwx", "l": "bwxwbwxwb", "r": "bwxwbwxwb"}, PLASTERS[0], SHUT["red"], True)
    z3 = z2 + H2
    # oriel over the porch
    o = frame(0, -D / 2 - 2.6, z2 + 1.5)
    a.box(a.body, o, (0, -1.2, 3.8), (11, 4.2, 7.6), PLASTERS[1])
    for i, x in enumerate((-3.6, 0, 3.6)):
        a.win(o, x, 4.0, 2.8, 4.2, None, False, -3.3)
    a.box(a.body, o, (0, -1.2, 0.1), (12.4, 5.2, 0.9), OAK2)
    a.pyramid(o, 0, -1.2, 7.4, 6.4, 4.5, SLATEB, 4)
    a.roofing(base, 0, 0, z3, W + 1.0, D + 0.5, 26, SLATEB, "x", 3.6, 2.6, PLASTERS[2])
    a.roofing(base, 0, -D / 2 + 2, z3, 28, D - 6, 22, SLATEB, "y", 2.4, 1.8)
    a.gable_front(base, 0, -D / 2 - 4.8, z3, 28, 22)
    for x in (-22, 22):
        a.dormer(base, x, -D / 2 + 4, z3 + 6, SLATEB)
    for x, y in ((-18, 6), (21, 10)):
        a.stack(base, x, y, z3 + 8, z3 + 34, 4.6)
    # a turret rising from the ridge
    top = z3 + 24.5
    for i in range(8):
        t = 2 * PI * i / 8
        a.box(a.body, base, (math.cos(t) * 3.6, math.sin(t) * 3.6, top + 4.5), (1.0, 1.0, 9), OAK)
    a.tube(a.body, base, 0, 0, top, top + 0.8, 4.6, 4.6, OAK2, 8)
    a.tube(a.body, base, 0, 0, top + 8.6, top + 9.6, 4.9, 4.9, OAK, 8)
    a.tube(a.props, base, 0, 0, top + 3, top + 7, 2.0, 1.0, GOLD, 10)
    a.pyramid(base, 0, 0, top + 9.6, 5.6, 14, SLATEB, 8)
    a.box(a.props, base, (0, 0, top + 29), (5, 0.3, 0.4), IRON)
    a.box(a.props, base, (1.8, 0, top + 30.2), (2.2, 0.3, 2.0), GOLD)
    a.solid(base, (0, 0, (H1 + H2) / 2 + 1), (W - 1, D - 1, H1 + H2 + 2))
    a.solid(base, (0, 0, z3 + 10), (W - 6, D - 8, 20))
    # the big banner on the cross gable, hung from a pole under the ridge
    gy = -39.4
    a.box(a.props, base, (0, gy, z3 + 14.4), (11.5, 0.7, 0.7), IRON)
    a.box(a.props, base, (-5.9, gy, z3 + 14.4), (1.0, 1.0, 1.0), GOLD, 0.3)
    a.box(a.props, base, (5.9, gy, z3 + 14.4), (1.0, 1.0, 1.0), GOLD, 0.3)
    a.banner(base, 0, gy - 0.3, z3 + 14.0, 8.6, 13.5, RED)
    # banners, lanterns and bunting at the player's size
    for s in (-1, 1):
        a.banner(base, s * 25, -D / 2 - 3.2, z2 + 11, 5, 13, RED)
        a.banner(base, s * 14, -D / 2 - 3.2, H1 - 0.4, 4, 9, SLATEB[0])
        for dx in (14,):
            a.box(a.props, base, (s * 15.5, -D / 2 - 6.5, 4.0), (0.5, 0.5, 8), IRON)
            a.box(a.glow, base, (s * 15.5, -D / 2 - 6.5, 8.6), (1.4, 1.4, 1.8), GLOW, 0.3)
            a.box(a.props, base, (s * 15.5, -D / 2 - 6.5, 9.8), (2.0, 2.0, 0.5), IRON)
    a.bunting(frame(0, -D / 2 - 1.8, 0), -28, 28, z2 + 0.6, 16)
    # barrels, crates, benches, planters, a notice board
    f1 = frame(-W / 2 + 2, -D / 2 - 4.5, 0)
    a.barrel(f1, 0, 0)
    a.barrel(f1, 3.2, 0.4, 1.3, 3.2)
    a.crate(f1, 1.5, 3.4, 2.6)
    a.crate(f1, 1.5, 3.4, 2.2, 2.6)
    f2 = frame(W / 2 - 2, -D / 2 - 4.5, 0)
    for k, (x, y) in enumerate(((0, 0), (-3.2, 0.5), (-1.5, 3.4))):
        a.barrel(f2, x, y, 1.4, 3.4)
    a.box(a.props, base, (-26, -D / 2 - 7, 5.6), (0.8, 0.8, 11.2), OAK)
    a.box(a.props, base, (-34, -D / 2 - 7, 5.6), (0.8, 0.8, 11.2), OAK)
    a.box(a.props, base, (-30, -D / 2 - 7, 8.2), (10, 0.6, 5.5), LIGHTWOOD)
    for i in range(6):
        a.box(a.props, base, (-33 + i % 3 * 3.2, -D / 2 - 7.5, 9.4 - i // 3 * 2.5), (2.4, 0.15, 1.9), STRIPE)
    a.solid(base, (-30, -D / 2 - 7, 5), (10, 1, 10))
    for s in (-1, 1):
        for k in range(2):
            a.box(a.props, base, (s * (30 - k * 6), -D / 2 - 11, 1.4), (4.2, 1.4, 0.7), LIGHTWOOD)
            for lx in (-1.6, 1.6):
                a.box(a.props, base, (s * (30 - k * 6) + lx, -D / 2 - 11, 0.7), (0.5, 1.2, 1.4), OAK)
        a.box(a.stonework, base, (s * 22, -D / 2 - 3.6, 1.1), (8, 2.2, 2.2), STONES[2], 0.2)
        for i in range(7):
            a.props.blob(base @ Vector((s * 22 - 3 + i, -D / 2 - 3.6, 2.9)), rng.uniform(0.7, 1.0), rng.choice(LEAF), 0.8)
            if i % 2 == 0:
                a.props.blob(base @ Vector((s * 22 - 3 + i + 0.3, -D / 2 - 3.9, 3.7)), 0.38, rng.choice(FLOWER))
    a.ivy(frame(W / 2 - 4, -D / 2, 0), 0, 0, 3, 22, 50)
    return a


ASSETS = [building()]
SOLIDS = publish(ASSETS, 300)
