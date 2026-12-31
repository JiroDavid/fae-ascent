"""Pictures of night_katana: film [step] | air1 | air2 | idle | walk | sheet CLIP f0 f1 step | check"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import night_katana as K
import flow_gate as F
import draw6 as D
import clip6

OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "night31", "anim", "katana")
ALL = {**K.COMBO, **K.OTHERS}


def sheet(name, a, b, step, views=("game", "side"), px=230, cols=8):
    c = ALL[name]()
    frames = c.frames()
    hits = {f for m, f in c.marks.items() if m.startswith("hit")}
    cells = []
    for view in views:
        for f in range(a, b + 1, step):
            s = D.Shot(px, view, fov=54)
            s.floor(c.moved(f) if hasattr(c, "moved") else 0)
            s.body(frames[f], "katana")
            cells.append(s.done(f"{name} f{f} {view}", f in hits))
    path = os.path.join(OUT, f"{name}_{a}.jpg")
    D.sheet(cells, cols, path)
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    what, args = sys.argv[1], sys.argv[2:]
    if what == "check":
        for n, make in ALL.items():
            c = make()
            fr = c.frames()
            tip = min((p["RW"].point((0, 0, -K.TIP))[1], f) for f, p in enumerate(fr))
            low = min((clip6.low(p), f) for f, p in enumerate(fr))
            miss = {k: max((m[k], f) for f, m in enumerate(c.misses)) for k in c.misses[0]}
            print(f"{n:6} len {c.length} tip {tip[0]:.2f} f{tip[1]} low {low[0]:.2f} f{low[1]} "
                  + " ".join(f"{k} {v:.2f} f{f}" for k, (v, f) in miss.items() if v > 0.4),
                  {k: v for k, v in c.marks.items() if k.startswith("hit")})
    elif what == "film":
        clips = [(n, f()) for n, f in K.COMBO.items()]
        F.film(clips, None, ["--out", OUT, "--cancels", ",".join(map(str, K.CANCELS)), "--step", args[0] if args else "2",
                             "--px", "230"])
    elif what == "sheet":
        sheet(args[0], int(args[1]), int(args[2]), int(args[3]))
    else:
        c = ALL[what]()
        sheet(what, 0, c.length, 2 if what.startswith("air") else max(1, c.length // 15))
