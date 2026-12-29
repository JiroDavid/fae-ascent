--!strict
-- falling in a fight costs nothing that is in the save. Whoever falls wakes up at the camp of the same island, next to
-- the person who looks after it (Data/Camps), and not on the plaza across the sea
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Camps = require(ReplicatedStorage.Shared.Data.Camps)
local Features = require(ReplicatedStorage.Shared.Features)
local Net = require(ReplicatedStorage.Shared.Net)
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Camp = require(ReplicatedStorage.Shared.Rules.Camp)
local Mercy = require(ReplicatedStorage.Shared.Rules.Mercy)
local AnalyticsLog = require(script.Parent.AnalyticsLog)
local MoveGuard = require(script.Parent.MoveGuard)
local NpcRigService = require(script.Parent.NpcRigService)
local PlayerData = require(script.Parent.PlayerDataService)
local ground = require(script.Parent.Ground)

-- studs from the keeper, and how far the floor may be from his feet to count as the same floor
local BESIDE, STEP = 7, 4
-- studs: open sky over his feet, and the way back and up to his camera
local SKY, BACK, UP = 16, 11, 5

local CampService = {}

local fallen: { [Player]: Camps.Camp } = {}

-- a free spot round the keeper on the floor he stands on, looking at him. One under a roof or with a beam in front of
-- the camera only when there is no other
local function spot(camp: Camps.Camp): CFrame
	local keeper = NpcRigService.position(camp.npc)
	local middle = keeper or Vector3.new(camp.x, (ground(camp.x, camp.z)), camp.z)
	local second: CFrame? = nil
	for i = 0, 7 do
		local way = CFrame.Angles(0, i * math.pi / 4, 0).LookVector
		local above = middle + way * BESIDE + Vector3.new(0, STEP, 0)
		local wall = workspace:Raycast(middle + Vector3.new(0, STEP, 0), way * (BESIDE + 2))
		local floor = if wall then nil else workspace:Raycast(above, Vector3.new(0, -2 * STEP, 0))
		if floor then
			local feet = floor.Position + Vector3.new(0, 3.2, 0)
			local at = CFrame.lookAt(feet, Vector3.new(middle.X, feet.Y, middle.Z))
			local roof = workspace:Raycast(feet, Vector3.new(0, SKY, 0))
			local behind = workspace:Raycast(feet + Vector3.new(0, 1.5, 0), way * BACK + Vector3.new(0, UP, 0))
			if not roof and not behind then
				return at
			end
			second = second or at
		end
	end
	return second or CFrame.new(middle + Vector3.new(0, 6, 0))
end

-- who dealt the last blow (MobService writes HurtBy), or at least the field it happened in
local function cause(player: Player, at: Vector3): string
	local by = player:GetAttribute("HurtBy")
	if type(by) == "string" then
		return by
	end
	for id, area in Map.areas do
		if area.levels and (area.x - at.X) ^ 2 + (area.z - at.Z) ^ 2 <= area.r ^ 2 then
			return "somebody in " .. id
		end
	end
	return "no enemy"
end

function CampService.start()
	-- the lab has no camps, its own spawn is the right place there
	if Features.Lab then
		return
	end
	local woke = Net.event("WokeAtCamp")

	local function onCharacter(player: Player, char: Model)
		local hum = char:WaitForChild("Humanoid", 10) :: Humanoid?
		if not hum then
			return
		end
		hum.Died:Once(function()
			if not player.Parent then
				return
			end
			local at = char:GetPivot().Position
			local camp = Camp.nearest(at.X, at.Z)
			fallen[player] = camp
			AnalyticsLog.event(player, "Fell", 1, {
				"Enemy - " .. cause(player, at),
				AnalyticsLog.band((player:GetAttribute("Level") or 1) :: number),
			})
			local character = PlayerData.get(player)
			-- only an enemy's blow ties a knot, a leap off a cliff does not
			local beaten = type(player:GetAttribute("HurtBy")) == "string"
			if
				beaten
				and Features.Combat
				and Features.Quests
				and character
				and Mercy.fell(character, at.X, at.Z) > 0
			then
				PlayerData.changed(player)
			end
			-- the camp loads while the body lies there
			pcall(function()
				player:RequestStreamAroundAsync(spot(camp).Position, 5)
			end)
		end)
		player:SetAttribute("HurtBy", nil)
		local camp = fallen[player]
		if not camp then
			return
		end
		fallen[player] = nil
		-- the engine puts a new body on the spawn first
		while player.Parent and not char:IsDescendantOf(workspace) do
			task.wait()
		end
		RunService.PostSimulation:Wait()
		if char.Parent and hum.Health > 0 then
			char:PivotTo(spot(camp))
			MoveGuard.allow(player)
			woke:FireClient(player, camp.line)
			local character = PlayerData.get(player)
			local knots = character and Mercy.line(character)
			if knots then
				woke:FireClient(player, knots)
			end
		end
	end

	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function(char)
			onCharacter(player, char)
		end)
		if player.Character then
			task.spawn(onCharacter, player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		fallen[player] = nil
	end)
end

return CampService
