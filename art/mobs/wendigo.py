"""Wild Wendigo of the Ruined Cloister: a starved thing under a deer's skull, arms down to its shins. From one antler hangs
the lantern of a climber who did not come back. In the fog it looks like somebody waiting: that is how it hunts.
Design units are the player's (hips turn at 2.0, floor at 0)."""
import math

import numpy as np

from kit import Body, mix, noise, ramp, rgb
from oni import _outward
from shapes import Soft, at, box, curve, join, lathe, lock, rot, sheet, tube, turned

SCALE, STAND, ATLAS = 1.7, 4.5, 1024
LITE = {"*": .42}
# the solver wants every limb straight front to back at rest
SHOULDER, ELBOW, WRIST, HAND = (.86, .08, 3.98), (.96, .08, 2.72), (.96, .08, 1.52), (.96, .08, 1.2)
HIP, KNEE, ANKLE = (.36, .05, 1.92), (.40, .05, 1.12), (.40, .05, .42)
WAIST, NECK, JAW = (0, .05, 2.3), (0, -.30, 4.18), (0, -.62, 4.40)
LAMP = (.98, -.86, 5.42)

HIDE, HIDE_DEEP, HIDE_PALE = rgb("6E6470"), rgb("37303F"), rgb("988C92")
BONE, BONE_DEEP, SOCKET = rgb("EFE4CB"), rgb("A08A6C"), rgb("1D1822")
MOSS, MOSS_DEEP, MOSS_TIP = rgb("4A5542"), rgb("2A302F"), rgb("7F8058")
RUST, RUST_DEEP, WRAP, WRAP_DEEP = rgb("93402F"), rgb("4E2229"), rgb("D8CBAE"), rgb("8C7A60")
ANTLER, ANTLER_DEEP = rgb("CDB48C"), rgb("5F4636")
IRON, GOLD, GLOW, ROPE = rgb("3C3A40"), rgb("C2944A"), rgb("FFC765"), rgb("BFA77C")


def flip(p):
    return (-p[0], p[1], p[2])


def shred(points, width, thick, ends=0, up=(0, -1, 0)):
    """A torn strip of cloth: tapers and ends ragged."""
    return lock(points, width, 4, thick, up=up)


def body():
    b = Body("Wendigo", SCALE)
    b.root, b.face = (0, 0, STAND / SCALE), (0, -1.0, 4.6)
    b.flinch = ["Waist", "Neck"]
    b.dense = {"Head": 1.5, "Jaw": 1.3, "Lamp": 1.6}

    # ---- a cage of ribs over nothing
    s = Soft(True)
    s.ball((0, .10, 3.52), (.66, .50, .62), .1)
    s.bone((.15, .26, 4.02), (.80, .14, 4.00), .30, .24, .2)
    s.ball((0, .36, 3.92), (.46, .40, .44), .2)
    s.bone((0, .16, 3.1), (0, .10, 2.35), .27, .25, .2)
    b.add("UpperTorso", "hide", s.mesh(.055, 300), 180)
    for i, z in enumerate((3.66, 3.42, 3.18, 2.95)):
        w = .665 - .045 * i - .03 * (i == 0)
        for sx in (1, -1):
            b.add("UpperTorso", "rib", tube(curve([(sx * .07, -.40 + .06 * i, z - .12), (sx * w * .72, -.33 + .05 * i, z - .06), (sx * w, .02, z + .05), (sx * w * .80, .44, z + .16)], 5), [.05, .066, .072, .066, .05], 5), 70)
    b.add("UpperTorso", "rib", tube([(0, -.42, 3.72), (0, -.40, 3.30), (0, -.28, 2.96)], [.07, .062, .03], 5), 60)

    # the mantle: three rows of moss and pelt, long at the back
    for a0, n, r, z, long, w, drop in ((0, 9, .70, 3.98, .95, .40, .75), (20, 8, .58, 4.16, .80, .38, .55), (0, 7, .44, 4.30, .62, .34, .35)):
        for i in range(n):
            a = math.radians(a0 + 360 * i / n)
            dx, dy = math.sin(a), math.cos(a)
            if dy < -.80 and r > .6:
                continue
            rear = max(0, dy)
            p = (dx * r * 1.05, .10 + dy * r * .75, z + .08 * rear)
            q = (dx * (r + .34) * 1.12, .10 + dy * (r + .30), z - drop * .40)
            e = (dx * (r + .46) * 1.10, .10 + dy * (r + .42 + .15 * rear), z - drop * .4 - long * (.55 + .55 * rear))
            b.add("UpperTorso", "moss", lock([p, q, e], w * (1.05 if i % 2 else .9), 4, .32, up=(dx, dy, .4), segs=3), 45)
    # a scarf wound round, one end over the shoulder
    ring = [(.47 * math.cos(math.tau * i / 9), -.06 + .44 * math.sin(math.tau * i / 9), 4.30 + .07 * math.sin(math.tau * i / 9 + .6)) for i in range(9)]
    b.add("UpperTorso", "scarf", tube(ring, .15, 5, closed=True), 50)
    b.add("UpperTorso", "scarf", lock([(-.34, -.36, 4.28), (-.52, -.66, 3.80), (-.40, -.62, 3.05)], .24, 4, .3, up=(0, -1, 0)), 40)

    # ---- hips and rags
    s = Soft(True)
    s.ball((0, .05, 2.12), (.42, .32, .30), .1)
    s.bone((.2, .06, 2.12), (.36, .04, 1.95), .26, .25, .1)
    b.add("LowerTorso", "hide", s.mesh(.06, 120), 180)
    ring = [(.50 * math.cos(math.tau * i / 10), .05 + .42 * math.sin(math.tau * i / 10), 2.26 - .04 * math.cos(math.tau * i / 5)) for i in range(10)]
    b.add("LowerTorso", "rope", tube(ring, .085, 5, closed=True), 60)
    for a, long, w in ((62, 1.05, .34), (100, 1.25, .36), (140, 1.15, .34), (180, 1.40, .40), (-140, 1.05, .34), (-100, 1.30, .36), (-62, .95, .34)):
        a = math.radians(a)
        dx, dy = math.sin(a), -math.cos(a)
        b.add("LowerTorso", "rag", lock([(dx * .42, .05 + dy * .34, 2.26), (dx * .66, .05 + dy * .58, 2.26 - long * .5), (dx * .70, .05 + dy * .68, 2.26 - long)], w, 4, .22, up=(dx, dy, 0), segs=3), 45)
    front = []
    for v, z in ((0, 2.26), (.4, 1.80), (.75, 1.34), (1, .92)):
        w = .26 + .03 * v
        front.append([(w * u, -.40 - .12 * math.sin(v * 2.2), z - (.16 * (abs(u * 2 - .6) % 1) if v == 1 else 0)) for u in (1, .5, 0, -.5, -1)])
    b.add("Flap", "rag", sheet(front, .05), 50)
    # small bones on the belt
    for x in (-.30, .26):
        b.add("LowerTorso", "bone", tube([(x, -.42, 2.22), (x * 1.08, -.50, 1.98), (x * 1.0, -.48, 1.80)], [.04, .06, .015], 5), 50)

    # ---- the skull
    s = Soft(True)
    s.ball((0, -.62, 4.74), (.36, .40, .32), .1)
    s.bone((0, -.85, 4.70), (0, -1.66, 4.36), .27, .15, .12)
    s.bone((.14, -.98, 4.86), (.33, -.70, 4.96), .10, .11, .06)
    s.bone((.20, -.92, 4.52), (.30, -.60, 4.54), .10, .10, .06)
    s.ball((.26, -.98, 4.72), (.135, .15, .115), .035, rot(0, -14, 0), cut=True)
    s.ball((.055, -1.76, 4.42), (.05, .16, .07), .02, cut=True)
    b.add("Head", "skull", s.mesh(.036, 560), 180)
    s = Soft(True)
    s.bone((0, -.50, 4.62), (0, -.18, 4.14), .24, .27, .1)
    b.add("Head", "hide", s.mesh(.06, 70), 180)
    for sx in (1, -1):
        b.add("Head", "eye", turned(lathe([(0, -.06), (.058, -.02), (.05, .03), (0, .06)], 6), at(sx * .235, -.985, 4.715, rot(0, sx * 50, 0))), 80)
        for i in range(4):
            y = -1.60 + .17 * i
            b.add("Head", "teeth", tube([(sx * (.105 + .02 * i), y, 4.27 + .055 * i), (sx * (.11 + .02 * i), y - .01, 4.12 + .06 * i)], [.045, 0], 4), 40)
        b.add("Head", "hide", lock([(sx * .30, -.52, 4.80), (sx * .62, -.40, 4.80), (sx * .92, -.28, 4.62)], .15, 3, .4, up=(0, -1, .4)), 50)

    # antlers: his right one whole and high, his left one lower, with the lamp on its first tine
    def antler(stem, tines, r):
        line = curve(stem, 8)
        n = len(line)
        b.add("Head", "antler", tube(line, [r * (1 - .80 * i / (n - 1)) if i < n - 1 else 0 for i in range(n)], 6), 60)
        for at_, tip, k in tines:
            p = line[at_]
            mid = tuple((p[j] + tip[j]) / 2 + (0, -.05, -.07)[j] for j in range(3))
            b.add("Head", "antler", tube([p, mid, tip], [r * k, r * k * .75, 0], 5), 60)
    antler([(-.20, -.58, 4.98), (-.50, -.42, 5.34), (-.96, -.28, 5.72), (-1.10, -.50, 6.24), (-.86, -.78, 6.66)],
           ((2, (-.44, -1.02, 5.64), .72), (3, (-1.30, -.90, 5.60), .62), (4, (-1.58, -.34, 6.16), .62), (5, (-1.52, -.62, 6.62), .5), (6, (-.62, -.42, 6.52), .42)), .115)
    antler([(.20, -.58, 4.98), (.50, -.40, 5.30), (.94, -.24, 5.60), (1.24, -.40, 5.96), (1.26, -.70, 6.24)],
           ((2, (.46, -1.00, 5.56), .72), (3, (.98, -.92, 5.42), .66), (4, (1.44, -.12, 6.20), .55), (5, (.98, -.52, 6.24), .45)), .115)
    # threads with charms on the whole one
    for p, long in (((-1.24, -.82, 5.58), .34), ((-1.50, -.36, 6.10), .44)):
        q = (p[0], p[1], p[2] - long)
        b.add("Head", "rope", tube([p, q], [.018, .018], 3), 60)
        b.add("Head", "bone", turned(lathe([(0, -.12), (.055, -.04), (.04, .05), (0, .08)], 5), at(*q)), 50)

    # the lamp
    x, y, z = LAMP
    b.add("Lamp", "rope", tube([(x, y, z), (x, y, z - .30)], [.02, .02], 4), 60)
    b.add("Lamp", "iron", turned(lathe([(0, .16), (.05, .13), (.18, .02), (.20, -.03), (.13, -.04)], 6), at(x, y, z - .42)), 25)
    b.add("Lamp", "glow", turned(lathe([(.115, -.04), (.135, -.16), (.115, -.30)], 6), at(x, y, z - .42)), 25)
    b.add("Lamp", "iron", turned(lathe([(.115, -.30), (.18, -.31), (.18, -.37), (0, -.40)], 6), at(x, y, z - .42)), 25)
    for i in range(3):
        a = math.tau * (i + .5) / 3
        b.add("Lamp", "iron", tube([(x + .15 * math.cos(a), y + .15 * math.sin(a), z - .45), (x + .15 * math.cos(a), y + .15 * math.sin(a), z - .74)], [.022, .022], 4), 60)

    s = Soft(True)
    s.bone((.20, -.62, 4.40), (.09, -1.46, 4.12), .085, .07, .05)
    s.bone((0, -1.40, 4.13), (0, -1.52, 4.13), .10, .085, .05)
    s.bone((.22, -.62, 4.40), (.24, -.56, 4.58), .08, .07, .05)
    b.add("Jaw", "skull", s.mesh(.04, 190), 180)
    for sx in (1, -1):
        for i in range(3):
            b.add("Jaw", "teeth", tube([(sx * (.085 + .022 * i), -1.48 + .19 * i, 4.17 + .05 * i), (sx * (.09 + .02 * i), -1.50 + .19 * i, 4.31 + .05 * i)], [.04, 0], 4), 40)

    # ---- arms: bone and wire, wrapped below the elbow
    for side, sx in (("Left", 1), ("Right", -1)):
        m = lambda p: (p[0] * sx, p[1], p[2])
        s = Soft()
        s.ball(m(SHOULDER), (.21, .22, .22), .1)
        s.bone(m(SHOULDER), m(ELBOW), .20, .125, .1)
        s.ball(m((.90, .06, 3.55)), (.18, .18, .30), .08)
        b.add(side + "UpperArm", "hide", s.mesh(.05, 130), 180)
        for z, long, w in ((4.18, .86, .40), (4.06, .74, .36)):
            k = 0 if z > 4.05 else 1
            b.add(side + "UpperArm", "moss", lock([(sx * .74, .10 + .16 * k, z), (sx * 1.16, .06 + .24 * k, z - .16), (sx * 1.26, .08 + .30 * k, z - long)], w, 4, .34, up=(sx, .3 * k, .4), segs=3), 45)
        s = Soft()
        s.ball(m(ELBOW), (.15, .17, .16), .05)
        s.bone(m((ELBOW[0], ELBOW[1], 2.62)), m((.98, .10, 2.10)), .16, .19, .08)
        s.bone(m((.98, .10, 2.10)), m(WRIST), .19, .13, .08)
        b.add(side + "LowerArm", "wrap", s.mesh(.05, 130), 180)
        b.add(side + "LowerArm", "wrap", lock([m((1.06, .16, 1.86)), m((1.18, .26, 1.60)), m((1.14, .30, 1.20))], .11, 3, .35, up=(sx, 0, 0)), 45)
        b.add(side + "LowerArm", "bone", tube([m((.96, .16, 2.66)), m((.98, .38, 2.86)), m((.98, .54, 3.14))], [.10, .075, 0], 5), 50)
        hx, hy, hz = HAND
        s = Soft()
        s.bone(m((hx, hy, WRIST[2] + .03)), m((hx, hy, hz + .16)), .125, .13, .06)
        s.box(m((hx, hy - .01, hz + .06)), (.10, .20, .18), .07, .07)
        for i in range(3):
            y = hy - .16 + .17 * i
            sp = (y - hy) * .55
            a, k, e = (hx + .02, y, hz - .05), (hx + .10, y + sp * .6, hz - .32), (hx - .02, y + sp * 1.2, hz - .54)
            s.bone(m(a), m(k), .068, .062, .03)
            s.bone(m(k), m(e), .062, .055, .02)
            b.add(side + "Hand", "claw", tube([m((e[0], e[1], e[2] + .08)), m((e[0] - .03, e[1] + sp * .2, e[2] - .14)), m((e[0] - .16, e[1] + sp * .4, e[2] - .42))], [.075, .058, 0], 5), 50)
        a, e = (hx - .04, hy - .18, hz + .08), (hx - .12, hy - .38, hz - .16)
        s.bone(m(a), m(e), .068, .056, .03)
        b.add(side + "Hand", "claw", tube([m((e[0], e[1], e[2] + .05)), m((e[0] - .10, e[1] - .06, e[2] - .32))], [.068, 0], 5), 50)
        b.add(side + "Hand", "hide", s.mesh(.036, 210), 180)

    # ---- legs of a deer that learned to stand
    for side, sx in (("Left", 1), ("Right", -1)):
        m = lambda p: (p[0] * sx, p[1], p[2])
        s = Soft()
        s.bone(m(HIP), m(KNEE), .26, .155, .1)
        s.ball(m((.40, .08, 1.62)), (.20, .22, .32), .08)
        b.add(side + "UpperLeg", "hide", s.mesh(.055, 110), 180)
        s = Soft()
        s.ball(m(KNEE), (.155, .165, .16), .05)
        s.bone(m(KNEE), m((.40, .12, .80)), .14, .13, .06)
        s.bone(m((.40, .12, .80)), m(ANKLE), .13, .095, .06)
        b.add(side + "LowerLeg", "hide", s.mesh(.05, 100), 180)
        for q, e in (((.40, .16, .90), (.44, .42, .56)), ((.48, .06, .84), (.62, .16, .50))):
            b.add(side + "LowerLeg", "moss", lock([m(q), m(tuple((u + v) / 2 + (0, .06, .02)[i] for i, (u, v) in enumerate(zip(q, e)))), m(e)], .17, 3, .4, up=(0, 1, 0)), 45)
        s = Soft().bone(m(ANKLE), m((.40, -.06, .22)), .11, .135, .05)
        b.add(side + "Foot", "hide", s.mesh(.045, 60), 180)
        for toe in (-1, 1):
            hoof = lathe([(0, .26), (.085, .26), (.135, .02), (.115, 0), (0, 0)], 7)
            from mathutils import Matrix
            b.add(side + "Foot", "hoof", turned(hoof, at(sx * (.40 + toe * .105), -.16, 0, rot(0, 0, sx * toe * -12) @ Matrix.Diagonal((.85, 1.9, 1, 1)))), 40)

    b.joint("Root", "HumanoidRootPart", "LowerTorso", (0, 0, 2.0))
    b.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    b.joint("Neck", "UpperTorso", "Head", NECK)
    b.joint("Jaw", "Head", "Jaw", JAW)
    b.joint("Lamp", "Head", "Lamp", LAMP)
    b.joint("Flap", "LowerTorso", "Flap", (0, -.40, 2.24))
    for side, f in (("Right", flip), ("Left", lambda p: p)):
        for name, up, low, p in (("Shoulder", "UpperTorso", "UpperArm", SHOULDER), ("Elbow", "UpperArm", "LowerArm", ELBOW), ("Wrist", "LowerArm", "Hand", WRIST),
                                 ("Hip", "LowerTorso", "UpperLeg", HIP), ("Knee", "UpperLeg", "LowerLeg", KNEE), ("Ankle", "LowerLeg", "Foot", ANKLE)):
            b.joint(side + name, up if up.endswith("Torso") else side + up, side + low, f(p))
    return b


def paint(c):
    P, N, x, y, z = c.P, c.N, np.abs(c.x), c.y, c.z
    out = np.zeros_like(P)
    top = N[:, 2]
    grain, cloud = noise(P, 9, 1), noise(P, 2.2, 2)

    def put(m, colour):
        w = c.mat(m)
        out[w] = colour[w] if np.ndim(colour) == 2 else colour
    hide = mix(HIDE, HIDE_DEEP, ramp(cloud, .45, .75) * .5 + ramp(-top, .2, 1) * .3)
    ribs = c.on("UpperTorso") * (N[:, 1] < -.05) * ramp(-z, -3.85, -3.6)
    hide = mix(hide, HIDE_PALE, ribs * ramp(c.edge, .05, .5) * .8 + ramp(-N[:, 1], .3, 1) * ribs * .35)
    hide = mix(hide, HIDE_DEEP, c.on("LeftHand", "RightHand", "LeftFoot", "RightFoot") * .75 + c.on("LeftLowerLeg", "RightLowerLeg") * ramp(-z, -1.0, -.5) * .6)
    put("hide", hide)
    skull = mix(BONE, BONE_DEEP, ramp(noise(P * (1.5, 1, 1.5), 3, 4), .5, .75) * .5 + ramp(-top, .3, 1) * .3)
    face = np.sqrt(((x - .25) / .15) ** 2 + ((y + .96) / .17) ** 2 + ((z - 4.72) / .135) ** 2)
    skull = mix(skull, SOCKET, ramp(-face, -1.18, -.92))
    skull = mix(skull, SOCKET, ramp(-np.hypot((x - .05) / .05, (z - 4.42) / .09), -1.2, -.85) * (y < -1.62))
    skull = mix(skull, BONE_DEEP * .6, ramp(-np.abs(x - .025 * np.sin(y * 40)), -.022, -.008) * (top > .3) * .7)
    # an old claw mark through the brow, painted over in rust: somebody worships it
    skull = mix(skull, RUST, ramp(-np.abs(np.abs(c.x + .02) - .10 - (z - 4.9) * .2), -.03, -.012) * (y > -1.25) * (y < -.82) * (top > .2) * .85)
    skull = mix(skull, RUST, ramp(-np.hypot(c.x, (y + 1.36)), -.075, -.055) * (top > .3) * .85)
    put("skull", skull)
    put("teeth", mix(BONE, BONE_DEEP, .25))
    put("claw", mix(BONE_DEEP * .8, BONE, ramp(-z, -.72, -.36)))
    put("rib", mix(HIDE_PALE, BONE, .35 + .5 * c.edge))
    put("bone", mix(BONE, BONE_DEEP, ramp(grain, .4, .8) * .6))
    r = np.sqrt((x - .2) ** 2 + (y + .58) ** 2 + (z - 4.98) ** 2)
    ant = mix(ANTLER_DEEP, ANTLER, ramp(r, .1, 1.1))
    ant = mix(ant, BONE, ramp(r, 1.25, 1.75) * .8)
    ant = mix(ant, ANTLER_DEEP, ramp(noise(P * (5, 5, 1.5), 3, 6), .55, .7) * .4)
    put("antler", mix(ant, MOSS, ramp(noise(P, 3, 14) + top * .25, .72, .86) * ramp(-r, -1.1, -.6) * .8))
    strand = noise(P * (4, 4, .9), 3, 8)
    deep = ramp(-z, -4.3, -3.2) * c.on("UpperTorso", "LeftUpperArm", "RightUpperArm")
    moss = mix(MOSS, MOSS_DEEP, ramp(strand, .45, .65) * .7)
    moss = mix(moss, MOSS_TIP, deep * ramp(-strand, -.55, -.35) * .65)
    moss = np.where(c.on("LeftLowerLeg", "RightLowerLeg")[:, None], mix(HIDE_DEEP, HIDE, ramp(strand, .5, .7) * .4), moss)
    put("moss", moss)
    weave = noise(P * (1.2, 1.2, 4), 4, 9)
    put("scarf", mix(RUST, RUST_DEEP, ramp(weave, .45, .7) * .6 + ramp(-z, -3.6, -3.0) * .4))
    rag = mix(rgb("5B4338"), rgb("2C2126"), ramp(-z, -1.9, -1.0) * .75 + ramp(weave, .5, .7) * .25)
    band = np.abs(z - 1.62 + .05 * np.sin(c.x * 20)) < .045
    put("rag", mix(rag, RUST, (band | (np.abs(z - 1.50) < .018)) * .8))
    turns = .5 + .5 * np.sin((z * 4.2 + np.arctan2(y, x - .96) * .35) * math.tau)
    put("wrap", mix(WRAP, WRAP_DEEP, ramp(turns, .72, .95) * .75 + ramp(cloud, .5, .75) * .35))
    put("rope", ROPE)
    put("iron", IRON)
    put("hoof", SOCKET * 1.35)
    put("glow", mix(GLOW, rgb("FFF0BE"), ramp(-np.abs(z - (LAMP[2] - .58)), -.12, -.03)))
    put("eye", mix(rgb("FFC765"), rgb("FFF3CF"), ramp(-N[:, 1], .4, .95)))

    hard = c.mat("rib", "skull", "antler", "claw", "bone", "iron", "teeth", "hoof")
    shine = c.mat("eye", "glow")
    dark = mix(np.array([.34, .28, .40]), np.ones(3), .16 + .84 * np.clip(c.ao, 0, 1) ** 1.25)
    lit = out * np.where(shine[:, None], 1, dark) * np.where(shine, 1, .93 + .13 * top)[:, None]
    return mix(lit, np.minimum(lit * 1.45 + .08, 1), c.edge * np.where(hard, .7, .28) * ~shine)
