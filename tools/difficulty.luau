--!strict
-- how hard every enemy is for the player it is made for: his level, weapon and armour are Sim.player, the numbers are
-- the real tables. The bands are what Jiro asked for on 2026-12-30 and, for bosses, 2026-12-31 (7 of 10: two or three
-- ordinary hits kill), tests/difficulty.spec.luau keeps them.
-- lune run tools/difficulty_report.luau prints the tables
local BossFights = require("../src/shared/Data/BossFights")
local Bosses = require("../src/shared/Data/Bosses")
local Mobs = require("../src/shared/Data/Mobs")
local NewMobs = require("../src/shared/Data/NewMobs")
local Balance = require("../src/shared/Rules/Balance")
local Boss = require("../src/shared/Rules/Boss")
local BossFight = require("../src/shared/Rules/BossFight")
local Sim = require("./boss_sim")

local Difficulty = {}

-- least and most. ordinary and heavy: blows he survives from full health. seconds: until it falls
Difficulty.BOSS = { ordinary = { 1, 2 }, heavy = { 1, 2 }, seconds = { 40, 220 }, first = { 40, 100 } }
Difficulty.COMMON = { seconds = { 2, 5 }, falls = { 4, 8 } }
Difficulty.TOUGH = { seconds = { 6, 10 }, falls = { 4, 8 } }

-- ordinary enemies that take a fight of their own; everything else falls quickly
Difficulty.HARD = {
	bandit = true,
	road_cutter = true,
	road_bowman = true,
	band_captain = true,
	swallowed_bandit = true,
	needle_drone = true,
	redroot_boar = true,
	oni = true,
	cloister_oni = true,
	wendigo = true,
	wendigo_new = true,
	assayer_witness = true,
	assayer_witness_cracked = true,
	boar = true,
	bristle_boar = true,
} :: { [string]: boolean }
NewMobs.dress(Difficulty.HARD)

type Blow = { damage: number, weight: number }

-- every single blow of a kind as a share of its damage, from the lightest to the heaviest, and how often it comes
local function blowsOf(kind: string): { Blow }
	local list: { Blow } = {}
	local row = BossFights[kind]
	if row then
		for _, attack in row.attacks do
			for _, blow in Sim.blows(attack) do
				table.insert(list, { damage = blow.damage, weight = attack.weight })
			end
		end
	else
		for _, attack in Mobs[kind].attacks do
			for _ = 1, math.max(#attack.hits, 1) do
				table.insert(list, { damage = attack.damage, weight = attack.weight })
			end
		end
	end
	table.sort(list, function(a, b)
		return a.damage < b.damage
	end)
	return list
end

-- the blow in the middle, counted as often as each one comes, and the heaviest
function Difficulty.blows(kind: string): (number, number)
	local list, total = blowsOf(kind), 0
	for _, blow in list do
		total += blow.weight
	end
	local at = 0
	for _, blow in list do
		at += blow.weight
		if at >= total / 2 then
			return blow.damage, list[#list].damage
		end
	end
	return 1, 1
end

export type Row = {
	kind: string,
	level: number,
	health: number,
	damage: number,
	-- what he can take: health, and how much of a blow is left after the armour
	life: number,
	-- blows that fell him from full health, its ordinary blow and its heaviest
	ordinary: number,
	heavy: number,
	-- all blows of its worst attack, as a share of his health
	worst: number,
	-- seconds until it falls for one player, or each of so many
	seconds: (number) -> number,
	-- share of the time between its blows in which he can hit back, over all its attacks
	safe: number,
}

local function strength(kind: string, count: number): number
	local row = BossFights[kind]
	return if row then BossFight.strength(row, count) else Boss.strength(count)
end

function Difficulty.of(kind: string): Row
	local mob, goal, player = Mobs[kind], Balance.TARGETS[kind], Sim.player(kind)
	local life = player.health / (1 - player.guard)
	local middle, most = Difficulty.blows(kind)
	local worst = 0
	local row = BossFights[kind]
	local open, whole = 0, 0
	for id, attack in mob.attacks do
		local total, last = 0, attack.hits[#attack.hits] or attack.release
		if row then
			for _, blow in Sim.blows(row.attacks[id]) do
				total += blow.damage
				last = math.max(last, blow.at)
			end
		else
			total = attack.damage * math.max(#attack.hits, 1)
		end
		worst = math.max(worst, total)
		-- the pause after it, as the middle phase has it
		local boss = Bosses[kind]
		local pause = 0
		if boss then
			local breath = boss.phases[math.ceil(#boss.phases / 2)].breath
			pause = (breath[1] + breath[2] / 2) * (if row then BossFight.pace(row) else 1)
		end
		open += attack.weight * (attack.duration - last + pause)
		whole += attack.weight * (attack.duration + pause)
	end
	local output = Balance.output(goal.level, player.attack, goal.contact)
	return {
		kind = kind,
		level = goal.level,
		health = mob.health,
		damage = mob.damage,
		life = life,
		ordinary = life / (mob.damage * middle),
		heavy = life / (mob.damage * most),
		worst = worst * mob.damage / life,
		seconds = function(count)
			return mob.health * strength(kind, count) / output / count
		end,
		safe = open / whole,
	}
end

-- from full health
function Difficulty.survives(blows: number): number
	return math.ceil(blows) - 1
end

-- how many it is made for
function Difficulty.party(kind: string): number
	local row = BossFights[kind]
	return if row then row.party else 1
end

-- the kinds in the order a player meets them
function Difficulty.kinds(boss: boolean): { string }
	local list = {}
	for kind in Balance.TARGETS do
		if (Mobs[kind].boss == true) == boss then
			table.insert(list, kind)
		end
	end
	table.sort(list, function(a, b)
		local x, y = Balance.TARGETS[a].level, Balance.TARGETS[b].level
		return if x == y then a < b else x < y
	end)
	return list
end

return Difficulty
