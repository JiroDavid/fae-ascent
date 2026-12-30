# The road band

Three kinds, one atlas. Models `art/mobs/bandits.py`, clips `art/combat/r6/bandits6.py`, pictures
`art/mobs/bandits_stage.py`. Playable in the lab: `LabGoTo` `camp` (all four at a fire, -180 0 180) or one kind name (one man).

| | Road Cutter | Road Bowman | Band Captain |
|---|---|---|---|
| Kind | `road_cutter` | `road_bowman` | `band_captain` |
| Read at 40 studs | peaked hood, red mantle on the left shoulder, falchion held out | tall canted bow, long hood tip, quiver | banner over his head, one great pauldron, slab cleaver |
| `stand` | 3.0 | 3.0 | 3.36 (the same blocks, 1.12 as large) |
| Stride: walk, run (studs) | 3.5, 8.6 | see clips | see clips |
| Suggested walk, run (studs/s) | 6, 15 | 6, 17 | 5, 13 |

The Captain: a gate sergeant of Aster who walked off with what he could carry. A forge fire took the left of his face, so
an iron half mask; the pauldron is a gate knight's, the sash is Aster's colour, faded. The banner is his own.

The worn `bandit` in the game today now plays the Cutter's clips (`bandits6.py --export --bandit`, the mantle track left
out); its three attacks keep their lengths and marks. `bandit.luau` of before is in git.

Triangles on top of nothing (blocks included): Cutter 2747, Bowman 2550, Captain 3789.

## Timing

Seconds from the start of the attack. `release` and `hit` are marks in the clips and have to be the same in `Mobs.luau`.
Reach is measured from his middle to the point of the weapon at the hit (travel comes on top), arc is what the point
sweeps. Parry: a perfect guard at the hit. Block: a held guard. Jump: clears it.

| Attack | Warning (start to release) | Hits | Length | Recover from | Reach, arc | Parry | Block | Dodge | Jump |
|---|---|---|---|---|---|---|---|---|---|
| Cutter `string` | 0.62 | 0.70, 1.15, 2.10 (third held) | 3.50 | 2.23 | 7.0 to 7.6, flat, flat, overhead | each | yes | roll through the third | no |
| Cutter `lunge` | 0.72 | 0.92 | 2.20 | 1.07 | 8.8 + 14 travel, a line | late | yes | side step, best | no |
| Cutter `riposte` | 0.45 | 0.53 | 1.60 | 0.67 | 7.2 + 3, wide flat cut | hard | yes | back | no |
| Cutter `shove` (pommel) | 0.55 | 0.65 | 1.50 | 0.78 | 4.5 + 2, front | yes | no: it stuns a held guard | step back | no |
| Cutter `late` | 0.90, a false start at 0.67 | 1.00 | 2.40 | 1.13 | 7.2 + 3, overhead | wait for the second glint | yes | roll | no |
| Bowman `aimed` (kneels) | 0.93 | 1.00 | 2.40 | 1.17 | arrow | yes, arrow back is not needed | yes | roll or strafe | yes |
| Bowman `volley` (two arrows high) | 0.88 | 0.95, 1.80 | 3.00 | 1.93 | rain, 5 studs round where you stood | no | no | walk out | no |
| Bowman `swipe` | 0.42 | 0.50 | 1.70 | 0.60, hops 9 back | 4.9, front | yes | yes | back | no |
| Captain `cleave` | 0.92, held overhead | 1.03 | 2.90 | 1.13, stuck until 1.95 | 8.1 + 2.5, narrow | yes | half: the guard stops half as much | to the side | no |
| Captain `sweep` | 0.75 | 0.88 | 2.50 | 1.00 | 8.4, about 200 degrees at chest height | yes | yes | under it (roll) | yes |
| Captain `kick` | 0.48 | 0.57 | 1.50 | 0.70 | 4.7, front | no | breaks guard | back or side | no |
| Captain `rush` (shoulder) | 0.80 | 1.10 | 2.60 | 1.33 | 4.6 + 15 travel, 2 wide | late | yes, pushed | to the side | no |
| Captain `whistle` | 0.55 | 0.60 (no damage) | 1.80 | 1.23 | the whole band | - | - | - | - |

"no" is `guard = "ignore"` on the row, "breaks" is `guard = "break"`, "half" is `guard = "half"` (a perfect block still
works with the last two).

The rows are in `Data/Mobs`. Differences from the table: the rush is a charge that starts from 7 to 10 studs and
hurts whoever it runs into; the sweep can only be jumped, not ducked.

## Other clips

`idle`, `ready`, `stroll`, `walk`, `walk_back`, `walk_left`, `walk_right` (circling), `run`, `alert` and `up` (notice),
`guard`, `parry` (he parries), `stagger` (his blow is parried: arm thrown high, open 1.1 s, the Captain 1.4 s),
`hit_light_*`, `hit_heavy_*`, `kneel` (posture broken: down by 0.33 s, then 4.6 s of heavy breathing, held, not a loop),
`rise`, `launched`, `slammed`, `downed`, `pinned` (finisher victim), `death_full`, `falter` (the Captain is down),
`home_fire` (warms his hands), `home_talk`, `home_watch`.

The homes (`fire`, `talk`, `watch`) are in `Data/HomeLife`; the arrow in the clips only shows the draw, the shot
itself is the server's projectile.

## How a fight with the band should go

For the server work. The aim: you always know whose turn it is, and there is always one thing to do.

**Places.** Cutters hold 9 to 10 studs and circle (`walk_left`, `walk_right`), never two within 4 studs of each other,
and spread so that one is at the side of the player's view, none further than 120 degrees from another player could
see. The Captain walks straight in, at 11. The Bowman holds 30 to 45, behind the others, and moves when a friend is in
his line.

**Turns** (on top of `Rules/Turns`): at most one melee attack aimed at a player at a time, and one arrow. Blows of two
men at one player are at least 0.6 s apart. A Cutter waits 0.8 to 1.5 s after the last man's recover before he starts.
Nobody starts a heavy attack while the player is staggered. An arrow is not loosed during a held attack (`late`,
`cleave`): the two warnings would have to be read at once.

**Off screen.** A man outside the camera does not start anything but the shove or a normal first cut, and only with his
warning sound.

**The Bowman.** Shoots from the knee only with 14 studs or more. Somebody inside 8: `swipe`, hop, run to 30. After the
hop he needs 2 s before he draws again, so the chase is rewarded.

**The Captain whistles** when the fight begins and then every 14 to 18 s, only with two or more of his men up and the
player further than 8 from him. After `hit` of the whistle, the men attack together: two Cutters start 0.25 s apart and
the Bowman looses in the gap, once; then 3 s in which only one man acts. The whistle is the player's chance: 1.2 s of
open Captain.

**When the Captain falls** every man plays `falter` (2.5 s, can be hit, takes it as a free opening), then fights on
weaker: no `late`, longer waits (1.5 to 2.5 s), block less, and the last Cutter alive backs off under a quarter health
and may run for his leash.

**Numbers.** One player: a Cutter and a Bowman, or two Cutters. The full band (two Cutters, Bowman, Captain) is a camp
fight for about player level of the field or two players.

## In the code

`Rules/Band` holds all of the above (`tests/band.spec`); `MobService` joins a man to it, asks it before an attack and
passes on blows, deaths and what a man senses. "Off screen" is judged by where the player's body faces, the server does
not know the camera. An attack that starts outside the
camera has a second, higher warning (`warn_behind`, client/MobWarn). Running for the leash after the captain falls is
not made.

## In the main map

Behind `Features.NewMobs` (BoolValue `ReplicatedStorage.NewMobs`, off in the main place, on in the lab). `Data/NewMobs`
holds the field "Toll Road" (levels 6 to 8, on the way from Elderwood Dock to Wolf Ridge) and three camps off the road:
`toll_gate` -4841 -272 (Cutter, Bowman), `toll_crossing` -4876 -364 (two Cutters), `toll_house` -4932 -444 (the full
band). `server/Map/BandCamps` builds the fire, the cover and each camp's set, and moves a camp up to 24 studs if its ground is not flat.
The same switch gives Boar Woods the `bristle_boar`. Kills of the band count as `bandit`, of the Bristle Boar as `boar`.
The templates of the models have to be in `ReplicatedStorage.Meshes.Mobs` (`tools/creature_studio.luau`).
