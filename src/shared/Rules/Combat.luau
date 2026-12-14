--!strict
local Moves = require("../Data/Moves")

local Combat = {}

function Combat.damage(moveId: string, power: number, weaponAttack: number): number
	local move = Moves[moveId]
	return if move then math.floor(move.multiplier * (power + weaponAttack)) else 0
end

function Combat.canUse(lastUsed: { [string]: number }, moveId: string, now: number): boolean
	local move = Moves[moveId]
	if not move then
		return false
	end
	local last = lastUsed[moveId]
	return last == nil or now - last >= move.cooldown
end

-- flat offset to the target and the attacker's flat unit look vector
function Combat.inReach(dx: number, dz: number, fx: number, fz: number, range: number): boolean
	return dx * dx + dz * dz <= range * range and dx * fx + dz * fz >= 0
end

function Combat.credit(damageBy: { [number]: number }): { number }
	local credited = {}
	for userId, damage in damageBy do
		if damage > 0 then
			table.insert(credited, userId)
		end
	end
	return credited
end

return Combat
