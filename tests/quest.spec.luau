local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Quests = require("../src/shared/Data/Quests")
local Crafting = require("../src/shared/Rules/Crafting")
local Ferry = require("../src/shared/Rules/Ferry")
local Guide = require("../src/shared/Rules/Guide")
local Map = require("../src/shared/Data/MapLayout")
local Tips = require("../src/shared/Rules/Tips")
local Items = require("../src/shared/Data/Items")
local Loot = require("../src/shared/Data/Loot")
local Mobs = require("../src/shared/Data/Mobs")
local Npcs = require("../src/shared/Data/Npcs")
local Race = require("../src/shared/Rules/Race")
local Recipes = require("../src/shared/Data/Recipes")
local Reward = require("../src/shared/Rules/Reward")
local Sights = require("../src/shared/Data/Sights")
local Shop = require("../src/shared/Rules/Shop")

local function kill(p, times)
	for _ = 1, times do
		Quest.record(p, { kind = "kill", target = "slime" })
	end
end

local function finishFirst(p)
	Quest.accept(p, "first_blade")
	kill(p, 3)
	Quest.turnIn(p, "first_blade", "guide")
end

return {
	["accepting the first quest gives the sword"] = function()
		local p = Progression.newProfile()
		assert(Quest.accept(p, "first_blade") and p.weapon.id == "starter_sword")
		assert(not Quest.accept(p, "first_blade"))
	end,
	["turn in pays once"] = function()
		local p = Progression.newProfile()
		assert(Quest.accept(p, "first_blade"))
		kill(p, 3)
		assert(Quest.turnIn(p, "first_blade", "guide"))
		assert(not Quest.turnIn(p, "first_blade", "guide") and p.coins == 20)
		assert(not Quest.accept(p, "first_blade"))
	end,
	["unfinished quest cannot be turned in"] = function()
		local p = Progression.newProfile()
		Quest.accept(p, "first_blade")
		kill(p, 2)
		assert(not Quest.turnIn(p, "first_blade", "guide") and p.coins == 0)
	end,
	["locked quest and wrong npc refused"] = function()
		local p = Progression.newProfile()
		assert(not Quest.accept(p, "sharper_edge"))
		assert(not Quest.accept(p, "nonsense"))
		Quest.accept(p, "first_blade")
		kill(p, 3)
		assert(not Quest.turnIn(p, "first_blade", "cook"))
	end,
	["any one gathered food or ore counts"] = function()
		local p = Progression.newProfile()
		finishFirst(p)
		p.quests.done.sharper_edge = true
		assert(Quest.accept(p, "earn_supper"))
		local changed = Quest.record(p, { kind = "gather", target = "copper_ore" })
		assert(changed[1] == "earn_supper" and Quest.turnIn(p, "earn_supper", "cook"))
	end,
	["upgrading before taking the quest still counts"] = function()
		local p = Progression.newProfile()
		finishFirst(p)
		p.weapon.upgrade = 1
		assert(Quest.accept(p, "sharper_edge") and Quest.turnIn(p, "sharper_edge", "blacksmith"))
	end,
	["a talk quest aimed at its own giver can be handed in straight away"] = function()
		local p = Progression.newProfile()
		p.quests.done.earn_supper = true
		assert(Quest.accept(p, "shadow_at_gate"))
		assert(p.quests.active.shadow_at_gate == 1)
		assert(Quest.turnIn(p, "shadow_at_gate", "tower_keeper"))
	end,
	["the story is one line from Pip to the stairs of the Tower"] = function()
		assert(Quest.FIRST[1] == "first_blade" and Quest.FIRST[#Quest.FIRST] == "the_thorn_golem")
		local count = 0
		for id, quest in Quests do
			count += 1
			assert(Npcs[quest.npc] and Npcs[Quest.receiver(quest)] and quest.offer ~= "" and quest.complete ~= "", id)
			for target in quest.targets do
				assert(quest.kind ~= "craft" or Recipes[target], id)
				assert(quest.kind ~= "gather" or Items[target], id)
				assert(quest.kind ~= "kill" or Loot[target], id)
				assert(quest.kind ~= "visit" or Sights[target], id)
				assert(quest.kind ~= "sail" or Ferry.dock(target), id)
				assert(quest.kind ~= "talk" or (Npcs[target] and Map.npcs[target]), id)
				assert(quest.kind ~= "buy" or Items[target], id)
			end
			for item in quest.items or {} do
				assert(Items[item], id)
			end
		end
		-- the one of Features.OpeningMode is in the other order (tests/opening.spec)
		assert(Quest.STORY[#Quest.STORY] == "the_last_warden")
		assert(count - 1 == #Quest.ORDER, "a quest hangs beside the chain")
	end,
	["a hunt for something that does not exist yet is not offered"] = function()
		local p = Progression.newProfile()
		for _, id in Quest.FIRST do
			if not Quest.possible(Quests[id]) then
				assert(not Mobs[next(Quests[id].targets)], id)
				p.quests.done[Quests[id].requires] = true
				assert(not Quest.available(p, id) and not Quest.accept(p, id), id)
			end
		end
	end,
	["nobody is sent to Elderwood before the ferry has been explained"] = function()
		local crossed = false
		for _, id in Quest.FIRST do
			local quest = Quests[id]
			local away = Map.npcs[quest.npc][1] < -3000
			assert(crossed or not away, `{id} is across the sea`)
			crossed = crossed or id == "first_crossing"
			if quest.kind == "kill" then
				local x = Map.areas[Map.hunts[next(quest.targets)]].x
				assert(crossed or x > -3000, `{id} hunts across the sea`)
			end
		end
		local p = Progression.newProfile()
		p.weapon.id = "starter_sword"
		for _, id in Quest.FIRST do
			if id == "first_crossing" then
				break
			end
			p.quests.done[id] = true
		end
		assert(Quest.accept(p, "first_crossing") and p.quests.active.first_crossing == 0)
		assert(string.find(Guide.target(p, 300, 60).label, "Ferry to Elderwood", 1, true))
		assert(string.find(Tips.current(p), "ferry", 1, true))
		assert(Guide.target(p, -4300, 9).x == Map.npcs.flight_master[1])
	end,
	["iron made before Dunmar asks for it counts"] = function()
		local p = Progression.newProfile()
		p.quests.done.shadow_at_gate = true
		p.weapons.iron_umbrella = 0
		assert(Quest.accept(p, "iron_over_wood") and p.quests.active.iron_over_wood == 1)
	end,
	["following the chain is enough to be strong and rich enough for the next step"] = function()
		local p = Progression.newProfile()
		Race.choose(p, "cindren", false)
		local function slay(kind, times)
			for _ = 1, times do
				-- unlucky: only what always falls
				Reward.kill(p, kind, function()
					return 0.999
				end)
			end
		end
		local wants = {
			iron_over_wood = 2,
			tusks_on_the_path = 3,
			howl_on_the_ridge = 5,
			horns_in_the_cloister = 7,
			the_bramble_witch = 9,
			the_thorn_golem = 10,
		}
		for _, id in Quest.FIRST do
			local quest = Quests[id]
			if not Quest.possible(quest) then
				break
			end
			assert(p.level >= (wants[id] or 1), `{id} at level {p.level}`)
			assert(Quest.accept(p, id), id)
			if quest.kind == "kill" then
				slay(next(quest.targets), quest.count)
			elseif quest.kind == "gather" then
				Quest.record(p, { kind = "gather", target = "carrot" })
			elseif id == "sharper_edge" or id == "iron_over_wood" then
				local recipe = if id == "sharper_edge" then "sword_upgrade_1" else "make_iron_greatsword"
				local rounds = 0
				while not Crafting.craft(p, recipe) do
					rounds += 1
					assert(rounds < 20, `{id}: still missing {Crafting.refuse(p, recipe)} after {rounds} slimes`)
					slay("slime", 1)
					if id == "iron_over_wood" and p.coins >= 70 then
						Shop.buy(p, "mira", "iron_bar", 4 - (p.inventory.iron_bar or 0), 5)
					end
				end
				Quest.record(p, { kind = "craft", target = recipe })
			end
			if id == "first_crossing" then
				Quest.record(p, { kind = "talk", target = "guide" })
				assert(not Quest.turnIn(p, id, "guide") and not Quest.turnIn(p, id, "flight_master"))
				Quest.record(p, { kind = "talk", target = "flight_master" })
				assert(not Quest.turnIn(p, id, "guide"), "Aeris takes it, not Pip")
			end
			assert(Quest.turnIn(p, id, Quest.receiver(quest)), id)
		end
		assert(p.level == 9 or p.level == 10, `level {p.level} at the end`)
		assert(p.weapons.iron_greatsword or p.weapon.id == "iron_greatsword")
	end,
}
