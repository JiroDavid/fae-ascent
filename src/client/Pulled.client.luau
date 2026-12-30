--!strict
-- a thread has taken hold: the body is this machine's, so it is dragged here. The server said how far it may go
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Net = require(ReplicatedStorage.Shared.Net)

local TIME = 0.4

Net.event("Pulled").OnClientEvent:Connect(function(to: Vector3)
	local char = Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local left = TIME
	local link: RBXScriptConnection
	link = RunService.PreSimulation:Connect(function(dt: number)
		local share = math.min(dt / left, 1)
		local line = (to - root.Position) * Vector3.new(1, 0, 1)
		root.CFrame += line * share
		left -= dt
		if left <= 0 or not root.Parent then
			link:Disconnect()
		end
	end)
end)
