--!strict
-- the places that the minimap and the map both show, so that neither can miss one the other has
local Bounties = require("../Data/Bounties")
local Camps = require("../Data/Camps")
local Map = require("../Data/MapLayout")
local Npcs = require("../Data/Npcs")
local Quests = require("../Data/Quests")
local Progression = require("./Progression")
local Quest = require("./Quest")

local Marks = {}

export type Kind = "hunt" | "boss" | "gather" | "dock" | "camp" | "hall"
export type Mark = {
	kind: Kind,
	name: string,
	about: string,
	x: number,
	z: number,
	-- fields have a border
	r: number?,
	-- the id in Map.areas, for what has to be found first
	area: string?,
}
-- ready: a finished job is waiting to be handed in, otherwise there is a new one to take
-- beside: somebody stands at a camp or a ferry, so his stone goes above its sign
export type Giver = { npc: string, name: string, x: number, z: number, ready: boolean, beside: boolean }

local function firstLevel(id: string): number
	return tonumber(string.match(Map.areas[id].levels or "", "^%d+")) or 1000
end

local function build(): { Mark }
	local out: { Mark } = {}
	local ids: { string } = {}
	for id in Map.areas do
		-- the city is the sheet itself, not a place on it
		if id ~= "town" then
			table.insert(ids, id)
		end
	end
	-- hunting grounds by level, then quiet places by name
	table.sort(ids, function(a, b)
		local first, second = firstLevel(a), firstLevel(b)
		return if first == second then Map.areas[a].name < Map.areas[b].name else first < second
	end)
	for _, id in ids do
		local area = Map.areas[id]
		table.insert(out, {
			kind = if area.boss then "boss" elseif area.levels then "hunt" else "gather",
			name = area.name,
			about = if area.boss
				then `Boss, level {area.levels}`
				elseif area.levels then `Enemies, level {area.levels}`
				else "Gathering, safe",
			x = area.x,
			z = area.z,
			r = area.r,
			area = id,
		})
	end
	for _, dock in Map.docks do
		table.insert(out, { kind = "dock", name = dock.name, about = "Ferry", x = dock.x, z = dock.z })
	end
	for _, camp in Camps do
		local beside: string? = nil
		for _, dock in Map.docks do
			if (dock.x - camp.x) ^ 2 + (dock.z - camp.z) ^ 2 < 300 ^ 2 then
				beside = dock.name
			end
		end
		table.insert(out, {
			kind = "camp",
			name = if beside then `Camp by {beside}` else "Camp in the town",
			about = "You wake here after a defeat",
			x = camp.x,
			z = camp.z,
		})
	end
	for _, hall in Map.halls do
		table.insert(out, { kind = "hall", name = hall.name, about = "", x = hall.x, z = hall.z })
	end
	return out
end
Marks.places = build()

-- the ferry or the camp whose sign covers a point
function Marks.signAt(x: number, z: number): Mark?
	for _, mark in Marks.places do
		if (mark.kind == "dock" or mark.kind == "camp") and (mark.x - x) ^ 2 + (mark.z - z) ^ 2 < 15 ^ 2 then
			return mark
		end
	end
	return nil
end

-- who has a job to give or to pay right now
function Marks.givers(p: Progression.Profile): { Giver }
	local out: { Giver } = {}
	local at: { [string]: Giver } = {}
	local function add(npc: string, ready: boolean)
		local known = at[npc]
		if known then
			known.ready = known.ready or ready
			return
		end
		local spot = Map.npcs[npc]
		if spot then
			local giver = {
				npc = npc,
				name = Npcs[npc].name,
				x = spot[1],
				z = spot[2],
				ready = ready,
				beside = Marks.signAt(spot[1], spot[2]) ~= nil,
			}
			at[npc] = giver
			table.insert(out, giver)
		end
	end
	for _, id in Quest.ORDER do
		local quest, progress = Quests[id], p.quests.active[id]
		if progress then
			if progress >= quest.count then
				add(Quest.receiver(quest), true)
			end
		elseif Quest.available(p, id) then
			add(quest.npc, false)
		end
	end
	for id, progress in p.bounties.active do
		local bounty = Bounties[id]
		if bounty and progress >= bounty.count then
			add(bounty.npc, true)
		end
	end
	return out
end

return Marks
