--!strict
-- a step for every foot that is set down, on whatever it stands on, for you and for the players around you
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Steps = require(Shared.Rules.Steps)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local me = Players.LocalPlayer
local FAR = 45
-- slower than this somebody only shifts his weight
local SLOW, WALK, RUN = 3, 14, 34
-- from here on a foot kicks up some dust
local KICKS, DUST = 24, Color3.fromRGB(150, 142, 128)
-- the middle of a foot is at most half a stud above what it stands on, those who float are higher and stay silent
local REACH = 1
local FEET = { "LeftFoot", "RightFoot" }

type Body = { char: Model, feet: { Steps.Foot } }
local bodies: { [Player]: Body } = {}

Players.PlayerRemoving:Connect(function(player)
	bodies[player] = nil
end)

RunService.PostSimulation:Connect(function(dt)
	local eye = workspace.CurrentCamera.CFrame.Position
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		if not char or not root or not root:IsA("BasePart") or (root.Position - eye).Magnitude > FAR then
			bodies[player] = nil
			continue
		end
		local body = bodies[player]
		if not body or body.char ~= char then
			body = { char = char, feet = { Steps.new(), Steps.new() } }
			bodies[player] = body
		end
		local speed = (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude
		for i, name in FEET do
			local foot = char:FindFirstChild(name)
			if not foot or not foot:IsA("BasePart") then
				continue
			end
			local down = Steps.feel(body.feet[i], root.CFrame:PointToObjectSpace(foot.Position).Y, dt)
			if not down or speed < SLOW then
				continue
			end
			local ground = Sfx.ground(char, foot.Position + Vector3.new(0, 0.5, 0), REACH)
			if ground then
				if speed > KICKS and ground ~= "water" and ground ~= "wood" and char:GetAttribute("Body6") then
					Fx.dust(foot.Position - Vector3.new(0, 0.1, 0), 2.6, DUST, 0.45, 2)
				end
				Sfx.play("step", {
					at = if player == me then nil else foot.Position,
					ground = ground,
					volume = (if player == me then 0.6 else 0.8) * math.clamp(speed / RUN, WALK / RUN, 1),
				})
			end
		end
	end
end)
