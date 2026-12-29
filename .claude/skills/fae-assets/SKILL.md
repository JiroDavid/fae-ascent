---
name: fae-assets
description: Use when building, uploading or replacing a mesh, texture, picture or sound for Fae Ascent, when asking which data file an asset id belongs in, what the triangle, part or lamp budget is, or when a mesh is missing, grey, the wrong size or still the old one.
---

# Assets: build, upload, ids, budgets

Everything is made by scripts in `art/`, comes out in `art/out/` (not in git), is uploaded, and its id goes into one data
file. An id of 0 means "not uploaded" and the game leaves the thing out or draws a plain one.

## Upload
1. Uploading makes something on the owner's account. Do it only within what the owner has allowed.
2. Build **without** `--fast` or `--only`, look at the pictures it makes, run the tests.
3. Studio MCP `open_cloud_invoke`, `POST /assets/v1/assets`: FBX as `Model`, PNG as `Image`. Only files under the approved
   folders `art\out` and `art\emblems` can be sent. If it is refused, stop and report it, do not look for another way.
4. The upload answers with an operation; ask for its result until it holds the asset id.
5. Write the id into the data file below, sync, look in the lab. A new picture can stay empty while it is in review.
6. Never write a creator, user or account id, a key or a cookie into the repo.

**FBX and PNG belong together.** Every build lays the colour map out anew and measures the sizes, so after each build upload both
again and replace both ids. An old map on a new mesh looks like torn colours; an old mesh in a new size looks stretched.

Sound cannot be replaced and the uploads are counted by the month. Let the owner listen before anything is sent.

## Where the ids go
All under `src/shared/Data/`.

| What | Build | Files | Ids in |
|---|---|---|---|
| Enemies | `python3 art/mobs/build.py <kind>` | `art/out/mobs/<Kind>.fbx`, `.png` | `CombatMeshes.luau`, `folder = "Mobs"` |
| Held weapons | `art/held_weapons.py`, data from `art/held_weapons_data.py` | see `docs/HELD_WEAPONS.md` | `CombatMeshes.luau`, `folder = "HeldWeapons"`; grip in `HeldWeapons.luau` |
| Skill effect meshes | see `CombatMeshes.luau` | | `CombatMeshes.luau`, `folder = "SkillFx"` |
| Bag items | `python3 art/items/build.py` | `art/out/items/Items.fbx`, `.png` | `ItemMeshes.luau`, `MODEL`, `TEXTURE` |
| Armour | `python3 art/armour/build.py` | `art/out/armour` | `ArmourMeshes.luau`, `MODEL`, `TEXTURE` |
| Things in the hand (net, mug) | `python3 art/acttools/build.py` | `art/out/acttools` | `ActToolMeshes.luau` |
| Boss arenas, homes | `python3 art/arenas/build.py ...`, then `python3 art/arenas/data.py` | `art/out/arenas` | `Arenas.luau`, `model`, `map` |
| Tower gate | `python3 art/gate/gate.py`, then `python3 art/arenas/data.py` | `art/out/gate` | `TowerGate.luau` |
| Map pictures | `tools/mapsheet.sh "aster forge"` | `art/out/maps/<id>.png` | `MapSheets.luau`, `pictures` |
| Sound | `art/sfx/build.py`, `check.py`, `listen.py` | `art/out/sfx/fae_sfx_<bank>.flac` | `SoundIds.luau`, `banks`; `python3 art/sfx/hook.py` says what fits, `--write` changes the files |

The ferry is built by `src/server/Map/FerryBuild.luau` from `src/server/Map/FerryData.luau`.

**A row in `CombatMeshes.luau`**: `folder name mesh texture size color material collision castShadow anchored massless`. The name must be the
one the rig uses (`oni_Head`). In the main place a mesh of the same name in `ServerStorage.CombatStash` wins over the id:
with a new id replace or delete it there as well. `CombatAssets: mesh ... did not load` means the place may not use the id.

`ItemMeshes.luau`, `ArmourMeshes.luau`, `ActToolMeshes.luau`, `HeldWeapons.luau` and `src/server/Map/ArenaData.luau` are written by the builds. Read `git diff` after each:
only the ids are typed by hand, and a build must not have lost them.

## Quick builds while you work
```
python3 art/items/build.py --fast --only carrot
python3 art/armour/build.py --fast --only astral_knight
python3 art/armour/clip_check.py                        # does the armour cut into the body in motion
python3 art/acttools/build.py --fast --only net,mug     # no FBX and no data with --only
```

## Budgets
| Thing | At most | Held by |
|---|---|---|
| Bag item | 400 triangles, one 1024 map for all | `art/items/build.py`, `tests/itemmeshes.spec.luau` |
| Armour | 2,800 triangles, one 1024 map | `art/armour/build.py` |
| Thing in the hand | 600 triangles, one 1024 map | `art/acttools/build.py` |
| Enemy | no fixed limit; now 1,456 (slime) to 8,094 (oni), bosses 9,394 and 10,476; one 1024 map by default | rig card in `art/out/mobs` |
| Boss arena | 62,000 triangles, 60 mesh parts, 4 lamps, reach 14 | `tests/arenas.spec.luau` |
| Home of an enemy | 12,000 triangles, 10 parts, 1 lamp, reach 14 | `docs/BOSS_ARENAS.md` |
| Tower gate | now 16,300 triangles, 9 parts, no lamp | `docs/BOSS_ARENAS.md` |
| Room | 3 lamps, range 14 to 32, brightness 0.7 to 1 | `docs/ROOM_LAMPS.md`, `tests/roomlamps.spec.luau` |

Room lamps: `tools/roomlamps_studio.luau` in Studio measures, `python3 tools/roomlamps.py <file>` writes them (`docs/ROOM_LAMPS.md`).
Night light stays tight: no glow that spills from one lamp into the next. Performance results: `docs/PERF_RESULTS.md`.

## Look
- Colours of the city come from `art/city_palette.py`. No colour that is not in the palette of its place.
- Ground and floors have real stone texture, never smooth and flat.
- No SurfaceAppearance on enemies: one colour map.
- Shapes are designed in Blender, no copy-pasted buildings or trees. Collision fits the model, simpler only where a player could
  get stuck.

## Checks that must pass
1. The build prints no `!!` about triangles or open edges.
2. The pictures were looked at: nothing inside out, nothing floating.
3. `~/.rokit/bin/lune run tests/run.luau`: 0 failed. Closest specs in `tests/`: `itemmeshes armourlook heldweapons enemies arenas towergate sound`.
4. In the lab with the new ids: right size, right side forward, coloured, no line `did not load` in the output.
5. `git status` shows only your files. The data file with the ids is committed together with the build that made it.
