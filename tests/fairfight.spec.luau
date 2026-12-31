-- the lab's "Fair fight": the profile it builds is the player the simulators fight with (tools/boss_sim.luau)
local Balance = require("../src/shared/Rules/Balance")
local FairFight = require("../src/shared/Rules/FairFight")
local Loadout = require("../src/shared/Rules/Loadout")
local Progression = require("../src/shared/Rules/Progression")
local SkillTree = require("../src/shared/Rules/SkillTree")
local Stats = require("../src/shared/Rules/Stats")
local Sim = require("../tools/boss_sim")

local function close(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

local function lab(): Progression.Profile
	local p = Progression.newProfile()
	Progression.setRace(p, "cindren")
	p.level = Progression.MAX_LEVEL
	SkillTree.max(p.skills, p.race)
	p.inventory = { pier_stew = 99, mint_salve = 99, celestial_coat = 99 }
	p.book.worn = "something"
	return p
end

return {
	["health, guard and damage are those of the simulated player"] = function()
		for kind in Balance.TARGETS do
			local p = lab()
			FairFight.apply(p, kind)
			local want, got = Sim.player(kind), Stats.of(p)
			assert(got.maxHealth == want.health, `{kind}: health {got.maxHealth}, not {want.health}`)
			assert(close(-got.guard, want.guard), `{kind}: guard {-got.guard}`)
			assert(FairFight.attack(kind) == want.attack, `{kind}: attack`)
			local level = Balance.TARGETS[kind].level
			assert(close(got.power, Stats.power(level, (level - 1) / 3)), `{kind}: power`)
			assert(Stats.pointsLeft(p) >= 0, `{kind}: points`)
		end
	end,
	["no passives beyond the race's own, every attack stays, few salves"] = function()
		local p = lab()
		FairFight.apply(p, "hesta")
		local fresh = SkillTree.new("cindren")
		for _, stat in { "maxHealth", "damageTaken", "damage", "critChance", "lifesteal" } do
			local got, want = SkillTree.bonus(p.skills, stat :: any), SkillTree.bonus(fresh, stat :: any)
			assert(got == want, `{stat}: {got}, not {want}`)
		end
		for _, id in p.skills.equipped do
			assert(p.skills.unlocked[id], `{id} is gone`)
		end
		assert(p.book.worn == "" and p.inventory.pier_stew == nil and p.inventory.mint_salve == FairFight.SALVES)
	end,
	["what it overwrote comes back"] = function()
		local p = lab()
		local kept = FairFight.keep(p)
		FairFight.apply(p, "aurel")
		FairFight.apply(p, "slime")
		FairFight.restore(p, kept)
		assert(p.inventory.pier_stew == 99 and p.inventory.mint_salve == 99)
		assert(p.book.worn == "something" and p.armour == "" and p.attributes.strength == 0)
	end,
	["the lab may open every key at any level"] = function()
		assert(not Loadout.open("X", 1))
		Loadout.everything = true
		local open = Loadout.open("X", 1)
		Loadout.everything = false
		assert(open)
	end,
}
