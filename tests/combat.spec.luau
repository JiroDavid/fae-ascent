local Combat = require("../src/shared/Rules/Combat")

return {
	["damage scales with power and weapon"] = function()
		assert(Combat.damage("blade1", 10, 10) == 21)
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
		assert(Combat.begin(used, "blade1", 100))
		assert(not Combat.begin(used, "blade2", 100.05))
		assert(Combat.begin(used, "blade2", 100.4))
		assert(not Combat.begin(used, "nonsense", 200))
		assert(Combat.begin(used, "crescent", 200))
		assert(not Combat.begin(used, "crescent", 201))
	end,
	["a rush covers the whole dash from where it started"] = function()
		assert(Combat.hits("umbral_blackglass_rush", 0, 0, -24))
		assert(not Combat.hits("umbral_blackglass_rush", 0, 0, 12))
		assert(not Combat.hits("umbral_blackglass_rush", 9, 0, -10))
	end,
	["melee cannot reach far above or below"] = function()
		assert(Combat.hits("blade1", 0, 0, -5))
		assert(not Combat.hits("blade1", 0, -20, -5))
		assert(not Combat.hits("crescent", 0, -20, -5))
		assert(not Combat.hits("umbral_blackglass_rush", 0, -20, -5))
		assert(not Combat.hits("starfall", 0, -20, 0))
	end,
	["each hit shape covers the right ground"] = function()
		assert(Combat.hits("flarebrand", 0, 0, -25) and not Combat.hits("flarebrand", 6, 0, -10))
		assert(not Combat.hits("flarebrand", 0, 0, 1))
		assert(Combat.hits("cinderfall", 0, 0, 15) and not Combat.hits("cinderfall", 12, 0, 12))
		assert(Combat.hits("emberCleave", 9, 0, -9) and not Combat.hits("emberCleave", 0, 0, 3))
	end,
	["bonuses change damage, cooldown and mana"] = function()
		assert(Combat.damage("blade1", 50, 50, 0.06) == 116)
		assert(not Combat.canUse({ cinderfall = 100 }, "cinderfall", 111.5))
		assert(Combat.canUse({ cinderfall = 100 }, "cinderfall", 111.5, -0.08))
		assert(math.abs(Combat.regen(0, 1, 100, 0.1) - 6.6) < 1e-9 and Combat.regen(99, 1, 100, 0.1) == 100)
		assert(Combat.isSkill("crescent") and not Combat.isSkill("blade1") and not Combat.isSkill("nonsense"))
	end,
	["burns tick once a second and bonuses stretch them"] = function()
		local ticks = Combat.burn("flarebrand", 50, 50, 0, 0)
		assert(#ticks == 4 and ticks[1] == 15)
		local longer = Combat.burn("flarebrand", 50, 50, 0.25, 0.25)
		assert(#longer == 5 and longer[5] == 19)
		assert(Combat.burn("emberCleave", 1, 1, 0, 0)[1] == 1)
		assert(#Combat.burn("blade1", 50, 50, 0, 0) == 0 and #Combat.burn("nonsense", 50, 50, 0, 0) == 0)
	end,
	["extra reach makes every shape bigger"] = function()
		assert(not Combat.hits("emberCleave", 0, 0, -15) and Combat.hits("emberCleave", 0, 0, -15, 0.2))
		assert(not Combat.hits("flarebrand", 0, 0, -30) and Combat.hits("flarebrand", 0, 0, -30, 0.2))
		assert(not Combat.hits("cinderfall", 0, 0, 19) and Combat.hits("cinderfall", 0, 0, 19, 0.25))
	end,
	["enemies go for the closest player"] = function()
		assert(Combat.nearest(0, 0, { { 12, 0 } }, 9) == nil)
		assert(Combat.nearest(0, 0, { { 8, 0 } }, 9) == 1)
		assert(Combat.nearest(0, 0, { { 10, 0 }, { 0, -3 }, { 5, 5 } }) == 2)
		assert(Combat.nearest(0, 0, {}) == nil)
	end,
}
