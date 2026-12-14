local Map = require("../src/shared/Data/MapLayout")

return {
	["the town and every mob area are flat ground"] = function()
		for _, spot in
			{
				{ 0, 0 },
				{ 60, -40 },
				{ Map.areas.meadow.x, Map.areas.meadow.z },
				{ Map.areas.cloister.x, Map.areas.cloister.z },
			}
		do
			assert(Map.height(spot[1], spot[2]) == Map.GROUND)
		end
	end,
	["the lake is water, the edge of the world is mountain"] = function()
		assert(Map.material(Map.areas.lake.x, Map.areas.lake.z) == "Water")
		assert(Map.height(990, 0) > Map.GROUND + 40)
	end,
	["the dojo frog pond is still there"] = function()
		assert(Map.material(32, 4) == "Water" and Map.height(32, 4) < 0)
		assert(Map.material(44, 4) ~= "Water")
	end,
	["roads are cobbled in town and dirt outside"] = function()
		assert(Map.material(0, 100) == "Cobblestone")
		assert(Map.material(Map.roads[2][1][1], Map.roads[2][1][2]) ~= "Water")
	end,
	["quest places are on dry walkable land"] = function()
		for id, npc in Map.npcs do
			assert(Map.material(npc[1], npc[2]) ~= "Water", id)
		end
		for _, node in Map.nodes do
			assert(Map.material(node.x, node.z) ~= "Water", node.item)
			assert(Map.height(node.x, node.z) <= Map.GROUND + 4, node.item)
		end
	end,
	["scatter is the same every time and keeps off roads and town"] = function()
		local a, b = Map.scatter(), Map.scatter()
		assert(#a == #b and #a > 300 and a[1].x == b[1].x)
		for _, item in a do
			assert(item.x * item.x + item.z * item.z > Map.TOWN * Map.TOWN)
			assert(Map.roadDistance(item.x, item.z) > 8)
		end
	end,
}
