"""Pictures and numbers of night_greatsword. night_greatsword_look.py check | film [clips] | sheet CLIP f0 f1 step"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import night_greatsword as G
import flow_gate as F
import draw6 as D
import gate6
import clip6
import body6 as B
import rigmath as R

OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "night31", "anim", "greatsword")
ALL = {**G.COMBO, **G.OTHERS}


def numbers(names):
    for n in names:
        c = ALL[n]()
        frames = c.frames()
        tip = min((p["RW"].point((0, 0, -7.6))[1], f) for f, p in enumerate(frames))
        body = min((clip6.low(p), f) for f, p in enumerate(frames))
        deep = max((gate6.in_body(p["RW"].point((0, 0, -(1.2 + 6.4 * i / 9))), p), f) for f, p in enumerate(frames) for i in range(10))
        miss = {k: max((m[k], f) for f, m in enumerate(c.misses)) for k in c.misses[0]}
        grip = [(R.size(R.sub(p["LA"].point((0, B.FIST, 0)), p["RW"].point((0, 0, p["grip_at"])))), f)
                for f, p in enumerate(frames) if p["grip"] >= 0.99]
        bad = [f for g, f in grip if g > 0.5]
        print(f"{n:6} tip {tip[0]:.2f} f{tip[1]}  low {body[0]:.2f} f{body[1]}  in body {deep[0]:.2f} f{deep[1]}  grip worst "
              f"{max(grip)[0] if grip else 0:.2f} ({len(bad)}: {bad[:3]}..{bad[-3:]})  "
              + " ".join(f"{k} {v:.2f} f{f}" for k, (v, f) in miss.items() if v > 0.4))


def sheet(n, a, b, step, views=("game", "side"), px=200, cols=10):
    c = ALL[n]()
    frames = c.frames()
    hits = {f for m, f in c.marks.items() if m.startswith("hit")}
    cells = []
    for view in views:
        for f in range(a, b + 1, step):
            s = D.Shot(px, view, fov=52)
            s.floor(c.moved(f) if hasattr(c, "moved") else 0)
            s.body(frames[f], "greatsword")
            cells.append(s.done(f"{n} f{f} {view}", f in hits))
    path = os.path.join(OUT, f"{n}_{a}.jpg")
    D.sheet(cells, cols, path)
    print(path)


if __name__ == "__main__":
    what, args = sys.argv[1], sys.argv[2:]
    if what == "check":
        numbers(args or list(ALL))
    else:
        sheet(args[0], int(args[1]), int(args[2]), int(args[3]))
