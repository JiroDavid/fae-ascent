# Difficulty at real levels

Every enemy against the player it is made for: his level, the weapon he has by then (`Balance.TARGETS`) and the best
armour of that level. Calculated on 2026-12-30 from the tables of the game by `lune run tools/difficulty_report.luau`;
`tests/difficulty.spec.luau` keeps the bands. Nobody has played these numbers yet.

## The bands

| | Boss | Tough enemy | Common enemy |
|---|---|---|---|
| Ordinary blows | he survives 4 to 6 | 4 to 8 fell him | 4 to 8 fell him |
| Heaviest blow | he survives 2 or 3 | never two | never two |
| One whole attack, every blow of it taken | under 75% of his health | - | - |
| Seconds until it falls | 90 to 180, the first boss 60 to 100 | 6 to 10 | 2 to 5 |

Seconds are for one player who really strikes half of the time (`Balance.CONTACT`, 42% against the Antler King, Vaelith
and the Assayer). A party boss is measured with the players it is made for.

> 2026-12-31: the boss rules and numbers changed again, see NIGHT_RULES.md. The boss table below is the older state.

## Bosses, before and after

In the order he meets them. Blows are those he survives from full health, ordinary / heaviest. First try and tries are
those of the average player of `tools/boss_sim.luau`, who dodges three quarters of what he tries and drinks two salves;
the Witch and the Golem are from `docs/BALANCE.md`.

| Boss | Players | Level | Health | Damage | Blows survived | Seconds | Time to strike | Health from salves | First try | Tries |
|---|---|---|---|---|---|---|---|---|---|---|
| Hesta Koll | 1 | 8 | 8800 -> 7800 | 29 -> 57 | 9 / 5 -> 4 / 2 | 90 -> 80 | 75% | 27% | 93% -> 61% | 1.6 |
| The Bramble Witch | 1 | 9 | 12900 -> 12600 | 49 -> 54 | 5 / 3 -> 4 / 2 | 102 -> 99 | 58% | - | 69% -> 71% | 1.5 |
| The Thorn Golem | 1 | 10 | 26600 -> 24300 | 60 -> 54 | 3 / 1 -> 4 / 2 | 191 -> 174 | 54% | - | 38% -> 56% | 1.7 |
| Slagback | 1 | 8 -> 11 | 8800 -> 15100 | 26 -> 64 | 10 / 7 -> 5 / 3 | 90 -> 104 | 70% | 24% | 92% -> 35% | 2.4 |
| The Drowned Toll | 1 | 10 -> 12 | 15700 -> 17100 | 30 -> 72 | 9 / 5 -> 4 / 2 | 112 -> 114 | 69% | 23% | 84% -> 44% | 2.1 |
| The Antler King | 1 | 12 -> 13 | 16300 -> 16600 | 26 -> 74 | 14 / 9 -> 5 / 3 | 130 -> 124 | 66% | 22% | 98% -> 32% | 2.4 |
| The Red Cradle | 2 | 14 | 23500 -> 29300 | 49 -> 88 | 7 / 4 -> 4 / 2 | 133 -> 166 | 72% | 8% | 100% -> 100% | 1.0 |
| Vaelith | 1 | 16 -> 15 | 25600 -> 20300 | 24 -> 69 | 19 / 10 -> 6 / 3 | 171 -> 140 | 62% | 21% | 99% -> 33% | 2.2 |
| The Assayer | 1 | 16 | 24000 -> 24600 | 35 -> 95 | 11 / 7 -> 4 / 2 | 160 -> 165 | 61% | 18% | 97% -> 42% | 2.0 |
| Aurel | 1 | 17 | 32800 -> 18200 | 19 -> 78 | 28 / 14 -> 6 / 3 | 179 -> 99 | 69% | 24% | 100% -> 22% | 2.8 |
| The Silk Matron | 4 | 18 | 37500 -> 38400 | 60 -> 106 | 7 / 4 -> 4 / 2 | 162 -> 166 | 68% | 13% | 97% -> 98% | 1.0 |
| The Dust Heir | 4 | 20 | 43300 -> 42400 | 42 -> 108 | 16 / 9 -> 6 / 3 | 178 -> 174 | 63% | 16% | 98% -> 42% | 1.9 |

What was wrong: the rows had been set for a player without armour and against a simulation that forgot the 1% of health
that comes back every second, so at the right level Aurel needed 29 ordinary blows to win and the Antler King 15.

A practised player (`expert`) wins nearly every one of them the first time. The Dust Heir alone, without his three
friends, takes him about two tries.

## Bosses for a party

| Boss | Made for | 1 player | 2 players | 4 players |
|---|---|---|---|---|
| The Red Cradle | 2 | 174 s, 79% first try | 166 s, 100% first try | 161 s, 100% first try |
| The Silk Matron | 4 | 204 s, 19% first try | 179 s, 72% first try | 166 s, 98% first try |
| The Dust Heir | 4 | 214 s, 0% first try | 187 s, 0% first try | 174 s, 42% first try |

Marked by `party` in `Data/BossFights`; the line under the name says it when the boss wakes ("the Last of His Line, a
fight for four"). Health grows with every player after the first (`per`), so nobody is a burden. The simulation leaves
out what the Cradle and the Matron call to help them, so both are harder than it says. Even so the Cradle is the easy
one of the three: its damage is at the top of the band, and more would need faster attacks.

## Ordinary enemies, before and after

| Enemy | Level | Health | Damage | Seconds | Ordinary blows that fell him |
|---|---|---|---|---|---|
| mire_slime | 1 | 127 | 8 -> 13 | 3.0 | 13 -> 8 |
| mire_slime_big | 1 | 127 | 8 -> 13 | 3.0 | 13 -> 8 |
| slime | 1 | 127 | 8 -> 13 | 3.0 | 9 -> 8 |
| boar | 3 | 400 | 19 -> 20 | 7.0 | 7 |
| bristle_boar | 3 | 400 | 19 -> 20 | 7.0 | 7 |
| briar_lurker | 4 | 280 | 16 -> 22 | 4.0 | 10 -> 7 |
| spitter | 4 | 280 | 16 -> 22 | 4.0 | 10 -> 7 |
| bandit | 6 | 760 -> 620 | 19 -> 26 | 9.7 -> 8.0 | 10 -> 8 |
| ridge_wolf | 6 | 480 -> 390 | 18 -> 24 | 6.2 -> 5.0 | 11 -> 8 |
| road_bowman | 6 | 620 -> 550 | 16 -> 37 | 8.0 -> 7.1 | 15 -> 7 |
| road_cutter | 6 | 860 -> 620 | 18 -> 24 | 11.0 -> 8.0 | 10 -> 8 |
| silk_grub | 6 | 230 | 10 -> 24 | 3.0 | 19 -> 8 |
| wolf | 6 | 480 -> 390 | 18 -> 24 | 6.2 -> 5.0 | 7 -> 6 |
| band_captain | 8 | 1950 -> 970 | 26 -> 29 | 20.0 -> 10.0 | 8 -> 7 |
| cloister_oni | 8 | 1350 -> 880 | 23 -> 24 | 13.9 -> 9.0 | 7 |
| needle_drone | 8 | 900 -> 780 | 19 -> 35 | 9.2 -> 8.0 | 12 -> 7 |
| oni | 8 | 1350 -> 880 | 23 -> 24 | 13.9 -> 9.0 | 7 |
| redroot_boar | 8 | 1000 -> 780 | 23 -> 38 | 10.3 -> 8.0 | 11 -> 7 |
| swallowed_bandit | 8 | 1500 -> 880 | 24 -> 27 | 15.4 -> 9.0 | 8 -> 7 |
| wendigo | 8 | 1700 -> 970 | 26 -> 40 | 17.4 -> 10.0 | 7 -> 8 |
| redroot_growth | 14 | 400 | 22 -> 49 | 3.0 | 17 -> 8 |
| assayer_witness | 16 | 1500 | 20 -> 65 | 8.9 | 21 -> 7 |
| assayer_witness_cracked | 16 | 1500 | 20 -> 65 | 8.9 | 21 -> 7 |

They fall faster but pay the same experience, and walking takes most of the time, so level 10 comes after 40 minutes
instead of 41. Oni and wendigos pay a little less coin (13 and 16, before 15 and 20).

## When each boss is met: a proposal

The order of the first table, one boss a level: Hesta 8, Bramble Witch 9, Thorn Golem 10, Slagback 11, Drowned Toll 12,
Antler King 13, Red Cradle 14, Vaelith 15, Assayer 16, Aurel 17, Silk Matron 18, Dust Heir 20. The numbers above are set for
these levels, and nothing is tied to a floor. To move a boss: change its level in `Balance.TARGETS` and
`Data/BossFights`, run the report, and set health and damage until the spec is green.
