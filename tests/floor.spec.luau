-- nobody meets a dead end on Floor 1: the simulated player of tools/floor_sim goes all the way as every race, and what
-- can be found, made and bought is checked for holes. The figures: lune run tools/floor_report.luau
local fs = require("@lune/fs")

local Crafting = require("../src/shared/Rules/Crafting")
local Gear = require("../src/shared/Data/Gear")
local Items = require("../src/shared/Data/Items")
local Loot = require("../src/shared/Data/Loot")
local Map = require("../src/shared/Data/MapLayout")
local Mercy = require("../src/shared/Rules/Mercy")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Quests = require("../src/shared/Data/Quests")
local Races = require("../src/shared/Data/Races")
local Recipes = require("../src/shared/Data/Recipes")
local Shops = require("../src/shared/Data/Shops")
local Sim = require("../tools/floor_sim")
local Stats = require("../src/shared/Rules/Stats")
local Weapon = require("../src/shared/Rules/Weapon")

-- fights lost on one quest, at most
-- raised 2026-12-31: the owner wants it harder and the floor bosses last longer
local LOST = { careful = 2, average = 6, poor = 12 }
-- the key of the tower, whose gate is the end of the floor
local FOR_LATER = { golem_seal = true }

-- everything that can come into a bag, with where it comes from
local function sources(): { [string]: string }
	local out = {}
	for kind, loot in Loot do
		for _, drop in loot.drops do
			out[drop.item] = kind
		end
	end
	for id, shop in Shops do
		for _, ware in shop.wares do
			out[ware.item] = id
		end
	end
	for _, node in Map.nodes do
		out[node.item] = "a node"
	end
	for id, quest in Quests do
		if quest.reward then
			out[quest.reward] = id
		end
		for item in quest.items or {} do
			out[item] = id
		end
	end
	for _, race in Races do
		out[race.training] = "the race"
	end
	out.starter_sword = "first_blade"
	return out
end

local function onTheWay(quest: string): (Progression.Profile, number, number)
	local p = Progression.newProfile()
	p.level = 10
	p.quests.active[quest] = 0
	local area = Map.areas[Map.hunts[next(Quests[quest].targets)]]
	return p, area.x, area.z
end

return {
	["every race reaches the end at level 10, careful, average and poor"] = function()
		local at = 0
		for name in Races do
			for style, most in LOST do
				at += 1
				local r = Sim.run(name, style, at, 20816 + at)
				local who = `{style} {name}`
				assert(not r.stuck, `{who}: {r.stuck}`)
				assert(r.level == 10, `{who} ends at level {r.level}`)
				assert(next(r.idle) == nil, `{who} has a point and nothing to learn at level {next(r.idle)}`)
				for _, row in r.rows do
					assert(row.lost <= most, `{who} loses {row.lost} fights in {row.id}`)
				end
				for field, level in r.arrival do
					local low = tonumber(string.match(Map.areas[field].levels :: string, "^%d+")) :: number
					assert(level >= low - 1, `{who} comes to {field} at level {level}`)
				end
			end
		end
	end,
	["everything that is needed for a recipe can be had, and by then"] = function()
		local from = sources()
		for id, recipe in Recipes do
			for item in recipe.cost do
				assert(from[item], `{id} needs {item}, which nobody leaves or sells`)
			end
		end
	end,
	["every item can be had and is good for something"] = function()
		local from, use = sources(), {}
		for id, recipe in Recipes do
			if recipe.makes then
				from[recipe.makes] = id
			end
			for item in recipe.cost do
				use[item] = true
			end
		end
		for _, quest in Quests do
			if quest.takes then
				use[quest.takes] = true
			end
		end
		-- the material of a set that has no models yet is kept for it (Data/Gear)
		for _, set in Gear.sets do
			if not set.live then
				use[set.material] = true
			end
		end
		for id, item in Items do
			assert(from[id], `{id} is nowhere to be had`)
			local good = use[id]
				or FOR_LATER[id]
				or (item.attack or 0) > 0
				or (item.health or 0) > 0
				or (item.heal or 0) > 0
				or (item.mana or 0) > 0
				or item.boon ~= nil
				-- a keepsake is there to be looked at, see keepsakes.spec
				or Crafting.single(id)
			assert(good, `{id} is good for nothing`)
		end
	end,
	["what a quest takes has been handed over by an earlier one"] = function()
		local had = {}
		for _, id in Quest.ORDER do
			local quest = Quests[id]
			assert(not quest.takes or had[quest.takes], `{id} takes {quest.takes}`)
			if quest.reward then
				had[quest.reward] = true
			end
		end
	end,
	["every race has a weapon of its own in every tier, and every reward is of use to it"] = function()
		for name, race in Races do
			local own = Items[race.training].weaponType
			local tiers = {}
			for id, item in Items do
				if item.weaponType == own then
					assert(Weapon.canUse(name, id), `{name} {id}`)
					tiers[item.tier :: string] = true
				end
			end
			assert(tiers.wood and tiers.iron and tiers.fae, name)
		end
		for id, quest in Quests do
			for item in quest.items or {} do
				assert(Items[item].kind ~= "weapon", `{id} gives a weapon that some race cannot hold`)
			end
		end
	end,
	["one hunt of each boss is enough for the best coat and the last upgrade"] = function()
		local need = {}
		for _, id in { "make_celestial_coat", "sword_upgrade_5" } do
			for item, n in Recipes[id].cost do
				need[item] = (need[item] or 0) + n
			end
		end
		for item, boss in { bramble_thorn = "bramble_witch", golem_heart = "thorn_golem" } do
			local have = (Quests["the_" .. boss].items or {})[item] or 0
			for _, drop in Loot[boss].drops do
				if drop.item == item and drop.chance == 1 then
					have += drop.count
				end
			end
			assert(have >= need[item], `{item}: {have} of {need[item]}`)
		end
	end,
	["whoever keeps falling on a hunt of the story gets stronger until it is done"] = function()
		local p, x, z = onTheWay("the_thorn_golem")
		local kind = "thorn_golem"
		local before = Stats.of(p, kind)
		assert(Mercy.fell(p, x, z) == 1, "the first fall already ties a knot")
		assert(Stats.of(p, kind).power > before.power and Stats.of(p, kind).guard < before.guard)
		assert(Mercy.line(p))
		for _ = 1, 20 do
			Mercy.fell(p, x, z)
		end
		assert(Mercy.knots(p) == Mercy.MOST)
		p.quests.active.the_thorn_golem = 1
		assert(Mercy.knots(p) == 0 and Stats.of(p, kind).power == before.power and Mercy.line(p) == nil)
		assert(Quest.turnIn(p, "the_thorn_golem", "tower_keeper") and p.quests.falls.the_thorn_golem == nil)
	end,
	["the knots of a hunt count against its own enemies and nobody else"] = function()
		local p, x, z = onTheWay("the_thorn_golem")
		local before = Stats.of(p)
		for _ = 1, 4 do
			Mercy.fell(p, x, z)
		end
		assert(Mercy.knots(p, "thorn_golem") == 4 and Stats.of(p, "thorn_golem").power > before.power)
		for _, other in { "slime", "bramble_witch", "nobody" } do
			local now = Stats.of(p, other)
			assert(now.power == before.power and now.guard == before.guard, other)
		end
		assert(Stats.of(p).power == before.power and Stats.of(p).guard == before.guard)
	end,
	["only somebody an enemy has struck gets a knot"] = function()
		local source = fs.readFile("src/server/Services/CampService.luau")
		local asked = string.find(source, 'type(player:GetAttribute("HurtBy")) == "string"', 1, true)
		local told = string.find(source, "beaten\n%s+and Features.Combat.-and Mercy.fell%(")
		assert(asked and told and asked < told)
	end,
	["falling anywhere else ties no knot"] = function()
		local p, x, z = onTheWay("the_thorn_golem")
		for _ = 1, 5 do
			assert(Mercy.fell(p, Map.spawn[1], Map.spawn[2]) == 0)
		end
		p.quests.active = {}
		for _ = 1, 5 do
			assert(Mercy.fell(p, x, z) == 0)
		end
	end,
}
