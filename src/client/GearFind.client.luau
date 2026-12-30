--!strict
-- a boss's rare trophy (Data/Gear) has fallen: its finder sees a shaft of light over the body and hears it, and
-- everybody on the server reads one line
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Features = require(Shared.Features)
if not (Features.Combat and Features.NewMobs) then
	return
end
local Items = require(Shared.Data.Items)
local Gear = require(Shared.Rules.Gear)
local Net = require(Shared.Net)
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local CRIMSON = Color3.fromRGB(196, 44, 52)
local SHOWN = 12

local function beam(at: Vector3)
	local holder = Instance.new("Part")
	holder.Name, holder.Anchored, holder.Transparency = "Trophy", true, 1
	holder.CanCollide, holder.CanQuery, holder.CanTouch = false, false, false
	holder.Size, holder.CFrame = Vector3.one * 0.2, CFrame.new(at)
	local foot, head = Instance.new("Attachment"), Instance.new("Attachment")
	foot.Parent, head.Parent = holder, holder
	head.Position = Vector3.new(0, 28, 0)
	local light = Instance.new("Beam")
	light.Attachment0, light.Attachment1 = foot, head
	light.Color = ColorSequence.new(Theme.gold, CRIMSON)
	light.Transparency = NumberSequence.new(0.15, 1)
	light.FaceCamera, light.LightEmission, light.LightInfluence = true, 0.6, 0
	light.Width0, light.Width1 = 0, 0
	light.Parent = holder
	holder.Parent = workspace
	local grow = TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
	TweenService:Create(light, grow, { Width0 = 1.6, Width1 = 0.4 }):Play()
	task.delay(SHOWN, function()
		TweenService:Create(light, grow, { Width0 = 0, Width1 = 0 }):Play()
		task.delay(0.6, holder.Destroy, holder)
	end)
end

Net.event("GearFind").OnClientEvent:Connect(function(userId: number, name: string, item: string, at: Vector3)
	local row, set = Items[item], Gear.of(item)
	if not row or not set then
		return
	end
	if userId == Players.LocalPlayer.UserId then
		beam(at)
		Sfx.play("reward")
	end
	TopLine.say(`{name} found {row.name}, of the {set.name} set`, Theme.gold, 4)
end)
