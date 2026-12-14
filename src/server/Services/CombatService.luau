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
local ground = require(script.Parent.Ground)

local CombatService = {}

local function weaponAttack(character: Progression.Profile): number
	local item = Items[character.weapon.id]
	local attack = item and item.attack or 0
	return attack + character.weapon.upgrade * Recipes.sword_upgrade_1.attackPerUpgrade
end

local function inShape(move: string, rel: Vector3, range: number): boolean
	if move == "starfall" then
		return rel.Magnitude <= range
	elseif move == "crescent" then
		return rel.Magnitude <= range and rel.Z < 0 and math.abs(rel.X) < 8
	elseif move == "voidStep" then
		return math.abs(rel.X) < 7 and rel.Z > -4 and rel.Z < 28
	end
	return Combat.inReach(rel.X, rel.Z, 0, -1, range)
end

function CombatService.start(mobs: Folder)
	local useMove = Net.event("UseMove")
	local hitFx = Net.event("HitFx")
	local lastUsed: { [Player]: { [string]: number } } = {}
	Players.PlayerRemoving:Connect(function(player)
		lastUsed[player] = nil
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
		-- small allowance for network jitter
		if not Combat.canUse(times, id, os.clock() + 0.08) then
			return
		end
		times[id] = os.clock()
		task.wait(Moves[id].hit)
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root or hum.Health <= 0 then
			return
		end
		local damage = Combat.damage(id, Progression.stats(character.level).power, weaponAttack(character))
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
			if
				target
				and targetHum
				and targetHum.Health > 0
				and inShape(id, root.CFrame:PointToObjectSpace(target.Position), Moves[id].range)
			then
				AnalyticsLog.step(player, "first hit")
				hitFx:FireAllClients(target.Position, damage)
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
		model:PivotTo(CFrame.lookAt(position, Vector3.new(0, position.Y, 0)))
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
	for _, x in { -7, 0, 7 } do
		task.spawn(spawnDummy, Vector3.new(x, ground(x, -18) + 3, -18))
	end
end

return CombatService
