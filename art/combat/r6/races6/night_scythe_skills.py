"""The scythe's five abilities, in the stance and standard of night_scythe.py (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_scythe_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_scythe_skills_export.py

One picture each, none of them in the combo: a wheel over his head and a long reap on one leg (Q), the scythe stood like a
grave post while his claw calls, then slammed out and dragged home (E), a run once round the planted haft with the claw on
the floor (R), a backhand as wide as he reaches and a drink with the haft across his shoulders (C), and the showpiece:
three turns in the air, the hook thrown at the moon, a somersault and the blade in the ground (X).

Lengths, hit frames and marks are the kit's as they were.
"""
from math import sin, cos, radians, degrees, asin, atan2, pi

import night_scythe as G
import rigmath as R
import body6 as B
from heavy6 import smooth, way
from rigmath import add, sub, mul, size, unit, clamp
import flow6

GRIP, SR, SL = G.GRIP, G.SR, G.SL
STANCE = G.STANCE
POINTS = ("hand", "claw")


def stance_row():
    hips = R.motion(STANCE["hips"])
    probe = G.Reap("probe", 2)
    probe.guard(0)
    pose = probe.sample(0)
    f = flow6.fields(pose)
    d = mul(pose["right"].z, -1)
    return dict(yaw=f["yaw"], lean=f["lean"], side=f["side"], x=hips.p[0], y=hips.p[1], z=hips.p[2],
                hand=hips.inv().point(pose["right"].p), claw=hips.inv().point(pose["left"].p),
                az=degrees(atan2(-d[0], -d[2])), el=degrees(asin(clamp(d[1], -1, 1))))


def angles(yaw, lean, side):
    turn = R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))
    return tuple(degrees(a) for a in R.to_euler(turn))


def torso_at(yaw, lean, side, x, y, z):
    """The torso with its middle at x, y, z (0, 0, 0 is standing upright), however far it is tipped."""
    ang = angles(yaw, lean, side)
    off = R.motion((0, 0, 0, *ang)).p
    return (x - off[0], y - off[1], z - off[2], *ang)


def draw(c, rows, pins=(), lead=(3, 1.5), edges=None):
    """rows: { frame: fields }. yaw, lean, side, x, y, z: the torso. hand, claw: the right and left fist, seen by the torso.
    az, el: where the blade points, seen from the root. A field left out goes on to its next row. The torso runs lead[0]
    frames ahead of the blade and the fist lead[1]. pins: (from, to, point) keeps the right fist on a spot of the world."""
    start = stance_row()
    first, last = min(rows), max(rows)
    rows = {f: dict(r) for f, r in rows.items()}
    for n, v in start.items():
        rows[first].setdefault(n, v)
    flat = {}
    for f, r in sorted(rows.items()):
        for n, v in r.items():
            for k, x in (zip((n + "0", n + "1", n + "2"), v) if n in POINTS else ((n, v),)):
                flat.setdefault(k, []).append((f, x))

    def at(n, f, ahead=0):
        s = ahead
        if s:
            s *= min(1, (f - first) / (2 * s), (last - f) / (2 * s))
        return smooth(flat[n], f + s)

    path = []
    for f in range(first, last + 1):
        body = torso_at(*(at(n, f, lead[0]) for n in ("yaw", "lean", "side", "x", "y", "z")))
        torso = R.motion(body)
        hand = torso.point(tuple(at(f"hand{i}", f, lead[1]) for i in range(3)))
        for a, b, spot in pins:
            w = clamp(min((f - a) / 4 + 1, (b - f) / 4 + 1), 0, 1)
            if w > 0:
                hand = add(mul(hand, 1 - w), mul(spot, w))
        shoulder = torso.point(SR)
        hand = G.ball(hand, shoulder, 2.15)
        claw = torso.point(G.ball(tuple(at(f"claw{i}", f, lead[1]) for i in range(3)), SL, 2.3))
        path.append((f, body, torso, hand, way(at("az", f), at("el", f)), claw))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    before = mul(c.sample(0)["right"].y, -1)
    found = G.one_edge_roll(go, {first: before, **(edges or {})}, before)
    for (f, body, torso, hand, aim, claw), e in zip(path, found):
        c.key(f, "linear", hips=body, right=torso.inv() * R.grasp(hand, aim, e),
              left=torso.inv() * R.grasp(claw, unit(sub(claw, torso.point(SL))), torso.turn((0, -1, 0))))
    c.edge = found[-1]


def begin(name, length, marks, standing=True):
    c = G.Reap("noxling_" + name, length)
    c.standing = standing
    c.guard(0)
    for mark, f in marks.items():
        c.mark(mark, f)
    return c


def head(c, rows):
    for f, nod, turn in rows:
        c.key(f, head=(nod, turn, 0))


def feet(c, rows):
    """(frame, ease, ride, right foot, left foot); None is where the stance has it."""
    for f, ease, ride, right, left in rows:
        c.key(f, ease, ride=ride, gaze=1 - ride, right_foot=right or STANCE["right_foot"],
              left_foot=left or STANCE["left_foot"])


OVER = (0.55, 2.05, -0.45)


def q():
    """Widow's Crescent. The scythe goes once round over his head at the length of one arm, sits back on his right
    shoulder, and is flung flat at them so far that only one leg stays on the floor."""
    c = begin("q", 90, dict(windup=11, trail_on=12, hit1=30, trail_off=38, recover=52), standing=False)
    draw(c, {
        0: {},
        5: dict(yaw=-10, lean=2, side=-4, x=0.1, y=-0.6, z=0.1, hand=(1.7, 1.5, -1.0), az=-20, el=14,
                claw=(-1.9, 0.2, -1.8)),
        10: dict(yaw=14, lean=-10, side=4, x=-0.1, y=-0.15, z=0.2, hand=OVER, az=95, el=12, claw=(-2.9, 0.9, -0.6)),
        15: dict(yaw=2, lean=-12, side=8, x=0.1, y=-0.3, z=0.35, hand=(0.8, 2.1, -0.1), az=205, el=10),
        20: dict(yaw=-62, lean=-4, side=-10, x=0.35, y=-1.25, z=0.55, hand=(2.1, 1.3, 0.55), az=238, el=16,
                 claw=(-1.1, 0.6, -2.0)),
        24: dict(yaw=-96, lean=-6, side=-12, x=0.4, y=-1.55, z=0.6, hand=(2.1, 1.0, 0.75), az=226, el=14,
                 claw=(-0.9, 0.5, -2.1)),
        30: dict(yaw=6, lean=26, side=4, x=0, y=-1.35, z=-1.2, hand=(1.55, 0.65, -1.95), az=322, el=-6,
                 claw=(-3.2, 0.1, 0.6)),
        35: dict(yaw=72, lean=30, side=12, x=-0.2, y=-1.3, z=-1.55, hand=(0.6, 0.55, -1.85), az=425, el=2,
                 claw=(-2.7, 0.9, 1.4)),
        40: dict(yaw=92, lean=28, side=16, x=-0.25, y=-1.2, z=-1.6, hand=(0.4, 0.75, -1.75), az=488, el=12,
                 claw=(-2.0, 1.3, 1.8)),
        56: dict(yaw=98, lean=34, side=18, y=-1.45, z=-1.55, hand=(0.35, 0.7, -1.75), az=500, el=7,
                 claw=(-2.3, 0.9, 1.7)),
        70: dict(yaw=86, lean=24, side=8, y=-1.2, z=-1.2, hand=(0.3, 0.1, -1.7), az=486, el=-4, claw=(-2.6, -0.2, 0.6)),
    }, edges={f: (0, -1, 0) for f in (30, 33, 36)})
    c.hands(11, False)
    c.stretch((0, 0), (6, 0.2), (12, 0.9), (22, 0.4), (30, 1.35), (44, 1.25), (64, 0.3), (90, 0))
    head(c, [(10, -8, 0), (22, 2, 0), (32, 12, 0), (60, 4, 0)])
    c.step("right_foot", 3, 13, (0.95, 0.75, 0, -30), 0.3)
    c.step("left_foot", 4, 13, (-0.8, -0.35, 0, 5), 0.2)
    c.step("right_foot", 14, 22, (1.05, 0.95, 0, -55), 0.35)
    c.step("left_foot", 22, 30, (-0.55, -2.35, 0, 30), 0.7)
    c.step("right_foot", 23, 31, (1.2, 1.35, 1.55, -30), 0.2)
    c.step("right_foot", 58, 70, (0.95, -0.5, 0, -30), 0.2)
    c.travel(22, 33, 2.6)
    c.guard(90, "inout")
    c.heave(40, 66, 0.2, 6)
    return c


def e():
    """Gravepull. The butt knocks on the ground and the scythe stands there like a post on a grave. He sinks beside it,
    rips his open claw up into the sky, then takes the haft in both fists, slams the point out as far as it goes and
    throws himself back to drag it home."""
    c = begin("e", 110, dict(stamp=10, windup=15, hit1=30, trail_on=56, hit2=62, trail_off=69, recover=80))
    post = (1.45, -0.5, -1.25)
    stood = dict(az=12, el=88)
    draw(c, {
        0: {},
        6: dict(yaw=-16, lean=-10, side=-2, x=0.05, y=0.05, z=0.15, hand=(0.9, 1.5, -1.4), claw=(-2.4, 0.1, -1.2), **stood),
        10: dict(yaw=-18, lean=14, side=0, x=0.05, y=-0.75, z=-0.15, hand=(1.6, -0.1, -1.5), claw=(-2.5, -0.4, -0.6),
                 **stood),
        17: dict(yaw=-24, lean=20, side=3, x=-0.2, y=-1.2, z=-0.3, hand=(1.75, 0.3, -1.3), claw=(-2.6, 0.7, -0.3)),
        24: dict(yaw=12, lean=48, side=8, x=-0.45, y=-1.8, z=-0.6, hand=(1.9, 0.75, -0.7), claw=(-1.9, -1.0, -1.75),
                 **stood),
        30: dict(yaw=-14, lean=-14, side=-6, x=-0.1, y=-0.35, z=-0.05, hand=(1.9, -0.3, -0.9), claw=(-2.0, 2.45, -0.7)),
        36: dict(yaw=-18, lean=-22, side=-8, x=-0.05, y=-0.25, z=0.05, hand=(1.9, -0.3, -0.85), claw=(-2.2, 2.5, -0.1),
                 **stood),
        43: dict(yaw=-22, lean=-18, side=-6, x=0, y=-0.3, z=0.05, hand=(1.9, -0.3, -0.85), claw=(-2.0, 2.4, -0.4),
                 **stood),
        50: dict(yaw=-72, lean=-24, side=-4, x=0.15, y=-0.3, z=0.45, hand=(1.2, 2.1, 0.1), az=-40, el=138,
                 claw=(-0.3, 1.9, -0.8)),
        55: dict(yaw=-30, lean=36, side=0, x=0, y=-1.25, z=-0.9, hand=(0.85, 0.55, -1.9), az=-30, el=-20,
                 claw=(-0.3, 0.35, -1.8)),
        58: dict(yaw=-28, lean=46, side=0, x=0, y=-1.55, z=-1.15, hand=(0.85, 0.4, -1.9), az=-30, el=-25,
                 claw=(-0.3, 0.3, -1.8)),
        63: dict(yaw=-78, lean=-20, side=-12, x=0.2, y=-1.5, z=0.55, hand=(1.1, -0.35, -1.4), az=-24, el=-20,
                 claw=(-0.2, -0.3, -1.7)),
        70: dict(yaw=-98, lean=-27, side=-14, x=0.3, y=-1.6, z=0.75, hand=(1.4, -0.5, -1.0), az=-44, el=-17,
                 claw=(-0.1, -0.4, -1.7)),
        84: dict(yaw=-90, lean=-21, side=-11, x=0.25, y=-1.45, z=0.65, hand=(1.4, -0.4, -1.05), az=-48, el=-15,
                 claw=(-0.3, -0.4, -1.7)),
        96: dict(yaw=-52, lean=-4, side=-5, x=0.15, y=-0.8, z=0.3, hand=(1.5, -0.3, -0.9), az=-52, el=-18,
                 claw=(-1.8, -0.9, -0.7)),
    }, pins=((8, 44, post),), lead=(2.5, 1),
        edges={f: (0.8, -0.55, 0) for f in (56, 58, 63, 70, 84)})
    c.hands(10, False, over=4)
    c.hands(49, True, at=GRIP, over=7)
    c.hands(86, True, at=GRIP)
    c.hands(96, False)
    c.stretch((0, 0), (46, 0), (56, 1.4), (62, 0.7), (72, 0.1), (110, 0))
    head(c, [(10, 6, 0), (24, 16, 0), (33, -24, 12), (44, -20, 10), (58, 14, 0), (68, -6, 0), (90, 4, 0)])
    feet(c, [(3, None, 0, None, None), (10, None, 0, (0.95, 0.6, 0, -35), (-0.8, -0.8, 0, 5)),
             (18, None, 0, (0.95, 0.6, 0, -35), (-0.8, -0.8, 0, 5)),
             (24, "out", 0, (1.15, 1.4, 0, -55), (-1.35, -1.2, 0, 35)),
             (44, None, 0, (1.15, 1.0, 0, -50), (-1.25, -1.0, 0, 30)),
             (55, "in", 0, (1.15, 1.0, 0, -50), (-0.9, -2.45, 0, -5)),
             (90, None, 0, (1.15, 1.0, 0, -50), (-0.9, -2.45, 0, -5)),
             (104, "inout", 0, None, None)])
    c.guard(110, "inout")
    c.heave(34, 45, 0.04, 2)
    c.heave(70, 92, 0.12, 3)
    return c


def r():
    """Withering Hex. The scythe is heaved up and the haft driven into the ground, then he runs one whole circle round it,
    low and laid out with the claw raking the floor, and at the end of it stands up tall and pulls the hex out."""
    length = 118
    c = begin("r", length, dict(windup=8, hit1=24, circle=30, trail_on=32, trail_off=57, windup2=58, hit2=66, recover=84))
    pole = (1.75, -0.45, -0.3)
    stood = dict(az=0, el=89)
    rows = {
        0: {},
        9: dict(yaw=-22, lean=-8, side=-4, x=0.05, y=-0.4, z=0.1, hand=(1.6, 0.9, -1.0), claw=(-1.0, 0.4, -1.8), **stood),
        17: dict(yaw=-8, lean=-18, side=0, x=0, y=0.55, z=0.0, hand=(1.6, 2.0, -0.7), claw=(0.0, 2.0, -1.1), **stood),
        20: dict(yaw=-6, lean=-16, side=0, x=0, y=0.65, z=0.0, hand=(1.6, 2.05, -0.65), claw=(0.0, 2.05, -1.05)),
        24: dict(yaw=0, lean=28, side=-6, x=0, y=-1.25, z=0, hand=(1.8, 0.35, -0.8), claw=(0.2, 0.3, -1.6), **stood),
    }
    # round the post: it stays at his right hand, he goes forwards, turning to his right
    for f in range(30, 59, 2):
        x = (f - 27) / 31
        gone = 360 * (x - 0.55 * sin(2 * pi * x) / (2 * pi))
        if f == 58:
            gone = 360
        th = radians(-90 - gone)
        radius = 1.75
        rows[f] = dict(yaw=-gone, lean=24, side=30, x=pole[0] + radius * sin(th), z=pole[2] + radius * cos(th), y=-1.35,
                       claw=(-3.1, -1.45, -0.55), hand=(2.3, 0.9, -0.2), az=0, el=89)
    rows.update({
        61: dict(yaw=-372, lean=36, side=10, x=0, y=-1.7, z=0, hand=(1.7, 0.2, -1.1), claw=(-0.4, -0.7, -1.6), **stood),
        66: dict(yaw=-350, lean=-20, side=-8, x=0, y=0.15, z=0.1, hand=(2.5, 1.4, -0.9), az=262, el=42,
                 claw=(-2.0, 2.45, -0.6)),
        73: dict(yaw=-346, lean=-28, side=-10, x=0, y=0.25, z=0.2, hand=(2.65, 1.3, -0.6), az=256, el=32,
                 claw=(-2.25, 2.5, 0.0)),
        86: dict(yaw=-352, lean=-22, side=-8, x=0, y=-0.05, z=0.2, hand=(2.65, 1.15, -0.65), az=258, el=27,
                 claw=(-2.3, 2.35, -0.1)),
        100: dict(yaw=-376, lean=0, side=-4, x=0.05, y=-0.5, z=0.1, hand=(2.1, 0.3, -0.9), az=290, el=5,
                  claw=(-2.0, -0.4, -1.0)),
    })
    draw(c, rows, pins=((24, 58, pole),), lead=(0, 0))
    c.hands(8, True, at=GRIP, over=5)
    c.hands(24, True, at=GRIP)
    c.hands(29, False, over=4)
    c.stretch((0, 0), (58, 0), (66, 0.6), (86, 0.4), (104, 0), (118, 0))
    head(c, [(17, -14, 0), (25, 14, 0), (40, 6, -20), (58, 14, 0), (68, -24, 0), (90, -10, 0)])
    wide = ((1.3, 0.55, 0, -40), (-1.3, -0.55, 0, 25))
    feet(c, [(3, None, 0, None, None), (9, None, 0, (0.8, 0.6, 0, -20), (-0.75, -0.6, 0, 5)),
             (24, "out", 0, (0.9, 0.85, 0, -30), (-0.9, -0.75, 0, 10))])
    # one footfall every 7 frames: each foot holds where the body will be in the middle of its stand
    def under(f, side):
        body = c.sample(int(f))["hips"]
        torso = R.motion(body)
        yaw = radians(body[4])
        p = add(torso.p, add(mul((cos(yaw), 0, -sin(yaw)), side * 0.8), mul((-sin(yaw), 0, -cos(yaw)), 0.3)))
        return p[0], p[2], 0, degrees(yaw)

    def at(f, side, name):
        swing, stand = 8, 6
        k = (f - 28 - (0 if side < 0 else 7)) % (swing + stand)
        base = f - k
        if k < stand:
            return under(clamp(base + stand / 2, 28, 58), side)
        x = (k - stand) / swing
        a, b = under(clamp(base + stand / 2, 28, 58), side), under(clamp(base + swing + stand * 1.5, 28, 58), side)
        turn = (b[3] - a[3] + 180) % 360 - 180
        s = x * x * (3 - 2 * x)
        return (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, 0.45 * sin(pi * x), a[3] + turn * s)
    for f in range(28, 60):
        c.key(f, "linear", ride=0, gaze=1, right_foot=at(f, 1, "right"), left_foot=at(f, -1, "left"))
    feet(c, [(65, "out", 0, wide[0], wide[1]), (100, None, 0, wide[0], wide[1]), (112, "inout", 0, None, None)])
    c.guard(length, "inout")
    c.heave(72, 98, 0.1, 3)
    return c


def c_():
    """Soul Sip. Curled right up with the blade round behind his left side, he throws it the other way, a backhand as
    wide as he can be made, and stands in that line. Then he lays the haft across his shoulders, leans back and drinks."""
    c = begin("c", 104, dict(windup=14, trail_on=23, hit1=28, trail_off=40, drink=44, recover=62), standing=False)
    mouth = (-0.25, 1.3, -1.05)
    draw(c, {
        0: {},
        8: dict(yaw=54, lean=26, side=6, x=-0.2, y=-1.45, z=0.0, hand=(-0.15, -0.2, -1.9), az=146, el=-6,
                claw=(-0.6, -0.3, -1.5)),
        18: dict(yaw=100, lean=40, side=10, x=-0.3, y=-1.95, z=0.3, hand=(-0.15, -0.35, -2.1), az=202, el=-8,
                 claw=(-0.75, -0.45, -1.4)),
        22: dict(yaw=104, lean=38, side=10, x=-0.3, y=-1.95, z=0.35, hand=(-0.25, -0.3, -1.95), az=208, el=-6,
                 claw=(-1.5, -0.3, -1.6)),
        25: dict(yaw=52, lean=36, side=4, x=-0.1, y=-1.8, z=-0.4, hand=(1.7, 0.45, -2.1), az=128, el=-8,
                claw=(-2.4, 0.2, -0.9)),
        28: dict(yaw=-6, lean=30, side=-4, x=0.1, y=-1.55, z=-1.1, hand=(2.6, 0.55, -1.55), az=-24, el=4,
                 claw=(-3.4, 0.9, 0.3)),
        34: dict(yaw=-70, lean=16, side=-24, x=0.45, y=-1.45, z=-1.25, hand=(3.5, 0.9, -0.3), az=-70, el=6,
                 claw=(-3.6, 0.2, 0.2)),
        41: dict(yaw=-76, lean=12, side=-28, x=0.55, y=-1.4, z=-1.2, hand=(3.5, 1.0, -0.2), az=-78, el=13,
                 claw=(-3.6, 0.1, 0.1)),
        50: dict(yaw=-16, lean=-22, side=-4, x=0.15, y=-0.45, z=-0.75, hand=(2.4, 1.1, 0.75), az=82, el=10, claw=mouth),
        58: dict(yaw=-6, lean=-28, side=-3, x=0.1, y=-0.4, z=-0.6, hand=(2.4, 1.15, 0.75), az=86, el=13, claw=mouth),
        76: dict(yaw=-32, lean=-46, side=8, x=0.2, y=-0.85, z=-0.55, hand=(2.4, 1.1, 0.75), az=78, el=9,
                 claw=(-0.3, 1.2, -1.1)),
        83: dict(yaw=-28, lean=-26, hand=(2.4, 1.9, -0.1), az=38, el=38),
        90: dict(yaw=-30, lean=-8, side=-2, x=0.1, y=-0.55, z=-0.2, hand=(2.2, 0.2, -0.5), az=-20, el=16,
                 claw=(-2.0, -0.6, -1.0)),
    }, lead=(4, 1.2), edges={f: (0, 1, 0) for f in (25, 28, 34, 41)})
    c.hands(6, True, at=GRIP, over=5)
    c.hands(18, True, at=GRIP)
    c.hands(23, False, over=3)
    c.stretch((0, 0), (22, 0), (28, 1.4), (41, 1.4), (52, 0.2), (104, 0))
    head(c, [(18, 14, 0), (30, 6, 0), (42, 0, 0), (54, -26, 0), (76, -30, 6), (92, 0, 0)])
    c.step("right_foot", 4, 14, (0.45, -0.7, 0, 30), 0.3)
    c.step("left_foot", 5, 15, (-0.9, 0.45, 0, 55), 0.3)
    c.step("right_foot", 19, 28, (1.6, -1.9, 0, -55), 0.7)
    c.step("left_foot", 21, 29, (-1.3, 1.35, 0, 20), 0.3)
    c.step("right_foot", 42, 52, (1.0, 0.1, 0, -30), 0.4)
    c.step("left_foot", 46, 56, (-0.85, -0.75, 0, 5), 0.4)
    c.travel(21, 29, 2.8)
    c.guard(104, "inout")
    c.heave(34, 42, 0.05, 2)
    c.heave(56, 86, 0.18, 7)
    return c


def x():
    """Black Eclipse. He sinks round the scythe and leaves the ground, turns three times with the blade out over his head,
    faster and faster, throws the point at the sky, hangs, stretches to set the hook, wrenches it down, goes head over
    heels with it and buries it as far ahead as he can reach."""
    length = 218
    c = begin("x", length, dict(windup=6, rise=16, ring=24, trail_on=24, hit1=76, hook=108, hit2=118, fall=138,
                                hit3=150, trail_off=156, recover=180))
    c.floor = (0, length)
    wide_claw = (-3.6, 0.9, 0.2)
    up = (1.7, 1.9, -0.6)
    rows = {
        0: {},
        8: dict(yaw=-50, lean=34, side=0, x=0.1, y=-1.9, z=0.2, hand=(0.0, -0.3, -1.6), az=60, el=-4,
                claw=(-0.7, -0.4, -1.4)),
        14: dict(yaw=-70, lean=42, side=0, x=0.1, y=-2.15, z=0.3, hand=(-0.2, -0.3, -1.55), az=80, el=-6,
                 claw=(-0.7, -0.4, -1.4)),
        22: dict(yaw=-20, lean=-22, side=0, x=0, y=1.4, z=0, hand=(2.7, 1.3, -0.4), az=-95, el=12, claw=wide_claw),
    }
    # the ring: three turns, each faster than the one before
    for f in range(28, 77, 4):
        t = (f - 22) / 54
        gone = 1080 * (0.45 * t + 0.55 * t ** 2.4)
        turn = radians(gone)
        rows[f] = dict(yaw=-20 + gone, lean=-18 - 16 * sin(turn), side=30 * cos(turn), x=0,
                       y=1.6 + 1.4 * t, z=0, hand=(2.35, 1.85, -0.35), az=-95 + gone, el=14 + 6 * sin(radians(gone)),
                       claw=(-3.5 + 2.2 * t, 0.9 + 1.5 * sin(turn / 2) ** 2, 0.2 - 1.2 * t))
    rows.update({
        # ring shut: the point thrown at the sky where the moon appears
        80: dict(yaw=1080 + 6, lean=-34, side=-6, x=0, y=3.1, z=0.2, hand=up, az=1080 + 20, el=62,
                 claw=(-3.4, -0.3, 0.4)),
        94: dict(yaw=1080 - 20, lean=-24, side=-10, x=0.1, y=3.0, z=0.4, hand=(2.6, 0.7, 0.1), az=1080 - 100, el=20,
                 claw=(-3.4, 1.0, 0.0)),
        102: dict(yaw=1080 - 76, lean=14, side=-6, x=0.2, y=2.2, z=0.8, hand=(1.9, -0.3, -0.4), az=1080 - 150, el=-20,
                  claw=(-1.2, 0.5, -1.9)),
        110: dict(yaw=1080 + 14, lean=-30, side=6, x=-0.1, y=3.5, z=-0.3, hand=(1.6, 2.45, -0.7), az=1080 + 6, el=58,
                  claw=(0.0, 2.1, -1.2)),
        115: dict(yaw=1080 + 10, lean=-34, side=6, x=-0.1, y=3.65, z=-0.3, hand=(1.6, 2.45, -0.65), az=1080 + 4, el=62,
                  claw=(0.0, 2.1, -1.2)),
        119: dict(yaw=1080 - 62, lean=42, side=-8, x=0.2, y=2.3, z=0.4, hand=(1.4, -0.5, -0.9), az=1080 - 40, el=-22,
                  claw=(0.1, -0.5, -1.5)),
        128: dict(yaw=1080 - 56, lean=50, side=-8, x=0.2, y=2.45, z=0.55, hand=(1.6, -0.45, -0.7), az=1080 - 100, el=-18,
                  claw=(-1.7, -0.4, -1.4)),
        137: dict(yaw=1080 - 20, lean=-28, side=0, x=0, y=3.4, z=0.2, hand=(2.0, 2.3, -0.1), az=1080 - 10, el=140,
                  claw=(-0.4, 2.0, -0.4)),
    })
    # head over heels on the way down, the blade held out over him as he goes round
    for f, gone, y, z, bel in ((141, 130, 2.9, -0.3, 92), (145, 265, 1.2, -0.9, 40)):
        rows[f] = dict(yaw=1080 - 20, lean=-28 + gone, side=0, x=0, y=y, z=z, hand=(1.0, 2.2, -0.4), az=1080 - 16,
                       el=bel, claw=(-0.5, 1.9, -0.8))
    rows.update({
        150: dict(yaw=1080 - 62, lean=360 + 26, side=-12, x=0.1, y=-1.6, z=-1.5, hand=(1.5, 0.75, -2.0), az=1080 - 14,
                  el=-26, claw=(-2.2, 3.0, 0.4)),
        156: dict(yaw=1080 - 70, lean=360 + 36, side=-16, x=0.1, y=-2.05, z=-1.55, hand=(1.5, 0.85, -2.0), az=1080 - 14,
                  el=-26, claw=(-1.9, 3.1, 0.6)),
        166: dict(yaw=1080 - 46, lean=360 + 12, side=-4, x=0, y=-1.2, z=-1.35, hand=(1.4, 0.3, -1.9), az=1080 - 18,
                  el=-25, claw=(-3.5, 1.5, 0.2)),
        176: dict(yaw=1080 - 20, lean=360 + 32, side=6, x=-0.1, y=-1.9, z=-1.5, hand=(1.3, 0.5, -1.9), az=1080 - 24,
                  el=-27, claw=(-2.2, -0.4, -1.2)),
        184: dict(yaw=1080 - 36, lean=360 + 40, side=0, x=0, y=-2.0, z=-1.5, hand=(1.35, 0.6, -1.95), az=1080 - 22,
                  el=-27, claw=(-1.0, -0.2, -1.7)),
        194: dict(yaw=1080 - 80, lean=360 - 14, side=-10, x=0.2, y=-0.5, z=-0.6, hand=(1.8, 1.9, 0.3), az=1080 - 150,
                  el=58, claw=(-1.6, -0.3, -1.6)),
        206: dict(yaw=1080 - 46, lean=360 - 4, side=-5, x=0.15, y=-0.55, z=-0.2, hand=(2.3, 0.3, -0.6), az=1080 - 100,
                  el=14, claw=(-1.9, -0.9, -0.8)),
    })
    draw(c, rows, lead=(3.9, 1.9), edges={f: (0.85, -0.5, 0) for f in (150, 156, 166, 176, 184)})
    c.hands(8, True, at=GRIP, over=6)
    c.hands(14, True, at=GRIP)
    c.hands(20, False, over=4)
    c.hands(109, True, at=GRIP, over=5)
    c.hands(124, True, at=GRIP)
    c.hands(130, False, over=4)
    c.stretch((0, 0), (20, 0.3), (40, 1.0), (60, 1.4), (94, 1.0), (102, 0.4), (110, 1.4), (116, 1.4), (124, 0.5),
              (137, 0.8), (150, 1.4), (182, 1.35), (196, 0.2), (218, 0))
    head(c, [(14, 18, 0), (26, -16, 0), (80, -30, 0), (110, -30, 0), (122, 16, 0), (137, -10, 0), (154, 14, 0),
             (180, 6, 0), (196, -12, 0)])
    tuck = ((0.6, -0.8, 1.5, 0), (-0.6, -0.5, 1.4, 0))
    trail = ((0.5, 0.9, 0.6, -10), (-0.55, 0.3, 1.1, 10))
    split = ((1.45, 1.9, 0, -45), (-1.35, -2.6, 0, 5))
    feet(c, [(3, None, 0, None, None), (12, None, 0, (1.2, 0.8, 0, -40), (-1.1, -0.9, 0, 10)),
             (20, "out", 1, *trail), (50, None, 1, (0.9, 0.3, 0.8, 0), (-0.8, -0.5, 0.9, 0)),
             (72, None, 1, *tuck), (82, "out", 1, (0.75, -1.1, 1.0, 0), (-0.55, 1.1, 0.5, 0)),
             (100, None, 1, *tuck), (112, "out", 1, (0.4, 0.7, 0.1, 0), (-0.45, 0.4, 0.5, 0)),
             (121, "out", 1, *tuck), (129, None, 1, *tuck), (137, "out", 1, *trail), (143, None, 1, *tuck),
             (146, None, 1, *tuck), (150, "in", 0, *split), (184, None, 0, *split),
             (194, "inout", 0, (1.1, 0.8, 0, -40), (-1.1, -1.6, 0, 10)),
             (210, "inout", 0, None, None)])
    c.guard(length, "inout")
    c.heave(154, 182, 0.1, 3)
    c.heave(84, 96, 0.1, 3)
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": c_, "x": x}
