"""The checklist of docs/combat/NIGHT_ANIM.md measured, and the film of a whole combo.

    python3 flow_gate.py check --race noxling                      (or --module my_clips.py, a file with CLIPS = {name: f})
    python3 flow_gate.py film  --race noxling --out DIR            strip pictures and combo.mp4, game and side view, 60 fps
    options: --part combo|skills|air   --clips m1_1,m1_2 (their order is the combo)   --feel light|medium|heavy
             --cancels 17,19,30        --blend 0.05 (default: Clip.ENTRY of Rules/Clip.luau)   --step 2  --px 230
Without --race or --module it takes cindren's m1_1..m1_5 of moves6.py. Numbers only say where to look: look at the film.
"""
import importlib.util
import os
import re
import subprocess
import sys
from math import acos, atan2, degrees

import moves6 as M
import gate6
import body6 as B
import rigmath as R
from flow6 import TWO_HANDED, ease

ROOT = os.path.join(M.HERE, "..", "..", "..")
HEAVY = ("greatsword", "hammer", "scythe")


def load(args):
    """[(name, clip)] in combo order, and the race."""
    race, module = M.value(args, "--race", None), M.value(args, "--module", None)
    part = M.value(args, "--part", "combo")
    if module:
        sys.path.insert(0, os.path.dirname(os.path.abspath(module)))
        spec = importlib.util.spec_from_file_location("flow_clips", module)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        names = mod.CLIPS
    elif race and race != "cindren":
        names = M.of_race(race, part)
    else:
        names = {f"m1_{i}": getattr(M, f"m1_{i}") for i in range(1, 6)}
    want = M.value(args, "--clips", None)
    if want:
        names = {n: names[n] if n in names else names[f"{race}_{n}"] for n in want.split(",")}
    elif part == "combo" and not module:
        names = {n: f for n, f in names.items() if re.search(r"m1_\d$", n)}
        names = dict(sorted(names.items()))
    return [(n, f()) for n, f in names.items()], race


def cancels(clips, race, args):
    """The frame the next hit of a combo can take over: --cancels, the kit, a mark, or the end."""
    given = M.value(args, "--cancels", None)
    if given:
        got = [int(x) for x in given.split(",")]
        return got + [c.length for _, c in clips[len(got):]]
    path = os.path.join(ROOT, "src", "shared", "Data", "Kits", f"{race or 'cindren'}.luau")
    text = open(path).read() if os.path.exists(path) else ""
    out = []
    for name, c in clips:
        short = re.sub(r"^" + str(race) + "_", "", name)
        block = re.search(r"\n\t\t\w+_" + short + r" = \{\n(.*?)\n\t\t\},", text, re.S) if "--module" not in args else None
        at = block and re.search(r"^\t\t\tcancel = ([\d.]+),", block.group(1), re.M)
        out.append(min(c.length, round(float(at.group(1)) * 60)) if at else c.marks.get("cancel", c.marks.get("recover", c.length)))
    return out


def feel_of(c, args):
    return M.value(args, "--feel", None) or getattr(c, "feel", None) or ("heavy" if c.weapon in HEAVY else "light")


def angle(a, b):
    return degrees(acos(max(-1, min(1, R.dot(a, b)))))


def unwrapped(values):
    out = [values[0]]
    for x in values[1:]:
        out.append(x + 360 * round((out[-1] - x) / 360))
    return out


def moved(c, f):
    return c.moved(f) if hasattr(c, "moved") else 0


def tips(c):
    reach = 3.7 if c.weapon == "hammer" else M.TIPS.get(c.weapon, 2.2)
    hands = ("LW",) if c.weapon == "lute" else ("RW", "LW") if c.weapon in ("daggers", "claws", "dual_blades") else ("RW",)
    return hands, reach


def half(series, h):
    """The frame at which half of the turn through the blow at h is done, and how large that turn is."""
    n = len(series)
    step = lambda f: series[f] - series[f - 1]
    top = max(range(max(1, h - 10), min(n, h + 3)), key=lambda f: abs(step(f)))
    sign = 1 if step(top) > 0 else -1
    a = top
    while a - 1 > max(0, h - 20) and step(a - 1) * sign > 0.6:
        a -= 1
    b = top
    while b + 1 < min(n, h + 9) and step(b + 1) * sign > 0.6:
        b += 1
    lo, hi = series[a - 1], series[b]
    if abs(hi - lo) < 40:
        return None, abs(hi - lo)
    mid = (lo + hi) / 2
    for f in range(a, b + 1):
        if (series[f] - mid) * sign >= 0:
            return f - 1 + (mid - series[f - 1]) / (series[f] - series[f - 1]), abs(hi - lo)
    return None, abs(hi - lo)


def azimuth(v):
    return degrees(atan2(-v[0], -v[2]))


def contact(c, parts, hand, reach, h):
    """What the eye gets on the hit frame: arm and blade in one line, where the tip is, how much blade shows from behind."""
    p = parts[h]
    blade, arm = R.unit(R.mul(p[hand].z, -1)), R.unit(R.mul(p["RA" if hand == "RW" else "LA"].y, -1))
    tip = p[hand].point((0, 0, -reach))
    text = (f"H {h}: arm to blade {angle(blade, arm):.0f} deg, blade azimuth {azimuth(blade):.0f} (+ his left), "
            f"tip y {tip[1]:.2f}")
    try:
        import draw6 as D
        shapes = D.WEAPONS.get(c.weapon)
        if shapes:
            # the weapon painted in a colour nothing else has, then counted: what the body hides is not there
            D.WEAPONS["_seen"] = [(s, at, (255, 0, 255)) for s, at, _ in shapes]
            shot = D.Shot(150, "game", fov=52)
            shot.floor(moved(c, h))
            shot.body(p, "_seen")
            seen = (shot.im[..., 0] > 90) & (shot.im[..., 2] > 90) & (shot.im[..., 1] < 20)
            text += f", weapon seen from behind {int(seen.sum()) // 40}"
    except ImportError:
        pass
    return text


def measure(c, feel, until):
    """[(line, passed or None, numbers)]. until: the cancel frame, a hold past the recover mark is not judged."""
    frames = c.frames()
    n = len(frames)
    hits = sorted(f for m, f in c.marks.items() if m.startswith("hit"))
    hands, reach = tips(c)
    main = hands[0]
    out = []
    heavy = feel == "heavy"
    for h in hits:
        out.append(("contact", None, contact(c, frames, main, reach, h)))

    yaw = unwrapped([azimuth(R.mul(p["Torso"].z, -1)) for p in frames])
    fist = unwrapped([azimuth(R.sub(p[main].p, p["Torso"].p)) for p in frames])
    tip = unwrapped([azimuth(R.sub(p[main].point((0, 0, -reach)), p["Torso"].p)) for p in frames])
    need = {"light": 1.2, "medium": 2.0, "heavy": 2.8}[feel]
    for h in hits:
        (a, sa), (b, sb), (t, st) = half(yaw, h), half(fist, h), half(tip, h)
        show = lambda x: "-" if x is None else f"{x:.1f}"
        text = f"H {h}: half turn hips {show(a)} fist {show(b)} tip {show(t)}; turns {sa:.0f}/{sb:.0f}/{st:.0f} deg"
        ok = None if a is None or t is None else (t - a >= need and (b is None or a - 0.5 <= b <= t + 0.5) and t <= h + 0.5)
        out.append(("order and lead", ok, text + (f"; lead {t - a:.1f} f (need {need})" if ok is not None else " (no turn to judge)")))

    worst, outside = (0, 0), (0, 0)
    for f in range(1, n):
        for hand in hands:
            s = angle(frames[f - 1][hand].z, frames[f][hand].z)
            worst = max(worst, (s, f))
            if not any(h - 2 <= f <= h + 3 for h in hits):
                outside = max(outside, (s, f))
    out.append(("blade step", outside[0] <= 70, f"largest {worst[0]:.0f} deg f{worst[1]}, outside the trail {outside[0]:.0f} f{outside[1]} (70)"))

    end = min(n - 1, c.marks.get("recover", until))
    still = []
    for f in range(0, end - 5):
        a, b = frames[f], frames[f + 6]
        turn = max(R.quat_angle(a[k].quat(), b[k].quat()) for k in ("Torso", "RA", "LA", main))
        far = max(R.size(R.sub(a[k].p, b[k].p)) for k in ("Torso", "RL", "LL", main))
        if turn < 3 and far < 0.25:
            still.append(f)
    run, best, start = 0, 0, 0
    for i, f in enumerate(still):
        run = run + 1 if i and still[i - 1] == f - 1 else 1
        if run + 5 > best:
            best, start = run + 5, f - run + 1
    limit = 10 if heavy else 6
    out.append(("frozen", best <= limit, f"longest {best} f from f{start} ({limit})"))

    if getattr(c, "standing", False):
        out.append(("step and travel", None, "the clip says it is meant to stand (c.standing)"))
    elif hits:
        h = hits[0]
        a, b = max(0, h - 6), min(n - 1, h + 2)
        root = moved(c, b) - moved(c, a)
        body = frames[a]["Torso"].p[2] - frames[b]["Torso"].p[2]
        step = 0
        for foot in ("RL", "LL"):
            at = lambda f: frames[f][foot].point((0, -1, 0))
            p, q = at(0), at(b)
            step = max(step, ((p[0] - q[0]) ** 2 + (p[2] - moved(c, 0) - q[2] + moved(c, b)) ** 2) ** 0.5)
        want = 2.0 if heavy else 1.5
        out.append(("step and travel", root + body >= want * 0.9 and step >= 0.5,
                    f"forward H-6..H+2 {root + body:.2f} studs (root {root:.2f} + body {body:.2f}, need {want}), foot moved {step:.2f}"))

    slid, worst = 0, (0, 0)
    before = c.sample(0)
    for f in range(1, n):
        now = c.sample(f)
        for foot in ("right_foot", "left_foot"):
            p, q = before[foot], now[foot]
            if p[2] < 0.04 and q[2] < 0.04 and before["ride"] < 0.05 and now["ride"] < 0.05:
                d = ((p[0] - q[0]) ** 2 + (p[1] - moved(c, f - 1) - q[1] + moved(c, f)) ** 2) ** 0.5
                if d > 0.03:
                    slid += d
                    worst = max(worst, (d, f))
        before = now
    out.append(("feet sliding", slid <= 0.5, f"{slid:.2f} studs on the floor, worst {worst[0]:.2f} f{worst[1]} (0.5)"))

    snaps = []
    for f in range(1, n):
        for k in ("RA", "LA"):
            a, b = frames[f - 1]["Torso"].inv() * frames[f - 1][k], frames[f]["Torso"].inv() * frames[f][k]
            extra = R.quat_angle(a.quat(), b.quat()) - angle(a.y, b.y)
            if extra > 30:
                snaps.append((f, k, round(extra)))
    out.append(("arm quarter snaps", not snaps, f"{len(snaps)} frames {snaps[:3]}"))

    through = []
    for f, p in enumerate(frames):
        for hand in hands:
            deep = max(gate6.in_body(p[hand].point((0, 0, -(0.9 + (reach - 0.9) * i / 7))), p) for i in range(8))
            if deep > 0.08:
                through.append((deep, f))
    out.append(("weapon through body", not through,
                f"{len(through)} frames" + (f", deepest {max(through)[0]:.2f} f{max(through)[1]}" if through else "")))

    grips = []
    for f, p in enumerate(frames):
        if p["grip"] >= 0.99:
            grips.append((R.size(R.sub(p["LA"].point((0, B.FIST, 0)), p["RW"].point((0, 0, p["grip_at"])))), f))
    if grips:
        far = max(grips)
        out.append(("both fists", far[0] <= 0.5, f"{len(grips)} frames gripped, left fist off the handle at most {far[0]:.2f} f{far[1]} (0.5)"))
    elif c.weapon in TWO_HANDED:
        out.append(("both fists", None, "two handed weapon, never gripped with both"))
    return out


def seam(a, b, at):
    """Hit b taking over from hit a at frame at."""
    fa, fb = a.frames(), b.frames()
    hands, reach = tips(a)
    tip = lambda p: p[hands[0]].point((0, 0, -reach))
    last, first = fa[at], fb[0]
    jump = R.size(R.sub(tip(last), tip(first)))
    turn = R.quat_angle(last["Torso"].quat(), first["Torso"].quat())
    k = min(3, b.length)
    going = R.size(R.sub(tip(fb[k]), tip(first))) / k
    body = R.quat_angle(first["Torso"].quat(), fb[k]["Torso"].quat()) / k
    text = f"at f{at}: tip jumps {jump:.2f} studs (0.4), torso {turn:.0f} deg (12); first 3 f tip {going:.2f} studs/f, torso {body:.1f} deg/f (0.15 or 2)"
    out = [("seam", jump <= 0.4 and turn <= 12 and (going >= 0.15 or body >= 2), text)]
    ha, hb = a.marks.get("hit1"), b.marks.get("hit1")
    if ha is not None and hb is not None:
        d = max(R.size(R.sub(fa[ha][k].point((0, -1, 0)), fb[hb][k].point((0, -1, 0)))) for k in ("RL", "LL"))
        out.append(("feet differ", d >= 0.5, f"the feet at the two contacts differ by {d:.2f} studs (0.5)"))
    return out


def check(clips, race, args):
    at = cancels(clips, race, args)
    failed = 0

    def show(name, rows):
        nonlocal failed
        for line, ok, text in rows:
            failed += ok is False
            print(f"{'pass' if ok else 'FAIL' if ok is False else '  - '}  {name:18} {line:20} {text}")
    for (name, c), until in zip(clips, at):
        show(name, measure(c, feel_of(c, args), until))
    for i in range(len(clips) - 1):
        # abilities and air moves listed side by side are not a combo: a seam is judged only where one is meant
        follows = getattr(clips[i + 1][1], "seam", None) or all(re.search(r"m1_\d$", clips[j][0]) for j in (i, i + 1))
        if not follows:
            continue
        show(f"{clips[i][0]}>{clips[i + 1][0]}"[-18:], seam(clips[i][1], clips[i + 1][1], at[i]))
    print(f"flow gate: {len(clips)} clips, {failed} lines failed")
    return 1 if failed else 0


# ---------------------------------------------------------------- the film

def chain_blend(args):
    given = M.value(args, "--blend", None)
    if given:
        return float(given)
    # from one blow into the next: Clip.ENTRY of the game, read so the film follows it
    path = os.path.join(ROOT, "src", "shared", "Rules", "Clip.luau")
    found = re.search(r"Clip\.ENTRY, Clip\.ENTRY_WALK = ([\d.]+)", open(path).read())
    return float(found.group(1)) if found else 0.05


def mix(a, b, x):
    return R.from_quat(R.slerp(a.quat(), b.quat(), x), R.add(R.mul(a.p, 1 - x), R.mul(b.p, x)))


def blended(a, b, x):
    """From pose a to pose b like Body6: the torso in the root, the limbs on the torso, a weapon in its fist."""
    out = dict(b)
    out["Torso"] = mix(a["Torso"], b["Torso"], x)
    for k in ("Head", "RA", "LA", "RL", "LL"):
        out[k] = out["Torso"] * mix(a["Torso"].inv() * a[k], b["Torso"].inv() * b[k], x)
    for k, arm in (("RW", "RA"), ("LW", "LA")):
        out[k] = out[arm] * mix(a[arm].inv() * a[k], b[arm].inv() * b[k], x)
    return out


def sequence(clips, at, blend):
    """What the screen shows when every hit is taken over at its cancel frame: [(clip, frame, parts, studs gone)]."""
    out, gone = [], 0
    for i, ((name, c), until) in enumerate(zip(clips, at)):
        frames = c.frames()
        last = c.length if i == len(clips) - 1 else until - 1
        before = out[-1][2] if out else None
        for f in range(last + 1):
            p = frames[f]
            age = (f + 1) / 60
            if before and age < blend:
                p = blended(before, p, ease(age / blend))
            out.append((name, f, p, gone + moved(c, f), c))
        gone += moved(c, until)
    return out


def film(clips, race, args):
    import draw6 as D
    from PIL import Image
    at, blend = cancels(clips, race, args), chain_blend(args)
    out = M.value(args, "--out", None)
    assert out, "film needs --out DIR"
    os.makedirs(out, exist_ok=True)
    px, step = int(M.value(args, "--px", 230)), int(M.value(args, "--step", 2))
    shown = sequence(clips, at, blend)
    every, cells = "--no-video" not in args, {"game": [], "side": []}
    video, pipe = os.path.join(out, "combo.mp4"), None
    if every:
        pipe = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                                 f"{px * 2}x{px}", "-r", "60", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", video],
                                stdin=subprocess.PIPE)
    for i, (name, f, parts, gone, c) in enumerate(shown):
        if not every and i % step:
            continue
        pair = []
        for view in ("game", "side"):
            s = D.Shot(px, view, fov=float(M.value(args, "--fov", 50)))
            s.floor(gone)
            s.body(parts, c.weapon)
            hit = f in {h for m, h in c.marks.items() if m.startswith("hit")}
            pair.append(s.done(f"{name} f{f} {view}", hit))
            if i % step == 0:
                cells[view].append(pair[-1])
        if pipe:
            both = Image.new("RGB", (px * 2, px))
            both.paste(pair[0], (0, 0))
            both.paste(pair[1], (px, 0))
            pipe.stdin.write(both.tobytes())
    if pipe:
        pipe.stdin.close()
        assert pipe.wait() == 0, "ffmpeg failed"
        print(video)
    cols = 10
    for view, got in cells.items():
        for page in range(0, len(got), cols * 6):
            path = os.path.join(out, f"strip_{view}_{page // (cols * 6) + 1}.jpg")
            D.sheet(got[page:page + cols * 6], cols, path)
            print(path)
    print(f"{len(shown)} frames, cancels {at}, chain blend {blend} s, one tile every {step} frames")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] not in ("check", "film"):
        sys.exit(__doc__)
    got, race = load(args)
    sys.exit(check(got, race, args) if args[0] == "check" else film(got, race, args))
