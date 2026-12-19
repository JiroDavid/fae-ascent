--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Npcs = require(ReplicatedStorage.Shared.Data.Npcs)
local Quests = require(ReplicatedStorage.Shared.Data.Quests)
local Recipes = require(ReplicatedStorage.Shared.Data.Recipes)
local Quest = require(ReplicatedStorage.Shared.Rules.Quest)
local Crafting = require(ReplicatedStorage.Shared.Rules.Crafting)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local CharacterService = require(script.Parent.CharacterService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local NpcRigService = require(script.Parent.NpcRigService)

local REACH = 12

-- the quest NPCs are built with everyone else by NpcRigService (posts in NpcCast); this keeps their quest logic
local NpcService = {}

function NpcService.start()
	local dialogue = Net.event("Dialogue")
	NpcRigService.onTalk(function(id: string, player: Player)
		if not Npcs[id] then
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

	-- every request must come from a living player standing next to the right NPC
	local function handle(remote: string, npcOf: (string) -> string?, act: (Player, any, string, string) -> boolean)
		Net.event(remote).OnServerEvent:Connect(function(player: Player, id: unknown)
			local times = requests[player] or {}
			requests[player] = times
			if not RateLimit.allow(times, os.clock(), 5, 1) or type(id) ~= "string" then
				return
			end
			local npcId = npcOf(id)
			local character = PlayerData.get(player)
			local char = player.Character
			local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
			local hum = char and char:FindFirstChildOfClass("Humanoid")
			if not (npcId and character and root and hum and hum.Health > 0) then
				return
			end
			local at = NpcRigService.position(npcId)
			if not at or (root.Position - at).Magnitude > REACH then
				return
			end
			local coins = character.coins
			if act(player, character, id, npcId) then
				AnalyticsLog.coins(player, character.coins - coins, character.coins, id)
				CharacterService.refresh(player)
				PlayerData.changed(player)
			end
		end)
	end

	local function questNpc(id: string): string?
		return Quests[id] and Quests[id].npc
	end
	handle("AcceptQuest", questNpc, function(player, character, id)
		local ok = Quest.accept(character, id)
		if ok then
			AnalyticsLog.step(player, "accept first quest")
			if id == "shadow_at_gate" then
				AnalyticsLog.step(player, "reach gate")
			end
		end
		return ok
	end)
	handle("TurnInQuest", questNpc, function(player, character, id, npcId)
		local level = character.level
		local ok = Quest.turnIn(character, id, npcId)
		if ok and level == 1 and character.level > 1 then
			AnalyticsLog.step(player, "level 2")
		end
		return ok
	end)
	handle("Craft", function(id)
		return Recipes[id] and Recipes[id].npc
	end, function(player, character, id)
		local ok = Crafting.craft(character, id)
		if ok then
			Quest.record(character, { kind = "craft", target = id })
			AnalyticsLog.step(player, "first craft")
		end
		return ok
	end)
end

return NpcService
