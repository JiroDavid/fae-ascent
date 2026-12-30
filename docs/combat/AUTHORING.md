# Making a move, from idea to playtest

**Old body: the 15 joint (R15) parts of this page are not for players any more (`docs/START_HERE.md`, `BLOCK_BODY.md`). Its rules of timing, posing, kit and effects still hold.**

How it all fits together is in `ARCHITECTURE.md`, what good looks like in `ANIMATION_BIBLE.md`. This page is the workflow.
Worked example: `cindren_m1_1`, the first left click of the Cindren greatsword. Everything else is a stub that plays an old swing.

## The four files of a race

Work only in these. Nobody else's race shares a file with yours, so races can be made in parallel.

| File | What you write |
|---|---|
| `art/combat/races/<race>.py` | the animation: key poses and marks |
| `src/shared/Data/Clips/<race>.luau` | **generated**, never edit. The exporter writes it |
| `src/shared/Data/Kits/<race>.luau` | names, numbers, key slots, timeline |
| `src/client/KitFx/<race>.luau` | the effects the timeline calls |

Every race has nine moves: `<race>_m1_1` to `_m1_4`, `<race>_q`, `_e`, `_r`, `_c` and the ultimate `<race>_x`. More or fewer combo hits are
fine, list them in `combo`.

## The loop

```
python3 art/combat/author.py cindren --check m1_1     # numbers only, 0.3 s
python3 art/combat/filmstrip.py cindren m1_1          # contact sheets into art/combat/out/, about 4 s
python3 art/combat/filmstrip.py cindren combo         # the whole M1 combo chained like in the game, game camera and side
python3 art/combat/author.py cindren                  # write Data/Clips/cindren.luau
~/.rokit/bin/lune run tests/run.luau                  # clip, kit and effects agree
```

Look at the sheets after every change. The filmstrip starts its own hidden Blender, so any number can run at once; never use the
Blender that is open on the desktop. Then watch it in the lab.

## 1. The clip

```python
def m1_1():
    c = Clip("m1_1", WEAPON, 96)                      # name, weapon, length in frames at 60 fps
    c.guard(0)                                        # the pose the weapon idles in
    c.key(14, "heavy", hips=(0.18, -0.52, 0.34, 3, -40, 2), chest=(9, -34, 4), head=(0, 4, -3))
    c.key(18, "heavy", right=((0.95, 1.0, 0.05), (0.32, 0.72, 0.62)))
    c.mark("windup", 18)
    ...
    c.hit(34, right=((-0.02, -0.35, -1.3), (-0.3, -0.3, -0.9)))   # a key plus the mark hit1; the next hit() is hit2
    ...
    c.mark("recover", 56)
    c.guard(96, "inout")
    return c

CLIPS = [m1_1]
```

**Space.** Studs from the middle of the body: +x right, +y up, **-z forward**, the floor is at y -3. Angles in degrees: pitch, yaw, roll.
Negative pitch leans forward, positive yaw turns left. Same as `Swings.luau`.

| Channel | Value |
|---|---|
| `hips` | x, y, z, pitch, yaw, roll of the whole body, from standing. y -0.5 is a deep stance |
| `chest` | pitch, yaw, roll on top of the hips |
| `head` | pitch, yaw, roll on top of looking at the enemy; `gaze` 0 switches the looking off |
| `right`, `left` | `(position, where the weapon points)`, optional third: where the knuckles push. Add `"chest"` or `"hips"` at the end to give the pose as if the body stood still and let it ride along |
| `grip` | 1 puts the other hand on the handle, `grip_at` is how far down it (0.8), animate it to slide |
| `right_foot`, `left_foot` | x, z, height, turn, heel lift in degrees (the ball stays down) |
| `ride` | 1 makes feet and gaze turn with the body, for flips and rolls |
| `right_elbow`, `left_elbow`, `right_knee`, `left_knee` | which way they point, only when the default looks wrong |

**Every channel has its own keys.** A key touches only what it names. Overlap comes from keying the hips at f33 and the hand at f34, or from
`c.lag(right=2, chest=-1)`, which moves all keys of a channel except hits, guards and `pin=True`.

**Ease** is how a key is reached: `flow` (default, runs through its keys, turns round exactly on them), `in`, `strike` (default for `hit`), `snap`,
`out`, `heavy`, `expo`, `inout` (default for feet), `back` (overshoots), `linear`, `hold` (stepped). A dict sets it per channel:
`ease={"right": "strike", "*": "out"}`.

**Good to know**
- Hands swing around the shoulder and are carried by the chest. For a thrust or a weapon stuck in the ground pass `path="root"` to go straight.
- Spins: let yaw run on (0, 120, 240, 360) and close with `c.guard(n, turns=1)`.
- A foot that changes place is lifted by itself. To keep it planted, key the same place again right before it leaves.
- `c.start_from(m1_1(), 56)` begins a combo hit where the last one was. The game also blends 0.05 s from whatever the body was doing.
- `pose = mirror(guard(WEAPON))` gives a mirrored pose as a dict: `c.key(20, **pose)`.
- Daggers and claws are in both hands, the shield is on the left arm, the lute is held in the **left** hand (`holder="left"` comes by itself).
- Travel is the kit's job (`push`, `dash`, `leap`). A clip may move the hips up to 2.5 studs sideways or forward and 6 up; the tests check.

**Marks.** `hit1`... (from `hit()`) and `recover` are required. `recover` is where the held pose ends. Add your own for the timeline: `trail_on`, `step`, `spark`.

**By hand in Blender** (optional): `python3 art/combat/rig.py cindren m1_1` writes `art/combat/out/cindren_m1_1.blend` with the bones, the weapon, the
baked animation and keyed controls. Run the text `live_ik` in it and the bones follow the controls. `rig.py cindren m1_1 --export FILE.blend` saves the
bones as `races/cindren_m1_1.json`; put `lambda: Baked("cindren", "m1_1")` in `CLIPS` instead of the function.

**Feet and floor.** `c.heels = True` in your clip raises the heel of a standing foot, and after that the hips and hands together, until the
shins are out of the floor. A fifth number on a foot is the heel in degrees: `(-0.6, 0.6, 0, 40, 25)`; the ball stays where it is.

**Size.** Clips are written as text (`clip.py text()`, read by `Rules/Clip.luau numbers()`), a third of the old size: ten clips take 75,000 to 95,000
characters of the 180,000 allowed. Lists of numbers still load. `TOLERANCE` in `clip.py` says per joint how many degrees thinning may cost; the legs of a
standing foot (`PLANTED`) are kept to 0.05 to 0.1 degrees and the hips to 0.002 studs, or feet shiver. Do not loosen them, and do not thin before `pack`.

## 2. Reading the sheets

- `_strip.png`: the whole move, front three-quarter and side. `_hit.png`: every frame from four before to five after each hit, game camera and side.
  `_pose.png`: the hit pose in solid black and the path of the weapon tip. `.txt`: the measurements.
- Red limbs are right, blue are left, the dark mark is the face. The orange frame is a hit. The ribbon is the last seven frames of the weapon.
- More: `--frames 20:40`, `--frames 0,18,34 --size 500`, `--views front,side,game,back,left,top`, `--cols`, `--tier wood`, `--out`.
- The view has no perspective, and travel from the kit is not drawn.

Lines with `!!` need a look, not always a fix: speed peak away from the hit, feet that slide, a hand that cannot reach its place (the grip comes
loose), weapon or its butt end through the body or the floor, a leg more than 0.2 studs under the floor, a standing foot that drifts more than 0.05 studs or
shivers, a joint that jumps more than 60 degrees in one frame (normal in the two fastest frames of a strike).

## 3. The kit

```lua
cindren_m1_1 = {
	name = "Combo 1", clip = "m1_1",
	hit = 0.567, cancel = 0.93, open = 1.15, duration = 1.6,   -- seconds; again = { ... } for more hits
	cooldown = 1.15, multiplier = 3.6, range = 12, shape = { kind = "arc" },
	legs = "walk", react = "light", element = "fire",
	timeline = {
		{ at = "trail_on", sound = "whoosh", pitch = 0.75, trail = true },
		{ at = "hit1", fx = "swing", shake = 0.25, stop = 0.08 },
		{ at = "trail_off", trail = false },
	},
}
```

- **Clip and kit must agree**: `duration` = frames / 60, `hit` and `again` = the hit marks, within one frame. The tests say where they do not.
  When the clip exists, delete `parts` (the old swing that stood in).
- `cancel`: from here a skill may cut in. `open`: from here the next combo hit may start. A press before that is remembered.
- `legs`: `walk` lets the player keep walking under the swing, `clip` uses the legs of the clip.
- `react`: what the enemy does, `light`, `heavy`, `launch` or `slam`.
- Costs: skills have `cooldown`, `mana` and `stamina`. Ultimates are 60 s, 60 mana, 40 stamina. There is no ultimate meter. Combo hits are free.
- `about` is the text for the player, `burden` how fast you may walk before `open` (0.35).

**Stance.** A race may stand its own way with its weapon. Next to `weapon` in the kit:

```lua
stance = {
	ready = { body = { 0, -0.62, 0.05, -14, 22, 0 }, leftFoot = { -0.85, 0.65, 0, 45, 25 } }, -- keys of a Swings guard that differ
	idle = { ... }, breath = 1, acts = { { seconds, keys } },                                 -- short form of Data/Gaits, all optional
},
```

Then run `~/.rokit/bin/lune run art/combat/guards.luau` and export the race again: `c.guard()` and `guard(WEAPON)` now give this pose, and
`Rules/Stance.luau` gives it to idling, walking and other players. Set it before making clips, all of them start and end in it.
Also give the race a `glow` in `Data/Races.luau`; without one its weapon trail, light and hit marks are violet.

**Timeline.** `at` is a mark, `hitN`, `start`, `open`, `end` or seconds; `offset` moves it. `hitN` follows the server, so an effect never drifts from the damage.

| Verb | Does |
|---|---|
| `fx = "name"` | calls that function of `KitFx/<race>.luau` |
| `sound`, `pitch`, `volume` | `whoosh`, `impact`, `chime` or an asset id |
| `trail = true / false / "left" / "right"` | the weapon trail, of all blades or only the one in that hand |
| `shake`, `fov`, `punch = { pitch, yaw, roll }` | camera, only for the player who does the move |
| `stop` (`always = true`) | freezes the blow in seconds, only when it touches somebody unless `always`; the pose catches up afterwards. The `stop` at `hit1` of a bolt is felt when the bolt lands |
| `push` / `dash` + `over` | studs a second forward / studs forward over some seconds (0 or none is a blink). A push shrinks to nothing when an enemy is already at arm's length. `ghost = false` leaves out the after image |
| `leap` + `push`, `hang` + `drop` | up, then hang in the air for some seconds and come down |

Hits are predicted: the enemy reacts and the freeze starts on your screen at once, the damage number comes when the server agrees.

## 4. The effects

`KitFx/<race>.luau` returns functions that get one context `c` (all fields: `src/client/FxContext.luau`): where the caster stands (`c.cf`, `c.floor`), `c.colour`,
which hit it is (`c.index` of `c.count`), `c.hand()` and `c.tip()` (`"left"` or `"right"` for that hand), `c.mine` (keep it lighter for others). They run for everybody who sees the move, so
never change anything in there but looks. Give long-lived parts to `c.cleanup(function() ... end)`. `SkillFx.fade` already follows slow motion.

`function <race>.impact(at, from, heavy)` is what every blow of the race leaves on a body. Without it a small star in the race's glow is drawn.

## 5. Watching it in the lab

Open `lab/FaeLab.rbxl`, connect the Rojo plugin (port 34872), press Play. The strip on the right switches race (weapon and kit come along), sets
1x, 0.5x, 0.25x or 0.1x speed and switches costs off. In the panel (]), "Kit moves of your race" has a Show button per move: a figure
between the spawn and the dummies does it, through the same remote as real players. Left click is also J.

For recordings set attributes on Workspace (`lab/client/LabCamera.client.luau`): `LabClean = true` hides the screen, `LabView = "side"`, `"front"` or
`"wide"` films the spot you stand on, `""` gives the camera back. `LabFrameWorst` and `LabFrameMean` are frame times in ms, `LabFrameReset = true` starts them over.

## 6. The movement clips

Jump, land, ledge, vault, hop, roll, dash and the rest are in `art/combat/movement.py`, one function a clip with its beat table above it. `movelib.py` is what they are
made with (its head explains the channels), `moves.py` runs them:

    python3 art/combat/moves.py --table                 one line of numbers a clip, faults at the end
    python3 art/combat/moves.py --check mantle:heavy    every fault with its frames
    python3 art/combat/moves.py --sheet mantle roll_f   game camera and side view in art/combat/out/move_*.png
    python3 art/combat/moves.py --path roll_f           the whole way in one picture
    python3 art/combat/moves.py --audit                 breaks good clips on purpose, every check has to notice
    python3 art/combat/moves.py --export                writes Clips/movement, movement_more and movement_weapons

Everything is keyed in the space the clip starts in, `way` or `go` says where the root travels, and export takes that out again. `plant` and `hold` declare a contact:
from then on the hips are moved until the limb reaches it (`within_reach`), and the check fails when it slides more than 0.05 studs. `gaits.json` holds the poses of the
run the clips start from and end in; after a change to `Gaits.luau` run `lune run art/combat/gaits.luau`.
