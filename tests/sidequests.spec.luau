-- the jobs beside the story: those of the islands and the line of every race
local Map = require("../src/shared/Data/MapLayout")
local Mobs = require("../src/shared/Data/Mobs")
local NewMobs = require("../src/shared/Data/NewMobs")
local Quests = require("../src/shared/Data/Quests")
local Races = require("../src/shared/Data/Races")
local Recipes = require("../src/shared/Data/Recipes")
local SideQuests = require("../src/shared/Data/SideQuests")
local Sights = require("../src/shared/Data/Sights")
local Trainings = require("../src/shared/Data/Trainings")
local Guide = require("../src/shared/Rules/Guide")
local Objective = require("../src/shared/Rules/Objective")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Visit = require("../src/shared/Rules/Visit")

local areas, hunts = table.clone(Map.areas), table.clone(Map.hunts)
NewMobs.apply(areas :: any, hunts)

local function size(set)
	local n = 0
	for _ in set do
		n += 1
	end
	return n
end

local function climber(race: string, level: number)
	local p = Progression.newProfile()
	Progression.setRace(p, race)
	p.level = level
	p.weapon.id = Races[race].training
	p.quests.done.first_crossing = true
	return p
end

return {
	["every race has a line of five from its own trainer, one step after the other"] = function()
		for race in Races do
			for i = 1, 5 do
				local quest = Quests[`{race}_{i}`]
				assert(quest and quest.race == race and quest.line == "race", `{race}_{i}`)
				assert(quest.npc == Trainings[race].trainer, `{race}_{i} is given by {quest.npc}`)
				assert(quest.requires == (if i == 1 then "first_crossing" else `{race}_{i - 1}`))
			end
			assert(not Quests[`{race}_6`])
		end
	end,
	["nothing in the story waits for a job beside it"] = function()
		for id, quest in Quests do
			for _, before in { quest.requires, quest.openingRequires } do
				assert(Quests[before], `{id} waits for {before}, which does not exist`)
				assert(quest.line or not Quests[before].line, `{id} waits for {before}`)
			end
		end
	end,
	["every job can be done: its places, people and enemies are there"] = function()
		for id, quest in SideQuests do
			local once = quest.kind == "visit" or quest.kind == "sail" or quest.kind == "talk"
			assert(not once or quest.count == size(quest.targets), `{id} asks for {quest.count}`)
			for target in quest.targets do
				if quest.kind == "kill" then
					assert(hunts[target] and areas[hunts[target]], `{id}: no {target} in the world`)
					assert(target == "bandit" or Mobs[target], `{id}: {target} is no enemy`)
				elseif quest.kind == "visit" then
					assert(Sights[target], `{id}: {target}`)
				end
			end
			if quest.kind == "parry" then
				assert(areas[quest.hunt], id)
			end
			assert(quest.within == nil or areas[quest.within], id)
			assert(quest.xp > 0 and quest.xp <= Progression.xpToNext(quest.level) * 0.6, `{id} pays {quest.xp}`)
		end
	end,
	["every place of a visit stands on its ground, and no two share it"] = function()
		for id, sight in Sights do
			local off = math.abs(Map.height(sight.x, sight.z) - sight.y)
			assert(off < Visit.FLOOR, `{id} is {off} studs off the ground`)
			assert(Visit.at(sight.x, sight.y + 3, sight.z) == id, id)
			assert(Visit.at(sight.x, sight.y + 60, sight.z) == nil, `{id} counts from the air`)
		end
	end,
	["the arrow to an ingredient leads to the easiest field that has it, whatever else drops it"] = function()
		local wereAreas, wereHunts = table.clone(Map.areas), table.clone(Map.hunts)
		NewMobs.apply(Map.areas :: any, Map.hunts)
		local found = {}
		local ok, err = pcall(function()
			for _, item in { "oni_horn", "wolf_pelt", "wendigo_antler" } do
				found[item] = Guide.source(item).label
			end
		end)
		for live, were in { [Map.areas] = wereAreas, [Map.hunts] = wereHunts } :: any do
			table.clear(live)
			for key, value in were do
				live[key] = value
			end
		end
		assert(ok, err)
		for item, label in found do
			assert(label ~= "Slag Flats" and label ~= "Moonlit Shore", `{item}: {label}`)
		end
	end,
	["somebody with a bounty to take back is never just a talker"] = function()
		local p = climber("umbral", 8)
		for _, id in Quest.ORDER do
			p.quests.done[id] = true
		end
		assert(not Quest.business(p, "guide"))
		p.bounties.active.daily_meadow = 1
		assert(Quest.business(p, require("../src/shared/Data/Bounties").daily_meadow.npc))
	end,
	["an upgrade further up the ladder is led to step by step"] = function()
		for step = 0, 2 do
			local p = climber("umbral", 9)
			p.weapon.upgrade, p.coins = step, 5000
			assert(Quest.accept(p, "show_me_the_edge"))
			for _, prefix in { "sword_upgrade", "bound_upgrade" } do
				local recipe = Recipes[`{prefix}_{step + 1}`]
				for item, n in recipe.cost do
					p.inventory[item] = n
				end
			end
			local docks = { Map.npcs.blacksmith, Map.npcs.elf_weaver }
			local there = false
			for _, at in docks do
				local target = Guide.target(p, at[1], at[2]) :: any
				there = there or (target.x == at[1] and target.z == at[2])
			end
			assert(there, `nobody is pointed out at +{step}`)
		end
	end,
	["the canal is reached from Mirror Lake, and standing there is no reason for a ferry"] = function()
		local p = climber("terran", 12)
		for id, quest in Quests do
			if quest.kind == "visit" and quest.targets.willow_canal then
				p.quests.active[id], p.quests.follow = 0, id
				p.quests.seen = { [id] = {} }
				for target in quest.targets do
					p.quests.seen[id][target] = if target ~= "willow_canal" then true else nil
				end
				local spawn = Guide.target(p, Map.spawn[1], Map.spawn[2]) :: any
				assert(string.find(spawn.label, "Mirror Lake"), spawn.label)
				local canal = Sights.willow_canal
				assert((Guide.target(p, canal.x, canal.z) :: any).label == canal.name)
				return
			end
		end
		error("nobody asks for the canal")
	end,
	["a field that is gone leaves no arrow, and no error"] = function()
		local p = climber("cindren", 14)
		p.quests.active.cindren_5, p.quests.follow = 0, "cindren_5"
		assert(not Map.areas.slag and Guide.target(p, 0, 0) == nil)
	end,
	["the marker stands over nobody while the line says to fight"] = function()
		local p = climber("cindren", 6)
		p.quests.active.four_bows, p.quests.follow = 0, "four_bows"
		assert(Objective.of(p).text and Objective.of(p).npc == nil)
	end,
	["a job opens with its level and only for its race"] = function()
		local p = climber("umbral", 3)
		assert(Quest.available(p, "umbral_1") and not Quest.available(p, "cindren_1"))
		assert(not Quest.available(p, "umbral_2") and not Quest.accept(p, "four_bows"))
		p.level = 4
		assert(Quest.available(p, "four_bows"))
		p.quests.done = {}
		assert(not Quest.available(p, "umbral_1"), "nobody knows the ferry yet")
	end,
	["each of several places counts once, in any order"] = function()
		local p = climber("terran", 5)
		assert(Quest.accept(p, "full_moon_walk"))
		local function see(id)
			return #Quest.record(p, { kind = "visit", target = id })
		end
		assert(see("moon_temple") == 1 and see("moon_temple") == 0 and see("fountain") == 0)
		assert(see("lantern_hill") == 1 and p.quests.active.full_moon_walk == 2)
		local shrine = Sights.moon_shrine
		assert(Guide.target(p, shrine.x, shrine.z).label == shrine.name, "the arrow leads to what is left")
		assert(see("moon_shrine") == 1 and Quest.turnIn(p, "full_moon_walk", "shiori"))
		assert(p.quests.seen.full_moon_walk == nil)
	end,
	["people who are asked get the marker one after the other, the giver gets it at the end"] = function()
		local p = climber("umbral", 8)
		assert(Quest.accept(p, "the_fourth_shelf"))
		local first = Objective.of(p).npc
		assert(first and Quests.the_fourth_shelf.targets[first])
		Quest.record(p, { kind = "talk", target = first })
		assert(Objective.of(p).npc ~= first and Objective.of(p).npc ~= "mirelle")
		for target in Quests.the_fourth_shelf.targets do
			Quest.record(p, { kind = "talk", target = target })
		end
		assert(Objective.of(p).npc == "mirelle" and Objective.of(p).finished)
	end,
	["a job that is taken is followed, and it can be let go for the story"] = function()
		local p = climber("felyn", 4)
		for _, id in Quest.STORY do
			p.quests.done[id] = if id ~= "tusks_on_the_path" then true else nil
		end
		p.quests.active.tusks_on_the_path = 0
		assert(Quest.accept(p, "four_bows") and p.quests.follow == "four_bows")
		assert(string.find(Objective.of(p).text, Quests.four_bows.task, 1, true))
		assert(Quest.follow(p, "") and string.find(Objective.of(p).text, "Boars", 1, true))
		assert(not Quest.follow(p, "pips_tour") and not Quest.follow(p, 3) and not Quest.follow(p, "nonsense"))
		assert(Quest.follow(p, "four_bows"))
		for _, dock in { "elderwood", "forge", "moonmere" } do
			Quest.record(p, { kind = "sail", target = dock })
		end
		assert(Quest.turnIn(p, "four_bows", "corin") and p.quests.follow == nil)
	end,
	["a perfect block counts only in the field it is asked for"] = function()
		local p = climber("cindren", 14)
		p.quests.active.cindren_5 = 0
		assert(#Quest.record(p, { kind = "parry", target = "boar", field = "woods" }) == 0)
		assert(#Quest.record(p, { kind = "parry", target = "slag_oni", field = "slag" }) == 1)
		p.quests.active = { hold_your_ground = 0 }
		assert(#Quest.record(p, { kind = "parry", target = "slime" }) == 1, "anywhere will do for Varro")
	end,
	["whoever has no work, no counter and no bench only talks"] = function()
		local p = climber("noxling", 1)
		assert(not Quest.business(p, "varro") and Quest.business(p, "cook") and Quest.business(p, "blacksmith"))
		p.level = 4
		assert(Quest.business(p, "varro"))
		p.quests.active.the_fourth_shelf = 0
		assert(Quest.business(p, "kaida"), "she is the one to be asked")
	end,
	["with story and jobs a climber reaches the stairs of the Tower at level 15"] = function()
		local function reached(beside: boolean): number
			local p = climber("undra", 1)
			for id, quest in Quests do
				if (quest.line and not beside) or quest.opening or (quest.race and quest.race ~= "undra") then
					continue
				end
				p.quests.active[id] = quest.count
				Progression.addXp(p, quest.xp)
				if quest.kind == "kill" then
					for target in quest.targets do
						local mob = Mobs[target]
						Progression.addXp(p, (mob :: any).xp * quest.count)
					end
				end
			end
			return p.level
		end
		local alone, all = reached(false), reached(true)
		assert(alone >= 13 and alone <= 15, `the story alone ends at {alone}`)
		assert(all >= 15 and all <= 18, `with everything it ends at {all}`)
	end,
}
