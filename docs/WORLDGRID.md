# Renewing the world sample

`src/shared/Data/WorldGrid/` holds the height and cover of the built world every 16 studs. The markers, ground
lookup and specs read it through `WorldMap.luau`. Renew it whenever terrain, floors or whole streets change.

Studio tells you when it is out of date: a server started from Studio compares a part of it with the place and warns
`WorldGrid/<island> is stale` in the Output.

For each island that changed (Aster, Elderwood, Forge, Moonmere), with the place open in Edit mode:

1. `lune run tools/worldgrid.luau snippet Aster > snippet.luau`
2. Run that code in Edit with the Studio tool `execute_luau`. It only casts rays. The answer is long, so it is saved to a file.
3. `lune run tools/worldgrid.luau check Aster <that file>` says how much has moved.
4. `lune run tools/worldgrid.luau write Aster <that file>` replaces the repo's rows.
5. `lune run tests/run.luau`. A failing `maplayout.spec` names the field, node, dock or road that no longer fits.

The minimap and the map have their own, finer chart in `src/shared/Data/MapChart/` (`Rules/Chart` reads it): streets that are
painted into the terrain, tree crowns, roofs. Renew it after streets, houses or trees changed, the same way:

1. `lune run tools/mapchart.luau snippet Aster > snippet.luau`, run it in Edit with `execute_luau`.
2. `lune run tools/mapchart.luau write Aster <that file>`, then `stylua` the file and run the tests.

An island that grows past its box needs a bigger one in `src/server/Map/WorldSample.luau` (`BOXES`)
and in `tools/mapchart_studio.luau`. A new folder of
floors needs a line in `GROUND` there, and in `src/server/Services/Ground.luau`.
