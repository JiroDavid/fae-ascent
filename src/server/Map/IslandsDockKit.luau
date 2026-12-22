--!strict
-- Studio-only: turns the Elderwood and Forge boat landings from IslandsDocks into proper timber piers. Round piles
-- down to the sea bed, cap beams and X-bracing, three stringers, single boards with gaps, kerbs, mooring posts with
-- rope wraps, ladders, the town's own lanterns, moored skiffs, and loose props (barrels, crates, rope coils, net racks,
-- bollards, a signpost) as separate named models. Run from Studio: require(IslandsDockKit).upgrade("Elderwood")
-- (or "Forge"); the old dock is kept once as ServerStorage.HomelandOld.<Name>DockV1. IslandsDocks.build calls it too.
local ServerStorage = game:GetService("ServerStorage")

local VibeBuild = require(script.Parent.VibeBuild) :: any

local IslandsDockKit = {}

type Look = {
	board: Color3,
	timber: Color3,
	pile: Color3,
	rope: Color3,
	net: Color3,
	metal: Color3,
	metalMat: Enum.Material,
	glow: Color3,
	sign: Color3,
	text: Color3,
	home: string,
	lampRoot: string,
	lamp: string,
}

type Site = {
	frame: CFrame,
	look: Look,
	-- pier neck from d0 to the end platform; head is { x0, x1, d0, d1 } or nil when the town square is the landing
	neck0: number,
	head: { number }?,
	bulkhead: { number }?,
	route: { number }?,
	routeTo: Vector3?,
	skiffs: { { number } },
	signs: { { string | number } },
	seed: number,
}

-- frames measured from the old landings: origin at the old head centre on the deck top, LookVector out to sea
IslandsDockKit.SITES = {
	Elderwood = {
		frame = CFrame.new(-4398.902, 8.546, -0.089) * CFrame.Angles(0, -1.582614, 0),
		look = {
			board = Color3.fromRGB(176, 134, 92),
			timber = Color3.fromRGB(116, 82, 56),
			pile = Color3.fromRGB(150, 118, 88),
			rope = Color3.fromRGB(168, 140, 96),
			net = Color3.fromRGB(104, 96, 70),
			metal = Color3.fromRGB(230, 190, 98),
			metalMat = Enum.Material.Metal,
			glow = Color3.fromRGB(240, 172, 92),
			sign = Color3.fromRGB(96, 70, 48),
			text = Color3.fromRGB(240, 226, 190),
			home = "elder",
			lampRoot = "ElderVibe",
			lamp = "ESLamp",
		},
		neck0 = 16,
		head = { -2, 34, -17, 16 },
		bulkhead = { -2, -17, -3 },
		route = { -4, -30 },
		routeTo = Vector3.new(-4610, 47, 38),
		skiffs = { { 13.6, 58, 0 }, { -13.6, 112, 1 }, { 13.6, 150, 0 } },
		signs = { { "Elderwood", 180 }, { "To Aster by sea", 0 } },
		seed = 4401,
	} :: Site,
	Forge = {
		frame = CFrame.new(1656.806, 8.4, -3202.508) * CFrame.Angles(0, 2.624269, 0),
		look = {
			board = Color3.fromRGB(150, 110, 78),
			timber = Color3.fromRGB(96, 70, 52),
			pile = Color3.fromRGB(96, 82, 76),
			rope = Color3.fromRGB(150, 124, 88),
			net = Color3.fromRGB(88, 76, 64),
			metal = Color3.fromRGB(58, 54, 56),
			metalMat = Enum.Material.CorrodedMetal,
			glow = Color3.fromRGB(255, 142, 52),
			sign = Color3.fromRGB(70, 52, 42),
			text = Color3.fromRGB(255, 214, 160),
			home = "forge",
			lampRoot = "ForgeVibe",
			lamp = "FSLamp",
		},
		neck0 = 6,
		head = nil,
		bulkhead = nil,
		route = nil,
		routeTo = nil,
		skiffs = { { -13.6, 64, 1 }, { 13.6, 120, 0 }, { -13.6, 160, 1 } },
		signs = { { "EmberWay - Grand Stair", 180 }, { "To Aster by sea", 0 } },
		seed = 2207,
	} :: Site,
}

local NECK_HALF = 8
local NECK_END = 196
local END_HALF = 14
local END_DEPTH = 13
local BAY = 12
local MOOR = NECK_HALF + 1.2

local site: Site
local root: Model
local structure: Folder
local props: Folder
local rng: Random
local terrainOnly: RaycastParams

local function at(x: number, y: number, d: number): CFrame
	return site.frame * CFrame.new(x, y, -d)
end

local function part(parent: Instance, name: string, size: Vector3, cf: CFrame, colour: Color3, material: Enum.Material, variant: string?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = colour
	p.Material = material
	if variant then
		p.MaterialVariant = variant
	end
	p.Anchored = true
	p.CanTouch = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function deco(p: BasePart): BasePart
	p.CanCollide = false
	p.CanQuery = false
	return p
end

local function tone(c: Color3, amount: number): Color3
	local f = 1 + amount
	return Color3.new(math.clamp(c.R * f, 0, 1), math.clamp(c.G * f, 0, 1), math.clamp(c.B * f, 0, 1))
end

local function model(name: string, parent: Instance): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

-- a vertical round post from top down to bottom (local y)
local function post(parent: Instance, name: string, x: number, d: number, top: number, bottom: number, radius: number, colour: Color3, collide: boolean): Part
	local len = top - bottom
	local p = part(parent, name, Vector3.new(len, radius * 2, radius * 2), at(x, (top + bottom) / 2, d) * CFrame.Angles(0, 0, math.pi / 2), colour, Enum.Material.Wood, "FA_bark")
	p.Shape = Enum.PartType.Cylinder
	if not collide then
		deco(p)
	end
	return p
end

local function bedY(x: number, d: number): number
	local p = at(x, 0, d).Position
	local hit = workspace:Raycast(p + Vector3.new(0, 4, 0), Vector3.new(0, -80, 0), terrainOnly)
	return if hit then hit.Position.Y - site.frame.Y else -40
end

-- a beam between two local points (x, y, d), square section w x h
local function beam(parent: Instance, name: string, a: Vector3, b: Vector3, w: number, h: number, colour: Color3, collide: boolean): Part
	local pa = at(a.X, a.Y, a.Z).Position
	local pb = at(b.X, b.Y, b.Z).Position
	local p = part(parent, name, Vector3.new(w, h, (pb - pa).Magnitude), CFrame.lookAt((pa + pb) / 2, pb, site.frame.UpVector), colour, Enum.Material.WoodPlanks, "FA_plank")
	if (pb - pa).Unit:Dot(site.frame.UpVector) > 0.99 then
		p.CFrame = CFrame.lookAt((pa + pb) / 2, pb, site.frame.LookVector)
	end
	if not collide then
		deco(p)
	end
	return p
end

local function rope(parent: Instance, a: Vector3, b: Vector3, sag: number)
	local mid = (a + b) / 2 - Vector3.new(0, sag, 0)
	for _, seg in { { a, mid }, { mid, b } } do
		local p0, p1 = seg[1], seg[2]
		local r = part(parent, "Rope", Vector3.new(0.22, 0.22, (p1 - p0).Magnitude), CFrame.lookAt((p0 + p1) / 2, p1), site.look.rope, Enum.Material.Fabric)
		deco(r)
		r.CastShadow = false
	end
end

-- a rope collar round a post at local height y
local function wrap(parent: Instance, x: number, d: number, y: number, radius: number)
	for i = 0, 2 do
		local ring = part(parent, "RopeWrap", Vector3.new(0.26, (radius + 0.12) * 2, (radius + 0.12) * 2), at(x, y + i * 0.28, d) * CFrame.Angles(0, 0, math.pi / 2), site.look.rope, Enum.Material.Fabric)
		ring.Shape = Enum.PartType.Cylinder
		deco(ring)
	end
end

local function boards(x0: number, x1: number, d0: number, d1: number, joint: number?)
	local d = d0 + 0.1
	local row = 0
	while d + 1.1 <= d1 + 0.05 do
		local w = 1.06 + rng:NextNumber(-0.04, 0.06)
		local spans = { { x0, x1 } }
		if joint then
			local j = joint + (if row % 2 == 0 then -3 else 3)
			spans = { { x0, j }, { j, x1 } }
		end
		for _, s in spans do
			local len = s[2] - s[1] - 0.06
			local b = part(structure, "Board", Vector3.new(len, 0.45, w), at((s[1] + s[2]) / 2 + rng:NextNumber(-0.05, 0.05), -0.225 - rng:NextNumber(0, 0.04), d + w / 2) * CFrame.Angles(0, rng:NextNumber(-0.004, 0.004), 0), tone(site.look.board, rng:NextNumber(-0.12, 0.1)), Enum.Material.Wood)
			deco(b)
		end
		d += w + 0.12
		row += 1
	end
end

local function collider(x0: number, x1: number, d0: number, d1: number)
	local c = part(structure, "Collider", Vector3.new(x1 - x0, 1, d1 - d0), at((x0 + x1) / 2, -0.5, (d0 + d1) / 2), Color3.new(), Enum.Material.Plastic)
	c.Transparency = 1
	c.CastShadow = false
end

-- one cross frame under the deck: cap beam, piles to the bed, X-brace above the water where it is deep
local function bent(d: number, half: number, brace: boolean, cx: number?)
	local c = cx or 0
	local pileX = half - 0.45
	part(structure, "Cap", Vector3.new(half * 2 + 1.2, 1, 1.15), at(c, -1.85, d), site.look.timber, Enum.Material.WoodPlanks, "FA_plank")
	local water = -site.frame.Y
	local deep = true
	local xs = { -pileX, pileX }
	if half > 10 then
		xs = { -pileX, -pileX / 3, pileX / 3, pileX }
	end
	for _, ox in xs do
		local x = c + ox
		local bed = bedY(x, d)
		if bed > -2.4 then
			deep = false
			continue
		end
		post(structure, "Pile", x, d, -0.5, bed - 2.5, 0.8, tone(site.look.pile, rng:NextNumber(-0.08, 0.06)), true)
		if bed > water + 1 then
			deep = false
		end
	end
	if brace and deep and #xs == 2 and c == 0 then
		local lo = math.max(water + 1.2, -7.4)
		for i, side in { 1, -1 } do
			local off = if i == 1 then 0.85 else -0.85
			beam(structure, "Brace", Vector3.new(-pileX * side, -2.5, d + off), Vector3.new(pileX * side, lo, d + off), 0.35, 0.9, site.look.timber, false)
		end
	end
end

local function stringers(x0: number, x1: number, d0: number, d1: number, step: number)
	local x = x0
	while x <= x1 + 0.01 do
		local d = d0
		while d < d1 - 0.01 do
			local e = math.min(d + 36, d1)
			beam(structure, "Stringer", Vector3.new(x, -0.9, d), Vector3.new(x, -0.9, e), 0.7, 0.9, site.look.timber, false)
			d = e
		end
		x += step
	end
end

local function kerb(x: number, d0: number, d1: number)
	if d1 - d0 < 0.5 then
		return
	end
	local k = part(structure, "Kerb", Vector3.new(0.7, 0.55, d1 - d0), at(x, 0.275, (d0 + d1) / 2), site.look.timber, Enum.Material.WoodPlanks, "FA_plank")
	k.CanCollide = true
end

local function kerbX(d: number, x0: number, x1: number)
	if x1 - x0 < 0.5 then
		return
	end
	part(structure, "Kerb", Vector3.new(x1 - x0, 0.55, 0.7), at((x0 + x1) / 2, 0.275, d), site.look.timber, Enum.Material.WoodPlanks, "FA_plank")
end

local function mooring(x: number, d: number)
	local bed = bedY(x, d)
	if bed > -2 then
		return
	end
	post(structure, "MooringPost", x, d, 2.6, bed - 2.5, 0.72, tone(site.look.pile, -0.05), true)
	local cap = part(structure, "PostCap", Vector3.new(0.3, 1.6, 1.6), at(x, 2.75, d) * CFrame.Angles(0, 0, math.pi / 2), site.look.metal, site.look.metalMat)
	cap.Shape = Enum.PartType.Cylinder
	deco(cap)
	wrap(structure, x, d, 1.2, 0.72)
end

local function ladder(x: number, d: number)
	local side = if x > 0 then 1 else -1
	local lad = model("Ladder", structure)
	local low = -site.frame.Y - 1.5
	for _, off in { -0.75, 0.75 } do
		beam(lad, "Rail", Vector3.new(x + side * 0.3, 1.2, d + off), Vector3.new(x + side * 0.3, low, d + off), 0.3, 0.3, site.look.timber, false)
	end
	local y = -0.9
	while y > low + 0.3 do
		local r = part(lad, "Rung", Vector3.new(0.22, 0.22, 1.5), at(x + side * 0.3, y, d), site.look.timber, Enum.Material.Wood)
		deco(r)
		y -= 1.1
	end
end

local kit: { [string]: MeshPart }? = nil

local function recolour(m: Model)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			if p.Name == "Plank" then
				p.Color = site.look.board
			elseif p.Name == "Timber" then
				p.Color = site.look.timber
			elseif p.Name == "Bark" then
				p.Color = site.look.pile
			elseif p.Name == "Glow" then
				p.Color = site.look.glow
			end
		elseif p:IsA("Light") then
			p:Destroy()
		end
	end
	for _, c in m:GetChildren() do
		if c.Name == "Lamp" and c:IsA("BasePart") and #c:GetChildren() == 0 then
			c:Destroy()
		end
	end
end

local function kitPiece(name: string, cf: CFrame, scale: number?): Model?
	if not kit then
		return nil
	end
	local m = VibeBuild.piece(kit, name, cf, Vector3.one * (scale or 1), VibeBuild.Scale, site.look.home) :: Model
	recolour(m)
	m.Parent = props
	return m
end

local function free(cf: CFrame, size: Vector3): boolean
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { workspace.Terrain, root }
	return #workspace:GetPartBoundsInBox(cf, size, op) == 0
end

-- barrels are 2.36 across at this scale; the three spots keep them about 2.55 apart so none cut into another
local BARREL_SPOTS = { Vector2.zero, Vector2.new(0.6, 2.5), Vector2.new(-0.7, -2.45) }

local function barrels(x: number, d: number, n: number)
	for i = 1, math.min(n, #BARREL_SPOTS) do
		local off = BARREL_SPOTS[i] * Vector2.new(if x > 0 then -1 else 1, 1)
		kitPiece("Barrel", at(x + off.X, 0, d + off.Y) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0), 0.62)
	end
end

local function crates(x: number, d: number, stack: boolean)
	local list = { { 0, 0, 0 }, { 0, 0, 3.1 } }
	if stack then
		table.insert(list, { 0, 2.5, 1.55 })
	end
	for _, c in list do
		local cf = at(x + c[1], c[2], d + c[3]) * CFrame.Angles(0, rng:NextNumber(-0.1, 0.1), 0)
		kitPiece("Crate", cf, 0.6)
	end
end

local function coil(x: number, d: number)
	local m = model("RopeCoil", props)
	for i, r in { 1.05, 0.95, 0.8 } do
		local p = part(m, "Coil", Vector3.new(0.26, r * 2, r * 2), at(x, 0.13 + (i - 1) * 0.25, d) * CFrame.Angles(0, 0, math.pi / 2), tone(site.look.rope, (i - 2) * 0.06), Enum.Material.Fabric)
		p.Shape = Enum.PartType.Cylinder
		deco(p)
	end
	local hole = part(m, "Core", Vector3.new(0.3, 0.9, 0.9), at(x, 0.72, d) * CFrame.Angles(0, 0, math.pi / 2), tone(site.look.rope, -0.45), Enum.Material.Fabric)
	hole.Shape = Enum.PartType.Cylinder
	deco(hole)
	local tail = part(m, "Tail", Vector3.new(0.22, 0.22, 2.2), at(x + 0.9, 0.12, d + 1.1) * CFrame.Angles(0, 0.7, 0), site.look.rope, Enum.Material.Fabric)
	deco(tail)
end

local function bollard(x: number, d: number)
	local m = model("Bollard", props)
	local body = part(m, "Body", Vector3.new(1.5, 1.3, 1.3), at(x, 0.75, d) * CFrame.Angles(0, 0, math.pi / 2), site.look.metal, site.look.metalMat)
	body.Shape = Enum.PartType.Cylinder
	local cap = part(m, "Cap", Vector3.new(0.3, 1.7, 1.7), at(x, 1.6, d) * CFrame.Angles(0, 0, math.pi / 2), tone(site.look.metal, -0.1), site.look.metalMat)
	cap.Shape = Enum.PartType.Cylinder
	deco(cap)
end

-- two posts, a bar, and a net of cord hung over it with cork floats; along d at x
local function netRack(x: number, d: number)
	local m = model("NetRack", props)
	local h = 5.2
	for _, o in { -2.8, 2.8 } do
		local p = part(m, "Post", Vector3.new(0.45, h, 0.45), at(x, h / 2, d + o), site.look.timber, Enum.Material.WoodPlanks, "FA_plank")
		p.CanCollide = true
	end
	deco(part(m, "Bar", Vector3.new(0.35, 0.35, 6.2), at(x, h - 0.2, d), site.look.timber, Enum.Material.Wood))
	local side = if x > 0 then -1 else 1
	for i = 0, 9 do
		local o = -2.5 + i * 0.555
		local sag = 0.25 * math.sin(i / 9 * math.pi)
		local top = Vector3.new(x, h - 0.35, d + o)
		local bottom = Vector3.new(x + side * 0.35, 1.1 + sag, d + o)
		local a, b = at(top.X, top.Y, top.Z).Position, at(bottom.X, bottom.Y, bottom.Z).Position
		local s = part(m, "Cord", Vector3.new(0.07, 0.07, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), site.look.net, Enum.Material.Fabric)
		deco(s)
		s.CastShadow = false
	end
	for j = 0, 5 do
		local y = h - 0.6 - j * 0.65
		local lean = side * 0.35 * (h - 0.35 - y) / (h - 1.45)
		local a = at(x + lean, y - 0.12 * math.sin(0.5), d - 2.5).Position
		local b = at(x + lean, y, d + 2.5).Position
		local s = part(m, "Cord", Vector3.new(0.07, 0.07, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), site.look.net, Enum.Material.Fabric)
		deco(s)
		s.CastShadow = false
	end
	for i = 0, 4 do
		local f = part(m, "Float", Vector3.new(0.5, 0.5, 0.5), at(x + side * 0.4, 1.05, d - 2.2 + i * 1.1), Color3.fromRGB(196, 160, 108), Enum.Material.Wood)
		f.Shape = Enum.PartType.Ball
		deco(f)
	end
end

local function signpost(x: number, d: number)
	local m = model("Signpost", props)
	local p = part(m, "Post", Vector3.new(0.6, 8, 0.6), at(x, 4, d), site.look.timber, Enum.Material.WoodPlanks, "FA_plank")
	p.CanCollide = true
	deco(part(m, "Cap", Vector3.new(0.9, 0.3, 0.9), at(x, 8.1, d), site.look.metal, site.look.metalMat))
	for i, s in site.signs do
		local text, facing = s[1] :: string, math.rad(s[2] :: number)
		local y = 6.9 - (i - 1) * 1.3
		-- board points along local -Z after the turn; facing 0 = out to sea, 180 = inland
		local cf = at(x, y, d) * CFrame.Angles(0, facing + math.pi / 2, 0) * CFrame.new(2.3, 0, 0)
		local b = part(m, "Board", Vector3.new(4.4, 0.95, 0.22), cf, site.look.sign, Enum.Material.Wood)
		deco(b)
		local tip = part(m, "Tip", Vector3.new(0.8, 0.67, 0.22), cf * CFrame.new(2.2, 0, 0) * CFrame.Angles(0, 0, math.pi / 4), site.look.sign, Enum.Material.Wood)
		deco(tip)
		for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
			local gui = Instance.new("SurfaceGui")
			gui.Face = face
			gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
			gui.PixelsPerStud = 40
			gui.LightInfluence = 1
			gui.MaxDistance = 90
			local label = Instance.new("TextLabel")
			label.BackgroundTransparency = 1
			label.Size = UDim2.fromScale(1, 1)
			label.Text = text
			label.TextScaled = true
			label.Font = Enum.Font.Antique
			label.TextColor3 = site.look.text
			label.Parent = gui
			gui.Parent = b
		end
	end
end

local function lampAt(place: CFrame, lit: boolean, parent: Instance)
	local town = workspace:FindFirstChild(site.look.lampRoot)
	local lamps = town and town:FindFirstChild("Lamps")
	local template = lamps and lamps:FindFirstChild(site.look.lamp)
	local m: Model?
	if template and template:IsA("Model") then
		m = template:Clone()
	elseif kit then
		m = VibeBuild.piece(kit, "LampPost", CFrame.new(), Vector3.one, VibeBuild.Scale, site.look.home)
	end
	if not m then
		return
	end
	local lampModel = m :: Model
	lampModel.Name = "DockLamp"
	local cf, size = lampModel:GetBoundingBox()
	local bottom = lampModel:GetPivot():ToObjectSpace(CFrame.new(cf.Position - Vector3.new(0, size.Y / 2, 0)))
	lampModel:PivotTo(place * CFrame.new(0, -bottom.Y, 0))
	for _, l in lampModel:GetDescendants() do
		if l:IsA("PointLight") then
			if lit then
				l.Range, l.Brightness, l.Shadows, l.Color = 16, 1.2, false, site.look.glow
			else
				l:Destroy()
			end
		elseif l:IsA("BasePart") and l.Name == "Glow" then
			l.Color = site.look.glow
		end
	end
	lampModel.Parent = parent
end

local function lamp(x: number, d: number, lit: boolean)
	lampAt(at(x, 0, d) * CFrame.Angles(0, if x > 0 then math.pi / 2 else -math.pi / 2, 0), lit, props)
end

-- a footpath painted from the landing up to the nearest street (LandShore.path), with a lantern every 40 studs
-- beside the walking route so the way between town and dock reads by day and night
local function route(r: { number }, to: Vector3)
	-- its own top-level folder: the town builders reserve the dock model's bounding box, which must stay on the shore
	local old = workspace:FindFirstChild(root.Name .. "Route")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = root.Name .. "Route"
	folder.Parent = workspace
	local hit = workspace:Raycast(at(r[1], 60, r[2]).Position, Vector3.new(0, -160, 0), terrainOnly)
	if not hit then
		return
	end
	local LandShore = require(script.Parent.LandShore) :: any
	pcall(LandShore.path, "Elder", hit.Position, 320)
	local path = game:GetService("PathfindingService"):CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = false, WaypointSpacing = 4 })
	local ok = pcall(function()
		path:ComputeAsync(hit.Position + Vector3.new(0, 3, 0), to)
	end)
	if not ok or path.Status ~= Enum.PathStatus.Success then
		return
	end
	local points = path:GetWaypoints()
	local walked, nextAt, n = 0, 20, 0
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { workspace.Terrain }
	for i = 2, #points do
		local a, b = points[i - 1].Position, points[i].Position
		walked += (b - a).Magnitude
		local flat = (b - a) * Vector3.new(1, 0, 1)
		if walked >= nextAt and flat.Magnitude > 0.1 and (to - b).Magnitude > 20 then
			local side = flat.Unit:Cross(Vector3.yAxis) * 3.4
			local g = workspace:Raycast(b + side + Vector3.new(0, 8, 0), Vector3.new(0, -20, 0), terrainOnly)
			if g and #workspace:GetPartBoundsInBox(CFrame.new(g.Position + Vector3.new(0, 5, 0)), Vector3.new(2.5, 9, 2.5), op) == 0 then
				lampAt(CFrame.lookAt(g.Position, g.Position - side), n % 2 == 0, folder)
				n += 1
				nextAt = walked + 40
			end
		end
	end
end

local function skiff(x: number, d: number, flip: number)
	local yaw = if flip == 1 then -math.pi / 2 else math.pi / 2
	local cf = at(x, -site.frame.Y, d) * CFrame.Angles(0, yaw, 0)
	if not free(cf * CFrame.new(0, 3, 0), Vector3.new(16, 6, 7)) then
		return
	end
	local m = kitPiece("Skiff", cf)
	if m then
		m.Name = "Skiff"
		local tie = at(if x > 0 then NECK_HALF - 0.35 else -NECK_HALF + 0.35, 0.5, d - 4).Position
		local bow = (cf * CFrame.new(-5.5, 3.2, 0)).Position
		rope(m, tie, bow, 1.2)
	end
end

local function backup(name: string): Instance?
	local store = ServerStorage:FindFirstChild("HomelandOld")
	assert(store, "ServerStorage.HomelandOld missing")
	local old = workspace:FindFirstChild(name .. "Dock")
	if not old then
		return nil
	end
	if old:GetAttribute("DockKit") then
		old:Destroy()
		return nil
	end
	if not store:FindFirstChild(name .. "DockV1") then
		old.Name = name .. "DockV1"
		old.Parent = store
	else
		old:Destroy()
	end
	return old
end

-- the old Elderwood head sat in the bank; the new one is clear of it, with the ground above the deck cut away
local function cutGround(h: { number })
	local x0, x1, d0, d1 = h[1], h[2], h[3], h[4]
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local key = "DockTerrain" .. root.Name .. "V1"
	local corner = at((x0 + x1) / 2, 6, (d0 + d1) / 2).Position
	local half = math.max(x1 - x0, d1 - d0) / 2 + 8
	if not store:FindFirstChild(key) then
		local lo = Vector3int16.new(math.floor((corner.X - half) / 4), math.floor((corner.Y - 14) / 4), math.floor((corner.Z - half) / 4))
		local hi = Vector3int16.new(math.ceil((corner.X + half) / 4), math.ceil((corner.Y + 14) / 4), math.ceil((corner.Z + half) / 4))
		local copy = workspace.Terrain:CopyRegion(Region3int16.new(lo, hi))
		copy.Name = key
		copy:SetAttribute("CornerCells", Vector3.new(lo.X, lo.Y, lo.Z))
		copy.Parent = store
	end
	workspace.Terrain:FillBlock(at((x0 + x1) / 2, 5.75, (d0 + d1) / 2), Vector3.new(x1 - x0, 14.3, d1 - d0), Enum.Material.Air)
end

-- smooth terrain draws a full cell's surface about 3.5 above its centre, so cells next to the edge still poke
-- through the boards; under the footprint (plus a stud, three at the back where the path comes in) empty every cell
-- above the deck and thin the one below it
local function clearCells(h: { number })
	local x0, x1, d0, d1 = h[1], h[2], h[3], h[4]
	local corners = {}
	for _, c in { { x0, d0 }, { x0, d1 }, { x1, d0 }, { x1, d1 } } do
		table.insert(corners, at(c[1], 0, c[2]).Position)
	end
	local lo, hi = corners[1], corners[1]
	for _, c in corners do
		lo, hi = lo:Min(c), hi:Max(c)
	end
	local floorY = math.floor(site.frame.Y / 4) * 4 - 4
	local region = Region3.new(
		Vector3.new(math.floor(lo.X / 4) * 4 - 4, floorY, math.floor(lo.Z / 4) * 4 - 4),
		Vector3.new(math.ceil(hi.X / 4) * 4 + 4, floorY + 16, math.ceil(hi.Z / 4) * 4 + 4)
	)
	local ch = workspace.Terrain:ReadVoxelChannels(region, 4, { "SolidOccupancy", "SolidMaterialIndex", "LiquidOccupancy" })
	local occ = ch.SolidOccupancy
	local base = region.CFrame.Position - region.Size / 2
	for i = 1, #occ do
		for k = 1, #occ[1][1] do
			local lp = site.frame:PointToObjectSpace(base + Vector3.new((i - 0.5) * 4, 0, (k - 0.5) * 4))
			if lp.X >= x0 - 1 and lp.X <= x1 + 1 and -lp.Z >= d0 - 3 and -lp.Z <= d1 + 1 then
				occ[i][1][k] = math.min(occ[i][1][k], 0.55)
				for j = 2, #occ[1] do
					occ[i][j][k] = 0
				end
			end
		end
	end
	workspace.Terrain:WriteVoxelChannels(region, 4, {
		SolidOccupancy = occ,
		SolidMaterialIndex = ch.SolidMaterialIndex,
		LiquidOccupancy = ch.LiquidOccupancy,
	})
end

function IslandsDockKit.upgrade(name: string): string
	local s = (IslandsDockKit.SITES :: any)[name] :: Site?
	if not s then
		return "no site " .. name
	end
	site = s
	rng = Random.new(s.seed)
	terrainOnly = RaycastParams.new()
	terrainOnly.FilterType = Enum.RaycastFilterType.Include
	terrainOnly.FilterDescendantsInstances = { workspace.Terrain }
	terrainOnly.IgnoreWater = true
	local ok, loaded = pcall(VibeBuild.loadKit)
	kit = if ok then loaded else nil
	-- variants() rewrites every FA_ material; only run it on a place that has none yet
	if not game:GetService("MaterialService"):FindFirstChild("FA_plank") then
		VibeBuild.variants()
	end
	backup(name)

	root = Instance.new("Model")
	root.Name = name .. "Dock"
	root.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM
	root:SetAttribute("DockKit", 1)
	structure = Instance.new("Folder")
	structure.Name = "Structure"
	structure.Parent = root
	props = Instance.new("Folder")
	props.Name = "Props"
	props.Parent = root
	root.Parent = workspace

	local head = s.head
	if head then
		cutGround(head)
	end
	if head then
		clearCells(head)
	end

	-- neck
	local n0, nEnd = s.neck0, NECK_END - END_DEPTH
	boards(-NECK_HALF, NECK_HALF, n0, nEnd)
	collider(-NECK_HALF, NECK_HALF, n0, nEnd)
	stringers(-5.5, 5.5, n0, nEnd, 5.5)
	local d = n0 + 2
	local i = 0
	while d < nEnd do
		bent(d, NECK_HALF, i % 2 == 0)
		if i % 3 == 1 then
			mooring(MOOR, d)
			mooring(-MOOR, d)
		end
		d += BAY
		i += 1
	end
	-- end platform, wider, for boats to come alongside
	boards(-END_HALF, END_HALF, nEnd, NECK_END, 0)
	collider(-END_HALF, END_HALF, nEnd, NECK_END)
	stringers(-11, 11, nEnd, NECK_END, 5.5)
	bent(nEnd + 1.5, END_HALF, false)
	bent(NECK_END - 1.2, END_HALF, false)
	for _, x in { -END_HALF - 1.2, END_HALF + 1.2 } do
		mooring(x, nEnd + 2)
		mooring(x, NECK_END - 1.5)
	end

	-- kerbs, with gaps where the ladders go down mid-bay
	local kx = NECK_HALF - 0.35
	local ladderR, ladderL, ladderEnd = n0 + 80, n0 + 128, NECK_END - 6
	kerb(kx, n0, ladderR - 1.2)
	kerb(kx, ladderR + 1.2, nEnd)
	kerb(-kx, n0, ladderL - 1.2)
	kerb(-kx, ladderL + 1.2, nEnd)
	kerbX(nEnd + 0.35, NECK_HALF, END_HALF)
	kerbX(nEnd + 0.35, -END_HALF, -NECK_HALF)
	kerbX(NECK_END - 0.35, -END_HALF, END_HALF)
	kerb(END_HALF - 0.35, nEnd, ladderEnd - 1.2)
	kerb(END_HALF - 0.35, ladderEnd + 1.2, NECK_END)
	kerb(-END_HALF + 0.35, nEnd, NECK_END)
	ladder(NECK_HALF + 0.2, ladderR)
	ladder(-NECK_HALF - 0.2, ladderL)
	ladder(END_HALF + 0.2, ladderEnd)

	-- head (Elderwood): a timber landing over the beach, boards in two staggered runs
	if head then
		local x0, x1, d0, d1 = head[1], head[2], head[3], head[4]
		local mid = (x0 + x1) / 2
		boards(x0, x1, d0, d1, mid)
		collider(x0, x1, d0, d1)
		stringers(x0 + 1, x1 - 1, d0, d1, (x1 - x0 - 2) / 6)
		local hd = d0 + 1.5
		while hd < d1 do
			bent(hd, (x1 - x0) / 2, false, mid)
			hd += BAY
		end
		-- seaward edge beside the neck, the open sea side, the left edge below the bank, the back where the beach drops
		kerbX(d1 - 0.35, NECK_HALF, x1)
		if x0 > -NECK_HALF then
			kerbX(n0 + 0.35, -NECK_HALF + 0.7, x0)
		end
		kerb(x1 - 0.35, d0, d1)
		local bh = s.bulkhead
		kerb(x0 + 0.35, if bh then bh[3] else d0, d1)
		for x = x0 + 1, x1 - 1, 4 do
			if bedY(x + 2, d0 - 3) < -1.5 then
				kerbX(d0 + 0.35, x, math.min(x + 4, x1))
			end
		end
		if bh then
			-- timber bulkhead holding the bank on the head's land side
			local bx, b0, b1 = bh[1] - 0.4, bh[2], bh[3]
			local top = 0
			for dd = b0, b1, 2 do
				top = math.max(top, bedY(bx - 1.5, dd))
			end
			top = math.min(top + 0.4, 6)
			if top > 0.3 then
				local y = 0
				while y < top - 0.05 do
					local hgt = math.min(0.9, top - y)
					part(structure, "Bulkhead", Vector3.new(0.5, hgt - 0.05, b1 - b0), at(bx, y + hgt / 2, (b0 + b1) / 2), tone(site.look.timber, rng:NextNumber(-0.08, 0.08)), Enum.Material.WoodPlanks, "FA_plank")
					y += hgt
				end
				for dd = b0, b1, 3.5 do
					post(structure, "BulkPost", bx + 0.45, dd, top + 0.3, -2, 0.35, site.look.pile, false)
				end
			end
		end
		lamp(x1 - 2, d0 + 3, true)
		lamp(x1 - 2, d1 - 3, false)
		lamp(x0 + 1.6, d0 + 12, true)
		signpost(x0 + 3, d0 + 5)
		crates(x1 - 5, d0 + 7, true)
		barrels(x1 - 5, d0 + 15, 3)
		netRack(x1 - 3, d0 + 23)
		coil(x1 - 6, d1 - 4)
		bollard(x1 - 10, d1 - 1.6)
		bollard(NECK_HALF + 2, d1 - 1.6)
	else
		signpost(10, n0 - 10)
		bollard(-10.5, n0 - 8)
	end

	-- neck dressing: lamps every 24 alternating sides, props in the outer 3.5 studs, each clear of lamps and ladders
	local side = 1
	local k = 0
	for ld = n0 + 12, nEnd - 4, 24 do
		lamp(side * (NECK_HALF - 2), ld, k % 2 == 0)
		side = -side
		k += 1
	end
	barrels(4.8, n0 + 36, 3)
	coil(5.2, n0 + 88)
	netRack(6.2, n0 + 132)
	crates(-5.4, n0 + 60, true)
	barrels(-4.8, n0 + 108, 2)
	coil(-5.2, n0 + 150)
	if n0 + 171 < nEnd - 4 then
		netRack(-6.2, n0 + 168)
	end
	barrels(-4.8, n0 + 20, 2)
	crates(5.4, n0 + 64, false)
	crates(5.4, n0 + 160, false)
	-- end platform
	lamp(END_HALF - 2, NECK_END - 2.5, true)
	lamp(-END_HALF + 2, NECK_END - 2.5, false)
	bollard(END_HALF - 1.6, nEnd + 2)
	bollard(-END_HALF + 1.6, nEnd + 2)
	coil(END_HALF - 4.5, NECK_END - 4)
	barrels(-END_HALF + 4, NECK_END - 7, 2)
	for _, sk in s.skiffs do
		skiff(sk[1], sk[2], sk[3])
	end
	if s.route and s.routeTo then
		route(s.route, s.routeTo)
	end

	local parts, lights = 0, 0
	for _, x in root:GetDescendants() do
		if x:IsA("BasePart") then
			parts += 1
		elseif x:IsA("Light") then
			lights += 1
		end
	end
	return string.format("%s parts %d lights %d", root.Name, parts, lights)
end

return IslandsDockKit
