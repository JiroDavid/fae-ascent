# Items: where every picture comes from

`client/ItemPicture.luau` draws every item in the shop, the bag and the slips. What lies on the ground after a fight
(`client/XpOrbs.client.luau`) is the same mesh.

| Items | Picture |
|---|---|
| Weapons, 30 | `Data/HeldWeapons`, art/held_weapons.py |
| Outfits, 4, and belt items, 4 | the player's own body in pieces of the outfit kit (`KitDress`, `Data/Keepsakes`) |
| Blade lights, 5 | the weapon in his hand in that colour |
| Materials, 11: Slime Gel, Copper Ore, Forge Iron, Bristle Tusk, Briar Seed, Ridge Pelt, Cloister Horn, Wendigo Antler, World Tree Dust, Witch's Thorn, Golem Heart | art/items |
| Food and drinks, 7: Carrot, River Fish, Mira's Pier Stew, Lyra's Mint Salve, Briar Tonic, Gatewarden's Cup, Mirror Lake Tea | art/items |
| Story items, 3: Pip's Letter, Gate Shard, Olwen's Seal | art/items |
| Armour, 4: Street Wanderer, Shadow Rogue, Astral Knight, Celestial Coat | the player's own body in it, art/armour |

## art/items

`models.py` holds the shapes and the colours, `build.py` makes the files. One mesh per item, at most 400 triangles, one
1024 colour map for all of them, no second material.

1. `python3 art/items/build.py --fast --only carrot` for a quick look, without `--only` for all of them.
   The pictures land in `art/items/renders/sheet.jpg`, also at 90 and 54 pixels, taken from the side the game looks from.
2. `python3 art/items/build.py` bakes light and shade and writes `art/out/items/Items.fbx`, `art/out/items/Items.png`
   and `src/shared/Data/ItemMeshes.luau`.
3. Upload the FBX as a Model and the PNG as an Image, and write both ids into `MODEL` and `TEXTURE` at the top of
   `ItemMeshes.luau`. Building again keeps the ids. A new build needs both files uploaded again: the map only fits its meshes.

`Services/ItemAssets.luau` loads the model when a server starts and puts the meshes into `ReplicatedStorage.Meshes.Items`
(`Services/MeshAssets.luau` does the work for items and armour).
While an id is 0, or before they are there, the bag draws a symbol and nothing lies on the ground.

A new item needs a function of its name in `models.py` and its colours in `CLOTH`; `tests/itemmeshes.spec.luau` fails
until it has a mesh.

Pictures on a body take the player's face, hair and skin and nothing he wears, so a cloak never hides a belt. Outfits and
armour stand on the colours of their own shirt and trousers, belt items on plain linen, as near as their own size allows.

## art/armour

Four armours, one stiff mesh for each of 12 body parts, one 1024 colour map for all of them. Every player has the same
blocky body, so one set fits all nine races. `sizes.py` is that body, `models.py` the shapes and colours.

Rules that keep pieces from cutting into each other: nothing reaches over a joint, a sleeve ends in a cuff over the next
one, skirts hang on the thighs and not on the hips, nothing on a shoulder reaches the ears, the head stays free.

1. `python3 art/armour/build.py --fast --only astral_knight` for a quick look, `art/armour/renders/sheet.jpg` shows front,
   side, back, a turned view and the chest.
2. `python3 art/armour/build.py` writes `art/out/armour/Armour.fbx`, `Armour.png` and `src/shared/Data/ArmourMeshes.luau`.
   It stops with an error above 2800 triangles for one armour.
3. `python3 art/armour/clip_check.py` (needs numpy) plays every clip, walk, run and idle act of the nine races out of the
   last commit and says how much deeper than the bare body the armour cuts into other limbs. Do it before an upload.
4. Upload the FBX as a Model and the PNG as an Image, both ids go to the top of `ArmourMeshes.luau`, `MODEL` and `TEXTURE`.

`Services/ArmourAssets.luau` loads the meshes, `ArmourDress` puts them on a body, for `Wardrobe` and for the pictures.
`Look.armour` says which one is seen: the armour he wears, over the free clothes of the wardrobe. An outfit that was bought
or found covers it, the numbers of the armour stay. While the ids are 0 nothing is seen and the bag draws a coat.
