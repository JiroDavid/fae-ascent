# East side overhaul: academies brief (shared by the Magic Academy and Sword Academy jobs)

Game: Jiro's Roblox game "Fae Ascent Online", the walled City of Aster. Repo `/mnt/e/Roblox Games/anime-fighter`, art in `art/`. Blender coordinates, 1 unit = 1 stud, Roblox = (-x, z, y). Headless Blender only.
Read first: `art/plan/density_brief.md` (the standing build rules, pipeline and check scripts apply here too, with the differences below), `art/plan/east_layout3.png` + `east_layout3_academies.json` (footprints), `NEW/east_layout_target.png` (Jiro's approved target look of the whole east side, north at the BOTTOM), `NEW/east_map_style_ref.png` and `NEW/east_map_ref1.png` (more references for the academies), `NEW/castle_grandeur_ref.png`, `NEW/city_colour_ref.png`, the finished sets `art/castle.py`, `art/cathedral.py`, `art/guildhall.py`, `art/plaza.py` for quality and style.

## World rules (Jiro's design, 2026-12-16)
Magic is high class and superior, swordsmen are looked down on. Roof colour tells what a building is: teal/blue-green = magic, money, religion; terracotta red = neutral places and vendors; ORANGE = sword academy, barracks and swordsmen housing; brown timber roofs = unclaimed houses with no banner. All colours from `art/city_palette.py` (CITY_ORANGE was added for the sword roofs; no other new tones). Banners: sword academy red banners with crossed swords, magic academy blue banners with a star and a mana crystal (these banner designs will be redone later, keep them separate named meshes `<Bldg>_Props_<name>_Banner` so they can be swapped). Theme swords x magic everywhere, shown in the building language (crossed-sword and star heraldry, blade-shaped lantern posts, glowing mana crystals, rune lines, sword monuments).

## Magic Academy (job M)
Footprint: a square compound centred at Blender (294.0, 107.8), 158 x 158 studs, turned -22 degrees (same convention as plots: built in a local frame, origin at the compound centre on the terrace floor, main gate towards local -Y, then turned by the yaw). The gate faces Main Street and the Market Square (the square is its forecourt). It stands inside the Garden Lane ring road; keep 8 studs clear of the road edges and leave the Bakery House (#34, centre 405.4, 59.3) alone.
Look (from Jiro's pictures): a walled stone compound with a round or square teal-capped tower on each corner and a gatehouse. Inside: a great hall with a clock tower and a golden armillary sphere on top, two slender twin spires (cathedral-like, teal), a teal observatory dome, library and lecture wings, cloister dormitory wings along the inner walls with extravagant teal roofs, gold and white accents, a central courtyard with a large fountain, symmetrical formal gardens (hedges, small fountains, paths). Teal roofs everywhere, the grandest buildings in the city after the castle and cathedral.
The dormitories are INSIDE the compound (the students live there). They are enterable rooms with beds: `<Bldg>_Bed_<n>`, seats `<Bldg>_Seat_<n>`, counters `<Bldg>_Counter_<n>`, NPC markers `<Bldg>_NPC_<n>`. Great hall, library, lecture hall and chapel get roomy furnished interiors (ceilings at least 14, walkways at least 8 wide), dormitories ceiling at least 11. Gate openings at least 8 wide x 12 high, no spot where a player can get trapped.

## Sword Academy (job S)
Footprint: a walled fortress compound centred at Blender (851.0, 15.0), 188 x 125 studs, not turned. The main gate faces west toward the Lantern Garden (local -Y after you pick your own local frame, record which side in the file header), a second smaller gate towards Main Street. Terrace floor about 111 to 116 (see plots #27 and #23); the Stables (#27, centre 849, -76) stay outside the south wall as they are. Keep 8 studs clear of Harbour Road and Main Street edges.
Look: crenellated stone wall with round crenellated corner towers, orange-tiled buildings (CITY_ORANGE) along the north and east sides forming an L or U around a big open training yard of packed sand with a marked duelling ring, a barracks hall, an armoury, a mess hall, a forge, a training hall, an instructors' tower, practice dummies and weapon racks, banners red with crossed swords. Plainer and tougher than the Magic Academy, but well made, never ugly. Interiors: barracks dormitories with beds, mess hall with long tables and benches, armoury with counters.

## Terrain and floors
Use `art/plan/terrain.py` (`terrain.load()["ground"](x, y)`) and the plot floors in `plots.json` (#34 floor 134.2 near the magic site, #27 110.7 and #23 115.7 near the sword site) to pick the terrace floor. Build a retaining plinth down to the ground so nothing floats; footings go to the ground. Roads and squares around keep their levels, so match the gate thresholds to the road surface next to them and add steps or a ramp where needed.

## Differences from the density brief
- One FBX each: `art/out/magicacad.fbx` and `art/out/swordacad.fbx`, one set name each registered in `art/build.py` (re-read build.py right before editing, small targeted edit modelled on the housesb/craft block). Several meshes are fine, each under 15,000 triangles; budget up to 400k triangles per academy.
- Build in true WORLD coordinates like the other sets (insert at the world origin) and write the Roblox data module per the existing export step.
- Every mesh prefixed per building (Magic: `MagicAcad_...`, Sword: `SwordAcad_...`), mesh groups as in `art/housesb.py` docstring.
- Previews: at most 10 renders per job in `art/out/preview/<set>_*.png`, read them and fix problems.
- Run `art/plan/zcheck_set.py` on your set (zero coplanar overlap pairs, zero open edges).
- NOT ALLOWED: Roblox Studio, git, uploading, live Blender MCP, editing other sets or `city_palette.py` or shared plan files. No em dashes. No Claude or Anthropic attribution.

## Final reply (max 10 lines, plain words)
What was built, output FBX, triangle counts and mesh count, check results, what falls short.
