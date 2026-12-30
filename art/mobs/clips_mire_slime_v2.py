"""The motion of the second Mire Slime (mire_slime_v2 and, on the same meshes, mire_slime_big_v2).

    python3 art/mobs/clips_mire_slime_v2.py [--dry] [--round N]     after pbr.py mire_slime_v2 and glow.py
    python3 art/mobs/clips_mire_slime_v2.py --rigs                  only the two rigs

Squash and stretch with the volume kept. The lobes, the lantern and what it swallowed are moved by the same squash a few
frames late, so the mass arrives first and the rest slops after it. The marks and lengths are those of the first slime,
so its rows in Data/Mobs.luau hold."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mob_motion as M  # noqa: E402
import skeleton as S  # noqa: E402
from loose import Clip, flat  # noqa: E402
from skeleton import C, CF, R  # noqa: E402

KIND = "mire_slime_v2"
SIZES = {"mire_slime_v2": 1.25, "mire_slime_big_v2": 2.15}
# the puddle of the death waits this much further down than modelled
DEEP = 3.6
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "src", "shared", "Data")
OUT = os.path.join(HERE, "..", "out", "creatures", KIND)
CLEAR = {"Body": .24, "LobeL": .2, "LobeR": .2, "LobeBack": .2, "Maw": .08, "Skirt": .06}



# joint: (frames late, how much of the height it keeps, how much of the width, how it sits from the middle)
LATE = {"LobeL": (6, .9, 1.1, (-1, .1)), "LobeR": (8, .9, 1.1, (1, 0)), "LobeBack": (10, .9, 1.0, (0, 1)),
        "Core": (7, .75, 0, (0, 0)), "Helmet": (9, .55, .3, (-.6, 0)), "Branch": (11, .5, 0, (0, 0)), "Maw": (3, .4, 0, (0, 0))}
OFFSETS = {"LobeL": "oL", "LobeR": "oR", "LobeBack": "oB", "Maw": "oM"}
NONE = (0, 0, 0)


def F(t):
    return round(t * 60)


def clip(name, seconds):
    springs = (("LobeL", ("Root", "Body"), 2.6, .22, .045, 16), ("LobeR", ("Root", "Body"), 2.2, .22, .05, 16),
               ("LobeBack", ("Root", "Body"), 2.0, .24, .05, 18), ("Helmet", ("Root", "Body"), 3.1, .14, .06, 18),
               ("Branch", ("Root", "Body"), 3.8, .08, .07, 20), ("Core", ("Root", "Body"), 1.8, .2, .07, 20))
    c = Clip(name, F(seconds), springs)
    c.other = ("sink", "rise", "fall", "oL", "oR", "oB", "oM")
    return c


def keys(c, *rows):
    """(seconds, ease, channels)"""
    for t, ease, channels in rows:
        c.key(F(t), ease, **channels)
    return c


def still(**change):
    base = dict(at=NONE, size=(1, 1, 1), Body=NONE, Maw=NONE, LobeL=NONE, LobeR=NONE, oL=NONE, oR=NONE, oB=NONE, oM=NONE)
    return dict(base, **change)


def idle():
    """Breathing like a bog: it slumps, gathers itself up, and the mouth gapes and closes."""
    c = clip("idle", 3.2)
    keys(c, (0, "inout", still()),
         (.7, "inout", still(size=flat(1.11), Body=(4, 0, 5), Maw=(9, 0, -3), oL=(0, .1, 0))),
         (1.5, "inout", still(size=flat(.87), Body=(-3, 0, -2), Maw=(-2, 0, 2), oR=(.15, 0, -.1))),
         (2.0, "out", still(size=flat(1.08), Body=(0, 4, -5), Maw=(13, 0, 4), at=(0, .06, 0), oB=(0, .15, .1))),
         (2.5, "inout", still(size=flat(.93), Body=(2, -4, 3), Maw=(2, 0, 0))),
         (3.2, "inout", still()))
    c.shake(F(1.5), .045, 3.2, 2.5)
    return c


def walk():
    """One lobe reaches out and grips, the mass heaves after it, then the other."""
    c = clip("walk", 1.1)
    keys(c, (0, "inout", still(size=flat(.86), oL=(0, 0, .25), oR=(0, 0, -.2))),
         (.28, "out", still(size=flat(1.24, 1.1), Body=(-12, 6, 7), Maw=(14, 0, -5), at=(0, .25, -.24), oL=(-.15, .3, -.8), oR=(0, 0, .25))),
         (.50, "in", still(size=flat(.68, 1.38), Body=(-9, 0, 0), Maw=(-3, 0, 0), at=(0, 0, -.3), oL=(-.1, 0, -.55), oR=(0, 0, .35), oB=(0, 0, .5))),
         (.72, "out", still(size=flat(.94, 1.08), Body=(6, -6, -5), Maw=(8, 0, 4), at=(0, 0, -.05), oL=(0, 0, .1), oR=(.15, .3, -.8), oB=(0, .2, -.15))),
         (.92, "inout", still(size=flat(1.12, .86), Body=(10, -3, -5), Maw=(10, 0, 3), at=(0, .03, .12), oL=(0, 0, .25), oR=(.1, 0, -.5))),
         (1.1, "inout", still(size=flat(.86), oL=(0, 0, .25), oR=(0, 0, -.2))))
    c.shake(F(.52), .06, 5.5, 7)
    return c.mark("step1", F(.5)).mark("step2", F(.92))


def run():
    """Bounds: squashed down, thrown up long and thin, splatted on landing."""
    c = clip("run", .62)
    keys(c, (0, "inout", still(size=flat(.66, 1.1), oL=(-.3, 0, 0), oR=(.3, 0, 0))),
         (.09, "out", still(size=flat(.7), Body=(8, 0, 0), at=(0, 0, .1), oL=(-.3, 0, 0), oR=(.3, 0, 0))),
         (.18, "snap", still(size=flat(1.4), Body=(-18, 0, 0), Maw=(18, 0, 0), at=(0, .6, -.1), oB=(0, -.2, .5))),
         (.32, "out", still(size=flat(1.08, 1.12), Body=(-6, 0, 0), Maw=(22, 0, 0), at=(0, 1.2, 0), LobeL=(0, 0, 18), LobeR=(0, 0, -18))),
         (.46, "in", still(size=flat(1.28), Body=(10, 0, 0), Maw=(14, 0, 0), at=(0, .4, 0), oL=(.1, .35, 0), oR=(-.1, .35, 0))),
         (.53, "snap", still(size=flat(.54, 1.15), Body=(4, 0, 0), Maw=(-4, 0, 0), oL=(-.45, 0, 0), oR=(.45, 0, 0), oB=(0, 0, .35))),
         (.62, "inout", still(size=flat(.66, 1.1), oL=(-.3, 0, 0), oR=(.3, 0, 0))))
    return c.mark("step1", 1).mark("step2", F(.53))


def bump():
    """Rears back, winds one lobe out behind it and lashes it round and forward like an arm, the whole mass after it."""
    c = clip("attack_bump", 1.5)
    keys(c, (0, "inout", still()),
         (.45, "out", still(size=flat(.72, .82), Body=(18, -20, -6), Maw=(20, 0, 0), at=(0, 0, .7), oR=(.6, .55, .9), LobeR=(-12, -35, -20), oL=(-.2, 0, .1))),
         (.58, "linear", still(size=flat(.7, .82), Body=(20, -24, -7), Maw=(24, 0, 0), at=(0, 0, .76), oR=(.7, .75, 1.05), LobeR=(-16, -42, -24), oL=(-.2, 0, .1))),
         (.70, "in", still(size=flat(.92, 1.6), Body=(-24, 20, 8), Maw=(30, 0, 0), at=(0, .25, -1.25), oR=(-.5, .15, -1.55), LobeR=(18, 40, 16), oB=(0, 0, .5))),
         (.85, "out", still(size=flat(.66, 1.28), Body=(-15, 26, 6), Maw=(-8, 0, 0), at=(0, 0, -.6), oR=(-.8, 0, -1.3), LobeR=(8, 55, 0))),
         (1.05, "inout", still(size=flat(1.15, .9), Body=(8, 4, -3), Maw=(6, 0, 0), oR=(-.1, .1, -.3), LobeR=(0, 10, 0))),
         (1.5, "inout", still()))
    c.shake(F(.85), .1, 4.5, 4)
    return c.mark("release", F(.58)).mark("hit1", F(.70)).mark("trail_on", F(.58)).mark("trail_off", F(.8)).mark("recover", F(.9))


def pounce():
    """Draws itself down, trembles, leaps as a long gaping drop and comes down flat, slopping out all round."""
    c = clip("attack_pounce", 2.1)
    keys(c, (0, "inout", still()),
         (.45, "out", still(size=flat(.58), Body=(8, 0, 0), Maw=(5, 0, 6), at=(0, 0, .3), oL=(-.3, 0, 0), oR=(.3, 0, 0))),
         (.80, "inout", still(size=flat(.48), Body=(12, 0, 0), Maw=(10, 0, -6), at=(0, 0, .4), oL=(-.4, 0, 0), oR=(.4, 0, 0))),
         (.90, "snap", still(size=flat(1.65), Body=(-20, 0, 0), Maw=(26, 0, 0), at=(0, 1.4, -.2), oB=(0, -.3, .5))),
         (1.06, "out", still(size=flat(1.12, 1.12), Body=(-6, 0, 0), Maw=(34, 0, 0), at=(0, 3.7, 0), LobeL=(0, 0, 28), LobeR=(0, 0, -28), oL=(-.3, .3, 0), oR=(.3, .3, 0))),
         (1.18, "in", still(size=flat(1.4), Body=(8, 0, 0), Maw=(38, 0, 0), at=(0, 2.0, 0), LobeL=(0, 0, 36), LobeR=(0, 0, -36), oL=(0, .6, 0), oR=(0, .6, 0))),
         (1.25, "linear", still(size=flat(.34, 1.1), Body=(-4, 0, 0), Maw=(-10, 0, 0), oL=(-.9, 0, -.2), oR=(.9, 0, -.2), oB=(0, 0, .8), LobeL=(0, 0, -12), LobeR=(0, 0, 12))),
         (1.42, "out", still(size=flat(1.22), Body=(4, 0, 0), Maw=(14, 0, 0), at=(0, .3, 0), oL=(-.5, .2, 0), oR=(.5, .2, 0), oB=(0, .1, .4))),
         (1.60, "inout", still(size=flat(.76), oL=(-.2, 0, 0), oR=(.2, 0, 0))),
         (1.82, "inout", still(size=flat(1.09))),
         (2.1, "inout", still()))
    for t in (.45, .55, .65, .73):
        c.shake(F(t), .04, 12, 14)
    c.shake(F(1.25), .09, 4.5, 4.5)
    return c.mark("release", F(.80)).mark("hit1", F(1.25)).mark("slam1", F(1.25)).mark("recover", F(1.45))


def slam():
    """Rears up as tall as it can, lobes raised like shoulders, hangs, and falls in one flat splash."""
    c = clip("attack_slam", 2.3)
    keys(c, (0, "inout", still()),
         (.4, "out", still(size=flat(.68), Body=(-8, 0, 0), oL=(-.2, 0, 0), oR=(.2, 0, 0))),
         (1.0, "inout", still(size=flat(1.55), Body=(16, 0, 5), Maw=(30, 0, 0), at=(0, .15, .3), oL=(.2, .7, 0), oR=(-.2, .7, 0), LobeL=(0, 0, 22), LobeR=(0, 0, -22))),
         (1.30, "inout", still(size=flat(1.68), Body=(20, 0, -5), Maw=(38, 0, 0), at=(0, .25, .35), oL=(.25, .95, 0), oR=(-.25, .95, 0), LobeL=(0, 0, 32), LobeR=(0, 0, -32))),
         (1.37, "out", still(size=flat(1.45), Body=(8, 0, 0), Maw=(36, 0, 0), at=(0, 1.0, .1), oL=(0, .9, 0), oR=(0, .9, 0), LobeL=(0, 0, 40), LobeR=(0, 0, -40))),
         (1.45, "in", still(size=flat(.3, 1.05), Body=(-6, 0, 0), Maw=(-12, 0, 0), oL=(-1.35, 0, -.3), oR=(1.35, 0, -.3), oB=(0, 0, 1.2), LobeL=(0, 0, -16), LobeR=(0, 0, 16))),
         (1.62, "out", still(size=flat(.52), Maw=(-6, 0, 0), at=(0, .1, 0), oL=(-1.5, 0, -.35), oR=(1.5, 0, -.35), oB=(0, 0, 1.35))),
         (1.80, "inout", still(size=flat(.42), oL=(-1.2, 0, -.2), oR=(1.2, 0, -.2), oB=(0, 0, 1.0))),
         (2.05, "inout", still(size=flat(1.13), Maw=(10, 0, 0), oL=(.1, .1, 0), oR=(-.1, .1, 0))),
         (2.3, "inout", still()))
    c.shake(F(.7), .035, 9, 3)
    c.shake(F(1.45), .1, 5.5, 3.5)
    return c.mark("release", F(1.35)).mark("hit1", F(1.45)).mark("slam1", F(1.45)).mark("glint1", F(1.0)).mark("recover", F(1.7))


def spit():
    """Swells behind, the mouth hauls wide open, and it heaves a gob of itself out."""
    c = clip("attack_spit", 1.6)
    keys(c, (0, "inout", still()),
         (.55, "out", still(size=flat(1.18, .88), Body=(18, 0, 0), Maw=(-6, 0, 0), at=(0, 0, .35), oB=(0, .5, .45), oL=(-.3, .2, .2), oR=(.3, .2, .2))),
         (.70, "inout", still(size=flat(1.22, .86), Body=(20, 0, 0), Maw=(6, 0, 0), at=(0, 0, .4), oB=(0, .65, .5), oL=(-.35, .25, .2), oR=(.35, .25, .2))),
         (.80, "snap", still(size=flat(.78, 1.32), Body=(-22, 0, 0), Maw=(42, 0, 0), oM=(0, .25, 0), at=(0, 0, -.45), oB=(0, -.2, -.4))),
         (1.0, "out", still(size=flat(1.05), Body=(8, 0, 0), Maw=(14, 0, 0))),
         (1.6, "inout", still()))
    c.shake(F(.82), .055, 5, 5)
    return c.mark("release", F(.70)).mark("hit1", F(.80)).mark("glint1", F(.35)).mark("recover", F(1.0))


def flinch(way, side):
    """The dent goes in where the blow came and the wave runs away from it. side: (pitch, roll) it is thrown."""
    pitch, roll = side
    c = clip("hit_light_" + way, .45)
    squeeze = flat(.76, .76) if pitch else (.74, .86, 1.3)
    keys(c, (0, "inout", still()),
         (.06, "snap", still(size=squeeze, Body=(pitch * 22, 0, roll * 22), Maw=(14, 0, roll * 8), at=(-roll * .28, 0, pitch * .28))),
         (.17, "out", still(size=flat(1.22, 1.12 if pitch else .88), Body=(-pitch * 7, 0, -roll * 7), Maw=(-6, 0, 0), oL=(0, .25, 0), oR=(0, .25, 0))),
         (.29, "inout", still(size=flat(.89), Body=(pitch * 3, 0, roll * 3), Maw=(5, 0, 0))),
         (.45, "inout", still()))
    return c


def stagger():
    c = clip("stagger", 1.1)
    keys(c, (0, "inout", still()),
         (.12, "snap", still(size=flat(.52), Body=(14, 0, 6), Maw=(30, 0, 10), at=(0, 0, .4), oL=(-.7, 0, 0), oR=(.7, 0, 0))),
         (.55, "inout", still(size=flat(.58), Body=(9, 0, -4), Maw=(22, 0, -8), at=(0, 0, .35), oL=(-.6, 0, 0), oR=(.6, 0, 0))),
         (.82, "inout", still(size=flat(1.11), Body=(-5, 0, 0), Maw=(4, 0, 0))),
         (1.1, "inout", still()))
    c.shake(F(.14), .08, 4.0, 3.5)
    return c


def launched():
    c = clip("launched", 1.0)
    return keys(c, (0, "inout", still()),
                (.2, "out", still(size=flat(1.34), Body=(22, 0, 8), Maw=(30, 0, 0), at=(0, .4, .1), oL=(-.3, .5, 0), oR=(.3, .6, 0))),
                (1.0, "inout", still(size=flat(1.18), Body=(30, 0, 10), Maw=(36, 0, 0), at=(0, .4, .1), oL=(-.45, .3, 0), oR=(.45, .4, 0))))


# where each swallowed thing comes to lie: (studs across, studs back) from the middle, and its turn (pitch, yaw, roll)
LIES = {"Lantern": ((.5, -2.6), (-90, 70, 0)), "Helmet": ((-2.7, -1.0), (28, 40, 150)), "Bones": ((2.6, .2), (0, 25, 86)),
        "Branch": ((-.9, 2.1), (78, 20, 12))}
JOINT_OF = {"Lantern": "Core", "Helmet": "Helmet", "Bones": "Bones", "Branch": "Branch"}


def death():
    """It heaves up, the skin gives, and the whole body of it falls into its own water. What it took stays lying there."""
    c = clip("death", 1.6)

    def d(size, sink, rise, fall, **more):
        return still(size=size, sink=(sink,), rise=(rise,), fall=(fall,), **more)
    keys(c, (0, "inout", d((1, 1, 1), 0, 0, 0)),
         (.16, "out", d(flat(1.5), 0, 0, 0, Body=(14, 0, 8), Maw=(40, 0, 0), oL=(.2, .7, 0), oR=(-.2, .7, 0))),
         (.34, "in", d(flat(.3), .15, DEEP + .3, .45, Maw=(-10, 0, 0), oL=(-1.6, 0, -.3), oR=(1.6, 0, -.3), oB=(0, 0, 1.4))),
         (.55, "out", d((1.2, .7, 1.2), 1.7, DEEP + .55, .85, Maw=(-25, 0, 0), oL=(-1.7, -.4, -.4), oR=(1.7, -.4, -.4), oB=(0, -.4, 1.5))),
         (.72, "in", d((1, 1, 1), 3.6, DEEP + .55, 1.0, Maw=(-30, 0, 0))),
         (.95, "out", d((1, 1, 1), 4.1, DEEP + .55, 1.08, Maw=(-30, 0, 0))),
         (1.6, "inout", d((1, 1, 1), 4.6, DEEP + .5, 1.0, Maw=(-30, 0, 0))))
    return c.mark("fall1", F(.34))


def clips():
    return [idle(), walk(), run(), bump(), pounce(), slam(), spit(),
            flinch("front", (1, 0)), flinch("back", (-1, 0)), flinch("left", (0, -1)), flinch("right", (0, 1)),
            stagger(), launched(), death()]


def card():
    with open(os.path.join(OUT, KIND + ".rig.json")) as f:
        return json.load(f)


def turn_of(pitch, yaw, roll):
    k = 3.14159265 / 180
    return S.about((0, 1, 0), yaw * k) * S.about((0, 0, 1), roll * k) * S.about((1, 0, 0), pitch * k)


def late(c, sizes, frames):
    """Each soft part and thing inside follows the height and width of the body some frames behind it."""
    loop = S.loops(c.name)
    n = len(sizes)
    for f, frame in enumerate(frames):
        for joint, (lag, high, wide, out) in LATE.items():
            past = sizes[(f - lag) % (n - 1)] if loop else sizes[max(f - lag, 0)]
            now = sizes[f]
            dy = max(-.8, min(.8, (past[1] - now[1]) * 2.2 * high))
            dw = max(-.7, min(.7, (past[0] - now[0]) * 1.8 * wide))
            x, y, z = c.value(OFFSETS[joint], f) if joint in OFFSETS else NONE
            p = (x + out[0] * dw, y + dy, z + out[1] * dw)
            turn = frame.get(joint, CF())
            frame[joint] = turn.at(p)


def solve(c, skeleton, centres, halves):
    frames = c.frames()
    # keys are blended straight, which would swell it half way between tall and flat: hold the volume
    sizes = [(x * (x * y * z) ** -.5, y, z * (x * y * z) ** -.5) for x, y, z in c.squash()]
    for frame in frames:
        for joint in skeleton.pivot:
            frame.setdefault(joint, CF())
    late(c, sizes, frames)
    for i, frame in enumerate(frames):
        x, y, z = frame["Root"].p
        if c.name != "death":
            # a hop is the slime's, not the puddle's
            frame["Root"] = frame["Root"].at((x, 0, z))
            frame["Skirt"] = CF((0, y, 0))
            continue
        sink, rise, fall = c.value("sink", i)[0], c.value("rise", i)[0], c.value("fall", i)[0]
        frame["Root"] = frame["Root"].at((0, rise, 0))
        frame["Skirt"] = CF((0, -sink - rise, 0))
        if fall <= 0:
            continue
        share = min(fall, 1.0)
        for part, ((lx, lz), turn) in LIES.items():
            joint = JOINT_OF[part]
            pivot, centre, half = skeleton.pivot[joint], centres[part], halves[part]
            end = turn_of(*turn)
            corners = [end.turn(R.sub((centre[0] + a * half[0], centre[1] + b * half[1], centre[2] + e * half[2]), pivot))
                       for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
            rest = (lx, -min(p[1] for p in corners) - .25 - (.5 if part == "Branch" else 0), lz)
            where = tuple(p + (q - p) * share for p, q in zip(pivot, rest))
            # it drops faster than it travels, with a small bounce as it lands
            where = (where[0], pivot[1] + (rest[1] - pivot[1]) * share * share + max(fall - 1, 0) * 3, where[2])
            goal = CF(where) * turn_of(*[a * share for a in turn]) * CF(R.mul(pivot, -1))
            frame.pop(joint, None)
            under = skeleton.pose(frame)["LobeL" if joint == "Bones" else "Body"]
            frame[joint] = CF(R.mul(pivot, -1)) * under.inv() * goal * CF(pivot)
    return frames, sizes

def text(kind, raws):
    out = ["--!strict", "-- generated by art/mobs/clips_mire_slime_v2.py, do not edit", "return {"]
    for name, raw in raws.items():
        out += [f"\t{name} = {{", f"\t\tlength = {raw['length']},", f"\t\tfps = {raw['fps']},",
                "\t\tmarks = { " + ", ".join(f"{n} = {t}" for n, t in raw["marks"].items()) + " }," if raw["marks"] else "\t\tmarks = {},",
                "\t\tjoints = {"]
        out += [f'\t\t\t{j} = "{C.text(flat_, 4)}",' for j, flat_ in raw["joints"].items()]
        out.append("\t\t},")
        if raw.get("at"):
            out += ["\t\tat = {"] + [f'\t\t\t{j} = "{C.text(flat_, 3)}",' for j, flat_ in raw["at"].items()] + ["\t\t},"]
        out.append(f'\t\troot = "{C.text(raw["root"], 3)}",')
        out.append("\t\tscale = { " + ", ".join(map(str, raw["scale"])) + " },")
        out.append("\t},")
    out.append("}")
    return "\n".join(out) + "\n"


def rigs():
    """One set of meshes, two sizes, the gel see-through."""
    path = os.path.join(DATA, "MobRigs", KIND + ".luau")
    with open(path) as f:
        made = f.read()
    if "-- deepened" not in made:
        made = made.replace("return {", "-- deepened and sized by art/mobs/clips_mire_slime_v2.py\nreturn {", 1)
        for name, down in (("Root", -DEEP), ("Skirt", DEEP)):
            made = re.sub(rf'(name = "{name}",\s+part0 = "\w+",\s+part1 = "\w+",\s+c0 = {{ [-\d.]+, )([-\d.]+)',
                          lambda m: m[1] + f"{float(m[2]) + down:.4f}", made)
        for part, clear in CLEAR.items():
            made, n = re.subn(rf'(\{{ name = "{part}", mesh = [^\n]*?) \}},\n', rf'\1, clear = {clear} }},\n', made)
            assert n == 1, part
    for name, size in SIZES.items():
        with open(os.path.join(DATA, "MobRigs", name + ".luau"), "w", newline="\n") as f:
            f.write(re.sub(r"\tscale = [\d.]+,", f"\tscale = {size},", made))


def sheets(skeleton, centres, solved, end):
    job = []
    for c, frames, sizes in solved:
        picks = {round(i * c.length / 8) for i in range(9)}
        picks |= {f for n, f in c.marks.items() if n.startswith("hit")}
        shots = []
        for f in sorted(picks):
            parts, sq = skeleton.pose(frames[f]), sizes[f]
            out = {}
            for p, centre in centres.items():
                cf = parts[p]
                cols = [R.mul(col, s) for col, s in zip((cf.x, cf.y, cf.z), sq)]
                middle = tuple(a * s for a, s in zip(cf.point(centre), sq))
                back = R.add(R.add(R.mul(cols[0], centre[0]), R.mul(cols[1], centre[1])), R.mul(cols[2], centre[2]))
                if p == "Puddle":
                    middle = R.add(middle, (0, -DEEP * sq[1], 0))
                out[p] = [list(cols[0]), list(cols[1]), list(cols[2]), list(R.sub(middle, back))]
            shots.append(dict(t=f / 60, hit=f == c.marks.get("hit1"), parts=out))
        job.append(dict(name=c.name, shots=shots, side=c.name.startswith(("attack_", "death"))))
    path = os.path.join(HERE, "work", KIND + "_motion.json")
    with open(path, "w") as f:
        json.dump(job, f)
    import subprocess

    import build
    build.blender(os.path.abspath(__file__), [build.windows(path), end], keep=("mob ", "!!", "sheet "))
    subprocess.run(["/mnt/e/tools/fae-py/bin/python3", "-c",
                    "import glob,os,sys\nfrom PIL import Image\nfor p in glob.glob(os.path.join(sys.argv[1], 'mire_slime_v2_motion*.png')):\n"
                    "    Image.open(p).convert('RGB').save(p[:-4] + '.jpg', quality=88); os.remove(p)", M.REVIEW], check=True)


def render(path, end):
    """In Blender: one row for every clip over a floor, so what has sunk under it is gone."""
    import bpy
    import numpy as np
    from mathutils import Matrix

    import look
    import mob_sheet
    import stage
    body, _ = mob_sheet.load(KIND)
    with open(path) as f:
        job = json.load(f)
    stage.studio(False)
    ground = bpy.data.meshes.new("floor")
    ground.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)])
    floor = bpy.data.objects.new("floor", ground)
    paint = bpy.data.materials.new("floor")
    paint.diffuse_color = (.3, .34, .22, 1)
    paint.use_nodes = True
    shader = next(n for n in paint.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (.16, .19, .11, 1)
    shader.inputs["Roughness"].default_value = .9
    ground.materials.append(paint)
    bpy.context.scene.collection.objects.link(floor)
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    def wear(shot):
        for name, (x, y, z, p) in shot["parts"].items():
            m = Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))
            body[name].matrix_world = swap @ m @ swap.inverted()
        bpy.context.view_layer.update()
    w, h = 250, 210
    for page, side in (("_motion_attacks", True), ("_motion", False)):
        rows = []
        for one in (c for c in job if c["side"] == side):
            box = np.array([(x, y, z) for x in (-3.0, 3.0) for y in (-3.4, 2.6) for z in (0, 6.0 if side else 4.2)])
            for turn, title in ((35, ""), (90, " side")) if side else ((35, ""),):
                row = []
                for i, shot in enumerate(one["shots"]):
                    wear(shot)
                    stage.frame(box, turn, 14, w, h, 1.0)
                    label = (one["name"] + title + "  " if not i else "") + f"{shot['t']:.2f}" + (" HIT" if shot["hit"] else "")
                    row.append(stage.titled(look.shoot(w, h), label))
                rows.append(row)
        stage.save(rows, KIND + page + end)


def main(args):
    if "--rigs" in args:
        return rigs()
    info = card()
    skeleton = S.Skeleton([(j["name"], j["parent"], j["child"], j["pivot"]) for j in info["joints"]])
    centres = {j["child"]: R.sub(skeleton.pivot[j["name"]], tuple(j["c1"])) for j in info["joints"]}
    halves = {p: tuple(v / 2 for v in spec["size"]) for p, spec in info["parts"].items()}
    solved, raws = [], {name: {} for name in SIZES}
    for c in clips():
        frames, sizes = solve(c, skeleton, centres, halves)
        solved.append((c, frames, sizes))
        joints = [j["name"] for j in info["joints"] if j["name"] != "Root"]
        places = {j: [f.get(j, CF()).p for f in frames] for j in joints}
        places = {j: v for j, v in places.items() if any(max(map(abs, p)) > .01 for p in v)}
        turned = [{j: (v if j == "Root" else CF((0, 0, 0), v.x, v.y, v.z)) for j, v in f.items()} for f in frames]
        raw = S.store(c.name, turned, dict(c.marks), sizes)
        print(f"clip {c.name}: {raw['length']:.2f}s height {min(s[1] for s in sizes):.2f}..{max(s[1] for s in sizes):.2f} "
              f"volume {min(s[0] * s[1] * s[2] for s in sizes):.2f}..{max(s[0] * s[1] * s[2] for s in sizes):.2f}")
        for name, size in SIZES.items():
            raws[name][c.name] = dict(raw, at={j: M.thin_at([R.mul(p, size) for p in v]) for j, v in places.items()})
    if "--dry" in args:
        return
    for name in SIZES:
        t = text(name, raws[name])
        with open(os.path.join(DATA, "MobClips", name + ".luau"), "w", newline="\n") as f:
            f.write(t)
        print(f"wrote MobClips/{name}.luau: {len(t)} characters")
    rigs()
    sheets(skeleton, centres, solved, "_round" + args[args.index("--round") + 1] if "--round" in args else "")


if __name__ == "__main__":
    if "--" in sys.argv:
        render(*sys.argv[sys.argv.index("--") + 1:])
    else:
        main(sys.argv[1:])
