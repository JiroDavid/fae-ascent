--!strict
-- how somebody stands with a weapon: the ready stance clips start and end in, and the calm idle after a fight.
-- Both come from the weapon (Data/Swings, Data/Gaits) unless the race's kit has a stance of its own for it.
local Gaits = require("../Data/Gaits")
local KitIndex = require("../Data/KitIndex")
local Swings = require("../Data/Swings")

local Stance = {}

type Own = { guard: any, style: Gaits.Style }
local made: { [string]: Own } = {}

local function own(weapon: string?, race: string?): Own?
	local kit = KitIndex.kits[race or ""]
	if not kit or not kit.stance or kit.weapon ~= weapon then
		return nil
	end
	local name = race :: string
	if not made[name] then
		local guard = table.clone(Swings.guards[kit.weapon])
		for key, value in kit.stance.ready or {} do
			guard[key] = value
		end
		made[name] = { guard = guard, style = Gaits.variant(Gaits.of(weapon, race), guard, kit.stance) }
	end
	return made[name]
end

function Stance.guard(weapon: string?, race: string?): any
	local mine = own(weapon, race)
	return if mine then mine.guard else Swings.guards[weapon or "blade"] or Swings.guards.blade
end

function Stance.style(weapon: string?, race: string?): Gaits.Style
	local mine = own(weapon, race)
	return if mine then mine.style else Gaits.of(weapon, race)
end

return Stance
