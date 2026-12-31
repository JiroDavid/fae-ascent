"""Cindren's light greatsword: the five abilities, in the stance and standard of night_light_greatsword.py.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_light_greatsword_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_light_greatsword_export.py

One picture each, none of them in the combo: flat behind his own left shoulder with the blade trailing (Q), a hop and the
point driven straight down, then thrown off it (E), a whole wheel of the blade beside him with the knee up and a stamp (R),
a run with the point ploughing and a corkscrew cut up to the sky (C), a corkscrew into the air, the blade held up to the
sun, a somersault and the fall (X). The lengths and hit frames here are the ones in Kits/light_greatsword.
"""
import night_light_greatsword as G

One, K, A, whirl, heads = G.One, G.K, G.A, G.whirl, G.heads
HOME = G.STANCE


class Planted(One):
    """A One whose point may go into the floor between two frames: the blade planted in the ground."""

    sunk, depth = (0, 0), 2.1

    def sample(self, frame, resolved=True):
        was = G.FLOOR_TIP
        a, b = self.sunk
        if a < frame < b:
            G.FLOOR_TIP = was - self.depth * min(1, (frame - a) / 5, (b - frame) / 5)
        try:
            return super().sample(frame, resolved)
        finally:
            G.FLOOR_TIP = was


def begin(name, length, kind=One):
    c = kind(name, length)
    c.guard(0)
    c.key(0, grip=0)
    return c


def marks(c, **named):
    # the gate asks for a step round the blow: q is carried by the server dash, c travels before it, the others stand
    c.standing = True
    for name, f in named.items():
        c.marks[name] = f
    c.made = None


def q():
    """Shoulder In: sunk low with the blade behind, then off the ground, flat, the left shoulder first; he bounces off what
    he hits and throws the blade up onto his own shoulder."""
    c = begin("q", 66)
    c.sweep({
        0: {},
        8: K(-34, 16, -1.45, -128, -30, -164, -10, 0.3, 12, -2, z=0.45, lslide=0.5),
        11: K(-46, 24, -1.5, -124, -30, -172, -8, 0.4, 5, -5, z=0.3, lslide=0.5),
        15: K(-70, 42, -0.55, -70, -16, -142, 6, 0.65, -18, -40, -8, z=-0.6),
        20: K(-84, 50, -1.0, -54, -14, -140, 12, 0.7, -32, -48, -12, z=-1.25),
        25: K(-60, 26, -1.15, -76, -22, -138, -2, 0.4, 30, -20, -4, z=-0.85),
        31: K(-10, -12, -0.5, -50, 24, -150, 38, 0.3, 90, -20, 6, z=-0.45),
        37: K(24, -10, -0.6, -26, 58, -170, 30, 0.3, 102, -36, 5, z=-0.45),
        45: K(8, 8, -1.05, -34, 44, -200, 40, 0.3, 66, -48, 0, z=-0.45),
        54: K(-10, 0, -0.55, -48, 20, -130, 36, 0.25, 52, -56, z=-0.2)}, blows=(20,))
    heads(c, (8, -14), (18, -26), (27, -4), (38, 8), (52, 0))
    marks(c, windup=8, trail_on=13, trail_off=24, recover=50, cancel=39)
    c.guard(66, "inout")
    # both feet off the floor for the charge
    c.step("right_foot", 11, 22, (0.95, 1.05, 0, -50), 1.15)
    c.step("left_foot", 12, 20, (-0.8, -1.6, 0, 4), 0.85)
    c.step("left_foot", 30, 40, (-0.75, -0.8, 0, 6), 0.35)
    c.step("right_foot", 40, 50, (0.9, 0.55, 0, -28), 0.3)
    return c


def e():
    """Backdraft: a hop with the blade swung up over him, the point driven down in front, a breath curled over it, and the
    blast throws him upright with the blade ripped out behind."""
    c = begin("e", 108, Planted)
    c.sunk = (30, 66)
    c.sweep({
        0: {},
        9: K(-30, 10, -1.3, -50, -20, -60, 8, 0.3, 40, -30, z=0.1),
        18: K(-6, -10, 0.25, -14, 62, -12, 58, 0.55, 80, 20, z=-0.3, lslide=0.4),
        27: K(4, -18, 0.95, -8, 80, 4, 24, 0.65, 104, 28, z=-0.5, lslide=0.4),
        31: K(4, 4, 0.2, -8, 56, -2, -40, 0.65, 100, 8, z=-0.8),
        36: K(6, 20, -1.5, -62, 22, -54, -70, 0.65, 112, 4, 2, z=-0.8, lslide=0.4),
        44: K(14, 27, -1.75, -68, 18, -52, -73, 0.6, 96, -30, 3, z=-0.8),
        52: K(2, 19, -1.6, -54, 24, -54, -71, 0.55, 80, -40, 2, z=-0.75),
        58: K(-30, -16, -0.5, -62, 30, -60, -20, 0.7, 108, 24, -8, z=-0.35, lslide=0.5),
        66: K(-50, -16, -0.3, -86, 30, -142, 30, 0.6, 118, 18, -8, z=0.0, lslide=0.5),
        76: K(-38, -4, -0.8, -66, -4, -128, 2, 0.4, 90, -20, -3, z=0.0),
        90: K(-26, 2, -0.55, -46, -28, -76, -14, 0.25, 50, -50, z=0.0)}, blows=(36,))
    heads(c, (10, -6), (24, -16), (38, 18), (52, 14), (62, -22), (76, 4))
    marks(c, windup=20, trail_on=26, trail_off=64, recover=82, cancel=68)
    c.guard(108, "inout")
    c.step("right_foot", 12, 34, (1.1, -0.55, 0, -30), 1.5)
    c.step("left_foot", 14, 33, (-0.95, -1.5, 0, 8), 1.7)
    c.step("left_foot", 54, 66, (-0.75, -0.8, 0, 6), 0.55)
    c.step("right_foot", 56, 68, (1.0, 1.0, 0, -36), 0.5)
    c.step("right_foot", 88, 98, (0.9, 0.55, 0, -28), 0.3)
    c.heave(40, 54, 0.1, 3)
    c.heave(68, 90, 0.1, 3)
    return c


def r():
    """Hearthbreaker: the blade goes one whole wheel beside him while the left knee comes up, the foot stamps and the blade
    lands a beat after it."""
    c = begin("r", 112)
    # the point never passes under him: the wheel leans out to his right, goes behind and comes over the top
    c.sweep({
        0: {},
        8: K(-10, 12, -0.95, -68, -24, -82, -22, 0.6, 50, -30, z=-0.2),
        15: K(-34, 4, -0.7, -100, -14, -142, -14, 0.65, 76, -10, z=0.0),
        22: K(-30, -8, -0.35, -128, 30, -184, 22, 0.55, 90, 6, -4, z=0.1, lslide=0.4),
        29: K(-18, -18, -0.15, -166, 80, -204, 80, 0.55, 82, 14, -6, z=0.2, lslide=0.5),
        35: K(-20, -16, -0.45, -168, 94, -208, 92, 0.55, 84, 8, -6, z=0.1, lslide=0.5),
        38: K(-14, 4, -1.0, -188, 108, -208, 108, 0.6, 92, -4, z=-0.4),
        42: K(10, 38, -1.55, -240, 190, -230, 200, 0.7, 126, -8, 4, z=-0.95, lslide=0.4),
        48: K(16, 46, -1.75, -248, 202, -232, 204, 0.65, 134, -2, 6, z=-1.0, lslide=0.4),
        56: K(-2, 28, -1.35, -232, 192, -230, 198, 0.6, 108, -22, 3, z=-0.9),
        66: K(22, 45, -1.75, -254, 200, -234, 201, 0.55, 128, -14, 7, z=-1.0),
        84: K(-20, 14, -0.95, -210, 196, -250, 196, 0.3, 76, -44, z=-0.5),
        96: K(-30, 0, -0.55, -200, 192, -234, 195, 0.25, 40, -58, z=-0.2)}, blows=(42,))
    heads(c, (10, 8), (27, -18), (36, -10), (44, 16), (60, 8), (84, -4))
    marks(c, windup=26, step=36, trail_on=10, trail_off=48, recover=86, cancel=68)
    c.guard(112, "inout")
    # the knee: the left foot hangs high while the blade goes over, and comes down before it
    c.step("left_foot", 13, 37, (-0.95, -1.75, 0, 4), 2.1)
    c.step("right_foot", 38, 45, (1.1, 0.95, 0, -40), 0.2)
    c.step("left_foot", 78, 90, (-0.75, -0.8, 0, 6), 0.35)
    c.step("right_foot", 90, 100, (0.9, 0.55, 0, -28), 0.3)
    c.heave(50, 80, 0.14, 6)
    return c


def furrow():
    """Furrow: bent right over with the point ploughing behind him through three strides, a plant, and a corkscrew that
    brings it up out of the ground to the sky."""
    c = begin("c", 112)
    run = dict(arm=-96, lift=-42, slide=0.55)
    c.sweep({
        0: {},
        9: K(-30, 34, -1.35, blade=-168, tilt=-22, larm=30, llift=-20, z=-0.3, **run),
        17: K(-10, 44, -0.95, blade=-176, tilt=-22, larm=-10, llift=-34, z=-0.7, **run),
        25: K(-38, 40, -1.3, blade=-166, tilt=-22, larm=96, llift=-30, z=-0.7, **run),
        30: K(-58, 36, -1.55, -108, -40, -186, -18, 0.55, 20, -10, z=-0.5),
        34: K(-80, 30, -1.7, -96, -36, -196, -16, 0.55, 8, -4, z=-0.4, lslide=0.5),
        39: K(92, 16, -1.15, -90, -28, 56, -18, 0.65, 90, -10, 6, z=-0.7),
        44: K(330, 4, -0.55, 4, 14, 334, 18, 0.7, 118, -16, 2, z=-0.95, lslide=0.4),
        50: K(392, -16, -0.05, -20, 76, 366, 80, 0.7, 112, -34, -6, z=-0.8, lslide=0.4),
        57: K(406, -20, -0.1, -24, 84, 374, 96, 0.65, 108, -40, -6, z=-0.75),
        66: K(384, -2, -0.6, -30, 66, 356, 110, 0.6, 90, -28, -2, z=-0.75),
        75: K(366, 14, -1.15, -44, 36, 336, 128, 0.4, 62, -44, 2, z=-0.65),
        85: K(354, -2, -0.55, -50, 14, 300, 100, 0.25, 58, -52, z=-0.5),
        96: K(344, 2, -0.6, -48, -14, 256, 40, 0.2, 56, -56, z=-0.4)}, blows=(44,))
    heads(c, (10, -20), (32, -24), (46, -6), (56, -26), (72, -10), (90, 0))
    marks(c, windup=30, trail_on=10, trail_off=54, recover=86, cancel=70)
    c.guard(112, "inout", turns=1)
    c.step("right_foot", 8, 17, (0.7, -1.7, 0, 0), 0.9)
    c.step("left_foot", 16, 25, (-0.7, -1.7, 0, 0), 0.9)
    c.step("right_foot", 24, 33, (0.9, -0.9, 0, -30), 0.7)
    c.step("left_foot", 37, 45, (-0.9, -1.35, 0, 10), 1.0)
    c.step("right_foot", 38, 48, (0.95, 0.75, 0, -34), 1.2)
    c.step("left_foot", 90, 100, (-0.75, -0.8, 0, 6), 0.3)
    c.step("right_foot", 98, 108, (0.9, 0.55, 0, -28), 0.3)
    c.travel(8, 36, 5.0)
    c.heave(56, 82, 0.07, 3)
    return c


def x():
    """Falling Star: wound down to the floor, round twice into the air (the first blow), held up to the sun, over in a
    somersault and driven into the ground (the second), where he stays."""
    c = begin("x", 192)
    whirl(c, {
        2: A(pitch=6, yaw=-24, roll=0, cx=0, cy=-0.5, cz=0, arm=-62, lift=-30, slide=0.25, baz=-80, bel=-16, larm=50, llift=-45),
        14: A(pitch=20, yaw=-66, cy=-1.35, arm=-100, lift=-30, slide=0.4, baz=-138, bel=-14, larm=20, llift=-12),
        30: A(pitch=28, yaw=-92, roll=4, cy=-1.6, arm=-112, lift=-24, slide=0.55, baz=-156, bel=-8, larm=4, llift=-4),
        38: A(pitch=30, yaw=-104, cy=-1.7, arm=-114, lift=-22, baz=-164, bel=-6, larm=-6, llift=0),
        44: A(pitch=16, yaw=40, roll=10, cy=-0.7, arm=-96, lift=-8, slide=0.65, baz=-104, bel=-10, larm=70, llift=-20),
        52: A(pitch=8, yaw=330, roll=-12, cy=0.55, arm=-90, lift=4, baz=-90, bel=2, larm=92, llift=-22),
        60: A(pitch=-2, yaw=620, roll=-8, cy=1.5, arm=-70, lift=40, baz=-72, bel=34, larm=96, llift=-20),
        68: A(pitch=-16, yaw=732, roll=-4, cy=1.8, arm=-14, lift=84, slide=0.7, baz=-6, bel=88, larm=96, llift=-14),
        74: A(pitch=-22, yaw=742, roll=0, cy=1.9, arm=-12, lift=88, slide=0.75, baz=-2, bel=98, larm=106, llift=-10),
        84: A(pitch=-8, yaw=704, roll=9, cy=2.25, arm=-14, lift=72, baz=-4, bel=82, larm=78, llift=-36),
        96: A(pitch=-24, yaw=664, roll=-8, cy=2.4, arm=-6, lift=88, baz=2, bel=100, larm=112, llift=-4),
        102: A(pitch=-18, yaw=680, roll=-2, cy=2.45, arm=-8, lift=84, baz=0, bel=92, larm=96, llift=-18),
        108: A(pitch=-30, yaw=712, roll=0, cy=2.4, arm=-52, lift=62, slide=0.6, baz=-60, bel=52, larm=70, llift=30),
        115: A(pitch=130, yaw=718, cy=2.3, cz=-0.4, arm=-56, lift=48, baz=-62, bel=44, larm=100, llift=10),
        121: A(pitch=292, yaw=720, cy=1.35, cz=-0.7, arm=-46, lift=56, slide=0.7, baz=-50, bel=50, larm=110, llift=0),
        126: A(pitch=396, yaw=734, cy=-1.05, cz=-1.0, arm=-58, lift=6, slide=0.75, baz=-56, bel=-4, larm=124, llift=-4),
        131: A(pitch=408, yaw=736, cy=-1.4, cz=-1.05, arm=-62, lift=-4, baz=-58, bel=-10, larm=136, llift=6),
        142: A(pitch=396, yaw=732, cy=-1.15, cz=-1.0, lift=4, arm=-60, slide=0.65, baz=-56, bel=2, larm=116, llift=-20),
        156: A(pitch=402, yaw=734, cy=-1.3, cz=-1.0, lift=0, baz=-58, bel=-4, larm=124, llift=-16),
        168: A(pitch=372, yaw=716, roll=0, cy=-0.75, cz=-0.4, arm=-48, lift=-24, slide=0.35, baz=-58, bel=-6, larm=70, llift=-45),
        176: A(pitch=356, yaw=706, cy=-0.35, cz=-0.1, arm=-44, lift=20, slide=0.3, baz=-150, bel=58, larm=54, llift=-55),
    }, 2, 176)
    wide = ((1.1, 0.9, 0, -38), (-0.95, -1.25, 0, 8))
    c.key(2, ride=0, gaze=1, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(14, "inout", right_foot=wide[0], left_foot=wide[1])
    c.key(38, ride=0, gaze=1, right_foot=wide[0], left_foot=wide[1])
    c.key(46, "out", ride=1, gaze=0, right_foot=(0.8, -0.2, 0.9, 0), left_foot=(-0.7, 0.5, 0.4, 0))
    c.key(68, ride=1, gaze=0, right_foot=(0.75, -0.55, 1.25, 0), left_foot=(-0.7, 0.55, 0.15, 0))
    c.key(100, ride=1, right_foot=(0.8, -0.45, 1.1, 0), left_foot=(-0.75, 0.7, 0.3, 0))
    c.key(108, ride=1, right_foot=(0.85, 0.7, 0.6, 0), left_foot=(-0.8, 0.9, 0.8, 0))
    c.key(117, ride=1, gaze=0, right_foot=(0.8, -0.4, 1.1, 0), left_foot=(-0.8, -0.3, 1.1, 0))
    c.key(122, ride=1, right_foot=(0.95, -0.8, 0.6, 0), left_foot=(-0.9, 0.9, 0.5, 20))
    c.key(126, "in", ride=0, gaze=1, right_foot=(1.05, -1.7, 0, -6), left_foot=(-1.1, 1.2, 0, 44))
    c.key(158, ride=0, right_foot=(1.05, -1.7, 0, -6), left_foot=(-1.1, 1.2, 0, 44))
    c.key(168, "inout", right_foot=(0.95, -0.4, 0.3, -20), left_foot=(-0.95, 0.2, 0, 24))
    c.key(180, "inout", right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    heads(c, (14, 4), (36, 10), (68, -26), (100, -18), (110, -30), (128, 14), (142, 6), (168, -4))
    marks(c, windup=30, spin=40, trail_on=40, hit1=52, trail_off=134, fall=108, hit2=126, recover=170, cancel=160)
    c.heave(131, 162, 0.16, 8)
    c.guard(192, "inout")
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": furrow, "x": x}
