--!strict
-- a slain monster bursts into orbs that lie around for a while, walk over them or wait until they fly to you
-- green gives health, blue gives mana, amber is experience and matches the experience bar
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
-- combat is built in the lab for now (lab/README.md)
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Net = require(Shared.Net)
local Orbs = require(Shared.Rules.Orbs)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Theme = require(script.Parent:WaitForChild("Theme"))

type Kind = "health" | "mana" | "xp"
type Orb = {
	part: Part,
	kind: Kind,
	drop: number,
	velocity: Vector3,
	floor: number,
	age: number,
	wait: number,
	chasing: number?,
	resting: boolean?,
	phase: number,
}
type Popup = { gui: BillboardGui, label: TextLabel, amount: number, last: number }

-- how near you have to walk to pick one up, and how far away it still comes by itself later
local TOUCH, PULL = 6.5, 60
local LIFETIME = 18
local GRAVITY = 75
local COLOURS: { [Kind]: Color3 } = {
	health = Color3.fromRGB(86, 224, 74),
	mana = Color3.fromRGB(64, 150, 255),
	xp = Theme.accent,
}
-- neon brightens whatever it is given, so the part is darker than the colour it should look like
local NEON = 0.58
local WORDS: { [Kind]: string } = { health = "HP", mana = "MP", xp = "XP" }
local HEIGHT: { [Kind]: number } = { xp = 3.4, health = 2.5, mana = 1.6 }

local player = Players.LocalPlayer
local collect = Net.event("CollectOrb")
local orbs: { Orb } = {}
local popups: { [Kind]: Popup } = {}

local function body(): (BasePart?, Humanoid?)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	return root, char and char:FindFirstChildOfClass("Humanoid")
end

local function spawnOrb(position: Vector3, floor: number, kind: Kind, drop: number)
	local colour = COLOURS[kind]
	local size = if kind == "xp" then 0.5 + math.random() * 0.3 else 0.85 + math.random() * 0.25
	local part = Instance.new("Part")
	part.Name = "Orb"
	part.Shape = Enum.PartType.Ball
	part.Size = Vector3.one * size
	part.Color, part.Material = Color3.new(0, 0, 0):Lerp(colour, NEON), Enum.Material.Neon
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Position = position

	local glow = Instance.new("BillboardGui")
	glow.Size, glow.LightInfluence = UDim2.fromScale(size * 3, size * 3), 0
	local halo = Instance.new("ImageLabel")
	halo.Size, halo.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	halo.Image = "rbxasset://textures/particles/sparkles_main.dds"
	halo.ImageColor3, halo.ImageTransparency = colour, 0.35
	halo.Parent = glow
	-- a glint on the upper left makes the ball read as glass
	local glint = Instance.new("Frame")
	glint.AnchorPoint = Vector2.new(0.5, 0.5)
	glint.Position, glint.Size = UDim2.fromScale(0.47, 0.465), UDim2.fromScale(0.06, 0.045)
	glint.BackgroundColor3, glint.BackgroundTransparency = Color3.new(1, 1, 1), 0.1
	glint.BorderSizePixel, glint.ZIndex = 0, 2
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(1, 0)
	round.Parent = glint
	glint.Parent = glow
	-- drawn just in front of the ball
	glow.StudsOffset = Vector3.new(0, 0, size * 0.6)
	glow.Parent = part

	local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
	top.Position, bottom.Position = Vector3.new(0, size * 0.4, 0), Vector3.new(0, -size * 0.4, 0)
	top.Parent, bottom.Parent = part, part
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = top, bottom
	trail.Color = ColorSequence.new(colour)
	trail.LightEmission, trail.Lifetime, trail.FaceCamera = 0.3, 0.2, true
	trail.Transparency = NumberSequence.new(0.25, 1)
	trail.Parent = part

	part.Parent = workspace
	local angle = math.random() * math.pi * 2
	local out = 5 + math.random() * 9
	table.insert(orbs, {
		part = part,
		kind = kind,
		drop = drop,
		velocity = Vector3.new(math.cos(angle) * out, 22 + math.random() * 14, math.sin(angle) * out),
		floor = floor + size / 2,
		age = 0,
		wait = 3.6 + math.random() * 1.6,
		phase = math.random() * 6,
	})
end

-- pickups close together count up in one popup
local function popup(kind: Kind, amount: number)
	local root = body()
	if not root or amount <= 0 then
		return
	end
	local now = os.clock()
	local entry = popups[kind]
	if not entry or now - entry.last > 1 then
		local gui = Instance.new("BillboardGui")
		gui.Adornee, gui.Size, gui.AlwaysOnTop = root, UDim2.fromOffset(180, 34), true
		gui.StudsOffset = Vector3.new(3.4, HEIGHT[kind], 0)
		local label = Instance.new("TextLabel")
		label.Size, label.BackgroundTransparency = UDim2.fromScale(1, 1), 1
		label.Font, label.TextSize = Enum.Font.GothamBlack, 22
		label.TextColor3 = COLOURS[kind]:Lerp(Color3.new(1, 1, 1), 0.25)
		label.Parent = gui
		local stroke = Instance.new("UIStroke")
		stroke.Color, stroke.Thickness = Color3.fromRGB(18, 20, 30), 2
		stroke.Parent = label
		gui.Parent = player:WaitForChild("PlayerGui")
		entry = { gui = gui, label = label, amount = 0, last = now }
		popups[kind] = entry
		task.spawn(function()
			while os.clock() - entry.last < 0.9 do
				task.wait(0.1)
			end
			local info = TweenInfo.new(0.35)
			TweenService:Create(gui, info, { StudsOffset = gui.StudsOffset + Vector3.new(0, 1, 0) }):Play()
			TweenService:Create(label, info, { TextTransparency = 1 }):Play()
			TweenService:Create(stroke, info, { Transparency = 1 }):Play()
			if popups[kind] == entry then
				popups[kind] = nil :: any
			end
			Debris:AddItem(gui, 0.4)
		end)
	end
	entry.amount += amount
	entry.last = now
	entry.label.Text = `+{math.round(entry.amount)} {WORDS[kind]}`
	entry.label.TextSize = 30
	TweenService:Create(entry.label, TweenInfo.new(0.18), { TextSize = 22 }):Play()
end

local xpEach: { [number]: number } = {}

local function absorb(orb: Orb, root: BasePart)
	local colour = COLOURS[orb.kind]
	Fx.sparks(root.Position, colour, 5, 12)
	local pulse = Fx.neon(Vector3.one * 2, root.CFrame, colour, Enum.PartType.Ball)
	pulse.Transparency = 0.55
	Fx.fade(pulse, 0.25, { Size = Vector3.one * 5 })
	if orb.kind == "xp" then
		popup("xp", xpEach[orb.drop] or 0)
		return
	end
	collect:FireServer(orb.drop, orb.kind)
	local _, hum = body()
	if orb.kind == "health" and hum then
		popup("health", hum.MaxHealth * Orbs.health)
	else
		popup("mana", ((player:GetAttribute("MaxMana") or 100) :: number) * Orbs.mana)
	end
end

Net.event("XpFx").OnClientEvent
	:Connect(function(position: Vector3, xp: number, drop: number, health: number, mana: number)
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { workspace:FindFirstChild("Mobs") :: any, player.Character :: any }
		local ground = workspace:Raycast(position + Vector3.yAxis, Vector3.new(0, -40, 0), params)
		local floor = if ground then ground.Position.Y else position.Y - 2
		local count = math.clamp(math.floor(xp / 5), 4, 10)
		xpEach[drop] = xp / count
		task.delay(LIFETIME + 1, function()
			xpEach[drop] = nil
		end)
		for _ = 1, count do
			spawnOrb(position, floor, "xp", drop)
		end
		for _ = 1, health do
			spawnOrb(position, floor, "health", drop)
		end
		for _ = 1, mana do
			spawnOrb(position, floor, "mana", drop)
		end
	end)

RunService.PreRender:Connect(function(dt: number)
	local root, hum = body()
	local alive = root ~= nil and hum ~= nil and hum.Health > 0
	for i = #orbs, 1, -1 do
		local orb = orbs[i]
		orb.age += dt
		local position = orb.part.Position
		local away = if root then (root.Position - position).Magnitude else math.huge
		if alive and not orb.chasing then
			local near = orb.age > 0.7 and away < TOUCH
			if near or (orb.age > orb.wait and (orb.kind == "xp" or away < PULL)) then
				orb.chasing = 0
			end
		end
		if orb.age > LIFETIME or (orb.chasing and not alive) then
			orb.part:Destroy()
			table.remove(orbs, i)
			continue
		end
		if orb.chasing and root then
			orb.chasing += dt
			local speed = 16 + orb.chasing * 130
			orb.velocity = orb.velocity:Lerp((root.Position - position).Unit * speed, math.min(1, dt * 10))
			if away < math.max(2, speed * dt * 1.5) then
				absorb(orb, root)
				orb.part:Destroy()
				table.remove(orbs, i)
				continue
			end
			orb.part.Position = position + orb.velocity * dt
			continue
		end
		if orb.resting then
			-- floats just above the grass so it can be seen
			local height = orb.floor + 0.7 + math.sin(orb.age * 2.6 + orb.phase) * 0.22
			local y = position.Y + (height - position.Y) * math.min(1, dt * 5)
			orb.part.Position = Vector3.new(position.X, y, position.Z)
			-- blink out near the end so nobody runs for an orb that is about to go
			orb.part.Transparency = if LIFETIME - orb.age < 3 and math.sin(orb.age * 14 + orb.phase) > 0 then 0.7 else 0
			continue
		end
		orb.velocity -= Vector3.new(0, GRAVITY * dt, 0)
		local moved = position + orb.velocity * dt
		if moved.Y < orb.floor then
			local up = if orb.velocity.Y < -6 then -orb.velocity.Y * 0.5 else 0
			orb.resting = up == 0
			orb.velocity = Vector3.new(orb.velocity.X * 0.6, up, orb.velocity.Z * 0.6)
			moved = Vector3.new(moved.X, orb.floor, moved.Z)
		end
		orb.part.Position = moved
	end
end)
