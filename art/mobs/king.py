"""python3 art/mobs/king.py [clip ...] [--check]     clips_antler_king.py -> src/shared/Data/MobClips/antler_king*.luau

Measured on what is written, not on what was keyed: how far a hoof that stands on the ground slides (with the ground the
server covers under him taken off), how far a leg misses its place, how deep anything goes into the ground.
--table prints the timing rows of docs/combat/ANTLER_KING.md, --rows the attacks for Mobs.luau."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import animate  # noqa: E402
import clips_antler_king as K  # noqa: E402
import skeleton as S  # noqa: E402
from skeleton import R  # noqa: E402
from untwist import FOUR, untwist  # noqa: E402

RIG = os.path.join(HERE, "..", "out", "creatures", "antler_king", "antler_king.rig.json")
STORE = os.path.join(HERE, "work", "antler_king.clips.json")
ON = 0.12       # a hoof lower than this stands


def build(only=None):
    with open(RIG) as f:
        card = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    model, clips = K.make(joints)
    out = {}
    for c in clips:
        if only and c.name not in only:
            continue
        marks = dict(c.marks)
        if hasattr(c, "stride"):
            marks["stride"] = round(c.stride * card["scale"], 3)
        raw = S.store(c.name, untwist(S.Skeleton(joints), c.frames(), c.name in S.LOOPS, FOUR), marks)
        raw["miss"] = c.miss
        raw["turns"] = c.turns
        raw["scrape"] = getattr(c, "scrape", [])
        raw["knelt"] = c.knelt
        out[c.name] = raw
    return S.Skeleton(joints), model, out


def travel(name, t):
    """Studs he has been carried at t seconds, as Rules/Enemy.travelled does it."""
    a = K.ATTACKS.get(name[7:]) if name.startswith("attack_") else None
    if not a:
        return 0.0
    more = 0.0
    for first, last, far in a.get("bounds", []) + a.get("slides", []):
        x = min(max((t - first) / (last - first), 0), 1)
        more += far * x * x * (3 - 2 * x)
    if "travel" not in a:
        return more
    first, last, far = a["travel"]
    if "steps" in a:
        got = 0.0
        for f, l, share in a["steps"]:
            x = min(max((t - f) / (l - f), 0), 1)
            got += x * share if a["style"] == "charge" else x * x * (3 - 2 * x) * share
        return got * far + more
    x = min(max((t - first) / (last - first), 0), 1)
    return far * (x if a["style"] == "charge" else x * x * (3 - 2 * x)) + more


def measure(skeleton, model, name, raw):
    last = round(raw["length"] * 60)
    stride = raw["marks"].get("stride", 0)
    worst = (0.0, "", 0)
    deep = {}
    old = {}
    loop = name in S.LOOPS
    for f in range((2 * last if loop else last) + 1):
        g = f % last if loop else f
        turns, _ = S.replay(raw, g, skeleton.names)
        pose = skeleton.pose(turns)
        t = f / 60
        for paw in K.PAWS:
            full, _, _, _, _, ball, _ = model.legs[paw]
            p = pose[full + "Foot"].point(ball)
            # where the ball is over the ground: the body carried forward, or turned about its root
            z = p[2] - (stride * f / last if stride else travel(name, t))
            q = (p[0], p[1], z)
            if raw["turns"]:
                q = R.ry(math.radians(raw["turns"] * t)).turn(q)
            scraping = paw == "FR" and any(a - 1 <= g <= b for a, b in raw["scrape"])
            # drift: how far a standing hoof gets from where it was set down
            kneeling = paw[0] == "F" and g in raw["knelt"]
            if p[1] < ON and not scraping and not kneeling:
                down = old.get(paw) or old.setdefault(paw, (q[0], q[2]))
                gone = math.hypot(q[0] - down[0], q[2] - down[1])
                if gone > worst[0]:
                    worst = (gone, paw, g)
            else:
                old.pop(paw, None)
        for part, points in model.points.items():
            if part in pose:
                low = min(pose[part].point(x)[1] for x in points)
                if low < deep.get(part, (-.15, 0))[0]:
                    deep[part] = (low, g)
    miss = {}
    for f, one in enumerate(raw["miss"]):
        for k, v in one.items():
            if v > miss.get(k, (0.08, 0))[0]:
                miss[k] = (v, f)
    return worst, deep, miss


def table():
    print("| Attack | Phase | Warn | Strikes | Length | Recovery | Reach | Arc | Parry | Block | Dodge | Jump |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for key, a in K.ATTACKS.items():
        strikes = ", ".join(f"{t:.2f}" for t in a["hits"]) or f"runs {a['sweep'][0]:.2f}-{a['sweep'][1]:.2f}"
        arc = f"{a['arc']}" if a["arc"] else "lane 7 wide"
        print(f"| {a['label']} (`attack_{key}`) | {a['phase']} | {a['warn']:.2f} | {strikes} | {a['duration']:.2f} | {a['recovery']:.2f} | {a['reach']} | {arc} | "
              f"{a['parry']} | {a['block']} | {a['dodge']} | {a['jump']} |")


def rows():
    """The attacks as Mobs.luau writes them, from the same table the clips are keyed on."""
    for key, a in K.ATTACKS.items():
        hits = ", ".join(f"{t:.2f}" for t in a["hits"])
        out = [f'style = "{a["style"]}"', f"from = {10 if a['style'] in ('charge', 'leap') else 0}", f"to = {a['to']}", f"track = {a['track']:.2f}",
               f"release = {a['release']:.2f}", "hits = { " + hits + " }" if hits else "hits = {}", f"duration = {a['duration']:.2f}",
               f"cooldown = {a['cooldown']}", f"damage = {a['damage']}", f'blow = "{a["blow"]}"', f"shape = {a['shape']}"]
        if "travel" in a:
            first, last, far = a["travel"]
            steps = ", steps = { " + ", ".join(f"{{ from = {f:.2f}, to = {l:.2f}, share = {w} }}" for f, l, w in a["steps"]) + " }" if "steps" in a else ""
            out.append(f"travel = {{ from = {first:.2f}, to = {last:.2f}, distance = {far}{steps} }}")
        if "sweep" in a:
            first, last, radius = a["sweep"]
            out.append(f"sweep = {{ from = {first:.2f}, to = {last:.2f}, radius = {radius} }}")
        if "wave" in a:
            out.append(f"wave = {{ speed = {a['wave'][0]}, reach = {a['wave'][1]} }}")
        out.append(f"weight = {a['weight']}")
        print(f"{key} = {{ {', '.join(out)} }},")


def main(args):
    if "--table" in args:
        return table()
    if "--rows" in args:
        return rows()
    check = "--check" in args
    only = [a for a in args if not a.startswith("--")]
    skeleton, model, clips = build(only)
    print(f"{'clip':20}{'len':>6} {'slide':>6}  notes")
    for name, raw in clips.items():
        worst, deep, miss = measure(skeleton, model, name, raw)
        notes = [f"slide {worst[1]} f{worst[2]}"] if worst[0] >= .1 else []
        notes += [f"{p} {v[0]:.2f} under f{v[1]}" for p, v in deep.items()]
        notes += [f"{p} misses {v[0]:.2f} f{v[1]}" for p, v in miss.items()]
        if name in S.LOOPS:
            a, b = (S.replay(raw, f, skeleton.names)[0] for f in (0, round(raw["length"] * 60)))
            seam = max(R.quat_angle(a[n].quat(), b[n].quat()) for n in skeleton.names)
            if seam > .6:
                notes.append(f"loop jumps {seam:.1f} deg")
        print(f"{name:20}{raw['length']:6.2f} {worst[0]:6.2f}  " + "; ".join(notes))
    kept = {}
    if only and os.path.exists(STORE):
        with open(STORE) as f:
            kept = json.load(f)
    with open(STORE, "w") as f:
        json.dump({**kept, **clips}, f)
    if check or only:
        return
    texts = S.files("antler_king", {n: {k: v for k, v in r.items() if k not in ("miss", "turns", "scrape", "knelt")} for n, r in clips.items()})
    for name, text in texts.items():
        with open(os.path.join(animate.CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text.replace("art/mobs/animate.py", "art/mobs/king.py"))
    print(", ".join(f"{n} {len(t)}" for n, t in texts.items()), "characters")


if __name__ == "__main__":
    main(sys.argv[1:])
