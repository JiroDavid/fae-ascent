# Switching combat and quests on in the main map

> **2026-12-30:** done. The main place runs with every `...Mode` switch and `NewMobs` on (saved, not published). All enemy
> meshes are uploaded; `tools/creature_studio.luau` and `tools/weapon_studio.luau` build them in Edit. The main place cannot
> read localhost, so paste their code. The rest of this page is how it was before and how to undo it.

Written 2026-12-29 from read-only casts in the open place and from the code. Nothing here has been played yet.
"Checked in Edit" means casts in the saved place; "not verified" means it needs Play.

Four switches live in `default.project.json`, all `false`: `CombatMode`, `QuestsMode`, `RoutesMode`, `ArenasMode` (BoolValues in
`ReplicatedStorage`, read once at start by `src/shared/Features.luau`). Never put `LabMode` into the main place: it also
turns on the lab's free skills and speed and turns the camps off.

## What is ready and what is not

| Thing | State |
|---|---|
| Flags, spawn points, spawn check, routes, dock prompts, chair key | in the repo, off or harmless |
| Scripts in the saved place | old: they must be synced first (step 1) |
| Slime and oni meshes | ids are in `CombatMeshes`, built at start; not in the stash |
| Boar, wolf, wendigo meshes | rigs name them, `CombatMeshes` has no ids: **these enemies are left out** |
| Spitter, Bramble Witch, Thorn Golem | rigs name no meshes yet: **left out** |
| Quest chain | stops at the first quest that hunts one of those (Boar Woods). The Aster part needs only slimes |

So combat can go on now with slimes and oni. Quests can go on now only if a chain that ends at the Boar Woods is
acceptable; otherwise wait for the meshes. For a private test the workspace attribute `StandIns = true` (set before
the server starts) lets the missing kinds in as plain balls.

## The order

Do one step, check it, then go on. Undo is always possible by itself.

### 0. Save a way back
- Do: save a copy of the place file under another name; note the commit that is checked out.
- Check: the copy opens.
- Undo: this is the undo of everything below.

### 1. Sync the scripts, all switches false
- Do: sync the repo into the place with Rojo.
- Check: `ReplicatedStorage` has `CombatMode`, `QuestsMode`, `RoutesMode`, `ArenasMode`, all false, and no `LabMode`. Play: walking,
  talking, the ferry and the drinks work, no red in the output, no `workspace.Mobs`.
- Undo: the copy from step 0.

### 2. The docks: one prompt at a time
Already active, it needs no switch. The post and the ferryman stand 7.9 to 8.5 studs apart and both ask for T
(reach 14 and 10). `src/client/DockPrompts.client.luau` turns off the further one, on this client only.
- Check at all five docks: walk from the post to the ferryman and back. One prompt shows, it changes about halfway and
  does not flicker. T at the post opens the ferry menu, T at the man talks.
- Undo: delete that one script.

Other T prompts in reach of each other: Pip and the two people beside him (19.6 studs apart), Sylvan and Aeris (17).
Neither sits on top of the other; the engine shows one per key.

### 3. The meshes
`CombatAssets.ensure()` takes each mesh of `CombatMeshes` from `ReplicatedStorage.Meshes`, else from
`ServerStorage.CombatStash`, else builds it from its id.
- The stash has 73 of the 94 (30 SkillFx, 41 HeldWeapons, Katana, Oni) and their ids equal the list. The rest are the
  slime and oni body parts, built from ids at each start.
- Trap: the stash wins by name. When a mesh gets a new id, replace or delete it in the stash too.
- Check: the output has no `CombatAssets: mesh ... did not load`; that line means the place owner may not use the id.
- For boar, wolf and wendigo: upload, add the entries with `folder = "Mobs"` to `CombatMeshes.luau`. Nothing else is
  needed, they appear by themselves once their meshes are there.
- Undo: nothing was changed in the place, the copies exist only while the server runs.

### 4. The spawn points, before anybody can fight
`SpawnMarks.build()` runs in the combat block before `MobService`. It judges each point of `Data/Spawns.luau` again
(`Rules/SpawnCheck`) and makes `workspace.MobSpots`, one marker for one enemy.

| Field | Kind | Points | Quest asks |
|---|---|---|---|
| Slime Meadow | slime | 12 | 3 |
| Boar Woods | boar | 9 | 6 |
| Boar Woods | spitter | 6 | 6 |
| Wolf Ridge | wolf | 9, in packs of 3 | 9 |
| Ruined Cloister | oni | 6 | 6 |
| Ruined Cloister | wendigo | 5 | 5 |
| Bramble Hollow | Bramble Witch | 1, arena 56 | 1 |
| Thorn Court | Thorn Golem | 1, arena 72 | 1 |

- Checked in Edit: all 49 points pass, and every one has a path on foot from the middle of its field.
- Check: run this in the command bar in Edit after step 1. It changes nothing and should print only the last line.

  ```lua
  local bad = 0
  for _, s in require(game.ServerScriptService.Server.Map.SpawnMarks).check() do
      if s.problem then bad += 1 print(s.kind, s.x, s.z, s.problem) end
  end
  print(bad, "bad points")
  ```
- When the ground is rebuilt near a field, run it again. A point that went bad is left out with a warning.
- Undo: `CombatMode` off.

### 4b. Workspace.UseFixedSimulation off
Found in Play on 2026-12-29. `Workspace.UseFixedSimulation` was Enabled in the main place. The engine then writes the
joints after `RunService.PreSimulation`, so no pose that a script sets ever shows: attacks, dodges and hit reactions run
and nobody moves an arm. Scripts and the command bar cannot read or change it, only the Properties panel can.
- Do: select Workspace, set `UseFixedSimulation` to Disabled in Properties, as in the lab, and save.
- State: Disabled in the main place since 2026-12-29. Look again after a copy of the place was restored.
- Check: in Play with combat on, a light attack swings the weapon arm.
- Undo: back to Enabled in the same panel.

`Workspace.SignalBehavior` is Deferred in the main place and Immediate in the lab. In the main place the handler of a
signal runs a little later in the same frame, never inside the line that caused it. Code must not set something and read
on the next line what a handler makes of it. What works in the lab is therefore not proven for the main place.

### 5. CombatMode on
- Do: `"CombatMode"` to `true` in `default.project.json`, sync.
- Check, in this order:
  1. The output: no errors; `SpawnMarks: ... waits for its meshes` for the kinds that are still missing.
  2. `workspace.Mobs` holds 12 slimes and 6 oni; nobody stands in a wall, on a roof or in water.
  3. The three dummies stand on the paving of the Barracks Yard (ground 223.8, 224.6, 225.3; they are put on the
     sampled map, which is at most 0.2 lower).
  4. Fight a slime, die, wake at the camp of that island. Camps: Pip, Aeris, Brannoc, Ondo.
  5. Keys: chairs ask for L instead of E while combat is on, because E is a skill (`SeatService`). 2,210 seats, 1,027 have a saved
     prompt; both kinds are changed when the server starts.
  6. `MoveGuard` works in the live game, but in Studio only with the workspace attribute `MoveGuard = true`. Test with
     it on: roll, vault, hop, ride the ferry.
- Undo: `CombatMode` to `false`, sync.

### 6. The bosses
They need their meshes (step 3). Both arenas are dry open ground and their middles pass the spawn check.
- Check: the ring of the arena lies on the ground the whole way round, the boss bar shows inside and goes outside, the
  boss comes back after its respawn time.
- Undo: remove its entry from `Data/Spawns.luau`; it then has no marker.

### 6b. ArenasMode on: a place for each boss
Independent of the other switches. `Map/ArenaBuild` builds Thorn Court and Bramble Hollow into `workspace.BossArenas`
and the homes of the six ordinary enemies into `workspace.MobHomes` while the server starts; `docs/BOSS_ARENAS.md` says what stands where. A kit whose id is 0 in `Data/Arenas.luau` is left out with
its colliders, so the switch does nothing before the uploads.
- Do: put the ids into `src/shared/Data/Arenas.luau`, `"ArenasMode"` to `true`, sync.
- Check: no line that begins with `arenas:` in the output; `ServerStorage.ArenaHidden` holds 15 + 18 models and 3 for the homes; both
  bosses sleep facing the way in; walk through the gate, along the rim and out at every gap; a floor warning can be read
  over the flags and the petals; the camera does not jump at the walls.
- The tower gate next to Keeper Olwen comes with it once `src/shared/Data/TowerGate.luau` has its ids: check it before, during and
  after "The Shadow at the Gate", from the back too, and by night.
- Check the homes: no enemy walks into one on its way back; walk into the den, the birches and the camp and out again.
- Undo: `ArenasMode` to `false`, sync. The trees are back, nothing in the place was changed.

### 7. QuestsMode on
- Do: `"QuestsMode"` to `true`, sync. Combat has to be on, the first quest hunts slimes.
- Check: the chain from Pip on, as far as the enemies exist; the marker leads to the right place; accept and hand in at
  each person. Quest progress is in the save with the switch off as well.
- People: all 26 named NPCs have ground under their feet within 1.6 studs (checked in Edit; Shiori and Nerin
  stand on piers that are laid when the server starts, now before the people come). `NpcRigService` casts to the floor
  for everybody, so Hilda (54.26) and Brannoc (12.00) stand on it and not at the heights in `NpcCast`. The two on the
  stage of the Melodin Quarter had a fixed height 2.6 studs over the deck and are cast now as well.
- Undo: `QuestsMode` to `false`, sync.

### 8. RoutesMode on
Independent of the other two. `PerchRoutes.build()` puts 39 markers of `Data/Perches.luau` into `workspace.Routes` and
tags what must not be climbed (`NoClimb`).

| Route | Island | Markers |
|---|---|---|
| records hall | Aster | 7 |
| harbour warehouse, fish market | Aster | 3 + 2 |
| baker's row | Aster | 3 |
| plaza arcade | Aster | 4 |
| elderwood shop | Elderwood | 5 |
| ember terraces, basalt pillar | The Forge | 5 + 2 |
| harbour town shops, teahouse | Moonmere | 4 + 4 |

- Checked in Edit: height, room to stand, and the whole flight of every hop with the body `Probe` uses, both ways. One
  hop of the records hall (the sixth marker) has no way back; you drop to the street there.
- `NoClimb` stops ledges only. The hop needs a marker, so a place without one cannot be hopped to.
- The docks have no route: nothing there has two tops in reach of each other above the deck. The fish market and the
  warehouse are the nearest.
- Elderwood has one route: most of its roofs are too steep to land on or too high over the street.
- Check: each route once up and back, and that the marker is seen from the start. Output: no `PerchRoutes:` warnings.
- Undo: `RoutesMode` to `false`, sync.

### 9. Streaming
On in the place: least 64 studs, target 2048, parts leave when memory is short, and the character pauses where nothing
is loaded. Nothing has to change. The bodies of enemies are atomic models and `MobView` drops one that left.
- Check: hop a route and fight on a phone or with the device simulator; `RequestStreamAroundAsync` runs before the camp
  and the ferry put a player down. Not verified: whether 64 is enough on a weak phone.

### 10. Collision groups
Nothing to do. The place has only `Default` and no code asks for another. Enemies are anchored, do not collide and use
casts; players collide with each other as before.

## The fields at night
Hunting fields in Elderwood get more moonlight at night (`Rules/NightSight`, laid on in `LookBlend.compute`); fighters
get a faint rim and enemies lit eyes (`NightSight.luau`, `MobEyes.luau`). The city, the meadow and the towns keep their
look. To compare in Studio: workspace attribute `ClockOverride` = 0 for midnight, and `NightFieldK` = 0 for the field
without the extra light, 1 as it ships, 1.5 for more.

## Folders the code expects

Made by code when missing: `ReplicatedStorage.Remotes`, `ReplicatedStorage.Meshes.*`, `workspace.Mobs`, `Dummies`,
`Npcs`, `Ferry`, `GatherNodes`, `MobSpots`, `Routes`. Must already be in the place: `ServerStorage.CombatStash` (else all
meshes are built from ids, which is slower) and the built map. `workspace.DummySpots` is optional and must stay absent.

## Open, for others

- Keys: settled, see `docs/CONTROLS.md`.
- Water: an enemy stops at the shore, waits 2.5 seconds and goes home; blows out of the water from where it cannot
  answer glance off. In the place the water near the meadow (42 studs) and the cloister (76) is the sea at the foot of
  cliffs of 75 to 85 studs. By the code an enemy may still follow somebody down such a cliff, because only a step of
  more than 5 studs is refused and each frame is a short one: not verified.
- The points sit still in `Data/Spawns`: an enemy always comes back to the same place. That is intended for now.
