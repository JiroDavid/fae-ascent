--!strict
local Mobs = require("../Data/Mobs")

export type Drop = { health: number, mana: number, expires: number }

local LIFETIME = 20
-- far enough for orbs that are still chasing a running player
local REACH = 90

local Orbs = {
	-- share of the player's maximum that one orb gives back
	health = 0.04,
	mana = 0.05,
}

function Orbs.new(mobId: string, now: number): Drop?
	local mob = Mobs[mobId]
	return mob and { health = mob.orbs.health, mana = mob.orbs.mana, expires = now + LIFETIME }
end

-- takes one orb out of a drop, false when there is none left to take
function Orbs.take(drop: Drop, kind: string, now: number, distance: number): boolean
	if now > drop.expires or not (distance <= REACH) then
		return false
	end
	if kind == "health" and drop.health > 0 then
		drop.health -= 1
		return true
	elseif kind == "mana" and drop.mana > 0 then
		drop.mana -= 1
		return true
	end
	return false
end

return Orbs
