local Progression = require("../src/shared/Rules/Progression")
local Inventory = require("../src/shared/Rules/Inventory")
local Quest = require("../src/shared/Rules/Quest")
local Combat = require("../src/shared/Rules/Combat")
local Reward = require("../src/shared/Rules/Reward")
local Camp = require("../src/shared/Rules/Camp")
local Ferry = require("../src/shared/Rules/Ferry")
local Look = require("../src/shared/Rules/Look")
local Map = require("../src/shared/Data/MapLayout")
local Mobs = require("../src/shared/Data/Mobs")
local Race = require("../src/shared/Rules/Race")
local Rank = require("../src/shared/Rules/Rank")
local SkillTree = require("../src/shared/Rules/SkillTree")
local Tally = require("../src/shared/Rules/Tally")
local RateLimit = require("../src/shared/Rules/RateLimit")

return {
	["everyone who dealt damage is credited"] = function()
		local credited = Combat.credit({ [1] = 40, [2] = 1, [3] = 0 })
		table.sort(credited)
		assert(#credited == 2 and credited[1] == 1 and credited[2] == 2)
	end,
	["a kill pays xp, coins, drop and quest progress"] = function()
		local p = Progression.newProfile()
		Quest.accept(p, "first_blade")
		assert(Reward.kill(p, "slime") == 0)
		assert(p.xp == 20 and p.coins == 5 and Inventory.count(p, "slime_gel") == 1)
		assert(p.quests.active.first_blade == 1)
		Reward.kill(p, "slime")
		assert(Reward.kill(p, "slime") == 1 and p.level == 2)
	end,
	["unknown mob pays nothing"] = function()
		local p = Progression.newProfile()
		assert(Reward.kill(p, "dragon") == 0 and p.coins == 0 and p.xp == 0)
	end,
	["sixth request inside a second is refused"] = function()
		local times = {}
		for i = 1, 5 do
			assert(RateLimit.allow(times, 10 + i * 0.01, 5, 1))
		end
		assert(not RateLimit.allow(times, 10.5, 5, 1))
		assert(RateLimit.allow(times, 11.2, 5, 1))
	end,
	["one tap is not paid, a tenth of the work is"] = function()
		local health = Mobs.oni.health
		local paid = Reward.credit({ [1] = health, [2] = health * 0.1, [3] = health * 0.09, [4] = 0 }, "oni")
		assert(#paid == 2 and paid[1] == 1 and paid[2] == 2)
		assert(#Reward.credit({ [1] = 1e9 }, "dragon") == 0)
	end,
	["what falls follows the dice"] = function()
		local p = Progression.newProfile()
		local _, fallen = Reward.kill(p, "wolf", function()
			return 0
		end)
		assert(fallen.wolf_pelt == 1 and Inventory.count(p, "wolf_pelt") == 1)
		_, fallen = Reward.kill(p, "wolf", function()
			return 0.99
		end)
		assert(next(fallen) == nil and Inventory.count(p, "wolf_pelt") == 1)
	end,
	["rank xp comes from skills that land, enemies and quests, and carries a race up"] = function()
		local p = Progression.newProfile()
		Race.choose(p, "cindren", false)
		assert(Rank.use(p, "cindren_q") == 1 and Rank.use(p, "cindren_x") == 4)
		assert(Rank.use(p, "cindren_m1_1") == 0 and Rank.use(p, "umbral_q") == 0 and Rank.use(p, "nonsense") == 0)
		assert(p.skills.rankXp == 5)
		Reward.kill(p, "oni")
		assert(p.skills.rankXp == 9)
		for _ = 1, 40 do
			Reward.kill(p, "oni")
		end
		-- it waits at the next rank until somebody rises
		assert(p.skills.rankXp == 100 and SkillTree.rankUp(p.skills, "cindren") and p.skills.rank == 2)
	end,
	["the first steps count once in a lifetime, sums are sent once"] = function()
		local seen, sums = {}, {}
		assert(Tally.first(seen, "step join") and not Tally.first(seen, "step join") and Tally.first(seen, "step x"))
		Tally.add(sums, "slime", 5)
		Tally.add(sums, "slime", 5)
		Tally.add(sums, "oni", 15)
		local out = Tally.drain(sums)
		assert(out.slime.amount == 10 and out.slime.times == 2 and out.oni.amount == 15)
		assert(next(sums) == nil and next(Tally.drain(sums)) == nil)
	end,
	["whoever falls wakes up on the same island"] = function()
		assert(Camp.nearest(Map.areas.meadow.x, Map.areas.meadow.z).id == "guide")
		for _, field in { "woods", "ridge", "cloister", "hollow", "court" } do
			local area = Map.areas[field]
			local camp = Camp.nearest(area.x, area.z)
			assert(camp.id == "flight_master" or camp.id == "elf_elder", field)
			-- nobody runs for a minute after every fall
			assert(math.sqrt((camp.x - area.x) ^ 2 + (camp.z - area.z) ^ 2) < 1700, field)
		end
		-- the ferry counts on it: camp and dock are on the same island from everywhere
		for _, dock in Map.docks do
			local camp = Camp.nearest(dock.x, dock.z)
			assert(Ferry.nearest(camp.x, camp.z).island == dock.island, dock.id)
		end
		assert(Camp.nearest(Map.areas.quarry.x, Map.areas.quarry.z).id == "brannoc")
		assert(Camp.nearest(Map.areas.lake.x, Map.areas.lake.z).id == "ondo")
	end,
	["the look is saved by name and survives a changed list"] = function()
		local p = Progression.newProfile()
		assert(Look.index(p, "Outfit") == 1 and Look.index(p, "Hair") == 1)
		assert(Look.choose(p, "Outfit", 3) and Look.choose(p, "Hair", 2))
		assert(p.look.outfit == "Fallen Demon" and Look.index(p, "Outfit") == 3 and Look.index(p, "Hair") == 2)
		for _, bad in { 0, 99, 1.5, 0 / 0, "2", {} } do
			assert(not Look.choose(p, "Outfit", bad))
		end
		assert(not Look.choose(p, "Shoes", 1) and not Look.choose(p, nil, 1))
		p.look.outfit = "gone"
		assert(Look.index(p, "Outfit") == 1)
	end,
}
