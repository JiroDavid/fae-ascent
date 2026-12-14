local Combat = require("../src/shared/Rules/Combat")

return {
	["damage scales with power and weapon"] = function()
		assert(Combat.damage("slash1", 10, 10) == 20)
		assert(Combat.damage("starfall", 10, 12) == 66)
		assert(Combat.damage("nonsense", 10, 10) == 0)
	end,
	["cooldowns are respected"] = function()
		assert(Combat.canUse({}, "crescent", 100))
		assert(not Combat.canUse({ crescent = 99 }, "crescent", 100))
		assert(Combat.canUse({ crescent = 97 }, "crescent", 100))
		assert(not Combat.canUse({}, "nonsense", 100))
	end,
	["only targets in front and in range are hit"] = function()
		assert(Combat.inReach(0, -5, 0, -1, 6))
		assert(not Combat.inReach(0, 5, 0, -1, 6))
		assert(not Combat.inReach(0, -7, 0, -1, 6))
	end,
}
