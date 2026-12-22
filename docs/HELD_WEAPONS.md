# Held weapons

The weapon a player holds is a Blender mesh with a baked colour map, one per weapon type and tier.

## Where things live

| What | Where |
|---|---|
| Model script (all types and tiers) | `art/held_weapons.py` |
| Shared mesh helpers (blade, lathe, wrapped grip, star, gem) | top half of `art/weapon_kit_v2.py` (reused, not copied) |
| Output: FBX, baked maps, `meta.json`, review sheets | `art/out/held_weapons/` |
| Upload ids | `art/out/ids_swarm_1221_a2.json` |
| Data module (generated) | `src/shared/Data/HeldWeapons.luau`, written by `art/held_weapons_data.py` |
| Meshes in the place | `ReplicatedStorage.Meshes.HeldWeapons` (MeshParts named `HW_<type>_<tier>`, plus `_Glow`) while combat is on. Since 2026-12-22 the main place keeps them in `ServerStorage.CombatStash.HeldWeapons` and `CombatAssets` restores them; the lab builds them from `src/shared/Data/CombatMeshes.luau` (see `lab/README.md`) |
| Code that builds the weapon | `src/shared/ItemModel.luau` `held()`; welded to the hand in `src/server/Services/CharacterService.luau` |
| Tests | `tests/heldweapons.spec.luau` |

Tiers: `wood` (training), `iron`, `fae`. A tier changes the shape first (wood is thick and blunt with pegs and
lashings; iron is forged with plain fittings and a cord-wrapped grip; fae has gilt, a swept guard, the star-and-crescent
motif and teal gems), the material second. Only fae pieces glow, and only a few tiny gems (Neon, colour `HeldWeapons.GLOW`).

## Weapon space

Kit space in Blender: the hand at the origin, the weapon along +z, edges along x, flats facing y. The export turns it so
Roblox gets x = kit y, y = kit x, z = -kit z, which is the weapon space of `Looks.luau`: the hand at 0, the tip to -z,
the edge up and down. `ItemModel` places each mesh at `GRIP * CFrame.new(at)` from the hand, where `at` is the mesh's
bounding-box centre. No rotation is applied in code.

Keep the grip around z -0.6 to 0.6 and the tip near the end of the swing trail in `Looks.weapons[<type>].edge`
(the test checks it within 1.2 studs).

## Fallbacks

`ItemModel.build` tries, in order: the held mesh set, the friend kit `WoodenWeapons` (wood tier only), the `Katana`
mesh (training blade only), then the part-built look in `Looks.luau`. Delete or rename
`ReplicatedStorage.Meshes.HeldWeapons` and every weapon falls back to the old path. Hit detection and damage never read
the weapon parts: the server decides hits from `Moves`/`Swings` data, so changing a model never changes combat.

## Adding a new weapon (type or tier)

1. Data first. A new type goes in `src/shared/Data/WeaponTypes.luau` with its moves in `Moves`/`Swings`, and a
   part-built fallback in `Looks.luau` (`edge` is the swing trail; `both` puts it in both hands, `lefty` in the left).
   A new item goes in `Items.luau` with `weaponType` and `tier`.
2. Model it in `art/held_weapons.py`: write `def mytype(tier)` returning a `Piece("HW_mytype_<tier>")`, use the tier
   tables `MATS[tier]` (blade flat, edge, fuller, fittings, trim, grip core and wrap) and colours from `PAL` only (the
   city and weapon palettes; no new tones). Material names start with their bake kind: `wood_`, `metal_`, `cloth_`,
   `paint_`. Anything that glows uses the material `Glow` and must stay a few small pieces. Add it to `build()`.
   An off-hand piece (like the shield) is its own Piece, listed in `EXTRA` in `art/held_weapons_data.py`.
3. Check and look:
   `blender -b --factory-startup --python art/held_weapons.py -- --render`
   prints a `CHECK` line per mesh (triangles, inside-out, coplanar faces, floating parts) and must end with `BAD 0`
   and no `COPLANAR` lines; look at `art/out/held_weapons/sheet_<tier>.png` and `sheet_<tier>_34.png`.
4. Bake and export: `... -- --bake --export` writes `HeldWeapons.fbx` and one 512 map per mesh.
5. Upload through the Studio MCP `open_cloud_invoke` (`POST /assets/v1/assets`): the FBX as a Model, each
   `HW_*.png` as an Image (not a Decal). Record every id in `art/out/ids_swarm_1221_a2.json` (keyed by file name).
   Every upload makes new mesh ids, so replace the whole `HeldWeapons` folder, never mix two uploads.
6. Insert the model in Edit, move its MeshParts into `ReplicatedStorage.Meshes.HeldWeapons`, set each one's
   `TextureID` to its map, `CanCollide`/`CanTouch`/`CanQuery` false, `Anchored` false, `Massless` true.
7. `python3 art/held_weapons_data.py` regenerates `HeldWeapons.luau`. Run `lune run tests/run.luau`.
   A fix to a few types does not need a full re-upload: `... -- --only lute,claws --out art/out/held_weapons_a2b --bake --export`
   builds, bakes and exports just those types. Upload that FBX and its maps, swap only those MeshParts in the folder,
   record the ids in `art/out/ids_swarm_1221_a2b.json`; `held_weapons_data.py` lays that meta and those ids over the
   full set (`OVERLAYS`). The lute and claws (2026-12-22) came this way, from Model 138609202349328.
8. Play test: equip it, look from the third-person camera and close to the hand (grip inside the fist, edge facing
   the swing, nothing floating), and at night (`workspace:SetAttribute("ClockOverride", 22)`) that glow stays tight.

## Combat is in the lab (2026-12-22)

The main game has no weapons in hand (`Features.Combat` is false), so a new weapon is tested in the lab place
(`lab/README.md`): its panel holds every weapon type in every tier. After an upload, add the new mesh ids to
`src/shared/Data/CombatMeshes.luau` as well, or the lab cannot build them; `tests/features.spec.luau` checks that every
mesh in `HeldWeapons.luau` is listed there. Step 6 above then means the stash folder in the main place.
