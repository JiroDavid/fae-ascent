local Moves = require("../src/shared/Data/Moves")
local Skills = require("../src/shared/Data/Skills")
local Items = require("../src/shared/Data/Items")
local KitIndex = require("../src/shared/Data/KitIndex")
local Races = require("../src/shared/Data/Races")
local Ranks = require("../src/shared/Data/Ranks")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Quests = require("../src/shared/Data/Quests")
local Race = require("../src/shared/Rules/Race")
local Combat = require("../src/shared/Rules/Combat")
local SkillTree = require("../src/shared/Rules/SkillTree")
local Attacks = require("../src/shared/Data/Attacks")

local RACE = "cindren"

local function buy(state, level, ids)
	for _, id in ids do
		local ok, problem = SkillTree.unlock(state, RACE, level, id)
		assert(ok, `{id}: {problem}`)
	end
end

local function at(rank)
	local state = SkillTree.new(RACE)
	state.rank = rank
	return state
end

-- buys whatever is open, cheapest rank first, rising whenever possible
local function playThrough(race, level)
	local state = SkillTree.new(race)
	repeat
		local best = nil
		for id, skill in Skills do
			if SkillTree.canUnlock(state, race, level, id) and (not best or skill.rank < Skills[best].rank) then
				best = id
			end
		end
		if best then
			SkillTree.unlock(state, race, level, best)
		end
		state.felled.oni = 100
		SkillTree.addRankXp(state, 1e6)
		local rose = SkillTree.rankUp(state, race)
	until not best and not rose
	return state
end

return {
	["maxing out for a test learns the whole tree of that race and fills every key once"] = function()
		for race in Races do
			local state = SkillTree.new(race)
			SkillTree.max(state, race)
			SkillTree.max(state, race)
			assert(state.rank == #Ranks, race)
			for id, skill in Skills do
				assert((state.unlocked[id] == true) == (skill.race == race), id)
			end
			local seen = {}
			for _, slot in { "Q", "E", "R", "C" } do
				local id = state.equipped[slot]
				assert(id and not seen[id], race)
				seen[id] = true
			end
			assert(SkillTree.pointsLeft(state, Progression.MAX_LEVEL) >= 0, race)
		end
	end,
	["every skill row is consistent"] = function()
		local usedMoves = {}
		for id, skill in Skills do
			assert(string.sub(id, 1, #skill.race + 1) == skill.race .. "_", id)
			assert((skill.kind == "attack") == (skill.moveId ~= nil), id)
			assert((skill.kind == "attack") == (skill.bonuses == nil), id)
			assert((skill.kind == "upgrade") == (skill.improves ~= nil), id)
			if skill.improves then
				assert(#skill.improves > 0, id)
				for _, moveId in skill.improves do
					local below = false
					for _, other in Skills do
						below = below
							or (
								other.moveId == moveId
								and other.race == skill.race
								and other.path == skill.path
								and other.rank < skill.rank
							)
					end
					assert(below, `{id} improves {moveId}, which is not an attack lower on its branch`)
				end
			end
			assert((skill.cost == 0) == (#skill.requires == 0), `{id} must be a starter or have a parent`)
			if skill.moveId then
				assert(Moves[skill.moveId], `{id} has no move`)
				assert(not usedMoves[skill.moveId], `{id} shares a move`)
				usedMoves[skill.moveId] = true
			end
			for _, needed in skill.requires do
				local parent = Skills[needed]
				assert(parent and parent.race == skill.race, `{id} needs a missing skill`)
				local over = if skill.twig or skill.rank == 1 then 0 else 1
				assert(parent.rank + over <= skill.rank, `{id} sits above its parent`)
			end
		end
	end,
	["moves land inside their own animation"] = function()
		for id, move in Moves do
			assert(move.hit > 0 and move.hit < move.duration, id)
		end
	end,
	["a new tree holds only the race passive"] = function()
		local state = SkillTree.new(RACE)
		assert(state.unlocked.cindren_emberblood)
		assert(SkillTree.pointsSpent(state) == 0)
		assert(next(SkillTree.new("nobody").unlocked) == nil)
	end,
	["points come slowly up to level ten and fast from there on"] = function()
		assert(SkillTree.pointsEarned(1) == 0)
		assert(SkillTree.pointsEarned(2) == 1)
		assert(SkillTree.pointsEarned(10) == 5)
		assert(SkillTree.pointsEarned(11) == 6)
		assert(SkillTree.pointsEarned(60) == 75)
	end,
	["every race has ten attacks, fourteen masteries and a full tree"] = function()
		local count = {}
		local function add(key)
			count[key] = (count[key] or 0) + 1
		end
		for _, skill in Skills do
			add(skill.race .. skill.kind)
			add(skill.race)
			if not skill.twig then
				add(skill.race .. skill.path)
			end
		end
		for race in Races do
			assert(count[race .. "attack"] == 10 and count[race .. "upgrade"] == 14, race)
			assert(count[race .. 0] == 2 and count[race] == 34, race)
			for path = 1, 3 do
				assert(count[race .. path] == #Ranks - 1, `{race} {path}`)
			end
		end
	end,
	["attacks are made of swings of the race's own weapon"] = function()
		for id, skill in Skills do
			local move = skill.moveId and Moves[skill.moveId]
			if move and move.parts then
				assert(move.mana and move.element and move.form and move.open < move.duration, id)
				for _, part in move.parts do
					-- the attacks of the tree still play the swings of the weapon that was there before
					local DONOR = { katana = "daggers", umbrella = "staff", fan = "lute" }
					local made = string.match(part.swing, "^(.-)%d$")
					assert(made == (DONOR[skill.weapon] or skill.weapon) and Moves[part.swing], id)
				end
				local before = 0
				for _, moment in Combat.hitTimes(skill.moveId) do
					assert(moment > before, id)
					before = moment
				end
			end
		end
	end,
	["pulling never drags anybody past you"] = function()
		assert(Combat.slide(14, 30) == 14 and Combat.slide(14, 10) == 6 and Combat.slide(14, 2) == 0)
		assert(Combat.slide(-12, 2) == -12)
	end,
	["rain lands ahead and keeps its waves, then the clones hunt"] = function()
		local id = "umbral_thousand_shadows"
		assert(#Combat.strikes(id) == 1 and Combat.directHits(id) == 4)
		assert(Combat.lingerTicks(id) == 12 and #Combat.hitTimes(id) == 16)
		assert(not Combat.isLinger(id, 4) and Combat.isLinger(id, 5))
		assert(Combat.hits(id, 0, 0, -28))
		assert(not Combat.hits(id, 0, 0, 10))
	end,
	["every race has one ultimate, on rank 4 of its middle branch, and it only fits its own key"] = function()
		for race in Races do
			local ultimates = {}
			for id, skill in Skills do
				if skill.race == race and SkillTree.isUltimate(id) then
					table.insert(ultimates, id)
				end
			end
			assert(#ultimates == 1, race)
			local id = ultimates[1]
			assert(Skills[id].rank == 4 and Skills[id].path == 2, id)
			assert(SkillTree.fits("X", id) and not SkillTree.fits("Q", id), id)
			local state = SkillTree.new(race)
			SkillTree.max(state, race)
			assert(state.equipped.X == id, race)
			for _, slot in { "Q", "E", "R", "C" } do
				assert(state.equipped[slot] ~= id, race)
			end
			assert(SkillTree.canUseMove(state, Skills[id].moveId :: string, Attacks.weapons[race]), race)
			local ok = SkillTree.equip(state, "Q", id)
			assert(not ok, race)
			ok = SkillTree.equip(state, "X", state.equipped.Q)
			assert(not ok, race)
		end
	end,
	["an ultimate saved on a normal key is moved to its own"] = function()
		local state = SkillTree.new("terran")
		SkillTree.max(state, "terran")
		local ult = state.equipped.X
		state.equipped.X, state.equipped.Q = nil, ult
		assert(SkillTree.moveOn(state, "Q") == nil)
		assert(not SkillTree.canUseMove(state, Skills[ult].moveId :: string, "sword_shield"))
		SkillTree.tidy(state)
		assert(state.equipped.X == ult and state.equipped.Q == nil)
	end,
	["every race has its own kind of support, control or summons"] = function()
		local function has(race, check)
			for _, skill in Skills do
				local move = skill.race == race and skill.moveId and Moves[skill.moveId]
				if move and check(move) then
					return true
				end
			end
			return false
		end
		local function buff(stat)
			return function(move)
				for _, e in move.buffs or {} do
					if e.stat == stat then
						return true
					end
				end
				return false
			end
		end
		assert(has("undra", function(m)
			return m.team and m.heal
		end))
		assert(has("undra", function(m)
			return m.team and m.shield
		end))
		assert(has("melodin", function(m)
			return m.team and m.buffs
		end))
		assert(has("umbral", function(m)
			return m.linger and m.linger.kind == "shadow"
		end))
		assert(has("umbral", function(m)
			return m.linger and m.linger.kind == "smoke"
		end))
		assert(has("umbral", buff("haste")))
		assert(has("zephyrin", function(m)
			return m.linger and m.linger.kind == "tornado"
		end))
		assert(has("noxling", function(m)
			return (m.stack or 1) > 1 and m.curses
		end))
		assert(has("terran", function(m)
			return m.linger and m.linger.kind == "quake"
		end))
		assert(has("terran", function(m)
			return m.shield and m.shield >= 0.3
		end))
		assert(has("forgekin", function(m)
			return m.linger and m.linger.kind == "turret"
		end))
		assert(has("felyn", function(m)
			return m.linger and m.linger.kind == "beast"
		end))
	end,
	["a field splits its damage between the swing and its ticks"] = function()
		local id = "terran_earthquake"
		local move = Moves[id]
		local swing = Combat.damage(id, 100, 0, 0, 1, 1)
		local tick = Combat.damage(id, 100, 0, 0, 1, Combat.directHits(id) + 1)
		local total = swing * Combat.directHits(id) + tick * Combat.lingerTicks(id)
		assert(math.abs(total - move.multiplier * 100) <= 1 + Combat.lingerTicks(id), `{total}`)
		local clones = "umbral_mirror_of_night"
		local one = Combat.damage(clones, 1000, 0, 0, 1, Combat.directHits(clones) + 1)
		local all = one * Combat.lingerTicks(clones) * 2
		assert(math.abs(all - Moves[clones].multiplier * 1000 * 0.85) < 20, `{all}`)
	end,
	["every attack opens by rank 4 and every one of them is improved by masteries above it"] = function()
		for id, skill in Skills do
			if skill.kind == "attack" then
				assert(skill.rank <= 4, id)
				local masteries = 0
				for _, other in Skills do
					if other.improves and table.find(other.improves, skill.moveId :: string) then
						masteries += 1
					end
				end
				assert(masteries >= 4, `{id} has only {masteries} masteries`)
			end
		end
	end,
	["a mastery says what it does"] = function()
		local m = Skills.cindren_edge_mastery_i
		assert(
			m.description == "Ember Cleave, Cinderfall and Blazing Blade deal 10% more damage and are ready 6% sooner.",
			m.description
		)
	end,
	["haste speeds the combo up but leaves skills alone"] = function()
		assert(Combat.pace("blade1", 0.5) == 1.5)
		assert(Combat.pace("cindren_ember_cleave", 0.5) == 1)
		local used = {}
		assert(Combat.begin(used, "blade1", 0, 0, 0, 0.5))
		assert(math.abs(used.busyUntil - Combat.open("blade1") / 1.5) < 1e-6)
	end,
	["unlocking checks race, rank, parents and points"] = function()
		local state = SkillTree.new(RACE)
		local function refused(race, level, id, why)
			local ok, problem = SkillTree.unlock(state, race, level, id)
			assert(not ok and problem == why, `{id}: {problem}`)
		end
		refused(RACE, 50, "nonsense", "unknown skill")
		refused("undra", 50, "cindren_ember_cleave", "wrong race")
		refused(RACE, 1, "cindren_ember_cleave", "not enough points")
		refused(RACE, 150, "cindren_cinderfall", "rank too low")
		state.rank = 2
		refused(RACE, 50, "cindren_cinderfall", "locked")
		buy(state, 5, { "cindren_ember_cleave", "cindren_flarebrand" })
		refused(RACE, 5, "cindren_ember_cleave", "already unlocked")
		refused(RACE, 5, "cindren_hearthguard", "not enough points")
		assert(SkillTree.pointsLeft(state, 5) == 0)
	end,
	["rising takes rank xp, which starts over at every rank"] = function()
		local state = SkillTree.new(RACE)
		local _, problem = SkillTree.rankUp(state, RACE)
		assert(problem == "too little rank xp" and state.rank == 1)
		SkillTree.addRankXp(state, 99)
		SkillTree.addRankXp(state, -50)
		assert(state.rankXp == 99 and not SkillTree.rankUp(state, RACE))
		SkillTree.addRankXp(state, 500)
		assert(state.rankXp == Ranks[2].xp and SkillTree.rankUp(state, RACE))
		assert(state.rank == 2 and state.rankXp == 0 and not SkillTree.rankUp(state, RACE))
		assert(not SkillTree.rankUp(SkillTree.new(""), ""))
		state.rank = #Ranks
		SkillTree.addRankXp(state, 10)
		_, problem = SkillTree.rankUp(state, RACE)
		assert(problem == "highest rank" and state.rankXp == 0)
	end,
	["a race master's quest pays rank xp"] = function()
		local p = Progression.newProfile()
		Race.choose(p, RACE, false)
		local quest = table.clone(Quests.first_blade)
		quest.rankXp = 60
		Quests.test_quest = quest
		p.quests.active.test_quest = quest.count
		local ok = Quest.turnIn(p, "test_quest", quest.npc)
		Quests.test_quest = nil
		assert(ok and p.skills.rankXp == 60)
	end,
	["ranks rise one by one and end in god"] = function()
		for i = 2, #Ranks do
			assert(Ranks[i].xp > Ranks[i - 1].xp, Ranks[i].name)
		end
		assert(SkillTree.title("umbral", #Ranks) == "Umbral God" and SkillTree.title("", 1) == "")
	end,
	["nobody becomes a god without finishing the tree and the trial"] = function()
		local state = playThrough(RACE, 150)
		state.rank, state.felled = #Ranks - 1, {}
		SkillTree.addRankXp(state, 8000)
		state.unlocked.cindren_heart_of_the_first_fire = nil
		local _, problem = SkillTree.rankUp(state, RACE)
		assert(problem == "trial not done")
		for _ = 1, 99 do
			SkillTree.fell(state, "oni")
		end
		assert(not SkillTree.canRankUp(state, RACE))
		SkillTree.fell(state, "oni")
		assert(SkillTree.canRankUp(state, RACE))
		for id, skill in Skills do
			if skill.race == RACE and skill.rank < #Ranks and skill.cost > 0 then
				state.unlocked[id] = nil
				assert(not SkillTree.canRankUp(state, RACE), `{id} was not needed`)
				state.unlocked[id] = true
			end
		end
	end,
	["every race can reach the top and learn its last skill"] = function()
		for race in Races do
			local state = playThrough(race, 150)
			assert(state.rank == #Ranks, race)
			local done = false
			for id, skill in Skills do
				done = done or (skill.race == race and skill.rank == #Ranks and state.unlocked[id] == true)
			end
			assert(done, race)
		end
	end,
	["no finished tree is far stronger than another"] = function()
		for race in Races do
			local state = playThrough(race, 150)
			local function has(stat)
				return SkillTree.bonus(state, stat)
			end
			local crit = 1 + has("critChance") * (0.5 + has("critDamage"))
			local hits = (1 + has("damage") + has("comboDamage") + has("finisher") * 0.4 + has("execute") * 0.3) * crit
			assert(hits > 1.05 and hits < 2, `{race} hits {hits}`)
			local lasts = (1 + has("maxHealth")) / (1 + has("damageTaken"))
			assert(lasts < 2.6 and has("damageTaken") > -0.4, `{race} lasts {lasts}`)
			assert(has("moveSpeed") <= 0.3 and has("lifesteal") < 0.06 and has("critChance") < 0.4, race)
			assert(has("cooldown") > -0.4 and has("stamina") < 0.6, race)
		end
	end,
	["critical, finishing and last swings add up"] = function()
		local has = { damage = 0.1, comboDamage = 0.2, finisher = 0.3, execute = 0.4, skillDamage = 1 }
		local function near(a, b)
			assert(math.abs(a - b) < 1e-9, `{a} is not {b}`)
		end
		near(Combat.hitBonus(has, false, false, 1), 0.3)
		near(Combat.hitBonus(has, false, true, 0.2), 1)
		near(Combat.hitBonus(has, true, true, 1), 1.1)
		near(Combat.critical(0.2, 0.1, 0.19), 1.6)
		near(Combat.critical(0.2, 0.1, 0.2), 1)
		near(Combat.critical(0, 5, 0), 1)
	end,
	["the last skill needs all three paths"] = function()
		local state = at(#Ranks)
		for _, id in Skills.cindren_heart_of_the_first_fire.requires do
			local ok, problem = SkillTree.canUnlock(state, RACE, 150, "cindren_heart_of_the_first_fire")
			assert(not ok and problem == "locked")
			state.unlocked[id] = true
		end
		assert(SkillTree.canUnlock(state, RACE, 150, "cindren_heart_of_the_first_fire"))
	end,
	["half way up forces a choice but the last level does not"] = function()
		local early, total = 0, 0
		for _, skill in Skills do
			if skill.race == RACE then
				total += skill.cost
				early += if skill.rank <= 5 then skill.cost else 0
			end
		end
		assert(early > SkillTree.pointsEarned(25), `{early}`)
		assert(total <= SkillTree.pointsEarned(Progression.MAX_LEVEL))
	end,
	["respec returns every point, clears the bar and keeps the rank"] = function()
		local state = at(2)
		buy(state, 10, { "cindren_ember_cleave", "cindren_cinderfall" })
		assert(SkillTree.equip(state, "Q", "cindren_ember_cleave"))
		SkillTree.respec(state, RACE)
		assert(SkillTree.pointsLeft(state, 10) == 5)
		assert(state.unlocked.cindren_emberblood and not state.unlocked.cindren_ember_cleave)
		assert(next(state.equipped) == nil and state.rank == 2)
	end,
	["only owned active skills go on the bar, once each"] = function()
		local state = SkillTree.new(RACE)
		assert(not SkillTree.equip(state, "Q", "cindren_ember_cleave"))
		assert(not SkillTree.equip(state, "Q", "cindren_emberblood"))
		buy(state, 4, { "cindren_ember_cleave" })
		assert(not SkillTree.equip(state, "Z", "cindren_ember_cleave"))
		assert(SkillTree.equip(state, "Q", "cindren_ember_cleave"))
		assert(SkillTree.equip(state, "C", "cindren_ember_cleave"))
		assert(state.equipped.Q == nil and state.equipped.C == "cindren_ember_cleave")
	end,
	["only the combo is free, skills need owning and equipping"] = function()
		local state = SkillTree.new(RACE)
		assert(SkillTree.canUseMove(state, "blade1", "blade") and SkillTree.canUseMove(state, "blade3", nil))
		for _, id in { "crescent", "voidStep", "starfall", "nonsense" } do
			assert(not SkillTree.canUseMove(state, id, "greatsword"), id)
		end
		buy(state, 4, { "cindren_ember_cleave" })
		SkillTree.equip(state, "Q", "cindren_ember_cleave")
		assert(SkillTree.canUseMove(state, "emberCleave", "greatsword"))
		assert(not SkillTree.canUseMove(state, "emberCleave", "blade"))
		assert(not SkillTree.canUseMove(state, "emberCleave", nil))
		assert(SkillTree.clearSlot(state, "Q") and not SkillTree.clearSlot(state, "Z"))
		assert(not SkillTree.canUseMove(state, "emberCleave", "greatsword"))
	end,
	["every weapon a skill asks for exists"] = function()
		local types = {}
		for _, item in Items do
			if item.weaponType then
				types[item.weaponType] = true
			end
		end
		for id, skill in Skills do
			assert(not skill.weapon or types[skill.weapon], id)
		end
	end,
	["bonuses add up across unlocked skills"] = function()
		local state = at(4)
		assert(SkillTree.bonus(state, "damage") == 0.03)
		buy(
			state,
			12,
			{ "cindren_ember_cleave", "cindren_cinderfall", "cindren_blazing_blade", "cindren_edge_mastery_i" }
		)
		assert(SkillTree.bonus(state, "skillDamage", "emberCleave") == 0.1)
		assert(SkillTree.bonus(state, "skillDamage", "cinderfall") == 0.1)
		assert(SkillTree.bonus(state, "cooldown", "cindren_blazing_blade") == -0.06)
		assert(SkillTree.bonus(state, "skillDamage", "flarebrand") == 0)
		assert(SkillTree.bonus(state, "skillDamage") == 0)
		assert(SkillTree.bonus(state, "maxHealth") == 0)
	end,
	["a new attack lands on the first free key"] = function()
		local state = at(4)
		buy(state, 30, { "cindren_ember_cleave" })
		assert(SkillTree.moveOn(state, "Q") == "emberCleave" and SkillTree.moveOn(state, "E") == nil)
		buy(
			state,
			30,
			{ "cindren_cinderfall", "cindren_blazing_blade", "cindren_edge_mastery_i", "cindren_flarebrand" }
		)
		assert(SkillTree.moveOn(state, "E") == "cinderfall" and SkillTree.moveOn(state, "C") == "flarebrand")
	end,
	["the first point can buy a first attack"] = function()
		local state = SkillTree.new(RACE)
		assert(not SkillTree.moveOn(state, "Q"))
		buy(state, 2, { "cindren_ember_cleave" })
	end,
	["a saved skill that no longer exists is ignored"] = function()
		local state = SkillTree.new(RACE)
		state.unlocked.cindren_removed = true
		assert(SkillTree.pointsSpent(state) == 0 and SkillTree.bonus(state, "damage") == 0.03)
	end,
	["every attack and every mastery also counts for the kit of the race"] = function()
		for id, skill in Skills do
			if skill.kind == "passive" then
				assert(not skill.kit and not skill.trains, id)
				continue
			end
			assert(skill.kit and #skill.kit > 0, id)
			assert((skill.kind == "attack") == (skill.trains ~= nil), id)
			for _, moveId in skill.kit do
				local move = Moves[moveId]
				assert(move.kit == skill.race and move.mana, `{id} {moveId}`)
				assert(string.find(skill.description, move.name, 1, true), `{id} does not name {move.name}`)
			end
		end
		-- no skill of a kit is left without masteries
		for race, kit in KitIndex.kits do
			for _, moveId in kit.slots do
				local masteries = 0
				for _, skill in Skills do
					if skill.kind == "upgrade" and table.find(skill.kit, moveId) then
						masteries += 1
					end
				end
				assert(masteries >= 4, `{race} {moveId} has {masteries}`)
			end
		end
	end,
	["what is learned makes the kit better and only that kit"] = function()
		local state = SkillTree.new("cindren")
		assert(SkillTree.bonus(state, "skillDamage", "cindren_q") == 0)
		state.unlocked.cindren_ember_cleave = true
		assert(math.abs(SkillTree.bonus(state, "skillDamage", "cindren_q") - 0.1) < 1e-9)
		assert(SkillTree.bonus(state, "skillDamage", "cindren_e") == 0)
		assert(SkillTree.bonus(state, "skillDamage", "umbral_q") == 0)
		-- a whole tree helps a lot without making the kit something else
		for race in Races do
			local full = SkillTree.new(race)
			SkillTree.max(full, race)
			for _, moveId in KitIndex.kits[race].slots do
				local more = SkillTree.bonus(full, "skillDamage", moveId)
				local cooler = SkillTree.bonus(full, "cooldown", moveId)
				assert(more > 0.2 and more < 1.2, `{moveId} {more}`)
				assert(cooler <= 0 and cooler > -0.6, `{moveId} {cooler}`)
			end
		end
	end,
}
