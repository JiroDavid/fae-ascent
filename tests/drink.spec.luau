local Drink = require("../src/shared/Rules/Drink")
local Drinks = require("../src/shared/Data/Drinks")
local Progression = require("../src/shared/Rules/Progression")

return {
	["a menu offers only the consumables it names, in order"] = function()
		local o = Drink.offers("Ember Ale, Whetstone, coal-stout , Ember Ale", "Forge")
		assert(#o == 2 and o[1] == "ember_ale" and o[2] == "coal_stout")
	end,
	["a menu with nothing sold falls back to the homeland's cheapest drinks"] = function()
		local o = Drink.offers("Charms, Whetstone", "Elder")
		assert(#o == Drink.MAX_OFFERS)
		for _, id in o do
			assert(Drinks[id].homeland == "Elder" and Drinks[id].kind == "drink")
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
	["a bakery menu offers its food beside its drinks"] = function()
		local o = Drink.offers("Honeybark Cider, Sunleaf Tea, Acorn Bread, Mossberry Tart", "Elder")
		assert(#o == 4 and o[3] == "acorn_bread" and o[4] == "mossberry_tart")
		assert(Drink.actionText(o) == "Buy food or drink")
		assert(Drink.actionText({ "acorn_bread" }) == "Buy food")
		assert(Drink.actionText({ "ember_ale" }) == "Buy a drink")
	end,
	["food goes through the same checks and payment as a drink"] = function()
		local p = Progression.newProfile()
		p.coins = 20
		local offers = { "rice_cakes" }
		assert(Drink.refuse(p.coins, "rice_cakes", offers, 4, 100, nil) == nil)
		assert(Drink.refuse(p.coins, "rice_cakes", offers, 4, 101, 100) == "cooldown")
		assert(Drink.refuse(p.coins, "miso_soup", offers, 4, 100, nil) == "unknown")
		assert(Drink.refuse(2, "rice_cakes", offers, 4, 100, nil) == "coins")
		assert(Drink.pay(p, "rice_cakes") and p.coins == 20 - Drinks.rice_cakes.price)
	end,
	["every homeland sells some food and some drink"] = function()
		for _, h in { "Forge", "Elder", "Moon" } do
			local food, drink = 0, 0
			for _, row in Drinks do
				if row.homeland == h then
					if row.kind == "food" then
						food += 1
					else
						drink += 1
					end
				end
			end
			assert(food >= 3 and drink >= 3, h)
		end
	end,
	["every consumable is cheap, heals a little and has flavour text"] = function()
		local names = {}
		for id, row in Drinks do
			assert(row.kind == "drink" or row.kind == "food", id)
			assert(not names[string.lower(row.name)], id)
			names[string.lower(row.name)] = true
			assert(row.price >= 1 and row.price <= 10, id)
			assert(row.heal >= 0 and row.heal <= 15, id)
			assert(#row.text > 0 and not string.find(row.text, "\u{2014}"), id)
			assert(Drink.MESSAGES ~= nil)
		end
	end,
}
