# Items: where every picture comes from

`client/ItemPicture.luau` draws every item in the shop, the bag and the slips. What lies on the ground after a fight
(`client/XpOrbs.client.luau`) is the same mesh.

| Items | Picture |
|---|---|
| Weapons, 30 | `Data/HeldWeapons`, art/held_weapons.py |
| Outfits, 4, and belt items, 4 | the player's own body in pieces of the outfit kit (`KitDress`, `Data/Keepsakes`) |
| Blade lights, 5 | the weapon in his hand in that colour |
| Materials, 11: Slime Gel, Copper Ore, Forge Iron, Bristle Tusk, Briar Seed, Ridge Pelt, Cloister Horn, Wendigo Antler, Sylvareth Dust, Witch's Thorn, Golem Heart | art/items |
| Food and drinks, 7: Carrot, River Fish, Mira's Pier Stew, Lyra's Mint Salve, Briar Tonic, Gatewarden's Cup, Mirror Lake Tea | art/items |
| Story items, 3: Pip's Letter, Gate Shard, Olwen's Seal | art/items |
| Armour, 4: Street Wanderer, Shadow Rogue, Astral Knight, Celestial Coat | a drawn coat, there is no model yet |

## art/items

`models.py` holds the shapes and the colours, `build.py` makes the files. One mesh per item, at most 400 triangles, one
1024 colour map for all of them, no second material.

1. `python3 art/items/build.py --fast --only carrot` for a quick look, without `--only` for all of them.
   The pictures land in `art/items/renders/sheet.jpg`, also at 90 and 54 pixels, taken from the side the game looks from.
2. `python3 art/items/build.py` bakes light and shade and writes `art/out/items/Items.fbx`, `art/out/items/Items.png`
   and `src/shared/Data/ItemMeshes.luau`.
3. Upload the FBX as a Model and the PNG as an Image, and write both ids into `MODEL` and `TEXTURE` at the top of
   `ItemMeshes.luau`. Building again keeps the ids. A new build needs both files uploaded again: the map only fits its meshes.

`Services/ItemAssets.luau` loads the model when a server starts and puts the meshes into `ReplicatedStorage.Meshes.Items`.
While an id is 0, or before they are there, the bag draws a symbol and nothing lies on the ground.

A new item needs a function of its name in `models.py` and its colours in `CLOTH`; `tests/itemmeshes.spec.luau` fails
until it has a mesh.
