"""Numbers flow_gate does not give for a spear: the whole shaft (butt too) against body, head and floor, the left hand,
the reach on the hit frame.

    /mnt/e/tools/fae-py/bin/python3 -B races6/night_spear_look.py [clip ..]
"""
import sys

import night_spear as S
import body6 as B
import gate6
import rigmath as R

for name in sys.argv[1:] or list(S.CLIPS):
    c = S.CLIPS[name]()
    frames = c.frames()
    deep, floor, hand, low = [], [], [], []
    for f, p in enumerate(frames):
        w = p["RW"]
        d = max(gate6.in_body(w.point((0, 0, S.BUTT - i * (S.BUTT + S.TIP) / 24)), p) for i in range(25)
                if abs(S.BUTT - i * (S.BUTT + S.TIP) / 24) > 0.6)
        if d > 0.08:
            deep.append((round(d, 2), f))
        y = min(w.point((0, 0, S.BUTT))[1], w.point((0, 0, -S.TIP))[1])
        if y < -3.05:
            floor.append((round(y, 2), f))
        if p["grip"] >= 0.99:
            gap = R.size(R.sub(p["LA"].point((0, B.FIST, 0)), w.point((0, 0, p["grip_at"]))))
            if gap > 0.4:
                hand.append((round(gap, 2), f))
        y = min(p[k].point((x, -B.SIZES[k][1] / 2, 0))[1] for k in B.PARTS for x in (-.5, .5))
        if y < -3.4:
            low.append((round(y, 2), f))
    print(name, f"through body {len(deep)} {sorted(deep, reverse=True)[:3]} {[f for _, f in deep][:14]}")
    print(name, f"  floor {len(floor)} {sorted(floor)[:3]} hand off {len(hand)} {sorted(hand, reverse=True)[:3]} body low {len(low)} {sorted(low)[:2]}")
    for m, h in sorted(c.marks.items()):
        if m.startswith("hit"):
            p = frames[h]
            tip, butt = p["RW"].point((0, 0, -S.TIP)), p["RW"].point((0, 0, S.BUTT))
            print(name, f"  {m} f{h}: tip {tuple(round(v, 1) for v in tip)} butt {tuple(round(v, 1) for v in butt)} "
                        f"grip {p['grip']:.2f} at {p['grip_at']:.2f} torso {tuple(round(v, 1) for v in p['Torso'].p)}")
