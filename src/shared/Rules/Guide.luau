--!strict
local Map = require("../Data/MapLayout")
local Quests = require("../Data/Quests")
local Recipes = require("../Data/Recipes")
local Items = require("../Data/Items")
local Npcs = require("../Data/Npcs")
local Progression = require("./Progression")

local ORDER = { "first_blade", "sharper_edge", "earn_supper", "shadow_at_gate" }

local Guide = {}

export type Target = { x: number, z: number, label: string }

local function npc(id: string): Target
	return { x = Map.npcs[id][1], z = Map.npcs[id][2], label = Npcs[id].name }
end

local function area(id: string): Target
	return { x = Map.areas[id].x, z = Map.areas[id].z, label = Map.areas[id].name }
end

local function nearestNode(fx: number, fz: number): Target
	local best, closest = Map.nodes[1], math.huge
	for _, node in Map.nodes do
		local d = (node.x - fx) ^ 2 + (node.z - fz) ^ 2
		if d < closest then
			best, closest = node, d
		end
	end
	return { x = best.x, z = best.z, label = Items[best.item].name }
end

local function materialsReady(p: Progression.Profile): boolean
	local recipe = Recipes.sword_upgrade_1
	for item, n in recipe.cost do
		if (p.inventory[item] or 0) < n then
			return false
		end
	end
	return p.coins >= recipe.coins
end

-- where the player should head next, or nil when the story is done for now
function Guide.target(p: Progression.Profile, fx: number, fz: number): Target?
	for _, id in ORDER do
		local quest, progress = Quests[id], p.quests.active[id]
		if progress then
			if progress >= quest.count then
				return npc(quest.npc)
			elseif quest.kind == "kill" then
				return area("meadow")
			elseif quest.kind == "craft" then
				return if materialsReady(p) then npc(quest.npc) else area("meadow")
			elseif quest.kind == "gather" then
				return nearestNode(fx, fz)
			end
			return npc(quest.npc)
		elseif not p.quests.done[id] and (quest.requires == nil or p.quests.done[quest.requires]) then
			return npc(quest.npc)
		end
	end
	return nil
end

return Guide
