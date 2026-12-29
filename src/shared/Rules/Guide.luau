--!strict
local Map = require("../Data/MapLayout")
local Quests = require("../Data/Quests")
local Recipes = require("../Data/Recipes")
local Items = require("../Data/Items")
local Npcs = require("../Data/Npcs")
local Progression = require("./Progression")

-- the story, one quest after the other: each asks for the one before it
local ORDER: { string } = {}
do
	local after: { [string]: string } = {}
	for id, quest in Quests do
		if quest.requires then
			after[quest.requires] = id
		end
	end
	local id: string? = "first_blade"
	while id do
		table.insert(ORDER, id)
		id = after[id]
	end
end

local Guide = {}

export type Target = { x: number, z: number, label: string }

local function npc(id: string): Target
	return { x = Map.npcs[id][1], z = Map.npcs[id][2], label = Npcs[id].name }
end

local function area(id: string): Target
	return { x = Map.areas[id].x, z = Map.areas[id].z, label = Map.areas[id].name }
end

-- the field of the enemy the quest wants, nil while it has no place in the world yet
local function hunt(targets: { [string]: boolean }): Target?
	for kind, field in Map.hunts do
		if targets[kind] then
			return area(field)
		end
	end
	return nil
end

local function nearestNode(fx: number, fz: number, targets: { [string]: boolean }): Target
	local best, closest = Map.nodes[1], math.huge
	for _, node in Map.nodes do
		local d = (node.x - fx) ^ 2 + (node.z - fz) ^ 2
		if targets[node.item] and d < closest then
			best, closest = node, d
		end
	end
	return { x = best.x, z = best.z, label = Items[best.item].name }
end

local function materialsReady(p: Progression.Profile, targets: { [string]: boolean }): boolean
	for id in targets do
		local recipe = Recipes[id]
		local ready = recipe ~= nil and p.coins >= recipe.coins
		if ready then
			for item, n in recipe.cost do
				ready = ready and (p.inventory[item] or 0) >= n
			end
		end
		if ready then
			return true
		end
	end
	return false
end

-- where the player should head next, or nil when the story is done for now
function Guide.target(p: Progression.Profile, fx: number, fz: number): Target?
	for _, id in ORDER do
		local quest, progress = Quests[id], p.quests.active[id]
		if progress then
			if progress >= quest.count then
				return npc(quest.npc)
			elseif quest.kind == "kill" then
				return hunt(quest.targets)
			elseif quest.kind == "craft" then
				return if materialsReady(p, quest.targets) then npc(quest.npc) else area("meadow")
			elseif quest.kind == "gather" then
				return nearestNode(fx, fz, quest.targets)
			end
			return npc(quest.npc)
		elseif not p.quests.done[id] and (quest.requires == nil or p.quests.done[quest.requires]) then
			return npc(quest.npc)
		end
	end
	return nil
end

return Guide
