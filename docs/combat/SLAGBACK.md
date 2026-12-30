# Slagback (boss 9): timing

Clips: `src/shared/Data/MobClips/slagback*.luau`, made by `art/mobs/clips_slagback.py`. Strips: `art/out/review/anim/slagback/`.
The fight is the `slagback` row of `Data/BossFights`, fought in the lab (`LabGoTo slagback`, ground and pillars in
`lab/server/Slagback.server.luau`). Times are seconds from the start of the clip, distances are studs from its centre (the root).

## Attacks

Warn is the `release` mark: the wind up ends there. The blow follows 3 or 4 frames (30 fps) later.
Recovery is what is left after the last blow, the window for the player. Reach and arc are measured on the pose at the blow,
except the radius, run length and range of slide, spit and flare, which are proposals.

| clip | warn | blows | length | reach | arc | recovery | parry | block | dodge | jump |
|---|---|---|---|---|---|---|---|---|---|---|
| `attack_chomp` | 0.70 (glint 0.52) | 0.80 | 2.4 | 14 | front, 40 deg | 1.6 | yes | yes | yes | no |
| `attack_club` | 1.23, late | 1.33 | 3.4 | 14 (tip peaks at 13, ball 1.3) | behind: tip sweeps 75 deg, hitbox 120 | 2.1 | no | yes | yes | yes, ball at 3 up |
| `attack_roll` | 0.97 | 1.08 and 1.38 (`thud1`) | 4.0 | 10 to each side of the root, full length | gathers to its left, goes right round to its right | 2.9 | no | no | out | no |
| `attack_slide` | 1.17, drums 0.38 0.72 0.93 1.10 | runs `trail_on` 1.20 to `trail_off` 2.20 | 4.0 | run 30, radius 6 (proposed) | straight ahead | 1.8 | no | no | sideways | no |
| `attack_spit` | 0.92 | 1.02, 1.38, 1.76 (lobs leave the mouth) | 3.2 | 15 to 60 (proposed) | aimed lobs | 1.4 | no | yes | keep moving | no |
| `attack_flare` | 1.15, heat 0.20 0.60 0.95 | 1.27 | 4.2 | radius 16 (proposed) | all round | 2.9, cooling from 1.70 | no | yes | out | no |
| `attack_club_double` (phase 2) | 0.82 | 0.93, 1.75 | 3.9 | as club | behind, both ways | 2.15 | no | yes | second is the trap | yes, twice |
| `attack_flare_double` (phase 2) | 0.98 | 1.08, 2.43 | 4.8 | radius 16 (proposed) | all round | 2.4, cooling from 2.90 | no | yes | out, stay out | no |

Club and double club: only from behind and the flanks. Bearing is measured from where the head points. Choose them only
when the target is more than 110 degrees off (either side); the hit area is the sector 120 degrees off and further, out to 14.
Never pick them for a player in front: the wind up is small from there and the tail cannot reach him. A player in front
gets chomp, spit, slide or flare, and the server may turn first.

In the roll nothing sinks more than 0.8 into the floor, so for about 0.2 s the body rides up on a pick handle or the
plate tips. The first blow is the ground he turns on, the second the ground he lands on, both to his right.

The slide has no travel in the clip, the server moves it. The roll is one full turn inside the clip: from 1.8 studs left of
the root it lands 6 studs to the right of it at `thud1` (a dust mark), stays there as the window until 2.45, then lumbers
back. The root does not move, so the hit area has to be laid where the body goes.

## The rest

| clip | length | what |
|---|---|---|
| `sleep` | 6.4 loop | a heap of slag, almost dark |
| `wake` | 3.4 | `yawn1` 1.75, `shake1` 2.45, `shake2` 2.72 |
| `idle` | 7.2 loop | breathes twice, searches to both sides, the tail arrives after |
| `walk` | 2.6 loop, stride 6.4 (2.5 studs/s) | `step1` 0.60, `step2` 1.90 |
| `turn_left`, `turn_right` | 2.2 loop, 36 deg each | the game does not pick these yet |
| `hit_light_front/left/right` | 0.45 | |
| `kneel` | 4.0 | posture broken: belly down at `thud1` 0.57, `thud2` 0.87 |
| `downed` | 2.6 loop | |
| `rise` | 1.9 | |
| `pinned` | 1.6 loop | finisher: head on the ground sideways, throat open |
| `roar` | 2.8 | fight opens, `thud1` 1.10 |
| `roar2` | 3.2 | `Plate2` and `Plate3` split at `shed1` 1.33, land at `thud1` 1.80, sink |
| `phase2` | loop | holds the two shed plates under the floor, worn over the other clips |
| `death_full` | 4.6 | `out1` 2.6, `out2` 3.2, `out3` 4.0: the seams go out |

## What the clips do not carry

- Glow. The strips drive the emissive by script; the game needs the same: resting 1, asleep 0.1, rising with `heat1..3` to 5,
  8 at the flare's blow, 0.5 while it cools, down to 0 over `out1..out3`.
- The weak point of phase 2 (the back where the plates were) needs its own hit zone.
- Lobs, dust, the slide's sweep and the flare's radius are server and effect work.
