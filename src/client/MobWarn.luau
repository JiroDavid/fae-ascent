--!strict
-- how an attack announces itself: its shape on the ground, a red diamond over the head that also shows at the edge of
-- the screen when the enemy is out of view, and a sound. Red always means the same: get out, roll or block
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Mobs = require(Shared.Data.Mobs)

local RED = Color3.fromRGB(226, 32, 36)
local DARK = Color3.fromRGB(60, 6, 12)
-- above the floor, so steps in the ground do not cut into it
local LIFT = 0.34
local EDGE, MOST, ARROW = 54, 3, 70

export type Warning = {
	attack: Mobs.Attack,
	folder: Folder,
	parts: { { part: BasePart, at: CFrame } },
	fill: BasePart?,
	diamond: BillboardGui,
	gem: Frame,
	blow: number,
	til: number,
	head: Vector3,
}

local MobWarn = {}
local holder: Folder
local screen: ScreenGui
local arrows: { Frame } = {}

local function gem(parent: Instance, size: UDim2): Frame
	local frame = Instance.new("Frame")
	frame.AnchorPoint, frame.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	frame.Size, frame.Rotation = size, 45
	frame.BackgroundColor3, frame.BorderSizePixel = RED, 0
	local edge = Instance.new("UIStroke")
	edge.Color, edge.Thickness = DARK, 2
	edge.Parent = frame
	frame.Parent = parent
	return frame
end

function MobWarn.start()
	holder = Instance.new("Folder")
	holder.Name = "MobWarnings"
	holder.Parent = workspace
	screen = Instance.new("ScreenGui")
	screen.Name = "MobWarnings"
	screen.ResetOnSpawn, screen.IgnoreGuiInset, screen.DisplayOrder = false, true, 5
	screen.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	for i = 1, MOST do
		arrows[i] = gem(screen, UDim2.fromOffset(20, 20))
		arrows[i].Visible = false
	end
end

local function slab(warning: Warning, size: Vector3, at: CFrame, class: string?): BasePart
	local part = Instance.new(class or "Part") :: BasePart
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
	part.Material, part.Color, part.Transparency = Enum.Material.SmoothPlastic, RED, 0.75
	part.Size = size
	part.Parent = warning.folder
	table.insert(warning.parts, { part = part, at = at })
	return part
end

local LYING = CFrame.Angles(0, 0, math.rad(90))

local function disc(warning: Warning, radius: number, at: CFrame): BasePart
	local part = slab(warning, Vector3.new(0.12, radius * 2, radius * 2), at * LYING) :: Part
	part.Shape = Enum.PartType.Cylinder
	return part
end

-- a piece of a cone: a flat triangle with its tip in the middle, out of two wedges
local function slice(warning: Warning, radius: number, middle: number, half: number, ahead: CFrame)
	local deep, wide = radius * math.cos(half), radius * math.sin(half)
	local out = ahead * CFrame.Angles(0, middle, 0)
	-- a wedge is thick along x and slopes from the bottom front up to the top back
	for _, side in { -1, 1 } do
		local size = Vector3.new(0.12, wide, deep)
		-- its tall end points outwards, its thick side lies on the ground
		local flat = CFrame.fromMatrix(
			Vector3.new(side * wide / 2, 0, -deep / 2),
			Vector3.new(0, side, 0),
			Vector3.new(side, 0, 0),
			Vector3.new(0, 0, -1)
		)
		slab(warning, size, out * flat, "WedgePart")
	end
end

-- length: how far the body will travel, known once it has aimed
local function draw(warning: Warning, length: number)
	for _, one in warning.parts do
		one.part:Destroy()
	end
	warning.parts, warning.fill = {}, nil
	local attack = warning.attack
	local shape = attack.shape
	if attack.style == "ranged" then
		return
	end
	if attack.sweep then
		local wide = attack.sweep.radius * 2
		slab(warning, Vector3.new(wide, 0.12, length), CFrame.new(0, 0, -length / 2))
		disc(warning, wide / 2, CFrame.new(0, 0, -length))
		return
	end
	local ahead = CFrame.new(0, 0, -length)
	if shape.kind == "circle" then
		local middle = ahead * CFrame.new(0, 0, -shape.ahead)
		disc(warning, shape.radius, middle)
		warning.fill = disc(warning, shape.radius * 0.2, middle * CFrame.new(0, 0.06, 0))
	else
		local count = math.ceil(shape.half * 2 / 24)
		local step = math.rad(shape.half * 2 / count)
		for i = 1, count do
			slice(warning, shape.radius, (i - (count + 1) / 2) * step, step / 2, ahead)
		end
	end
end

local SOUND = { light = { 7118966167, 0.55 }, heavy = { 8454586330, 0.5 }, ranged = { 8454586330, 1.25 } }

function MobWarn.new(attack: Mobs.Attack, start: number, root: BasePart): Warning
	local folder = Instance.new("Folder")
	folder.Parent = holder
	local diamond = Instance.new("BillboardGui")
	diamond.Size, diamond.AlwaysOnTop, diamond.LightInfluence = UDim2.fromScale(2.4, 2.4), true, 0
	diamond.MaxDistance = 140
	diamond.Adornee = root
	local blow = start + (attack.hits[1] or attack.release)
	local warning: Warning = {
		attack = attack,
		folder = folder,
		parts = {},
		fill = nil,
		diamond = diamond,
		gem = gem(diamond, UDim2.fromScale(0.5, 0.5)),
		blow = blow,
		til = start + (if attack.sweep then attack.sweep.to else attack.hits[#attack.hits]),
		head = root.Position,
	}
	diamond.Parent = folder
	-- a leap only shows where it comes down once it has picked the place
	if attack.style ~= "leap" then
		draw(warning, if attack.travel then attack.travel.distance else 0)
	end
	local cue = SOUND[if attack.style == "ranged" then "ranged" else attack.blow]
	local sound = Instance.new("Sound")
	sound.SoundId = `rbxassetid://{cue[1]}`
	sound.PlaybackSpeed = cue[2] * (0.92 + math.random() * 0.16)
	sound.Volume = 0.6
	sound.RollOffMinDistance, sound.RollOffMaxDistance = 14, 110
	sound.Parent = root
	sound:Play()
	Debris:AddItem(sound, 3)
	return warning
end

-- it has aimed: the place on the ground is final
function MobWarn.aimed(warning: Warning, length: number)
	draw(warning, length)
end

-- foot: where the attack starts from, on the ground, facing its way
function MobWarn.step(warning: Warning, foot: CFrame, head: Vector3, tall: number, now: number, start: number)
	local x = math.clamp((now - start) / math.max(warning.blow - start, 0.01), 0, 1)
	warning.head = head
	warning.diamond.StudsOffsetWorldSpace = Vector3.new(0, tall, 0)
	-- it swells in at once and beats right before the blow
	local size = 0.5 * math.min(1, (now - start) / 0.12) + (if warning.blow - now < 0.14 then 0.14 else 0)
	warning.gem.Size = UDim2.fromScale(size, size)
	local base = foot * CFrame.new(0, LIFT, 0)
	for _, one in warning.parts do
		one.part.CFrame = base * one.at
		one.part.Transparency = 0.78 - 0.3 * x
	end
	local fill, shape = warning.fill, warning.attack.shape
	if fill then
		local wide = shape.radius * 2 * math.max(x, 0.05)
		fill.Size = Vector3.new(0.12, wide, wide)
	end
end

function MobWarn.stop(warning: Warning, landed: boolean)
	warning.diamond:Destroy()
	for _, one in warning.parts do
		TweenService:Create(one.part, TweenInfo.new(if landed then 0.16 else 0.08), { Transparency = 1 }):Play()
	end
	Debris:AddItem(warning.folder, 0.2)
end

-- diamonds at the edge of the screen for attackers out of view, the next blow first
function MobWarn.edges(list: { Warning }, now: number)
	local camera = workspace.CurrentCamera
	local view = camera.ViewportSize
	local char = Players.LocalPlayer.Character
	local me = if char then char:GetPivot().Position else camera.CFrame.Position
	local hidden: { Warning } = {}
	for _, warning in list do
		local _, seen = camera:WorldToViewportPoint(warning.head)
		if not seen and now < warning.til and (warning.head - me).Magnitude < ARROW then
			table.insert(hidden, warning)
		end
	end
	table.sort(hidden, function(a, b)
		return a.blow < b.blow
	end)
	for i, arrow in arrows do
		local warning = hidden[i]
		arrow.Visible = warning ~= nil
		if warning then
			-- from the space of the camera: a point behind it comes back mirrored from WorldToViewportPoint
			local rel = camera.CFrame:PointToObjectSpace(warning.head)
			local x, y = rel.X, -rel.Y
			if math.abs(x) < 1e-3 and math.abs(y) < 1e-3 then
				y = 1
			end
			local wide, high = view.X / 2 - EDGE, view.Y / 2 - EDGE
			local k = math.min(wide / math.max(math.abs(x), 1e-6), high / math.max(math.abs(y), 1e-6))
			arrow.Position = UDim2.fromOffset(view.X / 2 + x * k, view.Y / 2 + y * k)
			local beat = if warning.blow - now < 0.2 then 30 else 20
			arrow.Size = UDim2.fromOffset(beat, beat)
		end
	end
end

return MobWarn
