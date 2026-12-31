"""Sword and shield against a boss that is down (the Terran kit, docs/combat/FINISH_GUIDE.md): "Keystone".

The sword is the chisel and the shield is the mallet, as a mason sets a wedge and drives it home.
    break ("Gatebreaker"): skip in behind the shield, stamp, run the sword in under the shield line, swing the shield
    wide, drive the pommel home with its face, then throw the boss off the blade with a shield blow while the sword
    tears out.
    kill ("Keystone"): the same entry, then three blows of the shield on the pommel, each wound up further than the last,
    the third from straight overhead. A held kneel on the hilt, the shield blow that breaks it off the blade.

Run (finish6.py does the work, this file is the kit):
    python3 races6/night_sword_shield_finish.py                export
    python3 races6/night_sword_shield_finish.py --check
    python3 races6/night_sword_shield_finish.py --film DIR [--only kill:big --step 3 --px 260]

Everything is seen from the attacker's root (-z ahead, x his right, floor at y -3)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
from heavy6 import smooth, way
from pair6 import Cut
from terran_home import shield

try:
    from night_sword_shield import STANCE
except ImportError:
    from terran_home import HOME as STANCE

# studs from the fist to the point, and to the end of the pommel behind it
TIP, POMMEL = 4.3, 0.65
# from the left fist to the front of the shield
FRONT = 0.65
# up: how far the point climbs into the boss (degrees). rise: how high the fist is then. heave: how much of the throw
# this size gets
SIZES = {
    "person": dict(up=12, rise=0.1, heave=1.0),
    "big": dict(up=28, rise=0.25, heave=0.7),
    "giant": dict(up=44, rise=0.4, heave=0.35),
}
# the left arm. gate: round the body from where the chest looks (90 left), rise: how high, sl: out of the shoulder,
# face, ftip: where the front of the shield looks. pom: 1 puts the front on the pommel, wherever that is
SHIELD = ("gate", "rise", "sl", "face", "ftip", "pom")
READY = dict(gate=6, rise=-18, sl=0.0, face=8, ftip=0, pom=0)


def feet(c, frame, right=None, left=None, ease=None):
    c.key(frame, ease, **{k: v for k, v in (("right_foot", right), ("left_foot", left)) if v})


def shielded(c, rows, last):
    """The left arm of every frame up to last, after the sword has been swept: it has to know where the pommel is."""
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in SHIELD}
    start = c.sample(0)["left"]
    made = []
    for f in range(1, last + 1):
        v = {n: smooth(tracks[n], f) for n in SHIELD}
        pose = c.sample(f, resolved=False)
        torso = R.motion(pose["hips"])
        yaw = R.to_euler(torso)[1] * 180 / 3.141592653589793
        front = way(v["face"], v["ftip"])
        arm = way(yaw + v["gate"], v["rise"])
        held = shield(torso.back(arm), front, slide=v["sl"])
        cf = R.grasp(torso.point(held[0]), held[1], held[2])
        pom = max(0.0, min(1.0, v["pom"]))
        if pom > 0:
            hand = c.sample(f)["right"]
            aim = R.mul(hand.z, -1)
            top = R.unit(R.sub((0, 1, 0), R.mul(aim, aim[1])))
            at = R.sub(hand.p, R.mul(aim, POMMEL + FRONT))
            on = R.grasp(at, R.cross(aim, top), R.mul(top, -1))
            q = R.slerp(cf.quat(), on.quat(), pom)
            cf = R.from_quat(q, R.add(R.mul(cf.p, 1 - pom), R.mul(on.p, pom)))
        if f < 8:
            x = f / 8
            cf = R.from_quat(R.slerp(start.quat(), cf.quat(), x), R.add(R.mul(start.p, 1 - x), R.mul(cf.p, x)))
        made.append((f, torso.inv() * cf))
    for f, cf in made:
        c.key(f, "linear", left=cf)


def drive(c, s, contact):
    """The first 'contact' frames of both versions: skip in behind the shield, stamp, chamber, run it through."""
    up, rise = s["up"], s["rise"]
    plant, coil, go = contact - 22, contact - 6, contact - 3
    rows = {
        0: {**READY},
        # the shield leads the skip like the prow of a boat, the sword trails low and far behind
        7: dict(yaw=-44, lean=20, side=0, x=0.0, y=-0.6, z=-0.2, arm=-62, lift=-34, blade=-150, tilt=-4, slide=0.3, inn=0,
                gate=-18, rise=4, sl=0.5, face=0, ftip=4),
        # stamped: deep behind the shield
        plant: dict(yaw=-48, lean=12, x=0.1, y=-1.15, z=0.1, arm=-66, lift=-30, blade=-60, tilt=6, slide=0.1,
                    gate=-6, rise=8, sl=0.45, face=4, ftip=6),
        coil - 6: dict(yaw=-66, lean=4, x=0.22, y=-1.1, z=0.55, arm=-72, lift=-28, blade=-10, tilt=up - 2, slide=-0.2,
                       gate=2, rise=12, sl=0.6, face=0, ftip=8),
        coil: dict(yaw=-80, lean=-2, x=0.3, y=-1.15, z=1.15, arm=-92, lift=-24, blade=-3, tilt=up + 1, slide=-0.35,
                   gate=10, rise=12, sl=0.65, face=-4, ftip=8),
        go: dict(yaw=-52, lean=8, x=0.2, y=-1.18, z=0.3, arm=-58, lift=-22, blade=-2, tilt=up, slide=-0.1,
                 gate=30, rise=12, sl=0.65, face=12, ftip=8),
        # in: the gate swings open, the point goes through where the shield was
        contact: dict(yaw=36, lean=27, x=-0.05, y=-1.15 + rise, z=-1.55, arm=-24, lift=-6 + up * 0.75, blade=0, tilt=up,
                      slide=0.65, inn=10, gate=112, rise=6, sl=0.55, face=96, ftip=0),
    }
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    feet(c, 7, (0.95, 0.5, 0.6, -20), (-0.8, -0.8, 0.75, 0), "out")
    feet(c, c.beats["meet"] - 1, (1.0, 0.85, 0.3, -35), (-0.85, -1.3, 0.5, 0))
    feet(c, plant, (1.1, 1.0, 0, -45), (-0.9, -1.25, 0, 6), "in")
    feet(c, go - 2, (1.1, 1.0, 0, -45), (-0.9, -1.25, 0, 6))
    feet(c, go + 1, (1.1, 0.9, 0, -45), (-0.8, -1.9, 0.6, 0), "out")
    feet(c, contact, (1.15, 0.85, 0, -50), (-0.75, -2.3, 0, 6), "in")
    c.event(2, "dash")
    c.event(plant, "plant")
    c.event(contact, "step")
    c.event(contact, "contact")
    return rows


def camera(c, *more):
    """Behind him and on the sword side, high enough to see over a kneeling boss's arm: the face of the shield, the
    pommel it strikes, the blade and the wound stand next to each other."""
    b = c.beats
    c.lens(0, (10.0, -0.4, 4.4), (0, -0.2, -3.0))
    c.lens(b["contact"] - 1, (9.0, -0.4, 3.6), (0, -0.4, -3.4))
    c.lens(b["contact"], (7.8, -0.6, 2.8), (0, -0.3, -3.4), cut=True)
    for f, at, look in more:
        c.lens(f, at, look)
    c.lens(b["cut"] + 4, (10.4, 0.0, 3.0), (0, -0.2, -3.2))
    c.lens(b["length"], (10.4, 0.2, 4.0), (0, -0.4, -3.0))


def settle(c, rows, last):
    n = c.beats["length"]
    shielded(c, rows, last)
    c.mark("recover", last)
    c.guard(n, "inout")
    feet(c, n - 4, STANCE["right_foot"], STANCE["left_foot"], "inout")


def breaking(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    c = Cut("sword_shield", "break", size, "sword_shield", STANCE, TIP,
            dict(meet=12, contact=38, hold=92, cut=98, free=120, length=148))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    hit = k + 28
    c.guard(0)
    rows = drive(c, s, k)
    in_ = dict(x=-0.05, arm=-24, lift=-6 + up * 0.75, blade=0, tilt=up, inn=10)
    rows.update({
        k + 7: dict(in_, yaw=40, lean=29, side=0, y=-1.18 + rise, z=-1.6, slide=0.65, gate=116, rise=8, sl=0.55, face=100, ftip=0, pom=0),
        # the shield goes out as far as it goes: the whole chest winds up behind it
        k + 17: dict(in_, yaw=50, lean=20, y=-1.0 + rise, z=-1.45, arm=-38, slide=0.5, gate=122, rise=30, sl=0.7, face=60, ftip=14, pom=0),
        hit - 5: dict(in_, yaw=52, lean=17, y=-0.95 + rise, z=-1.4, arm=-40, slide=0.45, gate=124, rise=36, sl=0.7, face=40, ftip=18, pom=0),
        # the mallet: the left shoulder comes all the way round behind the hilt
        hit: dict(in_, yaw=-36, lean=30, y=-1.3 + rise, z=-2.7, arm=34, slide=0.7, inn=16, gate=-34, rise=-10 + up * 0.5,
                  sl=0.7, face=0, ftip=up, pom=1),
        hit + 4: dict(in_, yaw=-28, lean=28, y=-1.26 + rise, z=-2.65, arm=28, slide=0.7, inn=16, gate=4, rise=2 + up * 0.5,
                      sl=0.7, face=0, ftip=up, pom=0.45),
        hit + 10: dict(in_, yaw=-42, lean=33, y=-1.27 + rise, z=-2.8, arm=40, slide=0.7, inn=16, gate=-36, rise=-10, sl=0.7, face=0, ftip=up, pom=1),
        # he draws the shield in to his chest and sinks on to his back leg
        out - 8: dict(in_, yaw=-4, lean=20, y=-1.35 + rise, z=-2.3, arm=-4, slide=0.55, gate=36, rise=-26, sl=-0.2, face=4, ftip=-8, pom=0),
        out: dict(in_, yaw=6, lean=17, y=-1.42 + rise, z=-2.2, arm=-8, slide=0.5, gate=44, rise=-32, sl=-0.3, face=0, ftip=-10, pom=0),
        # the sword tears out low and behind as the shield starts up
        out + 3: dict(yaw=-30, lean=12, y=-1.0, z=-2.1, arm=-50, lift=-10, blade=-12, tilt=up - 6, slide=0.3, inn=0,
                      gate=20, rise=-6, sl=0.3, face=0, ftip=10),
        cut: dict(yaw=-66, lean=-8, x=0.1, y=-0.35, z=-2.7, arm=-58, lift=-30, blade=-142, tilt=-10, slide=0.7,
                  gate=20, rise=12 + up * 0.6, sl=0.7, face=0, ftip=22),
        cut + 9: dict(yaw=-70, lean=-12, y=-0.4, z=-2.7, arm=-68, lift=-34, blade=-162, tilt=-16,
                      gate=40, rise=66, sl=0.7, face=8, ftip=70),
        b["free"]: dict(yaw=-62, lean=-4, x=0.1, y=-0.6, z=-2.1, arm=-66, lift=-32, blade=-156, tilt=-12, slide=0.5,
                        gate=40, rise=56, sl=0.6, face=8, ftip=56),
    })
    for f in (0, *(f for f in rows if f < k + 7)):
        rows[f].setdefault("pom", 0)
    swept = {f: {n: v for n, v in r.items() if n not in SHIELD} for f, r in rows.items()}
    c.sweep(swept, edges={k: (0, -1, 0), out: (0, -1, 0)}, blows=(k,))
    feet(c, k + 17, (1.15, 0.85, 0, -50), (-0.75, -2.3, 0, 6))
    feet(c, hit - 4, (1.15, 0.85, 0, -50), (-0.8, -2.4, 0.7, 0), "out")
    feet(c, hit, (1.2, -0.3, 0, -55), (-0.8, -3.4, 0, 8), "in")
    feet(c, out + 2, (1.2, -0.3, 0, -55), (-0.8, -3.4, 0, 8))
    feet(c, cut - 2, (1.1, -0.3, 0.8, -40), (-0.8, -3.4, 0, 8), "out")
    feet(c, cut, (0.9, -1.2, 0, -30), (-0.85, -3.4, 0, 10), "in")
    feet(c, b["free"], (0.95, -0.8, 0, -30), (-0.85, -3.0, 0, 10))

    c.depth = [(k, 1.9), (k + 7, 2.1), (hit - 4, 2.15), (hit, 3.2), (hit + 10, 3.3), (out, 3.3)]
    c.held(k, lean=0)
    c.held(k + 3, lean=10, head=-16, chest=8)
    c.held(k + 9, lean=8, head=-6, chest=6)
    c.held(hit - 4, lean=2, head=16, chest=10)
    c.held(hit, lean=-12 * h, head=34, chest=20)
    c.held(hit + 5, lean=-7 * h, head=-28, chest=-12)
    c.held(out - 8, lean=8, head=-22, chest=-8)
    c.held(out, lean=10, head=-20, chest=-6)
    c.freed(out + 3, at=(0, 0, 0.2), lean=8, head=-20, chest=-6)
    # the shield takes it off the blade: up, back, and three heavy steps before it has its feet again
    c.freed(cut + 1, at=(0, 0.2 * h, 0.5), lean=-10 * h, head=40, chest=22)
    c.freed(cut + 8, at=(-0.2, 1.1 * h, 2.6 * h), lean=-36 * h, roll=-10 * h, yaw=-12 * h, head=30, chest=14, home=0.8)
    c.freed(cut + 16, at=(0.3, 0, 3.4 * h), lean=12 * h, roll=9 * h, head=-30, chest=-16, home=1)
    c.freed(cut + 29, at=(-0.3, 0.3 * h, 3.8 * h), lean=-14 * h, roll=-7 * h, head=14, home=1)
    c.freed(b["length"], at=(0, 0, 2.0 * h), lean=-26 * h, head=-12, home=1)
    camera(c, (hit - 6, (8.4, 0.0, 3.2), (0, -0.3, -3.6)), (hit + 3, (6.4, 1.8, 2.8), (0, -0.5, -4.0)),
           (out - 2, (8.0, -0.2, 2.8), (0, -0.3, -3.8)))
    for f, what in ((k + 17, "sink"), (hit, "keyDrive"), (cut, "keyShove"), (out + 2, "rip"), (cut + 16, "stagger")):
        c.event(f, what)
    c.events.sort()
    settle(c, rows, b["free"])
    return c


def killing(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    c = Cut("sword_shield", "kill", size, "sword_shield", STANCE, TIP,
            dict(meet=12, contact=40, hold=132, cut=139, free=166, length=192))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    one, two, three = k + 19, k + 43, k + 76
    c.guard(0)
    rows = drive(c, s, k)
    in_ = dict(x=-0.05, arm=-24, lift=-6 + up * 0.75, blade=0, tilt=up, inn=10)

    def knock(lean, y, z, tilt, lift=0.0):
        """The front of the shield on the pommel."""
        return dict(x=-0.05, blade=0, yaw=-34, lean=lean, y=y + rise, z=z, arm=32, lift=-6 + up * 0.75 + lift, tilt=tilt,
                    slide=0.7, inn=16, gate=-34, rise=-10 + up * 0.5, sl=0.7, face=0, ftip=tilt, pom=1)
    rows.update({
        k + 7: dict(in_, yaw=38, lean=28, side=0, y=-1.18 + rise, z=-1.6, slide=0.65, gate=114, rise=8, sl=0.55, face=100, ftip=0, pom=0),
        # one: short, out to the side and back in
        one - 6: dict(in_, yaw=40, lean=20, y=-1.0 + rise, z=-1.45, arm=-34, slide=0.45, gate=110, rise=18, sl=0.6, face=50, ftip=10, pom=0),
        one: knock(28, -1.22, -2.15, up),
        one + 4: knock(29, -1.18, -2.18, up),
        # two: the shield goes right back behind him, the chest with it
        two - 9: dict(in_, yaw=46, lean=14, y=-0.95 + rise, z=-1.7, arm=-40, slide=0.4, gate=128, rise=30, sl=0.7, face=50, ftip=14, pom=0),
        two - 5: dict(in_, yaw=56, lean=10, y=-0.9 + rise, z=-1.65, arm=-44, slide=0.35, gate=136, rise=34, sl=0.7, face=40, ftip=16, pom=0),
        two: knock(33, -1.1, -2.6, up - 1),
        two + 5: knock(35, -1.12, -2.66, up - 1),
        # three: he stands up off it and lifts the shield to the sky, and holds it there
        two + 17: dict(in_, yaw=20, lean=4, y=-0.55 + rise, z=-2.2, arm=-20, slide=0.55, gate=30, rise=66, sl=0.7, face=0, ftip=60, pom=0),
        three - 10: dict(in_, yaw=26, lean=-12, y=0.1 + rise, z=-2.1, arm=-26, slide=0.5, gate=34, rise=88, sl=0.7, face=14, ftip=48, pom=0),
        three - 6: dict(in_, yaw=28, lean=-15, y=0.18 + rise, z=-2.1, arm=-28, slide=0.5, gate=36, rise=94, sl=0.7, face=16, ftip=54, pom=0),
        three - 2: dict(in_, yaw=-6, lean=16, y=-0.7 + rise, z=-2.6, arm=8, slide=0.65, gate=-14, rise=50, sl=0.7, face=0, ftip=30, pom=0.45),
        three: knock(40, -1.55, -3.05, up - 10, -8),
        three + 4: knock(43, -1.62, -3.1, up - 12, -9),
        # his weight stays on it
        out - 4: knock(40, -1.55, -3.05, up - 11, -8),
        out: dict(yaw=-20, lean=30, y=-1.45 + rise, z=-2.9, arm=20, lift=-14 + up * 0.75, blade=0, tilt=up - 10, slide=0.6, inn=12,
                  gate=30, rise=-22, sl=-0.2, face=0, ftip=-6, pom=0),
        out + 3: dict(yaw=-24, lean=12, y=-1.1, z=-2.5, arm=-40, lift=-14, blade=-8, tilt=up - 10, slide=0.3, inn=0,
                      gate=26, rise=-10, sl=0.1, face=0, ftip=8),
        # the face of the shield straight into it, the sword coming out low behind
        cut: dict(yaw=-72, lean=18, x=0.0, y=-0.95, z=-3.1, arm=-56, lift=-28, blade=-144, tilt=-12, slide=0.7,
                  gate=50, rise=6 + up * 0.5, sl=0.7, face=0, ftip=8),
        cut + 8: dict(yaw=-76, lean=16, y=-1.0, z=-3.15, arm=-66, lift=-30, blade=-164, tilt=-14,
                      gate=56, rise=20, sl=0.7, face=4, ftip=20),
        # he lets the sword trail and drops on to his knee behind the shield as it falls
        cut + 20: dict(yaw=-36, lean=12, y=-1.4, z=-2.3, arm=-50, lift=-30, blade=-130, tilt=-6, slide=0.4,
                       gate=28, rise=-40, sl=0.3, face=0, ftip=0),
        b["free"]: dict(yaw=-36, lean=13, y=-1.45, z=-2.2, arm=-52, lift=-22, blade=-118, tilt=8, slide=0.4,
                        gate=28, rise=-40, sl=0.3, face=0, ftip=0),
    })
    for f in (0, *(f for f in rows if f < k + 7)):
        rows[f].setdefault("pom", 0)
    swept = {f: {n: v for n, v in r.items() if n not in SHIELD} for f, r in rows.items()}
    c.sweep(swept, edges={k: (0, -1, 0), out: (0, -1, 0)}, blows=(k,))
    feet(c, k + 8, (1.15, 0.85, 0, -50), (-0.75, -2.3, 0, 6))
    for f, z in ((one, -2.9), (two, -3.35)):
        feet(c, f - 5, None, (-0.8, z + 0.2, 0.6, 0), "out")
        feet(c, f, (1.2, 0.85 + (z + 2.3) * 0.9, 0, -52), (-0.8, z, 0, 8), "in")
    feet(c, two + 8, (1.2, -0.1, 0, -52), (-0.8, -3.35, 0, 8))
    # up on to the front foot with the other leg drawn up under him, and down with all of it
    feet(c, three - 8, (1.05, -1.3, 1.1, -30), (-0.8, -3.35, 0, 8), "out")
    feet(c, three, (1.15, -0.7, 0, -45), (-0.85, -3.8, 0, 8), "in")
    feet(c, out + 2, (1.15, -0.7, 0, -45), (-0.85, -3.8, 0, 8))
    feet(c, cut - 2, (1.1, -1.2, 0.8, -35), (-0.85, -3.8, 0, 10), "out")
    feet(c, cut, (0.95, -1.7, 0, -30), (-0.85, -3.9, 0, 10), "in")
    feet(c, b["free"], (1.0, -1.2, 0, -40), (-0.85, -3.5, 0, 10))

    # the hilt goes further in with every blow
    c.depth = [(k, 1.8), (one - 4, 1.85), (one, 2.3), (two - 4, 2.35), (two, 2.8), (three - 4, 2.85), (three, 3.4), (out, 3.4)]
    c.held(k, lean=0)
    c.held(k + 3, lean=10, head=-16, chest=8)
    c.held(k + 10, lean=8, head=-6, chest=6)
    for f, hard in ((one, 0.55), (two, 0.8), (three, 1.3)):
        c.held(f - 4, lean=4, head=-12, chest=-4)
        c.held(f, lean=-12 * h * hard, head=34 * hard, chest=18 * hard)
        c.held(f + 5, lean=-6 * h * hard, head=-24 * hard, chest=-10 * hard)
    # it sags over the hilt and only the head still moves
    c.held(out - 6, lean=10, head=-30, chest=-14)
    c.held(out, lean=12, head=-32, chest=-14)
    c.freed(out + 3, at=(0, 0, 0.2), lean=9, head=-24, chest=-10)
    c.freed(cut + 1, at=(0, 0.1, 0.6), lean=-8 * h, head=38, chest=22)
    c.freed(cut + 9, at=(0, 0.6 * h, 2.0 * h), lean=-24 * h, roll=-6 * h, head=24, chest=12, home=0.6)
    # it hangs there, then the knees take it, one bounce
    c.freed(cut + 18, at=(0, 0.6 * h, 2.2 * h), lean=-24 * h, head=-20, chest=-10, home=0.8)
    c.freed(cut + 31, at=(0, -0.5 - 1.6 * (1 - h), 1.2 * h), lean=20, head=-24, chest=-14, home=1)
    c.freed(cut + 36, at=(0, -0.2 - 1.6 * (1 - h), 1.2 * h), lean=14, head=-12, chest=-8, home=1)
    c.freed(b["length"], at=(0, -0.3 - 1.4 * (1 - h), 1.0 * h), lean=10, head=-28, chest=-14, home=1)
    camera(c, (one, (7.8, 0.0, 2.8), (0, -0.4, -3.8)), (two + 4, (6.8, 1.6, 2.8), (0, -0.4, -4.0)),
           (three - 8, (9.4, -0.8, 3.4), (0, 0.6, -3.6)), (three + 3, (6.4, 2.0, 2.6), (0, -0.9, -4.0)),
           (out - 2, (8.0, 0.4, 2.8), (0, -0.8, -3.8)))
    for f, what in ((one, "keyKnock"), (two, "keyKnock"), (three, "slam"), (three, "keyDrive"), (cut, "keyShove"),
                    (out + 2, "rip"), (cut + 31, "fall")):
        c.event(f, what)
    c.events.sort()
    settle(c, rows, b["free"])
    return c


VERSIONS = {"break": breaking, "kill": killing}


if __name__ == "__main__":
    import finish6
    sys.modules["sword_shield"] = sys.modules[__name__]
    finish6.main(["--kit", "sword_shield", *sys.argv[1:]])
