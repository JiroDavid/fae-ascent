--!strict
-- the air of the Warden's post and the infected forest, all this client's own: flames, embers and their light on the
-- parts tagged "WardenFlame" (attribute Size), low mist in the "WardenMist" boxes (attribute Color) and a few leaves
-- falling in the "WardenLeaves" boxes. Mist and leaves are off at Graphics Low; flames stay, they are the practical lights' source
local CollectionService = game:GetService("CollectionService")

local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local FIRE = "rbxasset://textures/particles/fire_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
-- our own single leaf and ember (Data/BossFx.TEXTURES), white and grey on alpha
local LEAF = "rbxassetid://79466350653366"
local EMBER = "rbxassetid://104281435410746"

local extra: { [ParticleEmitter]: number } = {}

local function emitter(parent: Instance, rate: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Rate = rate
	e.Parent = parent
	return e
end

local function fade(a: number, b: number, c: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, a),
		NumberSequenceKeypoint.new(0.4, b),
		NumberSequenceKeypoint.new(1, c),
	})
end

local function flame(part: BasePart)
	local size = (part:GetAttribute("Size") :: number? or 1) * 1.8
	local e = emitter(part, 24)
	e.Texture = FIRE
	e.Color = ColorSequence.new(Color3.fromRGB(255, 190, 90), Color3.fromRGB(222, 66, 16))
	e.LightEmission = 0.75
	e.LightInfluence = 0
	e.Brightness = 2
	e.Size = NumberSequence.new(size, size * 0.2)
	e.Transparency = fade(0.1, 0.25, 1)
	e.Lifetime = NumberRange.new(0.5, 0.85)
	e.Speed = NumberRange.new(size * 1.1, size * 2)
	e.SpreadAngle = Vector2.new(8, 8)
	e.Rotation = NumberRange.new(-20, 20)

	local sparks = emitter(part, 4)
	sparks.Texture = EMBER
	sparks.Color = ColorSequence.new(Color3.fromRGB(255, 164, 70), Color3.fromRGB(200, 60, 20))
	sparks.LightEmission = 1
	sparks.LightInfluence = 0
	sparks.Size = NumberSequence.new(0.16, 0.05)
	sparks.Transparency = fade(0, 0.1, 1)
	sparks.Lifetime = NumberRange.new(1.1, 2.2)
	sparks.Speed = NumberRange.new(2, 3.5)
	sparks.SpreadAngle = Vector2.new(22, 22)
	sparks.Acceleration = Vector3.new(0.3, 1.2, 0.2)
	sparks.Drag = 0.6

	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 150, 70)
	light.Range = 5 + size * 2
	light.Brightness = 1.6
	light.Shadows = false
	light.Parent = part
end

local function mist(part: BasePart)
	local e = emitter(part, 0)
	e.Texture = SMOKE
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Color = ColorSequence.new(part:GetAttribute("Color") :: Color3? or Color3.fromRGB(190, 186, 180))
	e.LightInfluence = 1
	e.Size = NumberSequence.new(12, 16)
	e.Transparency = fade(1, 0.82, 1)
	e.Lifetime = NumberRange.new(9, 13)
	e.Speed = NumberRange.new(0.2, 0.6)
	e.SpreadAngle = Vector2.new(180, 8)
	extra[e] = 0.9
end

-- gold and rust, one leaf in eight dark red, turning over as it falls
local FALLING = {
	{ Color3.fromRGB(214, 158, 56), 3.5 },
	{ Color3.fromRGB(168, 88, 38), 2.6 },
	{ Color3.fromRGB(124, 34, 30), 0.9 },
}

local function leaves(part: BasePart)
	for i, kind in FALLING do
		local e = emitter(part, 0)
		e.Texture = LEAF
		e.Shape = Enum.ParticleEmitterShape.Box
		e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		e.Color = ColorSequence.new(kind[1] :: Color3)
		e.LightInfluence = 1
		e.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.475, 0.125),
			NumberSequenceKeypoint.new(1, 0.475, 0.125),
		})
		-- squashed to and fro: the leaf shows its face, then its edge
		local flips = {}
		for k = 0, 8 do
			table.insert(flips, NumberSequenceKeypoint.new(k / 8, if (k + i) % 2 == 0 then 0.1 else -1.1, 0.2))
		end
		e.Squash = NumberSequence.new(flips)
		e.Transparency = fade(1, 0, 1)
		e.Lifetime = NumberRange.new(9, 12)
		e.Speed = NumberRange.new(0.6, 1.4)
		e.EmissionDirection = Enum.NormalId.Bottom
		e.SpreadAngle = Vector2.new(35, 35)
		e.Rotation = NumberRange.new(0, 360)
		e.RotSpeed = NumberRange.new(-140, 140)
		e.Acceleration = Vector3.new(0.12, -0.08, 0.05)
		extra[e] = kind[2] :: number
	end
end

local function settle()
	local share = if GraphicsMode.level == "Low" then 0 elseif GraphicsMode.level == "Medium" then 0.5 else 1
	for e, rate in extra do
		e.Rate = rate * share
	end
end

for tag, build in { WardenFlame = flame, WardenMist = mist, WardenLeaves = leaves } do
	local function add(it: Instance)
		if it:IsA("BasePart") then
			build(it)
			settle()
		end
	end
	CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	for _, it in CollectionService:GetTagged(tag) do
		add(it)
	end
end
GraphicsMode.onChanged(settle)
