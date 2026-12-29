# every sound of the game as a recipe. A recipe gets its own random numbers and the number of the variant
import numpy as np

from dsp import *

BANKS = {}


# db is how loud the loudest 50 ms get; swing says the loudest moment matters, it is placed just before contact
def sound(bank, name, count, db, swing=False, out=0.03):
    def add(make):
        BANKS.setdefault(bank, []).append(
            {"name": name, "count": count, "db": db, "swing": swing, "out": out, "make": make}
        )
        return make

    return add


def noise(rng, dur, a, b):
    return band(white(rng, int(dur * SR)), a, b)


################################################################ combat: what weapons do to things


@sound("combat", "contact_blade", 5, -15)
def _(r, v):
    f = near(r, 2300, 0.2)
    metal = ring(0.13, [(f, 0.6, 0.03), (f * 1.52, 0.5, 0.024), (f * 2.31, 0.4, 0.016), (f * 3.1, 0.25, 0.01)], r, 0.04)
    return click(r, 0.13, 2500, 11000, 0.006) * 1.5 + metal * 0.5 + click(r, 0.13, 700, 2600, 0.014) * 1.3


@sound("combat", "contact_blunt", 4, -15)
def _(r, v):
    f = near(r, 420, 0.15)
    wood = ring(0.14, [(f, 1, 0.03), (f * 1.83, 0.7, 0.02), (f * 2.9, 0.5, 0.012), (f * 4.3, 0.3, 0.007)], r, 0.05)
    return wood * 0.7 + click(r, 0.14, 900, 4500, 0.006) * 1.4


@sound("combat", "body", 5, -14)
def _(r, v):
    d = near(r, 0.045, 0.2)
    flesh = click(r, 0.22, 240, near(r, 1000, 0.2), d) * 2.2
    return drive(flesh + thump(0.22, near(r, 260, 0.2), near(r, 120, 0.2), 0.02, 0.05) * 0.55, 1.6)


@sound("combat", "low", 4, -12)
def _(r, v):
    x = thump(0.45, near(r, 155, 0.25), near(r, 50, 0.25), near(r, 0.035, 0.4), near(r, 0.12, 0.25))
    # small speakers cannot play 48 hertz, the harmonics let them suggest it
    return drive(x, near(r, 3, 0.3)) + low(white(r, len(x)), 190) * fall(times(0.45), 0.07) * 1.6


@sound("combat", "finish", 3, -11, out=0.1)
def _(r, v):
    crack = click(r, 0.9, 1200, 9000, 0.012) * 2.2 + click(r, 0.9, 300, 1500, 0.06) * 2.6
    boom = drive(thump(0.9, near(r, 190), near(r, 42), 0.05, 0.24), 3.2)
    tail = noise(r, 0.9, 120, 700) * fall(times(0.9), 0.2) * 0.7
    return room(r, crack + boom * 1.1 + tail, 0.5, 0.35, 2500)


@sound("combat", "block", 4, -15)
def _(r, v):
    f = near(r, 610, 0.1)
    plate = ring(
        0.32, [(f, 1, 0.07), (f * 1.47, 0.8, 0.055), (f * 2.09, 0.7, 0.05), (f * 2.76, 0.5, 0.035), (f * 4.1, 0.4, 0.02)], r, 0.03
    )
    return plate * 0.5 + click(r, 0.32, 500, 3500, 0.012) * 1.3 + thump(0.32, 170, 90, 0.02, 0.05) * 0.7


@sound("combat", "perfect", 3, -14, out=0.12)
def _(r, v):
    f = near(r, 1480, 0.03)
    bell = ring(
        0.85, [(f, 1, 0.24), (f * 1.505, 0.7, 0.2), (f * 2.0, 0.6, 0.18), (f * 2.74, 0.5, 0.12), (f * 4.07, 0.3, 0.07)], r, 0.004
    )
    later = np.pad(ring(0.7, [(f * 2.997, 0.5, 0.16), (f * 4.5, 0.25, 0.1)], r, 0.004), (int(0.045 * SR), 0))
    return room(r, mix((0, bell * 0.5), (0, click(r, 0.1, 2500, 12000, 0.005) * 1.6), (0, later * 0.6)), 0.4, 0.2, 7000)


@sound("combat", "deflect", 3, -16)
def _(r, v):
    t = times(0.26)
    f = near(r, 3900, 0.08)
    zing = glide(t, f * (1 - 0.9 * t)) * fall(t, 0.06) + 0.6 * glide(t, f * 1.41 * (1 - 1.1 * t)) * fall(t, 0.04)
    return zing * 0.6 + click(r, 0.26, 3000, 12000, 0.004) * 1.5


@sound("combat", "hurt", 4, -13)
def _(r, v):
    # two beats and a falling groan, nothing a weapon would make
    beat = lambda: click(r, 0.2, 200, 900, near(r, 0.03, 0.2)) * 1.3 + thump(0.2, near(r, 170, 0.15), 70, 0.03, 0.05)
    t = times(0.34)
    groan = reed(t, near(r, 225, 0.12) * 2 ** (-0.9 * t / 0.34), 1000) * swell(t, 0.05, 0.1)
    return mix((0, beat()), (near(r, 0.085, 0.15), beat() * 0.8), (0.01, groan * 0.55))


@sound("combat", "shield_up", 3, -19)
def _(r, v):
    t = times(0.24)
    cloth = moving(r, np.full(len(t), near(r, 900)), 1.6) * swell(t, 0.05, 0.05)
    f = near(r, 780)
    catch = ring(0.12, [(f, 1, 0.022), (f * 1.9, 0.7, 0.016), (f * 3.2, 0.4, 0.01)])
    return mix((0, cloth * 0.35), (near(r, 0.085), catch * 0.8))


@sound("combat", "slam", 4, -12, out=0.1)
def _(r, v):
    n = 0.8
    dirt = click(r, n, 220, 1100, 0.09) * 2.6
    stones = pebbles(r, n, lambda t: 90 * np.exp(-t / 0.16) + 4, 260, 1500) * 0.9
    return drive(thump(n, near(r, 120), near(r, 40), 0.045, 0.17), 2.6) + dirt + stones + click(r, n, 700, 3000, 0.01)


################################################################ swings: air, the loudest moment comes before contact


def whoosh(r, dur, peak, after, bottom, top, wide, edge):
    t = times(dur)
    shape = swell(t, peak, after, 1.7)
    near_ = np.exp(-(((t - peak) / (after * 1.5)) ** 2))
    main = moving(r, bottom + (top - bottom) * near_, wide) * shape
    air = moving(r, np.minimum((bottom + (top - bottom) * near_) * 3.2, 12000), 1.2) * shape**1.5
    return main + air * edge


@sound("swings", "swing_light", 5, -18, swing=True)
def _(r, v):
    return whoosh(r, 0.2, near(r, 0.055, 0.12), near(r, 0.026), near(r, 900), near(r, 2700), 1.3, 0.55)


@sound("swings", "swing_medium", 5, -17, swing=True)
def _(r, v):
    return whoosh(r, 0.3, near(r, 0.085, 0.12), near(r, 0.042), near(r, 480), near(r, 1500), 1.4, 0.35)


@sound("swings", "swing_heavy", 5, -16, swing=True)
def _(r, v):
    x = whoosh(r, 0.44, near(r, 0.13, 0.1), near(r, 0.065), near(r, 190), near(r, 720), 1.6, 0.18)
    # a heavy weapon beats the air as it turns
    t = times(0.44)
    return x * (1 + 0.35 * np.sin(TAU * near(r, 23) * t))


################################################################ races: each its own element


def race(name, what, count, db, **more):
    return sound("races", f"{name}_{what}", count, db, **more)


def along(dur, peak=0.085, after=0.055):
    return swell(times(dur), peak, after, 1.7)


# fire
def flame(r, dur, a, b):
    n = int(dur * SR)
    flutter = 0.35 + 0.65 * wander(r, n, 38) ** 1.4
    return moving(r, a + (b - a) * wander(r, n, 14), 1.8) * flutter


@race("cindren", "swing", 3, -20, swing=True)
def _(r, v):
    x = flame(r, 0.4, 230, 620) * along(0.4, 0.09, 0.08)
    return x + crackle(r, 0.4, lambda t: 45 if t > 0.07 else 8) * 0.8 * along(0.4, 0.1, 0.14)


@race("cindren", "hit", 3, -16)
def _(r, v):
    t = times(0.5)
    puff = moving(r, 260 + 900 * np.exp(-t / 0.05), 1.9) * fall(t, 0.075, 0.003)
    return puff + crackle(r, 0.5, lambda s: 110 * np.exp(-s / 0.16) + 6) * 1.1 + thump(0.5, 130, 60, 0.03, 0.07) * 0.8


@race("cindren", "cast", 3, -19)
def _(r, v):
    t = times(0.55)
    catch = click(r, 0.55, 1800, 9000, 0.007) * 0.9
    rise = flame(r, 0.55, 240, 900) * swell(t, 0.24, 0.1, 1.3)
    return catch + rise + crackle(r, 0.55, lambda s: 40 + 60 * s) * 0.7


@race("cindren", "burst", 3, -12, out=0.2)
def _(r, v):
    t = times(1.3)
    roar = moving(r, 170 + 900 * np.exp(-t / 0.16), 2.2) * fall(t, 0.3, 0.004) * (0.5 + 0.5 * wander(r, len(t), 26))
    return roar * 1.2 + drive(thump(1.3, 140, 38, 0.06, 0.26), 2.8) + crackle(r, 1.3, lambda s: 90 * np.exp(-s / 0.5)) * 0.9


# shadow: sounds that run backwards and stop
def whisper(r, dur, a=1500, b=3100):
    n = int(dur * SR)
    return moving(r, np.full(n, near(r, a, 0.05)), 0.45) + 0.8 * moving(r, np.full(n, near(r, b, 0.05)), 0.35)


def uneasy(dur, f):
    t = times(dur)
    return np.sin(TAU * f * t) + np.sin(TAU * f * 1.0595 * t)


@race("umbral", "swing", 3, -22, swing=True)
def _(r, v):
    t = times(0.24)
    back = np.where(t < 0.1, (t / 0.1) ** 3.2, np.exp(-(t - 0.1) / 0.016))
    return whisper(r, 0.24) * back


@race("umbral", "hit", 3, -17)
def _(r, v):
    t = times(0.42)
    stab = click(r, 0.42, 1200, 4200, 0.008) + uneasy(0.42, near(r, 104, 0.04)) * fall(t, 0.09, 0.002) * 0.7
    return mix((0, stab), (0.03, whisper(r, 0.3, 1300, 2600) * fall(times(0.3), 0.055, 0.02) * 0.5))


@race("umbral", "cast", 3, -20)
def _(r, v):
    t = times(0.5)
    back = np.where(t < 0.4, (t / 0.4) ** 2.6, np.exp(-(t - 0.4) / 0.012))
    return (whisper(r, 0.5, 1100, 2500) * 0.8 + uneasy(0.5, near(r, 138, 0.04)) * 0.6) * back


@race("umbral", "burst", 3, -13, out=0.15)
def _(r, v):
    t = times(1.1)
    back = np.where(t < 0.3, (t / 0.3) ** 2.4, np.exp(-(t - 0.3) / 0.01))
    fallen = mix((0.3, drive(thump(0.8, 175, 36, 0.09, 0.22), 2.4)), (0.3, whisper(r, 0.75, 900, 2100) * fall(times(0.75), 0.18, 0.01) * 0.5))
    return mix((0, (whisper(r, 1.1) * 0.6 + uneasy(1.1, 116) * 0.5) * back), (0, fallen * 1.3))


# wind
def whistle(r, centre, wide=0.12):
    return moving(r, centre, wide)


@race("zephyrin", "swing", 3, -21, swing=True)
def _(r, v):
    t = times(0.3)
    f = near(r, 2500, 0.1) * (0.8 + 0.5 * np.exp(-(((t - 0.07) / 0.05) ** 2)))
    return (whistle(r, f) + 0.35 * moving(r, np.full(len(t), 6500.0), 0.9)) * along(0.3, 0.075, 0.045)


@race("zephyrin", "hit", 3, -17)
def _(r, v):
    t = times(0.34)
    snap = click(r, 0.34, 3800, 14000, 0.009) * 1.6
    f = near(r, 3100, 0.08) * (0.55 + 0.45 * np.exp(-t / 0.05))
    return snap + whistle(r, f, 0.14) * fall(t, 0.06, 0.004) * 0.8


@race("zephyrin", "cast", 3, -20)
def _(r, v):
    t = times(0.55)
    f = near(r, 1250, 0.08) * 2 ** (1.3 * t / 0.55) * (1 + 0.05 * np.sin(TAU * 7 * t))
    return (whistle(r, f, 0.16) + 0.5 * moving(r, f * 2.2, 0.8)) * swell(t, 0.32, 0.07, 1.4)


@race("zephyrin", "burst", 3, -13, out=0.2)
def _(r, v):
    t = times(1.2)
    spin = 0.5 + 0.5 * np.sin(TAU * np.cumsum(9 - 4 * t / 1.2) / SR)
    gust = moving(r, 700 + 1500 * spin, 1.3) * (0.35 + 0.65 * spin)
    f = near(r, 2100, 0.06) * (1 + 0.35 * spin)
    return (gust + 0.55 * whistle(r, f)) * fall(t, 0.34, 0.012) + click(r, 1.2, 2500, 12000, 0.014) * 2


# beast: three claws, a throat
def claws(r, gap):
    parts = []
    for i in range(3):
        rip = noise(r, 0.07, near(r, 1700, 0.15), 8000) * fall(times(0.07), 0.014, 0.002)
        rip *= 0.4 + 0.6 * wander(r, len(rip), 420)
        parts.append((i * near(r, gap, 0.15), rip * (1, 0.85, 0.7)[i]))
    return mix(*parts)


GROWL = [(320, 180, 1), (780, 260, 0.8), (1900, 700, 0.35)]


@race("felyn", "swing", 3, -20, swing=True)
def _(r, v):
    x = claws(r, 0.024)
    return mix((0, moving(r, np.full(int(0.24 * SR), 1900.0), 1.4) * along(0.24, 0.06, 0.03) * 0.25), (0.03, x))


@race("felyn", "hit", 3, -16)
def _(r, v):
    t = times(0.34)
    snarl = voice(r, near(r, 128, 0.06) * (1 - 0.6 * t), GROWL, 0.7, 0.4) * swell(t, 0.05, 0.075)
    return mix((0, claws(r, 0.017) * 1.5), (0.01, snarl * 0.6))


@race("felyn", "cast", 3, -19)
def _(r, v):
    t = times(0.55)
    return voice(r, near(r, 86, 0.06) * (1 + 0.35 * t), GROWL, 0.8, 0.3) * swell(t, 0.24, 0.1, 1.2) * (0.6 + 0.4 * np.sin(TAU * 27 * t))


@race("felyn", "burst", 3, -13, out=0.2)
def _(r, v):
    t = times(1.1)
    f = near(r, 118, 0.05) * (0.75 + 0.55 * np.exp(-(((t - 0.2) / 0.22) ** 2)))
    roar = voice(r, f, [(430, 260, 1), (950, 380, 0.9), (2400, 900, 0.45)], 0.75, 0.6)
    return room(r, roar * swell(t, 0.12, 0.3, 0.8), 0.5, 0.3, 3000)


# water
@race("undra", "swing", 3, -20, swing=True)
def _(r, v):
    t = times(0.4)
    flow = moving(r, 520 + 700 * wander(r, len(t), 22), 0.9) * along(0.4, 0.09, 0.075)
    return flow + bubbles(r, 0.4, lambda s: 70 if s > 0.05 else 15, 500, 1900) * 0.55 * along(0.4, 0.13, 0.12)


@race("undra", "hit", 3, -16)
def _(r, v):
    t = times(0.5)
    slap = moving(r, 700 + 3800 * np.exp(-t / 0.03), 1.8) * fall(t, 0.055, 0.001)
    spray = moving(r, np.full(len(t), 5200.0), 1.0) * swell(t, 0.05, 0.08) * (0.3 + 0.7 * wander(r, len(t), 70)) * 0.35
    return slap + spray + bubbles(r, 0.5, lambda s: 90 * np.exp(-s / 0.14) + 5, 350, 1500) * 0.9


@race("undra", "cast", 3, -20)
def _(r, v):
    def drop(at):
        f = 480 * 2 ** (1.4 * at / 0.5) * np.exp(r.uniform(-0.12, 0.12))
        t = times(0.1)
        return glide(t, f * (1 + 5 * t)) * fall(t, 0.022, 0.003) * r.uniform(0.4, 1)

    t = times(0.6)
    return scatter(r, 0.6, lambda s: 38, drop) + moving(r, 500 + 900 * t / 0.6, 0.8) * swell(t, 0.35, 0.09, 1.2) * 0.3


@race("undra", "burst", 3, -13, out=0.25)
def _(r, v):
    t = times(1.4)
    wave = moving(r, 380 + 2600 * np.exp(-t / 0.14), 2.0) * fall(t, 0.3, 0.02)
    foam = moving(r, np.full(len(t), 4800.0), 1.2) * swell(t, 0.25, 0.3) * (0.4 + 0.6 * wander(r, len(t), 40)) * 0.35
    return wave + foam + bubbles(r, 1.4, lambda s: 60 * np.exp(-s / 0.6), 200, 900) * 0.7 + thump(1.4, 110, 45, 0.06, 0.2) * 1.1


# night and curse: a bell with a minor third in it, hollow air
def toll(r, dur, f, decay):
    f = near(r, f, 0.02)
    return ring(
        dur,
        [(f * 0.5, 0.7, decay * 1.4), (f, 1, decay), (f * 1.189, 0.8, decay * 0.9), (f * 1.5, 0.45, decay * 0.7), (f * 2.0, 0.6, decay * 0.6), (f * 2.74, 0.35, decay * 0.4), (f * 3.76, 0.25, decay * 0.25)],
        r,
        0.003,
    )


@race("noxling", "swing", 3, -21, swing=True)
def _(r, v):
    t = times(0.4)
    f = near(r, 290, 0.06) * (1.12 - 0.5 * t)
    moan = (glide(t, f) + 0.5 * glide(t, f * 1.189)) * (0.6 + 0.4 * np.sin(TAU * 31 * t))
    return (moan * 0.7 + moving(r, f * 3, 0.5) * 0.45) * along(0.4, 0.1, 0.09)


@race("noxling", "hit", 3, -16)
def _(r, v):
    return toll(r, 0.6, 236, 0.13) * 0.45 + click(r, 0.6, 500, 2600, 0.011) * 0.9


@race("noxling", "cast", 3, -20)
def _(r, v):
    t = times(0.65)
    air = moving(r, near(r, 620, 0.06) * (1 + 0.12 * np.sin(TAU * 5.5 * t)), 0.35)
    return toll(r, 0.65, 157, 0.2) * 0.35 * swell(t, 0.02, 0.25) + air * swell(t, 0.3, 0.12, 1.2) * 0.45


@race("noxling", "burst", 3, -13, out=0.3)
def _(r, v):
    x = toll(r, 1.4, 236, 0.4) * 0.6 + toll(r, 1.4, 118, 0.42) * 0.4 + click(r, 1.4, 300, 1800, 0.02) * 1.5
    x += drive(thump(1.4, 120, 39, 0.05, 0.2), 2.2) * 0.6
    return room(r, x, 0.7, 0.35, 1800)


# music. The kits play cast at 1, 9/8, 5/4 and so on, so every variant is the same G and only the touch differs
G = 392.0


@race("melodin", "swing", 3, -22, swing=True)
def _(r, v):
    t = times(0.36)
    notes = [(0.02, 2), (0.045, 2.5), (0.07, 3)]
    harp = mix(*[(at, pluck(r, G * k, 0.28, 0.35, 0.988) * 0.5) for at, k in notes])
    return mix((0, moving(r, np.full(len(t), 3400.0), 0.8) * along(0.36, 0.085, 0.05) * 0.22), (0, harp[: len(t)]))


@race("melodin", "hit", 3, -16)
def _(r, v):
    other = (1.5, 1.25, 2)[v % 3]
    x = pluck(r, G, 0.55, 0.8, 0.99) + 0.8 * pluck(r, G * other, 0.55, 0.8, 0.988)
    return x * np.exp(-times(0.55) / 0.16) + click(r, 0.55, 900, 5000, 0.004) * 0.6


@race("melodin", "cast", 3, -18, out=0.1)
def _(r, v):
    x = pluck(r, G, 0.8, near(r, 0.5, 0.25), 0.994) + 0.4 * pluck(r, G * 2, 0.8, 0.4, 0.99)
    return x * np.exp(-times(0.8) / 0.3)


@race("melodin", "burst", 3, -14, out=0.3)
def _(r, v):
    order = ((1, 1.25, 1.5, 2, 2.5), (1, 1.5, 1.25, 2, 3), (0.75, 1, 1.25, 1.5, 2))[v % 3]
    notes = [(i * 0.055, pluck(r, G * k, 1.2, 0.7, 0.996) * np.exp(-times(1.2) / 0.45)) for i, k in enumerate(order)]
    return room(r, mix(*notes, (0, pluck(r, G / 2, 1.3, 0.5, 0.996) * 0.9)), 0.6, 0.25, 6000)


# stone
def grind(r, dur, a, b):
    n = int(dur * SR)
    return moving(r, a + (b - a) * wander(r, n, 18), 1.1) * (0.15 + 0.85 * wander(r, n, 95) ** 2.2)


@race("terran", "swing", 3, -20, swing=True)
def _(r, v):
    return (grind(r, 0.4, 170, 420) + pebbles(r, 0.4, lambda t: 55, 500, 1600) * 0.35) * along(0.4, 0.1, 0.05)


@race("terran", "hit", 3, -15)
def _(r, v):
    f = near(r, 245, 0.1)
    crack = ring(0.45, [(f, 1, 0.035), (f * 1.71, 0.8, 0.028), (f * 2.43, 0.7, 0.02), (f * 3.9, 0.5, 0.012)], r, 0.05)
    return crack * 0.8 + click(r, 0.45, 350, 2200, 0.018) * 1.3 + pebbles(r, 0.45, lambda t: 110 * np.exp(-t / 0.1) + 5) * 0.7


@race("terran", "cast", 3, -19)
def _(r, v):
    t = times(0.6)
    return grind(r, 0.6, 130, 330) * swell(t, 0.34, 0.09, 0.9) + pebbles(r, 0.6, lambda s: 30, 400, 1300) * 0.4


@race("terran", "burst", 3, -12, out=0.2)
def _(r, v):
    n = 1.4
    quake = low(white(r, int(n * SR)), 190) * fall(times(n), 0.34, 0.004) * (0.5 + 0.5 * wander(r, int(n * SR), 24))
    rock = click(r, n, 250, 1800, 0.045) * 1.5
    return drive(thump(n, 105, 34, 0.06, 0.28), 2.8) + quake * 2.4 + rock + pebbles(r, n, lambda t: 80 * np.exp(-t / 0.35), 220, 1400) * 0.7


# hot metal and steam
def anvil(r, dur, f, decay):
    f = near(r, f, 0.03)
    return ring(
        dur,
        [(f, 1, decay), (f * 1.505, 0.5, decay * 0.8), (f * 2.76, 0.9, decay * 0.7), (f * 3.41, 0.4, decay * 0.5), (f * 5.4, 0.6, decay * 0.35), (f * 8.9, 0.3, decay * 0.15)],
        r,
        0.004,
    )


def steam(r, dur):
    return moving(r, np.full(int(dur * SR), 6200.0), 1.5)


@race("forgekin", "swing", 3, -21, swing=True)
def _(r, v):
    t = times(0.36)
    f = near(r, 175, 0.05)
    hum = np.sin(TAU * f * t) + 0.6 * np.sin(TAU * f * 2.76 * t) + 0.3 * np.sin(TAU * f * 5.4 * t)
    return (hum * 0.6 + steam(r, 0.36) * 0.35) * along(0.36, 0.095, 0.06)


@race("forgekin", "hit", 3, -16)
def _(r, v):
    sparks = crackle(r, 0.5, lambda t: 130 * np.exp(-t / 0.1) + 4, 5000, 13000)
    return anvil(r, 0.5, 660, 0.11) * 0.5 + click(r, 0.5, 1500, 8000, 0.005) * 1.4 + sparks * 0.6


@race("forgekin", "cast", 3, -19)
def _(r, v):
    ratchet = [(i * near(r, 0.055, 0.05), ring(0.05, [(near(r, 1900), 1, 0.006), (near(r, 3300), 0.8, 0.004)]) * 0.8) for i in range(5)]
    return mix((0, mix(*ratchet)), (0.26, steam(r, 0.36) * swell(times(0.36), 0.03, 0.09) * 0.4))


@race("forgekin", "burst", 3, -13, out=0.25)
def _(r, v):
    x = anvil(r, 1.3, 330, 0.32) * 0.55 + click(r, 1.3, 700, 6000, 0.012) * 1.4 + drive(thump(1.3, 130, 44, 0.05, 0.2), 2.4)
    return mix((0, x), (0.12, steam(r, 1.1) * swell(times(1.1), 0.06, 0.25) * 0.35))


################################################################ enemies: one warning for each kind of blow, whoever strikes


def reed(t, f, dark):
    return low(signal_saw(t, f) + 0.7 * signal_saw(t, f * 1.004), dark)


def signal_saw(t, f):
    phase = np.cumsum(np.broadcast_to(f, t.shape)) / SR
    return 2 * (phase % 1) - 1


@sound("enemies", "warn_light", 3, -15)
def _(r, v):
    t = times(0.1)
    # always the same two notes, only the touch differs: it has to be recognised
    one = lambda f: (
        reed(t, f, near(r, 3000, 0.35))
        + near(r, 0.6, 0.6) * glide(t, f * 0.5 * (1 + v % 3))
        + ring(0.1, [(f * near(r, 4.2, 0.15), 0.6, 0.02)])
        + noise(r, 0.1, 2000, 7000) * 0.25
    ) * fall(t, near(r, 0.035, 0.2), 0.002)
    return mix((0, one(587.3)), (near(r, 0.085, 0.06), one(880.0) * 1.15))


@sound("enemies", "warn_heavy", 3, -12, out=0.08)
def _(r, v):
    t = times(0.62)
    horn = lambda f: near(r, 0.8, 0.4) * reed(t, f * (1 + 0.006 * np.sin(TAU * near(r, 5, 0.2) * t + r.uniform(0, 6))), near(r, 1300, 0.3))
    shape = swell(t, near(r, 0.07, 0.15), 0.26, 0.8) * (0.72 + 0.28 * np.sin(TAU * near(r, 11, 0.12) * t))
    breath = moving(r, np.full(len(t), 900.0), 1.4) * 0.3
    high_ = horn(293.7) * (0.15, 0.5, 0.85)[v % 3]
    return drive((horn(146.8) + horn(207.7) + horn(73.4) + high_ + breath) * shape, 1.4)


@sound("enemies", "warn_ranged", 3, -16)
def _(r, v):
    t = times(0.42)
    f = 660 * 2 ** (1.0 * t / 0.42)
    pull = band(signal_saw(t, f), 700, 5200) * swell(t, 0.33, 0.03, 0.7) * (0.45 + 0.55 * wander(r, len(t), 90))
    return pull + moving(r, f * 2.5, 0.5) * swell(t, 0.33, 0.03, 1.2) * 0.25


@sound("enemies", "stagger", 3, -13, out=0.12)
def _(r, v):
    f = near(r, 990, 0.03)
    crack = click(r, 0.6, 600, 6000, 0.018) * 1.6 + pebbles(r, 0.6, lambda t: 80 * np.exp(-t / 0.08), 500, 2500) * 0.5
    return crack + ring(0.6, [(f, 1, 0.16), (f * 1.5, 0.7, 0.13), (f * 0.5, 0.5, 0.1)]) * 0.45 + thump(0.6, 160, 60, 0.03, 0.08)


@sound("enemies", "shot", 3, -16)
def _(r, v):
    t = times(0.28)
    spit = moving(r, 900 + 2200 * np.exp(-t / 0.03), 1.4) * fall(t, 0.045, 0.002)
    return spit + thump(0.28, near(r, 420), 170, 0.03, 0.04) * 0.9


def beast(name, attack, death):
    sound("enemies", f"{name}_attack", 3, -15)(attack)
    sound("enemies", f"{name}_death", 3, -15, out=0.12)(death)


def slime(up):
    def make(r, v):
        t = times(0.42 if up else 0.6)
        f = near(r, 150) * (2 ** (1.1 * t / t[-1]) if up else 2 ** (-1.4 * t / t[-1]))
        gulp = glide(t, f) + 0.5 * glide(t, f * 2.02)
        blobs = bubbles(r, 0.6, lambda s: 45, 180, 700)[: len(t)]
        return low(gulp * swell(t, 0.12, 0.09) * 0.8 + blobs * 0.9 * swell(t, 0.15, 0.15), 2200)

    return make


beast("slime", slime(True), slime(False))


def throat(dur, start, end, formants, rough, breath, peak, after, more=None):
    def make(r, v):
        t = times(dur)
        k = near(r, 1, 0.07)
        x = voice(r, k * (start + (end - start) * t / dur), [(f * near(r, 1, 0.05), w, a) for f, w, a in formants], rough, breath)
        x = x * swell(t, near(r, peak, 0.15), near(r, after, 0.15), 1.0)
        return x + more(r, t) if more else x

    return make


DEEP = [(210, 140, 1), (560, 200, 0.9), (1350, 500, 0.35)]
beast("oni", throat(0.6, 68, 92, DEEP, 0.55, 0.25, 0.16, 0.17), throat(0.9, 92, 44, DEEP, 0.6, 0.4, 0.12, 0.3))
PIG = [(480, 260, 1), (1150, 420, 0.9), (2600, 900, 0.5)]
beast("boar", throat(0.4, 120, 165, PIG, 0.95, 0.9, 0.07, 0.1), throat(0.6, 310, 120, PIG, 0.7, 0.6, 0.06, 0.18))
DOG = [(400, 200, 1), (1050, 320, 0.9), (2300, 800, 0.4)]
beast("wolf", throat(0.42, 105, 150, DOG, 0.85, 0.5, 0.12, 0.1), throat(0.7, 420, 190, DOG, 0.25, 0.3, 0.08, 0.2))
BONE = [(620, 160, 1), (1480, 240, 0.9), (3300, 700, 0.6)]
beast("wendigo", throat(0.7, 210, 390, BONE, 0.5, 1.3, 0.22, 0.18), throat(1.1, 430, 130, BONE, 0.5, 1.5, 0.12, 0.35))

WITCH = [(780, 200, 1), (1650, 300, 0.9), (2900, 600, 0.6)]


# a laugh that is chopped into pieces, and at the end one long breath out
def cackle(r, t):
    return moving(r, np.full(len(t), 2600.0), 0.8) * swell(t, 0.3, 0.12, 1.2) * 0.15


def chopped(make, rate):
    def cut(r, v):
        x = make(r, v)
        t = np.arange(len(x)) / SR
        return x * (0.12 + 0.88 * np.clip(np.sin(TAU * near(r, rate, 0.08) * t + 1), 0, 1) ** 0.6)

    return cut


beast(
    "bramble_witch",
    chopped(throat(0.75, 290, 380, WITCH, 0.45, 0.5, 0.2, 0.22, cackle), 7.5),
    throat(1.2, 460, 120, WITCH, 0.6, 0.9, 0.12, 0.4),
)


# old wood under load: a creak is a chain of small slips that gets faster and higher, over a very deep voice
def creak(dur, start, end):
    def make(r, v):
        t = times(dur)
        slips = scatter(
            r,
            dur,
            lambda s: start + (end - start) * s / dur,
            lambda s: ring(0.05, [(near(r, 330 + 260 * s / dur, 0.05), 1, 0.012), (near(r, 910, 0.08), 0.6, 0.007)]) * r.uniform(0.5, 1),
        )
        deep = throat(dur, 52, 44 if end < start else 66, [(170, 110, 1), (430, 160, 0.8), (980, 350, 0.3)], 0.5, 0.2, 0.2, dur * 0.3)
        return mix((0, slips * swell(t, dur * 0.3, dur * 0.3) * 1.1), (0, deep(r, v) * 0.7))

    return make


beast("thorn_golem", creak(0.9, 25, 90), creak(1.5, 110, 14))


def rattle(fast, slow, dur):
    def make(r, v):
        t = times(dur)
        dry = scatter(r, dur, lambda s: fast + (slow - fast) * s / dur, lambda _: click(r, 0.03, 2200, 7500, 0.004) * r.uniform(0.4, 1))
        hiss = moving(r, np.full(len(t), near(r, 4300)), 0.9) * swell(t, dur * 0.4, dur * 0.2)
        return dry[: len(t)] * swell(t, dur * 0.35, dur * 0.3) * 1.2 + hiss * 0.35

    return make


beast("spitter", rattle(55, 140, 0.45), rattle(120, 18, 0.8))


################################################################ movement


def cloth(r, dur, f, peak, after):
    t = times(dur)
    return moving(r, np.full(len(t), near(r, f)), 1.5) * swell(t, peak, after) * (0.35 + 0.65 * wander(r, len(t), 60))


@sound("movement", "roll", 4, -18)
def _(r, v):
    pat = lambda: click(r, 0.12, 110, 700, 0.022) + thump(0.12, 150, 80, 0.02, 0.03) * 0.8
    return mix((0, cloth(r, 0.5, 1100, 0.12, 0.16) * 0.45), (near(r, 0.07), pat()), (near(r, 0.22), pat() * 0.7))


@sound("movement", "jump", 3, -21)
def _(r, v):
    return mix((0, click(r, 0.1, 300, 2400, 0.012)), (0, cloth(r, 0.24, 1400, 0.05, 0.05) * 0.5))


@sound("movement", "flip", 3, -19)
def _(r, v):
    t = times(0.36)
    return moving(r, near(r, 800) * (1 + 0.9 * np.sin(np.pi * t / 0.36)), 1.3) * swell(t, 0.1, 0.075) + cloth(r, 0.36, 2200, 0.16, 0.06) * 0.25


@sound("movement", "hop", 3, -19)
def _(r, v):
    return mix((0, click(r, 0.1, 250, 1900, 0.012) * 1.1), (0.01, whoosh(r, 0.3, 0.09, 0.05, 420, 1300, 1.3, 0.2) * 0.45))


@sound("movement", "dash", 3, -16)
def _(r, v):
    t = times(0.42)
    burst = moving(r, 500 + 2600 * np.exp(-t / 0.07), 1.7) * fall(t, 0.085, 0.006)
    return burst + thump(0.42, 180, 70, 0.03, 0.05) * 0.7


@sound("movement", "grab", 3, -18)
def _(r, v):
    slap = lambda: click(r, 0.1, 350, 2600, 0.011) + thump(0.1, 190, 110, 0.02, 0.02) * 0.6
    return mix((0, slap()), (near(r, 0.028), slap() * 0.7), (0.03, cloth(r, 0.24, 800, 0.05, 0.06) * 0.35))


@sound("movement", "mantle", 3, -20)
def _(r, v):
    scuff = noise(r, 0.12, 500, 3000) * swell(times(0.12), 0.04, 0.03) * 0.7
    return mix((0, scuff), (0.08, cloth(r, 0.3, 900, 0.1, 0.07) * 0.5), (near(r, 0.24), click(r, 0.1, 150, 1000, 0.018)))


@sound("movement", "wallkick", 3, -18)
def _(r, v):
    return mix((0, click(r, 0.12, 200, 1500, 0.016) + thump(0.12, 170, 85, 0.02, 0.03)), (0.01, whoosh(r, 0.26, 0.06, 0.05, 600, 1700, 1.3, 0.3) * 0.5))


@sound("movement", "land", 4, -18)
def _(r, v):
    foot = lambda: click(r, 0.14, 240, 1400, 0.018) * 1.6 + thump(0.14, 150, 80, 0.02, 0.03) * 0.8
    return mix((0, foot()), (near(r, 0.022, 0.3), foot() * 0.7))


@sound("movement", "land_hard", 3, -13)
def _(r, v):
    n = 0.5
    boom = drive(thump(n, near(r, 150, 0.2), near(r, 48, 0.2), 0.035, near(r, 0.12, 0.2)), 2)
    return boom + click(r, n, 200, 1300, 0.045) * 2.4 + pebbles(r, n, lambda t: 60 * np.exp(-t / 0.1) + 3) * 0.35


def step(ground, make):
    def soft(r, v):
        # the heel, then the ball of the foot
        return mix((0, make(r)), (near(r, 0.045, 0.2), make(r) * near(r, 0.45, 0.3)))

    sound("movement", f"step_{ground}", 5, -22, out=0.02)(soft)


step("stone", lambda r: click(r, 0.09, 700, 5200, 0.006) + ring(0.09, [(near(r, 880, 0.15), 0.4, 0.01)]) + thump(0.09, 160, 95, 0.015, 0.018) * 0.5)
step("wood", lambda r: ring(0.12, [(near(r, 215, 0.15), 1, 0.026), (near(r, 430, 0.15), 0.6, 0.016), (near(r, 960, 0.15), 0.3, 0.008)]) * 0.7 + click(r, 0.12, 400, 2600, 0.006))
step("grass", lambda r: noise(r, 0.13, 1500, 7000) * swell(times(0.13), 0.018, 0.024) * (0.2 + 0.8 * wander(r, int(0.13 * SR), 260)) * 0.8 + thump(0.13, 110, 70, 0.02, 0.02) * 0.5)
step("dirt", lambda r: noise(r, 0.12, 250, 2000) * swell(times(0.12), 0.008, 0.022) * (0.4 + 0.6 * wander(r, int(0.12 * SR), 320)) + thump(0.12, 120, 70, 0.02, 0.025) * 0.7)
step("metal", lambda r: ring(0.2, [(near(r, 540, 0.1), 1, 0.045), (near(r, 1270, 0.1), 0.8, 0.032), (near(r, 2380, 0.1), 0.5, 0.02)]) * 0.5 + click(r, 0.2, 900, 6000, 0.004))
step("water", lambda r: moving(r, 900 + 2400 * np.exp(-times(0.18) / 0.025), 1.5) * fall(times(0.18), 0.032, 0.004) + bubbles(r, 0.18, lambda t: 70, 500, 1600) * 0.6)


################################################################ ui, and the small rewards


def chime(r, notes, gap, decay, soft=0.6):
    parts = []
    for i, f in enumerate(notes):
        parts.append((i * gap, ring(decay * 5, [(f, 1, decay), (f * 2.0, 0.35 * soft, decay * 0.6), (f * 3.01, 0.2 * soft, decay * 0.35), (f * 5.4, 0.1 * soft, decay * 0.12)])))
    return mix(*parts)


@sound("ui", "ui_click", 3, -20, out=0.01)
def _(r, v):
    return ring(0.05, [(near(r, 1250, 0.06), 1, 0.008), (near(r, 2600, 0.06), 0.5, 0.004)]) + click(r, 0.05, 2000, 8000, 0.002) * 0.5


@sound("ui", "ui_hover", 3, -28, out=0.01)
def _(r, v):
    return ring(0.04, [(near(r, 1900, 0.09), 1, 0.006)]) + click(r, 0.04, 1500, 6000, 0.004) * 0.9


@sound("ui", "ui_open", 1, -20)
def _(r, v):
    t = times(0.26)
    return moving(r, 600 * 2 ** (1.5 * t / 0.26), 1.0) * swell(t, 0.13, 0.03) * 0.5 + mix((0.1, chime(r, [784], 0, 0.04) * 0.8))[: len(t)]


@sound("ui", "ui_close", 1, -22)
def _(r, v):
    t = times(0.2)
    return moving(r, 1500 * 2 ** (-1.5 * t / 0.2), 1.0) * swell(t, 0.05, 0.04) * 0.6 + thump(0.2, 320, 200, 0.03, 0.03) * 0.5


@sound("ui", "ui_error", 1, -18)
def _(r, v):
    t = times(0.1)
    buzz = lambda f: reed(t, f, 900) * fall(t, 0.05, 0.004)
    return mix((0, buzz(155.6)), (0.1, buzz(110.0)))


@sound("ui", "ui_refuse", 1, -22)
def _(r, v):
    return mix((0, thump(0.1, 250, 200, 0.02, 0.03)), (0.08, thump(0.12, 190, 150, 0.02, 0.04)))


@sound("ui", "skill_ready", 1, -24)
def _(r, v):
    return chime(r, [1174.7, 1568], 0.045, 0.05, 0.4)


@sound("ui", "pickup", 3, -20)
def _(r, v):
    return chime(r, [(1318.5, 1480, 1760)[v % 3]], 0, 0.05) + click(r, 0.25, 3000, 9000, 0.003) * 0.3


@sound("ui", "heal", 3, -18, out=0.1)
def _(r, v):
    t = times(0.7)
    notes = ((523.3, 659.3, 784), (659.3, 784, 1046.5), (523.3, 784, 1046.5))[v % 3]
    return mix((0, chime(r, notes, 0.08, 0.13, 0.4) * 0.6), (0, moving(r, 1800 + 1500 * t, 0.7) * swell(t, 0.25, 0.12, 1.2) * 0.12))


@sound("ui", "charge_one", 1, -17)
def _(r, v):
    return chime(r, [587.3, 880], 0.05, 0.08)


@sound("ui", "charge_two", 1, -15)
def _(r, v):
    return mix((0, chime(r, [587.3, 880, 1174.7], 0.045, 0.12)), (0, thump(0.4, 160, 70, 0.04, 0.1) * 1.2))


@sound("ui", "combo_lit", 1, -16, out=0.1)
def _(r, v):
    t = times(0.5)
    rise = moving(r, 500 * 2 ** (2.2 * np.minimum(t / 0.22, 1)), 1.0) * swell(t, 0.2, 0.05, 1.4) * 0.7
    return mix((0, rise), (0.19, chime(r, [880, 1318.5], 0.0, 0.1)), (0.19, thump(0.3, 200, 80, 0.03, 0.07)))


@sound("ui", "quest", 1, -17, out=0.1)
def _(r, v):
    return room(r, chime(r, [587.3, 740, 880], 0.1, 0.16, 0.7), 0.4, 0.15)


@sound("ui", "reward", 1, -16, out=0.1)
def _(r, v):
    sparkle = scatter(r, 0.6, lambda t: 30, lambda _: ring(0.08, [(r.uniform(2500, 6000), 0.15, 0.02)]))
    return mix((0, chime(r, [784, 987.8, 1174.7], 0.06, 0.14)), (0.1, sparkle))


@sound("ui", "level_up", 1, -14, out=0.3)
def _(r, v):
    run = chime(r, [392, 493.9, 587.3, 784], 0.1, 0.16)
    hold = sum(ring(1.4, [(f, 0.5, 0.42), (f * 2, 0.2, 0.25), (f * 3, 0.08, 0.15)]) for f in (392, 587.3, 784, 987.8))
    return room(r, mix((0, run), (0.4, hold * 0.8), (0.4, drive(thump(0.6, 170, 60, 0.05, 0.14), 2) * 0.6)), 0.7, 0.2)
