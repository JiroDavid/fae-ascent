--!strict
-- what a row over a counter or a workbench says
local Items = require("../Data/Items")
local Recipes = require("../Data/Recipes")
local Crafting = require("./Crafting")
local Inventory = require("./Inventory")
local Progression = require("./Progression")

export type Cost = { words: string, enough: boolean, coins: boolean? }

local Counter = {}

-- where to buy a thing is no news to somebody who stands at the counter that has it
function Counter.about(id: string): string
	return (string.gsub(Items[id].description, "%s*%u[^%.]- sells it%.", ""))
end

function Counter.owned(p: Progression.Profile, id: string): number
	return if Items[id].kind == "weapon" then (if Crafting.owned(p, id) then 1 else 0) else Inventory.count(p, id)
end

-- everything a recipe takes, each with its own answer. What is missing comes first
function Counter.costs(p: Progression.Profile, recipeId: string): { Cost }
	local recipe = Recipes[recipeId]
	local out: { Cost } = {}
	for item, n in recipe.cost do
		local have = Inventory.count(p, item)
		table.insert(out, { words = `{Items[item].name} {math.min(have, n)}/{n}`, enough = have >= n })
	end
	local short = recipe.coins - p.coins
	table.insert(out, {
		words = if short > 0 then `{recipe.coins} coins, {short} short` else `{recipe.coins} coins`,
		enough = short <= 0,
		coins = true,
	})
	table.sort(out, function(one, other)
		if one.enough ~= other.enough then
			return not one.enough
		end
		-- the coins stand at the end of their group
		if one.coins ~= other.coins then
			return other.coins == true
		end
		return one.words < other.words
	end)
	return out
end

-- what a drink or a dish is served in, as a drawing of client/UiGlyph. Named after what it is, the first match counts
local VESSELS = {
	{ "tea", "teacup" },
	{ "wine", "goblet" },
	{ "sake", "goblet" },
	{ "tonic", "goblet" },
	{ "draught", "goblet" },
	{ "broth", "bowl" },
	{ "soup", "bowl" },
	{ "stew", "bowl" },
}
function Counter.vessel(name: string, food: boolean): string
	local low = string.lower(name)
	for _, row in VESSELS do
		if string.find(low, row[1] .. "%f[%A]") then
			return row[2]
		end
	end
	return if food then "bread" else "cup"
end

return Counter
