# City of Aster - density pass (plan, for approval)

Pictures: `art/out/preview/density_plan.png` (whole city) and `art/out/preview/density_zones.png` (close-up of the west and centre with
every lane, garden, tree, lamp and bench). Data: `art/plan/density_plots.json` (houses, row blocks, towers, lanes, squares, builder jobs,
check results) and `art/plan/density_zones.json` (ground cover, trees, flower beds, street furniture). Made by
`python3 art/plan/density_plan.py`; `python3 art/plan/density_plan.py --check` re-checks the saved plan on its own.
Nothing that exists moved: plots 1 to 40, streets, stairs, squares, walls and towers are untouched, and no building or foundation file was edited.

## What Jiro circled, and where it really is

His screenshot (`NEW/bare_ground_marked.png`) was taken from the north looking south, so the top of his picture is the SOUTH wall.
Compass words below are the real ones (plan north = Blender -Y = Roblox -Z).

| Zone | Name | In his picture | Where it really is | Bare ground (sq studs) |
|---|---|---|---|---|
| Z1 | South Wall Quarter | big strip along the wall above the plaza | south of the plaza, up to the south wall | 96,844 |
| Z2 | Guild Back Corner | corner right of that strip ("NE corner") | south of the Guild Hall, west of Garden Lane | 32,216 |
| Z3 | Castle Mews Pocket | small pocket far left by the castle | Castle Hill, between the castle's north side and the west wall | 14,272 |
| Z4 | Weavers Quarter | big area left of and below the plaza | north-west of the plaza, castle cliff to Chapel Walk, up to the north wall | 60,344 |
| Z5 | Chapel Crescent | strip under the plaza | north-east of the plaza, between the podium and Chapel Walk | 10,160 |
| Z6 | Lamplighters Block | block right of that, beside the plaza | east of the plaza, between Main Street, the Cathedral Forecourt and the Town Hall | 33,708 |

Total bare ground: 247,544 sq studs (walkable ground inside the walls that is not plaza podium, wall, tower, existing plot, street, stair,
square or terrace). 232,204 of it could take a building once the clearances are kept.

All of it gets covered. Layer 0 is a lawn over each whole zone, so nothing is left bare; on top of it:

| | Houses and towers | Paving (lanes, squares, alleys, paths) | Gardens | Lawn with trees |
|---|---|---|---|---|
| sq studs | 49,940 | 38,932 | 30,488 | 128,184 |
| share | 20% | 16% | 12% | 52% |

The lawn share is the open question for Jiro (see open issues): it is grass with 148 single trees, 105 tree wells and 53 flower beds,
not bare ground, but a second phase could add about 15 more houses in spots already tested (listed below).

## Counts

- 59 new houses, ids #41 to #99, tier 4, footprints 24 to 34 wide and 22 to 28 deep, height limits 26 to 38.
- 14 row blocks of 3 to 6 houses, each a terraced row with a different facade per house (each plot has its own character, facade note and roof form).
- 19 shared party walls; every other gap is a 3 to 6 stud dirt alley (smallest 3.9).
- 8 slim towers, T1 to T8; T1 and T5 are enterable stair towers.
- 15 new lanes (10 to 14 wide cobble), 4 small squares, 3 proposed lower flights (see open issue 1).
- Ground cover: 107 polygons and strips (6 lawns, 47 gardens, 27 dirt paths and alleys, 15 cobble lanes, 8 herringbone tower aprons, 4 flagstone squares).
- Street furniture: 95 lantern posts, 28 benches, 2 wells, 2 mini fountains, 1 wall fountain, 1 market trough, 105 tree wells, 148 lawn trees, 53 flower beds.

## Row blocks

| Row | Name | Zone | Path the doors face | Houses | Full interiors | Builder job |
|---|---|---|---|---|---|---|
| A | Weavers Row | Z4 | Weavers Lane (north side) | #41-#46 (6) | #41, #43 | 1 |
| B | Spindle Row | Z4 | Weavers Lane (south side) | #47-#50 (4) | #49 | 1 |
| C | Podium Row West | Z4 | Podium Ring North-West (curved, faces the plaza) | #51-#54 (4) | #53 | 2 |
| D | Bellwright Row | Z4 | Chapel Walk (north side) | #55-#58 (4) | #55 | 2 |
| E | Chapel Row | Z5 | Chapel Walk (south side) | #59-#62 (4) | #61 | 2 |
| F | Tanners Row | Z1 | Tanners Lane (north side, west) | #63-#67 (5) | #63, #66 | 3 |
| G | Cobblers Row | Z1 | Tanners Lane (north side, east) | #68-#71 (4) | #69 | 4 |
| H | Potters Row | Z1 | Tanners Lane (south side, west) | #72-#76 (5) | #72, #73 | 3 |
| I | Podium Row South-West | Z1 | Podium Ring South-West (curved) | #77-#80 (4) | #79 | 4 |
| J | Podium Row South-East | Z1 | Podium Ring South-East (curved) | #81-#84 (4) | #82 | 4 |
| K | Lamplighters Row | Z6 | Main Street (north side) | #85-#88 (4) | #87 | 5 |
| L | Chantry Row | Z6 | Chantry Lane | #89-#92 (4) | #91 | 5 |
| M | Guild Close Row | Z2 | Guild Close | #93-#96 (4) | #93 | 5 |
| N | Castle Mews Row | Z3 | Castle Mews | #97-#99 (3) | #97 | 1 |

Every house is enterable. Recommended split: 17 "full" houses (the biggest one in each row, two in the 5 and 6 house rows) get both floors
furnished; the other 42 get a roomy furnished ground floor and a closed upper floor (lit windows, curtains). That keeps 59 interiors
affordable and still lets players walk into any door. The plaza-facing rows C, I and J are kept to 28-32 high so the plaza sees over them.

## Builder jobs (5 parallel house jobs, then ground cover and towers)

| Job | Rows | Houses | Notes |
|---|---|---|---|
| 1 West rows | A, B, N | 13 | Weavers Lane both sides; Castle Mews is the finer castle-servants row on Castle Hill (floor about 232) |
| 2 Chapel and podium west | C, D, E | 12 | the curved podium row plus both sides of Chapel Walk |
| 3 Tanners west | F, H | 10 | Tanners Lane west, both sides, ending at Tanners Well |
| 4 South podium and Cobblers | G, I, J | 12 | the two curved podium rows south of the plaza and Cobblers Row |
| 5 East of the plaza and the guild | K, L, M | 12 | Main Street row (shops below, homes above), Chantry Lane, Guild Close |
| 6 Ground cover | - | - | everything in `density_zones.json`; can start in parallel, it only needs the footprints |
| 7 Slim towers | - | 8 towers | one shared kit (shaft, base, balcony, cone) with a different top and detail on each tower |

Each house job reads its plots from `density_plots.json` (`plots`, filtered by `block`), builds the row as one terraced set with a different
facade per house, keeps each building inside its plot (`corners`), floor at `floor`, door on the `front` side, under `max_height`, and uses
`art/city_palette.py`: CITY_STONE walls, CITY_PLASTER upper floors, CITY_TIMBER frames, CITY_TERRA roofs, CITY_TEAL only on turrets.
Swords x magic: crossed-sword plaques, signs and door crests, mana-crystal lamps and window crystals, one or two per house, never the same twice in a row.

## Ground cover job

Read `density_zones.json`. Lay `cover` on the terrain in `order` (0 first): 0 base lawn per zone (D grass), 1 dirt paths and alleys (F),
2 gardens and pocket gardens (E: back gardens, Cliffside Orchard, Dyers Drying Green, Coopers Allotments, Guild Allotments), 3 herringbone
tower aprons (C), 4 cobble lanes with a 1 stud flag apron up to the house fronts (B), 5 flagstone squares (A). Then place `tree_wells`,
`lawn_trees`, `flower_beds` and `furniture` at their points (heights given). Paving types follow `NEW/street_asset_library_ref.png`:
A PAVING_MAIN_HIGHWAY, B PAVING_ALLEY_COBBLE, C PAVING_PLAZA_BORDER herringbone, D/E GRASS_POCKET_A to C, F packed earth with stepping flags.
Squares: Weavers Square (well, next to T1), Tanners Well (heraldry fountain, at the foot of the south steps), Lamplighters Court (heraldry
fountain; the ground falls 4.3 across it, so build it in two levels with three steps), Guild Back Court (market trough). The wall fountain
(T2_FOUNTAIN_WALL) goes into the plaza podium wall beside the north steps. Lanterns use a mana-crystal flame that glows teal at night.

## Towers job

| Tower | Name | Zone | Centre (Blender x, y) | Floor | Radius | Height | Enterable |
|---|---|---|---|---|---|---|---|
| T1 | Weavers Watch | Z4 | -560, -292 | 154.9 | 9 | 56 | yes, stair to the balcony |
| T2 | Bellwright Tower | Z4 | -150, -300 | 138.7 | 8 | 50 | no |
| T3 | Tanners Spire | Z1 | -330, 297 | 143.9 | 9 | 54 | no |
| T4 | Southwall Tower | Z1 | -118, 284 | 134.5 | 8 | 48 | no |
| T5 | Guild Close Tower | Z2 | 62, 304 | 145.1 | 9 | 58 | yes, stair to the balcony |
| T6 | Lamplighter Tower | Z6 | 74, -110 | 146.2 | 8 | 50 | no |
| T7 | Dyers Tower | Z1 | -548, 262 | 154.2 | 8 | 46 | no |
| T8 | Chapel Tower | Z5 | -180, -208 | 140.3 | 8 | 48 | no |

Each: round limestone shaft on a raised round base (base radius 3 more than the shaft, 3 steps, about 3 above the low ground), slit windows
spiralling up, a wrap-round timber balcony two thirds up, teal cone roof (CITY_TEAL with CITY_TEAL_DARK ribs) and a gold star finial,
crossed-sword relief over the door and a glowing mana crystal in a lantern cage under the roof (reference `NEW/slim_tower_ref.png`).
All clear the streets, lanes, houses (at least 5.5) and the plaza view lines (east down Main Street, west up the Castle Stair, and the
north and south steps axes).

## Check results (`python3 art/plan/density_plan.py --check`, 37 checks, all PASS)

- No house overlaps another; 19 party walls (touching, no overlap); smallest alley 3.86 studs (#49-#51).
- Clearances (smallest): new lanes 0.5 (#90 to Court Passage), streets 1.0 (#55 to Chapel Walk), existing squares 3.0, existing plots 21.2,
  terraces 20.0, city wall 9.3 (need 6), plaza podium 13.0 (need 4), towers 5.5.
- Every door is within 1.6 studs of a path (limit 12).
- Slope: largest 2.8 across a house, so no house needs a platform; 10 houses stand 1.2 to 2.0 above the lane at the door and need 1 or 2
  front steps (#51-#54, #79, #80, #85-#88). Lanes are no steeper than 1 in 13.8.
- Walkability (height-aware path graph from the plaza and Main Street): with the three proposed lower flights all 14 rows and all 15 lanes
  are reached; WITHOUT them only rows K, L, M, N are (see open issue 1).

## Open issues

1. **Three existing stairs end in mid-air.** The foundation's Plaza North Steps end 17.9 studs above the ground at their foot, the Plaza
   South Steps 20.5 above, and the Chapel Steps start 18.9 above the end of Chapel Walk (the plaza podium is about 20 high and the 20 stud
   long steps cannot get down). As built, rows A to J (44 houses) can only be reached by jumping down. The plan proposes a lower flight for
   each (`proposed_foundation_fixes` in density_plots.json, orange in the pictures): 15 steps of 1.20 / 3.0 north, 17 steps of 1.21 / 2.9
   south, 16 steps of 1.18 / 2.0 at the chapel, each laid on top of the walk under it. Nothing moves, but it is a foundation change, so it
   needs Jiro's OK.
2. **Compass check.** The zones were matched to Jiro's picture as seen from the north (top = south). If he meant the opposite, Z1/Z4 and Z5/Z6 swap.
3. **Density versus the 60 house cap.** 52% of the circled ground ends up as lawn with trees. If Jiro wants it packed tighter, these spots
   took houses in trial runs and can take about 15 more: Coopers Allotments south of Tanners Lane (4), Dyers Lane east side (4 to 5),
   Cliffside Orchard by the castle cliff (3 to 4), Guild Allotments (2 to 3), a court row north of Lamplighters Court (2 to 3).
4. The plaza-facing rows (C, I, J) look at the 20 stud podium wall across the ring lane; the wall wants ivy, arches or a few planters, and the
   ring lane's inner kerb meets the podium's 2 stud lip.
5. Castle Mews (row N) sits on Castle Hill, the noble part of the city: build it as a finer servants' and guards' mews, not the poor-quarter look.
6. Only plot outlines were checked, not the built meshes in `art/out/*.fbx` (every existing building already passes check_fit inside its
   plot). Older Studio props from the first city sets (if any were left in the place) were not checked.
7. These plots are not in `src/shared/Data/CityPlots.luau` yet; add them once the plan is approved.
