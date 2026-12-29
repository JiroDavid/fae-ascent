"""Briar Spitter: a briar that seeded itself in a dead knight's great helm, upside down. The roots came out through the
visor and it walks on them, flowerpot and all. Design units are studs."""
import math

import numpy as np

from kit import Body, mix, noise, ramp, rgb
from oni import _outward
from shapes import Soft, at, curve, join, lathe, lock, rot, sheet, tube, turned

SCALE, STAND, ATLAS = 1.0, 2.5, 1024
LITE = {"Head": .75, "Stem1": .55, "*": .40}
STEM1, STEM2, HEAD = (0, .05, 1.95), (0, .52, 2.85), (0, .02, 3.80)
MOUTH = (0, -.18, 3.86)     # where the petals turn, the bud points forward from here
VINES = ((.50, .05, 2.05), (1.38, -.10, 2.62), (2.10, -.62, 1.95))
KNEE = .96
LEGS = ((38, 1), (-38, 2), (142, 3), (-142, 4))    # degrees from straight ahead, towards its left

STEEL, STEEL_DEEP, GOLD = rgb("9AA3AE"), rgb("525A69"), rgb("C99B4B")
STEM, STEM_DEEP, LEAF, LEAF_DEEP, LEAF_TIP = rgb("5E7148"), rgb("303F35"), rgb("55694A"), rgb("2B3833"), rgb("93995E")
WINE, WINE_DEEP, WINE_PALE = rgb("8E3340"), rgb("4A1C2D"), rgb("C4705A")
THORN, THROAT, SEED = rgb("EBDDBB"), rgb("3A1524"), rgb("FFC254")
ROOT, ROOT_DEEP = rgb("6F5640"), rgb("3D2F2C")


def petal(turn, long=1.42, wide=54, big=.80):
    """A quarter of the bud: a spoon that closes on the others in a point."""
    rows = []
    for u in (0, .22, .48, .74, 1.0):
        r = big * (math.sin(math.pi * (.14 + .86 * u) ** .80)) ** .85 if u < 1 else .02
        r = max(r, .02)
        row = []
        for a in (-1, -.5, 0, .5, 1):
            b = math.radians(turn + a * wide * (1 - .30 * u))
            k = 1 + .10 * (1 - abs(a))
            row.append((r * k * math.sin(b), -long * u + .10 * abs(a) * (1 - u), r * k * math.cos(b)))
        rows.append(row)
    return sheet(rows, .10)


def body():
    b = Body("Spitter", SCALE)
    b.root, b.face = (0, 0, STAND), (0, -1.0, 3.9)
    b.flinch = ["Stem1", "Stem2"]
    b.dense = {"Head": 1.2}

    # ---- the helm, crown down
    prof = [(0, .62), (.42, .64), (.66, .86), (.74, 1.25), (.76, 1.66), (.82, 1.96), (.88, 2.02), (.80, 2.06), (.70, 1.98), (.62, 1.84), (0, 1.84)]
    shell = lathe(prof, 14)
    v = [(x * 1.0, y * 1.04 - .05 * max(0, -y) * (z > 1), z) for x, y, z in shell[0]]
    b.add("Body", "steel", (v, shell[1]), 35)
    # the cross of gold down the front, the crest on the crown now a keel under it
    for z, w, h in ((1.74, .60, .09),):
        ring = [((.775) * math.sin(math.radians(a)), -(.805) * math.cos(math.radians(a)), z) for a in range(-75, 76, 25)]
        b.add("Body", "gold", tube(ring, .075, 4), 30)
    b.add("Body", "gold", tube([(0, -.70, .88), (0, -.80, 1.25), (0, -.83, 1.66), (0, -.90, 1.98)], [.085, .085, .085, .085], 4), 30)
    b.add("Body", "gold", tube([(.80 * math.cos(math.tau * i / 12), .82 * math.sin(math.tau * i / 12), 1.92) for i in range(12)], .055, 4, closed=True), 40)
    # soil, and small leaves over the rim
    s = Soft(True)
    s.ball((0, 0, 1.86), (.66, .68, .17), .1)
    b.add("Body", "soil", s.mesh(.09, 90), 60)
    for i, a in enumerate((20, 75, 130, 200, 260, 320)):
        dx, dy = math.sin(math.radians(a)), -math.cos(math.radians(a))
        b.add("Body", "leaf", lock([(dx * .45, dy * .45, 1.92), (dx * .92, dy * .92, 2.20), (dx * 1.22, dy * 1.22, 1.84 - .1 * (i % 2))], .28, 4, .28, up=(dx * .3, dy * .3, 1), segs=3), 45)
    # roots that broke out through the visor and the crown
    for p in (((-.30, -.74, 1.46), (-.62, -.98, 1.30), (-.70, -1.04, .92)), ((.34, -.74, 1.46), (.52, -1.00, 1.20), (.40, -1.06, .80)), ((0, 0, .70), (.10, .05, .40), (-.05, -.10, .22))):
        b.add("Body", "root", tube(list(p), [.10, .075, 0], 5), 60)

    # ---- roots it walks on
    for a, i in LEGS:
        a = math.radians(a)
        dx, dy = math.sin(a), -math.cos(a)
        b.add(f"Leg{i}", "root", tube([(dx * .40, dy * .40, 1.00), (dx * .70, dy * .70, 1.12), (dx * KNEE, dy * KNEE, 1.08), (dx * (KNEE + .10), dy * (KNEE + .10), .98)], [.17, .20, .20, .10], 6), 60)
        b.add(f"Shin{i}", "root", tube([(dx * (KNEE - .06), dy * (KNEE - .06), 1.14), (dx * (KNEE + .06), dy * (KNEE + .06), .90), (dx * 1.16, dy * 1.16, .48), (dx * 1.32, dy * 1.32, .03)], [.12, .19, .15, .05], 6), 60)
        side = (dy, -dx)
        for k in (1, -1):
            q = (dx * 1.18 + side[0] * k * .30, dy * 1.18 + side[1] * k * .30, .03)
            b.add(f"Shin{i}", "root", tube([(dx * 1.08, dy * 1.08, .62), (dx * 1.17 + side[0] * k * .16, dy * 1.17 + side[1] * k * .16, .34), q], [.10, .08, .025], 4), 60)
        b.add(f"Leg{i}", "thorn", tube([(dx * .92, dy * .92, 1.16), (dx * 1.10, dy * 1.10, 1.46)], [.075, 0], 4), 40)

    # ---- the stem, an S that can strike
    b.add("Stem1", "stem", tube(curve([(0, 0, 1.75), (0, .30, 2.10), (0, .55, 2.50), (0, .52, 2.95)], 5), [.36, .30, .26, .25, .24], 8), 180)
    b.add("Stem2", "stem", tube(curve([(0, .55, 2.74), (0, .48, 3.12), (0, .26, 3.50), (0, -.05, 3.80)], 5), [.23, .245, .24, .26, .30], 8), 180)
    for part, p, q in (("Stem1", (0, .52, 2.18), (0, .86, 2.30)), ("Stem1", (.22, .50, 2.55), (.48, .66, 2.78)), ("Stem1", (-.22, .50, 2.70), (-.46, .60, 2.96)),
                       ("Stem2", (0, .66, 3.08), (0, .94, 3.34)), ("Stem2", (.18, .40, 3.30), (.44, .52, 3.52)), ("Stem2", (-.18, .30, 3.46), (-.42, .44, 3.70))):
        b.add(part, "thorn", tube([p, q], [.085, 0], 5), 40)
    for sx, z in ((1, 2.72), (-1, 2.46)):
        b.add("Stem1", "leaf", lock([(sx * .10, .56, z), (sx * .62, .78, z + .34), (sx * 1.18, .86, z + .10)], .34, 4, .22, up=(0, -.2, 1), segs=3), 45)

    # ---- the head: a ruff of leaves, a throat with the next seed in it, four petals over it
    s = Soft(True)
    s.ball((0, .05, 3.86), (.42, .40, .44), .1)
    b.add("Head", "stem", s.mesh(.075, 110), 180)
    for i in range(7):
        a = math.tau * i / 7
        dx, dz = math.sin(a), math.cos(a)
        long = .82 if dz > -.3 else .58
        b.add("Head", "leaf", lock([(dx * .30, .05, 3.86 + dz * .30), (dx * .80, .22, 3.86 + dz * .80), (dx * (.80 + long * .55), .62, 3.86 + dz * (.80 + long * .5))], .30, 4, .26, up=(dx * .4, -1, dz * .4), segs=3), 45)
    b.add("Head", "throat", turned(lathe([(.44, -.02), (.50, .20), (.40, .34), (.22, .22), (0, .16)], 10), at(0, -.20, 3.86, rot(90))), 60)
    b.add("Head", "seed", turned(lathe([(0, -.20), (.17, -.12), (.23, .04), (.12, .24), (0, .40)], 7), at(0, -.46, 3.86, rot(90))), 50)
    for i, turn in enumerate((0, 90, 180, 270)):
        part = f"Petal{i + 1}"
        b.add(part, "petal", turned(petal(turn), at(*MOUTH)), 60)
        # teeth along both edges
        r = math.radians(turn)
        for k, u in ((-1, .55), (1, .55), (-1, .80), (1, .80), (0, 1.0)):
            q = math.radians(turn + k * 54 * (1 - .30 * u))
            rad = .80 * (math.sin(math.pi * (.14 + .86 * u) ** .80)) ** .85 if u < 1 else .04
            p = (rad * math.sin(q), MOUTH[1] - 1.42 * u, MOUTH[2] + rad * math.cos(q))
            out = (.16 * math.sin(q), -.17 - .16 * (k == 0), .16 * math.cos(q))
            b.add(part, "thorn", tube([p, tuple(p[j] + out[j] for j in range(3))], [.065, 0], 4), 40)

    # ---- vines: whips with a blade of thorn at the end
    for side, sx in (("Left", 1), ("Right", -1)):
        f = lambda p: (p[0] * sx, p[1], p[2])
        a, c, d = VINES
        b.add(side + "Vine1", "stem", tube(curve([f(a), f((.95, .02, 2.62)), f(c)], 4), [.16, .15, .14, .135], 6), 180)
        b.add(side + "Vine2", "stem", tube(curve([f(c), f((1.80, -.26, 2.48)), f(d)], 4), [.135, .13, .12, .11], 6), 180)
        b.add(side + "Vine3", "stem", tube(curve([f(d), f((2.22, -1.05, 1.62)), f((2.00, -1.62, 1.72))], 4), [.11, .10, .09, .07], 6), 180)
        b.add(side + "Vine3", "thorn", lock([f((2.04, -1.55, 1.70)), f((1.80, -1.98, 1.98)), f((1.42, -2.32, 2.46))], .17, 4, .4, up=(sx, 0, .2)), 40)
        for part, p, q in (("1", (.98, .05, 2.76), (1.06, .16, 3.04)), ("2", (1.70, -.24, 2.62), (1.92, -.18, 2.88)), ("2", (2.04, -.46, 2.20), (2.32, -.44, 2.34)), ("3", (2.24, -1.02, 1.62), (2.50, -1.08, 1.52))):
            b.add(side + "Vine" + part, "thorn", tube([f(p), f(q)], [.07, 0], 4), 40)
        b.add(side + "Vine1", "leaf", lock([f((1.20, -.05, 2.66)), f((1.42, .30, 2.92)), f((1.66, .62, 2.72))], .24, 4, .24, up=(0, 0, 1), segs=3), 45)

    b.joint("Root", "HumanoidRootPart", "Body", (0, 0, 1.0))
    b.joint("Stem1", "Body", "Stem1", STEM1)
    b.joint("Stem2", "Stem1", "Stem2", STEM2)
    b.joint("Head", "Stem2", "Head", HEAD)
    for i, turn in enumerate((0, 90, 180, 270)):
        r = math.radians(turn)
        b.joint(f"Petal{i + 1}", "Head", f"Petal{i + 1}", (MOUTH[0] + .34 * math.sin(r), MOUTH[1], MOUTH[2] + .34 * math.cos(r)))
    for side, sx in (("Right", -1), ("Left", 1)):
        parent = "Body"
        for i, p in enumerate(VINES):
            b.joint(f"{side}Vine{i + 1}", parent, f"{side}Vine{i + 1}", (p[0] * sx, p[1], p[2]))
            parent = f"{side}Vine{i + 1}"
    for a, i in LEGS:
        a = math.radians(a)
        b.joint(f"Leg{i}", "Body", f"Leg{i}", (math.sin(a) * .50, -math.cos(a) * .50, 1.06))
        b.joint(f"Shin{i}", f"Leg{i}", f"Shin{i}", (math.sin(a) * KNEE, -math.cos(a) * KNEE, 1.04))
    return b


def paint(c):
    P, N, x, y, z = c.P, c.N, np.abs(c.x), c.y, c.z
    out = np.zeros_like(P)
    top = N[:, 2]
    cloud = noise(P, 2.4, 2)

    def put(m, colour):
        w = c.mat(m)
        out[w] = colour[w] if np.ndim(colour) == 2 else colour
    steel = mix(STEEL, STEEL_DEEP, ramp(cloud, .5, .75) * .5 + ramp(-z, -1.1, -.65) * .4)
    # the visor: two dark slits, and rust runs down from everything
    slit = (np.abs(z - 1.50) < .085) * (x > .10) * (x < .60) * (y < 0)
    holes = (np.hypot((x - .28) % .16 - .08, (z - 1.05) % .16 - .08) < .035) * (x > .2) * (x < .60) * (z < 1.24) * (z > .92) * (y < -.2)
    steel = mix(steel, rgb("8A5238"), ramp(noise(P * (3, 3, .7), 3, 6) + ramp(-z, -1.5, -.7) * .15, .60, .76) * .75)
    steel = mix(steel, rgb("667052"), ramp(noise(P, 3.2, 16) + top * .2, .70, .84) * .7)
    put("steel", mix(steel, rgb("16151C"), np.maximum(slit, holes) * .95))
    put("gold", mix(GOLD, GOLD * .5, ramp(noise(P, 4, 5), .5, .8) * .7))
    put("soil", mix(rgb("43342E"), rgb("5E5B3C"), ramp(cloud, .5, .7)))
    rib = .5 + .5 * np.sin(np.arctan2(c.x, y - .3) * 7)
    stem = mix(STEM, STEM_DEEP, ramp(rib, .55, .95) * .45 + ramp(-top, .1, 1) * .35)
    stem = mix(stem, WINE, ramp(noise(P * (1, 1, 2), 3, 8), .62, .76) * .55)
    vine = c.on("RightVine1", "RightVine2", "RightVine3", "LeftVine1", "LeftVine2", "LeftVine3")
    stem = mix(stem, WINE_DEEP, vine * ramp(x, 1.5, 2.4) * .7)
    put("stem", stem)
    leaf = mix(LEAF, LEAF_DEEP, ramp(noise(P * (3, 3, 3), 3, 9), .45, .7) * .6)
    r = np.where(c.on("Head"), np.hypot(x, z - 3.86) * 1.05, np.hypot(x, y) * .95)
    put("leaf", mix(leaf, LEAF_TIP, ramp(r, .80, 1.35) * .75))
    root = mix(ROOT, ROOT_DEEP, ramp(noise(P * (3, 3, 1.2), 3, 3), .42, .7) * .6 + ramp(-z, -.45, 0) * .35)
    put("root", root)
    put("thorn", mix(THORN, rgb("A9764F"), ramp(noise(P, 4, 12), .55, .8) * .5))

    # petals: green at the base, wine to the tips, pale veins; inside dark with a hot rim
    u = np.clip((MOUTH[1] - y) / 1.42, 0, 1)
    d = np.stack([c.x, z - MOUTH[2]], 1)
    outward = (N[:, 0] * d[:, 0] + N[:, 2] * d[:, 1]) + .25 * (-N[:, 1]) * u > 0
    ang = np.arctan2(c.x, z - MOUTH[2])
    from_mid = np.abs((ang + math.pi / 4) % (math.pi / 2) - math.pi / 4)
    pet = mix(WINE, WINE_DEEP, ramp(noise(P * (1.2, 3, 1.2), 3, 4), .45, .75) * .5)
    pet = mix(LEAF, pet, ramp(u + (noise(P, 6, 7) - .5) * .25, .12, .36))
    pet = mix(pet, WINE_PALE, np.maximum(ramp(-from_mid, -.07, -.025), ramp(-np.abs(from_mid - .10 - u * .35), -.05, -.02) * (u > .3) * .6) * ramp(u, .2, .5) * .65)
    inner = mix(THROAT, WINE, ramp(u, .3, 1.0) * .8)
    put("petal", np.where(outward[:, None], pet, inner))
    put("throat", mix(THROAT, rgb("7C2B30"), ramp(-y, .3, .55) * .6))
    put("seed", mix(SEED, rgb("FFF0B8"), ramp(-y, .62, .82)))

    hard = c.mat("steel", "gold", "thorn")
    shine = c.mat("seed")
    dark = mix(np.array([.36, .30, .40]), np.ones(3), .18 + .82 * np.clip(c.ao, 0, 1) ** 1.2)
    lit = out * np.where(shine[:, None], 1, dark) * np.where(shine, 1, .93 + .12 * top)[:, None]
    return mix(lit, np.minimum(lit * 1.45 + .08, 1), c.edge * np.where(hard, .75, .28) * ~shine)
