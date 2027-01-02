--!strict
-- the one thing to do now: the line at the top of the screen, and whose head the marker is over. The story comes first,
-- without one it is a bounty
local Bounties = require("../Data/Bounties")
local Npcs = require("../Data/Npcs")
local Quests = require("../Data/Quests")
local Recipes = require("../Data/Recipes")
local Progression = require("./Progression")
local Quest = require("./Quest")

local Objective = {}

-- finished: somebody waits to pay for it. npc: who the marker is over. ready: how many jobs can be handed in
export type Objective = { text: string?, finished: boolean, npc: string?, ready: number }

local function asked(quest: Quests.Quest, progress: number): string
	return if quest.count > 1 then `{quest.task}, {progress} of {quest.count}` else quest.task
end

-- the first by name who still has to be asked, so that the marker does not jump about
local function asking(p: Progression.Profile, id: string, quest: Quests.Quest): string?
	local best: string? = nil
	for target in quest.targets do
		if Quest.wants(p, id, target) and (not best or target < best) then
			best = target
		end
	end
	return best
end

local function maker(quest: Quests.Quest): string?
	local best: string? = nil
	for target in quest.targets do
		if Recipes[target].npc == quest.npc then
			return quest.npc
		elseif not best or target < best then
			best = target
		end
	end
	return if best then Recipes[best].npc else nil
end

function Objective.of(p: Progression.Profile): Objective
	local now: Objective = { text = nil, finished = false, npc = nil, ready = 0 }
	for _, id in Quest.order(p) do
		local quest, progress = Quests[id], p.quests.active[id]
		if progress then
			local receiver = Quest.receiver(quest)
			local complete = progress >= quest.count
			now.ready += if complete then 1 else 0
			if not now.text then
				now.finished = complete
				now.text = if complete then `Return to {Npcs[receiver].name}` else asked(quest, progress)
			end
			if complete then
				now.npc = now.npc or receiver
			elseif quest.kind == "talk" then
				now.npc = now.npc or asking(p, id, quest)
			elseif quest.kind == "craft" then
				now.npc = now.npc or maker(quest)
			end
		elseif Quest.available(p, id) then
			-- the marker belongs to what the line says
			if not now.text then
				now.text, now.npc = `Talk to {Npcs[quest.npc].name}`, quest.npc
			end
		end
	end
	-- a bounty that is done comes before one that is not
	local best: string? = nil
	for id, progress in p.bounties.active do
		local bounty = Bounties[id]
		if bounty then
			local complete = progress >= bounty.count
			now.ready += if complete then 1 else 0
			local other = best and p.bounties.active[best] >= Bounties[best].count
			if not best or (complete and not other) or (complete == other and id < best) then
				best = id
			end
		end
	end
	if not now.text and best then
		local bounty, progress = Bounties[best], p.bounties.active[best]
		now.finished = progress >= bounty.count
		now.text = if now.finished then `Return to {Npcs[bounty.npc].name}` else asked(bounty, progress)
		now.npc = if now.finished then bounty.npc else nil
	end
	return now
end

return Objective
