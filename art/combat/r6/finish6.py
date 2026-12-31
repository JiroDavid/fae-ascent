"""Finishers of the six block body: numbers, pictures, export. How one is written: pair6.py and docs/combat/FINISHERS.md.

    python3 finish6.py --check cindren[:small[:wolf]]        reach, floor, blade in the chest, bodies in each other
    python3 finish6.py --sheet cindren:small[:bandit]        both bodies, --frames 0,10,20 or a:b:step --views side,game --px 260 --cols 6 --out FILE
    python3 finish6.py --export cindren                      Data/Clips6<Race>Finish.luau

Boss finishers by weapon kit (finish_kits/<kit>.py, docs/combat/FINISH_GUIDE.md):

    python3 finish6.py --kit greatsword                      export: Data/Clips6Finish<Kit><Version> and Data/FinisherKits/<kit>
    python3 finish6.py --kit greatsword --check              left hand, floor, blade in himself, what the boss is moved by
    python3 finish6.py --kit greatsword --film DIR           the game's own placing of a boss of every size, from the
                                                             finisher camera and from the side (--only break:big --step 3)

The old finishers of a race, for ordinary enemies: export the scene itself with ../pairs.py --export <race> whenever the enemy or the beats were changed (it writes the enemy,
the beats and the attacker for ordinary bodies)."""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "races6")]
import clip6
import moves6
import pair6

CASTS = {"small": ("slime", "wolf", "boar", "spitter", "bandit"), "big": ("oni", "wendigo"), "boss": ("bramble_witch",), "giant": ("thorn_golem",)}
# there are nine of them for a race and a script has only 200000 characters
LOOSE = 2.5
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "shared", "Data"))


def named(race, size, kind):
    """The clip of the enemy a scene was drawn with has no kind behind it, everybody without one of his own gets that one."""
    return moves6.named(race, f"finish_{size}") + ("" if kind == CASTS[size][0] else f"_{kind}")


def make(race, size, kind=None):
    """The attacker of races6/<race>_finish.py in front of one enemy."""
    module = importlib.import_module(f"{race}_finish")
    kind = kind or CASTS[size][0]
    if kind == "bandit":
        import bandit6
        pair = pair6.Person(pair6.host(race, size), kind, bandit6.KNEE, module.person)
    else:
        pair = pair6.host(race, size, "" if kind in ("slime", "oni") else kind if size in ("small", "big") else "")
    d = pair6.Duel(named(race, size, kind), pair, module.HOME)
    d.kind = kind
    getattr(module, size)(d)
    for name, f in pair.beats.items():
        d.mark(name, f)
    return d


def scenes(name):
    race, size, kind = (name + "::").split(":")[:3]
    module = importlib.import_module(f"{race}_finish")
    for s, kinds in CASTS.items():
        if size in ("", s) and hasattr(module, s):
            for k in kinds:
                if kind in ("", k) and (k != "bandit" or hasattr(module, "person")):
                    yield make(race, s, k)


def cells(d, frames, views, px, fov, high):
    import draw6 as D
    far = d.pair.far
    out = []
    for view in views:
        for f in frames:
            s = D.Shot(px, view, look=(0, high, -far * .62), fov=fov)
            s.floor()
            for _, at, size, colour in pair6.boxes(d.pair, f):
                s.box(at, size, tuple(min(255, 40 + c * .8) for c in colour))
            s.body(d.placed(f), d.weapon)
            bad = " ".join(f"{k}{m:.1f}" for k, m in d.misses[f].items() if m > .2)
            out.append(s.done(f"{d.pair.made} f{f} {bad}", f in (d.pair.beats["contact"], d.pair.beats["cut"])))
    return out


# ---------------------------------------------------------------- boss finishers by weapon kit
SIZES = ("person", "big", "giant")
# the bosses a film is made with
SHOWN = {"person": "vaelith", "big": "aurel", "giant": "thorn_golem"}


def title(kit):
    return "".join(w.capitalize() for w in kit.split("_"))


def cuts(kit, only=""):
    sys.path.insert(0, os.path.join(HERE, "finish_kits"))
    module = importlib.import_module(kit)
    for version, make_ in module.VERSIONS.items():
        for size in SIZES:
            if only in ("", version, f"{version}:{size}"):
                yield make_(size)


def num(v):
    return f"{round(v, 3):g}"


def row(values):
    return "{ " + ", ".join(f"{k} = {v}" for k, v in values) + " }"


def entry(c):
    """One entry of Data/FinisherKits, times in seconds."""
    t = lambda f: num(round(f / 60, 4))
    b = c.beats
    base, lock = c.lock()
    beats = [(n, t(b[n])) for n in pair6.BEATS] + [("keep", t(b["hold"] - b["contact"]))]
    blows = f"{{ {{ at = {t(b['contact'])}, part = {c.parts[0]} }}, {{ at = {t(b['cut'])}, part = {c.parts[1]} }} }}"
    out = ["\t\t{",
           f"\t\t\tclip = \"{c.name}\",",
           f"\t\t\tbeats = {row(beats + [('blows', blows)])},",
           f"\t\t\twound = {{ {', '.join(map(num, base))} }},"]

    def block(name, rows):
        out.append(f"\t\t\t{name} = {{")
        out.extend(f"\t\t\t\t{r}," for r in rows)
        out.append("\t\t\t},")
    block("lock", [row([("t", t(f)), ("x", num(o[0])), ("y", num(o[1])), ("z", num(o[2]))]) for f, o in lock])
    block("held", [row([("t", t(f))] + [(k, num(v)) for k, v in d.items()]) for f, d in c.boss_held])
    block("freed", [row([("t", t(f))] + [(k, num(v)) for k, v in d.items()]) for f, d in c.boss_free])
    block("camera", [row([("t", t(f)), ("from", "{ " + ", ".join(map(num, a)) + " }"),
                          ("look", "{ " + ", ".join(map(num, l)) + " }"), ("cut", str(cut).lower())])
                     for f, a, l, cut in c.camera])
    block("events", [row([("t", t(f)), ("what", f'"{w}"')]) for f, w in c.events])
    out.append("\t\t}")
    return "\n".join(out)


def export_kit(kit):
    made = list(cuts(kit))
    by = {}
    for c in made:
        by.setdefault(c.version, []).append(c)
    head = f"-- generated by art/combat/r6/finish6.py --kit {kit} from finish_kits/{kit}.py, never edited by hand:"
    for version, list_ in by.items():
        text = ["--!strict", head, "-- the attacker of the boss finishers on the six block body", "return {"]
        text += [clip6.lua(c.name, clip6.pack(c, 1.5)) for c in list_] + ["} :: { [string]: any }", ""]
        write(os.path.join(OUT, f"Clips6Finish{title(kit)}{version.capitalize()}.luau"), text)
    text = ["--!strict", head, "-- where the wound goes, how the boss answers and where the lens is (Rules/FinisherShot)", "return {"]
    for version, list_ in by.items():
        text.append(f'\t["{version}"] = {{')
        text += [f"\t{c.size} =\n{entry(c)}," for c in list_]
        text.append("\t},")
    text += ["} :: { [string]: { [string]: any } }", ""]
    os.makedirs(os.path.join(OUT, "FinisherKits"), exist_ok=True)
    write(os.path.join(OUT, "FinisherKits", f"{kit}.luau"), text)


def write(path, text):
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(text))
    size = os.path.getsize(path)
    assert size < 200000, (path, size)
    print(os.path.basename(path), size, "characters")


def check_kit(kit, only):
    import gate6
    import body6 as B
    import rigmath as R
    for c in cuts(kit, only):
        frames, b = c.frames(), c.beats
        n = b["length"]
        low = min((clip6.low(p), f) for f, p in enumerate(frames))
        grip = [(R.size(R.sub(p["LA"].point((0, B.FIST, 0)), p["RW"].point((0, 0, p["grip_at"])))), f)
                for f, p in enumerate(frames) if p["grip"] >= 0.99]
        own = max((gate6.in_body(p["RW"].point((0, 0, -(1.0 + (c.tip - 1.0) * i / 11))), p), f)
                  for f, p in enumerate(frames) for i in range(12))
        miss = {k: max((m[k], f) for f, m in enumerate(c.misses)) for k in c.misses[0]}
        tips = [p["RW"].point((0, 0, -c.tip)) for p in frames]
        speed = [0] + [R.size(R.sub(y, x)) for x, y in zip(tips, tips[1:])]
        base, lock = c.lock()
        floor = min((p, f) for f, p in ((f, q[1]) for f, q in enumerate(tips)))
        inside = [c.tip - R.size(R.sub(tips[f], c.point(f))) for f in (b["contact"],)]
        print(f"{c.name}: {n} frames, low {low[0]:.2f} f{low[1]}, blade in himself {own[0]:.2f} f{own[1]}, "
              f"tip lowest {floor[0]:.2f} f{floor[1]}")
        worst = max(grip) if grip else (0, 0)
        print("   left fist off the handle", f"{worst[0]:.2f} f{worst[1]}",
              " ".join(f"{k} {v:.2f} f{f}" for k, (v, f) in miss.items() if v > 0.35))
        print("   wound", tuple(round(v, 2) for v in base), "lock moves",
              " ".join(f"{f}:({o[0]:.1f},{o[1]:.1f},{o[2]:.1f})" for f, o in lock[::5]))
        print("   tip studs a frame: drive", f"{max(speed[b['contact'] - 7:b['contact'] + 1]):.1f}",
              "rip", f"{max(speed[b['hold']:b['cut'] + 4]):.1f}")
        feet = [f for f in range(b["meet"], n) for s in ("RL", "LL")
                if frames[f][s].point((0, -1, 0))[1] < -2.9 and frames[f - 1][s].point((0, -1, 0))[1] < -2.9
                and R.size(R.sub(frames[f][s].point((0, -1, 0)), frames[f - 1][s].point((0, -1, 0)))) > 0.25]
        if feet:
            print("   a boot slides at", sorted(set(feet))[:20])


def film_kit(kit, out, only, step, px):
    """Pictures of both bodies as the game places them: finisher_kits/dump.luau runs the Luau of the game."""
    import json
    import subprocess
    import numpy as np
    import draw6 as D
    import rigmath as R
    from PIL import Image
    os.makedirs(out, exist_ok=True)
    root = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
    for c in cuts(kit, only):
        frames, n = c.frames(), c.beats["length"]
        got = subprocess.run([os.path.expanduser("~/.rokit/bin/lune"), "run", "art/combat/r6/finish_kits/dump",
                              kit, c.version, c.size, SHOWN[c.size]], cwd=root, capture_output=True, text=True)
        assert got.returncode == 0, got.stderr + got.stdout
        data = json.loads(got.stdout[got.stdout.index("{"):])
        print(c.name, "on", SHOWN[c.size], data["report"])
        mx, mz = data["mark"]
        to_root = lambda p: (mx - p[0], p[1] - 3, mz - p[2])
        cells = {"cam": [], "side": []}
        hits = {c.beats["contact"], c.beats["cut"]}
        wide_w = px * 16 // 9
        video = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                                  f"{wide_w + px}x{px}", "-r", "60", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                                  os.path.join(out, f"{c.version}_{c.size}.mp4")], stdin=subprocess.PIPE)
        for f in range(n + 1):
            moved = data["frames"][f]
            boss = []
            for box in moved["boxes"]:
                p, q = box[0:3], box[3:7]
                cf = R.from_quat(q, (0, 0, 0))
                turn = R.ry(R.pi)
                boss.append(((turn * cf).at(to_root(p)), box[7:10]))
            pair = []
            for view in ("cam", "side"):
                # the game's lens is 70 degrees high on a 16:9 screen: drawn square and wider, then cut to that shape
                wide = view == "cam"
                s = D.Shot(px * 16 // 9 if wide else px, "side", fov=102.4 if wide else 40)
                if view == "cam":
                    eye, look = to_root(moved["eye"]), to_root(moved["look"])
                else:
                    look, eye = (0, 0, -5), (-26, 1, -5)
                s.eye = np.array(eye, dtype=float)
                back = np.array(eye, dtype=float) - np.array(look, dtype=float)
                back /= np.linalg.norm(back)
                right = np.cross([0, 1, 0], back)
                right /= np.linalg.norm(right)
                s.axes = np.array([right, np.cross(back, right), back])
                s.floor()
                for cf, size in boss:
                    s.box(cf, size, (108, 138, 92))
                s.body(frames[f], c.weapon)
                label = f"{c.version} {c.size} f{f} {view}"
                if wide:
                    side = s.n // 2
                    top = (side - side * 9 // 16) // 2
                    shot = s.done("", f in hits).crop((0, top, side, side - top))
                    D.ImageDraw.Draw(shot).text((5, 3), label, fill=(20, 20, 24))
                    pair.append(shot)
                else:
                    pair.append(s.done(label, f in hits))
                if f % step == 0:
                    cells[view].append(pair[-1])
            both = Image.new("RGB", (wide_w + px, px))
            both.paste(pair[0].resize((wide_w, px)), (0, 0))
            both.paste(pair[1], (wide_w, 0))
            video.stdin.write(both.tobytes())
        video.stdin.close()
        assert video.wait() == 0
        for view, list_ in cells.items():
            for page in range((len(list_) + 23) // 24):
                D.sheet(list_[page * 24:page * 24 + 24], 4 if view == "cam" else 6, os.path.join(out, f"{c.version}_{c.size}_{view}_{page + 1}.jpg"))


def main(args):
    value = moves6.value
    if "--kit" in args:
        kit, only = value(args, "--kit", ""), value(args, "--only", "")
        if "--check" in args:
            check_kit(kit, only)
        elif "--film" in args:
            film_kit(kit, os.path.abspath(value(args, "--film", "")), only, int(value(args, "--step", 4)),
                     int(value(args, "--px", 300)))
        else:
            export_kit(kit)
        return
    if "--check" in args:
        for d in scenes(value(args, "--check", "")):
            print("\n".join(pair6.report(d)) + "\n")
    if "--sheet" in args:
        import draw6 as D
        name = value(args, "--sheet", "")
        d = next(scenes(name))
        b, want = d.pair.beats, value(args, "--frames", "")
        if ":" in want:
            a, z, step = (int(x) for x in want.split(":"))
            frames = list(range(a, min(z, b["length"]) + 1, step))
        else:
            frames = [int(f) for f in want.split(",") if f] or sorted({0, b["meet"], b["contact"] - 3, b["contact"] - 1, b["contact"], b["contact"] + 5, b["hold"], b["cut"], b["cut"] + 4,
                                                                       b["free"], (b["free"] + b["length"]) // 2, b["length"]})
        big = {"small": (46, -.8), "big": (58, .8), "boss": (64, 1.4), "giant": (84, 3)}[d.pair.size]
        made = cells(d, frames, value(args, "--views", "side").split(","), int(value(args, "--px", 260)), float(value(args, "--fov", big[0])), big[1])
        out = value(args, "--out", os.path.join(HERE, "..", "..", "out", "finish6_" + name.replace(":", "_") + ".jpg"))
        D.sheet(made, int(value(args, "--cols", min(6, len(frames)))), out)
        print(os.path.normpath(out))
    if "--export" in args:
        race = value(args, "--export", "")
        module = importlib.import_module(f"{race}_finish")
        text = ["--!strict", f"-- generated by art/combat/r6/finish6.py --export {race} from races6/{race}_finish.py, never edited by hand:",
                "-- the attacker of the paired finishers on the six block body (client/Body6.luau, client/Finishers.luau)",
                "-- a track is flat { frame, x, y, z (studs x 1000), qx, qy, qz, qw (x 10000), ... }, 60 frames a second", "return {"]
        text += [clip6.lua(d.name, clip6.pack(d, LOOSE)) for d in scenes(race)] + ["} :: { [string]: any }", ""]
        path = os.path.join(OUT, f"Clips6{race.capitalize()}Finish.luau")
        with open(path, "w", newline="\n") as f:
            f.write("\n".join(text))
        size = os.path.getsize(path)
        assert size < 200000, size
        print(os.path.basename(path), size, "characters")


if __name__ == "__main__":
    main(sys.argv[1:])
