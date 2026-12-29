--!strict
-- what the ground under a point is called, for the minimap and the map
local Map = require("../Data/MapLayout")
local WorldMap = require("../Data/WorldMap")

local Place = {}

-- the docks lie outside of the circles of their islands
local DOCK = 75
local docks: { Map.Area } = {}
for _, dock in Map.docks do
	table.insert(docks, { name = dock.name, x = dock.x, z = dock.z, r = DOCK })
end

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
	local area, dock = within(Map.areas, x, z), within(docks, x, z)
	if area and dock then
		return if dock.r < area.r then dock else area
	end
	return area or dock or within(Map.homelands, x, z)
end

function Place.label(x: number, z: number): string
	local area = Place.at(x, z)
	if not area then
		-- the shore and the roads between the circles
		return if WorldMap.kind(x, z) ~= "sea" then WorldMap.island(x, z) or "Open water" else "Open water"
	end
	return if area.levels then `{area.name}, level {area.levels}` else area.name
end

return Place
