# Hesta Koll, the Last Bellows: timing

Boss 2 of [CREATURES.md](CREATURES.md). The clips are made and the numbers below are the ones inside them. Nothing
is in `Mobs.luau` or `Bosses.luau` yet: whoever wires her copies these.

| File | Holds |
|---|---|
| `art/mobs/hesta.py` | model, paint, review renders |
| `art/mobs/clips_hesta.py` | how she moves |
| `src/shared/Data/MobRigs/hesta.luau` | rig, `scale = 1.3333` |
| `src/shared/Data/MobClips/hesta.luau`, `hesta_2.luau` | clips |
| `art/out/review/creatures/hesta_clips/` | 12 frames of every clip, from her right and from the front |

## Body

| What | Value |
|---|---|
| height, to the chimney tips | 8 studs, 10 studs |
| `stand` | 3.07 |
| `radius` | 2.8 |
| `walk` | 3.4 studs/s (clip `walk`, 0.90 s, stride 3.07) |
| `run` | 7.0 studs/s (clip `run`, 0.57 s, stride 4.0) |
| `turn` | 4 radians/s |
| `tough` | `breaks = "kneel"`, kneel 4.5 s, 4 perfect blocks |
| `Bosses` | `roar = 3.0`, `fall = 3.6` |

## Attacks

Times are seconds from the start of the clip. **Warn** is how long the player has from the first movement to the first
blow. **Recovery** is from the last blow to the end of the clip, the window. Reach is from the middle of her body, in
studs, measured on the hammer head where the hammer does the work. Arc is how far round her the head travels
during the blow.

| Attack | Clip | Warn | Strikes (release, hits) | Length | Reach | Arc | Recovery | Parry | Block | Dodge | Jump |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Anvil Drop | `attack_anvil` | 1.20 | 1.10, **1.20** | 2.90 | 8.6 | lane ahead | 1.70 | hard, late | poor | roll late, to a side | no |
| Two Beats | `attack_beats` | 1.15 | 1.05, **1.15**, **1.87** | 3.20 | 8.3 | 220 deg | 1.33 | both | yes | out or behind | no |
| Bellows Rush | `attack_rush` | 1.10 | 0.85, **1.10** | 2.40 | 16 travel | lane | 1.30 | no | poor | sideways | no |
| Ring the Floor | `attack_ring` | 1.15 | 1.05, **1.15** | 3.00 | 8.4, wave 24 | all round | 1.85 | no | no | through the wave | yes |
| Coal Toss | `attack_coals` | 0.96 | 0.85, **0.96** | 2.60 | zones | arc ahead | 1.64 | no | yes | step between | no |
| Vent | `attack_vent` | 1.10 | 1.02, **1.10** | 3.40 | 9 | all round | 2.30, grate open | no | no | out, then hit her back | no |
| Phase 2: Anvil twice | `attack_anvil2` | 1.05 | 0.95, **1.05**, **2.02** | 3.50 | 8.6 | lane ahead | 1.48 | hard | poor | roll twice | no |
| Phase 2: Three Beats | `attack_beats3` | 1.15 | 1.05, **1.15**, **1.87**, **2.57** | 3.90 | 8.3 | 220 deg | 1.33 | all three | yes | out or behind | no |

"No" and "poor" in Parry and Block are what the fight asks for. The guard rules (`Rules/Guard`) let every weapon
guard every blow, so making a blow unblockable needs code.

What tells them apart before they land:

| Attack | Tell |
|---|---|
| Anvil Drop | hips drop, the head is dragged up, straight overhead, sinks behind her and trembles |
| Two Beats | two taps on the floor (`stroke1` 0.32, `stroke2` 0.62), then she turns her back shoulder |
| Bellows Rush | rears up, head back, arms wide, the pack pumps twice (`stroke1` 0.42, `stroke2` 0.70) |
| Ring the Floor | drags the head round her on the floor (`stroke1` to `stroke3`: sparks), then heaves it up |
| Coal Toss | the grate bangs open, her free hand goes back into it |
| Vent | hammer stays down, she folds forward and the whole pack shakes |

Suggested shapes: Anvil `circle ahead 6 radius 4`, Beats `cone radius 8.5 half 100`, Rush `sweep radius 3.6`, travel
0.85 to 1.25, Ring `circle radius 6` plus `wave speed 28 reach 24`, Coals `zones at players radius 3.5 warn 0.9
count 3`, Vent `circle radius 9`. Rush travel is not drawn into `root`.

## Phases

| Phase | From | Attacks | Opens |
|---|---|---|---|
| 1 | full | anvil, beats, rush, ring, coals, vent | |
| 2 | 50% | anvil2, beats3, rush, ring, coals, vent | clip `roar` |

## Other clips

| Clip | Length | What |
|---|---|---|
| `idle` | 3.60, loop | rests on the hammer, weight from leg to leg, searches, breathes with the bellows, lifts and drops the haft once a loop |
| `turn` | 1.10 | steps round, the head stays behind |
| `up` | 1.70 | notices: head first, hauls the hammer up |
| `hit_light_front` | 0.35 | small flinch |
| `overheated` | 2.40, loop | helpless: knees buckled, chest open, head back, grate open, two heaves and one knee giving way |
| `kneel` | 5.00 | posture broken, down by 0.42 (`down`), then breathes |
| `rise` | 1.20 | up from the knee |
| `pinned` | 1.00, loop | held in a finisher |
| `death` | 3.60 | sinks over the hammer, topples sideways at 2.60, fire out at the same mark (`out`) |
| `roar` | 3.00 | hammer head into her own grate at 0.86, out hot at 1.74 (`heat`) |

## What needs code

| What | Why |
|---|---|
| show `HammerHot` only from `heat` on | a clip cannot hide a part |
| glow up and out: chimneys and pack with the tells, dark after `out` | emission is not in clips |
| overheat after three attacks in a row in phase 2, clip `overheated` | no such state in `Rules/Enemy` or `MobClip.names` |
| steam, sparks, shock ring, coals, fire patches | effects |
| play `turn` | `MobClip.names` never asks for it |
| `hit_light_front` on a boss | bosses jerk by `flinch` joints today |
