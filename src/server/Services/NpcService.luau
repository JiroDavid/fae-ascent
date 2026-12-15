--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Npcs = require(ReplicatedStorage.Shared.Data.Npcs)
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Quests = require(ReplicatedStorage.Shared.Data.Quests)
local Recipes = require(ReplicatedStorage.Shared.Data.Recipes)
local Quest = require(ReplicatedStorage.Shared.Rules.Quest)
local Crafting = require(ReplicatedStorage.Shared.Rules.Crafting)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local CharacterService = require(script.Parent.CharacterService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local ground = require(script.Parent.Ground)

local REACH = 12
local PLACES: { [string]: { position: Vector3, colour: Color3 } } = {
	guide = { position = Vector3.new(Map.npcs.guide[1], 3, Map.npcs.guide[2]), colour = Color3.fromRGB(150, 220, 255) },
	blacksmith = {
		position = Vector3.new(Map.npcs.blacksmith[1], 3, Map.npcs.blacksmith[2]),
		colour = Color3.fromRGB(120, 90, 70),
	},
	cook = { position = Vector3.new(Map.npcs.cook[1], 3, Map.npcs.cook[2]), colour = Color3.fromRGB(235, 200, 150) },
	tower_keeper = {
		position = Vector3.new(Map.npcs.tower_keeper[1], 3, Map.npcs.tower_keeper[2]),
		colour = Color3.fromRGB(90, 60, 150),
	},
}
for id, colour in
	{
		elf_elder = Color3.fromRGB(226, 232, 214),
		flight_master = Color3.fromRGB(96, 196, 176),
		elf_weaver = Color3.fromRGB(150, 120, 196),
	}
do
	PLACES[id] = { position = Vector3.new(Map.npcs[id][1], 3, Map.npcs[id][2]), colour = colour }
end

local NpcService = {}

local function build(id: string, folder: Folder, onTalk: (Player) -> ())
	local place = PLACES[id]
	place.position = Vector3.new(place.position.X, ground(place.position.X, place.position.Z) + 3, place.position.Z)
	local model =
		Players:CreateHumanoidModelFromDescriptionAsync(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R15)
	model.Name = id
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.Color = if d.Name == "Head" then Color3.fromRGB(240, 200, 170) else place.colour
		end
	end
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart
	root.Anchored = true
	model:PivotTo(CFrame.lookAt(place.position, place.position + Vector3.new(0, 0, if id == "cook" then -10 else 10)))
	local hum = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	local head = model:FindFirstChild("Head") :: BasePart
	if string.find(id, "elf") or id == "flight_master" then
		for _, side in { -1, 1 } do
			local ear = Instance.new("WedgePart")
			ear.Name = "Ear"
			ear.Size = Vector3.new(0.18, 0.34, 0.95)
			ear.CFrame = head.CFrame
				* CFrame.new(side * 0.72, 0.18, 0.1)
				* CFrame.Angles(math.rad(18), side * math.rad(58), 0)
			ear.Color, ear.Material = head.Color, Enum.Material.SmoothPlastic
			ear.Anchored, ear.CanCollide = true, false
			ear.Parent = model
		end
	end
	hum.DisplayName = Npcs[id].name
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText, prompt.ObjectText = "Talk", Npcs[id].name
	prompt.MaxActivationDistance = 9
	prompt.KeyboardKeyCode, prompt.GamepadKeyCode = Enum.KeyCode.T, Enum.KeyCode.DPadUp
	prompt.RequiresLineOfSight = false
	prompt.Parent = root
	prompt.Triggered:Connect(onTalk)
	model.Parent = folder
end

function NpcService.start()
	local dialogue = Net.event("Dialogue")
	local folder = Instance.new("Folder")
	folder.Name = "Npcs"
	folder.Parent = workspace
	for id in PLACES do
		task.spawn(build, id, folder, function(player: Player)
			local character = PlayerData.get(player)
			if not character then
				return
			end
			if #Quest.record(character, { kind = "talk", target = id }) > 0 then
				PlayerData.changed(player)
			end
			dialogue:FireClient(player, id)
		end)
	end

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
			if (root.Position - PLACES[npcId].position).Magnitude > REACH then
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
