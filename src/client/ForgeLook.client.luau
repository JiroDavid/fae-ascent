--!strict
-- near the Forge Mountains the air turns warm and smoky and the lava glows
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local CENTRE = Vector3.new(2060, 0, -3900)
local NEAR, FAR = 900, 1900

local EMBER_AIR = Color3.fromRGB(150, 84, 62)
local EMBER_DECAY = Color3.fromRGB(255, 96, 42)
local EMBER_AMBIENT = Color3.fromRGB(176, 100, 74)
local EMBER_TINT = Color3.fromRGB(255, 208, 178)

local function find(class: string): any
	return Lighting:FindFirstChildOfClass(class) or workspace.Terrain:FindFirstChildOfClass(class)
end

RunService:BindToRenderStep("ForgeLook", Enum.RenderPriority.Camera.Value + 2, function()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local flat = Vector3.new(camera.CFrame.Position.X - CENTRE.X, 0, camera.CFrame.Position.Z - CENTRE.Z).Magnitude
	local t = math.clamp((FAR - flat) / (FAR - NEAR), 0, 1)
	local w = t * t * (3 - 2 * t)
	if w <= 0 then
		return
	end
	local air = find("Atmosphere")
	if air then
		air.Haze *= 1 - 0.55 * w
		air.Density *= 1 - 0.25 * w
		air.Color = air.Color:Lerp(EMBER_AIR, 0.55 * w)
		air.Decay = air.Decay:Lerp(EMBER_DECAY, 0.6 * w)
	end
	Lighting.Ambient = Lighting.Ambient:Lerp(EMBER_AMBIENT, 0.35 * w)
	Lighting.OutdoorAmbient = Lighting.OutdoorAmbient:Lerp(EMBER_AMBIENT, 0.3 * w)
	local bloom = find("BloomEffect")
	if bloom then
		bloom.Intensity += 0.7 * w
		bloom.Threshold = math.max(0.6, bloom.Threshold - 0.4 * w)
	end
	local grade = find("ColorCorrectionEffect")
	if grade then
		grade.TintColor = grade.TintColor:Lerp(EMBER_TINT, 0.5 * w)
		grade.Saturation += 0.12 * w
	end
end)

-- crater burn: the server only sends the shove, because the player owns their own character physics
local knock = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("ForgeKnock") :: RemoteEvent
local gui = Instance.new("ScreenGui")
gui.Name = "ForgeBurn"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
local flash = Instance.new("Frame")
flash.Size = UDim2.fromScale(1, 1)
flash.BackgroundColor3 = Color3.fromRGB(255, 80, 20)
flash.BackgroundTransparency = 1
flash.BorderSizePixel = 0
flash.Parent = gui
knock.OnClientEvent:Connect(function(push: Vector3)
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		root:ApplyImpulse(push * root.AssemblyMass)
	end
	flash.BackgroundTransparency = 0.55
	TweenService:Create(flash, TweenInfo.new(0.6), { BackgroundTransparency = 1 }):Play()
end)
