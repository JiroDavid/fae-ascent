--!strict
local Features = require("../Features")
local Bounties = require("../Data/Bounties")
local Items = require("../Data/Items")
local Map = require("../Data/MapLayout")
local Mobs = require("../Data/Mobs")
local NewMobs = require("../Data/NewMobs")
local Quests = require("../Data/Quests")
local Recipes = require("../Data/Recipes")
local Shops = require("../Data/Shops")
local Inventory = require("./Inventory")
local Progression = require("./Progression")
local Shop = require("./Shop")
local SkillTree = require("./SkillTree")
local Weapon = require("./Weapon")

local Quest = {}

-- field: the area of MapLayout it happened in, where that matters
export type Event = { kind: string, target: string, field: string? }

function Quest.requires(quest: Quests.Quest, opening: boolean): string?
	return if opening then quest.openingRequires or quest.requires else quest.requires
end

-- the story from first to last, every quest after the one it requires. opening: the order of Features.OpeningMode, with
-- the jobs beside the line at the end, so that the arrow never prefers one of them
function Quest.chain(opening: boolean): { string }
	local out: { string } = {}
	local aside: { string } = {}
	local last: string? = nil
	repeat
		local found: string? = nil
		for id, quest in Quests do
			local skipped = quest.line ~= nil or (if opening then quest.openingSide else quest.opening)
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
Quest.STORY = Quest.chain(Features.OpeningMode)

-- the first part of the story, up to the seal that makes a climber, and the small jobs that belong to it
Quest.FIRST = {} :: { string }
do
	local sealed = false
	for _, id in Quest.STORY do
		if not sealed or Quests[id].openingSide then
			table.insert(Quest.FIRST, id)
		end
		sealed = sealed or id == "the_thorn_golem"
	end
end

-- every quest: the story, then the lines of the races, then the jobs of the islands, each from the lowest level up
local function order(): { string }
	local out: { string } = {}
	for id, quest in Quests do
		if quest.line then
			table.insert(out, id)
		end
	end
	table.sort(out, function(a, b)
		local one, other = Quests[a], Quests[b]
		if one.line ~= other.line then
			return one.line == "race"
		end
		local first, second = one.level or 1, other.level or 1
		return if first == second then a < b else first < second
	end)
	return table.move(out, 1, #out, #Quest.STORY + 1, table.clone(Quest.STORY))
end
Quest.ORDER = order()

-- the same list for one player: what he chose to follow comes first
function Quest.order(p: Progression.Profile): { string }
	local follow = p.quests.follow
	if not follow or not p.quests.active[follow] then
		return Quest.ORDER
	end
	local out = { follow }
	for _, id in Quest.ORDER do
		if id ~= follow then
			table.insert(out, id)
		end
	end
	return out
end

-- an empty id lets go of it. True when something has changed
function Quest.follow(p: Progression.Profile, id: unknown): boolean
	if type(id) ~= "string" or (id ~= "" and not (Quests[id] and p.quests.active[id])) then
		return false
	end
	local new = if id == "" or id == p.quests.follow then nil else id
	local changed = new ~= p.quests.follow
	p.quests.follow = new
	return changed
end

-- a hunt for something that is not in the world yet is not offered, so nobody gets stuck on it
function Quest.possible(quest: Quests.Quest): boolean
	if (quest.within or quest.kind == "parry") and not Map.areas[quest.within or quest.hunt or ""] then
		return false
	elseif quest.kind ~= "kill" then
		return true
	end
	for target in quest.targets do
		if Mobs[target] and (Map.hunts[target] or Map.areas[quest.hunt or ""]) then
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
	if (quest.race and quest.race ~= p.race) or p.level < (quest.level or 1) then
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

-- does somebody have more than small talk for him: a job, a counter or a workbench
function Quest.business(p: Progression.Profile, npc: string): boolean
	for id, shop in Shops do
		if shop.npc == npc and not Shop.closed(p, id) then
			return true
		end
	end
	for id in p.bounties.active do
		if Bounties[id] and Bounties[id].npc == npc then
			return true
		end
	end
	for _, recipe in Recipes do
		if recipe.npc == npc then
			return true
		end
	end
	for _, id in Quest.ORDER do
		local quest, progress = Quests[id], p.quests.active[id]
		if progress then
			if quest.npc == npc or Quest.receiver(quest) == npc or (quest.kind == "talk" and quest.targets[npc]) then
				return true
			end
		elseif quest.npc == npc and Quest.available(p, id) then
			return true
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
	-- whoever takes a job beside the story wants to do it now
	if quest.line then
		p.quests.follow = id
	end
	-- the race weapon is already in hand by now, so this only arms somebody without one
	if quest.gives and p.weapon.id == "" then
		p.weapon.id = quest.gives
	end
	return true
end

function Quest.counts(quest: Quests.Quest, event: Event): boolean
	local also = if event.kind == "kill" then NewMobs.counts[event.target] else nil
	return quest.kind == event.kind
		and (quest.within == nil or quest.within == event.field)
		and (
			quest.targets.any == true
			or quest.targets[event.target] == true
			or (also ~= nil and quest.targets[also] == true)
		)
end

-- kinds of job whose targets are different places or people: each counts once
local ONCE = { visit = true, sail = true, talk = true }

-- is this target of a running job still to be done
function Quest.wants(p: Progression.Profile, id: string, target: string): boolean
	local seen = (p.quests.seen or {})[id]
	return Quests[id].targets[target] == true and not (seen and seen[target])
end

local function again(p: Progression.Profile, id: string, quest: Quests.Quest, target: string): boolean
	if quest.count == 1 or not ONCE[quest.kind] then
		return false
	end
	if not Quest.wants(p, id, target) then
		return true
	end
	local all = p.quests.seen or {}
	p.quests.seen = all
	all[id] = all[id] or {}
	all[id][target] = true
	return false
end

function Quest.record(p: Progression.Profile, event: Event): { string }
	local changed = {}
	for id, progress in p.quests.active do
		local quest = Quests[id]
		-- a step that Nimwe put on the blade finishes Dunmar's lesson, he could not do it a second time
		local other = quest and quest.kind == "craft" and event.kind == "craft" and made(p, quest)
		if
			quest
			and progress < quest.count
			and (other or Quest.counts(quest, event))
			and not again(p, id, quest, event.target)
		then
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
	if p.quests.follow == id then
		p.quests.follow = nil
	end
	if p.quests.falls then
		p.quests.falls[id] = nil
	end
	if p.quests.seen then
		p.quests.seen[id] = nil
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
