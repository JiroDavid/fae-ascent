# Renewing the world sample

`src/shared/Data/WorldGrid/` holds the height and cover of the built world every 16 studs. The minimap, markers, ground
lookup and specs read it through `WorldMap.luau`. Renew it whenever terrain, floors or whole streets change.

Studio tells you when it is out of date: a server started from Studio compares a part of it with the place and warns
`WorldGrid/<island> is stale` in the Output.

For each island that changed (Aster, Elderwood, Forge, Moonmere), with the place open in Edit mode:

1. `lune run tools/worldgrid.luau snippet Aster > snippet.luau`
2. Run that code in Edit with the Studio tool `execute_luau`. It only casts rays. The answer is long, so it is saved to a file.
3. `lune run tools/worldgrid.luau check Aster <that file>` says how much has moved.
4. `lune run tools/worldgrid.luau write Aster <that file>` replaces the repo's rows.
5. `lune run tests/run.luau`. A failing `maplayout.spec` names the field, node, dock or road that no longer fits.

An island that grows past its box needs a bigger one in `src/server/Map/WorldSample.luau` (`BOXES`). A new folder of
floors needs a line in `GROUND` there, and in `src/server/Services/Ground.luau`.
