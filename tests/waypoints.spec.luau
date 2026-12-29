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
	["in the city you see the four nearest halls and the ferry"] = function()
		local shown = Waypoints.pick(Map.spawn[1], Map.spawn[2], nil)
		assert(#shown == 5, #shown)
		for _, entry in shown do
			assert(entry.poi.kind == "hall" or entry.poi.id == "dock_aster", entry.poi.id)
		end
		assert(ids(shown).store and ids(shown).guild and ids(shown).dock_aster)
	end,
	["outside the walls you see the places of this island and its ferry"] = function()
		local shown = Waypoints.pick(-4430, 8, nil)
		assert(#shown == 4, #shown)
		assert(ids(shown).woods and ids(shown).ridge and ids(shown).cloister and ids(shown).dock_elderwood)
	end,
	["nothing unbuilt gets a marker"] = function()
		for _, poi in Waypoints.all() do
			assert(poi.kind == "dock" or Map.kind(poi.x, poi.z) ~= "sea", poi.id)
			assert(poi.kind ~= "tower", "add the tower back once it stands in the place")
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
