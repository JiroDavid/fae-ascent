--!strict
-- Rules for buying a drink or a bite of food (a consumable) at a counter. Pure: the server passes in the profile, distance and clock, so every rule
-- is covered by tests/drink.spec.luau.
local Drinks = require("../Data/Drinks")

local Drink = {}

-- studs from the character to the counter for a purchase to count (the prompt reaches 8)
Drink.REACH = 12
-- seconds between two drinks for one player
Drink.COOLDOWN = 3
Drink.MAX_OFFERS = 4
-- a round for everybody who stands this close to the one who pays, and seconds until the counter pours the next one
Drink.ROUND = "house_round"
Drink.ROUND_PRICE, Drink.ROUND_REACH, Drink.ROUND_REST, Drink.ROUND_HEAL = 75, 45, 60, 15

local byName: { [string]: string } = {}
for id, row in Drinks do
	byName[string.lower(row.name)] = id
end

-- the consumable ids a counter sells: the names on its menu that are drinks or food, else the cheapest of its
-- homeland's own drinks
function Drink.offers(menu: string?, homeland: string?): { string }
	local out: { string } = {}
	if typeof(menu) == "string" then
		for word in string.gmatch(menu, "[^,]+") do
			local id = byName[string.lower((string.gsub(word, "^%s*(.-)%s*$", "%1")))]
			if id and not table.find(out, id) and #out < Drink.MAX_OFFERS then
				table.insert(out, id)
			end
		end
	end
	if #out == 0 and typeof(homeland) == "string" then
		local own: { string } = {}
		for id, row in Drinks do
			if row.homeland == homeland and row.kind == "drink" then
				table.insert(own, id)
			end
		end
		table.sort(own, function(a, b)
			local pa, pb = Drinks[a].price, Drinks[b].price
			return if pa == pb then a < b else pa < pb
		end)
		for i = 1, math.min(#own, Drink.MAX_OFFERS) do
			table.insert(out, own[i])
		end
	end
	return out
end

-- the prompt's action text for a counter's offers: "Buy a drink", "Buy food" or "Buy food or drink"
function Drink.actionText(offers: { string }): string
	local drink, food = false, false
	for _, id in offers do
		local row = Drinks[id]
		if row and row.kind == "food" then
			food = true
		elseif row then
			drink = true
		end
	end
	return if food and drink then "Buy food or drink" elseif food then "Buy food" else "Buy a drink"
end

-- why a purchase is refused, or nil when it may go ahead
function Drink.refuse(
	coins: number,
	id: unknown,
	offers: { string },
	distance: number,
	now: number,
	last: number?
): string?
	if typeof(id) ~= "string" then
		return "unknown"
	end
	local row = Drinks[id]
	if not row or not table.find(offers, id) then
		return "unknown"
	end
	if distance ~= distance or distance > Drink.REACH then
		return "far"
	end
	if last and now - last < Drink.COOLDOWN then
		return "cooldown"
	end
	if coins ~= coins or coins < row.price then
		return "coins"
	end
	return nil
end

-- the same for a round. last: when this counter poured one, whoever paid
function Drink.refuseRound(coins: number, distance: number, now: number, last: number?): string?
	if not (distance <= Drink.REACH) then
		return "far"
	elseif last and now - last < Drink.ROUND_REST then
		return "pouring"
	end
	return if coins >= Drink.ROUND_PRICE then nil else "coins"
end

function Drink.payRound(profile: { coins: number }): boolean
	if not (profile.coins >= Drink.ROUND_PRICE) then
		return false
	end
	profile.coins -= Drink.ROUND_PRICE
	return true
end

-- takes the price from the character; true when it was paid
function Drink.pay(profile: { coins: number }, id: string): boolean
	local row = Drinks[id]
	if not row or profile.coins < row.price then
		return false
	end
	profile.coins -= row.price
	return true
end

Drink.MESSAGES = {
	unknown = "That is not on the menu here.",
	far = "Step up to the counter first.",
	cooldown = "Wait a moment before the next one.",
	coins = "Not enough coins.",
	pouring = "Somebody just bought a round. Try again in a while.",
} :: { [string]: string }

-- what the row says before anybody pays: nothing is restored to somebody who has all of it
function Drink.note(price: number, heal: number, full: boolean): string
	return if full then `{price} coins. You are at full health` else `{price} coins, restores {heal} health`
end

return Drink
