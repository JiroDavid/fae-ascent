--!strict
-- a player who is beaten keeps his body in one piece: it goes down where he stood (clip beaten, src/client/Beaten.luau)
-- and lies there until the engine brings him back. The server nails it down, so nobody pushes it and it does not sink
-- into the ground; somebody beaten in the air comes down first. Falling out of the world and Reset end the same way
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Rest = require(ReplicatedStorage.Shared.Rules.Rest)
local Stand = require(ReplicatedStorage.Shared.Rules.Stand)
local Walls = require(script.Parent.Walls)

local BeatenService = {}

local bodies: { [Player]: Model } = {}

local function lay(char: Model, hum: Humanoid)
	char:SetAttribute("BeatenAt", workspace:GetServerTimeNow())
	local root = char:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	local at = root.Position
	if Walls.sunk(at) then
		root.Anchored = true
		return
	end
	local below = Walls.hit(at, at - Vector3.new(0, Rest.DEEP, 0))
	if not below then
		return
	end
	root.Anchored = true
	local floor = below.Position.Y + Stand.of(hum, root)
	-- the six block body is seen falling by itself (client/Ragdoll6), its root only waits on the ground
	local height, speed = if char:GetAttribute("Body6") then floor else at.Y, 0
	-- a body that is tipping over already lies down straight
	local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	local turn = if look.Magnitude > 0.01 then CFrame.lookAt(Vector3.zero, look) else CFrame.new()
	root.CFrame = turn + Vector3.new(at.X, height, at.Z)
	while height > floor and root.Parent do
		height, speed = Rest.fall(height, speed, floor, task.wait())
		root.CFrame = turn + Vector3.new(at.X, height, at.Z)
	end
end

local function onCharacter(player: Player, char: Model)
	-- the engine takes the old body away, this is for the one time it does not
	local before = bodies[player]
	bodies[player] = char
	if before and before ~= char and before.Parent then
		before:Destroy()
	end
	local hum = char:WaitForChild("Humanoid", 10)
	if not hum or not hum:IsA("Humanoid") then
		return
	end
	hum.BreakJointsOnDeath = false
	hum.Died:Once(function()
		lay(char, hum)
	end)
	-- the bottom of the world takes the parts of a body one by one. Without its root nobody can go on
	char.ChildRemoved:Connect(function(child)
		if child.Name == "HumanoidRootPart" and player.Character == char and hum.Health > 0 then
			hum.Health = 0
		end
	end)
end

function BeatenService.start()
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
		bodies[player] = nil
	end)
end

return BeatenService
