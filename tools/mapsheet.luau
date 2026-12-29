-- writes what tools/mapsheet.py paints: the land of one island as the game itself reads it. Started by tools/mapsheet.sh
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")

local Map = require("../src/shared/Data/MapLayout")
local MapSheets = require("../src/shared/Data/MapSheets")
local Chart = require("../src/shared/Rules/Chart")

local LETTERS = { sea = "~", water = "w", grass = "g", moss = "m", sand = "s", rock = "r", path = "p", lava = "l" }

local id, path = process.args[1], process.args[2]
for _, view in MapSheets.views do
	if view.id == id then
		local box = assert(Chart.box(view.name))
		local rows, heights = {}, {}
		for j = 0, box.d / Chart.CELL - 1 do
			local row, high = {}, {}
			for i = 0, box.w / Chart.CELL - 1 do
				local x, z = box.x + (i + 0.5) * Chart.CELL, box.z + (j + 0.5) * Chart.CELL
				table.insert(row, LETTERS[Chart.ground(x, z)])
				table.insert(high, math.round(Map.height(x, z) * 10) / 10)
			end
			table.insert(rows, table.concat(row))
			table.insert(heights, high)
		end
		local trees, houses = Chart.near(box.x + box.w / 2, box.z + box.d / 2, math.max(box.w, box.d) / 2)
		fs.writeFile(
			path,
			serde.encode("json", {
				view = view,
				box = box,
				cell = Chart.CELL,
				rows = rows,
				heights = heights,
				trees = trees,
				houses = houses,
				paper = MapSheets.paper[id],
				ground = MapSheets.ground[view.name],
				PAPER = MapSheets.PAPER,
				WAVE = MapSheets.WAVE,
				INK = MapSheets.INK,
				SEA = MapSheets.SEA,
			})
		)
		return
	end
end
error("usage: mapsheet.luau aster|elderwood|forge|moonmere land.json")
