-- the ground under the minimap and the map, and the places that stand on both
local fs = require("@lune/fs")

local Camps = require("../src/shared/Data/Camps")
local Map = require("../src/shared/Data/MapLayout")
local Chart = require("../src/shared/Rules/Chart")
local Marks = require("../src/shared/Rules/Marks")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Quests = require("../src/shared/Data/Quests")

-- how much of a square is what
local function share(x, z, half, kinds)
	local seen, hit = 0, 0
	for dx = -half, half, 8 do
		for dz = -half, half, 8 do
			seen += 1
			hit += if table.find(kinds, Chart.kind(x + dx, z + dz)) then 1 else 0
		end
	end
	return hit / seen
end

return {
	["every chart is whole: rows of one width, and nothing outside of its box"] = function()
		for _, id in { "Aster", "Elderwood", "Forge", "Moonmere" } do
			local data = require(`../src/shared/Data/MapChart/{id}`)
			for j, row in data.rows do
				local width = 0
				for i = 1, #row, 2 do
					local letter, byte = string.sub(row, i, i), string.byte(row, i + 1)
					assert(string.find("~wgmsrpl", letter, 1, true), `{id} row {j}: {letter}`)
					width += (if byte > 92 then byte - 36 else byte - 35) + 1
				end
				assert(width == data.width, `{id} row {j} is {width} wide`)
			end
			local high = #data.rows * Chart.CELL
			local trees, houses = Chart.near(data.x + data.width * 4, data.z + high / 2, 4000)
			assert(#trees > 100 and #houses > 200, `{id}: {#trees} trees, {#houses} houses`)
			for _, thing in { trees, houses } :: any do
				for _, one in thing do
					assert(one.x >= data.x and one.x <= data.x + data.width * Chart.CELL, id)
					assert(one.z >= data.z and one.z <= data.z + high, id)
				end
			end
		end
	end,
	["the chart covers the same islands as the ground the game walks on"] = function()
		for _, id in { "Aster", "Elderwood", "Forge", "Moonmere" } do
			local chart, grid =
				require(`../src/shared/Data/MapChart/{id}`), require(`../src/shared/Data/WorldGrid/{id}`)
			assert(chart.x == grid.x - 8 and chart.z == grid.z - 8, `{id} starts somewhere else, renew both`)
			assert(chart.width == grid.width * 2 - 2, id)
		end
	end,
	["Wolf Ridge has trees, a trail and land around it, not one bare colour"] = function()
		local x, z = -5913, -530
		assert(share(x, z, 130, { "tree" }) > 0.05, "no trees")
		local kinds, count = {}, 0
		for dx = -130, 130, 8 do
			for dz = -130, 130, 8 do
				local kind = Chart.kind(x + dx, z + dz)
				if not kinds[kind] then
					kinds[kind] = true
					count += 1
				end
			end
		end
		assert(count >= 4, `{count} sorts of ground`)
		local near = false
		for _, road in Map.roads do
			for _, point in road do
				near = near or (math.abs(point[1] - x) < 130 and math.abs(point[2] - z) < 130)
			end
		end
		assert(near, "no trail")
	end,
	["the towns of every homeland show streets and roofs"] = function()
		for name, at in { Elderwood = { -5272, 800 }, ["The Forge"] = { 1900, -3560 }, Moonmere = { 2140, 5260 } } do
			assert(Chart.island(at[1], at[2]) == name)
			assert(share(at[1], at[2], 130, { "roof" }) > 0.08, `{name}: roofs {share(at[1], at[2], 130, { "roof" })}`)
			assert(share(at[1], at[2], 130, { "path" }) > 0.08, `{name}: streets`)
		end
	end,
	["a pier is land on the chart and the sea beside it is not"] = function()
		assert(Chart.ground(-4300, 3) == "path" and Chart.ground(-4300, 80) == "sea")
		assert(Chart.ground(-3000, 3000) == "sea" and Chart.island(-3000, 3000) == nil)
	end,
	["every field, ferry, camp and hall is a mark, and every field has a border"] = function()
		local count = { hunt = 0, boss = 0, gather = 0, dock = 0, camp = 0, hall = 0 }
		for _, mark in Marks.places do
			count[mark.kind] += 1
			local field = mark.kind == "hunt" or mark.kind == "boss" or mark.kind == "gather"
			assert((mark.r ~= nil) == field and (mark.area ~= nil) == field, mark.name)
			if field then
				assert(mark.r == Map.areas[mark.area].r, mark.name)
			end
		end
		local fields = 0
		for id in Map.areas do
			fields += if id == "town" then 0 else 1
		end
		assert(count.hunt + count.boss + count.gather == fields)
		assert(count.dock == #Map.docks and count.camp == #Camps and count.hall == #Map.halls)
	end,
	["whoever has a quest or owes a pay has a stone, and nobody else"] = function()
		local p = Progression.newProfile()
		local first = Quest.ORDER[1]
		local givers = Marks.givers(p)
		assert(#givers == 1 and givers[1].npc == Quests[first].npc and not givers[1].ready)
		p.quests.active[first] = 0
		assert(#Marks.givers(p) == 0, "an unfinished job shows nobody")
		p.quests.active[first] = Quests[first].count
		givers = Marks.givers(p)
		assert(#givers == 1 and givers[1].npc == Quest.receiver(Quests[first]) and givers[1].ready)
	end,
	["a giver who stands at a camp leaves its sign free"] = function()
		local guide = Map.npcs.guide
		assert((Marks.signAt(guide[1], guide[2]) :: any).kind == "camp")
		assert(Marks.givers(Progression.newProfile())[1].beside == true)
		assert(Marks.signAt(-5913, -530) == nil)
	end,
	["the minimap and the map take their places from the same list, and need no editable image"] = function()
		local hud, menu = fs.readFile("src/client/Hud.client.luau"), fs.readFile("src/client/Menu.client.luau")
		for name, source in { Hud = hud, Menu = menu } do
			assert(string.find(source, "in Marks.places do", 1, true), name)
			assert(string.find(source, "Marks.givers(", 1, true), name)
		end
		assert(not string.find(fs.readFile("src/client/MapImage.luau"), "CreateEditableImage", 1, true))
	end,
}
