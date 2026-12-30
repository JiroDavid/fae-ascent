--!strict
-- what the named sets of the bosses (Data/Gear) do: whether one is in the game, the trophy's odds and roll, and what
-- a set weapon adds to a blow
local Features = require("../Features")
local Gear = require("../Data/Gear")
local Items = require("../Data/Items")
local Progression = require("./Progression")
local Relic = require("./Relic")

local Rules = {}

-- in this place: the switch is on and the set has its turn
function Rules.live(id: string?, on: boolean?): boolean
	local one = Gear.byId[id or ""]
	local switch = if on == nil then Features.NewMobs else on
	return one ~= nil and switch and one.live
end

-- the set of a weapon or a trophy
function Rules.of(item: string): Gear.Set?
	local row = Items[item]
	return row and Gear.byId[row.set or ""]
end

-- not to be seen or made here
function Rules.hidden(item: string, on: boolean?): boolean
	local row = Items[item]
	return row ~= nil and row.set ~= nil and not Rules.live(row.set, on)
end

function Rules.chance(misses: number): number
	if misses + 1 >= Gear.SURE then
		return 1
	end
	return math.min(1, Gear.CHANCE + Gear.STEP * math.max(0, misses - Gear.AFTER))
end

-- one defeat of the set's boss: does the trophy fall? The count of defeats without it is kept in the Tally
function Rules.roll(p: Progression.Profile, id: string, dice: () -> number): boolean
	local key = "trophy:" .. id
	local misses = p.book.misses[key] or 0
	if dice() < Rules.chance(misses) then
		p.book.misses[key] = nil
		return true
	end
	p.book.misses[key] = misses + 1
	return false
end

-- what the set of the weapon in hand adds to this blow
function Rules.blow(weapon: string, blow: Relic.Blow, on: boolean?): Relic.Effects
	local one = Rules.of(weapon)
	if not one or not Rules.live(one.id, on) then
		return {}
	end
	local effect = one.effect
	local hit = if effect.on == "third"
		then blow.count % 3 == 0
		elseif effect.on == "heavy" then blow.heavy
		elseif effect.on == "ender" then blow.ender
		else blow.unhurt
	return if hit then { [effect.trait] = effect.value } :: any else {}
end

return Rules
