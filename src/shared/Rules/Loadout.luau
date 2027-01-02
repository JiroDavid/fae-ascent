--!strict
-- which move sits on which key. The weapon decides the combo and the air attacks, the same for every race that holds it.
-- The race decides the four skills and the ultimate (src/shared/Data/Kits). Dual blades, spear and light
-- greatsword have skills of their own in Data/Kits, but nobody gets them (owner, 2027-01-02).
-- Only a weapon without a kit, the plain blade, has the old combo and the skill tree.
local Items = require("../Data/Items")
local KitIndex = require("../Data/KitIndex")
local Combat = require("./Combat")
local SkillTree = require("./SkillTree")
local Weapon = require("./Weapon")

local Loadout = {}

Loadout.SLOTS = { "Q", "E", "R", "C", "X" }
-- the level that puts each skill of a kit on its key: E comes with the third slime, the ultimate is there for the Golem
Loadout.UNLOCK = { Q = 1, E = 2, R = 4, C = 7, X = 10 } :: { [string]: number }

function Loadout.kit(race: string?, weaponId: string): KitIndex.Kit?
	local item = Items[weaponId]
	if not item then
		return nil
	end
	local own = KitIndex.kits[race or ""]
	return if own and own.weapon == item.weaponType then own else KitIndex.mixed(race, item.weaponType)
end

-- the lab turns this on: every key works whatever the level
Loadout.everything = false

-- without a level everything is open
function Loadout.open(slot: string, level: number?): boolean
	return Loadout.everything or level == nil or level >= (Loadout.UNLOCK[slot] or math.huge)
end

-- the keys of a kit that opened on the way from one level to another
function Loadout.opened(from: number, to: number): { string }
	local out = {}
	for _, slot in Loadout.SLOTS do
		local at = Loadout.UNLOCK[slot]
		if at > from and at <= to then
			table.insert(out, slot)
		end
	end
	return out
end

function Loadout.combo(race: string?, weaponId: string): { string }
	local kit = Loadout.kit(race, weaponId)
	return if kit then kit.combo else Weapon.combo(weaponId)
end

-- the two attacks of a jump
function Loadout.air(race: string?, weaponId: string): { string }
	local kit = Loadout.kit(race, weaponId)
	return if kit then kit.air else Weapon.air(weaponId)
end

function Loadout.moveOn(race: string?, weaponId: string, skills: SkillTree.State, slot: string, level: number?): string?
	local kit = Loadout.kit(race, weaponId)
	if kit then
		return if Loadout.open(slot, level) then kit.slots[slot] else nil
	end
	return SkillTree.moveOn(skills, slot)
end

-- the key a skill sits on, nil for a swing. Cooldowns are kept by it too (Rules/Combat.begin), or changing the weapon
-- would give a second set
function Loadout.key(race: string?, weaponId: string, skills: SkillTree.State, id: string): string?
	if not Combat.isSkill(id) then
		return nil
	end
	local kit = Loadout.kit(race, weaponId)
	for _, slot in Loadout.SLOTS do
		if (if kit then kit.slots[slot] else SkillTree.moveOn(skills, slot)) == id then
			return slot
		end
	end
	return nil
end

-- everything a request may ask for: the combo, the air attacks, the keys and (without a kit) the charged swing
function Loadout.canUse(race: string?, weaponId: string, skills: SkillTree.State, id: string, level: number?): boolean
	local kit = Loadout.kit(race, weaponId)
	if table.find(Loadout.air(race, weaponId), id) then
		return true
	end
	if kit then
		if table.find(kit.combo, id) then
			return true
		end
		for _, slot in Loadout.SLOTS do
			if kit.slots[slot] == id then
				return Loadout.open(slot, level)
			end
		end
		return false
	end
	local item = Items[weaponId]
	if not SkillTree.canUseMove(skills, id, item and item.weaponType) then
		return false
	end
	return Combat.isSkill(id) or id == Weapon.charge(weaponId) or table.find(Weapon.combo(weaponId), id) ~= nil
end

function Loadout.finishes(race: string?, weaponId: string, id: string): boolean
	local move = Combat.move(id)
	return (move ~= nil and move.finisher == true)
		or (not Loadout.kit(race, weaponId) and Weapon.finishes(weaponId, id))
end

-- whether a swing of the combo may follow the last one the server saw. The first may always start; one lost request
-- is forgiven, but nobody can send only finishers
function Loadout.follows(combo: { string }, last: number?, id: string): (boolean, number?)
	local i = table.find(combo, id)
	if not i then
		return true, nil
	end
	local before = last or 0
	return i == 1 or (i > before and i <= before + 2), i
end

return Loadout
