-- the statistics are complete and say nothing about who somebody is. The services need the engine, so they are read
local fs = require("@lune/fs")
local FloorFunnel = require("../src/shared/Data/FloorFunnel")
local Bounties = require("../src/shared/Data/Bounties")
local Drinks = require("../src/shared/Data/Drinks")
local Engine = require("./fake/engine")
local Funnel = require("../src/shared/Data/Funnel")
local Mobs = require("../src/shared/Data/Mobs")
local NewMobs = require("../src/shared/Data/NewMobs")
local Items = require("../src/shared/Data/Items")
local Quests = require("../src/shared/Data/Quests")
local Races = require("../src/shared/Data/Races")
local Recipes = require("../src/shared/Data/Recipes")
local Shops = require("../src/shared/Data/Shops")
local Skills = require("../src/shared/Data/Skills")
local Quest = require("../src/shared/Rules/Quest")

local Map = require("../src/shared/Data/MapLayout")
local Progression = require("../src/shared/Rules/Progression")

local FOLDER = "src/server/Services/"
local sources: { [string]: string } = {}
for _, file in fs.readDir(FOLDER) do
	if string.sub(file, -5) == ".luau" then
		sources[file] = fs.readFile(FOLDER .. file)
	end
end

-- every call of AnalyticsLog with all of its arguments
local function calls(): { { file: string, name: string, text: string } }
	local out = {}
	for file, source in sources do
		for name, text in string.gmatch(source, "AnalyticsLog%.(%w+)(%b())") do
			table.insert(out, { file = file, name = name, text = text })
		end
	end
	return out
end

local function sent(name: string, words: string): boolean
	for _, call in calls() do
		if call.name == name and string.find(call.text, words, 1, true) then
			return true
		end
	end
	return false
end

local ID = 4711

-- a server with a player whose save is there
local function open(world, options)
	local server = Engine.server(world, options)
	server.data = server.service("PlayerDataService")
	server.data.start()
	server.log = server.service("AnalyticsLog")
	server.log.start()
	server.service("NpcService").start()
	server.service("SkillService").start()
	local player = server.join(ID)
	Engine.til("the save", function()
		return server.data.get(player)
	end, 200)
	-- the first step waits for the save a second at a time
	Engine.wait(3)
	return server, player, server.data.get(player)
end

-- the names of one kind of event, in the order they were sent
local function names(server, kind: string, at: number): { any }
	local out = {}
	for _, one in server.analytics do
		if one.name == kind then
			table.insert(out, one.args[at])
		end
	end
	return out
end

local function live(server, player, p)
	server.send(player, "ChooseRace", "terran")
	server.send(player, "Lesson", "move")
	server.send(player, "AcceptQuest", "first_blade")
	p.quests.active.first_blade = 3
	server.send(player, "TurnInQuest", "first_blade")
	p.inventory.slime_gel = 3
	server.send(player, "Craft", "sword_upgrade_1")
	server.log.coins(player, 250, p.coins, "bramble_witch")
end

return {
	["nothing is sent from Studio or the lab, and no step is used up there"] = function()
		for _, options in { { studio = true }, { lab = true } } do
			local world = Engine.world()
			-- in Studio ProfileStore first looks whether there are data stores, the engine has none of that
			local server = Engine.server(world, options)
			local account = Progression.newAccount()
			server.data = server.service("PlayerDataService")
			server.data.account = function()
				return account
			end
			server.data.get = function()
				return account.slots[1]
			end
			local log = server.service("AnalyticsLog")
			log.start()
			local player = server.join(ID)
			log.step(player, "join")
			log.floor(player, "choose race")
			log.event(player, "Fell")
			log.coins(player, 20, 20, "slime")
			server.leave(player)
			Engine.wait(130)
			assert(#server.analytics == 0 and next(account.seen) == nil)
		end
	end,
	["a new player walks through the first steps in order, each of them once in his life"] = function()
		local world = Engine.world()
		local server, player, p = open(world)
		live(server, player, p)
		live(server, player, p)
		local steps = names(server, "LogOnboardingFunnelStepEvent", 2)
		local want = {
			"join",
			"choose race",
			"first lesson",
			"accept first quest",
			"first quest handed in",
			"first forge",
			"first boss",
		}
		assert(table.concat(steps, ", ") == table.concat(want, ", "), table.concat(steps, ", "))
		for i, number in names(server, "LogOnboardingFunnelStepEvent", 1) do
			assert(Funnel[number] == steps[i])
		end
		for _, one in server.analytics do
			if one.name == "LogFunnelStepEvent" then
				local funnel, _, number, name, fields = table.unpack(one.args)
				assert(funnel == "Floor 1" and FloorFunnel[number] == name)
				assert(name ~= "choose race" or fields.CustomField01 == "Race - terran")
			end
		end
		server.leave(player)
		Engine.wait(3)
		local again = open(world)
		assert(#names(again, "LogOnboardingFunnelStepEvent", 2) == 0, "a step is counted again")
	end,
	["coins are sent once a minute, by source and use, with what was left in the bag"] = function()
		local world = Engine.world()
		local server, player, p = open(world)
		p.race, p.coins = "terran", 100
		for _ = 1, 30 do
			p.coins += 5
			server.log.coins(player, 5, p.coins, "slime")
		end
		server.send(player, "ShopBuy", "mira", "carrot", 3)
		Engine.wait(1)
		server.send(player, "ShopBuy", "mira", "carrot", 2)
		assert(#names(server, "LogEconomyEvent", 1) == 0, "too soon")
		Engine.til("the minute", function()
			return #names(server, "LogEconomyEvent", 1) == 2
		end, 80)
		local seen = {}
		for _, one in server.analytics do
			if one.name == "LogEconomyEvent" then
				local flow, currency, amount, balance, kind, sku, fields = table.unpack(one.args)
				assert(currency == "Coins" and amount > 0)
				assert(fields.CustomField01 == "Race - terran" and fields.CustomField02 == "Level - 1")
				seen[sku] = `{flow.Name} {amount} {balance} {kind}`
			end
		end
		assert(seen.slime == "Source 150 250 Gameplay", seen.slime)
		assert(seen.carrot == "Sink 20 230 Shop", seen.carrot)
		-- what is still open when he leaves is sent then
		server.send(player, "ShopBuy", "mira", "carrot", 1)
		server.leave(player)
		assert(#names(server, "LogEconomyEvent", 1) == 3)
	end,
	["a crowd stays under what Roblox takes in a minute, and the steps still get through"] = function()
		local world = Engine.world()
		local server, player = open(world)
		local before = #server.analytics
		for _ = 1, 500 do
			server.log.event(player, "Fell", 1, { "Enemy - slime" })
		end
		server.log.step(player, "first gather")
		local most = 120 + 20
		assert(#server.analytics - before <= most, #server.analytics - before)
		assert(table.find(names(server, "LogOnboardingFunnelStepEvent", 2), "first gather"))
		-- the ones without room come a minute later
		Engine.wait(125)
		assert(#server.analytics - before > most)
	end,
	["nothing that is sent says who somebody is"] = function()
		local world = Engine.world()
		local server, player, p = open(world)
		live(server, player, p)
		server.leave(player)
		assert(#server.analytics > 10)
		local function look(value)
			if type(value) == "table" then
				for key, one in value do
					look(key)
					look(one)
				end
			else
				assert(not string.find(tostring(value), tostring(ID), 1, true), tostring(value))
			end
		end
		for _, one in server.analytics do
			look(one.args)
		end
	end,
	["names and fields stay inside the limits of the dashboard"] = function()
		local events = { ["First time"] = true, ["Level reached"] = true, ["Enemies defeated"] = true }
		for _, call in calls() do
			local name = if call.name == "event" then string.match(call.text, '"([^"]+)"') else nil
			if name then
				events[name] = true
			end
		end
		local function size(t)
			local n = 0
			for _ in t do
				n += 1
			end
			return n
		end
		assert(size(events) <= 100)
		-- every combination of fields that can ever be sent, the race times what comes with it
		local races, bands = size(Races) + 1, {}
		local log = Engine.server(Engine.world()).service("AnalyticsLog")
		for level = 1, 200 do
			bands[log.band(level)] = true
		end
		local fields = 0
		for _, road in Map.areas do
			fields += if road.levels then 1 else 0
		end
		local all = races * size(bands) * (size(Mobs) + fields + 1)
		all += races * (size(Quests) + size(Bounties) + size(Recipes) + size(Mobs) + #Funnel + size(bands))
		all += size(Skills) + races
		assert(all < 8000, `{all} combinations`)
		-- what coins come from and go to: the dashboard shows the first hundred by name
		local skus = {}
		for _, set in { Mobs, Quests, Bounties } do
			for id, one in set do
				-- one that pays nothing is never named
				if (one :: any).coins ~= 0 and not NewMobs.replaces[id] then
					local line = (one :: any).line
					skus[if (one :: any).fight then "boss" elseif line then `{line}_quest` else id] = true
				end
			end
		end
		for id, recipe in Recipes do
			local made = recipe.makes and Items[recipe.makes]
			local name = if made and made.set
				then "boss_gear"
				elseif made and made.kind == "weapon" then `make_{made.tier}_weapon`
				else id
			skus[name] = if recipe.coins > 0 then true else nil
		end
		for _, shop in Shops do
			for _, ware in shop.wares do
				skus[if shop.daily and not Items[ware.item].value then "market" else ware.item] = true
			end
		end
		for _, drink in Drinks do
			skus[drink.kind] = true
		end
		assert(size(skus) <= 100, `{size(skus)} sources and uses`)
	end,
	["every first step is counted somewhere"] = function()
		for _, step in Funnel do
			assert(sent("step", `"{step}"`), step)
		end
	end,
	["the floor is counted from the race to the last quest, taken and finished"] = function()
		assert(#FloorFunnel == 1 + 2 * #Quest.STORY and #FloorFunnel <= 100)
		assert(FloorFunnel[#FloorFunnel] == "finish the_last_warden")
		assert(sent("floor", '"choose race"') and sent("floor", '"take " .. id') and sent("floor", '"finish " .. id'))
	end,
	["a fall says which enemy it was and at what level"] = function()
		assert(sent("event", '"Enemy - " .. cause('), "no enemy")
		assert(sent("event", "AnalyticsLog.band("), "no level")
	end,
	["whoever moves coins in the save reports it"] = function()
		for file, source in sources do
			local moves = string.find(source, "%.coins [-+]=")
				or string.find(source, "Reward%.kill")
				or string.find(source, "Shop%.buy")
				or string.find(source, "Crafting%.craft")
				or string.find(source, "Quest%.turnIn")
				or string.find(source, "Drink%.pay")
			-- PlayerDataService only does it for the Studio test event
			if moves and file ~= "PlayerDataService.luau" then
				assert(string.find(source, "AnalyticsLog.coins(", 1, true), file)
			end
		end
	end,
	["no event carries a name, an id or anything somebody typed"] = function()
		for _, call in calls() do
			for _, word in { "UserId", "DisplayName", "player.Name", "Text", "Locale", "Position" } do
				assert(not string.find(call.text, word, 1, true), `{call.file}: {call.text}`)
			end
		end
		local log = sources["AnalyticsLog.luau"]
		for _, word in { "UserId", "DisplayName", "player.Name" } do
			assert(not string.find(log, word, 1, true), word)
		end
	end,
	["nothing goes past AnalyticsLog"] = function()
		for file, source in sources do
			assert(file == "AnalyticsLog.luau" or not string.find(source, '"AnalyticsService"', 1, true), file)
		end
	end,
}
