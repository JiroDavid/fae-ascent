local Progression = require("../src/shared/Rules/Progression")
local Inventory = require("../src/shared/Rules/Inventory")
local Crafting = require("../src/shared/Rules/Crafting")

return {
	["craft needs materials and takes them once"] = function()
		local p = Progression.newProfile()
		p.weapon.id = "training_greatsword"
		p.coins = 10
		assert(not Crafting.craft(p, "sword_upgrade_1") and p.coins == 10)
		Inventory.add(p, "slime_gel", 3)
		assert(Crafting.craft(p, "sword_upgrade_1") and p.coins == 0 and p.weapon.upgrade == 1)
		assert(Inventory.count(p, "slime_gel") == 0)
		assert(not Crafting.craft(p, "sword_upgrade_1"))
	end,
	["no sword, no coins or unknown recipe refused"] = function()
		local p = Progression.newProfile()
		Inventory.add(p, "slime_gel", 3)
		p.coins = 10
		assert(not Crafting.craft(p, "sword_upgrade_1"))
		p.weapon.id = "training_greatsword"
		p.coins = 9
		assert(not Crafting.craft(p, "sword_upgrade_1") and Inventory.count(p, "slime_gel") == 3)
		assert(not Crafting.craft(p, "nonsense"))
	end,
}
