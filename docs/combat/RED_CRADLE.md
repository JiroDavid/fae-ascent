# The Red Cradle: timing

Clips: `src/shared/Data/MobClips/red_cradle.luau` and `_2`, written by `art/mobs/clips_red_cradle.py`. Rig:
`MobRigs/red_cradle.luau`, `stand` 5.5. All times are seconds from the start of the clip, all lengths studs, all clips
60 fps. Nothing here is wired into the game yet. See it in the lab: `LabStage = "red_cradle"` (blocks until the meshes
are uploaded).

## Attacks

"Warn" is the time until the fast part (`release`, 7 or 8 frames before the strike). "Open" runs from `recover` to the
end of the clip. Reach is measured from the middle of the body, along its facing, on the solved model.

| Attack | Warn | Strike | Length | Open | What is seen | Reach and area | Answer |
|---|---|---|---|---|---|---|---|
| `attack_stab` | 0.70 (`glint` 0.55) | 0.83 | 2.20 | 1.15 | left leg comes up high and out, ribs on that side lift | tip at 4.7 ahead, 2.9 to its left; radius 2.5 | parry |
| `attack_trap` | 1.05 (`shadow` 0.62) | 1.17 | 3.30 | 1.90 | ribs open to 20 wide, tremble, shut to 10 wide like a hand; shut until `open` 2.10 | 3.5 behind to 5.8 ahead, 4.9 to each side | roll out before it shuts |
| `attack_pendulum` | 0.95 | 1.08 | 2.90 | 1.45 | rocks back, ribs wide, pod goes through along the floor | from 4.8 behind to 8 ahead, about 4.5 wide; 0.6 off the floor at its lowest | jump |
| `attack_spill` | 1.15 (`stroke1..3` 0.30, 0.67, 0.93) | 1.27 | 2.90 | 1.35 | three beats, faster, then the pod bursts open | pool under it, radius 6 (proposal) | out |
| `attack_lines` | 0.90 (`step1`, `step2`) | 1.02 | 3.30 | 2.00 | stamps both legs in, drops onto them | roots are the server's, from the two feet | cross the line |
| `attack_brood` | 1.10 | 1.22 | 3.50 | 2.00 | two uneven strains, the pod splits wide; core bare 1.35 to 2.55 | two growths come out of the pod | kill them |

Stab and lines put a foot 0.5 to 0.9 studs into the floor on purpose.

## Phase 2 (50%)

`roar` (2.8, own): strains, the cord parts at 1.02 (`hit1`, `stroke1`), the pod hits the floor at 1.28 (`fall`), the
frame throws its ribs about. From then on `phase2` (loop) lays the cut cord, the uneven ribs and the pod on the floor
over idle, walk, run and turn.

Clips without the mark `own` cannot keep a pod on the floor while the frame drops, so these hold it themselves and the
server has to ask for them in phase 2: `attack_stab2`, `attack_trap2`, `attack_lines2`, `kneel2`, `rise2`.
Pendulum, spill and brood need the hanging pod and are phase 1 only.

The design wants the pod as a second target that crawls. That needs a mob of its own: hide `Sac`, `SacLeft`,
`SacRight`, `Core`, `SacRootLeft` and `SacRootRight` on the frame after the roar and draw the pod separately. Not built.

## Other clips

| Clip | Length | What |
|---|---|---|
| `idle` | 4.0 loop | weight from leg to leg, ribs breathe, pod beats |
| `walk`, `run` | 2.0, 1.2 loop | stride 7.2 (3.6 studs/s) and 9.0 (7.5 studs/s), `step1`, `step2` |
| `turn_left`, `turn_right` | 1.2 | two steps on the spot, the server turns it |
| `alert` | 1.6 | notices: stops, opens a little, shuts its cage over the pod |
| `flinch`, `stagger` | 0.5, 0.8 | the cage claps shut and shivers open |
| `kneel`, `rise` | 5.0 held, 1.7 | posture broken: on the floor, ribs splayed, pod spilled. The finisher starts here |
| `pinned` | 1.0 loop | finisher victim: thrown back, cage forced wide, core bare |
| `sleep`, `wake` | 5.0 loop, 2.8 | folded with the ribs round the pod |
| `death`, `death_full` | 1.6, 4.6 | phase 2 state. In `death_full` it goes down over the pod, draws it in and shuts its ribs round it; three last beats (2.2, 2.9, 3.55) |

Body: boss, `stand` 5.5, radius 4.5, height 13. `wake` 2.8, `roar` 2.8, `fall` 4.6. The pulse of the core is in the
clips (petals and core move); its brightness is not, that needs code.

## For the Mobs.luau rows (proposals, not balanced against `docs/BALANCE.md`)

| Attack | style | track | from to | cooldown | damage | blow |
|---|---|---|---|---|---|---|
| stab | melee | 0.45 | 0 to 7 | 3 | 0.9 | light |
| trap | melee | 0.60 | 0 to 7 | 9 | 1.6 | heavy |
| pendulum | melee | 0.60 | 3 to 10 | 8 | 1.3 | heavy |
| spill | cast | 0.40 | 0 to 6 | 10 | 1.2 | light |
| lines | cast | 0.70 | 6 to 40 | 11 | 1.0 | light |
| brood | cast | 0.30 | 0 to 40 | 22 | 0 | light |
