---
name: fae-lab-test
description: Use when testing, filming or measuring anything of Fae Ascent in Studio, in the Fae Lab or on the main map - lab attributes, driving a boss or finisher on demand, contact sheets from video, frame times - or when a test result looks wrong (frozen seconds, invisible part, player put back, attribute empty).
---

# Testing in the lab and on the main map

The lab is a flat place with the game's own code and combat on. Detail: `lab/README.md`, `docs/MAIN_MAP_SWITCH.md`.
Run the tests first, they are free: `~/.rokit/bin/lune run tests/run.luau` (0 failed).

## Open it
```
rojo build lab/default.project.json -o lab/FaeLab.rbxl
rojo serve lab/default.project.json --port 34872
```

- `rojo` is `~/.rokit/bin/rojo`. The Linux one can miss file changes on the E: drive; the Windows one is
  `/mnt/e/Roblox Games/tools/rojo-7.7.1/rojo.exe`.
- Open the file in Studio, connect the Rojo plugin to the port, Play.
- While others save files into the repo, serve from a clean copy instead, or each save stalls Studio. Two exist next to the
  repo: `anime-fighter-labsync` (port 34872) and `anime-fighter-mainsync` (port 34873, its `default.project.json` has the
  switches on). Update one with `git checkout --detach <commit>` inside it, so only committed work gets there.
- A running Play does not take edits. Stop, sync, Play.
- Stop only a serve or a Studio that you started.

## Lab controls
Panel: key `]` or the Lab button (some docs still say L). Strip on the right: race, slow motion, free casting. H is the finisher.

Set these on `workspace`, on the **server** while it plays, unless noted:

| Attribute | Does |
|---|---|
| `LabGoTo` = kind, `"load"`, `"spawn"` | puts everybody at the edge of that field, already allowed by MoveGuard |
| `LabCount_<kind>` = n | how many live in the field, 0 for none |
| `LabLoad` = 0 to 120 | so many of all kinds in one field, for load tests |
| `LabKneel` = kind | the nearest one is on its knee with little health, you stand in front: press H |
| `LabHome` = `"wolf/howl"`, `LabHomeDeaf` = true | an act at home, undisturbed (set `LabHomeDeaf` first); `""` ends it |
| `LabSpeed` = 0.05 to 1 | read by the moves; use the panel, it changes gravity along with it |
| `LabItems` = n | n of everything in the first player's bag, all weapons, coins |
| `LabRaceStart` = race | race of a new save; set before Play |
| `LabAct` = act | client: plays an everyday act of `src/shared/Rules/Act.luau` |
| `LabClean` = true, `LabView` = `side`, `front`, `wide`, `""` | client: hides the screen, films the spot you stand on |
| `LabFrameReset` = true, then `LabFrameWorst`, `LabFrameMean` | client: frame times in ms |
| `LabRec` = true, then false | client: a table of the frames in the StringValues of `ReplicatedStorage.LabRecording` |
| `LabQuiet` = true | no sound; read once at the start, set before Play |
| `ClockOverride` = hour, `WeatherOverride` | the lab starts at 13 and sunny |

Places: spawn 0, 0, 40. Fields at z -340: boar x -225, wolf -75, spitter 75, wendigo 225. Bosses at z -520: witch x -120, golem 120.
Load field 0, 0, -720. A movement course is east of the dummies (`lab/server/Course.server.luau`). Bosses are back after 3 s.

## Film it
One screenshot proves nothing about motion or effects.
1. Wait at least 40 s after joining (see traps). Set the attributes, `LabClean` for a clean picture.
2. Record with the Studio MCP `video_capture`.
3. Make a sheet of one event, at most 12 big tiles, and look at it: `tools/sheet.sh '<video>' <out.jpg> <start> <seconds>`
   (a Windows path works; `CROP=w:h:x:y` cuts to the fighter, a second sheet on the hands). For a blow, 0.4 s from 4 frames
   before contact gives every 30 fps frame. Against a reference: `tools/pair.sh`; rhythm: `tools/beat.sh`.
4. Keep evidence in `art/out/evidence` (not in git). Say what the film shows, and "not verified" for the rest.

## Traps
- **The lab stops for 3 to 6 s when a boss is visited in the first half minute.** Not a bug of your change. Wait before filming.
- Frame times count from 12 s after joining at the earliest.
- **A part that changes its parent is not drawn for about a quarter of a second.** Build and place the new part first, then swap.
- **Attribute strings over 50 characters are stripped in Play.** Use a module or a StringValue.
- **MoveGuard puts back a player who was teleported.** On the server call `MoveGuard.allow(player)` right after `PivotTo`, or use
  `LabGoTo`. In Studio it only watches when workspace has `MoveGuard = true`: switch it on to test rolls, vaults and the ferry.
- `require()` from the MCP's `execute_luau` returns a separate copy of a module, its state is not the game's. Drive things through
  attributes, remotes or properties such as `Humanoid.Health`.
- `screen_capture` does not show Roblox's own overlay (menu, chat, player list).
- In the phone simulator clicks may land beside the button. Measured on the iPhone preset: add 62, 20. Check with one click first.
- The lab has `SignalBehavior` Immediate, the main place Deferred: a handler there runs later in the same frame. Never read on the
  next line what a handler sets. Working in the lab does not prove the main map.
- Townsfolk and quests do not work in the lab, saves are not kept.

## Main map
Order and undo of each step: `docs/MAIN_MAP_SWITCH.md`. Its table "What is ready" is of 2026-12-29 and older than the
uploads: look in the data files for the ids.

- Switches in `default.project.json`: `CombatMode`, `QuestsMode`, `RoutesMode`, `ArenasMode`. They are false in the repo, on purpose.
  Never put `LabMode` there.
- `Workspace.UseFixedSimulation` must be Disabled, or no pose shows. Only the Properties panel can change it.
- `StandIns = true` on workspace before the server starts lets kinds without meshes in as plain bodies.
- `ClockOverride` = 0 for midnight, `NightFieldK` = 0, 1 or 1.5 compares the light of the fields.
- Read the output for `CombatAssets:`, `SpawnMarks:`, `PerchRoutes:`, `arenas:` and `[MoveGuard]` lines. Honest play writes none.
- The stash `ServerStorage.CombatStash` wins over the ids by name.
- Save or publish the place only when the owner has asked for it.

## Before you call it done
Tests pass, output has no red, seen on film from the game camera, on the main map when it touches light, signals, ground
or streaming, and on a phone preset when it touches the screen (skill `fae-ui`).
