# Uploading tonight's weapon meshes (2026-12-31)

Nothing is uploaded yet. Until it is, every new weapon shows its stand-in (old meshes, or parts for umbrella, fan and
spear) and the game runs. Run everything from the repo root.

1. **Stage.** `python3 tools/night_weapons.py stage` copies 57 files to `art/out/night_weapons/` and prints them in
   upload order (also in `upload.json` there): 6 FBX, then the colour maps wood, iron, fae, then the boss sheets.
2. **Upload** in that order with Studio MCP `open_cloud_invoke`, `POST /assets/v1/assets`: FBX as `Model`, PNG as
   `Image` (not Decal). Write each id into `art/out/night_weapons/ids.json`, keyed by file name:
   `{"NightBlades.fbx": 123, "HW_katana_wood.png": 456}` (`{"assetId": 123}` works too).
3. **Mesh ids.** Serve the repo (`python3 -m http.server 8766 --bind 127.0.0.1`), run `tools/weapon_studio.luau` in
   Studio in Edit (command bar). Copy the JSON after `NIGHTMESHES ` into `art/out/night_weapons/meshes.json`.
4. **Write the data.** `python3 tools/night_weapons.py apply`. It rewrites `HeldWeapons.luau` and `SetWeapons.luau`
   and adds the rows to `CombatMeshes.luau`. Lines starting `!!` mean Studio's size does not match the note (axes or
   scale): stop and look. `python3 tools/night_weapons.py status` lists what is still missing.
5. **Boss set.** Run `tools/weapon_studio.luau` again (server still up). It builds the templates in
   `ReplicatedStorage.Meshes.SetWeapons` and should end `0 waiting for ids`. Save the place. Do this in every place that
   needs the boss set, the lab too (never the main Rojo on the lab).
6. Stop the http server. `~/.rokit/bin/lune run tests/run.luau`, then look in the lab.

A partial upload is fine: a type and tier goes into the data only when all its mesh and map ids are there, and `apply`
can be run again. A rebuilt FBX needs its mesh ids and maps uploaded again, both together. `art/out` is not in git:
keep `ids.json` and `meshes.json`, the data generators read them every time they run.

## What changes once the ids are in
- New templates are named `<mesh>_n31`, so the old meshes stay in the place as stand-ins. Nothing has to be deleted
  from `ReplicatedStorage.Meshes` or `CombatStash`.
- Night meshes are full size: `WeaponTypes.greatsword.scale = 1.3` and the Body6 grip slide are skipped for them and
  still apply to the old mesh. Take the line out of `Data/WeaponTypes` once all four greatsword tiers look right.
- The trail runs on `HeldWeapons.edges` for them, on `Looks.edge` for the stand-ins.

## Look at in the lab (none of this has been seen in Studio)
- Each mesh the right way round, the fist on the grip; greatsword, light greatsword and scythe against the ground.
- Dual blades: the other mesh in the left hand. Katana: sheath at the left hip, blade sits in it while running.
- Umbrella shut at rest, open on a `spread` mark; fan open at rest. Bag pictures: one shape only, and check that the
  framing is not too small for the hidden open one.
- Boss set: maps on every mesh.
