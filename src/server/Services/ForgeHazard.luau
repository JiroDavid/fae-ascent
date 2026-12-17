--!strict
-- the two volcanic craters on the Forge island burn and shove players out, but never kill
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Net = require(ReplicatedStorage.Shared.Net)
local ForgeBuild = require(script.Parent.Parent.Map.ForgeBuild)
local ForgeData = require(script.Parent.Parent.Map.ForgeData)

local TICK = 0.5
local DAMAGE = 6
local SHOVE = 55
local MIN_HEALTH = 1

local ForgeHazard = {}

function ForgeHazard.start()
	local knock = Net.event("ForgeKnock")
	local centre = ForgeBuild.Centre
	local craters = {}
	for _, c in ForgeData.Craters do
		table.insert(craters, { x = centre.X + c[1] * ForgeBuild.Scale, z = centre.Z + c[2] * ForgeBuild.Scale, r = c[3] * ForgeBuild.Scale })
	end
	local clock = 0
	RunService.Heartbeat:Connect(function(dt)
		clock += dt
		if clock < TICK then
			return
		end
		clock = 0
		for _, player in Players:GetPlayers() do
			local character = player.Character
			local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
			local humanoid = character and character:FindFirstChildOfClass("Humanoid")
			if root and humanoid and humanoid.Health > 0 then
				for _, c in craters do
					local dx, dz = root.Position.X - c.x, root.Position.Z - c.z
					local dist = math.sqrt(dx * dx + dz * dz)
					if dist < c.r * 0.6 then
						humanoid.Health = math.max(MIN_HEALTH, humanoid.Health - DAMAGE)
						local away = if dist > 1 then Vector3.new(dx, 0, dz) / dist else Vector3.new(0, 0, 1)
						knock:FireClient(player, away * SHOVE + Vector3.new(0, 35, 0))
						break
					end
				end
			end
		end
	end)
end

return ForgeHazard
