"""Night fan numbers the gate does not give: how deep the fan goes under the floor, how often it sits in the body or head.

    /mnt/e/tools/fae-py/bin/python3 -B races6/night_fan_look.py [clip]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import night_fan as F
import gate6
import body6 as B
import rigmath as R
from clip6 import corners

want = sys.argv[1:]
for name, make in {**F.CLIPS, "idle": F.idle, "walk": F.walk}.items():
    if want and name not in want:
        continue
    c = make()
    lows, inside, feet = [], [], []
    for f, p in enumerate(c.frames()):
        shapes = F.SHUT if p.get("open") is False else F.OPEN
        pts = [(q, at) for s, at, _ in shapes for q in corners(p["RW"] * R.move(*at), s)]
        lows.append((min(q[1] for q, _ in pts), f))
        deep = max(gate6.in_body(q, p) for q, at in pts if at[2] < -0.5)
        if deep > 0.3:
            inside.append((round(deep, 2), f))
        feet.append((min(q[1] for k in ("RL", "LL") for q in corners(p[k], B.SIZES[k])), f))
    print(f"{name:6} fan lowest {min(lows)[0]:.2f} f{min(lows)[1]}  in body {len(inside)} f"
          f"{(' ' + str(sorted(inside, reverse=True)[:3])) if inside else ''}  feet lowest {min(feet)[0]:.2f} f{min(feet)[1]}")
