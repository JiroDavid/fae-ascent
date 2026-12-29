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

local fliesCalm = 0
local flies = emitter({
	Name = "Fireflies",
	LightEmission = 1,
	LightInfluence = 0,
	Brightness = 3,
	Size = NumberSequence.new(0.26),
	Transparency = BLINK,
	Lifetime = NumberRange.new(5, 9),
	Speed = NumberRange.new(0.4, 1.6),
	SpreadAngle = Vector2.new(180, 180),
	Drag = 0.3,
	Acceleration = Vector3.new(0, 0.15, 0),
})
local pollen = emitter({
	LightEmission = 0.3,
	LightInfluence = 1,
	Brightness = 2,
	Color = ColorSequence.new(Color3.fromRGB(255, 236, 170)),
	Size = NumberSequence.new(0.12),
	Transparency = FADE,
	Lifetime = NumberRange.new(8, 12),
	Speed = NumberRange.new(0.2, 0.8),
	SpreadAngle = Vector2.new(180, 180),
	Drag = 0.5,
	Acceleration = Vector3.new(0.3, 0.05, 0.2),
})
local embers = emitter({
	LightEmission = 1,
	LightInfluence = 0,
	Brightness = 2.2,
	Color = ColorSequence.new(Color3.fromRGB(255, 176, 80), Color3.fromRGB(255, 72, 24)),
	Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(1, 0.05) }),
	Transparency = FADE,
	Lifetime = NumberRange.new(4, 7),
	Speed = NumberRange.new(1, 3),
	EmissionDirection = Enum.NormalId.Top,
	SpreadAngle = Vector2.new(35, 35),
	Acceleration = Vector3.new(1.2, 1.6, 0.6),
	Drag = 0.4,
	RotSpeed = NumberRange.new(-90, 90),
})
local ash = emitter({
	Texture = SMOKE,
	LightEmission = 0,
	LightInfluence = 1,
	Color = ColorSequence.new(Color3.fromRGB(120, 108, 104)),
	Size = NumberSequence.new(0.35),
	Transparency = FADE,
	Lifetime = NumberRange.new(8, 12),
	Speed = NumberRange.new(0.5, 1.5),
	EmissionDirection = Enum.NormalId.Bottom,
	SpreadAngle = Vector2.new(50, 50),
	Acceleration = Vector3.new(1, -0.6, 0.4),
	Drag = 0.3,
	Rotation = NumberRange.new(0, 360),
	RotSpeed = NumberRange.new(-60, 60),
})
local lunar = emitter({
	LightEmission = 1,
	LightInfluence = 0.2,
	Brightness = 1.6,
	Color = ColorSequence.new(Color3.fromRGB(190, 200, 255), Color3.fromRGB(210, 186, 255)),
	Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(0.5, 0.22),
		NumberSequenceKeypoint.new(1, 0.1),
	}),
	Transparency = FADE,
	Lifetime = NumberRange.new(9, 14),
	Speed = NumberRange.new(0.2, 0.7),
	SpreadAngle = Vector2.new(180, 180),
	Drag = 0.4,
	Acceleration = Vector3.new(0.2, 0.25, 0.1),
})

-- Moonmere: paper sky lanterns drifting up over the lake at night. Glowing parts only, no lights; they ride with the
-- camera like the motes, and wrap back down when they rise out of sight.
local LAKE_Y = 6
local LANTERNS = 36
local skyLanterns: { { part: BasePart, at: Vector3, rise: number, phase: number } } = {}
local lanternFolder = Instance.new("Folder")
lanternFolder.Name = "SkyLanterns"
lanternFolder.Parent = workspace
local lanternRng = Random.new(7)
local function lanternSpot(around: Vector3, anyHeight: boolean): Vector3
	local a = lanternRng:NextNumber(0, math.pi * 2)
	local r = lanternRng:NextNumber(40, 260)
	local h = if anyHeight then lanternRng:NextNumber(30, 150) else lanternRng:NextNumber(26, 40)
	return Vector3.new(around.X + math.cos(a) * r, LAKE_Y + h, around.Z + math.sin(a) * r)
end
-- BulkMoveTo lists, filled again each frame instead of made new
local lanternParts: { BasePart } = {}
local lanternCfs: { CFrame } = {}
for i = 1, LANTERNS do
	local p = Instance.new("Part")
	p.Name = "SkyLantern"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = Color3.fromRGB(255, 168, 92):Lerp(Color3.fromRGB(255, 206, 140), lanternRng:NextNumber())
	p.Size = Vector3.new(1.1, 1.5, 1.1) * lanternRng:NextNumber(0.8, 1.3)
	p.Transparency = 1
	p.CFrame = CFrame.new(0, -500, 0)
	p.Parent = lanternFolder
	lanternParts[i] = p
	skyLanterns[i] =
		{ part = p, at = Vector3.zero, rise = lanternRng:NextNumber(0.6, 1.4), phase = lanternRng:NextNumber(0, 10) }
end
local lanternsOn = false
local lanternFade = 1
local sky = Lighting:FindFirstChildOfClass("Sky")
local moonSize = -1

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

-- the fireflies placed in the Elderwood glades follow the same dark gate; their Rate is scaled (EmitterCull owns Enabled).
-- An emitter that leaves gets its base rate back and is dropped, so if it comes back (streamed in again as a new
-- instance, or moved) it is read at its true base rate
local glades: { [ParticleEmitter]: number } = {}
local gladeLevel = 0
task.spawn(function()
	local root = workspace:WaitForChild("ElderVibe", 30)
	if not root then
		return
	end
	local function glade(d: Instance)
		if d:IsA("ParticleEmitter") and d.Parent and d.Parent.Name == "Motes" and not glades[d] then
			-- the scan below yields, so an emitter from its list may have left already
			if not d:IsDescendantOf(root) then
				return
			end
			glades[d] = d.Rate
			d.Rate = d.Rate * gladeLevel
		end
	end
	root.DescendantAdded:Connect(glade)
	root.DescendantRemoving:Connect(function(d)
		local rate = glades[d :: ParticleEmitter]
		if rate then
			glades[d :: ParticleEmitter] = nil
			(d :: ParticleEmitter).Rate = rate
		end
	end)
	local seen = 0
	for _, d in root:GetDescendants() do
		glade(d)
		seen += 1
		if seen % 5000 == 0 then
			task.wait()
		end
	end
end)

RunService.PreRender:Connect(function(dt)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	volume.CFrame = CFrame.new(camera.CFrame.Position + Vector3.new(0, -4, 0))
	if lanternsOn then
		local here = camera.CFrame.Position
		local cfs = lanternCfs
		local t = os.clock()
		for i, l in skyLanterns do
			l.at += Vector3.new(math.sin(t * 0.21 + l.phase) * 0.25, l.rise, math.cos(t * 0.17 + l.phase) * 0.2) * dt
			local flat = Vector3.new(l.at.X - here.X, 0, l.at.Z - here.Z)
			if l.at.Y > LAKE_Y + 170 or flat.Magnitude > 300 or l.at == Vector3.zero then
				l.at = lanternSpot(here, l.at == Vector3.zero)
			end
			cfs[i] = CFrame.new(l.at) * CFrame.Angles(0, t * 0.1 + l.phase, 0)
		end
		workspace:BulkMoveTo(lanternParts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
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
	-- only in real dark (DayCycle's Dark: 0 until about clock 18.6, 1 from 19)
	local nightish = (Lighting:GetAttribute("Dark") or 0) :: number
	local level = nightish * dry
	if math.abs(level - gladeLevel) > 0.02 or (level == 0) ~= (gladeLevel == 0) then
		gladeLevel = level
		for e, rate in glades do
			e.Rate = rate * level
		end
	end
	-- in the city they are few, small and dim, or they read as snow over the plaza
	local calm = math.round(aster * 20) / 20
	if calm ~= fliesCalm then
		fliesCalm = calm
		flies.Size = NumberSequence.new(0.26 - 0.17 * calm)
		flies.Brightness = 3 - 2 * calm
	end
	flies.Rate = scale * dry * nightish * (70 * elder + 5 * aster + 14 * moon + 30 * sample)
	pollen.Rate = scale * dry * (1 - night) * (40 * elder + 14 * aster + 20 * sample)
	embers.Rate = scale * forge * (24 + 26 * night) * (1 - 0.6 * rain)
	ash.Rate = scale * forge * 16 * dry
	lunar.Rate = scale * moon * dry * (8 + 22 * night)

	local want = moon * dry * math.clamp((night - 0.35) / 0.4, 0, 1)
	lanternsOn = want > 0.02
	local fade = if lanternsOn then 1 - want * 0.92 else 1
	if math.abs(fade - lanternFade) > 0.01 then
		lanternFade = fade
		for _, l in skyLanterns do
			l.part.Transparency = fade
		end
	end
	-- the moon hangs bigger over Moonmere's lake
	local size = math.floor((13 + 12 * moon) * 2 + 0.5) / 2
	if sky and size ~= moonSize then
		moonSize = size
		sky.MoonAngularSize = size
	end
end)
