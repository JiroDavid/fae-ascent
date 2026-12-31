-- the faults the reviewers found in the boss rules of 2026-12-31
local BossFights = require("../src/shared/Data/BossFights")
local Moves = require("../src/shared/Data/Moves")
local Combat = require("../src/shared/Rules/Combat")
local Enemy = require("../src/shared/Rules/Enemy")
local Finisher = require("../src/shared/Rules/Finisher")
local Loadout = require("../src/shared/Rules/Loadout")
local Progression = require("../src/shared/Rules/Progression")
local SkillTree = require("../src/shared/Rules/SkillTree")
local Sim = require("../tools/boss_sim")
local fs = require("@lune/fs")

local function hesta(): Enemy.Brain
	local b = Enemy.new("hesta", 1, 0, 0, 0)
	b.state = "chase"
	return b
end

local function down(b: Enemy.Brain, who: string, now: number)
	for i = 1, Enemy.PARRIES do
		Enemy.parried(b, who, now - Enemy.PARRIES + i)
	end
end

local function source(path: string): string
	return (string.gsub(fs.readFile(path), "\r\n", "\n"))
end

return {
	["a phase waits until the knockdown has run out"] = function()
		local b = hesta()
		assert(Enemy.mayChange(b))
		down(b, "a", 10)
		assert(b.state == "kneel" and not Enemy.mayChange(b))
		assert(Enemy.reserve(b, "a", 2, 11) and not Enemy.mayChange(b))
		assert(Enemy.release(b, "a", 13) and not Enemy.mayChange(b), "still on the floor")
		local server = source("src/server/Services/MobService.luau")
		assert(string.find(server, "local free = Enemy.mayChange(b)", 1, true))
		-- and the finisher is not stopped at the threshold
		assert(string.find(server, "if mob.fight and b.holder ~= player then", 1, true))
	end,

	["a blow on a hand of the Toll is warded as one on the bell"] = function()
		local server = source("src/server/Services/MobService.luau")
		assert(string.find(server, "mobs[if hand then hand.state.boss else model]", 1, true))
	end,

	["whatever a kit's swing takes, clicking on is turned aside"] = function()
		local kits = require("../src/shared/Data/KitIndex")
		for _, list in { kits.kits, kits.extra } do
			for name, kit in list do
				local gap = Combat.rhythm(kit.combo)
				local b, at, warded = hesta(), 0, false
				-- every swing as soon as it opens, its blow counted
				for i = 1, 12 do
					local id = kit.combo[(i - 1) % #kit.combo + 1]
					local blow = at + Moves[id].hit / Combat.pace(id)
					warded = warded or Enemy.wards(b, "a", 0, -5, blow, gap)
					at += Combat.open(id) / Combat.pace(id)
				end
				assert(warded, `{name}: never warded`)
			end
		end
	end,

	["a slow weapon is warded too, and counts afresh after the ward"] = function()
		local b, rhythm = hesta(), 2
		local apart = rhythm
		for i = 1, Enemy.SPAM - 1 do
			assert(not Enemy.wards(b, "a", 0, -5, i * apart, rhythm), `blow {i}`)
		end
		local at = Enemy.SPAM * apart
		assert(Enemy.wards(b, "a", 0, -5, at, rhythm))
		assert(Enemy.wards(b, "a", 0, -5, at + apart, rhythm), "the ward lasts to its next swing")
		for i = 1, Enemy.SPAM - 1 do
			assert(not Enemy.wards(b, "a", 0, -5, at + apart * (i + 1), rhythm), `after the ward, blow {i}`)
		end
		assert(Enemy.wards(b, "a", 0, -5, at + apart * (Enemy.SPAM + 1), rhythm))
		-- a quick weapon keeps the gap it had
		local c = hesta()
		for i = 1, 12 do
			assert(not Enemy.wards(c, "a", 0, -5, i * (Enemy.SPAM_GAP + 0.05), 0.4))
		end
	end,

	["another weapon brings no second set of cooldowns"] = function()
		local skills = SkillTree.new("cindren")
		local own = Loadout.kit("cindren", "training_greatsword") :: any
		local other = Loadout.kit("cindren", "training_spear") :: any
		assert(own and other and own.slots.Q ~= other.slots.Q)
		assert(Loadout.key("cindren", "training_greatsword", skills, own.slots.Q) == "Q")
		assert(Loadout.key("cindren", "training_spear", skills, other.slots.Q) == "Q")
		assert(Loadout.key("cindren", "training_spear", skills, other.combo[1]) == nil)
		local used: { [string]: number } = {}
		local cool = Moves[own.slots.Q].cooldown
		assert(Combat.begin(used, own.slots.Q, 100, 0, 0, 0, 1, "Q"))
		assert(not Combat.begin(used, other.slots.Q, 100 + cool - 0.5, 0, 0, 0, 1, "Q"), "same key")
		assert(Combat.begin(used, other.slots.Q, 100 + cool + 0.1, 0, 0, 0, 1, "Q"))
		local server = source("src/server/Services/CombatService.luau")
		assert(string.find(server, "JITTER, haste, speed, key)", 1, true))
	end,

	["what was hunted keeps its pin when its weapon is renamed"] = function()
		local p = Progression.newProfile()
		p.version = 8
		p.book.pin = "iron_daggers"
		p.book.found = { fae_lute = true }
		Progression.migrate(p)
		assert(p.book.pin == "iron_katana", p.book.pin)
		assert(p.book.found.fae_fan and not p.book.found.fae_lute)
	end,

	["a finisher wants a part in the fight, and the one who broke it has it first"] = function()
		local b = hesta()
		Enemy.parried(b, "helper", 1)
		Enemy.unstreak(b, "helper")
		down(b, "a", 10)
		assert(Enemy.canFinish(b, "a", 10, 0))
		assert(not Enemy.canFinish(b, "watcher", 30, 0), "did nothing")
		assert(not Enemy.canFinish(b, "watcher", 30, Enemy.PART / 2))
		assert(Enemy.canFinish(b, "helper", 30, 0), "a parry counts")
		assert(not Enemy.canFinish(b, "helper", 10 + Enemy.FIRST - 0.1, 0.5))
		assert(Enemy.canFinish(b, "hitter", 10 + Enemy.FIRST, Enemy.PART))
		local beaten = hesta()
		down(beaten, "a", 10)
		Enemy.beat(beaten, 10.5)
		assert(Enemy.canFinish(beaten, "hitter", 11, 0.5), "a kill has no first right")
	end,

	["E has a side all round, and lets the ability through without one"] = function()
		local ways = Finisher.ways(0, 0)
		for degrees = 0, 330, 30 do
			local found = false
			for _, way in ways do
				found = found or math.abs((way - math.rad(degrees) + math.pi) % (2 * math.pi) - math.pi) < 0.01
			end
			assert(found, `nothing at {degrees}`)
		end
		local client = source("src/client/Finishers.luau")
		assert(string.find(client, "shut[model] = os.clock() + SHUT", 1, true))
	end,

	["a second wind is what a row says, none without one"] = function()
		assert(require("../src/shared/Rules/BossFight").WIND == 0)
		assert(Sim.row("thorn_golem").wind and BossFights.aurel.wind)
	end,

	["the finisher's share does not skip a phase"] = function()
		for kind, row in BossFights do
			for n = 2, #row.phases - 1 do
				assert(row.phases[n].from - row.phases[n + 1].from > Finisher.BOSS, kind)
			end
		end
	end,
}
