--!strict
-- air particles that travel with the camera, so every homeland has them for the price of a few emitters:
-- fireflies at night (Elderwood most), sunlit pollen by day, rising embers and falling ash at the Forge,
-- drifting lunar motes over Moonmere. Strength follows DayCycle's zone weights and the time of day.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"

local volume = Instance.new("Part")
volume.Name = "Ambience"
volume.Anchored, volume.CanCollide, volume.CanQuery, volume.CanTouch = true, false, false, false
volume.Transparency = 1
volume.Size = Vector3.new(130, 30, 130)
volume.Parent = workspace

local function emitter(props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Rate = 0
	e.Texture = SPARK
	for name, value in props do
		(e :: any)[name] = value
	end
	e.Parent = volume
	return e
end

local BLINK = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.15, 0),
	NumberSequenceKeypoint.new(0.35, 0.8),
	NumberSequenceKeypoint.new(0.55, 0),
	NumberSequenceKeypoint.new(0.75, 0.8),
	NumberSequenceKeypoint.new(0.88, 0),
	NumberSequenceKeypoint.new(1, 1),
})
local FADE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.2, 0.2),
	NumberSequenceKeypoint.new(0.8, 0.3),
	NumberSequenceKeypoint.new(1, 1),
})

local flies = emitter({
	LightEmission = 1, LightInfluence = 0, Brightness = 3,
	Size = NumberSequence.new(0.26), Transparency = BLINK,
	Lifetime = NumberRange.new(5, 9), Speed = NumberRange.new(0.4, 1.6),
	SpreadAngle = Vector2.new(180, 180), Drag = 0.3, Acceleration = Vector3.new(0, 0.15, 0),
})
local pollen = emitter({
	LightEmission = 0.3, LightInfluence = 1, Brightness = 2,
	Color = ColorSequence.new(Color3.fromRGB(255, 236, 170)),
	Size = NumberSequence.new(0.12), Transparency = FADE,
	Lifetime = NumberRange.new(8, 12), Speed = NumberRange.new(0.2, 0.8),
	SpreadAngle = Vector2.new(180, 180), Drag = 0.5, Acceleration = Vector3.new(0.3, 0.05, 0.2),
})
local embers = emitter({
	LightEmission = 1, LightInfluence = 0, Brightness = 2.2,
	Color = ColorSequence.new(Color3.fromRGB(255, 176, 80), Color3.fromRGB(255, 72, 24)),
	Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(1, 0.05) }),
	Transparency = FADE,
	Lifetime = NumberRange.new(4, 7), Speed = NumberRange.new(1, 3),
	EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(35, 35),
	Acceleration = Vector3.new(1.2, 1.6, 0.6), Drag = 0.4,
	RotSpeed = NumberRange.new(-90, 90),
})
local ash = emitter({
	Texture = SMOKE, LightEmission = 0, LightInfluence = 1,
	Color = ColorSequence.new(Color3.fromRGB(120, 108, 104)),
	Size = NumberSequence.new(0.35), Transparency = FADE,
	Lifetime = NumberRange.new(8, 12), Speed = NumberRange.new(0.5, 1.5),
	EmissionDirection = Enum.NormalId.Bottom, SpreadAngle = Vector2.new(50, 50),
	Acceleration = Vector3.new(1, -0.6, 0.4), Drag = 0.3,
	Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60),
})
local lunar = emitter({
	LightEmission = 1, LightInfluence = 0.2, Brightness = 1.6,
	Color = ColorSequence.new(Color3.fromRGB(190, 200, 255), Color3.fromRGB(210, 186, 255)),
	Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.5, 0.22), NumberSequenceKeypoint.new(1, 0.1) }),
	Transparency = FADE,
	Lifetime = NumberRange.new(9, 14), Speed = NumberRange.new(0.2, 0.7),
	SpreadAngle = Vector2.new(180, 180), Drag = 0.4, Acceleration = Vector3.new(0.2, 0.25, 0.1),
})

-- fewer particles on low graphics settings
local function budget(): number
	local ok, level = pcall(function()
		return UserSettings().GameSettings.SavedQualityLevel.Value
	end)
	if not ok or level == 0 then
		return 1
	end
	return math.clamp(level / 6, 0.35, 1)
end
local scale = budget()
local tick = 0

RunService.PreRender:Connect(function(dt)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	volume.CFrame = CFrame.new(camera.CFrame.Position + Vector3.new(0, -4, 0))
	tick += dt
	if tick < 0.5 then
		return
	end
	tick = 0
	scale = budget()
	local night = (Lighting:GetAttribute("Night") or 0) :: number
	local rain = (Lighting:GetAttribute("Rain") or 0) :: number
	local dry = 1 - rain
	local forge = (Lighting:GetAttribute("WForge") or 0) :: number
	local elder = (Lighting:GetAttribute("WElder") or 0) :: number
	local moon = (Lighting:GetAttribute("WMoon") or 0) :: number
	local aster = (Lighting:GetAttribute("WAster") or 0) :: number
	local sample = (Lighting:GetAttribute("WSample") or 0) :: number
	local tint = (Lighting:GetAttribute("Motes") or Color3.fromRGB(214, 255, 130)) :: Color3
	flies.Color = ColorSequence.new(tint, tint:Lerp(Color3.fromRGB(255, 214, 110), 0.5))
	local nightish = math.clamp((night - 0.4) / 0.6, 0, 1)
	flies.Rate = scale * dry * nightish * (70 * elder + 30 * aster + 14 * moon + 30 * sample)
	pollen.Rate = scale * dry * (1 - night) * (40 * elder + 14 * aster + 20 * sample)
	embers.Rate = scale * forge * (24 + 26 * night) * (1 - 0.6 * rain)
	ash.Rate = scale * forge * 16 * dry
	lunar.Rate = scale * moon * dry * (8 + 22 * night)
end)
