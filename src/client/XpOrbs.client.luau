--!strict
-- a slain monster leaves small things that lie around for a while, walk over them or wait until they fly to you: a leaf
-- gives health, a drop gives mana. The shape alone says which one it is. Experience never lies on the ground: a few
-- lights rise out of the body and go straight to whoever earned them.
-- what it left for the bag springs out too, as the model the bag shows. It is in the bag already, only the eye waits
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
local ItemModel = require(Shared.ItemModel)
local Items = require(Shared.Data.Items)
local Loot = require(Shared.Data.Loot)
local Orbs = require(Shared.Rules.Orbs)
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))

type Kind = "health" | "mana" | "xp"
-- item: what is in the bag, the others are orbs
type Orb = {
	part: BasePart,
	at: Vector3,
	-- turns it a little the wrong way for everybody, so ten of them do not dance in step
	spin: number,
	kind: Kind?,
	item: string?,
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
local SHAPES = {
	health = { mesh = "fx_leaf", scale = Vector3.new(0.9, 0.8, 0.75), size = Vector3.new(0.4, 0.08, 0.9) },
	mana = { mesh = "fx_drop", scale = Vector3.one * 0.42, size = Vector3.new(0.36, 0.62, 0.36) },
}
local CREAM = Color3.fromRGB(240, 226, 190)
local WORDS: { [Kind]: string } = { health = "HP", mana = "MP", xp = "XP" }
local HEIGHT: { [Kind]: number } = { xp = 3.4, health = 2.5, mana = 1.6 }

local player = Players.LocalPlayer
local collect = Net.event("CollectOrb")
local orbs: { Orb } = {}
local popups: { [string]: Popup } = {}

local function body(): (BasePart?, Humanoid?)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	return root, char and char:FindFirstChildOfClass("Humanoid")
end

-- how it is held while it lies there or flies: the leaf rocks flat, the drop hangs, the splinter turns on its tip
local function pose(orb: Orb): CFrame
	local turn = CFrame.new(orb.at) * CFrame.Angles(0, orb.age * orb.spin + orb.phase, 0)
	if orb.item then
		return turn
	end
	if orb.kind == "health" then
		local rock = math.sin(orb.age * 2.1 + orb.phase)
		return turn * CFrame.Angles(0.35 + rock * 0.3, 0, rock * 0.35)
	elseif orb.kind == "mana" then
		return turn * CFrame.new(0, -0.34, 0)
	end
	return turn * CFrame.Angles(0.3, 0, 0) * CFrame.new(0, -0.32, 0)
end

local function launch(
	part: BasePart,
	position: Vector3,
	floor: number,
	colour: Color3,
	size: number,
	kind: Kind?,
	item: string?,
	drop: number
): (Orb, Trail, ImageLabel)
	part.Name = "Orb"

	-- a glow no wider than a hand, so ten in a heap stay ten things
	local glow = Instance.new("BillboardGui")
	glow.Size, glow.LightInfluence = UDim2.fromScale(1.1 * size, 1.1 * size), 0
	local halo = Instance.new("ImageLabel")
	halo.Size, halo.BackgroundTransparency = UDim2.fromScale(1, 1), 1
	halo.Image = Fx.TEX.spark
	halo.ImageColor3, halo.ImageTransparency = colour, 0.45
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
		item = item,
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
	return orb, trail, halo
end

-- how long the lights hang over the body before they leave, one after the other
local HANG, APART = 0.32, 0.06
local function spawnLight(position: Vector3, floor: number, drop: number, turn: number)
	local part = Instance.new("Part")
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
	part.Size, part.Transparency = Vector3.one * 0.2, 1
	part.CFrame = CFrame.new(position)
	part.Parent = workspace
	local orb, trail, halo = launch(part, position, floor, COLOURS.xp, 1.5, "xp", nil, drop)
	-- there is no body in it, so the light itself has to carry over sunlit grass
	halo.ImageTransparency = 0
	local core = halo:Clone()
	core.AnchorPoint, core.Position, core.Size =
		Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.55, 0.55)
	core.ImageColor3 = CREAM
	core.Parent = halo
	local top, bottom = trail.Attachment0 :: Attachment, trail.Attachment1 :: Attachment
	top.Position, bottom.Position = Vector3.new(0, 0.17, 0), Vector3.new(0, -0.17, 0)
	trail.Color = ColorSequence.new(CREAM, COLOURS.xp)
	trail.Transparency = NumberSequence.new(0.1, 1)
	trail.WidthScale = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.15),
		NumberSequenceKeypoint.new(0.2, 1),
		NumberSequenceKeypoint.new(1, 0),
	})
	trail.LightEmission, trail.Lifetime = 0.4, 0.3
	local angle = turn * math.pi * 2 + math.random() * 0.6
	orb.velocity = Vector3.new(math.cos(angle) * 7, 9 + math.random() * 3, math.sin(angle) * 7)
	orb.wait = HANG + turn * APART * 5
end

local function spawnOrb(position: Vector3, floor: number, kind: "health" | "mana", drop: number)
	local colour, shape = COLOURS[kind], SHAPES[kind]
	local size = 0.85 + math.random() * 0.3
	local part: BasePart = Fx.mesh(shape.mesh, CFrame.new(position), shape.scale * size, colour)
		or Fx.neon(shape.size * size, CFrame.new(position), colour)
	-- neon turns moss into lime and amber into lemon, so only the glow round it is light
	part.Material = Enum.Material.SmoothPlastic
	launch(part, position, floor, colour, size, kind, nil, drop)
end

-- half as large as it was made, so it stands out among the orbs and still fits a hand
local function spawnItem(position: Vector3, floor: number, id: string)
	local part = ItemModel.prop(id)
	if not part then
		return
	end
	part.Size *= 0.55
	part.CFrame = CFrame.new(position)
	part.Parent = workspace
	launch(part, position, floor, CREAM, 1.5, nil, id, 0)
end

-- pickups close together count up in one popup
local function popup(kind: string, amount: number, word: string, colour: Color3, height: number)
	local root = body()
	if not root or amount <= 0 then
		return
	end
	local now = os.clock()
	local entry = popups[kind]
	if not entry or now - entry.last > 1 then
		local gui = Instance.new("BillboardGui")
		gui.Adornee, gui.Size, gui.AlwaysOnTop = root, UDim2.fromOffset(180, 34), true
		gui.StudsOffset = Vector3.new(3.4, height, 0)
		local label = Instance.new("TextLabel")
		label.Size, label.BackgroundTransparency = UDim2.fromScale(1, 1), 1
		label.Font, label.TextSize = Enum.Font.Oswald, 24
		label.TextColor3 = colour:Lerp(Color3.new(1, 1, 1), 0.25)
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
	entry.label.Text = `+{math.round(entry.amount)} {word}`
	entry.label.TextSize = 29
	TweenService:Create(entry.label, TweenInfo.new(0.18), { TextSize = 24 }):Play()
end

local xpEach: { [number]: number } = {}

-- a few grains that rise along the body, no more than one handful at a time however many arrive together
local last: { [string]: number } = {}
local function rise(kind: string, root: BasePart, colour: Color3)
	local now = os.clock()
	if now - (last[kind] or 0) < 0.12 then
		return
	end
	last[kind] = now
	local at = Instance.new("Attachment")
	at.Position = Vector3.new(0, -0.6, 0)
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = Fx.TEX.spark, ColorSequence.new(colour:Lerp(Color3.new(1, 1, 1), 0.3), colour)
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
	local kind, item = orb.kind, orb.item
	if item then
		rise(item, root, CREAM)
		-- one line for each sort, above those of the orbs
		local line = 0
		for id in popups do
			line += if Items[id] and id ~= item then 1 else 0
		end
		popup(item, 1, Items[item].name, CREAM, 4.3 + line * 0.9)
		return
	elseif not kind then
		return
	end
	rise(kind, root, COLOURS[kind])
	local function count(amount: number)
		popup(kind, amount, WORDS[kind], COLOURS[kind], HEIGHT[kind])
	end
	if kind == "xp" then
		count(xpEach[orb.drop] or 0)
		return
	end
	collect:FireServer(orb.drop, kind)
	local _, hum = body()
	if kind == "health" and hum then
		count(hum.MaxHealth * Orbs.health)
	else
		count(((player:GetAttribute("MaxMana") or 100) :: number) * Orbs.mana)
	end
end

-- the server says what fell with the next profile, right after it said where
type Fell = { at: Vector3, floor: number, time: number }
local fell: Fell? = nil
local drops: { [string]: boolean } = {}
for _, loot in Loot do
	for _, drop in loot.drops do
		drops[drop.item] = true
	end
end
local had: { [string]: number }? = nil
Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: { inventory: { [string]: number } } })
	local now, before, from = data.character.inventory, had, fell
	had = table.clone(now)
	fell = nil
	if not before or not from or os.clock() - from.time > 1.5 then
		return
	end
	for id, count in now do
		if drops[id] then
			for _ = 1, math.min(count - (before[id] or 0), 4) do
				spawnItem(from.at, from.floor, id)
			end
		end
	end
end)

Net.event("XpFx").OnClientEvent
	:Connect(function(position: Vector3, xp: number, drop: number, health: number, mana: number)
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { workspace:FindFirstChild("Mobs") :: any, player.Character :: any }
		local ground = workspace:Raycast(position + Vector3.yAxis, Vector3.new(0, -40, 0), params)
		local floor = if ground then ground.Position.Y else position.Y - 2
		fell = { at = position, floor = floor, time = os.clock() }
		local count = math.clamp(math.floor(xp / 12), 3, 6)
		xpEach[drop] = xp / count
		task.delay(LIFETIME + 1, function()
			xpEach[drop] = nil
		end)
		for i = 1, count do
			spawnLight(position, floor, drop, i / count)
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
			local near = orb.kind ~= "xp" and orb.age > 0.7 and away < TOUCH
			if near or (orb.age > orb.wait and (orb.kind == "xp" or orb.item or away < PULL)) then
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
		if orb.kind == "xp" then
			orb.velocity *= math.exp(-dt * 5)
			orb.at = position + orb.velocity * dt
			orb.part:PivotTo(pose(orb))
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
