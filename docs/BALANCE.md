# Balance of Floor 1

Written by `lune run tools/floor_report.luau`, do not edit by hand. Everything here is calculated from the rules and
data of the game. Nothing in it was measured with a real player.

## The simulated player

135 runs: nine races, three kinds of player, 5 seeds each. Blows, mana, drops, orbs, quests, shops, crafting, armour,
points, rank and bounties are the rules of the game. These are assumptions:

| Player | Blows that land | Tries to roll | Guard up | Perfect | Enemies at once | Salves | Extra |
|---|---|---|---|---|---|---|---|
| careful | 65% | 85% | 60% | 35% | 1 | 4 | hunts for bounties on two days |
| average | 50% | 60% | 35% | 20% | 1 | 2 | hands in bounties that got done on the way |
| poor | 35% | 35% | 20% | 5% | 2 | 0 | hands in bounties that got done on the way |

Slimes are hit 1.6 times as often, wolves come at least in twos. He runs 30 studs a second, talks 10 s with everybody
and sails 22 s. A roll costs stamina and only happens while there is some. Guard up is the share of the blows he did
not roll from, perfect the share of those that are thrown back. He hits one enemy at a time and uses no finishers or
stance breaks, and of the delayed blows (the Golem's hammer) he waits for 50, 35 or 20% and rolls too soon from the rest. It is a yardstick and no more.

## Fair danger

What changed on 2026-12-30. Before: the game of the day before, where rolls cost 18 and came back 32 a second after
0.6 s, only a shield could guard, a boss took 3 perfect blocks to kneel and five kinds had two attacks. Now: a roll
costs 28, 24 a second come back after 0.8 s, every weapon guards (Rules/Guard), a boss takes 4 perfect
blocks, every kind has three attacks or more, and enemies hit harder.

Tries until a boss falls, over nine races and 5 seeds. Before had the old simulated player, who never guarded.

| Player | Boss | First try, before | now | Within three, before | now | Mean, before | now | Worst, before | now |
|---|---|---|---|---|---|---|---|---|---|
| careful | The Bramble Witch | 100% | 100% | 100% | 100% | 1.00 | 1.00 | 1 | 1 |
| careful | The Thorn Golem | 100% | 100% | 100% | 100% | 1.00 | 1.00 | 1 | 1 |
| average | The Bramble Witch | 100% | 69% | 100% | 100% | 1.00 | 1.56 | 1 | 3 |
| average | The Thorn Golem | 93% | 38% | 100% | 93% | 1.11 | 2.04 | 3 | 4 |
| poor | The Bramble Witch | 16% | 0% | 40% | 36% | 3.87 | 3.78 | 6 | 5 |
| poor | The Thorn Golem | 24% | 0% | 47% | 47% | 3.62 | 3.73 | 6 | 5 |

Plain blows until somebody of the level falls, without armour or vitality.

| Enemy | Damage, before | now | Blows to fall, before | now |
|---|---|---|---|---|
| Slime | 7 | 8 | 15 | 13 |
| Briar Spitter | 12 | 16 | 11 | 9 |
| Ridge Wolf | 13 | 18 | 12 | 9 |
| Bristle Boar | 15 | 19 | 8 | 7 |
| Road Bandit | 14 | 19 | 11 | 8 |
| Oni Warrior | 18 | 23 | 10 | 8 |
| Wild Wendigo | 22 | 26 | 8 | 7 |
| Bramble Witch | 26 | 49 | 7 | 4 |
| Thorn Golem | 30 | 60 | 7 | 4 |

## Findings

- Stuck: nobody
- Not at level 10 at the end: nobody
- A skill point with nothing to buy: never

## Every quest

Mean of all races. Minutes include walking and lost fights; lost is the mean, then the worst run.

### careful

| Quest | Level | Minutes | Walking | Kills | Fights lost |
|---|---|---|---|---|---|
| First Blade | 1.0 | 2.5 | 1.9 | 3.0 | 0.0, 0 |
| A Sharper Edge | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Earn Your Supper | 2.0 | 1.0 | 0.6 | 0.0 | 0.0, 0 |
| The Shadow at the Gate | 2.0 | 0.4 | 0.2 | 0.0 | 0.0, 0 |
| Iron over Wood | 3.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| The First Crossing | 4.0 | 2.2 | 1.7 | 0.0 | 0.0, 0 |
| Tusks on the Path | 4.0 | 2.4 | 1.4 | 6.0 | 0.0, 0 |
| Frayed Ropes | 5.0 | 2.6 | 1.6 | 6.0 | 0.0, 0 |
| A Howl on the Ridge | 6.0 | 4.7 | 3.2 | 10.0 | 0.0, 0 |
| Horns in the Cloister | 7.0 | 5.3 | 3.3 | 6.0 | 0.0, 0 |
| The Hungry Antlers | 9.0 | 9.6 | 7.0 | 5.0 | 0.0, 0 |
| The Bramble Witch | 9.6 | 3.5 | 1.6 | 1.0 | 0.0, 0 |
| The Thorn Golem | 10.0 | 6.9 | 3.5 | 1.0 | 0.0, 0 |
| Bounties, each evening | 5.0 | 4.9 | 3.3 | 9.5 | 0.0, 0 |

### average

| Quest | Level | Minutes | Walking | Kills | Fights lost |
|---|---|---|---|---|---|
| First Blade | 1.0 | 2.6 | 1.9 | 3.0 | 0.0, 0 |
| A Sharper Edge | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Earn Your Supper | 2.0 | 1.0 | 0.6 | 0.0 | 0.0, 0 |
| The Shadow at the Gate | 2.0 | 0.4 | 0.2 | 0.0 | 0.0, 0 |
| Iron over Wood | 2.0 | 2.9 | 2.2 | 4.0 | 0.0, 0 |
| The First Crossing | 3.0 | 2.2 | 1.7 | 0.0 | 0.0, 0 |
| Tusks on the Path | 3.0 | 4.6 | 3.1 | 6.0 | 0.0, 0 |
| Frayed Ropes | 4.0 | 2.7 | 1.6 | 6.0 | 0.0, 0 |
| A Howl on the Ridge | 6.0 | 4.9 | 3.2 | 10.0 | 0.0, 0 |
| Horns in the Cloister | 7.0 | 5.7 | 3.3 | 6.0 | 0.0, 0 |
| The Hungry Antlers | 8.0 | 9.7 | 7.0 | 5.0 | 0.0, 0 |
| The Bramble Witch | 9.0 | 5.1 | 2.0 | 1.0 | 0.6, 2 |
| The Thorn Golem | 10.0 | 10.4 | 4.0 | 1.0 | 1.0, 3 |

### poor

| Quest | Level | Minutes | Walking | Kills | Fights lost |
|---|---|---|---|---|---|
| First Blade | 1.0 | 2.6 | 1.9 | 4.0 | 0.0, 0 |
| A Sharper Edge | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Earn Your Supper | 2.0 | 1.0 | 0.6 | 0.0 | 0.0, 0 |
| The Shadow at the Gate | 2.0 | 0.4 | 0.2 | 0.0 | 0.0, 0 |
| Iron over Wood | 2.0 | 2.9 | 2.2 | 4.0 | 0.0, 0 |
| The First Crossing | 3.0 | 2.2 | 1.7 | 0.0 | 0.0, 0 |
| Tusks on the Path | 3.0 | 2.9 | 1.5 | 6.1 | 0.4, 2 |
| Frayed Ropes | 4.1 | 2.7 | 1.6 | 6.0 | 0.0, 0 |
| A Howl on the Ridge | 6.0 | 6.1 | 3.6 | 9.8 | 0.5, 2 |
| Horns in the Cloister | 7.0 | 8.0 | 4.7 | 6.3 | 1.4, 2 |
| The Hungry Antlers | 8.0 | 12.6 | 8.7 | 5.6 | 1.5, 2 |
| The Bramble Witch | 9.0 | 8.9 | 3.7 | 1.0 | 2.8, 4 |
| The Thorn Golem | 10.0 | 13.7 | 4.8 | 1.0 | 2.7, 4 |

## The first hour

Written by `tools/first_hour.luau`: 27 players of each kind (nine races, three seeds), who fight like the average player.
New is whatever comes for the first time: a place, a person, an enemy, a quest taken or finished, a level, a skill, a
rank, a weapon, an upgrade, armour, a keepsake, a thing in the bag. A fight with a boss is not a quiet stretch.

- Follows the quests: the whole story, then on to the fields.
- Only fights: never takes a quest, hunts in the best field for his level, goes home to forge.
- Explores: the nearest person or place he has not seen, all four islands, quests on the way, the story after that.

Before is the same simulation while only Dunmar made fae weapons and better blades. Now Nimwe does it in Elderwood.
What is left over 5 minutes: whoever only fights has to cross to Dunmar for the Astral Knight, and whoever follows the
quests has done and bought everything of Floor 1 after about 54 minutes.

### follows the quests

| | before | now |
|---|---|---|
| Longest stretch with nothing new, middle and worst | 3.8, 5.6 min | 3.8, 6.8 min |
| Players with a stretch over 5 minutes | 1 of 27 | 3 of 27 |
| Level 3 | 5 min | 6 min |
| Level 5 | 15 min | 15 min |
| Level 6 | 16 min | 16 min |
| Level 7 | 21 min | 21 min |
| Level 8 | 27 min | 27 min |
| Level 9 | 37 min | 37 min |
| Level 10 | 47 min | 41 min |
| Levels 7 and 8 at the same moment | 0 of 27 | 0 of 27 |
| Street Wanderer | 7 min | 7 min |
| A weapon of iron | 7 min | 7 min |
| Shadow Rogue | 22 min | 22 min |
| Astral Knight | 30 min | 30 min |
| A weapon of fae | 40 min | 37 min |
| Celestial Coat | 57 min | 55 min |
| Coins after 10, 20, 30, 40, 50, 60 min | 11, 228, 210, 285, 816, 562 | 39, 219, 218, 360, 796, 172 |
| Coins earned, spent | 2172, 1610 | 2178, 2033 |

### only fights

| | before | now |
|---|---|---|
| Longest stretch with nothing new, middle and worst | 6.2, 7.1 min | 4.8, 8.6 min |
| Players with a stretch over 5 minutes | 25 of 27 | 12 of 27 |
| Level 3 | 2 min | 2 min |
| Level 5 | 11 min | 11 min |
| Level 6 | 15 min | 15 min |
| Level 7 | 22 min | 23 min |
| Level 8 | 29 min | 29 min |
| Level 9 | 46 min | 43 min |
| Level 10 | never | never |
| Levels 7 and 8 at the same moment | 0 of 27 | 0 of 27 |
| Street Wanderer | never | never |
| A weapon of iron | 3 min | 3 min |
| Shadow Rogue | 19 min | 20 min |
| Astral Knight | 48 min | 42 min |
| A weapon of fae | 39 min | 35 min |
| Celestial Coat | never | never |
| Coins after 10, 20, 30, 40, 50, 60 min | 171, 187, 652, 369, 278, 1011 | 118, 170, 583, 743, 277, 555 |
| Coins earned, spent | 2333, 1150 | 1793, 1253 |

### explores

| | before | now |
|---|---|---|
| Longest stretch with nothing new, middle and worst | 3.1, 3.1 min | 3.1, 3.1 min |
| Players with a stretch over 5 minutes | 0 of 27 | 0 of 27 |
| Level 3 | 7 min | 10 min |
| Level 5 | 14 min | 33 min |
| Level 6 | 17 min | 35 min |
| Level 7 | 23 min | 41 min |
| Level 8 | 28 min | 44 min |
| Level 9 | 30 min | 54 min |
| Level 10 | never | never |
| Levels 7 and 8 at the same moment | 0 of 27 | 0 of 27 |
| Street Wanderer | 3 min | 3 min |
| A weapon of iron | 9 min | 28 min |
| Shadow Rogue | 26 min | 42 min |
| Astral Knight | 33 min | 49 min |
| A weapon of fae | 58 min | 57 min |
| Celestial Coat | never | never |
| Coins after 10, 20, 30, 40, 50, 60 min | 76, 315, 211, 143, 131, 147 | 7, 27, 20, 287, 164, 386 |
| Coins earned, spent | 1133, 984 | 1224, 816 |

## Every race

Minutes for the whole floor / fights lost.

| Race | careful | average | poor |
|---|---|---|---|
| cindren | 50 / 0.0 | 50 / 0.6 | 59 / 6.4 |
| felyn | 51 / 0.0 | 54 / 3.0 | 66 / 12.0 |
| forgekin | 52 / 0.0 | 51 / 0.0 | 67 / 8.6 |
| melodin | 52 / 0.0 | 55 / 3.2 | 66 / 12.0 |
| noxling | 51 / 0.0 | 51 / 0.4 | 66 / 10.4 |
| terran | 51 / 0.0 | 49 / 0.2 | 61 / 6.4 |
| umbral | 51 / 0.0 | 56 / 3.2 | 66 / 11.2 |
| undra | 52 / 0.0 | 49 / 0.4 | 62 / 6.4 |
| zephyrin | 51 / 0.0 | 55 / 3.4 | 65 / 9.8 |

## Level on arrival

| Field | Sign | careful | average | poor |
|---|---|---|---|---|
| Slime Meadow | 1-3 | 1 | 1 | 1 |
| Boar Woods | 3-6 | 4 | 3 | 3 |
| Wolf Ridge | 6-8 | 6 | 6 | 6 |
| Ruined Cloister | 8-10 | 7 | 7 | 7 |
| Bramble Hollow | 10 | 9-10 | 9 | 9 |
| Thorn Court | 10 | 10 | 10 | 10 |

## Coins

Coins in the bag on reaching a level, before and after the keepsakes. Before: he buys only what the fights ask for.
After: he also drinks before a boss and saves for the cheapest keepsake he passes.

| Moment | careful, before | after | average, before | after | poor, before | after |
|---|---|---|---|---|---|---|
| Level 2 | 15 | 15 | 15 | 15 | 15 | 15 |
| Level 3 | 70 | 70 | 70 | 70 | 70 | 70 |
| Level 4 | 137 | 137 | 38 | 38 | 68 | 68 |
| Level 5 | 175 | 175 | 121 | 121 | 152 | 100 |
| Level 6 | 268 | 208 | 198 | 198 | 238 | 178 |
| Level 7 | 418 | 358 | 348 | 288 | 387 | 327 |
| Level 8 | 420 | 360 | 430 | 370 | 473 | 413 |
| Level 9 | 487 | 401 | 444 | 343 | 380 | 269 |
| Level 10 | 676 | 408 | 644 | 532 | 684 | 554 |
| Last quest handed in | 1742 | 1216 | 1521 | 1161 | 1584 | 1135 |
| After a last walk past the keepers | - | 165 | - | 122 | - | 204 |

A dash means that nobody got there one level at a time, or that nobody went.

| Keepsake | Coins | Keeper | careful | average | poor |
|---|---|---|---|---|---|
| Lantern Street Lamp | 40 | Mira's Counter | 100%, level 9.0 | 100%, level 9.0 | 100%, level 8.7 |
| Lyra's Herb Pouches | 60 | Nimwe's Basket | 100%, level 5.0 | 100%, level 6.0 | 100%, level 4.1 |
| Meadowlight | 120 | Dunmar's Rack | 100%, level 9.5 | 100%, level 10.0 | 100%, level 10.0 |
| Mirelle's Pocket Index | 150 | Mira's Counter | 100%, level 9.5 | 100%, level 10.0 | 100%, level 10.0 |
| Moonmere Orb | 260 | Selune's Tea Shelf | not yet | not yet | not yet |
| Lantern's Oath | 260 | Dunmar's Rack | 98%, level 10.0 | 100%, level 10.0 | 98%, level 10.0 |
| Bridgeweaver's Cloak | 320 | Nimwe's Basket | 100%, level 10.0 | 98%, level 10.0 | 100%, level 10.0 |
| Emberhand Harness | 380 | Tamsin's Peg Board | not yet | not yet | not yet |
| Mirror Lake Mantle | 380 | Selune's Tea Shelf | not yet | not yet | not yet |
| Mirror Lake's Edge | 420 | Dunmar's Rack | 36%, level 10.0 | 2%, level 10.0 | not yet |
| High Quarter Guard | 450 | Dunmar's Rack | not yet | not yet | not yet |
| Crucible's Tongue | 520 | Dunmar's Rack | not yet | not yet | not yet |
| Last Light of Thorn Court | 800 | Dunmar's Rack | not yet | not yet | not yet |

All of them together cost 4160 coins. The keepers on the Forge and Moonmere are not on the way of the story, so the
simulated player never sees them.

## Left over at the end

| | careful | average | poor |
|---|---|---|---|
| Coins | 165 | 122 | 204 |
| Rank | 3 | 3 | 3 |
| Bristle Tusk | 2 | 1 | 1 |
| Witch's Thorn | 0 | 0 | 0 |
| Briar Seed | 1 | 1 | 1 |
| Briar Tonic | 0 | 0 | 0 |
| Carrot | 4 | 1 | 1 |
| Copper Ore | 0 | 0 | 0 |
| World Tree Dust | 4 | 3 | 4 |
| Golem Heart | 1 | 1 | 1 |
| Forge Iron | 0 | 0 | 0 |
| Lyra's Mint Salve | 4 | 2 | 0 |
| Mirror Lake Tea | 1 | 1 | 1 |
| Cloister Horn | 2 | 1 | 2 |
| Mira's Pier Stew | 1 | 0 | 0 |
| River Fish | 3 | 0 | 0 |
| Slime Gel | 1 | 0 | 0 |
| Gatewarden's Cup | 0 | 0 | 0 |
| Wendigo Antler | 4 | 4 | 4 |
| Ridge Pelt | 1 | 0 | 0 |

## Nobody gets stuck

Whoever falls on a hunt of the story gets a knot from the first fall on (`Rules/Mercy`): 22% more power and 20% less
hurt each, 5 at most, until that hunt is done.

## The kits

| Race | Damage | Survival | Together | Mana a second |
|---|---|---|---|---|
| cindren | 4.59 | 1.50 | 6.09 | 12.8 |
| felyn | 4.65 | 1.41 | 6.06 | 13.4 |
| forgekin | 3.96 | 1.93 | 5.88 | 13.6 |
| melodin | 4.49 | 1.41 | 5.90 | 11.7 |
| noxling | 4.51 | 1.45 | 5.96 | 13.1 |
| terran | 3.75 | 1.99 | 5.74 | 11.7 |
| umbral | 4.35 | 1.56 | 5.91 | 13.6 |
| undra | 3.75 | 2.32 | 6.07 | 12.1 |
| zephyrin | 4.43 | 1.45 | 5.88 | 13.6 |

## How long an enemy lasts

One average player with what he arrives with. Blows: how many of the plain ones fell him without armour.

| Enemy | Level | Weapon | Goal | Health | Lasts | Damage | Blows |
|---|---|---|---|---|---|---|---|
| Slime | 1 | wood +0 | 3 s | 127 | 3 s | 8 | 13 |
| Briar Spitter | 4 | iron +1 | 4 s | 280 | 4 s | 16 | 9 |
| Ridge Wolf | 6 | iron +1 | 6 s | 480 | 6 s | 18 | 9 |
| Bristle Boar | 3 | iron +1 | 7 s | 400 | 7 s | 19 | 7 |
| Road Bandit | 6 | iron +1 | 11 s | 760 | 10 s | 19 | 8 |
| Oni Warrior | 8 | iron +1 | 14 s | 1350 | 14 s | 23 | 8 |
| Wild Wendigo | 8 | iron +1 | 17 s | 1700 | 17 s | 26 | 7 |
| Bramble Witch | 9 | fae +1 | 100 s | 12900 | 102 s | 49 | 4 |
| Thorn Golem | 10 | fae +1 | 190 s | 26600 | 191 s | 60 | 4 |
