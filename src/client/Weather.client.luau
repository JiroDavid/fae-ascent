--!strict
-- rain and spring petals fall in a box that follows the camera; the sky itself is handled in DayCycle
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Weather = require(ReplicatedStorage:WaitForChild("Shared").Rules.Weather)

local function emitter(parent: Instance, properties: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.LightEmission = 0.2
	e.LockedToPart = false
	for name, value in properties do
		(e :: any)[name] = value
	end
	e.Parent = parent
	return e
end

local box = Instance.new("Part")
box.Name = "WeatherBox"
box.Anchored, box.CanCollide, box.CanQuery, box.CanTouch = true, false, false, false
box.Transparency = 1
box.Size = Vector3.new(150, 1, 150)
box.Parent = workspace

local drops = emitter(box, {
	Texture = "rbxasset://textures/particles/sparkles_main.dds",
	Color = ColorSequence.new(Color3.fromRGB(215, 232, 255)),
	Transparency = NumberSequence.new(0.3),
	Size = NumberSequence.new(1.4),
	Lifetime = NumberRange.new(0.8, 1),
	Speed = NumberRange.new(120, 140),
	EmissionDirection = Enum.NormalId.Bottom,
	Orientation = Enum.ParticleOrientation.VelocityParallel,
	Squash = NumberSequence.new(-4),
	Acceleration = Vector3.new(-14, -40, 0),
	LightInfluence = 0.3,
})
local petals = emitter(box, {
	-- one petal turning over, 16 frames (art/fx/petal.py)
	Texture = "rbxassetid://95979388063481",
	FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
	FlipbookMode = Enum.ParticleFlipbookMode.Loop,
	FlipbookFramerate = NumberRange.new(7, 14),
	FlipbookStartRandom = true,
	Color = ColorSequence.new(Color3.fromRGB(255, 226, 222), Color3.fromRGB(255, 246, 240)),
	Transparency = NumberSequence.new(0),
	Size = NumberSequence.new(0.4),
	-- a white petal in the sun must not burn out
	Brightness = 0.75,
	Lifetime = NumberRange.new(7, 10),
	Speed = NumberRange.new(2, 5),
	EmissionDirection = Enum.NormalId.Bottom,
	Rotation = NumberRange.new(0, 360),
	RotSpeed = NumberRange.new(-70, 70),
	Acceleration = Vector3.new(4, -2, 2),
	SpreadAngle = Vector2.new(40, 40),
	LightEmission = 0,
	LightInfluence = 0.8,
})

local PETALS = {
	Aster = { Color3.fromRGB(255, 226, 222), Color3.fromRGB(255, 246, 240) },
	Elder = { Color3.fromRGB(196, 212, 108), Color3.fromRGB(244, 222, 140) },
	Moon = { Color3.fromRGB(196, 186, 255), Color3.fromRGB(232, 232, 255) },
	Forge = { Color3.fromRGB(255, 170, 96), Color3.fromRGB(150, 132, 126) },
	Sample = { Color3.fromRGB(255, 236, 214), Color3.fromRGB(255, 248, 236) },
}
local shown = PETALS.Aster

RunService.PreRender:Connect(function()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local sky = Weather.sky(workspace:GetServerTimeNow(), workspace:GetAttribute("WeatherOverride"))
	box.Position = camera.CFrame.Position + Vector3.new(0, 70, 0)
	drops.Rate = 6000 * sky.rain
	petals.Rate = 220 * sky.spring
	if sky.spring > 0 then
		-- each homeland drops its own palette: gold-green leaves in Elderwood (never pink), lunar petals in Moonmere
		local best, colour = (Lighting:GetAttribute("WAster") or 0) :: number, PETALS.Aster
		for zone, c in PETALS do
			local w = (Lighting:GetAttribute("W" .. zone) or 0) :: number
			if w > best then
				best, colour = w, c
			end
		end
		if colour ~= shown then
			shown = colour
			petals.Color = ColorSequence.new(colour[1], colour[2])
		end
	end
end)
