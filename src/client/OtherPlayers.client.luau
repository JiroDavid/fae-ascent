--!strict
-- other players stand, walk and run the way their race does, worked out here from where they are going
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Gaits = require(Shared.Data.Gaits)
local Swings = require(Shared.Data.Swings)
local Locomotion = require(script.Parent:WaitForChild("Locomotion"))
local Rig = require(script.Parent:WaitForChild("Rig"))

local FAR = 140
type Body = { char: Model, mover: Locomotion.Mover, rig: Rig.Rig?, retry: number }
local bodies: { [Player]: Body } = {}
local me = Players.LocalPlayer

Players.PlayerRemoving:Connect(function(player)
	bodies[player] = nil
end)

local function pose(player: Player, char: Model, root: BasePart, hum: Humanoid, dt: number)
	local body = bodies[player]
	if not body or body.char ~= char then
		body = { char = char, mover = Locomotion.new(), retry = 0 }
		bodies[player] = body
		char.DescendantAdded:Connect(function(d)
			if d:IsA("Attachment") or d:IsA("AnimationConstraint") or d:IsA("Motor6D") then
				body.rig = nil
			end
		end)
	end
	if not body.rig then
		body.retry -= dt
		if body.retry <= 0 then
			body.rig, body.retry = Rig.new(char), 0.5
		end
	end
	local rig = body.rig
	if not rig then
		return
	end
	local weapon = player:GetAttribute("WeaponType") :: string?
	local velocity = root.AssemblyLinearVelocity
	local flat = velocity * Vector3.new(1, 0, 1)
	local speed = flat.Magnitude
	local state = hum:GetState()
	local goal, weight = body.mover:update(rig, {
		style = Gaits.of(weapon, player:GetAttribute("Race") :: string?),
		guard = Swings.guards[weapon or "blade"] or Swings.guards.blade,
		way = if speed > 1.5 then root.CFrame:VectorToObjectSpace(flat.Unit) else Vector3.zero,
		speed = speed,
		sprint = speed > 27,
		grounded = math.abs(velocity.Y) < 14
			and state ~= Enum.HumanoidStateType.Freefall
			and state ~= Enum.HumanoidStateType.Jumping
			and state ~= Enum.HumanoidStateType.Climbing
			and speed < 60,
		calm = true,
	}, dt)
	if weight <= 0 then
		return
	end
	for name, cf in Rig.solve(rig, goal) do
		local joint = rig.joints[name].instance
		joint.Transform = if weight >= 1 then cf else joint.Transform:Lerp(cf, weight)
	end
end

RunService.PreSimulation:Connect(function(dt: number)
	local eye = workspace.CurrentCamera.CFrame.Position
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		if
			player ~= me
			and char
			and hum
			and hum.Health > 0
			and root
			and root:IsA("BasePart")
			and (root.Position - eye).Magnitude < FAR
		then
			pose(player, char, root, hum, dt)
		end
	end
end)
