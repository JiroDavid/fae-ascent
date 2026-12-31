--!strict
local Counter = require("../src/shared/Rules/Counter")
local Drinks = require("../src/shared/Data/Drinks")
local HeldWeapons = require("../src/shared/Data/HeldWeapons")
local Items = require("../src/shared/Data/Items")
local Looks = require("../src/shared/Data/Looks")
local PictureFit = require("../src/shared/Rules/PictureFit")
local Progression = require("../src/shared/Rules/Progression")
local Recipes = require("../src/shared/Data/Recipes")
local Shops = require("../src/shared/Data/Shops")

-- the eye of client/ItemPicture for weapons
local FROM, UP, FIELD, AXIS = { 1, 0.12, 0 }, { 0, 1, -1 }, 20, { 0, 0, 1 }

return {
	["each material answers for itself, what is missing comes first"] = function()
		local p = Progression.newProfile()
		p.coins = 1031
		p.inventory.fae_dust = 4
		for id, recipe in Recipes do
			local costs = Counter.costs(p, id)
			local gap = true
			for _, cost in costs do
				assert(gap or cost.enough, `{id}: something missing stands behind what is there`)
				gap = not cost.enough
				if string.find(cost.words, "World Tree Dust", 1, true) then
					assert(cost.enough == ((recipe.cost.fae_dust :: number) <= 4), `{id}: {cost.words}`)
				elseif string.find(cost.words, "coins", 1, true) then
					assert(cost.enough, `{id}: {cost.words}`)
				else
					assert(not cost.enough, `{id}: {cost.words}`)
				end
			end
		end
	end,
	["nobody at a counter says where else to buy it"] = function()
		for _, shop in Shops do
			for _, ware in shop.wares do
				local about = Counter.about(ware.item)
				assert(#about > 5 and not string.find(about, "sells it", 1, true), `{ware.item}: "{about}"`)
			end
		end
		assert(Counter.about("iron_bar") == "A good iron bar for weapons and armour.")
		assert(string.find(Items.iron_bar.description, "sells it", 1, true), "the bag still says it")
	end,
	["every drink and dish stands in its own vessel"] = function()
		local seen: { [string]: number } = {}
		for id, drink in Drinks do
			local shown = Counter.vessel(drink.name, drink.kind == "food")
			seen[shown] = (seen[shown] or 0) + 1
			assert(string.find(id, "tea$") == nil or shown == "teacup", `{id} in a {shown}`)
			assert(string.find(id, "wine$") == nil or shown == "goblet", `{id} in a {shown}`)
			assert(drink.kind ~= "food" or shown == "bowl" or shown == "bread", `{id} in a {shown}`)
		end
		for _, vessel in { "teacup", "goblet", "cup", "bowl", "bread" } do
			assert((seen[vessel] or 0) > 0, `nothing in a {vessel}`)
		end
	end,
	["every weapon of every rank fits its picture, small, large and all the way round"] = function()
		local slope = math.tan(math.rad(FIELD / 2))
		local seen = 0
		for kind, tiers in HeldWeapons.types do
			-- the meshes of daggers, staff and lute are kept, no item shows them any more
			if not Looks.weapons[kind] then
				continue
			end
			for tier, set in tiers do
				local corners: { { number } } = {}
				local low, high = { math.huge, math.huge, math.huge }, { -math.huge, -math.huge, -math.huge }
				for _, mesh in set do
					for _, down in if Looks.weapons[kind].both then { 0, -1.5 } else { 0 } do
						for i = 0, 7 do
							local corner = {
								mesh.at[1] + mesh.size[1] * (i % 2 - 0.5),
								mesh.at[2] + mesh.size[2] * (i // 2 % 2 - 0.5) + down,
								mesh.at[3] + mesh.size[3] * (i // 4 - 0.5),
							}
							for k = 1, 3 do
								low[k], high[k] = math.min(low[k], corner[k]), math.max(high[k], corner[k])
							end
							table.insert(corners, corner)
						end
					end
				end
				for _, corner in corners do
					for k = 1, 3 do
						corner[k] -= (low[k] + high[k]) / 2
					end
				end
				for _, aspect in { 0.55, 54 / 74, 1, 1.6, 2.4 } do
					local far = PictureFit.distance(corners, FROM, UP, FIELD, aspect, AXIS)
					-- other places on the way round than the ones it was measured at
					for step = 0, 36 do
						for _, corner in corners do
							local at = PictureFit.spin(corner, AXIS, step / 37 * 2 * math.pi)
							local x, y, z = PictureFit.seen(at, FROM, UP)
							local room = (far - z) * slope
							assert(math.abs(y) <= room and math.abs(x) <= room * aspect, `{kind} {tier} at {aspect}`)
						end
					end
					seen += 1
				end
			end
		end
		assert(seen >= 100, `only {seen} pictures`)
	end,
}
