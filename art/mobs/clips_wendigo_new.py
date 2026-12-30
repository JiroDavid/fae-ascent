"""Wendigo built again: it stands dead still, tips its head, and is suddenly somewhere else. The fight (claw, leap and
two-hand pounce, quake), the blows it takes and its life at home are the old Wendigo's (clips_wendigo.py), solved again on
these limbs; idle, walk, run and the first sight of a player are its own.

    python3 art/mobs/clips_wendigo_new.py            src/shared/Data/MobClips/wendigo_new*.luau and the numbers
    python3 art/mobs/clips_wendigo_new.py --check    only the numbers"""
import json
import os
import sys
from math import pi, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import animate  # noqa: E402
import clips_wendigo as old  # noqa: E402
import skeleton as S  # noqa: E402
from biped import Biped  # noqa: E402

KIND = "wendigo_new"
CLIPS = animate.CLIPS
STILL = dict(hips=(0, -.20, .14, -16, -4, 0), chest=(-24, -2, 1), head=(0, 2, 4),
             right=((1.08, -1.66, -.72), (.06, -.4, -1)), left=((-1.12, -1.60, -.88), (-.06, -.35, -1)))


def add(m, made):
    stance = old.STANCE
    feet = dict(right_foot=stance["right_foot"], left_foot=stance["left_foot"])

    def ramp(f, a, b):
        x = min(max((f - a) / (b - a), 0), 1)
        return x * x * (3 - 2 * x)

    def idle(f):
        # nothing breathes. The head goes over, stays there far too long, and is upright between two frames
        tip = ramp(f, 54, 120) - ramp(f, 170, 174) * 1.12 + ramp(f, 174, 184) * .12
        return dict(STILL, head=(0 + 4 * tip, 2 + 8 * tip, 4 - 38 * tip), **feet)
    made("idle", 216, idle)

    def leg(p, stride, duty, lift, side, wide, turn):
        p %= 1
        reach = stride * duty
        if p < duty:
            x = p / duty
            return (side * wide, -reach / 2 + reach * x, 0, turn, max(0, (x - .66) / .34) ** 1.5 * 38)
        x = (p - duty) / (1 - duty)
        return (side * wide, old.swing(stride, duty, x), lift * max(0, sin(pi * x)) ** .85, turn * (1 - .3 * sin(pi * x)), 38 * max(0, 1 - x * 2.4))

    def walk(f):
        # only the legs move: the rest of it glides, the head held over
        p = f / 66
        t = 2 * pi * p
        return {"hips": (.03 * sin(t), -.34, .10, -16, 4 * sin(t + pi / 2), 1.2 * sin(t)), "chest": (-22, -5 * sin(t + pi / 2), 0), "head": (-2, 0, 26),
                "right": ((1.06, -1.66, -.75 - .10 * sin(t)), (.05, -.3, -1)), "left": ((-1.06, -1.66, -.75 + .10 * sin(t)), (-.05, -.3, -1)),
                "left_foot": leg(p, 2.9, .60, .60, -1, .30, 6), "right_foot": leg(p + .5, 2.9, .60, .60, 1, .30, -6)}
    made("walk", 66, walk).stride = 2.9

    def run(f):
        # bent low and rigid, arms trailing, the mask level and fixed on the player
        p = f / 36
        t = 2 * pi * p
        return {"hips": (.03 * sin(t), -.46 + .06 * sin(2 * t), .24, -42, 6 * sin(t + pi / 2), 0), "chest": (-18, -8 * sin(t + pi / 2), 0), "head": (30, 0, 22),
                "right": ((1.20, -1.30, .35 + .12 * sin(t)), (.1, .6, -1)), "left": ((-1.20, -1.30, .35 - .12 * sin(t)), (-.1, .6, -1)),
                "left_foot": leg(p, 5.0, .34, .80, -1, .30, 4), "right_foot": leg(p + .5, 5.0, .34, .80, 1, .30, -4)}
    made("run", 36, run).stride = 5.0

    # first sight: still, the head snaps over, still, then the whole of it jerks low
    c = m.clip("up", 36)
    c.key(0, **STILL)
    c.key(8, **STILL)
    c.key(11, "out", head=(4, 10, -36))
    c.key(20, "linear", head=(4, 10, -36), hips=STILL["hips"], chest=STILL["chest"], right=STILL["right"], left=STILL["left"])
    c.key(23, "expo", hips=(0, -.62, -.10, -36, -8, 0), chest=(-20, 0, 0), head=(22, 0, -10), right=((1.40, -1.0, -.4), (.2, .6, -1)), left=((-1.40, -1.0, -.4), (-.2, .6, -1)))
    c.key(29, "linear", hips=(0, -.62, -.10, -36, -8, 0), head=(22, 0, -10))
    c.guard(36, "inout")
    for f, a in ((0, 3), (20, 4), (25, 36), (36, 3)):
        c.extra("Jaw", f, (-a, 0, 0))
    return c


def make(joints):
    old.Biped = lambda joints, **kw: Biped(joints, **{**kw, "kind": KIND, "plumb": ("Charm",)})
    try:
        m, clips = old.make(joints)
    finally:
        old.Biped = Biped
    m.skip = ("Charm",)
    mine = []

    def made(name, length, fn):
        mine.append(m.made(name, length, fn))
        return mine[-1]
    mine.append(add(m, made))
    for c in mine:
        at = next((i for i, o in enumerate(clips) if o.name == c.name), None)
        if at is None:
            clips.append(c)
        else:
            c.loose = c.loose or (clips[at].loose if c.name != "idle" else {})
            clips[at] = c
    return m, clips


def build():
    with open(os.path.join(HERE, "..", "out", "creatures", KIND, KIND + ".rig.json")) as f:
        card = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    m, clips = make(joints)
    skeleton = S.Skeleton(joints)
    out = {}
    # its home has no cord to hang a blade on
    for c in (c for c in clips if c.name != "home_hang"):
        marks = {n: f for n, f in c.marks.items() if n != "stride"}
        if hasattr(c, "stride"):
            marks["stride"] = round(c.stride * card["scale"], 3)
        frames = c.frames()
        if getattr(c, "only", None):
            frames = [{n: f[n] for n in ("Root", *c.only)} for f in frames]
            for f in frames:
                f["Root"] = S.CF()
        out[c.name] = S.store(c.name, frames, marks, getattr(c, "squash", None) and c.squash())
        out[c.name]["miss"] = getattr(c, "miss", [])
    return card, skeleton, out


def main(check):
    _, skeleton, clips = build()
    print(f"{KIND}: {len(clips)} clips: {' '.join(clips)}")
    animate.report(KIND, skeleton, clips)
    if check:
        return
    for name, text in S.files(KIND, clips).items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text.replace(f"art/mobs/animate.py from art/mobs/clips_{KIND}.py", f"art/mobs/clips_{KIND}.py"))
        print(f"  {name}.luau {len(text)} characters")


if __name__ == "__main__":
    main("--check" in sys.argv)
