--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Data.Items)
local Moves = require(ReplicatedStorage.Shared.Data.Moves)
local Recipes = require(ReplicatedStorage.Shared.Data.Recipes)
local Combat = require(ReplicatedStorage.Shared.Rules.Combat)
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerData = require(script.Parent.PlayerDataService)
local MobService = require(script.Parent.MobService)
local AnalyticsLog = require(script.Parent.AnalyticsLog)

local Map = require(game:GetService("ReplicatedStorage").Shared.Data.MapLayout)
local CombatService = {}

local function weaponAttack(character: Progression.Profile): number
	local item = Items[character.weapon.id]
	local attack = item and item.attack or 0
	return attack + character.weapon.upgrade * Recipes.sword_upgrade_1.attackPerUpgrade
end

function CombatService.start(mobs: Folder)
	local useMove = Net.event("UseMove")
	local hitFx = Net.event("HitFx")
	local lastUsed: { [Player]: { [string]: number } } = {}
	Players.PlayerRemoving:Connect(function(player)
		lastUsed[player] = nil
	end)

	task.spawn(function()
		while true do
			local elapsed = task.wait(0.25)
			for _, player in Players:GetPlayers() do
				local max = 95 + 5 * (player:GetAttribute("Level") or 1)
				player:SetAttribute("MaxMana", max)
				player:SetAttribute("Mana", Combat.regen(player:GetAttribute("Mana") or max, elapsed, max))
			end
		end
	end)

	useMove.OnServerEvent:Connect(function(player: Player, id: unknown)
		if type(id) ~= "string" or not Moves[id] then
			return
		end
		local character = PlayerData.get(player)
		local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if not character or character.weapon.id == "" or not hum or hum.Health <= 0 then
			return
		end
		local times = lastUsed[player] or {}
		lastUsed[player] = times
		local origin = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local cost = Moves[id].mana or 0
		if (player:GetAttribute("Mana") or 0) < cost then
			return
		end
		-- small allowance for network jitter
		if not origin or not Combat.begin(times, id, os.clock() + 0.1) then
			return
		end
		player:SetAttribute("Mana", (player:GetAttribute("Mana") or 0) - cost)
		-- the dash moves the client before the hit lands, so void step is measured from where it began
		local from = origin.CFrame
		task.wait(Moves[id].hit)
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root or hum.Health <= 0 then
			return
		end
		local damage = Combat.damage(id, Progression.stats(character.level).power, weaponAttack(character))
		local frame = if id == "voidStep" then from else root.CFrame
		local targets = mobs:GetChildren()
		local dummies = workspace:FindFirstChild("Dummies")
		if dummies then
			for _, dummy in dummies:GetChildren() do
				table.insert(targets, dummy)
			end
		end
		for _, model in targets do
			local target = model:FindFirstChild("HumanoidRootPart") :: BasePart?
			local targetHum = model:FindFirstChildOfClass("Humanoid")
			if target and targetHum and targetHum.Health > 0 then
				local rel = frame:PointToObjectSpace(target.Position)
				if not Combat.hits(id, rel.X, rel.Y, rel.Z) then
					continue
				end
				AnalyticsLog.step(player, "first hit")
				hitFx:FireAllClients(target.Position, damage, player.UserId)
				MobService.hit(model :: Model, player, damage)
			end
		end
	end)

	local dummies = Instance.new("Folder")
	dummies.Name = "Dummies"
	dummies.Parent = workspace
	local function spawnDummy(position: Vector3)
		local model = Players:CreateHumanoidModelFromDescriptionAsync(
			Instance.new("HumanoidDescription"),
			Enum.HumanoidRigType.R15
		)
		model.Name = "Training Dummy"
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				d.Color = Color3.fromRGB(80, 78, 90)
				d.Anchored = true
			end
		end
		model:PivotTo(CFrame.lookAt(position, Vector3.new(Map.spawn[1], position.Y, Map.spawn[2])))
		model.Parent = dummies
		local hum = model:FindFirstChildOfClass("Humanoid") :: Humanoid
		hum.MaxHealth, hum.Health = 250, 250
		hum.BreakJointsOnDeath = false
		hum.Died:Once(function()
			task.wait(2)
			model:Destroy()
			spawnDummy(position)
		end)
	end
	for _, spot in Map.dummies do
		task.spawn(spawnDummy, Vector3.new(spot[1], Map.height(spot[1], spot[2]) + 3, spot[2]))
	end
end

return CombatService
