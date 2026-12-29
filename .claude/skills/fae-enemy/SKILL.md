---
name: fae-enemy
description: Use when adding or changing an enemy or boss in Fae Ascent - model, rig, clips, attacks, behaviour, home, arena, death scene - or when an enemy is missing, drawn as a stand-in, stuck, or fails tests/enemies.spec.luau.
---

# An enemy or boss, from model to ending

The server runs the fight and holds only an invisible root. Every client builds and poses the body itself.
Full detail: `docs/combat/ENEMIES.md` (rig, clip names, attack times, remotes), `docs/BOSS_ARENAS.md`, `docs/BALANCE.md`.
Kinds today: slime boar wolf spitter wendigo oni, bosses bramble_witch thorn_golem. `<kind>` is lower case everywhere,
`<Kind>` is the same with a capital first letter (`Thorn_golem`).

## Order of work
1. Row in `src/shared/Data/Mobs.luau`: health, poise, attacks with `release`, `hits`, `duration`. **The times are decided here**,
   clips follow. `radius` and `stand` (height of the root over the floor) must fit the model.
2. Stubs `src/shared/Data/MobRigs/<kind>.luau` and `src/shared/Data/MobClips/<kind>.luau`, and a line in both
   `src/shared/Data/MobRigIndex.luau` and `src/shared/Data/MobClipIndex.luau`. A stand-in body fights already now.
3. A place: a line in `hunts` of `src/shared/Data/MapLayout.luau`, points in `src/shared/Data/Spawns.luau`, and a field in `SPOTS` of
   `lab/server/Spots.server.luau`.
4. Model, clips, upload, home or arena, ending (below).

## Model
`art/mobs/<kind>.py` describes the body; `kit.py`, `shapes.py`, `look.py` are shared.

```
python3 art/mobs/build.py oni [--fast] [--size 1024]    # model, colour map, FBX, rig card, turnaround
python3 art/mobs/lineup.py [kind ...]                   # all of them next to a player, true to size
```

- Writes `art/out/mobs/<Kind>.fbx`, `.png`, `.rig.json` and **`src/shared/Data/MobRigs/<kind>.luau`** (generated).
- One colour map, no SurfaceAppearance. Every part is anchored and moved by script: no welds, Motor6Ds or bones.
- Two-legged bodies use the 15 R15 joint names. The joint list for each kind is in `docs/combat/ENEMIES.md`.
- Triangles of the models as built, use them as the scale: slime 1,456, spitter 2,652, wolf 3,895, boar 4,307, wendigo 5,278,
  oni 8,094, witch 9,394, golem 10,476. No test sets a limit.
- `LITE = {...}` in the model file also writes `<Kind>Lite.fbx` with fewer triangles. No file in `src/` uses it yet.

## Clips
`art/mobs/clips_<kind>.py`; helpers `biped.py`, `fourleg.py`, `gait.py`, `loose.py`, `hurt.py` (reactions), `home.py` (acts at home).

```
python3 art/mobs/animate.py oni --check attack_swing    # numbers only, needs the rig card and art/mobs/work
python3 art/mobs/film.py oni attack_swing --views play,side
python3 art/mobs/animate.py oni                         # writes MobClips/<kind>.luau and _2, _3 when long
```

- An attack clip is as long as `duration`; `release` and `hit1`... lie on the times of `Mobs.luau` within one frame.
- No travel in `root`: the server moves the body. A charge has no hit mark, it needs `release` and `recover`.
- `idle`, `walk`, `run` loop; `walk` and `run` need the mark `stride` (studs in one loop) or the feet slide.
- Ordinary kinds: `hit_light_*`, `hit_heavy_*` (front back left right), `stagger kneel launched slammed downed rise pinned death`.
- Bosses: `idle walk run roar kneel rise pinned death`, then `sleep wake phase2 phase3 death_full`. No hit or launch clips.
- The wind-up must be readable from behind the player.

## Brain
| File | Job |
|---|---|
| `src/shared/Rules/Enemy.luau` | pure state machine: idle, chase, telegraph, strike, recover, stagger, kneel, ... |
| `src/server/Services/MobService.luau` | the only one that touches the engine; `canFinish`, `reserve`, `release` for finishers |
| `src/shared/Rules/Turns.luau` | one light, one heavy, two ranged aimed at a player, blows 0.4 s apart |
| `src/shared/Rules/Footing.luau` | drops, steps and slopes that stop it |
| `src/client/MobView.luau`, `src/client/MobBeats.luau` | draws the body; footfall, dust and strokes from the marks |

New behaviour goes into the rules with a test, not into the service. Whoever moves a player calls `MoveGuard.allow(player)`
right after; whoever lets one go further than running calls `MoveGuard.grant(player, studs, seconds, why)`.

## Bosses
Phases and what each attack asks of the player: `src/shared/Data/Bosses.luau`, run by `src/shared/Rules/Boss.luau`, health bar
`src/client/BossFeed.luau`. No phase is skipped, each begins with a roar in which nothing hurts it, so the roar has to look like it.

## Home of an ordinary enemy
`src/shared/Data/HomeLife.luau`: places to rest and slots (act, place, way in, sight, `up`, `night`). `src/shared/Rules/Den.luau` runs it,
`src/client/MobHome.luau` adds sparks and sounds. Clips `home_<act>` and `up_<act>` or `up`. Moving a prop means looking at its slots.
In the lab: workspace `LabHome` = `wolf/howl`, `LabHomeDeaf` = true so that nobody disturbs it.

## Arena and home buildings
```
python3 art/arenas/build.py court gate walls floor growth
python3 art/arenas/build.py hollow north south hedge canopy throne floor
python3 art/arenas/build.py homes slime boar wolf spitter wendigo oni
python3 art/arenas/build.py court --shots               # also: homes --shots
python3 art/arenas/data.py                              # cards into src/server/Map/ArenaData.luau (generated)
```

- Ids go into `src/shared/Data/Arenas.luau`; `src/server/Map/ArenaBuild.luau` builds them when `ArenasMode` is on.
- Arena: at most 62,000 triangles, 60 mesh parts, 4 lamps of reach 14. Home: 12,000 triangles, 10 parts, 1 lamp.
- Nothing solid inside 0.85 of the radius, three ways out of 6 studs or more, floor pieces at most 0.1 studs high.
- Ground heights: `art/arenas/ground.json`, `art/arenas/ground_homes.json`. New terrain means new casts, build and upload.

## Ending
`death_full` is as long as `fall` in `Bosses.luau`; the pay comes at the blow. `src/client/MobEnd.luau` takes the body over in the middle,
`src/shared/Rules/Tumble.luau` lets pieces fall, `src/client/Victory.client.luau` shows the card. Build the pieces before the
swap: a part that has just changed its parent is not drawn for about a quarter of a second. Give the ending a quiet
version for effects or motion turned down. Finisher scenes: skill `fae-animation`, section 4.

## Meshes
Add each to `src/shared/Data/CombatMeshes.luau` with `folder = "Mobs"`, name `<kind>_<Part>` as in the rig (skill `fae-assets`). They load
in the background; a kind whose meshes are missing is left out of the main map (`SpawnMarks: ... waits for its meshes`).

## Checks that must pass
1. `~/.rokit/bin/lune run tests/run.luau`: 0 failed. Closest specs in `tests/`: `enemies bosses bossbody den footing spawns arenas mobend
   tumble toughness floor balance` (`.spec.luau`).
2. After a change of health, damage or place: `~/.rokit/bin/lune run tools/floor_report.luau` writes `docs/BALANCE.md`. Read the diff:
   nobody stuck, "Lasts" near its "Goal".
3. Lab: each attack dodged and taken, every reaction, `LabKneel` then H, `LabLoad` = 30 for the frame time.
4. Main map as well. The lab field lies near the middle of the world and hides mistakes: eyes placed at the world's centre
   looked right there and were missing on the map.
5. Not enemy but common: rebuild of a model means `python3 art/combat/surface.py <kind>` and the finishers checked again.
