-- one new player goes through the whole of Floor 1 on the real services: every quest, every bounty, every recipe and
-- every counter, over the remotes that the client uses. Only the blows are left out: an enemy falls the way MobService
-- pays for it, with Reward.kill. After every step the marker, the arrow, the line at the top and the bag are checked
local Engine = require("./fake/engine")
local Bounties = require("../src/shared/Data/Bounties")
local Items = require("../src/shared/Data/Items")
local Map = require("../src/shared/Data/MapLayout")
local Npcs = require("../src/shared/Data/Npcs")
local Quests = require("../src/shared/Data/Quests")
local Races = require("../src/shared/Data/Races")
local Recipes = require("../src/shared/Data/Recipes")
local Shops = require("../src/shared/Data/Shops")
local Crafting = require("../src/shared/Rules/Crafting")
local Gear = require("../src/shared/Rules/Gear")
local Ferry = require("../src/shared/Rules/Ferry")
local Guide = require("../src/shared/Rules/Guide")
local Marks = require("../src/shared/Rules/Marks")
local Objective = require("../src/shared/Rules/Objective")
local Quest = require("../src/shared/Rules/Quest")
local Reward = require("../src/shared/Rules/Reward")
local Shop = require("../src/shared/Rules/Shop")
local Weapon = require("../src/shared/Rules/Weapon")

local ID = 7

type Play = { world: any, server: any, player: any, p: any }

local function spot(npc: string): any
	return Engine.Vector3.new(Map.npcs[npc][1], 0, Map.npcs[npc][2])
end

local function enter(play: Play)
	play.player = play.server.join(ID)
	play.p = Engine.til("the save", function()
		return play.server.data.get(play.player)
	end, 200)
end

local function open(race: string): Play
	local world = Engine.world()
	local talk
	local server = Engine.server(world, {
		stubs = {
			NpcRigService = {
				TALK = 10,
				position = spot,
				onTalk = function(fn)
					talk = fn
				end,
			},
		},
	})
	server.data = server.service("PlayerDataService")
	server.data.start()
	server.service("AnalyticsLog").start()
	server.service("SkillService").start()
	server.service("NpcService").start()
	server.service("GatherService").start()
	server.talk = function(npc, player)
		talk(npc, player)
	end
	local play = { world = world, server = server } :: Play
	enter(play)
	server.send(play.player, "ChooseRace", race)
	assert(play.p.race == race)
	return play
end

local function away(play: Play)
	play.server.leave(play.player)
	Engine.wait(3)
	enter(play)
end

-- what the client sends, a moment after the last thing so that no limit gets in the way
local function send(play: Play, remote: string, ...: any)
	Engine.wait(0.5)
	play.server.send(play.player, remote, ...)
end

local function go(play: Play, npc: string)
	play.player.Character.HumanoidRootPart.Position = spot(npc)
end

local function meet(play: Play, npc: string)
	go(play, npc)
	play.server.talk(npc, play.player)
end

local function kill(play: Play, kind: string, lucky: boolean?)
	Reward.kill(play.p, kind, function()
		return if lucky then 0 else 0.999
	end)
	play.server.data.changed(play.player)
end

local function pick(play: Play, item: string)
	for name, node in play.server.nodes() do
		if name == item then
			local prompt = node.children.ProximityPrompt
			Engine.til("the node", function()
				return prompt.Enabled
			end, 60)
			play.player.Character.HumanoidRootPart.Position = node.props.CFrame.Position
			prompt.Triggered:Fire(play.player)
			return
		end
	end
	error(`no {item} to gather`)
end

-- true for a finished job, false for one to take, nil when the marker is not over him
local function marker(p: any, npc: string): boolean?
	for _, giver in Marks.givers(p) do
		if giver.npc == npc then
			return giver.ready
		end
	end
	return nil
end

-- whom or what the arrow leads to for somebody who stands on the right island
local function arrow(p: any, x: number, z: number): any
	return Guide.target(p, x, z)
end

local function first(set: { [string]: boolean }): string
	local best: string? = nil
	for id in set do
		if not best or id < best then
			best = id
		end
	end
	return best :: string
end

local function events(play: Play, quest: any)
	if quest.kind == "kill" then
		kill(play, first(quest.targets))
	elseif quest.kind == "gather" then
		pick(play, first(quest.targets))
	elseif quest.kind == "talk" then
		meet(play, first(quest.targets))
	end
end

-- makes something the way a player does: hunts for it, buys what is sold, then goes to whoever makes it
local function make(play: Play, id: string)
	local recipe, p = Recipes[id], play.p
	for item, n in recipe.cost do
		local rounds = 0
		while (p.inventory[item] or 0) < n do
			rounds += 1
			assert(rounds < 200, `{id}: no {item}`)
			local missing = n - (p.inventory[item] or 0)
			local price = Shop.price("mira", item)
			if item ~= "slime_gel" and price and p.coins >= price * missing then
				go(play, "cook")
				send(play, "ShopBuy", "mira", item, missing)
			else
				kill(play, "slime")
			end
		end
	end
	while p.coins < recipe.coins do
		kill(play, "slime")
	end
	go(play, recipe.npc)
	send(play, "Craft", id)
end

local function wantedRecipe(p: any, quest: any): string
	for id in quest.targets do
		local made = Recipes[id].makes
		if not made or Items[made].weaponType == Items[Races[p.race].training].weaponType then
			return id
		end
	end
	error("nothing to make for this race")
end

local function rewards(quest: any): { [string]: number }
	local out = table.clone(quest.items or {})
	if quest.reward then
		out[quest.reward] = (out[quest.reward] or 0) + 1
	end
	if quest.takes then
		out[quest.takes] = (out[quest.takes] or 0) - 1
	end
	return out
end

-- hands a job in and looks at everything it pays, once
local function handIn(play: Play, id: string, quest: any, to: string)
	local p = play.p
	for npc in Npcs do
		if npc ~= to and Map.npcs[npc] then
			go(play, npc)
			send(play, "TurnInQuest", id)
		end
	end
	local coins, bag, xp, level = p.coins, table.clone(p.inventory), p.xp, p.level
	-- from across the street
	play.player.Character.HumanoidRootPart.Position = spot(to) + Engine.Vector3.new(30, 0, 0)
	send(play, "TurnInQuest", id)
	assert(p.coins == coins and not p.quests.done[id], `{id} was paid by somebody else or from afar`)
	go(play, to)
	send(play, "TurnInQuest", id)
	send(play, "TurnInQuest", id)
	assert(p.coins == coins + quest.coins, `{id}: {p.coins - coins} coins`)
	for item, n in rewards(quest) do
		assert((p.inventory[item] or 0) == math.max(0, (bag[item] or 0) + n), `{id}: {item}`)
	end
	assert(quest.xp == 0 or p.xp ~= xp or p.level > level, `{id}: no xp`)
end

local function story(race: string)
	local play = open(race)
	local server = play.server
	-- only the story: what stands beside it has tests of its own (tests/sidequests.spec)
	for id, quest in Quests do
		if not table.find(Quest.FIRST, id) then
			play.p.quests.done[id] = true
		end
	end
	for i, id in Quest.FIRST do
		local quest, p = Quests[id], play.p
		local to = Quest.receiver(quest)
		-- before it is taken: the giver has the marker, the arrow and the line, and nothing further on can be had
		assert(marker(p, quest.npc) == false, `{id}: no marker over {quest.npc}`)
		local at = Map.npcs[quest.npc]
		local lead = arrow(p, at[1] + 20, at[2])
		assert(lead.x == at[1] and lead.label == Npcs[quest.npc].name, `{id}: the arrow leads to {lead.label}`)
		local now = Objective.of(p)
		assert(now.text == `Talk to {Npcs[quest.npc].name}` and now.npc == quest.npc and not now.finished, id)
		for j = i + 1, #Quest.FIRST do
			go(play, Quests[Quest.FIRST[j]].npc)
			send(play, "AcceptQuest", Quest.FIRST[j])
		end
		assert(next(p.quests.active) == nil, `after {Quest.FIRST[i - 1]} something else than {id} can be taken`)
		-- work that nobody has asked for yet
		if quest.kind ~= "craft" then
			events(play, quest)
			assert(p.quests.active[id] == nil and not p.quests.done[id], id)
		end
		go(play, quest.npc)
		send(play, "TurnInQuest", id)
		send(play, "AcceptQuest", id)
		send(play, "AcceptQuest", id)
		assert(p.quests.active[id], `{id} cannot be taken`)
		away(play)
		p = play.p
		-- on the way
		local steps = 0
		while p.quests.active[id] < quest.count do
			local progress = p.quests.active[id]
			assert(marker(p, to) == nil, `{id}: {to} has a marker too early`)
			now = Objective.of(p)
			assert(now.text and string.find(now.text, quest.task, 1, true) and not now.finished, `{id}: {now.text}`)
			assert(quest.count == 1 or string.find(now.text, `{progress} of {quest.count}`), now.text)
			if quest.kind == "kill" then
				local field = Map.areas[Map.hunts[first(quest.targets)]]
				assert(arrow(p, field.x, field.z).label == field.name, id)
			end
			go(play, to)
			send(play, "TurnInQuest", id)
			assert(p.quests.active[id] == progress and not p.quests.done[id], `{id} was paid unfinished`)
			if quest.kind == "craft" then
				make(play, wantedRecipe(p, quest))
			else
				events(play, quest)
			end
			assert(p.quests.active[id] == progress + 1, `{id} does not count`)
			steps += 1
			if steps == 1 then
				away(play)
				p = play.p
				assert(p.quests.active[id] == progress + 1, `{id} is forgotten`)
			end
		end
		-- done
		assert(marker(p, to) == true, `{id}: no marker over {to}`)
		now = Objective.of(p)
		assert(now.text == `Return to {Npcs[to].name}` and now.finished and now.npc == to and now.ready >= 1, id)
		at = Map.npcs[to]
		assert(arrow(p, at[1] + 20, at[2]).label == Npcs[to].name, id)
		if quest.kind ~= "craft" then
			events(play, quest)
			assert(p.quests.active[id] == quest.count, `{id} counts too far`)
		end
		handIn(play, id, quest, to)
		assert(p.quests.done[id] and not p.quests.active[id], id)
		go(play, quest.npc)
		send(play, "AcceptQuest", id)
		assert(not p.quests.active[id], `{id} can be taken twice`)
		away(play)
		assert(play.p.quests.done[id], `{id} is not kept`)
	end
	local p = play.p
	assert(Guide.target(p, 0, 0) == nil and p.inventory.golem_seal == 1)
	assert(not p.inventory.pip_letter and not p.inventory.gate_shard, "a letter stays in the bag")
	assert(#server.errors == 0, server.errors[1])
end

return {
	["the whole story of Floor 1, one quest after the other, with every wrong turn on the way"] = function()
		story("terran")
	end,
	["it is the same for every race"] = function()
		for race in Races do
			if race ~= "terran" then
				story(race)
			end
		end
	end,
	["every bounty counts without being taken, is paid by its giver and only once"] = function()
		local play = open("undra")
		play.p.level = 9
		for id in Quests do
			play.p.quests.done[id] = true
		end
		for id, bounty in Bounties do
			local p = play.p
			p.bounties.active, p.bounties.done = { [id] = 0 }, {}
			-- no midnight comes in between
			p.bounties.day, p.bounties.week = 1e6, 1e6
			assert(Npcs[bounty.npc] and Map.npcs[bounty.npc], id)
			for n = 1, bounty.count do
				assert(marker(p, bounty.npc) == nil, id)
				assert(Objective.of(p).text == `{bounty.task}, {n - 1} of {bounty.count}`, id)
				events(play, bounty)
				if n == 1 then
					away(play)
					p = play.p
				end
				assert(p.bounties.active[id] == n, `{id}: {p.bounties.active[id]} of {n}`)
			end
			assert(marker(p, bounty.npc) == true, id)
			local now = Objective.of(p)
			assert(now.text == `Return to {Npcs[bounty.npc].name}` and now.npc == bounty.npc and now.ready == 1, id)
			handIn(play, id, bounty, bounty.npc)
			assert(p.bounties.done[id] and next(p.bounties.active) == nil, id)
		end
	end,
	["a bounty that is done is the line at the top, not the first one by name"] = function()
		local play = open("undra")
		for id in Quests do
			play.p.quests.done[id] = true
		end
		play.p.bounties.active = { daily_boars = 2, daily_wolves = Bounties.daily_wolves.count }
		local now = Objective.of(play.p)
		assert(now.finished and now.text == "Return to Aeris the Windwarden" and now.npc == "flight_master")
	end,
	["one carrot serves the quest and the bounty, and one boar both hunts"] = function()
		local play = open("felyn")
		local p = play.p
		p.quests.done = { first_blade = true, sharper_edge = true }
		p.quests.active = { earn_supper = 0 }
		p.bounties.active = { daily_carrots = 0, daily_boars = 0, weekly_wilds = 0 }
		p.bounties.day, p.bounties.week = 1e6, 1e6
		pick(play, "carrot")
		assert(p.quests.active.earn_supper == 1 and p.bounties.active.daily_carrots == 1)
		assert(p.inventory.carrot == 1, "the carrot stays with him")
		p.quests.active = { tusks_on_the_path = 0 }
		kill(play, "boar")
		assert(p.quests.active.tusks_on_the_path == 1)
		assert(p.bounties.active.daily_boars == 1 and p.bounties.active.weekly_wilds == 1)
	end,
	["the first upgrade taken at Nimwe, before or after Dunmar asks, leaves nobody stuck"] = function()
		for _, asked in { false, true } do
			local play = open("cindren")
			local p = play.p
			p.quests.done = { first_blade = true }
			p.inventory.pip_letter, p.inventory.briar_seed, p.coins = 1, 3, 10
			local function ask()
				go(play, "blacksmith")
				send(play, "AcceptQuest", "sharper_edge")
			end
			if asked then
				ask()
			end
			go(play, "elf_weaver")
			send(play, "Craft", "bound_upgrade_1")
			assert(p.weapon.upgrade == 1)
			if not asked then
				ask()
			end
			assert(p.quests.active.sharper_edge == 1, "Dunmar waits for a step that is already made")
			go(play, "blacksmith")
			send(play, "TurnInQuest", "sharper_edge")
			assert(p.quests.done.sharper_edge)
		end
	end,
	["every recipe is made by its maker for its price, by nobody else, and once where one is enough"] = function()
		for id, recipe in Recipes do
			-- the boss weapons wait behind their switch, tests/gear.spec
			if recipe.makes and Gear.hidden(recipe.makes) then
				continue
			end
			local made = recipe.makes and Items[recipe.makes]
			local race = nil
			for one in Races do
				if not made or not made.weaponType or Weapon.canUse(one, recipe.makes) then
					race = one
				end
			end
			assert(race, `nobody can make {id}`)
			local play = open(race)
			local p = play.p
			p.level, p.coins = 10, recipe.coins * 2
			p.weapon.upgrade = recipe.upgradeFrom or 0
			for item, n in recipe.cost do
				p.inventory[item] = n * 2
			end
			for npc in Npcs do
				if npc ~= recipe.npc then
					go(play, npc)
					send(play, "Craft", id)
				end
			end
			assert(p.coins == recipe.coins * 2, `{id} is made by somebody else`)
			go(play, recipe.npc)
			p.coins = recipe.coins - 1
			send(play, "Craft", id)
			assert(p.coins == recipe.coins - 1, `{id} is made on credit`)
			p.coins = recipe.coins * 2
			send(play, "Craft", id)
			assert(p.coins == recipe.coins, `{id} costs {recipe.coins * 2 - p.coins}`)
			for item, n in recipe.cost do
				assert(p.inventory[item] == n, `{id}: {item}`)
			end
			if made then
				assert(
					if made.kind == "weapon" then Crafting.owned(p, recipe.makes) else p.inventory[recipe.makes] >= 1,
					id
				)
			else
				assert(p.weapon.upgrade == recipe.upgradeFrom :: number + 1, id)
			end
			send(play, "Craft", id)
			local again = made ~= nil and made.kind == "food"
			assert(p.coins == (if again then 0 else recipe.coins), `{id} a second time`)
			away(play)
			assert(play.p.coins == p.coins, id)
		end
	end,
	["every counter sells each thing for its price and buys what has a value, with any number in the bag"] = function()
		local play = open("noxling")
		local p = play.p
		p.quests.done[Shop.SEAL] = true
		for shopId, shop in Shops do
			-- the counter without a sign is in tests/fame.spec
			if shop.daily then
				continue
			end
			for _, ware in shop.wares do
				p.inventory[ware.item] = nil
				local cost = Shop.cost(p, shopId, ware.item)
				p.coins = cost
				go(play, if shop.npc == "cook" then "elf_weaver" else "cook")
				send(play, "ShopBuy", shopId, ware.item, 1)
				assert(p.coins == cost, `{shopId} sells from afar`)
				go(play, shop.npc)
				send(play, "ShopBuy", shopId, ware.item, 1)
				assert(p.coins == 0 and p.inventory[ware.item] == 1, `{shopId}: {ware.item}`)
				send(play, "ShopBuy", shopId, ware.item, 1)
				assert(p.coins == 0 and p.inventory[ware.item] == 1, `{shopId}: {ware.item} for nothing`)
			end
			for id, item in Items do
				p.inventory[id], p.coins = 100000, 0
				send(play, "ShopSell", shopId, id, Shop.MOST)
				assert(p.coins == (item.value or 0) * Shop.MOST, `{shopId} pays {p.coins} for {id}`)
				assert(p.inventory[id] == 100000 - (if item.value then Shop.MOST else 0), id)
				local price = Shop.price(shopId, id)
				assert(not price or not item.value or price > item.value, `{id} can be sold for more than it costs`)
			end
		end
		-- a bag that holds everything there is takes one more, and all of it is still there tomorrow
		pick(play, "carrot")
		assert(
			p.inventory.carrot == 100000 - Shop.MOST * 5 + 1 or p.inventory.carrot == 100000 - Shop.MOST + 1,
			p.inventory.carrot
		)
		local held = p.inventory.carrot
		away(play)
		assert(play.p.inventory.carrot == held)
	end,
	["nobody is sent to an island without a ferry"] = function()
		for id, quest in Quests do
			for _, npc in { quest.npc, Quest.receiver(quest) } do
				assert(Ferry.nearest(Map.npcs[npc][1], Map.npcs[npc][2]), id)
			end
		end
	end,
}
