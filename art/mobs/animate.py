"""python3 art/mobs/animate.py oni              clips_<kind>.py -> src/shared/Data/MobClips/<kind>.luau, with the measurements
python3 art/mobs/animate.py oni --check attack_swing   only the numbers"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import skeleton as S  # noqa: E402
from skeleton import C, R  # noqa: E402

OUT = os.path.join(HERE, "..", "out", "mobs")
CLIPS = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))


def load(kind, only=None):
    """The skeleton, and name -> stored clip."""
    with open(os.path.join(OUT, kind.capitalize() + ".rig.json")) as f:
        card = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    model, clips = importlib.import_module("clips_" + kind).make(joints)
    skeleton = S.Skeleton(joints)
    out = {}
    for c in clips:
        if only and c.name not in only:
            continue
        marks = {n: f for n, f in c.marks.items() if n != "stride"}
        if hasattr(c, "stride"):
            marks["stride"] = round(c.stride * card["scale"], 3)
        frames = c.frames()
        if getattr(c, "only", None):
            # laid over another clip: nothing but its own joints
            frames = [{n: f[n] for n in ("Root", *c.only)} for f in frames]
            for f in frames:
                f["Root"] = S.CF()
        out[c.name] = S.store(c.name, frames, marks, getattr(c, "squash", None) and c.squash())
        out[c.name]["miss"] = getattr(c, "miss", [])
    return card, skeleton, out


def lowest(skeleton, points, raw, f):
    turns, scale = S.replay(raw, f, skeleton.names)
    parts = skeleton.pose(turns)
    return {p: min(parts[p].point(q)[1] for q in qs) * scale[1] for p, qs in points.items() if p in parts}


def report(kind, skeleton, clips):
    with open(os.path.join(HERE, "work", kind + ".points.json")) as f:
        points = json.load(f)
    for name, raw in clips.items():
        last = round(raw["length"] * 60)
        lows = [lowest(skeleton, points, raw, f) for f in range(last + 1)]
        notes = []
        for part in points:
            if part.startswith("Whip"):
                continue
            deep = [(l[part], f) for f, l in enumerate(lows) if l[part] < -0.08]
            if deep:
                notes.append(f"{part} {min(deep)[0]:.2f} under at f{min(deep)[1]} ({len(deep)} f)")
        float_ = max((min(l.values()), f) for f, l in enumerate(lows))
        miss = {}
        for f, one in enumerate(raw["miss"]):
            for k, v in one.items():
                if v > 0.08 and v > miss.get(k, (0,))[0]:
                    miss[k] = (v, f)
        size = sum(len(j) // 5 for j in raw["joints"].values())
        print(f"{name:18s} {raw['length']:.2f} s  {size:4d} keys  " + " ".join(f"{n}={v}" for n, v in raw["marks"].items()))
        for n in notes:
            print("    !! " + n)
        for k, (v, f) in miss.items():
            print(f"    !! {k} misses its place by {v:.2f} at f{f}")
        if name.startswith(("idle", "walk", "attack", "hit")) and "charge" not in name and "pounce" not in name and "lunge" not in name and float_[0] > 0.08:
            print(f"    !! nothing on the floor at f{float_[1]}: {float_[0]:.2f}")
        if name in ("idle", "walk", "run", "downed", "pinned"):
            a, b = S.replay(raw, 0, skeleton.names)[0], S.replay(raw, last, skeleton.names)[0]
            seam = max(R.quat_angle(a[n].quat(), b[n].quat()) for n in skeleton.names)
            if seam > 0.6:
                print(f"    !! the loop jumps by {seam:.1f} degrees")


def main(args):
    kind = args[0]
    only = args[args.index("--check") + 1:] if "--check" in args else None
    card, skeleton, clips = load(kind, only)
    report(kind, skeleton, clips)
    if "--check" in args:
        return
    texts = S.files(kind, clips)
    for name, text in texts.items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text)
    old = len(texts) + 1
    while old > 1 and os.path.exists(os.path.join(CLIPS, f"{kind}_{old}.luau")):
        os.remove(os.path.join(CLIPS, f"{kind}_{old}.luau"))
        old += 1
    print(f"{kind}: {len(clips)} clips, " + ", ".join(f"{n} {len(t)}" for n, t in texts.items()) + " characters")


if __name__ == "__main__":
    main(sys.argv[1:])
