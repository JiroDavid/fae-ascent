--!strict
-- a slain monster leaves small things that lie around for a while, walk over them or wait until they fly to you: a leaf
-- gives health, a drop gives mana and a splinter of amber is experience. The shape alone says which one it is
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
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))

type Kind = "health" | "mana" | "xp"
type Orb = {
	part: BasePart,
	at: Vector3,
	-- turns it a little the wrong way for everybody, so ten of them do not dance in step
	spin: number,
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
-- moss, moonlit water and lantern amber out of the city's own colours, never pure ones
local COLOURS: { [Kind]: Color3 } = {
	health = Color3.fromRGB(134, 182, 74),
	mana = Color3.fromRGB(108, 178, 226),
	xp = Color3.fromRGB(216, 166, 73),
}
type Shape = { mesh: string, scale: Vector3, size: Vector3 }
-- size is for a place without the meshes
local SHAPES: { [Kind]: Shape } = {
	health = { mesh = "fx_leaf", scale = Vector3.new(0.9, 0.8, 0.75), size = Vector3.new(0.4, 0.08, 0.9) },
	mana = { mesh = "fx_drop", scale = Vector3.one * 0.42, size = Vector3.new(0.36, 0.62, 0.36) },
	xp = { mesh = "fx_shard", scale = Vector3.new(0.62, 0.46, 0.62), size = Vector3.new(0.2, 0.6, 0.2) },
}
-- neon brightens whatever it is given, so the part is darker than the colour it should look like
local NEON = 0.72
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

-- how it is held while it lies there or flies: the leaf rocks flat, the drop hangs, the splinter turns on its tip
local function pose(orb: Orb): CFrame
	local turn = CFrame.new(orb.at) * CFrame.Angles(0, orb.age * orb.spin + orb.phase, 0)
	if orb.kind == "health" then
		local rock = math.sin(orb.age * 2.1 + orb.phase)
		return turn * CFrame.Angles(0.35 + rock * 0.3, 0, rock * 0.35)
	elseif orb.kind == "mana" then
		return turn * CFrame.new(0, -0.34, 0)
	end
	return turn * CFrame.Angles(0.3, 0, 0) * CFrame.new(0, -0.32, 0)
end

local function spawnOrb(position: Vector3, floor: number, kind: Kind, drop: number)
	local colour, shape = COLOURS[kind], SHAPES[kind]
	local dark = Color3.new():Lerp(colour, NEON)
	local size = 0.85 + math.random() * 0.3
	local part: BasePart = Fx.mesh(shape.mesh, CFrame.new(position), shape.scale * size, dark)
		or Fx.neon(shape.size * size, CFrame.new(position), dark)
	part.Name = "Orb"

	-- a glow no wider than a hand, so ten in a heap stay ten things
	local glow = Instance.new("BillboardGui")
	glow.Size, glow.LightInfluence = UDim2.fromScale(1.1 * size, 1.1 * size), 0
	local halo = Instance.new("ImageLabel")
	halo.Size, halo.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	halo.Image = Fx.TEX.spark
	halo.ImageColor3, halo.ImageTransparency = colour, 0.6
	halo.Parent = glow
	glow.Parent = part

	local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
	top.Position, bottom.Position = Vector3.new(0, 0.07, 0), Vector3.new(0, -0.07, 0)
	top.Parent, bottom.Parent = part, part
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = top, bottom
	trail.Color = ColorSequence.new(colour)
	trail.LightEmission, trail.Lifetime, trail.FaceCamera = 0.2, 0.14, true
	trail.Transparency, trail.WidthScale = NumberSequence.new(0.45, 1), NumberSequence.new(1, 0)
	trail.Parent = part

	local angle = math.random() * math.pi * 2
	local out = 4 + math.random() * 7
	local orb: Orb = {
		part = part,
		kind = kind,
		drop = drop,
		at = position,
		spin = (if math.random() < 0.5 then -1 else 1) * (0.9 + math.random() * 0.8),
		velocity = Vector3.new(math.cos(angle) * out, 18 + math.random() * 10, math.sin(angle) * out),
		floor = floor + 0.4,
		age = 0,
		wait = 3.6 + math.random() * 1.6,
		phase = math.random() * 6,
	}
	part:PivotTo(pose(orb))
	table.insert(orbs, orb)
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
		label.Font, label.TextSize = Enum.Font.Oswald, 24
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
	entry.label.TextSize = 29
	TweenService:Create(entry.label, TweenInfo.new(0.18), { TextSize = 24 }):Play()
end

local xpEach: { [number]: number } = {}

-- a few grains that rise along the body, no more than one handful at a time however many arrive together
local last: { [Kind]: number } = {}
local function rise(kind: Kind, root: BasePart)
	local now = os.clock()
	if now - (last[kind] or 0) < 0.12 then
		return
	end
	last[kind] = now
	local at = Instance.new("Attachment")
	at.Position = Vector3.new(0, -0.6, 0)
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = Fx.TEX.spark, ColorSequence.new(COLOURS[kind]:Lerp(Color3.new(1, 1, 1), 0.3), COLOURS[kind])
	e.LightEmission, e.LightInfluence = 0.3, 0
	e.Size = NumberSequence.new(0.2, 0)
	e.Orientation, e.Squash = Enum.ParticleOrientation.VelocityParallel, NumberSequence.new(1)
	e.Lifetime, e.Speed, e.Drag = NumberRange.new(0.25, 0.45), NumberRange.new(5, 9), 3
	e.SpreadAngle, e.Rate = Vector2.new(50, 50), 0
	-- they climb with him instead of hanging where he was
	e.LockedToPart = true
	e.Parent = at
	at.Parent = root
	e:Emit(6)
	Debris:AddItem(at, 0.6)
end

local function absorb(orb: Orb, root: BasePart)
	Sfx.play("pickup")
	rise(orb.kind, root)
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
		local position = orb.at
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
			orb.at = position + orb.velocity * dt
			orb.part:PivotTo(pose(orb))
			continue
		end
		if orb.resting then
			-- floats just above the grass so it can be seen
			local height = orb.floor + 0.7 + math.sin(orb.age * 2.6 + orb.phase) * 0.22
			local y = position.Y + (height - position.Y) * math.min(1, dt * 5)
			orb.at = Vector3.new(position.X, y, position.Z)
			orb.part:PivotTo(pose(orb))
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
		orb.at = moved
		orb.part:PivotTo(pose(orb))
	end
end)
