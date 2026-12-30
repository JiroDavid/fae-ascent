"""The two lower ranks of the Silk Matron's nest (docs/combat/CREATURES.md, M11 and M12), in one atlas: the Needle Drone,
her soldier, and the Silk Grub, the swarm. Family of her and of the Dust Heir in bone, timber and gold, with plainer
shapes and one accent each. Nothing on them is smooth, pale and rounded at its ends.

    python3 art/mobs/pbr.py hive                    model, maps, one FBX for both
    python3 art/mobs/hive_split.py                  MobRigs/needle_drone.luau and silk_grub.luau out of it
    python3 art/mobs/mob_sheet.py needle_drone      review sheet

Parts are D_* (drone) and G_* (grub). The grub stands aside at SHIFT while the atlas is made. Blender space: x its left,
-y the front, z up, the floor at 0."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402

from mob_kit import V, ball, rod, spike, worn  # noqa: E402
from pbr import SURFACES, Creature, rgb  # noqa: E402
from shapes import curve, sheet, tube  # noqa: E402

SHIFT = {"D_": 0.0, "G_": 12.0}
TIMBER, TIMBER_DARK, TIMBER_WARM = rgb(82, 58, 40), rgb(36, 26, 22), rgb(128, 92, 58)
BONE, GOLD, FUR, DARK = rgb(214, 202, 178), rgb(185, 138, 62), rgb(146, 126, 102), rgb(20, 15, 14)

for _table in (SURFACES, getattr(sys.modules.get("__main__"), "SURFACES", SURFACES)):
    _table.setdefault("plate", dict(rough=.34, metal=0, locks=(2.5, .55, .05, .010, .04, .0, 1), speck=.03))

# drone
ROOT_AT, WAIST, NECK = V(0, .1, 3.15), V(0, .05, 3.6), V(0, -.25, 4.95)
SH, EL = V(.62, -.05, 4.65), V(1.35, .15, 3.6)
L_WR = V(1.20, -.75, 3.05)
HIP, KNEE, ANKLE = V(.38, .1, 3.0), V(.80, -.62, 1.75), V(.95, .35, .42)
TAIL1, TAIL2 = V(0, .45, 3.1), V(0, 1.85, 2.55)
WING = V(.28, .5, 4.6)
LANCE_TIP = V(-1.55, -3.9, 2.55)

# grub: pivots between its segments, from the tail to the head
SEG = [V(0, 1.75, .50), V(0, 1.00, .88), V(0, .15, 1.12), V(0, -.70, 1.00)]
HEAD_AT, JAW_AT = V(0, -1.25, 1.10), V(0, -1.55, .92)


def plate(c, part, mat, a, b, width, out, rows=4, cols=5, thick=.07, curl=.5, point=1.0, torn=0.0):
    """One plate of chitin from a to its point at b, curved round the body. out: the way it faces."""
    a, b, out = V(*a), V(*b), V(*out).normalized()
    along = (b - a).normalized()
    out = (out - along * out.dot(along)).normalized()
    across = along.cross(out)
    grid = []
    for k in range(rows):
        s = k / (rows - 1)
        w = width * (.62 + .38 * np.sin(np.pi * min(s * .9 + .1, 1))) * (1 - point * s ** 3 * .9)
        row = []
        for i in range(cols):
            u = i / (cols - 1) * 2 - 1
            bite = torn * width * (1 if i % 2 else -.5) if k == rows - 1 else 0
            row.append(a + (b - a) * s + across * u * w + out * (-curl * w * u * u + .1 * width * np.sin(np.pi * s)) + along * bite)
        grid.append(row)
    c.mesh(part, mat, sheet(grid, thick), 34)


def leg_of_drone(c, sx):
    s = "Left" if sx > 0 else "Right"
    hip, knee, ankle = (V(p.x * sx, p.y, p.z) for p in (HIP, KNEE, ANKLE))
    up, low = f"D_{s}UpperLeg", f"D_{s}LowerLeg"
    ball(c, up, "shell", hip, .26)
    rod(c, up, "shell", [hip, knee], .25, .15, 6, 4)
    plate(c, up, "plate", hip.lerp(knee, -.05), hip.lerp(knee, .95), .30, (sx, -.6, .3))
    ball(c, low, "shell", knee, .18)
    rod(c, low, "shell", [knee, ankle], .16, .09, 5, 4)
    spike(c, low, "bone", [knee, knee + V(sx * .12, -.45, .28)], .11)
    # a hooked foot: two claws in front, one behind
    for end in (V(sx * .30, -.85, .04), V(sx * .02, -.75, .04), V(sx * .12, .42, .04)):
        e = V(ankle.x + end.x, ankle.y + end.y, end.z)
        rod(c, low, "shell", [ankle, ankle.lerp(e, .55) + V(0, 0, .12), e], .09, .025, 4, 4)


def drone(c):
    # the abdomen and waist: narrow, ringed
    ball(c, "D_LowerTorso", "shell", ROOT_AT, .40)
    rod(c, "D_LowerTorso", "shell", [V(0, .12, 2.95), WAIST + V(0, 0, .15)], .34, .24, 8, 4)
    for k, z in enumerate((3.05, 3.4)):
        plate(c, "D_LowerTorso", "plate", (0, -.2, z + .35), (0, -.3, z - .15), .42 - .08 * k, (0, -1, .1), 3, 5, .06, .6, .6)
    # the chest, and the shell over its back
    rod(c, "D_UpperTorso", "shell", [WAIST, V(0, -.05, 4.2), V(0, -.2, 4.85)], .26, .50, 8, 5, .8)
    ball(c, "D_UpperTorso", "shell", WAIST, .30)
    plate(c, "D_UpperTorso", "plate", (0, -.35, 5.0), (0, -.55, 3.8), .62, (0, -1, 0), 5, 5, .08, .55, .9)
    plate(c, "D_UpperTorso", "plate", (0, -.05, 5.15), (0, 1.15, 3.35), .88, (0, 1, .5), 6, 7, .1, .5, .85, .08)
    for sx in (1, -1):
        plate(c, "D_UpperTorso", "plate", (sx * .25, .15, 5.05), (sx * .85, .75, 3.7), .34, (sx, .5, .3), 4, 5, .07, .4, 1.0)
        ball(c, "D_UpperTorso", "shell", (SH.x * sx, SH.y, SH.z), .24)
        spike(c, "D_UpperTorso", "fur", [(sx * .25, -.3, 5.0), (sx * .55, -.45, 4.75), (sx * .5, -.5, 4.4)], .16, 5, 4, .6)
    # the one accent: a gold line down the back shell
    rod(c, "D_UpperTorso", "goldline", [(0, .25, 5.12), (0, .80, 4.45), (0, 1.12, 3.6)], .06, .02, 4, 5, .6)
    # the head: a bone wedge like the Heir's but plain, no cleft, one slit a side, short combs
    rod(c, "D_Head", "shell", [NECK, V(0, -.35, 5.35)], .16, .2, 6, 3)
    ball(c, "D_Head", "shell", NECK, .2)
    face = [[V(x, y, z) for x, y in ((-w, -.30), (-w * .55, -.55 - d), (0, -.62 - d * 1.5), (w * .55, -.55 - d), (w, -.30))]
            for z, w, d in ((5.90, .16, -.08), (5.66, .38, .02), (5.42, .32, .10), (5.10, .10, .02))]
    c.mesh("D_Head", "bone", sheet(face, .1), 24)
    rod(c, "D_Head", "shell", [(0, -.28, 5.15), (0, -.22, 5.55), (0, -.12, 5.9)], .26, .14, 7, 4)
    for sx in (1, -1):
        rod(c, "D_Head", "dark", [(sx * .10, -.70, 5.50), (sx * .30, -.58, 5.66)], .06, .02, 4, 3, .5)
        spike(c, "D_Head", "shell", [(sx * .14, -.55, 5.2), (sx * .34, -.85, 4.95), (sx * .10, -.95, 4.78)], .1)
        stem = curve([(sx * .14, -.25, 5.82), (sx * .42, -.2, 6.3), (sx * .72, -.35, 6.5)], 5)
        rod(c, "D_Head", "shell", stem, .07, .02, 4, 5)
        for k in (1, 2, 3):
            p = V(*stem[k])
            spike(c, "D_Head", "shell", [p, p + V(sx * .22, -.02, .02 - .12 * k * .5)], .045, 3, 3)
    # wing cases: two hard blades that buzz when it hops
    for s, sx in (("Right", -1), ("Left", 1)):
        a = (WING.x * sx, WING.y, WING.z)
        plate(c, f"D_{s}Wing", "plate", a, (sx * 1.05, 1.65, 2.75), .36, (sx * .5, 1, .4), 5, 5, .06, .3, 1.0, .1)
        rod(c, f"D_{s}Wing", "bone", [a, (sx * .75, 1.3, 3.6), (sx * 1.08, 1.7, 2.7)], .06, .02, 4, 5)
    # arms. The right one is the lance, the left a small hook
    for s, sx in (("Right", -1), ("Left", 1)):
        sh, el = V(SH.x * sx, SH.y, SH.z), V(EL.x * sx, EL.y, EL.z)
        upper = f"D_{s}UpperArm"
        ball(c, upper, "shell", sh, .22)
        rod(c, upper, "shell", [sh, el], .19, .14, 6, 4)
        plate(c, upper, "plate", sh.lerp(el, -.15), sh.lerp(el, .7), .28, (sx, -.2, .5))
    el = V(-EL.x, EL.y, EL.z)
    ball(c, "D_Lance", "shell", el, .2)
    spike(c, "D_Lance", "bone", [el, el + V(-.1, .55, .1)], .13)
    wrist = el.lerp(LANCE_TIP, .24)
    rod(c, "D_Lance", "shell", [el, wrist], .17, .26, 7, 4)
    plate(c, "D_Lance", "plate", el.lerp(wrist, .15), el.lerp(wrist, 1.25), .34, (-1, -.2, .7), 4, 5, .07, .6, 1.0)
    rod(c, "D_Lance", "bone", [wrist, wrist.lerp(LANCE_TIP, .45) + V(0, 0, .14), LANCE_TIP], .24, .012, 6, 7, .65)
    for k in (.3, .5):
        p = wrist.lerp(LANCE_TIP, k)
        spike(c, "D_Lance", "bone", [p, p + V(0, .28, -.2)], .07, 3, 3)
    wr = V(*L_WR)
    el = V(*EL)
    ball(c, "D_LeftUpperArm", "shell", el, .17)
    rod(c, "D_LeftUpperArm", "shell", [el, wr], .14, .09, 5, 4)
    for off in ((.16, -.3, .06), (-.1, -.32, -.04)):
        spike(c, "D_LeftUpperArm", "bone", [wr, wr + V(*off), wr + V(off[0] * .5, off[1] * 1.6, -.22)], .09)
    # the tail, curled up and over
    mid = V(0, 1.45, 2.45)
    ball(c, "D_Tail1", "shell", TAIL1, .38)
    rod(c, "D_Tail1", "shell", [TAIL1, mid, TAIL2], .40, .34, 8, 5)
    for k, (a, b) in enumerate(((TAIL1, mid), (mid, TAIL2))):
        plate(c, "D_Tail1", "plate", a + V(0, -.15, .32), b + V(0, .2, .26), .46 - .06 * k, (0, 0, 1), 4, 5, .07, .7, .5, .1)
    ball(c, "D_Tail1", "shell", TAIL2, .36)
    tip = [TAIL2, V(0, 2.55, 3.0), V(0, 2.6, 3.9), V(0, 2.1, 4.5)]
    rod(c, "D_Tail1", "shell", tip, .32, .15, 7, 7)
    plate(c, "D_Tail1", "plate", (0, 2.35, 2.6), (0, 2.95, 3.7), .34, (0, 1, -.3), 4, 5, .06, .7, .5)
    spike(c, "D_Tail1", "bone", [(0, 2.12, 4.45), (0, 1.55, 4.7), (0, 1.15, 4.35)], .16, 5, 5)
    leg_of_drone(c, 1)
    leg_of_drone(c, -1)


def grub(c):
    off = V(SHIFT["G_"], 0, 0)
    ends = [V(0, 2.45, .28)] + SEG[1:] + [HEAD_AT]
    starts = [SEG[0] + V(0, .0, 0)] + SEG[1:]
    sizes = (.34, .56, .66, .54)
    spans = ((ends[0], SEG[1]), (SEG[1], SEG[2]), (SEG[2], SEG[3]), (SEG[3], HEAD_AT))
    for k, ((a, b), r) in enumerate(zip(spans, sizes)):
        part = f"G_Seg{k + 1}"
        a, b = a + off, b + off
        mid = a.lerp(b, .5)
        rod(c, part, "shell", [a, mid, b], r * .62, r * .62, 8, 3)
        ball(c, part, "shell", b, r * .62)
        ball(c, part, "shell", a, r * .55)
        # one plate over each ring, its hind edge ragged and standing up: nothing about it is round or smooth
        front, back = b + V(0, -.05, r * .62), a + V(0, .22, r * .9)
        plate(c, part, "plate", front, back, r * 1.12, (0, 0, 1), 4, 7, .09, .75, .15, .2)
        for sx in (1, -1):
            spike(c, part, "bone" if k == 2 else "shell", [mid + V(sx * r * .45, .1, r * .62), mid + V(sx * r * .9, .45, r * 1.2), mid + V(sx * r, .75, r * 1.35)], .12)
            spike(c, part, "fur", [mid + V(sx * r * .7, 0, r * .1), mid + V(sx * r * 1.3, .2, r * .25)], .1, 4, 3)
            foot = V(mid.x + sx * (r + .28), mid.y - .12, .03)
            rod(c, part, "shell", [mid + V(sx * r * .5, 0, -r * .2), mid + V(sx * r * 1.05, -.05, -r * .15), foot], .13, .025, 4, 4)
        spike(c, part, "bone", [mid + V(0, .05, r * .85), mid + V(0, .45, r * 1.35), mid + V(0, .8, r * 1.4)], .13)
    # the tail ends in a fork, not in a knob
    for sx in (1, -1):
        spike(c, "G_Seg1", "shell", [off + V(sx * .12, 2.3, .3), off + V(sx * .3, 2.75, .28), off + V(sx * .22, 3.05, .55)], .14, 5, 4)
    h = HEAD_AT + off
    face = [[V(h.x + x, h.y + y, h.z + z) for x, y in ((-w, -.05), (-w * .6, -.42), (0, -.55), (w * .6, -.42), (w, -.05))]
            for z, w in ((.42, .2), (.18, .46), (-.02, .34))]
    c.mesh("G_Head", "plate", sheet(face, .1), 24)
    ball(c, "G_Head", "shell", h, .34)
    rod(c, "G_Head", "shell", [h, h + V(0, -.45, .02)], .34, .18, 7, 3)
    spike(c, "G_Head", "goldline", [h + V(0, -.42, .34), h + V(0, -.3, .68), h + V(0, .02, .86)], .11)
    for sx in (1, -1):
        rod(c, "G_Head", "dark", [h + V(sx * .16, -.54, .12), h + V(sx * .33, -.40, .24)], .065, .02, 4, 3, .5)
        spike(c, "G_Head", "shell", [h + V(sx * .3, -.1, .35), h + V(sx * .65, -.2, .75), h + V(sx * .85, -.55, .7)], .08)
        # the upper jaws, fixed, hooked inwards
        spike(c, "G_Head", "dark", [h + V(sx * .24, -.42, -.04), h + V(sx * .66, -.85, -.02), h + V(sx * .34, -1.32, -.12), h + V(sx * .04, -1.38, -.2)], .17, 5, 6)
    j = JAW_AT + off
    ball(c, "G_Jaw", "shell", j, .18)
    for sx in (1, -1):
        spike(c, "G_Jaw", "dark", [j + V(sx * .12, 0, -.05), j + V(sx * .46, -.42, -.28), j + V(sx * .16, -.88, -.22)], .13, 4, 5)


def creature():
    c = Creature("Hive", "hive", (0, .1, 3.15), (0, -.4, 4.0))
    c.dense = {"D_Head": 1.6, "G_Head": 1.4}
    for name, surface, colour in (("shell", "chitin", TIMBER_DARK), ("plate", "plate", TIMBER), ("bone", "bone", BONE),
                                  ("goldline", "gold", GOLD), ("dark", "chitin", DARK), ("fur", "shortfur", FUR)):
        c.material(name, surface, colour)
    drone(c)
    grub(c)
    c.joint("D_Root", "HumanoidRootPart", "D_LowerTorso", ROOT_AT)
    c.joint("D_Waist", "D_LowerTorso", "D_UpperTorso", WAIST)
    c.joint("D_Neck", "D_UpperTorso", "D_Head", NECK)
    for s, sx in (("Right", -1), ("Left", 1)):
        at = lambda p: (p.x * sx, p.y, p.z)
        c.joint(f"D_{s}Wing", "D_UpperTorso", f"D_{s}Wing", at(WING))
        c.joint(f"D_{s}Shoulder", "D_UpperTorso", f"D_{s}UpperArm", at(SH))
        c.joint(f"D_{s}Hip", "D_LowerTorso", f"D_{s}UpperLeg", at(HIP))
        c.joint(f"D_{s}Knee", f"D_{s}UpperLeg", f"D_{s}LowerLeg", at(KNEE))
    c.joint("D_RightElbow", "D_RightUpperArm", "D_Lance", (-EL.x, EL.y, EL.z))
    c.joint("D_Tail1", "D_LowerTorso", "D_Tail1", TAIL1)
    off = V(SHIFT["G_"], 0, 0)
    # the grub bends from its middle: Seg3 is the body, the tail hangs off it backwards and the head forwards
    c.joint("G_Root", "HumanoidRootPart", "G_Seg3", SEG[2] + off)
    c.joint("G_Seg2", "G_Seg3", "G_Seg2", SEG[2] + off)
    c.joint("G_Seg1", "G_Seg2", "G_Seg1", SEG[1] + off)
    c.joint("G_Seg4", "G_Seg3", "G_Seg4", SEG[3] + off)
    c.joint("G_Head", "G_Seg4", "G_Head", HEAD_AT + off)
    c.joint("G_Jaw", "G_Head", "G_Jaw", JAW_AT + off)
    c.paint = paint
    return c


def paint(c):
    z, N = c.z, c.N
    n1 = c.noise(c.P, 1.6, 31, 3)
    n2 = c.noise(c.P, 4.5, 5, 3)
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def lay(colour, amount, only):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    drone_parts = ("D_LowerTorso", "D_UpperTorso", "D_Head", "D_RightWing", "D_LeftWing", "D_RightUpperArm", "D_LeftUpperArm", "D_Lance",
                   "D_LeftLowerArm", "D_Tail1", "D_LeftUpperLeg", "D_LeftLowerLeg", "D_RightUpperLeg", "D_RightLowerLeg")
    grub_parts = ("G_Seg1", "G_Seg2", "G_Seg3", "G_Seg4", "G_Head", "G_Jaw")
    edge = worn(c, drone_parts + grub_parts, .07)
    hard = c.mat("shell", "plate")
    lay(TIMBER_DARK, ramp(n1, .42, .70) * .6, hard)
    lay(TIMBER_WARM, ramp(N[:, 2], .1, .9) * .6 * ramp(n2, .35, .75), c.mat("plate"))
    # the drone's limbs and back: amber, so they hold at sixty studs
    limbs = c.on("D_LeftLowerLeg", "D_RightLowerLeg", "D_Lance", "D_LeftLowerArm", "D_LeftWing", "D_RightWing")
    lay(rgb(164, 104, 48), .75 + .2 * ramp(n1, .4, .6), limbs & hard)
    lay(rgb(172, 112, 54), ramp(c.y, .0, .35) * ramp(N[:, 1], -.1, .5) * .85, c.on("D_UpperTorso", "D_Tail1") & hard)
    lay(rgb(120, 78, 42), .55, c.on("D_LeftUpperLeg", "D_RightUpperLeg", "D_LeftUpperArm", "D_RightUpperArm") & hard)
    # the grub: tan back plates over a near black belly and legs
    grub = c.on(*grub_parts)
    back = ramp(N[:, 2], -.05, .6) * ramp(z, .45, .85)
    lay(rgb(184, 134, 78), back * (.8 + .2 * ramp(n2, .35, .65)), grub & c.mat("plate"))
    lay(rgb(24, 17, 14), ramp(-z, -.8, -.45) * .85, grub & c.mat("shell"))
    lay(rgb(214, 166, 104), edge * .85, hard & (limbs | c.mat("plate")))
    lay(rgb(150, 110, 76), edge * .75, hard & ~limbs & ~c.mat("plate"))
    lay(rgb(236, 222, 190), edge * .6, c.mat("bone", "fur"))
    lay(rgb(92, 72, 60), edge * .6, c.mat("dark"))
    c.colour[hard] *= (.40 + .60 * ramp(c.ao, .30, .92))[hard, None]
    ring = np.sin(z * 22 + c.noise(c.P, 1.8, 8, 2) * 9)
    c.colour[c.mat("plate")] *= (1 + .10 * ramp(ring, .55, .95) - .1 * ramp(-ring, .6, 1.0))[c.mat("plate"), None]
    lay(rgb(128, 108, 84), ramp(n1, .45, .72) * .6, c.mat("bone"))
    lay(rgb(84, 64, 48), ramp(n2, .58, .76) * .45, c.mat("bone"))
    c.colour[c.mat("bone")] *= (.6 + .4 * ramp(c.ao, .4, .95))[c.mat("bone"), None]
    c.metal[:] = np.minimum(c.metal, .12)
