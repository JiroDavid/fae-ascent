--!strict
-- Drinks and food (consumables) at inn, tavern, tea room, bakery and kitchen counters. Every interior Counter in a
-- serving design gets a "Buy a drink", "Buy food" or "Buy food or drink" prompt. Triggering it sends that counter's offers to the player; picking one fires DrinkBuy back, and the server
-- checks the counter, distance, offer, cooldown, rate and coins (Rules/Drink) before taking the coins and topping up
-- a little health. The answer comes back on DrinkResult for the client's toast.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Boons = require(ReplicatedStorage.Shared.Data.Boons)
local Drinks = require(ReplicatedStorage.Shared.Data.Drinks)
local Features = require(ReplicatedStorage.Shared.Features)
local Boon = require(ReplicatedStorage.Shared.Rules.Boon)
local Drink = require(ReplicatedStorage.Shared.Rules.Drink)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)

local PROMPT = "DrinkPrompt"
-- interior designs whose counters pour drinks: inns, taverns, tea rooms and brew halls
local POURS = {
	alehall = true,
	guildhall = true,
	brewery = true,
	bunkhouse = true,
	teahouse = true,
	elderinn = true,
	izakaya = true,
	tearoom = true,
	elderbakery = true,
	moonkitchen = true,
	moonbath = true,
	elderbath = true,
	forgekitchen = true,
}
local HOMELANDS = { ForgeVibe = "Forge", ElderVibe = "Elder", MoonVibe = "Moon" }

local DrinkService = {}

local menuEvent: RemoteEvent
local buyEvent: RemoteEvent
local resultEvent: RemoteEvent
local lastDrink: { [Player]: number } = {}
-- when each counter poured its last round
local rounds: { [BasePart]: number } = {}
local requests: { [Player]: { number } } = {}
local counters: { [BasePart]: { string } } = {}

local function homelandOf(inst: Instance): string?
	local node: Instance? = inst
	while node and node ~= workspace do
		local h = HOMELANDS[node.Name]
		if h and node.Parent == workspace then
			return h
		end
		node = node.Parent
	end
	return nil
end

local function designOf(counter: Instance): string?
	local interior = counter.Parent
	if interior and interior.Name == "Interior" and interior:IsA("Folder") then
		local d = interior:GetAttribute("Design")
		return if typeof(d) == "string" then d else nil
	end
	return nil
end

-- not G, which opens the menu. On a pad it borrows a skill while no fight runs, see client/PadKeys
local function keys(prompt: ProximityPrompt)
	prompt.KeyboardKeyCode, prompt.GamepadKeyCode = Enum.KeyCode.Five, Enum.KeyCode.ButtonY
end

local function offer(counter: Instance)
	if not counter:IsA("BasePart") or counter.Name ~= "Counter" or counters[counter] then
		return
	end
	local design = designOf(counter)
	if not design or not POURS[design] then
		return
	end
	local menu = counter:GetAttribute("Menu")
	local offers = Drink.offers(if typeof(menu) == "string" then menu else nil, homelandOf(counter))
	if #offers == 0 then
		return
	end
	counters[counter] = offers
	local existing = counter:FindFirstChild(PROMPT)
	if existing and existing:IsA("ProximityPrompt") then
		existing.ActionText = Drink.actionText(offers)
		keys(existing)
		return
	end
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = PROMPT
	prompt.ActionText = Drink.actionText(offers)
	prompt.ObjectText = "Counter"
	prompt.MaxActivationDistance = 8
	prompt.RequiresLineOfSight = false
	keys(prompt)
	prompt.Parent = counter
end

-- endless for the dead, who neither pay nor drink
local function distanceTo(player: Player, part: BasePart): number
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local hum = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not hum or hum.Health <= 0 then
		return math.huge
	end
	return (root.Position - part.Position).Magnitude
end

local function allowed(player: Player): boolean
	local times = requests[player]
	if not times then
		times = {}
		requests[player] = times
	end
	return RateLimit.allow(times, os.clock(), 6, 5)
end

local function heal(player: Player, amount: number)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 and amount > 0 then
		humanoid.Health = math.min(humanoid.MaxHealth, humanoid.Health + amount)
	end
end

-- one pays, everybody in the room drinks
local function round(player: Player, counter: BasePart)
	local profile = PlayerData.get(player)
	if not profile then
		return
	end
	local now = os.clock()
	local why = Drink.refuseRound(profile.coins, distanceTo(player, counter), now, rounds[counter])
	if why or not Drink.payRound(profile) then
		resultEvent:FireClient(player, { ok = false, text = Drink.MESSAGES[why or "coins"] })
		return
	end
	rounds[counter] = now
	AnalyticsLog.coins(player, -Drink.ROUND_PRICE, profile.coins, Drink.ROUND)
	for _, guest in Players:GetPlayers() do
		local save = PlayerData.get(guest)
		if not save or not (distanceTo(guest, counter) <= Drink.ROUND_REACH) then
			continue
		end
		heal(guest, Drink.ROUND_HEAL)
		-- nobody loses the better drink he had, an older round begins again
		local had = Boon.of(save)
		local better = had ~= nil and had ~= Boons.round
		if not better then
			Boon.take(save, "round")
		end
		PlayerData.changed(guest)
		resultEvent:FireClient(guest, {
			ok = true,
			name = if guest == player
				then "You buy the house a round"
				else `{player.DisplayName} buys the house a round`,
			text = if better
				then "Cups up. The drink you had still works, and it is the better one."
				else `Cups up. A little stronger and a little calmer for your next {Boons.round.kills} enemies.`,
			price = if guest == player then Drink.ROUND_PRICE else nil,
		})
	end
end

local function buy(player: Player, counter: unknown, id: unknown)
	if not allowed(player) then
		return
	end
	if typeof(counter) ~= "Instance" or not counter:IsA("BasePart") then
		return
	end
	local offers = counters[counter]
	if not offers or not counter:IsDescendantOf(workspace) then
		return
	end
	if id == Drink.ROUND then
		if Features.Combat then
			round(player, counter)
		end
		return
	end
	local profile = PlayerData.get(player)
	if not profile then
		return
	end
	local now = os.clock()
	local why = Drink.refuse(profile.coins, id, offers, distanceTo(player, counter), now, lastDrink[player])
	if why then
		resultEvent:FireClient(player, { ok = false, text = Drink.MESSAGES[why] or "Not now." })
		return
	end
	local drinkId = id :: string
	if not Drink.pay(profile, drinkId) then
		resultEvent:FireClient(player, { ok = false, text = Drink.MESSAGES.coins })
		return
	end
	lastDrink[player] = now
	local row = Drinks[drinkId]
	heal(player, row.heal)
	PlayerData.changed(player)
	AnalyticsLog.coins(player, -row.price, profile.coins, row.kind)
	resultEvent:FireClient(player, { ok = true, name = row.name, text = row.text, price = row.price })
end

function DrinkService.start()
	menuEvent = Net.event("DrinkMenu")
	buyEvent = Net.event("DrinkBuy")
	resultEvent = Net.event("DrinkResult")

	for _, d in workspace:GetDescendants() do
		if d.Name == "Counter" then
			offer(d)
		end
	end
	workspace.DescendantAdded:Connect(function(d)
		if d.Name == "Counter" then
			-- the Interior folder sets its Design before it is parented, but the counter can land first in a rebuild
			task.defer(offer, d)
		end
	end)
	workspace.DescendantRemoving:Connect(function(d)
		if d:IsA("BasePart") then
			counters[d], rounds[d] = nil, nil
		end
	end)

	ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt, player: Player)
		if prompt.Name ~= PROMPT then
			return
		end
		local counter = prompt.Parent
		if not counter or not counter:IsA("BasePart") then
			return
		end
		local offers = counters[counter]
		if not offers or not allowed(player) then
			return
		end
		if not (distanceTo(player, counter) <= Drink.REACH) then
			return
		end
		local rows: { { id: string, name: string, price: number, heal: number, text: string, kind: string } } = {}
		for _, id in offers do
			local row = Drinks[id]
			table.insert(
				rows,
				{ id = id, name = row.name, price = row.price, heal = row.heal, text = row.text, kind = row.kind }
			)
		end
		-- it makes a fighter stronger, so it is only sold where there are fights
		if Features.Combat then
			table.insert(rows, {
				id = Drink.ROUND,
				name = "A round for the whole house",
				price = Drink.ROUND_PRICE,
				heal = Drink.ROUND_HEAL,
				text = `For everybody here: {Boons.round.words}`,
				kind = "drink",
			})
		end
		menuEvent:FireClient(player, counter, rows)
	end)

	buyEvent.OnServerEvent:Connect(buy)
	Players.PlayerRemoving:Connect(function(player)
		lastDrink[player] = nil
		requests[player] = nil
	end)
end

return DrinkService
