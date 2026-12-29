--!strict
-- the moonlight on players: everybody in or close to a hunting field at night (NightSight, Rules/NightSight). Enemies get
-- theirs from MobView
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared.Features).Combat then
	return
end
local Rules = require(Shared.Rules.NightSight)
local NightSight = require(script.Parent:WaitForChild("NightSight"))

RunService.PreRender:Connect(function(dt)
	local night = NightSight.night()
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local head = char and char:FindFirstChild("Head")
		if char and root and root:IsA("BasePart") and head and head:IsA("BasePart") then
			local at = root.Position
			-- a camera close behind makes the own body see-through
			local clear = head.LocalTransparencyModifier
			NightSight.step(char, "player", at, night * Rules.field(at.X, at.Z), clear, dt)
		end
	end
	NightSight.sweep()
end)
