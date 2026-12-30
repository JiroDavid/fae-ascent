"""Hesta Koll, second motion, on top of clips_hesta.py (same body, same poses).

    python3 art/mobs/clips_hesta_v2.py [--check] [--only a,b]     writes MobClips/hesta.luau and hesta_2.luau

What it changes (docs/combat/study/HUMANOID.md, section 4):
- reach: around every hit the right arm is opened to nearly its full length;
- the body leads: hips, then chest, then the hammer, meeting again on the hit;
- every step in her rows has feet under it;
- a closer, attack_leap, three body lengths."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clips_hesta as H  # noqa: E402
from clips_hesta import R, S, add, unit, bump, foot, hand, two, loose, wide, shudder, TOP, BACK, WOUND, SLAMMED, ZERO  # noqa: E402

EXTEND = .99
# seconds the part is ahead of the hammer while nothing is being hit
LEAD = {"hips": .06, "root": .045, "waist": .025}
# clip -> the steps of its row: (from, to), so that a foot is in the air while the body travels
STEPS = {"attack_anvil": [(.90, 1.18)], "attack_anvil2": [(.76, 1.03), (1.72, 2.0)],
         "attack_beats": [(.92, 1.14), (1.64, 1.86)], "attack_beats3": [(.92, 1.14), (1.64, 1.86), (2.36, 2.56)],
         "attack_ring": [(.82, 1.12)]}
HITS = ("attack_anvil", "attack_anvil2", "attack_beats", "attack_beats3", "attack_rush", "attack_ring", "attack_leap")


Base = H.Clip


class Led(Base):
    """The same keys, the hips and chest read a little early."""

    def at(self, t):
        pose = Base.at(self, t)
        hits = [v for n, v in self.marks.items() if n.startswith("hit")]
        near = min((abs(t - h) for h in hits), default=1.0)
        share = max(0.0, min(1.0, (near - .03) / .12)) * min(1.0, t / .2, (self.length - t) / .2)
        if share > 0 and not self.loop:
            for part, lead in LEAD.items():
                ahead = Base.at(self, min(t + lead * share, self.length))
                pose[part] = ahead[part]
        return pose


H.Clip = Led


def leap(m):
    """Three of her own lengths through the air, the hammer over her head, and down on him."""
    c = H.Clip("attack_leap", 2.7)
    c.key(.30, "inout", hips=(0, -.80, .25), root=(6, -20, 0), waist=(16, -16, 0), neck=(-10, 30, 0), hammer="drag", rhand=BACK, **wide(-.1))
    c.key(.74, "inout", hips=(0, -1.10, .40), root=(8, -34, 0), waist=(18, -28, 0), neck=(-16, 56, 0), lhand=two(1.0, (-1, -.8, -.2)), rhand=WOUND)
    c.layer(shudder(.45, .88, 2.0, 13))
    c.key(.95, "snap", hips=(0, -.05, -.30), root=(10, -10, 0), waist=(4, -12, 0), neck=(-12, 18, 0),
          rfoot=foot(.15, .80, .15, -20, 45), lfoot=foot(-.2, -.70, .70, 8), rhand=hand((1.40, 4.60, .40), (.30, .75, .59), pole=(1, -.3, .3)))
    c.key(1.18, "out", hips=(0, 1.55, -.20), root=(-10, 0, 0), waist=(-20, 0, 0), neck=(14, 0, 0),
          rfoot=foot(.35, .90, 2.10, -20, 30), lfoot=foot(-.35, -.35, 2.25, 14, 10), lhand=two(1.1, (-1, 0, -.2)), rhand=TOP)
    c.key(1.34, "in", hips=(0, 1.00, -.35), waist=(-16, 0, 0), rfoot=foot(.45, .65, 1.10, -22), lfoot=foot(-.35, -.80, .90, 14),
          rhand=hand((.34, 5.62, -.75), (.02, .97, -.22), pole=(1, 0, -.2)))
    c.key(1.45, "lin", hips=(0, -1.05, -.55), root=(22, 0, 0), waist=(30, 0, 0), neck=(-28, 0, 0),
          rfoot=foot(.45, .55, 0, -22), lfoot=foot(-.35, -.85, 0, 14), rhand=SLAMMED)
    c.key(1.64, "snap", hips=(0, -1.35, -.65), root=(26, 0, 0), waist=(40, 0, 0), neck=(-10, 0, 0))
    c.layer(shudder(1.45, 1.80, 2.6, 12))
    c.key(2.00, "inout", hips=(0, -1.15, -.45), waist=(30, 0, 0), neck=(-22, 0, 0))
    c.key(2.36, "inout", hips=(.05, -.50, .10), root=(4, -8, 0), waist=(10, -8, 0), neck=(-4, 8, 0), lhand=loose(), rhand=hand((1.80, 1.80, -.90), (.30, -.30, -.90)))
    c.home(c.length)
    c.marks.update(stroke1=.45, release=.95, hit1=1.45, recover=1.90)
    return c


def stepped(c):
    """A stride for every step of the row: the left foot goes out first, then the right, and lands as the step ends."""
    spans = STEPS.get(c.name)
    if not spans:
        return c

    def f(t, pose):
        for n, (a, b) in enumerate(spans):
            key, other = ("lfoot", "rfoot") if n % 2 == 0 else ("rfoot", "lfoot")
            k = bump(t, a, b) ** .5
            if k <= 0 or "knee" in pose[key]:
                continue
            u = (t - a) / (b - a)
            moved = dict(pose[key])
            moved["lift"] += .55 * k
            moved["z"] += .75 * (1 - 2 * u) * k
            pose[key] = moved
            drag = dict(pose[other])
            drag["z"] += .45 * k
            drag["heel"] += 30 * k
            pose[other] = drag
            pose["hips"] = add(pose["hips"], (0, -.12 * bump(t, b - .06, b + .14), 0))
    return c.layer(f)


def reached(m, clip, pose, t):
    """The pose, with the hammer hand pushed out to the end of the arm around a hit."""
    hits = [v for n, v in clip.marks.items() if n.startswith("hit")]
    if clip.name not in HITS:
        return pose
    weight = 0.0
    for h in hits:
        d = t - h
        weight = max(weight, max(0.0, 1 + d / .09) if d < 0 else 1.0 if d <= .11 else max(0.0, 1 - (d - .11) / .16))
    if weight <= 0:
        return pose
    rig = m.rig
    for _ in range(3):
        ext, shoulder, wrist, long = extension(m, m.solve(pose))
        if ext >= EXTEND - .005:
            break
        goal = R.add(shoulder, R.mul(unit(R.sub(wrist, shoulder)), EXTEND * long))
        h = dict(pose["rhand"])
        h["grip"] = add(h["grip"], R.mul(R.sub(goal, wrist), weight))
        pose = {**pose, "rhand": h}
    return pose


def extension(m, turns):
    rig = m.rig
    parts = rig.parts(turns)
    at = lambda joint, part: parts[part].point(rig.pivot[joint])
    s, e, w = at("RightShoulder", "UpperTorso"), at("RightElbow", "RightUpperArm"), at("RightWrist", "RightLowerArm")
    long = R.size(R.sub(e, s)) + R.size(R.sub(w, e))
    return R.size(R.sub(w, s)) / long, s, w, long


def bake(m, clip):
    solve, count = m.solve, int(round(clip.length * H.FPS)) + 1
    plain = clip.at
    clip.at = lambda t: reached(m, clip, plain(t), t)
    frames = H.bake(m, clip)
    if clip.name in HITS:
        got = []
        for n, t in sorted(clip.marks.items()):
            if n.startswith("hit"):
                i = int(round(t * H.FPS))
                got.append(f"{n} {min(extension(m, frames[j])[0] for j in range(i, min(i + 6, count))) * 100:.0f}%")
        print(f"  arm at {clip.name}: " + ", ".join(got))
    return frames


def clips(m):
    return [stepped(c) for c in H.clips(m)] + [leap(m)]


def main(args):
    m = H.Rig()
    only = args[args.index("--only") + 1].split(",") if "--only" in args else None
    raws, film = {}, {}
    for clip in clips(m):
        if only and clip.name not in only:
            continue
        frames = bake(m, clip)
        if clip.name.startswith("attack_"):
            H.check(m, clip, frames)
        raws[clip.name] = H.stored(clip, frames)
        if "--film" in args and clip.name.startswith("attack_"):
            last = len(frames) - 1
            take = [round(i * last / 11) for i in range(12)]
            for n, t in clip.marks.items():
                if n.startswith("hit"):
                    at = int(round(t * H.FPS))
                    take[min(range(12), key=lambda i: abs(take[i] - at))] = at
            film[clip.name] = [dict(t=f / H.FPS, parts={p: [cf.x, cf.y, cf.z, cf.p] for p, cf in
                               m.rig.parts(S.replay(raws[clip.name], f, m.rig.skeleton.names)[0]).items()}) for f in take]
    if film:
        os.makedirs(os.path.join(H.OUT, "hesta"), exist_ok=True)
        with open(os.path.join(H.OUT, "hesta", "frames.json"), "w") as f:
            json.dump(film, f)
    if "--check" in args or only:
        return
    for name, text in S.files("hesta", raws).items():
        text = text.replace("art/mobs/clips_hesta.py", "art/mobs/clips_hesta_v2.py")
        out = args[args.index("--out") + 1] if "--out" in args else H.CLIPS
        with open(os.path.join(out, name + ".luau"), "w", newline="\n") as f:
            f.write(text)
        print(f"{name}: {len(text)} characters")


if __name__ == "__main__":
    main(sys.argv[1:])
