local Waypoints = require("../src/shared/Rules/Waypoints")
local Map = require("../src/shared/Data/MapLayout")

local function ids(list)
	local out = {}
	for _, entry in list do
		out[entry.poi.id] = true
	end
	return out
end

return {
	["in the city you see at most four nearby halls and the tower"] = function()
		local shown = Waypoints.pick(Map.spawn[1], Map.spawn[2], nil)
		local halls, others = 0, 0
		for _, entry in shown do
			if entry.poi.kind == "hall" then
				halls += 1
			else
				others += 1
				assert(entry.poi.kind == "tower", entry.poi.id)
			end
		end
		assert(halls == 4 and others == 1, `{halls} {others}`)
	end,
	["outside the walls you see the three nearest places and no halls"] = function()
		local lake = Map.areas.lake
		local shown = Waypoints.pick(-1300, 1400, nil)
		assert(#shown == 4, #shown)
		assert(ids(shown).lake and ids(shown).orchard and ids(shown).tower, lake.name)
		for _, entry in shown do
			assert(entry.poi.kind ~= "hall")
		end
	end,
	["a place you are standing at, or one the quest already marks, is left off"] = function()
		local door
		for _, poi in Waypoints.all() do
			if poi.id == "smithy" then
				door = poi
			end
		end
		assert(not ids(Waypoints.pick(door.x, door.z + 5, nil)).smithy)
		assert(not ids(Waypoints.pick(Map.spawn[1], Map.spawn[2], { x = door.x, z = door.z })).smithy)
	end,
}
