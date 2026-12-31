# Fae Lab

A separate local place for building and testing combat, skills, weapons, mobs, NPCs and character designs away from
the map. It runs the same code as the main game (`src/shared`, `src/client`, `src/server`) on a flat test floor, with
combat switched on.

## How the switch works

`src/shared/Features.luau` reads one thing: a BoolValue `ReplicatedStorage.LabMode`.

| Place | LabMode | `Features.Combat` |
|---|---|---|
| Main game (`default.project.json`, the Studio place) | absent | `false` |
| Lab (`lab/default.project.json`) | `true` | `true` |

With `Features.Combat == false` (the main game):

- Server (`src/server/init.server.luau`): `CombatAssets`, `MobService` and `CombatService` are not required at all, so
  their remotes (`UseMove`, `HitFx`, `Cast`, `Charge`, `Block`, `XpFx`, `Blocked`, `CollectOrb`) are never made and no mobs,
  dummies or status fields exist. `StatusService` is only used by those two.
- `SkillService` only serves `ChooseRace`; `UnlockSkill`, `RankUp`, `EquipSkill`, `EquipWeapon`, `DevMaxTree`,
  `RespecSkills` and `NewGod` are not made.
- `CharacterService` puts nothing in the hand and skill-tree bonuses (health, speed, stamina) count as 0.
  `PlayerDataService` sets `Armed` false and `WeaponType` nil. The save itself is untouched: weapons, skills and
  upgrades stay in it for when combat comes back.
- Client: `Combat.client`, `SkillTree.client`, `StatusFx.client` and `XpOrbs.client` return on their first lines.
  `Explore.client` takes over the two things `Combat.client` also did: the shoulder camera (now
  `ShoulderCamera.luau`, shared by both) and your own race walk. The bag has no Weapons tab, the HUD has no mana bar,
  the race screen hands out no weapon, the dev race swap has no Max skills button and the smith offers no blade upgrade.
- Meshes: the combat MeshParts are not in `ReplicatedStorage.Meshes` of the main place, so players never download them
  (see below).

The temporary flight (`DevFly.client`, Studio only, F), movement (sprint, double jump, glide, dash, wall run), NPCs,
quests, drinks, food, day cycle and weather are untouched.

## Build and open

**Do not build over an existing `lab/FaeLab.rbxl`.** The model templates (creatures, boss weapons, camp and arena kits) live
only in that file, and a build wipes them (it happened on 2026-12-30). New code goes in with `tools/lab_map.py` and
`tools/lab_load.luau`. After a build from nothing, run in Edit: `creature_studio`, `weapon_studio`, `warden_studio`,
`redroot_studio` and `toll_studio` from `tools/`, then save.

From the repo root, into a new file:

```
rojo build lab/default.project.json -o lab/FaeLab-new.rbxl
```

(`rojo` from rokit, or `../tools/rojo-7.7.1/rojo.exe` on Windows.) Open `lab/FaeLab.rbxl` in Studio and press Play.
To edit live, run `rojo serve lab/default.project.json` and connect the Rojo plugin to it (stop the main game's
`rojo serve` first, both use port 34872 unless you pass `--port`). `*.rbxl` is gitignored; the project and scripts are
tracked, so the lab always builds from the repo alone. Nothing here is published to Roblox.

## What is in the lab

| What | Where |
|---|---|
| `LabMode` (BoolValue, true) | `ReplicatedStorage.LabMode` |
| Flat floor (512 x 512, top at y 0), spawn at (0, 0, 40) | `Workspace.Baseplate`, `Workspace.SpawnLocation` |
| 6 practice dummies (20000 HP, respawn) | marker parts `Workspace.DummySpots.Dummy1-6`, spawned by `CombatService` |
| Slime and Oni zones | marker parts `Workspace.MobSpots.slime` / `oni` (zone = part centre, radius = half its width), floor pads `SlimePad`, `OniPad` |
| NPC yard | `Workspace.NpcYard`; the named NPCs are walked there 3 s after they finish building |
| Six block people in a row, one of each role | `workspace:SetAttribute("LabNpc", true)`, `lab/server/NpcRow.server.luau`, `docs/combat/BLOCK_NPC.md` |
| The Assayer's weighing hall, round a floor at (580, 0, 220); the pad at (36, 0.6, 40) takes you in | `lab/server/Assayer.server.luau`, `docs/combat/ASSAYER.md` |
| Day lighting (copied from the main place, 2026-12-22) | `Lighting` in `lab/default.project.json` |
| The training of your race with its trainer, on open ground at -120, -60 (choose a race and its weapon first; `LabFree` off, or the skill is not counted) | `workspace:SetAttribute("LabTraining", true)`, `src/server/Services/TrainingService.luau` |
| Test panel (`]`, or the Lab button) | `lab/client/LabPanel.client.luau` (client), `lab/server/Lab.server.luau` (server) |

The panel:

- **Weapons**: every weapon item in wood, iron and fae. Any race can hold any weapon in the lab. The tier is a preview
  (`CharacterService.previewTier`), the item itself is unchanged.
- **Race**: switch race. Its training weapon comes along, so its kit is on the keys at once.
- **World**: bring the named NPCs back to the yard, day (13:00), night (22:00), or let the clock run.
- **Kit moves of your race**: every combo hit and skill with its timing, price and whether its clip exists. Show lets the
  performer (`Workspace.Performer`, between the spawn and the dummies) do it, seen the way other players are seen.
- **Old skill tree attacks**: only used while you hold a weapon that is not your race's own.

The red and green buttons next to it take you to every boss and monster. The strip on the right is always there: the nine races, slow motion (1x to 0.1x, attribute `LabSpeed` on Workspace; moves,
gravity and hit reactions slow down together) and Free casting (no cooldown, mana or stamina), Fair fight, and Light GS / Dual blades / Spear (the weapons no race
button gives). The lab starts sunny at 13:00.

**Fair fight** (orange, on by default): a boss or monster button makes your health, armour, attributes and damage those
of the player that fight is made for (`Balance.TARGETS`, `src/shared/Rules/FairFight.luau`), with no relic or drink and
2 mint salves instead of the other food. Every weapon and move still works; the weapon in hand is only looks, damage is
the fair tier's. Dying puts you back at the same arena, whole, with the enemy reset, and counts `Try N`. Free casting
goes off when you enter; you may turn it on. "Back to start" or turning the chip off gives the level 60 test body back.
Walking to a boss without the buttons does not change anything.
Making moves: `docs/combat/AUTHORING.md`.

The rest of the game's own tools work as usual: K skill tree, N race swap, P max skills, B bag, F fly.

## Meshes

`src/shared/Data/CombatMeshes.luau` lists every MeshPart combat clones at runtime with its asset ids and properties
(30 skill effect meshes `SkillFx/fx2_*` and `fx3_*`, 41 held weapon meshes `HeldWeapons/HW_*`, `Katana`, `Oni`).
`src/server/Services/CombatAssets.luau` (`ensure()`, only called when combat is on) puts them into
`ReplicatedStorage.Meshes` before mobs and combat start:

1. if they are already there, nothing;
2. else copies them from `ServerStorage.CombatStash` (the main place);
3. else builds them with `AssetService:CreateMeshPartAsync` from the ids (the lab).

In the main place they were moved (not deleted) on 2026-12-22 from `ReplicatedStorage.Meshes` to
`ServerStorage.CombatStash`: the folders `SkillFx` (30 MeshParts, attribute `V2AssetId`) and `HeldWeapons`
(41 MeshParts), and the MeshParts `Katana` and `Oni`. `Sakura`, `Lantern`, `Shiba`, `Frog`, `Torii` and `Temple` stayed.
Older backups remain where they were (`ServerStorage.A2_Backup`, `ServerStorage.A2b_Backup`).

When a new combat mesh is uploaded, add it to `CombatMeshes.luau` (and, in the main place, to the stash or to
`ReplicatedStorage.Meshes`); the test `every held weapon mesh can be rebuilt in the lab` checks the held weapons.

## Things that behave differently in the lab

- There is no map. Map modules are in `ServerScriptService.Server.Map` but nothing builds them (`init.server.luau`
  never calls a builder). Map-only client scripts time out quietly.
- Townsfolk are built at their map posts, far away; only the named NPCs are brought to the yard.
- Quest accept and hand-in check the distance to the NPC's map post, so quests do not work in the lab. Test quests in
  the main game.
- The save runs on ProfileStore's mock store when the local file has no DataStore access, so lab progress is not kept.

## Moving a finished system back into the main game

1. Build and test it in the lab until it is done.
2. To turn all of combat back on in the main game, follow `docs/MAIN_MAP_SWITCH.md`: the BoolValue `CombatMode` in
   `default.project.json` becomes true. Never put `LabMode` there, it also turns on the lab's own tools and turns off
   the camps. `CombatAssets` restores the
   meshes from `ServerStorage.CombatStash`; you can also move them back into `ReplicatedStorage.Meshes` by hand.
3. To bring back one part only, split the flag: add a field to `Features` (for example `Features.Weapons`) and use it
   in that system's entry points instead of `Features.Combat`. The entry points are listed above;
   `tests/features.spec.luau` checks the guards.
4. Run `lune run tests/run.luau`, Play the main game, then remove whatever lab-only marker it needed.

Before Jiro tests: run `python3 tools/lab_map.py --all`, load, save. Without `--all` only files changed lately are fetched, and an older lab file keeps its old scripts (2026-12-30: he got the R15 body that way).
