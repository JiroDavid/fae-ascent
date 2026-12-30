# The Assayer: timing

Clips: `src/shared/Data/MobClips/assayer.luau` and `assayer_witness.luau`, written by `art/mobs/clips_assayer.py`. Rigs:
`MobRigs/assayer.luau` (`stand` 7.5) and `MobRigs/assayer_witness.luau`. The server fight is built from these tables. All
times are seconds from the start of the clip, all clips 60 fps. It can be fought in the lab (`lab/server/Assayer.server.luau`). Rows: `Data/BossFights` (reach, damage, cooldowns),
`Mobs`, `Bosses`, `Loot`, `Creatures`, `Rules/Balance`; its test is `tests/assayer.spec.luau`.

## Attacks, seated (phase 1)

"Warn" is the mark `release`: nothing dangerous happens before it. "Open" is from `recover` to the end.

| Attack | Warning you see | Warn | Strikes | Length | Open | Answer |
|---|---|---|---|---|---|---|
| `attack_pan_drop` | gold pan climbs high, beam steep; mark `shadow` 0.45 | 1.10 | 1.32 | 3.00 | 1.55 | get out |
| `attack_sweep` | beam level and low, drawn far to its right, torso wound | 1.20 | 1.48 | 3.20 | 1.45 | jump |
| `attack_counterweight` | a pan drawn high behind its shoulder; mark `glint` 0.50 | 0.78 | 0.98 | 2.40 | 1.25 | parry |
| `attack_coins` | gold pan raised high and tipped, shaken; mark `rattle` 1.05 | 1.00 | 1.45, 1.85, 2.25 | 3.20 | 0.90 | leave that half |
| `attack_verdict` | the empty hand straight up, open; `bell` 0.40 | 1.30 | while held, `guard_on` 1.30 to `guard_off` 2.70; `hit1` 2.70 | 3.80 | 0.90 | do not attack |
| `attack_court` | hand over its eyes, beam laid low; `lamps_out` 0.35 | 1.15 | `watch_on` 1.15 to `watch_off` 3.10; `hit1` 3.10 | 4.20 | 1.00 | stand still |

## Attacks, standing (phase 2)

| Attack | Warning you see | Warn | Strikes | Length | Open | Answer |
|---|---|---|---|---|---|---|
| `attack_pan_drop2` | the whole beam up over its head | 1.15 | 1.40 | 3.00 | 1.45 | get out |
| `attack_sweep2` | beam drawn back like a scythe, torso wound | 1.25 | 1.52 | 3.20 | 1.35 | jump |
| `attack_counterweight2` | beam end on over the shoulder, pan far behind; `glint` 0.55 | 0.87 | 1.08 | 2.50 | 1.25 | parry |
| `attack_coins2` | gold held high over the hall; `rattle` 1.10 | 1.05 | 1.50, 1.92, 2.33 | 3.20 | 0.80 | leave that half |
| `attack_verdict2` | open hand high above the hood; `bell` 0.40 | 1.30 | `guard_on` 1.30 to `guard_off` 2.70 | 3.80 | 0.90 | do not attack |
| `attack_court2` | bent over, hand over its eyes, a pan on the floor; `lamps_out` 0.35 | 1.20 | `watch_on` 1.20 to `watch_off` 3.15 | 4.20 | 0.95 | stand still |

## Other clips

| Clip | Length | What |
|---|---|---|
| `sleep`, `wake` | 5.0 loop, 3.2 | head bowed; dust, head up, the beam lifts and drops level (`stroke1` 2.55) |
| `idle` | 6.0 loop | seated, the beam breathing |
| `walk` | 6.0 loop | the same as `idle`: it never walks, the game asks for the clip |
| `roar` | 2.4 | a toll, `stroke1` 1.30 |
| `roar2` | 4.8, own | phase change. Grit 0.30, pushes up slowly to 2.75, surges upright by 3.45 (`stroke1`), settles 4.45 |
| `phase2` | 4.0 loop | laid over `idle` and every clip without `own`: hips, legs, robe, right arm, beam |
| `kneel`, `rise`, `pinned` | 5.0 held, 1.7, 1.0 loop | posture broken and finisher victim, seated |
| `kneel2`, `rise2`, `pinned2` | 5.0 held, 1.7, 1.0 loop, own | the same on its feet: down on one knee (`fall` 0.80) |
| `death`, `death_full` | 0.9, 4.4 | seated: the balance comes level |
| `death2`, `death_full2` | 0.9, 4.4, own | the same from standing |

## Witnesses

One clip file for all six; each shows its own thing and hides the other five.

| Clip | Length | Warn | Strikes | What |
|---|---|---|---|---|
| `sleep`, `idle` | 4.0, 8.0 loops | | | still; in `idle` the head turns |
| `wake` | 2.6 | | | rocks and steps down from the wall (`step1`, `step2`) |
| `walk` | 1.5 loop | | | rocks over the edges of its base, `stride` 3.2 |
| `attack_smash` | 2.3 | 0.95 | 1.12 | the thing over its head and down |
| `attack_sweep` | 2.3 | 0.88 | 1.08 | winds round, arms level, turns through you |
| `stagger` | 0.7 | | | |
| `death`, `death_full` | 0.9, 2.2 | | | it breaks: topples, the head rolls off, the thing falls |

The cracked Witness is `assayer_witness_cracked`: a second set of meshes and maps on the same rig and clips. The game
swaps the meshes. It has no rig file and is not in `MobKinds`.

## Effects

| What | Where | When |
|---|---|---|
| dust | lap and feet of the judge, base of a Witness | marks `dust1` to `dust6` |
| falling stones | parts `Rubble1`, `Rubble2`, `Rubble3` (they are moved by the clips) | `roar2`, `kneel2`, `death2`, `death_full2` |
| glint | the gold pan (`PanR`) or the pan that swings (`PanL`) | mark `glint` |
| shadow | the floor under `PanR` | mark `shadow` |

`Skirt` (the standing robe) and `Rubble1` to `3` rest under the floor until a clip brings them up. The hall needs a solid
floor, and a lock-on or hit test must not use them.

## The fight as built

- It never moves or turns. Every shape lies in front of it; the hall has a wall behind the throne.
- Nobody gets beside or behind the throne: `closed` in its row makes the server put one unseen solid block there, from its
  step to the edge of the arena (`Rules/BossKeep`, test `tests/seat.spec.luau`).
- Verdict and Blind Court forbid striking (`guard_on` to `guard_off`) or moving (`watch_on` to `watch_off`, a quarter of a
  second of grace, 2.5 studs of drift). Whoever does gets a mark at his feet and at `hit1` loses 40 percent of his whole
  health unless he rolls (`Rules/BossLaw`). Verdict and Court have no floor warning.
- Each Verdict calls one Witness, two at most at a time (the number is chosen here, the design gives none). From half
  health the one that comes is cracked. Witnesses have a third attack, `attack_jab` (1.8 s, warn 0.55, strike 0.72).
- Health 24600, damage 95 (docs/combat/BALANCE.md): in `tools/boss_sim` an average player wins 42 percent of first tries, a careful one over 90.

## What the game still needs

- The uploads: `Data/Creatures` has 0 for every id of the three models.
- Not built: rules shown harmlessly before the fight and carved over the door, two rules at once beyond Verdict leading
  into Court, pushing a cracked Witness into a pan to drop the Assayer, the Essence's effect, the Honest Weight charm, a
  place on the map.
- The standing clips move the hips by the joint `Root`, not by the clip's root track, so that `phase2` can carry them over
  the seated `idle`.
