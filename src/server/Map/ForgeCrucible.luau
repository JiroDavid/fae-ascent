--!strict
-- The great crucible of the Forge caldera: a colossal iron pouring ladle hung from a slewing crane on the rim shelf,
-- tipped so a thick stream of molten metal falls into the lava lake. Plain parts only (no uploads). The hanging parts
-- sway and the stream flows on the client (CrucibleSway.client); the layout maths for the stream lives in both.
-- Run by ForgeVibeBuild.build(), or alone from Studio: require(ForgeCrucible).build(workspace.ForgeVibe, lakeCentre)
local ForgeCrucible = {}

local UP = Vector3.yAxis
local LIP_DIR = Vector3.new(0.93, 0, -0.36).Unit
local AXIS = LIP_DIR:Cross(UP)
local TILT = math.rad(34)
local R_TOP, R_BOT, HEIGHT = 38, 29, 66
local STAVES = 20
local THROW = 14
local SEGMENTS = 14

local IRON = Color3.fromRGB(62, 58, 60)
local IRON_DARK = Color3.fromRGB(46, 42, 44)
local IRON_BAND = Color3.fromRGB(84, 78, 76)
local RIVET = Color3.fromRGB(116, 108, 104)
local SCORCH = Color3.fromRGB(64, 44, 40)
local TRIM = Color3.fromRGB(232, 182, 84)
local BASALT = Color3.fromRGB(72, 66, 72)
local MOLTEN = Color3.fromRGB(236, 100, 30)
local MOLTEN_DEEP = Color3.fromRGB(206, 84, 34)
local HEAT = Color3.fromRGB(196, 66, 28)
local RUNE = Color3.fromRGB(168, 104, 255)
local CRUST = Color3.fromRGB(40, 32, 32)
local POUR_CORE = Color3.fromRGB(230, 92, 26)
local POUR_HALO = Color3.fromRGB(150, 50, 22)
local POUR_CRUST = "rbxassetid://114176511883445"

ForgeCrucible.LIP_DIR, ForgeCrucible.AXIS, ForgeCrucible.THROW, ForgeCrucible.SEGMENTS = LIP_DIR, AXIS, THROW, SEGMENTS

local count = 0

local function part(parent: Instance, name: string, size: Vector3, cf: CFrame, colour: Color3, material: Enum.Material, solid: boolean?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = solid == true
	p.CanQuery = solid == true
	p.CanTouch = false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = size
	p.CFrame = cf
	p.Color = colour
	p.Material = material
	if material == Enum.Material.Neon then
		p.CastShadow = false
	end
	p.Parent = parent
	count += 1
	return p
end

local function cylinder(parent: Instance, name: string, from: Vector3, to: Vector3, d: number, colour: Color3, material: Enum.Material, solid: boolean?): Part
	local len = (to - from).Magnitude
	local p = part(parent, name, Vector3.new(len, d, d), CFrame.lookAt((from + to) / 2, to) * CFrame.Angles(0, math.pi / 2, 0), colour, material, solid)
	p.Shape = Enum.PartType.Cylinder
	return p
end

-- a square bar from one point to another, its width side kept level where it can be
local function bar(parent: Instance, name: string, from: Vector3, to: Vector3, w: number, h: number, colour: Color3, solid: boolean?): Part
	local dir = to - from
	local len = dir.Magnitude
	local up = if math.abs(dir.Unit:Dot(UP)) > 0.95 then LIP_DIR else UP
	return part(parent, name, Vector3.new(w, h, len), CFrame.lookAt((from + to) / 2, to, up), colour, Enum.Material.Metal, solid)
end

local function model(name: string, parent: Instance): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

local function emitter(at: Part, name: string, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = name
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = at
	return e
end

local function holder(parent: Instance, name: string, at: Vector3): Part
	local h = part(parent, name, Vector3.one, CFrame.new(at), IRON, Enum.Material.SmoothPlastic)
	h.Transparency = 1
	return h
end

local function glowLight(parent: Instance, at: Vector3, range: number, bright: number)
	local h = holder(parent, "CrucibleLight", at)
	local l = Instance.new("PointLight")
	l.Color = Color3.fromRGB(255, 112, 40)
	l.Range = range
	l.Brightness = bright
	l.Shadows = false
	l.Parent = h
end

-- radius of the crucible wall at local height y (body centre at 0)
local function radius(y: number): number
	return R_BOT + (R_TOP - R_BOT) * (y + HEIGHT / 2) / HEIGHT
end

-- point on the pour at s in [0, 1]: thrown THROW studs along the lip direction while it falls to the lake
function ForgeCrucible.curve(lip: Vector3, impact: Vector3, s: number): Vector3
	local flat = impact - lip
	return Vector3.new(lip.X + flat.X * s, lip.Y + (impact.Y - lip.Y) * s * s, lip.Z + flat.Z * s)
end

local function buildBody(parent: Model, body: CFrame): (Part, Vector3)
	local slant = math.atan2(R_TOP - R_BOT, HEIGHT)
	local seamLip = math.pi / STAVES
	for i = 0, STAVES - 1 do
		local phi = (i + 0.5) / STAVES * math.pi * 2
		local radial = Vector3.new(math.cos(phi), 0, math.sin(phi))
		local tangent = Vector3.new(-math.sin(phi), 0, math.cos(phi))
		local lean = (UP * math.cos(slant) + radial * math.sin(slant)).Unit
		for half = 0, 1 do
			local y0, y1 = -HEIGHT / 2 + half * HEIGHT * 0.42, if half == 0 then -HEIGHT / 2 + HEIGHT * 0.42 else HEIGHT / 2
			local ym = (y0 + y1) / 2
			local rm = radius(ym)
			local mid = radial * (rm + 1.2) + UP * ym
			local w = 2 * rm * math.sin(seamLip) * 1.1
			local len = (y1 - y0) / math.cos(slant) + 0.4
			local cf = body * CFrame.fromMatrix(mid, tangent, lean)
			part(parent, if half == 0 then "Scorch" else "Stave", Vector3.new(w, len, 3), cf, if half == 0 then SCORCH else (if i % 2 == 0 then IRON else IRON_DARK), Enum.Material.Metal)
		end
	end
	-- bands, each with a rivet on every seam
	for _, y in { -HEIGHT / 2 + 5, 2, HEIGHT / 2 - 7 } do
		local r = radius(y)
		for i = 0, STAVES - 1 do
			local phi = (i + 0.5) / STAVES * math.pi * 2
			local radial = Vector3.new(math.cos(phi), 0, math.sin(phi))
			local tangent = Vector3.new(-math.sin(phi), 0, math.cos(phi))
			local lean = (UP * math.cos(slant) + radial * math.sin(slant)).Unit
			part(parent, "Band", Vector3.new(2 * r * math.sin(seamLip) * 1.14, 4.2, 1.4), body * CFrame.fromMatrix(radial * (r + 3.2) + UP * y, tangent, lean), IRON_BAND, Enum.Material.Metal)
			local seam = i / STAVES * math.pi * 2
			local rv = part(parent, "Rivet", Vector3.one * 1.7, body * CFrame.new(Vector3.new(math.cos(seam), 0, math.sin(seam)) * (r + 4) + UP * y), RIVET, Enum.Material.Metal)
			rv.Shape = Enum.PartType.Ball
		end
	end
	-- rolled rim, broken at the spout
	for i = 0, STAVES - 1 do
		local phi = (i + 0.5) / STAVES * math.pi * 2
		if math.abs(math.atan2(math.sin(phi), math.cos(phi))) > 0.3 then
			local radial = Vector3.new(math.cos(phi), 0, math.sin(phi))
			local tangent = Vector3.new(-math.sin(phi), 0, math.cos(phi))
			part(parent, "Rim", Vector3.new(2 * R_TOP * math.sin(seamLip) * 1.18, 3.6, 5), body * CFrame.fromMatrix(radial * (R_TOP + 1.4) + UP * (HEIGHT / 2 + 1.4), tangent, UP), IRON_BAND, Enum.Material.Metal)
		end
	end
	-- floor plate, its hot seam and a boss underneath
	local floor = part(parent, "Floor", Vector3.new(4, R_BOT * 2 + 4, R_BOT * 2 + 4), body * CFrame.new(0, -HEIGHT / 2 - 1, 0) * CFrame.Angles(0, 0, math.pi / 2), IRON_DARK, Enum.Material.Metal)
	floor.Shape = Enum.PartType.Cylinder
	local seam = part(parent, "HeatSeam", Vector3.new(1.2, R_BOT * 2 + 5, R_BOT * 2 + 5), body * CFrame.new(0, -HEIGHT / 2 + 1.4, 0) * CFrame.Angles(0, 0, math.pi / 2), HEAT, Enum.Material.Neon)
	seam.Shape = Enum.PartType.Cylinder
	seam.Transparency = 0
	local boss = part(parent, "Boss", Vector3.new(5, 22, 22), body * CFrame.new(0, -HEIGHT / 2 - 4, 0) * CFrame.Angles(0, 0, math.pi / 2), IRON, Enum.Material.Metal)
	boss.Shape = Enum.PartType.Cylinder
	-- spout trough on +X, slightly upturned, with a heavy rolled lip
	local spoutBase = body * CFrame.new(R_TOP + 3, HEIGHT / 2 - 1.5, 0) * CFrame.Angles(0, 0, math.rad(8))
	part(parent, "Spout", Vector3.new(16, 2, 13), spoutBase, IRON_BAND, Enum.Material.Metal)
	for _, side in { -1, 1 } do
		part(parent, "SpoutCheek", Vector3.new(16, 7, 2), spoutBase * CFrame.new(0, 3, side * 6.5), IRON, Enum.Material.Metal)
	end
	part(parent, "SpoutMolten", Vector3.new(15, 1, 10.5), spoutBase * CFrame.new(-0.5, 1.3, 0), MOLTEN, Enum.Material.Neon)
	local roll = part(parent, "SpoutRoll", Vector3.new(14, 3.2, 3.2), spoutBase * CFrame.new(8, 0.6, 0) * CFrame.Angles(0, math.pi / 2, 0), IRON_BAND, Enum.Material.Metal)
	roll.Shape = Enum.PartType.Cylinder
	local lipAt = (spoutBase * CFrame.new(9.5, 1.2, 0)).Position
	local lip = Instance.new("Attachment")
	lip.Name = "Lip"
	lip.Parent = roll
	lip.WorldPosition = lipAt
	-- molten drips hanging off the lip
	for k, z in { -3.5, 0.5, 4 } do
		local drop = part(parent, "Drip", Vector3.new(1.4, 2.6 + k * 0.6, 1.4), CFrame.new(lipAt + body.ZVector * z - UP * (1.6 + k * 0.3)), MOLTEN, Enum.Material.Neon)
		drop.Shape = Enum.PartType.Cylinder
		drop.CFrame = drop.CFrame * CFrame.Angles(0, 0, math.pi / 2)
	end
	-- trunnions with a tilting gear on the near side, and dwarven runes round the belly
	local ty = 8
	for _, side in { -1, 1 } do
		local r = radius(ty)
		local from = body * Vector3.new(0, ty, side * (r + 1))
		local to = body * Vector3.new(0, ty, side * (r + 10))
		cylinder(parent, "Trunnion", from, to, 9, IRON_BAND, Enum.Material.Metal)
		cylinder(parent, "TrunnionCap", to, body * Vector3.new(0, ty, side * (r + 11.5)), 6, TRIM, Enum.Material.Metal)
		cylinder(parent, "TrunnionCollar", body * Vector3.new(0, ty, side * (r + 1.5)), body * Vector3.new(0, ty, side * (r + 4)), 14, IRON_DARK, Enum.Material.Metal)
		if side == 1 then
			local gearAt = body * Vector3.new(0, ty, r + 6)
			cylinder(parent, "Gear", gearAt - body.ZVector * 1.6, gearAt + body.ZVector * 1.6, 24, IRON, Enum.Material.Metal)
			for t = 0, 15 do
				local a = t / 16 * math.pi * 2
				local off = Vector3.new(math.cos(a), math.sin(a), 0) * 12.6
				part(parent, "Tooth", Vector3.new(2.4, 2.6, 3), body * CFrame.new(Vector3.new(0, ty, r + 6) + off) * CFrame.Angles(0, 0, a), IRON_BAND, Enum.Material.Metal)
			end
		end
	end
	for _, phi in { math.rad(45), math.rad(135), math.rad(225), math.rad(315) } do
		local r = radius(-12) + 2.9
		local radial = Vector3.new(math.cos(phi), 0, math.sin(phi))
		local tangent = Vector3.new(-math.sin(phi), 0, math.cos(phi))
		local face = body * CFrame.fromMatrix(radial * r + UP * -12, tangent, UP)
		part(parent, "RunePlate", Vector3.new(8, 10, 0.6), face, IRON_DARK, Enum.Material.Metal)
		part(parent, "RuneFrame", Vector3.new(8.8, 0.8, 0.7), face * CFrame.new(0, 5, 0), TRIM, Enum.Material.Metal)
		part(parent, "RuneFrame", Vector3.new(8.8, 0.8, 0.7), face * CFrame.new(0, -5, 0), TRIM, Enum.Material.Metal)
		part(parent, "Rune", Vector3.new(0.8, 6.4, 0.5), face * CFrame.new(0, 0, -0.45), RUNE, Enum.Material.Neon)
		part(parent, "Rune", Vector3.new(0.7, 3.4, 0.5), face * CFrame.new(1.25, 1.9, -0.45) * CFrame.Angles(0, 0, math.rad(-38)), RUNE, Enum.Material.Neon)
		part(parent, "Rune", Vector3.new(0.7, 3.4, 0.5), face * CFrame.new(-1.25, 1.9, -0.45) * CFrame.Angles(0, 0, math.rad(38)), RUNE, Enum.Material.Neon)
	end
	return roll, lipAt
end

function ForgeCrucible.build(root: Instance, lake: Vector3, level: number?): { [string]: any }
	count = 0
	-- the crucible is regenerated whole; nothing of the older caldera centre is replaced by it
	local old = root:FindFirstChild("Crucible")
	if old then
		old:Destroy()
	end
	local surfaceY = (level or 249) + 0.3
	local rig = model("Crucible", root)
	rig.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local crane = model("Crane", rig)
	local hang = model("Hang", rig)
	local body = model("Body", hang)
	local stream = model("Stream", rig)
	local splash = model("Splash", rig)

	-- the hanging ladle: trunnion pivot, its tilted body, bail and hook
	local impact = Vector3.new(lake.X, surfaceY, lake.Z) + Vector3.new(0, 0, 10)
	local pivotY = 425
	local guess = impact - LIP_DIR * (R_TOP * math.cos(TILT) + HEIGHT / 2 * math.sin(TILT) + 12 + THROW)
	local pivot = Vector3.new(guess.X, pivotY, guess.Z)
	local frame = CFrame.fromMatrix(pivot, LIP_DIR, UP)
	local bodyCf = frame * CFrame.Angles(0, 0, -TILT) * CFrame.new(0, -8, 0)
	local _, lipAt = buildBody(body, bodyCf)
	-- shift the whole ladle so the pour lands on the impact point
	local miss = Vector3.new(impact.X - lipAt.X, 0, impact.Z - lipAt.Z) - LIP_DIR * THROW
	for _, d in body:GetDescendants() do
		if d:IsA("BasePart") then
			d.CFrame += miss
		end
	end
	pivot += miss
	frame += miss
	bodyCf += miss
	lipAt += miss

	-- molten surface stays level inside the tipped body
	local axisDir = bodyCf.UpVector
	local levelY = lipAt.Y - 1.6
	local onAxis = bodyCf.Position + axisDir * ((levelY - bodyCf.Position.Y) / axisDir.Y)
	local localY = (onAxis - bodyCf.Position):Dot(axisDir)
	local rLevel = radius(localY) - 1.2
	local pool = part(hang, "MoltenPool", Vector3.new(1, rLevel * 2, rLevel * 2), CFrame.new(onAxis) * CFrame.Angles(0, 0, math.pi / 2), MOLTEN_DEEP, Enum.Material.Neon)
	pool.Shape = Enum.PartType.Cylinder
	local tongueFrom = onAxis + LIP_DIR * rLevel * 0.6
	local tongueTo = Vector3.new(lipAt.X, levelY, lipAt.Z) - LIP_DIR * 2
	part(hang, "MoltenTongue", Vector3.new(9, 1, (tongueTo - tongueFrom).Magnitude), CFrame.lookAt((tongueFrom + tongueTo) / 2, tongueTo), MOLTEN, Enum.Material.Neon)
	local rng = Random.new(77)
	for _ = 1, 11 do
		local a = rng:NextNumber(0, math.pi * 2)
		local d = rng:NextNumber(0.2, 0.8) * rLevel
		local s = rng:NextNumber(3, 8)
		part(hang, "MoltenSlag", Vector3.new(s, 0.9, s * rng:NextNumber(0.5, 0.9)), CFrame.new(onAxis + Vector3.new(math.cos(a) * d, 0.35, math.sin(a) * d)) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), CRUST, Enum.Material.Basalt)
	end

	-- bail: two straps from the trunnions up to a crossbar clear of the tipped rim
	local span = radius(8) + 14
	local barY = pivot.Y + 62
	for _, side in { -1, 1 } do
		local foot = pivot + AXIS * side * span
		local top = Vector3.new(foot.X, barY, foot.Z)
		bar(hang, "BailArm", foot - UP * 4, top, 6, 4, IRON)
		cylinder(hang, "BailEye", foot - AXIS * side * 1.5, foot + AXIS * side * 2.5, 12, IRON_BAND, Enum.Material.Metal)
		cylinder(hang, "BailPin", foot + AXIS * side * 2.5, foot + AXIS * side * 4, 7, TRIM, Enum.Material.Metal)
		bar(hang, "BailStrap", foot + UP * 14, foot + UP * 18, 6.6, 4.6, IRON_BAND)
		bar(hang, "BailStrap", top - UP * 8, top - UP * 4, 6.6, 4.6, IRON_BAND)
	end
	local barMid = Vector3.new(pivot.X, barY, pivot.Z)
	bar(hang, "BailBar", barMid - AXIS * (span + 3), barMid + AXIS * (span + 3), 6, 7, IRON)
	cylinder(hang, "BailBoss", barMid - AXIS * 5, barMid + AXIS * 5, 10, TRIM, Enum.Material.Metal)
	-- hook round the crossbar and a sheave block above it
	local hookR = 7
	for k = 0, 5 do
		local a0, a1 = math.pi * (k / 6), math.pi * ((k + 1) / 6)
		local p0 = barMid + LIP_DIR * math.cos(a0) * hookR - UP * math.sin(a0) * hookR
		local p1 = barMid + LIP_DIR * math.cos(a1) * hookR - UP * math.sin(a1) * hookR
		bar(hang, "Hook", p0, p1, 4, 3.6, IRON_DARK)
	end
	bar(hang, "HookShank", barMid + LIP_DIR * hookR, barMid + LIP_DIR * hookR + UP * 6, 4, 3.6, IRON_DARK)
	bar(hang, "HookShank", barMid - LIP_DIR * hookR, barMid + UP * 16, 4.4, 4, IRON_DARK)
	local blockAt = barMid + UP * 24
	part(hang, "HookBlock", Vector3.new(16, 16, 9), CFrame.fromMatrix(blockAt, LIP_DIR, UP), IRON, Enum.Material.Metal)
	part(hang, "HookBand", Vector3.new(16.6, 2, 9.6), CFrame.fromMatrix(blockAt + UP * 5, LIP_DIR, UP), TRIM, Enum.Material.Metal)
	for _, side in { -1, 1 } do
		cylinder(hang, "HookSheave", blockAt + AXIS * side * 4.5, blockAt + AXIS * side * 6.5, 13, IRON_BAND, Enum.Material.Metal)
	end

	-- crane on the rim shelf: tower, slewing deck, boom out over the lake, counter-jib with an anvil weight
	local headAt = Vector3.new(pivot.X, 0, pivot.Z)
	local ground = RaycastParams.new()
	ground.FilterType = Enum.RaycastFilterType.Include
	ground.FilterDescendantsInstances = { workspace.Terrain }
	local footXZ = Vector3.new(lake.X - 50, 0, lake.Z - 100)
	local hit = workspace:Raycast(footXZ + UP * 700, -UP * 300, ground)
	local footY = if hit then hit.Position.Y else 520
	local boomY = pivotY + 160
	local foot = Vector3.new(footXZ.X, footY, footXZ.Z)
	local out = Vector3.new(headAt.X - foot.X, 0, headAt.Z - foot.Z).Unit
	local side = out:Cross(UP)
	part(crane, "Plinth", Vector3.new(34, 12, 34), CFrame.fromMatrix(foot + UP * 2, out, UP), BASALT, Enum.Material.Basalt, true)
	part(crane, "Plinth", Vector3.new(26, 4, 26), CFrame.fromMatrix(foot + UP * 9.5, out, UP), IRON_DARK, Enum.Material.Metal, true)
	for k = 0, 7 do
		local a = k / 8 * math.pi * 2
		local b = foot + UP * 11.8 + (out * math.cos(a) + side * math.sin(a)) * 11
		cylinder(crane, "Bolt", b - UP * 0.6, b + UP * 1.4, 2.2, TRIM, Enum.Material.Metal)
	end
	-- a tapered square lattice between two heights on the tower axis
	local function lattice(name: string, y0: number, y1: number, h0: number, h1: number, leg: number, brace: number, solid: boolean)
		local function corner(k: number, y: number): Vector3
			local h = h0 + (h1 - h0) * (y - y0) / (y1 - y0)
			local c = ({ { 1, 1 }, { 1, -1 }, { -1, -1 }, { -1, 1 } })[k]
			return Vector3.new(foot.X, y, foot.Z) + out * c[1] * h + side * c[2] * h
		end
		for k = 1, 4 do
			bar(crane, name .. "Leg", corner(k, y0), corner(k, y1), leg, leg, IRON_DARK, solid)
		end
		local bays = math.max(2, math.floor((y1 - y0) / 18))
		for b = 0, bays - 1 do
			local ya = y0 + (y1 - y0) * b / bays
			local yb = y0 + (y1 - y0) * (b + 1) / bays
			for k = 1, 4 do
				local k2 = k % 4 + 1
				if (b + k) % 2 == 0 then
					bar(crane, name .. "Brace", corner(k, ya), corner(k2, yb), brace, brace, IRON)
				else
					bar(crane, name .. "Brace", corner(k2, ya), corner(k, yb), brace, brace, IRON)
				end
				bar(crane, name .. "Ring", corner(k, yb), corner(k2, yb), brace * 1.3, brace * 1.3, IRON_BAND)
			end
		end
	end
	lattice("Tower", foot.Y + 11.5, boomY - 8, 12, 10, 4.6, 2.4, true)
	-- the mast rises far above the rim so its crown and beacon read from the harbour
	local mastTop = boomY + 120
	lattice("Mast", boomY + 12, mastTop, 9, 3.5, 3.4, 1.8, false)
	-- slewing ring and cab deck
	local deckAt = Vector3.new(foot.X, boomY - 6, foot.Z)
	local ring = part(crane, "Slew", Vector3.new(3, 22, 22), CFrame.new(deckAt) * CFrame.Angles(0, 0, math.pi / 2), IRON_BAND, Enum.Material.Metal)
	ring.Shape = Enum.PartType.Cylinder
	part(crane, "SlewTrim", Vector3.new(0.8, 23, 23), CFrame.new(deckAt + UP * 1.4) * CFrame.Angles(0, 0, math.pi / 2), TRIM, Enum.Material.Metal).Shape = Enum.PartType.Cylinder
	part(crane, "Cab", Vector3.new(14, 12, 12), CFrame.fromMatrix(deckAt + UP * 7 - side * 11, out, UP), IRON, Enum.Material.Metal)
	part(crane, "CabRoof", Vector3.new(16, 1.6, 14), CFrame.fromMatrix(deckAt + UP * 13.6 - side * 11, out, UP), IRON_DARK, Enum.Material.Metal)
	part(crane, "CabWindow", Vector3.new(10, 4, 0.4), CFrame.fromMatrix(deckAt + UP * 8 - side * 11 - side * 6.1, out, UP), Color3.fromRGB(255, 142, 52), Enum.Material.Neon)

	-- boom: a lattice girder from the deck out to the head over the ladle
	local boomFrom = Vector3.new(foot.X, boomY, foot.Z) - out * 4
	local boomTo = Vector3.new(headAt.X, boomY, headAt.Z) + out * 6
	local length = (boomTo - boomFrom).Magnitude
	local bw, bh = 10, 12
	local chords = { side * bw + UP * bh, -side * bw + UP * bh, side * bw - UP * bh, -side * bw - UP * bh }
	for k, c in chords do
		bar(crane, if k <= 2 then "BoomTop" else "BoomChord", boomFrom + c, boomTo + c * 0.6, 4.4, 4.4, IRON_DARK)
	end
	local cells = math.floor(length / 14)
	for b = 0, cells do
		local t = b / cells
		local p = boomFrom:Lerp(boomTo, t)
		local k = 1 - 0.4 * t
		local c = {}
		for i, ch in chords do
			c[i] = p + ch * k
		end
		bar(crane, "BoomFrame", c[1], c[3], 2.2, 2.2, IRON)
		bar(crane, "BoomFrame", c[2], c[4], 2.2, 2.2, IRON)
		bar(crane, "BoomFrame", c[1], c[2], 2.2, 2.2, IRON)
		bar(crane, "BoomFrame", c[3], c[4], 2.2, 2.2, IRON)
		if b < cells then
			local q = boomFrom:Lerp(boomTo, (b + 1) / cells)
			local k2 = 1 - 0.4 * (b + 1) / cells
			if b % 2 == 0 then
				bar(crane, "BoomBrace", c[1], q + chords[3] * k2, 1.9, 1.9, IRON)
				bar(crane, "BoomBrace", c[2], q + chords[4] * k2, 1.9, 1.9, IRON)
			else
				bar(crane, "BoomBrace", c[3], q + chords[1] * k2, 1.9, 1.9, IRON)
				bar(crane, "BoomBrace", c[4], q + chords[2] * k2, 1.9, 1.9, IRON)
			end
		end
	end
	-- head: side plates and twin sheaves over the ladle
	local head = Vector3.new(headAt.X, boomY - 2, headAt.Z)
	for _, s in { -1, 1 } do
		part(crane, "HeadPlate", Vector3.new(18, 20, 2), CFrame.fromMatrix(head + side * s * 7, out, UP), IRON_BAND, Enum.Material.Metal)
	end
	cylinder(crane, "HeadSheave", head - side * 5, head + side * 5, 12, IRON, Enum.Material.Metal)
	cylinder(crane, "HeadAxle", head - side * 7.5, head + side * 7.5, 3.4, TRIM, Enum.Material.Metal)
	-- counter-jib with the anvil weight, and pendant ties from an A-frame apex
	local tail = Vector3.new(foot.X, boomY, foot.Z) - out * 46
	bar(crane, "Jib", boomFrom + side * 7, tail + side * 7, 4, 7, IRON_DARK)
	bar(crane, "Jib", boomFrom - side * 7, tail - side * 7, 4, 7, IRON_DARK)
	for t = 1, 3 do
		local p = boomFrom:Lerp(tail, t / 3.2)
		bar(crane, "JibFrame", p - side * 5, p + side * 5, 2, 2, IRON)
	end
	local apex = Vector3.new(foot.X, mastTop - 14, foot.Z)
	for _, s in { -1, 1 } do
		bar(crane, "Pendant", apex + side * s * 3, boomTo + UP * bh * 0.6 + side * s * bw * 0.6, 1.4, 1.4, IRON_BAND)
		bar(crane, "Pendant", apex + side * s * 3, tail + UP * 3 + side * s * 7, 1.4, 1.4, IRON_BAND)
	end
	-- crown: a gold collar, an iron brazier and a beacon fire on top of the mast
	local crownAt = Vector3.new(foot.X, mastTop, foot.Z)
	part(crane, "MastCap", Vector3.new(12, 3, 12), CFrame.fromMatrix(crownAt + UP * 1.5, out, UP), IRON_BAND, Enum.Material.Metal)
	part(crane, "MastCollar", Vector3.new(13, 1.2, 13), CFrame.fromMatrix(crownAt + UP * 3.4, out, UP), TRIM, Enum.Material.Metal)
	for k = 0, 7 do
		local a = k / 8 * math.pi * 2
		local r = out * math.cos(a) + side * math.sin(a)
		bar(crane, "BrazierRib", crownAt + UP * 4 + r * 4, crownAt + UP * 14 + r * 9, 1.6, 1.6, IRON_DARK)
	end
	local coals = part(crane, "BeaconCoals", Vector3.new(3, 14, 14), CFrame.new(crownAt + UP * 10) * CFrame.Angles(0, 0, math.pi / 2), MOLTEN_DEEP, Enum.Material.Neon)
	coals.Shape = Enum.PartType.Cylinder
	local beacon = holder(crane, "BeaconFx", crownAt + UP * 12)
	local flame = emitter(beacon, "BeaconFire", {
		Texture = "rbxasset://textures/particles/fire_main.dds", LightEmission = 1, Rate = 22, Lifetime = NumberRange.new(0.9, 1.5), Speed = NumberRange.new(8, 14),
		SpreadAngle = Vector2.new(12, 12), Acceleration = Vector3.new(0, 6, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 16), NumberSequenceKeypoint.new(1, 3) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) }),
		Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 150, 70)), ColorSequenceKeypoint.new(0.5, Color3.fromRGB(240, 96, 30)), ColorSequenceKeypoint.new(1, Color3.fromRGB(140, 40, 20)) }),
	})
	flame:SetAttribute("CullReach", 4000)
	local beaconSmoke = emitter(beacon, "BeaconSmoke", {
		Texture = "rbxasset://textures/particles/smoke_main.dds", LightEmission = 0.2, Rate = 2, Lifetime = NumberRange.new(8, 12), Speed = NumberRange.new(8, 12),
		Acceleration = Vector3.new(1.5, 1, -0.8), Size = NumberSequence.new(8, 40), RotSpeed = NumberRange.new(-15, 15),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1) }),
		Color = ColorSequence.new(Color3.fromRGB(190, 110, 76), Color3.fromRGB(100, 92, 92)),
	})
	beaconSmoke:SetAttribute("CullReach", 4000)
	local anvil: Instance? = root:FindFirstChild("FAnvil", true)
	if anvil and anvil:IsA("Model") then
		local w = anvil:Clone()
		w.Name = "CounterAnvil"
		for _, d in w:GetDescendants() do
			if d:IsA("BasePart") then
				d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
				count += 1
			elseif d:IsA("ParticleEmitter") or d:IsA("Light") then
				d:Destroy()
			end
		end
		w:ScaleTo(w:GetScale() * 9)
		local _, sz = w:GetBoundingBox()
		w:PivotTo(CFrame.fromMatrix(tail + out * 10 - UP * (sz.Y / 2 + 6), side, UP))
		local cf2, sz2 = w:GetBoundingBox()
		w:PivotTo(w:GetPivot() + Vector3.new(0, (tail.Y - 10) - (cf2.Position.Y + sz2.Y / 2), 0))
		w.Parent = crane
	end
	for _, s in { -1, 1 } do
		bar(crane, "AnvilHanger", tail + out * 10 + side * s * 8, tail + out * 10 + side * s * 8 - UP * 8, 2, 2, IRON_BAND)
	end

	-- chains from the head sheave down to the hook block: links alternate their plane
	local chainTop = head - UP * 6
	local chainBottom = blockAt + UP * 8
	local linkLen = 5.2
	for _, s in { -1, 1 } do
		local from = chainTop + AXIS * s * 3
		local to = chainBottom + AXIS * s * 3
		local n = math.floor((from - to).Magnitude / (linkLen * 0.78))
		for i = 0, n - 1 do
			local c = from:Lerp(to, (i + 0.5) / n)
			local cf = CFrame.lookAt(c, c - UP, LIP_DIR) * CFrame.Angles(0, 0, if i % 2 == 0 then 0 else math.pi / 2)
			local link = part(hang, "Chain", Vector3.new(2.6, 1, linkLen), cf, IRON_BAND, Enum.Material.Metal)
			link.Name = "Chain"
		end
	end

	-- the pour: a core and a softer glow sheath, laid along the throw curve
	local lip = Vector3.new(lipAt.X, lipAt.Y, lipAt.Z)
	for k = 1, SEGMENTS do
		local s0 = ((k - 1) / SEGMENTS) ^ 1.5
		local s1 = (k / SEGMENTS) ^ 1.5
		local a = ForgeCrucible.curve(lip, impact, s0)
		local b = ForgeCrucible.curve(lip, impact, s1)
		local w = 11 - 3.4 * math.min(1, s1 * 2.2) + (if k == SEGMENTS then 2 else 0)
		local core = cylinder(stream, "Pour", a, b + (b - a).Unit * 1.2, w, POUR_CORE, Enum.Material.Neon)
		core:SetAttribute("Seg", k)
		-- a cooling crust floats on the stream (art/forge_pour_tex.py): the glow only shows between the floes, and
		-- CrucibleSway slides it down the pour
		for _, face in Enum.NormalId:GetEnumItems() do
			local t = Instance.new("Texture")
			t.Name = "PourCrust"
			t.Face = face
			t.Texture = POUR_CRUST
			t.StudsPerTileU = 26
			t.StudsPerTileV = 9
			t.OffsetStudsV = k * 2.3
			t.Parent = core
		end
		-- only a faint heat halo round it, so the stream keeps its shape at night
		local sheath = cylinder(stream, "PourSheath", a, b, w + 4.5, POUR_HALO, Enum.Material.Neon)
		sheath.Transparency = 0.84
		sheath:SetAttribute("Seg", k)
	end
	for i = 1, 4 do
		local blob = part(stream, "PourPulse", Vector3.new(7, 7, 7), CFrame.new(ForgeCrucible.curve(lip, impact, i / 5)), Color3.fromRGB(248, 116, 42), Enum.Material.Neon)
		blob.Shape = Enum.PartType.Ball
		blob.Transparency = 0.5
	end
	for i = 1, 3 do
		local drop = part(stream, "PourDrop", Vector3.new(1.8, 1.8, 1.8), CFrame.new(lip - UP * (i * 9)), MOLTEN, Enum.Material.Neon)
		drop.Shape = Enum.PartType.Ball
	end

	-- splash crown, rings, sparks and the steam that rises out of the caldera
	for k = 0, 9 do
		local a = k / 10 * math.pi * 2
		local r = Vector3.new(math.cos(a), 0, math.sin(a))
		part(splash, "Crown", Vector3.new(1.6, 6 + (k % 3) * 2, 2.6), CFrame.lookAt(impact + r * 6 + UP * 2, impact + r * 6 + UP * 2 + r) * CFrame.Angles(math.rad(-38), 0, 0), MOLTEN, Enum.Material.Neon)
	end
	local mound = part(splash, "SplashMound", Vector3.new(6, 12, 16), CFrame.new(impact) * CFrame.Angles(0, 0, math.pi / 2), MOLTEN, Enum.Material.Neon)
	mound.Shape = Enum.PartType.Ball
	for i = 1, 2 do
		local ringPart = part(splash, "SplashRing", Vector3.new(0.4, 12, 12), CFrame.new(impact + UP * 0.3) * CFrame.Angles(0, 0, math.pi / 2), MOLTEN, Enum.Material.Neon)
		ringPart.Shape = Enum.PartType.Cylinder
		ringPart.Transparency = 0.4
		ringPart:SetAttribute("Phase", (i - 1) / 2)
	end
	local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
	local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
	local splashAt = holder(splash, "SplashFx", impact + UP * 3)
	local sparks = emitter(splashAt, "SplashSparks", {
		Texture = SPARK, LightEmission = 1, Rate = 40, Lifetime = NumberRange.new(0.8, 1.6), Speed = NumberRange.new(26, 46),
		SpreadAngle = Vector2.new(55, 55), Acceleration = Vector3.new(0, -70, 0), Size = NumberSequence.new(1.1, 0.2),
		Color = ColorSequence.new(Color3.fromRGB(255, 150, 70), Color3.fromRGB(240, 80, 28)), EmissionDirection = Enum.NormalId.Top,
	})
	sparks:SetAttribute("CullReach", 600)
	local droplets = emitter(splashAt, "SplashDrops", {
		Texture = SPARK, LightEmission = 0.8, Rate = 18, Lifetime = NumberRange.new(0.7, 1.2), Speed = NumberRange.new(14, 24),
		SpreadAngle = Vector2.new(70, 70), Acceleration = Vector3.new(0, -60, 0), Size = NumberSequence.new(2.6, 0.6),
		Color = ColorSequence.new(MOLTEN, MOLTEN_DEEP), EmissionDirection = Enum.NormalId.Top,
	})
	droplets:SetAttribute("CullReach", 600)
	local steam = emitter(splashAt, "SplashSmoke", {
		Texture = SMOKE, LightEmission = 0.25, Rate = 6, Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(10, 16),
		SpreadAngle = Vector2.new(20, 20), Acceleration = Vector3.new(0, 4, 0), RotSpeed = NumberRange.new(-25, 25), Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 8), NumberSequenceKeypoint.new(1, 34) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(0.5, 0.75), NumberSequenceKeypoint.new(1, 1) }),
		Color = ColorSequence.new(Color3.fromRGB(214, 118, 76), Color3.fromRGB(96, 84, 84)), EmissionDirection = Enum.NormalId.Top,
	})
	steam:SetAttribute("CullReach", 900)
	local plumeAt = holder(splash, "PlumeFx", impact + UP * 40)
	local plume = emitter(plumeAt, "PlumeSmoke", {
		Texture = SMOKE, LightEmission = 0.12, Rate = 2, Lifetime = NumberRange.new(22, 28), Speed = NumberRange.new(20, 26),
		SpreadAngle = Vector2.new(12, 12), Acceleration = Vector3.new(1.5, 1.2, -0.8), RotSpeed = NumberRange.new(-10, 10), Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 24), NumberSequenceKeypoint.new(1, 110) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.6, 0.8), NumberSequenceKeypoint.new(1, 1) }),
		Color = ColorSequence.new(Color3.fromRGB(176, 104, 76), Color3.fromRGB(110, 98, 98)), EmissionDirection = Enum.NormalId.Top,
	})
	plume:SetAttribute("CullReach", 4000)
	local glowAt = holder(splash, "RimGlowFx", impact + UP * 330)
	local rimGlow = emitter(glowAt, "RimGlowSmoke", {
		Texture = SMOKE, LightEmission = 0.45, Rate = 1.2, Lifetime = NumberRange.new(16, 22), Speed = NumberRange.new(10, 14),
		SpreadAngle = Vector2.new(18, 18), Acceleration = Vector3.new(1.5, 0.8, -0.8), RotSpeed = NumberRange.new(-8, 8), Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 60), NumberSequenceKeypoint.new(1, 150) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.75), NumberSequenceKeypoint.new(0.5, 0.82), NumberSequenceKeypoint.new(1, 1) }),
		Color = ColorSequence.new(Color3.fromRGB(226, 112, 60), Color3.fromRGB(140, 92, 84)), EmissionDirection = Enum.NormalId.Top,
	})
	rimGlow:SetAttribute("CullReach", 4000)
	local lipFx = holder(stream, "LipFx", lip)
	local embers = emitter(lipFx, "LipSparks", {
		Texture = SPARK, LightEmission = 1, Rate = 10, Lifetime = NumberRange.new(1.5, 3), Speed = NumberRange.new(4, 10),
		SpreadAngle = Vector2.new(40, 40), Acceleration = Vector3.new(0, 6, 0), Size = NumberSequence.new(0.8, 0.1),
		Color = ColorSequence.new(Color3.fromRGB(255, 150, 70), Color3.fromRGB(240, 80, 28)),
	})
	embers:SetAttribute("CullReach", 500)
	local lipHeat = emitter(lipFx, "LipSmoke", {
		Texture = SMOKE, LightEmission = 0.3, Rate = 2, Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(3, 6),
		Acceleration = Vector3.new(0, 3, 0), Size = NumberSequence.new(5, 22), RotSpeed = NumberRange.new(-20, 20),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 1) }),
		Color = ColorSequence.new(Color3.fromRGB(200, 112, 72), Color3.fromRGB(90, 80, 80)),
	})
	lipHeat:SetAttribute("CullReach", 700)
	glowLight(stream, lip + UP * 4 + LIP_DIR * 4, 40, 2.2)
	-- the lake has its own lamps; this one lights the ladle's town-facing flank instead
	glowLight(hang, pivot + AXIS * 58 - UP * 18 + LIP_DIR * 6, 80, 1.6)

	-- heat glow over the crater mouth: soft self-lit cloud the client switches on at night, so the volcano glows
	-- from the harbour. It starts disabled so EmitterCull leaves it to CrucibleSway.
	local haze = model("SkyGlow", rig)
	local hazeBox = holder(haze, "HeatGlow", Vector3.new(lake.X + 20, 780, lake.Z + 70))
	hazeBox.Size = Vector3.new(320, 40, 320)
	local glowCloud = emitter(hazeBox, "HeatGlowSmoke", {
		Texture = SMOKE, LightEmission = 1, LightInfluence = 0, Rate = 1, Lifetime = NumberRange.new(18, 26), Speed = NumberRange.new(1, 3),
		Acceleration = Vector3.new(0.6, 0.3, -0.3), RotSpeed = NumberRange.new(-4, 4), Rotation = NumberRange.new(0, 360), Shape = Enum.ParticleEmitterShape.Box,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 280), NumberSequenceKeypoint.new(1, 480) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.55), NumberSequenceKeypoint.new(0.7, 0.6), NumberSequenceKeypoint.new(1, 1) }),
		Color = ColorSequence.new(Color3.fromRGB(232, 104, 40), Color3.fromRGB(190, 76, 40)),
	})
	glowCloud.Enabled = false

	rig:SetAttribute("Pivot", chainTop)
	rig:SetAttribute("Trunnion", pivot)
	rig:SetAttribute("Axis", AXIS)
	rig:SetAttribute("LipDir", LIP_DIR)
	rig:SetAttribute("Impact", impact)
	return { parts = count, lip = lipAt, impact = impact, pivot = pivot, head = head, foot = foot, boom = length }
end

return ForgeCrucible
