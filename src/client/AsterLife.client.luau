--!strict
-- Aster's own life, all client side: a small pool of real lamp lights that follows the camera through the city at
-- night (lights only sit on real lantern and lamp heads), blossom petals and plaza dust motes by day, doves wheeling
-- over the star fountain and the cathedral, a soft mist off the fountain, sun glints on the harbour, and paper sky
-- lanterns rising from the great plaza on festival evenings. Strength follows DayCycle's WAster weight.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local Rules = game:GetService("ReplicatedStorage"):WaitForChild("Shared").Rules
local DayCycle = require(Rules.DayCycle)
local LampData = require(script.Parent:WaitForChild("AsterLampData"))

local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"

local PLAZA = Vector3.new(300, 173.4, -25)
local CATHEDRAL = Vector3.new(-177, 208, -291)
local HARBOUR = Vector3.new(-1242, 0, 428)
local LAMP = Color3.fromRGB(255, 206, 156)
local CREAM = Color3.fromHex("EFE3C8")
local SALMON = Color3.fromHex("D88666")
local GOLDEN = Color3.fromRGB(255, 226, 160)

local folder = Instance.new("Folder")
folder.Name = "AsterLife"
folder.Parent = workspace

local function holder(name: string, at: Vector3, size: Vector3): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = size
	p.CFrame = CFrame.new(at)
	p.Parent = folder
	return p
end

local function emitter(parent: Instance, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Rate = 0
	e.Texture = SPARK
	for name, value in props do
		(e :: any)[name] = value
	end
	e.Parent = parent
	return e
end

local FADE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.2, 0.15),
	NumberSequenceKeypoint.new(0.8, 0.3),
	NumberSequenceKeypoint.new(1, 1),
})

-- petals and motes ride with the camera like Ambience's pollen
local volume = holder("AsterAir", Vector3.zero, Vector3.new(120, 26, 120))
-- outside the AsterLife folder so EmitterCull never pins it to where it was made
volume.Parent = workspace
local petals = emitter(volume, {
	Texture = SMOKE,
	LightEmission = 0.1,
	LightInfluence = 1,
	Color = ColorSequence.new(CREAM, SALMON),
	Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.18), NumberSequenceKeypoint.new(1, 0.12) }),
	Transparency = FADE,
	Lifetime = NumberRange.new(7, 11),
	Speed = NumberRange.new(0.6, 1.6),
	EmissionDirection = Enum.NormalId.Bottom,
	SpreadAngle = Vector2.new(60, 60),
	Acceleration = Vector3.new(1.1, -0.35, 0.6),
	Drag = 0.4,
	Rotation = NumberRange.new(0, 360),
	RotSpeed = NumberRange.new(-120, 120),
	Squash = NumberSequence.new(0.6),
})
local motes = emitter(volume, {
	LightEmission = 0.6,
	LightInfluence = 0.6,
	Brightness = 1.6,
	Color = ColorSequence.new(GOLDEN),
	Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.06),
		NumberSequenceKeypoint.new(0.5, 0.14),
		NumberSequenceKeypoint.new(1, 0.06),
	}),
	Transparency = FADE,
	Lifetime = NumberRange.new(8, 13),
	Speed = NumberRange.new(0.1, 0.4),
	SpreadAngle = Vector2.new(180, 180),
	Drag = 0.6,
	Acceleration = Vector3.new(0.1, 0.12, 0.05),
})

-- fixed emitters carry CullReach so EmitterCull stops them when the camera is far away
local mistHolder = holder("FountainMist", PLAZA + Vector3.new(0, 4, 0), Vector3.new(30, 2, 30))
local mist = emitter(mistHolder, {
	Texture = SMOKE,
	LightEmission = 0.15,
	LightInfluence = 1,
	Color = ColorSequence.new(Color3.fromRGB(236, 244, 246)),
	Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2), NumberSequenceKeypoint.new(1, 6) }),
	Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.3, 0.86),
		NumberSequenceKeypoint.new(1, 1),
	}),
	Lifetime = NumberRange.new(4, 7),
	Speed = NumberRange.new(0.6, 1.4),
	EmissionDirection = Enum.NormalId.Top,
	SpreadAngle = Vector2.new(40, 40),
	Acceleration = Vector3.new(0.4, 0.2, 0.2),
	Drag = 0.5,
	Rotation = NumberRange.new(0, 360),
	RotSpeed = NumberRange.new(-20, 20),
})
mist:SetAttribute("CullReach", 220)
local glintHolder = holder("HarbourGlints", HARBOUR + Vector3.new(0, 0.4, 60), Vector3.new(300, 0.5, 240))
local glints = emitter(glintHolder, {
	LightEmission = 1,
	LightInfluence = 0,
	Brightness = 3,
	Color = ColorSequence.new(Color3.fromRGB(255, 244, 214)),
	Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.5, 0.5),
		NumberSequenceKeypoint.new(1, 0),
	}),
	Lifetime = NumberRange.new(0.5, 1.1),
	Speed = NumberRange.new(0, 0),
})
glints:SetAttribute("CullReach", 520)

-- the lamp pool: a few real lights moved onto the nearest lantern and lamp heads; LightShadows gives the closest
-- ones shadows. Everything else in Aster glows through its neon alone.
local POOL = 22
local REACH = 170
-- two pool lights closer than this would stack into one hot spot on the paving
local SPACING = 15
local fixtures: { Vector3 } = {}
local function addFixture(at: Vector3)
	for _, f in fixtures do
		if (f - at).Magnitude < 5 then
			return
		end
	end
	table.insert(fixtures, at)
end
local function gather()
	table.clear(fixtures)
	for _, entry in string.split(LampData, ";") do
		local xyz = string.split(entry, ",")
		local x, y, z = tonumber(xyz[1]), tonumber(xyz[2]), tonumber(xyz[3])
		if x and y and z then
			table.insert(fixtures, Vector3.new(x, y, z))
		end
	end
	local unity = workspace:FindFirstChild("AsterUnity")
	if unity then
		for _, d in unity:GetDescendants() do
			if d:IsA("BasePart") and d.Name == "Paper" then
				addFixture(d.Position)
			end
		end
	end
	local theme = workspace:FindFirstChild("AsterTheme")
	if theme then
		for _, m in theme:GetChildren() do
			local glow = string.sub(m.Name, 1, 10) == "BannerPole" and m:FindFirstChild("Glow")
			if glow and glow:IsA("BasePart") then
				addFixture(glow.Position)
			end
		end
	end
	local green = workspace:FindFirstChild("AsterDenseGreen")
	if green then
		for _, d in green:GetChildren() do
			if d:IsA("BasePart") and string.find(d.Name, "Lamp_Glow") then
				addFixture(d.Position)
			end
		end
	end
	-- the plaza's lamp posts are baked into its floor mesh: eight on the warm band, four on the fountain dais
	for i = 0, 7 do
		local t = math.pi / 8 + math.pi * i / 4
		addFixture(PLAZA + Vector3.new(math.cos(t) * 63.75, 9.2, math.sin(t) * 63.75))
	end
	for i = 0, 3 do
		local t = math.pi / 8 + math.pi * i / 2
		addFixture(PLAZA + Vector3.new(math.cos(t) * 25.8, 8.4, math.sin(t) * 25.8))
	end
end
task.delay(5, gather)
task.delay(40, gather)

local pool: { { part: Part, light: PointLight } } = {}
for i = 1, POOL do
	local p = holder("AsterLamp", Vector3.new(0, -500, 0), Vector3.one * 0.2)
	local l = Instance.new("PointLight")
	l.Color = LAMP
	-- 32 washed whole upper floors and the paving round a door lantern (Garden Lane timber house); 18 keeps each pool
	-- on its own doorway and lamp foot (night shots 2026-12-22, Review0721_swarm/a1c)
	l.Range = 18
	l.Brightness = 0
	l.Shadows = false
	l.Enabled = false
	l.Parent = p
	pool[i] = { part = p, light = l }
end

-- doves: three parts each, wheeling in loose rings; moved with BulkMoveTo only while the camera is near
type Dove = {
	body: Part,
	left: Part,
	right: Part,
	centre: Vector3,
	radius: number,
	height: number,
	speed: number,
	phase: number,
}
local doves: { Dove } = {}
local function piece(size: Vector3, colour: Color3): Part
	local p = holder("Dove", Vector3.new(0, -500, 0), size)
	p.Transparency = 0
	p.Color = colour
	p.Material = Enum.Material.SmoothPlastic
	return p
end
local doveRng = Random.new(19)
for _, flock in { { PLAZA + Vector3.new(0, 30, 0), 10 }, { CATHEDRAL + Vector3.new(0, 52, 0), 8 } } do
	for _ = 1, flock[2] :: number do
		local white = Color3.fromRGB(246, 244, 238):Lerp(Color3.fromRGB(214, 214, 220), doveRng:NextNumber() * 0.5)
		table.insert(doves, {
			body = piece(Vector3.new(0.45, 0.4, 1.1), white),
			left = piece(Vector3.new(1.1, 0.08, 0.55), white),
			right = piece(Vector3.new(1.1, 0.08, 0.55), white),
			centre = flock[1] :: Vector3,
			radius = doveRng:NextNumber(14, 34),
			height = doveRng:NextNumber(-4, 8),
			speed = doveRng:NextNumber(0.18, 0.3) * (if doveRng:NextNumber() < 0.5 then 1 else -1),
			phase = doveRng:NextNumber(0, math.pi * 2),
		})
	end
end
local DOVE_REACH = 420

-- sky lanterns from the plaza on festival evenings: every third night by the server clock, or workspace AsterFestival
local LANTERNS = 30
local skyRng = Random.new(31)
type Sky = { part: Part, at: Vector3, rise: number, phase: number }
local skies: { Sky } = {}
for i = 1, LANTERNS do
	local p = holder("SkyLantern", Vector3.new(0, -500, 0), Vector3.new(1.1, 1.5, 1.1) * skyRng:NextNumber(0.85, 1.25))
	p.Material = Enum.Material.Neon
	p.Color = Color3.fromRGB(255, 168, 92):Lerp(GOLDEN, skyRng:NextNumber())
	skies[i] = { part = p, at = Vector3.zero, rise = skyRng:NextNumber(0.9, 1.7), phase = skyRng:NextNumber(0, 10) }
end
local function skySpot(fresh: boolean): Vector3
	local a = skyRng:NextNumber(0, math.pi * 2)
	local r = skyRng:NextNumber(20, 120)
	local h = if fresh then skyRng:NextNumber(10, 150) else skyRng:NextNumber(4, 12)
	return PLAZA + Vector3.new(math.cos(a) * r, h, math.sin(a) * r)
end

local function budget(): number
	local ok, level = pcall(function()
		return UserSettings().GameSettings.SavedQualityLevel.Value
	end)
	if not ok or level == 0 then
		return 1
	end
	return math.clamp(level / 6, 0.35, 1)
end

local function festival(): boolean
	local forced = workspace:GetAttribute("AsterFestival")
	if typeof(forced) == "boolean" then
		return forced
	end
	return DayCycle.read(workspace:GetServerTimeNow()).night % 3 == 0
end

local dovesOn, skiesOn = false, false
local skyFade = 1
local tick = 0
local lampLevel = 0

-- BulkMoveTo lists, cleared and filled again each frame instead of made new
local doveParts: { BasePart } = {}
local doveCfs: { CFrame } = {}
local skyParts: { BasePart } = {}
local skyCfs: { CFrame } = {}

local function setDoves(on: boolean)
	dovesOn = on
	if not on then
		for _, d in doves do
			d.body.CFrame, d.left.CFrame, d.right.CFrame =
				CFrame.new(0, -500, 0), CFrame.new(0, -500, 0), CFrame.new(0, -500, 0)
		end
	end
end

RunService.PreRender:Connect(function(dt)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local here = camera.CFrame.Position
	volume.CFrame = CFrame.new(here + Vector3.new(0, -2, 0))
	local t = os.clock()
	if dovesOn then
		local parts, cfs = doveParts, doveCfs
		table.clear(parts)
		table.clear(cfs)
		for _, d in doves do
			local a = d.phase + t * d.speed
			local pos = d.centre
				+ Vector3.new(math.cos(a) * d.radius, d.height + math.sin(a * 2.3) * 2, math.sin(a) * d.radius)
			local ahead = d.centre
				+ Vector3.new(
					math.cos(a + 0.05 * math.sign(d.speed)) * d.radius,
					d.height,
					math.sin(a + 0.05 * math.sign(d.speed)) * d.radius
				)
			local cf = CFrame.lookAt(pos, Vector3.new(ahead.X, pos.Y, ahead.Z))
				* CFrame.Angles(0, 0, -0.35 * math.sign(d.speed))
			local flap = math.sin(t * 9 + d.phase * 3) * 0.6
			table.insert(parts, d.body)
			table.insert(cfs, cf)
			table.insert(parts, d.left)
			table.insert(cfs, cf * CFrame.new(-0.25, 0.1, 0) * CFrame.Angles(0, 0, flap) * CFrame.new(-0.55, 0, 0))
			table.insert(parts, d.right)
			table.insert(cfs, cf * CFrame.new(0.25, 0.1, 0) * CFrame.Angles(0, 0, -flap) * CFrame.new(0.55, 0, 0))
		end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
	if skiesOn then
		local parts, cfs = skyParts, skyCfs
		for i, s in skies do
			if s.at == Vector3.zero then
				s.at = skySpot(true)
			end
			s.at += Vector3.new(math.sin(t * 0.2 + s.phase) * 0.35 + 0.25, s.rise, math.cos(t * 0.16 + s.phase) * 0.3) * dt
			if s.at.Y > PLAZA.Y + 190 or ((s.at - PLAZA) * Vector3.new(1, 0, 1)).Magnitude > 180 then
				s.at = skySpot(false)
			end
			parts[i] = s.part
			cfs[i] = CFrame.new(s.at) * CFrame.Angles(0, t * 0.1 + s.phase, 0)
		end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end

	tick += dt
	if tick < 0.4 then
		return
	end
	tick = 0
	local scale = budget()
	local night = (Lighting:GetAttribute("Night") or 0) :: number
	local rain = (Lighting:GetAttribute("Rain") or 0) :: number
	local aster = (Lighting:GetAttribute("WAster") or 0) :: number
	local dry = 1 - rain
	local day = 1 - night
	local plazaNear = math.clamp(1 - ((here - PLAZA) * Vector3.new(1, 0, 1)).Magnitude / 260, 0, 1)

	petals.Rate = scale * dry * aster * (3 + 5 * day)
	motes.Rate = scale * dry * aster * day * (4 + 14 * plazaNear)
	mist.Rate = 6 * aster
	glints.Rate = scale * aster * dry * day * 26

	local wantDoves = aster > 0.5
		and night < 0.6
		and ((here - PLAZA).Magnitude < DOVE_REACH or (here - CATHEDRAL).Magnitude < DOVE_REACH)
	if wantDoves ~= dovesOn then
		setDoves(wantDoves)
	end

	local sky = aster * dry * math.clamp((night - 0.35) / 0.4, 0, 1)
	sky = if festival() and (here - PLAZA).Magnitude < 900 then sky else 0
	skiesOn = sky > 0.02
	local fade = if skiesOn then 1 - sky * 0.92 else 1
	if math.abs(fade - skyFade) > 0.01 then
		skyFade = fade
		for _, s in skies do
			s.part.Transparency = fade
		end
	end

	-- lamps follow the same dusk switch as NightGlow, fading in so the pool never pops
	local want = aster * math.clamp((math.max(night, rain * 0.45) - 0.3) / 0.35, 0, 1)
	lampLevel += (want - lampLevel) * 0.5
	if lampLevel < 0.02 then
		for _, slot in pool do
			if slot.light.Enabled then
				slot.light.Enabled = false
			end
		end
		return
	end
	local near: { { number | Vector3 } } = {}
	for _, at in fixtures do
		local d = (at - here).Magnitude
		if d < REACH then
			table.insert(near, { d, at })
		end
	end
	table.sort(near, function(a, b)
		return (a[1] :: number) < (b[1] :: number)
	end)
	local picks: { Vector3 } = {}
	for _, entry in near do
		local at = entry[2] :: Vector3
		local free = true
		for _, p in picks do
			if (p - at).Magnitude < SPACING then
				free = false
				break
			end
		end
		if free then
			table.insert(picks, at)
			if #picks >= POOL then
				break
			end
		end
	end
	for i, slot in pool do
		local pick = picks[i]
		if pick then
			local at = pick
			if (slot.part.Position - at).Magnitude > 0.05 then
				slot.part.CFrame = CFrame.new(at - Vector3.new(0, 0.9, 0))
			end
			slot.light.Brightness = 1.35 * lampLevel
			slot.light.Enabled = true
		elseif slot.light.Enabled then
			slot.light.Enabled = false
		end
	end
end)
