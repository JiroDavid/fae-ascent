--!strict
local Map = require("../Data/MapLayout")
local NewMobs = require("../Data/NewMobs")
local Quests = require("../Data/Quests")
local Recipes = require("../Data/Recipes")
local Items = require("../Data/Items")
local Loot = require("../Data/Loot")
local Npcs = require("../Data/Npcs")
local Shops = require("../Data/Shops")
local Crafting = require("./Crafting")
local Ferry = require("./Ferry")
local Progression = require("./Progression")
local Quest = require("./Quest")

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
		if targets[kind] or targets[NewMobs.counts[kind] or ""] then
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

-- who sells an ingredient, or the field of the enemy that leaves it behind
local function source(item: string): Target
	for _, shop in Shops do
		for _, ware in shop.wares do
			if ware.item == item and Map.npcs[shop.npc] then
				return npc(shop.npc)
			end
		end
	end
	for kind, loot in Loot do
		for _, drop in loot.drops do
			if drop.item == item and Map.hunts[kind] then
				return area(Map.hunts[kind])
			end
		end
	end
	return area("meadow")
end

-- to the smith once everything is in the bag, before that to the first thing that is missing
local function craft(p: Progression.Profile, quest: Quests.Quest): Target
	local wanted: string? = nil
	for id in quest.targets do
		if not Crafting.refuse(p, id) then
			return npc(quest.npc)
		end
		-- of several recipes the first by name, so the arrow does not jump about
		if not wanted or id < wanted then
			wanted = id
		end
	end
	local missing: string? = nil
	for item, n in Recipes[wanted :: string].cost do
		-- gel before iron: the meadow pays the coins that the bars cost
		if (p.inventory[item] or 0) < n and (not missing or item > missing) then
			missing = item
		end
	end
	return if missing then source(missing) else area("meadow")
end

local function goal(p: Progression.Profile, fx: number, fz: number): Target?
	for _, id in Quest.ORDER do
		local quest, progress = Quests[id], p.quests.active[id]
		if progress then
			if progress >= quest.count or quest.kind == "talk" then
				return npc(Quest.receiver(quest))
			elseif quest.kind == "kill" then
				return hunt(quest.targets)
			elseif quest.kind == "craft" then
				return craft(p, quest)
			elseif quest.kind == "gather" then
				return nearestNode(fx, fz, quest.targets)
			end
			return npc(quest.npc)
		elseif Quest.available(p, id) then
			return npc(quest.npc)
		end
	end
	return nil
end

-- where the player should head next, or nil when the story is done for now. Across the sea that is the ferry
function Guide.target(p: Progression.Profile, fx: number, fz: number): Target?
	local target = goal(p, fx, fz)
	if not target then
		return nil
	end
	local here, there = Ferry.nearest(fx, fz), Ferry.nearest(target.x, target.z)
	if here == there then
		return target
	end
	return { x = here.x, z = here.z, label = `Ferry to {there.name}` }
end

return Guide
