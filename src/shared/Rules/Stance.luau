--!strict
-- how somebody stands with a weapon: the ready stance clips start and end in, and the calm idle after a fight.
-- Both come from the weapon, whoever holds it: the stance of the kit it belongs to, else Data/Swings and Data/Gaits.
local Gaits = require("../Data/Gaits")
local KitIndex = require("../Data/KitIndex")
local Swings = require("../Data/Swings")

local Stance = {}

type Own = { guard: any, style: Gaits.Style }
local made: { [string]: Own } = {}

local function own(weapon: string?): Own?
	local kit = KitIndex.holder(weapon)
	if not kit or not kit.stance then
		return nil
	end
	local name = weapon :: string
	if not made[name] then
		local guard = table.clone(Swings.guards[kit.weapon])
		for key, value in kit.stance.ready or {} do
			guard[key] = value
		end
		made[name] = { guard = guard, style = Gaits.variant(Gaits.of(weapon), guard, kit.stance) }
	end
	return made[name]
end

function Stance.guard(weapon: string?): any
	local mine = own(weapon)
	return if mine then mine.guard else Swings.guards[weapon or "blade"] or Swings.guards.blade
end

function Stance.style(weapon: string?): Gaits.Style
	local mine = own(weapon)
	return if mine then mine.style else Gaits.of(weapon)
end

return Stance
