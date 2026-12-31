"""Puts the weapons back into the fists (hold6.py) in clips that are already written. Not for a clip that was done before.

    cd <repo> && /mnt/e/tools/fae-py/bin/python3 -B art/combat/r6/regrip.py greatsword|dual_blades|katana <clip> [<clip> ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hold6

DATA = os.path.join(HERE, "..", "..", "..", "src", "shared", "Data")
BOTH = (("RA", "RW"), ("LA", "LW"))
HOW = {
    "greatsword": dict(grip=1, roll=1.2, bend=1),
    # backhanded: across the fist, left behind by the hand, never along the arm (owner, 2026-12-31, after ay1kzR9n5CA)
    "dual_blades": dict(limbs=BOTH, low=80, high=115, rest=95, follow=.12, easy=.4, length=4.5, trail=.6, edge=1, roll=4, bend=3, grip=-1, sure=200),
    # two hands, the usual way round (owner, 2026-12-31)
    "katana": dict(grip=1, two=.75, like=False, length=5.1, roll=1.2, bend=1),
}
FILES = {"greatsword": ("Clips6", "Clips6Skills"), "dual_blades": ("Clips6DualBlades", "Clips6DualBladesSkills"),
         "katana": ("Clips6Umbral", "Clips6UmbralSkills")}

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in HOW:
        sys.exit(__doc__)
    for file in FILES[sys.argv[1]]:
        path = os.path.join(DATA, file + ".luau")
        with open(path, newline="") as f:
            text = f.read()
        for name in sys.argv[2:]:
            if f"\n\t{name} = {{" in text:
                text = hold6.redo(text, name, **HOW[sys.argv[1]])
                print(file, name)
        with open(path, "w", newline="") as f:
            f.write(text)
