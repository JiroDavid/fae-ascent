"""python3 art/mobs/slide.py oni LeftFoot RightFoot   how far a part that stands on the ground slides while the game moves the body, in studs"""
import json
import os
import sys

import animate
import skeleton as S

kind, feet = sys.argv[1], sys.argv[2:]
card, skeleton, clips = animate.load(kind, ("walk", "run"))
points = json.load(open(os.path.join(animate.HERE, "work", kind + ".points.json")))
for name, raw in clips.items():
    last, k = round(raw["length"] * 60), card["scale"]
    for foot in feet:
        worst, slid, old = 0, 0, None
        for f in range(2 * last):
            turns, scale = S.replay(raw, f % last, skeleton.names)
            part = skeleton.pose(turns)[foot]
            now = []
            for q in points[foot] + [(0, 0, 0)] * (foot == "Body"):
                p = part.point(q)
                now.append((p[1] * scale[1] * k, p[2] * scale[2] * k - raw["marks"]["stride"] * f / last))
            # the point that holds is the one that moves least of those on the ground in both frames
            held = [b[1] - a[1] for a, b in zip(old or now, now) if a[0] < 0.08 and b[0] < 0.08]
            slid = slid + min(held, key=abs) if held else 0
            worst, old = max(worst, abs(slid)), now
        print(f"{kind} {name} {foot}: slides {worst:.2f} studs")
