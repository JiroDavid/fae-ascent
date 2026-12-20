--!strict
-- a rough measure of how strong a race is alone: the damage of its best four keys and its ultimate, and how well it survives
-- it is a yardstick for keeping races level, not a simulation; one target, every cast as soon as it is ready
local Attacks = require("../Data/Attacks")
local Moves = require("../Data/Moves")
local Status = require("./Status")

local Balance = {}

-- damage of the plain combo each second, the same for every weapon by design
Balance.COMBO = 2.2
-- seconds an ultimate really takes to charge while fighting
Balance.ULT_SECONDS = Status.ULT_TIME * 0.7
-- a share of health enemies take from you each second in a fair fight, healing above that is wasted
local INCOMING = 0.06
-- what never getting hurt is worth next to damage each second
local SAFE = 3
-- a field that rolls away does not hit the whole time
local DRIFTING = 0.7
local SLOWED = 0.3

local function uptime(effect: Moves.Effect, cooldown: number): number
	return math.min(1, effect.time / cooldown) * effect.amount
end

export type Profile = {
	-- what the loadout adds every second, before the multipliers below
	hits: number,
	-- times all damage, from damage buffs and expose curses
	boost: number,
	-- extra combo speed
	haste: number,
	-- share of health kept every second
	life: number,
	-- share of enemy blows that does not land
	guard: number,
}

-- what one attack gives when it is used as often as it can be
function Balance.attack(moveId: string): Profile
	local move = Moves[moveId]
	local cooldown = if move.ultimate then Balance.ULT_SECONDS else move.cooldown
	local total = move.multiplier + (if move.burn then move.burn.multiplier else 0)
	if move.linger and move.linger.drift then
		total *= DRIFTING
	end
	local p: Profile = { hits = total / cooldown, boost = 0, haste = 0, life = 0, guard = 0 }
	for _, e in move.buffs or {} do
		if e.stat == "damage" then
			p.boost += uptime(e, cooldown)
		elseif e.stat == "haste" then
			p.haste += uptime(e, cooldown)
		elseif e.stat == "armor" then
			p.guard += uptime(e, cooldown)
		end
	end
	for _, e in move.curses or {} do
		if e.stat == "expose" then
			p.boost += uptime(e, cooldown)
		elseif e.stat == "weaken" then
			p.guard += uptime(e, cooldown)
		elseif e.stat == "slow" then
			-- a slowed foe reaches you less often
			p.guard += uptime(e, cooldown) * SLOWED
		end
	end
	local linger = move.linger
	if linger then
		local share = math.min(1, linger.time / cooldown)
		for _, e in linger.buffs or {} do
			if e.stat == "armor" then
				p.guard += e.amount * share
			end
		end
		for _, e in linger.curses or {} do
			if e.stat == "weaken" then
				p.guard += e.amount * share
			elseif e.stat == "slow" then
				p.guard += e.amount * share * SLOWED
			end
		end
		if linger.heal then
			p.life += linger.heal * Balance.ticks(linger) / cooldown
		end
	end
	p.life += ((move.heal or 0) + (move.shield or 0)) / cooldown
	p.life += (move.drain or 0) * move.multiplier * 0.05 / cooldown
	if move.guard then
		p.guard += math.min(1, move.guard / cooldown) * 0.4
	end
	if move.stun then
		p.guard += math.min(1, move.stun / cooldown)
	end
	return p
end

function Balance.ticks(linger: Moves.Linger): number
	return math.floor(linger.time / linger.every + 1e-6)
end

local function sum(ids: { string }): Profile
	local total: Profile = { hits = 0, boost = 0, haste = 0, life = 0, guard = 0 }
	for _, id in ids do
		local p = Balance.attack(id)
		for key, value in p :: any do
			(total :: any)[key] += value
		end
	end
	return total
end

-- damage each second of four keys and an ultimate together
function Balance.damage(ids: { string }): number
	local p = sum(ids)
	return (Balance.COMBO * (1 + math.min(p.haste, 0.6)) + p.hits) * (1 + math.min(p.boost, 0.6))
end

-- how long you last, as a score: the share of incoming damage that is healed, shielded or never lands
function Balance.survival(ids: { string }): number
	local p = sum(ids)
	return math.min(1, math.min(p.guard, 0.8) + p.life / INCOMING) * SAFE
end

-- the moves of a race: the nine for its keys and the ultimate
function Balance.moves(race: string): ({ string }, string)
	local keys, ultimate = {}, ""
	for i, row in Attacks.rows[race] do
		local id = row[5].made or Attacks.idOf(race, row[1])
		if i == #Attacks.rows[race] then
			ultimate = id
		else
			table.insert(keys, id)
		end
	end
	return keys, ultimate
end

-- every way of picking four keys, with the ultimate added
function Balance.loadouts(race: string): { { string } }
	local keys, ultimate = Balance.moves(race)
	local out = {}
	for a = 1, #keys do
		for b = a + 1, #keys do
			for c = b + 1, #keys do
				for d = c + 1, #keys do
					table.insert(out, { keys[a], keys[b], keys[c], keys[d], ultimate })
				end
			end
		end
	end
	return out
end

-- the best damage loadout, the best survival loadout, and a balanced one that weighs both
function Balance.race(race: string): { damage: number, survival: number, mixed: number }
	local best = { damage = 0, survival = 0, mixed = 0 }
	for _, ids in Balance.loadouts(race) do
		local damage, survival = Balance.damage(ids), Balance.survival(ids)
		best.damage = math.max(best.damage, damage)
		best.survival = math.max(best.survival, survival)
		best.mixed = math.max(best.mixed, damage + survival)
	end
	return best
end

return Balance
