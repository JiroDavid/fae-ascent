# The Antler King - movement and timing

Boss 6 of CREATURES.md. Clips: `art/mobs/clips_antler_king.py` (the timing table `ATTACKS` is in that file and nowhere else),
built with `python3 art/mobs/king.py`, drawn with `python3 art/mobs/king_film.py` into `art/out/review/creatures/antler_king_anim/`.
The fight itself is not wired up: no row in Mobs.luau or Bosses.luau yet.

## Attacks

Times in seconds from the start of the clip, reach and arc in studs and degrees. Warn is the time to the release.

| Attack | Phase | Warn | Strikes | Length | Recovery | Reach | Arc | Parry | Block | Dodge | Jump |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Crown Sweep (`attack_sweep`) | 1 | 0.80 | 0.90 | 2.40 | 1.50 | 14 | 160 | no | no | roll back out of reach | yes |
| False Crown (`attack_feint`) | 1 | 1.00 | 1.10 | 2.52 | 1.42 | 14 | 160 | yes, on the second swing | yes, the second swing | roll on the second swing | yes |
| Rear (`attack_rear`) | 1 | 1.00 | 1.10, 1.75 | 2.95 | 1.20 | 11.5 | 75 | yes, both hooves | yes | out, sideways or back | no |
| Back Kick (`attack_kick`) | 1 | 0.55 | 0.63 | 1.90 | 1.27 | 13 | 70 | yes | yes | roll aside | no |
| Root Call (`attack_roots`) | 1 | 0.95 | 1.10, 1.80 | 3.20 | 1.40 | 20 | 360 | no | no | step into the gap between the rings | yes, over a ring |
| Charge (`attack_charge`) | 1 | 1.00 | runs 1.05-2.20 | 3.60 | 1.20 | 56 | lane 7 wide | no | no | dodge sideways | no |
| Leap (`attack_leap`) | 1 | 0.85 | 1.55 | 3.10 | 1.55 | 10 | 360 | no | no | roll off the landing | yes, the ring that runs out |
| Charge, turning once (`attack_charge_turn`) | 2 | 0.90 | runs 0.95-3.70 | 5.00 | 1.10 | 56 | lane 7 wide | no | no | dodge sideways, twice | no |
| Broken Crown (`attack_thrash`) | 2 | 0.62 | 0.72, 1.55 | 2.90 | 1.35 | 14 | 160 | yes, both | yes | roll back, the second comes late | yes |

Tells: the crown drops to one side (Sweep), a swing that stops in front and goes back (False Crown), he stands up and stays up
(Rear, the delayed one), he looks over his shoulder (Back Kick), chin up and then the crown into the earth (Root Call), he paws
(Charge), he sinks to the belly (Leap).

## Other clips

| Clip | Length | Note |
|---|---|---|
| idle | 7.0 loop | breathing, weight from side to side, looks for the player, cocks and snaps the crown once, paws once |
| walk | 1.2 loop, stride 5.0 | four beats, about 4.2 studs a second |
| run | 0.73 loop, stride 7.6 | trot, about 10.4 studs a second |
| turn_left, turn_right | 1.6 loop | drawn for 40 degrees a second |
| sleep, wake, alert | 6.0, 3.5, 1.8 | wake ends in the bellow |
| flinch, stagger | 0.4, 0.8 | |
| kneel, pinned, rise | 4.5, 2.0 loop, 0.6 | posture broken: front knees and crown on the ground; pinned is the finisher victim |
| roar, roar2 | 2.6, 3.1 | roar2: the phase change, mark `shed` at 1.45 for the antler coming off |
| death, death_full | 2.2, 5.0 | onto his knees, then over onto the long antler |

## For whoever wires the fight

- `python3 art/mobs/king.py --rows` prints the attacks in the shape Mobs.luau takes. Damage, cooldown and weight there are
  first guesses and have to be set against BALANCE.md.
- Phase 1 uses sweep, feint, rear, kick, roots, charge, leap; phase 2 (50%) adds thrash and swaps charge for charge_turn.
- Boss entry: wake 3.5, roar 3.1 (`roar2` for phase 2), fall 5.0.
- The server does not turn him during a charge, does not ask for the turn clips, and has no broken-off antler. See the
  clip names: these three need code.
