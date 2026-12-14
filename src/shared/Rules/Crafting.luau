--!strict
local Recipes = require("../Data/Recipes")
local Inventory = require("./Inventory")
local Progression = require("./Progression")

local Crafting = {}

function Crafting.craft(p: Progression.Profile, recipeId: string): (boolean, string?)
	local recipe = Recipes[recipeId]
	if not recipe then
		return false, "unknown recipe"
	end
	if p.weapon.id == "" or p.weapon.upgrade ~= recipe.upgradeFrom then
		return false, "wrong weapon"
	end
	if p.coins < recipe.coins then
		return false, "not enough coins"
	end
	for item, n in recipe.cost do
		if Inventory.count(p, item) < n then
			return false, "missing materials"
		end
	end
	for item, n in recipe.cost do
		Inventory.remove(p, item, n)
	end
	p.coins -= recipe.coins
	p.weapon.upgrade += 1
	return true
end

return Crafting
