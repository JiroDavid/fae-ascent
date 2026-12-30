---
name: fae-animation
description: Use when making, changing or reviewing any animation in Fae Ascent - race combo hits and skills, movement clips, everyday acts, paired finishers - or when a clip, kit or finisher test fails. Covers the way from the Python pose scripts through hidden Blender to the generated Luau clips, and the checks that must pass.
---

# Animation: from script to game

Nothing is uploaded as an animation asset. Python writes key poses, an exporter bakes them into Luau data, and the
client writes the joints itself. Run everything from the repo root.

Full detail: `docs/combat/AUTHORING.md` (moves), `docs/combat/FINISHERS.md`, `docs/combat/ANIMATION_BIBLE.md` (what
good looks like), `docs/combat/QUALITY_BAR.md` (the gate), `docs/combat/LESSONS.md` (mistakes already made).
`docs/combat/ARCHITECTURE.md` is the plan from 2026-12-22: its line numbers and its "today" are out of date.

## Ground rules
- Space: studs from the middle of the body, +x right, +y up, **-z forward**, floor at y -3, 60 frames a second.
- The scripts start their own hidden Blender (path is in `art/combat/filmstrip.py`). Never use the one open on the desktop.
- Generated files are never edited by hand: `src/shared/Data/Clips/*.luau`, `src/shared/Data/FinisherClips/*.luau` and
  the blocks `-- generated <race>:` to `-- end <race>` in `src/shared/Data/FinisherMoves.luau`.
- Timing belongs to the data (`Kits`, `Mobs.luau`), the clip follows it, within one frame.
- A clip file stays under 180,000 characters. Do not loosen `TOLERANCE` or `PLANTED` in `art/combat/clip.py`: feet shiver.
- Check `git status` before an export. Somebody else may have the same race open.

## 1. A race's moves (six block body, what players are)
Read `docs/START_HERE.md` and `docs/combat/BLOCK_BODY.md` first. One weapon joint, arms and legs stiff, no elbows or knees.

| File | Content |
|---|---|
| `art/combat/r6/races6/<race>_combo.py`, `_skills.py`, `_air.py` | key poses and marks (cindren's and forgekin's first clips are in `r6/moves6.py`) |
| `art/combat/r6/races6/<race>_home.py` | weapon and stance |
| `src/shared/Data/Clips6<Race>*.luau` | generated, never read or edited |
| `src/shared/Data/Kits/<race>.luau` | names, numbers, key slots, timeline; it owns the times |
| `src/client/KitFx/<race>.luau` | effects the timeline calls, `impact(at, from, heavy)` |

```
M="python3 art/combat/r6/moves6.py"
$M --race noxling --part combo --check --gate          # exit 1 past the limits
/mnt/e/tools/fae-py/bin/python3 art/combat/r6/moves6.py --race noxling --part combo --sheet noxling_m1_1 --views game,side --out x.jpg
$M --race noxling --part combo --export
~/.rokit/bin/lune run tests/run.luau
```

Then film it, pair it with a reference (`tools/pair.sh`) and hand it to the critic (`docs/combat/CRITIC.md`).

### The old 15 joint clips (not for new player moves)
Races: cindren felyn forgekin melodin noxling terran umbral undra zephyrin. Moves: `<race>_m1_1` to `_m1_4`, `_q _e _r _c _x`.

| File | Content |
|---|---|
| `art/combat/races/<race>.py` | key poses and marks, list `CLIPS` |
| `src/shared/Data/Clips/<race>.luau` | generated |
| `src/shared/Data/Kits/<race>.luau` | names, numbers, key slots, timeline |
| `src/client/KitFx/<race>.luau` | effects the timeline calls, `impact(at, from, heavy)` |

```
python3 art/combat/author.py cindren --check m1_1     # numbers only, writes nothing
python3 art/combat/filmstrip.py cindren m1_1          # sheets into art/combat/out/
python3 art/combat/filmstrip.py cindren combo         # the whole combo chained as in the game
python3 art/combat/author.py cindren                  # writes src/shared/Data/Clips/cindren.luau
~/.rokit/bin/lune run tests/run.luau
```

- Marks `hit1`... (from `c.hit()`) and `recover` are required. `duration` = frames / 60; `hit` and `again` = the hit marks.
- The hips stay within 2.5 studs sideways and forward and 6 up. Travel is the kit's job: `push`, `dash`, `leap`.
- `c.heels = True` lifts the heels until the shins are out of the floor.
- Lines with `!!` need a look on the sheet. Not each is a fault, but know why it is there.
- Set the race's `stance` (kit) and `glow` (`src/shared/Data/Races.luau`) before the clips: all start and end in the stance.
  After a change of stance: `~/.rokit/bin/lune run art/combat/guards.luau`, then export the race again.
- After a change of `src/shared/Data/Gaits.luau`: `~/.rokit/bin/lune run art/combat/gaits.luau`, then the movement clips.

Timeline verbs: `fx sound pitch volume trail shake fov punch stop push dash over leap hang drop`, `at` = a mark, `hitN`,
`start`, `open`, `end` or seconds.

## 2. Movement clips (jump, ledge, vault, roll, dash)
Source `art/combat/movement.py`, made with `art/combat/movelib.py`.

```
python3 art/combat/moves.py --table
python3 art/combat/moves.py --check mantle:heavy
python3 art/combat/moves.py --sheet mantle roll_f
python3 art/combat/moves.py --path roll_f
python3 art/combat/moves.py --audit                   # breaks good clips on purpose, every check must notice
python3 art/combat/moves.py --export                  # Clips/movement, movement_more, movement_weapons
```

A declared contact (`plant`, `hold`) may slide 0.05 studs at most.

## 3. Everyday acts (drink, take, sit up)
`python3 art/combat/life.py --check drink`, then `python3 art/combat/life.py --export` (writes `src/shared/Data/Clips/life.luau`). Which act
plays when is `src/shared/Rules/Act.luau`, the player is `src/client/Acts.luau`. In the lab set workspace `LabAct` to its name.

## 4. Finishers (two bodies)
Source `art/combat/finishers/<race>.py`, one function a size: `small`, `big`, `boss`, `giant`. Tools: `pairlib.py`, `beasts.py`.

```
python3 art/combat/pairs.py --check undra:big                  # numbers
python3 art/combat/pairs.py --check cindren:small:wolf         # same scene, other enemy: wolf boar spitter wendigo
python3 art/combat/pairs.py --sheet undra:big                  # game camera and the side
python3 art/combat/pairs.py --sheet undra:big --shots          # the shots of the finisher camera
python3 art/combat/pairs.py --sheet undra:big --black          # silhouettes
python3 art/combat/pairs.py --sheet forgekin:small:boar --press 4   # one frame, how the blade meets the skin
python3 art/combat/pairs.py --sheet undra:big pick             # where the game's camera goes, after an export
python3 art/combat/pairs.py --export undra
python3 art/combat/surface.py boar                             # again after a new enemy model
```

The contract, in short:
- The scene's origin is on the floor under the victim, who looks to -z. The attacker starts at (0, 3, -(radius + gap)), turned 180.
- Both clips have the same length and the same beats within a frame. The attacker starts and ends in guard.
- The hold on the blow is 0.45 to 0.6 s and keeps moving a little. The blade is within 0.25 studs of the chest.
- The short version is over the contact within 0.65 s for small and big. The way out is cut 2 to 5 frames.
- An enemy that survives ends on its back. Sparks and light, never blood.
- `tests/finisherpress_points.luau` is written by `python3 art/combat/surface.py <kind> --points`.

## 5. Checks that must pass
1. The `--check --gate` of a block clip exits 0 (`--check` of an old kind: each `!!` fixed or explained).
2. The sheets looked at: hit pose readable in solid black, no limb through the body, feet stand still.
3. `~/.rokit/bin/lune run tests/run.luau`: 0 failed. Closest specs: `clips`, `kits`, `moveclips`, `pairclips`, `finisher`,
   `finisherpress`, `finishershot`, `act`, `gait` (all `tests/<name>.spec.luau`).
4. In the lab at 1x and 0.25x from the game camera, on film, not one screenshot (skill `fae-lab-test`).
5. `docs/combat/QUALITY_BAR.md`: two reviewers who did not make it, average 8.0 or more. What was not measured is reported
   as "not verified", never as good.

## Mistakes already made
- Judging from the side view. The player sees the game camera, from behind.
- Effects that linger are worse than a short flash. Large neon on the ground needs transparency of 0.85 or more.
- Use the shared `Fx.slash`, `Fx.halo`, `Fx.wave`, `Fx.feather` and an own `impact` instead of raw parts.
- A running Play does not take edits. Stop it, let Rojo sync, start again.
- A script pose shows nothing when `Workspace.UseFixedSimulation` is Enabled (`docs/MAIN_MAP_SWITCH.md` step 4b).
