--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Bounties = require(ReplicatedStorage.Shared.Data.Bounties)
local Items = require(ReplicatedStorage.Shared.Data.Items)
local Npcs = require(ReplicatedStorage.Shared.Data.Npcs)
local Quests = require(ReplicatedStorage.Shared.Data.Quests)
local Recipes = require(ReplicatedStorage.Shared.Data.Recipes)
local Shops = require(ReplicatedStorage.Shared.Data.Shops)
local Bounty = require(ReplicatedStorage.Shared.Rules.Bounty)
local Quest = require(ReplicatedStorage.Shared.Rules.Quest)
local Crafting = require(ReplicatedStorage.Shared.Rules.Crafting)
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local Shop = require(ReplicatedStorage.Shared.Rules.Shop)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local CharacterService = require(script.Parent.CharacterService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local NpcRigService = require(script.Parent.NpcRigService)
local Reach = require(script.Parent.Reach)

local REACH = 12

-- the quest NPCs are built with everyone else by NpcRigService (posts in NpcCast); this keeps their quest logic
local NpcService = {}

function NpcService.start()
	local dialogue = Net.event("Dialogue")
	NpcRigService.onTalk(function(id: string, player: Player)
		local at = NpcRigService.position(id)
		if not Npcs[id] or not at or not Reach.near(player, at, NpcRigService.TALK) then
			return
		end
		local character = PlayerData.get(player)
		if not character then
			return
		end
		if #Quest.record(character, { kind = "talk", target = id }) > 0 then
			PlayerData.changed(player)
		end
		dialogue:FireClient(player, id)
	end)

	local requests: { [Player]: { number } } = {}
	Players.PlayerRemoving:Connect(function(player)
		requests[player] = nil
	end)

	local function allowed(player: Player): boolean
		local times = requests[player] or {}
		requests[player] = times
		return RateLimit.allow(times, os.clock(), 5, 1)
	end
	-- studs between a living player and somebody, endless for the dead
	local function distance(player: Player, npcId: string): number
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		local at = NpcRigService.position(npcId)
		return if root and hum and hum.Health > 0 and at then (root.Position - at).Magnitude else math.huge
	end

	-- every request must come from a living player standing next to the right NPC. act answers with the kind of coin
	-- movement it was, nil when nothing happened
	type Act = (Player, Progression.Profile, string, string) -> string?
	local function handle(remote: string, npcOf: (string) -> string?, act: Act)
		Net.event(remote).OnServerEvent:Connect(function(player: Player, id: unknown)
			if not allowed(player) or type(id) ~= "string" then
				return
			end
			local npcId = npcOf(id)
			local character = PlayerData.get(player)
			if not (npcId and character) or not (distance(player, npcId) <= REACH) then
				return
			end
			local coins = character.coins
			local kind = act(player, character, id, npcId)
			if kind then
				AnalyticsLog.coins(player, character.coins - coins, character.coins, id, kind)
				CharacterService.refresh(player)
				PlayerData.changed(player)
			end
		end)
	end
	local GAMEPLAY = Enum.AnalyticsEconomyTransactionType.Gameplay.Name
	local TIMED = Enum.AnalyticsEconomyTransactionType.TimedReward.Name
	local SHOP = Enum.AnalyticsEconomyTransactionType.Shop.Name

	local function giver(id: string): string?
		return Quests[id] and Quests[id].npc
	end
	local function receiver(id: string): string?
		local job = Quests[id] or Bounties[id]
		return job and Quest.receiver(job)
	end
	handle("AcceptQuest", giver, function(player, character, id)
		local ok = Quest.accept(character, id)
		if ok then
			AnalyticsLog.step(player, "accept first quest")
			AnalyticsLog.floor(player, "take " .. id)
			if id == "shadow_at_gate" then
				AnalyticsLog.step(player, "reach gate")
			end
		end
		return if ok then GAMEPLAY else nil
	end)
	handle("TurnInQuest", receiver, function(player, character, id, npcId)
		if Bounties[id] then
			local done = Bounty.turnIn(character, id, npcId)
			if done then
				AnalyticsLog.event(player, "Bounty finished", 1, { "Bounty - " .. id })
			end
			return if done then TIMED else nil
		end
		local ok = Quest.turnIn(character, id, npcId)
		if ok then
			AnalyticsLog.step(player, "first quest handed in")
			AnalyticsLog.floor(player, "finish " .. id)
			AnalyticsLog.event(player, "Quest finished", character.level, { "Quest - " .. id })
		end
		return if ok then GAMEPLAY else nil
	end)
	handle("Craft", function(id)
		return Recipes[id] and Recipes[id].npc
	end, function(player, character, id)
		local ok = Crafting.craft(character, id)
		if ok then
			Quest.record(character, { kind = "craft", target = id })
			local made = Recipes[id].makes
			if not made or Items[made].kind == "weapon" or Items[made].kind == "armour" then
				AnalyticsLog.step(player, "first forge")
			end
			AnalyticsLog.event(player, "Item made", 1, { "Recipe - " .. id })
		end
		return if ok then SHOP else nil
	end)

	-- buying and selling, see Rules/Shop. The client only names what it wants, never a price
	Net.event("FollowQuest").OnServerEvent:Connect(function(player: Player, id: unknown)
		local character = PlayerData.get(player)
		if allowed(player) and character and Quest.follow(character, id) then
			PlayerData.changed(player)
		end
	end)

	local result = Net.event("ShopResult")
	local function trade(remote: string, act: (Progression.Profile, unknown, unknown, unknown, number) -> string?)
		Net.event(remote).OnServerEvent:Connect(function(player: Player, shopId: unknown, item: unknown, count: unknown)
			local character = PlayerData.get(player)
			if not allowed(player) or not character then
				return
			end
			local shop = if type(shopId) == "string" then Shops[shopId] else nil
			local coins = character.coins
			local problem = act(character, shopId, item, count, if shop then distance(player, shop.npc) else math.huge)
			if problem then
				result:FireClient(player, false, Shop.MESSAGES[problem] or Shop.MESSAGES.unknown)
				return
			end
			if remote == "ShopBuy" then
				for _ = 1, count :: number do
					Quest.record(character, { kind = "buy", target = item :: string })
				end
			end
			AnalyticsLog.coins(player, character.coins - coins, character.coins, item :: string, SHOP)
			result:FireClient(player, true)
			PlayerData.changed(player)
		end)
	end
	trade("ShopBuy", Shop.buy)
	trade("ShopSell", Shop.sell)
end

return NpcService
