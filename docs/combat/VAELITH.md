# Vaelith: clips and timing

Source: `art/mobs/clips_vaelith.py` -> `src/shared/Data/MobClips/vaelith.luau`, `vaelith_2.luau`. All times are seconds from
the start of the clip, all lengths studs, measured from his root. Not yet seen in Studio.
Planted swords (`grab`, `roots`, `death_full`) use the clips' `at` track on RightGrip.

**Server numbers that do not fit the new clips** (`BossFights.luau` today): `wake = 2.4` but `wake` is 6.2 s; `fall = 4.6`
but `death_full` is 6.4 s. There is no third phase and no `draw` attack row yet. No strike time, travel or reach of the
older attacks changed.

## Attacks

Warn is the time to the first strike. Window is last strike to the end of the clip. Reach is the blade's tip path as
measured; give the player's body on top. P = perfect block (parry), B = block, D = roll or dodge, J = jump.

| Attack (clip `attack_<id>`) | Phase | Warn | Strikes | Length | Reach, shape | Blade's way | Window | P | B | D | J | Blow |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `leaves` | 1, 2 | 0.68 | 0.68, 1.20, 2.20 | 3.55 | 9, cone half 70; third half 35 | down right to left; back left to right; overhead, sword waits 0.55 s first | 1.35 | yes | yes | yes | no | light, light, heavy |
| `thrust` | 1, 2 | 0.92 (glint 0.55) | 0.92 | 2.55 | strip 11, half 1.2, after 4.4 of travel | straight from the eye | 1.6 | no | no | yes, sideways | no | heavy |
| `leap` | 1, 2 | 1.37 (leaves ground 0.62) | 1.37 | 3.10 | circle ahead 6.5, radius 4.5 | overhead, both hands | 1.7 | no | yes | yes, late | no | heavy, knock |
| `sidecut` | 1, 2 | 0.87 (springs left 0.20) | 0.87 | 2.05 | 9, cone half 70 | flat, right to left | 1.2 | yes | yes | yes | no | light |
| `backcut` | 1, 2 | 0.87 (springs back 0.20) | 0.87 | 2.05 | 9, cone half 70 | flat, right to left, after a 3.4 lunge | 1.2 | yes | yes | yes | no | light |
| `riposte` | 1, 2 | 0.55 (out of `parry`) | 0.55 | 1.75 | 8.5, cone half 70 | flat, right to left | 1.2 | yes | yes | yes | no | light |
| `slam` | 2 | 1.02 | 1.02 | 3.00 | circle ahead 7, radius 3.5 | arm over his head into the ground, stuck until 1.9 | 2.0 | no | yes | yes | no | heavy, knock |
| `roots` | 2 | 1.22 | 1.22, 1.72, 2.22 | 3.60 | three strips, length 30, half 1.5, angles 0, 28, -28, one each | sword planted at 1.00, stands until 2.40 | 1.4 | no | no | yes, stand between | yes | heavy |
| `grab` | 2 | 1.13 | 1.13 | 3.20 | strip 6, half 1.6, after 5 of travel | open hand, sword left planted 0.30 to 2.30 | 2.0 | no | no | yes | no | grab |
| `draw` | 3 | 1.68 (still 0.55 to 1.60, glint 1.30) | 1.68 | 3.40 | 8, cone half 70, after 3.0 of travel | sheathed at the left hip, one flat cut across to the right | 1.7 | yes | no | yes | no | heavy |
| `flurry` | 2 | 0.75 | 0.75, 1.07, 1.90, 2.25, 3.20 | 4.70 | 8.5, cone half 70; third half 35 | right to left, back, overhead, rising, great flat cut | 1.5 | yes | yes | yes | no | light x4, heavy knock |

`parry` (0.50 s, mark `parry1` 0.05): his blade takes the player's blow; `riposte` can follow from 0.25.
The three heavy warnings differ from the first third on, seen from the front (`warnings_black.jpg`): `slam` arm far out to
the side and up, body laid back, empty hand held out; third `leaves` side on, both hands at the right shoulder, blade
straight up; third cut of `flurry` crouched, blade trailing by the floor, rising.

`guard` is the loop he stands behind (the design's Answer): throw a light hit back, a heavy one breaks it.

## Travel the clips are drawn for

The feet are planted against exactly this travel. Any other time or distance makes them slide. `Attack.travel` today
only goes toward the target: sidestep, step back and the grab's return need a direction added.

| Attack | From, to, studs, direction |
|---|---|
| `leaves` | 0.60-0.73 1.8 forward; 1.12-1.25 1.6 forward; 2.12-2.25 2.0 forward |
| `thrust` | 0.82-0.95 4.4 forward |
| `leap` | 0.62-1.37 9.0 forward (may be scaled to the target, he is in the air) |
| `sidecut` | 0.20-0.40 4.0 to his left; 0.78-0.93 3.4 forward |
| `backcut` | 0.20-0.40 4.5 back; 0.78-0.93 3.4 forward |
| `riposte` | 0.47-0.58 2.3 forward |
| `slam` | 0.88-1.02 1.6 forward |
| `grab` | 1.02-1.22 5.0 forward; 1.90-2.30 5.0 back to the sword |
| `flurry` | 0.67-0.80 1.7; 0.98-1.12 1.7; 1.82-1.95 1.9; 2.17-2.30 1.5; 3.12-3.25 2.6, all forward |
| `draw` | 1.60-1.73 3.0 forward, he stays there |
| `roots` | none |

## Movement and states

| Clip | Length | Note |
|---|---|---|
| `idle`, `ready` | 3.2, 2.4 loop | weight shift, breath, the head searches; `idle` tips the head once and the blade lifts |
| `walk` | 1.1 loop | speed 5, stride 5.5; hips, waist and sword work against the legs |
| `walk_back` | 1.1 loop | speed 4, stride 4.4 |
| `walk_left`, `walk_right` | 0.8 loop | speed 4, stride 3.2 |
| `run` | 0.67 loop | dash in at speed 17 |
| `hit_light_front/back/left/right` | 0.35 | small flinch |
| `stagger` | 0.80 | |
| `kneel` | 5.0 | posture broken: down by 0.37, breathes until it ends |
| `rise` | 0.90 | from `kneel` |
| `roar2` | 3.6 | phase change. 1.40 `tear1`: hide BandUpper, BandLower. 2.50 `burst1`: hide Head, show HeadBroken, arm glow on |
| `pinned` | 1.0 loop | finisher victim |
| `death` | 0.90 | short |
| `death_full` | 6.4 | see below |
| `wake` | 6.2 | entrance, see below |
| `roar3` | 2.6 | last form at 20 percent life. 1.50 `tie1`: show BandLower again (the last bandage) |
| `idle_last`, `walk_last` | 2.0, 1.0 loop | last form, both hands; walk is speed 5 |

`MobClip.names` does not pick `idle_last` or `walk_last` by itself: phase 3 needs that line of code. Do not rename them to
`phase3`, a dress clip would be laid over the attacks too.

### Entrance (`wake`)

Start him facing the player; the clip itself turns his back (Root turned 180 degrees). Back to the stair looking at the
shrine to 1.67; only the head comes round, `look1` 2.50; steps round 3.27 to 4.67; salute, `salute1` 5.27; at 5.73
`pull1` the arm swings out and drags him into guard by 6.20. Skippable at any time: fade to `idle`. The shrine is meant
to hold his empty scabbard, but the model wears one at the hip (part `Scabbard`); the server can hide it here, but then
`draw` has nothing to sheathe into.

### Death (`death_full`)

The 2.0 studs toward where he stood watch (0.5 to 1.97) are drawn into the root: the server must not move him. Falls
short on one knee `knee1` 2.23, lifts the blade to salute `salute1` 3.10, the arm sets the sword standing and lets go
`let1` 3.93, sits `fall1` 5.07, head drops `nod1` 5.93. The cloak lies out to his left. The arm stays on: it is rooted
into the torso and taking it off would leave an open hole.

## Model switches in code

`HeadBroken` hidden in phase 1. `Head`, `BandUpper`, `BandLower` hidden from `burst1` on. The glow maps
(`vaelith_glowmask.png`, `vaelith_colorglow.png`, see CREATURE_HOWTO) are shared by the arm and the head, so the arm's
SurfaceAppearance EmissiveStrength is 0 in phase 1.

## Not made

Long arm (the rig cannot stretch). The arm falling off at death. The draw cut's blade is held at the hip, not slid into the
scabbard: the scabbard mesh is about 2.6 long, the blade 4.8.

## Blade against body

Least distance from the blade to a box round each body part, every frame of every clip (`--dry` prints it; below nought is
inside). Worst: `roots` -0.09 (left hand, 0.27 s), `draw` -0.04 (left hand on the hip, 1.60 s), `thrust` +0.16 (head,
0.75 s). Every other clip keeps at least 0.24.
