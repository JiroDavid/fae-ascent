"""Sheets and numbers of night_sword_shield.
    night_sword_shield_look.py check [clips] | sheet CLIP f0 f1 step [views] | curves"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import night_sword_shield as G
import flow_gate as F
import draw6 as D
import gate6
import clip6
import body6 as B
import rigmath as R

OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "night31", "anim", "sword_shield")
TIP = 4.3


def numbers(names):
    for n in names:
        c = G.CLIPS[n]()
        frames = c.frames()
        tip = min((p["RW"].point((0, 0, -TIP))[1], f) for f, p in enumerate(frames))
        low = min((clip6.low(p), f) for f, p in enumerate(frames))
        deep = max((gate6.in_body(p["RW"].point((0, 0, -(1.0 + (TIP - 1) * i / 7))), p), f)
                   for f, p in enumerate(frames) for i in range(8))
        miss = {k: max((m[k], f) for f, m in enumerate(c.misses)) for k in c.misses[0]}
        print(f"{n:6} tip {tip[0]:.2f} f{tip[1]}  low {low[0]:.2f} f{low[1]}  in body {deep[0]:.2f} f{deep[1]}  "
              + " ".join(f"{k} {v:.2f} f{f}" for k, (v, f) in miss.items() if v > 0.35))


def sheet(n, a, b, step, views=("game", "side"), px=220, cols=8):
    c = G.CLIPS[n]()
    frames = c.frames()
    hits = {f for m, f in c.marks.items() if m.startswith("hit")}
    cells = []
    for view in views:
        for f in range(a, b + 1, step):
            s = D.Shot(px, view, fov=52)
            s.floor(c.moved(f) if hasattr(c, "moved") else 0)
            s.body(frames[f], G.WEAPON)
            cells.append(s.done(f"{n} f{f} {view}", f in hits))
    path = os.path.join(OUT, f"{n}_{a}.jpg")
    D.sheet(cells, cols, path)
    print(path)


if __name__ == "__main__":
    what, args = sys.argv[1], sys.argv[2:]
    if what == "check":
        numbers(args or list(G.CLIPS))
    else:
        views = args[4].split(",") if len(args) > 4 else ("game", "side")
        sheet(args[0], int(args[1]), int(args[2]), int(args[3]), views)
