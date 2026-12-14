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
	["any move locks the others for most of its animation"] = function()
		local used = {}
		assert(Combat.begin(used, "slash1", 100))
		assert(not Combat.begin(used, "slash2", 100.05))
		assert(Combat.begin(used, "slash2", 100.33))
		assert(not Combat.begin(used, "nonsense", 200))
		assert(Combat.begin(used, "crescent", 200))
		assert(not Combat.begin(used, "crescent", 201))
	end,
	["void step covers the whole dash from where it started"] = function()
		assert(Combat.hits("voidStep", 0, 0, -26))
		assert(not Combat.hits("voidStep", 0, 0, 12))
		assert(not Combat.hits("voidStep", 9, 0, -10))
	end,
	["melee cannot reach far above or below"] = function()
		assert(Combat.hits("slash1", 0, 0, -5))
		assert(not Combat.hits("slash1", 0, -20, -5))
		assert(not Combat.hits("crescent", 0, -20, -5))
		assert(not Combat.hits("voidStep", 0, -20, -5))
		assert(not Combat.hits("starfall", 0, -20, 0))
	end,
	["enemies go for the closest player"] = function()
		assert(Combat.nearest(0, 0, { { 12, 0 } }, 9) == nil)
		assert(Combat.nearest(0, 0, { { 8, 0 } }, 9) == 1)
		assert(Combat.nearest(0, 0, { { 10, 0 }, { 0, -3 }, { 5, 5 } }) == 2)
		assert(Combat.nearest(0, 0, {}) == nil)
	end,
}
