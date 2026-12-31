--!strict
-- turns Attacks and Trees into skills: attacks on the first ranks, masteries that improve them on the higher ones, ids are the race and the name, like cindren_ember_cleave
local Attacks = require("./Attacks")
local KitIndex = require("./KitIndex")
local Ranks = require("./Ranks")
local Trees = require("./Trees")

-- fractions: damage = 0.03 is 3% more, damageTaken = -0.05 is 5% less
export type Stat =
	"damage"
	| "comboDamage"
	| "finisher"
	| "critChance"
	| "critDamage"
	| "execute"
	| "lifesteal"
	| "skillDamage"
	| "burnDamage"
	| "burnDuration"
	| "maxHealth"
	| "healthRegen"
	| "orbHeal"
	| "damageTaken"
	| "maxMana"
	| "manaCost"
	| "manaRegen"
	| "cooldown"
	| "reach"
	| "moveSpeed"
	| "stamina"
	-- healing, shields, stuns and pulls of one attack
	| "effect"

export type Kind = "attack" | "upgrade" | "passive"

export type Skill = {
	name: string,
	description: string,
	race: string,
	kind: Kind,
	-- 1 to 3 from left to right, 0 for the first and the last skill
	path: number,
	-- grows beside its branch instead of on it
	twig: boolean,
	-- the rank of the race that opens it
	rank: number,
	-- which mastery of its branch an upgrade is, 1 and up
	step: number,
	-- a skill that costs 0 comes with the race
	cost: number,
	requires: { string },
	-- set on attacks only, a key of Moves
	moveId: string?,
	weapon: string?,
	-- when set, the bonuses only count for these moves, the attacks on the branch of a mastery
	improves: { string }?,
	-- the moves of the race's kit this skill makes better, for whoever holds the race's own weapon
	kit: { string }?,
	-- on attacks only: how much harder those kit moves hit once it is learned
	trains: number?,
	bonuses: { [Stat]: number }?,
}

-- what one skill gives at the first rank, a skill with two stats gives a little less of both
local BASE: { [string]: number } = {
	damage = 0.02,
	comboDamage = 0.04,
	finisher = 0.08,
	critChance = 0.02,
	critDamage = 0.1,
	execute = 0.08,
	lifesteal = 0.004,
	skillDamage = 0.04,
	burnDamage = 0.08,
	burnDuration = 0.08,
	maxHealth = 0.04,
	healthRegen = 0.002,
	orbHeal = 0.15,
	damageTaken = -0.02,
	maxMana = 0.05,
	manaCost = -0.04,
	manaRegen = 0.08,
	cooldown = -0.03,
	reach = 0.03,
	moveSpeed = 0.02,
	stamina = 0.06,
}
local SHARED = 0.65
local GROWTH = { 1, 1, 1.25, 1.25, 1.5, 1.5, 2, 2 }
local COST = { 1, 1, 2, 2, 3, 3, 4, 4 }
local TWIG_COST, GOD_COST = 1, 5

local Skills: { [string]: Skill } = {}

local function bonusesFor(stats: string, rank: number): { [string]: number }
	local names = string.split(stats, " ")
	local out = {}
	for _, stat in names do
		local value = BASE[stat] * GROWTH[rank] * (if #names > 1 then SHARED else 1)
		-- whole percents read best, small ones keep a decimal
		local step = if math.abs(BASE[stat]) < 0.01 then 1000 else 100
		out[stat] = math.round(value * step) / step
	end
	return out
end

local function add(skill: any): string
	local id = Attacks.idOf(skill.race, skill.name)
	assert(not Skills[id], `{id} is used twice`)
	skill.twig, skill.step = skill.twig == true, skill.step or 1
	Skills[id] = skill
	return id
end

local function passive(race: string, row: Trees.Row, props: { [string]: any }): string
	props.race, props.name, props.description, props.kind = race, row[1], row[2], "passive"
	props.bonuses = row[4] or bonusesFor(row[3], props.rank)
	return add(props)
end

-- the masteries every branch gains above its attacks, by rank: each makes all the attacks on its branch better
local MASTERY: { [number]: { [string]: number } } = {
	[4] = { skillDamage = 0.1, cooldown = -0.06 },
	[5] = { skillDamage = 0.1, effect = 0.2 },
	[6] = { cooldown = -0.1, manaCost = -0.1 },
	[7] = { skillDamage = 0.15, reach = 0.1, effect = 0.2 },
	[8] = { skillDamage = 0.15, cooldown = -0.1 },
}
local ATTACK_RANKS = 3
local ROMAN = { "I", "II", "III", "IV", "V", "VI" }
-- in this order the words read best
local WORDS: { { string } } = {
	{ "skillDamage", "deal %d%% more damage" },
	{ "cooldown", "are ready %d%% sooner" },
	{ "manaCost", "cost %d%% less mana" },
	{ "effect", "have %d%% stronger effects" },
	{ "reach", "reach %d%% further" },
}

-- learning an attack also trains the kit: a lot when it is the same move by name, a little for the rest of its branch
local TRAINS_OWN, TRAINS_BRANCH = 0.1, 0.04
-- a kit move sits on the branch of its attack (KIT_ROWS). These have none, or would leave a branch empty
local KIT_PATHS: { [string]: { [string]: number } } = {
	felyn = { C = 3 },
	umbral = { Q = 3 },
	zephyrin = { R = 3 },
}

-- which attack of the tree (its row in Data/Attacks) each key of the kit is. By key and not by name, so a move can be
-- renamed without breaking the tree
local KIT_ROWS: { [string]: { [string]: number } } = {
	cindren = { Q = 1, E = 8, R = 6, C = 4, X = 10 },
	felyn = { Q = 1, E = 4, R = 8, X = 10 },
	forgekin = { Q = 1, E = 5, R = 8, C = 3, X = 10 },
	melodin = { Q = 3, E = 8, R = 7, C = 4, X = 10 },
	noxling = { Q = 1, E = 6, R = 8, C = 3, X = 10 },
	terran = { Q = 1, E = 7, R = 6, C = 8, X = 10 },
	umbral = { Q = 2, E = 4, R = 5, C = 8, X = 10 },
	undra = { Q = 2, E = 3, R = 4, C = 7, X = 10 },
	zephyrin = { Q = 1, E = 4, R = 5, C = 8, X = 10 },
}

local function kitOf(race: string, list: { any }): ({ { string } }, { [string]: string })
	local kit = KitIndex.kits[race]
	local onPath: { { string } }, named: { [string]: string } = { {}, {}, {} }, {}
	for _, slot in { "Q", "E", "R", "C", "X" } do
		local id = kit.slots[slot]
		local path = (KIT_PATHS[race] or {})[slot]
		local i = (KIT_ROWS[race] or {})[slot]
		if i then
			named[list[i][1]] = id
			path = path or (if i == #list then 2 else (i - 1) % 3 + 1)
		end
		assert(path, `{id} is on no branch of its tree`)
		table.insert(onPath[path], id)
	end
	return onPath, named
end

local function listed(names: { string }): string
	if #names == 1 then
		return names[1]
	end
	return `{table.concat(names, ", ", 1, #names - 1)} and {names[#names]}`
end

local function masteryWords(names: { string }, bonuses: { [string]: number }): string
	local parts = {}
	for _, w in WORDS do
		local value = bonuses[w[1]]
		if value then
			table.insert(parts, string.format(w[2], math.round(math.abs(value) * 100)))
		end
	end
	return `{listed(names)} {listed(parts)}.`
end

for race, tree in Trees do
	local start = passive(race, tree.start, { path = 0, rank = 1, cost = 0, requires = {} })
	local before = { start, start, start }
	local onPath: { { [number]: string } } = { {}, {}, {} }
	local movesOn: { { string } } = { {}, {}, {} }
	local namesOn: { { string } } = { {}, {}, {} }
	-- three attacks a rank, one on each branch, and the ultimate closes the middle branch
	local list = Attacks.rows[race]
	local kitOn, kitNamed = kitOf(race, list)
	local function kitNames(ids: { string }): { string }
		local out = {}
		for _, id in ids do
			table.insert(out, KitIndex.kits[race].moves[id].name)
		end
		return out
	end
	for i, row in list do
		local ultimate = i == #list
		local path = if ultimate then 2 else (i - 1) % 3 + 1
		local rank = if ultimate then ATTACK_RANKS + 1 else math.ceil(i / 3)
		local moveId = row[5].made or Attacks.idOf(race, row[1])
		local own = kitNamed[row[1]]
		local kit = if own then { own } else kitOn[path]
		local trains = if own then TRAINS_OWN else TRAINS_BRANCH
		before[path] = add({
			race = race,
			name = row[1],
			description = `{row[2]} Learning it makes {listed(kitNames(kit))} deal {math.round(trains * 100)}% more damage.`,
			kit = table.clone(kit),
			trains = trains,
			kind = "attack",
			path = path,
			rank = rank,
			cost = COST[rank],
			requires = { before[path] },
			moveId = moveId,
			weapon = Attacks.weapons[race],
		})
		onPath[path][rank] = before[path]
		table.insert(movesOn[path], moveId)
		table.insert(namesOn[path], row[1])
	end
	for path = 1, 3 do
		local tier = 0
		for rank = ATTACK_RANKS + 1, #Ranks - 1 do
			if onPath[path][rank] then
				continue
			end
			tier += 1
			local bonuses = table.clone(MASTERY[rank])
			local names = table.clone(namesOn[path])
			for _, name in kitNames(kitOn[path]) do
				if not table.find(names, name) then
					table.insert(names, name)
				end
			end
			before[path] = add({
				race = race,
				name = `{tree.paths[path]} Mastery {ROMAN[tier]}`,
				description = masteryWords(names, bonuses),
				kind = "upgrade",
				path = path,
				rank = rank,
				step = tier,
				cost = COST[rank],
				requires = { before[path] },
				improves = table.clone(movesOn[path]),
				kit = table.clone(kitOn[path]),
				bonuses = bonuses,
			})
			onPath[path][rank] = before[path]
		end
	end
	for rank, row in tree.twigs do
		-- twigs change sides on the way up
		local path = if rank % 2 == 1 then 1 else 3
		passive(
			race,
			row,
			{ path = path, twig = true, rank = rank, cost = TWIG_COST, requires = { onPath[path][rank] } }
		)
	end
	passive(race, tree.god, { path = 0, rank = #Ranks, cost = GOD_COST, requires = before })
end

return Skills
