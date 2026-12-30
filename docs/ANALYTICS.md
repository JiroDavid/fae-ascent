# What the game tells us about its players

Everything goes through `src/server/Services/AnalyticsLog.luau`, on the server, to Roblox's `AnalyticsService`. It is
off in Studio and in the lab, and a step taken there is not marked as taken. Look at it in the Creator Dashboard under
Analytics: Funnel, Economy and Custom. Charts need about a day, "View Events" shows the newest ones at once.

Nothing that is sent holds a name, a user id, a place on the map or anything somebody typed. Roblox itself knows which
player an event belongs to; we only add the race, the level band and the ids of things in the game.

## First steps (Onboarding funnel, `Data/Funnel.luau`)

Each counts once in a lifetime; the save remembers it in `seen`. Roblox counts every step before a later one as done, so
the share of a step that somebody left out is too high. The event "First time" below counts every step on its own.

| # | Step | When |
|---|---|---|
| 1 | join | he is on the server and his save is open |
| 2 | choose race | the race is in the save |
| 3 | first lesson | one of the eight first steps is learned (`Rules/Lessons`) |
| 4 | accept first quest | any quest |
| 5 | first hit | a blow of his lands on an enemy |
| 6 | first kill | an enemy he was paid for |
| 7 | level 2 | first level up |
| 8 | first quest handed in | any quest, not a bounty |
| 9 | first forge | a weapon or armour made, or a weapon made stronger |
| 10 | first gather | a carrot, a fish or copper |
| 11 | reach gate | took "The Shadow at the Gate" from Keeper Olwen |
| 12 | first finisher | a finisher the server allowed |
| 13 | first boss | paid for the Bramble Witch or the Thorn Golem |

| 14 | opening start | he stands before the tower gate (`Rules/Opening`) |
| 15 | opening duel | the one who fled the tower has fallen |
| 16 | opening shown | the gate has given its hand's width |
| 17 | training start | he stands before his trainer in his homeland (`Rules/Training`) |
| 18 | training done | all four lessons are over. The event "Training over" has the seconds and how it ended |

Once the game is public only add to the end.

## Floor 1 (funnel "Floor 1", `Data/FloorFunnel.luau`)

"choose race", then "take" and "finish" of every quest in the order of the story: 27 steps. This is where to look for the
quest at which people stop. It can be split by race.

## Coins (Economy, currency "Coins")

Added up by source and sent once a minute, and when somebody leaves. The balance is what he had after the last of them.
Field 1 is the race, field 2 the level band. If a server crashes the last minute is missing.

| From or to | Type | Item in the dashboard |
|---|---|---|
| enemies | Gameplay, in | slime, boar, ... |
| quests | Gameplay, in | id of the quest |
| bounties | TimedReward, in | id of the bounty |
| selling at a counter | Shop, in | id of the item |
| buying at a counter | Shop, out | id of the item |
| forging, sewing, cooking | Shop, out | id of the recipe |
| drinks and food at a bar | Shop, out | drink, food |
| a round for the house | Shop, out | house_round |

## Events (Custom)

Field 1 is always the race.

| Event | Value | Field 2 | Field 3 |
|---|---|---|---|
| Race chosen | 1 | | |
| First time | seconds since he joined this server | Step - (a first step) | |
| Fell | 1 | Enemy - (kind, "somebody in" a field, or "no enemy") | Level - (band) |
| Level reached | the level | | |
| Quest finished | his level | Quest - (id) | |
| Bounty finished | 1 | Bounty - (id) | |
| Enemies defeated | how many in this minute | Enemy - (kind) | |
| Item made | 1 | Recipe - (id) | |
| Skill learned | 1 | Skill - (id) | |
| Training over | seconds it took | End - (learned, skipped, fell, walked off or error) | |
| Rank reached | the rank | | |

## Limits of the service

| | Roblox takes | We use |
|---|---|---|
| Requests a minute | 120 + 20 for every player | 90 + 16; the rest waits a minute, first steps never wait |
| Currencies | 10 | 1 |
| Funnels | 10 | 2 |
| Steps in a funnel | 100 | 18 and 27 |
| Custom event names | 100 | 11 |
| Values of all fields | 8,000 | under 3,000 even counted as combinations |
| Items in the economy | 100 shown by name | 84 |

`tests/analytics.spec.luau` runs the service against a fake `AnalyticsService` and holds all of this. That the events
arrive in the dashboard can only be seen on a published server: not verified yet.

## Questions to ask it

- Where do new players leave? The first of the 18 steps with a big drop.
- Which enemy sends people away? "Fell" by enemy, next to the quest where the Floor 1 funnel drops.
- Is the pace of `docs/BALANCE.md` real? "First time" gives the seconds to each first step.
- Do coins pile up? The average balance and the biggest sinks, by level band.
