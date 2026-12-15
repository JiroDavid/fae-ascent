local Progression = require("../src/shared/Rules/Progression")
local Guide = require("../src/shared/Rules/Guide")
local Route = require("../src/shared/Rules/Route")
local Combat = require("../src/shared/Rules/Combat")
local Map = require("../src/shared/Data/MapLayout")

return {
	["the guide points at whatever the player should do next"] = function()
		local p = Progression.newProfile()
		assert(Guide.target(p, 0, 10).x == Map.npcs.guide[1])
		p.quests.active.first_blade = 0
		assert(Guide.target(p, 0, 10).x == Map.areas.meadow.x)
		p.quests.active.first_blade = 3
		assert(Guide.target(p, 0, 10).x == Map.npcs.guide[1])
		p.quests.active = { earn_supper = 0 }
		p.quests.done = { first_blade = true, sharper_edge = true }
		assert(Guide.target(p, -1790, 1500).label == "Copper Ore")
		p.quests.active = {}
		p.quests.done = { first_blade = true, sharper_edge = true, earn_supper = true, shadow_at_gate = true }
		assert(Guide.target(p, 0, 10) == nil)
	end,
	["long trips follow the roads"] = function()
		local path = Route.find(Map.spawn[1], Map.spawn[2], Map.areas.cloister.x, Map.areas.cloister.z)
		assert(#path > 3)
		assert(path[1][1] == Map.spawn[1] and path[#path][1] == Map.areas.cloister.x)
		for i = 2, #path - 1 do
			assert(Map.roadDistance(path[i][1], path[i][2]) < 7)
		end
		assert(#Route.find(0, 0, 10, 10) == 2)
	end,
	["mana comes back over time up to the cap"] = function()
		assert(Combat.regen(10, 2, 100) == 22)
		assert(Combat.regen(99, 5, 100) == 100)
	end,
}
