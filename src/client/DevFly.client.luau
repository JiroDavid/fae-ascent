local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Players = game:GetService("Players")

-- Studio-only sightseeing tool, never active in the published game
if not RunService:IsStudio() then
	return
end

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

local SPEEDS = { 60, 140, 300, 700 }
local speedIndex = 2
local flying = false

local PLACES = {
	[Enum.KeyCode.One] = Vector3.new(1658, 60, -3248),
	[Enum.KeyCode.Two] = Vector3.new(-5161, 90, -444),
	[Enum.KeyCode.Three] = Vector3.new(2090, 60, 5250),
	[Enum.KeyCode.Four] = Vector3.new(2561, 520, -4605),
}

local function parts(): (Humanoid?, BasePart?)
	local char = player.Character
	return char and char:FindFirstChildOfClass("Humanoid"),
		char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
end

local function setFlying(on: boolean)
	flying = on
	local hum, root = parts()
	if not (hum and root) then
		return
	end
	hum.PlatformStand = on
	if not on then
		root.AssemblyLinearVelocity = Vector3.zero
	end
	player:SetAttribute("DevFly", on)
end

UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
	if processed then
		return
	end
	if input.KeyCode == Enum.KeyCode.F then
		setFlying(not flying)
	elseif input.KeyCode == Enum.KeyCode.Equals then
		speedIndex = math.min(#SPEEDS, speedIndex + 1)
	elseif input.KeyCode == Enum.KeyCode.Minus then
		speedIndex = math.max(1, speedIndex - 1)
	elseif PLACES[input.KeyCode] then
		local _, root = parts()
		if root then
			root.CFrame = CFrame.new(PLACES[input.KeyCode])
			root.AssemblyLinearVelocity = Vector3.zero
		end
	end
end)

player.CharacterAdded:Connect(function()
	flying = false
end)

RunService.RenderStepped:Connect(function()
	if not flying then
		return
	end
	local hum, root = parts()
	if not (hum and root) then
		return
	end
	local move = Vector3.zero
	local look = camera.CFrame
	if UserInputService:IsKeyDown(Enum.KeyCode.W) then
		move += look.LookVector
	end
	if UserInputService:IsKeyDown(Enum.KeyCode.S) then
		move -= look.LookVector
	end
	if UserInputService:IsKeyDown(Enum.KeyCode.D) then
		move += look.RightVector
	end
	if UserInputService:IsKeyDown(Enum.KeyCode.A) then
		move -= look.RightVector
	end
	if UserInputService:IsKeyDown(Enum.KeyCode.Space) or UserInputService:IsKeyDown(Enum.KeyCode.E) then
		move += Vector3.yAxis
	end
	if UserInputService:IsKeyDown(Enum.KeyCode.LeftControl) or UserInputService:IsKeyDown(Enum.KeyCode.Q) then
		move -= Vector3.yAxis
	end
	local boost = if UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) then 3 else 1
	root.AssemblyLinearVelocity = if move.Magnitude > 0 then move.Unit * SPEEDS[speedIndex] * boost else Vector3.zero
end)
