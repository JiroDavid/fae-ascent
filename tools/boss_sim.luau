--!strict
-- the new bosses against players who answer as well as their style lets them. The attack that comes, the phases, the
-- rests and the follow-ups are Rules/BossFight; where people stand and whether an answer works are chances.
-- lune run tools/boss_report.luau prints the table
local BossFights = require("../src/shared/Data/BossFights")
local Moves = require("../src/shared/Data/Moves")
local Balance = require("../src/shared/Rules/Balance")
local BossFight = require("../src/shared/Rules/BossFight")
local Dodge = require("../src/shared/Rules/Dodge")
local Stamina = require("../src/shared/Rules/Stamina")
local Stats = require("../src/shared/Rules/Stats")
local Progression = require("../src/shared/Rules/Progression")

local Sim = {}

-- seconds from seeing something to the finger moving
local REACT = 0.25
local WALK = 18
-- a jump of 7.2 studs: how long the feet are off the ground, and how much of that a second ground strike can use
local AIR, BOTH = 0.54, 0.4
-- a raise this soon after the last is never perfect (Rules/Guard.REST)
local PARRY_REST = 0.8

export type Style = {
	D: number,
	B: number,
	J: number,
	W: number,
	P: number,
	-- share of the free time spent hitting
	punish: number,
	-- chance not to fall for a delayed blow
	waits: number,
}

Sim.STYLES = {
	expert = { D = 0.95, B = 0.97, J = 0.92, W = 0.95, P = 0.6, punish = 0.8, waits = 0.85 },
	careful = { D = 0.88, B = 0.9, J = 0.82, W = 0.9, P = 0.3, punish = 0.55, waits = 0.7 },
	average = { D = 0.74, B = 0.78, J = 0.66, W = 0.72, P = 0.18, punish = 0.65, waits = 0.45 },
	careless = { D = 0.5, B = 0.5, J = 0.4, W = 0.45, P = 0.05, punish = 0.8, waits = 0.15 },
} :: { [string]: Style }

---------------------------------------------------------------- what can be done against a strike

-- how far somebody standing in the worst place has to run to be out of it
local function out(shape: BossFight.Shape): number
	if shape.kind == "strip" then
		return (shape.half :: number) + 1
	elseif shape.kind == "cone" then
		return (shape.radius :: number) * math.sin(math.rad(math.min(shape.half :: number, 90))) * 0.6 + 1
	end
	return (shape.radius or 0) + 1
end

type Blow = { at: number, answers: string, shape: BossFight.Shape, damage: number, blow: string, law: boolean? }

function Sim.blows(attack: BossFight.Attack): { Blow }
	local list: { Blow } = {}
	for _, strike in attack.strikes do
		table.insert(list, {
			at = strike.at,
			answers = strike.answers,
			shape = strike.shape or attack.shape,
			damage = strike.damage or attack.damage,
			blow = strike.blow or attack.blow,
			law = strike.law,
		})
	end
	local sweep = attack.sweep
	if sweep then
		local moves = attack.moves :: { BossFight.Step }
		for _, step in moves do
			local at = math.max(step.from, sweep.from) + (step.to - step.from) * 0.3
			local shape = { kind = "strip", length = 0, half = sweep.radius }
			table.insert(
				list,
				{ at = at, answers = sweep.answers, shape = shape, damage = attack.damage, blow = attack.blow }
			)
		end
	end
	return list
end

-- may this way answer this blow, coming after the one before it was answered that way
local function can(way: string, blow: Blow, before: Blow?, last: string?, rolls: number): boolean
	local gap = if before then blow.at - before.at else math.huge
	local kind = string.upper(way)
	if kind == "D" then
		if blow.at < REACT + Dodge.FROM or rolls >= 3 then
			return false
		end
		-- one roll covers two blows close together, the next one needs the cooldown
		return last ~= way or gap <= Dodge.TO - Dodge.FROM or gap >= Dodge.COOLDOWN
	elseif kind == "J" then
		return blow.at >= REACT + 0.05 and (string.upper(last or "") ~= "J" or gap <= BOTH or gap >= AIR)
	elseif kind == "P" then
		return blow.at >= REACT and (string.upper(last or "") ~= "P" or gap > PARRY_REST)
	elseif kind == "W" then
		return out(blow.shape) <= WALK * (blow.at - (before and before.at or REACT))
	end
	return blow.at >= REACT
end

-- a list of answers, one for every blow, that one person can carry out. Nil when there is none
function Sim.plan(attack: BossFight.Attack, banned: string?): { string }?
	local blows = Sim.blows(attack)
	local plan: { string } = {}
	local function try(i: number, rolls: number): boolean
		local blow = blows[i]
		if not blow then
			return true
		end
		for _, way in string.split(blow.answers, "") do
			if banned and string.find(banned, string.upper(way)) then
				continue
			end
			if can(way, blow, blows[i - 1], plan[i - 1], rolls) then
				plan[i] = way
				if try(i + 1, rolls + (if string.upper(way) == "D" then 1 else 0)) then
					return true
				end
				plan[i] = nil
			end
		end
		return false
	end
	return if try(1, 0) then plan else nil
end

-- the seconds that are free after the last blow of an attack, before the next one may start
function Sim.window(row: BossFight.Row, phase: number, attack: BossFight.Attack): number
	local blows = Sim.blows(attack)
	local last = if #blows > 0 then blows[#blows].at else attack.release
	return attack.duration - last + row.phases[phase].breath[1]
end

-- the slowest first swing there is
function Sim.slowest(): number
	local most = 0
	for name, move in Moves do
		if string.match(name, "^%a[%a_]*1$") then
			most = math.max(most, (move :: any).hit)
		end
	end
	return most
end

---------------------------------------------------------------- the fight

-- what a player of this level brings: the same build Balance counts with
function Sim.player(level: number): (number, number)
	local tier = if level >= 10 then "fae" else "iron"
	local upgrade = 1 + math.max(level - 10, 0) // 3
	local attack = Stats.ATTACK[tier] + upgrade * Stats.PER_UPGRADE
	local health = Progression.stats(level).maxHealth + (level - 1) // 3 * Stats.PER_POINT.vitality
	return Balance.output(level, attack, 1), health
end

type Player = { hp: number, salves: number, ledger: Stamina.Ledger }

export type Result = { won: boolean, time: number, left: number }

-- learned: how much closer to never failing earlier tries have brought him
function Sim.fight(kind: string, styleName: string, count: number, learned: number, roll: () -> number): Result
	local row = BossFights[kind]
	local style = Sim.STYLES[styleName]
	local output, most = Sim.player(row.level)
	local healthTimes = BossFight.strength(row, count)
	local health = row.health * healthTimes
	local hp, phase, now, distance = health, 1, row.wake, 8
	local memory = BossFight.memory()
	local ready: { [string]: number } = {}
	local people: { Player } = {}
	for i = 1, count do
		people[i] = { hp = most, salves = 2, ledger = Stamina.new() }
	end
	local parries, nextId = 0, nil :: string?
	-- a fight with a blow for behind has somebody there now and then
	local behind = false
	for _, attack in row.attacks do
		behind = behind or attack.arcFrom ~= nil
	end

	local function alive(): { Player }
		local list = {}
		for _, one in people do
			if one.hp > 0 then
				table.insert(list, one)
			end
		end
		return list
	end
	local function skill(way: string): number
		local base = (style :: any)[string.upper(way)] :: number
		if way ~= string.upper(way) then
			base *= 0.75
		end
		return base + (1 - base) * learned
	end
	-- everybody alive hits for this long
	local function punish(seconds: number, more: number)
		hp -= #alive() * output * style.punish * math.max(seconds, 0) * more
	end

	while now < 900 do
		local list = alive()
		if #list == 0 then
			return { won = false, time = now, left = hp / health }
		elseif hp <= 0 then
			return { won = true, time = now, left = 0 }
		end
		local coming = row.phases[phase + 1]
		if coming and hp / health <= coming.from then
			phase += 1
			now += if coming.change then coming.change.time else row.roar
			nextId = coming.opens
			continue
		end
		local id = nextId
			or BossFight.choose(
				row,
				memory,
				{
					now = now,
					distance = distance,
					off = if behind and roll() < 0.2 then 180 else roll() * 40,
					phase = phase,
					ready = ready,
				},
				roll
			)
		nextId = nil
		if not id then
			local step = 0.4
			now += step
			punish(if distance <= row.hold + 2 then step * 0.6 else 0, 1)
			local way, speed = BossFight.waiting(row, memory, distance, now, roll)
			distance = if way == "in" then math.max(distance - (speed + WALK * 0.5) * step, 5) else distance
			continue
		end
		local attack = row.attacks[id]
		ready[id] = now + attack.duration + attack.cooldown
		local blows = Sim.blows(attack)
		local plan = if #blows > 0 then Sim.plan(attack) else {}
		local target = list[1 + math.floor(roll() * #list)]
		local parried, struck = false, false
		for _, one in list do
			local everywhere = attack.zones ~= nil or attack.strikes[1] ~= nil and attack.strikes[1].ring ~= nil
			if one ~= target and not everywhere and roll() >= 0.25 then
				continue
			end
			local fooled = attack.late and roll() >= style.waits + (1 - style.waits) * learned
			for i, blow in blows do
				local at = now + blow.at
				local way = plan and plan[i]
				-- the best of what he could do, and if he cannot parry he does the next thing
				if way and string.upper(way) == "P" and roll() >= skill(way) then
					local other = Sim.plan(attack, "P")
					way = other and other[i] or way
				end
				local through = 1
				if way and not (fooled and i == 1) then
					local kind_ = string.upper(way)
					if kind_ == "D" then
						if Stamina.can(one.ledger, Dodge.COST, at) and roll() < skill(way) then
							Stamina.spend(one.ledger, Dodge.COST, at)
							through = 0
						end
					elseif kind_ == "P" then
						through, parried = 0, true
						parries += 1
					elseif roll() < skill(way) then
						through = if way == "b" then 0.7 elseif kind_ == "B" then 0.4 else 0
					end
				end
				-- a law is only struck home on who broke it: to him the same as failing to stand or to hold
				if through > 0 and not (blow.law and roll() < skill("W")) then
					one.hp -= row.damage * blow.damage * through
					struck = true
				end
				if one.hp <= 0 then
					break
				end
			end
		end

		local last = if #blows > 0 then blows[#blows].at else 0
		local breath = row.phases[phase].breath
		local pause = breath[1] + breath[2] * roll() + BossFight.pause(row, memory, phase, now + attack.duration, roll)
		local free = attack.duration - last + pause + attack.release * 0.35
		punish(free * (if distance <= 14 then 1 else 0.5), attack.open or 1)
		now += attack.duration + pause
		if parries >= 4 then
			parries = 0
			now += row.kneel
			punish(row.kneel, 1.3)
		end
		for _, one in alive() do
			if one.salves > 0 and one.hp < most * 0.4 then
				one.salves -= 1
				one.hp = math.min(most, one.hp + most * 0.35)
			end
		end

		-- where the next one finds him
		local at = roll()
		distance = if at < 0.6 then 3 + 5 * roll() elseif at < 0.85 then 8 + 6 * roll() else 14 + 18 * roll()
		local deed: BossFight.Deed? = if parried
			then "parried"
			elseif distance > attack.to + 4 then "fled"
			elseif target.hp < most * 0.5 and roll() < 0.3 then "healed"
			elseif struck then "hit"
			else nil
		if deed then
			nextId = BossFight.follow(row, memory, id, deed, phase, roll)
		end
	end
	return { won = false, time = now, left = hp / health }
end

export type Score = { first: number, tries: number, time: number }

local function random(seed: number): () -> number
	local state = seed % 2147483647
	return function()
		state = (state * 48271) % 2147483647
		return state / 2147483647
	end
end

function Sim.score(kind: string, styleName: string, count: number, runs: number): Score
	local roll = random(12345)
	local first, time, wins, tries = 0, 0, 0, 0
	for _ = 1, runs do
		local fight = Sim.fight(kind, styleName, count, 0, roll)
		if fight.won then
			first += 1
			wins += 1
			time += fight.time
		end
		local n = 1
		while not fight.won and n < 30 do
			fight = Sim.fight(kind, styleName, count, math.min(0.04 * n, 0.2), roll)
			n += 1
		end
		tries += n
	end
	return { first = first / runs, tries = tries / runs, time = if wins > 0 then time / wins else 0 }
end

return Sim
