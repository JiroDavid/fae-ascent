--!strict
-- which places get a marker: only a few, and only the ones worth walking to from here
local Map = require("../Data/MapLayout")
local Ferry = require("./Ferry")

local Waypoints = {}

export type Poi = { id: string, name: string, kind: string, x: number, z: number, height: number }
export type Shown = { poi: Poi, distance: number }

local HALLS, PLACES = 4, 3
local ARRIVED = 26

local list: { Poi } = {}
for _, hall in Map.halls do
	table.insert(list, { id = hall.id, name = hall.name, kind = "hall", x = hall.x, z = hall.z, height = 30 })
end
for _, id in { "meadow", "orchard", "woods", "quarry", "lake", "ridge", "cloister" } do
	local area = Map.areas[id]
	local name = if area.levels then `{area.name}  Lv {area.levels}` else area.name
	table.insert(list, { id = id, name = name, kind = "area", x = area.x, z = area.z, height = 34 })
end

for _, dock in Map.docks do
	table.insert(
		list,
		{ id = `dock_{dock.id}`, name = `Ferry, {dock.name}`, kind = "dock", x = dock.x, z = dock.z, height = 26 }
	)
end

function Waypoints.all(): { Poi }
	return list
end

function Waypoints.pick(x: number, z: number, goal: { x: number, z: number }?): { Shown }
	local kind = if Map.inCity(x, z) then "hall" else "area"
	local here = Ferry.nearest(x, z)
	local near: { Shown }, shown: { Shown } = {}, {}
	for _, poi in list do
		local distance = math.sqrt((poi.x - x) ^ 2 + (poi.z - z) ^ 2)
		local marked = goal ~= nil and (poi.x - goal.x) ^ 2 + (poi.z - goal.z) ^ 2 < 30 ^ 2
		-- a place over the sea is reached through the ferry, so only the ferry is marked
		if distance > ARRIVED and not marked and Ferry.nearest(poi.x, poi.z) == here then
			if poi.kind == "dock" then
				table.insert(shown, { poi = poi, distance = distance })
			elseif poi.kind == kind then
				table.insert(near, { poi = poi, distance = distance })
			end
		end
	end
	table.sort(near, function(a: Shown, b: Shown)
		return a.distance < b.distance
	end)
	for i = 1, math.min(#near, if kind == "hall" then HALLS else PLACES) do
		table.insert(shown, near[i])
	end
	return shown
end

return Waypoints
