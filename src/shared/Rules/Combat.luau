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

-- starts a move unless it is cooling down or another one is still swinging
function Combat.begin(used: { [string]: number }, moveId: string, now: number): boolean
	if now < (used.busyUntil or 0) or not Combat.canUse(used, moveId, now) then
		return false
	end
	used[moveId] = now
	used.busyUntil = now + Moves[moveId].duration * 0.6
	return true
end

-- target offset in the attacker's space, where -z is forward
function Combat.hits(moveId: string, dx: number, dy: number, dz: number): boolean
	local move = Moves[moveId]
	if not move then
		return false
	end
	local range = move.range
	if moveId == "starfall" then
		return dx * dx + dy * dy + dz * dz <= range * range
	elseif math.abs(dy) > 10 then
		return false
	elseif moveId == "crescent" then
		return dx * dx + dz * dz <= range * range and dz < 0 and math.abs(dx) < 8
	elseif moveId == "voidStep" then
		return math.abs(dx) < 7 and dz < 4 and dz > -30
	end
	return Combat.inReach(dx, dz, 0, -1, range)
end

-- 6 mana a second
function Combat.regen(mana: number, elapsed: number, max: number): number
	return math.min(max, mana + elapsed * 6)
end

-- index of the closest {x, z} point
function Combat.nearest(x: number, z: number, points: { { number } }, within: number?): number?
	local best: number?, closest = nil, math.huge
	for i, point in points do
		local distance = (point[1] - x) ^ 2 + (point[2] - z) ^ 2
		if distance < closest and (within == nil or distance <= within * within) then
			best, closest = i, distance
		end
	end
	return best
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
