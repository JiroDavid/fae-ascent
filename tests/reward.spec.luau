local Progression = require("../src/shared/Rules/Progression")
local Inventory = require("../src/shared/Rules/Inventory")
local Quest = require("../src/shared/Rules/Quest")
local Combat = require("../src/shared/Rules/Combat")
local Reward = require("../src/shared/Rules/Reward")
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
}
