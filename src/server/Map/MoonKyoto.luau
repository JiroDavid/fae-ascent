--!strict
-- Kyoto set pieces for Moonmere built from the moon kits plus plain parts on the moon palette: torii, a five-tier
-- pagoda, the temple court on Lantern Hill, a koi pond, bamboo, the quest board at the landing and the three race
-- training grounds near the arrival (Undra water pavilion, Umbral shadow dojo, Noxling scriptorium yard).
-- Each training ground marks where its trainer stands with a TrainerPost part in MoonVibe.TrainerPosts.
local MoonKyoto = {}

local UP = Vector3.yAxis
local TIMBER = Color3.fromRGB(78, 56, 54)
local TIMBER_LIGHT = Color3.fromRGB(122, 90, 74)
local LACQUER = Color3.fromRGB(104, 52, 88)
local LACQUER_DARK = Color3.fromRGB(46, 40, 58)
local PLASTER = Color3.fromRGB(226, 216, 200)
local STONE = Color3.fromRGB(176, 170, 182)
local STONE_DARK = Color3.fromRGB(126, 122, 138)
local ROOF = Color3.fromRGB(88, 84, 132)
local ROOF_TEAL = Color3.fromRGB(56, 138, 150)
local BRASS = Color3.fromRGB(206, 170, 104)
local PAPER = Color3.fromRGB(236, 182, 122)
local ORB = Color3.fromRGB(176, 140, 255)
local WATER = Color3.fromRGB(58, 92, 132)
local CLOTH = Color3.fromRGB(40, 38, 64)
local PARCHMENT = Color3.fromRGB(214, 200, 170)
local BAMBOO = Color3.fromRGB(92, 128, 96)
local BAMBOO_LEAF = Color3.fromRGB(66, 108, 88)
local KOI = { Color3.fromRGB(232, 226, 220), Color3.fromRGB(226, 160, 92), Color3.fromRGB(200, 204, 222) }

local api: any
local root: Instance
MoonKyoto.posts = {} :: { BasePart }

local function face(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end

local function model(name: string, folder: string, persistent: boolean?): Model
	local m = Instance.new("Model")
	m.Name = name
	if persistent then
		m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	end
	m.Parent = api.group(folder)
	return m
end

local function part(parent: Instance, name: string, cf: CFrame, size: Vector3, colour: Color3, mat: Enum.Material, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.Size = size
	p.CFrame = cf
	p.Color = colour
	p.Material = mat
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then
		p.Shape = shape
	end
	if mat == Enum.Material.Slate then
		p.MaterialVariant = "FA_slate"
	elseif mat == Enum.Material.WoodPlanks then
		p.MaterialVariant = "FA_plank"
	elseif mat == Enum.Material.Brick then
		p.MaterialVariant = "FA_stone"
	end
	p.Parent = parent
	return p
end

local function deco(p: BasePart): BasePart
	p.CanCollide = false
	p.CanQuery = false
	p.CastShadow = false
	return p
end

-- a glowing paper or moon-orb surface; NightGlow lights Neon named Paper from dusk, no PointLight is added
local function glow(parent: Instance, name: string, cf: CFrame, size: Vector3, colour: Color3, shape: Enum.PartType?): BasePart
	local p = part(parent, name, cf, size, colour, Enum.Material.Neon, shape)
	return deco(p)
end

local function cyl(parent: Instance, name: string, a: Vector3, b: Vector3, d: number, colour: Color3, mat: Enum.Material): Part
	local len = (b - a).Magnitude
	return part(parent, name, CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(len, d, d), colour, mat, Enum.PartType.Cylinder)
end

-- a gable roof whose eave line is at cf (centre), width along X, depth along Z
local function gable(parent: Instance, cf: CFrame, w: number, d: number, pitch: number, colour: Color3)
	local half = d / 2
	local slope = half / math.cos(pitch)
	for _, s in { -1, 1 } do
		local c = cf * CFrame.new(0, half * math.tan(pitch) / 2, s * half / 2) * CFrame.Angles(s * pitch, 0, 0)
		deco(part(parent, "Roof", c, Vector3.new(w + 1.6, 0.55, slope + 1.4), colour, Enum.Material.Slate)).CanCollide = true
	end
	deco(part(parent, "Ridge", cf * CFrame.new(0, half * math.tan(pitch) + 0.3, 0), Vector3.new(w + 2, 0.7, 0.9), LACQUER_DARK, Enum.Material.Slate))
end

-- a four-sided eave ring at cf (centre of the top of the wall), core half-size a, overhang o
local function hipEave(parent: Instance, cf: CFrame, a: number, o: number, colour: Color3)
	for i = 0, 3 do
		local turn = cf * CFrame.Angles(0, i * math.pi / 2, 0)
		local c = turn * CFrame.new(0, -o * 0.18, -(a + o / 2)) * CFrame.Angles(math.rad(20), 0, 0)
		deco(part(parent, "Eave", c, Vector3.new(2 * (a + o), 0.5, o + 1.2), colour, Enum.Material.Slate))
	end
	deco(part(parent, "EaveCore", cf * CFrame.new(0, 0.35, 0), Vector3.new(2 * a + 1.2, 0.7, 2 * a + 1.2), colour, Enum.Material.Slate))
end

local function post(skill: string, label: string, at: Vector3, look: Vector3, race: string?)
	local folder = root:FindFirstChild("TrainerPosts") or (function()
		local f = Instance.new("Folder")
		f.Name = "TrainerPosts"
		f.Parent = root
		return f
	end)()
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain, root }
	local hit = workspace:Raycast(at + UP * 6, -UP * 14, params)
	if hit then
		at = hit.Position
	end
	local p = Instance.new("Part")
	p.Name = "TrainerPost_" .. skill
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Transparency = 1
	p.Size = Vector3.new(2, 1, 2)
	p.CFrame = CFrame.lookAt(at + UP * 0.5, at + UP * 0.5 + Vector3.new(look.X, 0, look.Z))
	p:SetAttribute("Skill", skill)
	p:SetAttribute("Homeland", "Moonmere")
	p:SetAttribute("Label", label)
	p:SetAttribute("GroundY", at.Y)
	if race then
		p:SetAttribute("Race", race)
	end
	p.Parent = folder
	table.insert(MoonKyoto.posts, p)
end
MoonKyoto.post = post

-- ---------------------------------------------------------------- pieces

-- a torii: lacquered posts, a black kasagi with upturned ends, the nuki tie and a plaque
function MoonKyoto.torii(cf: CFrame, span: number, height: number, parent: Instance?): Model
	local m = Instance.new("Model")
	m.Name = "Torii"
	-- the Blender gates (MoonToriiKit); the block gate below stays as the fallback if the asset will not load
	local ok, placed = pcall(function()
		return (require(script.Parent.MoonToriiKit) :: any).place(cf, span, height, m)
	end)
	if ok and placed > 0 then
		m.WorldPivot = cf
		m.Parent = parent or api.group("Kyoto")
		return m
	end
	local d = math.clamp(span * 0.075, 0.9, 2.2)
	for _, s in { -1, 1 } do
		cyl(m, "Pillar", (cf * CFrame.new(s * span / 2, -0.6, 0)).Position, (cf * CFrame.new(s * span / 2 * 0.97, height, 0)).Position, d, LACQUER, Enum.Material.SmoothPlastic)
		part(m, "Foot", cf * CFrame.new(s * span / 2, 0.35, 0), Vector3.new(d * 1.5, 0.9, d * 1.5), LACQUER_DARK, Enum.Material.SmoothPlastic)
	end
	local beam = d * 0.85
	deco(part(m, "Nuki", cf * CFrame.new(0, height * 0.78, 0), Vector3.new(span + d * 2.2, beam * 0.8, beam * 0.6), LACQUER, Enum.Material.SmoothPlastic))
	deco(part(m, "Shimaki", cf * CFrame.new(0, height + beam * 0.45, 0), Vector3.new(span + d * 2.6, beam, beam * 1.1), LACQUER, Enum.Material.SmoothPlastic))
	local top = span + d * 3.4
	deco(part(m, "Kasagi", cf * CFrame.new(0, height + beam * 1.35, 0), Vector3.new(top * 0.7, beam * 0.9, beam * 1.4), LACQUER_DARK, Enum.Material.SmoothPlastic))
	for _, s in { -1, 1 } do
		deco(part(m, "KasagiEnd", cf * CFrame.new(s * top * 0.41, height + beam * 1.55, 0) * CFrame.Angles(0, 0, s * math.rad(9)), Vector3.new(top * 0.24, beam * 0.9, beam * 1.4), LACQUER_DARK, Enum.Material.SmoothPlastic))
	end
	deco(part(m, "Gakuzuka", cf * CFrame.new(0, height * 0.89, 0), Vector3.new(beam * 1.4, height * 0.18, beam * 0.5), LACQUER_DARK, Enum.Material.SmoothPlastic))
	m.WorldPivot = cf
	m.Parent = parent or api.group("Kyoto")
	return m
end

-- a five-tier pagoda on a stone plinth, eaves narrowing upward, a brass spire with a moon orb on top
function MoonKyoto.pagoda(cf: CFrame, base: number, tiers: number): Model
	local m = model("Pagoda", "Kyoto", true)
	m:SetAttribute("Ground", cf.Position.Y)
	part(m, "Plinth", cf * CFrame.new(0, 0.6, 0), Vector3.new(base + 7, 1.6, base + 7), STONE_DARK, Enum.Material.Brick)
	part(m, "PlinthTop", cf * CFrame.new(0, 1.6, 0), Vector3.new(base + 5, 0.5, base + 5), STONE, Enum.Material.Brick)
	for _, s in { 0, 1, 2, 3 } do
		local turn = cf * CFrame.Angles(0, s * math.pi / 2, 0)
		for k = 1, 2 do
			part(m, "Step", turn * CFrame.new(0, 0.2 + (k - 1) * 0.6, -(base / 2 + 3.5 + (3 - k) * 1.1)), Vector3.new(6, 0.6, 1.2), STONE, Enum.Material.Brick)
		end
	end
	local y = 1.85
	local th = 7.2
	for i = 0, tiers - 1 do
		local a = base / 2 * (1 - 0.1 * i)
		local h = if i == 0 then th + 1.5 else th * (1 - 0.05 * i)
		local c = cf * CFrame.new(0, y, 0)
		part(m, "Wall", c * CFrame.new(0, h / 2, 0), Vector3.new(2 * a - 0.6, h, 2 * a - 0.6), PLASTER, Enum.Material.Plaster)
		for _, sx in { -1, 1 } do
			for _, sz in { -1, 1 } do
				part(m, "Post", c * CFrame.new(sx * (a - 0.4), h / 2, sz * (a - 0.4)), Vector3.new(0.9, h, 0.9), TIMBER, Enum.Material.WoodPlanks)
			end
		end
		for side = 0, 3 do
			local turn = c * CFrame.Angles(0, side * math.pi / 2, 0)
			deco(part(m, "Lattice", turn * CFrame.new(0, h * 0.45, -(a - 0.25)), Vector3.new(a * 0.9, h * 0.55, 0.2), TIMBER, Enum.Material.WoodPlanks))
			glow(m, "Paper", turn * CFrame.new(0, h * 0.45, -(a - 0.4)), Vector3.new(a * 0.8, h * 0.45, 0.1), PAPER)
			deco(part(m, "Beam", turn * CFrame.new(0, h - 0.3, -(a - 0.3)), Vector3.new(2 * a, 0.7, 0.6), TIMBER, Enum.Material.WoodPlanks))
			if i > 0 then
				deco(part(m, "Rail", turn * CFrame.new(0, 1.4, -(a + 1.0)), Vector3.new(2 * a + 2, 0.25, 0.25), LACQUER, Enum.Material.SmoothPlastic))
				deco(part(m, "Balcony", turn * CFrame.new(0, 0.2, -(a + 0.6)), Vector3.new(2 * a + 2.2, 0.35, 1.4), TIMBER_LIGHT, Enum.Material.WoodPlanks))
			end
		end
		y += h
		hipEave(m, cf * CFrame.new(0, y, 0), a, 4.2 - 0.25 * i, ROOF)
		y += 1.1
	end
	local spire = cf * CFrame.new(0, y, 0)
	part(m, "SpireBase", spire * CFrame.new(0, 0.6, 0), Vector3.new(2.6, 1.2, 2.6), LACQUER_DARK, Enum.Material.SmoothPlastic)
	deco(part(m, "Spire", spire * CFrame.new(0, 6, 0) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(11, 0.7, 0.7), BRASS, Enum.Material.Metal, Enum.PartType.Cylinder))
	for r = 1, 9 do
		deco(part(m, "Ring", spire * CFrame.new(0, 1.4 + r * 0.85, 0) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(0.25, 1.9 - r * 0.07, 1.9 - r * 0.07), BRASS, Enum.Material.Metal, Enum.PartType.Cylinder))
	end
	glow(m, "Crystal", spire * CFrame.new(0, 12.2, 0), Vector3.one * 1.8, ORB, Enum.PartType.Ball)
	-- the Blender pagoda (MoonPagodaKit) over the blocks, which stay as its invisible colliders
	if tiers == 5 then
		pcall(function()
			(require(script.Parent.MoonPagodaKit) :: any).dress(m, cf, base)
		end)
	end
	m.WorldPivot = cf
	return m
end

-- a koi pond: an irregular stone kerb, still dark water, lilies and a few pale koi, stepping stones over one end
function MoonKyoto.koiPond(c: Vector3, rx: number, rz: number, yaw: number): Model
	local m = model("KoiPond", "Kyoto")
	m:SetAttribute("Ground", c.Y)
	local frame = CFrame.new(c) * CFrame.Angles(0, yaw, 0)
	local n = 18
	for i = 0, n - 1 do
		local a = i / n * math.pi * 2
		local wob = 1 + math.noise(i * 0.7, c.X * 0.01) * 0.25
		local q = frame * Vector3.new(math.cos(a) * rx * wob, 0, math.sin(a) * rz * wob)
		local s = 1.6 + (i % 3) * 0.5
		part(m, "Kerb", CFrame.new(q + UP * 0.25) * CFrame.Angles(0, -a + (i % 2) * 0.4, 0), Vector3.new(s + 1, 1.1, s), if i % 4 == 0 then STONE_DARK else STONE, Enum.Material.Rock)
	end
	local water = part(m, "Water", frame * CFrame.new(0, 0.1, 0), Vector3.new(rx * 1.8, 0.3, rz * 1.8), WATER, Enum.Material.Glass)
	water.Transparency = 0.15
	water.Reflectance = 0.25
	water.CanCollide = false
	local floor = part(m, "Bed", frame * CFrame.new(0, -0.6, 0), Vector3.new(rx * 1.8, 0.4, rz * 1.8), Color3.fromRGB(34, 40, 58), Enum.Material.Slate)
	floor.CanCollide = true
	for i = 1, 6 do
		local a = i * 1.7
		local q = frame * Vector3.new(math.cos(a) * rx * 0.5, 0.22, math.sin(a) * rz * 0.45)
		deco(part(m, "Koi", CFrame.new(q) * CFrame.Angles(0, a * 2.1, 0), Vector3.new(0.35, 0.18, 1.3), KOI[i % 3 + 1], Enum.Material.SmoothPlastic))
	end
	for i = 0, 2 do
		local q = frame * Vector3.new(rx * (0.35 - i * 0.35), 0.35, rz * 0.15 * (i - 1))
		part(m, "SteppingStone", CFrame.new(q) * CFrame.Angles(0, i, 0) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(0.5, 2.6, 2.6), STONE, Enum.Material.Rock, Enum.PartType.Cylinder)
	end
	api.put("Kyoto", "Lilies", frame * Vector3.new(-rx * 0.4, 0.15, rz * 0.3), yaw, 0.6)
	m.WorldPivot = frame
	return m
end

-- a clump of bamboo: jointed culms leaning a little apart, leaf sprays near the top
function MoonKyoto.bamboo(c: Vector3, r: number, count: number, seed: number): Model
	local m = model("Bamboo", "Kyoto")
	m:SetAttribute("Ground", c.Y)
	local rng = Random.new(seed)
	for i = 1, count do
		local a = rng:NextNumber(0, 6.28)
		local d = math.sqrt(rng:NextNumber()) * r
		local foot = c + Vector3.new(math.cos(a) * d, -0.4, math.sin(a) * d)
		local h = rng:NextNumber(13, 22)
		local lean = Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(0.6, 2.2)
		local top = foot + UP * h + lean
		local diameter = rng:NextNumber(0.45, 0.7)
		-- the Blender culm (MoonBambooKit) with an invisible collider on every third; block culm as the fallback
		local okKit, placed = pcall(function()
			return (require(script.Parent.MoonBambooKit) :: any).place(m, foot, top, diameter, i)
		end)
		if okKit and placed then
			if i % 3 == 0 then
				local col = cyl(m, "CulmCollider", foot, top, diameter, BAMBOO, Enum.Material.SmoothPlastic)
				col.Transparency = 1
				col.CastShadow = false
			end
			-- draw what the block leaves would have drawn so later culms land where they always did
			for _ = 1, 16 do
				rng:NextNumber()
			end
			continue
		end
		local culm = cyl(m, "Culm", foot, top, diameter, BAMBOO, Enum.Material.SmoothPlastic)
		culm.CanCollide = i % 3 == 0
		for j = 1, math.floor(h / 3) do
			local q = foot:Lerp(top, j * 3 / h)
			deco(part(m, "Node", CFrame.new(q) * CFrame.lookAt(Vector3.zero, top - foot).Rotation * CFrame.Angles(math.pi / 2, 0, 0), Vector3.new(0.75, 0.18, 0.75), BAMBOO_LEAF, Enum.Material.SmoothPlastic, Enum.PartType.Cylinder))
		end
		for j = 1, 4 do
			local q = foot:Lerp(top, rng:NextNumber(0.62, 1))
			local out = Vector3.new(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1))
			deco(part(m, "Leaves", CFrame.lookAt(q + out * 1.2, q + out * 3 + UP * 0.3) * CFrame.Angles(0, 0, rng:NextNumber(-0.5, 0.5)), Vector3.new(1.3, 0.12, 3.6), BAMBOO_LEAF, Enum.Material.Grass))
		end
	end
	m.WorldPivot = CFrame.new(c)
	return m
end

-- an open pavilion: raised plank floor on a stone footing, posts, a gable roof; returns the floor top
local function pavilion(m: Model, cf: CFrame, w: number, d: number, h: number, roofColour: Color3, floorH: number): Vector3
	part(m, "Footing", cf * CFrame.new(0, floorH / 2 - 0.4, 0), Vector3.new(w + 1.2, floorH + 0.8, d + 1.2), STONE_DARK, Enum.Material.Brick)
	part(m, "Floor", cf * CFrame.new(0, floorH + 0.15, 0), Vector3.new(w, 0.3, d), TIMBER_LIGHT, Enum.Material.WoodPlanks)
	for _, sx in { -1, 0, 1 } do
		for _, sz in { -1, 1 } do
			cyl(m, "Post", (cf * CFrame.new(sx * (w / 2 - 0.6), floorH, sz * (d / 2 - 0.6))).Position, (cf * CFrame.new(sx * (w / 2 - 0.6), floorH + h, sz * (d / 2 - 0.6))).Position, 0.9, TIMBER, Enum.Material.WoodPlanks)
		end
	end
	for _, sz in { -1, 1 } do
		deco(part(m, "Beam", cf * CFrame.new(0, floorH + h - 0.4, sz * (d / 2 - 0.6)), Vector3.new(w, 0.8, 0.7), TIMBER, Enum.Material.WoodPlanks))
	end
	gable(m, cf * CFrame.new(0, floorH + h, 0), w, d + 3, math.rad(28), roofColour)
	-- steps up from the yard on the front (-Z) side
	local steps = math.max(1, math.ceil(floorH / 0.7))
	for k = 1, steps do
		local rise = floorH * k / steps
		part(m, "Step", cf * CFrame.new(0, rise / 2, -(d / 2 + 0.6 + (steps - k) * 1.0)), Vector3.new(5, rise, 1.0), STONE, Enum.Material.Brick)
	end
	-- the Blender frame and irimoya roof (MoonPavilionKit) for the dojo and the water pavilion; the bell pavilion is
	-- dressed once its bell hangs
	local kitName = if w == 18 then "PavDojo" elseif w == 13 then "PavWater" else nil
	if kitName then
		pcall(function()
			(require(script.Parent.MoonPavilionKit) :: any).dress(m, cf * CFrame.new(0, floorH + 0.15, 0), kitName)
		end)
	end
	return (cf * CFrame.new(0, floorH + 0.3, 0)).Position
end

local function lantern(parent: Instance, at: CFrame)
	deco(part(parent, "Cord", at * CFrame.new(0, 0.9, 0), Vector3.new(0.1, 1.2, 0.1), CLOTH, Enum.Material.SmoothPlastic))
	glow(parent, "Paper", at * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(1.7, 1.3, 1.3), PAPER, Enum.PartType.Cylinder)
end

-- ---------------------------------------------------------------- the training grounds and the board

-- the quest board at the landing: a roofed timber board with notices
function MoonKyoto.questBoard(at: Vector3, look: Vector3)
	local m = model("QuestBoard", "Training", true)
	m:SetAttribute("Ground", at.Y)
	local cf = CFrame.lookAt(at, at + look)
	local side = cf.RightVector
	-- the Blender board (QuestBoardKit); the block board below stays as the fallback if the asset will not load
	local ok, placed = pcall(function()
		return (require(script.Parent.QuestBoardKit) :: any).place("QBMoon", m, cf)
	end)
	if ok and placed > 0 then
		post("QuestBoard", "Quest board at the landing", at + look * 3.2 + side * 3, look)
		return
	end
	for _, s in { -1, 1 } do
		part(m, "Post", cf * CFrame.new(s * 4.4, 4.6, 0), Vector3.new(0.9, 9.2, 0.9), TIMBER, Enum.Material.WoodPlanks)
	end
	part(m, "Board", cf * CFrame.new(0, 5.2, 0), Vector3.new(8, 4.6, 0.45), TIMBER_LIGHT, Enum.Material.WoodPlanks)
	part(m, "Sill", cf * CFrame.new(0, 2.75, -0.05), Vector3.new(8.6, 0.35, 0.6), TIMBER, Enum.Material.WoodPlanks)
	gable(m, cf * CFrame.new(0, 9.2, 0), 9.6, 2.6, math.rad(26), ROOF)
	local notes = { { -2.6, 6.2, 0.2 }, { -0.6, 6.4, -0.1 }, { 1.6, 6.1, 0.15 }, { 3.0, 4.6, -0.2 }, { -2.2, 4.2, 0.1 }, { 0.6, 4.5, 0.05 } }
	for i, n in notes do
		deco(part(m, "Notice" .. i, cf * CFrame.new(n[1], n[2], -0.26) * CFrame.Angles(0, 0, n[3]), Vector3.new(1.5, 1.9, 0.06), PARCHMENT, Enum.Material.SmoothPlastic))
	end
	lantern(m, cf * CFrame.new(-4.4, 7.4, -0.9))
	post("QuestBoard", "Quest board at the landing", at + look * 3.2 + side * 3, look)
end

-- Undra water pavilion: an open pavilion over a round healing pool at the lake edge, stone lanterns round it
function MoonKyoto.waterPavilion(c: Vector3, r: number, dir: Vector3)
	local m = model("WaterPavilion", "Training", true)
	m:SetAttribute("Ground", c.Y)
	local cf = CFrame.lookAt(c, c - dir)
	local pr = r * 0.42
	local n = 16
	for i = 0, n - 1 do
		local a = i / n * math.pi * 2
		local q = c + Vector3.new(math.cos(a), 0, math.sin(a)) * pr
		part(m, "Kerb", CFrame.lookAt(q + UP * 0.45, c + UP * 0.45), Vector3.new(pr * 2 * math.pi / n + 0.3, 0.9, 1.3), STONE, Enum.Material.Brick)
	end
	local pool = part(m, "Pool", CFrame.new(c + UP * 0.35) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(0.3, pr * 2 - 1, pr * 2 - 1), WATER, Enum.Material.Glass, Enum.PartType.Cylinder)
	pool.Transparency = 0.1
	pool.Reflectance = 0.3
	pool.CanCollide = false
	part(m, "PoolBed", CFrame.new(c - UP * 0.3) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(0.4, pr * 2 - 0.5, pr * 2 - 0.5), Color3.fromRGB(34, 44, 66), Enum.Material.Slate, Enum.PartType.Cylinder)
	api.put("Training", "Lilies", c + UP * 0.45, 0.3, 0.55)
	glow(m, "Crystal", CFrame.new(c + UP * 1.2), Vector3.new(1.1, 1.6, 1.1), Color3.fromRGB(120, 196, 255), Enum.PartType.Ball)
	-- the pavilion stands at the far side of the pool, its floor where the trainer teaches
	local back = cf * CFrame.new(0, 0, pr + 6.2)
	local top = pavilion(m, back * CFrame.Angles(0, math.pi, 0), 13, 9, 9, ROOF_TEAL, 1.2)
	for _, s in { -1, 1 } do
		lantern(m, back * CFrame.new(s * 5.8, 9.2, 4.6))
		api.piece("Training", "MToro", CFrame.new(c + (cf.RightVector * s * (pr + 3)) + cf.LookVector * 2) * CFrame.Angles(0, face(dir), 0), Vector3.one * 1.1, 12)
	end
	for _, s in { -1, 1 } do
		api.put("Trees", "Sakura", c + cf.RightVector * s * (r - 3) - cf.LookVector * 2, s, 0.7)
	end
	post("Water", "Undra water pavilion: tide healing", top + cf.LookVector * -2.5, -cf.LookVector * -1, "Undra")
	m.WorldPivot = cf
end

-- Umbral shadow dojo: a raised dark dojo floor under a deep roof, straw strike posts and a shadow ring of slate
function MoonKyoto.shadowDojo(c: Vector3, r: number, dir: Vector3)
	local m = model("ShadowDojo", "Training", true)
	m:SetAttribute("Ground", c.Y)
	local cf = CFrame.lookAt(c, c - dir)
	local back = cf * CFrame.new(0, 0, r * 0.38)
	local top = pavilion(m, back * CFrame.Angles(0, math.pi, 0), 18, 11, 10, ROOF, 1.4)
	local floorCf = back * CFrame.Angles(0, math.pi, 0)
	for _, s in { -1, 1 } do
		deco(part(m, "Banner", floorCf * CFrame.new(s * 7.6, 6.4, 5.2), Vector3.new(2, 7.5, 0.12), CLOTH, Enum.Material.Fabric))
		glow(m, "Crystal", floorCf * CFrame.new(s * 7.6, 8.4, 5.12), Vector3.new(0.9, 0.9, 0.1), Color3.fromRGB(150, 206, 255))
		lantern(m, floorCf * CFrame.new(s * 8.6, 10.2, -5.0))
	end
	part(m, "ShadowRing", CFrame.new(c + UP * 0.05) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(0.2, r * 0.9, r * 0.9), LACQUER_DARK, Enum.Material.Slate, Enum.PartType.Cylinder)
	part(m, "ShadowInner", CFrame.new(c + UP * 0.12) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(0.2, r * 0.6, r * 0.6), STONE_DARK, Enum.Material.Slate, Enum.PartType.Cylinder)
	for i = 0, 5 do
		local a = i / 6 * math.pi * 2 + 0.3
		local q = c + Vector3.new(math.cos(a), 0, math.sin(a)) * r * 0.42
		local mk = Instance.new("Model")
		mk.Name = "StrikePost"
		part(mk, "Pole", CFrame.new(q + UP * 2.6), Vector3.new(0.8, 5.2, 0.8), TIMBER, Enum.Material.WoodPlanks)
		part(mk, "Straw", CFrame.new(q + UP * 3.3) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(2.2, 1.15, 1.15), Color3.fromRGB(150, 138, 120), Enum.Material.Fabric, Enum.PartType.Cylinder)
		mk.Parent = m
	end
	api.piece("Training", "MToro", CFrame.new(c + cf.RightVector * (r - 2.5) - cf.LookVector * -(r * 0.2)) * CFrame.Angles(0, face(dir), 0), Vector3.one * 1.1, 12)
	api.piece("Training", "MToro", CFrame.new(c - cf.RightVector * (r - 2.5) - cf.LookVector * -(r * 0.2)) * CFrame.Angles(0, face(dir), 0), Vector3.one * 1.1, 12)
	post("Shadow", "Umbral shadow dojo: shadow step", top + floorCf.LookVector * 2.5, dir, "Umbral")
	m.WorldPivot = cf
end

-- Noxling scriptorium yard in front of the scholars' hall: lecterns with open tomes, a violet crystal, ink stones
function MoonKyoto.scriptoriumYard(c: Vector3, dir: Vector3)
	local m = model("Scriptorium", "Training", true)
	m:SetAttribute("Ground", c.Y)
	local cf = CFrame.lookAt(c, c + dir)
	for i, x in { -6, -2, 2, 6 } do
		local q = cf * CFrame.new(x, 0, -1.5 - (i % 2) * 1.2)
		part(m, "Lectern", q * CFrame.new(0, 1.7, 0), Vector3.new(0.8, 3.4, 0.8), TIMBER, Enum.Material.WoodPlanks)
		part(m, "Desk", q * CFrame.new(0, 3.5, 0) * CFrame.Angles(math.rad(-25), 0, 0), Vector3.new(2.4, 0.25, 1.7), TIMBER_LIGHT, Enum.Material.WoodPlanks)
		deco(part(m, "Tome", q * CFrame.new(0, 3.72, 0) * CFrame.Angles(math.rad(-25), 0, 0), Vector3.new(1.9, 0.18, 1.3), PARCHMENT, Enum.Material.SmoothPlastic))
		glow(m, "Crystal", q * CFrame.new(0, 4.1, 0.2), Vector3.new(0.35, 0.35, 0.35), ORB, Enum.PartType.Ball)
	end
	api.piece("Training", "MCrystal", cf * CFrame.new(0, -0.3, 8.5), Vector3.one * 1.6, 0)
	post("DarkMagic", "Noxling scriptorium: shadow scripts", (cf * CFrame.new(0, 0, 3)).Position, -dir, "Noxling")
	m.WorldPivot = cf
end

-- ---------------------------------------------------------------- the temple court

local function registerHall(name: string, hall: Model, cf: CFrame, k: number, village: string, street: string)
	local S = api.streets
	local f = S.footprint(name)
	local u = 1.6 * k
	local doorW = cf * ((f.door :: Vector3) * u)
	local out = cf.LookVector
	local h = { model = hall, name = name, cf = cf, half = f.half * u, door = Vector3.new(doorW.X, cf.Position.Y + 0.12, doorW.Z), out = out, extras = {}, k = k, village = village, street = street }
	hall:SetAttribute("Village", village)
	hall:SetAttribute("Street", street)
	hall:SetAttribute("Door", h.door)
	hall:SetAttribute("Out", out)
	table.insert(S.houses, h)
	table.insert(S.zones, { cf = CFrame.new(doorW.X, 0, doorW.Z) * cf.Rotation * CFrame.new(0, 0, -3.8), half = Vector3.new(3.0, 0, 3.6) })
	return h
end

-- the temple court: main hall on a stone podium at the back, the pagoda and a bell pavilion to the sides, a koi pond,
-- lantern rows up the axis from the torii at the stair head
function MoonKyoto.temple(c: Vector3, r: number, dir: Vector3)
	local S = api.streets
	local cf = CFrame.lookAt(c, c + dir)
	local side = cf.RightVector
	local hallK = 1.18
	local f = S.footprint("MTeahouse")
	local podH = 1.6
	local hallAt = c - dir * (r - f.half.Z * 1.6 * hallK - 3.5)
	local podium = model("TemplePodium", "Kyoto", true)
	podium:SetAttribute("Ground", c.Y)
	local hallCf = CFrame.lookAt(hallAt, hallAt + dir)
	part(podium, "Podium", hallCf * CFrame.new(0, podH / 2 - 0.5, f.centre.Z * 1.6 * hallK), Vector3.new(f.half.X * 3.2 * hallK + 4, podH + 1, f.half.Z * 3.2 * hallK + 4), STONE, Enum.Material.Brick)
	local frontZ = -(f.half.Z * 1.6 * hallK + 2) + f.centre.Z * 1.6 * hallK
	for k = 1, 3 do
		part(podium, "Step", hallCf * CFrame.new(0, podH * k / 3 / 2 - 0.05, frontZ - (3 - k) * 1.1 - 0.55), Vector3.new(12, podH * k / 3, 1.1), STONE_DARK, Enum.Material.Brick)
	end
	local base = CFrame.new(hallAt + UP * podH) * hallCf.Rotation
	local hall = api.put("Houses", "MTeahouse", base.Position, face(-dir), hallK, "magic")
	hall.Name = "MTeahouse"
	hall:SetAttribute("Role", "TempleHall")
	registerHall("MTeahouse", hall, base, hallK, "LanternHill", "TempleCourt")
	S.reserveBox(CFrame.new(hallAt) * hallCf.Rotation * CFrame.new(0, 0, f.centre.Z * 1.6 * hallK), Vector3.new(f.half.X * 1.6 * hallK + 2, 0, f.half.Z * 1.6 * hallK + 2))
	-- pagoda on the right, bell pavilion on the left, pond in front of the bell
	local pagodaAt = c + side * (r * 0.58) - dir * (r * 0.05)
	MoonKyoto.pagoda(CFrame.lookAt(pagodaAt, pagodaAt + dir), 12, 5)
	S.reserveBox(CFrame.new(pagodaAt), Vector3.new(10.5, 0, 10.5))
	local bellAt = c - side * (r * 0.6) - dir * (r * 0.12)
	local bell = model("BellPavilion", "Kyoto", true)
	bell:SetAttribute("Ground", c.Y)
	local bcf = CFrame.lookAt(bellAt, bellAt + side)
	pavilion(bell, bcf * CFrame.Angles(0, math.pi, 0), 8, 8, 8.5, ROOF, 1.0)
	deco(part(bell, "Bell", bcf * CFrame.new(0, 6.2, 0) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(3.6, 3.2, 3.2), Color3.fromRGB(96, 104, 98), Enum.Material.Metal, Enum.PartType.Cylinder))
	deco(part(bell, "Striker", bcf * CFrame.new(2.6, 6.2, 0), Vector3.new(4, 0.5, 0.5), TIMBER, Enum.Material.WoodPlanks))
	pcall(function()
		(require(script.Parent.MoonPavilionKit) :: any).dress(bell, bcf * CFrame.Angles(0, math.pi, 0) * CFrame.new(0, 1.15, 0), "PavBell")
	end)
	S.reserveBox(CFrame.new(bellAt), Vector3.new(6, 0, 6))
	MoonKyoto.koiPond(c - side * (r * 0.5) + dir * (r * 0.4), 7, 5, 0.3)
	S.reserveBox(CFrame.new(c - side * (r * 0.5) + dir * (r * 0.4)), Vector3.new(8, 0, 6))
	-- lantern rows up the axis, a purification basin by the entrance
	for k = 0, 3 do
		local d = r * 0.75 - k * (r * 0.33)
		for _, s in { -1, 1 } do
			api.piece("Kyoto", "MToro", CFrame.new(c + dir * d + side * s * 6.5) * CFrame.Angles(0, face(side * -s), 0), Vector3.one * 1.15, if k % 2 == 0 then 12 else 0)
		end
	end
	local basinAt = c + dir * (r * 0.62) + side * 11
	local basin = model("Chozuya", "Kyoto")
	basin:SetAttribute("Ground", c.Y)
	local bc = CFrame.lookAt(basinAt, basinAt + dir)
	part(basin, "Trough", bc * CFrame.new(0, 1.2, 0), Vector3.new(4.6, 2.4, 2.2), STONE, Enum.Material.Brick)
	deco(part(basin, "Water", bc * CFrame.new(0, 2.35, 0), Vector3.new(4, 0.12, 1.6), WATER, Enum.Material.Glass)).Reflectance = 0.3
	for _, s in { -1, 1 } do
		cyl(basin, "Post", (bc * CFrame.new(s * 2.8, 0, 0)).Position, (bc * CFrame.new(s * 2.8, 6, 0)).Position, 0.6, TIMBER, Enum.Material.WoodPlanks)
	end
	gable(basin, bc * CFrame.new(0, 6, 0), 6, 4, math.rad(26), ROOF)
	for _, q in { c + side * (r * 0.85) + dir * (r * 0.45), c - side * (r * 0.85) - dir * (r * 0.55), c + side * (r * 0.35) - dir * (r * 0.8) } do
		api.put("Trees", "Sakura", q, q.X % 6, 0.85)
	end
	for _, q in { c - side * (r * 0.82) + dir * (r * 0.7), c + side * (r * 0.86) - dir * (r * 0.55) } do
		api.put("Trees", "MPine", q - UP * 0.5, face(-dir), 0.75)
	end
	MoonKyoto.bamboo(c - dir * (r + 4) - side * (r * 0.5), 6, 14, 11)
	MoonKyoto.bamboo(c - dir * (r + 4) + side * (r * 0.45), 5, 10, 12)
end

-- ---------------------------------------------------------------- settle

-- voxel surfaces land up to a stud off the designed level, so set pieces and posts move onto what rendered
function MoonKyoto.settle(): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	local moved = 0
	for _, name in { "Training", "Kyoto" } do
		local folder = root:FindFirstChild(name)
		if not folder then
			continue
		end
		for _, m in folder:GetChildren() do
			local base = m:GetAttribute("Ground")
			if m:IsA("Model") and typeof(base) == "number" then
				local p = m:GetPivot().Position
				local hit = workspace:Raycast(Vector3.new(p.X, base + 8, p.Z), Vector3.new(0, -16, 0), params)
				if hit and math.abs(hit.Position.Y - base) > 0.2 and math.abs(hit.Position.Y - base) < 4 then
					local dy = hit.Position.Y - base
					m:PivotTo(m:GetPivot() + UP * dy)
					m:SetAttribute("Ground", base + dy)
					moved += 1
				end
			end
		end
	end
	local solid = RaycastParams.new()
	solid.FilterType = Enum.RaycastFilterType.Include
	solid.FilterDescendantsInstances = { workspace.Terrain, root }
	for _, p in MoonKyoto.posts do
		local hit = workspace:Raycast(p.Position + UP * 6, -UP * 14, solid)
		if hit then
			p.CFrame = p.CFrame.Rotation + hit.Position + UP * 0.5
			p:SetAttribute("GroundY", hit.Position.Y)
		end
	end
	return moved
end

function MoonKyoto.begin(a: any)
	api = a
	root = a.root
	MoonKyoto.posts = {}
	local old = root:FindFirstChild("TrainerPosts")
	if old then
		old:Destroy()
	end
end

return MoonKyoto
