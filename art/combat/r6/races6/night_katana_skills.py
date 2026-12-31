"""Umbral's katana: the five abilities, in the stance and standard of night_katana.py (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_katana_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_katana_export.py

One picture each, none of them in the combo: the blade home, gone, and a drawing cut with the click that opens the wound
(Q); a low fan and then a whole turn lying flat in the air (E); the bomb slapped down and a back somersault (R); the point
driven into his own shadow and torn out into a mirror held before his face (C); the wheel over his head, the draw in the
sky, two cuts from two places, and the plunge (X).

Lengths, hit frames and marks are those of Data/Kits/umbral (the old clips of the game fix them in tests/kits.spec).
"""
from math import pi, sin

import night_katana as K
from night_katana import Kata, feet, whirl, SAYA, STANCE, fist, way, MOUTH_WAY, MOUTH_SLIDE

HR, HL = STANCE["right_foot"], STANCE["left_foot"]
MOUTH = fist("left", MOUTH_WAY, (0, -0.3, 0.95), (0, -1, 0), MOUTH_SLIDE)


class Skill(Kata):
    """A Kata whose point may sink into the floor between chosen frames."""

    def __init__(self, name, length, feel="light", sunk=()):
        super().__init__(f"umbral_{name}", length, feel=feel)
        self.sunk, self.standing = sunk, True

    def sample(self, frame, resolved=True):
        keep = K.FLOOR_TIP
        if any(a <= frame <= b for a, b in self.sunk):
            K.FLOOR_TIP = -3.5
        out = super().sample(frame, resolved)
        K.FLOOR_TIP = keep
        return out


def heads(c, rows):
    for f, nod, turn, *tilt in rows:
        c.key(f, "inout", head=(nod, turn, tilt[0] if tilt else 0))


def marks(c, **named):
    for m in [m for m in c.marks if m.startswith(("hit", "trail"))]:
        del c.marks[m]
    for name, f in named.items():
        c.mark(name, f)


def home(yaw, **more):
    """The right hand on the hilt at the mouth of the scabbard."""
    row = dict(yaw=yaw, arm=62, lift=-36, blade=yaw + 130, tilt=-16, slide=0.65, inn=0, **SAYA)
    row.update(more)
    return row


def q():
    """Blackglass Rush: the blade is put home, he sinks onto the hilt and is gone; one drawing cut at the far end; he
    stands with his back to it, shakes the blade, and the click of the guard opens the wound."""
    c = Skill("q", 74)
    c.creep = 0.3
    c.guard(0)
    c.sweep({
        0: dict(SAYA),
        4: dict(yaw=22, lean=14, side=0, x=0, y=-0.9, z=0.1, arm=20, lift=14, blade=78, tilt=44, slide=0.5, inn=0, **SAYA),
        7: home(36, lean=26, y=-1.2, z=0.2),
        11: home(56, lean=40, y=-1.52, z=0.35, side=-5),
        13: dict(yaw=46, lean=42, y=-1.52, z=-0.3, arm=56, lift=-26, blade=168, tilt=-10, slide=0.7, **SAYA),
        17: dict(yaw=-34, lean=36, side=2, y=-1.5, z=-1.1, arm=-26, lift=0, blade=-48, tilt=3, slide=0.7,
                 larm=72, llift=-30, lslide=0.4),
        21: dict(yaw=-62, lean=34, side=6, arm=-64, lift=8, blade=-116, tilt=10, larm=96, llift=-18, lslide=0.5),
        31: dict(yaw=-70, lean=37, side=7, y=-1.56, z=-1.15, arm=-76, lift=6, blade=-132, tilt=6, larm=104, llift=-16),
        34: dict(yaw=-30, lean=12, side=0, y=-0.7, z=-0.6, arm=-6, lift=30, blade=-14, tilt=76, slide=0.3,
                 larm=40, llift=-40, lslide=0.2),
        36: dict(yaw=-14, lean=6, y=-0.45, z=-0.35, arm=-60, lift=-22, blade=-84, tilt=-38, slide=0.7,
                 larm=10, llift=-50),
        39: home(14, lean=2, side=0, y=-0.3, z=-0.1, lift=-30),
        42: home(18, lean=10, y=-0.52),
        48: home(-6, lean=-4, side=-3, y=-0.22, lift=-34),
        55: home(-8, lean=-4, side=-3, y=-0.24, lift=-34),
        61: dict(yaw=40, lean=20, side=0, y=-0.9, z=0.1, arm=44, lift=-24, blade=182, tilt=-18, slide=0.65, **SAYA),
        66: dict(yaw=-6, lean=16, y=-0.75, z=-0.1, arm=8, lift=-30, blade=30, tilt=-30, slide=0.3, **SAYA)},
        blows=(17,))
    c.sheathe(7, 12)
    c.sheathe(39, 58)
    c.key(1, right_foot=HR, left_foot=HL, ride=0, gaze=1)
    feet(c, ((7, (0.8, -0.5, 0, -10), (-0.8, 0.8, 0, 40)),
             (12, (0.8, -0.5, 0, -10), (-0.8, 0.8, 0, 40)),
             (17, (0.9, 1.15, 0, -55), (-0.6, -2.9, 0, -5)),
             (32, (0.9, 1.15, 0, -55), (-0.6, -2.9, 0, -5)),
             (39, (0.55, 0.15, 0, -30), (-0.45, -0.6, 0, 5)),
             (56, (0.55, 0.15, 0, -30), (-0.45, -0.6, 0, 5)),
             (66, HR, HL)))
    heads(c, ((7, 8, 0), (11, 16, 0), (21, 4, 0), (31, 6, 0), (39, 0, 10), (42, 16, 14), (50, -12, 34), (55, -12, 34),
              (64, 0, 0)))
    c.guard(74, "inout")
    marks(c, windup=5, gone=11, trail_on=13, hit1=17, trail_off=22, hit2=42, recover=54)
    return c


def e():
    """Night Petals: coiled to the floor, one low sweep throws the first fan; he kicks off and turns a whole circle lying
    flat in the air for the wide one, and lands on one leg with the other straight out behind."""
    c = Skill("e", 72, feel="medium")
    c.floor = (0, 24)
    c.guard(0)
    whirl(c, {
        2: dict(pitch=10, yaw=10, roll=0, cx=0, cy=-0.6, cz=0, arm=0, lift=-30, slide=0.3, baz=30, bel=-20, inn=0),
        6: dict(pitch=32, yaw=56, cy=-1.3, cz=0.1, arm=60, lift=-18, slide=0.6, baz=112, bel=-6),
        9: dict(pitch=36, yaw=64, cy=-1.45, arm=70, lift=-14, baz=122, bel=-4),
        11: dict(yaw=10, arm=56, baz=112),
        13: dict(pitch=30, yaw=-14, cy=-1.35, cz=-0.7, arm=-8, lift=-2, slide=0.7, baz=-22, bel=4),
        16: dict(pitch=18, yaw=-44, cy=-1.1, cz=-0.7, arm=-54, lift=22, baz=-108, bel=22),
        20: dict(pitch=10, yaw=-56, cy=-0.95, cz=-0.6, arm=-70, lift=34, baz=-140, bel=30),
        24: dict(pitch=34, yaw=-30, cy=-1.35, cz=-0.4, arm=-60, lift=0, baz=-100, bel=0),
        28: dict(pitch=72, yaw=-120, roll=-8, cy=0.5, cz=-0.6, arm=-60, lift=8, baz=-140, bel=4),
        32: dict(pitch=86, yaw=-240, roll=-14, cy=1.35, cz=-0.8, arm=-80, lift=16, baz=-130, bel=8),
        36: dict(pitch=84, yaw=-326, roll=-10, cy=1.45, cz=-0.9, arm=-76, lift=20, baz=-70, bel=10),
        39: dict(pitch=60, yaw=-360, roll=0, cy=0.3, cz=-1.0, arm=-50, lift=10, baz=-60, bel=0),
        43: dict(pitch=70, yaw=-384, cy=-0.95, cz=-1.0, arm=-72, lift=40, slide=0.6, baz=-120, bel=30),
        47: dict(pitch=64, yaw=-378, cy=-0.8, arm=-78, lift=48, baz=-132, bel=38),
        54: dict(pitch=68, yaw=-381, cy=-0.95, arm=-74, lift=44, baz=-126, bel=34),
        63: dict(pitch=14, yaw=-366, cy=-0.6, cz=-0.2, arm=0, lift=-20, slide=0.4, baz=10, bel=-25),
    }, 2, 63)
    c.key(0, ride=0, gaze=1, right_foot=HR, left_foot=HL, left=MOUTH)
    feet(c, ((6, (1.0, -0.6, 0, -40), (-1.0, 0.9, 0, 40), 0),
             (16, (1.0, -0.6, 0, -40), (-1.0, 0.9, 0, 40), 0),
             (24, (0.7, -0.5, 0, 0), (-0.7, 0.5, 0, 20), 0),
             (30, (0.55, 0.3, 0.1, 0), (-0.55, 0.5, 0.5, 0), 1),
             (37, (0.55, 0.5, 0.5, 0), (-0.55, 0.2, 0.1, 0), 1),
             (41, (0.45, -0.9, 0, 0), (-0.55, 1.2, 0.9, 0), 0.4),
             (45, (0.45, -0.9, 0, 0), (-0.5, 2.0, 1.5, 0), 0.6),
             (54, (0.45, -0.9, 0, 0), (-0.5, 2.0, 1.6, 0), 0.6),
             (63, (0.8, -1.0, 0, -6), (-0.8, 0.8, 0, 42), 0)))
    out = way(96, 6)
    for f, d, more in ((6, (0.5, -0.5, -0.8), 0.3), (13, out, 0.4), (20, way(130, 30), 0.5), (30, way(100, 10), 0.6),
                       (38, way(100, 14), 0.6), (44, way(70, 60), 0.6), (54, way(74, 56), 0.6)):
        c.key(f, "inout", left=fist("left", d, (0, -0.3, 0.95), (0, -1, 0), more))
    c.key(64, "inout", left=MOUTH)
    heads(c, ((6, -12, -30), (13, -14, 0), (20, -10, 30), (32, -30, 0), (45, -46, 0), (54, -44, 0), (63, 0, 0)))
    c.guard(72, "inout")
    marks(c, trail_on=9, hit1=13, throw1=13, trail_off=17, hit2=36, throw2=36, land=41, recover=54)
    return c


def r():
    """Smoke Veil: the left hand lifts the bomb and slaps it down at his feet; a back somersault out of the burst; he
    lands on one knee behind the blade held level under his eyes."""
    c = Skill("r", 72, feel="medium")
    c.floor = (0, 20)
    c.guard(0)
    whirl(c, {
        2: dict(pitch=2, yaw=-4, roll=0, cx=0, cy=-0.55, cz=0, arm=-10, lift=-30, slide=0.3, baz=10, bel=-22, inn=0),
        8: dict(pitch=-22, yaw=-36, cy=-0.2, cz=0.3, arm=-84, lift=-6, slide=0.6, baz=-130, bel=16),
        11: dict(pitch=-24, yaw=-40, cy=-0.1, arm=-90, lift=0, baz=-140, bel=20),
        14: dict(pitch=52, yaw=30, cy=-1.55, cz=-0.6, arm=-80, lift=20, baz=-160, bel=36),
        18: dict(pitch=56, yaw=32, cy=-1.62, arm=-76, lift=26, baz=-166, bel=44),
        22: dict(pitch=24, yaw=8, cy=-1.3, cz=-0.3, arm=-40, lift=-20, baz=-80, bel=-10),
        26: dict(pitch=-50, yaw=0, cy=0.7, cz=0.1, arm=-30, lift=60, baz=-20, bel=60),
        30: dict(pitch=-170, cy=1.9, cz=0.3, arm=-24, lift=20, baz=0, bel=10),
        35: dict(pitch=-290, cy=1.5, cz=0.35, arm=-30, lift=-10, baz=10, bel=-30),
        39: dict(pitch=-348, yaw=10, cy=-0.3, cz=0.4, arm=-20, lift=20, baz=50, bel=0),
        43: dict(pitch=-332, yaw=34, cy=-1.66, cz=0.45, arm=28, lift=22, slide=0.6, baz=92, bel=4),
        47: dict(pitch=-344, yaw=28, cy=-1.45, arm=20, lift=30, baz=86, bel=6),
        55: dict(pitch=-338, yaw=31, cy=-1.55, arm=24, lift=27, baz=89, bel=5),
        64: dict(pitch=-358, yaw=-6, cy=-0.8, cz=0.15, arm=-6, lift=-30, slide=0.3, baz=0, bel=-24),
    }, 2, 64)
    c.key(0, ride=0, gaze=1, right_foot=HR, left_foot=HL, left=MOUTH)
    feet(c, ((8, (0.7, -0.6, 0, -10), (-0.7, 0.7, 0, 30), 0),
             (11, (0.7, -0.6, 0, -10), (-0.7, 0.7, 0, 30), 0),
             (14, (1.0, -1.4, 0, 0), (-1.0, 1.0, 0, 40), 0),
             (21, (1.0, -1.4, 0, 0), (-1.0, 1.0, 0, 40), 0),
             (27, (0.6, -0.8, 0.6, 0), (-0.6, -0.6, 0.8, 0), 1),
             (31, (0.6, -0.6, 1.5, 0), (-0.6, -0.4, 1.5, 0), 1),
             (37, (0.7, -0.4, 0.8, 0), (-0.7, 0.2, 0.9, 0), 1),
             (42, (1.0, -1.0, 0, -15), (-0.9, 1.9, 0.2, 40), 0),
             (56, (1.0, -1.0, 0, -15), (-0.9, 1.9, 0.2, 40), 0),
             (64, (0.8, -1.0, 0, -6), (-0.8, 0.8, 0, 42), 0)))
    seal = way(-36, 34)
    for f, d, more in ((5, way(20, 40), 0.4), (9, way(16, 100), 0.7), (11, way(14, 108), 0.7), (14, way(-4, -52), 0.7),
                       (19, way(-4, -56), 0.7), (26, way(80, 30), 0.5), (31, way(70, -20), 0.4), (38, way(60, 10), 0.5),
                       (43, seal, 0.4), (55, seal, 0.4)):
        c.key(f, "inout", left=fist("left", d, (0, -0.3, 0.95), (0, -1, 0), more))
    c.key(64, "inout", left=MOUTH)
    heads(c, ((9, 14, 14), (14, -6, -26), (19, -8, -26), (27, 8, 0), (43, -4, -26), (55, -6, -28), (64, 0, 0)))
    c.guard(72, "inout")
    marks(c, hit1=14, smash=14, land=42, recover=54)
    return c


def x_c():
    """Mirror of Night: the blade turned point down over his head and driven into his own shadow; it
    holds, he hauls on it, and it tears out to the sky; then it stands before his face like a mirror, two fingers on the
    flat, and is wiped away to the side as the two step out of it."""
    c = Skill("c", 78, feel="medium", sunk=((9, 28),))
    c.creep = 0.2
    c.guard(0)
    pull = {}
    for i, f in enumerate(range(16, 25, 2)):
        k = i / 4
        pull[f] = dict(yaw=(17 if i % 2 else 9), lean=28 - 8 * k, y=-1.2 + 0.2 * k + (0.07 if i % 2 else 0), z=-0.4,
                       arm=-34, lift=58 - 8 * k, blade=-40, tilt=-74, slide=0.4 + 0.25 * k, inn=0)
    c.sweep({
        0: dict(SAYA),
        5: dict(yaw=8, lean=-12, side=0, x=0, y=-0.2, z=0.2, arm=4, lift=62, blade=0, tilt=-60, slide=0.5, inn=14,
                larm=-10, llift=44),
        8: dict(yaw=10, lean=-20, y=-0.05, arm=4, lift=74, blade=0, tilt=-82),
        12: dict(yaw=14, lean=26, y=-1.15, z=-0.4, arm=-34, lift=58, blade=-40, tilt=-74, slide=0.5, inn=0, larm=0, llift=34),
        **pull,
        27: dict(yaw=16, lean=16, y=-1.2, z=-0.5, arm=4, lift=-20, blade=-6, tilt=-56, slide=0.7, inn=8,
                 larm=30, llift=-36),
        30: dict(yaw=-10, lean=-12, y=-0.2, z=-0.5, arm=-4, lift=58, blade=0, tilt=72, slide=0.7, inn=0,
                 larm=96, llift=-10, lslide=0.6),
        35: dict(yaw=-20, lean=-22, side=-5, y=0.05, z=-0.35, arm=-22, lift=76, blade=-20, tilt=112, slide=0.65,
                 larm=106, llift=4, lslide=0.6),
        41: dict(yaw=16, lean=2, side=0, y=-0.8, z=-0.3, arm=30, lift=14, blade=24, tilt=86, slide=0.3, inn=12,
                 larm=-28, llift=14, lslide=0.4),
        48: dict(yaw=20, lean=0, y=-0.9, arm=32, lift=8, blade=22, tilt=89, slide=0.3, larm=-30, llift=28),
        55: dict(yaw=24, lean=2, y=-0.95, arm=34, lift=8, blade=20, tilt=90, larm=-30, llift=38),
        60: dict(yaw=-44, lean=20, side=4, y=-1.15, z=-0.4, arm=-70, lift=-14, blade=-108, tilt=-14, slide=0.7, inn=0,
                 larm=80, llift=-10, lslide=0.5),
        68: dict(yaw=-48, lean=18, side=4, y=-1.05, arm=-74, lift=-18, blade=-118, tilt=-20, larm=70, llift=-20)},
        blows=(30,))
    c.key(1, right_foot=HR, left_foot=HL, ride=0, gaze=1)
    feet(c, ((7, (0.9, -0.5, 0, -20), (-0.9, 0.5, 0, 25)),
             (10, (1.25, -0.9, 0, -30), (-1.2, 0.8, 0, 35)),
             (28, (1.25, -0.9, 0, -30), (-1.2, 0.8, 0, 35)),
             (32, (0.8, -0.4, 0, -10), (-0.8, 0.5, 0, 25)),
             (56, (0.8, -0.4, 0, -10), (-0.8, 0.5, 0, 25)),
             (60, (1.1, -0.9, 0, -30), (-1.0, 0.8, 0, 45)),
             (68, (1.1, -0.9, 0, -30), (-1.0, 0.8, 0, 45))))
    heads(c, ((8, -16, 0), (12, 14, 0), (24, 18, 0), (32, -22, 0), (37, -26, 0), (43, 4, -8), (55, 8, -12, 8),
              (62, -6, 34), (68, -6, 30)))
    c.guard(78, "inout")
    marks(c, stab=12, trail_on=26, hit1=30, trail_off=36, recover=48)
    return c


def x():
    """Thousand Shadows: the blade goes up into a wheel over his head and lifts him with it; folded onto the hilt in the
    sky he draws and the needles fall; a flat cut from one side, a rising one from the other, the blade to the sun, and straight down with all of him. A long stillness, a slow rise, and the click."""
    c = Skill("x", 196, feel="medium", sunk=((134, 165),))
    c.creep = 0.25
    c.guard(0)
    w = 720
    c.sweep({
        0: dict(SAYA),
        8: dict(yaw=14, lean=-8, side=0, x=0, y=-0.85, z=0.1, arm=8, lift=62, blade=10, tilt=72, slide=0.6, inn=0,
                larm=70, llift=-24, lslide=0.4),
        15: dict(yaw=24, lean=-4, side=6, y=-0.9, arm=-6, lift=82, blade=100, tilt=14, slide=0.7),
        22: dict(yaw=6, lean=-10, side=-6, y=-0.4, arm=10, lift=80, blade=250, tilt=6, larm=96, llift=10),
        29: dict(yaw=-24, lean=-6, side=6, y=0.5, arm=-8, lift=84, blade=420, tilt=14),
        37: dict(yaw=10, lean=-12, side=-6, y=1.5, arm=8, lift=82, blade=580, tilt=4, larm=100, llift=24),
        46: dict(yaw=-10, lean=-14, side=4, y=2.3, arm=-4, lift=86, blade=w, tilt=20),
        53: dict(yaw=0, lean=-20, side=0, y=2.75, arm=0, lift=84, blade=w, tilt=70, larm=104, llift=34),
        61: home(62 + 0, lean=40, side=-6, y=2.35, lift=-34, blade=w + 192),
        67: home(70, lean=46, y=2.25, lift=-28, blade=w + 200),
        70: dict(yaw=-22, lean=-10, side=-4, y=2.75, z=-0.2, arm=-70, lift=14, blade=w - 50, tilt=18, slide=0.7,
                 larm=76, llift=20, lslide=0.6),
        74: dict(yaw=-40, lean=-22, side=-10, y=2.95, arm=-96, lift=30, blade=w - 122, tilt=34, larm=104, llift=34),
        81: dict(yaw=-36, lean=-18, side=-8, y=2.8, arm=-92, lift=26, blade=w - 116, tilt=28, larm=96, llift=26),
        85: dict(yaw=72, lean=26, side=0, x=-1.3, y=-1.3, z=0.2, arm=68, lift=-8, blade=w + 140, tilt=2, slide=0.3,
                 larm=96, llift=-8, lslide=0.4),
        88: dict(yaw=78, lean=30, y=-1.45, arm=72, lift=-8, blade=w + 156, tilt=0),
        91: dict(yaw=-8, lean=30, side=0, x=-1.2, y=-1.45, z=-1.0, arm=-2, lift=-6, blade=w - 36, tilt=-4, slide=0.7,
                 larm=40, llift=-20),
        96: dict(yaw=-66, lean=26, x=-1.3, y=-1.4, arm=-92, lift=12, blade=w - 128, tilt=16, larm=-10, llift=-14),
        99: dict(yaw=-60, lean=36, x=0.4, y=-1.2, z=-0.5, arm=-54, lift=-30, blade=w - 120, tilt=-22, slide=0.4,
                 larm=60, llift=-20),
        102: dict(yaw=-56, lean=42, side=8, x=1.3, y=-1.6, z=-0.4, arm=-46, lift=-40, blade=w - 140, tilt=-22,
                  slide=0.3, larm=30, llift=-30),
        106: dict(yaw=6, lean=2, side=0, x=1.3, y=-0.3, z=-0.8, arm=-14, lift=34, blade=w - 34, tilt=40, slide=0.7,
                  larm=90, llift=-30, lslide=0.5),
        111: dict(yaw=46, lean=-18, side=-8, x=1.1, y=1.4, z=-0.7, arm=34, lift=70, blade=w + 100, tilt=70,
                  larm=112, llift=-10),
        120: dict(yaw=14, lean=-28, side=0, x=0.3, y=4.2, z=0, arm=2, lift=86, blade=w, tilt=104, slide=0.6, inn=14,
                  larm=-12, llift=70, lslide=0.3),
        128: dict(yaw=0, lean=-32, x=0, y=4.5, z=0.1, arm=2, lift=80, blade=w, tilt=132, slide=0.6),
        133: dict(yaw=0, lean=-6, y=3.9, z=0, arm=2, lift=78, blade=w, tilt=-30, slide=0.5),
        138: dict(yaw=14, lean=28, y=-1.3, z=-0.8, arm=-36, lift=52, blade=w - 42, tilt=-76, slide=0.5, larm=80, llift=-8, inn=0),
        146: dict(yaw=16, lean=36, y=-1.55, arm=-36, lift=48, blade=w - 42, tilt=-76, slide=0.4, larm=94, llift=-16),
        156: dict(yaw=16, lean=33, y=-1.5, arm=-36, lift=48, blade=w - 42, tilt=-76),
        164: dict(yaw=-6, lean=16, y=-1.0, z=-0.4, arm=-10, lift=-6, blade=w - 14, tilt=-34, slide=0.7, inn=0,
                  larm=50, llift=-34),
        170: dict(yaw=-36, lean=0, side=4, y=-0.4, z=-0.2, arm=-72, lift=32, blade=w - 120, tilt=36,
                  larm=30, llift=-44),
        176: home(16, lean=6, side=0, x=0, y=-0.55, z=-0.1, blade=w - 214, lift=-34),
        180: home(20, lean=14, y=-0.8, blade=w - 210),
        186: home(14, lean=8, y=-0.6, blade=w - 216),
        190: dict(yaw=36, lean=20, y=-0.85, z=0.1, arm=44, lift=-24, blade=w - 180, tilt=-20, slide=0.65, **SAYA)},
        blows=(70, 91, 106, 138))
    c.sheathe(60, 67)
    c.sheathe(176, 188)
    c.key(1, right_foot=HR, left_foot=HL, ride=0, gaze=1)
    feet(c, ((8, (1.0, -0.9, 0, -20), (-1.0, 0.9, 0, 35), 0),
             (20, (1.0, -0.9, 0, -20), (-1.0, 0.9, 0, 35), 0),
             (30, (0.5, -0.3, 0.2, 0), (-0.5, 0.3, 0.5, 0), 1),
             (53, (0.5, 0.5, 0.2, 0), (-0.5, 0.2, 0.9, 0), 1),
             (61, (0.5, -1.4, 1.5, 0), (-0.5, -0.9, 1.8, 0), 1),
             (67, (0.5, -1.4, 1.5, 0), (-0.5, -0.9, 1.8, 0), 1),
             (71, (1.2, 0.9, 0.2, 0), (-0.8, -0.7, 1.3, 0), 1),
             (81, (1.2, 0.9, 0.2, 0), (-0.8, -0.7, 1.3, 0), 1),
             (85, (-0.3, -1.3, 0, -20), (-2.5, 1.4, 0, 40), 0),
             (88, (-0.3, -1.3, 0, -20), (-2.5, 1.4, 0, 40), 0),
             (91, (-0.4, 1.0, 0, -50), (-1.9, -2.9, 0, 0), 0),
             (96, (-0.4, 1.0, 0, -50), (-1.9, -2.9, 0, 0), 0),
             (102, (2.1, -0.9, 0, -30), (0.5, 1.1, 0, 40), 0),
             (105, (2.1, -0.9, 0, -30), (0.5, 1.1, 0, 40), 0),
             (111, (1.8, 0.0, 0.3, 0), (0.7, -0.6, 1.3, 0), 1),
             (120, (0.6, 0.8, 0.5, 0), (-0.6, 0.2, 1.1, 0), 1),
             (131, (0.6, 1.2, 0.9, 0), (-0.6, 0.9, 1.4, 0), 1),
             (135, (0.7, 0.3, 0.6, 0), (-0.7, 0.7, 0.8, 0), 1),
             (138, (1.3, -1.6, 0, -15), (-1.0, 1.5, 0.2, 45), 0),
             (158, (1.3, -1.6, 0, -15), (-1.0, 1.5, 0.2, 45), 0),
             (168, (0.7, -0.6, 0, -10), (-0.7, 0.6, 0, 30), 0),
             (188, (0.7, -0.6, 0, -10), (-0.7, 0.6, 0, 30), 0)))
    heads(c, ((8, -10, 0), (20, -16, 0), (46, -20, 0), (61, 20, 0), (67, 22, 0), (73, -16, 30), (81, -14, 28),
              (88, 4, -40), (96, 0, 40), (102, 6, 40), (111, -20, -30), (126, -26, 0), (131, 6, 0), (140, 18, 0),
              (150, 22, 0), (162, 0, 0), (170, -8, 24), (176, 6, 0), (180, 18, 0), (188, 4, 0)))
    c.guard(196, "inout")
    marks(c, lift=16, fold=57, trail_on=66, hit1=70, hit2=91, hit3=106, peak=120, hit4=138, trail_off=142, recover=160)
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": x_c, "x": x}
