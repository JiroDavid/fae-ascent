# The two boss places and the six homes

Thorn Court and Bramble Hollow stood on bare ground. `ArenasMode` (off by default, `docs/MAIN_MAP_SWITCH.md` step 6b)
builds a place round each boss when the server starts. No terrain and no saved instance is changed.

## What stands there

**Thorn Court** (middle -5824, 992, radius 72)
- North: the gatehouse he stood in. The hole in it is his outline: legs and fists, shoulders, the arch over his head and
  the roof of the one tower that is still whole. The stones along the hole are pale, they broke last. Torn roots and
  two hinge pins a side are left.
- From the gate his steps go to the middle: four places where the flags are in splinters. In the middle lies a sword
  of flags that points at the gate, with two rings round it. He sleeps on it, facing north, so whoever comes in under the
  hole sees a gate standing at the end of the way.
- Round the rim: five stretches of curtain wall, one with the last whole window; a tall tower broken open like a tooth,
  a bowl of a tower that briars grow out of, a low one, and the top of that one lying outside where it fell. Ten columns
  stand along the walls. Sixteen swords stick in the approach and in the breaches, a greatsword went through the wall.

**Bramble Hollow** (middle -6208, 368, radius 56)
- Eleven great briars lean in over the rim, tied to each other by strands high up. Between them runs a hedge.
- East, where the road comes in: two briars knotted into a gate, with a lamp in a bud.
- West, behind her: an altar that roots have lifted into a throne. Its back is a fan of seven swords, like her crown.
- Petals: few and dull on the fighting floor, drifts of red ones only at the rim.

## Homes of the ordinary enemies
One place at the edge of each field, in `workspace.MobHomes`, from the same switch. Each has one kit and one picture.

| Enemy | Kit | Middle | What stands there | Its sword |
|---|---|---|---|---|
| slime | HomeSlime | -958, -391 | a wishing spring at the brink, filled with jelly that runs down the cliff; young ones on the curb | a greatsword 20 studs tall stands in it and drips; every young one has its first hilt |
| boar | HomeBoar | -4851, 981 | a wallow under an uprooted tree, three trunks rubbed bare as high as a boar, shields it ran down | the blade snapped where the charge met it, the hilt lies a few steps on |
| wolf | HomeWolf | -5963, -688 | a den under fallen waystones, more of them stand up behind it like hackles; bed and clean bones | five blades carried home |
| spitter | HomeSpitter | -4898, 800 | a sunken cart of great helms, each a flowerpot with a seedling, among pitcher plants | the escort's claymore stuck in the wheel |
| wendigo | HomeWendigo | -6831, 186 | a ring of dead birches at the cliff, open to the east; in it a figure waits: a cloak, a deer's skull, a lantern | the figure is a greatsword in a cairn; six more hang on cords and turn in the wind of the sea |
| oni | HomeOni | -6684, 152 | stakes on the hill side, a gate with a temple rope, drum, banner, fire, a rack of column clubs | four in the block where he tries them, one on the banner |

At most 12,000 triangles, ten parts and one lamp (reach 14) each. Nothing solid within 6 studs of a spawn point, on the
straight way between two of them, within 8 studs of a road or 20 of a person or an herb. No home has a place one cannot
walk out of. The ground is in `art/arenas/ground_homes.json`.

What the enemies do there is in `Data/HomeLife.luau`, with places measured from the middle of the home: whoever moves a prop
looks at the slots too (docs/combat/ENEMIES.md, At home).

## The tower gate
On the plaza of Aster, `workspace.TowerGate`, from the same switch (quest "The Shadow at the Gate"). Shape and colours:
`art/gate/gate.py`, in the stone, teal and timber of `art/city_palette.py`; place, ids and moving places:
`src/shared/Data/TowerGate.luau`. It stands at 256.5, -17 and looks south and a little east, 12 studs behind Keeper Olwen, who
moved from 264, -4 to 266, -9. The road to the North Steps runs between it and the fountain.

- Front: an arch 12.7 studs high with two leaves, planks below and bars above; a greatsword lies across them as the bolt, a
  chain and an old lock hang over it. A sword in a ring of teal over the keystone. One stone of the arch is splintered.
- Back: a blind arch with the same sign cut in stone. A core of mortar in the walls keeps the light of the mist inside.
- 16,300 triangles, 9 parts, 12 boxes to bump into, no lamp: only a dim curtain glows behind the bars.

What is behind the bars belongs to the story of each player (`Rules/GateState`, drawn by `client/TowerGate`):

| Story | Mist | Golem | Shard in the arch |
|---|---|---|---|
| before "The Shadow at the Gate" | none, dark | no | yes |
| during it | moves | yes, breathes and leans on the doors every 9 to 17 seconds | yes |
| handed in | moves | yes | falls as he leans, lies 4 seconds |
| "The Bramble Witch" done (Aeris: the gate went quiet) | still, dimmer | no | no |
| "The Thorn Golem" done | still, dimmer | no | back in its crack |

With the setting "Speed lines and effects" off nothing moves: he stands still, no clouds, no dust, the shard is just gone.
The golem needs the meshes of CombatMode; without them there is only mist. The shape is drawn at 0.58 of his size.

## Rules the pieces keep (tests/arenas.spec.luau)
- Nothing solid inside 0.85 of the radius. What lies on the floor is at most 0.1 studs high, dull, and no ray stops at
  it; the warnings lie 0.1 to 0.26 studs above the ground.
- At least three ways out of 6 studs or more, and no place in the rim without a way out.
- At most 62,000 triangles, 60 mesh parts and 4 lamps (reach 14 or less) for each arena.
- Meshes do not collide. Invisible boxes do, laid course by course along the walls and piece by piece along the stems, so
  a window is open and one can stand on a stump. The hedge is one low box for each 5 studs, so nobody gets caught in it.
- Standing meshes can be hit by rays (`CanQuery`), so `client/CameraClear` fades them when they hang in front of a
  player. None of them pushes the camera.

## How it is made
`art/arenas/ground.json` holds the heights of the real terrain (casts every 2 studs in the middle, every 4 outside).
Pieces are built where they stand, on that ground, in the stone, root, briar and steel of `art/mobs/thorn_golem.py` and
`bramble_witch.py`.

```
python3 art/arenas/build.py court gate walls floor growth       fbx and png in art/out/arenas, card in art/arenas/cards
python3 art/arenas/build.py hollow north south hedge canopy throne floor
python3 art/arenas/build.py court --shots                       art/arenas/renders/court.jpg, with the boss in it
python3 art/arenas/build.py homes slime boar wolf spitter wendigo oni
python3 art/arenas/build.py homes --shots                       art/arenas/renders/homes.jpg, each with its enemy and a player
python3 art/gate/gate.py                                        fbx and png in art/out/gate, card in art/arenas/cards
python3 art/gate/gate.py --shots                                art/gate/renders/gate.jpg, day, night, back, with the golem
python3 art/arenas/data.py                                      the cards into src/server/Map/ArenaData.luau
```

When the terrain at an arena changes, cast the heights again, build and upload again. After every build upload the
fbx again: size and place of each piece are in `ArenaData`, and the mesh has to be the one they were measured on.

## Uploads
Ids go into `src/shared/Data/Arenas.luau`, `model` for the fbx and `map` for the png of the same name. The fbx carries
its picture with it, so `map` may stay 0 if the model arrives with its texture. A kit with `model = 0` is left out.
The tower gate has its ids in `src/shared/Data/TowerGate.luau`.

## What is hidden
`Data/Arenas.luau`, `hidden`: folder, name, x, z of 12 plants, 2 trees and a rock in Thorn Court and 14 trees and 4 plants in Bramble
Hollow; for the homes two bushes at the wolves and a tuft of grass at the oni. The server moves them to `ServerStorage.ArenaHidden` once a kit has loaded. A line `arenas: n of m in
ElderVibe...` means that somebody moved a tree in the place; correct its x and z.
