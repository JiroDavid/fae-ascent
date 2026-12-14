local Progression = require("../src/shared/Rules/Progression")
local Tips = require("../src/shared/Rules/Tips")

return {
	["tips follow what the player is doing"] = function()
		local p = Progression.newProfile()
		assert(string.find(Tips.current(p) or "", "Pip", 1, true))
		p.weapon.id = "starter_sword"
		p.quests.active.first_blade = 0
		assert(string.find(Tips.current(p) or "", "attack", 1, true))
		p.quests.active.first_blade = 3
		assert(Tips.current(p) == nil)
		p.quests.active = { earn_supper = 0 }
		assert(string.find(Tips.current(p) or "", "Hold", 1, true))
	end,
}
