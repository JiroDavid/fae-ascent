local Progression = require("../src/shared/Rules/Progression")

return {
	["new account: one character, two slots, ten spins"] = function()
		local a = Progression.newAccount()
		assert(#a.slots == 1 and a.active == 1 and a.slotLimit == 2 and a.spins == 10 and a.gems == 0)
	end,
	["three slimes reach level 2"] = function()
		local p = Progression.newProfile()
		assert(Progression.addXp(p, 60) == 1 and p.level == 2 and p.xp == 0)
	end,
	["big xp crosses several levels"] = function()
		local p = Progression.newProfile()
		assert(Progression.addXp(p, 60 + 169) == 2 and p.level == 3)
	end,
	["level never passes 150"] = function()
		local p = Progression.newProfile()
		p.level = 150
		assert(Progression.addXp(p, 1e9) == 0 and p.level == 150)
	end,
	["negative and broken xp ignored"] = function()
		local p = Progression.newProfile()
		assert(Progression.addXp(p, -5) == 0 and Progression.addXp(p, 0 / 0) == 0 and p.xp == 0)
	end,
	["stats grow with level"] = function()
		local s = Progression.stats(3)
		assert(s.maxHealth == 120 and s.power == 14)
	end,
}
