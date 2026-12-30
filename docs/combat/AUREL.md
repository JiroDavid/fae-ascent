# Aurel, the Tide Steward: the fight as built

Model `art/mobs/aurel.py` (seat `aurel_seat.py`), rig `Data/MobRigs/aurel.luau`, clips `Data/MobClips/aurel*.luau` written
by `art/mobs/clips_aurel.py`. Nothing of it is in `Mobs.luau` or `Bosses.luau` yet and it has not run in Studio. The times
below are what the clips do; when he goes into `Mobs.luau` they are the numbers to copy. Times in seconds, lengths in studs.

He is a calm master: stillness, then one exact blow. Reach is from where he stands at the hit to the far end of the blade,
arc is the yaw the tip passes through (0 ahead, positive to his right). Parry, block, dodge and jump are the intended
answers, a design proposal, not measured in play.

## Phase 1

| Attack | Clip | Length | Warn (release) | Strikes | Reach | Arc | Recovery | Parry | Block | Dodge | Jump |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Measure | `attack_measure` | 1.98 | 0.73 | 0.83 | 12.9 | 1..15 | 1.15 | yes | yes | side | no |
| Measure, held | `attack_measure_delayed` | 2.42 | 1.17 | 1.27 | 12.9 | 1..15 | 1.15 | yes, wait for it | yes | side, late | no |
| Three Tides | `attack_tides` | 3.03 | 0.68 | 0.78, 1.32, 1.87 | 12.6 | -41..12, -109..98, 1..18 | 1.17 | yes, all three | yes | no, the chain follows | no |
| Three Tides, late third | `attack_tides_delayed` | 3.43 | 0.68 | 0.78, 1.32, 2.27 | 12.6 | -41..12, -109..98, 1..18 | 1.17 | yes, wait for the third | yes | no | no |
| Ebb | `attack_ebb` | 2.35 | 0.90 | 1.02 | 14.4 | 1..135 | 1.33 | hard | yes | side (the answer) | no |
| Undertow | `attack_undertow` | 2.22 | 0.87 | 0.97 | 10.6 | -11..153 | 1.25 | yes, late | yes | side | no |
| Breakwater (counter) | `attack_breakwater` | 1.60 | 0.50 | 0.60 | 12.7 | 1..13 | 1.00 | yes | yes | yes | no |
| High Water | `attack_highwater` | 2.45 | 0.90 | 1.00 | 11.2 | overhead | 1.45 | no | no, breaks guard | roll on the drop | no |
| High Water, held | `attack_highwater_delayed` | 2.90 | 1.35 | 1.45 | 11.2 | overhead | 1.45 | no | no, breaks guard | roll on the drop, not on the flash | no |
| Riposte (after parry) | `attack_riposte` | 1.45 | 0.45 | 0.55 | 12.6 | 1..14 | 0.90 | yes | yes | hard | no |

## Phase 2 (50%): one hand, linked, shorter pauses

| Attack | Clip | Length | Warn (release) | Strikes | Reach | Arc | Recovery | Parry | Block | Dodge | Jump |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Measure | `attack_measure2` | 1.68 | 0.63 | 0.73 | 12.9 | 1..15 | 0.95 | yes | yes | side | no |
| Measure with feint | `attack_feint2` | 2.13 | 1.08 | 1.18 | 12.9 | 1..15 | 0.95 | yes, ignore the first move | yes | side, late | no |
| Three Tides | `attack_tides2` | 2.43 | 0.55 | 0.65, 1.07, 1.50 | 12.6 | -64..12, -109..100, 1..18 | 0.93 | yes, all three | yes | no, the chain follows | no |
| Ebb | `attack_ebb2` | 2.00 | 0.77 | 0.88 | 14.4 | 1..135 | 1.12 | hard | yes | side (the answer) | no |
| Undertow | `attack_undertow2` | 1.85 | 0.72 | 0.82 | 10.6 | -11..153 | 1.03 | yes, late | yes | side | no |
| Breakwater (counter) | `attack_breakwater2` | 1.48 | 0.50 | 0.60 | 12.7 | 1..13 | 0.88 | yes | yes | yes | no |
| High Water | `attack_highwater2` | 2.02 | 0.73 | 0.83 | 11.2 | overhead | 1.18 | no | no, breaks guard | roll on the drop | no |
| Riposte (after parry) | `attack_riposte2` | 1.45 | 0.45 | 0.55 | 12.6 | 1..14 | 0.90 | yes | yes | hard | no |

## Movement the server must do (never drawn into `root`)

| Clip | What the server moves: from-to s, (right, forward) studs |
|---|---|
| `attack_measure` | 0.73-0.88: (0.0, 3.6) |
| `attack_measure_delayed` | 1.17-1.32: (0.0, 3.6) |
| `attack_tides` | 0.68-0.83: (0.0, 1.6); 1.22-1.37: (0.0, 1.4); 1.77-1.92: (0.0, 2.4) |
| `attack_tides_delayed` | 0.68-0.83: (0.0, 1.6); 1.22-1.37: (0.0, 1.4); 2.17-2.32: (0.0, 2.4) |
| `attack_ebb` | 0.07-0.40: (0.0, -2.4); 0.90-1.07: (0.0, 9.0) |
| `attack_undertow` | 0.87-1.03: (0.0, 2.8) |
| `attack_breakwater` | 0.50-0.65: (0.0, 3.0) |
| `attack_highwater` | 0.90-1.03: (0.0, 3.0) |
| `attack_highwater_delayed` | 1.35-1.48: (0.0, 3.0) |
| `attack_riposte` | 0.45-0.60: (0.0, 2.4) |
| `backstep` | 0.10-0.40: (0.0, -5.0) |
| `attack_measure2` | 0.63-0.78: (0.0, 3.6) |
| `attack_feint2` | 1.08-1.23: (0.0, 3.6) |
| `attack_tides2` | 0.55-0.70: (0.0, 1.6); 0.97-1.12: (0.0, 1.4); 1.40-1.55: (0.0, 2.4) |
| `attack_ebb2` | 0.07-0.40: (0.0, -2.4); 0.77-0.93: (0.0, 9.0) |
| `attack_undertow2` | 0.72-0.88: (0.0, 2.8) |
| `attack_breakwater2` | 0.50-0.65: (0.0, 3.0) |
| `attack_highwater2` | 0.73-0.87: (0.0, 3.0) |
| `attack_riposte2` | 0.45-0.60: (0.0, 2.4) |

## The other clips

| Clip | What |
|---|---|
| `sleep`, `wake` | on the second step of the seat, sword across his knees; the head comes up, he stands, takes it in both hands |
| `salute`, `roar` | sword upright, held (`roar` is the same clip under the name the game asks for). Proposed rule from CREATURES.md: strike during it and he does not let you get up |
| `idle`, `ready`, `guard`, `idle2` | stillness; `guard` is Breakwater waiting; `idle2` is phase 2 |
| `walk`, `walk_back`, `walk_left`, `walk_right`, `run` | 5.0, 3.6, 3.4, 3.4, 16 studs/s (`stride` mark), `step1` `step2` |
| `parry`, `parry2`, `backstep`, `hit_light_*` | small reactions; `backstep` needs its travel |
| `kneel`, `rise` | posture broken: down in 0.35 s, held breathing to 5 s; up in 1 s |
| `pinned` | finisher victim |
| `roar2` | phase change, about 5.2 s |
| `phase2` | overlay: the left arm behind his back. Clips marked `own` keep their own left arm |
| `death`, `death_full` | short fall to a knee; or he lays the sword on the seat, sits on the step and closes his eyes |

## What the game has to do

- **Seat.** `sleep`, `wake`, `death_full`: the seat stands 1.6 behind the place where the clip is played. `roar2`: it stands
  3.4 to his left and 1.1 behind.
- **Phase change.** At `burst1` swap the Head mesh for `aurel_HeadBurst` (`phase2` in the rig file). `Crown` (from `crown1`)
  and `Mantle1-5` (from `lay1`) are carried to the seat by the clip (`at`); when `roar2` ends, hide them and put still copies
  on the seat, else they go along with him.
- **Mantle.** Five lengths, `Mantle1` to `Mantle5`, solved in the clips as one curve (no hinge past 35 degrees). The game adds no
  cloth motion of its own to them.
- **Sword on the seat.** `death_full` carries `RightGrip` there from `lay1`.
- **Marks.** `glint1` and `flash1` want a glint and the orange flash, `scrape1` sparks, `trail_on`/`trail_off` the blade trail.
- Phase 2 attack ids (`measure2` ...) need their own entries, and `parry2` and `idle2` their own choice in code: `MobClip.names`
  does not pick them by itself.

## Measures

The slide is how far the ball of a planted foot moves between two frames, with the treadmill speed taken out of loops.

| Clip | Length | Planted foot slide, studs a frame | Fastest blade tip, studs/s | Marks |
|---|---|---|---|---|
| `idle` | 4.00 | 0.000 | 0 |  |
| `ready` | 3.00 | 0.000 | 0 |  |
| `guard` | 1.60 | 0.000 | 0 |  |
| `idle2` | 3.20 | 0.000 | 0 |  |
| `walk` | 1.30 | 0.000 | 0 | step1 0.02, step2 0.67, stride 6.50 |
| `walk_back` | 1.30 | 0.005 | 0 | step1 0.02, step2 0.67, stride 4.68 |
| `walk_left` | 1.20 | 0.000 | 1 | step1 0.02, step2 0.62, stride 4.08 |
| `walk_right` | 1.20 | 0.000 | 1 | step1 0.02, step2 0.62, stride 4.08 |
| `run` | 0.72 | 0.001 | 3 | step1 0.02, step2 0.37, stride 11.52 |
| `sleep` | 6.00 | 0.000 | 0 |  |
| `wake` | 3.00 | 0.000 | 16 | stand1 2.15 |
| `salute` | 3.00 | 0.000 | 38 | salute1 0.70 |
| `roar` | 3.00 | 0.000 | 38 | salute1 0.70 |
| `attack_measure` | 1.98 | 0.000 | 221 | glint1 0.53, release 0.73, hit1 0.83, recover 1.45 |
| `attack_measure_delayed` | 2.42 | 0.000 | 221 | glint1 0.97, release 1.17, hit1 1.27, recover 1.88 |
| `attack_tides` | 3.03 | 0.002 | 387 | release 0.68, hit1 0.78, hit2 1.32, hit3 1.87, recover 2.48 |
| `attack_tides_delayed` | 3.43 | 0.002 | 387 | release 0.68, hit1 0.78, hit2 1.32, hit3 2.27, recover 2.88 |
| `attack_ebb` | 2.35 | 0.000 | 248 | release 0.90, hit1 1.02, recover 1.82 |
| `attack_undertow` | 2.22 | 0.003 | 272 | scrape1 0.87, release 0.87, hit1 0.97, recover 1.67 |
| `attack_breakwater` | 1.60 | 0.000 | 260 | parry1 0.08, release 0.50, hit1 0.60, recover 1.15 |
| `attack_highwater` | 2.45 | 0.005 | 564 | flash1 0.63, release 0.90, hit1 1.00, recover 1.95 |
| `attack_highwater_delayed` | 2.90 | 0.005 | 564 | flash1 1.08, release 1.35, hit1 1.45, recover 2.40 |
| `attack_riposte` | 1.45 | 0.000 | 172 | release 0.45, hit1 0.55, recover 1.00 |
| `parry` | 0.50 | 0.000 | 442 | parry1 0.05 |
| `backstep` | 0.80 | 0.000 | 53 |  |
| `hit_light_front` | 0.35 | 0.000 | 7 |  |
| `hit_light_back` | 0.35 | 0.000 | 7 |  |
| `hit_light_left` | 0.35 | 0.000 | 6 |  |
| `hit_light_right` | 0.35 | 0.000 | 6 |  |
| `kneel` | 5.00 | 0.000 | 95 | down1 0.37 |
| `rise` | 1.00 | 0.000 | 4 |  |
| `pinned` | 1.00 | 0.000 | 0 |  |
| `roar2` | 5.20 | 0.000 | 64 | crown1 1.90, lay1 2.35, burst1 4.05, roar1 4.10, release 4.00 |
| `phase2` | 2.00 | 0.000 | 0 |  |
| `attack_measure2` | 1.68 | 0.000 | 221 | glint1 0.43, release 0.63, hit1 0.73, recover 1.27 |
| `attack_feint2` | 2.13 | 0.000 | 221 | feint1 0.53, glint1 0.88, release 1.08, hit1 1.18, recover 1.72 |
| `attack_tides2` | 2.43 | 0.002 | 387 | release 0.55, hit1 0.65, hit2 1.07, hit3 1.50, recover 2.02 |
| `attack_ebb2` | 2.00 | 0.000 | 248 | release 0.77, hit1 0.88, recover 1.57 |
| `attack_undertow2` | 1.85 | 0.003 | 272 | scrape1 0.72, release 0.72, hit1 0.82, recover 1.40 |
| `attack_breakwater2` | 1.48 | 0.000 | 279 | parry1 0.08, release 0.50, hit1 0.60, recover 1.10 |
| `attack_highwater2` | 2.02 | 0.005 | 564 | flash1 0.48, release 0.73, hit1 0.83, recover 1.62 |
| `attack_riposte2` | 1.45 | 0.000 | 172 | release 0.45, hit1 0.55, recover 1.00 |
| `parry2` | 0.50 | 0.000 | 476 | parry1 0.05 |
| `death` | 0.90 | 0.000 | 14 |  |
| `death_full` | 6.00 | 0.000 | 14 | lay1 2.30, sit1 3.70, fall1 3.70, nod1 5.10 |
