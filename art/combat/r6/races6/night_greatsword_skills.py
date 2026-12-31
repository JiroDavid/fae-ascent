"""Cindren's heavy greatsword: the five abilities, in the stance and standard of night_greatsword.py (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_greatsword_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_greatsword_export.py

One picture each, none of them in the combo: a one arm reap from a split lunge (Q), a run with the tip ploughing the floor
and a flick to the sky (E), curled round the upright blade and then thrown wide open (R), a leap and the sword driven
in point first (C), a corkscrew into the air, the sun held up and dragged down (X).

Lengths and hit frames are fixed: the kit has to agree with the old clips of Data/Clips/cindren.
"""
import night_greatsword as G

HOME = G.STANCE


P, L, settle = G.P, G.L, G.settle


def begin(name, length, feel="heavy", lead=None):
    c = G.Two(name, length, feel=feel, lead=lead)
    c.guard(0)
    c.key(0, grip=1, grip_at=0.65)
    return c


def feet(c, rows):
    for f, right, left, *ride in rows:
        more = {"ride": ride[0]} if ride else {}
        c.key(f, right_foot=right, left_foot=left, **more)


def q():
    """Ember Cleave: the blade dragged out behind him, a long low lunge, both arms fling it flat across everything."""
    c = begin("q", 61)
    # the hips are round ahead of the blade
    c.hips_first = [(14, 0), (15, 25), (19, 0)]
    front = (0.05, -0.3, -1.45)
    c.sweep({
        0: {},
        8: P(-84, 16, -6, (0.95, -0.65, -0.8), x=0.2, y=-1.25, z=0.35, blade=-152, tilt=-4),
        12: P(-98, 20, -6, (1.05, -0.7, -0.65), y=-1.45, z=0.45, blade=-172, tilt=-8),
        18: L(-68, 34, -32, -10, bend=4, far=1.85, x=0, y=-1.52, z=-1.2, blade=-32, tilt=-10),
        20: L(-62, 34, -28, -10, side=4, bend=4, far=1.85, y=-1.52, z=-1.2, blade=64, tilt=-4),
        22: L(-44, 31, -2, -8, side=8, bend=12, y=-1.5, z=-1.15, blade=104, tilt=0),
        26: P(48, 28, 10, front, y=-1.45, z=-1.15, blade=104, tilt=12),
        30: P(62, 26, 10, (-0.1, -0.3, -1.35), y=-1.55, z=-1.1, blade=112, tilt=10),
        36: P(50, 6, 4, (-0.1, 0.0, -1.35), y=-0.85, z=-0.85, blade=104, tilt=34),
        43: P(34, -3, 0, (0.15, 0.1, -1.45), y=-0.45, z=-0.6, blade=128, tilt=44),
        50: P(8, 10, 2, (0.35, -0.1, -1.6), y=-0.9, z=-0.4, blade=120, tilt=56)}, blows=(18,), edges={f: (0, 1, 0) for f in (26, 34, 42)})
    c.key(12, head=(4, 0, 0))
    c.key(22, "out", head=(8, 0, 0))
    for name, f in dict(windup=9, trail_on=12, step=13, trail_off=26, recover=44).items():
        c.mark(name, f)
    c.guard(61, "inout")
    c.step("left_foot", 3, 9, (-0.8, -0.7, 0, 10), 0.25)
    c.step("right_foot", 10, 17, (0.85, -2.5, 0, 12), 0.6)
    c.step("left_foot", 17, 23, (-1.05, 1.1, 0, 55), 0.1)
    c.travel(10, 20, 4.0)
    # up out of the lunge: the feet come in under him
    c.step("right_foot", 30, 39, (0.9, -0.9, 0, 0), 0.4)
    c.step("left_foot", 33, 43, (-0.85, 0.15, 0, 20), 0.35)
    return c


def e():
    """Furnace Road: he runs with the point carving the floor behind him, plants, and flicks the whole road into the sky."""
    c = begin("e", 114)
    c.hips_first = [(36, 0), (41, 36), (47, 0)]
    run = dict(arm=-62, lift=-38, slide=0.45, inn=0, larm=20, llift=-20, lslide=0.3)
    c.sweep({
        0: {},
        10: dict(run, yaw=-34, lean=30, side=-4, x=0.1, y=-1.05, z=-0.3, blade=-168, tilt=-20),
        18: dict(run, yaw=-18, lean=34, y=-0.85, z=-0.4, blade=-174, tilt=-17, larm=-10, llift=-8),
        27: dict(run, yaw=-44, lean=32, y=-1.1, blade=-164, tilt=-20, larm=40, llift=-28),
        36: dict(run, yaw=-60, lean=30, y=-1.3, z=-0.45, arm=-66, blade=-150, tilt=-20, larm=-20, llift=-4),
        40: dict(yaw=-42, lean=26, y=-1.4, z=-0.7, arm=-60, lift=-44, blade=-118, tilt=-22, slide=0.6),
        44: dict(yaw=-38, lean=18, side=0, x=0, y=-1.15, z=-1.75, arm=0, lift=-12, blade=-40, tilt=-4, slide=0.7, inn=0,
                 larm=50, llift=-20),
        50: dict(yaw=16, lean=-8, y=-0.35, z=-1.35, arm=-4, lift=52, blade=8, tilt=70, larm=108, llift=-14),
        **settle(44 + 12, 80, lambda lean, y: dict(yaw=22, lean=lean, y=y, z=-0.8, arm=-2, lift=88 + (lean + 16), blade=12,
                                                  tilt=100 - (lean + 16), slide=0.65, larm=124, llift=-24 + 2 * (lean + 16)),
                 -16, 0.0),
        92: dict(yaw=2, lean=-4, y=-0.55, z=-0.55, arm=6, lift=40, blade=-30, tilt=122, slide=0.45, larm=84, llift=-34),
        100: dict(yaw=-16, lean=8, y=-0.75, z=-0.2, arm=20, lift=14, blade=-78, tilt=112, slide=0.3, larm=36, llift=-30)},
        blows=(44,))
    c.key(18, head=(-14, 0, 0))
    c.key(38, head=(-8, 0, 0))
    c.key(56, "out", head=(-16, 0, 0))
    for name, f in dict(windup=17, scrape=35, trail_on=36, step=37, trail_off=54, recover=66).items():
        c.mark(name, f)
    c.guard(114, "inout")
    c.step("left_foot", 3, 11, (-0.75, -1.5, 0, 6), 0.7)
    c.step("right_foot", 11, 20, (0.8, -1.5, 0, -8), 0.8)
    c.step("left_foot", 20, 29, (-0.75, -1.5, 0, 6), 0.8)
    c.step("right_foot", 29, 37, (1.05, 0.9, 0, -40), 0.6)
    c.step("left_foot", 37, 43, (-0.85, -1.8, 0, 0), 0.5)
    c.travel(5, 47, 8.0)
    c.live(44, 96, keys=((0, 0, 0, 0, 0, 0), (6, 0, 0, -8, 0, 0.1), (14, -12, 8, 4, 0.2, -0.3), (25, 12, -9, 16, -0.25, -0.45),
                         (36, -10, 9, 2, 0.2, -0.05), (43, 8, -7, 12, -0.18, -0.4)))
    return c


def r():
    """Phoenix Breath: curled small round the upright blade, then ripped round in a flat turn in the air and down wide."""
    c = begin("r", 113, lead=(6, 3))
    wide = ((1.2, 0.5, 0, -30), (-1.2, -1.0, 0, 8))
    # no step() in this clip: it would write the feet itself and drop the split of the turn
    c.key(4, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(12, left_foot=(-0.7, -0.5, 0, 8))
    c.spin(33, 47, turns=1, arm=-5, lift=2, feet=((1.4, 0.8, 1.0, -15), (-1.4, -0.8, 1.0, 10)), land=wide)
    c.arch = [(29, 0), (37, 28), (44, 28), (51, 0)]
    c.hips_first = [(32, 0), (36, 22), (40, 26), (46, 0)]

    c.key(30, grip_at=0.65)
    c.key(37, grip_at=0.55)
    c.key(48, grip_at=0.55)
    c.key(56, grip_at=0.65)

    def planted(lean, y):
        return P(6, lean, 0, (0.95, 0.15, -1.55), y=y, z=0.0, blade=8, tilt=76)

    c.sweep({
        0: {},
        14: P(-4, 24, 0, (0.15, -0.5, -1.45), x=0, y=-1.3, z=0.0, blade=-6, tilt=62),
        28: P(-12, 36, 0, (0.15, -0.6, -1.45), y=-1.6, z=0.1, blade=-6, tilt=60),
        35: P(-30, 40, 0, (0.3, -0.6, -1.45), y=-1.75, z=0.1, blade=-30, tilt=48),
        42: P(0, -4, 0, (0.3, 0.3, -1.5), y=1.3, z=0.0, blade=-40, tilt=2),
        50: P(0, -2, 0, (0.3, 0.3, -1.5), y=1.5, z=0.1, blade=-40, tilt=0),
        **settle(57, 96, planted, 30, -1.48)}, blows=(42,), edges={f: (1, 0, 0) for f in range(58, 99, 8)})
    c.key(14, head=(12, 0, 0))
    c.key(34, head=(24, 0, 0))
    c.key(43, "out", head=(-26, 0, 0))
    c.key(57, head=(10, 0, 0))
    c.key(82, head=(4, 0, 0))
    c.live(52, 98, turn=0.9)
    for name, f in dict(windup=20, trail_on=32, trail_off=50, recover=84, land=52).items():
        c.mark(name, f)
    c.guard(113, "inout")
    return c


def cinder():
    """Cinderfall: up with the sword turned point down over his head, and the whole of him drives it into the ground."""
    c = begin("c", 116)
    c.key(20, "inout", grip_at=0.5)
    c.key(90, grip_at=0.5)
    c.key(102, "inout", grip=1, grip_at=0.65)
    c.sweep({
        0: {},
        12: dict(yaw=-36, lean=30, side=-6, x=0.1, y=-1.55, z=0.2, arm=-2, lift=-20, blade=-74, tilt=6, slide=0.3, inn=8),
        18: dict(yaw=-22, lean=6, side=0, x=0, y=0.2, z=-0.1, arm=0, lift=20, blade=-58, tilt=-6, inn=24),
        26: dict(yaw=-10, lean=-6, y=2.0, z=0.1, arm=4, lift=76, blade=-14, tilt=-34, slide=0.35, inn=41),
        36: dict(yaw=2, lean=-20, y=2.45, z=0.2, arm=4, lift=106, blade=0, tilt=-42, slide=0.35, inn=47),
        42: dict(yaw=4, lean=-24, y=2.4, z=0.2, lift=104, tilt=-42, larm=10, llift=80),
        45: dict(yaw=2, lean=6, y=1.3, z=-0.4, lift=76, tilt=-66, inn=42),
        **settle(48, 84, lambda lean, y: L(-44, lean, -14, -52, bend=22, far=1.52, y=y, z=-0.7, blade=-14, tilt=-52 - (lean - 36) / 2),
                 37, -1.25),
        90: dict(yaw=-16, lean=10, y=-0.75, z=-0.4, arm=14, lift=16, blade=-20, tilt=8, slide=0.3, inn=12, larm=50, llift=-30, lslide=0.2),
        102: dict(yaw=-24, lean=2, y=-0.55, z=-0.1, arm=24, lift=10, blade=-100, tilt=46, slide=0.1, inn=4)}, blows=(48,), edges={f: (0, 1, 0) for f in (48, 62, 76)})
    feet(c, [(3, HOME["right_foot"], HOME["left_foot"], 0),
             (10, (1.05, 0.7, 0, -30), (-0.85, -0.85, 0, 6), 0),
             (16, (1.05, 0.7, 0, -30), (-0.85, -0.85, 0, 6), 0),
             (20, (0.75, 0.5, 0, -10), (-0.7, -0.5, 0, 0), 1),
             (32, (0.7, 1.3, 1.1, 0), (-0.7, 0.9, 1.4, 0), 1),
             (42, (0.7, 1.4, 1.2, 0), (-0.7, 1.0, 1.5, 0), 1),
             (45, (0.85, 0.7, 0.4, 0), (-0.8, -0.7, 0.5, 0), 1),
             (47, (1.0, 1.6, 0, -15), (-0.95, -1.3, 0, 5), 0),
             (78, (1.0, 1.6, 0, -15), (-0.95, -1.3, 0, 5), 0)])
    c.key(14, head=(6, 0, 0))
    c.key(34, head=(20, 0, 0))
    c.key(50, "out", head=(16, 0, 0))
    c.key(76, head=(12, 0, 0))
    c.live(48, 96, turn=0.6)
    for name, f in dict(windup=9, leap=16, apex=39, trail_on=42, trail_off=52, recover=80).items():
        c.mark(name, f)
    c.guard(116, "inout")
    return c


def x():
    """Falling Sun: two turns screw him up into the air, he lifts the sun, arches further and further back under it with
    his legs opening and hauls it down. The times of the two blows are the kit's."""
    c = begin("x", 184)
    c.spin(18, 56, turns=2, arm=-45, lift=2)

    def crater(lean, y):
        back = 46 - lean
        return L(-50, lean, -33, -14 + 0.5 * back, bend=5, y=y, z=-1.3, blade=-33, tilt=-14 + back)

    c.sweep({
        0: {},
        12: P(-76, 24, -8, (0.95, -0.65, -0.8), x=0.15, y=-1.5, z=0.3, blade=-158, tilt=-6),
        18: P(-78, 20, -6, (0.7, -0.4, -1.1), y=-1.5, z=0.3, blade=-154, tilt=-4),
        34: P(-50, 4, 0, (0.2, -0.1, -1.4), x=0, y=-0.2, z=0.0, blade=-122, tilt=2),
        56: P(-28, 0, 0, (0.2, 0.0, -1.4), y=1.3, blade=-84, tilt=10),
        62: P(-18, -4, 0, (0.2, 0.9, -1.3), y=1.7, blade=-50, tilt=52),
        67: P(-12, -12, 0, (0.2, 1.75, -0.55), y=2.0, blade=-10, tilt=92),
        76: P(-20, -8, 4, (0.3, 1.5, -1.1), y=1.6, blade=-20, tilt=76),
        86: P(-36, -18, -6, (0.35, 1.8, -0.6), y=2.0, blade=-26, tilt=122),
        96: P(-60, -30, -9, (0.55, 1.7, -0.45), y=2.4, z=0.3, blade=-40, tilt=166),
        99: P(-56, -20, -8, (0.6, 1.75, -1.35), y=2.0, z=0.3, blade=-46, tilt=150),
        101: P(-64, 6, -4, (0.45, 1.5, -1.4), y=1.1, z=-0.4, blade=-30, tilt=106),
        **settle(104, 148, crater, 46, -1.42),
        158: P(-10, 16, 0, (0.2, -0.3, -1.3), y=-0.95, z=-0.6, blade=40, tilt=40),
        172: P(-24, -2, 0, (0.4, -0.2, -1.2), y=-0.55, z=-0.1, blade=-80, tilt=62)}, blows=(67, 104))
    c.live(104, 156)
    c.key(74, grip_at=0.65)
    c.key(84, "inout", grip=1, grip_at=0.5)
    c.key(144, grip_at=0.5)
    c.key(156, "inout", grip_at=0.65)
    feet(c, [(3, HOME["right_foot"], HOME["left_foot"]),
             (11, (1.15, 0.9, 0, -45), (-0.9, -0.9, 0, 0)),
             (67, (0.55, 0.2, 2.2, 0), (-0.55, -0.4, 3.0, 0), 1),
             (78, (0.6, 0.6, 2.0, 0), (-0.6, -0.5, 2.2, 0), 1),
             (88, (1.0, 1.6, 1.8, 0), (-1.0, -1.1, 2.1, 0), 1),
             (96, (1.4, 2.3, 1.5, 0), (-1.4, -1.8, 1.3, 0), 1),
             (100, (1.0, 1.4, 2.0, 0), (-1.0, -0.6, 2.2, 0), 1),
             (103, (1.2, 1.3, 0, -20), (-1.0, -2.3, 0, 5), 0),
             (144, (1.2, 1.3, 0, -20), (-1.0, -2.3, 0, 5), 0)])
    c.key(14, head=(8, 0, 0))
    c.key(67, head=(-28, 0, 0))
    c.key(78, head=(6, 0, 0))
    c.key(96, head=(-28, 0, 0))
    c.key(107, "out", head=(14, 0, 0))
    c.key(115, head=(-8, 0, 0))
    c.key(129, head=(12, 0, 0))
    c.key(141, head=(-4, 0, 0))
    for name, f in dict(windup=16, trail_on=28, fall=84, trail_off=112, recover=146).items():
        c.mark(name, f)
    c.guard(184, "inout")
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": cinder, "x": x}
