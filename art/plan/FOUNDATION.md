# City of Aster - Foundation layer

Everything in the city that is not a building: the city wall and towers, the gates, the bridge, streets, squares,
gardens, stairs, building platforms, the harbour steps and docks, and coloured markings on the ground that show
where each building goes. Picture: `art/plan/blueprint.png`. Renders: `art/out/preview/foundation_*.png`.

## How it goes into the game

- One file: `art/out/foundation.fbx`. Insert it at (0, 0, 0) like the island. Every piece is already in its real place.
- 84 meshes, 242,540 triangles, the biggest mesh 12,664 triangles and 845 studs long.
- Mesh names tell you how to set them up:

| Mesh name starts with | What it is | Collision |
|---|---|---|
| `AsterFloor_` | streets, squares, gardens, platforms, stairs, bridge deck, docks | on |
| `AsterWall_` | city wall, towers, gates, bridge body, rails | on |
| `AsterTrim_` | mouldings, arrow slits, portcullis, drains, lamp bases | off |
| `AsterPlots_` | the coloured building markings | off (hide them when the city is finished) |

## The markings on the ground

| Colour | Meaning |
|---|---|
| Red outline | tier 1 building plot (castle, cathedral, guild hall...) |
| Orange outline | tier 2 building plot |
| Blue outline | tier 3 building plot (houses) |
| Number in the plot | plot number, the same as the city plan |
| Arrow outside one edge | the front door side, it points at the street |
| Crosses | the plot's corners and its exact centre |
| Green outline | open space: square, garden, yard (no building) |
| White dashes | street centre line |
| Magenta dashes | keep out: the plaza ring and a strip along the inside of the wall |
| Yellow bar at the north end of the bridge | where the next viaduct section joins |

Where the ground under a plot was not flat enough (more than 3 studs of slope) the plot sits on a stone platform
with steps down to its street. 23 plots got a platform. Build the building with its floor at the platform top.

## Key sizes (studs)

| Part | Size |
|---|---|
| City wall | 10 thick, wall-walk 18 above the ground inside, 7.3 clear to walk, outer parapet 4 high with merlons |
| Castle curtain wall | 8 thick, walk 12 above the castle ground |
| Towers | 42 along the wall, about every 190 studs; round radius 10, square 18 wide, big corner towers radius 14 |
| Main Gate (#5) | opening 16 wide x 21 high, floor 106.1, twin round towers, portcullis |
| Castle Gatehouse (#7) | opening 16 wide x 20 high, floor 224.2, twin square towers |
| Harbour Water Gate | opening 18 wide x 20 high, floor 108.2 |
| North Bridge | deck 28 wide (25 clear between parapets), deck at 106.1, 309 long, 3 arches |
| Bridge far end (for the viaduct) | Blender (903.6, -600, 106.1), Roblox (-903.6, 106.1, -600), heading straight north |
| Main Street | 30 wide with kerbs and gutters |
| Harbour Road | 22 wide |
| Lanes (Forge, Garden, Courtyard) | 16 wide |
| Small walks | 12 to 14 wide |
| Castle Stair | 30 wide, 4 flights with landings, 1.22 per step |
| Plaza East Steps | 36 wide |
| Every stair | at most 1.25 per step, treads 2 or more deep (one 1-stud tread on the Gate Causeway) |
| Wall-walk stairs | 12 of them, 6.4 wide, rail on the open side |
| Harbour Steps | 20 wide: east from the water gate to a turning landing at 92.5, then south down to the docks |
| Docks | stone quay 60 x 40 at height 4, three wooden piers 12 wide and 150 long |
| Lighthouse | stair 12 wide from a landing at the water, round plinth radius 22 on top |

The full list of numbers (every tower, gate, street, stair) is in `art/plan/plots.json` and, for game code,
`src/shared/Data/CityPlots.luau` (`CityPlots.plots` and `CityPlots.foundation`).

## Checking a building before it goes in

```
python3 art/plan/check_fit.py --plot 12 --box X0 Y0 X1 Y1 BOTTOM TOP --yaw 0
python3 art/plan/check_fit.py --plot 10 --set plaza --at -300 -25 173.0815
python3 art/plan/check_fit.py --plot all
```

It says PASS or FAIL for: inside the plot, ground slope, front door towards the street, base on the plot floor,
height under the limit, distance from the wall, towers and plaza ring. All 40 plots pass; the plaza passes on #10
and its fountain on #4.

## Rebuilding

1. `python3 art/plan/layout.py` works out every position and writes the data files.
2. `blender -b --factory-startup --python art/build.py -- foundation` builds the meshes and checks them against the ground.
3. `blender -b --factory-startup --python art/plan/zcheck_found.py` checks for flicker (overlapping faces).
4. `python3 art/plan/blueprint.py` redraws the blueprint. `art/preview_found.py` renders the previews.

## Things to know about the ground

- The rim stones round the main terrace stand about 4 above the terrace, so every way onto it crosses a raised step.
- The rocks under the north rim set the Main Gate floor at 106.1, so a raised landing and steps lead down to the gate terrace.
- The water gate stands on low ground below the harbour terrace, so its floor is raised to the terrace level and the
  Harbour Steps run over the rocks to the bay; the bay water is the nearest open water for the docks.
- Some plots moved from the city plan to clear ground: the list is in each plot's notes.
