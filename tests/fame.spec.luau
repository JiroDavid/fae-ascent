local Fames = require("../src/shared/Data/Fames")
local Items = require("../src/shared/Data/Items")
local Quests = require("../src/shared/Data/Quests")
local Shops = require("../src/shared/Data/Shops")
local Fame = require("../src/shared/Rules/Fame")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Shop = require("../src/shared/Rules/Shop")

local DAY = 86400

-- somebody with every job of the story done, and those beside it if he wants
local function known(beside: boolean, race: string)
	local p = Progression.newProfile()
	p.coins = 100000
	for id, quest in Quests do
		if not quest.opening and (not quest.line or beside) and (not quest.race or quest.race == race) then
			p.quests.done[id] = true
		end
	end
	return p
end

return {
	["the tiers climb, and so does what is taken off"] = function()
		assert(Fames.tiers[1].fame == 0 and Fames.tiers[1].off == 0)
		for i = 2, #Fames.tiers do
			assert(Fames.tiers[i].fame > Fames.tiers[i - 1].fame and Fames.tiers[i].off >= Fames.tiers[i - 1].off)
		end
		for _, tier in Fames.tiers do
			assert(#tier.lines > 0 and tier.off <= 10, tier.name)
		end
	end,
	["every deed people talk about is a job that exists"] = function()
		for _, deed in Fames.deeds do
			assert(Quests[deed.quest] and #deed.lines > 0, deed.quest)
		end
	end,
	["a job counts once, and nobody starts with a name"] = function()
		local p = Progression.newProfile()
		assert(Fame.of(p) == 0 and Fame.tier(0) == 1 and Fame.talk(p, 0) == nil)
		p.quests.done.first_blade = true
		p.quests.done["a job that was taken out"] = true
		assert(Fame.of(p) == Fames.STORY)
		assert(Fame.worth("the_thorn_golem") == Fames.STORY + Fames.BOSS and Fame.worth("umbral_5") == Fames.TRIAL)
	end,
	["the islands make a known name, the story alone does not get the whole way up"] = function()
		local alone, all = Fame.of(known(false, "umbral")), Fame.of(known(true, "umbral"))
		assert(Fame.tier(all) >= Fame.MARKET, `{all} with everything`)
		assert(Fame.tier(alone) < Fame.MARKET, `{alone} with the story alone`)
		assert(Fame.tier(all) <= 5, "the Tower has to add something")
	end,
	["every line can be said"] = function()
		local p = known(true, "terran")
		for i = 0, 20 do
			assert(Fame.talk(p, i / 21))
		end
		assert(Fame.talk(p, 0.999999))
	end,
	["a name takes something off, and never so much that selling pays"] = function()
		local p = known(true, "terran")
		for id, shop in Shops do
			for _, ware in shop.wares do
				local cost = Shop.cost(p, id, ware.item) :: number
				assert(cost <= ware.price and cost % 1 == 0 and cost > (Items[ware.item].value or 0), ware.item)
				assert(cost >= ware.price * 0.9 - 1)
				p.quests.done[Shop.SEAL] = true
				for _, best in Fames.tiers do
					local least = math.ceil(ware.price * (100 - best.off) / 100)
					assert(shop.daily or least > (Items[ware.item].value or 0), `{ware.item} at {best.name}`)
				end
			end
		end
		local belt = Shop.cost(p, "mira", "belt_lantern") :: number
		assert(belt < (Shop.price("mira", "belt_lantern") :: number))
		local before = p.coins
		assert(Shop.buy(p, "mira", "belt_lantern", 1, 5) == nil and p.coins == before - belt)
	end,
	["the counter without a sign knows only known names"] = function()
		local nobody = Progression.newProfile()
		nobody.coins = 5000
		local item = "fae_dust"
		for _, ware in Shops.market.wares do
			item = if Shop.out("market", ware.item) then ware.item else item
		end
		assert(Shop.buy(nobody, "market", item, 1, 5) == "stranger" and nobody.coins == 5000)
		assert(Shop.sell(nobody, "market", "fae_dust", 1, 5) == "stranger" and Shop.MESSAGES.stranger)
		assert(not Quest.business(nobody, "broker"))
		local p = known(true, "umbral")
		assert(Quest.business(p, "broker") and Shop.buy(p, "market", item, 1, 5) == nil)
	end,
	["it lays out the same few wares all day, and each of them comes round"] = function()
		local seen = {}
		for day = 20000, 20007 do
			local n = 0
			for _, ware in Shops.market.wares do
				local out = Shop.out("market", ware.item, day * DAY)
				assert(out == Shop.out("market", ware.item, day * DAY + DAY - 1))
				if out then
					n += 1
					seen[ware.item] = true
				end
			end
			assert(n == Shops.market.daily, n)
		end
		for _, ware in Shops.market.wares do
			assert(seen[ware.item], `{ware.item} never lies out`)
		end
		assert(Shop.out("mira", "belt_lantern", 0))
	end,
}
