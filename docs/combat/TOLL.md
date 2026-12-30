# The Drowned Toll: timing

Clips: `src/shared/Data/MobClips/drowned_toll.luau` and `_2`, written by `art/mobs/clips_drowned_toll.py`. Rig:
`MobRigs/drowned_toll.luau`, `stand` 6.0. The server fight is built from this table. All times are seconds from the start
of the clip, all lengths studs, all clips 60 fps. Nothing here is wired into the game yet.

## Attacks

"Warn" is the time until the fast part (`release`). "Strikes" are the marks `hit1..`, the server hurts on these.
"Open" is the window after `recover` until the clip ends. Reach is measured from the middle of the body, along its facing.

| Attack | Warn | Strikes | Length | Open | Reach and area | Parry | Block | Dodge (roll) | Jump |
|---|---|---|---|---|---|---|---|---|---|
| `attack_flick` | 0.55 | 0.65 | 1.60 | 0.80 | cone 11, half angle 30 | yes | yes | yes | no |
| `attack_clap` | 0.80 | 0.93 | 2.20 | 1.00 | circle 9.5 ahead, radius 4 | no | no | forward or back | no |
| `attack_palm` (delayed) | 1.00 | 1.12 | 2.50 | 1.10 | circle 9 ahead, radius 4.5 | no | no | out of the shadow | no |
| `attack_toll` | 0.87 | 1.00 | 2.40 | 1.15 | ring from the bell, speed 26, reach 34; radius 6 at the blow | no | no | through the ring | yes |
| `attack_drag` | 0.70 | 0.80 | 2.10 | 1.10 | cone 11.5, half angle 80, from its right to its left | no | no | no | yes |
| `attack_under` | 0.95 | 1.08 | 3.40 | 0.95 | circle radius 4 round itself where it lands | no | no | yes | no |
| `attack_toll2` (phase 2) | 0.75 | 0.85, 1.55 | 2.80 | 0.95 | as toll, two rings 0.70 apart | no | no | through each ring | yes, twice |
| `attack_toll3` (phase 2) | 0.95 | 1.05, 1.70, 2.35 | 3.60 | 0.95 | as toll, three rings 0.65 apart | no | no | through each ring | yes, three times |
| `attack_clap2` (phase 2, delayed) | 0.70, again at 1.47 | 0.83, 1.60 | 2.90 | 1.00 | circle 9.5 ahead, radius 4, both times | no | no | each clap | no |

Parry, block, dodge and jump are what the design asks (CREATURES.md, answers). The server has no unblockable blow yet:
today every weapon guards everything.

## For the Mobs.luau rows

| Attack | style | track | from to | cooldown | damage | blow | other |
|---|---|---|---|---|---|---|---|
| flick | melee | 0.40 | 0 to 11 | 3 | 0.8 | light | `plain` (glint at 0.45) |
| clap | melee | 0.60 | 5 to 12 | 7 | 1.4 | heavy | |
| palm | melee | 0.90 | 4 to 13 | 6 | 1.5 | heavy | shadow from 0.50 |
| toll | cast | 0.30 | 0 to 34 | 8 | 1.0 | light | `wave = { speed = 26, reach = 34 }` |
| drag | melee | 0.45 | 0 to 11 | 6 | 1.1 | heavy | drum on the stone 0.45 to 0.66 |
| under | leap | 0.45 | 6 to 22 | 11 | 1.8 | heavy | `knock`, `open = 2`, `travel = { from = 0.45, to = 0.95, distance = 18 }` |
| toll2 | cast | 0.30 | 0 to 34 | 10 | 0.9 | light | a wave from every strike |
| toll3 | cast | 0.30 | 0 to 34 | 16 | 0.9 | light | a wave from every strike |
| clap2 | melee | 0.55 | 5 to 12 | 12 | 1.2 | heavy | second aim at 1.45 if the server can |

Damage, cooldown and reach to start are proposals, not balanced against `docs/BALANCE.md`.

Body: boss, `stand` 6.0, radius 4, height 11. Phases: 1 is flick, clap, palm, toll, drag, under; 2 (50%) adds toll2,
toll3, clap2 and opens with toll3. `wake` 2.8, `roar` 2.4, `fall` 4.4.

`attack_under`: after it lands (1.08) the bell tips back on its rim from 1.27 and the clapper lies out in front
until 2.45 (mark `open` 1.55). It is up again at 3.40.

## Other clips

| Clip | Length | What |
|---|---|---|
| `idle` | 4.0 loop | hanging, hands working against each other, fingers curl in turn, the bell stirs once a loop |
| `walk`, `run`, `walk_back`, `walk_left`, `walk_right` | 1.6 to 2.4 loop | drifting, the lip trails behind, the hands haul in turn |
| `sleep`, `wake` | 4.0 loop, 2.8 | set down on the floor; clapper swings twice, then it rises (`stroke1..3`) |
| `stagger`, `hit_light_front`, `hit_heavy_front` | 0.65 | the bell rings off tune |
| `kneel`, `rise` | 5.0 held, 1.7 | posture broken: on its rim, hands limp. The finisher starts here |
| `pinned` | 1.0 loop | finisher victim |
| `roar`, `phase2` | 2.4, 4.0 loop | three strokes, the crack opens; `phase2` keeps the leaf out |
| `death`, `death_full` | 0.9, 4.4 | falls, rocks, the clapper strikes once more and stops |

`stroke1..` are bell strokes. In `attack_toll*` they fall on the strikes.

## What the game still needs

- A row in `Mobs.luau` and `Bosses.luau`, a place, and lines in `MobClipIndex` and `MobRigIndex`.
- A ring from every strike: `Rules/Enemy` sends `wave` for the first blow only.
- Sound for `stroke1..`: `MobBeats` only beats for a body with `step1` in its walk and plays the toll at a `Heart` part.
- Blows that cannot be blocked, and the cues (glint, drum, shadow, rumble, ring).
- Hands move with `at` translation in the clips; `MobClip` and `MobBody` already read it.
- A boss does not move at `walk_back`, `walk_left` or `walk_right` today: `MobClip.names` picks them for duellists only.
