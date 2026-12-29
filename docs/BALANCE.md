# Balance of Floor 1

Written by `lune run tools/floor_report.luau`, do not edit by hand. Everything here is calculated from the rules and
data of the game. Nothing in it was measured with a real player.

## The simulated player

135 runs: nine races, three kinds of player, 5 seeds each. Blows, mana, drops, orbs, quests, shops, crafting, armour,
points, rank and bounties are the rules of the game. These are assumptions:

| Player | Blows that land | Blows dodged | Enemies at once | Salves | Extra |
|---|---|---|---|---|---|
| careful | 65% | 85% | 1 | 4 | hunts for bounties on two days |
| average | 50% | 60% | 1 | 2 | hands in bounties that got done on the way |
| poor | 35% | 35% | 2 | 0 | hands in bounties that got done on the way |

Slimes are hit 1.6 times as often, wolves come at least in twos. He runs 30 studs a second, talks 10 s with everybody
and sails 22 s. He hits one enemy at a time and uses no finishers, stance breaks or raised shields, so real fights
should be a little shorter. Looking around, reading and getting lost are not in the times.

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
| The Shadow at the Gate | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Iron over Wood | 3.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| The First Crossing | 4.0 | 2.2 | 1.7 | 0.0 | 0.0, 0 |
| Tusks on the Path | 4.0 | 2.4 | 1.4 | 6.0 | 0.0, 0 |
| Frayed Ropes | 5.0 | 2.6 | 1.6 | 6.0 | 0.0, 0 |
| A Howl on the Ridge | 6.0 | 4.7 | 3.2 | 10.0 | 0.0, 0 |
| Horns in the Cloister | 7.0 | 5.3 | 3.3 | 6.0 | 0.0, 0 |
| The Hungry Antlers | 9.0 | 9.6 | 7.0 | 5.0 | 0.0, 0 |
| The Bramble Witch | 9.6 | 7.6 | 5.6 | 1.0 | 0.0, 0 |
| The Thorn Golem | 10.0 | 6.8 | 3.4 | 1.0 | 0.0, 0 |
| Bounties, each evening | 5.0 | 4.9 | 3.3 | 9.5 | 0.0, 0 |

### average

| Quest | Level | Minutes | Walking | Kills | Fights lost |
|---|---|---|---|---|---|
| First Blade | 1.0 | 2.6 | 1.9 | 3.0 | 0.0, 0 |
| A Sharper Edge | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Earn Your Supper | 2.0 | 1.0 | 0.6 | 0.0 | 0.0, 0 |
| The Shadow at the Gate | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Iron over Wood | 2.0 | 2.7 | 2.0 | 4.0 | 0.0, 0 |
| The First Crossing | 3.0 | 2.2 | 1.7 | 0.0 | 0.0, 0 |
| Tusks on the Path | 3.0 | 4.6 | 3.1 | 6.0 | 0.0, 0 |
| Frayed Ropes | 4.0 | 2.7 | 1.6 | 6.0 | 0.0, 0 |
| A Howl on the Ridge | 6.0 | 4.9 | 3.2 | 10.0 | 0.0, 0 |
| Horns in the Cloister | 7.0 | 5.7 | 3.3 | 6.0 | 0.0, 0 |
| The Hungry Antlers | 8.0 | 10.1 | 7.2 | 5.0 | 0.0, 0 |
| The Bramble Witch | 9.0 | 9.4 | 6.5 | 1.0 | 0.0, 0 |
| The Thorn Golem | 10.0 | 8.2 | 3.4 | 1.0 | 0.2, 3 |

### poor

| Quest | Level | Minutes | Walking | Kills | Fights lost |
|---|---|---|---|---|---|
| First Blade | 1.0 | 2.6 | 1.9 | 4.0 | 0.0, 0 |
| A Sharper Edge | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Earn Your Supper | 2.0 | 1.0 | 0.6 | 0.0 | 0.0, 0 |
| The Shadow at the Gate | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Iron over Wood | 2.0 | 2.7 | 2.0 | 4.0 | 0.0, 0 |
| The First Crossing | 3.0 | 2.2 | 1.7 | 0.0 | 0.0, 0 |
| Tusks on the Path | 3.0 | 2.7 | 1.4 | 6.0 | 0.1, 1 |
| Frayed Ropes | 4.0 | 2.7 | 1.6 | 6.0 | 0.0, 0 |
| A Howl on the Ridge | 6.0 | 5.6 | 3.3 | 10.0 | 0.0, 1 |
| Horns in the Cloister | 7.0 | 8.1 | 4.5 | 6.3 | 1.1, 3 |
| The Hungry Antlers | 8.0 | 13.4 | 9.0 | 5.8 | 1.6, 4 |
| The Bramble Witch | 9.0 | 16.1 | 8.7 | 1.0 | 3.0, 6 |
| The Thorn Golem | 10.0 | 16.0 | 4.5 | 1.0 | 2.5, 5 |

## The first hour

Written by `tools/first_hour.luau`: 27 players of each kind (nine races, three seeds), who fight like the average player.
New is whatever comes for the first time: a place, a person, an enemy, a quest taken or finished, a level, a skill, a
rank, a weapon, an upgrade, armour, a keepsake, a thing in the bag. A fight with a boss is not a quiet stretch.

- Follows the quests: the whole story, then on to the fields.
- Only fights: never takes a quest, hunts in the best field for his level, goes home to forge.
- Explores: the nearest person or place he has not seen, all four islands, quests on the way, the story after that.

Before are the numbers of 2026-12-29, in the same simulation.

### follows the quests

| | before | now |
|---|---|---|
| Longest stretch with nothing new, middle and worst | 5.5, 10.4 min | 3.8, 5.9 min |
| Players with a stretch over 5 minutes | 26 of 27 | 1 of 27 |
| Level 3 | 5 min | 5 min |
| Level 5 | 15 min | 15 min |
| Level 6 | 16 min | 16 min |
| Level 7 | 21 min | 21 min |
| Level 8 | 21 min | 27 min |
| Level 9 | 30 min | 37 min |
| Level 10 | 41 min | 46 min |
| Levels 7 and 8 at the same moment | 27 of 27 | 0 of 27 |
| Street Wanderer | never | 7 min |
| A weapon of iron | 7 min | 7 min |
| Shadow Rogue | 22 min | 22 min |
| Astral Knight | never | 30 min |
| A weapon of fae | 34 min | 40 min |
| Celestial Coat | 57 min | 57 min |
| Coins after 10, 20, 30, 40, 50, 60 min | 16, 233, 478, 445, 875, 349 | 11, 228, 210, 177, 782, 226 |
| Coins earned, spent | 2147, 1977 | 2172, 1964 |

### only fights

| | before | now |
|---|---|---|
| Longest stretch with nothing new, middle and worst | 7.1, 9.7 min | 5.8, 9.9 min |
| Players with a stretch over 5 minutes | 26 of 27 | 21 of 27 |
| Level 3 | 2 min | 2 min |
| Level 5 | 15 min | 15 min |
| Level 6 | 18 min | 19 min |
| Level 7 | 26 min | 26 min |
| Level 8 | 30 min | 33 min |
| Level 9 | 49 min | 48 min |
| Level 10 | never | never |
| Levels 7 and 8 at the same moment | 0 of 27 | 0 of 27 |
| Street Wanderer | 3 min | 3 min |
| A weapon of iron | 10 min | 10 min |
| Shadow Rogue | 23 min | 23 min |
| Astral Knight | 51 min | 50 min |
| A weapon of fae | 40 min | 43 min |
| Celestial Coat | never | never |
| Coins after 10, 20, 30, 40, 50, 60 min | 3, 255, 690, 521, 456, 588 | 0, 271, 251, 626, 341, 763 |
| Coins earned, spent | 1869, 1211 | 1939, 1076 |

### explores

| | before | now |
|---|---|---|
| Longest stretch with nothing new, middle and worst | 3.0, 3.4 min | 2.9, 2.9 min |
| Players with a stretch over 5 minutes | 0 of 27 | 0 of 27 |
| Level 3 | 7 min | 7 min |
| Level 5 | 14 min | 14 min |
| Level 6 | 19 min | 17 min |
| Level 7 | 41 min | 22 min |
| Level 8 | 43 min | 27 min |
| Level 9 | 48 min | 29 min |
| Level 10 | never | never |
| Levels 7 and 8 at the same moment | 0 of 27 | 0 of 27 |
| Street Wanderer | 9 min | 3 min |
| A weapon of iron | 9 min | 9 min |
| Shadow Rogue | 44 min | 25 min |
| Astral Knight | never | 32 min |
| A weapon of fae | 55 min | 57 min |
| Celestial Coat | never | never |
| Coins after 10, 20, 30, 40, 50, 60 min | 2, 217, 115, 115, 410, 465 | 62, 287, 547, 104, 104, 344 |
| Coins earned, spent | 1266, 801 | 1285, 931 |

## Every race

Minutes for the whole floor / fights lost.

| Race | careful | average | poor |
|---|---|---|---|
| cindren | 53 / 0.0 | 53 / 0.0 | 68 / 4.8 |
| felyn | 54 / 0.0 | 55 / 0.4 | 80 / 13.0 |
| forgekin | 58 / 0.0 | 56 / 0.0 | 66 / 2.4 |
| melodin | 56 / 0.0 | 58 / 1.0 | 83 / 13.4 |
| noxling | 55 / 0.0 | 54 / 0.0 | 73 / 7.8 |
| terran | 56 / 0.0 | 54 / 0.0 | 74 / 7.4 |
| umbral | 54 / 0.0 | 54 / 0.0 | 79 / 11.8 |
| undra | 55 / 0.0 | 54 / 0.0 | 63 / 3.0 |
| zephyrin | 54 / 0.0 | 52 / 0.0 | 77 / 10.8 |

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
| Level 5 | 175 | 175 | 121 | 121 | 152 | 95 |
| Level 6 | 268 | 208 | 198 | 198 | 237 | 177 |
| Level 7 | 418 | 358 | 348 | 288 | 387 | 327 |
| Level 8 | 453 | 393 | 461 | 401 | 507 | 447 |
| Level 9 | 541 | 404 | 473 | 358 | 417 | 290 |
| Level 10 | 761 | 443 | 656 | 533 | 719 | 588 |
| Last quest handed in | 1877 | 1213 | 1553 | 1086 | 1614 | 1140 |
| After a last walk past the keepers | - | 253 | - | 219 | - | 284 |

A dash means that nobody got there one level at a time, or that nobody went.

| Keepsake | Coins | Keeper | careful | average | poor |
|---|---|---|---|---|---|
| Lantern Street Lamp | 40 | Mira's Counter | 100%, level 9.0 | 100%, level 8.4 | 100%, level 8.0 |
| Lyra's Herb Pouches | 60 | Nimwe's Basket | 100%, level 5.0 | 100%, level 6.0 | 100%, level 4.0 |
| Meadowlight | 120 | Dunmar's Rack | 100%, level 9.0 | 100%, level 10.0 | 100%, level 9.9 |
| Mirelle's Pocket Index | 150 | Mira's Counter | 100%, level 9.5 | 100%, level 10.0 | 100%, level 10.0 |
| Moonmere Orb | 260 | Selune's Tea Shelf | not yet | not yet | not yet |
| Lantern's Oath | 260 | Dunmar's Rack | 100%, level 10.0 | 100%, level 10.0 | 100%, level 10.0 |
| Bridgeweaver's Cloak | 320 | Nimwe's Basket | 100%, level 10.0 | 100%, level 10.0 | 98%, level 10.0 |
| Emberhand Harness | 380 | Tamsin's Peg Board | not yet | not yet | not yet |
| Mirror Lake Mantle | 380 | Selune's Tea Shelf | not yet | not yet | not yet |
| Mirror Lake's Edge | 420 | Dunmar's Rack | 71%, level 10.0 | not yet | 4%, level 10.0 |
| High Quarter Guard | 450 | Dunmar's Rack | not yet | not yet | not yet |
| Crucible's Tongue | 520 | Dunmar's Rack | not yet | not yet | not yet |
| Last Light of Thorn Court | 800 | Dunmar's Rack | not yet | not yet | not yet |

All of them together cost 4160 coins. The keepers on the Forge and Moonmere are not on the way of the story, so the
simulated player never sees them.

## Left over at the end

| | careful | average | poor |
|---|---|---|---|
| Coins | 253 | 219 | 284 |
| Rank | 3 | 3 | 3 |
| Bristle Tusk | 2 | 1 | 1 |
| Witch's Thorn | 0 | 0 | 0 |
| Briar Seed | 3 | 2 | 2 |
| Briar Tonic | 0 | 0 | 0 |
| Carrot | 4 | 1 | 1 |
| Copper Ore | 0 | 0 | 0 |
| World Tree Dust | 5 | 3 | 4 |
| Golem Heart | 1 | 1 | 1 |
| Forge Iron | 0 | 0 | 0 |
| Lyra's Mint Salve | 4 | 2 | 0 |
| Mirror Lake Tea | 1 | 1 | 1 |
| Cloister Horn | 3 | 2 | 2 |
| Mira's Pier Stew | 1 | 0 | 0 |
| River Fish | 3 | 0 | 0 |
| Slime Gel | 0 | 0 | 0 |
| Gatewarden's Cup | 0 | 0 | 0 |
| Wendigo Antler | 5 | 4 | 4 |
| Ridge Pelt | 8 | 3 | 3 |

## Nobody gets stuck

Whoever falls on a hunt of the story gets a knot from the second fall on (`Rules/Mercy`): 15% more power and 12% less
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
| Slime | 1 | wood +0 | 3 s | 127 | 3 s | 7 | 15 |
| Briar Spitter | 4 | iron +1 | 4 s | 280 | 4 s | 12 | 11 |
| Ridge Wolf | 6 | iron +1 | 6 s | 480 | 6 s | 13 | 12 |
| Bristle Boar | 3 | iron +1 | 7 s | 400 | 7 s | 15 | 8 |
| Oni Warrior | 8 | iron +1 | 14 s | 1350 | 14 s | 18 | 10 |
| Wild Wendigo | 8 | iron +1 | 17 s | 1700 | 17 s | 22 | 8 |
| Bramble Witch | 9 | fae +1 | 100 s | 12900 | 102 s | 26 | 7 |
| Thorn Golem | 10 | fae +1 | 190 s | 26600 | 191 s | 30 | 7 |
