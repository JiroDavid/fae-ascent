"""Ridge Wolf. New: the sniffing idle, the trot, a gallop that folds and opens the spine, the sideways circling steps, the
double snap and the howl. The lunge, the single bite, the blows it takes and its life at home are the old wolf's
(clips_wolf.py, home.py), solved again on these legs.

    python3 art/mobs/clips_ridge_wolf.py            src/shared/Data/MobClips/ridge_wolf*.luau and the numbers
    python3 art/mobs/clips_ridge_wolf.py --check    only the numbers"""
import json
import os
import sys
from math import cos, pi, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clips_wolf  # noqa: E402
import fourleg  # noqa: E402
import skeleton as S  # noqa: E402
from clips_boar_family import reach  # noqa: E402
from fourleg import ZERO, step  # noqa: E402

KIND = "ridge_wolf"
CLIPS = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))
OWN = ("idle", "walk", "run", "attack_feint", "up")


def add(m):
    base = dict(ZERO)

    def smooth(x):
        x = min(max(x, 0), 1)
        return x * x * (3 - 2 * x)

    def idle(f):
        t = 2 * pi * f / 288
        # nose along the ground for the first half, then up and round
        down = smooth((f - 16) / 26) * (1 - smooth((f - 128) / 24))
        high = smooth((f - 156) / 22) * (1 - smooth((f - 244) / 30))
        sniff = sin(2 * pi * f / 11) * down * (sin(2 * pi * f / 74) > -.3)
        scan = sin(2 * pi * (f - 170) / 92) * high
        return dict(at=(.05 * sin(t), -.04 - .22 * down + .03 * sin(3 * t), -.10 * down), Root=(-3 * down + 2 * high, 0, sin(t)), Spine=(1.2 * sin(3 * t) - 7 * down + 3 * high, 9 * down * sin(2 * t), 0),
                    Neck=(-4 - 30 * down + 30 * high + 1.5 * sniff, 16 * down * sin(2 * t + .6) + 22 * scan, 0), Head=(3 - 8 * down + 2 * sniff + 14 * high, 9 * down * sin(2 * t + 1) + 20 * scan, 5 * scan),
                    Jaw=(-3 - 2.5 * abs(sniff), 0, 0), Tail=(6 + 5 * high, 8 * sin(2 * t), 0), FL=(0, -.28 * down, 0, 0), FR=(0, 0, 0, 0))
    m.clip("idle", 288, idle)

    def walk(f):
        p = f / 40
        t = 2 * pi * p
        feet = {paw: step(p + o, 3.7, .48, .62, 50, front=.02) for paw, o in (("BL", 0), ("FR", .02), ("BR", .5), ("FL", .52))}
        return dict(at=(.03 * sin(t), -.20 + .10 * cos(2 * t + .6), 0), Root=(1.6 * sin(2 * t), 3.5 * sin(t), 2 * sin(t)), Spine=(-2 + 2.5 * sin(2 * t + 1.2), -6 * sin(t), -3 * sin(t)),
                    Neck=(-10 - 3 * sin(2 * t + 1.6), 2 * sin(t), 0), Head=(10 + 3 * sin(2 * t + 1.9), 0, 0), Jaw=(-6, 0, 0), Tail=(8 + 4 * sin(2 * t + 2.4), 8 * sin(t + .8), 0), **feet)
    m.clip("walk", 40, walk).stride = 3.7

    def run(f):
        p = f / 30
        g = cos(2 * pi * (p - .88))      # 1: gathered, the hind paws reach past the front ones; -1: stretched flat
        feet = {paw: step(p - o, 9.6, .23, 1.05, 58, front=z) for paw, o, z in (("BL", 0, -.30), ("BR", .10, -.30), ("FL", .45, .10), ("FR", .56, .10))}
        return dict(at=(0, -.30 + .20 * cos(4 * pi * (p - .39)) + .08 * g, .16 * g), Root=(15 * g + 1, 0, 2 * sin(2 * pi * p)), Spine=(-29 * g - 1, 0, -2 * sin(2 * pi * p)),
                    Neck=(-10 + 13 * g, 0, 0), Head=(12 + 2 * g, 0, 0), Jaw=(-12 - 6 * g, 0, 0), Tail=(-10 + 22 * g, 5 * sin(2 * pi * p), 0), **feet)
    m.clip("run", 30, run).stride = 9.6

    def sideways(way):
        def fn(f):
            p = f / 36
            t = 2 * pi * p

            def paw(o):
                _, along, lift, heel = step(p + o, 2.0, .62, .46, 24)
                return (-way * along, 0, lift, heel)
            # low, the chest turned in on the one it circles, the eyes never leave him
            return dict(at=(.10 * way * sin(t * 2), -.36 + .05 * cos(2 * t), .06), Root=(-2, 0, -3 * way + 1.5 * sin(2 * t)), Spine=(-5, 4 * way, 2 * sin(t)), Neck=(-15 + 2 * sin(2 * t), 3 * way, 0),
                        Head=(15 - 2 * sin(2 * t), 5 * way, -5 * way), Jaw=(-9 - 3 * sin(t), 0, 0), Tail=(2, -16 * way + 5 * sin(2 * t), 0), FL=paw(0), BR=paw(.04), FR=paw(.5), BL=paw(.54))
        return fn
    for name, way in (("walk_left", -1), ("walk_right", 1)):
        m.clip(name, 36, sideways(way)).stride = 2.0

    # one snap, and while you answer it the second, from the other side and upward
    c = m.clip("attack_double", 150)
    c.key(0, **base)
    c.key(6, "out", at=(0, -.10, .12), Neck=(-10, 0, 0), Head=(8, 0, 0))
    c.key(8, FL=(0, 0, 0, 0), FR=(0, 0, 0, 0))
    c.key(14, "out", FL=(-.20, -.40, 0, 0), FR=(.20, -.25, 0, 0))
    c.key(22, "out", at=(0, -.68, .52), Root=(-9, 0, 0), Spine=(-9, 10, 0), Neck=(-6, 24, 8), Head=(8, 14, 18), Jaw=(-34, 0, 0), Tail=(-52, 0, 0))
    for f in range(26, 56, 4):
        c.key(f, "linear", Head=(8 + 2.5 * (-1) ** (f // 4), 15, 19))
    c.key(59, "linear", at=(0, -.74, .66), Root=(-10, 0, 0), Spine=(-10, 12, 0), Neck=(-4, 27, 9), Head=(8, 16, 20), Jaw=(-40, 0, 0), Tail=(-60, 0, 0))
    c.key(63, "linear", at=(0, -.20, -.45), Root=(5, 0, 0), Spine=(4, 0, 0), Neck=(6, 0, 0), Head=(0, 0, 0), Jaw=(-50, 0, 0), FR=(.14, -1.05, .55, 16), Tail=(4, 0, 0))
    c.key(67, "in", at=(0, -.40, -.98), Root=(-6, 0, 0), Spine=(-6, -10, -3), Neck=(-12, -12, -6), Head=(6, -10, -14), Jaw=(2, 0, 0), FR=(.14, -1.15, 0, 0), Tail=(14, 0, 0))
    c.key(76, "out", at=(.06, -.50, -.86), Spine=(-7, -20, -6), Neck=(-12, -34, -12), Head=(0, -16, -24), Jaw=(-4, 0, 0))
    c.key(94, "inout", at=(.16, -.80, -.36), Root=(-8, -8, 3), Spine=(-10, -22, -7), Neck=(-22, -26, -10), Head=(20, -10, -20), Jaw=(-24, 0, 0), Tail=(-44, -14, 0))
    c.key(103, "linear", at=(.18, -.90, -.26), Neck=(-28, -24, -10), Head=(24, -8, -18), Jaw=(-46, 0, 0))
    c.key(107, "linear", Jaw=(-52, 0, 0))
    c.key(111, "in", at=(-.04, -.06, -1.12), Root=(11, 6, -2), Spine=(8, 14, 5), Neck=(0, 20, 8), Head=(-2, 14, 16), Jaw=(2, 0, 0), Tail=(10, 8, 0), FL=(-.14, -1.10, 0, 0))
    c.key(104, FL=(-.20, -.40, 0, 0), FR=(.14, -1.15, 0, 0))
    c.key(108, "linear", FL=(-.18, -.95, .70, 20))
    c.key(119, "out", at=(-.06, -.16, -1.04), Neck=(2, 32, 12), Head=(-8, 18, 24), Jaw=(-12, 0, 0))
    c.key(132, "inout", at=(0, -.30, -.50), Root=(0, 0, 0), Spine=(-2, 0, 0), Neck=(-8, 0, 0), Head=(4, 0, 0), Jaw=(-8, 0, 0), Tail=(6, 0, 0))
    for paw, a, was in (("FR", 123, (.14, -1.15)), ("FL", 135, (-.14, -1.10))):
        c.key(a, **{paw: (*was, 0, 0)})
        c.key(a + 5, "linear", **{paw: (was[0] / 2, was[1] / 2, .28, 18)})
        c.key(a + 10, "out", **{paw: (0, 0, 0, 0)})
    c.key(150, "inout", **base)
    c.mark("release", 60).mark("hit1", 67).mark("hit2", 111).mark("trail_on", 62).mark("trail_off", 114).mark("recover", 120)

    # it has seen you: a short high howl for the others, then it comes
    c = m.clip("up", 30)
    c.key(0, **base)
    c.key(5, "out", at=(0, -.30, .10), Root=(-4, 0, 0), Spine=(-6, 0, 0), Neck=(-22, 0, 0), Head=(4, 0, 0), Jaw=(-4, 0, 0))
    c.key(12, "out", at=(0, -.16, .38), Root=(14, 0, 0), Spine=(9, 0, 0), Neck=(52, 0, 0), Head=(30, 0, 0), Jaw=(-30, 0, 0), Tail=(-22, 0, 0))
    c.key(22, "linear", at=(0, -.14, .42), Root=(15, 0, 0), Spine=(10, 0, 0), Neck=(56, 0, 0), Head=(32, 0, 0), Jaw=(-34, 0, 0), Tail=(-28, 0, 0))
    c.key(30, "inout", **base)


def build():
    """The rig card, the skeleton and the clips as the game stores them."""
    with open(os.path.join(HERE, "..", "out", "creatures", KIND, KIND + ".rig.json")) as f:
        card = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    clips_wolf.Animal = lambda _, *a: fourleg.Animal(KIND, *a)
    animal, clips = clips_wolf.make(joints)
    clips[:] = [c for c in clips if c.name not in OWN]
    add(animal)
    for c in clips:
        for keys in c.keys.values():
            keys.sort(key=lambda k: k[0])
    out, worst_paw, low = {}, {}, {}
    for c in clips:
        marks = dict((n, f) for n, f in c.marks.items() if n != "stride")
        if hasattr(c, "stride"):
            marks["stride"] = round(c.stride * card["scale"], 3)
        frames = reach(c)
        for miss in c.miss:
            for v in miss.values():
                if v > worst_paw.get(c.name, .2):
                    worst_paw[c.name] = v
        depth = min(animal.lowest(frame) for frame in frames)
        if depth < -.25:
            low[c.name] = depth
        frames = [{k: v for k, v in frame.items() if k in animal.skeleton.names} for frame in frames]
        out[c.name] = S.store(c.name, frames, marks)
        out[c.name]["miss"] = c.miss
    print(f"{KIND}: {len(out)} clips: {' '.join(out)}")
    print("  paws short by more than 0.2: " + (", ".join(f"{n} {v:.2f}" for n, v in worst_paw.items()) or "none"))
    print("  under the floor by more than 0.25: " + (", ".join(f"{n} {v:.2f}" for n, v in low.items()) or "none"))
    return card, animal.skeleton, out


def main(write):
    out = build()[2]
    if not write:
        return
    for name, text in S.files(KIND, out).items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text.replace(f"art/mobs/animate.py from art/mobs/clips_{KIND}.py", f"art/mobs/clips_{KIND}.py"))
        print(f"  {name}.luau {len(text)} characters")


if __name__ == "__main__":
    main("--check" not in sys.argv)
