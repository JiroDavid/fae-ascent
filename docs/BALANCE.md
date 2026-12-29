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
| Horns in the Cloister | 8.0 | 5.2 | 3.3 | 6.0 | 0.0, 0 |
| The Hungry Antlers | 9.0 | 6.0 | 3.9 | 5.0 | 0.0, 0 |
| The Bramble Witch | 9.6 | 8.8 | 6.5 | 1.0 | 0.0, 0 |
| The Thorn Golem | 10.0 | 11.5 | 8.2 | 1.0 | 0.0, 0 |
| Bounties, each evening | 5.0 | 4.9 | 3.3 | 9.5 | 0.0, 0 |

### average

| Quest | Level | Minutes | Walking | Kills | Fights lost |
|---|---|---|---|---|---|
| First Blade | 1.0 | 2.6 | 1.9 | 3.0 | 0.0, 0 |
| A Sharper Edge | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Earn Your Supper | 2.0 | 1.0 | 0.6 | 0.0 | 0.0, 0 |
| The Shadow at the Gate | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Iron over Wood | 2.0 | 2.7 | 2.0 | 4.0 | 0.0, 0 |
| The First Crossing | 3.0 | 2.0 | 1.7 | 0.0 | 0.0, 0 |
| Tusks on the Path | 3.0 | 4.6 | 3.1 | 6.0 | 0.0, 0 |
| Frayed Ropes | 4.0 | 2.7 | 1.6 | 6.0 | 0.0, 0 |
| A Howl on the Ridge | 6.0 | 4.9 | 3.2 | 10.0 | 0.0, 0 |
| Horns in the Cloister | 8.0 | 5.7 | 3.3 | 6.0 | 0.0, 0 |
| The Hungry Antlers | 8.0 | 5.5 | 3.0 | 5.0 | 0.0, 0 |
| The Bramble Witch | 9.0 | 9.7 | 6.4 | 1.0 | 0.1, 3 |
| The Thorn Golem | 10.0 | 13.5 | 8.5 | 1.0 | 0.2, 3 |

### poor

| Quest | Level | Minutes | Walking | Kills | Fights lost |
|---|---|---|---|---|---|
| First Blade | 1.0 | 2.6 | 1.9 | 4.0 | 0.0, 0 |
| A Sharper Edge | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Earn Your Supper | 2.0 | 1.0 | 0.6 | 0.0 | 0.0, 0 |
| The Shadow at the Gate | 2.0 | 0.2 | 0.0 | 0.0 | 0.0, 0 |
| Iron over Wood | 2.0 | 2.7 | 2.0 | 4.0 | 0.0, 0 |
| The First Crossing | 3.0 | 2.0 | 1.7 | 0.0 | 0.0, 0 |
| Tusks on the Path | 3.0 | 2.9 | 1.5 | 6.1 | 0.2, 1 |
| Frayed Ropes | 4.1 | 2.7 | 1.6 | 6.0 | 0.0, 1 |
| A Howl on the Ridge | 6.0 | 5.6 | 3.3 | 9.9 | 0.1, 1 |
| Horns in the Cloister | 8.0 | 7.4 | 4.2 | 6.2 | 0.6, 2 |
| The Hungry Antlers | 8.0 | 9.6 | 5.6 | 5.6 | 1.8, 4 |
| The Bramble Witch | 9.0 | 18.9 | 10.7 | 1.0 | 3.4, 5 |
| The Thorn Golem | 10.0 | 25.3 | 12.2 | 1.0 | 3.2, 6 |

## Every race

Minutes for the whole floor / fights lost.

| Race | careful | average | poor |
|---|---|---|---|
| cindren | 56 / 0.0 | 55 / 0.0 | 77 / 7.4 |
| felyn | 57 / 0.0 | 57 / 0.8 | 92 / 14.2 |
| forgekin | 59 / 0.0 | 55 / 0.0 | 70 / 4.2 |
| melodin | 57 / 0.0 | 58 / 1.4 | 92 / 14.6 |
| noxling | 57 / 0.0 | 55 / 0.0 | 74 / 7.0 |
| terran | 57 / 0.0 | 54 / 0.0 | 78 / 6.4 |
| umbral | 57 / 0.0 | 56 / 0.4 | 88 / 12.0 |
| undra | 57 / 0.0 | 54 / 0.0 | 72 / 5.2 |
| zephyrin | 57 / 0.0 | 53 / 0.0 | 87 / 12.0 |

## Level on arrival

| Field | Sign | careful | average | poor |
|---|---|---|---|---|
| Slime Meadow | 1-3 | 1 | 1 | 1 |
| Boar Woods | 3-6 | 4 | 3 | 3 |
| Wolf Ridge | 6-8 | 6 | 6 | 6 |
| Ruined Cloister | 8-10 | 8 | 8 | 8 |
| Bramble Hollow | 10 | 9-10 | 9 | 9 |
| Thorn Court | 10 | 10 | 10 | 10 |

## Coins

Coins in the bag on reaching a level, before and after the keepsakes. Before: he buys only what the fights ask for.
After: he also drinks before a boss and saves for the cheapest keepsake he passes.

| Moment | careful, before | after | average, before | after | poor, before | after |
|---|---|---|---|---|---|---|
| Level 2 | 15 | 15 | 15 | 15 | 15 | 15 |
| Level 3 | 70 | 70 | 70 | 70 | 70 | 70 |
| Level 4 | 122 | 122 | 43 | 43 | 73 | 73 |
| Level 5 | 135 | 135 | 126 | 126 | 157 | 101 |
| Level 6 | 228 | 168 | 203 | 203 | 243 | 183 |
| Level 7 | - | - | - | - | - | - |
| Level 8 | 378 | 318 | 353 | 293 | 392 | 332 |
| Level 9 | 522 | 462 | 545 | 456 | 579 | 471 |
| Level 10 | 909 | 488 | 854 | 595 | 925 | 640 |
| Last quest handed in | 1997 | 1422 | 1741 | 1165 | 1812 | 1228 |
| After a last walk past the keepers | - | 261 | - | 138 | - | 104 |

A dash means that nobody got there one level at a time, or that nobody went.

| Keepsake | Coins | Keeper | careful | average | poor |
|---|---|---|---|---|---|
| Lantern Street Lamp | 40 | Mira's Counter | 100%, level 9.5 | 100%, level 9.0 | 100%, level 9.1 |
| Lyra's Herb Pouches | 60 | Nimwe's Basket | 100%, level 5.0 | 100%, level 6.0 | 100%, level 4.1 |
| Meadowlight | 120 | Dunmar's Rack | 100%, level 9.8 | 100%, level 9.2 | 100%, level 9.2 |
| Mirelle's Pocket Index | 150 | Mira's Counter | 100%, level 9.8 | 100%, level 10.0 | 100%, level 10.0 |
| Moonmere Orb | 260 | Selune's Tea Shelf | not yet | not yet | not yet |
| Lantern's Oath | 260 | Dunmar's Rack | 100%, level 10.0 | 100%, level 10.0 | 100%, level 10.0 |
| Bridgeweaver's Cloak | 320 | Nimwe's Basket | 100%, level 9.2 | 100%, level 10.0 | 100%, level 9.8 |
| Emberhand Harness | 380 | Tamsin's Peg Board | not yet | not yet | not yet |
| Mirror Lake Mantle | 380 | Selune's Tea Shelf | not yet | not yet | not yet |
| Mirror Lake's Edge | 420 | Dunmar's Rack | 98%, level 10.0 | 67%, level 10.0 | 96%, level 10.0 |
| High Quarter Guard | 450 | Dunmar's Rack | not yet | not yet | not yet |
| Crucible's Tongue | 520 | Dunmar's Rack | not yet | not yet | not yet |
| Last Light of Thorn Court | 800 | Dunmar's Rack | not yet | not yet | not yet |

All of them together cost 4160 coins. The keepers on the Forge and Moonmere are not on the way of the story, so the
simulated player never sees them.

## Left over at the end

| | careful | average | poor |
|---|---|---|---|
| Coins | 261 | 138 | 104 |
| Rank | 3 | 3 | 3 |
| Bristle Tusk | 2 | 2 | 2 |
| Witch's Thorn | 0 | 0 | 0 |
| Briar Seed | 6 | 5 | 5 |
| Briar Tonic | 0 | 0 | 0 |
| Carrot | 4 | 1 | 1 |
| Copper Ore | 0 | 0 | 0 |
| World Tree Dust | 3 | 2 | 3 |
| Golem Heart | 1 | 1 | 1 |
| Forge Iron | 0 | 0 | 0 |
| Lyra's Mint Salve | 4 | 2 | 0 |
| Mirror Lake Tea | 1 | 1 | 1 |
| Cloister Horn | 3 | 3 | 3 |
| Mira's Pier Stew | 1 | 0 | 0 |
| River Fish | 3 | 0 | 0 |
| Slime Gel | 0 | 0 | 0 |
| Gatewarden's Cup | 0 | 0 | 0 |
| Wendigo Antler | 4 | 3 | 3 |
| Ridge Pelt | 7 | 3 | 2 |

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
