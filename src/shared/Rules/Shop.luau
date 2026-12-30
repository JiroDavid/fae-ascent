--!strict
-- buying and selling at a counter. The server passes in the distance it measured itself, prices only come from the data
local Items = require("../Data/Items")
local Shops = require("../Data/Shops")
local Crafting = require("./Crafting")
local Inventory = require("./Inventory")
local Progression = require("./Progression")

local Shop = {}

-- studs from the keeper
Shop.REACH = 12
Shop.MOST = 20
-- the light of an element for a blade is held back until the first seal boss has fallen
Shop.SEAL = "the_thorn_golem"
Shop.SEALED = "Sealed until the Thorn Golem falls"

Shop.MESSAGES = {
	unknown = "That is not on this counter.",
	far = "Step up to the counter first.",
	count = "One to twenty at a time, the counter is only so wide.",
	coins = "Not enough coins. Pip and Aeris always have work.",
	sealed = "That light will not hold yet. Bring down the Thorn Golem first.",
	owned = "You own one already, and Aster has no second wardrobe.",
	missing = "You do not have that many.",
	unwanted = "Nobody on the four isles buys that.",
} :: { [string]: string }

-- the shop somebody keeps
function Shop.of(npc: string): string?
	for id, shop in Shops do
		if shop.npc == npc then
			return id
		end
	end
	return nil
end

function Shop.price(shopId: string, item: string): number?
	local shop = Shops[shopId]
	for _, ware in if shop then shop.wares else {} do
		if ware.item == item then
			return ware.price
		end
	end
	return nil
end

function Shop.sealed(p: Progression.Profile, item: string): boolean
	return Items[item].kind == "temper" and not p.quests.done[Shop.SEAL]
end

-- everything may come straight from a remote, so nothing is trusted. NaN fails every comparison below
local function plain(shopId: unknown, item: unknown, count: unknown, distance: number): string?
	if type(shopId) ~= "string" or not Shops[shopId] or type(item) ~= "string" or not Items[item] then
		return "unknown"
	end
	if type(count) ~= "number" or not (count >= 1 and count <= Shop.MOST and count % 1 == 0) then
		return "count"
	end
	return if distance <= Shop.REACH then nil else "far"
end

-- nil when it was bought, else a key of MESSAGES
function Shop.buy(p: Progression.Profile, shopId: unknown, item: unknown, count: unknown, distance: number): string?
	local problem = plain(shopId, item, count, distance)
	if problem then
		return problem
	end
	local id, n = item :: string, count :: number
	local price = Shop.price(shopId :: string, id)
	if not price then
		return "unknown"
	end
	if Crafting.single(id) and (n > 1 or Crafting.owned(p, id)) then
		return "owned"
	end
	if Shop.sealed(p, id) then
		return "sealed"
	end
	if not (p.coins >= price * n) then
		return "coins"
	end
	if not Inventory.add(p, id, n) then
		return "unknown"
	end
	p.coins -= price * n
	return nil
end

function Shop.sell(p: Progression.Profile, shopId: unknown, item: unknown, count: unknown, distance: number): string?
	local problem = plain(shopId, item, count, distance)
	if problem then
		return problem
	end
	local id, n = item :: string, count :: number
	local value = Items[id].value
	if not value then
		return "unwanted"
	end
	if not Inventory.remove(p, id, n) then
		return "missing"
	end
	p.coins += value * n
	return nil
end

return Shop
