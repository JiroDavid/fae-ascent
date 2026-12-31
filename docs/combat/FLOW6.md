# Flow: swings that do not read stiff

`art/combat/r6/flow6.py` has `Flow`, a `Heavy` with the fixes for causes 1, 3, 4, 6 and 7 of `NIGHT_ANIM.md` switched on. Old
clips do not change: only a clip that is a `Flow` gets them.

## Write rows as poses, Flow does the timing
`c = Flow(name, weapon, length, HOME, feel="light" | "medium" | "heavy")`, then one `c.sweep(rows, blows=(H,))` per clip.
Put every field of a pose on the same frame: coil, contact on H, end pose. Fields are those of `Heavy.sweep`, and `larm llift
lblade ltilt lslide` for a second weapon in the left hand.

By itself it then: runs hips and fist ahead of the blade (heavy 4 and 2 f, light 2 and 1) and trails fist and blade after
the blow; overshoots at H+4..6 and recoils; creeps in the wind-up and the hold; swings a free left arm out (one-handed, no
left keys, no grip; `free=False` stops it); never snaps a square arm a quarter turn; marks `hit1`, `trail_on`, `trail_off`.
The blade is where your row says on H. Hips and fist are a few frames further on than the row.

## What else it does
| Call | What |
|---|---|
| `c.start_from(previous, cancel_frame)` | next combo hit: same pose, and the blade and hips drift on for a few frames. Use the previous hit's cancel frame, start rows with `0: {}` |
| `c.hands(f, True, at=0.8)` / `c.hands(f, False)` | left fist on the handle from f (held to `recover`), or off it. The gate says when the left arm cannot reach |
| `c.open(f)` / `c.shut(f)` | umbrella and fan: marks `open1`, `shut1`, and the pictures show it |
| `c.spin(a, b, turns=1, arm=-70, lift=0, air=0)` | full turn(s) with arm and blade locked in one line; `air` studs of height. Call before `sweep`, write rows as if there were no spin, key no feet from a-4 to b+5 |
| `c.step("right_foot", a, b, (x, z, lift, yaw))` | a step; otherwise that foot stays planted |
| `c.travel(a, b, studs)` | the root goes forward, planted feet stay put, and at the end the feet step home under it |

**`travel` needs game code that does not exist yet.** The export carries `travel = { { from, to, studs }, .. }` (frames,
smoothstep). Until `Body6` or `Casts` moves the character by it, feet will slide in game. Causes 2 and 5 (entry blend,
walk legs) are game code, not this file.

## Worked example (save as `my_combo.py`)
```python
from flow6 import Flow
from moves6 import SWORD


def m1_1():
    c = Flow("demo_1", "greatsword", 84, SWORD, feel="heavy")
    c.guard(0)
    c.hands(10, True)
    c.hands(24, False)          # one square arm cannot follow the blade round: let go for the blow
    c.sweep({
        0: {},
        14: dict(yaw=-80, lean=-5, side=-6, x=0.1, y=-0.75, z=0.3, arm=28, lift=0, blade=-188, tilt=22, slide=0.0),
        23: dict(yaw=-94, lean=-8, y=-0.9, z=0.45, arm=32, blade=-204, tilt=8),
        30: dict(yaw=14, lean=20, side=0, y=-1.0, z=-0.6, arm=8, lift=-4, blade=0, tilt=-6, slide=0.6),
        36: dict(yaw=85, lean=26, side=8, x=-0.1, y=-1.1, z=-0.9, arm=44, lift=-8, blade=136, tilt=-9, slide=0.65),
        58: dict(yaw=94, lean=27, blade=148, tilt=-11)}, blows=(30,))
    c.step("right_foot", 22, 29, (0.75, -2.2, 0, 20))
    c.travel(24, 33, 1.8)
    c.mark("recover", 46)
    c.guard(84, "inout")
    return c


def m1_2():
    c = Flow("demo_2", "greatsword", 80, SWORD, feel="heavy")
    c.start_from(m1_1(), 46)
    c.sweep({
        0: {},
        12: dict(yaw=108, lean=20, y=-1.2, z=-0.7, arm=46, lift=-12, blade=176, tilt=-8),
        20: dict(yaw=2, lean=12, side=0, y=-0.9, z=-1.0, arm=0, lift=0, blade=0, tilt=8, slide=0.65),
        27: dict(yaw=-84, lean=6, side=-7, x=0.1, arm=-45, lift=18, blade=-138, tilt=28, slide=0.7),
        48: dict(yaw=-94, blade=-148, tilt=20)}, blows=(20,))
    c.step("left_foot", 11, 19, (-0.75, -2.3, 0, -20))
    c.travel(14, 23, 2.2)
    c.mark("recover", 40)
    c.guard(80, "inout")
    return c


CLIPS = {"demo_1": m1_1, "demo_2": m1_2}
```

## Measure and film (from `art/combat/r6`)
```
P=/mnt/e/tools/fae-py/bin/python3
$P -B flow_gate.py check --module my_combo.py
$P -B flow_gate.py film  --module my_combo.py --out ../../out/work/night31/<task>/demo
$P -B flow_gate.py check --race noxling            (any existing combo; --part, --clips m1_1,m1_2)
```
`film` writes `combo.mp4` (60 fps, game view left, side view right) and `strip_game_N.jpg`, `strip_side_N.jpg` (`--step`
frames apart). Each hit is taken over at its cancel frame (`--cancels`, else the kit, else the `cancel` or `recover` mark)
with the game's entry blend (`Clip.ENTRY` in `Rules/Clip.luau`, `--blend` to override). With `--module` the kit is not read.

## Reading the gate
It prints pass or FAIL with numbers; `-` means it could not judge. Limits are in the line. Know its blind spots: order and lead
is measured on turning round the body only, so a vertical chop is not judged; "step and travel" fails a move that is meant to
stand (decide, do not game it); "frozen" passes a creep too slow to see on screen; feet, blade and body are measured on the
clip, not on what Studio draws. It says nothing about silhouette, arcs or weight: look at the film.
