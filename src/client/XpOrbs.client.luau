--!strict
-- experience leaves a slain monster as glowing motes that burst out, then stream into the player
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Net = require(ReplicatedStorage:WaitForChild("Shared").Net)

local player = Players.LocalPlayer
local COLOUR = Color3.fromRGB(150, 230, 255)

type Orb = { part: Part, velocity: Vector3, age: number }
local orbs: { Orb } = {}

local function spawnOrb(position: Vector3)
	local part = Instance.new("Part")
	part.Shape = Enum.PartType.Ball
	part.Size = Vector3.one * (0.45 + math.random() * 0.25)
	part.Color, part.Material = COLOUR, Enum.Material.Neon
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Position = position

	local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
	top.Position, bottom.Position = Vector3.new(0, 0.18, 0), Vector3.new(0, -0.18, 0)
	top.Parent, bottom.Parent = part, part
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = top, bottom
	trail.Color = ColorSequence.new(COLOUR)
	trail.LightEmission, trail.Lifetime, trail.FaceCamera = 1, 0.22, true
	trail.Transparency = NumberSequence.new(0.2, 1)
	trail.Parent = part

	part.Parent = workspace
	local angle = math.random() * math.pi * 2
	local out = 8 + math.random() * 10
	table.insert(orbs, {
		part = part,
		velocity = Vector3.new(math.cos(angle) * out, 12 + math.random() * 12, math.sin(angle) * out),
		age = 0,
	})
end

local function popup(root: BasePart, amount: number)
	local gui = Instance.new("BillboardGui")
	gui.Adornee, gui.Size, gui.AlwaysOnTop = root, UDim2.fromOffset(160, 30), true
	gui.StudsOffset = Vector3.new(0, 3, 0)
	local label = Instance.new("TextLabel")
	label.Size, label.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	label.Font, label.TextSize = Enum.Font.Oswald, 24
	label.TextColor3, label.TextStrokeTransparency = COLOUR, 0.3
	label.Text = `+{amount} XP`
	label.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
	TweenService:Create(gui, TweenInfo.new(1.6), { StudsOffset = Vector3.new(0, 5, 0) }):Play()
	TweenService:Create(
		label,
		TweenInfo.new(0.5, Enum.EasingStyle.Linear, Enum.EasingDirection.In, 0, false, 1.1),
		{ TextTransparency = 1, TextStrokeTransparency = 1 }
	):Play()
	Debris:AddItem(gui, 1.7)
end

Net.event("XpFx").OnClientEvent:Connect(function(position: Vector3, amount: number)
	for _ = 1, math.clamp(math.floor(amount / 2), 6, 16) do
		spawnOrb(position)
	end
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		popup(root, amount)
	end
end)

RunService.PreRender:Connect(function(dt: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	for i = #orbs, 1, -1 do
		local orb = orbs[i]
		orb.age += dt
		local position = orb.part.Position
		if orb.age < 0.4 or not root then
			-- the burst: thrown outwards, slowing and falling
			orb.velocity = orb.velocity * (1 - math.min(1, dt * 4)) - Vector3.new(0, 30 * dt, 0)
		else
			-- then drawn in, harder the longer they have been out
			local toward = root.Position - position
			local speed = 20 + (orb.age - 0.4) * 140
			orb.velocity = orb.velocity:Lerp(toward.Unit * speed, math.min(1, dt * 9))
			if toward.Magnitude < math.max(2, speed * dt) then
				orb.part:Destroy()
				table.remove(orbs, i)
				continue
			end
		end
		if orb.age > 4 then
			orb.part:Destroy()
			table.remove(orbs, i)
			continue
		end
		orb.part.Position = position + orb.velocity * dt
	end
end)
