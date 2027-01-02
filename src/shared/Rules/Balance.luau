--!strict
-- a rough measure of how strong a race is alone: the damage of the four skills and the ultimate of its kit, and how
-- well it survives
-- it is a yardstick for keeping races level, not a simulation; one target, every cast as soon as it is ready
local KitIndex = require("../Data/KitIndex")
local Moves = require("../Data/Moves")
local Combat = require("./Combat")
local Loadout = require("./Loadout")
local Stats = require("./Stats")

local Balance = {}

-- damage of the swings between the skills each second. A kit swings for about 3.2 when nothing else is cast
Balance.COMBO = 2.2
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
	local cooldown = move.cooldown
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

-- what a race fights with: the four skills of its kit and its ultimate
function Balance.moves(race: string): { string }
	local kit, out = KitIndex.kits[race], {}
	for _, slot in Loadout.SLOTS do
		table.insert(out, kit.slots[slot])
	end
	return out
end

function Balance.race(race: string): { damage: number, survival: number, mixed: number }
	local ids = Balance.moves(race)
	local damage, survival = Balance.damage(ids), Balance.survival(ids)
	return { damage = damage, survival = survival, mixed = damage + survival }
end

-- damage of the swings of a kit each second while nothing gets in the way
function Balance.combo(race: string): number
	local total, time = 0, 0
	for _, id in KitIndex.kits[race].combo do
		total += Moves[id].multiplier
		time += Combat.open(id) / Combat.pace(id)
	end
	return total / time
end

-- mana each second when every skill is cast as soon as it is ready. Far more than comes back, so what to cast is a
-- choice; the measures above leave mana out, which is only fair while this is about the same for everybody
function Balance.mana(race: string): number
	local total = 0
	for _, id in Balance.moves(race) do
		total += (Moves[id].mana or 0) / Moves[id].cooldown
	end
	return total
end

---------------------------------------------------------------- how long an enemy should last

-- the seconds one player of the right level needs for one enemy, with the weapon the quests have given out by then
-- and dodging as often as the enemy asks for. These are the goals, the health in Data/Mobs should follow from them.
-- Level and weapon are what an average player arrives with (tools/floor_report)
-- contact is the share of the fight somebody really hits: the rest goes to walking up, dodging and enemies that are
-- moved about
export type Target = { seconds: number, level: number, tier: string, upgrade: number, contact: number? }
-- the bosses: 2026-12-31, shorter lives because every blow of theirs counts for far more (docs/combat/NIGHT_RULES.md)
Balance.TARGETS = {
	-- measured 2026-12-29: 60 health were gone in two swings, a slime hardly interrupts anybody
	slime = { seconds = 3, level = 1, tier = "wood", upgrade = 0, contact = 0.8 },
	mire_slime = { seconds = 3, level = 1, tier = "wood", upgrade = 0, contact = 0.8 },
	mire_slime_big = { seconds = 3, level = 1, tier = "wood", upgrade = 0, contact = 0.8 },
	boar = { seconds = 7, level = 3, tier = "iron", upgrade = 1 },
	bristle_boar = { seconds = 7, level = 3, tier = "iron", upgrade = 1 },
	redroot_boar = { seconds = 8, level = 8, tier = "iron", upgrade = 1 },
	spitter = { seconds = 4, level = 4, tier = "iron", upgrade = 1 },
	wolf = { seconds = 5, level = 6, tier = "iron", upgrade = 1 },
	ridge_wolf = { seconds = 5, level = 6, tier = "iron", upgrade = 1 },
	briar_lurker = { seconds = 4, level = 4, tier = "iron", upgrade = 1 },
	bandit = { seconds = 8, level = 6, tier = "iron", upgrade = 1 },
	road_cutter = { seconds = 8, level = 6, tier = "iron", upgrade = 1 },
	road_bowman = { seconds = 7, level = 6, tier = "iron", upgrade = 1 },
	band_captain = { seconds = 10, level = 8, tier = "iron", upgrade = 1 },
	swallowed_bandit = { seconds = 9, level = 8, tier = "iron", upgrade = 1 },
	needle_drone = { seconds = 8, level = 8, tier = "iron", upgrade = 1 },
	silk_grub = { seconds = 3, level = 6, tier = "iron", upgrade = 1 },
	redroot_growth = { seconds = 3, level = 14, tier = "iron", upgrade = 1 },
	cloister_oni = { seconds = 9, level = 8, tier = "iron", upgrade = 1 },
	oni = { seconds = 9, level = 8, tier = "iron", upgrade = 1 },
	wendigo = { seconds = 10, level = 8, tier = "iron", upgrade = 1 },
	wendigo_new = { seconds = 10, level = 8, tier = "iron", upgrade = 1 },
	slag_oni = { seconds = 9, level = 11, tier = "fae", upgrade = 1 },
	ore_thief = { seconds = 8, level = 11, tier = "fae", upgrade = 1 },
	moon_wolf = { seconds = 5, level = 13, tier = "fae", upgrade = 2 },
	pale_wendigo = { seconds = 10, level = 13, tier = "fae", upgrade = 2 },
	bramble_witch = { seconds = 91, level = 9, tier = "fae", upgrade = 1 },
	bramble_witch_new = { seconds = 91, level = 9, tier = "fae", upgrade = 1 },
	thorn_golem = { seconds = 143, level = 10, tier = "fae", upgrade = 1 },
	thorn_golem_new = { seconds = 143, level = 10, tier = "fae", upgrade = 1 },
	antler_king = { seconds = 55, level = 13, tier = "fae", upgrade = 2, contact = 0.42 },
	hesta = { seconds = 59, level = 8, tier = "iron", upgrade = 1 },
	dust_heir = { seconds = 56, level = 20, tier = "fae", upgrade = 3 },
	slagback = { seconds = 54, level = 11, tier = "fae", upgrade = 1 },
	silk_matron = { seconds = 73, level = 18, tier = "fae", upgrade = 3 },
	drowned_toll = { seconds = 80, level = 12, tier = "fae", upgrade = 1 },
	red_cradle = { seconds = 112, level = 14, tier = "fae", upgrade = 3 },
	aurel = { seconds = 59, level = 17, tier = "fae", upgrade = 3 },
	vaelith = { seconds = 62, level = 15, tier = "fae", upgrade = 3, contact = 0.42 },
	assayer = { seconds = 85, level = 16, tier = "fae", upgrade = 3, contact = 0.42 },
	assayer_witness = { seconds = 9, level = 16, tier = "fae", upgrade = 1 },
	assayer_witness_cracked = { seconds = 9, level = 16, tier = "fae", upgrade = 1 },
} :: { [string]: Target }
-- an estimate for everything that dodges, shoves and hits back, until somebody measures it
Balance.CONTACT = 0.5

-- damage each second a player of this level lands on one enemy, the mean of all races
function Balance.output(level: number, attack: number, contact: number?): number
	local total, count = 0, 0
	for _, kit in KitIndex.kits do
		local ids = {}
		for _, slot in Loadout.SLOTS do
			if Loadout.open(slot, level) then
				table.insert(ids, kit.slots[slot])
			end
		end
		total += Balance.damage(ids)
		count += 1
	end
	-- somebody who puts a third of the points into each attribute
	return total / count * (Stats.power(level, (level - 1) / 3) + attack) * (contact or Balance.CONTACT)
end

-- the health that makes an enemy last as long as its target says
function Balance.health(kind: string): number
	local goal = Balance.TARGETS[kind]
	local attack = Stats.ATTACK[goal.tier] + goal.upgrade * Stats.PER_UPGRADE
	return goal.seconds * Balance.output(goal.level, attack, goal.contact)
end

return Balance
