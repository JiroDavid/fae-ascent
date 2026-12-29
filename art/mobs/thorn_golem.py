"""Thorn Golem: the gate of Thorn Court, got up and walking. The arch still stands over his head between two towers, one of
them broken; his chest is the two leaves of the gate, bolted with a greatsword, and his heart burns behind them. On his
back sits the clock of the gate with two swords for hands. Roots grew through all of it and hold it together.

phase 2 raises the four briars that lie folded on his back, phase 3 splits the arch and drops the bolt.
Design units are the player's (hips turn at 2.0, floor at 0); scale makes him 17 studs tall."""
import math

import numpy as np

from kit import Body, mix, noise, ramp, rgb
from shapes import Soft, at, box, curve, join, lathe, lock, rot, sheet, tube, turned

SCALE, STAND = 2.8, 8.5
ATLAS = 1024
LITE = {"Head": .55, "UpperTorso": .42, "HandLong": .7, "HandShort": .7, "Bolt": .6, "*": .40}
SHOULDER, ELBOW, WRIST, HAND = (1.56, .05, 3.95), (1.56, .05, 2.58), (1.56, .05, 1.21), (1.56, .05, .89)
HIP, KNEE, ANKLE = (.68, 0, 1.86), (.68, 0, 1.06), (.68, 0, .34)
WAIST, NECK, JAW = (0, 0, 2.3), (0, -.40, 4.25), (0, -.62, 4.42)
HEART, DIAL = (0, -.44, 3.30), (0, 1.12, 3.42)
HINGE = (.60, -.86, 3.2)
BOLT = (.74, -1.06, 3.30)
ARCH = (.98, .16, 4.30)
# foot of each briar, x is his left; the far ones stand lower
BRIARS = {"1": (.62, .74, 4.22), "3": (.86, .70, 3.62)}

STONE, STONE_DEEP, STONE_PALE, MORTAR = rgb("A79F8B"), rgb("6A6459"), rgb("CEC6B0"), rgb("4C4740")
MOSS, MOSS_DEEP, MOSS_PALE = rgb("677544"), rgb("3B4A34"), rgb("8C9658")
ROOT, ROOT_DEEP, ROOT_PALE = rgb("6B513B"), rgb("38291F"), rgb("8E7150")
WOOD, WOOD_DEEP = rgb("6E4A34"), rgb("3A2620")
IRON, IRON_PALE, GOLD, STEEL, STEEL_DEEP, RUST = rgb("3B3836"), rgb("6C665F"), rgb("C2944A"), rgb("C6CDD6"), rgb("76808F"), rgb("8A5136")
THORN, BRIAR, BRIAR_DEEP = rgb("EADDBE"), rgb("6E3F42"), rgb("3B2230")
GLOW, GLOW_PALE, EMBER, HOLLOW = rgb("FFA53C"), rgb("FFF0BE"), rgb("C6432C"), rgb("221814")


def flip(p):
    return (-p[0], p[1], p[2])


def rough(size, bevel, where, seed, wear=.025, taper=1.0):
    """A cut stone that has stood outside for three hundred years."""
    v, f = turned(box(size, bevel, taper), where)
    r = np.random.default_rng(seed)
    return [tuple(np.array(p) + r.uniform(-wear, wear, 3)) for p in v], f


def spikes(b, part, path, out, length, width, picks, mat="thorn"):
    """Thorns on a stem: out(i) is the way they point."""
    for i in picks:
        p, d = np.array(path[i], float), np.array(out(i), float)
        d /= np.linalg.norm(d)
        q = np.array(path[min(i + 1, len(path) - 1)], float) - np.array(path[max(i - 1, 0)], float)
        q /= max(np.linalg.norm(q), 1e-6)
        b.add(part, mat, tube([tuple(p), tuple(p + d * length * .5 + q * length * .10), tuple(p + d * length + q * length * .36)], [width, width * .62, 0], 4), 25)


def sword(length, wide, guard, grip):
    """Hangs from its guard towards +z; returns material -> shape."""
    out = {"steel": [], "gold": [], "grip": []}
    a, t = wide, .035
    ring = lambda w, z: [(w, 0, z), (0, -t, z), (-w, 0, z), (0, t, z)]
    from shapes import _skin
    v, rows = [], []
    for w, z in ((a, .02), (a * .92, length * .5), (a * .80, length * .84), (.004, length)):
        rows.append(list(range(len(v), len(v) + 4)))
        v += ring(w, z)
    out["steel"].append((v, _skin(rows)))
    out["gold"] += [turned(box((guard * 2, .09, .075), .02), at(0, 0, 0)), turned(box((.10, .10, .10), .03), at(0, 0, -grip - .03))]
    out["grip"].append(turned(box((.06, .06, grip), .015), at(0, 0, -grip / 2)))
    return out


def body():
    b = Body("Thorn_golem", SCALE)
    b.root, b.face = (0, 0, STAND / SCALE), (0, -.95, 4.6)
    b.flinch = ["Waist", "Neck"]
    b.dense = {"Head": 1.5, "Jaw": 1.3, "Heart": 1.3}

    # ---- the gatehouse: roots grown into a barrel, with a room in front for the heart
    s = Soft(True)
    s.ball((0, .16, 3.25), (1.02, .78, .92), .1)
    s.ball((.86, .10, 3.86), (.62, .58, .46), .22)
    s.bone((.3, .30, 2.45), (.62, .20, 3.2), .46, .5, .2)
    s.ball((0, .52, 3.75), (.80, .50, .58), .25)
    s.box((0, -.62, 3.16), (.55, .62, .72), .10, .05, cut=True)
    b.add("UpperTorso", "root", s.mesh(.07, 620))
    b.add("UpperTorso", "hollow", sheet([[(x, -.02 + .10 * abs(x), z) for x in (.56, 0, -.56)] for z in (3.95, 3.2, 2.42)], .04), 30)
    # jambs of cut stone, a sill and a pointed head to the gate
    for sx in (1, -1):
        z = 2.44
        for i, h in enumerate((.34, .42, .36, .44)):
            b.add("UpperTorso", "stone", rough((.36 + .04 * (i % 2), .46, h - .02), .04, at(sx * .80, -.72, z + h / 2, rot(0, 0, sx * 6)), 10 + i + (sx > 0) * 7), 30)
            z += h
        b.add("UpperTorso", "stone", rough((.52, .50, .20), .05, at(sx * .84, -.72, 4.08, rot(0, sx * -8, sx * 6)), 31 + sx), 30)
        b.add("UpperTorso", "stone", rough((.70, .40, .24), .05, at(sx * .36, -.76, 4.06, rot(0, sx * 26, 0)), 41 + sx), 30)
    b.add("UpperTorso", "stone", rough((1.42, .46, .20), .05, at(0, -.72, 2.36), 5), 30)
    b.add("UpperTorso", "stone", rough((.30, .50, .40), .05, at(0, -.80, 4.18), 6, taper=1.35), 30)
    b.add("UpperTorso", "gold", turned(lathe([(0, -.05), (.10, -.04), (.12, 0), (.07, .04), (0, .05)], 8), at(0, -1.07, 4.19, rot(90, 0, 0))), 30)
    # roots over the flanks and round the jambs
    for sx in (1, -1):
        for path, r in (([(1.02, -.70, 2.40), (1.12, -.40, 2.9), (1.02, -.62, 3.4), (1.16, -.44, 3.9), (.92, .1, 4.3)], .10),
                        ([(.50, .55, 2.25), (.98, .50, 2.7), (1.10, .28, 3.3), (.92, .62, 4.0)], .12),
                        ([(.18, .74, 2.30), (.60, .90, 2.62), (.86, .84, 3.2), (.70, .80, 3.95), (.95, .30, 4.34)], .10)):
            p = curve([(sx * x, y + (.04 if sx > 0 else 0), z) for x, y, z in path], 7)
            b.add("UpperTorso", "root", tube(p, [r * .8] + [r] * 5 + [r * .55], 5), 50)

    # ---- the clock on his back
    x, y, z = DIAL
    ring = lambda r, d, n: [(r * math.sin(math.tau * i / n), y - d, z + r * math.cos(math.tau * i / n)) for i in range(n)]
    b.add("UpperTorso", "stone", tube(ring(.64, .10, 16), .15, 5, closed=True), 35)
    b.add("UpperTorso", "dial", turned(lathe([(0, -.30), (.60, -.28), (.60, 0), (0, .02)], 16), at(x, y - .11, z, rot(-90, 0, 0))), 30)
    for i in range(12):
        a = math.tau * i / 12
        long = .17 if i % 3 == 0 else .10
        b.add("UpperTorso", "gold" if i % 3 == 0 else "iron", turned(box((.05 if i % 3 == 0 else .035, .05, long)), at(math.sin(a) * (.50 - long / 2), y - .085, z + math.cos(a) * (.50 - long / 2), rot(0, math.degrees(a), 0))), 20)
    for name, long, wide, off in (("HandLong", .52, .075, .035), ("HandShort", .33, .085, -.02)):
        for mat, shapes in sword(long, wide, .10, .10).items():
            for one in shapes:
                b.add(name, "blade" if mat == "steel" else mat, turned(one, at(x, y + off, z)), 25)
    # ivy hangs over the clock and has never covered it
    for path in ([(-.62, .74, 4.28), (-.40, 1.02, 4.12), (.05, 1.16, 4.10), (.50, 1.10, 3.92), (.74, 1.0, 3.50)], [(-.86, .70, 3.95), (-.78, 1.00, 3.50), (-.66, 1.10, 3.02), (-.34, 1.10, 2.76)]):
        p = curve(path, 8)
        b.add("UpperTorso", "vine", tube(p, [.05, .055, .055, .05, .045, .04, .035, .02], 4), 60)
        for i in range(1, 8):
            q, up = p[i], 1 if i % 2 else -1
            b.add("UpperTorso", "leaf", lock([tuple(q), (q[0] + .06, q[1] + .10, q[2] + .10 * up), (q[0] + .03, q[1] + .09, q[2] + .10 * up - .16)], .10, 2, .25), 30)
    # pods with the next garden in them
    for i, (px, pz, r) in enumerate(((0, 2.40, .17), (.27, 2.48, .14), (-.28, 2.46, .15), (.13, 2.16, .13), (-.14, 2.18, .12))):
        py = 1.0 + .05 * (i % 2)
        b.add("Pods", "pod", turned(lathe([(0, -r * 1.35), (r * .72, -r * .7), (r, 0), (r * .66, r * .8), (.03, r * 1.2)], 7), at(px, py, pz, rot(0, px * -40, 0))), 60)
        b.add("Pods", "root", tube([(px * .4, .80, 2.76), (px * .8, py - .04, pz + r + .16), (px, py, pz + r)], [.05, .04, .035], 4), 60)

    # ---- the two leaves of the gate
    for name, sx in (("ChestLeft", 1), ("ChestRight", -1)):
        head = lambda u: 3.92 - .62 * u ** 1.9       # u from the middle to the hinge
        grid = [[(sx * (.015 + .595 * u), -.89 - .05 * (1 - u), 2.48 + (head(u) - 2.48) * v) for u in (0, .25, .5, .75, 1)] for v in (0, .33, .66, 1)]
        b.add(name, "door", sheet(grid if sx > 0 else [list(reversed(g)) for g in grid], .10), 25)
        for zz in (2.72, 3.60):
            b.add(name, "iron", turned(box((.50, .05, .085), .012), at(sx * .34, -.955, zz, rot(0, 0, sx * -5))), 25)
        b.add(name, "gold", tube([(sx * .17 + .085 * math.sin(math.tau * i / 8), -1.0, 3.02 + .085 * math.cos(math.tau * i / 8)) for i in range(8)], .02, 4, closed=True), 40)
    # the bolt: a greatsword laid through two staples, its hilt at his left
    for mat, shapes in sword(1.62, .105, .20, .30).items():
        for one in shapes:
            b.add("Bolt", mat, turned(one, at(*BOLT) @ rot(0, -90, 0)), 25)
    for sx in (1, -1):
        b.add("UpperTorso", "iron", turned(box((.09, .24, .30), .02), at(sx * .66, -1.0, 3.30)), 25)

    # ---- the heart: a knot of root round a burning stone
    hx, hy, hz = HEART
    b.add("Heart", "ember", turned(lathe([(0, -.32), (.16, -.24), (.28, -.02), (.25, .16), (.12, .28), (0, .31)], 9), at(hx, hy, hz)), 25)
    for i in range(5):
        a = i * math.tau / 5
        p = [(hx + (r * math.cos(a + tw)), hy + r * math.sin(a + tw), hz + zz) for r, zz, tw in ((.05, -.42, 0), (.22, -.24, .3), (.31, -.02, .8), (.25, .20, 1.3), (.05, .40, 1.7))]
        b.add("Heart", "root", tube(p, [.03, .06, .055, .05, .025], 4), 50)

    # ---- towers and arch, one half each side, so that it can split
    for name, sx in (("ArchLeft", 1), ("ArchRight", -1)):
        whole = sx > 0
        tx, ty = sx * ARCH[0], ARCH[1]
        z = 4.18
        for i, h in enumerate((.30, .28, .30) if whole else (.30, .28)):
            b.add(name, "stone", rough((.56 - .03 * i, .62 - .03 * i, h - .012), .04, at(tx, ty, z + h / 2, rot(0, 0, sx * 4)), 60 + i + sx), 30)
            z += h
        if whole:
            b.add(name, "stone", rough((.64, .70, .11), .03, at(tx, ty, z + .05), 70), 30)
            b.add(name, "roof", turned(lathe([(.37, 0), (.20, .30), (.08, .62), (0, .88)], 4, turn=math.pi / 4), at(tx, ty, z + .09)), 25)
            b.add(name, "gold", turned(lathe([(0, -.07), (.05, 0), (0, .10)], 5), at(tx, ty, z + .97)), 25)
            for a in range(4):
                c, d = math.cos(a * math.pi / 2 + math.pi / 4), math.sin(a * math.pi / 2 + math.pi / 4)
                b.add(name, "stone", turned(lathe([(.07, 0), (.06, .13), (0, .28)], 4), at(tx + c * .39, ty + d * .39, z + .09)), 25)
        else:
            # broken off, and a briar has moved in
            b.add(name, "stone", rough((.30, .52, .24), .03, at(tx - .12, ty, z + .09, rot(0, 9, 5)), 71), 30)
            b.add(name, "stone", rough((.20, .22, .15), .03, at(tx + .12, ty - .10, z + .05, rot(0, -12, 20)), 72), 30)
            for path in ([(0, 0, 0), (-.10, .04, .30), (.02, .10, .58), (-.14, .06, .86)], [(.05, .05, 0), (.14, -.10, .22), (.08, -.24, .46)], [(-.06, 0, .1), (-.30, -.04, .34), (-.42, .06, .60)]):
                p = curve([(tx + x, ty + y_, z + .05 + zz) for x, y_, zz in path], 6)
                b.add(name, "briar", tube(p, [.055, .05, .045, .036, .025, 0], 5), 60)
                spikes(b, name, p, lambda i: (-.7 if i % 2 else .8, .3, .3), .13, .028, (1, 2, 3, 4))
        # voussoirs from the tower to the point of the arch
        way = curve([(sx * .86, ty, 4.62), (sx * .84, ty, 5.10), (sx * .56, ty, 5.56), (sx * .08, ty, 5.94)], 6)
        for i, (p, q) in enumerate(zip(way, way[1:])):
            m = [(p[k] + q[k]) / 2 for k in range(3)]
            tilt = math.degrees(math.atan2(q[0] - p[0], q[2] - p[2]))
            long = math.dist(p, q)
            b.add(name, "stone", rough((.33 + .04 * (i % 2), .46, long - .012), .045, at(*m, rot(0, tilt, 0)), 80 + i + (sx > 0) * 9), 30)
            if 0 < i:
                out = (sx * abs(q[2] - p[2]) / long, 0, abs(q[0] - p[0]) / long)
                b.add(name, "stone", tube([tuple(np.array(m) + np.array(out) * .12), tuple(np.array(m) + np.array(out) * .28 + (0, 0, .05)), tuple(np.array(m) + np.array(out) * .33 + (0, 0, .20))], [.10, .07, 0], 4), 25)
        # ivy over the shoulder of it
        p = curve([(sx * .98, -.12, 4.5), (sx * .84, .40, 4.9), (sx * .66, -.06, 5.3), (sx * .36, .38, 5.62)], 6)
        b.add(name, "vine", tube(p, [.05, .05, .045, .04, .035, .02], 4), 60)
        for i in range(1, 6):
            q = p[i]
            b.add(name, "leaf", lock([tuple(q), (q[0] + sx * .10, q[1] + (.12 if i % 2 else -.14), q[2] + .02), (q[0] + sx * .16, q[1] + (.16 if i % 2 else -.20), q[2] - .16)], .085, 2, .25, segs=4), 30)
    b.add("ArchLeft", "stone", rough((.36, .54, .42), .06, at(0, ARCH[1], 5.92), 99, taper=1.25), 30)
    b.add("ArchLeft", "stone", tube([(0, ARCH[1], 6.08), (0, ARCH[1], 6.22), (.02, ARCH[1], 6.44)], [.13, .10, 0], 5), 25)

    # ---- head: the keystone of some older arch, with a face cut into it
    s = Soft(True)
    s.box((0, -.66, 4.66), (.36, .30, .34), .10, .05)
    s.box((0, -.70, 4.92), (.45, .30, .13), .08, .08)
    s.bone((.03, -1.05, 4.74), (.44, -.92, 4.92), .12, .12, .03)
    s.bone((0, -1.02, 4.80), (0, -1.06, 4.52), .075, .10, .05)
    s.ball((.27, -.93, 4.50), (.13, .10, .12), .06)
    s.ball((.21, -1.02, 4.69), (.13, .13, .07), .03, rot(0, -22, 0), cut=True)
    b.add("Head", "face", s.mesh(.04, 500), 35)
    s = Soft()
    s.bone((0, -.42, 4.62), (0, .06, 4.10), .30, .40, .12)
    b.add("Head", "root", s.mesh(.07, 70), 50)
    for x_, l in ((0, .80), (.24, .62), (-.24, .66)):
        b.add("Head", "moss", lock([(x_, -.42, 4.98), (x_ * 1.3, -.18, 4.84), (x_ * 1.5, .02, 4.98 - l)], .19, 3, .4), 60)
    for sx in (1, -1):
        b.add("Head", "glow", turned(lathe([(0, -.05), (.075, -.02), (.075, .02), (0, .05)], 6), at(sx * .215, -.945, 4.675, rot(90, 0, 0))), 40)
        # moss brows and side locks
        b.add("Head", "moss", lock([(sx * .06, -1.10, 4.86), (sx * .32, -1.06, 5.02), (sx * .62, -.84, 5.02)], .115, 3, .6), 60)
        b.add("Head", "moss", lock([(sx * .40, -.72, 4.86), (sx * .48, -.72, 4.52), (sx * .40, -.80, 4.16)], .13, 3, .5), 60)
    s = Soft(True)
    s.box((0, -.76, 4.33), (.31, .24, .10), .06, .05)
    s.ball((0, -.98, 4.29), (.17, .12, .12), .05)
    b.add("Jaw", "face", s.mesh(.045, 130), 35)
    for i, (x_, l) in enumerate(((0, .74), (.14, .60), (-.15, .64), (.27, .44), (-.27, .40))):
        b.add("Jaw", "moss", lock([(x_, -.96 + abs(x_) * .3, 4.32), (x_ * 1.25, -1.09 + abs(x_) * .3, 4.30 - l * .5), (x_ * .9, -1.06, 4.30 - l)], .12, 3, .55), 60)

    # ---- hips: a knot of roots, a course of stone, and the portcullis that hung in the gate
    s = Soft(True)
    s.ball((0, .06, 2.12), (.78, .60, .40), .1)
    s.ball((.52, .02, 1.94), (.42, .44, .36), .15)
    b.add("LowerTorso", "root", s.mesh(.08, 170))
    for i in range(7):
        a = math.radians(-150 + 50 * i) if i < 6 else math.radians(170)
        b.add("LowerTorso", "stone", rough((.50, .22, .28), .045, at(.80 * math.sin(a), .05 + .60 * math.cos(a), 2.24, rot(0, 0, -math.degrees(a))), 110 + i), 30)
    for i in range(4):
        x_ = -.36 + .24 * i
        low = 1.14 + .09 * ((i * 2) % 3)
        b.add("Flap", "iron", tube([(x_, -.80, 2.28), (x_, -.84, low + .16), (x_, -.84, low)], [.042, .046, 0], 4), 25)
    for zz in (2.02, 1.74, 1.46):
        b.add("Flap", "iron", turned(box((.86, .06, .06)), at(0, -.845, zz)), 25)

    # ---- arms and legs
    for side, sx in (("Left", 1), ("Right", -1)):
        px, py = sx * SHOULDER[0], SHOULDER[1]
        arm, fore, hand = side + "UpperArm", side + "LowerArm", side + "Hand"
        # shoulder: a boss of stone with moss on it
        b.add(arm, "stone", rough((.86, .96, .60), .15, at(px + sx * .10, py, 4.06, rot(0, sx * 16, 0)), 130 + sx, .03), 35)
        b.add(arm, "stone", rough((.66, 1.00, .18), .05, at(px + sx * .22, py, 3.70, rot(0, sx * 16, 0)), 134 + sx, .02), 30)
        for k in range(3):
            a0 = k * math.tau / 3
            p = [(px + .19 * math.cos(a0 + t * 2.4), py + .19 * math.sin(a0 + t * 2.4), 3.95 - 1.5 * t) for t in (0, .2, .4, .6, .8, 1)]
            b.add(arm, "root", tube(p, [.22, .21, .19, .18, .19, .18], 5), 60)
        # forearm: roots that swallowed a buttress and widen to the fist
        s = Soft()
        s.bone((px, py, 2.62), (px, py, 1.30), .28, .42, .05)
        s.ball((px, py, 2.58), .31, .06)
        b.add(fore, "root", s.mesh(.08, 150))
        for i, (zz, w, h) in enumerate(((2.20, .72, .30), (1.88, .84, .31), (1.55, .96, .33))):
            b.add(fore, "stone", rough((w * .76, w, h - .015), .05, at(px + sx * .13, py, zz), 140 + i + sx * 5), 30)
        p = curve([(px - sx * .22, py - .24, 2.6), (px + sx * .12, py - .48, 2.2), (px + sx * .53, py - .1, 1.8), (px + sx * .08, py - .50, 1.34)], 6)
        b.add(fore, "briar", tube(p, [.05, .06, .06, .055, .05, .03], 5), 60)
        spikes(b, fore, p, lambda i: (sx * .7, -.8 if i % 2 else -.3, .2), .20, .04, (1, 2, 3, 4))
        # fist: a block of the wall held in root fingers
        b.add(hand, "stone", rough((.84, .92, .54), .13, at(px, py, .90), 150 + sx, .03), 35)
        for i, dy in enumerate((-.31, -.02, .27)):
            p = [(px + sx * .36, py + dy, 1.20), (px + sx * .52, py + dy, .92), (px + sx * .38, py + dy, .62), (px - sx * .06, py + dy * .9, .58)]
            b.add(hand, "root", tube(p, [.12, .14, .13, .07], 5), 50)
        b.add(hand, "root", tube([(px - sx * .14, py - .36, 1.20), (px - sx * .42, py - .52, .98), (px - sx * .18, py - .56, .72)], [.13, .13, .06], 5), 50)

        # leg: a bundle of roots on a column with its base
        lx = sx * HIP[0]
        s = Soft()
        s.bone((lx, 0, 1.88), (lx, -.02, 1.12), .38, .30, .08)
        b.add(side + "UpperLeg", "root", s.mesh(.08, 120))
        for a0 in (.4, 2.6, 4.7):
            p = [(lx + .30 * math.cos(a0 + t), .30 * math.sin(a0 + t), 1.98 - .95 * t) for t in (0, .35, .7, 1)]
            b.add(side + "UpperLeg", "root", tube(p, [.10, .13, .12, .08], 5), 60)
        b.add(side + "LowerLeg", "stone", rough((.62, .66, .20), .05, at(lx, -.02, 1.10), 160 + sx, .02), 30)
        b.add(side + "LowerLeg", "stone", turned(lathe([(.25, -.40), (.27, -.1), (.26, .28)], 8), at(lx, 0, .74)), 30)
        p = [(lx + sx * .27 * math.cos(1.2 + t * 3), .29 * math.sin(1.2 + t * 3), 1.12 - .78 * t) for t in (0, .33, .66, 1)]
        b.add(side + "LowerLeg", "root", tube(p, [.08, .10, .09, .07], 5), 60)
        b.add(side + "Foot", "stone", rough((.76, .84, .15), .04, at(lx, -.02, .33), 164 + sx, .02), 30)
        b.add(side + "Foot", "stone", rough((.90, 1.02, .24), .05, at(lx, -.05, .125), 166 + sx, 0), 30)
        for dx in (-.30, 0, .30):
            b.add(side + "Foot", "root", tube([(lx + dx * .8, -.30, .34), (lx + dx, -.60, .20), (lx + dx * 1.15, -.86, .045)], [.10, .11, .04], 5), 50)

    # ---- the briars folded on his back
    for key, (x_, y_, z_) in BRIARS.items():
        long = 2.35 if key == "1" else 1.75
        for n, sx in ((int(key), 1), (int(key) + 1, -1)):
            name = f"Briar{n}"
            wob = [(0, 0, 0), (.16, .16, -.18), (.30, .12, -.45), (.22, .20, -.72), (.36, .10, -1.0)] if key == "1" else [(0, 0, 0), (.20, .10, -.2), (.22, .16, -.5), (.34, .06, -.78), (.26, .10, -1.0)]
            p = curve([(sx * (x_ + dx * .9), y_ + dy, z_ + dz * long) for dx, dy, dz in wob], 9)
            b.add(name, "briar", tube(p, [.17, .165, .15, .135, .115, .095, .075, .05, 0], 6), 60)
            spikes(b, name, p, lambda i: (sx * (.9 if i % 2 else -.25), .75, .1), .36, .07, (1, 2, 3, 4, 5, 6))
            spikes(b, name, p, lambda i: (sx * .2, -.25 if i % 2 else 1, -.2), .22, .045, (2, 5, 7))
            q = p[3 if key == "1" else 4]
            twig = curve([tuple(q), (q[0] + sx * .22, q[1] + .12, q[2] - .22), (q[0] + sx * .26, q[1] + .04, q[2] - .62)], 5)
            b.add(name, "briar", tube(twig, [.09, .08, .065, .045, 0], 5), 60)
            spikes(b, name, twig, lambda i: (sx, .3, .1), .18, .035, (1, 2, 3))

    b.joint("Root", "HumanoidRootPart", "LowerTorso", (0, 0, 2.0))
    b.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    b.joint("Neck", "UpperTorso", "Head", NECK)
    b.joint("Jaw", "Head", "Jaw", JAW)
    b.joint("Flap", "LowerTorso", "Flap", (0, -.80, 2.26))
    for side, f in (("Left", lambda p: p), ("Right", flip)):
        for name, up, low, p in (("Shoulder", "UpperTorso", "UpperArm", SHOULDER), ("Elbow", "UpperArm", "LowerArm", ELBOW), ("Wrist", "LowerArm", "Hand", WRIST),
                                 ("Hip", "LowerTorso", "UpperLeg", HIP), ("Knee", "UpperLeg", "LowerLeg", KNEE), ("Ankle", "LowerLeg", "Foot", ANKLE)):
            b.joint(side + name, up if up.endswith("Torso") else side + up, side + low, f(p))
        b.joint("Chest" + side, "UpperTorso", "Chest" + side, f(HINGE))
        b.joint("Arch" + side, "UpperTorso", "Arch" + side, f(ARCH))
    b.joint("Heart", "UpperTorso", "Heart", HEART)
    b.joint("Bolt", "UpperTorso", "Bolt", BOLT)
    b.joint("HandLong", "UpperTorso", "HandLong", DIAL)
    b.joint("HandShort", "UpperTorso", "HandShort", DIAL)
    b.joint("Pods", "UpperTorso", "Pods", (0, .82, 2.76))
    for key, p in BRIARS.items():
        b.joint("Briar" + key, "UpperTorso", "Briar" + key, p)
        b.joint(f"Briar{int(key) + 1}", "UpperTorso", f"Briar{int(key) + 1}", flip(p))
    return b


def paint(c):
    P, N, x, y, z = c.P, c.N, np.abs(c.x), c.y, c.z
    out = np.zeros_like(P)
    top = N[:, 2]
    grain, cloud = noise(P, 9, 1), noise(P, 1.7, 2)

    def put(m, colour):
        w = c.mat(m)
        out[w] = colour[w] if np.ndim(colour) == 2 else colour
    # stone: warm, pale on worn edges, wet and dark low down, moss wherever rain would lie
    st = mix(STONE, STONE_DEEP, ramp(cloud, .46, .72) * .55 + ramp(-top, .2, 1) * .25)
    st = mix(st, STONE_PALE, ramp(grain, .52, .8) * .30 + c.edge * .55)
    crack = np.abs(noise(P, 2.6, 21) - .5)
    st = mix(st, MORTAR, ramp(-crack, -.014, -.003) * .55)
    wet = ramp(-z, -.8, 0) * .35
    st = mix(st, STONE_DEEP * .8, wet)
    moss = ramp(top + (noise(P, 3.2, 5) - .5) * 1.5, .50, .85)
    green = mix(MOSS, MOSS_DEEP, ramp(noise(P, 7, 6), .4, .7))
    green = mix(green, MOSS_PALE, ramp(grain, .6, .85) * .6)
    streak = ramp(noise(P * (4, 4, .7), 2, 7), .60, .76) * ramp(y, -.2, .8) * .6
    put("stone", mix(st, green, np.maximum(moss * .9, streak)))
    strands = noise(P * (6, 6, 1.0), 2.4, 9)
    rt = mix(ROOT, ROOT_DEEP, ramp(strands, .42, .62) * .75)
    rt = mix(rt, ROOT_PALE, c.edge * .4 + ramp(top, .4, 1) * .35)
    rt = mix(rt, green, ramp(top + (noise(P, 2.4, 8) - .5) * 1.8, .72, 1.1) * .8)
    put("root", rt)
    # light from the heart lies on the walls of its room
    put("hollow", mix(HOLLOW, EMBER * .7, ramp(-np.hypot(x, z - 3.3), -.55, -.1)))
    grid = noise(P * (5, 5, .8), 2.6, 10)
    wd = mix(WOOD, WOOD_DEEP, ramp(grid, .42, .64) * .7)
    plank = np.abs((x / .155) % 1 - .5)
    wd = mix(wd, WOOD_DEEP * .55, ramp(plank, .43, .48))
    put("door", mix(wd, rgb("94694A"), c.edge * .5))
    ir = mix(IRON, IRON_PALE, c.edge * .7 + ramp(grain, .55, .8) * .25)
    put("iron", mix(ir, RUST, ramp(noise(P, 4, 12), .56, .74) * .6))
    put("gold", mix(GOLD, rgb("7C5530"), ramp(cloud, .5, .8) * .5))
    put("grip", mix(rgb("6B3A3E"), rgb("33202A"), (np.sin((z + x) * 40) > .1) * .8))
    steel = mix(STEEL, STEEL_DEEP, ramp(noise(P * (1.5, 1, 2), 4, 6), .52, .72) * .5)
    put("steel", mix(steel, RUST, ramp(noise(P, 4, 13), .64, .8) * .5))
    put("blade", mix(rgb("2C3550"), rgb("8FA0BC"), c.edge * .9 + ramp(np.abs(N[:, 0]), .5, .9) * .3))
    put("roof", mix(mix(rgb("7A6E63"), rgb("4B443F"), (np.sin(z * 44) > .3) * .5), green, ramp(cloud, .5, .7) * .7))
    r = np.hypot(c.x - DIAL[0], z - DIAL[2])
    dial = mix(GLOW, EMBER, ramp(r, .16, .56))
    dial = mix(GLOW_PALE, dial, ramp(r, .02, .20))
    # leading of an old window
    a = np.arctan2(c.x, z - DIAL[2])
    lead = np.minimum(np.abs(np.sin(a * 6)) * r, np.abs(r - .27))
    put("dial", mix(dial, HOLLOW, ramp(-lead, -.026, -.012)))
    put("glow", mix(GLOW, GLOW_PALE, ramp(-np.hypot(x - .205, z - 4.685), -.06, -.015)))
    vein = np.abs(noise(P, 6, 14) - .5)
    put("ember", mix(mix(GLOW, EMBER, ramp(vein, .02, .12)), GLOW_PALE, ramp(-vein, -.035, -.008) * .9))
    put("moss", mix(mix(MOSS, MOSS_DEEP, ramp(noise(P * (5, 5, 1.2), 3, 15), .42, .64) * .8), MOSS_PALE, c.edge * .5 + ramp(-y, 1.0, 1.12) * .25))
    put("leaf", mix(mix(MOSS, MOSS_DEEP, ramp(grain, .4, .7) * .6), MOSS_PALE, c.edge * .6))
    put("vine", mix(MOSS_DEEP, ROOT, ramp(grain, .4, .7) * .6))
    put("pod", mix(mix(rgb("A9564B"), rgb("5E2C3C"), ramp(np.abs(np.sin(np.arctan2(c.x * 9, y - 1) * 3)), .3, .9) * .5), rgb("E3A25A"), ramp(-z, -2.42, -2.1) * .45))
    bri = mix(BRIAR, BRIAR_DEEP, ramp(strands, .42, .64) * .75)
    put("briar", mix(bri, rgb("9C5B50"), c.edge * .4))
    put("thorn", mix(THORN, rgb("B08A62"), ramp(grain, .5, .8) * .5))

    # the face is the same stone, older, with moss only on the crown and soot under the brow
    fc = mix(st, STONE_PALE, .18)
    fc = mix(fc, green, ramp(top + (noise(P, 4, 16) - .5), .55, .8) * ramp(z, 4.85, 4.98))
    socket = ((x - .21) / .135) ** 2 + ((z - 4.69 - (x - .21) * .2) / .10) ** 2
    fc = mix(fc, HOLLOW, ramp(-socket, -1.25, -.75) * (y < -.75))
    mouth = ramp(-np.abs(z - 4.43), -.045, -.02) * (y < -.7) * (x < .30)
    fc = mix(fc, HOLLOW, mouth * .8)
    put("face", fc)

    lit = c.mat("glow", "ember", "dial")
    dark = mix(np.array([.40, .34, .42]), np.ones(3), .15 + .85 * np.clip(c.ao, 0, 1) ** 1.2)
    return out * np.where(lit[:, None], 1, dark) * np.where(lit, 1, (.95 + .10 * top) * (.8 + .2 * np.clip(c.tight, 0, 1)))[:, None]
