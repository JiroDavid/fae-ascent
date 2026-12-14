local Progression = require("../src/shared/Rules/Progression")
local Inventory = require("../src/shared/Rules/Inventory")

return {
	["cannot remove more than held"] = function()
		local p = Progression.newProfile()
		Inventory.add(p, "carrot", 1)
		assert(not Inventory.remove(p, "carrot", 2) and Inventory.count(p, "carrot") == 1)
	end,
	["unknown item and bad count refused"] = function()
		local p = Progression.newProfile()
		assert(
			not Inventory.add(p, "nope", 1)
				and not Inventory.add(p, "carrot", -1)
				and not Inventory.add(p, "carrot", 1.5)
		)
	end,
	["removing the last one clears the entry"] = function()
		local p = Progression.newProfile()
		Inventory.add(p, "carrot", 2)
		assert(Inventory.remove(p, "carrot", 2) and p.inventory.carrot == nil)
	end,
}
