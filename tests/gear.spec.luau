local fs = require("@lune/fs")
local Gear = require("../src/shared/Data/Gear")
local Items = require("../src/shared/Data/Items")
local Loot = require("../src/shared/Data/Loot")
local Mobs = require("../src/shared/Data/Mobs")
local Races = require("../src/shared/Data/Races")
local Recipes = require("../src/shared/Data/Recipes")
local Book = require("../src/shared/Rules/Book")
local Crafting = require("../src/shared/Rules/Crafting")
local Progression = require("../src/shared/Rules/Progression")
local Rules = require("../src/shared/Rules/Gear")
local Reward = require("../src/shared/Rules/Reward")

local function ready(one)
	return one.live
end

local function profile(race)
	local p = Progression.newProfile()
	p.race = race
	p.level = 10
	return p
end

return {
	["a live set has its twelve weapons, a trophy and a recipe each, a waiting one only its row"] = function()
		local count = 0
		for _ in Gear.TYPES do
			count += 1
		end
		assert(count == 12)
		for _, race in Races do
			assert(Gear.TYPES[Items[race.training].weaponType], race.name)
		end
		local names = {}
		for _, one in Gear.sets do
			assert(Mobs[one.boss] == nil or Mobs[one.boss].boss, one.boss)
			if not ready(one) then
				assert(not Items[Gear.trophy(one)] and not Items[Gear.weapon(one, "hammer")], one.id)
				-- its boss leaves its material already, where the boss is in the game
				if Loot[one.boss] and Items[one.material] then
					assert(Loot[one.boss].drops[1].item == one.material, one.id)
				end
				continue
			end
			assert(Mobs[one.boss] and Mobs[one.boss].boss, one.boss)
			assert(Items[Gear.trophy(one)].set == one.id and #one.lore > 0)
			for weaponType in Gear.TYPES do
				local id = Gear.weapon(one, weaponType)
				local item = Items[id]
				assert(item and item.weaponType == weaponType and item.set == one.id, id)
				assert(not names[item.name], item.name)
				names[item.name] = true
				local recipe = Recipes["make_" .. id]
				assert(recipe and recipe.cost[one.material] and recipe.cost[Gear.trophy(one)] == 1, id)
			end
		end
		assert(Items.warden_greatsword.name == "The Last Watch")
	end,
	["only the Warden's set is live, and only behind the switch"] = function()
		for _, one in Gear.sets do
			assert(one.live == (one.id == "warden"), one.id)
		end
		assert(Rules.live("warden", true) and not Rules.live("warden", false) and not Rules.live("bellows", true))
		assert(Rules.hidden("warden_hammer", false) and not Rules.hidden("warden_hammer", true))
		assert(not Rules.hidden("fae_hammer", false))
		local p = profile("forgekin")
		for _, id in Book.pages(p, "Weapons") do
			assert(not Items[id].set, id)
		end
		for _, id in Book.pages(p, "Things") do
			assert(not Items[id].set, id)
		end
		assert(Crafting.refuse(p, "make_warden_hammer") == "unknown recipe")
	end,
	["off, the boss leaves its material and no trophy"] = function()
		local p = profile("cindren")
		local _, fallen = Reward.kill(p, "vaelith", function()
			return 0
		end)
		assert(fallen.warden_bark == 2 and not fallen.warden_trophy)
	end,
	["the trophy falls about one time in six and never later than the ninth"] = function()
		assert(math.abs(Rules.chance(0) - 1 / 6) < 1e-9 and Rules.chance(8) == 1)
		local p = profile("cindren")
		local never = function()
			return 0.999
		end
		for _ = 1, 8 do
			assert(not Rules.roll(p, "warden", never))
		end
		assert(Rules.roll(p, "warden", never) and p.book.misses["trophy:warden"] == nil)
		-- the average over many hunts, with a fixed stream of numbers
		local seed, kills, got = 7, 0, 0
		local function dice()
			seed = (seed * 16807) % 2147483647
			return seed / 2147483647
		end
		while got < 2000 do
			kills += 1
			if Rules.roll(p, "warden", dice) then
				got += 1
			end
		end
		assert(kills / got > 3.5 and kills / got < 6, kills / got)
		local row = Loot.vaelith.drops
		assert(row[1].item == "warden_bark" and row[1].chance == 1 and row[#row].pity == "warden")
	end,
	["each live set has one effect, small, on its own blow"] = function()
		local third = { count = 3, ender = false, heavy = false, unhurt = false }
		assert(Rules.blow("warden_katana", third, true).root == 0.5)
		assert(
			next(Rules.blow("warden_katana", { count = 2, ender = true, heavy = true, unhurt = true }, true)) == nil
		)
		assert(next(Rules.blow("warden_katana", third, false)) == nil)
		assert(next(Rules.blow("fae_katana", third, true)) == nil)
		for _, one in Gear.sets do
			local value = one.effect.value
			assert(value > 0 and (if one.effect.trait == "push" then value <= 3 else value <= 0.5), one.id)
			assert(one.attack >= Items.fae_katana.attack and one.attack <= Items.fae_katana.attack * 1.2, one.id)
		end
	end,
	["the smith offers a set weapon only to the race that holds its kind, and the server tells of a trophy"] = function()
		local counter = fs.readFile("src/client/Quests.client.luau")
		assert(string.find(counter, "Gear.hidden(recipe.makes :: string)", 1, true))
		local mobs = fs.readFile("src/server/Services/MobService.luau")
		assert(string.find(mobs, "GearService.fell(player, fallen", 1, true))
		local service = fs.readFile("src/server/Services/GearService.luau")
		assert(string.find(service, ":FireAllClients(player.UserId", 1, true))
		assert(fs.isFile("src/client/GearFind.client.luau"))
	end,
}
