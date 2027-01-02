local Progression = require("../src/shared/Rules/Progression")
local Guide = require("../src/shared/Rules/Guide")
local Route = require("../src/shared/Rules/Route")
local Combat = require("../src/shared/Rules/Combat")
local Map = require("../src/shared/Data/MapLayout")
local Quest = require("../src/shared/Rules/Quest")
local Quests = require("../src/shared/Data/Quests")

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
		assert(Guide.target(p, Map.areas.quarry.x, Map.areas.quarry.z).label == "Copper Ore")
		assert(Guide.target(p, Map.spawn[1], Map.spawn[2]).label == "Carrot", "supper starts near the city")
		p.quests.active = {}
		for id in Quests do
			p.quests.done[id] = true
		end
		assert(Guide.target(p, 0, 10) == nil)
	end,
	["the guide leads every story quest to its giver and its field"] = function()
		local p = Progression.newProfile()
		for id, quest in Quests do
			assert(Map.npcs[quest.npc], `{id}: {quest.npc} has no place`)
			-- one of the opening is not in the order without its switch
			if quest.kind == "kill" and not quest.opening and Quest.possible(quest) then
				p.quests = { active = { [id] = 0 }, done = {} }
				for other in Quests do
					p.quests.done[other] = other ~= id
				end
				for kind in quest.targets do
					local field = Map.areas[quest.hunt or Map.hunts[kind]]
					assert(Guide.target(p, field.x, field.z).x == field.x, id)
				end
			end
		end
	end,
	["every quest target that is hunted or gathered has a place on the map"] = function()
		for id, quest in Quests do
			for target in quest.targets do
				if quest.kind == "kill" and Quest.possible(quest) then
					assert(
						Map.hunts[target] or Map.areas[quest.hunt or ""],
						`{id}: nobody knows where a {target} lives`
					)
				elseif quest.kind == "gather" then
					local found = false
					for _, node in Map.nodes do
						found = found or node.item == target
					end
					assert(found, `{id}: no {target} anywhere`)
				end
			end
		end
	end,
	["long trips follow the roads"] = function()
		local onRoad = {}
		for _, road in Map.roads do
			for _, point in road do
				onRoad[point] = true
			end
		end
		local path = Route.find(Map.spawn[1], Map.spawn[2], Map.areas.meadow.x, Map.areas.meadow.z)
		assert(#path > 10, #path)
		assert(path[1][1] == Map.spawn[1] and path[#path][1] == Map.areas.meadow.x)
		for i = 2, #path - 1 do
			assert(onRoad[path[i]], `point {i} is off the road`)
		end
		assert(#Route.find(0, 0, 10, 10) == 2)
	end,
	["a trip over the sea leads to the ferry on this side"] = function()
		local dock = Map.docks[1]
		local path = Route.find(Map.spawn[1], Map.spawn[2], Map.areas.woods.x, Map.areas.woods.z)
		assert(#path > 10 and path[#path][1] == dock.x and path[#path][2] == dock.z)
		local p = Progression.newProfile()
		local target = Guide.target(p, -4430, 8)
		assert(target.label == "Ferry to Aster Docks" and target.x == -4216, target.label)
		assert(Guide.target(p, 0, 10).label ~= target.label)
	end,
	["mana comes back over time up to the cap"] = function()
		assert(Combat.regen(10, 2, 100) == 22)
		assert(Combat.regen(99, 5, 100) == 100)
	end,
}
