--!strict
-- lab only, the "Fair fight" switch: the player an enemy is made for, put on a profile. The same numbers as
-- tools/boss_sim.luau (Sim.player), tests/fairfight.spec keeps the two together. No relics, no drink, no knots
local Items = require("../Data/Items")
local Skills = require("../Data/Skills")
local Balance = require("./Balance")
local Progression = require("./Progression")
local SkillTree = require("./SkillTree")
local Stats = require("./Stats")

local FairFight = {}

-- what somebody takes into a fight (tools/floor_sim, the average player). The boss simulator uses none
FairFight.SALVES = 2

export type Kept = {
	attributes: { [string]: number },
	armour: string,
	worn: string,
	boon: { id: string, left: number }?,
	falls: { [string]: number }?,
	food: { [string]: number },
}

function FairFight.knows(kind: string): boolean
	return Balance.TARGETS[kind] ~= nil
end

-- the best the shops and smiths have given somebody of a level
function FairFight.armour(level: number): string?
	return if level > 10
		then "celestial_coat"
		elseif level >= 8 then "astral_knight"
		elseif level >= 5 then "shadow_rogue"
		elseif level >= 3 then "street_wanderer"
		else nil
end

function FairFight.attack(kind: string): number
	local goal = Balance.TARGETS[kind]
	return Stats.ATTACK[goal.tier] + goal.upgrade * Stats.PER_UPGRADE
end

local function isFood(id: string): boolean
	local item = Items[id]
	return item ~= nil and item.kind == "food"
end

-- what apply overwrites and the lab cannot make again
function FairFight.keep(p: Progression.Profile): Kept
	local food = {}
	for id, count in p.inventory do
		if isFood(id) then
			food[id] = count
		end
	end
	return {
		attributes = table.clone(p.attributes),
		armour = p.armour,
		worn = p.book.worn,
		boon = p.boon,
		falls = p.quests.falls,
		food = food,
	}
end

function FairFight.restore(p: Progression.Profile, kept: Kept)
	p.attributes = table.clone(kept.attributes)
	p.armour, p.book.worn, p.boon, p.quests.falls = kept.armour, kept.worn, kept.boon, kept.falls
	p.inventory.mint_salve = nil
	for id, count in kept.food do
		p.inventory[id] = count
	end
end

function FairFight.apply(p: Progression.Profile, kind: string)
	local goal = Balance.TARGETS[kind]
	local level = goal.level
	p.level, p.xp = level, 0
	-- a third of the points in each, as the simulators count them
	p.attributes = { strength = (level - 1) / 3, vitality = (level - 1) // 3, spirit = (level - 1) // 3 }
	local armour = FairFight.armour(level)
	p.armour = armour or ""
	if armour then
		p.inventory[armour] = math.max(p.inventory[armour] or 0, 1)
	end
	p.book.worn, p.boon, p.quests.falls = "", nil, nil
	for id in table.clone(p.inventory) do
		if isFood(id) then
			p.inventory[id] = nil
		end
	end
	p.inventory.mint_salve = FairFight.SALVES
	-- every attack stays, nothing learned that only adds numbers
	local unlocked = SkillTree.new(p.race).unlocked
	for id, skill in Skills do
		if skill.race == p.race and skill.moveId then
			unlocked[id] = true
		end
	end
	p.skills.unlocked = unlocked
end

return FairFight
