--!strict
-- the air of the Warden's post, all this client's own: flames on the parts tagged "WardenFlame" (attribute Size), low
-- mist in the "WardenMist" boxes and a few leaves falling in the "WardenLeaves" boxes. Built-in particle pictures and
-- Elderwood's leaf card. Mist and leaves are off at Graphics Low; flames stay, they are the practical lights' source
local CollectionService = game:GetService("CollectionService")

local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local FIRE = "rbxasset://textures/particles/fire_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local LEAF = "rbxassetid://98514387800402"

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
	local size = part:GetAttribute("Size") :: number? or 1
	local e = emitter(part, 16)
	e.Texture = FIRE
	e.Color = ColorSequence.new(Color3.fromRGB(255, 176, 84), Color3.fromRGB(214, 66, 20))
	e.LightEmission = 0.8
	e.LightInfluence = 0
	e.Size = NumberSequence.new(size * 0.9, size * 0.2)
	e.Transparency = fade(0.25, 0.35, 1)
	e.Lifetime = NumberRange.new(0.45, 0.75)
	e.Speed = NumberRange.new(size * 1.4, size * 2.4)
	e.SpreadAngle = Vector2.new(9, 9)
	e.Rotation = NumberRange.new(-20, 20)
end

local function mist(part: BasePart)
	local e = emitter(part, 0)
	e.Texture = SMOKE
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Color = ColorSequence.new(Color3.fromRGB(190, 186, 180))
	e.LightInfluence = 1
	e.Size = NumberSequence.new(12, 16)
	e.Transparency = fade(1, 0.82, 1)
	e.Lifetime = NumberRange.new(9, 13)
	e.Speed = NumberRange.new(0.2, 0.6)
	e.SpreadAngle = Vector2.new(180, 8)
	extra[e] = 0.9
end

local function leaves(part: BasePart)
	local e = emitter(part, 0)
	e.Texture = LEAF
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Color = ColorSequence.new(Color3.fromRGB(196, 132, 56))
	e.LightInfluence = 1
	e.Size = NumberSequence.new(0.45)
	e.Transparency = fade(1, 0, 1)
	e.Lifetime = NumberRange.new(9, 12)
	e.Speed = NumberRange.new(0.6, 1.4)
	e.EmissionDirection = Enum.NormalId.Bottom
	e.SpreadAngle = Vector2.new(35, 35)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-60, 60)
	e.Acceleration = Vector3.new(0.12, -0.08, 0.05)
	extra[e] = 7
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
