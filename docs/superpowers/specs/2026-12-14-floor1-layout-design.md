# Floor 1 layout

Plan drawing: `art/reference/world/floor1-plan.png`. References: `art/reference/world/town-*.png`.

## Intent

The 10,000 stud world is mostly unused: the town is small, dense, square and close to the tower, and there is little to see in between. Flight needs distance, height and places worth flying to.

## Approaches

1. Patch the current town: add big buildings and trees to the square grid. Fast, but it stays square and close to the tower.
2. Hand-laid layout, built by script from data (chosen): a new irregular, terraced harbour town far south, and a corridor of distinct regions up to the tower. Deterministic, rebuildable, fits the current pipeline.
3. Scatter everything procedurally. Cheap variety, but no composition and no landmarks.

## Design

- World 8,000 studs square (from 10,000). Town gate to tower gate about 3,900 studs.
- Aster: about 2,500 x 1,400 studs, irregular walls, harbour bay and canal. Levels: harbour 0, homes +30, temple terrace +80, crown hill +140. Winding streets, stairs and bridges between levels. Giant trees inside the walls.
- Landmarks: castle keep, twin-spired cathedral, three-floor guild hall, forge with open yard, tavern and inn, market square, library tower, lighthouse, docks with ships, windmills.
- Buildings: each vendor's building reads as its trade. At least eight residence shapes (size, storeys, roof, overhanging upper floors, arches to walk under), placed at varied angles.
- Route north: farms and windmills, Elderwood (trees 150 to 300 studs, flyable canopy), river gorge with the bridge castle and cliff village, highland mesas and ruined sanctum, tower forecourt.
- Existing hunting grounds, gathering spots, NPCs, quests and roads move into these regions; ids stay the same.

## Constraints

- Triangle and part budgets must hold on phones; streaming stays on.
- Terrain is generated in Edit mode as a shell; large rewrites can drop Team Create.
- Tests in `tests/map.spec.luau` are updated to the new layout.

## Build order

Terrain and water, then town walls and levels, landmarks, residences, forest, wild regions, then quests and minimap. Each stage is shown in Studio before the next.
