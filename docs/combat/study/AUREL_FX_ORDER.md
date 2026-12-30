# Aurel: effects and sound order (2026-12-30)

For the helper who owns Data/BossFx.luau (and the Aurel block of Data/BossSounds.luau).
Times are seconds from the start of the attack clip. Marks are in the clips (`MobClips/aurel*.luau`), so read them from there; the numbers below are the plan and the clip wins.
Directions are his: forward, right, left. Blade: 7 studs from the grip, weapon part `Weapon`.

## Look and sound, all attacks
- Phase 1 "the Measure": near silence and one clean line. Pale steel streak on the tip, thin, gone in 0.2 s. No bloom.
- Phase 2 "the Black Tide": near black ink blue with a thin cold teal edge. Black-core trail on the blade, smoke ribbons off shoulders and calves (0.6 to 1.2 s life), a dark pool about 6 studs across under his feet, 3 dark afterimages fading in 0.25 s whenever he travels more than 6 studs.
- Sound stages: warn = water drawn inward; release = metal scrape; travel = low rush; hit = sub thump and spray; phase 2 tail = drip and ring.
- Marks used: `glint1` (flash on the tip, parry cue), `flash1` (heavy cue), `scrape1` (sparks off the floor), `release`, `hit1..hit5`, `trail_on`/`trail_off`, `recover`, `vanish1`/`appear1` (he sinks into the floor / rises).
- WAKE (phase 2, measure2 only): at `wake1` a black copy of the blade path of the blow strikes again on the same floor shape and lands at `hit2`. It must read as water in the shape of the sword, over the whole floor shape, from `wake1 - 0.25` on.

Every attack but backwash ends with a hop back of 7 to 9 studs, about 0.4 s after its last hit and 0.34 s long: a little dust where he leaves and lands. The exact times are the last `moves` step of each row.

## Phase 1
| id | marks (s) | blade path | what should be seen |
|---|---|---|---|
| measure | glint1 .53, release .73, hit1 .83 | point drawn beside the right eye, one straight thrust, arm fully out | tip glint, one pale line from his back heel to the point, dust where the front foot lands |
| measure_delayed | glint1 .95, release 1.17, hit1 1.27 | same | same, the glint late |
| tides | release .68, hit1 .78, hit2 1.32, hit3 1.87 | low thrust; flat cut left to right; full spin turn into a thrust | a pale arc on the cut, a ring of dust on the spin |
| tides_delayed | release .68, hit1 .78, hit2 1.32, hit3 2.27 | same, third held | same, a faint creak of water while he holds |
| riposte | release .45, hit1 .55 | short draw, thrust | thin streak |
| breakwater | parry1 .08, release .50, hit1 .60 | rolls your blade off, thrust | parry glint, streak |
| ebb | release .90, hit1 1.02 | leaps back 15 studs to some 27 away, lands low, comes along the floor up to 30 studs | dust at the back landing, a long low streak and a floor line behind the point |
| spring_tide (NEW) | release .80, hit1 1.25 | leaps high (7 studs), turns over, comes down point first on one knee | crouch dust, streak down the fall, at hit1 a splash crown 6 studs |
| undertow | scrape1 .87, release .87, hit1 .97, hit2 1.55 | point scraped on the floor behind, rising cut with a full turn, falling thrust | sparks on the scrape, a tall arc upward, then one line down |
| backwash (NEW) | release .55, hit1 .62 | reverse grip, blind sweep all round behind him, hop 8 studs back | a flat ring-shaped cut, 10 studs, dust on the hop |
| highwater | flash1 .64, release .90, hit1 1.00 | blade straight up, falls to the floor | heavy flash, floor split line 12 x 4, spray |
| highwater_delayed | flash1 1.09, release 1.35, hit1 1.45 | same | same |

## Phase 2 (ids end in 2; the sound and effect tables strip the digit, except the new names)
| id | marks (s) | blade path | what should be seen |
|---|---|---|---|
| measure2 (wake) | glint1 .43, release .63, hit1 .73, wake1 1.03, hit2 1.28 | one handed thrust, left arm behind | black trail; then the black thrust again |
| feint2 | feint1, release 1.08, hit1 1.18 | half thrust, back, true thrust | black trail |
| tides2 | hit1 .65, hit2 1.07, hit3 1.50 | as tides, faster | black arcs |
| ebb2 | release .77, hit1 .88 | as ebb | floor line of black water that rises |
| undertow2 | hit1 .82, hit2 1.33 | as undertow | black water thrown upward |
| highwater2 | flash1 .47, release .73, hit1 .83 | as highwater, one hand | black wall falls |
| spring_tide2 (NEW) | release .68, hit1 1.10 | as spring_tide | black splash |
| tide_step2 (NEW) | vanish1 .45, appear1 .80, release .95, hit1 1.05 | sinks into a pool, rises behind you, cuts | pool at his feet shrinking with him; a second pool opening behind the target from .55 (5 studs) as the warning |
| highwater_double2 (NEW; resolves to highwater) | flash1 .64, release .90, hit1 1.05, hit2 1.95 | hops, drives the blade into the floor both hands, wrenches it, drives it again | black water bursting at the point; two rings run out to 36 studs from the blade (jump each) |
| riposte2, breakwater2 | as riposte, breakwater | | black trail |

Phase change `roar2` keeps its marks (crown1, lay1, burst1, roar1, release): at burst1 black water spreads to radius 20 and rises round him.

## Needed so that the tests pass
BossSounds (warns) and BossFx (attacks) need entries for the new names: `spring_tide`, `backwash`, `tide_step`. (`spring_tide2`, `tide_step2`, `measure2` and the rest resolve by dropping the digit.) Warn answers: spring_tide = dodge, backwash = dodge, tide_step = dodge.
