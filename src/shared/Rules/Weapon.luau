--!strict
local Items = require("../Data/Items")
local ComboTimings = require("../Data/ComboTimings")
local KitTimings = require("../Data/KitTimings")
local Moves = require("../Data/Moves")
local WeaponTypes = require("../Data/WeaponTypes")
local Combat = require("./Combat")
local Progression = require("./Progression")

-- another race's signature weapon hits 25% softer
local BORROWED = 0.75

local groupOf: { [string]: string } = {}
for _, kind in WeaponTypes do
	if kind.race then
		groupOf[kind.race] = kind.group
	end
end

local Weapon = {}

function Weapon.typeOf(id: string): WeaponTypes.WeaponType?
	local item = Items[id]
	return item and WeaponTypes[item.weaponType or ""]
end

function Weapon.combo(id: string): { string }
	local item = Items[id]
	local name = item and item.weaponType or "blade"
	local out = {}
	for _, i in ComboTimings.ORDER[name] or ComboTimings.ORDER.blade do
		table.insert(out, name .. i)
	end
	return out
end

-- the two attacks of a jump: a cut that hangs in the air and the fall after it
function Weapon.air(id: string): { string }
	local item = Items[id]
	local name = item and item.weaponType or "blade"
	return { name .. "_air1", name .. "_air2" }
end

-- what comes out after holding the button
function Weapon.charge(id: string): string
	local item = Items[id]
	return (item and item.weaponType or "blade") .. "_charge"
end

-- a long combo is two strings, the swing that closes one counts as a finisher
function Weapon.finishes(id: string, moveId: string): boolean
	local combo = Weapon.combo(id)
	local middle = string.gsub(combo[1], "%d$", tostring(math.ceil(#combo / 2)))
	return moveId == combo[#combo] or moveId == middle or moveId == Weapon.air(id)[2] or moveId == Weapon.charge(id)
end

function Weapon.reach(id: string): number
	local kind = Weapon.typeOf(id)
	return if kind then kind.reach else 0
end

-- races stay inside their own group, physical or magic, and some weapons belong to one race alone
function Weapon.canUse(race: string, id: string): boolean
	local kind = Weapon.typeOf(id)
	if kind and kind.only and groupOf[race] and race ~= kind.race then
		return false
	end
	return not kind or kind.group == "any" or groupOf[race] == nil or groupOf[race] == kind.group
end

function Weapon.mastery(race: string, id: string): number
	local kind = Weapon.typeOf(id)
	return if kind and kind.race and race ~= "" and kind.race ~= race then BORROWED else 1
end

function Weapon.owns(p: Progression.Profile, id: string): boolean
	return p.weapon.id == id or p.weapons[id] ~= nil
end

-- goes in the bag, one of each
function Weapon.give(p: Progression.Profile, id: string): boolean
	local item = Items[id]
	if not item or item.kind ~= "weapon" or Weapon.owns(p, id) then
		return false
	end
	p.weapons[id] = 0
	return true
end

-- iron and fae want some experience first
function Weapon.levelOf(id: string): number
	local item = Items[id]
	return item and item.level or 1
end

-- the old weapon goes back in the bag with its upgrades
function Weapon.equip(p: Progression.Profile, id: string): (boolean, string?)
	local upgrade = p.weapons[id]
	if not upgrade then
		return false, "not owned"
	end
	if not Weapon.canUse(p.race, id) then
		return false, "wrong group"
	end
	if p.level < Weapon.levelOf(id) then
		return false, "level too low"
	end
	p.weapons[id] = nil
	if p.weapon.id ~= "" then
		p.weapons[p.weapon.id] = p.weapon.upgrade
	end
	p.weapon = { id = id, upgrade = upgrade }
	return true
end

-- what the bag screen shows: average damage multiplier of a swing, swings a second and how far it reaches
function Weapon.feel(id: string): { hit: number, pace: number, range: number }
	local total, time, range = 0, 0, 0
	local item = Items[id]
	local steps = KitTimings.combos[item and item.weaponType or ""]
	local combo = Weapon.combo(id)
	if steps then
		combo = {}
		for _, step in steps do
			table.insert(combo, step.id)
		end
	end
	for _, moveId in combo do
		local move = Moves[moveId]
		total += move.multiplier
		time += Combat.open(moveId) / Combat.pace(moveId)
		range = math.max(range, (if move.bolt then move.bolt.reach else move.range) * (1 + Weapon.reach(id)))
	end
	return { hit = total / #combo, pace = #combo / time, range = range }
end

return Weapon
