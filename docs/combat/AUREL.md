# Aurel, the Tide Steward: the fight as built

Model `art/mobs/aurel.py` (seat `aurel_seat.py`), rig `Data/MobRigs/aurel.luau`, clips `Data/MobClips/aurel*.luau` written
by `art/mobs/clips_aurel.py`, rows in `Data/BossFights.luau`. Times in seconds, lengths in studs. Rebuilt 2026-12-30 by
`study/HUMANOID.md` sections 4 and 5. Filmed once in Studio that day (phase 1, before the hops back were added); the
rest has not been seen in Studio.

He does not stand: each blow carries him in, a moment later he hops out to about 13 studs, circles (`hold` 14) and
comes again. Ebb leaps 15 back and dashes up to 30 (the long dash). Openers are mostly strings, a single blow that lands goes on into one half the time, and the second and third blows hurt 45% as much. Forward travel is drawn long and shortened by the server to where the target is (`reach`). Answers are the
letters of Rules/BossFight (P parry, B block, D roll, J jump).

**The reach gate** (`art/mobs/reach.py`, any rig can use it): on every hit frame of the blade and the 6 frames after it,
shoulder to wrist is at least 97% of the whole arm, else `clips_aurel.py` writes nothing; `tests/aurel.spec.luau` checks
the same. A key asks for it with `full=(1,)`. Before: measure 85%, tides 87/93/85%, ebb 82%, undertow 94%, high water 70%,
riposte and breakwater 85%.

## Phase 1: the Measure

| Attack | id | Length | Release | Strikes | Forward / back studs | Answer | Arm on the blade's hits |
|---|---|---|---|---|---|---|---|
| Measure: one thrust | `measure` | 1.98 | 0.73 | 0.83 | 9 / 9 | PBD | 100% |
| Measure, held | `measure_delayed` | 2.42 | 1.17 | 1.27 | 9 / 9 | PBD | 100% |
| Three Tides: thrust, cut, full turn into thrust | `tides` | 3.03 | 0.68 | 0.78, 1.32, 1.87 | 11 / 9 | PBD, PBD, PBD | 99% |
| Three Tides, late third | `tides_delayed` | 3.43 | 0.68 | 0.78, 1.32, 2.27 | 11 / 9 | PBD, PBD, PBD | 99% |
| Ebb: leap back, long lunge | `ebb` | 2.35 | 0.9 | 1.02 | 30 / 24 | pbD | 100% |
| Spring Tide: leap, turn in the air, down point first (closer) | `spring_tide` | 2.40 | 0.8 | 1.25 | 28 / 9 | D | 100% |
| Undertow: scrape, rising turn, falling thrust | `undertow` | 2.58 | 0.867 | 0.967, 1.55 | 9 / 9 | PBD, PBD | 100% |
| Backwash: blind turn all round | `backwash` | 1.50 | 0.55 | 0.617 | 0 / 8 | BD | 100% |
| High Water | `highwater` | 2.45 | 0.9 | 1.0 | 5 / 9 | D | 100% |
| High Water, held | `highwater_delayed` | 2.90 | 1.35 | 1.45 | 5 / 9 | D | 100% |
| Breakwater (guard answer) | `breakwater` | 1.60 | 0.5 | 0.6 | 4.5 / 7 | PBD | 100% |
| Riposte (after a parry) | `riposte` | 1.45 | 0.45 | 0.55 | 4.5 / 7 | PBD | 100% |

## Phase 2 (50%): the Black Tide, one hand

On `measure2` a black copy of the blow strikes the same floor 0.55 s later (marks `wake1`, `hit2`).

| Attack | id | Length | Release | Strikes | Forward / back studs | Answer | Arm on the blade's hits |
|---|---|---|---|---|---|---|---|
| Measure + black water repeat | `measure2` | 2.28 | 0.633 | 0.733, 1.283 | 9 / 9 | PBD, PBD | 100% |
| Feint | `feint2` | 2.13 | 1.083 | 1.183 | 9 / 9 | PBD | 100% |
| Three Tides | `tides2` | 2.48 | 0.55 | 0.65, 1.067, 1.5 | 11 / 9 | PBD, PBD, PBD | 98% |
| Ebb | `ebb2` | 2.00 | 0.767 | 0.883 | 30 / 24 | pbD | 100% |
| Undertow | `undertow2` | 2.33 | 0.717 | 0.817, 1.333 | 9 / 9 | PBD, PBD | 100% |
| Spring Tide | `spring_tide2` | 2.12 | 0.683 | 1.1 | 28 / 9 | D | 100% |
| Tide Step: sinks, rises behind you | `tide_step2` | 2.05 | 0.95 | 1.05 | 0 / 9 | PBD | 100% |
| Backwash | `backwash2` | 1.57 | 0.483 | 0.55 | 0 / 8 | BD | 100% |
| High Water, one hand | `highwater2` | 2.02 | 0.733 | 0.833 | 5 / 9 | D | 100% |
| Flood Line: stab the floor, two rings | `highwater_double2` | 2.95 | 0.9 | 1.05, 1.95 | 0 / 9 | DJ, DJ | 100% |
| Breakwater | `breakwater2` | 1.48 | 0.5 | 0.6 | 4.5 / 7 | PBD | 100% |
| Riposte | `riposte2` | 1.45 | 0.45 | 0.55 | 4.5 / 7 | PBD | 100% |

## Server travel

The `moves` of each row are the `travel` of its clip (`art/mobs/work/aurel_clips.json`), a test holds them together.
`backstep` needs 5 studs back.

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
- `parry2` and `idle2` are chosen by the phase's `swap`.

