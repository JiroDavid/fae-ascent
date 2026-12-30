# The Silk Matron: timing

Clips: `src/shared/Data/MobClips/silk_matron.luau` and `_2`, written by `art/mobs/clips_silk_matron.py`. Rig:
`MobRigs/silk_matron.luau`, `stand` 5.0. The server fight is built from this table. All times are seconds from the start
of the clip, all lengths studs, all clips 60 fps. Nothing here is wired into the game yet.

A queen who cannot leave: the back half is tons that drag and lag, the front half is fast and exact, the feelers never
stop. Made for 3 to 5 players.

## Attacks

"Warn" is the time until the fast part (`release`). "Strikes" are the marks `hit1..`, the server hurts on these.
"Open" is from `recover` to the end of the clip. Reach is measured from the middle of the body; "left" is her left.

| Attack | Warning read | Warn | Strikes | Length | Recovery after last strike | Open | Reach and area | Parry | Block | Dodge (roll) | Jump |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `attack_stab` | one blade straight up above the feelers, chest turned away | 0.62 (glint 0.33) | 0.72 | 2.20 | 1.48 | 0.65 | circle 17 ahead, radius 3.5 | yes | yes | yes | no |
| `attack_feint` (feint) | the left blade goes up and comes down harmless, then the right goes up | 1.12 (fake ends 0.86) | 1.22 | 2.70 | 1.48 | 0.70 | circle 17 ahead, radius 3.5 | yes | yes | yes | no |
| `attack_silk` | head low and forward, blades flat and wide on the floor | 0.95 | 1.05 | 2.60 | 1.55 | 0.85 | strip 45 long, half width 2, pulls one player | no | no | yes, or another player cuts the thread | no |
| `attack_dust` | chest reared, blades flared out level, wings shivering | 1.25 | 1.37, 1.95, 2.50 | 3.20 | 0.70 | 0.90 | rings of radius 8 round players, lands three times | no | no | stand between the rings | no |
| `attack_eggs` (delayed) | tail curled up over her back, chest ducked, held | 1.30 (up at 0.70) | 1.42 | 3.30 | 1.88 | 0.85 | circle 18 behind, radius 6, then grubs hatch there | no | no | out | no |
| `attack_shriek` | feelers straight up, blades crossed over the chest | 0.85 | 0.95 | 2.50 | 1.55 | 0.75 | wave speed 26, reach 45; radius 14 at the strike | no | no | through the wave | yes |
| `attack_roll` | her right legs fold, she leans away onto them, the two left legs off the floor, held dead still 0.85 to 1.15 | 1.15 | 1.27 | 3.40 | 2.13 | 1.05 | her left flank: centre 9 left and 8 behind, radius 9 | no | no | out | no |

Parry, block, dodge and jump are what the design asks (CREATURES.md, answers). Today every weapon guards everything.

The feelers lead every warning. Turning them at the chosen player is client code that does not exist yet.

## For the Mobs.luau rows (proposals, not balanced)

| Attack | style | track | from to | cooldown | damage | blow | other |
|---|---|---|---|---|---|---|---|
| stab | melee | 0.45 | 8 to 20 | 3 | 1.0 | light | `plain` |
| feint | melee | 0.90, `late` | 8 to 20 | 7 | 1.3 | heavy | second aim at 0.86 if the server can |
| silk | ranged | 0.80 | 14 to 45 | 9 | 0.6 | light | pull, needs new server code |
| dust | cast | 0.50 | 0 to 45 | 14 | 0.9 | light | `zones` at players, hits 1.37, 1.95, 2.50 |
| eggs | cast | 0.30 | behind her | 16 | 1.4 | heavy | `call` grubs, `knock` |
| shriek | cast | 0.40 | 0 to 45 | 12 | 1.0 | light | `wave = { speed = 26, reach = 45 }` |
| roll | melee | 0.30 | left flank | 9 | 1.6 | heavy | `knock`, `armour` |

The shapes of `Mobs.luau` only have `ahead`. The roll needs a side offset, the eggs a negative `ahead`.

Body: `stand` 5.0, radius 6, height 22, width 25, length 31. Turn 30 degrees a second. She never travels in an attack.
Phases: 1 is stab, feint, silk, eggs, shriek; 2 (55%) opens with `roar2` and adds dust and roll; 3 (20%) opens with
`roar3`. `wake` 3.0, `roar` 3.2, `fall` 5.0.

## Other clips

| Clip | Length | What |
|---|---|---|
| `sleep`, `wake` | 6.0 loop, 3.0 | folded over her brood; feelers, head, then the weight |
| `roar` | 3.2 | rears with both blades out, screams (`cry1` 1.05) |
| `idle` | 8.0 loop | weight shifts leg to leg, abdomen sways, feelers taste the air in turn, one peck, blades and legs reset |
| `walk`, `walk_back` | 3.6 and 4.0 loop, stride 6.0 and 4.4 | the blades take hold and pull, the abdomen is dragged |
| `turn_left`, `turn_right` | 2.4 loop | drawn for 30 degrees a second, chest first, tail last |
| `alert` | 2.2 | notice: feelers, then head, then she rears with blades opened |
| `flinch` | 0.45 | small jerk |
| `kneel` | 5.0, held | posture broken: blades skid out, mask on the floor at 0.46, breathing |
| `rise` | 1.6 | |
| `pinned` | 1.6 loop | finisher victim; heaves twice, scrabbles for a hold, abdomen thrashes |
| `roar2` | 3.2 | pulls until the three stays tear (`tear1..3` at 1.07, 1.78, 2.00), then rears |
| `roar3` | 3.2 | draws herself round the last cocoon |
| `phase2`, `phase3` | loop | only the stays (slack) and the orchard tree |
| `death`, `death_full` | 0.9, 5.0 | front collapses; the long one reaches for the tree first |

## Code the game still needs

`CombatMeshes`, a `Mobs.luau` and a `Bosses.luau` row (the indexes load her already, through `Data/MobKinds`). `MobClip.names` asks for
`walk_back` only for duellists and never for `turn_left` or `turn_right`. The silk thread, the dust, the grubs and the
cocoon are effects or helpers that do not exist.

## Commands

    python3 art/mobs/clips_silk_matron.py                  writes the clips and prints the measurements
    python3 art/mobs/clips_silk_matron.py --film [clip]    strips in art/mobs/renders/silk_matron_<clip>.jpg
    python3 art/mobs/clips_silk_matron.py --film --black   all warnings in black, silk_matron_warnings.jpg
