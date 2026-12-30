local Inventory = require("../src/shared/Rules/Inventory")
local Items = require("../src/shared/Data/Items")
local Npcs = require("../src/shared/Data/Npcs")
local Progression = require("../src/shared/Rules/Progression")
local Recipes = require("../src/shared/Data/Recipes")
local Shop = require("../src/shared/Rules/Shop")
local Shops = require("../src/shared/Data/Shops")

local function rich(coins)
	local p = Progression.newProfile()
	p.coins = coins
	return p
end

return {
	["every shop has a keeper of its own and sells things that exist"] = function()
		local keepers = {}
		for id, shop in Shops do
			assert(Npcs[shop.npc] and not keepers[shop.npc] and shop.line ~= "", id)
			keepers[shop.npc] = true
			assert(Shop.of(shop.npc) == id, id)
			for _, ware in shop.wares do
				assert(Items[ware.item] and ware.price >= 1 and ware.price % 1 == 0, ware.item)
				assert(Items[ware.item].kind ~= "quest" and Items[ware.item].kind ~= "weapon", ware.item)
			end
		end
		assert(Shop.of("guide") == nil)
	end,
	["the light of an element is sealed until the first seal boss has fallen, and what is owned stays"] = function()
		assert(require("../src/shared/Data/Quests")[Shop.SEAL].reward == "golem_seal")
		local p = rich(5000)
		assert(Shop.buy(p, "dunmar", "temper_dew", 1, 5) == "sealed" and p.coins == 5000)
		assert(Shop.MESSAGES.sealed)
		assert(Shop.buy(p, "dunmar", "outfit_quarter", 1, 5) == nil)
		p.quests.done[Shop.SEAL] = true
		assert(Shop.buy(p, "dunmar", "temper_dew", 1, 5) == nil)
		p.quests.done[Shop.SEAL] = nil
		assert(Shop.buy(p, "dunmar", "temper_dew", 1, 5) == "owned")
	end,
	["nobody gets rich by carrying things from one counter to another"] = function()
		local cheapest = {}
		for _, shop in Shops do
			for _, ware in shop.wares do
				cheapest[ware.item] = math.min(cheapest[ware.item] or math.huge, ware.price)
			end
		end
		for id, price in cheapest do
			assert((Items[id].value or 0) < price, id)
		end
		-- nor by cooking what was bought
		for id, recipe in Recipes do
			local cost = recipe.coins
			for item, n in recipe.cost do
				cost += (cheapest[item] or Items[item].value or 0) * n
			end
			assert(not recipe.makes or (Items[recipe.makes].value or 0) < cost, id)
		end
	end,
	["buying takes the price of the shop and hands over the goods"] = function()
		local p = rich(30)
		assert(Shop.buy(p, "mira", "iron_bar", 2, 5) == nil)
		assert(p.coins == 10 and Inventory.count(p, "iron_bar") == 2)
		assert(Shop.buy(p, "mira", "iron_bar", 2, 5) == "coins" and p.coins == 10)
		assert(Shop.buy(p, "mira", "briar_tonic", 1, 5) == "unknown", "only Nimwe has that")
	end,
	["a second suit of the same armour is refused"] = function()
		local p = rich(200)
		assert(Shop.buy(p, "mira", "street_wanderer", 2, 5) == "owned")
		assert(Shop.buy(p, "mira", "street_wanderer", 1, 5) == nil)
		assert(Shop.buy(p, "mira", "street_wanderer", 1, 5) == "owned" and p.coins == 170)
	end,
	["selling pays, but never for story items or more than there is"] = function()
		local p = rich(0)
		Inventory.add(p, "slime_gel", 3)
		Inventory.add(p, "gate_shard", 1)
		assert(Shop.sell(p, "mira", "slime_gel", 4, 5) == "missing" and p.coins == 0)
		assert(Shop.sell(p, "mira", "slime_gel", 3, 5) == nil and p.coins == 6)
		assert(Shop.sell(p, "mira", "gate_shard", 1, 5) == "unwanted" and Inventory.count(p, "gate_shard") == 1)
	end,
	["whatever a remote sends, nothing is bought, sold or broken"] = function()
		local p = rich(1000)
		Inventory.add(p, "slime_gel", 5)
		local before = p.coins
		for _, count in { 0, -1, 1.5, 21, math.huge, -math.huge, 0 / 0, "2", {}, true } do
			assert(Shop.buy(p, "mira", "carrot", count, 5) == "count", tostring(count))
			assert(Shop.sell(p, "mira", "slime_gel", count, 5) == "count", tostring(count))
		end
		for _, item in { 5, {}, "nonsense", false } do
			assert(Shop.buy(p, "mira", item, 1, 5) == "unknown" and Shop.buy(p, item, "carrot", 1, 5) == "unknown")
		end
		assert(Shop.buy(p, nil, nil, nil, 5) == "unknown")
		for _, far in { 12.1, math.huge, 0 / 0 } do
			assert(Shop.buy(p, "mira", "carrot", 1, far) == "far", tostring(far))
		end
		assert(p.coins == before and Inventory.count(p, "carrot") == 0 and Inventory.count(p, "slime_gel") == 5)
	end,
	["every refusal has words"] = function()
		for _, key in { "unknown", "far", "count", "coins", "owned", "missing", "unwanted" } do
			assert(Shop.MESSAGES[key], key)
		end
	end,
}
