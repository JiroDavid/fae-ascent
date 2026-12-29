-- a drink or a bite at a counter, from the prompt to the save: what the sheet says is what is taken and what it does.
-- The real DrinkService runs on the small engine of tests/fake/engine
local Engine = require("./fake/engine")
local Boons = require("../src/shared/Data/Boons")
local Drink = require("../src/shared/Rules/Drink")
local Drinks = require("../src/shared/Data/Drinks")

local MENU = "Mist Tea, Moon Sake, Rice Cakes"

local function open(): (any, any, any)
	local world = Engine.world()
	local prompts = Engine.instance("ProximityPromptService")
	prompts.PromptTriggered = Engine.signal()
	local server = Engine.server(world, { services = { ProximityPromptService = prompts } })
	local home = Engine.instance("Folder", "MoonVibe")
	home.Parent = server.workspace
	local interior = Engine.instance("Folder", "Interior")
	interior:SetAttribute("Design", "tearoom")
	interior.Parent = home
	local counter = Engine.instance("Part", "Counter")
	counter:SetAttribute("Menu", MENU)
	counter.Position = Engine.Vector3.new(0, 0, 5)
	counter.Parent = interior
	local place = server.workspace
	rawset(place, "GetDescendants", function()
		return { home, interior, counter }
	end)
	rawset(place, "DescendantAdded", Engine.signal())
	rawset(place, "DescendantRemoving", Engine.signal())
	rawset(counter, "IsDescendantOf", function()
		return counter.Parent ~= nil
	end)
	server.data = server.service("PlayerDataService")
	server.data.start()
	server.service("DrinkService").start()
	return world, server, counter
end

local function enter(server, id: number, coins: number, health: number): (any, any, any)
	local player = server.join(id)
	Engine.til("the save", function()
		return server.data.get(player)
	end)
	local p, hum = server.data.get(player), player.Character:FindFirstChildOfClass("Humanoid")
	p.coins, hum.Health = coins, health
	return player, p, hum
end

local function last(server, name: string): any
	local sent = server.remotes[name].sent
	return sent[#sent]
end

local function ask(server, player, counter): { any }
	server.services.ProximityPromptService.PromptTriggered:Fire(counter.children.DrinkPrompt, player)
	return last(server, "DrinkMenu")[2]
end

return {
	["each thing on the sheet costs and does what the sheet says"] = function()
		local _, server, counter = open()
		local player, p, hum = enter(server, 7, 200, 10)
		local rows = ask(server, player, counter)
		assert(#rows == 4 and rows[4].id == Drink.ROUND, #rows)
		for i = 1, 3 do
			local row = rows[i]
			local coins, health = p.coins, hum.Health
			server.send(player, "DrinkBuy", counter, row.id)
			assert(p.coins == coins - row.price, `{row.id}: {coins - p.coins} taken, {row.price} shown`)
			assert(hum.Health == health + row.heal, `{row.id}: {hum.Health - health} health, {row.heal} shown`)
			local answer = last(server, "DrinkResult")[1]
			assert(answer.ok and answer.name == row.name and answer.price == row.price)
			Engine.wait(Drink.COOLDOWN)
		end
		local coins = p.coins
		server.send(player, "DrinkBuy", counter, Drink.ROUND)
		assert(p.coins == coins - rows[4].price and p.boon.id == "round" and p.boon.left == Boons.round.kills)
		assert(string.find(rows[4].text, Boons.round.words, 1, true))
	end,
	["two clicks buy one drink, and what is refused costs nothing"] = function()
		local world, server, counter = open()
		local player, p, hum = enter(server, 7, 30, 50)
		local price = Drinks.moon_sake.price
		server.send(player, "DrinkBuy", counter, "moon_sake")
		server.send(player, "DrinkBuy", counter, "moon_sake")
		assert(p.coins == 30 - price and hum.Health == 50 + Drinks.moon_sake.heal)
		assert(last(server, "DrinkResult")[1].text == Drink.MESSAGES.cooldown)
		Engine.wait(6)
		-- not on this menu, not a counter, not a name, too far away, too dear
		server.send(player, "DrinkBuy", counter, "ember_ale")
		server.send(player, "DrinkBuy", nil, "moon_sake")
		server.send(player, "DrinkBuy", counter, 3)
		Engine.wait(6)
		player.Character.HumanoidRootPart.Position = Engine.Vector3.new(0, 0, 40)
		server.send(player, "DrinkBuy", counter, "moon_sake")
		player.Character.HumanoidRootPart.Position = Engine.Vector3.zero
		server.send(player, "DrinkBuy", counter, Drink.ROUND)
		assert(p.coins == 30 - price and p.boon == nil)
		p.coins = price - 1
		server.send(player, "DrinkBuy", counter, "moon_sake")
		assert(p.coins == price - 1 and last(server, "DrinkResult")[1].text == Drink.MESSAGES.coins)
		Engine.wait(6)
		p.coins = 30
		hum.Health = 0
		server.send(player, "DrinkBuy", counter, "moon_sake")
		assert(p.coins == 30 and hum.Health == 0, "the dead drink")
		hum.Health = 95
		Engine.wait(6)
		server.send(player, "DrinkBuy", counter, "moon_sake")
		assert(hum.Health == 100, "more than full")
		server.leave(player)
		server.send(player, "DrinkBuy", counter, "moon_sake")
		Engine.wait(3)
		assert(Engine.saved(world, 7).slots[1].coins == 30 - price)
	end,
	["a round is paid once by one, begins an old round again and leaves a better drink alone"] = function()
		local _, server, counter = open()
		local payer, p = enter(server, 1, 200, 50)
		local guest, q, body = enter(server, 2, 40, 50)
		p.boon, q.boon = { id = "round", left = 1 }, { id = "stirrup", left = 5 }
		server.send(payer, "DrinkBuy", counter, Drink.ROUND)
		server.send(guest, "DrinkBuy", counter, Drink.ROUND)
		assert(p.coins == 200 - Drink.ROUND_PRICE and q.coins == 40)
		assert(p.boon.left == Boons.round.kills, "he paid for nothing")
		assert(q.boon.id == "stirrup" and q.boon.left == 5 and body.Health == 50 + Drink.ROUND_HEAL)
		local told = {}
		for _, one in server.remotes.DrinkResult.sent do
			if one[1].ok then
				told[one.player] = one[1]
			end
		end
		assert(string.find(told[payer].text, `next {Boons.round.kills} enemies`))
		assert(string.find(told[guest].text, "still works") and told[guest].price == nil)
	end,
}
