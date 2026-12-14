local Map = require("../src/shared/Data/MapLayout")
local Route = require("../src/shared/Rules/Route")

local function overlaps(a, b)
	return math.abs(a.x - b.x) < a.hx + b.hx and math.abs(a.z - b.z) < a.hz + b.hz
end

return {
	["the frontier has height worth flying over"] = function()
		assert(Map.SIZE >= 5000)
		assert(Map.height(2000, -2700) < Map.GROUND, "no river in the gorge")
		assert(Map.height(-2500, -800) > 280, "no mesa")
		assert(Map.material(Map.greatLake.x + 500, Map.greatLake.z) == "Water")
		local peak = 0
		for x = -4000, 4000, 100 do
			peak = math.max(peak, Map.height(x, -3600))
		end
		assert(peak > 600, peak)
	end,
	["you spawn at one end and the tower is at the other"] = function()
		assert(Map.spawn[2] > 600 and Map.tower[2] < -700)
		assert(Map.inCity(Map.spawn[1], Map.spawn[2]))
	end,
	["the city is flat, the lake and river are water, the rim is mountain"] = function()
		assert(Map.height(0, 500) == Map.GROUND and Map.height(200, 300) == Map.GROUND)
		assert(Map.material(Map.areas.lake.x, Map.areas.lake.z) == "Water")
		assert(Map.material(120, Map.riverAt(120)) == "Water")
		assert(Map.height(4990, 0) > Map.GROUND + 200)
	end,
	["the city is dense and nothing sits on a street or another building"] = function()
		local all = Map.buildings()
		assert(#all > 90, #all)
		for i, a in all do
			assert(Map.inCity(a.x, a.z), "outside walls")
			assert(Map.roadDistance(a.x, a.z) > math.min(a.hx, a.hz) + 3, "on a street")
			for j = i + 1, #all do
				assert(not overlaps(a, all[j]), "buildings overlap")
			end
			for _, hall in Map.halls do
				assert(not overlaps(a, hall), "covers " .. hall.name)
			end
		end
	end,
	["the townspeople stand inside their own halls"] = function()
		for _, id in { "guide", "blacksmith", "cook" } do
			local npc, found = Map.npcs[id], false
			for _, hall in Map.halls do
				found = found or (math.abs(npc[1] - hall.x) < hall.hx and math.abs(npc[2] - hall.z) < hall.hz)
			end
			assert(found, id)
		end
	end,
	["every hall, hunting ground and gathering spot can be reached by road"] = function()
		local goals = {}
		for _, npc in Map.npcs do
			table.insert(goals, npc)
		end
		for _, id in { "meadow", "cloister", "lake", "quarry", "orchard", "woods", "ridge", "cathedral", "arena" } do
			table.insert(goals, { Map.areas[id].x, Map.areas[id].z })
		end
		for _, goal in goals do
			local path = Route.find(Map.spawn[1], Map.spawn[2], goal[1], goal[2])
			assert(#path > 2, `no road to {goal[1]},{goal[2]}`)
		end
		for _, node in Map.nodes do
			assert(Map.material(node.x, node.z) ~= "Water", node.item)
		end
	end,
	["scatter is the same every time and keeps off roads, water and the city"] = function()
		local a, b = Map.scatter(), Map.scatter()
		assert(#a == #b and #a > 900 and a[1].x == b[1].x, #a)
		for _, item in a do
			assert(not Map.inCity(item.x, item.z))
			assert(Map.roadDistance(item.x, item.z) > 8)
			assert(Map.material(item.x, item.z) ~= "Water")
		end
	end,
}
