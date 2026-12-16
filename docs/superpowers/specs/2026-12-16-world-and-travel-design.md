# Fae Ascent: world layout and travel

Status: draft, awaiting Jiro's approval. Date: 2026-12-16.
Changes the "one Floor 1 town for everyone" design. Lines marked (call) are Claude's proposals.

## Current priority (Jiro, 2026-12-16)
Map design only. Boats, flight, fast travel and other systems are not built yet. The map must leave room for them: docks and sea lanes, skylines that look right from the air, spots for fast travel points, combat areas clear of towns.

## Intent
Nine races need homes that fit them, without the cost of nine hubs. Players wake up at home, leave it after the tutorial, and earn flight out in the wider world.

## Goals
- Each player starts somewhere that belongs to their race.
- Sailing matters early, and flight feels earned.
- One shared world that feels busy with a small playerbase.
- Runs on phones.

## Non-goals for the first version
- Sea monsters, ship combat, loot or fishing on the water.
- Nine separate hubs.
- Race rank mastery and questlines (designed separately).

## Failure
- Flight can be used to cheese combat.
- Crossings feel like a chore.
- A new player gets stuck and cannot reach Aster.

## World
One Roblox place. Sea, with Aster in the middle and three large homeland islands. Homeland names are placeholders.

| Homeland | Races | Others visit for |
|---|---|---|
| Forge Mountains | Cindren, Terran, Forgekin | weapons, armour |
| Elderwood | Zephyrin, Felyn, Melodin | potions, herbs, tea, pets |
| Moonmere | Undra, Noxling, Umbral | magic shop, scrolls, rare finds |

Each has a spawn, a quest master per race and its own vendors.

- (call) Each homeland is about 5,000 studs from Aster, a crossing of about 90 seconds.
- (call) Build one homeland first (Elderwood), prove the loop and performance, then the other two. Until then its spawn is used by all races.

## Player journey
1. Spawn in the homeland, pick up the race tutorial.
2. The quest master says to go and explore.
3. (call) Take a free starter boat to Aster.
4. Follow the main story in Aster and beyond.
5. Learn flight through the main story, about 2 to 3 hours of play in.

## Boats
- Players drive them, with seats for friends.
- First version is transport only. Later: a calm sea with islets, loot, fishing and the odd monster.
- After flight: autopilot or faster long crossings, decided later.
- (call) The server owns boat limits (speed, spawning, one boat per player).

## Flight
- Earned through the main story, never at spawn.
- No stamina cost.
- (call) Not usable in combat areas or while in combat.
- Built later. The world is laid out for it now, so edges and skylines must look right from the air.

## Fast travel
- Paid with coins, only to places already visited.
- Never in combat. (call) 10 seconds after dealing or taking damage, a few seconds to cast, cancelled by a hit, blocked in dungeons and boss arenas.
- (call) Optional Robux pass to waive the fee or shorten the cooldown.
- Server checks everything and streams the destination in before moving the character.

## Performance
- StreamingTargetRadius 1024 (now 2048), MinRadius 64, StreamOutBehavior Opportunistic.
- Try SLIM per building or block so distant islands stay visible.
- Client scripts must not assume distant parts exist.
- Streaming does not reduce server load: idle distant mobs and NPCs when nobody is near, and measure after each island.

## Approaches
| Question | Options | Chosen |
|---|---|---|
| Hubs | nine; three shared; three now and more later | three shared: far less building, busier |
| Places | separate places; one world; portals inside one place | one world: players stay together |
| Crossing | travel gates; sailing and flight | sailing and flight: gates make both pointless |
| Flight limit | stamina; unlock over time; free with sea rewards | unlock over time |

## To check before building
- What surrounds Aster now (mountains, gorge, viaduct) and what has to change for open sea.
- Movement scripts and the earlier stamina and combat zone limits, which are client-side only.

## Left to the builder
Island shapes, boat models and handling, prices, UI.
