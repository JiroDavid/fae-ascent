--!strict
-- what a slain enemy gives goes straight to whoever earned it. One soft light for each thing, green for health, blue for
-- mana, cream for experience, comes up out of the body, hangs for a breath and flows into him. Nothing bursts, bounces or
-- lies about. What it left for the bag comes the same way, as the model the bag shows. It is in the bag already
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
local Finishers = require(script.Parent:WaitForChild("Finishers"))

type Kind = "health" | "mana" | "xp"
-- item: what is in the bag, the others are lights worth so many pieces of their kind
type Orb = {
	part: BasePart,
	at: Vector3,
	kind: Kind?,
	item: string?,
	drop: number,
	pieces: number,
	velocity: Vector3,
	age: number,
	wait: number,
	chasing: number?,
	phase: number,
}
type Popup = { gui: BillboardGui, label: TextLabel, amount: number, last: number }

-- moss, moonlit water and lantern amber out of the city's own colours, never pure ones
local COLOURS: { [Kind]: Color3 } = {
	health = Color3.fromRGB(134, 182, 74),
	mana = Color3.fromRGB(108, 178, 226),
	xp = Color3.fromRGB(216, 166, 73),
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

-- seconds they take to come up and hang there before the first leaves, and how far apart they go
local HANG, APART = 0.45, 0.09
-- side: -1 to 1, which way it leans out of the body. turn: its place in the row
local function launch(part: BasePart, position: Vector3, side: number, turn: number): Orb
	part.Name = "Orb"
	local across = workspace.CurrentCamera.CFrame.RightVector
	local orb: Orb = {
		part = part,
		drop = 0,
		pieces = 0,
		at = position,
		velocity = across * side * 6 + Vector3.new(0, 11 - math.abs(side) * 2, 0),
		age = 0,
		wait = HANG + turn * APART,
		phase = math.random() * 6,
	}
	part:PivotTo(CFrame.new(position))
	table.insert(orbs, orb)
	return orb
end

local function picture(parent: Instance, colour: Color3, share: number): ImageLabel
	local label = Instance.new("ImageLabel")
	label.AnchorPoint, label.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	label.Size, label.BackgroundTransparency = UDim2.fromScale(share, share), 1
	label.Image, label.ImageColor3 = Fx.TEX.spark, colour
	label.Parent = parent
	return label
end

local function spawnLight(position: Vector3, kind: Kind, pieces: number, drop: number, side: number, turn: number)
	local colour = COLOURS[kind]
	local part = Instance.new("Part")
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
	part.Size, part.Transparency = Vector3.one * 0.2, 1
	part.Parent = workspace

	local glow = Instance.new("BillboardGui")
	glow.Size, glow.LightInfluence = UDim2.fromScale(1.3, 1.3), 0
	-- the light itself has to carry over sunlit grass, the cream in its middle does that
	picture(picture(glow, colour, 1), CREAM, 0.5)
	glow.Parent = part

	local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
	top.Position, bottom.Position = Vector3.new(0, 0.12, 0), Vector3.new(0, -0.12, 0)
	top.Parent, bottom.Parent = part, part
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = top, bottom
	trail.Color = ColorSequence.new(CREAM, colour)
	trail.LightEmission, trail.Lifetime, trail.FaceCamera = 0.3, 0.32, true
	trail.Transparency = NumberSequence.new(0.2, 1)
	trail.WidthScale = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.15),
		NumberSequenceKeypoint.new(0.2, 1),
		NumberSequenceKeypoint.new(1, 0),
	})
	trail.Parent = part

	local orb = launch(part, position, side, turn)
	orb.kind, orb.drop, orb.pieces = kind, drop, pieces
end

-- half as large as it was made, so it fits a hand
local function spawnItem(position: Vector3, id: string, side: number, turn: number)
	local part = ItemModel.prop(id)
	if not part then
		return
	end
	part.Size *= 0.55
	part.Parent = workspace
	launch(part, position, side, turn).item = id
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

local xpOf: { [number]: number } = {}
-- how many of a thing the model that is on its way stands for
local more: { [string]: number } = {}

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
		popup(item, more[item] or 1, Items[item].name, CREAM, 4.3 + line * 0.9)
		return
	elseif not kind then
		return
	end
	rise(kind, root, COLOURS[kind])
	local function count(amount: number)
		popup(kind, amount, WORDS[kind], COLOURS[kind], HEIGHT[kind])
	end
	if kind == "xp" then
		count(xpOf[orb.drop] or 0)
		xpOf[orb.drop] = nil
		return
	end
	for _ = 1, orb.pieces do
		collect:FireServer(orb.drop, kind)
	end
	local _, hum = body()
	if kind == "health" and hum then
		count(hum.MaxHealth * Orbs.health * orb.pieces)
	else
		count(((player:GetAttribute("MaxMana") or 100) :: number) * Orbs.mana * orb.pieces)
	end
end

-- the server says what fell with the next profile, right after it said where
type Fell = { at: Vector3, time: number, show: (() -> Vector3)? }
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
	-- one of each sort is enough to see what it was, they go last
	local new = {}
	for id, count in now do
		if drops[id] and count > (before[id] or 0) then
			table.insert(new, id)
			more[id] = count - (before[id] or 0)
		end
	end
	local function all(at: Vector3)
		for i, id in new do
			spawnItem(at, id, (i - (#new + 1) / 2) * 0.6, 3 + i)
		end
	end
	local show = from.show
	if show then
		task.spawn(function()
			all(show())
		end)
	else
		all(from.at)
	end
end)

Net.event("XpFx").OnClientEvent
	:Connect(function(position: Vector3, xp: number, drop: number, health: number, mana: number)
		-- after a finisher it waits for the end of the picture and comes out of the body where that is drawn
		local show = Finishers.loot(position)
		fell = { at = position, time = os.clock(), show = show }
		xpOf[drop] = xp
		if show then
			position = show()
		end
		spawnLight(position, "xp", 1, drop, 0, 2)
		if health > 0 then
			spawnLight(position, "health", health, drop, -1, 0)
		end
		if mana > 0 then
			spawnLight(position, "mana", mana, drop, 1, 1)
		end
	end)

RunService.PreRender:Connect(function(dt: number)
	local root, hum = body()
	local alive = root ~= nil and hum ~= nil and hum.Health > 0
	for i = #orbs, 1, -1 do
		local orb = orbs[i]
		orb.age += dt
		if not alive or not root then
			orb.part:Destroy()
			table.remove(orbs, i)
			continue
		end
		if orb.age > orb.wait then
			local chasing = (orb.chasing or 0) + dt
			orb.chasing = chasing
			local speed = 14 + chasing * 130
			local way = root.Position - orb.at
			orb.velocity = orb.velocity:Lerp(way.Unit * speed, math.min(1, dt * 10))
			if way.Magnitude < math.max(2, speed * dt * 1.5) then
				absorb(orb, root)
				orb.part:Destroy()
				table.remove(orbs, i)
				continue
			end
		else
			orb.velocity *= math.exp(-dt * 5)
		end
		orb.at += orb.velocity * dt
		orb.part:PivotTo(CFrame.new(orb.at) * CFrame.Angles(0, orb.age * 1.2 + orb.phase, 0))
	end
end)
