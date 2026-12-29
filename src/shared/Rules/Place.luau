--!strict
-- what the ground under a point is called, for the minimap and the map
local Map = require("../Data/MapLayout")

local Place = {}

local function within(list: { [any]: Map.Area }, x: number, z: number): Map.Area?
	local best: Map.Area? = nil
	for _, area in list do
		if (x - area.x) ^ 2 + (z - area.z) ^ 2 < area.r ^ 2 and (not best or area.r < best.r) then
			best = area
		end
	end
	return best
end

-- the smallest named place around a point: a wood before the island it grows on
function Place.at(x: number, z: number): Map.Area?
	return within(Map.areas, x, z) or within(Map.homelands, x, z)
end

function Place.label(x: number, z: number): string
	local area = Place.at(x, z)
	if not area then
		return "Open water"
	end
	return if area.levels then `{area.name}, level {area.levels}` else area.name
end

return Place
