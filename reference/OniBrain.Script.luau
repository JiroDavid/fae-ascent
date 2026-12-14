--!strict
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local mesh = game:GetService("ReplicatedStorage"):WaitForChild("Meshes"):WaitForChild("Oni") :: MeshPart
local targets = workspace:WaitForChild("Dummies")
local CENTRE = Vector3.new(-85, 0, -16)
local RADIUS = 29

local function nearest(from: Vector3): (BasePart?, Humanoid?)
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		if root and hum and hum.Health > 0 and ((root.Position - CENTRE) * Vector3.new(1, 0, 1)).Magnitude < RADIUS then
			return root, hum
		end
	end
	return nil, nil
end

local function telegraph(at: Vector3, size: number, time: number)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new(0.2, 1, 1)
	p.CFrame = CFrame.new(at.X, 0.3, at.Z) * CFrame.Angles(0, 0, math.rad(90))
	p.Color = Color3.fromRGB(255, 50, 40)
	p.Material = Enum.Material.Neon
	p.Transparency = 0.6
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.Parent = workspace
	TweenService:Create(p, TweenInfo.new(time, Enum.EasingStyle.Quad), { Size = Vector3.new(0.2, size, size), Transparency = 0.3 }):Play()
	Debris:AddItem(p, time + 0.05)
end

local function spawnOni(home: Vector3)
	local model = Instance.new("Model")
	model.Name = "Oni"
	local root = Instance.new("Part")
	root.Name = "HumanoidRootPart"
	root.Size = Vector3.new(3, 8, 3)
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide = false
	root.CFrame = CFrame.new(home)
	root.Parent = model
	local body = mesh:Clone()
	body.Size = mesh.Size
	body.CanCollide = false
	body.CFrame = root.CFrame
	body.Parent = model
	local hum = Instance.new("Humanoid")
	hum.RequiresNeck = false
	hum.BreakJointsOnDeath = false
	hum.MaxHealth = 220
	hum.Health = 220
	hum.DisplayName = "Oni Warrior"
	hum.Parent = model
	model.PrimaryPart = root
	model.Parent = targets

	local position = home
	local yaw = 0
	local state = "chase"
	local timer = 0
	local flinch = 0
	local health = hum.Health
	hum.HealthChanged:Connect(function(now)
		if now < health and now > 0 then
			flinch = 0.25
			local flash = Instance.new("Highlight")
			flash.FillColor = Color3.new(1, 1, 1)
			flash.OutlineTransparency = 1
			flash.Parent = model
			Debris:AddItem(flash, 0.1)
		end
		health = now
	end)

	local connection: RBXScriptConnection
	local function pose(lift: number, pitch: number, roll: number)
		local at = CFrame.new(position) * CFrame.Angles(0, yaw, 0)
		root.CFrame = at
		-- pivot the lean around the feet
		body.CFrame = at * CFrame.new(0, -4 + lift, 0) * CFrame.Angles(pitch, 0, roll) * CFrame.new(0, 4, 0)
	end
	connection = RunService.Heartbeat:Connect(function(dt)
		timer += dt
		flinch = math.max(0, flinch - dt)
		local clock = os.clock()
		if flinch > 0 then
			pose(0, flinch * 1.4, math.sin(clock * 60) * 0.08)
			return
		end
		local target, victim = nearest(position)
		local goal = if target then target.Position else home
		local flat = (goal - position) * Vector3.new(1, 0, 1)
		if flat.Magnitude > 0.2 and state ~= "slam" then
			yaw = math.atan2(-flat.X, -flat.Z)
		end
		if state == "chase" then
			if target and flat.Magnitude < 6.5 then
				state, timer = "windup", 0
				telegraph(position + CFrame.Angles(0, yaw, 0).LookVector * 4, 11, 0.8)
				pose(0, 0, 0)
			elseif flat.Magnitude > (if target then 6 else 0.5) then
				position += flat.Unit * dt * (if target then 9 else 5)
				pose(math.abs(math.sin(clock * 8)) * 0.6, -0.14, math.sin(clock * 8) * 0.13)
			else
				pose(math.sin(clock * 2) * 0.12, math.sin(clock * 2) * 0.03, 0)
			end
		elseif state == "windup" then
			local a = math.min(timer / 0.8, 1)
			pose(a * 1.4, a * 0.55, math.sin(clock * 40) * 0.04 * a)
			if a >= 1 then
				state, timer = "slam", 0
				local hit = position + CFrame.Angles(0, yaw, 0).LookVector * 4
				if target and victim and ((target.Position - hit) * Vector3.new(1, 0, 1)).Magnitude < 6 and target.Position.Y < 14 then
					victim:TakeDamage(7)
				end
			end
		else
			local a = math.min(timer / 0.14, 1)
			pose(1.4 * (1 - a), 0.55 - 1.3 * a, 0)
			if timer > 0.9 then
				state, timer = "chase", 0
			end
		end
	end)

	hum.Died:Once(function()
		connection:Disconnect()
		TweenService:Create(body, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { CFrame = body.CFrame * CFrame.new(0, -3, 3) * CFrame.Angles(math.rad(80), 0, 0) }):Play()
		task.wait(0.8)
		TweenService:Create(body, TweenInfo.new(0.8), { Transparency = 1, Color = Color3.fromRGB(150, 70, 255) }):Play()
		task.wait(4)
		model:Destroy()
		spawnOni(home)
	end)
end

for _, offset in { Vector3.new(-12, 4, -12), Vector3.new(-16, 4, 6), Vector3.new(2, 4, 14) } do
	spawnOni(CENTRE + offset)
end
