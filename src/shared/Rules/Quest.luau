--!strict
local Quests = require("../Data/Quests")
local Inventory = require("./Inventory")
local Progression = require("./Progression")
local SkillTree = require("./SkillTree")

local Quest = {}

function Quest.accept(p: Progression.Profile, id: string): (boolean, string?)
	local quest = Quests[id]
	if not quest then
		return false, "unknown quest"
	end
	if p.quests.done[id] or p.quests.active[id] then
		return false, "already taken"
	end
	if quest.requires and not p.quests.done[quest.requires] then
		return false, "locked"
	end
	-- an upgrade made before taking the quest would otherwise leave it impossible
	-- so would "talk to the person you are already talking to", which only showed a greyed out 0/1
	local already = (quest.kind == "craft" and p.weapon.upgrade > 0)
		or (quest.kind == "talk" and quest.targets[quest.npc])
	p.quests.active[id] = if already then quest.count else 0
	-- the race weapon is already in hand by now, so this only arms somebody without one
	if quest.gives and p.weapon.id == "" then
		p.weapon.id = quest.gives
	end
	return true
end

function Quest.record(p: Progression.Profile, event: { kind: string, target: string }): { string }
	local changed = {}
	for id, progress in p.quests.active do
		local quest = Quests[id]
		if quest and quest.kind == event.kind and quest.targets[event.target] and progress < quest.count then
			p.quests.active[id] = progress + 1
			table.insert(changed, id)
		end
	end
	return changed
end

function Quest.turnIn(p: Progression.Profile, id: string, npcId: string): (boolean, string?)
	local quest = Quests[id]
	local progress = p.quests.active[id]
	if not quest or not progress then
		return false, "not active"
	end
	if quest.npc ~= npcId then
		return false, "wrong npc"
	end
	if progress < quest.count then
		return false, "unfinished"
	end
	p.quests.active[id] = nil
	p.quests.done[id] = true
	p.coins += quest.coins
	if quest.takes then
		Inventory.remove(p, quest.takes, 1)
	end
	if quest.reward then
		Inventory.add(p, quest.reward, 1)
	end
	if quest.rankXp then
		SkillTree.addRankXp(p.skills, quest.rankXp)
	end
	Progression.addXp(p, quest.xp)
	return true
end

return Quest
