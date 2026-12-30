"""The road band: Road Cutter, Road Bowman and Band Captain. One atlas for all three, a mesh per block with its clothes
on it, a rig file each.

    python3 art/mobs/bandits.py [--fast]     model, maps, FBX, three rig files
    python3 art/mobs/bandits_stage.py        pictures of them

Blender space: x their left, -y their front, z up, floor 0. Every body is the six blocks of a player; what hangs on a
block is in the same mesh as the block."""
import importlib
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "creatures", "bandits")

KINDS = {"road_cutter": "cutter", "road_bowman": "bowman", "band_captain": "captain"}
# the captain is the same six blocks, an eighth bigger
GROW = {"cutter": 1.0, "bowman": 1.0, "captain": 1.12}
# the middle of each block, and the size of it
BLOCKS = {"Torso": ((0, 0, 3), (2, 1, 2)), "Head": ((0, 0, 4.5), (1.2, 1.2, 1.2)), "RA": ((-1.5, 0, 3), (1, 1, 2)),
          "LA": ((1.5, 0, 3), (1, 1, 2)), "RL": ((-.5, 0, 1), (1, 1, 2)), "LL": ((.5, 0, 1), (1, 1, 2))}
ON_TORSO = ("Head", "RA", "LA", "RL", "LL")
# extra parts: name, the block it hangs from, the point it turns round (where its own origin is drawn)
EXTRA = {
    "cutter": {"Sword": ("RA", None), "Mantle": ("Torso", (.95, 0, 3.95))},
    "bowman": {"Bow": ("LA", None), "StringTop": ("Bow", (0, -2.88, .62)), "StringBottom": ("Bow", (0, 2.88, .62)), "Arrow": ("RA", None),
               "HoodTip": ("Head", (0, .66, 4.95))},
    "captain": {"Sword": ("RA", None), "Banner": ("Torso", (0, .68, 3.3))},
}


def rgb(r, g, b):
    return (r / 255, g / 255, b / 255)


COLOURS = {
    # cutter
    "c_shirt": ("cloth", rgb(150, 132, 108)), "c_jerkin": ("leather", rgb(116, 84, 56)), "c_trousers": ("cloth", rgb(72, 62, 54)),
    "c_hood": ("cloth", rgb(84, 70, 58)), "c_mantle": ("cloth", rgb(112, 42, 46)), "c_mask": ("cloth", rgb(172, 160, 136)),
    "c_patch": ("cloth", rgb(122, 90, 60)), "c_strap": ("leather", rgb(68, 48, 34)),
    # bowman
    "b_shirt": ("cloth", rgb(160, 150, 128)), "b_tunic": ("cloth", rgb(84, 108, 96)), "b_trousers": ("cloth", rgb(82, 62, 44)),
    "b_hood": ("cloth", rgb(70, 90, 80)), "b_mask": ("cloth", rgb(58, 52, 46)), "b_guard": ("leather", rgb(98, 68, 44)),
    "b_fletch": ("cloth", rgb(214, 204, 184)),
    # captain
    "g_coat": ("leather", rgb(70, 56, 48)), "g_aster": ("cloth", rgb(70, 106, 112)), "g_trousers": ("cloth", rgb(52, 48, 48)),
    "g_banner": ("cloth", rgb(128, 40, 44)), "g_fur": ("shortfur", rgb(92, 80, 66)), "g_plate": ("iron", rgb(96, 94, 96)),
    "g_brass": ("gold", rgb(148, 116, 66)),
    # all
    "skin": ("skin", rgb(178, 138, 108)), "boot": ("leather", rgb(56, 42, 32)), "wrap": ("cloth", rgb(150, 136, 112)),
    "iron": ("iron", rgb(104, 102, 104)), "edge": ("iron", rgb(160, 160, 164)), "wood": ("wood", rgb(96, 70, 46)),
    "bone": ("bone", rgb(190, 178, 154)), "string": ("cloth", rgb(206, 198, 178)), "ink": ("eye", rgb(18, 15, 14)),
}


def creature():
    import pbr
    import parts_kit as K
    import shapes as S
    from mathutils import Matrix, Vector

    c = pbr.Creature("bandits", "bandits", (0, 0, 3), (0, -4, 3))
    for name, (surface, colour) in COLOURS.items():
        c.material(name, surface, colour)
    c.kind_of = {}

    def add(who, part, mat, shape, hard=40):
        c.mesh(f"{who}_{part}", mat, shape, hard=hard)

    def box(size, where, turn=None, bevel=.04, taper=1.0):
        return S.turned(S.box(size, bevel, taper), S.at(*where, turn))

    def sheet(rows, thick=.05):
        return S.sheet(rows, thick)

    def path(points, w, t):
        return K.loft(points, [K.rect(w, t, min(w, t) * .3)] * len(points))

    def band(who, part, mat, z, tall, wide, deep, x=0.0, y=0.0):
        add(who, part, mat, box((wide, deep, tall), (x, y, z), bevel=.03))

    def skirt(who, mat, z0, z1, half_x, half_y, flare=.0, jag=.14, seed=1):
        """The hem of a coat on the torso: four short panels, ragged, never over the legs for long."""
        import random
        rnd = random.Random(seed)
        for face in (-1, 1):
            for x0, x1 in ((-half_x, -.04), (.04, half_x)):
                rows = []
                for k, z in enumerate((z0, (z0 + z1) / 2, z1)):
                    row = []
                    for i in range(4):
                        x = x0 + (x1 - x0) * i / 3
                        drop = rnd.random() * jag if k == 2 else 0
                        row.append((x * (1 + flare * k / 2), face * (half_y + flare * .5 * k / 2), z - drop))
                    rows.append(row if face < 0 else row[::-1])
                add(who, "Torso", mat, sheet(rows))

    def boot(who, side, mat, x, top=.66, cuff=True):
        leg = "LL" if x > 0 else "RL"
        band(who, leg, mat, top / 2, top, 1.09, 1.09, x)
        add(who, leg, mat, box((1.06, .3, .34), (x, -.58, .18), bevel=.08))
        if cuff:
            band(who, leg, "boot", top, .12, 1.15, 1.15, x)

    def face(who, masked=None, brow=True):
        for s in (-1, 1):
            add(who, "Head", "ink", box((.17, .05, .09), (.24 * s, -.605, 4.58), bevel=0))
        if brow:
            add(who, "Head", "skin", box((.86, .08, .1), (0, -.6, 4.71), bevel=.02))
        if masked:
            add(who, "Head", masked, box((1.27, 1.27, .5), (0, 0, 4.16), bevel=.05))
            add(who, "Head", masked, sheet([[(-.5, -.66, 4.0), (0, -.7, 4.0), (.5, -.66, 4.0)], [(-.18, -.66, 3.82), (0, -.7, 3.66), (.18, -.66, 3.82)]]))

    def hood(who, mat, peak=0.0):
        """Open to the front, its rim forward of the face so the eyes sit in shade."""
        def ring(z, half, front, back):
            return [(half, front, z), (half + .02, -.15, z), (half, back - .2, z), (half * .55, back, z), (-half * .55, back, z),
                    (-half, back - .2, z), (-half - .02, -.15, z), (-half, front, z)]
        rows = [ring(3.98, .7, -.34, .72), ring(4.45, .7, -.66, .74), ring(4.95, .72, -.8, .76), ring(5.22, .56, -.78, .7),
                ring(5.36 + peak * .4, .2, -.66, .48 + peak)]
        add(who, "Head", mat, sheet(rows, -.06))
        top = rows[-1]
        add(who, "Head", mat, sheet([[top[0], top[1], top[2], top[3]], [top[7], top[6], top[5], top[4]]], .05))
        band(who, "Head", mat, 4.0, .22, 1.46, 1.3, 0, .06)

    for who, shirt, trousers in (("cutter", "c_shirt", "c_trousers"), ("bowman", "b_shirt", "b_trousers"), ("captain", "g_coat", "g_trousers")):
        for part, (mid, size) in BLOCKS.items():
            mat = "skin" if part == "Head" else trousers if part in ("RL", "LL") else shirt
            add(who, part, mat, box(size, mid, bevel=.05))
        # hands
        for x, arm in ((-1.5, "RA"), (1.5, "LA")):
            add(who, arm, "skin", box((1.02, 1.02, .36), (x, 0, 2.18), bevel=.05))

    # ------------------------------------------------------------ Road Cutter
    w = "cutter"
    face(w, "c_mask")
    hood(w, "c_hood", .12)
    add(w, "Head", "c_hood", K.loft([(0, .1, 5.3), (0, .62, 5.46), (0, 1.04, 5.42)], [K.rect(.86, .34, .1), K.rect(.5, .24, .06), K.rect(.05, .05, .02)]))
    # a jerkin open at the throat
    band(w, "Torso", "c_jerkin", 3.02, 1.66, 2.07, 1.08)
    add(w, "Torso", "c_shirt", sheet([[(-.34, -.56, 3.86), (0, -.56, 3.86), (.34, -.56, 3.86)], [(-.02, -.56, 3.22), (0, -.56, 3.2), (.02, -.56, 3.22)]]))
    for s in (-1, 1):
        add(w, "Torso", "c_strap", path([(s * .42, -.585, 3.9), (s * .02, -.585, 3.16)], .11, .05))
    add(w, "Torso", "c_strap", path([(-1.0, -.6, 3.9), (-.2, -.62, 3.2), (.66, -.6, 2.42)], .2, .06))
    add(w, "Torso", "c_strap", path([(-1.0, .6, 3.9), (0, .62, 3.0), (.66, .6, 2.42)], .2, .06))
    band(w, "Torso", "c_strap", 2.38, .24, 2.14, 1.16)
    add(w, "Torso", "iron", S.turned(K.buckle(.3, .06), S.at(0, -.6, 2.38)))
    for x, wide in ((-.62, .36), (.7, .3)):
        add(w, "Torso", "c_strap", box((wide, .22, .36), (x, -.68, 2.16), bevel=.07))
    add(w, "Torso", "c_patch", box((.3, .26, .5), (1.08, -.12, 2.12), bevel=.09))
    skirt(w, "c_jerkin", 2.28, 1.66, 1.02, .55, .06, .2, 3)
    add(w, "Torso", "c_patch", box((.46, .05, .4), (.5, .57, 2.95), S.rot(0, 12, 0), bevel=0))
    # right arm: a leather bracer with an iron strip; left: cloth wraps
    band(w, "RA", "c_strap", 2.62, .56, 1.08, 1.08, -1.5)
    add(w, "RA", "iron", box((.2, .06, .52), (-1.5, -.56, 2.62), bevel=.02))
    add(w, "RA", "iron", box((.06, .2, .52), (-2.06, 0, 2.62), bevel=.02))
    for k, z in enumerate((2.45, 2.66, 2.87)):
        band(w, "LA", "wrap", z, .17, 1.05 + .012 * (k % 2), 1.06, 1.5)
    band(w, "RA", "c_patch", 3.52, .34, 1.07, 1.07, -1.5)
    band(w, "LA", "c_mantle", 3.74, .54, 1.07, 1.07, 1.5)
    boot(w, "R", "c_strap", -.5)
    boot(w, "L", "c_strap", .5, .58)
    for z in (.82, .99):
        band(w, "RL", "wrap", z, .13, 1.05, 1.06, -.5)
    add(w, "LL", "c_patch", box((.6, .06, .5), (.52, -.52, 1.14), S.rot(0, -9, 0), bevel=.01))
    # the mantle: over the left shoulder only, long at the back, a clasp on the chest
    cape = []
    # over the top of the shoulder and thrown back, so the arm under it is free
    for z, out, fy, by, inner in ((4.1, 1.62, -.58, .6, .34), (3.6, 2.24, -.6, .7, .22), (2.85, 2.34, .3, .82, .3), (1.75, 2.5, .62, 1.0, .5)):
        jag = .2 if z < 2.0 else 0
        cape.append([(inner, fy, z + .1 - jag * .4), ((inner + out) / 2, fy - .04, z - jag), (out, fy + .2, z), (out + .04, max(.1, fy + .3), z - jag * 1.4),
                     (out - .06, by - .1, z), ((inner + out) / 2 - .2, by, z - jag), (inner - .62, by, z - jag * 2 - .1)])
    add(w, "Mantle", "c_mantle", sheet(cape[:2], .06))
    add(w, "Mantle", "c_mantle", sheet([cape[1], cape[2], cape[3]], .05))
    add(w, "Mantle", "c_mantle", box((1.3, 1.22, .14), (.98, 0, 4.07), bevel=.05))
    add(w, "Mantle", "iron", S.turned(S.lathe([(0, -.04), (.17, -.02), (.12, .05), (0, .07)], 8), S.at(.42, -.66, 3.88, S.rot(90))))
    # falchion: grip at the origin, blade along -y, edge to -z
    def prism(outline, t):
        """A flat plate in the y-z plane, thinned to nothing along its edge side."""
        n = len(outline)
        verts = [(t / 2 * k, y, z) for k in (1, -1) for y, z, _ in outline]
        for i, (_, _, keen) in enumerate(outline):
            if keen:
                verts[i] = (.006, verts[i][1], verts[i][2])
                verts[n + i] = (-.006, verts[n + i][1], verts[n + i][2])
        faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        faces += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
        return verts, faces

    add(w, "Sword", "iron", prism([(-.62, .17, 0), (-2.0, .2, 0), (-3.0, .3, 0), (-3.72, .42, 0), (-3.98, .02, 1), (-3.66, -.34, 1), (-2.9, -.44, 1),
                                   (-2.0, -.3, 1), (-1.6, -.24, 1), (-1.52, -.14, 0), (-1.42, -.25, 1), (-.62, -.21, 1)], .13))
    add(w, "Sword", "c_strap", path([(0, .68, 0), (0, -.55, 0)], .2, .24))
    for y in (.45, .18, -.09, -.36):
        add(w, "Sword", "wrap", box((.24, .1, .28), (0, y, 0), S.rot(16), bevel=.02))
    add(w, "Sword", "g_brass", box((.3, .26, .36), (0, .8, 0), bevel=.09))
    add(w, "Sword", "iron", path([(0, -.55, .5), (0, -.62, .18), (0, -.62, -.2), (0, -.5, -.42)], .24, .16))

    # ------------------------------------------------------------ Road Bowman
    w = "bowman"
    face(w, "b_mask", False)
    hood(w, "b_hood", .34)
    band(w, "Torso", "b_tunic", 3.04, 1.86, 2.07, 1.08)
    skirt(w, "b_tunic", 2.2, 1.52, 1.02, .55, .08, .22, 7)
    # the cape of the hood over both shoulders, small
    for face_y in (-1, 1):
        rows = [[(-1.06, face_y * .58, 4.03), (-.4, face_y * .62, 4.05), (.4, face_y * .62, 4.05), (1.06, face_y * .58, 4.03)],
                [(-1.04, face_y * .6, 3.62), (-.45, face_y * .64, 3.4), (.45, face_y * .66, 3.2 if face_y > 0 else 3.5), (1.04, face_y * .6, 3.66)]]
        add(w, "Torso", "b_hood", sheet(rows if face_y < 0 else [r[::-1] for r in rows]))
    band(w, "Torso", "b_guard", 2.36, .2, 2.14, 1.16)
    add(w, "Torso", "g_brass", S.turned(K.buckle(.22, .05), S.at(-.2, -.6, 2.36)))
    add(w, "Torso", "b_guard", box((.86, .1, 1.04), (.48, -.57, 3.06), bevel=.04))
    add(w, "Torso", "c_strap", path([(1.0, -.63, 3.95), (.1, -.65, 3.1), (-.9, -.6, 2.45)], .16, .05))
    add(w, "Torso", "c_strap", path([(1.0, .6, 3.95), (0, .63, 3.0), (-.9, .6, 2.45)], .16, .05))
    add(w, "Torso", "b_guard", box((.4, .26, .5), (.66, -.66, 2.08), bevel=.1))
    # quiver: slanting over the back, the arrows stand above the right shoulder
    lean = Vector((-.45, .06, 1)).normalized()
    foot = Vector((.28, .86, 2.2))
    add(w, "Torso", "b_guard", S.tube([tuple(foot + lean * d) for d in (0, .2, 1.1, 2.05)], [.2, .28, .3, .34], 8))
    for d in (.34, 1.85):
        add(w, "Torso", "c_strap", S.tube([tuple(foot + lean * (d + k)) for k in (0, .13)], [.36, .36], 8))
    for i, (dx, dy, far) in enumerate(((-.16, -.04, 2.86), (.08, .1, 3.02), (.14, -.12, 2.72), (-.06, .14, 2.94), (0, -.02, 3.1))):
        root_ = foot + Vector((dx, dy, 0))
        add(w, "Torso", "wood", S.tube([tuple(root_ + lean * 1.9), tuple(root_ + lean * far)], [.035, .035], 4))
        for turn in (0, 90):
            a, b = root_ + lean * (far - .5), root_ + lean * (far - .02)
            side = Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0)) * .14
            add(w, "Torso", "b_fletch", sheet([[tuple(a - side * .5), tuple(a + side * .5)], [tuple(b - side), tuple(b + side)]], .02))
    # the arm that holds the bow wears the guard
    band(w, "LA", "b_guard", 2.66, .8, 1.09, 1.09, 1.5)
    for z in (2.42, 2.9):
        band(w, "LA", "c_strap", z, .1, 1.14, 1.14, 1.5)
    band(w, "RA", "wrap", 2.5, .26, 1.05, 1.06, -1.5)
    band(w, "RA", "b_tunic", 3.62, .72, 1.08, 1.08, -1.5)
    band(w, "LA", "b_tunic", 3.62, .72, 1.08, 1.08, 1.5)
    boot(w, "R", "b_guard", -.5, .9)
    boot(w, "L", "b_guard", .5, .9)
    add(w, "RL", "b_hood", box((.56, .06, .42), (-.52, -.52, 1.36), S.rot(0, 8, 0), bevel=.01))
    # the long tip of the hood, down the back to the belt
    tail = [(0, .6, 5.16), (.18, 1.2, 5.12), (.8, 1.5, 4.66), (1.5, 1.42, 3.8), (2.0, 1.2, 2.8)]
    add(w, "HoodTip", "b_hood", K.loft(tail, [K.rect(a, b, b * .3) for a, b in ((.8, .36), (.66, .3), (.5, .2), (.34, .14), (.05, .04))]))
    # the bow: grip at the origin, the upper limb along -y, the string side up (+z of the weapon frame is its belly)
    limb = [(0, -2.4, .62), (0, -2.22, .3), (0, -1.7, -.06), (0, -.9, -.12), (0, -.3, 0), (0, .3, 0), (0, .9, -.12), (0, 1.7, -.06),
            (0, 2.22, .3), (0, 2.4, .62)]
    wide = (.09, .15, .24, .28, .25, .25, .28, .24, .15, .09)
    limb = [(x, y * 1.2, z) for x, y, z in limb]
    add(w, "Bow", "wood", K.loft(limb, [K.rect(a, a * .8, a * .2) for a in wide], up=(1, 0, 0)))
    add(w, "Bow", "c_strap", path([(0, -.36, 0), (0, .36, 0)], .27, .27))
    for y, z in ((-2.88, .62), (2.88, .62)):
        add(w, "Bow", "bone", S.tube([(0, y * .94, z - .2), (0, y * 1.0, z), (0, y * 1.04, z + .16)], [.09, .07, .02], 6))
    # string halves: long enough to reach a full draw, at rest they lie over each other
    for name, sign in (("StringTop", -1), ("StringBottom", 1)):
        add(w, name, "string", S.tube([(0, sign * 2.88, .62), (0, sign * 2.88 - sign * 3.6, .62)], [.022, .022], 4))
    add(w, "Arrow", "wood", S.tube([(0, 0, 0), (0, -3.05, 0)], [.045, .045], 5))
    add(w, "Arrow", "iron", S.tube([(0, -3.0, 0), (0, -3.18, 0), (0, -3.42, 0)], [.05, .14, 0], 4, flat=.4))
    for turn in (0, 120, 240):
        side = Vector((math.cos(math.radians(turn)), 0, math.sin(math.radians(turn)))) * .2
        add(w, "Arrow", "b_fletch", sheet([[(0, -.6, 0), tuple(Vector((0, -.6, 0)) + side * .1)], [(0, -.1, 0), tuple(Vector((0, -.1, 0)) + side)]], .015))

    # ------------------------------------------------------------ Band Captain
    w = "captain"
    face(w)
    # bare head, cropped; an iron half mask over what a forge fire left of the left side
    add(w, "Head", "g_fur", box((1.23, 1.23, .2), (0, .02, 5.07), bevel=.06))
    add(w, "Head", "g_fur", box((1.23, .5, .62), (0, .39, 4.72), bevel=.05))
    add(w, "Head", "g_fur", sheet([[(-.62, -.62, 4.18), (0, -.66, 4.14), (.62, -.62, 4.18)], [(-.4, -.64, 3.84), (0, -.72, 3.66), (.4, -.64, 3.84)]], .1))
    add(w, "Head", "ink", box((.4, .04, .05), (0, -.63, 4.2), bevel=0))
    add(w, "Head", "g_plate", box((.66, .1, .82), (.32, -.63, 4.62), bevel=.03))
    add(w, "Head", "g_plate", box((.1, .62, .7), (.63, -.34, 4.62), bevel=.03))
    add(w, "Head", "ink", box((.3, .05, .09), (.26, -.69, 4.58), bevel=0))
    add(w, "Head", "g_brass", box((.68, .05, .08), (.32, -.69, 4.86), bevel=.01))
    for x, z in ((.56, 4.3), (.1, 4.96), (.56, 4.96)):
        add(w, "Head", "g_brass", box((.08, .06, .08), (x, -.69, z), bevel=.02))
    add(w, "Head", "c_strap", path([(-.62, -.3, 4.95), (-.64, .62, 4.9), (.62, .63, 4.88), (.66, .1, 4.86)], .09, .04))
    # coat, plates, the stolen sash of Aster
    band(w, "Torso", "g_coat", 3.0, 1.9, 2.1, 1.1)
    for k, (z, wx) in enumerate(((3.55, 1.7), (3.13, 1.6), (2.73, 1.48))):
        add(w, "Torso", "g_plate", box((wx, .12, .4), (0, -.6 - .02 * (k % 2), z), bevel=.04))
        for x in (-wx / 2 + .14, wx / 2 - .14):
            add(w, "Torso", "g_brass", box((.09, .06, .09), (x, -.68 - .02 * (k % 2), z), bevel=.02))
    add(w, "Torso", "g_aster", path([(1.02, -.7, 3.9), (.2, -.72, 3.1), (-.8, -.69, 2.4)], .42, .06))
    add(w, "Torso", "g_aster", path([(1.02, .62, 3.9), (.1, .65, 3.0), (-.8, .63, 2.4)], .42, .06))
    band(w, "Torso", "c_strap", 2.34, .32, 2.18, 1.2)
    add(w, "Torso", "g_brass", S.turned(S.lathe([(0, -.05), (.26, -.02), (.2, .06), (0, .09)], 10), S.at(0, -.64, 2.34, S.rot(90))))
    skirt(w, "g_coat", 2.22, 1.3, 1.06, .57, .1, .3, 11)
    add(w, "Torso", "g_aster", sheet([[(-.95, -.7, 2.2), (-.66, -.71, 2.2), (-.36, -.7, 2.2)], [(-.98, -.74, 1.42), (-.66, -.76, 1.22), (-.42, -.74, 1.5)]]))
    # fur at the neck, low and tight
    for x, y, sx, sy in ((0, .46, 1.9, .34), (-.82, 0, .4, .9), (.82, 0, .4, .9), (-.66, -.46, .6, .24), (.66, -.46, .6, .24)):
        add(w, "Torso", "g_fur", box((sx, sy, .28), (x, y, 4.02), bevel=.12))
    # one great pauldron on the sword arm, taken from a gate knight: three lames and a comb
    for k, (z, grow) in enumerate(((4.02, 1.02), (3.72, 1.1), (3.42, 1.17))):
        add(w, "RA", "g_plate", box((1.12 * grow, 1.12 * grow, .34), (-1.54 - .03 * k, 0, z), S.rot(0, -6 - 4 * k, 0), bevel=.1, taper=.9))
        add(w, "RA", "g_brass", box((1.14 * grow, 1.14 * grow, .06), (-1.54 - .03 * k, 0, z - .17), S.rot(0, -6 - 4 * k, 0), bevel=.01))
    add(w, "RA", "g_plate", path([(-1.6, -.5, 4.18), (-1.62, -.2, 4.44), (-1.62, .2, 4.44), (-1.6, .5, 4.18)], .14, .1))
    band(w, "RA", "c_strap", 2.6, .62, 1.1, 1.1, -1.5)
    add(w, "RA", "g_plate", box((.5, .08, .56), (-1.5, -.56, 2.6), bevel=.03))
    band(w, "LA", "g_coat", 3.6, .7, 1.1, 1.1, 1.5)
    band(w, "LA", "g_plate", 2.62, .6, 1.1, 1.1, 1.5)
    for z in (2.34, 2.9):
        band(w, "LA", "g_brass", z, .07, 1.13, 1.13, 1.5)
    boot(w, "R", "boot", -.5, .95)
    boot(w, "L", "boot", .5, .95)
    for x, leg in ((-.5, "RL"), (.5, "LL")):
        add(w, leg, "g_plate", box((.78, .12, .62), (x, -.57, 1.22), bevel=.05))
        band(w, leg, "c_strap", 1.22, .1, 1.07, 1.07, x)
    # the banner: a pole in an iron socket on the back, a crossbar, what is left of the colours
    pole = [(0, .68, 2.3), (0, .88, 4.4), (0, 1.02, 6.9)]
    add(w, "Banner", "wood", S.tube(pole, [.11, .1, .08], 6))
    add(w, "Banner", "g_plate", box((.42, .34, .7), (0, .7, 3.0), bevel=.06))
    add(w, "Banner", "wood", S.tube([(-.95, 1.0, 6.55), (.95, 1.0, 6.55)], [.07, .07], 6))
    add(w, "Banner", "g_brass", S.tube([(0, 1.02, 6.9), (0, 1.03, 7.14), (0, 1.05, 7.42)], [.06, .15, 0], 4))
    hems = (4.75, 5.35, 4.4, 5.6, 4.95, 4.62, 5.5)
    cloth = []
    for k in range(4):
        row = []
        for i, hem in enumerate(hems):
            x = -.86 + 1.72 * i / 6
            z = 6.5 - (6.5 - hem) * k / 3
            row.append((x, 1.08 + .07 * math.sin(i * 1.9 + k) * (k / 3), z))
        cloth.append(row)
    add(w, "Banner", "g_banner", sheet(cloth, .05))
    # a mark of the road band, painted rags sewn on
    for turn in (35, -35):
        add(w, "Banner", "b_fletch", box((.14, .06, 1.0), (0, 1.14, 5.85), S.rot(0, turn, 0), bevel=0))
    for x in (-.86, .86):
        add(w, "Banner", "wrap", box((.16, .14, .2), (x, 1.02, 6.5), bevel=.03))
    # the cleaver: two hands, a slab with a hook on its back
    add(w, "Sword", "iron", prism([(-1.1, .3, 0), (-3.0, .36, 0), (-4.3, .44, 0), (-4.62, .8, 0), (-4.86, .42, 0), (-5.2, .34, 1), (-5.06, -.9, 1),
                                   (-4.0, -.98, 1), (-2.9, -.82, 1), (-2.66, -.58, 0), (-2.42, -.8, 1), (-1.3, -.66, 1), (-1.1, -.3, 0)], .18))
    add(w, "Sword", "g_plate", path([(0, -1.0, .06), (0, -4.6, .12)], .24, .34))
    for y in (-1.6, -2.5, -3.4, -4.3):
        add(w, "Sword", "g_brass", box((.28, .14, .14), (0, y, .12), bevel=.04))
    add(w, "Sword", "wood", path([(0, 1.05, 0), (0, -1.15, 0)], .24, .28))
    for y in (.82, .52, .22, -.08, -.38, -.68):
        add(w, "Sword", "c_strap", box((.3, .2, .33), (0, y, 0), S.rot(14), bevel=.03))
    add(w, "Sword", "g_plate", box((.36, .3, .44), (0, 1.16, 0), bevel=.1))
    add(w, "Sword", "g_plate", box((.34, .2, .7), (0, -1.1, 0), bevel=.05))

    def paint(x):
        import numpy as np
        P = x.P
        blotch = x.noise(P, 1.7, 31, 3) - .5
        grime = np.clip((1.15 - x.z) / 1.0, 0, 1)
        cloth = x.mat("c_shirt", "c_jerkin", "c_trousers", "c_hood", "c_mantle", "c_mask", "c_patch", "b_shirt", "b_tunic", "b_trousers",
                      "b_hood", "b_mask", "g_coat", "g_aster", "g_trousers", "g_banner", "wrap", "boot", "c_strap", "b_guard")
        x.colour[cloth] *= (1 + blotch[cloth] * .5)[:, None]
        # sun on the shoulders, mud at the feet
        x.colour *= (1 - .42 * grime)[:, None]
        x.colour += (grime * .03)[:, None] * np.array((1.0, .7, .45))
        pale = np.clip((x.noise(P, 3.4, 5, 2) - .62) * 5, 0, 1) * np.clip(x.N[:, 2] + .5, 0, 1)
        x.colour[cloth] += (pale[cloth] * .09)[:, None]
        iron = x.mat("iron", "edge", "g_plate")
        rust = np.clip((x.noise(P, 2.6, 13, 3) - .55) * 4, 0, 1)
        x.colour[iron] = x.colour[iron] * (1 - rust[iron, None] * .75) + rust[iron, None] * .75 * np.array(rgb(96, 58, 38))
        x.rough[iron] += rust[iron] * .35
        x.metal[iron] *= 1 - rust[iron] * .8
        # whetted edges are bright
        keen = x.mat("iron") & (((P[:, 2] < -.25) & (np.abs(P[:, 0]) < .1)))
        x.colour[keen] = x.colour[keen] * .4 + .6 * np.array(rgb(176, 176, 182))
        x.rough[keen] = .28
        x.shade[x.mat("skin")] *= .25
        # the eyes sit in shade, a scar through the captain's brow
        shade = x.mat("skin") & (x.z > 4.35) & (x.z < 4.72) & (x.y < -.55)
        x.colour[shade] *= .62
        scar = x.mat("skin") & x.on("captain_Head") & (np.abs(x.x + .22 - (x.z - 4.6) * .35) < .035) & (x.y < -.55) & (x.z > 4.25)
        x.colour[scar] = x.colour[scar] * .5 + .5 * np.array(rgb(206, 148, 132))
        stubble = x.mat("skin") & (x.z < 4.34) & (x.z > 3.9) & (x.y < -.5)
        x.colour[stubble] *= .8
        # stitches: broken dashes along the hems of the cloth
        seam = cloth & (np.abs(np.mod(x.z, .9) - .45) < .016) & (np.mod(x.x * 9 + x.y * 7, 1.0) < .55)
        x.colour[seam] *= .5
        fade = x.mat("g_banner", "g_aster") & (x.noise(P, .9, 41, 2) > .58)
        x.colour[fade] = x.colour[fade] * .7 + .3 * np.array(rgb(150, 138, 118))

    c.paint = paint
    c.mirrors = {}
    c.dense = {"cutter_Head": 1.5, "bowman_Head": 1.5, "captain_Head": 1.6, "cutter_Torso": 1.15, "bowman_Torso": 1.15, "captain_Torso": 1.15,
               **{f"{w}_{p}": .8 for w in ("cutter", "bowman", "captain") for p in ("RL", "LL")}}
    return c


def rig_text(kind, who, parts, pieces):
    """parts: name -> (lowest, highest) corner in Blender space, before the captain is grown."""
    import numpy as np
    k = GROW[who]
    swap = lambda v: (-v[0], v[2], v[1])
    n = lambda v: "{ " + ", ".join(f"{x:.4f}".rstrip("0").rstrip(".") for x in v) + " }"
    middle = {p: (lo + hi) / 2 * k for p, (lo, hi) in parts.items()}
    anchor = {p: np.array(BLOCKS[p][0], float) * k for p in BLOCKS}
    for p, (_, at_) in EXTRA[who].items():
        anchor[p] = np.zeros(3) if at_ is None else np.array(at_, float) * k
    joints = [("Torso", "HumanoidRootPart", "Torso", swap(np.zeros(3)), swap(anchor["Torso"] - middle["Torso"]))]
    for p in ON_TORSO:
        joints.append((p, "Torso", p, swap(anchor["Torso"] - middle["Torso"]), swap(anchor[p] - middle[p])))
    for p, (on, _) in EXTRA[who].items():
        # an arm holds at its own middle; a hanging part turns round a point of the block it hangs from
        hinge = anchor[on] if EXTRA[who][p][1] is None else anchor[p]
        if on == "Bow":
            hinge = anchor[p]
        joints.append((p, on, p, swap(hinge - middle[on]), swap(anchor[p] - middle[p])))
    out = ["--!strict", f"-- generated by art/mobs/bandits.py, do not edit. Meshes and maps: art/out/creatures/bandits",
           f"-- stand (Mobs.luau) for this rig: {3 * k:.2f}", "return {", "\tparts = {"]
    for p, (lo, hi) in parts.items():
        d = (hi - lo) * k
        out.append(f'\t\t{{ name = "{p}", mesh = "bandits_{who}_{p}", size = {n((d[0], d[2], d[1]))}, color = {{ {pieces[p]} }} }},')
    out += ["\t},", "\tjoints = {"]
    for name, part0, part1, c0, c1 in joints:
        out.append(f'\t\t{{ name = "{name}", part0 = "{part0}", part1 = "{part1}", c0 = {n(c0)}, c1 = {n(c1)} }},')
    out += ["\t},", '\tflinch = { "Torso", "Head" },', "}"]
    with open(os.path.join(ROOT, "src", "shared", "Data", "MobRigs", kind + ".luau"), "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix

    import pbr
    fast = "--fast" in args
    size = 512 if fast else 1024
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = creature()
    os.makedirs(OUT, exist_ok=True)
    obs, cut = {}, 0
    for part, pieces in c.parts.items():
        obs[part], n = pbr.build_part(c, part, pieces)
        cut += n
    pbr.unwrap(obs, c.dense)
    print(f"mob meshes {time.time() - start:.0f} s, {cut} buried triangles left out")
    images, means, info = pbr.maps(c, obs, size, OUT)
    mat = pbr.pbr_material("bandits", images)
    for o in obs.values():
        o.data.materials.clear()
        o.data.materials.append(mat)
        for f in o.data.polygons:
            f.material_index = 0
    card = {}
    for kind, who in KINDS.items():
        parts, colours, clouds = {}, {}, {}
        for p in list(BLOCKS) + list(EXTRA[who]):
            co = np.array([v.co for v in obs[f"{who}_{p}"].data.vertices])
            parts[p] = (co.min(0), co.max(0))
            colours[p] = ", ".join(map(str, means[f"{who}_{p}"]))
        card[kind] = {p: len(obs[f"{who}_{p}"].data.polygons) for p in parts}
        print(f"mob {kind}: {sum(card[kind].values())} triangles  " + ", ".join(f"{p} {v}" for p, v in card[kind].items()))
        if not fast:
            rig_text(kind, who, parts, colours)
    for part, o in obs.items():
        if GROW[part.split("_")[0]] != 1:
            o.data.transform(Matrix.Scale(GROW[part.split("_")[0]], 4))
    if not fast:
        pbr.export(c, obs, OUT)
    for im in images.values():
        im.pack()
    with open(os.path.join(OUT, "bandits.json"), "w", newline="\n") as f:
        json.dump(card, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "bandits.blend"), compress=True)
    print(f"mob bandits: atlas {info['fill']:.0%} full at {size}, AO on {info['device']}, {time.time() - start:.0f} s")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import build
        build.blender(os.path.abspath(__file__), sys.argv[1:])
