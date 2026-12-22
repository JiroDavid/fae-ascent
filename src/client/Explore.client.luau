--!strict
-- the main game without combat: the shoulder camera, your own race's walk and the controls line, which Combat.client
-- does in the lab. When combat comes back (Features.Combat) this script stands aside.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if require(Shared:WaitForChild("Features")).Combat then
	return
end
local Gaits = require(Shared.Data.Gaits)
local Swings = require(Shared.Data.Swings)
local Locomotion = require(script.Parent:WaitForChild("Locomotion"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))

local player = Players.LocalPlayer

ShoulderCamera.start()

-- the same walk Combat.client draws when no swing is running: empty hands, never in a fight
local rig: Rig.Rig? = nil
local rigOf: Model? = nil
local mover = Locomotion.new()
-- an arm that has to change the side it bends to turns there quickly instead of jumping
local FASTEST = math.rad(2200)
local FREE = { Root = true, Waist = true, Neck = true }
local worn: { [string]: CFrame } = {}

local function wear(turns: { [string]: CFrame }, w: number, dt: number)
	if not rig then
		return
	end
	for name, goal in turns do
		local joint = rig.joints[name].instance
		local before = worn[name]
		if before and not FREE[name] then
			local _, angle = before:ToObjectSpace(goal):ToAxisAngle()
			angle = math.abs(angle)
			if angle > FASTEST * dt then
				goal = before:Lerp(goal, FASTEST * dt / angle)
			end
		end
		worn[name] = goal
		joint.Transform = if w >= 1 then goal else joint.Transform:Lerp(goal, w)
	end
end

-- after the Animator writes Transform each frame, blend the walk over it
RunService.PreSimulation:Connect(function(dt: number)
	local char = player.Character
	if not char then
		return
	end
	if rigOf ~= char then
		table.clear(worn)
		rig, rigOf = nil, char
		mover = Locomotion.new()
		char.DescendantAdded:Connect(function(d)
			-- a new race or outfit swaps the joints for new ones
			if rigOf == char and (d:IsA("Attachment") or d:IsA("AnimationConstraint") or d:IsA("Motor6D")) then
				rig = nil
			end
		end)
	end
	rig = rig or Rig.new(char)
	local walker = char:FindFirstChildOfClass("Humanoid")
	local body = char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (rig and walker and body and walker.Health > 0) then
		return
	end
	local motion = player:GetAttribute("Motion")
	local goal, weight = mover:update(rig, {
		style = Gaits.of(nil, player:GetAttribute("Race") :: string?),
		guard = Swings.guards.blade,
		way = body.CFrame:VectorToObjectSpace(walker.MoveDirection) * Vector3.new(1, 0, 1),
		speed = (body.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude,
		sprint = motion == "sprint",
		grounded = walker.FloorMaterial ~= Enum.Material.Air and (motion == "none" or motion == "sprint"),
		calm = true,
	}, dt)
	if weight > 0 then
		wear(Rig.solve(rig, goal), weight, dt)
	end
end)

local hud = Instance.new("ScreenGui")
hud.Name = "Controls"
hud.ResetOnSpawn = false
local hint = Instance.new("TextLabel")
hint.BackgroundTransparency = 1
hint.Font = Enum.Font.GothamBold
hint.TextSize = 13
hint.TextColor3 = Color3.new(1, 1, 1)
hint.TextStrokeTransparency = 0.3
hint.Text = "T talk   Shift sprint   F dash   B bag   I menu   M map   V camera"
hint.Size = UDim2.fromOffset(720, 18)
hint.Position = UDim2.new(0.5, -360, 1, -192)
hint.Visible = UserInputService.PreferredInput ~= Enum.PreferredInput.Touch
hint.Parent = hud
hud.Parent = player:WaitForChild("PlayerGui")
