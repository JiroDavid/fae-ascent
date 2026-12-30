"""The Bristle Boar (docs/combat/CREATURES.md M1) and the Redroot Boar (M2): one animal, one set of maps. The Bristle Boar
is an old tusker of the Elderwood, grizzled, muddy to the hocks and scarred. The Redroot Boar is the same animal with the
left side burst open by the red: ribs showing, roots over the shoulder, two feelers and one tusk grown into a hook.

    python3 art/mobs/boar_family.py [--fast] [--round N]     both models, the shared maps, FBX, rigs
    python3 art/mobs/stage.py bristle_boar --only sheet,close
    python3 art/mobs/boar_stage.py [--round N]               posed frames, from the clips of clips_boar.py

Blender space: x the boar's left, -y its front, z up, the floor at 0. Joint places stay near today's boar, so its clips
keep working."""
import copy
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402

if __name__ == "__main__" and "--" not in sys.argv:
    build.blender(os.path.abspath(__file__), sys.argv[1:])
    sys.exit()

import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import parts_kit as K  # noqa: E402
import pbr  # noqa: E402
from pbr import Creature, rgb  # noqa: E402
from shapes import Soft, at, curve, join, lathe, rot, turned  # noqa: E402

COAT, COAT_DARK, GRIZZLE = rgb(112, 84, 58), rgb(58, 42, 32), rgb(168, 148, 120)
BONE, IVORY, SNOUT, HOOF, MUD = rgb(236, 228, 212), rgb(214, 196, 156), rgb(92, 70, 66), rgb(46, 40, 36), rgb(78, 64, 46)
BARK, HUSK, EMBER_DEEP, PALE_SCAR = rgb(66, 40, 36), rgb(84, 50, 42), rgb(104, 24, 18), rgb(168, 124, 108)

HIPS, SPINE, NECK, HEAD, JAW, TAIL = (0, 1.35, 2.15), (0, .45, 2.35), (0, -1.05, 2.45), (0, -1.62, 2.40), (0, -1.95, 2.00), (0, 1.98, 2.50)
F_TOP, F_KNEE, F_FOOT = (.66, -.78, 1.85), (.70, -.52, 1.05), (.70, -.74, .40)
B_TOP, B_KNEE, B_FOOT = (.54, 1.40, 1.85), (.60, 1.10, 1.10), (.60, 1.52, .52)
FEELERS = ((.58, -.62, 3.38), (.66, .12, 3.08))
RED_OWN = {"RedChest": "Chest", "RedJaw": "Jaw", "Feeler1": "Feeler1", "Feeler2": "Feeler2"}
EYE_Y, EYE_Z = -2.22, 2.52
SIZE = 1.14


# ---------------------------------------------------------------- fields

def body_field():
    s = Soft(True)
    s.ball((0, .46, 2.34), (.72, .62, .76), .2)                        # round the spine joint
    s.ball((0, 1.00, 2.24), (.70, .80, .76), .3)                       # loin
    s.ball((0, .80, 1.94), (.68, .80, .58), .3)                        # belly
    s.ball((0, 1.52, 2.26), (.58, .62, .66), .3)                       # rump, narrow and sloping
    s.ball((.40, 1.42, 1.92), (.36, .50, .62), .18)                    # ham
    s.limb((.96, .90, 2.20), (.82, .55, 1.70), .10, .14, .3, cut=True)        # hollow of the flank
    return s


def chest_field(burst=False):
    s = Soft(True)
    s.ball((0, -.30, 2.24), (.90, .98, 1.02), .2)                      # ribs
    s.ball((0, .46, 2.34), (.72, .62, .76), .25)
    s.limb((0, -.92, 3.02), (0, -.12, 2.98), .50, .34, .42, .80)       # the hump of the shoulders
    s.ball((0, -.86, 2.22), (.78, .72, .90), .3)                       # brisket
    s.limb((.50, -.62, 2.82), (.76, -1.00, 2.10), .26, .36, .2, .7)    # shoulder blade
    s.limb((.76, -1.00, 2.10), (.70, -.62, 1.58), .36, .30, .18, .8)   # upper arm
    s.limb((1.14, -.20, 2.72), (1.10, -.40, 1.90), .09, .13, .22, cut=True)    # behind the shoulder
    s.ball(NECK, .80, .3)
    if not burst:
        return s
    # the red side: only the left flank is opened, so this one is not a mirror
    out = Soft(False)
    out.ops = [(lambda P, f=f: f(P * np.where(P[..., :1] < 0, (-1, 1, 1), (1, 1, 1))), k, cut) for f, k, cut in s.ops]
    out.low, out.high = s.low.copy(), s.high.copy()
    out.ball((1.00, -.30, 2.52), (.50, .52, .46), .08, rot(25, 20, 0), cut=True)       # the tear, ragged and slanting
    out.ball((.98, .16, 2.18), (.44, .46, .30), .08, rot(32, 10, 0), cut=True)
    out.limb((1.05, -.55, 2.85), (.90, -.85, 3.10), .14, .03, .08, cut=True)
    out.limb((1.05, .30, 2.05), (.90, .62, 1.80), .13, .03, .08, cut=True)
    out.limb((.30, -1.00, 3.20), (.50, -.20, 3.22), .17, .22, .14)                     # the knot the roots stand out of
    out.limb((.50, -.20, 3.22), (.60, .42, 2.86), .22, .10, .14)
    return out


def neck_field():
    s = Soft(True)
    s.ball(NECK, .78, .2)
    s.limb(NECK, (0, -1.68, 2.36), .76, .56, .25, .84)
    s.limb((0, -.95, 2.95), (0, -1.70, 2.78), .36, .22, .3, .8)        # crest muscle
    s.limb((0, -1.05, 1.92), (0, -1.75, 2.02), .40, .24, .3, .8)       # throat
    s.ball(HEAD, .54, .2)
    return s


def head_field():
    s = Soft(True)
    s.ball((0, -1.75, 2.42), (.54, .52, .55), .2)                      # skull
    s.ball((0, -3.10, 1.95), (.21, .16, .19), .12)                     # the rim the snout disc sits in
    s.limb((0, -1.82, 2.52), (0, -3.14, 1.98), .40, .21, .26, .80)     # the straight ridge of the face
    s.limb((.14, -1.95, 2.14), (.10, -3.10, 1.90), .30, .19, .2, .85)  # upper jaw
    s.ball((.28, -1.90, 2.14), (.32, .46, .40), .18)                   # jowl: the wedge is widest here
    s.limb((.24, -1.90, 2.78), (.38, -2.28, 2.68), .15, .11, .12)      # brow
    s.ball((.22, -2.80, 1.97), (.19, .28, .19), .12)                   # the swelling over the tusk root
    s.ball((.41, EYE_Y, EYE_Z), (.09, .13, .075), .05, rot(0, -15, 20), cut=True)
    s.limb((.44, -2.40, 2.36), (.30, -2.90, 2.10), .05, .035, .10, cut=True)    # groove of the face
    s.limb((.36, -2.10, 1.98), (.22, -3.10, 1.83), .04, .03, .06, cut=True)     # lip line
    return s


def jaw_field():
    s = Soft(True)
    s.limb((0, -1.92, 1.90), (0, -2.98, 1.70), .31, .14, .18, .95)
    s.ball((.18, -2.05, 1.90), (.20, .34, .22), .14)
    s.ball((0, -2.45, 1.74), (.22, .34, .19), .18)
    s.ball((0, -2.90, 1.72), (.15, .17, .14), .10)
    s.ball((.19, -2.74, 1.80), (.13, .22, .13), .10)                   # the lip the tusk grows out of
    return s


def limbs():
    out = {}
    s = out["FrontLeftUpper"] = Soft()
    s.limb((.66, -.80, 1.92), (.69, -.66, 1.48), .36, .25, .15, .75)
    s.limb((.69, -.66, 1.50), (.70, -.52, 1.04), .24, .15, .12, .8)
    s.ball((.70, -.52, 1.05), .16, .08)
    s = out["FrontLeftLower"] = Soft()
    s.ball(F_KNEE, .155, .06)
    s.limb(F_KNEE, F_FOOT, .15, .11, .08, .85)
    s.ball((.70, -.72, .50), (.135, .15, .14), .08)
    s = out["FrontLeftFoot"] = Soft()
    s.ball(F_FOOT, (.125, .135, .13), .05)
    s.limb(F_FOOT, (.70, -.86, .20), .12, .14, .08)
    s = out["BackLeftUpper"] = Soft()
    s.limb((.50, 1.42, 1.96), (.58, 1.22, 1.50), .42, .30, .2, .65)
    s.limb((.56, 1.55, 1.75), (.60, 1.16, 1.12), .28, .15, .18, .7)
    s.ball(B_KNEE, .165, .08)
    s = out["BackLeftLower"] = Soft()
    s.ball(B_KNEE, .16, .06)
    s.limb(B_KNEE, B_FOOT, .16, .11, .08, .8)
    s.limb((.60, 1.30, 1.06), (.60, 1.64, .66), .07, .06, .08)         # the hock's tendon
    s.ball(B_FOOT, (.13, .16, .14), .06)
    s = out["BackLeftFoot"] = Soft()
    s.ball(B_FOOT, (.12, .13, .13), .05)
    s.limb(B_FOOT, (.60, 1.38, .20), .115, .14, .08)
    return out


# ---------------------------------------------------------------- pieces

def top_of(field, x, y):
    """The height of the back at x, y."""
    z = np.linspace(4.6, 1.5, 500)
    P = np.stack([np.full_like(z, x), np.full_like(z, y), z], -1)
    inside = field.value(P) < 0
    return float(z[np.argmax(inside)]) if inside.any() else 2.0


def side_of(field, y, z):
    x = np.linspace(2.2, 0, 440)
    P = np.stack([x, np.full_like(x, y), np.full_like(x, z)], -1)
    return float(x[np.argmax(field.value(P) < 0)])


def spike(pts, width, thick):
    """One stiff lock: a diamond section to a point."""
    return K.taper(pts, [width, width * .68, 0], [(-.5, 0), (0, -thick / width), (.5, 0), (0, thick / width)], (1, 0, 0))


def bristle(c, part, field, y, x, long, lean, width, seed):
    """One lock of the crest, rooted in the hide and swept back."""
    rnd = np.random.default_rng(seed)
    z = top_of(field, x, y) - .11
    a = np.radians(lean + rnd.uniform(-9, 9))
    way = Vector((x * .5 + rnd.uniform(-.05, .05), np.sin(a), np.cos(a)))
    base = Vector((x, y, z))
    long *= rnd.uniform(.80, 1.18)
    pts = [base, base + way * long * .5 + Vector((0, -.03, .03)), base + way * long + Vector((0, .08, -.04))]
    c.mesh(part, "bristle", spike(pts, width, .085), 60, flow=lambda P, d=np.array(way.normalized()): np.tile(d, (len(P), 1)))


def lock_(c, part, a, b, width, thick=.07, mat="bristle"):
    a, b = Vector(a), Vector(b)
    mid = a.lerp(b, .5) + Vector((0, 0, .04))
    c.mesh(part, mat, spike([a, mid, b], width, thick), 60)


def toes(x, y):
    """A cloven hoof on the floor, toes towards -y."""
    out = []
    for sx in (1, -1):
        cx = x + sx * .082
        path = [(cx + sx * .01, y - .05, 0.0), (cx, y - .02, .09), (cx - sx * .025, y + .05, .25)]
        secs = [[(a * w, b * d) for a, b in K.circle(6)] for w, d in ((.085, .175), (.088, .150), (.070, .095))]
        out.append(K.loft(path, secs, up=(0, 1, 0)))
    return join(*out)


def lower_tusk(c, part, sx, hooked=False, broken=False):
    if hooked:
        pts = [(sx * .22, -2.66, 1.80), (sx * .58, -2.92, 1.78), (sx * 1.00, -3.12, 2.08), (sx * 1.10, -3.04, 2.60), (sx * .86, -2.86, 2.98), (sx * .66, -2.96, 3.02)]
        c.mesh(part, "tusk", K.horn(pts, .20, 0, 6, 11, .8), 50, flow=lambda P: np.tile((0, 0, 1.0), (len(P), 1)))
        return
    pts = [(sx * .16, -2.68, 1.82), (sx * .47, -2.94, 1.88), (sx * .66, -2.95, 2.18), (sx * .62, -2.78, 2.48), (sx * .50, -2.62, 2.60)]
    if broken:
        stub = [pts[0], pts[1], Vector(pts[1]).lerp(Vector(pts[2]), .35)]
        c.mesh(part, "tusk", K.horn(stub, .15, .12, 6, 4, .85), 40)
        for dx, dz, long in ((.05, .03, .20), (-.05, -.02, .11)):
            base = Vector(stub[2]) + Vector((dx * sx, 0, dz - .03))
            c.mesh(part, "tusk", spike([base, base + Vector((sx * .05, .01, long * .5)), base + Vector((sx * .08, .02, long))], .11, .07), 30)
    else:
        c.mesh(part, "tusk", K.horn(pts, .15, 0, 6, 8, .8), 50)


def jaw(c, part, red):
    c.soft(part, "face", jaw_field(), 210, .04)
    if red:
        lower_tusk(c, part, 1, hooked=True)
        lower_tusk(c, part, -1, broken=True)
    else:
        for sx in (1, -1):
            lower_tusk(c, part, sx)
    for sx in (1, -1):
        for y, z, long in ((-2.05, 1.86, .34), (-2.32, 1.74, .26)):
            lock_(c, part, (sx * .22, y, z + .04), (sx * .34, y + long * .9, z - long * .5), .14, .05, "coat")


def crest(c, part, field, rows, seed, red=False):
    for i, (y, long, lean, width) in enumerate(rows):
        for k in (0, 1):
            yy = y + k * .15
            bristle(c, part, field, yy, (-.08 if red else 0) + (.04 if k else -.03), long * (1 - .12 * k), lean + 6 * k, width, seed + i * 7 + k)
            for sx in (1, -1):
                if red and sx > 0 or (k and i % 2):
                    continue
                bristle(c, part, field, yy + .07, sx * .14, long * .62, lean + 14, width * .85, seed + 60 + i * 7 + k * 3 + (sx > 0))


def thorn(c, part, at_, way, long, r):
    at_, way = Vector(at_), Vector(way).normalized()
    c.mesh(part, "husk", spike([at_, at_ + way * long * .55 + Vector((0, .03, 0)), at_ + way * long], r, r * .7), 30)


def flake(c, part, base, along_, out, long, wide):
    """A plate of bark or husk that has lifted: rooted at base, its point standing off the body."""
    base, along_, out = Vector(base), Vector(along_).normalized(), Vector(out).normalized()
    mid = base + along_ * long * .55 + out * long * .16
    tip = base + along_ * long + out * long * .48
    side = along_.cross(out).normalized()
    pts = [base, mid, tip]
    c.mesh(part, "husk", K.loft(pts, [[(-wide, 0), (0, .05), (wide, 0), (0, -.02)], [(-wide * .8, .02), (0, .07), (wide * .75, -.01), (0, -.01)], [(0, 0)]], up=tuple(out)), 30)


def red_growth(c, field):
    """The side has burst as a seed husk does: plates of bark stand open round a dark hollow and braided roots grow out of it."""
    part = "RedChest"
    centre = Vector((0, -.12, 2.38))
    rim = ((.88, -.80, 2.62), (.86, -.58, 2.98), (.90, -.16, 3.04), (.86, .28, 2.76), (.84, .58, 2.38),
           (.84, .44, 1.96), (.84, .04, 1.78), (.82, -.46, 1.86), (.86, -.78, 2.20))
    for i, (x, y, z) in enumerate(rim):
        x = side_of(field, y, z) - .05
        base = Vector((x, y, z))
        away = base - Vector((x, centre.y, centre.z))
        flake(c, part, base - away.normalized() * .05, away, (1, 0, .15), .34 + .14 * ((i * 5) % 3) / 2, .16 + .03 * (i % 2))
    runs = (
        ([(.55, -.50, 2.20), (.98, -.82, 2.20), (.98, -1.02, 1.90), (.70, -1.06, 1.62)], .13, .035, 2),
        ([(.55, .25, 2.30), (.98, .52, 2.30), (.90, .78, 2.02), (.66, .98, 1.86)], .14, .035, 5),
        ([(.56, -.30, 2.80), (.80, -.44, 3.26), (.34, -.60, 3.52), (-.14, -.56, 3.50), (-.56, -.32, 3.04)], .16, .03, 7),
        ([(.60, -.55, 1.86), (.92, -.10, 1.66), (.86, .40, 1.78), (.62, .72, 1.66)], .10, .03, 9),
    )
    for pts, r, tip, seed in runs:
        c.mesh(part, "root", K.twisted_root(pts, r, tip, 2, 1.7, seed, 11, 4), 45, flow=lambda P: np.tile((0, 1.0, 0), (len(P), 1)))
    for i, (part, pts, base) in enumerate((
            ("Feeler1", [FEELERS[0], (.90, -.78, 3.95), (.84, -1.00, 4.60), (.66, -1.34, 5.14), (.58, -1.74, 5.24), (.56, -1.94, 4.90)], .26),
            ("Feeler2", [FEELERS[1], (1.02, .42, 3.70), (1.14, .54, 4.20), (1.00, .40, 4.62), (.92, .08, 4.62)], .22))):
        start = Vector(pts[0])
        low = [start + Vector((-.12, 0, -.34))] + [Vector(p) for p in pts]
        c.mesh(part, "root", K.twisted_root(low, base * 1.05, .07, 3, 1.9 - .3 * i, 11 + i, 13, 4), 45,
               flow=lambda P: np.tile((0, 0, 1.0), (len(P), 1)))
        path = [Vector(p) for p in curve(pts, 12)]
        for k, j in enumerate((2, 4, 6, 8)):
            d = (path[j + 1] - path[j - 1]).normalized()
            out = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized()
            out = Matrix.Rotation(k * 2.2 + i, 3, d) @ out
            r = base * (1 - j / 14)
            thorn(c, part, path[j] + out * r * .6, out * .8 + d * .5, .24 - .02 * k, .07)
        for j in (3, 7):
            d = (path[j + 1] - path[j - 1]).normalized()
            out = Vector((1, 0, 0)) - d * d.x
            flake(c, part, path[j] + out.normalized() * base * (.55 - .03 * j), d, out, .34, .09)
        # the tip splits in two
        end, d = path[-1], (path[-1] - path[-2]).normalized()
        side = d.cross(Vector((1, 0, 0))).normalized()
        for sg, long in ((1, .34), (-1, .22)):
            thorn(c, part, end - d * .10, d + side * sg * .55, long, .07)


def family():
    c = Creature("WildBoar", "wild_boar", (0, 0, 2.2), (0, -2.3, 2.4))
    c.dense = {"Head": 1.5, "Jaw": 1.25, "RedJaw": 1.25, "Feeler1": .8, "Feeler2": .8}
    c.flinch = ["Spine", "Neck"]
    for name, surface, colour in (("coat", "fur", COAT), ("face", "shortfur", COAT), ("leg", "shortfur", COAT_DARK), ("bristle", "mane", COAT_DARK),
                                  ("hoof", "hoof", HOOF), ("tusk", "bone", IVORY), ("snout", "skin", SNOUT), ("eye", "eye", rgb(30, 14, 8)),
                                  ("lid", "skin", rgb(48, 34, 30)), ("root", "wood", BARK), ("husk", "wood", HUSK)):
        c.material(name, surface, colour)

    c.soft("Body", "coat", body_field(), 340, .06)
    c.soft("Chest", "coat", chest_field(), 620, .06)
    red = chest_field(True)
    c.soft("RedChest", "coat", red, 540, .055)
    c.soft("Neck", "coat", neck_field(), 210, .055)
    c.soft("Head", "face", head_field(), 520, .035)

    for sx in (1, -1):
        e = Vector((sx * (side_of(head_field(), EYE_Y, EYE_Z) - .012), EYE_Y, EYE_Z))
        c.mesh("Head", "eye", turned(K.eye(.06, 5), at(*e)), 60)
        for up, r in ((1, .040), (-1, .024)):
            arc = [e + Vector((sx * (.035 - abs(t) * .03), t * .095, up * (1 - t * t) * .050 - t * .012)) for t in (-1, 0, 1)]
            c.mesh("Head", "lid", K.horn(arc, r * .75, r * .5, 4, 4, 1.0), 60)
        # upright, pointed ears
        c.mesh("Head", "face", K.ear((sx * .34, -1.66, 2.86), (sx * .72, -1.42, 3.46), .46, (sx * .45, -1, .1), .5, 4), 50)
        # whetters: the short upper tusks
        c.mesh("Head", "tusk", K.horn([(sx * .20, -2.86, 1.98), (sx * .42, -3.00, 2.03), (sx * .50, -2.95, 2.20)], .10, 0, 5, 4, .85), 45)
        # cheek whiskers, the mantle of an old boar
        lock_(c, "Head", (sx * .44, -1.90, 2.22), (sx * .66, -1.40, 2.02), .20, .06, "coat")
        lock_(c, "Head", (sx * .38, -2.00, 2.02), (sx * .50, -1.55, 1.74), .18, .06, "coat")
    disc = lathe([(0, -.10), (.19, -.08), (.228, -.02), (.21, .045), (0, .07)], 10)
    c.mesh("Head", "snout", turned(disc, at(0, -3.35, 1.935, rot(68)) @ Matrix.Diagonal((1.02, .96, 1, 1))), 40)
    nf = head_field()
    for y, long, lean, width in ((-2.04, .32, 40, .12), (-1.90, .42, 40, .15), (-1.74, .50, 40, .17)):
        bristle(c, "Head", nf, y, 0.0, long, lean, width, int(-y * 100))
    for sx in (1, -1):
        bristle(c, "Head", nf, -1.66, sx * .18, .34, 46, .2, 7 + sx)

    jaw(c, "Jaw", False)
    jaw(c, "RedJaw", True)

    crest(c, "Neck", neck_field(), ((-1.45, .60, 40, .22), (-1.12, .72, 42, .24)), 100)
    crest(c, "Chest", chest_field(), ((-.82, .82, 46, .26), (-.50, .78, 50, .26), (-.18, .68, 55, .24), (.14, .54, 60, .22)), 200)
    crest(c, "RedChest", red, ((-.82, .66, 46, .22), (-.50, .52, 52, .2), (.14, .42, 62, .18)), 200, red=True)
    crest(c, "Body", body_field(), ((.62, .44, 62, .2), (.98, .30, 66, .16)), 300)
    red_growth(c, red)

    for part, field in limbs().items():
        upper, lower = "Upper" in part, "Lower" in part
        c.soft(part, "leg", field, 150 if upper else 90 if lower else 44, .04)
    c.mesh("FrontLeftFoot", "hoof", toes(.70, -.90), 40)
    c.mesh("BackLeftFoot", "hoof", toes(.60, 1.34), 40)
    for part, x, y in (("FrontLeftFoot", .70, -.66), ("BackLeftFoot", .60, 1.60)):
        for dx in (-.07, .07):
            c.mesh(part, "hoof", spike([(x + dx, y - .03, .34), (x + dx * 1.2, y + .04, .29), (x + dx * 1.3, y + .05, .23)], .065, .045), 40)

    c.mesh("Tail", "coat", K.horn([(0, 1.74, 2.46), (0, 1.98, 2.52), (0, 2.24, 2.42), (0, 2.34, 2.08), (0, 2.33, 1.74)], .115, .045, 6, 7, 1.0), 60)
    for dx, long in ((0, .62), (.07, .46), (-.07, .46)):
        lock_(c, "Tail", (dx * .5, 2.33, 1.86), (dx * 1.6, 2.38, 1.86 - long), .15, .12)

    c.blend = [("Body", "Chest", .25), ("Chest", "Neck", .35), ("Neck", "Head", .2)]
    c.flow = flow
    c.paint = paint
    return c


def joints(c, red):
    out = Creature("RedrootBoar" if red else "BristleBoar", "redroot_boar" if red else "bristle_boar", c.root, c.face)
    out.flinch = list(c.flinch)
    out.joint("Root", "HumanoidRootPart", "Body", HIPS)
    out.joint("Spine", "Body", "Chest", SPINE)
    out.joint("Neck", "Chest", "Neck", NECK)
    out.joint("Head", "Neck", "Head", HEAD)
    out.joint("Jaw", "Head", "Jaw", JAW)
    for sx, side in ((1, "Left"), (-1, "Right")):
        m = lambda p: (p[0] * sx, p[1], p[2])
        for end, under, pts in (("Front", "Chest", (F_TOP, F_KNEE, F_FOOT)), ("Back", "Body", (B_TOP, B_KNEE, B_FOOT))):
            n = end + side
            out.joint(n + "Upper", under, n + "Upper", m(pts[0]))
            out.joint(n + "Lower", n + "Upper", n + "Lower", m(pts[1]))
            out.joint(n + "Foot", n + "Lower", n + "Foot", m(pts[2]))
    out.joint("Tail", "Body", "Tail", TAIL)
    if red:
        for i, p in enumerate(FEELERS):
            out.joint(f"Feeler{i + 1}", "Chest", f"Feeler{i + 1}", p)
    return out


# ---------------------------------------------------------------- colour

def flow(P, part, mat):
    n = len(P)
    if part.endswith(("Upper", "Lower", "Foot")):
        d = (0, .1, -1.0)
    elif part in ("Head", "Jaw", "RedJaw"):
        d = (0, 1.0, -.2)
    elif part == "Tail":
        d = (0, .2, -1.0)
    else:
        d = (0, 1.0, -.5)
    out = np.tile(np.array(d, float), (n, 1))
    if part in ("Body", "Chest", "RedChest", "Neck"):
        out[:, 2] -= np.clip((np.abs(P[:, 0]) - .35) / .5, 0, 1) * .7
    return out


def paint(c):
    P, N = c.P, c.N
    x, y, z = c.x, c.y, c.z
    ax = np.abs(x)
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    n1 = c.noise(P, 1.7, 31, 3)
    n2 = c.noise(P, 5.5, 5, 2)
    grain = c.noise(P * np.array((9.0, 2.2, 6.0)), 1.0, 13, 2)
    j = (n1 - .5) * .5

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    coat = c.mat("coat", "face")
    lay(COAT_DARK, ramp(z + j * 1.2 + (y - .2) * .12, 2.38, 2.95) * .95, coat)                       # the black saddle
    mantle = np.exp(-(((y + .75) / .65) ** 2 + ((z - 2.55) / .55) ** 2))
    lay(GRIZZLE, mantle * ramp(c.noise(P * np.array((7.0, 2.0, 7.0)), 1.0, 41, 2), .46, .68) * .8, coat)     # grey guard hair over the shoulders
    lay(rgb(48, 34, 26), ramp(y + j * .8, .9, 1.6) * .55, coat)                   # darker quarters
    lay(COAT_DARK, ramp(-(z + j), -1.85, -1.45) * .75, coat)                       # and under the belly
    lay(GRIZZLE, ramp(grain, .66, .82) * .35 * ramp(z, 1.7, 2.3), coat)                                # an old boar goes grey in streaks
    lay(rgb(84, 56, 38), ramp(n1, .55, .80) * .35, coat)

    face = c.mat("face") & c.on("Head", "Jaw", "RedJaw")
    lay(COAT_DARK, ramp(-(y + j * .4), 2.05, 2.55) * .7, face)                     # the muzzle is nearly black
    lay(GRIZZLE, ramp(-np.abs(z - 2.06 - (y + 2.2) * .20 + j * .3), -.20, -.05) * ramp(y, -2.85, -2.5) * ramp(-y, 1.7, 2.0) * .75, face)   # the pale cheek stripe
    lay(rgb(34, 24, 20), ramp(-np.sqrt(((y - EYE_Y) / .20) ** 2 + ((z - EYE_Z) / .13) ** 2), -1.2, -.7) * .85, face)
    lay(rgb(36, 26, 24), ramp(-np.abs(z - (1.98 + (y + 2.1) * .15)), -.05, -.02) * (y < -2.15), face)        # mouth
    inner = c.mat("face") & c.on("Head") & (ax > .36) & (z > 2.95)
    lay(rgb(120, 86, 76), ramp(-N[:, 1], .3, .8) * .8, inner)
    lay(rgb(36, 26, 22), ramp(z, 3.20, 3.40), inner)

    snout = c.mat("snout")
    hole = np.sqrt(((ax - .095) / .055) ** 2 + ((z - 1.935) / .085) ** 2)
    lay(rgb(14, 8, 8), ramp(-hole, -1.2, -.8) * (y < -3.36), snout)
    lay(rgb(128, 100, 92), ramp(n2, .55, .75) * .5, snout)
    lay(rgb(54, 40, 38), .25, snout)
    c.height[snout] = 0
    c.wet[snout] = .3

    crest_ = c.mat("bristle")
    lay(rgb(38, 28, 22), ramp(n1, .4, .65) * .6, crest_)
    lay(COAT, ramp(-c.tip, -.05, 0) * ramp(-z, -3.2, -2.7) * .6, crest_)
    lay(GRIZZLE, c.tip * 3.0 + ramp(z, 3.55, 4.05) * .45 + ramp(grain, .66, .80) * .4, crest_)    # pale split tips

    # healed wounds: a pale ridge and no hair
    def scar(a, b, side, wide=.028, only=True):
        a, b = np.array(a), np.array(b)
        q = np.stack([y, z + (n2 - .5) * .06], -1)
        h = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        d = np.linalg.norm(q - a - h[:, None] * (b - a), axis=-1)
        m = ramp(-d, -wide * 1.6, -wide * .6) * (x * side > .25) * only
        lay(PALE_SCAR, m * .85)
        c.height[m > .3] = .0
    for dy in (0, .17, .34):
        scar((-.70 + dy, 2.55), (-.30 + dy, 1.96), -1, only=c.on("Chest", "RedChest"))
    scar((-1.45, 2.60), (-1.20, 2.20), 1, .022, c.on("Neck"))

    leg = c.mat("leg")
    lay(COAT, ramp(z + j, 1.1, 1.8) * .85, leg)
    lay(rgb(34, 26, 22), ramp(-(z + j * .5), -.95, -.45) * .7, leg)

    # mud to the hocks, the belly and the snout
    mud = ramp(-(z + (n1 - .5) * 1.1), -1.45, -.75) * c.mat("leg", "hoof", "coat", "bristle") + ramp(-(y + j), 2.9, 3.15) * ramp(-z, -2.05, -1.8) * c.mat("face")
    mud = np.clip(mud, 0, 1) * ramp(n2, .28, .55)
    lay(MUD, mud * .9)
    c.wet[:] = np.maximum(c.wet, mud * .35)
    dried = ramp(-(z + (n1 - .5) * 1.4), -1.95, -1.35) * ramp(z, .65, 1.0) * ramp(n2, .42, .66) * c.mat("leg", "coat")
    lay(rgb(140, 120, 92), dried * .7)
    c.wet[c.mat("eye")] = .75
    c.wet[c.mat("lid")] = .35

    hoof = c.mat("hoof")
    lay(rgb(104, 90, 70), ramp(n2, .55, .8) * .4, hoof)

    tusk = c.mat("tusk")
    root = np.minimum(np.abs(z - 1.83), np.abs(y + 2.75))
    lay(rgb(150, 108, 62), ramp(-root, -.42, -.05) * .85 + ramp(n1, .55, .75) * .3, tusk)          # stained at the gum
    lay(BONE, ramp(z, 2.32, 2.55) * .8, tusk)
    lay(rgb(92, 70, 46), ramp(c.noise(P * np.array((30.0, 30.0, 3.0)), 1.0, 71, 1), .66, .80) * .6, tusk)     # cracks along it
    lay(BARK, ramp(z, 2.5, 3.0) * .3, tusk & c.on("RedJaw"))

    # the rot: the hide round the burst has turned to bark, dry and grooved, and only the gaps are red
    red = c.on("RedChest")
    hole_d = np.sqrt(((y + .15) / .85) ** 2 + ((z - 2.40 + y * .25) / .70) ** 2) + (n1 - .5) * .35
    stain = ramp(-(hole_d + (n1 - .5) * .7), -1.45, -1.0) * (x > .2) * red * c.mat("coat")
    lay(BARK, stain * .9)
    cavity = c.mat("coat") & red & (x > .2) & (hole_d < .86)
    humped = c.mat("coat") & red & (x > -.05) & (z + j > 3.10)
    lay(BARK, ramp(z + j * 1.4, 3.05, 3.30) * .95, humped)
    barked = (stain > .5) | humped
    furrow = c.noise(P * np.array((8.0, 2.6, 5.0)), 1.0, 57, 2)
    lay(rgb(26, 14, 14), ramp(furrow, .50, .66) * .9, barked)
    lay(rgb(112, 80, 66), ramp(furrow, .24, .38) * 0 + ramp(-furrow, -.38, -.24) * .45, barked)
    lay(rgb(18, 9, 10), ramp(-hole_d, -.95, -.62), cavity)
    deep = np.sqrt((y + .12) ** 2 + (z - 2.34) ** 2) + (n2 - .5) * .18
    lay(EMBER_DEEP, ramp(-deep, -.34, -.10) * .85, cavity)
    c.wet[barked] = .04
    c.wet[cavity] = .12
    c.height[cavity] *= .2
    # dark runners creeping out under the coat
    vein = np.abs(c.noise(P, 2.6, 88, 3) - .5)
    creep = ramp(-vein, -.035, -.012) * ramp(-hole_d, -2.1, -1.0) * (x > .1) * red * c.mat("coat")
    lay(rgb(60, 26, 28), creep * .85)
    plant = c.mat("root", "husk")
    grain = c.noise(P * np.array((11.0, 11.0, 3.0)), 1.0, 23, 2)
    lay(rgb(28, 16, 15), ramp(grain, .50, .66) * .85, plant)
    lay(rgb(108, 78, 64), ramp(-grain, -.40, -.26) * .5, plant)
    lay(rgb(52, 22, 30), ramp(n1, .45, .65) * .55, plant)
    lay(EMBER_DEEP, ramp(.62 - c.ao, 0, .28) * .8, plant)
    c.wet[plant] = .08


# what the stage looks at close
CLOSE = (("head", (0, -2.4, 2.4), 52, 6, 2.9), ("head from the front", (0, -2.6, 2.3), 6, 4, 2.8), ("shoulder and crest", (.3, -.5, 2.8), 66, 8, 3.6),
         ("hind quarters", (.3, 1.4, 1.9), 118, 8, 3.8), ("legs and feet", (.4, .3, .7), 70, 10, 3.9), ("from above", (0, -.2, 2.5), 35, 52, 6.6))
RED_CLOSE = (("head and hooked tusk", (0, -2.5, 2.4), 40, 6, 3.2), ("head from the front", (0, -2.6, 2.4), 6, 4, 3.4), ("the burst side", (.6, -.2, 2.4), 62, 10, 3.4),
             ("burst side from the front", (.6, -.5, 2.6), 38, 14, 3.8), ("feelers", (.6, -.6, 3.9), 62, 6, 4.2), ("from above", (0, -.2, 2.5), 35, 52, 6.8))


# ---------------------------------------------------------------- build

CLOSE, RED_CLOSE = (tuple((n, tuple(v * SIZE for v in t), a, b, z * SIZE) for n, t, a, b, z in views) for views in (CLOSE, RED_CLOSE))


def make(size=1024, fast=False):
    import bpy
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = family()
    for side in ("Left", "Right"):
        for end in ("Front", "Back"):
            for seg in ("Upper", "Lower", "Foot"):
                if side == "Right":
                    c.mirrors[f"{end}Right{seg}"] = f"{end}Left{seg}"
    folder = os.path.join(pbr.OUT, "wild_boar")
    os.makedirs(folder, exist_ok=True)
    obs, cut = {}, 0
    for part, pieces in c.parts.items():
        obs[part], n = pbr.build_part(c, part, pieces)
        cut += n
    pbr.unwrap(obs, c.dense)
    for right, left in c.mirrors.items():
        obs[right] = pbr.mirror_object(obs[left], right)
    print(f"mob meshes {time.time() - start:.0f} s, {cut} buried triangles left out")
    images, means, info = pbr.maps(c, obs, size, folder)
    m = pbr.pbr_material(c.kind, images)
    for o in obs.values():
        o.data.materials.clear()
        o.data.materials.append(m)
        for f in o.data.polygons:
            f.material_index = 0
    for im in images.values():
        im.pack()

    grow = Matrix.Scale(SIZE, 4)
    for o in obs.values():
        o.data.transform(grow)
    c.root = tuple(v * SIZE for v in c.root)
    legs = [p for p in obs if p.endswith(("Upper", "Lower", "Foot"))]
    for red in (False, True):
        view = joints(c, red)
        view.joints = [(n, p, q, tuple(v * SIZE for v in at_)) for n, p, q, at_ in view.joints]
        source = {p: p for p in ["Body", "Chest", "Neck", "Head", "Jaw", "Tail"] + legs}
        if red:
            source.update({"Chest": "RedChest", "Jaw": "RedJaw", "Feeler1": "Feeler1", "Feeler2": "Feeler2"})
        for name, o in obs.items():
            o.name = "_" + name
        mine = {}
        for part, src in source.items():
            mine[part] = obs[src]
            obs[src].name = part
        for o in obs.values():
            o.hide_render = o not in mine.values()
        card_ = pbr.card(view, mine, {p: means[s] for p, s in source.items()})
        out = os.path.join(pbr.OUT, view.kind)
        os.makedirs(out, exist_ok=True)
        pbr.points_file(view, mine)
        if not fast:
            pbr.write_rig(view, card_)
            shared = [p for p, s in source.items() if red and p == s and not p.startswith("Feeler")]
            path = os.path.join(pbr.ROOT, "src", "shared", "Data", "MobRigs", view.kind + ".luau")
            with open(path) as f:
                text = f.read()
            for p in shared:
                text = text.replace(f'mesh = "redroot_boar_{p}"', f'mesh = "bristle_boar_{p}"')
            text = text.replace("pbr.py redroot_boar", "boar_family.py").replace("pbr.py bristle_boar", "boar_family.py")
            text = text.replace(f"art/out/creatures/{view.kind}", "art/out/creatures (maps in wild_boar)")
            with open(path, "w", newline="\n") as f:
                f.write(text)
            pbr.export(view, {p: o for p, o in mine.items() if p not in shared}, out)
        with open(os.path.join(out, view.kind + ".rig.json"), "w", newline="\n") as f:
            json.dump(card_, f, indent=1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, view.kind + ".blend"), compress=True, copy=True)
        print(f"mob {view.name}: {card_['tris']} triangles")
        print("mob " + ", ".join(f"{p} {v['tris']}" for p, v in card_["parts"].items() if "Right" not in p))
    print(f"mob atlas {info['fill']:.0%} full at {size}, {time.time() - start:.0f} s")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    make(512 if "--fast" in args else 1024, "--fast" in args)
