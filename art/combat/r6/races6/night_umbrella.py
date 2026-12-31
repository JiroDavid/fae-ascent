"""Undra's umbrella on the six block body: idle, walk, the five hit combo and the two air blows (night 2026-12-31).
Reference: docs/combat/motion/umbrella.md. Open and closed are two weapons; the change falls on the strike.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_umbrella.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_umbrella_export.py

One idea a hit: Ebb, the drop with her back turned and the thrust that blooms; Backwash, the flat backhand cut and the long
stillness; Heel, the hop and the half circle into the floor; Eddy, the umbrella thrown like a wheel while she turns under
it; Breaker, the leap and the crashing lunge with the canopy thrown open ahead.
"""
import os
import sys
from math import sin, cos, tau, radians, degrees, asin, atan2, sqrt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import body6 as B
import rigmath as R
from clip6 import Six, fist
from flow6 import Flow
from heavy6 import smooth, way, least_roll
from rigmath import add, sub, mul, dot, size, unit, clamp

# fist to ferrule
TIP = 4.9
M.TIPS["umbrella"] = TIP
FLOOR_TIP = -2.85
SR = (1.5, B.SHOULDER, 0)

# side on, weight low and back, the shut umbrella riding on the right shoulder, the free hand open ahead
STANCE = {
    "hips": (0.05, -0.42, 0.08, -4, -32, 2), "head": (0, 0, 0),
    "right": fist("right", (-0.15, -0.55, -0.8), way(-158, 40), (0, -1, 0), 0.1),
    "left": fist("left", (0.05, -0.55, -0.85), (0.1, 0.5, -1)),
    "right_foot": (0.85, 0.75, 0, -42), "left_foot": (-0.65, -0.85, 0, -4),
    "grip": 0, "grip_at": 0.8}


class U(Flow):
    """A Flow whose ferrule rests on the floor instead of going into it, and whose thrown umbrella can fly a ring."""

    def __init__(self, name, length, feel="medium"):
        super().__init__(name, "umbrella", length, STANCE, feel=feel)
        self.creep = 0.35
        self.floor, self.ring = (0, length), None

    def frames(self):
        """ring: (release, catch, studs to each side, studs ahead). Out to her right, across far in front, home from the
        left, spinning the whole way: a straight flight hangs still on a screen seen from behind."""
        made = getattr(self, "made", None)
        out = super().frames()
        if self.ring and not made:
            a, b, side, ahead = self.ring
            first, last = out[a]["RW"], out[b]["RW"]
            for f in range(a + 1, b):
                x = (f - a) / (b - a)
                # quick away and quick home, a beat of hanging at the far end
                u = x + 0.6 * sin(tau * x) / tau
                base = add(mul(first.p, 1 - x), mul(last.p, x))
                at = add(base, (side * sin(tau * u), -0.5 * sin(tau * u / 2), -ahead * sin(tau * u / 2)))
                turned = R.from_quat(R.slerp(first.quat(), last.quat(), x), at)
                out[f]["RW"] = turned * R.rz(tau * 3 * x)
        return out

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        if resolved and self.floor[0] <= frame <= self.floor[1]:
            r = pose["right"]
            if r.point((0, 0, -TIP))[1] < FLOOR_TIP:
                d = mul(r.z, -1)
                y = clamp((FLOOR_TIP - r.p[1]) / TIP, -0.99, 0.99)
                flat = unit((d[0], 0, d[2]))
                k = sqrt(1 - y * y)
                pose["right"] = (B.carried(d, (flat[0] * k, y, flat[2] * k)) * r.rot()).at(r.p)
        return pose


def body(yaw, lean, side=0):
    return R.motion((0, 0, 0, *(degrees(a) for a in R.to_euler(
        R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))))))


def reach_row(torso, yaw, arm):
    d = torso.turn(unit(arm))
    az, el = degrees(atan2(-d[0], -d[2])), degrees(asin(clamp(d[1], -1, 1)))
    return dict(arm=(az - yaw + 180) % 360 - 180, lift=el, slide=size(arm) - B.REACH, inn=0)


def P(yaw, lean, side=0, hand=(0.1, -0.2, -1.4), **rest):
    """A row with the right fist at `hand`, seen by the torso (+x her right, -z ahead of the chest)."""
    return dict(yaw=yaw, lean=lean, side=side, **reach_row(body(yaw, lean, side), yaw, sub(hand, SR)), **rest)


def L(yaw, lean, az, el, side=0, bend=8, far=1.9, **rest):
    """A contact row: shoulder, right arm and umbrella one line."""
    torso = body(yaw, lean, side)
    d = torso.back(way(az, el))
    side_way = unit(sub((-1, 0, 0), mul(d, -d[0])))
    arm = add(mul(d, cos(radians(bend))), mul(side_way, sin(radians(bend))))
    return dict(yaw=yaw, lean=lean, side=side, **reach_row(torso, yaw, mul(arm, far)), **rest)


def over(az, el):
    """blade and tilt for an umbrella that has come over the top."""
    return dict(blade=-180 + az, tilt=180 - el)


def flip_over(c):
    s = c.seam
    if s and s["tilt"] > 90:
        s["blade"], s["tilt"] = s["blade"] + 180, 180 - s["tilt"]
    if s:
        s["blade"] -= 360 * round(s["blade"] / 360)


def marks(c, **at):
    for name, f in at.items():
        c.mark(name, f)


# ---------------------------------------------------------------- standing and walking
def idle():
    """Rain on still water: she sinks and rises, the umbrella rocks on her shoulder, a beat after her."""
    n = 192
    c = Six("undra_idle", "umbrella", n, STANCE, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, late, shift = sin(2 * a), sin(2 * a - 1.0), sin(a)
        c.key(f, "linear", hips=(0.05 + 0.1 * shift, -0.42 + 0.07 * breath, 0.08 - 0.06 * shift, -4 + 2 * breath, -32 + 4 * sin(a - 0.6), 2 + 2.5 * shift),
              head=(2 - 3 * breath, 8 * sin(a + 0.7), 2 * late), grip=0,
              right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"],
              right=fist("right", (-0.15, -0.55 + 0.05 * late, -0.8), way(-158 + 7 * sin(a - 1.2), 40 + 6 * late), (0, -1, 0), 0.1),
              left=fist("left", (0.05 - 0.08 * shift, -0.55 + 0.1 * late, -0.85), (0.1, 0.5 + 0.3 * late, -1)))
    return c


def walk():
    """A light step, the umbrella on her shoulder dipping after every footfall, the free arm swinging."""
    c = M.stride("undra_walk", 34, dict(
        weapon="umbrella", home=STANCE, free=0.55, duty=0.36, front=-1.2, back=1.35, heel=0.65, lift=0.5, wide=0.32,
        high=-0.2, bounce=0.12, sway=0.09, lean=7, nod=1.5, twist=8, turn=-4, roll=3, look=3))
    for f in range(c.length + 1):
        a = tau * f / c.length
        sink = cos(2 * a - 0.9)
        c.key(f, "linear", right=fist("right", (-0.1, -0.55 - 0.06 * sink, -0.8), way(-163 + 5 * sin(a - 0.6), 38 - 7 * sink), (0, -1, 0), 0.1))
    return c


# ---------------------------------------------------------------- the combo
def m1_1():
    """Ebb: down until the back knee nearly touches, back to the foe, the canopy trailing; then one straight line, and it
    shuts on the way in and blooms on the touch."""
    c = U("undra_m1_1", 50, feel="light")
    c.guard(0)
    c.shut(0)
    c.open(3)
    c.shut(15)
    c.open(20)
    c.lead = (3, 1.5)
    c.twirl(20, 44, "R", 1, axis=(0, 0, 1))
    c.sweep({
        0: {},
        5: dict(yaw=-78, lean=10, side=-3, x=0.1, y=-0.88, z=0.3, arm=14, lift=-12, slide=0.3, blade=-138, tilt=22),
        11: dict(yaw=-132, lean=26, side=-6, x=0.15, y=-1.21, z=0.6, arm=22, lift=-26, slide=0.3, blade=-188, tilt=-8),
        14: dict(yaw=-80, lean=22, y=-1.19, z=0.2, arm=-42, lift=-18, slide=0.3, blade=-112, tilt=-4),
        18: L(58, 20, -24, 2, side=4, bend=3, far=1.98, x=-0.1, y=-1.10, z=-0.9, blade=-24, tilt=2),
        30: L(66, 22, -20, -3, side=5, bend=3, far=1.9, x=-0.1, y=-1.16, z=-0.95, blade=-20, tilt=-4),
    }, blows=(18,))
    c.step("right_foot", 11, 17, (0.6, -2.1, 0, 20), lift=0.3)
    c.step("left_foot", 3, 9, (-0.8, 0.5, 0, -60), lift=0.2)
    c.travel(12, 19, 2.0)
    marks(c, windup=11, trail_on=13, hit1=18, trail_off=22, cancel=28, recover=34)
    c.guard(50, "inout")
    return c


def m1_2():
    """Backwash: wound to her left, shut, and whipped flat across her to full reach behind the right side. Head down,
    trunk folded, and then nothing moves but the water."""
    c = U("undra_m1_2", 54)
    c.start_from(m1_1(), 28)
    flip_over(c)
    c.open(0)
    c.shut(6)
    c.sweep({
        0: {},
        9: P(112, 6, side=6, hand=(0.0, 0.1, -1.3), x=-0.15, y=-0.8, z=-0.4, blade=142, tilt=14),
        12: P(96, 10, side=4, hand=(0.2, 0.0, -1.5), y=-0.91, z=-0.6, blade=118, tilt=4),
        16: L(-20, 22, -64, 4, side=-3, bend=14, far=1.99, x=0, y=-0.99, z=-1.0, blade=-64, tilt=-2),
        22: dict(yaw=-78, lean=38, side=-8, x=0.15, y=-1.24, z=-1.0, arm=-58, lift=6, slide=0.65, inn=0, blade=-128, tilt=10),
        29: dict(yaw=-78, lean=32, side=-7, y=-1.14, z=-1.0, arm=-56, lift=10, slide=0.6, blade=-122, tilt=14),
        36: dict(yaw=-88, lean=42, side=-9, y=-1.28, z=-1.05, arm=-62, lift=2, slide=0.6, blade=-138, tilt=2),
    }, blows=(16,))
    c.step("left_foot", 6, 14, (-0.85, -2.4, 0, -35), lift=0.35)
    c.travel(9, 18, 1.8)
    marks(c, windup=9, trail_on=11, hit1=16, trail_off=22, cancel=30, recover=38)
    c.guard(54, "inout")
    return c


def m1_3():
    """Heel: a hop, the point goes back, up and over her head and comes down half a circle later into the floor; she goes
    on sinking over the handle after it has stopped."""
    c = U("undra_m1_3", 62, feel="heavy")
    c.start_from(m1_2(), 30)
    flip_over(c)
    c.shut(0)
    c.sweep({
        0: {},
        8: dict(yaw=-52, lean=10, side=-2, x=0.05, y=-0.97, z=-0.3, arm=-40, lift=20, slide=0.4, inn=0, blade=-178, tilt=28),
        15: dict(yaw=-18, lean=-14, side=0, x=0, y=0.15, z=-0.2, arm=8, lift=78, slide=0.6, inn=22, blade=-186, tilt=62),
        19: dict(yaw=-6, lean=-8, y=0.3, z=-0.5, arm=6, lift=86, slide=0.6, inn=26, blade=-190, tilt=108),
        24: L(-4, 30, -54, -18, bend=6, far=1.99, x=-0.05, y=-1.16, z=-1.2, **over(-54, -18)),
        31: L(-8, 46, -56, -19, bend=10, far=1.9, x=-0.05, y=-1.55, z=-1.2, **over(-56, -19)),
        36: L(-2, 32, -52, -12, bend=10, far=1.95, x=-0.05, y=-1.15, z=-1.15, **over(-52, -12)),
        40: L(2, 42, -52, -17, bend=14, far=1.8, x=-0.05, y=-1.35, z=-1.15, **over(-52, -17)),
    }, blows=(24,))
    c.step("right_foot", 9, 22, (0.95, -2.0, 0, -5), lift=1.0)
    c.step("left_foot", 11, 23, (-1.0, -0.1, 0, -55), lift=0.8)
    c.travel(17, 26, 2.2)
    marks(c, windup=15, trail_on=17, hit1=24, trail_off=29, cancel=36, recover=44)
    c.guard(62, "inout")
    return c


def m1_4():
    """Eddy: the open canopy is scooped up through them and let go off the end of the cut. It flies out as a wheel while she
    turns once under it on one leg, cuts again on the way home and lands in her hand."""
    c = U("undra_m1_4", 76)
    c.floor = (0, 13)
    c.start_from(m1_3(), 36)
    flip_over(c)
    c.shut(0)
    c.open(5)
    up = dict(blade=-16, tilt=54)
    c.spin(24, 40, turns=1, arm=-80, lift=8, air=0.7, feet=((0.6, -0.3, 0.2, 0), (-0.85, 0.3, 1.5, 0)))
    c.sweep({
        0: {},
        7: dict(yaw=-92, lean=14, side=-8, x=0.15, y=-1.10, z=-0.1, arm=-10, lift=-30, slide=0.5, inn=0, blade=-128, tilt=-6),
        10: dict(yaw=-62, arm=-4, lift=-20, blade=-134, tilt=-6),
        14: L(18, 8, -26, 10, side=2, bend=8, far=1.95, x=0, y=-0.8, z=-0.7, blade=-26, tilt=10),
        18: P(28, -4, side=4, hand=(0.8, 0.7, -1.6), y=-0.4, z=-0.7, **up),
        40: dict(yaw=10, lean=6, side=0, x=0, y=-0.85, z=-0.8, arm=-12, lift=10, slide=0.5, inn=0, **up),
        44: P(20, 0, hand=(0.4, 0.2, -1.8), x=0, y=-0.8, z=-0.8, **up),
        50: P(-34, 14, side=-4, hand=(0.9, -0.3, -0.9), y=-1.08, z=-0.5, blade=-26, tilt=30),
        56: P(-40, 8, side=-3, hand=(0.8, -0.2, -1.0), y=-0.94, z=-0.4, blade=-36, tilt=34),
    })
    c.toss(17, 44, "R", "R", 0, 3, axis=(0, 0, 1))
    c.ring = (17, 44, 5.0, 7.0)
    c.travel(6, 15, 1.7)
    marks(c, trail_on=9, hit1=14, hit2=36, trail_off=44, cancel=48, recover=56)
    c.guard(76, "inout")
    return c


def m1_5():
    """Breaker: folded down under the open canopy, up into the air with it shut and drawn back over her shoulder, then
    down the longest lunge, the canopy thrown open ahead and one flat arm line behind."""
    c = U("undra_m1_5", 88, feel="heavy")
    c.start_from(m1_4(), 48)
    flip_over(c)
    c.open(0)
    c.shut(18)
    c.open(32)
    # the canopy pumps once more in the long lunge, a second push of water
    c.shut(44)
    c.open(48)
    c.twirl(32, 60, "R", 3, axis=(0, 0, 1))
    c.sweep({
        0: {},
        11: dict(yaw=-66, lean=34, side=4, x=0.05, y=-1.32, z=0.2, arm=44, lift=-14, slide=0.3, inn=0, blade=58, tilt=10,
                 larm=62, llift=-34, lslide=0.2),
        19: dict(yaw=-108, lean=8, side=-6, x=0.1, y=-0.5, z=0.3, arm=-10, lift=10, slide=0.2, blade=-150, tilt=40,
                 larm=40, llift=4),
        26: dict(yaw=-118, lean=-12, side=-8, y=0.95, z=-0.2, arm=8, lift=34, slide=0.3, blade=-178, tilt=44,
                 larm=8, llift=24),
        32: L(62, 28, -42, -5, side=5, bend=3, far=1.99, x=-0.15, y=-1.21, z=-1.3, blade=-42, tilt=-5,
              larm=92, llift=4, lslide=0.6),
        39: L(74, 41, -36, -10, side=7, bend=3, far=1.99, x=-0.2, y=-1.38, z=-1.5, blade=-36, tilt=-10,
              larm=104, llift=16, lslide=0.6),
        47: L(66, 30, -40, -4, side=5, bend=5, far=1.9, x=-0.1, y=-1.24, z=-1.2, blade=-40, tilt=-3,
              larm=82, llift=0, lslide=0.5),
        58: L(72, 34, -38, -9, side=6, bend=4, far=1.95, x=-0.15, y=-1.32, z=-1.3, blade=-38, tilt=-9,
              larm=86, llift=8, lslide=0.5),
    }, blows=(32,))
    c.step("right_foot", 19, 31, (0.55, -2.7, 0, 25), lift=1.4)
    c.step("left_foot", 17, 30, (-0.9, 0.55, 0, -70), lift=1.2)
    c.travel(19, 33, 3.2)
    marks(c, windup=18, trail_on=26, hit1=32, trail_off=37, cancel=54, recover=60)
    c.guard(88, "inout")
    return c


# ---------------------------------------------------------------- in the air
TUCK = ((0.55, -0.75, 1.95, 0), (-0.55, -0.35, 1.7, 0))
AIR = ("yaw", "pitch", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "inn")


def whirl(c, rows, first, last):
    """The middle of the torso is placed (cx, cy, cz); arm, lift (the fist) and baz, bel (the umbrella) are seen by the
    torso, so they go round with it however it turns."""
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] or [(first, 0)] for n in AIR}
    path = []
    for f in range(first, last + 1):
        v = {n: smooth(tracks[n], f) for n in AIR}
        turn = R.ry(radians(v["yaw"])) * R.rx(-radians(v["pitch"])) * R.rz(radians(v["roll"]))
        ang = tuple(degrees(a) for a in R.to_euler(turn))
        off = R.motion((0, 0, 0, *ang)).p
        hips = (v["cx"] - off[0], v["cy"] - off[1], v["cz"] - off[2], *ang)
        torso = R.motion(hips)
        aim = torso.turn(way(v["baz"], v["bel"]))
        joint = torso.point(SR)
        reach = unit(add(way(v["arm"], v["lift"]), (-sin(radians(v["inn"])), 0, 0)))
        hand = add(joint, mul(torso.turn(reach), B.REACH + v["slide"]))
        path.append((f, hips, torso, hand, aim))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    edges = least_roll(go, None, None)
    for (f, hips, torso, hand, aim), e in zip(path, edges):
        c.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(hand, aim, e))


def air1():
    """Spindrift: one knee up, the open canopy held out flat at arm's length, body and umbrella round twice and climbing."""
    c = U("undra_air1", 51, feel="light")
    c.standing = True
    c.floor = (99, 99)
    c.guard(0)
    c.shut(0)
    c.open(4)
    c.shut(45)
    whirl(c, {
        2: dict(yaw=-30, pitch=8, roll=0, cx=0, cy=-0.4, cz=0, arm=-20, lift=-20, slide=0.3, baz=-120, bel=20),
        7: dict(yaw=-85, pitch=14, roll=-6, cy=-0.55, arm=-55, lift=-8, slide=0.6, baz=-130, bel=6),
        13: dict(yaw=130, pitch=10, roll=10, cy=0.3, arm=-72, lift=4, slide=0.65, baz=-232, bel=12),
        20: dict(yaw=360, pitch=14, roll=14, cy=0.9, arm=-38, lift=8, baz=-128, bel=6),
        27: dict(yaw=570, pitch=6, roll=10, cy=1.15, arm=-70, lift=16, baz=-60, bel=24),
        33: dict(yaw=672, pitch=-6, roll=4, cy=0.9, arm=-62, lift=30, baz=-60, bel=50),
        40: dict(yaw=698, pitch=-4, roll=0, cy=0.2, arm=-16, lift=10, slide=0.3, baz=-90, bel=70),
        45: dict(yaw=689, pitch=4, cy=-0.25, arm=-14, lift=-24, slide=0.2, baz=-124, bel=44),
    }, 2, 45)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(8, "out", ride=1, gaze=0.3, right_foot=(0.55, 0.5, 0.5, 0), left_foot=(-0.6, -0.8, 1.9, 0))
    c.key(20, "inout", ride=1, gaze=0.3, right_foot=(0.7, 0.9, 0.9, 0), left_foot=(-0.6, -0.9, 2.0, 0))
    c.key(34, "inout", ride=1, gaze=1, right_foot=(0.65, -0.3, 0.8, 0), left_foot=(-0.7, 0.9, 1.0, 0))
    c.key(45, "inout", ride=0.4, right_foot=(0.8, 0.5, 0.2, -20), left_foot=(-0.65, -0.7, 0.4, 0))
    for f, lf in ((2, fist("left", (0, -0.5, -0.9), (0, 0.5, -1))), (9, fist("left", (-0.9, 0.25, -0.2), (-1, 0, 0), None, 0.3)),
                  (33, fist("left", (-0.95, 0.35, 0.1), (-1, 0, 0), None, 0.4))):
        c.key(f, "inout", left=(*lf[:3], "chest"), grip=0)
    marks(c, spin=8, trail_on=13, hit1=20, trail_off=34, recover=41)
    c.guard(51, "inout")
    return c


def air2():
    """Downpour: knees to her chest and a roll forward under the canopy, a long hang with it open and spinning overhead,
    then shut and straight down, ferrule first, into a deep squat."""
    c = U("undra_air2", 78, feel="heavy")
    c.standing = True
    c.floor = (32, 78)
    c.guard(0)
    c.shut(0)
    c.open(3)
    c.shut(29)
    c.open(50)
    c.shut(70)
    whirl(c, {
        2: dict(yaw=-20, pitch=-8, roll=0, cx=0, cy=-0.35, cz=0, arm=0, lift=20, slide=0.3, baz=0, bel=70),
        6: dict(yaw=0, pitch=40, cy=0.5, lift=70, slide=0.5, baz=0, bel=55, inn=10),
        12: dict(pitch=200, cy=0.9, lift=80, bel=75, inn=20),
        18: dict(pitch=340, cy=1.05, lift=90, bel=92, inn=26),
        23: dict(yaw=-10, pitch=336, cy=1.3, cz=0.1, arm=4, lift=100, slide=0.6, bel=118, inn=30),
        27: dict(yaw=-20, pitch=350, cy=1.1, lift=105, bel=140),
        31: dict(yaw=-6, pitch=386, cy=-0.3, cz=-0.6, arm=10, lift=30, baz=-10, bel=10, inn=8),
        34: dict(yaw=14, pitch=404, cy=-1.55, cz=-1.0, arm=4, lift=2, slide=0.7, baz=-36, bel=-22, inn=0),
        38: dict(yaw=16, pitch=410, cy=-1.85, lift=4, bel=-18),
        43: dict(yaw=14, pitch=398, cy=-1.6, lift=6, bel=-12),
        48: dict(yaw=12, pitch=406, cy=-1.82, lift=0, bel=-14),
        60: dict(yaw=-16, pitch=368, cy=-0.9, cz=-0.4, arm=0, lift=10, slide=0.4, baz=-20, bel=60),
        68: dict(yaw=-30, pitch=362, cy=-0.6, cz=-0.1, arm=-10, lift=-10, slide=0.2, baz=-140, bel=50),
    }, 2, 68)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(8, "out", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(17, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(24, "out", ride=1, gaze=1, right_foot=(0.55, 0.3, 0.6, 0), left_foot=(-0.55, -0.6, 1.5, 0))
    c.key(33, "in", ride=0, right_foot=(1.15, 0.8, 0, -45), left_foot=(-0.9, -1.7, 0, 0))
    c.key(56, right_foot=(1.15, 0.8, 0, -45), left_foot=(-0.9, -1.7, 0, 0))
    for f, lf in ((2, fist("left", (0, -0.4, -0.9), (0, 0.5, -1))), (10, fist("left", (0.3, -0.2, -0.9), (0, 0.5, -1))),
                  (24, fist("left", (-0.9, 0.3, -0.3), (-1, 0, 0), None, 0.3)), (35, fist("left", (-0.7, 0.3, 0.65), (-1, 0.3, 0.3), None, 0.4)),
                  (50, fist("left", (-0.75, 0.2, 0.6), (-1, 0.3, 0.3), None, 0.3))):
        c.key(f, "inout", left=(*lf[:3], "chest"), grip=0)
    c.twirl(20, 29, "R", 2, axis=(0, 0, 1))
    c.key(8, head=(-18, 0, 0))
    c.key(20, head=(15, 0, 0))
    c.key(36, "out", head=(8, 0, 0))
    marks(c, spin=6, trail_on=28, hit1=34, trail_off=39, recover=60)
    c.guard(78, "inout")
    return c


CLIPS = {"undra_m1_1": m1_1, "undra_m1_2": m1_2, "undra_m1_3": m1_3, "undra_m1_4": m1_4, "undra_m1_5": m1_5}
AIRS = {"undra_air1": air1, "undra_air2": air2}
LOOPS = {"undra_idle": idle, "undra_walk": walk}
