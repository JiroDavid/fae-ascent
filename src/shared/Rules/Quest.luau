--!strict
local Features = require("../Features")
local Items = require("../Data/Items")
local Mobs = require("../Data/Mobs")
local NewMobs = require("../Data/NewMobs")
local Quests = require("../Data/Quests")
local Recipes = require("../Data/Recipes")
local Inventory = require("./Inventory")
local Progression = require("./Progression")
local SkillTree = require("./SkillTree")
local Weapon = require("./Weapon")

local Quest = {}

function Quest.requires(quest: Quests.Quest, opening: boolean): string?
	return if opening then quest.openingRequires or quest.requires else quest.requires
end

-- the chain from first to last, every quest after the one it requires. opening: the order of Features.OpeningMode, with
-- the jobs beside the line at the end, so that the arrow never prefers one of them
function Quest.chain(opening: boolean): { string }
	local out: { string } = {}
	local aside: { string } = {}
	local last: string? = nil
	repeat
		local found: string? = nil
		for id, quest in Quests do
			local skipped = if opening then quest.openingSide else quest.opening
			if not skipped and Quest.requires(quest, opening) == last then
				assert(not found, `{id} and {found} both follow {last}`)
				found = id
			end
		end
		if found then
			table.insert(out, found)
			last = found
		end
	until not found
	for id, quest in Quests do
		if opening and quest.openingSide then
			table.insert(aside, id)
		end
	end
	table.sort(aside)
	table.move(aside, 1, #aside, #out + 1, out)
	return out
end
Quest.ORDER = Quest.chain(Features.OpeningMode)

-- a hunt for something that is not in the world yet is not offered, so nobody gets stuck on it
function Quest.possible(quest: Quests.Quest): boolean
	if quest.kind ~= "kill" then
		return true
	end
	for target in quest.targets do
		if Mobs[target] then
			return true
		end
	end
	return false
end

function Quest.available(p: Progression.Profile, id: string, opening: boolean?): boolean
	local quest = Quests[id]
	local new = if opening == nil then Features.OpeningMode else opening
	if not quest or (quest.opening and (not new or p.quests.done.sharper_edge)) then
		-- whoever was past this place before there was an opening never has to go back for it
		return false
	end
	local before = Quest.requires(quest, new)
	return not p.quests.done[id]
		and not p.quests.active[id]
		and (before == nil or p.quests.done[before] == true)
		and Quest.possible(quest)
end

-- an upgrade or a weapon made before taking the quest would otherwise leave it impossible
local function made(p: Progression.Profile, quest: Quests.Quest): boolean
	for target in quest.targets do
		local recipe = Recipes[target]
		if recipe.makes then
			if Weapon.owns(p, recipe.makes) then
				return true
			end
		else
			local best = p.weapon.upgrade
			for _, upgrade in p.weapons do
				best = math.max(best, upgrade)
			end
			if best > (recipe.upgradeFrom or 0) then
				return true
			end
		end
	end
	return false
end

-- who takes the finished job
function Quest.receiver(quest: Quests.Quest): string
	return quest.receiver or quest.npc
end

function Quest.accept(p: Progression.Profile, id: string): (boolean, string?)
	local quest = Quests[id]
	if not quest then
		return false, "unknown quest"
	end
	if p.quests.done[id] or p.quests.active[id] then
		return false, "already taken"
	end
	if not Quest.available(p, id) then
		return false, "locked"
	end
	-- "talk to the person you are already talking to" would only show a greyed out 0/1
	local already = (quest.kind == "craft" and made(p, quest)) or (quest.kind == "talk" and quest.targets[quest.npc])
	p.quests.active[id] = if already then quest.count else 0
	-- the race weapon is already in hand by now, so this only arms somebody without one
	if quest.gives and p.weapon.id == "" then
		p.weapon.id = quest.gives
	end
	return true
end

function Quest.counts(quest: Quests.Quest, event: { kind: string, target: string }): boolean
	local also = if event.kind == "kill" then NewMobs.counts[event.target] else nil
	return quest.kind == event.kind
		and (quest.targets[event.target] == true or (also ~= nil and quest.targets[also] == true))
end

function Quest.record(p: Progression.Profile, event: { kind: string, target: string }): { string }
	local changed = {}
	for id, progress in p.quests.active do
		local quest = Quests[id]
		-- a step that Nimwe put on the blade finishes Dunmar's lesson, he could not do it a second time
		local other = quest and quest.kind == "craft" and event.kind == "craft" and made(p, quest)
		if quest and progress < quest.count and (other or Quest.counts(quest, event)) then
			p.quests.active[id] = progress + 1
			table.insert(changed, id)
		end
	end
	return changed
end

-- hands over everything a finished job pays
function Quest.pay(p: Progression.Profile, quest: Quests.Quest)
	p.coins += quest.coins
	if quest.takes then
		Inventory.remove(p, quest.takes, 1)
	end
	if quest.reward then
		Inventory.add(p, quest.reward, 1)
	end
	for item, count in quest.items or {} do
		Inventory.add(p, item, count)
	end
	if quest.rankXp then
		SkillTree.addRankXp(p.skills, quest.rankXp)
	end
	Progression.addXp(p, quest.xp)
end

function Quest.turnIn(p: Progression.Profile, id: string, npcId: string): (boolean, string?)
	local quest = Quests[id]
	local progress = p.quests.active[id]
	if not quest or not progress then
		return false, "not active"
	end
	if Quest.receiver(quest) ~= npcId then
		return false, "wrong npc"
	end
	if progress < quest.count then
		return false, "unfinished"
	end
	p.quests.active[id] = nil
	p.quests.done[id] = true
	if p.quests.falls then
		p.quests.falls[id] = nil
	end
	Quest.pay(p, quest)
	return true
end

-- the words of what a job pays, for the quest window
function Quest.words(quest: Quests.Quest): string
	local parts = {}
	if quest.coins > 0 then
		table.insert(parts, `{quest.coins} coins`)
	end
	if quest.xp > 0 then
		table.insert(parts, `{quest.xp} XP`)
	end
	for item, count in quest.items or {} do
		table.insert(parts, if count > 1 then `{count} {Items[item].name}` else Items[item].name)
	end
	return table.concat(parts, ", ")
end

return Quest
