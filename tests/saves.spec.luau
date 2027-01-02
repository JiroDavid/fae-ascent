-- every shape a save has had, out of the git history of Rules/Progression, and damaged ones. They go the way of the
-- server: JSON out of the store, filled up by ProfileStore, then Progression.prepare
local serde = require("@lune/serde")
local Progression = require("../src/shared/Rules/Progression")
local SkillTree = require("../src/shared/Rules/SkillTree")
local Stats = require("../src/shared/Rules/Stats")

local function copy(value: any): any
	return serde.decode("json", serde.encode("json", value))
end

-- ProfileStore's Reconcile
local function reconcile(target: any, template: any)
	for key, value in template do
		if type(key) ~= "string" then
			continue
		end
		if target[key] == nil then
			target[key] = if type(value) == "table" then copy(value) else value
		elseif type(target[key]) == "table" and type(value) == "table" then
			reconcile(target[key], value)
		end
	end
end

local function open(saved: any): (any, boolean, string?)
	local a = copy(saved)
	local ok, problem = Progression.prepare(a, function()
		reconcile(a, Progression.newAccount())
	end)
	return a, ok, problem
end

-- everything in before is still there, only what is named in changes may differ
local function keeps(before: any, after: any, changes: { [string]: boolean }, place: string)
	for key, value in before do
		local at = `{place}.{key}`
		if changes[tostring(key)] then
			continue
		elseif type(value) == "table" then
			assert(type(after[key]) == "table", at)
			keeps(value, after[key], changes, at)
		else
			assert(after[key] == value, `{at} was {value} and is {after[key]}`)
		end
	end
end

local function character(version: number): any
	local p: any = {
		version = version,
		level = 12,
		xp = 340,
		race = "cindren",
		coins = 415,
		inventory = { slime_gel = 7, copper_ore = 2, river_fish = 1, gate_shard = 1 },
		weapon = { id = "training_greatsword", upgrade = 1 },
		quests = {
			active = { shadow_at_gate = 0 },
			done = { first_blade = true, sharper_edge = true, earn_supper = true },
		},
		discovered = { meadow = true },
	}
	if version >= 2 then
		p.weapon = { id = "training_greatsword", upgrade = 1 }
		p.weapons = { training_hammer = 1, training_light_greatsword = 0 }
		p.skills = {
			unlocked = { cindren_emberblood = true, cindren_ember_cleave = true },
			equipped = { Q = "cindren_ember_cleave" },
			rank = 3,
			rankXp = 70,
			felled = { oni = 41 },
		}
	end
	if version >= 7 then
		p.armour = "street_wanderer"
		p.inventory.street_wanderer = 1
		p.attributes = { strength = 4, vitality = 3, spirit = 1 }
		p.bounties = { day = 20800, week = 2971, active = { daily_pier = 2 }, done = { daily_meadow = true } }
		p.look = { outfit = "Sky Breaker", hair = "White Spikes" }
	end
	return p
end

local function account(version: number, characters: { any }): any
	local a: any = {
		version = version,
		slots = characters,
		active = #characters,
		slotLimit = 3,
		spins = 4,
		gems = 37,
		codes = { LAUNCH = true },
	}
	if version >= 2 then
		a.settings = { graphics = "Low" }
	end
	if version >= 3 then
		a.seen = { ["step join"] = true }
	end
	return a
end

-- the pairs that were ever written: account version, character version, and the commit that wrote them
local WRITTEN = {
	{ 1, 1, "cb527d2" },
	{ 1, 6, "823fa36" },
	{ 2, 1, "da607f1, a second character from before" },
	{ 2, 6, "da607f1" },
	{ 3, 7, "6b90bd9" },
	-- the friend's builds between the two
	{ 1, 2, "friend" },
	{ 1, 3, "friend" },
	{ 1, 4, "friend" },
	{ 1, 5, "friend" },
}

local ALWAYS = { version = true }
local TREE = { version = true, unlocked = true, equipped = true }

return {
	["every shape that was ever saved opens and nobody loses anything"] = function()
		for _, row in WRITTEN do
			for many = 1, 2 do
				local list = table.create(many, 0) :: { any }
				for i = 1, many do
					list[i] = character(row[2])
				end
				local before = account(row[1], list)
				local after, ok, problem = open(before)
				local name = `account {row[1]}, character {row[2]} ({row[3]})`
				assert(ok, `{name}: {problem}`)
				-- the skill points of the old trees come back, the skills do not
				keeps(before, after, if row[2] < 6 then TREE else ALWAYS, name)
				for _, p in after.slots do
					assert(p.version == Progression.newProfile().version, name)
					local spent = SkillTree.pointsSpent(p.skills)
					assert(spent + SkillTree.pointsLeft(p.skills, 12) == SkillTree.pointsEarned(12), name)
					assert(p.skills.unlocked.cindren_emberblood, name)
					assert(Stats.of(p).maxHealth >= Progression.stats(12).maxHealth, name)
				end
			end
		end
	end,
	["opening twice changes nothing the second time"] = function()
		for _, row in WRITTEN do
			local once = open(account(row[1], { character(row[2]) }))
			local twice, ok = open(once)
			assert(ok)
			keeps(once, twice, {}, "again")
			keeps(twice, once, {}, "back")
		end
	end,
	["a save from a newer game keeps what this one does not know"] = function()
		local p = character(7)
		p.version, p.wings = 11, { colour = "gold" }
		local a = account(3, { p })
		a.version, a.house = 12, { rooms = 3 }
		local after, ok = open(a)
		assert(ok)
		keeps(a, after, {}, "newer")
	end,
	["upgrades on a weapon that left the game go over to the own one"] = function()
		local p = character(4)
		p.weapon, p.weapons = { id = "old_katana", upgrade = 1 }, { rusty_axe = 3, training_greatsword = 2 }
		local after = open(account(1, { p }))
		local own = after.slots[1].weapon
		assert(own.id == "training_greatsword" and own.upgrade == 3 and not after.slots[1].weapons.rusty_axe)
	end,
	["what is missing is filled in, at any depth and in every character"] = function()
		local function broken(change: (any) -> ())
			local first, second = character(7), character(7)
			change(first)
			change(second)
			local before = account(3, { first, second })
			local after, ok, problem = open(before)
			assert(ok, problem)
			keeps(before, after, TREE, "filled")
			for _, p in after.slots do
				assert(p.quests.active and p.quests.done and p.skills.felled and p.look.hair and p.attributes.spirit)
			end
		end
		broken(function(p)
			p.quests.active = nil
		end)
		broken(function(p)
			p.quests = nil
		end)
		broken(function(p)
			p.skills.felled, p.skills.rankXp = nil, nil
		end)
		broken(function(p)
			p.look.hair, p.attributes.spirit, p.bounties.done = nil, nil, nil
		end)
		broken(function(p)
			p.version = nil
		end)
	end,
	["an account that has lost its number opens"] = function()
		local before = account(3, { character(7) })
		before.version, before.settings, before.codes = nil, nil, nil
		local after, ok = open(before)
		assert(ok and after.seen["step join"] and after.gems == 37)
		keeps(before, after, ALWAYS, "no number")
	end,
	["a save that makes no sense is refused and stays exactly as it was"] = function()
		local wrongs: { (any) -> () } = {
			function(a)
				a.slots[1].inventory = "gone"
			end,
			function(a)
				a.slots[1].level = "12"
			end,
			function(a)
				a.slots[1].level = 0
			end,
			function(a)
				a.slots[1].quests.done = 5
			end,
			function(a)
				a.slots[1].coins = {}
			end,
			function(a)
				a.slots[1] = "nobody"
			end,
			function(a)
				a.slots = 3
			end,
			function(a)
				a.active = 7
			end,
			function(a)
				a.slots[2].skills = false
			end,
		}
		for i, wrong in wrongs do
			local before = account(3, { character(7), character(6) })
			wrong(before)
			local after, ok, problem = open(before)
			assert(not ok and problem, i)
			keeps(before, after, {}, `wrong {i}`)
			keeps(after, before, {}, `wrong {i}`)
		end
	end,
	["a save with every new thing in it survives the way to the store and back"] = function()
		local a = Progression.newAccount()
		local p = a.slots[1]
		p.quests.falls = { the_thorn_golem = 3 }
		p.look.outfit = "Fallen Demon"
		local after, ok = open(a)
		assert(ok and after.slots[1].quests.falls.the_thorn_golem == 3 and after.slots[1].look.outfit == "Fallen Demon")
	end,
}
