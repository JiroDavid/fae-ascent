--!strict
local Attacks = require("../Data/Attacks")
local Moves = require("../Data/Moves")

local Combat = {}

function Combat.move(moveId: string): Moves.Move?
	return Moves[moveId]
end

-- seconds into a move when the next one may start
function Combat.open(moveId: string): number
	local move = Moves[moveId]
	return move.open or move.duration * 0.6
end

-- seconds into a move when a skill may cut it short, the same moment for a move that does not say
function Combat.cancel(moveId: string): number
	return Moves[moveId].cancel or Combat.open(moveId)
end

-- when the weapon itself lands, most moves do it once
function Combat.strikes(moveId: string): { number }
	local move = Moves[moveId]
	return { move.hit, table.unpack(move.again or {}) }
end

-- how many times a field or the summons of a move tick after the swing
function Combat.lingerTicks(moveId: string): number
	local linger = Moves[moveId] and Moves[moveId].linger
	return if linger then math.floor(linger.time / linger.every + 1e-6) else 0
end

-- hits before the lingering part starts: the swings and the waves that follow them
function Combat.directHits(moveId: string): number
	return #Combat.strikes(moveId) + (Moves[moveId].waves or 0)
end

-- every hit of a move, the waves that follow on their own and the ticks of what lingers included
function Combat.hitTimes(moveId: string): { number }
	local move = Moves[moveId]
	local out = Combat.strikes(moveId)
	local last = out[#out]
	for i = 1, move.waves or 0 do
		table.insert(out, last + i * Attacks.WAVE_GAP)
	end
	local linger = move.linger
	if linger then
		local from = out[#out]
		for i = 1, Combat.lingerTicks(moveId) do
			table.insert(out, from + i * linger.every)
		end
	end
	return out
end

-- true for a hit that belongs to the field or the summons instead of the swing
function Combat.isLinger(moveId: string, index: number): boolean
	return Moves[moveId].linger ~= nil and index > Combat.directHits(moveId)
end

-- a roll or a finisher cuts into a swing that began t seconds ago. struck: the blows that have landed. Answers whether the
-- rest of it is dropped, and which blows were due so soon that they land at once: with an uneven connection the roll
-- comes closer behind the swing than it was pressed. Waves and what lingers have left the hand with the last blow
function Combat.interrupt(
	moveId: string,
	t: number,
	struck: { [number]: boolean },
	grace: number
): (boolean, { number })
	local drop, now = false, {}
	for i, at in Combat.strikes(moveId) do
		if struck[i] then
			continue
		elseif at <= t + grace then
			table.insert(now, i)
		else
			drop = true
		end
	end
	return drop, now
end

-- 0 is let go too early, 1 is charged, 2 is fully charged
function Combat.chargeStage(moveId: string, held: number): number
	local move = Moves[moveId]
	local stages = move and move.charge
	if not stages then
		return 0
	end
	return if held >= stages[2] then 2 elseif held >= stages[1] then 1 else 0
end

-- what a stage adds: times the damage, and a fraction of extra reach
-- waiting for the second stage pays a little more than the time it takes
function Combat.chargeGain(moveId: string, stage: number): (number, number)
	local move = Moves[moveId]
	local stages = move and move.charge
	if not stages or stage < 2 then
		return 1, 0
	end
	local open = Combat.open(moveId)
	return 1.2 * (stages[2] + open) / (stages[1] + open), 0.25
end

-- damage of one hit
-- bonus is a fraction, 0.05 is 5% more; scale is the weapon's own multiplier
-- index is which hit of the move it is: a field or summons split their share between their ticks and summons
function Combat.damage(
	moveId: string,
	power: number,
	weaponAttack: number,
	bonus: number?,
	scale: number?,
	index: number?
): number
	local move = Moves[moveId]
	if not move then
		return 0
	end
	local share = move.multiplier / #Combat.hitTimes(moveId)
	local linger = move.linger
	if linger then
		local part = linger.share or 0.5
		share = if index and Combat.isLinger(moveId, index)
			then move.multiplier * part / Combat.lingerTicks(moveId) / (linger.summons or 1)
			else move.multiplier * (1 - part) / Combat.directHits(moveId)
	end
	return math.floor(share * (power + weaponAttack) * (1 + (bonus or 0)) * (scale or 1))
end

-- what a hit gains from the tree: last is the final swing of the combo, health is how much of it the target has left
export type Bonuses = { [string]: number }
function Combat.hitBonus(has: Bonuses, isSkill: boolean, last: boolean, health: number): number
	local bonus = has.damage or 0
	if isSkill then
		bonus += has.skillDamage or 0
	else
		bonus += (has.comboDamage or 0) + (if last then has.finisher or 0 else 0)
	end
	return bonus + (if health < 0.3 then has.execute or 0 else 0)
end

-- roll is 0 to 1; a critical hit deals half as much again before bonuses
function Combat.critical(chance: number, damage: number, roll: number): number
	return if roll < chance then 1.5 + damage else 1
end

-- what a target does after a hit: how far it slides along the line to the attacker, less than zero is away
function Combat.slide(pull: number, distance: number): number
	-- nobody is pulled through the attacker
	return if pull > 0 then math.min(pull, math.max(0, distance - 4)) else pull
end

-- damage of each one second burn tick, empty when the move does not burn
function Combat.burn(
	moveId: string,
	power: number,
	weaponAttack: number,
	damageBonus: number,
	durationBonus: number
): { number }
	local move = Moves[moveId]
	local burn = move and move.burn
	if not burn then
		return {}
	end
	local tick = burn.multiplier * (power + weaponAttack) * (1 + damageBonus) / burn.duration
	return table.create(math.floor(burn.duration * (1 + durationBonus)), math.max(1, math.round(tick)))
end

-- skills cost mana, the basic combo does not
function Combat.isSkill(moveId: string): boolean
	local move = Moves[moveId]
	return move ~= nil and move.mana ~= nil
end

function Combat.canUse(lastUsed: { [string]: number }, moveId: string, now: number, cooldownBonus: number?): boolean
	local move = Moves[moveId]
	if not move then
		return false
	end
	local last = lastUsed[moveId]
	return last == nil or now - last >= move.cooldown * (1 + (cooldownBonus or 0))
end

-- haste makes the plain combo swing faster, 0.25 is a quarter faster; skills keep their own pace
-- speed is the slow motion of the lab, for everything alike
-- a heavy weapon swings slower, by the race it belongs to
local WEIGHT: { [string]: number } = { forgekin = 0.88 }
function Combat.pace(moveId: string, haste: number?, speed: number?): number
	local move = Moves[moveId]
	local own = if move and move.mana == nil then (1 + math.max(0, haste or 0)) * (if move.drawn then 1 else WEIGHT[move.kit or ""] or 1) else 1
	return own * (speed or 1)
end

-- the longest it takes from the blow of one swing of a combo to the blow of the next, pressed as soon as it may be.
-- Read from the moves as they are now
function Combat.rhythm(combo: { string }, haste: number?): number
	local most = 0
	for i, id in combo do
		local after = combo[i % #combo + 1]
		local apart = (Combat.open(id) - Moves[id].hit) / Combat.pace(id, haste)
		most = math.max(most, apart + Moves[after].hit / Combat.pace(after, haste))
	end
	return most
end

-- starts a move unless it is cooling down or another one is still swinging
-- grace forgives a request that arrives early, but the next one counts from when this was due, so it never adds up
-- a skill may start from the cancel point of the move before it, a swing of the combo waits until it opens

function Combat.begin(
	used: { [string]: number },
	moveId: string,
	now: number,
	cooldownBonus: number?,
	grace: number?,
	haste: number?,
	speed: number?,
	key: string?
): boolean
	local move = Moves[moveId]
	if not move then
		return false
	end
	local pace = Combat.pace(moveId, haste, speed)
	local busy = used.busyUntil or 0
	if Combat.isSkill(moveId) then
		busy = math.min(busy, used.skillFrom or busy)
	end
	local start = math.max(now, busy)
	if used[moveId] then
		start = math.max(start, used[moveId] + move.cooldown * (1 + (cooldownBonus or 0)) / pace)
	end
	-- the key it sits on cools down as well, whatever weapon puts a skill there next
	local shared = key and "key " .. key
	if shared and used[shared] then
		start = math.max(start, used[shared])
	end
	if start - now > (grace or 0) then
		return false
	end
	used[moveId] = start
	if shared then
		used[shared] = start + move.cooldown * (1 + (cooldownBonus or 0)) / pace
	end
	used.busyUntil = start + Combat.open(moveId) / pace
	used.skillFrom = start + Combat.cancel(moveId) / pace
	return true
end

-- target offset in the attacker's space, where -z is forward; reach is a fraction, 0.2 is 20% bigger
function Combat.hits(moveId: string, dx: number, dy: number, dz: number, reach: number?): boolean
	local move = Moves[moveId]
	if not move then
		return false
	end
	local scale = 1 + (reach or 0)
	local range, shape = move.range * scale, move.shape
	local flat = dx * dx + dz * dz
	if shape.kind == "sphere" then
		local z = dz + (shape.ahead or 0)
		return dx * dx + z * z + dy * dy <= range * range
	elseif math.abs(dy) > 10 then
		return false
	elseif shape.kind == "line" then
		return flat <= range * range
			and math.abs(dx) < shape.halfWidth
			and dz < shape.back
			and dz > -shape.front * scale
	end
	return Combat.inReach(dx, dz, 0, -1, range)
end

-- which of these offsets a bolt flies to: the nearest one ahead, in a lane that widens a little with distance
function Combat.aim(bolt: Moves.Bolt, offsets: { Vector3 | any }, reach: number?): number?
	local best: number?, closest = nil, bolt.reach * (1 + (reach or 0))
	for i, at in offsets do
		local ahead = -at.Z
		if
			ahead > -1
			and ahead <= closest
			and math.abs(at.X) < 4 + ahead * 0.1
			and math.abs(at.Y) < 12 + ahead * 0.5
		then
			best, closest = i, ahead
		end
	end
	return best
end

-- 6 mana a second
function Combat.regen(mana: number, elapsed: number, max: number, bonus: number?): number
	return math.min(max, mana + elapsed * 6 * (1 + (bonus or 0)))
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
