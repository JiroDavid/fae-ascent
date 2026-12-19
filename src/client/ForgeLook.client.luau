--!strict
-- crater burn: the server only sends the shove, because the player owns their own character physics.
-- The Forge air and glow live in LookZones (DayCycle) and Ambience.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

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
