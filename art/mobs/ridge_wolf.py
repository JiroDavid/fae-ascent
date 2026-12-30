"""The Ridge Wolf (docs/combat/CREATURES.md M3): a lean runner of the ridge. High shoulders, long thin legs, a ruff of big
locks that makes the front the large half, a narrow head carried under the line of the back, one ear torn.

    python3 art/mobs/pbr.py ridge_wolf [--fast]
    python3 art/mobs/stage.py ridge_wolf [--round N]

Blender space: x the wolf's left, -y its front, z up, the floor at 0."""
import numpy as np
from mathutils import Matrix, Vector

import parts_kit as K
from pbr import Creature, rgb
from shapes import Soft, at, lathe, rot, turned

SLATE, SADDLE, PALE = rgb(98, 104, 114), rgb(40, 44, 56), rgb(196, 192, 180)
NOSE, BONE, EARIN, AMBER = rgb(30, 30, 36), rgb(232, 222, 200), rgb(150, 116, 108), rgb(216, 150, 52)

HIPS, SPINE, NECK, HEAD, JAW = (0, 1.20, 2.50), (0, .25, 2.60), (0, -1.15, 2.78), (0, -2.02, 2.66), (0, -2.30, 2.46)
TAIL, TAIL2 = (0, 1.82, 2.62), (0, 2.75, 2.12)
F_TOP, F_KNEE, F_FOOT = (.46, -.92, 2.30), (.50, -.70, 1.38), (.50, -.98, .42)
B_TOP, B_KNEE, B_FOOT = (.42, 1.30, 2.26), (.52, .88, 1.46), (.52, 1.66, .80)
EYE = (.25, -2.52, 2.82)


def body_field():
    s = Soft(True)
    s.ball((0, .25, 2.60), (.44, .48, .46), .15)
    s.ball((0, 1.25, 2.52), (.50, .62, .52), .25)                      # hips
    s.limb((0, .25, 2.58), (0, 1.20, 2.56), .40, .44, .25)             # a tucked waist
    s.ball((.28, 1.35, 2.22), (.30, .46, .55), .18)                    # thigh
    return s


def chest_field():
    s = Soft(True)
    s.ball((0, -.62, 2.48), (.62, .86, .84), .2)                       # deep chest
    s.ball((0, .25, 2.60), (.44, .48, .46), .28)
    s.ball((0, -.80, 3.02), (.40, .60, .40), .25)                      # the high shoulders
    s.ball((.34, -.92, 2.52), (.28, .44, .66), .18)                    # shoulder blade
    s.ball(NECK, .50, .25)
    s.ball((0, -1.02, 2.66), (.66, .50, .78), .25)                     # the root of the ruff
    return s


def neck_field():
    s = Soft(True)
    s.ball(NECK, .48, .2)
    s.limb(NECK, (0, -2.02, 2.66), .46, .30, .22)
    s.limb((0, -1.20, 3.02), (0, -1.90, 2.86), .22, .14, .2)
    s.ball(HEAD, .30, .15)
    s.limb((0, -1.10, 2.86), (0, -1.62, 2.68), .62, .40, .2)           # the collar
    s.limb((0, -1.20, 2.36), (0, -1.70, 2.44), .30, .20, .2)
    return s


def head_field():
    s = Soft(True)
    s.ball((0, -2.22, 2.74), (.36, .40, .34), .1)                      # skull
    s.limb((0, -2.40, 2.70), (0, -3.22, 2.55), .245, .125, .14, .85)   # the long narrow muzzle
    s.limb((.10, -2.45, 2.60), (.07, -3.16, 2.50), .17, .10, .1)
    s.ball((.20, -2.22, 2.60), (.22, .32, .22), .12)                   # cheek
    s.limb((.08, -2.62, 2.90), (.30, -2.34, 3.00), .09, .08, .07)      # brow
    s.ball(EYE, (.09, .11, .065), .04, rot(0, -20, 30), cut=True)
    s.limb((.19, -2.50, 2.50), (.07, -3.18, 2.44), .035, .025, .05, cut=True)     # mouth line
    return s


def jaw_field():
    s = Soft(True)
    s.limb((0, -2.30, 2.44), (0, -3.08, 2.34), .165, .085, .1, .9)
    s.ball((.10, -2.34, 2.46), (.13, .24, .14), .1)
    return s


def limbs():
    out = {}
    s = out["FrontLeftUpper"] = Soft()
    s.limb((.46, -.94, 2.42), (.50, -.72, 1.78), .27, .17, .12, .75)
    s.limb((.50, -.72, 1.80), F_KNEE, .165, .115, .08, .85)
    s.ball(F_KNEE, .125, .05)
    s = out["FrontLeftLower"] = Soft()
    s.ball(F_KNEE, .12, .05)
    s.limb(F_KNEE, F_FOOT, .115, .088, .07, .85)
    s = out["FrontLeftFoot"] = Soft()
    s.ball(F_FOOT, .105, .05)
    s.limb(F_FOOT, (.50, -1.12, .18), .095, .11, .08)
    s.ball((.50, -1.17, .14), (.17, .24, .13), .08)
    for dx in (-.10, 0, .10):
        s.ball((.50 + dx, -1.34 + abs(dx) * .5, .10), (.065, .13, .095), .03)
    s = out["BackLeftUpper"] = Soft()
    s.limb((.40, 1.32, 2.42), (.48, 1.08, 1.92), .34, .24, .15, .7)
    s.limb((.48, 1.10, 1.95), B_KNEE, .22, .12, .12, .8)
    s.ball(B_KNEE, .13, .06)
    s = out["BackLeftLower"] = Soft()
    s.ball(B_KNEE, .125, .05)
    s.limb(B_KNEE, B_FOOT, .12, .08, .08, .8)
    s = out["BackLeftFoot"] = Soft()
    s.ball(B_FOOT, .095, .05)
    s.limb(B_FOOT, (.52, 1.46, .18), .08, .10, .08)
    s.ball((.52, 1.38, .13), (.15, .23, .12), .08)
    for dx in (-.09, 0, .09):
        s.ball((.52 + dx, 1.20 + abs(dx) * .5, .095), (.06, .125, .09), .03)
    return out


def clump(c, part, pts, width, thick=.42, teeth=.0, mat="ruff"):
    mid = Vector(pts[1])
    out = (mid - Vector((0, mid.y, 2.6))).normalized()
    c.mesh(part, mat, K.fur_clump(pts, width, thick, 9, tuple(out), teeth), 70)


def lock(c, part, a, b, c_, width, thick=.36):
    """A big lock with two small ones beside its tip, so the end is ragged."""
    clump(c, part, [a, b, c_], width * .86, thick, .22)
    a, b, c_ = Vector(a), Vector(b), Vector(c_)
    side = (c_ - a).cross(Vector((0, b.y, b.z)) - Vector((0, b.y, 2.6))).normalized()
    for sg, long in ((1, 1.02), (-1, .88)):
        off = side * sg * width * .34
        clump(c, part, [a.lerp(b, .5) + off * .3, b.lerp(c_, .35) + off, a.lerp(c_, long) + off * 1.3 + Vector((0, .06, -.05))], width * .46, .5)


def ruff(c):
    """Nine large locks round the neck and over the shoulders, all swept back."""
    lock(c, "Neck", (0, -1.74, 2.98), (0, -1.20, 3.40), (0, -.60, 3.46), .56)
    lock(c, "Chest", (0, -1.02, 3.22), (0, -.46, 3.50), (0, .24, 3.30), .50)
    for sx in (1, -1):
        lock(c, "Neck", (sx * .34, -1.64, 2.94), (sx * .68, -1.10, 3.10), (sx * .66, -.46, 3.04), .52)
        lock(c, "Neck", (sx * .40, -1.66, 2.58), (sx * .74, -1.22, 2.46), (sx * .72, -.62, 2.26), .52)
        lock(c, "Neck", (sx * .26, -1.66, 2.30), (sx * .56, -1.26, 1.98), (sx * .48, -.62, 1.84), .44)
    lock(c, "Neck", (0, -1.82, 2.34), (0, -1.60, 1.90), (0, -1.14, 1.68), .48)
    lock(c, "Body", (0, .84, 2.94), (0, 1.26, 3.04), (0, 1.74, 2.86), .24)


def creature():
    c = Creature("RidgeWolf", "ridge_wolf", (0, 0, 2.3), (0, -2.6, 2.8))
    c.dense = {"Head": 1.8, "Jaw": 1.4}
    c.flinch = ["Spine", "Neck"]
    for name, surface, colour in (("coat", "fur", SLATE), ("face", "shortfur", SLATE), ("leg", "shortfur", SLATE),
                                  ("ruff", "mane", SLATE), ("nose", "skin", NOSE), ("eye", "eye", AMBER),
                                  ("claw", "hoof", NOSE), ("fang", "bone", BONE), ("ear", "shortfur", SADDLE)):
        c.material(name, surface, colour)
    c.soft("Body", "coat", body_field(), 380, .055)
    c.soft("Chest", "coat", chest_field(), 560, .055)
    c.soft("Neck", "coat", neck_field(), 240, .05)
    c.soft("Head", "face", head_field(), 620, .028)
    c.soft("Jaw", "face", jaw_field(), 200, .03)
    ruff(c)

    nose = lathe([(0, -.07), (.085, -.045), (.10, .015), (0, .06)], 8)
    c.mesh("Head", "nose", turned(nose, at(0, -3.30, 2.56, rot(82))), 45)
    for sx in (1, -1):
        e = Vector((sx * (EYE[0] - .015), EYE[1], EYE[2]))
        c.mesh("Head", "eye", turned(K.eye(.048, 6), at(*e)), 60)
        lid = [e + Vector((sx * .034, t * .10, .030 * (1 - t * t) + t * .034 + .012)) for t in (-1, 0, 1)]
        c.mesh("Head", "ear", K.horn(lid, .026, .018, 4, 4, 1.0), 60)
        c.mesh("Head", "fang", K.horn([(sx * .085, -3.10, 2.47), (sx * .10, -3.13, 2.36), (sx * .09, -3.09, 2.29)], .038, 0, 5, 3, .9), 40)
        c.mesh("Jaw", "fang", K.horn([(sx * .065, -3.00, 2.39), (sx * .08, -3.02, 2.48), (sx * .075, -2.99, 2.54)], .03, 0, 5, 3, .9), 40)
        # a tuft on the cheek makes the narrow head a wedge
        clump(c, "Head", [(sx * .24, -2.36, 2.60), (sx * .50, -2.04, 2.54), (sx * .50, -1.66, 2.62)], .28, .35)
    # the ears: the left one whole, the right one torn short with a notch
    c.mesh("Head", "ear", K.ear((.20, -2.08, 2.96), (.40, -1.82, 3.40), .26, (.3, -1, .15), .55), 50)
    c.mesh("Head", "ear", K.ear((-.20, -2.08, 2.96), (-.32, -1.96, 3.20), .28, (-.3, -1, .15), .55), 50)
    c.mesh("Head", "ear", K.taper([(-.37, -1.97, 3.10), (-.49, -1.88, 3.32), (-.50, -1.82, 3.40)], [.09, .05, 0],
                                  [(-.5, 0), (0, -.2), (.5, 0), (0, .2)], (1, 0, 0)), 40)

    for part, field in limbs().items():
        upper, foot = "Upper" in part, "Foot" in part
        c.soft(part, "leg", field, 170 if upper else 170 if foot else 90, .028 if foot else .035)
    for part, x, y in (("FrontLeftFoot", .50, -1.45), ("BackLeftFoot", .52, 1.09)):
        for dx in (-.10, 0, .10):
            c.mesh(part, "claw", K.horn([(x + dx, y + abs(dx) * .5, .11), (x + dx, y - .07 + abs(dx) * .5, .08),
                                         (x + dx, y - .10 + abs(dx) * .5, .02)], .028, 0, 4, 3, 1.0), 40)
    # feathering behind the elbow and the thigh
    clump(c, "FrontLeftUpper", [(.50, -.72, 2.10), (.54, -.46, 1.80), (.53, -.40, 1.40)], .24, .32, mat="ruff")
    clump(c, "BackLeftUpper", [(.46, 1.62, 2.36), (.50, 1.78, 1.90), (.50, 1.60, 1.42)], .34, .34, mat="ruff")

    c.mesh("Tail", "coat", K.horn([(0, 1.70, 2.68), (0, 2.05, 2.66), (0, 2.45, 2.40), (0, 2.82, 2.08)], .17, .25, 8, 7, 1.0), 60)
    clump(c, "Tail", [(0, 1.95, 2.72), (0, 2.40, 2.64), (0, 2.95, 2.20)], .40, .5)
    clump(c, "Tail2", [(0, 2.62, 2.20), (0, 3.25, 1.66), (0, 4.00, 1.55)], .62, .75, .25)
    for sx in (1, -1):
        clump(c, "Tail2", [(sx * .12, 2.70, 2.10), (sx * .30, 3.10, 1.64), (sx * .22, 3.55, 1.34)], .30, .5)

    for side, sx in (("Left", 1), ("Right", -1)):
        if sx < 0:
            for end in ("Front", "Back"):
                for seg in ("Upper", "Lower", "Foot"):
                    c.mirrors[f"{end}Right{seg}"] = f"{end}Left{seg}"

    c.joint("Root", "HumanoidRootPart", "Body", HIPS)
    c.joint("Spine", "Body", "Chest", SPINE)
    c.joint("Neck", "Chest", "Neck", NECK)
    c.joint("Head", "Neck", "Head", HEAD)
    c.joint("Jaw", "Head", "Jaw", JAW)
    for sx, side in ((1, "Left"), (-1, "Right")):
        for end, under, pts in (("Front", "Chest", (F_TOP, F_KNEE, F_FOOT)), ("Back", "Body", (B_TOP, B_KNEE, B_FOOT))):
            parent = under
            for bone, p in zip(("Upper", "Lower", "Foot"), pts):
                name = end + side + bone
                c.joint(name, parent, name, (p[0] * sx, p[1], p[2]))
                parent = name
    c.joint("Tail", "Body", "Tail", TAIL)
    c.joint("Tail2", "Tail", "Tail2", TAIL2)

    c.blend = [("Body", "Chest", .25), ("Chest", "Neck", .35), ("Neck", "Head", .2)]
    c.flow = flow
    c.paint = paint
    return c


def flow(P, part, mat):
    if part.endswith(("Upper", "Lower", "Foot")):
        d = (0, .1, -1.0)
    elif part in ("Head", "Jaw"):
        d = (0, 1.0, -.15)
    else:
        d = (0, 1.0, -.45)
    out = np.tile(np.array(d, float), (len(P), 1))
    if part in ("Body", "Chest", "Neck"):
        out[:, 2] -= np.clip((np.abs(P[:, 0]) - .25) / .4, 0, 1) * .7
    return out


def paint(c):
    P, N = c.P, c.N
    x, y, z = c.x, c.y, c.z
    ax = np.abs(x)
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    n1 = c.noise(P, 1.8, 7, 3)
    n2 = c.noise(P, 6.0, 9, 2)
    grain = c.noise(P * np.array((9.0, 2.0, 6.0)), 1.0, 3, 2)
    j = (n1 - .5) * .35

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    torso = c.mat("coat", "ruff")
    # dark saddle from the nape to the tail, pale belly and throat
    lay(SADDLE, ramp(z + j * 1.3, 2.62, 3.04) * .95, torso)
    lay(PALE, ramp(-(z + j * 1.2), -2.34, -1.98) * .95, torso)
    lay(PALE, ramp(-(y + j), 1.35, 1.75) * ramp(-(z + j), -2.70, -2.35) * .9, torso)       # bib
    lay(rgb(150, 150, 148), ramp(grain, .62, .80) * .35, torso)
    lay(SADDLE, ramp(n1, .56, .80) * .35, torso)
    locks = c.mat("ruff")
    lay(SADDLE, c.tip * 1.6 * ramp(z, 2.3, 2.9), locks)
    lay(PALE, c.tip * 2.2 * ramp(-z, -2.4, -1.9), locks)
    tail = c.on("Tail", "Tail2")
    lay(SADDLE, ramp(y + j, 3.30, 3.70), tail)

    face = c.mat("face") & c.on("Head", "Jaw")
    lay(SADDLE, ramp(z + j * .5 + (y + 2.5) * .25, 2.82, 3.02) * .9, face)                   # forehead
    lay(PALE, ramp(-(z + j * .25 + (y + 2.6) * .10), -2.60, -2.48), face)                     # chin, lips and cheeks
    lay(rgb(26, 26, 32), ramp(-np.abs(z - 2.49 - (y + 2.5) * .085), -.045, -.018) * (y < -2.45), face)
    eye = np.sqrt(((y - EYE[1]) / .17) ** 2 + ((z - EYE[2] - (y - EYE[1]) * .3) / .09) ** 2)
    lay(rgb(22, 22, 30), ramp(-eye, -1.25, -.8), face)
    lay(SADDLE, ramp(-ax, -.10, -.04) * (z > 2.66) * (y < -2.6) * .7, face)                   # ridge of the nose

    ear = c.mat("ear") & c.on("Head") & (z > 2.95)
    lay(EARIN, ramp(-N[:, 1], .35, .75) * ramp(-z, -3.40, -3.15) * .85, ear)
    lay(rgb(24, 24, 30), ramp(z, 3.36, 3.52), ear & (x > 0))
    lay(rgb(188, 168, 160), ramp(-np.abs(z - 3.22), -.06, -.02), ear & (x < 0))               # the healed tear

    leg = c.mat("leg")
    lay(SADDLE, ramp(z + j, 1.9, 2.5) * .5, leg)
    lay(PALE, ramp(-(N[:, 0] * np.sign(x)), .2, .7) * .7 * ramp(-z, -2.1, -1.6), leg)        # inside of the legs
    lay(PALE, ramp(-(z + j * .7), -.75, -.40) * .75, leg)                                     # socks
    lay(rgb(70, 68, 66), ramp(-(z + (n1 - .5) * .8), -.45, -.10) * .6, leg)

    # old bites on the muzzle and the shoulder
    for a, b, side in (((-2.95, 2.74), (-2.70, 2.56), 1), ((-1.05, 2.95), (-.62, 2.45), -1), ((-.86, 2.98), (-.46, 2.50), -1)):
        a, b = np.array(a), np.array(b)
        q = np.stack([y, z + (n2 - .5) * .05], -1)
        h = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        d = np.linalg.norm(q - a - h[:, None] * (b - a), axis=-1)
        m = ramp(-d, -.04, -.015) * (x * side > .08)
        lay(rgb(168, 160, 158), m * .7)
        c.height[m > .3] = 0

    nose = c.mat("nose")
    lay(rgb(70, 70, 78), ramp(n2, .55, .75) * .4, nose)
    c.wet[nose] = .35
    eyes = c.mat("eye")
    pupil = np.sqrt(((y - EYE[1]) / .022) ** 2 + ((z - EYE[2]) / .042) ** 2)
    lay(rgb(12, 8, 6), ramp(-pupil, -1.3, -.9), eyes)
    c.wet[eyes] = .75
    fang = c.mat("fang")
    lay(rgb(170, 140, 100), ramp(-np.abs(z - 2.48), -.05, 0) * .8, fang)


CLOSE = (("head", (0, -2.6, 2.75), 55, 6, 2.4), ("head from the front", (0, -2.8, 2.7), 8, 4, 2.4), ("ruff and shoulders", (0, -1.1, 2.7), 66, 10, 3.4),
         ("hind quarters and tail", (0, 2.2, 2.0), 108, 8, 4.4), ("legs and paws", (.4, .2, .8), 70, 10, 3.8), ("from above", (0, 0, 2.6), 35, 52, 6.8))

POSES = {"standing": {}}
