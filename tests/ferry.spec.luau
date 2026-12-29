local fs = require("@lune/fs")
local Ferry = require("../src/shared/Rules/Ferry")
local Map = require("../src/shared/Data/MapLayout")
local Route = require("../src/shared/Rules/Route")
local WorldMap = require("../src/shared/Data/WorldMap")

local function gap(ax, az, bx, bz)
	return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2)
end

return {
	["every dock can sail to every other, whatever the level"] = function()
		for _, from in Map.docks do
			for _, to in Map.docks do
				local problem = Ferry.refusal(from.post[1], from.post[2], to.id, false, math.huge)
				assert((problem == nil) == (from ~= to), `{from.id} to {to.id}: {problem}`)
			end
		end
	end,
	["the server turns down bad requests"] = function()
		local aster = Map.docks[1]
		local x, z = aster.post[1], aster.post[2]
		for _, bad in { "nowhere", 7, {}, false } do
			assert(Ferry.refusal(x, z, bad, false, math.huge), "went to an unknown dock")
		end
		assert(Ferry.refusal(x, z, nil, false, math.huge))
		assert(Ferry.refusal(x, z, "forge", true, math.huge), "boarded twice")
		assert(Ferry.refusal(Map.spawn[1], Map.spawn[2], "forge", false, math.huge), "boarded from the plaza")
		assert(Ferry.refusal(x, z, "forge", false, 3), "fled from a fight")
	end,
	["nobody is stranded: every field, person and hall has a road from the dock that serves it"] = function()
		local places = {}
		for id, area in Map.areas do
			if id ~= "town" then
				places[id] = { area.x, area.z }
			end
		end
		for id, spot in Map.npcs do
			places[id] = spot
		end
		for id, spot in places do
			local dock = Ferry.nearest(spot[1], spot[2])
			assert(WorldMap.island(spot[1], spot[2]) == dock.island, `{id} is served from {dock.name}`)
			local path = Route.find(spot[1], spot[2], dock.x, dock.z)
			assert(path[#path][1] == dock.x and path[#path][2] == dock.z, id)
			assert(#path > 2 or gap(spot[1], spot[2], dock.x, dock.z) < 260, `no road from {id} to {dock.name}`)
		end
	end,
	["advice names the levels of the fields around the dock"] = function()
		local words, warning = Ferry.advice(Ferry.dock("elderwood"), 1)
		assert(warning and string.find(words, "3-10", 1, true), words)
		assert(not select(2, Ferry.advice(Ferry.dock("elderwood"), 3)))
		assert(string.find(Ferry.advice(Ferry.dock("aster"), 1), "1-3", 1, true))
		assert(Ferry.levels(Ferry.dock("forge")) == nil)
	end,
	["the ferry leaves the berth smoothly, stays on the water and arrives back in it"] = function()
		for _, dock in Map.docks do
			for _, sea in { "depart", "arrive" } do
				local rest = if sea == "depart" then 0 else 1
				local x, z, dx, dz = Ferry.lane(dock, sea, rest)
				assert(gap(x, z, dock.berth[1], dock.berth[2]) < 0.01, dock.id)
				assert(gap(dx, dz, dock.heading[1], dock.heading[2]) < 0.01, `{dock.id} {sea} heading`)
				local lastX, lastZ = Ferry.lane(dock, sea, 0)
				for i = 1, 60 do
					local px, pz, ax, az = Ferry.lane(dock, sea, i / 60)
					assert(gap(px, pz, lastX, lastZ) < 6, "a jump")
					if gap(px, pz, lastX, lastZ) > 0.1 then
						assert((px - lastX) * ax + (pz - lastZ) * az > 0, `{dock.id} {sea} sails backwards`)
					end
					if gap(px, pz, dock.berth[1], dock.berth[2]) > 30 then
						assert(WorldMap.kind(px, pz) == "sea", `{dock.id} runs aground at {px}, {pz}`)
					end
					lastX, lastZ = px, pz
				end
			end
		end
	end,
	["docks are in reach of their post, and the post of the prompt"] = function()
		for _, dock in Map.docks do
			assert(gap(dock.x, dock.z, dock.post[1], dock.post[2]) < Ferry.REACH, dock.id)
			assert(gap(dock.post[1], dock.post[2], dock.berth[1], dock.berth[2]) < 40, dock.id)
			assert(Ferry.nearest(dock.x, dock.z) == dock)
			assert(math.abs(gap(0, 0, dock.out[1], dock.out[2]) - 1) < 0.001, dock.id)
			assert(math.abs(dock.out[1] * dock.heading[1] + dock.out[2] * dock.heading[2]) < 0.01, dock.id)
		end
	end,
	["the ferry service is started, and the stale sample check runs in Studio only"] = function()
		local source = fs.readFile("src/server/init.server.luau")
		assert(string.find(source, "require(Services.FerryService).start()", 1, true))
		assert(string.find(source, "IsStudio()", 1, true))
	end,
	["the sampler packs cells the way WorldMap reads them"] = function()
		local source = fs.readFile("src/server/Map/WorldSample.luau")
		for _, box in { "Aster", "Elderwood", "Forge", "Moonmere" } do
			local grid = require(`../src/shared/Data/WorldGrid/{box}`)
			local a, b, c, d = string.match(source, `{box} = %\{ (%-?%d+), (%-?%d+), (%-?%d+), (%-?%d+) }`)
			assert(tonumber(a) + 8 == grid.x and tonumber(c) + 8 == grid.z, `{box} box moved, renew its grid`)
			assert((b - a) // 16 + 1 == grid.width, `{box} width`)
			assert((d - c) // 16 + 1 == #grid.rows, `{box} rows`)
		end
	end,
}
