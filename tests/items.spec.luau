local Looks = require("../src/shared/Data/Looks")
local WeaponStandIns = require("../src/shared/Data/WeaponStandIns")
local Balance = require("../src/shared/Rules/Balance")
local Crafting = require("../src/shared/Rules/Crafting")
local HeldWeapons = require("../src/shared/Data/HeldWeapons")
local Inventory = require("../src/shared/Rules/Inventory")
local Items = require("../src/shared/Data/Items")
local Loot = require("../src/shared/Data/Loot")
local Meal = require("../src/shared/Rules/Meal")
local Mobs = require("../src/shared/Data/Mobs")
local Npcs = require("../src/shared/Data/Npcs")
local Progression = require("../src/shared/Rules/Progression")
local Race = require("../src/shared/Rules/Race")
local Recipes = require("../src/shared/Data/Recipes")
local Shops = require("../src/shared/Data/Shops")
local Stats = require("../src/shared/Rules/Stats")
local Status = require("../src/shared/Rules/Status")
local Weapon = require("../src/shared/Rules/Weapon")
local WeaponTypes = require("../src/shared/Data/WeaponTypes")

local function born(race, level)
	local p = Progression.newProfile()
	Race.choose(p, race, false)
	p.level = level or 1
	return p
end

local function pay(p, recipe)
	p.coins += recipe.coins
	for item, n in recipe.cost do
		Inventory.add(p, item, n)
	end
end

return {
	["every weapon type comes in wood, iron and fae, each with a mesh and stronger than the last"] = function()
		for kind in WeaponTypes do
			local attack = {}
			for id, item in Items do
				if item.weaponType == kind and not item.set then
					assert(not attack[item.tier], `{kind} has two of {item.tier}`)
					attack[item.tier] = item.attack
					local from = WeaponStandIns.meshes[kind] or kind
					-- umbrella, fan and spear are built of parts, see Data/Looks
					assert(HeldWeapons.types[from] and HeldWeapons.types[from][item.tier] or Looks.weapons[kind], id)
				end
			end
			assert(attack.wood < attack.iron and attack.iron < attack.fae, kind)
			-- five upgrades are worth about one tier, never two
			assert(attack.wood + 5 * Stats.PER_UPGRADE < attack.fae, kind)
		end
	end,
	["every ingredient can be found or bought"] = function()
		local found = { carrot = true, copper_ore = true, river_fish = true }
		for _, loot in Loot do
			for _, drop in loot.drops do
				found[drop.item] = true
			end
		end
		for _, shop in Shops do
			for _, ware in shop.wares do
				found[ware.item] = true
			end
		end
		for id, recipe in Recipes do
			assert(Npcs[recipe.npc], id)
			assert((recipe.makes == nil) == (recipe.upgradeFrom ~= nil), id)
			assert(not recipe.makes or Items[recipe.makes], id)
			assert(recipe.coins >= 0 and next(recipe.cost) ~= nil, id)
			for item, n in recipe.cost do
				assert(found[item], `{id} needs {item}, which is nowhere`)
				assert(n >= 1 and n % 1 == 0, id)
			end
		end
	end,
	["every enemy leaves something of its own"] = function()
		local owner = {}
		for kind in Mobs do
			assert(Loot[kind], `{kind} has no loot`)
		end
		for kind, loot in Loot do
			local own = loot.drops[1]
			if not loot.shares then
				assert(not owner[own.item], `{kind} and {owner[own.item]} both leave {own.item}`)
				owner[own.item] = kind
			end
			for _, drop in loot.drops do
				assert(Items[drop.item].kind == "material" and drop.chance > 0 and drop.chance <= 1, kind)
			end
			assert(loot.rankXp > 0, kind)
		end
	end,
	["iron and fae are made, kept in the bag and held from their level on"] = function()
		local p = born("cindren", 1)
		local recipe = Recipes.make_iron_greatsword
		assert(not Crafting.craft(p, "make_iron_greatsword"))
		pay(p, recipe)
		assert(Crafting.craft(p, "make_iron_greatsword") and p.coins == 0 and next(p.inventory) == nil)
		assert(p.weapon.id == "training_greatsword" and p.weapons.iron_greatsword == 0)
		pay(p, recipe)
		local ok, why = Crafting.craft(p, "make_iron_greatsword")
		assert(not ok and why == "already owned" and p.coins == recipe.coins, "a second one would only cost")
		ok, why = Weapon.equip(p, "iron_greatsword")
		assert(not ok and why == "level too low" and p.weapons.iron_greatsword == 0)
		p.level = 3
		assert(Weapon.equip(p, "iron_greatsword") and p.weapons.training_greatsword == 0)
	end,
	["a weapon is upgraded step by step and never lost"] = function()
		local p = born("cindren", 10)
		for step = 1, 5 do
			local recipe = Recipes["sword_upgrade_" .. step]
			pay(p, recipe)
			assert(not Crafting.craft(p, "sword_upgrade_" .. step % 5 + 1), step)
			assert(Crafting.craft(p, "sword_upgrade_" .. step) and p.weapon.upgrade == step, step)
		end
		assert(p.weapon.id == "training_greatsword")
	end,
	["Nimwe takes a blade all the way with what is found in Elderwood, and none of it needs a fire"] = function()
		local away = { iron_bar = true, copper_ore = true, slime_gel = true }
		local p = born("cindren", 10)
		for step = 1, 5 do
			local recipe, his = Recipes["bound_upgrade_" .. step], Recipes["sword_upgrade_" .. step]
			assert(recipe.npc == "elf_weaver" and his.npc == "blacksmith", step)
			assert(recipe.coins == his.coins and recipe.upgradeFrom == his.upgradeFrom, step)
			for item in recipe.cost do
				assert(not away[item], `{item} is not of Elderwood`)
			end
			pay(p, recipe)
			assert(Crafting.craft(p, "bound_upgrade_" .. step) and p.weapon.upgrade == step, step)
		end
		for id, recipe in Recipes do
			local made = recipe.makes and Items[recipe.makes]
			if made and made.kind == "weapon" and not made.set then
				assert(recipe.npc == (if made.tier == "fae" then "elf_weaver" else "blacksmith"), id)
			end
		end
		assert(Recipes.make_astral_knight.npc == "blacksmith" and Recipes.sword_upgrade_1.npc == "blacksmith")
	end,
	["one point a level, spent once, given back for free"] = function()
		local p = born("cindren", 6)
		assert(Stats.pointsLeft(p) == 5)
		local before = Stats.of(p)
		assert(Stats.spend(p, "strength", 3) and Stats.spend(p, "vitality", 2) and Stats.pointsLeft(p) == 0)
		local after = Stats.of(p)
		assert(after.power == before.power + 3 and after.maxHealth == before.maxHealth + 16)
		assert(not Stats.spend(p, "spirit", 1))
		Stats.reset(p)
		assert(Stats.pointsLeft(p) == 5 and Stats.of(p).power == before.power)
		for _, bad in { 0, -1, 0.5, 0 / 0, math.huge, 6 } do
			assert(not Stats.spend(p, "spirit", bad), bad)
		end
		assert(not Stats.spend(p, "luck", 1) and Stats.pointsLeft(p) == 5)
	end,
	["armour is worn out of the bag and takes the edge off, never all of it"] = function()
		local p = born("cindren", 10)
		assert(not Stats.wear(p, "shadow_rogue") and not Stats.wear(p, "carrot") and not Stats.wear(p, "nonsense"))
		local bare = Stats.of(p)
		local last = 0
		for _, id in { "street_wanderer", "shadow_rogue", "astral_knight", "celestial_coat" } do
			Inventory.add(p, id, 1)
			assert(Stats.wear(p, id) and Inventory.count(p, id) == 1, id)
			local now = Stats.of(p)
			assert(now.maxHealth > bare.maxHealth and -now.guard > last and -now.guard <= 0.15, id)
			assert(Status.incoming(100, 0, 0, now.guard) == 100 * (1 + now.guard), id)
			last = -now.guard
		end
		assert(Stats.wear(p, "") and Stats.of(p).maxHealth == bare.maxHealth)
		p.level = 1
		local ok, why = Stats.wear(p, "celestial_coat")
		assert(not ok and why == "level too low")
	end,
	["armour that is gone from the bag or the game counts for nothing"] = function()
		local p = born("cindren", 10)
		p.armour = "paper_hat"
		assert(Stats.of(p).guard == 0 and Stats.of(p).maxHealth == Progression.stats(10).maxHealth)
	end,
	["food is eaten only when it helps and not one after the other"] = function()
		local p = born("cindren", 1)
		Inventory.add(p, "pier_stew", 2)
		Inventory.add(p, "briar_tonic", 1)
		assert(not Meal.eat(p, "pier_stew", 100, nil, 1, 0.2) and Inventory.count(p, "pier_stew") == 2)
		local got = Meal.eat(p, "pier_stew", 100, nil, 0.5, 1)
		assert(got.health == 0.45 and Inventory.count(p, "pier_stew") == 1)
		local _, why = Meal.eat(p, "pier_stew", 101, 100, 0.5, 1)
		assert(why == "too soon")
		assert(Meal.eat(p, "briar_tonic", 109, 100, 1, 0.5).mana == 0.5)
		assert(not Meal.eat(p, "slime_gel", 200, nil, 0.5, 0.5) and not Meal.eat(p, "carrot", 200, nil, 0.5, 0.5))
	end,
	["iron and fae make a clear step in a fight"] = function()
		local wood = Balance.output(5, Stats.ATTACK.wood)
		assert(Balance.output(5, Stats.ATTACK.iron) > wood * 1.2)
		assert(Balance.output(5, Stats.ATTACK.fae) < wood * 2)
	end,
}
