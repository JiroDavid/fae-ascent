"""python3 art/mobs/gait.py [kind ...]    walk and run of every enemy at the speed the game moves it: how long a cycle takes there against
how long it was drawn for, how far feet slide, how deep they go, how long nothing stands, how much the body goes up and down (studs)."""
import json
import os
import re
import sys

import animate
import skeleton as S

FEET = {"slime": ("Body",), "boar": None, "wolf": None, "spitter": ("Shin1", "Shin2", "Shin3", "Shin4"), "oni": 2, "wendigo": 2, "bramble_witch": 2, "thorn_golem": 2}
with open(os.path.join(animate.HERE, "..", "..", "src", "shared", "Data", "Mobs.luau")) as f:
    MOBS = f.read()


def speeds(kind):
    text = MOBS[re.search(rf"^\t{kind} = \{{", MOBS, re.M).start():]
    return {n: float(re.search(rf"^\t\t{n} = ([\d.]+)", text, re.M).group(1)) for n in ("walk", "run")}


def measure(kind):
    card, skeleton, clips = animate.load(kind, ("walk", "run"))
    with open(os.path.join(animate.HERE, "work", kind + ".points.json")) as f:
        points = json.load(f)
    feet = FEET[kind]
    if feet == 2:
        feet = ("LeftFoot", "RightFoot")
    feet = feet or tuple(p for p in points if p.endswith("Foot"))
    k, speed = card["scale"], speeds(kind)
    for name, raw in clips.items():
        last, stride = round(raw["length"] * 60), raw["marks"]["stride"]
        slid, worst, held, deep, body, air, old = dict.fromkeys(feet, 0), dict.fromkeys(feet, 0), dict.fromkeys(feet, 0), 0, [], 0, {}
        for f in range(2 * last):
            turns, scale = S.replay(raw, f % last, skeleton.names)
            pose, down = skeleton.pose(turns), False
            for foot in feet:
                now = [(p[1] * scale[1] * k, p[2] * scale[2] * k - stride * f / last) for p in map(pose[foot].point, points[foot])]
                deep = min(deep, min(p[0] for p in now))
                both = [b[1] - a[1] for a, b in zip(old.get(foot, now), now) if a[0] < .08 and b[0] < .08]
                slid[foot] = slid[foot] + min(both, key=abs) if both else 0
                worst[foot] = max(worst[foot], abs(slid[foot]))
                held[foot] += bool(both)
                down |= bool(both)
                old[foot] = now
            air += not down
            body.append(turns["Root"].p[1] * k)
        cycle = stride / speed[name]
        print(f"{kind:14}{name:5} speed {speed[name]:4.1f}  cycle {cycle:.2f} s, drawn for {raw['length']:.2f} ({raw['length'] / cycle:.2f} x)  slides {max(worst.values()):.2f}  deep {deep:.2f}"
              f"  on the ground {min(held.values()) / last / 2:.2f}-{max(held.values()) / last / 2:.2f}  air {air / last / 2:.2f}  bob {max(body) - min(body):.2f}")


if __name__ == "__main__":
    for kind in sys.argv[1:] or FEET:
        measure(kind)
