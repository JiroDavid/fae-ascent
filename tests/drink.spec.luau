local Drink = require("../src/shared/Rules/Drink")
local Drinks = require("../src/shared/Data/Drinks")
local Progression = require("../src/shared/Rules/Progression")

return {
	["a menu offers only the drinks it names, in order"] = function()
		local o = Drink.offers("Ember Ale, Hot Broth, coal-stout , Ember Ale", "Forge")
		assert(#o == 2 and o[1] == "ember_ale" and o[2] == "coal_stout")
	end,
	["a menu with no drinks falls back to the homeland's cheapest"] = function()
		local o = Drink.offers("Acorn Bread, Mossberry Tart", "Elder")
		assert(#o == Drink.MAX_OFFERS)
		for _, id in o do
			assert(Drinks[id].homeland == "Elder")
		end
		assert(Drinks[o[1]].price <= Drinks[o[#o]].price)
	end,
	["no menu and no homeland offers nothing"] = function()
		assert(#Drink.offers(nil, nil) == 0)
	end,
	["offers are capped"] = function()
		local o = Drink.offers("Ember Ale, Coal-stout, Ironroot Mead, Harbour Grog, Crater Stout, Smoked Mead", "Forge")
		assert(#o == Drink.MAX_OFFERS)
	end,
	["a good purchase is allowed and paid"] = function()
		local p = Progression.newProfile()
		p.coins = 10
		local offers = { "ember_ale" }
		assert(Drink.refuse(p.coins, "ember_ale", offers, 4, 100, nil) == nil)
		assert(Drink.pay(p, "ember_ale") and p.coins == 10 - Drinks.ember_ale.price)
	end,
	["a drink not offered at this counter is refused"] = function()
		assert(Drink.refuse(50, "moon_sake", { "ember_ale" }, 4, 100, nil) == "unknown")
		assert(Drink.refuse(50, "free_gold", { "free_gold" }, 4, 100, nil) == "unknown")
		assert(Drink.refuse(50, 42, { "ember_ale" }, 4, 100, nil) == "unknown")
	end,
	["too far from the counter is refused"] = function()
		assert(Drink.refuse(50, "ember_ale", { "ember_ale" }, Drink.REACH + 0.5, 100, nil) == "far")
		assert(Drink.refuse(50, "ember_ale", { "ember_ale" }, 0 / 0, 100, nil) == "far")
	end,
	["a second drink inside the cooldown is refused"] = function()
		assert(Drink.refuse(50, "ember_ale", { "ember_ale" }, 4, 101, 100) == "cooldown")
		assert(Drink.refuse(50, "ember_ale", { "ember_ale" }, 4, 100 + Drink.COOLDOWN, 100) == nil)
	end,
	["not enough coins is refused and nothing is taken"] = function()
		local p = Progression.newProfile()
		p.coins = Drinks.ember_ale.price - 1
		assert(Drink.refuse(p.coins, "ember_ale", { "ember_ale" }, 4, 100, nil) == "coins")
		assert(not Drink.pay(p, "ember_ale") and p.coins == Drinks.ember_ale.price - 1)
	end,
	["every drink is cheap, heals a little and has flavour text"] = function()
		for id, row in Drinks do
			assert(row.price >= 1 and row.price <= 10, id)
			assert(row.heal >= 0 and row.heal <= 15, id)
			assert(#row.text > 0 and not string.find(row.text, "\u{2014}"), id)
			assert(Drink.MESSAGES ~= nil)
		end
	end,
}
