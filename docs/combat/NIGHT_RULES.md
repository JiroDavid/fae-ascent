# Fight rules of 2026-12-31: what changed, every number before and after

Nothing here was seen in Studio. It is checked by `lune run tests/run.luau` (1269 passed, 0 failed) and by the two simulators.

## Rules
| Rule | How it works now | Where |
|---|---|---|
| Finisher | Only a boss that is down (`Enemy.canFinish`), only with E (pad Y, or the on screen diamond), within `Finisher.REACH` 9 studs plus its radius. While the prompt shows E is the finisher, not the ability. Left click never starts one. Ordinary enemies have none | Finishers, FinisherService, Combat.client |
| Knockdown | 3 perfect guards in a row by one player. Damage, stun, aimed shots, breaking a duel guard and slack hands no longer bring a boss down | `Enemy.parried`, `Enemy.hit` |
| Reset | A blow that gets through (any enemy, hazards too, also when a shield soaks it) resets that player's count. Roll, jump, ordinary block do not | MobService `wound` |
| Co-op | Each player counts his own three. One player being hit does not touch the others. When the boss goes down all counts start again | `Brain.parries` |
| Count on screen | Three small diamonds under the boss bar, your own count, gold when filled | BossBar, BossFeed (`Parry<UserId>`) |
| Down time | `max(row.kneel, 5)` s | `Enemy.DOWN_LEAST` |
| Finisher damage | 12% of full health, one per knockdown | `Finisher.BOSS` |
| Zero health | Kneels beaten, cannot act or be hit, adds and hazards are cleared, nobody leaving resets it. E finishes. Nobody presses within 12 s: it falls by itself and pays as usual (waits up to 8 s more for a finisher under way) | `Enemy.beat`, MobService `beat` |
| Left click spam | The 5th swing without a 1.4 s gap is turned aside, and every one for 1.2 s after. The boss gives 6 studs and answers with its quickest blow (riposte where it has one). Not while down or baring itself. Skills, shots and burns are not counted | `Enemy.wards`, `MobService.deflect` |
| Guard against a boss | A blocked blow costs half of what the weapon lets through | `BossFight.CHIP` 0.5 |
| Healing in a fight | 0.5% a second (was the engine's 1%). Ordinary enemies unchanged | `BossFight.MEND`, MobService `mends` |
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
| Pause after an attack and rests (rows) | 1.0 | 0.6 (`PACE`); Hesta 0.8, Silk Matron 0.75 |
| Follow-up chance (rows) | as written | x1.4, at most 0.95 |
| Delayed attacks picked | x1 | x1.6 (`MIXUP`) |
| Witch breath per phase | 0.6/0.6, 0.35/0.5 | 0.36/0.36, 0.21/0.3 |
| Golem breath per phase | 0.8/0.6, 0.6/0.6, 0.4/0.5 | 0.48/0.36, 0.36/0.36, 0.24/0.3 |

Wind-ups are untouched; a test holds every blow of a row to 0.35 s or more and to at least one answer.

## Bosses
Blows = survived from full health, ordinary / heaviest (so 2 means the third kills). Seconds = its health in nothing but striking;
a real fight is about 1.3 to 2.5 times as long.

| Boss | Level | Health | Damage | Blows survived | Seconds |
|---|---|---|---|---|---|
| Hesta Koll (first, easier) | 8 | 7800 to 5800 | 54 to 93 | 5/3 to 2/1 | 80 to 59 |
| Bramble Witch | 9 | 12600 to 8200 | 54 to 92 | 4/2 to 2/1 | 99 to 64 |
| Thorn Golem | 10 | 24300 to 12000 | 54 to 83 | 4/2 to 2/1 | 174 to 86 |
| Slagback | 11 | 15100 to 7200 | 64 to 119 | 5/3 to 2/2 | 104 to 50 |
| Drowned Toll | 12 | 17100 to 11100 | 80 to 121 | 4/2 to 2/1 | 114 to 74 |
| Antler King | 13 | 16200 to 6600 | 74 to 134 | 5/3 to 2/2 | 121 to 49 |
| Red Cradle (2) | 14 | 29300 to 29300 | 88 to 150 | 4/2 to 2/1 | 174 to 174 |
| Vaelith | 15 | 20300 to 7100 | 63 to 144 | 6/3 to 2/1 | 140 to 49 |
| Assayer | 16 | 24600 to 14100 | 95 to 150 | 4/2 to 2/1 | 165 to 94 |
| Aurel | 17 | 16600 to 8000 | 78 to 179 | 6/3 to 2/1 | 90 to 43 |
| Silk Matron (4) | 18 | 38400 to 19200 | 106 to 160 | 4/2 to 2/1 | 204 to 102 |
| Dust Heir (4) | 20 | 42400 to 10800 | 108 to 231 | 6/3 to 2/1 | 214 to 54 |

`Balance.TARGETS` seconds follow these. No single blow kills from full health; a whole chain that is not answered can.

## Tries (tools/boss_sim.luau, 200 runs, the party it is made for)
`first` is a new style added tonight, between average and careful (D .81 B .84 J .74 W .81 P .24, punishes 60%). The numbers were tuned
on it. It is an assumption about a first-time player, not a measurement. The old `average` style needs about twice as many.
Before: average needed 1 to 3 (Dust Heir 30, its solo case).

| Boss | first | won first try | average | careful | left click only wins |
|---|---|---|---|---|---|
| Hesta | 3.7 | 18% | 6.3 | 2.1 | 0% |
| Slagback | 6.0 | 10% | 12.4 | 2.9 | 0% |
| Drowned Toll | 4.6 | 8% | 9.4 | 2.2 | 0% |
| Antler King | 6.0 | 6% | 12.8 | 2.8 | 0% |
| Red Cradle | 3.2 | 19% | 6.3 | 1.4 | 0% |
| Vaelith | 5.9 | 6% | 10.9 | 3.0 | 0% |
| Assayer | 4.7 | 7% | 9.1 | 2.3 | 0% |
| Aurel | 7.0 | 5% | 13.3 | 3.8 | 0% |
| Silk Matron | 3.5 | 14% | 9.7 | 1.3 | 0% |
| Dust Heir | 6.3 | 4% | 13.4 | 2.8 | 0% |

Alone, the party bosses are far harder (report: Silk Matron 9, Dust Heir 29 tries; the lab's solo factors are not in that).
The Witch and the Golem are only in `tools/floor_sim.luau`: average player loses 0 to 3 times at each, poor 3 to 4.
The simulators do not model the step back, the counter, reach, or latency on a perfect guard.

`lune run tools/boss_tune.luau [kind]` searches damage and health again (slow, minutes a boss).
`lune run tools/difficulty_report.luau` prints the full table.

## Tests changed because the owner changed the rule
- enemies, bosses, duel, bossbody, finisher specs: no damage knockdown, no finisher on ordinary enemies, 12%, three parries, spam, beaten.
- difficulty: 2 or 3 blows kill; a whole chain may take up to 190% of health; seconds 40 to 220; safe time from 25%.
- bossfight, assayer: the tries goals are now for `first`, and left click alone must win under 5%.
- balance: a boss lasts 40 s or more (was 60). pacing: quiet stretch for "only fights" 14 min (was 10), from more tries at the golem.
- controls: Finish may share E with the skills. leaving: the finisher test uses a boss. beastmotion: breath is scaled.
- footing: the bar reads the per-player `Parry` attribute.

## Finisher animations (made by others)
The present clips are stand-ins. To swap them in: the attacker's six-block clip is `finish_<class>_<kind>` or `finish_<class>`
(class boss or giant) in `Data/Clips6<Race>Finish`, the old body and the victim in `Data/FinisherClips/<race>`, the beats
(meet, contact, hold, cut, free, length, blows) in `Data/FinisherMoves` `races[race][class]` (`Finishers.sixOf`, `clipsOf`).
`blows` parts add to 1; the damage is `Finisher.BOSS` times each part. On a beaten boss only the last blow does anything (the kill).
A race with no entry gets no finisher, and the beaten boss falls after 12 s. The `small` and `big` classes are now unused.
The new weapons' races (umbrella, fan) keep their race's entries; check that the clips suit the new weapon.
