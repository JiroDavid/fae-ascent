--!strict
-- what a character is worth in a fight: level, the points put into attributes, and armour
-- CombatService, MobService and CharacterService all ask here, so a number is only ever changed in one place
local Items = require("../Data/Items")
local Recipes = require("../Data/Recipes")
local Boon = require("./Boon")
local Mercy = require("./Mercy")
local Progression = require("./Progression")

export type Attribute = "strength" | "vitality" | "spirit"

local Stats = {}

Stats.ATTRIBUTES = { "strength", "vitality", "spirit" } :: { Attribute }
Stats.NAMES = { strength = "Strength", vitality = "Vitality", spirit = "Spirit" } :: { [string]: string }
-- what one point adds: power, health and mana
Stats.PER_POINT = { strength = 1, vitality = 8, spirit = 5 } :: { [string]: number }
Stats.PER_UPGRADE = Recipes.sword_upgrade_1.attackPerUpgrade
Stats.ATTACK = {
	wood = Items.training_katana.attack :: number,
	iron = Items.iron_katana.attack :: number,
	fae = Items.fae_katana.attack :: number,
} :: { [string]: number }

function Stats.power(level: number, strength: number): number
	return Progression.stats(level).power + strength * Stats.PER_POINT.strength
end

-- one point for every level after the first
function Stats.pointsLeft(p: Progression.Profile): number
	local left = p.level - 1
	for _, name in Stats.ATTRIBUTES do
		left -= p.attributes[name] or 0
	end
	return left
end

function Stats.spend(p: Progression.Profile, name: string, count: number): (boolean, string?)
	if not Stats.PER_POINT[name] then
		return false, "unknown attribute"
	end
	-- written so that NaN fails it too
	if not (count >= 1 and count % 1 == 0 and count <= Stats.pointsLeft(p)) then
		return false, "not enough points"
	end
	p.attributes[name] = (p.attributes[name] or 0) + count
	return true
end

-- free, like the skill tree
function Stats.reset(p: Progression.Profile)
	for _, name in Stats.ATTRIBUTES do
		p.attributes[name] = 0
	end
end

local function worn(p: Progression.Profile): Items.Item?
	local item = Items[p.armour]
	return if item and item.kind == "armour" then item else nil
end

-- against: the kind of enemy it is about, for the knots of a hunt (Rules/Mercy). Without it they do not count
function Stats.of(
	p: Progression.Profile,
	against: string?
): { maxHealth: number, power: number, mana: number, guard: number }
	local item = worn(p)
	local a, knots, boon = p.attributes, if against then Mercy.knots(p, against) else 0, Boon.of(p)
	local health = Progression.stats(p.level).maxHealth + (a.vitality or 0) * Stats.PER_POINT.vitality
	return {
		maxHealth = math.round(health * (1 + (item and item.health or 0))),
		power = Stats.power(p.level, a.strength or 0) * (1 + knots * Mercy.POWER + (if boon then boon.power else 0)),
		-- on top of what the level gives
		mana = (a.spirit or 0) * Stats.PER_POINT.spirit,
		-- the share of a blow the armour takes, for Status.incoming as a number below zero
		guard = -(item and item.guard or 0) - knots * Mercy.GUARD - (if boon then boon.guard else 0),
	}
end

-- armour is worn out of the bag and never leaves it. An empty id takes it off
function Stats.wear(p: Progression.Profile, id: string): (boolean, string?)
	if id == "" then
		p.armour = ""
		return true
	end
	local item = Items[id]
	if not item or item.kind ~= "armour" then
		return false, "not armour"
	end
	if (p.inventory[id] or 0) < 1 then
		return false, "not owned"
	end
	if p.level < (item.level or 1) then
		return false, "level too low"
	end
	p.armour = id
	return true
end

return Stats
