--!strict
local Map = require("../Data/MapLayout")
local Quests = require("../Data/Quests")
local Recipes = require("../Data/Recipes")
local Items = require("../Data/Items")
local Loot = require("../Data/Loot")
local Npcs = require("../Data/Npcs")
local Shops = require("../Data/Shops")
local Sights = require("../Data/Sights")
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
		if targets[kind] then
			return area(field)
		end
	end
	return nil
end

-- a job can outlive its field: the switch that brought it may be off again
local function field(quest: Quests.Quest): Target?
	return if quest.hunt and Map.areas[quest.hunt] then area(quest.hunt) else hunt(quest.targets)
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
function Guide.source(item: string): Target
	for _, shop in Shops do
		for _, ware in shop.wares do
			if not shop.daily and ware.item == item and Map.npcs[shop.npc] then
				return npc(shop.npc)
			end
		end
	end
	-- several enemies may leave the same thing behind: the easiest field will do
	local field, least = "meadow", math.huge
	for kind, loot in Loot do
		for _, drop in loot.drops do
			local id = Map.hunts[kind]
			if drop.item == item and id then
				local low = tonumber(string.match(Map.areas[id].levels or "", "^%d+")) or 0
				if low < least or (low == least and id < field) then
					field, least = id, low
				end
			end
		end
	end
	return area(field)
end

-- the nearest of several places or people that a job still wants
local function nearest(p: Progression.Profile, id: string, fx: number, fz: number, place: (string) -> Target): Target?
	local best: Target? = nil
	local closest = math.huge
	for target in Quests[id].targets do
		if Quest.wants(p, id, target) then
			local at = place(target)
			local d = (at.x - fx) ^ 2 + (at.z - fz) ^ 2
			if d < closest then
				best, closest = at, d
			end
		end
	end
	return best
end

local function sight(id: string): Target
	local place = Sights[id]
	return { x = place.x, z = place.z, label = place.name }
end

local function dock(id: string): Target
	local to = Ferry.dock(id) :: Map.Dock
	return { x = to.x, z = to.z, label = to.name }
end

-- to the smith once everything is in the bag, before that to the first thing that is missing
local function craft(p: Progression.Profile, quest: Quests.Quest): Target
	local wanted: string? = nil
	for target in quest.targets do
		local id = Crafting.nextStep(p, target)
		if not Crafting.refuse(p, id) then
			return npc(Recipes[id].npc)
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
	return if missing then Guide.source(missing) else area("meadow")
end

local function goal(p: Progression.Profile, fx: number, fz: number): Target?
	for _, id in Quest.order(p) do
		local quest, progress = Quests[id], p.quests.active[id]
		if progress then
			if progress >= quest.count then
				return npc(Quest.receiver(quest))
			elseif quest.kind == "talk" then
				return nearest(p, id, fx, fz, npc)
			elseif quest.kind == "kill" then
				return field(quest)
			elseif quest.kind == "craft" then
				return craft(p, quest)
			elseif quest.kind == "gather" then
				return nearestNode(fx, fz, quest.targets)
			elseif quest.kind == "visit" then
				return nearest(p, id, fx, fz, sight)
			elseif quest.kind == "sail" then
				return nearest(p, id, fx, fz, dock)
			elseif quest.kind == "buy" then
				return Guide.source(next(quest.targets) :: string)
			elseif quest.kind == "parry" then
				return field(quest)
			end
			return npc(quest.npc)
		elseif Quest.available(p, id) then
			return npc(quest.npc)
		end
	end
	return nil
end

-- the dock of a shore. At a sight that lies nearer to one across the water, its own
local function landing(x: number, z: number): Map.Dock
	for _, place in Sights do
		if place.dock and (place.x - x) ^ 2 + (place.z - z) ^ 2 <= place.r ^ 2 then
			return Ferry.dock(place.dock) :: Map.Dock
		end
	end
	return Ferry.nearest(x, z)
end

-- where the player should head next, or nil when the story is done for now. Across the sea that is the ferry
function Guide.target(p: Progression.Profile, fx: number, fz: number): Target?
	local target = goal(p, fx, fz)
	if not target then
		return nil
	end
	local here, there = landing(fx, fz), landing(target.x, target.z)
	if here == there then
		return target
	end
	return { x = here.x, z = here.z, label = `Ferry to {there.name}` }
end

return Guide
