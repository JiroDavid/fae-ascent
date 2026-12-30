"""Today's boar clips (clips_boar.py, unchanged) on the two new boar rigs, with two repairs. Where a leg cannot reach the
place of its paw the body gives towards it (a paw that rides with the body or is off the ground is drawn in instead). The
Redroot feelers are held off the floor, which only they need: the old boar has none.

    python3 art/mobs/clips_boar_family.py            src/shared/Data/MobClips/bristle_boar*, redroot_boar* and the numbers
    python3 art/mobs/clips_boar_family.py --check    only the numbers"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clips_boar  # noqa: E402
import fourleg  # noqa: E402
import skeleton as S  # noqa: E402
from skeleton import C, R  # noqa: E402

CLIPS = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))
KINDS = ("bristle_boar", "redroot_boar")


def short(clip, frames):
    """frame -> paw -> (the vector the leg is short by, whether the paw should stand on the floor)."""
    a, out = clip.animal, []
    for f, frame in enumerate(frames):
        pose, one = a.skeleton.pose(frame), {}
        ride = clip.value("ride", f)[0]
        for paw in clip.miss[f]:
            name, under, top, knee, ankle, ball, _ = a.legs[paw]
            x, z, lift, heel = clip.value(paw, f)
            body = pose[under]
            foot = R.rx(-R.radians(heel)).at((ball[0] + x, lift, ball[2] + z))
            if ride > 0:
                foot = R.blend(foot, body * foot, ride)
            sole = -min(foot.point(q)[1] for q in a.soles[name])
            if sole > 0:
                foot = foot.at(R.add(foot.p, (0, sole, 0)))
            line = R.sub(foot.point(R.sub(ankle, ball)), body.point(top))
            one[paw] = (R.mul(R.unit(line), clip.miss[f][paw]), ride < .5 and lift < .08)
        out.append(one)
    return out


def reach(clip, sink=None, drift=None, rounds=8, tol=.2, pull=True):
    """sink, drift: the furthest the body may give down and sideways."""
    n = clip.length + 1
    loop = S.loops(clip.name)
    shift, draw = [(0, 0, 0)] * n, {p: [1.0] * n for p in fourleg.PAWS}
    value = clip.value

    def bent(name, f):
        got = value(name, f)
        i = min(max(int(round(f)), 0), n - 1)
        if name == "at":
            return R.add(got, shift[i])
        if pull and name in fourleg.PAWS:
            k = draw[name][i]
            return (got[0] * k, got[1] * k, got[2] * k, got[3])
        return got
    clip.value = bent

    def smooth(values, wide=4):
        at = (lambda i: i % (n - 1)) if loop else (lambda i: min(max(i, 0), n - 1))
        return [sum(values[at(i + d)] for d in range(-wide, wide + 1)) / (2 * wide + 1) for i in range(n)]

    for _ in range(rounds):
        clip.miss = []
        frames = clip.frames()
        need = short(clip, frames)
        if all(R.size(v) < tol for one in need for v, _ in one.values()):
            return frames
        add = [[0.0] * n for _ in range(3)]
        less = {p: [0.0] * n for p in fourleg.PAWS}
        for f, one in enumerate(need):
            for paw, (v, stands) in one.items():
                if R.size(v) < tol * .6:
                    continue
                if stands:
                    for i in range(3):
                        if abs(v[i]) > abs(add[i][f]):
                            add[i][f] = v[i]
                else:
                    less[paw][f] = min(.35, R.size(v) * .5)
        grow = [smooth([max((add[i][min(max(f + d, 0), n - 1)] for d in range(-3, 4)), key=abs) for f in range(n)]) for i in range(3)]
        shift = [R.add(shift[f], tuple(grow[i][f] for i in range(3))) for f in range(n)]
        if sink is not None:
            shift = [(max(-drift, min(drift, x)), max(-sink, y), max(-drift, min(drift, z))) for x, y, z in shift]
        for paw in fourleg.PAWS:
            wide = smooth([max(less[paw][min(max(f + d, 0), n - 1)] for d in range(-3, 4)) for f in range(n)])
            draw[paw] = [draw[paw][f] * (1 - wide[f]) for f in range(n)]
    clip.miss = []
    return clip.frames()


def mirror(frame):
    """The same pose with left and right changed over. The feelers both grow from one side and keep their names."""
    out = {}
    for name, c in frame.items():
        other = name.replace("Left", "\0").replace("Right", "Left").replace("\0", "Right")
        out[other] = S.CF((-c.p[0], c.p[1], c.p[2]), (c.x[0], -c.x[1], -c.x[2]), (-c.y[0], c.y[1], c.y[2]), (-c.z[0], c.z[1], c.z[2]))
    return out


def up_left(animal, frame):
    """How much the left flank looks up: 1 flat to the sky, -1 pressed on the floor."""
    return -animal.skeleton.pose(frame)["Chest"].x[1]


def run(kind, write):
    with open(os.path.join(HERE, "..", "out", "creatures", kind, kind + ".rig.json")) as f:
        card = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    clips_boar.Animal = lambda _, *a, k=kind: fourleg.Animal(k, *a)
    animal, clips = clips_boar.make(joints)
    feelers = [j for j in animal.skeleton.names if j.startswith("Feeler")]
    out, worst_paw, worst_low = {}, {}, {}
    for c in clips:
        marks = dict((n, f) for n, f in c.marks.items() if n != "stride")
        if hasattr(c, "stride"):
            marks["stride"] = round(c.stride * card["scale"], 3)
        frames = reach(c)
        # dead, the redroot boar lies with its burst left flank up
        if kind == "redroot_boar" and c.name == "death":
            before = up_left(animal, frames[-1])
            if before < 0:
                frames = [mirror(frame) for frame in frames]
            print(f"  death: left flank up {before:.2f} -> {up_left(animal, frames[-1]):.2f}")
        for name in feelers:
            for frame in frames:
                frame.setdefault(name, S.CF())
            S.prop(animal.skeleton, animal.points, frames, name, [name], most=2.8, loop=S.loops(c.name))
        for f, frame in enumerate(frames):
            pose = animal.skeleton.pose(frame)
            for part in feelers:
                low = min(pose[part].point(q)[1] for q in animal.points[part])
                if low < worst_low.get(c.name, -.1):
                    worst_low[c.name] = low
        for miss in c.miss:
            for v in miss.values():
                if v > worst_paw.get(c.name, .2):
                    worst_paw[c.name] = v
        # the old boar's clips key a shield neither of these has
        frames = [{k: v for k, v in frame.items() if k in animal.skeleton.names} for frame in frames]
        out[c.name] = S.store(c.name, frames, marks)
    print(f"{kind}: {len(out)} clips")
    print("  paws short by more than 0.2: " + (", ".join(f"{n} {v:.2f}" for n, v in worst_paw.items()) or "none"))
    if feelers:
        print("  feelers under the floor by more than 0.1: " + (", ".join(f"{n} {v:.2f}" for n, v in worst_low.items()) or "none"))
    if not write:
        return
    for name, text in S.files(kind, out).items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text.replace(f"art/mobs/animate.py from art/mobs/clips_{kind}.py", "art/mobs/clips_boar_family.py"))
        print(f"  {name}.luau {len(text)} characters")


if __name__ == "__main__":
    for kind in KINDS:
        run(kind, "--check" not in sys.argv)
