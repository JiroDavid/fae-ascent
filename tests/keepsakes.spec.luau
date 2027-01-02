-- what coins are for besides the fights: outfits, belts, the light in a blade, a drink for one hunt and a round for all
local Balance = require("../src/shared/Rules/Balance")
local Boon = require("../src/shared/Rules/Boon")
local Boons = require("../src/shared/Data/Boons")
local Crafting = require("../src/shared/Rules/Crafting")
local Drink = require("../src/shared/Rules/Drink")
local Inventory = require("../src/shared/Rules/Inventory")
local Items = require("../src/shared/Data/Items")
local Keepsakes = require("../src/shared/Data/Keepsakes")
local KitData = require("../src/shared/Data/NpcKitData")
local Look = require("../src/shared/Rules/Look")
local Map = require("../src/shared/Data/MapLayout")
local Meal = require("../src/shared/Rules/Meal")
local Outfits = require("../src/shared/Data/Outfits")
local Progression = require("../src/shared/Rules/Progression")
local Reward = require("../src/shared/Rules/Reward")
local Shop = require("../src/shared/Rules/Shop")
local Shops = require("../src/shared/Data/Shops")
local Stats = require("../src/shared/Rules/Stats")

local SETS = { outfit = Keepsakes.outfits, belt = Keepsakes.belts, temper = Keepsakes.tempers }

local function somebody(coins)
	local p = Progression.newProfile()
	p.level, p.coins = 10, coins or 0
	p.weapon.id = "iron_katana"
	return p
end

return {
	["a picture finds a limb for every piece of an outfit and a belt"] = function()
		local limbs = 0
		for _ in KitData.rest do
			limbs += 1
		end
		assert(limbs == 15, "a picture stands the body up by these")
		local function fits(piece, owner)
			assert(#KitData.pieces[piece] > 0, piece)
			for _, mesh in KitData.pieces[piece] do
				assert(KitData.rest[mesh[2]], `{owner}: {piece} on {mesh[2]}`)
			end
		end
		for id, outfit in Keepsakes.outfits do
			for _, piece in outfit.wear do
				fits(piece, id)
			end
		end
		for id, belt in Keepsakes.belts do
			fits(belt.piece, id)
			assert(not belt.hang or KitData.rest[belt.hang.part], id)
		end
	end,
	["every keepsake has a look, a keeper and one price"] = function()
		local sold = {}
		for shopId, shop in Shops do
			assert(Map.npcs[shop.npc], shopId)
			for _, ware in shop.wares do
				if SETS[Items[ware.item].kind] then
					assert(not sold[ware.item], ware.item)
					sold[ware.item] = true
				end
			end
		end
		for id, item in Items do
			if SETS[item.kind] then
				assert(SETS[item.kind][id] and sold[id] and not item.value, id)
				assert(Crafting.single(id), id)
			end
		end
		for kind, set in SETS do
			for id in set do
				assert(Items[id] and Items[id].kind == kind, id)
			end
		end
	end,
	["they are cut from pieces the outfit kit really has"] = function()
		for id, outfit in Keepsakes.outfits do
			local listed = 0
			for _, entry in Outfits.outfits do
				listed += if entry.item == id then 1 else 0
			end
			assert(listed == 1, id)
			for _, piece in outfit.wear do
				assert(KitData.pieces[piece], `{id} {piece}`)
				for _, mesh in KitData.pieces[piece] do
					assert(outfit.colours[mesh[1]] or mesh[1] == "Ink", `{id} {piece} has no colour for {mesh[1]}`)
				end
			end
		end
		for id, belt in Keepsakes.belts do
			assert(KitData.pieces[belt.piece], id)
			assert(not belt.hang or KitData.rest[belt.hang.part], id)
			for _, mesh in KitData.pieces[belt.piece] do
				assert(belt.hang or KitData.rest[mesh[2]], id)
			end
		end
	end,
	["bought once, put on and taken off"] = function()
		local p = somebody(1000)
		assert(Look.wear(p, "belt_lantern") == nil and p.look.belt == "", "not his")
		assert(Shop.buy(p, "mira", "belt_lantern", 1, 5) == nil)
		assert(Shop.buy(p, "mira", "belt_lantern", 1, 5) == "owned")
		assert(Shop.buy(p, "mira", "belt_tome", 2, 5) == "owned" and p.coins == 960)
		assert(Look.wear(p, "belt_lantern") == "belt" and Look.worn(p, "belt_lantern"))
		assert(Look.wear(p, "belt_lantern") == "belt" and p.look.belt == "")
		assert(Shop.sell(p, "mira", "belt_lantern", 1, 5) == "unwanted")
		for _, bad in { "nonsense", "iron_katana", "carrot", 5, {}, false } do
			assert(Look.wear(p, bad) == nil, tostring(bad))
		end
	end,
	["an outfit is worn only by who has bought it, from the bag and from the menu"] = function()
		local p = somebody()
		local at
		for i, entry in Outfits.outfits do
			at = if entry.item == "outfit_bridge" then i else at
		end
		assert(not Look.choose(p, "Outfit", at) and p.look.outfit == "")
		-- the menu goes round without stopping at one
		for _, side in { 1, -1 } do
			for _ = 1, #Outfits.outfits do
				local i = Look.step(p, "Outfit", side)
				assert(Look.choose(p, "Outfit", i) and not Outfits.outfits[i].item)
			end
		end
		Inventory.add(p, "outfit_bridge", 1)
		assert(Look.wear(p, "outfit_bridge") == "outfit" and Look.index(p, "Outfit") == at)
		assert(Look.wear(p, "outfit_bridge") == "outfit" and Look.index(p, "Outfit") == 1)
	end,
	["a temper names the weapon in hand, whichever it is, and adds nothing to a blow"] = function()
		local p = somebody()
		local before = Stats.of(p)
		assert(Look.weaponName(p) == Items.iron_katana.name and Look.hue(p) == nil)
		Inventory.add(p, "temper_dew", 1)
		assert(Look.wear(p, "temper_dew") == "temper" and #Look.hue(p) == 3)
		assert(Look.weaponName(p) == Items.temper_dew.name)
		p.weapon.id = "fae_katana"
		assert(Look.weaponName(p) == Items.temper_dew.name)
		local after = Stats.of(p)
		assert(after.power == before.power and after.guard == before.guard and after.maxHealth == before.maxHealth)
		p.look.temper = "gone"
		assert(Look.hue(p) == nil and Look.weaponName(p) == Items.fae_katana.name)
	end,
	["a drink lasts for one hunt, and a boss is one"] = function()
		local p = somebody()
		local bare = Stats.of(p)
		assert(not Meal.eat(p, "stirrup_cup", 0, nil, 1, 1), "none in the bag")
		Inventory.add(p, "stirrup_cup", 3)
		assert(Meal.eat(p, "stirrup_cup", 0, nil, 1, 1) and Inventory.count(p, "stirrup_cup") == 2)
		assert(Stats.of(p).power > bare.power)
		assert(not Meal.eat(p, "stirrup_cup", 100, nil, 1, 1) and Inventory.count(p, "stirrup_cup") == 2, "wasted")
		for _ = 1, Boons.stirrup.kills do
			assert(Boon.of(p))
			Reward.kill(p, "slime")
		end
		assert(not Boon.of(p) and p.boon == nil)
		assert(Meal.eat(p, "stirrup_cup", 200, nil, 1, 1))
		Reward.kill(p, "thorn_golem")
		assert(not Boon.of(p))
	end,
	["no drink is worth more than two levels"] = function()
		for id, boon in Boons do
			local plain, strong = Progression.stats(8).power, Progression.stats(10).power
			assert(plain * (1 + boon.power) <= strong, id)
			assert(boon.guard <= 0.06 and boon.kills <= 12, id)
		end
		assert(Balance.output(8, 22) > 0)
	end,
	["a round is paid once, at the counter, and not every minute"] = function()
		local p = somebody(Drink.ROUND_PRICE)
		assert(Drink.refuseRound(p.coins, 4, 100, nil) == nil)
		assert(Drink.refuseRound(p.coins, 4, 100, 100 - Drink.ROUND_REST + 1) == "pouring")
		assert(Drink.refuseRound(p.coins, 4, 100, 100 - Drink.ROUND_REST) == nil)
		for _, far in { Drink.REACH + 1, 0 / 0, math.huge } do
			assert(Drink.refuseRound(p.coins, far, 100, nil) == "far")
		end
		assert(Drink.payRound(p) and p.coins == 0 and not Drink.payRound(p))
		assert(Drink.refuseRound(p.coins, 4, 100, nil) == "coins")
		for _, why in { "far", "pouring", "coins" } do
			assert(Drink.MESSAGES[why])
		end
	end,
	["a save from before opens with nothing on and keeps its look"] = function()
		local account = Progression.newAccount()
		local old = account.slots[1] :: any
		old.look = { outfit = "Sky Breaker", hair = "Blonde Tail" }
		assert(Progression.prepare(account, function() end))
		local look = account.slots[1].look
		assert(look.outfit == "Sky Breaker" and look.hair == "Blonde Tail" and look.belt == "" and look.temper == "")
	end,
}
