--!strict
-- eating and drinking out of the bag
local Items = require("../Data/Items")
local Boon = require("./Boon")
local Inventory = require("./Inventory")
local Progression = require("./Progression")

local Meal = {}

-- seconds until the next one, the same for all of them
Meal.COOLDOWN = 8

-- the shares of health and mana it gives back, or nil and why not. health and mana are the shares left now, so nothing
-- is eaten for nothing
function Meal.eat(
	p: Progression.Profile,
	id: string,
	now: number,
	last: number?,
	health: number,
	mana: number
): ({ health: number, mana: number }?, string?)
	local item = Items[id]
	if not item or item.kind ~= "food" then
		return nil, "not food"
	end
	if last and now - last < Meal.COOLDOWN then
		return nil, "too soon"
	end
	if item.boon then
		if Inventory.count(p, id) < 1 then
			return nil, "not owned"
		elseif not Boon.take(p, item.boon) then
			return nil, "not needed"
		end
		Inventory.remove(p, id, 1)
		return { health = 0, mana = 0 }, nil
	end
	local heals, fills = (item.heal or 0) > 0 and health < 1, (item.mana or 0) > 0 and mana < 1
	if not heals and not fills then
		return nil, "not needed"
	end
	if not Inventory.remove(p, id, 1) then
		return nil, "not owned"
	end
	return { health = item.heal or 0, mana = item.mana or 0 }, nil
end

return Meal
