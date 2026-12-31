# Fight rules of 2026-12-31: what changed, every number before and after

Nothing here was seen in Studio. It is checked by `lune run tests/run.luau` (1287 passed, 0 failed) and by the two simulators.

## Rules
| Rule | How it works now | Where |
|---|---|---|
| Finisher | Only a boss that is down (`Enemy.canFinish`), only for who took part, only with E (pad Y, or the on screen diamond), within `Finisher.REACH` 9 studs plus its radius. While the prompt shows E is the finisher, not the ability. Left click never starts one. Ordinary enemies have none | Finishers, FinisherService, Combat.client |
| Knockdown | 3 perfect guards in a row by one player. Damage, stun, aimed shots, breaking a duel guard and slack hands no longer bring a boss down | `Enemy.parried`, `Enemy.hit` |
| Reset | A blow that gets through (any enemy, hazards too, also when a shield soaks it) resets that player's count. Roll, jump, ordinary block do not | MobService `wound` |
| Co-op | Each player counts his own three. One player being hit does not touch the others. When the boss goes down all counts start again | `Brain.parries` |
| Count on screen | Three small diamonds under the boss bar, your own count, gold when filled | BossBar, BossFeed (`Parry<UserId>`) |
| Down time | `max(row.kneel, 5)` s | `Enemy.DOWN_LEAST` |
| Finisher damage | 12% of full health, one per knockdown | `Finisher.BOSS` |
| Zero health | Kneels beaten, cannot act or be hit, adds and hazards are cleared, nobody leaving resets it. E finishes. Nobody presses within 12 s: it falls by itself and pays as usual (waits up to 8 s more for a finisher under way) | `Enemy.beat`, MobService `beat` |
| Left click spam | The 5th swing without a gap is turned aside (gap 1.4 s, longer for a slow weapon), and every one for 1.2 s after (longer with the gap). The boss gives 6 studs and answers with its quickest blow (riposte where it has one). Not while down or baring itself. Skills, shots and burns are not counted | `Enemy.wards`, `MobService.deflect` |
| Guard against a boss | A blocked blow costs half of what the weapon lets through | `BossFight.CHIP` 0.5 |
| Healing in a fight | 0.5% a second (was the engine's 1%). Ordinary enemies unchanged | `BossFight.MEND`, MobService `mends` |
| Second wind | At each change of phase, everybody still standing in the fight gets back the row's `wind` share of health (table below) | `BossFight.WIND`, MobService `command` |
| Ground shapes | Only big (circle 7+, cone 14+ or half 120+, strip 24+ long or 5+ half wide, 3+ lanes), rings, waves, zones and unparryable blows. All enemies | `BossFight.marked`, MobWarn |
| Unparryable | Large black diamond with a red rim and a second ring, for the whole attack, also where the diamond was hidden | MobWarn |

## Parryable blows added (P)
Drowned Toll: both crushes, the three stamps, the floor sweep (both fists together, the clap and the toll stay unparryable).
Red Cradle: trap, pendulum. Assayer: both pans and both beams. Slagback: tail club (both), roll. Silk Matron: roll.
The Antler King, Vaelith, Aurel, Dust Heir, Hesta, Witch and Golem already had enough. A giant's knockdown reuses its kneel clip
(the Toll's hands also go slack). Whether each one comes down to the player's height is not verified.

## Pressure
| Value | Before | After |
|---|---|---|
| Pause after an attack and rests (rows) | 1.0 | 0.6 (`PACE`); Hesta 0.8, Silk Matron 0.75, Aurel 0.9, Red Cradle 0.35 |
| Follow-up chance (rows) | as written | x1.4, at most 0.95 |
| Delayed attacks picked | x1 | x1.6 (`MIXUP`) |
| Witch breath per phase | 0.6/0.6, 0.35/0.5 | 0.36/0.36, 0.21/0.3 |
| Golem breath per phase | 0.8/0.6, 0.6/0.6, 0.4/0.5 | 0.48/0.36, 0.36/0.36, 0.24/0.3 |

Wind-ups are untouched; a test holds every blow of a row to 0.35 s or more and to at least one answer.

## Bosses (final, after the two reviews)
Blows = survived from full health, ordinary / heaviest (1 means the second kills). Wind = the second wind at each change
of phase, share of health (`BossFight.WIND` is 0, a row says its own: `wind` in Data/BossFights or Data/Bosses). Win =
simulated seconds of a fight won by `first` at the party size. Tries: 600 runs, `first` learns a little with each try.

| Boss | Party | Health | Damage | Wind | Pace | Blows | Win s | Tries first | careful | average | Left click wins |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Hesta Koll | 1 | 5800 | 93 | 0 | 0.8 | 2/1 | 85 | 3.7 | 2.2 | 5.9 | 0% |
| Bramble Witch | 1 | 11500 | 100 | 0.3 | - | 2/1 | 102 | 5.1 | 2.3 | 10.2 | 0% |
| Thorn Golem | 1 | 20000 | 108 | 0.45 | - | 2/1 | 144 | 4.0 | 1.9 | 7.4 | 0% |
| Slagback | 1 | 7900 | 119 | 0.35 | 0.6 | 2/2 | 93 | 4.8 | 2.4 | 9.0 | 0% |
| Drowned Toll | 1 | 12000 | 121 | 0 | 0.6 | 2/1 | 139 | 4.9 | 2.2 | 10.4 | 0% |
| Antler King | 1 | 7400 | 134 | 0.5 | 0.6 | 2/2 | 82 | 4.9 | 2.4 | 9.5 | 0% |
| Red Cradle | 2 | 18800 | 225 | 0 | 0.35 | 1/1 | 140 | 4.1 | 1.9 | 8.5 | 0% |
| Vaelith | 1 | 9000 | 144 | 0.35 | 0.6 | 2/1 | 85 | 4.6 | 2.5 | 8.5 | 0% |
| Assayer | 1 | 12800 | 160 | 0 | 0.6 | 2/1 | 128 | 4.9 | 2.4 | 8.6 | 0% |
| Aurel | 1 | 10800 | 179 | 0.65 | 0.9 | 2/1 | 86 | 5.8 | 3.0 | 10.9 | 0% |
| Silk Matron | 4 | 13800 | 230 | 0 | 0.75 | 1/1 | 143 | 4.6 | 1.8 | 13.2 | 0% |
| Dust Heir | 4 | 11200 | 241 | 0.35 | 0.6 | 2/1 | 90 | 4.6 | 2.2 | 8.8 | 0% |

Before tonight's first pass the healths were: Hesta 7800, Witch 12600, Golem 24300, Slagback 15100, Toll 17100, Antler
16200, Cradle 29300, Vaelith 20300, Assayer 24600, Aurel 16600, Silk 38400, Dust Heir 42400.

The Witch and the Golem have no row of their own: `Sim.row` builds one from Data/Mobs and Data/Bosses. It leaves out
their helpers and thorn patches and guesses the answers from the guard rule, so their figures are rougher. Alone, the
party bosses are far harder. The simulators do not model the step back, the counter, reach or latency on a perfect
guard. `tools/boss_tune.luau` does not search wind or pace.

In `tools/floor_sim` (an older, cruder player) the floor bosses cost more falls, so `tests/floor.spec` now allows
careful 2, average 6, poor 12 (was 1, 5, 7).

## Faults found by the two reviews, repaired (tests/fightfix.spec)
| Fault | Now |
|---|---|
| A phase change cancelled a knockdown | `Enemy.mayChange`: the knockdown runs out first. The finisher goes through the phase threshold |
| The Toll's hands escaped the anti spam ward | `MobService.deflect` counts a hand as its boss |
| Slow weapons never warded | gap = max(1.4, `Combat.rhythm` of the held combo + 0.6), read from the moves at run time; the ward grows with it |
| Weapon swap gave second cooldowns | cooldown kept per key as well (`Loadout.key`, `Combat.begin`), client too |
| A pinned retired weapon lost its pin | `Progression.migrate` renames `book.pin` and `book.found` |
| Anybody could finish | needs one perfect guard or 2% of its health in own damage (`Enemy.PART`); the one whose guards did it has 2 s to himself (`Enemy.FIRST`) |
| E could do nothing | 12 sides round the boss; with no room or a refusal the prompt goes for 2 s and E is the ability |

## Finisher animations (made by others)
The present clips are stand-ins. To swap them in: the attacker's six-block clip is `finish_<class>_<kind>` or `finish_<class>`
(class boss or giant) in `Data/Clips6<Race>Finish`, the old body and the victim in `Data/FinisherClips/<race>`, the beats
(meet, contact, hold, cut, free, length, blows) in `Data/FinisherMoves` `races[race][class]` (`Finishers.sixOf`, `clipsOf`).
`blows` parts add to 1; the damage is `Finisher.BOSS` times each part. On a beaten boss only the last blow does anything (the kill).
A race with no entry gets no finisher, and the beaten boss falls after 12 s. The `small` and `big` classes are now unused.
The new weapons' races (umbrella, fan) keep their race's entries; check that the clips suit the new weapon.
