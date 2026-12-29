-- writes what tools/mapsheet.py paints: the land of one island as the game itself reads it. Started by tools/mapsheet.sh
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")

local ArenaData = require("../src/server/Map/ArenaData")
local Arenas = require("../src/shared/Data/Arenas")
local Map = require("../src/shared/Data/MapLayout")
local MapSheets = require("../src/shared/Data/MapSheets")
local Chart = require("../src/shared/Rules/Chart")

local LETTERS = { sea = "~", water = "w", grass = "g", moss = "m", sand = "s", rock = "r", path = "p", lava = "l" }

-- what Map/ArenaBuild puts into the world: the two boss places and the homes, with the plan of what is solid in them
local function places(box): { any }
	local out = {}
	local function add(kind: string, area: string, kits, r: number?)
		local at = ArenaData.middles[area]
		if at[1] < box.x or at[1] > box.x + box.w or at[3] < box.z or at[3] > box.z + box.d then
			return
		end
		local plan = {}
		for name in kits do
			for _, s in ArenaData.kits[name].solids do
				local corners, low = {}, math.huge
				for _, i in { -0.5, 0.5 } do
					for _, j in { -0.5, 0.5 } do
						for _, k in { -0.5, 0.5 } do
							local a, b, c = s[5] * i, s[6] * j, s[7] * k
							table.insert(corners, {
								at[1] + s[2] + s[8] * a + s[9] * b + s[10] * c,
								at[3] + s[4] + s[14] * a + s[15] * b + s[16] * c,
							})
							low = math.min(low, s[3] + s[11] * a + s[12] * b + s[13] * c)
						end
					end
				end
				table.insert(plan, { corners = corners, low = low })
			end
		end
		table.insert(out, { kind = kind, x = at[1], z = at[3], r = r or 16, great = r ~= nil, plan = plan })
	end
	for kind, arena in Arenas.list do
		add(kind, arena.area, arena.kits, Map.areas[arena.area].r)
	end
	for kind, home in Arenas.homes do
		add(kind, kind, home.kits)
	end
	table.sort(out, function(a, b)
		return a.kind < b.kind
	end)
	return out
end

-- the trees that had to make room for them
local function standing(trees)
	local gone = {}
	for _, list in { Arenas.list, Arenas.homes } do
		for _, place in list :: any do
			for _, h in place.hidden do
				table.insert(gone, h)
			end
		end
	end
	local out = {}
	for _, tree in trees do
		local there = true
		for _, h in gone do
			if math.abs(tree.x - h[3]) < 3 and math.abs(tree.z - h[4]) < 3 then
				there = false
			end
		end
		if there then
			table.insert(out, tree)
		end
	end
	return out
end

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
				trees = standing(trees),
				places = places(box),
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
