--!strict
local Items = require("../Data/Items")
local Recipes = require("../Data/Recipes")
local Gear = require("./Gear")
local Inventory = require("./Inventory")
local Progression = require("./Progression")
local Weapon = require("./Weapon")

local Crafting = {}

-- only one of each weapon, each suit of armour and each keepsake fits a character
local SINGLE = { armour = true, outfit = true, belt = true, temper = true } :: { [string]: boolean }
function Crafting.single(id: string): boolean
	local item = Items[id]
	return item ~= nil and SINGLE[item.kind] == true
end

function Crafting.owned(p: Progression.Profile, id: string): boolean
	local item = Items[id]
	if not item then
		return false
	end
	return if item.kind == "weapon" then Weapon.owns(p, id) else Crafting.single(id) and Inventory.count(p, id) > 0
end

-- an upgrade needs the steps below it first: the one that is next for the weapon in hand
function Crafting.nextStep(p: Progression.Profile, recipeId: string): string
	local from = Recipes[recipeId].upgradeFrom
	if not from or p.weapon.upgrade >= from then
		return recipeId
	end
	return (string.gsub(recipeId, "%d+$", tostring(p.weapon.upgrade + 1)))
end

-- nil when it can be made now, else why not
function Crafting.refuse(p: Progression.Profile, recipeId: string): string?
	local recipe = Recipes[recipeId]
	if not recipe then
		return "unknown recipe"
	end
	if recipe.makes and Gear.hidden(recipe.makes) then
		return "unknown recipe"
	end
	if recipe.makes then
		if Crafting.owned(p, recipe.makes) then
			return "already owned"
		elseif not Weapon.canUse(p.race, recipe.makes) then
			return "not for your race"
		end
	elseif p.weapon.id == "" or p.weapon.upgrade ~= recipe.upgradeFrom then
		return "wrong weapon"
	end
	if p.coins < recipe.coins then
		return "not enough coins"
	end
	for item, n in recipe.cost do
		if Inventory.count(p, item) < n then
			return "missing materials"
		end
	end
	return nil
end

function Crafting.craft(p: Progression.Profile, recipeId: string): (boolean, string?)
	local problem = Crafting.refuse(p, recipeId)
	if problem then
		return false, problem
	end
	local recipe = Recipes[recipeId]
	for item, n in recipe.cost do
		Inventory.remove(p, item, n)
	end
	p.coins -= recipe.coins
	local made = recipe.makes
	if not made then
		p.weapon.upgrade += 1
	elseif Items[made].kind == "weapon" then
		Weapon.give(p, made)
	else
		Inventory.add(p, made, 1)
	end
	return true
end

return Crafting
