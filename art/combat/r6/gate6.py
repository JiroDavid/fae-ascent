"""The limits of BLOCK_BODY.md as a gate: exit code 1 when a clip is past one.

    python3 moves6.py --check --gate                          the clips of moves6 (with --race and --part, those)
    python3 gate6.py --all [--strict]                         every combo, skills, air and move file
    python3 gate6.py --broken                                 a clip broken on purpose, has to exit 1

Finishers (finish6.py) and the bandit have checks of their own and are not covered.
"""
import os
import sys

import body6 as B
import clip6
import moves6 as M
import rigmath as R

MISS, LOW, ROLL = 0.9, -3.5, 50
INSIDE = 0.05                   # a tip that only touches a face is not in the body
RACES = ("cindren", "felyn", "forgekin", "melodin", "noxling", "terran", "umbral", "undra", "zephyrin", "move")
PARTS = ("combo", "skills", "air", "climb", "low", "water")

# Exceptions: clips that were already past a limit when the gate came in. { clip: { fault: how bad it may stay } }.
# Worse than that fails. Nobody has judged these by eye: mend the clip and take its entry out, never add one for new work
# without a line saying why it looks right. --strict ignores the list.
KNOWN = {
    "c": {"low": -3.51}, "x": {"miss LA": 0.93}, "run": {"roll": 147.86}, "m1_1": {"miss LA": 1.00},
    "m1_4": {"miss LA": 1.12, "low": -3.78}, "roll": {"miss RL": 0.91}, "dagger_swap": {"tip in body": 0.21},
    "air1": {"miss LA": 0.98}, "felyn_m1_2": {"roll": 80.60}, "felyn_m1_3": {"roll": 146.09},
    "felyn_m1_5": {"low": -3.51}, "felyn_q": {"low": -3.56}, "felyn_x": {"low": -3.54}, "felyn_air1": {"roll": 53.22},
    "forgekin_q": {"miss LA": 0.96}, "forgekin_r": {"miss LA": 0.99}, "forgekin_c": {"low": -3.55},
    "forgekin_x": {"low": -3.51}, "forgekin_air1": {"miss LA": 0.94}, "forgekin_air2": {"low": -3.66},
    "noxling_m1_3": {"miss LA": 0.94}, "noxling_m1_5": {"miss LA": 0.94, "low": -3.52},
    "noxling_e": {"miss LA": 0.90, "low": -3.51}, "noxling_r": {"low": -3.55}, "noxling_air2": {"miss LA": 0.91},
    "umbral_m1_3": {"low": -3.55}, "umbral_x": {"low": -3.54}, "umbral_air2": {"roll": 60.88},
    "undra_x": {"miss LA": 0.92}, "undra_air2": {"low": -3.57}, "zephyrin_air2": {"low": -3.50},
    "move_dash": {"miss LL": 0.93}, "move_roll_b": {"roll": 64.40},
}
REASON = "was so before the gate (2026-12-30), not reviewed by eye"


def limb_tips(clip, parts):
    """The point of every weapon in this frame: { fist: point }."""
    if not clip.weapon:
        return {}
    reach = 3.7 if clip.weapon == "hammer" else M.TIPS.get(clip.weapon, 2.2)
    hands = ("LW",) if clip.weapon == "lute" else ("RW", "LW") if clip.weapon in ("daggers", "claws", "dual_blades") else ("RW",)
    return {h: parts[h].point((0, 0, -reach)) for h in hands}


def in_body(point, parts):
    """How deep the point is in the torso or head, 0 when outside."""
    deep = 0
    for name in ("Torso", "Head"):
        cf = parts[name]
        d = R.sub(point, cf.p)
        local = (R.dot(d, cf.x), R.dot(d, cf.y), R.dot(d, cf.z))
        inside = min(s / 2 - abs(v) for v, s in zip(local, B.SIZES[name]))
        deep = max(deep, inside)
    return deep


def measure(name, clip, wants=None):
    """{ fault: (value, frame) } for everything past a limit."""
    frames = clip.frames()
    found = {}

    def worst(key, value, frame):
        if key not in found or abs(value) > abs(found[key][0]):
            found[key] = (value, frame)

    for f, miss in enumerate(clip.misses):
        for limb, v in miss.items():
            if v > MISS:
                worst(f"miss {limb}", v, f)
    for f, parts in enumerate(frames):
        low = clip6.low(parts)
        if low < LOW:
            worst("low", low, f)
        for hand, tip in limb_tips(clip, parts).items():
            deep = in_body(tip, parts)
            if deep > INSIDE:
                worst("tip in body", deep, f)
    # a twirl or a throw turns the weapon on purpose
    meant = [(a, b) for a, b, *_ in getattr(clip, "spins", []) + getattr(clip, "flights", [])]
    for hand in limb_tips(clip, frames[0]):
        turns = M.rolled(frames, hand)
        for f in range(len(turns)):
            roll = sum(v for i, v in enumerate(turns[f:f + 6], f) if not any(a <= i <= b + 1 for a, b in meant))
            if roll > ROLL:
                worst("roll", roll, f)
    if wants:
        hits = sorted(f for m, f in clip.marks.items() if m.startswith("hit"))
        if abs(wants[0] - clip.length) > 1 or len(hits) != len(wants[1]) or any(abs(a - b) > 1 for a, b in zip(hits, wants[1])):
            found["wrong times"] = (0, 0)
    return found


def run(names, race=None, strict="--strict" in sys.argv):
    """Prints the verdict on these clips, returns the exit code."""
    times = M.kit_times(race) if race and race != "move" else {}
    failed = 0
    for name, make in names.items():
        clip = make()
        wants = times.get(name[len(M.named(race, "")):]) if race else None
        for fault, (value, frame) in measure(name, clip, wants).items():
            allowed = None if strict else KNOWN.get(name, {}).get(fault)
            # low is bad downwards, the others upwards
            if allowed is not None and (value >= allowed - 0.006 if fault == "low" else value <= allowed + 0.006):
                print(f"known  {name:24} {fault} {value:.2f} f{frame}: {REASON}")
                continue
            failed += 1
            print(f"FAIL   {name:24} {fault} {value:.2f} f{frame}")
    print(f"gate: {len(names)} clips, {failed} faults")
    return 1 if failed else 0


def broken():
    """A dagger swung with the fist out of reach, the body under the floor, then the blade in the chest."""
    c = M.Six("broken_on_purpose", "daggers", 40, M.LOW)
    c.guard(0)
    c.key(20, hips=(0, -1.9, 0, -20, 0, 0), right=((3.6, 2.6, -2.0), (0, 0, -1)))
    c.key(30, hips=(0, -0.4, 0, 0, 0, 0), right=((0.5, 0.3, -1.6), (-0.2, 0.0, 1.0)))
    c.guard(40)
    return c


def everything():
    code, seen = 0, 0
    code |= run({M.KEYS.get(f.__name__, f.__name__): f for f in M.CLIPS})
    for race in RACES:
        for part in PARTS:
            if os.path.exists(os.path.join(M.HERE, "races6", f"{race}_{part}.py")):
                code |= run(M.of_race(race, part), race)
    return code


if __name__ == "__main__":
    if "--broken" in sys.argv:
        sys.exit(run({"broken_on_purpose": broken}))
    if "--all" in sys.argv:
        sys.exit(everything())
    print(__doc__)
