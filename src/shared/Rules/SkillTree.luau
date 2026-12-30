--!strict
local Moves = require("../Data/Moves")
local Races = require("../Data/Races")
local Ranks = require("../Data/Ranks")
local Skills = require("../Data/Skills")

export type Slot = "Q" | "E" | "R" | "C" | "X"
export type State = {
	unlocked: { [string]: boolean },
	equipped: { [string]: string },
	-- how far the race has risen, a key of Ranks
	rank: number,
	-- earned towards the next rank by landing skills, defeating enemies and finishing quests
	rankXp: number,
	-- enemies defeated as this race, by their key in Mobs
	felled: { [string]: number },
}

local ORDER = { "Q", "E", "R", "C" }
-- the ultimate of a race has a key of its own and nothing else may sit on it
local ULTIMATE = "X"
local SLOTS: { [string]: boolean } = { Q = true, E = true, R = true, C = true, X = true }
local LEVELS_PER_POINT, EARLY = 2, 10

local skillOfMove: { [string]: string } = {}
for id, skill in Skills do
	if skill.moveId then
		skillOfMove[skill.moveId] = id
	end
end

local SkillTree = {}
SkillTree.ULTIMATE = ULTIMATE

function SkillTree.isUltimate(id: string): boolean
	local skill = Skills[id]
	local move = skill and skill.moveId and Moves[skill.moveId]
	return move ~= nil and move.ultimate == true
end

-- the keys an attack may sit on
function SkillTree.fits(slot: string, id: string): boolean
	return SLOTS[slot] == true and (slot == ULTIMATE) == SkillTree.isUltimate(id)
end

-- moves an ultimate saved on a normal key before it had its own onto that key
function SkillTree.tidy(state: State)
	for slot, id in state.equipped do
		if not SkillTree.fits(slot, id) then
			state.equipped[slot] = nil
		end
	end
	for id in state.unlocked do
		if SkillTree.isUltimate(id) and not state.equipped[ULTIMATE] then
			state.equipped[ULTIMATE] = id
		end
	end
end

-- a fresh tree holding only what the race starts with
function SkillTree.new(race: string): State
	local unlocked = {}
	for id, skill in Skills do
		if skill.race == race and skill.cost == 0 then
			unlocked[id] = true
		end
	end
	return { unlocked = unlocked, equipped = {}, rank = 1, rankXp = 0, felled = {} }
end

function SkillTree.pointsEarned(level: number): number
	-- slow while one learns to play, then fast enough that the last level pays for the whole tree
	return math.floor(math.min(level, EARLY) / LEVELS_PER_POINT) + math.floor(math.max(level - EARLY, 0) * 7 / 5)
end

function SkillTree.pointsSpent(state: State): number
	local spent = 0
	for id in state.unlocked do
		local skill = Skills[id]
		if skill then
			spent += skill.cost
		end
	end
	return spent
end

function SkillTree.pointsLeft(state: State, level: number): number
	return SkillTree.pointsEarned(level) - SkillTree.pointsSpent(state)
end

-- what the race passive gives does not count, you did not learn it
function SkillTree.learned(state: State): number
	local count = 0
	for id in state.unlocked do
		local skill = Skills[id]
		if skill and skill.cost > 0 then
			count += 1
		end
	end
	return count
end

function SkillTree.title(race: string, rank: number): string
	local row, step = Races[race], Ranks[rank]
	return if row and step then `{row.name} {step.name}` else ""
end

function SkillTree.canRankUp(state: State, race: string): (boolean, string?)
	local goal = Ranks[state.rank + 1]
	if not Races[race] then
		return false, "no race"
	elseif not goal then
		return false, "highest rank"
	elseif state.rankXp < goal.xp then
		return false, "too little rank xp"
	elseif SkillTree.learned(state) < (goal.skills or 0) then
		return false, "too few skills"
	elseif goal.trial and (state.felled[goal.trial.mob] or 0) < goal.trial.count then
		return false, "trial not done"
	end
	return true
end

function SkillTree.fell(state: State, mob: string)
	state.felled[mob] = (state.felled[mob] or 0) + 1
end

-- from Rules/Rank, Rules/Reward and quests; it stops at the next rank until somebody rises
function SkillTree.addRankXp(state: State, amount: number)
	local goal = Ranks[state.rank + 1]
	if goal and amount > 0 then
		state.rankXp = math.min(goal.xp, state.rankXp + math.floor(amount))
	end
end

function SkillTree.rankUp(state: State, race: string): (boolean, string?)
	local ok, problem = SkillTree.canRankUp(state, race)
	if ok then
		state.rank += 1
		state.rankXp = 0
	end
	return ok, problem
end

function SkillTree.canUnlock(state: State, race: string, level: number, id: string): (boolean, string?)
	local skill = Skills[id]
	if not skill then
		return false, "unknown skill"
	end
	if skill.race ~= race then
		return false, "wrong race"
	end
	if state.unlocked[id] then
		return false, "already unlocked"
	end
	if state.rank < skill.rank then
		return false, "rank too low"
	end
	for _, needed in skill.requires do
		if not state.unlocked[needed] then
			return false, "locked"
		end
	end
	if SkillTree.pointsLeft(state, level) < skill.cost then
		return false, "not enough points"
	end
	return true
end

function SkillTree.unlock(state: State, race: string, level: number, id: string): (boolean, string?)
	local ok, problem = SkillTree.canUnlock(state, race, level, id)
	if ok then
		state.unlocked[id] = true
		-- a new attack goes straight onto the first free key
		if SkillTree.isUltimate(id) then
			state.equipped[ULTIMATE] = id
		elseif Skills[id].moveId then
			for _, slot in ORDER do
				if not state.equipped[slot] then
					state.equipped[slot] = id
					break
				end
			end
		end
	end
	return ok, problem
end

-- everything learned and the highest rank, only for testing in Studio
function SkillTree.max(state: State, race: string)
	SkillTree.tidy(state)
	local attacks = {}
	for id, skill in Skills do
		if skill.race == race then
			state.unlocked[id] = true
			if skill.moveId and not SkillTree.isUltimate(id) then
				table.insert(attacks, id)
			end
		end
	end
	state.rank, state.rankXp = #Ranks, 0
	table.sort(attacks, function(a, b)
		return Skills[a].rank > Skills[b].rank
	end)
	for i, slot in ORDER do
		state.equipped[slot] = state.equipped[slot] or attacks[i]
	end
	-- the same attack must not sit on two keys
	local seen: { [string]: boolean } = {}
	for _, slot in ORDER do
		local id = state.equipped[slot]
		if id and seen[id] then
			state.equipped[slot] = nil
			for _, other in attacks do
				if not seen[other] then
					state.equipped[slot] = other
					id = other
					break
				end
			end
		end
		if id then
			seen[id] = true
		end
	end
	SkillTree.tidy(state)
end

-- a rank is earned for good, only the points come back
function SkillTree.respec(state: State, race: string)
	local fresh = SkillTree.new(race)
	state.unlocked, state.equipped = fresh.unlocked, fresh.equipped
end

function SkillTree.equip(state: State, slot: string, id: string): (boolean, string?)
	local skill = Skills[id]
	if not SLOTS[slot] then
		return false, "unknown slot"
	end
	if not skill or not skill.moveId then
		return false, "not an active skill"
	end
	if not state.unlocked[id] then
		return false, "locked"
	end
	if not SkillTree.fits(slot, id) then
		return false, if slot == ULTIMATE then "only an ultimate" else "ultimate has its own key"
	end
	for other, equipped in state.equipped do
		if equipped == id then
			state.equipped[other] = nil
		end
	end
	state.equipped[slot] = id
	return true
end

function SkillTree.clearSlot(state: State, slot: string): (boolean, string?)
	if not SLOTS[slot] then
		return false, "unknown slot"
	end
	state.equipped[slot] = nil
	return true
end

-- the plain weapon combo is open to everyone, every other move has to come from a tree
function SkillTree.canUseMove(state: State, moveId: string, weaponType: string?): boolean
	local id = skillOfMove[moveId]
	if not id then
		local move = Moves[moveId]
		return move ~= nil and move.mana == nil
	end
	local weapon = Skills[id].weapon
	if not state.unlocked[id] or (weapon and weapon ~= weaponType) then
		return false
	end
	for slot, equipped in state.equipped do
		if equipped == id then
			return SkillTree.fits(slot, id)
		end
	end
	return false
end

-- the move on a key, if any
function SkillTree.moveOn(state: State, slot: string): string?
	local id = state.equipped[slot] or ""
	local skill = Skills[id]
	return if skill and SkillTree.fits(slot, id) then skill.moveId else nil
end

-- name a move to also count the skills that improve only that move
function SkillTree.bonus(state: State, stat: Skills.Stat, moveId: string?): number
	local total = 0
	for id in state.unlocked do
		local skill = Skills[id]
		if not skill then
			continue
		end
		local improves, kit = skill.improves, skill.kit
		local onKit = kit ~= nil and moveId ~= nil and table.find(kit, moveId) ~= nil
		if skill.bonuses and (not improves or onKit or (moveId ~= nil and table.find(improves, moveId) ~= nil)) then
			total += skill.bonuses[stat] or 0
		elseif skill.trains and onKit and stat == "skillDamage" then
			total += skill.trains
		end
	end
	return total
end

return SkillTree
