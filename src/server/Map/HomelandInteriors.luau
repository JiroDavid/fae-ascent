--!strict
-- Furnished, walkable interiors for chosen homeland buildings (Forge, Elderwood, Moonmere), built from parts.
-- Each pick names a building by where it stands and a design. Rooms come from the Forge DwarfRoom attributes, or are
-- found by probing the building's own colliders (Elderwood and Moonmere kit houses). Everything lands in an
-- "Interior" folder inside the building, so run() can strip and rebuild it at any time.
local PathfindingService = game:GetService("PathfindingService")

local Data = require(script.Parent.HomelandInteriorsData)

local HomelandInteriors = {}

local UP = Vector3.yAxis

export type Room = { cf: CFrame, w: number, d: number, h: number, doorX: number, doorW: number }

type Box = { x0: number, x1: number, z0: number, z1: number }

type Ctx = {
	room: Room,
	rng: Random,
	model: Model,
	root: Folder,
	props: Folder,
	taken: { Box },
	pal: { [string]: any },
	n: number,
	seats: number,
	lights: number,
	npcs: number,
	counters: number,
	skipped: number,
	blockers: { Instance },
	lit: boolean,
}

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local PAL = {
	Forge = {
		wood = rgb(78, 52, 36),
		woodLight = rgb(104, 72, 46),
		stone = rgb(104, 94, 86),
		stoneLight = rgb(130, 120, 108),
		basalt = rgb(44, 41, 43),
		basaltMid = rgb(60, 56, 56),
		iron = rgb(38, 36, 38),
		bronze = rgb(104, 76, 46),
		copper = rgb(102, 58, 38),
		gold = rgb(176, 132, 62),
		glow = rgb(255, 138, 48),
		ember = rgb(255, 92, 34),
		cloth = rgb(96, 30, 26),
		leather = rgb(86, 56, 36),
		steel = rgb(150, 150, 156),
		ale = rgb(170, 104, 34),
		light = rgb(255, 160, 90),
		-- runes burn in the ember family, a shade deeper than the hearth glow
		rune = rgb(240, 118, 44),
	},
	Elder = {
		wood = rgb(150, 108, 62),
		woodDark = rgb(92, 62, 38),
		bark = rgb(70, 52, 36),
		moss = rgb(78, 104, 52),
		leaf = rgb(96, 128, 58),
		leafDeep = rgb(58, 88, 46),
		gold = rgb(196, 158, 82),
		linen = rgb(214, 200, 168),
		glass = rgb(120, 170, 110),
		amber = rgb(214, 150, 64),
		stone = rgb(132, 126, 108),
		glow = rgb(255, 196, 120),
		light = rgb(255, 184, 104),
		spirit = rgb(150, 230, 170),
		steel = rgb(170, 174, 160),
		leather = rgb(92, 64, 40),
	},
	Moon = {
		timber = rgb(78, 56, 54),
		timberLight = rgb(122, 90, 74),
		hinoki = rgb(176, 148, 112),
		tatami = rgb(168, 160, 112),
		tatamiEdge = rgb(40, 38, 64),
		lacquer = rgb(104, 52, 88),
		lacquerDark = rgb(46, 40, 58),
		plaster = rgb(226, 216, 200),
		paper = rgb(236, 222, 196),
		lantern = rgb(236, 182, 122),
		indigo = rgb(52, 56, 104),
		cloth = rgb(40, 38, 64),
		silver = rgb(176, 180, 196),
		brass = rgb(206, 170, 104),
		orb = rgb(176, 140, 255),
		parchment = rgb(214, 200, 170),
		stone = rgb(126, 122, 138),
		bamboo = rgb(92, 128, 96),
		light = rgb(255, 196, 140),
		steel = rgb(176, 180, 196),
		gold = rgb(206, 170, 104),
		leather = rgb(70, 52, 50),
	},
}
HomelandInteriors.PAL = PAL

local M = Enum.Material

-- parts -----------------------------------------------------------------------------------------------------------

local function bx(
	parent: Instance,
	at: CFrame,
	size: Vector3,
	color: Color3,
	mat: Enum.Material?,
	collide: boolean?,
	name: string?
): Part
	local p = Instance.new("Part")
	p.Name = name or "Part"
	p.Anchored = true
	p.CanCollide = collide == true
	p.CanTouch = false
	p.CanQuery = collide == true
	p.Size = size
	p.CFrame = at
	p.Color = color
	p.Material = mat or M.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- cylinder standing upright: size is (diameter, height)
local function cyl(
	parent: Instance,
	at: CFrame,
	dia: number,
	h: number,
	color: Color3,
	mat: Enum.Material?,
	collide: boolean?
): Part
	local p = bx(parent, at * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(h, dia, dia), color, mat, collide)
	p.Shape = Enum.PartType.Cylinder
	return p
end

-- cylinder lying along the local X axis
local function cylX(
	parent: Instance,
	at: CFrame,
	dia: number,
	len: number,
	color: Color3,
	mat: Enum.Material?,
	collide: boolean?
): Part
	local p = bx(parent, at, Vector3.new(len, dia, dia), color, mat, collide)
	p.Shape = Enum.PartType.Cylinder
	return p
end

local function ball(parent: Instance, at: CFrame, dia: number, color: Color3, mat: Enum.Material?): Part
	local p = bx(parent, at, Vector3.new(dia, dia, dia), color, mat, false)
	p.Shape = Enum.PartType.Ball
	return p
end

local function wedge(
	parent: Instance,
	at: CFrame,
	size: Vector3,
	color: Color3,
	mat: Enum.Material?,
	collide: boolean?
): WedgePart
	local p = Instance.new("WedgePart")
	p.Anchored = true
	p.CanCollide = collide == true
	p.CanQuery = collide == true
	p.CanTouch = false
	p.Size = size
	p.CFrame = at
	p.Color = color
	p.Material = mat or M.SmoothPlastic
	p.Parent = parent
	return p
end

local function count(m: Instance): number
	local n = 0
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			n += 1
		end
	end
	return n
end

local function holder(c: Ctx, name: string, at: CFrame): Part
	local h = bx(c.root, at, Vector3.one, Color3.new(1, 1, 1), M.SmoothPlastic, false, name)
	h.Transparency = 1
	h.CanQuery = false
	h.CastShadow = false
	h:SetAttribute("Interior", true)
	return h
end

local function seat(c: Ctx, parent: Instance, at: CFrame, reach: number?)
	local s = Instance.new("Seat")
	s.Name = "Seat"
	s.Anchored = true
	s.CanCollide = false
	s.CanTouch = false
	s.Transparency = 1
	s.Size = Vector3.new(2, 0.4, 2)
	s.CFrame = at * CFrame.new(0, 0.2, 0)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "SitPrompt"
	prompt.ActionText = "Sit"
	prompt.ObjectText = ""
	prompt.MaxActivationDistance = reach or 5
	prompt.RequiresLineOfSight = false
	prompt.KeyboardKeyCode = Enum.KeyCode.E
	prompt.Parent = s
	s.Parent = parent
	c.seats += 1
end

-- a room light (hearth, furnace, lectern): like every interior light it burns only while the camera is inside this
-- building (LightShadows), so all three homelands behave the same and nothing spills into the street
local function light(c: Ctx, on: BasePart, color: Color3, range: number, brightness: number)
	if not c.lit then
		return
	end
	local l = Instance.new("PointLight")
	l.Color = color
	l.Range = math.min(range, 18)
	l.Brightness = math.min(brightness, 1.2)
	l.Shadows = false
	l.Enabled = false
	l:SetAttribute("Inside", true)
	l:SetAttribute("Fill", true)
	l.Parent = on
	on:SetAttribute("InteriorLight", true)
	c.lights += 1
end

-- a dim, short, unshadowed glow for a chandelier or hearth; LightShadows switches it on only while the camera is in
-- this building, so it never reaches the street or blooms past its own room
local function fillLight(c: Ctx, on: BasePart, color: Color3, range: number, brightness: number)
	local l = Instance.new("PointLight")
	l.Color = color
	l.Range = range
	l.Brightness = brightness
	l.Shadows = false
	l.Enabled = false
	l:SetAttribute("Inside", true)
	l:SetAttribute("Fill", true)
	l.Parent = on
	on:SetAttribute("InteriorLight", true)
	c.lights += 1
end

-- placement -------------------------------------------------------------------------------------------------------

local function overlaps(a: Box, b: Box): boolean
	return a.x0 < b.x1 and b.x0 < a.x1 and a.z0 < b.z1 and b.z0 < a.z1
end

local function footprint(x: number, z: number, yaw: number, w: number, d: number): Box
	local q = math.floor((yaw % 360) / 90 + 0.5) % 2
	local hw, hd = if q == 1 then d / 2 else w / 2, if q == 1 then w / 2 else d / 2
	return { x0 = x - hw, x1 = x + hw, z0 = z - hd, z1 = z + hd }
end

local function laneOf(r: Room): Box
	local half = 3
	return { x0 = r.doorX - half, x1 = r.doorX + half, z0 = -r.d / 6, z1 = r.d / 2 + 1 }
end

-- anything solid or visible that the building already has in that spot (walls, kit furniture, a pillar)
local function blocked(c: Ctx, b: Box, h: number): boolean
	local r = c.room
	local cx, cz = (b.x0 + b.x1) / 2, (b.z0 + b.z1) / 2
	local size = Vector3.new(b.x1 - b.x0 - 0.3, math.max(math.min(h, r.h - 1.2), 1) - 0.4, b.z1 - b.z0 - 0.3)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = c.blockers
	params.RespectCanCollide = false
	local hits = workspace:GetPartBoundsInBox(r.cf * CFrame.new(cx, 0.4 + size.Y / 2, cz), size, params)
	for _, p in hits do
		if p:IsA("Terrain") then
			continue
		end
		if p.Transparency >= 0.99 and not p.CanCollide then
			continue
		end
		return true
	end
	return false
end

local function free(c: Ctx, b: Box, h: number, wallOk: boolean?): boolean
	local r = c.room
	local m = 0.25
	if b.x0 < -r.w / 2 + m or b.x1 > r.w / 2 - m or b.z0 < -r.d / 2 + m or b.z1 > r.d / 2 - m then
		return false
	end
	if overlaps(b, laneOf(r)) then
		return false
	end
	-- a wider apron just inside the door, so a broad NPC (agent radius 1.5) can turn in off the doorway
	if overlaps(b, { x0 = r.doorX - 4.6, x1 = r.doorX + 4.6, z0 = r.d / 2 - 5, z1 = r.d / 2 + 1 }) then
		return false
	end
	for _, t in c.taken do
		if overlaps(b, t) then
			return false
		end
	end
	if not wallOk and blocked(c, b, h) then
		return false
	end
	return true
end

type Builder = (m: Model, at: CFrame, c: Ctx) -> ()

-- builds an item at room-local (x, z) facing yaw (degrees), if its footprint is free
local function place(
	c: Ctx,
	name: string,
	x: number,
	z: number,
	yaw: number,
	w: number,
	d: number,
	h: number,
	build: Builder
): Model?
	local b = footprint(x, z, yaw, w, d)
	if not free(c, b, h) then
		return nil
	end
	table.insert(c.taken, b)
	local m = Instance.new("Model")
	m.Name = name
	local at = c.room.cf * CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(yaw), 0)
	build(m, at, c)
	m.WorldPivot = at
	m.Parent = c.props
	c.n += count(m)
	return m
end

-- decor that hangs above head height or lies flat: no footprint taken
local function hang(c: Ctx, name: string, x: number, z: number, yaw: number, y: number, build: Builder): Model
	local m = Instance.new("Model")
	m.Name = name
	local at = c.room.cf * CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(yaw), 0)
	build(m, at, c)
	m.WorldPivot = at
	m.Parent = c.props
	c.n += count(m)
	return m
end

-- wall slots: a point along one of the three walls without the door, item back against the wall
local function wallAt(r: Room, wall: string, t: number, depth: number): (number, number, number)
	if wall == "back" then
		return t, -r.d / 2 + depth / 2 + 0.3, 0
	elseif wall == "left" then
		return -r.w / 2 + depth / 2 + 0.3, t, 90
	else
		return r.w / 2 - depth / 2 - 0.3, t, -90
	end
end

local function wallLen(r: Room, wall: string): number
	return if wall == "back" then r.w else r.d
end

-- an item against a wall: tries the wanted spot, then slides along that wall, then the other walls
local function placeWall(
	c: Ctx,
	name: string,
	wall: string,
	t: number,
	depth: number,
	w: number,
	d: number,
	h: number,
	build: Builder,
	only: boolean?
): Model?
	local r = c.room
	local walls = { wall }
	for _, o in { "back", "left", "right" } do
		if o ~= wall and not only then
			table.insert(walls, o)
		end
	end
	for wi, wl in walls do
		local span = (wallLen(r, wl) - w) / 2 - 0.5
		local tries: { number } = {}
		if wi == 1 then
			table.insert(tries, t)
		end
		if span > 0 then
			local k = -span
			while k <= span do
				table.insert(tries, k)
				k += 1.5
			end
		end
		local want = if wi == 1 then t else 0
		table.sort(tries, function(a, b)
			return math.abs(a - want) < math.abs(b - want)
		end)
		for _, tt in tries do
			local x, z, yaw = wallAt(r, wl, tt, depth)
			local b = footprint(x, z, yaw, w, d)
			if free(c, b, h) then
				return place(c, name, x, z, yaw, w, d, h, build)
			end
		end
	end
	c.skipped += 1
	return nil
end

-- a soft daylight-like fill high in the middle of the room (two along a long room), so rooms are not dim by day; a
-- fill like the lanterns, so it only burns while the camera is inside and never reaches the street
local function roomFill(c: Ctx)
	local r = c.room
	local long = math.max(r.w, r.d)
	local spots = if long > 30
		then (if r.w >= r.d then { Vector2.new(-r.w / 4, 0), Vector2.new(r.w / 4, 0) } else { Vector2.new(0, -r.d / 4), Vector2.new(0, r.d / 4) })
		else { Vector2.zero }
	local range = math.clamp(long / #spots * 0.7, 14, 20)
	for _, s in spots do
		local h = holder(c, "RoomFill", r.cf * CFrame.new(s.X, r.h - 1.4, s.Y))
		fillLight(c, h, c.pal.light:Lerp(Color3.new(1, 1, 1), 0.35), range, 0.55)
	end
end

-- a free standing point for an NPC: inside the room, off every placed item and the walk lane
local function standFree(c: Ctx, x: number, z: number): boolean
	local r = c.room
	local b = { x0 = x - 0.9, x1 = x + 0.9, z0 = z - 0.9, z1 = z + 0.9 }
	if b.x0 < -r.w / 2 + 0.4 or b.x1 > r.w / 2 - 0.4 or b.z0 < -r.d / 2 + 0.4 or b.z1 > r.d / 2 - 0.4 then
		return false
	end
	for _, t in c.taken do
		if overlaps(b, t) then
			return false
		end
	end
	return not blocked(c, b, 5)
end

local JOB_OF: { [string]: string } = {
	Baker = "stir",
	Cook = "stir",
	Scribe = "read",
	["Guild Clerk"] = "read",
	Weaver = "weave",
	Smith = "hammer",
	Carpenter = "hammer",
	Healer = "stir",
	Householder = "sweep",
	["Bath Keeper"] = "sweep",
}

local function npcSpot(c: Ctx, x: number, z: number, faceX: number, faceZ: number, role: string)
	local r = c.room
	local p = r.cf:PointToWorldSpace(Vector3.new(x, 3, z))
	local f = r.cf:PointToWorldSpace(Vector3.new(faceX, 3, faceZ))
	local h = holder(c, "NpcSpot", CFrame.lookAt(p, f))
	h:SetAttribute("Role", role)
	-- the idle loop an NPC standing here plays, from the jobs NpcManners already knows
	h:SetAttribute("Job", JOB_OF[role] or "watch")
	c.npcs += 1
end

-- keep a menu to 48 characters or fewer: longer string attributes were found missing on the Play server (2026-12-22)
local function counterMark(c: Ctx, at: CFrame, menu: string)
	local h = holder(c, "Counter", at)
	h:SetAttribute("Menu", menu)
	c.counters += 1
end

-- shared pieces ---------------------------------------------------------------------------------------------------

-- Blender feast hall kit (art/forge_feast.py, asset 105657151239454): feast table, benches, the high table on its dais with its
-- chairs and the woven rug. Long pieces are authored at a nominal length and stretched; legs and chairs are cloned.
-- The colliding blocks stay as invisible colliders and seats stay; nil when the kit does not load, so the blocks show
local FEAST_KIT = 105657151239454
local feastKit: { [string]: MeshPart }? = nil
local function feastPieces(): { [string]: MeshPart }?
	if not feastKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(FEAST_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		feastKit = found
	end
	local kit = feastKit :: { [string]: MeshPart }
	return if kit.FeastTop and kit.RugField then kit else nil
end

-- the long pieces again at every whole length from 4 to 16 (art/forge_feast_lengths.py, asset 114281309290406), so a
-- table takes the nearest length and stretches by a few percent at most, keeping its bevels, studs and medallion true
local FEAST_LENGTHS = 114281309290406
local feastLengths: { [string]: MeshPart }? = nil
local function lengthPieces(): { [string]: MeshPart }
	if not feastLengths then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(FEAST_LENGTHS)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		feastLengths = found
	end
	return feastLengths :: { [string]: MeshPart }
end

-- the rug at every width 4..16 (step 2) and depth 3..12 (art/forge_rug_sizes.py, asset 75801411139760): RugField_8x6 and so on
local RUG_SIZES = 75801411139760
local rugSet: { [string]: MeshPart }? = nil
local function rugSizes(): { [string]: MeshPart }
	if not rugSet then
		local found = {}
		if RUG_SIZES > 0 then
			local ok, asset = pcall(function()
				return game:GetService("InsertService"):LoadAsset(RUG_SIZES)
			end)
			if ok and asset then
				for _, d in asset:GetDescendants() do
					if d:IsA("MeshPart") then
						found[d.Name] = d
					end
				end
			end
		end
		rugSet = found
	end
	return rugSet :: { [string]: MeshPart }
end

local function feastPut(m: Instance, kit: { [string]: MeshPart }, name: string, cf: CFrame, k: Vector3, colour: Color3, mat: Enum.Material)
	local src = kit[name]
	if not src then
		return
	end
	local p = src:Clone()
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.TextureID = ""
	p.Size = src.Size * k
	p.Color = colour
	p.Material = mat
	p.CFrame = cf
	p.Parent = m
end

-- modelled homeland furniture (art/homeland_props.py, asset 98426952378688): bed, bookcase bay, bread oven, bath tub and
-- loom, grey pieces split by tone. HOME_CENTRES holds each piece's box centre and size from its floor origin.
local HOME_PROPS = 98426952378688
local HOME_CENTRES: { [string]: { Vector3 } } = {
	BedFrame = { Vector3.new(-0.0000, 2.3325, -0.0125), Vector3.new(5.4700, 4.6650, 8.1450) },
	BedTrim = { Vector3.new(-0.0000, 3.5774, -3.8500), Vector3.new(5.4000, 1.9653, 0.5000) },
	BedLinen = { Vector3.new(-0.0000, 1.8600, 0.0500), Vector3.new(4.6000, 0.9800, 7.3000) },
	BedQuilt = { Vector3.new(-0.0000, 1.6750, 1.1600), Vector3.new(4.9400, 0.7100, 5.0200) },
	BedFold = { Vector3.new(-0.0000, 2.0500, -1.3500), Vector3.new(4.9500, 0.1200, 0.4500) },
	CaseFrame = { Vector3.new(-0.0000, 4.5100, 0.0300), Vector3.new(3.8000, 9.0200, 2.2000) },
	BooksA = { Vector3.new(-0.0912, 4.5715, 0.0500), Vector3.new(2.7177, 8.1629, 1.2822) },
	BooksC = { Vector3.new(-0.1167, 4.4875, 0.0500), Vector3.new(2.6666, 7.9950, 1.2221) },
	BooksB = { Vector3.new(0.1187, 4.5497, 0.0500), Vector3.new(3.1374, 8.1193, 1.2493) },
	OvenBase = { Vector3.new(-0.0450, 1.2975, 0.0000), Vector3.new(7.0900, 2.5550, 4.1000) },
	OvenDome = { Vector3.new(-0.0000, 2.7127, -0.2352), Vector3.new(5.6200, 4.9254, 4.7705) },
	OvenMouth = { Vector3.new(-0.0000, 3.3250, 2.0500), Vector3.new(2.9000, 1.7000, 0.9000) },
	OvenChimney = { Vector3.new(1.8000, 6.2750, -1.2000), Vector3.new(1.1888, 3.3500, 1.2500) },
	TubStaves = { Vector3.new(-0.0000, 1.4000, 0.0000), Vector3.new(8.4031, 2.5000, 6.4007) },
	TubBands = { Vector3.new(-0.0000, 1.4000, 0.0000), Vector3.new(8.5031, 1.7200, 6.5014) },
	TubRim = { Vector3.new(-0.0000, 2.7200, 0.0000), Vector3.new(8.7000, 0.1400, 6.7000) },
	LoomFrame = { Vector3.new(-0.0000, 2.8625, 0.7625), Vector3.new(5.1500, 5.7250, 4.3750) },
	LoomWarp = { Vector3.new(-0.0000, 3.9000, -0.4000), Vector3.new(3.8921, 3.0165, 1.6309) },
	LoomCloth = { Vector3.new(-0.0000, 2.6050, 0.4000), Vector3.new(4.2000, 1.1119, 0.7200) },
}
local homeSet: { [string]: MeshPart }? = nil
local function homeProps(): { [string]: MeshPart }
	if not homeSet then
		local found = {}
		if HOME_PROPS > 0 then
			local ok, asset = pcall(function()
				return game:GetService("InsertService"):LoadAsset(HOME_PROPS)
			end)
			if ok and asset then
				for _, d in asset:GetDescendants() do
					if d:IsA("MeshPart") then
						found[d.Name] = d
					end
				end
			end
		end
		homeSet = found
	end
	return homeSet :: { [string]: MeshPart }
end

local function sw<T>(p: T): T
	(p :: any).Name = "Swap"
	return p
end

local function propsReady(names: { string }): boolean
	local kit = homeProps()
	for _, n in names do
		if not kit[n] or not HOME_CENTRES[n] then
			return false
		end
	end
	return true
end

-- swaps the blocks a builder marked "Swap" for the modelled pieces { name, colour, material }: colliding blocks stay as
-- invisible colliders, the rest go. Returns false and changes nothing when a piece is missing, so the blocks show.
local function swapProps(m: Model, base: CFrame, pieces: { { any } }, k: Vector3?): boolean
	local kit = homeProps()
	for _, p in pieces do
		if not kit[p[1]] or not HOME_CENTRES[p[1]] then
			return false
		end
	end
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") and d.Name == "Swap" then
			if d.CanCollide then
				d.Name = "Block"
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	local kk = k or Vector3.one
	for _, p in pieces do
		local src = kit[p[1]]
		local part = src:Clone()
		part.Name = p[1]
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.TextureID = ""
		part.Size = src.Size * kk
		part.Color = p[2]
		part.Material = p[3]
		part.CFrame = base * CFrame.new(HOME_CENTRES[p[1]][1] * kk)
		part.Parent = m
	end
	return true
end

-- a long piece for a table len studs long: the nearest authored length, else the 12-stud kit piece stretched. grow is
-- how much wider than the table the piece is authored (the dais and its gold edge are 2 wider), zk squashes its depth.
local function feastLong(m: Instance, kit: { [string]: MeshPart }, name: string, fallback: string, cf: CFrame, len: number, grow: number, zk: number, colour: Color3, mat: Enum.Material)
	local L = math.clamp(math.floor(len + 0.5), 4, 16)
	local lk = lengthPieces()
	local key = name .. "_" .. L
	if lk[key] then
		feastPut(m, lk, key, cf, Vector3.new((len + grow) / (L + grow), 1, zk), colour, mat)
	else
		feastPut(m, kit, fallback, cf, Vector3.new((len + grow) / (12 + grow), 1, if name == "HighTop" then 2.8 / 3.5 else zk), colour, mat)
	end
end

-- old blocks: colliders go invisible, seats stay, the listed loose sizes go (everything else, like food, stays)
local function feastClear(m: Model, drop: { Vector3 }?)
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") and not d:IsA("Seat") then
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			elseif drop == nil then
				d:Destroy()
			else
				for _, size in drop do
					if (d.Size - size).Magnitude < 0.02 then
						d:Destroy()
						break
					end
				end
			end
		end
	end
end

local function dressFeast(m: Model, at: CFrame, len: number, P: any)
	local kit = feastPieces()
	if not kit then
		return
	end
	feastClear(m, { Vector3.new(len - 0.4, 0.16, 3.6), Vector3.new(len - 1, 0.04, 1.2) })
	feastLong(m, kit, "FeastTop", "FeastTop", at * CFrame.new(0, 2.825, 0), len, 0, 1, P.wood, M.WoodPlanks)
	feastLong(m, kit, "FeastIron", "FeastIron", at * CFrame.new(0, 2.94, 0), len, 0, 1, P.iron, M.Metal)
	feastLong(m, kit, "FeastRunner", "FeastRunner", at * CFrame.new(0, 2.7775, 0), len, 0, 1, P.cloth, M.Fabric)
	for _, lx in { -len / 2 + 1, 0, len / 2 - 1 } do
		feastPut(m, kit, "FeastLeg", at * CFrame.new(lx, 1.3125, 0), Vector3.one, P.stone, M.Slate)
	end
	for _, s in { -1, 1 } do
		feastLong(m, kit, "BenchSeat", "BenchSeat", at * CFrame.new(0, 1.515, s * 3.1), len, 0, 1, P.woodLight, M.WoodPlanks)
		for _, lx in { -len / 2 + 0.8, len / 2 - 0.8 } do
			feastPut(m, kit, "BenchLeg", at * CFrame.new(lx, 0.685, s * 3.1), Vector3.one, P.wood, M.Wood)
		end
	end
end

local function dressHighTable(m: Model, at: CFrame, len: number, P: any)
	local kit = feastPieces()
	if not kit then
		return
	end
	feastClear(m)
	feastLong(m, kit, "HighDais", "HighDais", at * CFrame.new(0, 0.29, 0), len, 2, 1, P.basaltMid, M.Slate)
	feastLong(m, kit, "HighGold", "HighGold", at * CFrame.new(0, 0.5275, 3.295), len, 2, 1, P.gold, M.Metal)
	feastLong(m, kit, "HighTop", "FeastTop", at * CFrame.new(0, 0.6 + 2.825, 1.2), len, 0, 1, P.wood, M.WoodPlanks)
	feastLong(m, kit, "HighCloth", "HighCloth", at * CFrame.new(0, 2, 2.15), len, 0, 1, P.cloth, M.Fabric)
	feastLong(m, kit, "HighClothGold", "HighClothGold", at * CFrame.new(0, 1.83, 2.36), len, 0, 1, P.gold, M.Metal)
	local n = math.max(2, math.floor(len / 3.4))
	for i = 1, n do
		local ch = at * CFrame.new(-len / 2 + (i - 0.5) * (len / n), 0.6, -1.6)
		if i == math.ceil(n / 2) then
			feastPut(m, kit, "HighThrone", ch * CFrame.new(0, 3.34, -0.055), Vector3.one, P.wood, M.Wood)
			feastPut(m, kit, "HighThroneGold", ch * CFrame.new(0, 7.2978, -1), Vector3.one, P.gold, M.Metal)
		else
			feastPut(m, kit, "HighChair", ch * CFrame.new(0, 2.54, -0.055), Vector3.one, P.wood, M.Wood)
			feastPut(m, kit, "HighChairGold", ch * CFrame.new(0, 5.1, -1), Vector3.one, P.gold, M.Metal)
		end
		feastPut(m, kit, "HighCushion", ch * CFrame.new(0, 3.025, 0.03), Vector3.one, P.cloth, M.Fabric)
	end
end

local function dressRug(m: Model, at: CFrame, w: number, d: number, base: Color3, border: Color3)
	local kit = feastPieces()
	if not kit then
		return
	end
	feastClear(m)
	-- the nearest authored size from the rug set, so the medallion keeps its shape; else the 12 x 10 rug stretched
	local W = math.clamp(math.floor(w / 2 + 0.5) * 2, 4, 16)
	local D = math.clamp(math.floor(d + 0.5), 3, 12)
	local sizes = rugSizes()
	local suf = "_" .. W .. "x" .. D
	if sizes["RugField" .. suf] and sizes["RugBorder" .. suf] and sizes["RugFringe" .. suf] then
		local k = Vector3.new(w / W, 1, d / D)
		feastPut(m, sizes, "RugField" .. suf, at * CFrame.new(0, 0.0625, 0), k, base, M.Fabric)
		feastPut(m, sizes, "RugBorder" .. suf, at * CFrame.new(0, 0.08, 0), k, border, M.Fabric)
		feastPut(m, sizes, "RugFringe" .. suf, at * CFrame.new(0, 0.03, 0), k, border, M.Fabric)
		return
	end
	local k = Vector3.new(w / 12, 1, d / 10)
	feastPut(m, kit, "RugField", at * CFrame.new(0, 0.0625, 0), k, base, M.Fabric)
	feastPut(m, kit, "RugBorder", at * CFrame.new(0, 0.08, 0), k, border, M.Fabric)
	feastPut(m, kit, "RugFringe", at * CFrame.new(0, 0.03, 0), k, border, M.Fabric)
end

local function rug(c: Ctx, x: number, z: number, yaw: number, w: number, d: number, base: Color3, border: Color3)
	hang(c, "Rug", x, z, yaw, 0, function(m, at)
		bx(m, at * CFrame.new(0, 0.06, 0), Vector3.new(w, 0.08, d), border, M.Fabric)
		bx(m, at * CFrame.new(0, 0.08, 0), Vector3.new(w - 1, 0.08, d - 1), base, M.Fabric)
		bx(m, at * CFrame.new(0, 0.1, 0), Vector3.new(w - 2.6, 0.06, d - 2.6), border, M.Fabric)
		bx(m, at * CFrame.new(0, 0.11, 0), Vector3.new(w - 3, 0.06, d - 3), base, M.Fabric)
		dressRug(m, at, w, d, base, border)
	end)
end

-- Blender crate (art/forge_crate.py, asset 112197223511269), unit sized and scaled by s; the plank cube stays as an
-- invisible collider when the crate collides
local CRATE_KIT = 112197223511269
local crateKit: { [string]: MeshPart }? = nil
local function crateMesh(m: Model, cf: CFrame, s: number, wood: Color3, band: Color3): boolean
	if not crateKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(CRATE_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		crateKit = found
	end
	local kit = crateKit :: { [string]: MeshPart }
	if not (kit.CrateWood and kit.CrateIron) then
		return false
	end
	for _, spec in { { "CrateWood", wood, M.WoodPlanks }, { "CrateIron", band, M.Metal } } do
		local p = kit[spec[1] :: string]:Clone()
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.TextureID = ""
		p.Size = p.Size * s
		p.Color = spec[2] :: Color3
		p.Material = spec[3] :: Enum.Material
		p.CFrame = cf
		p.Parent = m
	end
	return true
end

local function crate(m: Model, at: CFrame, s: number, wood: Color3, band: Color3, collide: boolean)
	if crateMesh(m, at * CFrame.new(0, s / 2, 0), s, wood, band) then
		if collide then
			local c = bx(m, at * CFrame.new(0, s / 2, 0), Vector3.new(s, s, s), wood, M.WoodPlanks, true)
			c.Transparency = 1
			c.CastShadow = false
		end
		return
	end
	bx(m, at * CFrame.new(0, s / 2, 0), Vector3.new(s, s, s), wood, M.WoodPlanks, collide)
	for _, dz in { -1, 1 } do
		bx(m, at * CFrame.new(0, s / 2, dz * (s / 2 + 0.02)), Vector3.new(s + 0.08, 0.3, 0.06), band, M.Metal)
	end
	for _, dx in { -1, 1 } do
		bx(m, at * CFrame.new(dx * (s / 2 + 0.02), s / 2, 0), Vector3.new(0.06, s + 0.08, 0.3), band, M.Metal)
	end
end

-- Blender cask and tankard (art/forge_cask.py, asset 82291683319330): the cask is unit sized along X and scaled to every
-- keg and barrel, the tankard is at game size; false when the kit does not load, so the cylinders are built instead
local CASK_KIT = 82291683319330
local caskKit: { [string]: MeshPart }? = nil
local function caskPart(m: Model, name: string, cf: CFrame, size: Vector3, colour: Color3, mat: Enum.Material): boolean
	if not caskKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(CASK_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		caskKit = found
	end
	local src = (caskKit :: { [string]: MeshPart })[name]
	if not src then
		return false
	end
	local p = src:Clone()
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.TextureID = ""
	p.Size = size
	p.Color = colour
	p.Material = mat
	p.CFrame = cf
	p.Parent = m
	return true
end

-- axis is a CFrame whose X runs along the cask
local function caskMesh(m: Model, axis: CFrame, len: number, dia: number, wood: Color3, band: Color3): boolean
	if not caskPart(m, "CaskWood", axis, Vector3.new(len, dia, dia), wood, M.Wood) then
		return false
	end
	caskPart(m, "CaskIron", axis, Vector3.new(len * 0.912, dia * 1.0233, dia * 1.0233), band, M.Metal)
	return true
end

local function barrel(m: Model, at: CFrame, dia: number, h: number, wood: Color3, band: Color3, collide: boolean)
	if caskMesh(m, at * CFrame.new(0, h / 2, 0) * CFrame.Angles(0, 0, math.pi / 2), h, dia * 1.07, wood, band) then
		if collide then
			local c = cyl(m, at * CFrame.new(0, h / 2, 0), dia, h, wood, M.Wood, true)
			c.Transparency = 1
			c.CastShadow = false
		end
		return
	end
	cyl(m, at * CFrame.new(0, h / 2, 0), dia, h, wood, M.Wood, collide)
	cyl(m, at * CFrame.new(0, h / 2, 0), dia * 1.08, h * 0.6, wood, M.Wood)
	for _, y in { 0.15, 0.85 } do
		cyl(m, at * CFrame.new(0, h * y, 0), dia * 1.06, 0.18, band, M.Metal)
	end
	cyl(m, at * CFrame.new(0, h + 0.02, 0), dia * 0.92, 0.06, wood:Lerp(Color3.new(0, 0, 0), 0.25), M.Wood)
end

local function keg(m: Model, at: CFrame, len: number, dia: number, wood: Color3, band: Color3, tap: Color3?)
	if not caskMesh(m, at, len, dia * 1.06, wood, band) then
		cylX(m, at, dia, len, wood, M.Wood)
		cylX(m, at, dia * 1.06, len * 0.5, wood, M.Wood)
		for _, dx in { -0.38, 0.38 } do
			cylX(m, at * CFrame.new(dx * len, 0, 0), dia * 1.04, 0.16, band, M.Metal)
		end
	end
	if tap then
		bx(m, at * CFrame.new(len / 2 + 0.2, -dia * 0.2, 0), Vector3.new(0.4, 0.18, 0.18), tap, M.Metal)
	end
end

local function mug(m: Model, at: CFrame, body: Color3, rim: Color3)
	if caskPart(m, "MugWood", at * CFrame.new(0, 0.335, 0), Vector3.new(0.5, 0.61, 0.5), body, M.Wood) then
		caskPart(m, "MugMetal", at * CFrame.new(0.0663, 0.35, 0), Vector3.new(0.6725, 0.7, 0.54), rim, M.Metal)
		return
	end
	cyl(m, at * CFrame.new(0, 0.35, 0), 0.5, 0.7, body, M.Wood)
	cyl(m, at * CFrame.new(0, 0.66, 0), 0.54, 0.08, rim, M.Metal)
	bx(m, at * CFrame.new(0.33, 0.35, 0), Vector3.new(0.12, 0.4, 0.12), rim, M.Metal)
end

local function bottle(m: Model, at: CFrame, glass: Color3, cap: Color3, h: number?)
	local hh = h or 1
	cyl(m, at * CFrame.new(0, hh * 0.35, 0), 0.42, hh * 0.7, glass, M.Glass)
	cyl(m, at * CFrame.new(0, hh * 0.85, 0), 0.16, hh * 0.3, glass, M.Glass)
	cyl(m, at * CFrame.new(0, hh * 1.02, 0), 0.18, 0.08, cap, M.SmoothPlastic)
end

-- Blender shelf wares (art/forge_wares.py, asset 139837423069812): unit books scaled to each slot and an ingot bar;
-- false when the kit does not load, so the slabs are built instead
local WARES_KIT = 139837423069812
local waresKit: { [string]: MeshPart }? = nil
local function ware(m: Model, name: string, cf: CFrame, scale: Vector3, colour: Color3, mat: Enum.Material): boolean
	if not waresKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(WARES_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		waresKit = found
	end
	local src = (waresKit :: { [string]: MeshPart })[name]
	if not src then
		return false
	end
	local p = src:Clone()
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.TextureID = ""
	p.Size = p.Size * scale
	p.Color = colour
	p.Material = mat
	p.CFrame = cf
	p.Parent = m
	return true
end

local PAGES = rgb(206, 190, 160)
local function book(m: Model, at: CFrame, color: Color3, h: number, t: number)
	local k = Vector3.new(t, h, 0.95)
	local mid = at * CFrame.new(0, h / 2, 0)
	if ware(m, "BookCover", mid * CFrame.new(0, 0, 0.08 * 0.95), k, color, M.Fabric) then
		ware(m, "BookPages", mid * CFrame.new(0, 0, -0.03 * 0.95), k, PAGES, M.SmoothPlastic)
		return
	end
	bx(m, at * CFrame.new(0, h / 2, 0), Vector3.new(t, h, 1.1), color, M.Fabric)
end

-- Forge (dwarven halls of stone, iron and ember) -------------------------------------------------------------------

-- Blender table and stool (art/forge_table.py, asset 74867419622871, was 91193768574602 with a solid band disc); false when the kit does not load
local TABLE_KIT = 74867419622871
local tableKit: { [string]: MeshPart }? = nil
local function tablePart(m: Model, name: string, cf: CFrame, size: Vector3?, colour: Color3, mat: Enum.Material): boolean
	if not tableKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(TABLE_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		tableKit = found
	end
	local src = (tableKit :: { [string]: MeshPart })[name]
	if not src then
		return false
	end
	local p = src:Clone()
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.TextureID = ""
	if size then
		p.Size = size
	end
	p.Color = colour
	p.Material = mat
	p.CFrame = cf
	p.Parent = m
	return true
end

local function forgeStool(c: Ctx, m: Model, at: CFrame)
	local P = c.pal
	if tablePart(m, "StoolWood", at * CFrame.new(0, 0.7711, 0), nil, P.wood, M.Wood) then
		tablePart(m, "StoolLeather", at * CFrame.new(0, 1.62, 0), nil, P.leather, M.Leather)
		tablePart(m, "StoolIron", at * CFrame.new(0, 0.9825, 0), nil, P.iron, M.Metal)
		local box = cyl(m, at * CFrame.new(0, 0.8, 0), 1.6, 1.6, P.wood, M.Wood, true)
		box.Transparency = 1
		box.CastShadow = false
		seat(c, m, at * CFrame.new(0, 1.7, 0))
		return
	end
	cyl(m, at * CFrame.new(0, 0.8, 0), 1.6, 1.6, P.wood, M.Wood, true)
	cyl(m, at * CFrame.new(0, 0.3, 0), 1.7, 0.16, P.iron, M.Metal)
	cyl(m, at * CFrame.new(0, 1.62, 0), 1.7, 0.12, P.leather, M.Leather)
	seat(c, m, at * CFrame.new(0, 1.7, 0))
end

local function forgeTable(c: Ctx, x: number, z: number, stools: number, square: boolean, small: boolean?): Model?
	local P = c.pal
	local r = if small then 1.8 elseif square then 2.6 else 2.4
	local reach = r + 2.1
	if small then
		square = false
		stools = math.min(stools, 3)
	end
	return place(c, "Table", x, z, 0, reach * 2, reach * 2, 4, function(m, at)
		if square then
			bx(m, at * CFrame.new(0, 3.05, 0), Vector3.new(4.6, 0.5, 4.6), P.wood, M.WoodPlanks, true)
			bx(m, at * CFrame.new(0, 2.72, 0), Vector3.new(4.8, 0.16, 4.8), P.iron, M.Metal)
			for _, s in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
				bx(
					m,
					at * CFrame.new(s[1] * 1.8, 1.4, s[2] * 1.8),
					Vector3.new(0.6, 2.8, 0.6),
					P.basaltMid,
					M.Slate,
					true
				)
			end
		elseif tablePart(m, "TableTop", at * CFrame.new(0, 3.05, 0), Vector3.new(r * 2, 0.5, r * 2), P.basaltMid, M.Slate) then
			tablePart(m, "TableBand", at * CFrame.new(0, 2.79, 0), Vector3.new(r * 2.1, 0.14, r * 2.1), P.bronze, M.Metal)
			tablePart(m, "TablePed", at * CFrame.new(0, 1.4, 0), nil, P.stone, M.Slate)
			for _, spec in { { 3.05, r * 2, 0.5 }, { 1.4, 1.3, 2.8 }, { 0.2, 2.4, 0.4 } } do
				local box = cyl(m, at * CFrame.new(0, spec[1], 0), spec[2], spec[3], P.stone, M.Slate, true)
				box.Transparency = 1
				box.CastShadow = false
			end
		else
			cyl(m, at * CFrame.new(0, 3.05, 0), r * 2, 0.5, P.basaltMid, M.Slate, true)
			cyl(m, at * CFrame.new(0, 2.78, 0), r * 2 + 0.2, 0.14, P.bronze, M.Metal)
			cyl(m, at * CFrame.new(0, 1.4, 0), 1.3, 2.8, P.stone, M.Slate, true)
			cyl(m, at * CFrame.new(0, 0.2, 0), 2.4, 0.4, P.basalt, M.Slate, true)
		end
		for i = 1, stools do
			local a = (i / stools) * math.pi * 2 + c.rng:NextNumber(-0.15, 0.15)
			local sat = at * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -(r + 1.4))
			forgeStool(c, m, sat * CFrame.Angles(0, math.pi, 0))
		end
		local n = c.rng:NextInteger(1, 3)
		for i = 1, n do
			local a = c.rng:NextNumber(0, math.pi * 2)
			mug(m, at * CFrame.new(math.cos(a) * r * 0.55, 3.3, math.sin(a) * r * 0.55), P.wood, P.bronze)
		end
		if c.rng:NextNumber() < 0.5 then
			cyl(m, at * CFrame.new(0, 3.5, 0), 0.5, 0.6, P.stoneLight, M.Slate)
			ball(m, at * CFrame.new(0, 3.95, 0), 0.32, P.glow, M.Neon)
		end
	end)
end

-- bar along a wall: back rack of kegs, a walk-behind gap with the barkeep, then the counter facing the room
local function forgeBar(c: Ctx, wall: string, t: number, lenWanted: number, menu: string)
	local P = c.pal
	local depth = 8.2
	local m: Model? = nil
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		m = placeWall(c, "AleBar", wall, t, depth, len, depth, 9, function(m, at)
			local back = at * CFrame.new(0, 0, -depth / 2 + 1.3)
			bx(m, back * CFrame.new(0, 0.5, 0), Vector3.new(len, 1, 2.4), P.basalt, M.Slate, true)
			bx(m, back * CFrame.new(0, 3.6, -0.9), Vector3.new(len, 6.2, 0.6), P.wood, M.WoodPlanks, true)
			local kegs = math.max(2, math.floor(len / 3.2))
			for row = 0, 1 do
				for i = 1, kegs do
					local kx = -len / 2 + (i - 0.5) * (len / kegs)
					keg(
						m,
						back * CFrame.new(kx, 2.1 + row * 2.4, 0.2) * CFrame.Angles(0, math.pi / 2, 0),
						2.2,
						2,
						P.wood,
						P.iron,
						P.bronze
					)
				end
				bx(m, back * CFrame.new(0, 1 + row * 2.4, 0), Vector3.new(len, 0.25, 2.4), P.woodLight, M.Wood, true)
			end
			bx(m, back * CFrame.new(0, 6.4, -0.2), Vector3.new(len, 0.3, 1.4), P.woodLight, M.Wood)
			for i = 1, math.floor(len / 1.4) do
				mug(m, back * CFrame.new(-len / 2 + i * 1.4 - 0.4, 6.55, -0.1), P.wood, P.bronze)
			end
			local front = at * CFrame.new(0, 0, depth / 2 - 1.3)
			bx(m, front * CFrame.new(0, 1.7, 0), Vector3.new(len, 3.4, 2.2), P.stone, M.Slate, true)
			bx(m, front * CFrame.new(0, 0.2, 0.15), Vector3.new(len + 0.3, 0.4, 2.4), P.basalt, M.Slate)
			bx(m, front * CFrame.new(0, 3.6, 0.1), Vector3.new(len + 0.4, 0.4, 2.8), P.wood, M.WoodPlanks, true)
			bx(m, front * CFrame.new(0, 3.42, 1.48), Vector3.new(len + 0.4, 0.14, 0.12), P.bronze, M.Metal)
			local panels = math.max(2, math.floor(len / 3))
			for i = 1, panels do
				local px = -len / 2 + (i - 0.5) * (len / panels)
				bx(
					m,
					front * CFrame.new(px, 1.8, 1.12),
					Vector3.new(len / panels - 0.8, 2.2, 0.1),
					P.basaltMid,
					M.Slate
				)
				bx(m, front * CFrame.new(px, 1.8, 1.18), Vector3.new(0.2, 1.4, 0.06), P.gold, M.Metal)
			end
			local taps = at * CFrame.new(len * 0.18, 0, depth / 2 - 1.6)
			bx(m, taps * CFrame.new(0, 4.6, 0), Vector3.new(2.6, 1.6, 0.5), P.bronze, M.Metal)
			for i = -1, 1 do
				bx(m, taps * CFrame.new(i * 0.8, 4.4, 0.4), Vector3.new(0.16, 0.16, 0.6), P.gold, M.Metal)
				bx(m, taps * CFrame.new(i * 0.8, 5.6, 0), Vector3.new(0.2, 0.9, 0.2), P.basalt, M.Slate)
			end
			for i = 1, c.rng:NextInteger(2, 4) do
				mug(
					m,
					front * CFrame.new(c.rng:NextNumber(-len / 2 + 1, len / 2 - 1), 3.8, c.rng:NextNumber(-0.4, 0.4)),
					P.wood,
					P.bronze
				)
			end
			local lamp = at * CFrame.new(-len * 0.3, 0, depth / 2 - 1.3)
			bx(m, lamp * CFrame.new(0, 3.85, 0), Vector3.new(0.8, 0.1, 0.8), P.iron, M.Metal)
			local glow = ball(m, lamp * CFrame.new(0, 4.3, 0), 0.6, P.glow, M.Neon)
			cyl(m, lamp * CFrame.new(0, 4.3, 0), 0.9, 1, P.iron, M.Metal).Transparency = 0.5
		end)
		if m then
			break
		end
	end
	if m then
		local r = c.room
		local local0 = r.cf:ToObjectSpace(m:GetPivot())
		local bartender = local0 * CFrame.new(0, 0, -depth / 2 + 3.9)
		local facing = local0 * CFrame.new(0, 0, 4)
		npcSpot(c, bartender.X, bartender.Z, facing.X, facing.Z, "Barkeep")
		counterMark(c, m:GetPivot() * CFrame.new(0, 3.8, depth / 2 - 1.3), menu)
	end
end

-- Blender hearth (art/forge_hearth.py, asset 76457381441169, was 117271334971571 with mis-turned arch stones): the colliding slabs stay as invisible colliders, the
-- flue and the glow that carries the light stay, every other block goes
local HEARTH_KIT = 76457381441169
local function dressHearth(m: Model, at: CFrame, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(HEARTH_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			local flue = math.abs(d.Size.X - 3.6) < 0.01 and math.abs(d.Size.Z - 1.2) < 0.01
			local glow = d:FindFirstChildWhichIsA("Light") ~= nil
			local poker = d.Material == M.Metal and (d.Size - Vector3.new(0.2, 3.2, 0.2)).Magnitude < 0.01
				or (d.Size - Vector3.new(1, 0.2, 0.2)).Magnitude < 0.01
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			elseif not flue and not glow and not poker then
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		HearthStone = { Vector3.new(0, 4.7, -0.15), P.stone, M.Slate },
		HearthDark = { Vector3.new(0, 1.85, 0), P.basalt, M.Basalt },
		HearthIron = { Vector3.new(0, 4.95, -0.215), P.iron, M.Metal },
		HearthGold = { Vector3.new(0, 7.9, 0.5), P.gold, M.Metal },
		HearthLogs = { Vector3.new(0.1084, 1.26, 0.5), P.wood, M.Wood },
		HearthEmber = { Vector3.new(0.0436, 0.65, 0.4596), P.ember, M.Neon },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			p.CastShadow = d.Name ~= "HearthEmber"
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function forgeHearth(c: Ctx, wall: string, t: number)
	local P = c.pal
	local h = c.room.h
	placeWall(c, "Hearth", wall, t, 3.2, 9, 3.2, h, function(m, at)
		bx(m, at * CFrame.new(0, 3.4, -0.6), Vector3.new(9, 6.8, 2), P.stone, M.Slate, true)
		bx(m, at * CFrame.new(0, 2.2, 0.42), Vector3.new(5, 3.6, 0.3), P.basalt, M.Basalt)
		bx(m, at * CFrame.new(0, 4.3, 0.6), Vector3.new(6.4, 0.8, 0.6), P.stoneLight, M.Slate, true)
		bx(m, at * CFrame.new(0, 7.2, -0.5), Vector3.new(7, 0.6, 2.4), P.basaltMid, M.Slate)
		wedge(
			m,
			at * CFrame.new(0, 8.4, -0.6) * CFrame.Angles(0, math.pi, 0),
			Vector3.new(6, 1.8, 1.8),
			P.iron,
			M.Metal
		)
		bx(m, at * CFrame.new(0, (9.3 + h) / 2, -1.1), Vector3.new(3.6, math.max(h - 9.3, 0.5), 1.2), P.stone, M.Slate)
		bx(m, at * CFrame.new(0, 0.3, 0.8), Vector3.new(6, 0.6, 1.4), P.basalt, M.Slate, true)
		for i = 1, 7 do
			ball(
				m,
				at * CFrame.new(c.rng:NextNumber(-1.6, 1.6), 0.9 + c.rng:NextNumber(0, 0.6), c.rng:NextNumber(0.2, 0.9)),
				c.rng:NextNumber(0.5, 0.9),
				if i % 2 == 0 then P.ember else P.glow,
				M.Neon
			)
		end
		for _, dx in { -1.4, 0, 1.4 } do
			cylX(
				m,
				at * CFrame.new(dx, 1.1, 0.7) * CFrame.Angles(0, math.pi / 2 + dx * 0.2, 0),
				0.4,
				2.6,
				P.wood,
				M.Wood
			)
		end
		local glow = ball(m, at * CFrame.new(0, 1.8, 0.5), 0.6, P.glow, M.Neon)
		glow.Transparency = 0.6
		fillLight(c, glow, P.glow, 13, 0.9)
		for _, dx in { -3.4, 3.4 } do
			bx(m, at * CFrame.new(dx, 7.9, 0.5), Vector3.new(0.5, 1.4, 0.5), P.gold, M.Metal)
			wedge(m, at * CFrame.new(dx, 8.9, 0.5), Vector3.new(0.4, 0.8, 0.8), P.stoneLight, M.Slate)
		end
		local tools = at * CFrame.new(4, 0, 1.2)
		bx(m, tools * CFrame.new(0, 1.6, 0), Vector3.new(0.2, 3.2, 0.2), P.iron, M.Metal)
		bx(m, tools * CFrame.new(0, 3.2, 0), Vector3.new(1, 0.2, 0.2), P.iron, M.Metal)
		dressHearth(m, at, P)
	end)
end

-- Blender hoop (art/forge_chandelier.py, asset 77926644595065), authored for ring 2.4 and scaled to the room's ring;
-- false when the kit does not load, so the block hoop is built instead
local CHANDELIER_KIT = 77926644595065
local CHANDELIER_LOOK = {
	{ "ChanIron", Vector3.new(0, 0.205, -0.11), "iron", Enum.Material.Metal },
	{ "ChanWax", Vector3.new(0, 0.62, -0.2265), "stoneLight", Enum.Material.Plastic },
	{ "ChanFlame", Vector3.new(0, 1.035, -0.2292), "glow", Enum.Material.Neon },
}
local chandelierKit: { [string]: MeshPart }? = nil
local function chandelierMesh(m: Model, at: CFrame, ring: number, P: any): boolean
	if not chandelierKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(CHANDELIER_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		chandelierKit = found
	end
	local kit = chandelierKit :: { [string]: MeshPart }
	if not kit.ChanIron then
		return false
	end
	local k = ring / 2.4
	for _, spec in CHANDELIER_LOOK do
		local src = kit[spec[1] :: string]
		if src then
			local p = src:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.CastShadow = spec[1] == "ChanIron"
			p.TextureID = ""
			p.Size = src.Size * k
			p.Material = spec[4] :: Enum.Material
			p.Color = P[spec[3] :: string]
			p.CFrame = at * CFrame.new((spec[2] :: Vector3) * k)
			p.Parent = m
		end
	end
	return true
end

local function chandelier(c: Ctx, x: number, z: number, ring: number, lit: boolean?)
	local P = c.pal
	local y = math.max(10, c.room.h - 4)
	hang(c, "Chandelier", x, z, 0, y, function(m, at)
		local core = ball(m, at * CFrame.new(0, 0.6, 0), 0.5, P.glow, M.Neon)
		core.Transparency = 1
		fillLight(c, core, P.light, if lit then 18 else 15, if lit then 0.7 else 0.55)
		bx(m, at * CFrame.new(0, (c.room.h - y) / 2, 0), Vector3.new(0.2, c.room.h - y, 0.2), P.iron, M.Metal)
		if chandelierMesh(m, at, ring, P) then
			return
		end
		local seg = 10
		for i = 1, seg do
			local a = i / seg * math.pi * 2
			local p = at * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -ring)
			bx(m, p, Vector3.new(ring * 2 * math.sin(math.pi / seg) + 0.1, 0.3, 0.3), P.iron, M.Metal)
			if i % 2 == 0 then
				cyl(m, p * CFrame.new(0, 0.5, 0), 0.3, 0.7, P.stoneLight, M.SmoothPlastic)
				ball(m, p * CFrame.new(0, 1, 0), 0.25, P.glow, M.Neon)
			end
		end
		for i = 1, 3 do
			local a = i / 3 * math.pi * 2
			bx(
				m,
				at * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -ring / 2),
				Vector3.new(0.16, 0.16, ring),
				P.iron,
				M.Metal
			)
		end
	end)
end

-- Blender banner (art/forge_banner.py, asset 108326387684456): rod with finials, folded cloth with a swallow tail, gold
-- edging and tassels replace the rod bar, slab, wedges and gold band; the emblem parts stay in front. at is the rod.
local BANNER_KIT = 108326387684456
local bannerKit: { [string]: MeshPart }? = nil
local function bannerMesh(m: Model, rod: CFrame, P: any): boolean
	if not bannerKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(BANNER_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		bannerKit = found
	end
	local kit = bannerKit :: { [string]: MeshPart }
	if not kit.FBanCloth then
		return false
	end
	for _, spec in {
		{ "FBanRod", Vector3.new(0, -0.0325, -0.1425), P.iron, Enum.Material.Metal },
		{ "FBanCloth", Vector3.new(0, -4.1488, 0.06), P.cloth, Enum.Material.Fabric },
		{ "FBanGold", Vector3.new(0, -4.0188, 0.06), P.gold, Enum.Material.Metal },
	} do
		local src = kit[spec[1] :: string]
		if src then
			local p = src:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = spec[4] :: Enum.Material
			p.Color = spec[3] :: Color3
			p.CFrame = rod * CFrame.new(spec[2] :: Vector3)
			p.Parent = m
		end
	end
	return true
end

local function forgeBanner(c: Ctx, wall: string, t: number, emblem: string)
	local P = c.pal
	local x, z, yaw = wallAt(c.room, wall, t, 0.4)
	local top = math.min(c.room.h - 1, 12)
	hang(c, "Banner", x, z, yaw, 0, function(m, at)
		if not bannerMesh(m, at * CFrame.new(0, top, 0), P) then
			bx(m, at * CFrame.new(0, top, 0), Vector3.new(4.2, 0.3, 0.3), P.iron, M.Metal)
			bx(m, at * CFrame.new(0, top - 3.2, 0.05), Vector3.new(3.4, 6.2, 0.1), P.cloth, M.Fabric)
			for _, s in { -1, 1 } do
				wedge(
					m,
					at * CFrame.new(s * 0.85, top - 6.8, 0.05) * CFrame.Angles(math.pi, s * math.pi / 2, 0),
					Vector3.new(0.1, 1, 1.7),
					P.cloth,
					M.Fabric
				)
			end
			bx(m, at * CFrame.new(0, top - 0.6, 0.12), Vector3.new(3.4, 0.2, 0.06), P.gold, M.Metal)
		end
		local e = at * CFrame.new(0, top - 3.4, 0.14)
		if emblem == "swords" then
			for _, s in { -1, 1 } do
				local b = e * CFrame.Angles(0, 0, s * 0.6)
				bx(m, b, Vector3.new(0.22, 3.4, 0.05), P.steel, M.Metal)
				bx(m, b * CFrame.new(0, -1.3, 0), Vector3.new(0.9, 0.18, 0.06), P.gold, M.Metal)
			end
		elseif emblem == "anvil" then
			bx(m, e * CFrame.new(0, 0.3, 0), Vector3.new(2, 0.5, 0.05), P.gold, M.Metal)
			bx(m, e * CFrame.new(0, -0.2, 0), Vector3.new(0.8, 0.6, 0.05), P.gold, M.Metal)
			bx(m, e * CFrame.new(0, -0.65, 0), Vector3.new(1.4, 0.3, 0.05), P.gold, M.Metal)
		else
			bx(m, e, Vector3.new(1.4, 1.4, 0.05), P.gold, M.Metal).CFrame = e * CFrame.Angles(0, 0, math.pi / 4)
			bx(m, e * CFrame.new(0, 0, 0.02), Vector3.new(0.8, 0.8, 0.05), P.cloth, M.Fabric).CFrame = e
				* CFrame.new(0, 0, 0.02)
				* CFrame.Angles(0, 0, math.pi / 4)
		end
	end)
end

-- the weapon kit (Weapons.luau) on racks and quench tubs; the block weapons stay as the fallback when it does not load.
-- at is the pommel (swords) or the haft's foot (axes), the blade or head points up
local Weapons: any = nil
local kitFailed = false
local SWORDS = { "WLongsword", "WFalchion", "WRuneBlade", "WScimitar" }
local AXES = { "WWarAxe", "WWarhammer" }
local TOOLS = { "WWarhammer", "WMace" }
local function kitWeapon(m: Model, at: CFrame, P: any, names: { string }, total: number): boolean
	if kitFailed then
		return false
	end
	if not Weapons then
		local ok, mod = pcall(function()
			local w = require(script.Parent.Weapons) :: any
			w.loadKit(false)
			return w
		end)
		if not ok then
			kitFailed = true
			return false
		end
		Weapons = mod
	end
	local faction = if P == PAL.Forge then "forge" elseif P == PAL.Elder then "elder" elseif P == PAL.Moon then "moon" else "aster"
	local p = at.Position
	local name = names[(math.floor(math.abs(p.X * 3.1 + p.Z * 7.7)) % #names) + 1]
	local d = Weapons.data(name)
	local lo, hi = math.huge, -math.huge
	for _, mesh in d.meshes do
		lo = math.min(lo, mesh[3] - mesh[6] / 2)
		hi = math.max(hi, mesh[3] + mesh[6] / 2)
	end
	local k = total / (hi - lo)
	local ok = pcall(Weapons.place, name, at * CFrame.new(0, -lo * k, 0), k, faction, m)
	return ok
end

local function sword(m: Model, at: CFrame, P: any, len: number)
	if kitWeapon(m, at, P, SWORDS, len + 1.16) then
		return
	end
	bx(m, at * CFrame.new(0, len / 2 + 1, 0), Vector3.new(0.4, len, 0.08), P.steel, M.Metal)
	bx(m, at * CFrame.new(0, 1, 0), Vector3.new(1.2, 0.2, 0.2), P.gold, M.Metal)
	bx(m, at * CFrame.new(0, 0.45, 0), Vector3.new(0.2, 0.9, 0.2), P.leather, M.Leather)
	ball(m, at * CFrame.new(0, 0, 0), 0.32, P.gold, M.Metal)
end

local function axe(m: Model, at: CFrame, P: any)
	if kitWeapon(m, at, P, AXES, 4.1) then
		return
	end
	bx(m, at * CFrame.new(0, 2, 0), Vector3.new(0.24, 4, 0.24), P.wood, M.Wood)
	wedge(
		m,
		at * CFrame.new(0.55, 3.5, 0) * CFrame.Angles(0, math.pi / 2, 0),
		Vector3.new(0.12, 1.4, 1.1),
		P.steel,
		M.Metal
	)
	bx(m, at * CFrame.new(0, 3.5, 0), Vector3.new(0.4, 0.7, 0.34), P.iron, M.Metal)
end

local function weaponRack(c: Ctx, wall: string, t: number, lenWanted: number)
	local P = c.pal
	local m: Model? = nil
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		m = placeWall(c, "WeaponRack", wall, t, 1.6, len, 1.6, 7, function(m, at)
			bx(m, at * CFrame.new(0, 3.4, -0.5), Vector3.new(len, 6.4, 0.3), P.wood, M.WoodPlanks, true)
			bx(m, at * CFrame.new(0, 0.6, 0), Vector3.new(len, 1.2, 1.4), P.basaltMid, M.Slate, true)
			bx(m, at * CFrame.new(0, 6.7, -0.3), Vector3.new(len + 0.4, 0.4, 0.9), P.iron, M.Metal)
			local n = math.floor(len / 1.3)
			for i = 1, n do
				local px = -len / 2 + (i - 0.5) * (len / n)
				if i % 3 == 0 then
					axe(m, at * CFrame.new(px, 1.2, -0.1), P)
				else
					sword(m, at * CFrame.new(px, 1.3, -0.1), P, 3.2 + (i % 2) * 0.8)
				end
			end
			bx(m, at * CFrame.new(0, 3.2, -0.25), Vector3.new(len, 0.2, 0.4), P.bronze, M.Metal)
		end)
		if m then
			break
		end
	end
end

-- Blender armour stand (art/forge_armour.py, asset 86181665577232): the base, post and torso blocks stay as invisible
-- colliders
local ARMOUR_KIT = 86181665577232
local function dressArmour(m: Model, at: CFrame, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(ARMOUR_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		StandBase = { Vector3.new(0, 0.2, 0), P.basalt, M.Slate },
		StandWood = { Vector3.new(0, 3.04, 0), P.wood, M.Wood },
		StandBronze = { Vector3.new(0, 5.065, 0), P.bronze, M.Metal },
		StandIron = { Vector3.new(0, 5.7662, 0), P.iron, M.Metal },
		StandGold = { Vector3.new(0, 4.32, 0.615), P.gold, M.Metal },
		StandHorn = { Vector3.new(0, 6.5296, 0), rgb(112, 98, 82), M.Slate },
		StandLeather = { Vector3.new(0, 3.04, 0), P.leather, M.Leather },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function armourStand(c: Ctx, x: number, z: number, yaw: number)
	local P = c.pal
	place(c, "ArmourStand", x, z, yaw, 2.6, 2.6, 6.5, function(m, at)
		cyl(m, at * CFrame.new(0, 0.2, 0), 2.2, 0.4, P.basalt, M.Slate, true)
		bx(m, at * CFrame.new(0, 2, 0), Vector3.new(0.4, 3.6, 0.4), P.wood, M.Wood, true)
		bx(m, at * CFrame.new(0, 4.3, 0), Vector3.new(2.2, 2.2, 1.2), P.bronze, M.Metal, true)
		bx(m, at * CFrame.new(0, 4.5, 0.62), Vector3.new(1.4, 1.4, 0.1), P.gold, M.Metal)
		for _, s in { -1, 1 } do
			local pad = at * CFrame.new(s * 1.25, 5.25, 0) * CFrame.Angles(0, 0, s * -0.35)
			bx(m, pad, Vector3.new(1.3, 0.35, 1.5), P.iron, M.Metal)
			bx(m, pad * CFrame.new(s * 0.1, -0.35, 0), Vector3.new(1.1, 0.3, 1.3), P.bronze, M.Metal)
		end
		bx(m, at * CFrame.new(0, 5.55, 0), Vector3.new(0.6, 0.3, 0.6), P.wood, M.Wood)
		cyl(m, at * CFrame.new(0, 6.15, 0), 1.2, 1, P.iron, M.Metal)
		cyl(m, at * CFrame.new(0, 6.7, 0), 1.3, 0.14, P.bronze, M.Metal)
		bx(m, at * CFrame.new(0, 6, 0.55), Vector3.new(0.2, 0.8, 0.12), P.iron, M.Metal)
		for _, s in { -1, 1 } do
			wedge(
				m,
				at * CFrame.new(s * 0.75, 7, 0) * CFrame.Angles(0, math.pi / 2, s * 0.5),
				Vector3.new(0.3, 1, 0.3),
				rgb(112, 98, 82),
				M.SmoothPlastic
			)
		end
		bx(m, at * CFrame.new(0, 3, 0.2), Vector3.new(2, 0.3, 1.2), P.leather, M.Leather)
		dressArmour(m, at, P)
	end)
end

-- Blender anvil (art/forge_anvil.py, asset 112623147029627): the stump and body blocks stay as invisible colliders
local ANVIL_KIT = 112623147029627
local function dressAnvil(m: Model, at: CFrame, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(ANVIL_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		AnvilWood = { Vector3.new(0, 1.495, 0), P.wood, M.Wood },
		AnvilIron = { Vector3.new(0.0575, 1.745, 0), P.iron, M.Metal },
		AnvilGlow = { Vector3.new(-0.225, 2.86, 0.12), P.glow, M.Neon },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function anvil(c: Ctx, x: number, z: number, yaw: number)
	local P = c.pal
	place(c, "Anvil", x, z, yaw, 3.4, 2.4, 3.4, function(m, at)
		cyl(m, at * CFrame.new(0, 0.9, 0), 2, 1.8, P.wood, M.Wood, true)
		bx(m, at * CFrame.new(0, 2.15, 0), Vector3.new(1, 0.7, 0.8), P.iron, M.Metal, true)
		bx(m, at * CFrame.new(0, 2.75, 0), Vector3.new(2.2, 0.6, 1), P.iron, M.Metal, true)
		wedge(
			m,
			at * CFrame.new(1.6, 2.8, 0) * CFrame.Angles(0, -math.pi / 2, 0),
			Vector3.new(0.8, 0.5, 1),
			P.iron,
			M.Metal
		)
		bx(m, at * CFrame.new(-0.4, 3.15, 0.1), Vector3.new(1.4, 0.2, 0.3), P.glow, M.Neon)
		bx(m, at * CFrame.new(0.4, 3.2, -0.25) * CFrame.Angles(0, 0.4, 0), Vector3.new(1.6, 0.18, 0.18), P.wood, M.Wood)
		bx(m, at * CFrame.new(1.1, 3.25, -0.5) * CFrame.Angles(0, 0.4, 0), Vector3.new(0.4, 0.4, 0.6), P.iron, M.Metal)
		dressAnvil(m, at, P)
	end)
end

-- Blender smithing hearth (art/forge_furnace.py, asset 81217010177307): the body block stays as an invisible collider,
-- the copper flue and the glow that carries the light stay, the other blocks go
local FURNACE_KIT = 81217010177307
local function dressFurnace(m: Model, at: CFrame, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(FURNACE_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			local flue = math.abs(d.Size.X - 2.6) < 0.01 and math.abs(d.Size.Z - 1.8) < 0.01
			local glow = d:FindFirstChildWhichIsA("Light") ~= nil
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			elseif not flue and not glow then
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		FurnaceStone = { Vector3.new(0, 2.155, -0.35), P.stone, M.Slate },
		FurnaceDark = { Vector3.new(0, 2.1247, -0.4), P.basalt, M.Slate },
		FurnaceEmber = { Vector3.new(0, 4.1, -0.3753), P.coal or P.ember, M.Neon },
		FurnaceHood = { Vector3.new(0, 6.9625, -1.09), P.iron, M.Metal },
		FurnaceWood = { Vector3.new(-4.9, 1.5278, 1), P.wood, M.Wood },
		FurnaceLeather = { Vector3.new(-4.9, 2.3, 0.35), P.leather, M.Leather },
		FurnaceBronze = { Vector3.new(-3.6, 2.3, -0.7), P.bronze, M.Metal },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			p.CastShadow = d.Name ~= "FurnaceEmber"
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function forgeFurnace(c: Ctx, wall: string, t: number)
	local P = c.pal
	local h = c.room.h
	placeWall(c, "Furnace", wall, t, 5, 10, 5, h, function(m, at)
		bx(m, at * CFrame.new(0, 2, -0.4), Vector3.new(8, 4, 4.2), P.stone, M.Slate, true)
		bx(m, at * CFrame.new(0, 4.05, -0.4), Vector3.new(8.3, 0.3, 4.5), P.basalt, M.Slate)
		bx(m, at * CFrame.new(0, 4.25, 0.2), Vector3.new(4, 0.3, 2), P.coal or P.ember, M.Neon)
		for i = 1, 6 do
			ball(
				m,
				at * CFrame.new(c.rng:NextNumber(-1.6, 1.6), 4.4, c.rng:NextNumber(-0.6, 0.9)),
				c.rng:NextNumber(0.5, 0.8),
				if i % 2 == 0 then P.ember else P.glow,
				M.Neon
			)
		end
		bx(m, at * CFrame.new(0, 7, -1.2), Vector3.new(6, 2.4, 2.6), P.iron, M.Metal)
		bx(m, at * CFrame.new(0, (8.2 + h) / 2, -1.6), Vector3.new(2.6, math.max(h - 8.2, 0.5), 1.8), P.copper, M.Metal)
		local glow = ball(m, at * CFrame.new(0, 5, 0.4), 0.6, P.glow, M.Neon)
		glow.Transparency = 0.6
		light(c, glow, P.glow, 18, 1.8)
		local bel = at * CFrame.new(-4.9, 0, 0.4)
		bx(m, bel * CFrame.new(0, 2.3, 0), Vector3.new(1.6, 0.9, 2.8), P.leather, M.Leather)
		wedge(m, bel * CFrame.new(0, 2.9, 0), Vector3.new(1.4, 0.6, 2.6), P.wood, M.Wood)
		bx(m, bel * CFrame.new(0, 1, 0), Vector3.new(0.4, 2, 0.4), P.wood, M.Wood)
		bx(m, bel * CFrame.new(0.8, 2.3, -1.1), Vector3.new(0.4, 0.4, 0.8), P.bronze, M.Metal)
		dressFurnace(m, at, P)
	end)
end

local function quench(c: Ctx, x: number, z: number, yaw: number)
	local P = c.pal
	place(c, "Quench", x, z, yaw, 4.4, 2.2, 2.6, function(m, at)
		bx(m, at * CFrame.new(0, 1.2, 0), Vector3.new(4.4, 2.4, 2.2), P.stone, M.Slate, true)
		local w = bx(m, at * CFrame.new(0, 2.3, 0), Vector3.new(3.8, 0.12, 1.6), Color3.fromRGB(40, 52, 58), M.Glass)
		w.Transparency = 0.2
		bx(m, at * CFrame.new(0, 2.45, 0), Vector3.new(4.6, 0.1, 0.2), P.iron, M.Metal)
		sword(m, at * CFrame.new(1, 2.4, 0.2) * CFrame.Angles(0, 0, -0.5), P, 2.6)
	end)
end

local function crates(c: Ctx, x: number, z: number, yaw: number, kind: string)
	local P = c.pal
	place(c, "Crates", x, z, yaw, 5, 5, 5, function(m, at)
		if kind == "Forge" then
			crate(m, at * CFrame.new(-1, 0, -0.8), 2.6, P.wood, P.iron, true)
			crate(m, at * CFrame.new(1.4, 0, 0.6), 2.2, P.woodLight, P.iron, true)
			crate(m, at * CFrame.new(-0.8, 2.6, -0.6) * CFrame.Angles(0, 0.3, 0), 1.9, P.woodLight, P.iron, false)
			for i = 0, 2 do
				bx(
					m,
					at * CFrame.new(1.4, 2.4 + i * 0.36, 0.6 + (i % 2) * 0.2),
					Vector3.new(1.4, 0.34, 0.6),
					if i == 1 then P.gold else P.steel,
					M.Metal
				)
			end
		else
			crate(m, at * CFrame.new(-1, 0, -0.8), 2.4, P.wood or P.timber, P.bark or P.timber, true)
			barrel(m, at * CFrame.new(1.4, 0, 0.8), 2, 2.8, P.woodDark or P.timberLight, P.gold or P.brass, true)
		end
	end)
end

local function barrels(c: Ctx, x: number, z: number, yaw: number)
	local P = c.pal
	place(c, "Barrels", x, z, yaw, 5, 3, 4, function(m, at)
		for i = -1, 1 do
			barrel(m, at * CFrame.new(i * 1.6, 0, 0), 1.6, 2.6 + (i % 2) * 0.4, P.wood, P.iron, true)
		end
	end)
end

local function forgeCounter(c: Ctx, wall: string, t: number, lenWanted: number, wares: string, menu: string?)
	local P = c.pal
	local depth = 6.4
	local m: Model? = nil
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		m = placeWall(c, "ShopCounter", wall, t, depth, len, depth, 8, function(m, at)
			local back = at * CFrame.new(0, 0, -depth / 2 + 0.8)
			bx(m, back * CFrame.new(0, 3.4, -0.4), Vector3.new(len, 6.8, 0.4), P.wood, M.WoodPlanks, true)
			for row = 1, 3 do
				bx(m, back * CFrame.new(0, row * 2, 0.1), Vector3.new(len, 0.2, 1.2), P.woodLight, M.Wood, true)
				local items = math.floor(len / 1.6)
				for i = 1, items do
					local px = -len / 2 + (i - 0.5) * (len / items)
					local seed = (row * 7 + i) % 4
					local base = back * CFrame.new(px, row * 2 + 0.1, 0.1)
					if
						wares == "ingots"
						and ware(m, "Ingot", base * CFrame.new(0, 0.2, 0), Vector3.one, if seed == 0 then P.gold elseif seed == 1 then P.copper else P.steel, M.Metal)
					then
						ware(m, "Ingot", base * CFrame.new(0, 0.565, 0) * CFrame.Angles(0, 0.12, 0), Vector3.one, if seed == 2 then P.gold else P.steel, M.Metal)
					elseif wares == "tools" and kitWeapon(m, base, P, TOOLS, 1.5) then
						continue
					elseif wares == "ingots" then
						bx(
							m,
							base * CFrame.new(0, 0.2, 0),
							Vector3.new(1, 0.36, 0.5),
							if seed == 0 then P.gold elseif seed == 1 then P.copper else P.steel,
							M.Metal
						)
						bx(
							m,
							base * CFrame.new(0, 0.55, 0),
							Vector3.new(1, 0.34, 0.5),
							if seed == 2 then P.gold else P.steel,
							M.Metal
						)
					elseif wares == "tools" then
						bx(m, base * CFrame.new(0, 0.6, 0), Vector3.new(0.2, 1.2, 0.2), P.wood, M.Wood)
						bx(m, base * CFrame.new(0, 1.2, 0), Vector3.new(0.8, 0.4, 0.4), P.iron, M.Metal)
					elseif wares == "mugs" then
						if seed == 3 then
							keg(
								m,
								base * CFrame.new(0, 0.6, 0) * CFrame.Angles(0, math.pi / 2, 0),
								1.1,
								1.1,
								P.wood,
								P.iron
							)
						else
							mug(m, base * CFrame.new(-0.3, 0, 0), P.wood, P.bronze)
							mug(m, base * CFrame.new(0.4, 0, 0), P.woodLight, P.bronze)
						end
					else
						book(m, base, if seed % 2 == 0 then P.cloth else P.leather, 1.2, 0.5)
						book(m, base * CFrame.new(0.55, 0, 0), P.leather, 1, 0.4)
					end
				end
			end
			local front = at * CFrame.new(0, 0, depth / 2 - 1.1)
			bx(m, front * CFrame.new(0, 1.7, 0), Vector3.new(len, 3.4, 2), P.wood, M.WoodPlanks, true)
			bx(m, front * CFrame.new(0, 3.55, 0), Vector3.new(len + 0.4, 0.3, 2.4), P.stoneLight, M.Slate, true)
			bx(m, front * CFrame.new(0, 1.7, 1.02), Vector3.new(len - 0.6, 0.3, 0.06), P.bronze, M.Metal)
			local sc = front * CFrame.new(-len / 2 + 1.6, 3.7, 0)
			bx(m, sc * CFrame.new(0, 0.9, 0), Vector3.new(0.2, 1.8, 0.2), P.bronze, M.Metal)
			bx(m, sc * CFrame.new(0, 1.8, 0), Vector3.new(2, 0.12, 0.12), P.bronze, M.Metal)
			for _, s in { -1, 1 } do
				cyl(m, sc * CFrame.new(s * 0.9, 1.1, 0), 0.8, 0.1, P.gold, M.Metal)
			end
			bx(m, front * CFrame.new(len / 4, 3.78, 0), Vector3.new(1.6, 0.16, 1.1), P.leather, M.Leather)
			bx(m, front * CFrame.new(len / 4, 3.87, 0), Vector3.new(1.4, 0.04, 1), rgb(206, 190, 160), M.SmoothPlastic)
		end)
		if m then
			break
		end
	end
	if m then
		local local0 = c.room.cf:ToObjectSpace(m:GetPivot())
		local keeper = local0 * CFrame.new(0, 0, -depth / 2 + 2.6)
		local face = local0 * CFrame.new(0, 0, 4)
		npcSpot(c, keeper.X, keeper.Z, face.X, face.Z, if wares == "mugs" then "Barkeep" else "Shopkeeper")
		if menu then
			counterMark(c, m:GetPivot() * CFrame.new(0, 3.8, depth / 2 - 1.1), menu)
		end
	end
end

local function feastTable(c: Ctx, x: number, z: number, yaw: number, len: number): Model?
	local P = c.pal
	return place(c, "FeastTable", x, z, yaw, len + 1, 11.6, 4, function(m, at)
		bx(m, at * CFrame.new(0, 3.05, 0), Vector3.new(len, 0.5, 3.4), P.wood, M.WoodPlanks, true)
		bx(m, at * CFrame.new(0, 2.75, 0), Vector3.new(len - 0.4, 0.16, 3.6), P.iron, M.Metal)
		for _, lx in { -len / 2 + 1, 0, len / 2 - 1 } do
			bx(m, at * CFrame.new(lx, 1.4, 0), Vector3.new(0.9, 2.8, 2.4), P.stone, M.Slate, true)
		end
		bx(m, at * CFrame.new(0, 3.32, 0), Vector3.new(len - 1, 0.04, 1.2), P.cloth, M.Fabric)
		for _, s in { -1, 1 } do
			local bench = at * CFrame.new(0, 0, s * 3.1)
			bx(m, bench * CFrame.new(0, 1.6, 0), Vector3.new(len, 0.4, 1.6), P.woodLight, M.WoodPlanks, true)
			for _, lx in { -len / 2 + 0.8, len / 2 - 0.8 } do
				bx(m, bench * CFrame.new(lx, 0.7, 0), Vector3.new(0.6, 1.4, 1.2), P.wood, M.Wood, true)
			end
			local n = math.floor(len / 3)
			for i = 1, n do
				local sx = -len / 2 + (i - 0.5) * (len / n)
				seat(c, m, bench * CFrame.new(sx, 1.8, 0) * CFrame.Angles(0, if s > 0 then 0 else math.pi, 0))
			end
		end
		for i = 1, math.floor(len / 2.5) do
			local px = -len / 2 + i * 2.5 - 1
			if c.rng:NextNumber() < 0.6 then
				mug(m, at * CFrame.new(px, 3.3, c.rng:NextNumber(-1.2, 1.2)), P.wood, P.bronze)
			end
		end
		for i, px in { -len / 4, len / 4 } do
			local plate = at * CFrame.new(px, 3.33, 0)
			cyl(m, plate * CFrame.new(0, 0.05, 0), 2, 0.1, P.bronze, M.Metal)
			if i == 1 then
				local roast = plate * CFrame.new(0, 0.45, 0) * CFrame.Angles(0, 0.4, 0)
				bx(m, roast, Vector3.new(1.4, 0.7, 0.9), rgb(120, 62, 34), M.SmoothPlastic)
				cylX(m, roast * CFrame.new(0.9, 0.1, 0), 0.24, 0.8, rgb(214, 200, 170), M.SmoothPlastic)
			else
				for k = 1, 3 do
					local loaf = plate * CFrame.new((k - 2) * 0.5, 0.25, (k % 2) * 0.3)
					bx(m, loaf, Vector3.new(0.5, 0.4, 0.9), rgb(168, 112, 58), M.SmoothPlastic)
				end
			end
		end
		dressFeast(m, at, len, P)
	end)
end

local function highTable(c: Ctx, lenWanted: number)
	local P = c.pal
	local depth = 7
	local m: Model? = nil
	local spot: CFrame? = nil
	for pass = 1, 6 do
		local len = lenWanted * ({ 1, 0.75, 0.55 })[(pass - 1) % 3 + 1]
		m = placeWall(c, "HighTable", "back", 0, depth, len + 2, depth, 9, function(m, at)
			bx(m, at * CFrame.new(0, 0.3, 0), Vector3.new(len + 2, 0.6, depth), P.basaltMid, M.Slate, true)
			bx(m, at * CFrame.new(0, 0.62, depth / 2 - 0.3), Vector3.new(len + 2, 0.06, 0.4), P.gold, M.Metal)
			local top = at * CFrame.new(0, 0.6, 1.2)
			bx(m, top * CFrame.new(0, 3.05, 0), Vector3.new(len, 0.5, 2.8), P.wood, M.WoodPlanks, true)
			bx(m, top * CFrame.new(0, 1.4, 0.9), Vector3.new(len, 2.8, 0.4), P.cloth, M.Fabric, true)
			bx(m, top * CFrame.new(0, 2.3, 1.12), Vector3.new(len, 0.2, 0.06), P.gold, M.Metal)
			local n = math.max(2, math.floor(len / 3.4))
			for i = 1, n do
				local sx = -len / 2 + (i - 0.5) * (len / n)
				local ch = at * CFrame.new(sx, 0.6, -1.6)
				local big = i == math.ceil(n / 2)
				bx(m, ch * CFrame.new(0, 1, 0), Vector3.new(2.2, 2, 2.2), P.wood, M.Wood, true)
				bx(
					m,
					ch * CFrame.new(0, if big then 3.8 else 3, -1),
					Vector3.new(2.2, if big then 5.6 else 4, 0.4),
					P.wood,
					M.Wood,
					true
				)
				bx(m, ch * CFrame.new(0, 2.05, 0), Vector3.new(2, 0.12, 2), P.cloth, M.Fabric)
				if big then
					wedge(m, ch * CFrame.new(0, 7, -1), Vector3.new(0.4, 0.8, 2.2), P.gold, M.Metal)
					for _, s in { -1, 1 } do
						wedge(
							m,
							ch * CFrame.new(s * 1.2, 6.5, -1) * CFrame.Angles(0, 0, s * 0.5),
							Vector3.new(0.3, 1.4, 0.4),
							rgb(112, 98, 82),
							M.SmoothPlastic
						)
					end
				end
				seat(c, m, ch * CFrame.new(0, 2.1, 0) * CFrame.Angles(0, math.pi, 0), 7.5)
			end
			dressHighTable(m, at, len, P)
			spot = at
		end, pass <= 3)
		if m then
			break
		end
	end
	-- a tight warm light over the high table, burning only while the camera is in the hall
	if m and spot then
		fillLight(c, holder(c, "HighTableLight", spot * CFrame.new(0, 6.5, 0.8)), P.light, 10, 0.7)
	end
end

-- Blender map table (art/forge_maptable.py, asset 91812168678683): the top and pedestal blocks stay as invisible
-- colliders, the loose markers and candle are replaced by the mesh set
local MAPTABLE_KIT = 91812168678683
local function dressMapTable(m: Model, at: CFrame, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(MAPTABLE_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		MapTop = { Vector3.new(0, 3.3, 0), P.wood, M.WoodPlanks },
		MapBase = { Vector3.new(0, 1.55, 0), P.stone, M.Slate },
		MapParch = { Vector3.new(0, 3.58, 0), rgb(196, 176, 136), M.Fabric },
		MapCloth = { Vector3.new(0.1, 3.825, 0.0289), P.cloth, M.SmoothPlastic },
		MapGold = { Vector3.new(0.0692, 3.83, 0.35), P.gold, M.Metal },
		MapBasalt = { Vector3.new(0.14, 3.71, 0.1449), P.basalt, M.Slate },
		MapWax = { Vector3.new(2.32, 4.25, 1.4), rgb(220, 210, 190), M.SmoothPlastic },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function mapTable(c: Ctx, x: number, z: number, yaw: number): Model?
	local P = c.pal
	return place(c, "MapTable", x, z, yaw, 6, 4.4, 4, function(m, at)
		bx(m, at * CFrame.new(0, 3.3, 0), Vector3.new(5.6, 0.4, 4), P.wood, M.WoodPlanks, true)
		bx(m, at * CFrame.new(0, 1.55, 0), Vector3.new(4, 3.1, 2.4), P.stone, M.Slate, true)
		bx(m, at * CFrame.new(0, 3.53, 0), Vector3.new(4.8, 0.04, 3.2), rgb(196, 176, 136), M.Fabric)
		for i = 1, 5 do
			bx(
				m,
				at * CFrame.new(c.rng:NextNumber(-2, 2), 3.58, c.rng:NextNumber(-1.3, 1.3)),
				Vector3.new(0.3, 0.06, 0.3),
				if i % 2 == 0 then P.cloth else P.gold,
				M.SmoothPlastic
			)
		end
		cyl(m, at * CFrame.new(2.2, 3.7, 1.4), 0.5, 0.4, P.basalt, M.Slate)
		bx(
			m,
			at * CFrame.new(2.2, 4.2, 1.4) * CFrame.Angles(0, 0, 0.3),
			Vector3.new(0.08, 1, 0.08),
			rgb(220, 210, 190),
			M.SmoothPlastic
		)
		dressMapTable(m, at, P)
	end)
end

-- Blender round shield (art/forge_shield.py, asset 100646390842013); false when the kit does not load
local SHIELD_KIT = 100646390842013
local shieldKit: { [string]: MeshPart }? = nil
local function shieldMesh(m: Model, at: CFrame, face: Color3, P: any): boolean
	if not shieldKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(SHIELD_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		shieldKit = found
	end
	local kit = shieldKit :: { [string]: MeshPart }
	if not kit.ShieldFace then
		return false
	end
	for _, spec in {
		{ "ShieldFace", Vector3.new(0, 0, 0.025), face, M.Metal },
		{ "ShieldRim", Vector3.new(0, 0, 0.034), P.iron, M.Metal },
		{ "ShieldBoss", Vector3.new(0, -0.01, 0.2946), P.gold, M.Metal },
	} do
		local src = kit[spec[1] :: string]
		if src then
			local p = src:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = spec[3] :: Color3
			p.Material = spec[4] :: Enum.Material
			p.CFrame = at * CFrame.new(spec[2] :: Vector3)
			p.Parent = m
		end
	end
	return true
end

local function shieldWall(c: Ctx, wall: string, t: number, n: number)
	local P = c.pal
	local x, z, yaw = wallAt(c.room, wall, t, 0.5)
	hang(c, "ShieldWall", x, z, yaw, 6.5, function(m, at)
		for i = 1, n do
			local sx = (i - (n + 1) / 2) * 3.4
			local s = at * CFrame.new(sx, 0, 0.1)
			if shieldMesh(m, s, if i % 2 == 0 then P.cloth else P.bronze, P) then
				continue
			end
			cyl(m, s * CFrame.Angles(math.pi / 2, 0, 0), 2.6, 0.3, if i % 2 == 0 then P.cloth else P.bronze, M.Metal)
			cyl(m, s * CFrame.new(0, 0, 0.18) * CFrame.Angles(math.pi / 2, 0, 0), 0.8, 0.2, P.gold, M.Metal)
			cyl(m, s * CFrame.Angles(math.pi / 2, 0, 0), 2.8, 0.2, P.iron, M.Metal)
		end
	end)
end

-- Blender wall bench (art/forge_wallbench.py, asset 122445766349341), authored at length 6 and stretched to len: the
-- stone and seat slabs stay as invisible colliders, the cushion and back slabs go
local WALLBENCH_KIT = 122445766349341
local function dressWallBench(m: Model, at: CFrame, len: number, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(WALLBENCH_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") and not d:IsA("Seat") then
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		BenchBase = { Vector3.new(0, 0.78, 0.1), P.stone, M.Slate },
		BenchSeat = { Vector3.new(0, 1.68, 0.345), P.wood, M.WoodPlanks },
		BenchCushion = { Vector3.new(0, 1.905, 0.2), P.leather, M.Leather },
		BenchBack = { Vector3.new(0, 3.245, -1.03), P.wood, M.WoodPlanks },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Size = d.Size * Vector3.new(len / 6, 1, 1)
			p.Color = l[2]
			p.Material = l[3]
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function forgeBench(c: Ctx, wall: string, t: number, lenWanted: number): Model?
	local P = c.pal
	local depth = 2.6
	local m: Model? = nil
	for _, k in { 1, 0.7 } do
		local len = lenWanted * k
		m = placeWall(c, "WallBench", wall, t, depth, len, depth, 5, function(m, at)
			bx(m, at * CFrame.new(0, 0.8, 0.1), Vector3.new(len, 1.6, 2.2), P.stone, M.Slate, true)
			bx(m, at * CFrame.new(0, 1.7, 0.15), Vector3.new(len + 0.2, 0.25, 2.4), P.wood, M.WoodPlanks, true)
			bx(m, at * CFrame.new(0, 1.86, 0.2), Vector3.new(len - 0.4, 0.1, 1.8), P.leather, M.Leather)
			bx(m, at * CFrame.new(0, 3.2, -1.1), Vector3.new(len, 2.6, 0.3), P.wood, M.WoodPlanks)
			local n = math.max(1, math.floor(len / 2.6))
			for i = 1, n do
				seat(c, m, at * CFrame.new(-len / 2 + (i - 0.5) * (len / n), 1.9, 0.2) * CFrame.Angles(0, math.pi, 0))
			end
			dressWallBench(m, at, len, P)
			if c.rng:NextNumber() < 0.6 then
				mug(m, at * CFrame.new(len / 2 - 0.5, 1.83, -0.4), P.wood, P.bronze)
			end
		end)
		if m then
			break
		end
	end
	return m
end

-- Blender bunk (art/forge_bunk.py, asset 105602869969529): the colliding posts and frames stay as invisible colliders,
-- the seat stays, the other blocks go
local BUNK_KIT = 105602869969529
local function dressBunk(m: Model, at: CFrame, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(BUNK_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") and not d:IsA("Seat") then
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		BunkWood = { Vector3.new(0.075, 4.06, 0.3378), P.wood, M.Wood },
		BunkMattress = { Vector3.new(0, 3.85, 0), rgb(150, 132, 108), M.Fabric },
		BunkPillow = { Vector3.new(-2.6, 4.26, 0), rgb(206, 190, 160), M.Fabric },
		BunkBlanketLow = { Vector3.new(0.8, 2.19, 0.02), P.cloth, M.Fabric },
		BunkBlanketHigh = { Vector3.new(0.8, 6.19, 0.02), P.leather, M.Fabric },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function bunk(c: Ctx, wall: string, t: number): Model?
	local P = c.pal
	return placeWall(c, "Bunk", wall, t, 4, 7.4, 4, 9, function(m, at)
		for _, s in { -1, 1 } do
			for _, e in { -1, 1 } do
				bx(m, at * CFrame.new(s * 3.4, 4, e * 1.6), Vector3.new(0.5, 8, 0.5), P.wood, M.Wood, true)
			end
		end
		for tier = 0, 1 do
			local y = 1.4 + tier * 4
			bx(m, at * CFrame.new(0, y, 0), Vector3.new(7.2, 0.5, 3.6), P.wood, M.WoodPlanks, true)
			bx(m, at * CFrame.new(0, y + 0.5, 0), Vector3.new(6.6, 0.5, 3.2), rgb(150, 132, 108), M.Fabric)
			bx(m, at * CFrame.new(-2.6, y + 0.9, 0), Vector3.new(1.2, 0.4, 2.4), rgb(206, 190, 160), M.Fabric)
			bx(
				m,
				at * CFrame.new(0.8, y + 0.8, 0.1),
				Vector3.new(4.6, 0.25, 3.3),
				if tier == 0 then P.cloth else P.leather,
				M.Fabric
			)
		end
		bx(m, at * CFrame.new(3.4, 4, 1.9) * CFrame.Angles(0.15, 0, 0), Vector3.new(0.3, 8, 0.3), P.wood, M.Wood)
		for k = 1, 4 do
			bx(m, at * CFrame.new(3.4, k * 1.7, 2.05), Vector3.new(0.7, 0.2, 0.2), P.wood, M.Wood)
		end
		seat(c, m, at * CFrame.new(0.8, 2.05, 1.1) * CFrame.Angles(0, math.pi, 0))
		dressBunk(m, at, P)
	end)
end

local function kegStack(m: Model, at: CFrame, P: any)
	bx(m, at * CFrame.new(0, 0.3, 0), Vector3.new(6.4, 0.6, 2.6), P.wood, M.WoodPlanks, true)
	for i = -1, 1 do
		keg(
			m,
			at * CFrame.new(i * 2.1, 1.65, 0) * CFrame.Angles(0, math.pi / 2, 0),
			2.4,
			2.1,
			P.wood,
			P.iron,
			if i == 0 then P.bronze else nil
		)
	end
	for i = -1, 1, 2 do
		keg(m, at * CFrame.new(i * 1.05, 3.55, 0) * CFrame.Angles(0, math.pi / 2, 0), 2.4, 2.1, P.woodLight, P.iron)
	end
	bx(m, at * CFrame.new(0, 2.4, 1.3), Vector3.new(6.4, 3.6, 0.1), P.wood, M.WoodPlanks, true).Transparency = 1
end

-- Blender beast skull (art/forge_trophy.py, asset 83841346404737); the block skull is the fallback
local TROPHY_KIT = 83841346404737
local trophyKit: { [string]: MeshPart }? = nil
local function trophyMesh(m: Model, at: CFrame, P: any): boolean
	if not trophyKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(TROPHY_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		trophyKit = found
	end
	local kit = trophyKit :: { [string]: MeshPart }
	if not kit.TrophyBone then
		return false
	end
	for _, spec in {
		{ "TrophyPlaque", Vector3.new(0, -0.0159, 0.1), P.wood, M.Wood },
		{ "TrophyIron", Vector3.new(0.0101, 0.098, 0.24), P.iron, M.Metal },
		{ "TrophyBone", Vector3.new(0, -0.1917, 0.7457), rgb(196, 184, 160), M.Marble },
		{ "TrophyHorn", Vector3.new(0, 0.3504, 0.9077), rgb(112, 98, 82), M.Slate },
		{ "TrophyEyes", Vector3.new(0, 0.13, 1.02), P.ember, M.Neon },
	} do
		local src = kit[spec[1] :: string]
		if src then
			local p = src:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = spec[3] :: Color3
			p.Material = spec[4] :: Enum.Material
			p.CFrame = at * CFrame.new(spec[2] :: Vector3)
			p.Parent = m
		end
	end
	return true
end

local function trophy(m: Model, at: CFrame, P: any)
	if trophyMesh(m, at, P) then
		return
	end
	bx(m, at * CFrame.new(0, 0, 0.1), Vector3.new(2.4, 2.8, 0.25), P.wood, M.Wood)
	bx(m, at * CFrame.new(0, -0.1, 0.6), Vector3.new(1.4, 1.6, 1), rgb(196, 184, 160), M.SmoothPlastic)
	bx(m, at * CFrame.new(0, -0.9, 0.9), Vector3.new(0.9, 0.7, 0.8), rgb(196, 184, 160), M.SmoothPlastic)
	for _, s in { -1, 1 } do
		wedge(
			m,
			at * CFrame.new(s * 1.2, 0.8, 0.7) * CFrame.Angles(0, s * math.pi / 2, s * -0.7),
			Vector3.new(0.4, 2.2, 0.5),
			rgb(112, 98, 82),
			M.SmoothPlastic
		)
		ball(m, at * CFrame.new(s * 0.4, 0.1, 1.1), 0.3, P.ember, M.Neon)
	end
end

local function runeShelf(c: Ctx, wall: string, t: number, lenWanted: number): Model?
	local P = c.pal
	local m: Model? = nil
	for _, k in { 1, 0.7 } do
		local len = lenWanted * k
		m = placeWall(c, "RuneShelf", wall, t, 2.2, len, 2.2, 9, function(m, at)
			bx(m, at * CFrame.new(0, 4.2, -0.9), Vector3.new(len, 8.4, 0.3), P.basaltMid, M.Slate, true)
			for _, s in { -1, 1 } do
				bx(m, at * CFrame.new(s * (len / 2 - 0.3), 4.2, 0), Vector3.new(0.6, 8.4, 2), P.stone, M.Slate, true)
			end
			for row = 0, 3 do
				local y = 0.4 + row * 2
				bx(m, at * CFrame.new(0, y, 0), Vector3.new(len, 0.3, 2), P.wood, M.Wood, true)
				local x0 = -len / 2 + 0.8
				while x0 < len / 2 - 0.9 do
					local w = c.rng:NextNumber(0.3, 0.55)
					local hh = c.rng:NextNumber(1, 1.5)
					local kk = c.rng:NextInteger(1, 5)
					if kk == 5 then
						bx(m, at * CFrame.new(x0 + 0.4, y + 0.6, 0), Vector3.new(0.9, 0.9, 0.9), P.stoneLight, M.Slate)
						bx(m, at * CFrame.new(x0 + 0.4, y + 0.6, 0.46), Vector3.new(0.5, 0.5, 0.04), P.rune, M.Neon)
						x0 += 1
					else
						book(
							m,
							at * CFrame.new(x0, y + 0.15, 0.1),
							if kk == 1
								then P.cloth
								elseif kk == 2 then P.leather
								elseif kk == 3 then P.bronze
								else P.basaltMid,
							hh,
							w
						)
						x0 += w + 0.04
					end
				end
			end
			bx(m, at * CFrame.new(0, 8.5, 0.1), Vector3.new(len + 0.4, 0.4, 2.3), P.stone, M.Slate)
			bx(m, at * CFrame.new(0, 8.2, 1.15), Vector3.new(len - 1, 0.12, 0.06), P.rune, M.Neon)
		end)
		if m then
			break
		end
	end
	return m
end

-- Blender rune lectern (art/forge_lectern.py, asset 112989447749759): the foot and column blocks stay as invisible
-- colliders, the glow orb stays, the other blocks go
local LECTERN_KIT = 112989447749759
local function dressLectern(m: Model, at: CFrame, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(LECTERN_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			elseif not (d:IsA("Part") and d.Shape == Enum.PartType.Ball) then
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		LecternFoot = { Vector3.new(0, 1.475, 0), P.basalt, M.Slate },
		LecternColumn = { Vector3.new(0, 2.025, 0), P.stone, M.Slate },
		LecternDesk = { Vector3.new(0, 3.4574, 0.0959), P.wood, M.Wood },
		LecternPages = { Vector3.new(0, 3.9084, 0.2114), rgb(206, 190, 160), M.SmoothPlastic },
		LecternRune = { Vector3.new(-0.0301, 4.0788, 0.27), P.rune, M.Neon },
		LecternPost = { Vector3.new(0, 4.01, -0.9), P.bronze, M.Metal },
		LecternRing = { Vector3.new(0, 5.4, -0.9), P.gold, M.Metal },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function lectern(c: Ctx, x: number, z: number, yaw: number): Model?
	local P = c.pal
	return place(c, "Lectern", x, z, yaw, 3, 3, 5, function(m, at)
		cyl(m, at * CFrame.new(0, 0.3, 0), 2.4, 0.6, P.basalt, M.Slate, true)
		bx(m, at * CFrame.new(0, 2, 0), Vector3.new(0.9, 3, 0.9), P.stone, M.Slate, true)
		bx(m, at * CFrame.new(0, 3.7, 0.1) * CFrame.Angles(-0.35, 0, 0), Vector3.new(2.4, 0.3, 1.8), P.wood, M.Wood)
		bx(
			m,
			at * CFrame.new(0, 3.9, 0.15) * CFrame.Angles(-0.35, 0, 0),
			Vector3.new(2, 0.1, 1.4),
			rgb(206, 190, 160),
			M.SmoothPlastic
		)
		bx(m, at * CFrame.new(0, 3.96, 0.15) * CFrame.Angles(-0.35, 0, 0), Vector3.new(0.6, 0.02, 0.6), P.rune, M.Neon)
		local orb = at * CFrame.new(0, 5.4, -0.9)
		bx(m, orb * CFrame.new(0, -0.9, 0), Vector3.new(0.2, 1.4, 0.2), P.bronze, M.Metal)
		local glow = ball(m, orb, 0.9, P.rune, M.Neon)
		glow.Transparency = 0.25
		light(c, glow, rgb(255, 176, 120), 20, 1.3)
		cyl(m, orb * CFrame.Angles(0, 0, math.pi / 2), 1.3, 0.1, P.gold, M.Metal)
		dressLectern(m, at, P)
	end)
end

-- Blender copper vat (art/forge_brewvat.py, asset 122421745363545): the plinth and kettle blocks stay as invisible
-- colliders, the flue and the fire glow stay, the other blocks go
local BREWVAT_KIT = 122421745363545
local function dressBrewVat(m: Model, at: CFrame, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(BREWVAT_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			local flue = math.abs(d.Size.Y - 1) < 0.01 and math.abs(d.Size.Z - 1) < 0.01 and at:PointToObjectSpace(d.Position).Y > 8.8
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			elseif not flue and d.Material ~= M.Neon then
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		VatBase = { Vector3.new(0, 0.5, 0), P.basalt, M.Slate },
		VatCopper = { Vector3.new(0, 5.05, 0), P.copper, M.Metal },
		VatBronze = { Vector3.new(0, 4.775, 0.115), P.bronze, M.Metal },
		VatIron = { Vector3.new(0, 2, 2.94), P.iron, M.Metal },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function brewVat(c: Ctx, wall: string, t: number): Model?
	local P = c.pal
	local h = c.room.h
	return placeWall(c, "BrewVat", wall, t, 7, 7, 7, h, function(m, at)
		cyl(m, at * CFrame.new(0, 0.5, 0), 6.6, 1, P.basalt, M.Slate, true)
		cyl(m, at * CFrame.new(0, 3.6, 0), 5.6, 5.4, P.copper, M.Metal, true)
		ball(m, at * CFrame.new(0, 6.2, 0), 5.6, P.copper, M.Metal)
		for _, y in { 1.6, 3.6, 5.6 } do
			cyl(m, at * CFrame.new(0, y, 0), 5.8, 0.25, P.bronze, M.Metal)
		end
		cyl(m, at * CFrame.new(0, (9 + h) / 2, 0), 1, math.max(h - 9, 0.5), P.copper, M.Metal)
		cyl(m, at * CFrame.new(0, 8.6, 0), 1.6, 0.5, P.bronze, M.Metal)
		bx(m, at * CFrame.new(0, 2, 2.9), Vector3.new(1.4, 1.4, 0.4), P.iron, M.Metal)
		local fire = bx(m, at * CFrame.new(0, 2, 3.1), Vector3.new(0.6, 0.6, 0.2), P.glow, M.Neon)
		if c.lights == 0 then
			light(c, fire, P.glow, 22, 1.5)
		end
		bx(m, at * CFrame.new(2.3, 1.2, 2.2), Vector3.new(0.3, 0.3, 1.4), P.bronze, M.Metal)
		for i = 1, 6 do
			local a = i / 6 * math.pi * 2
			bx(
				m,
				at * CFrame.Angles(0, a, 0) * CFrame.new(0, 3.6, -2.85),
				Vector3.new(0.25, 5.2, 0.12),
				P.bronze,
				M.Metal
			)
		end
		dressBrewVat(m, at, P)
	end)
end

-- Blender mash tun (art/forge_mashtun.py, asset 107065674747682): the tun block stays as an invisible collider
local MASHTUN_KIT = 107065674747682
local function dressMashTun(m: Model, at: CFrame, P: any)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(MASHTUN_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if d.CanCollide then
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		TunWood = { Vector3.new(0, 1.65, 0), P.wood, M.Wood },
		TunIron = { Vector3.new(0, 1.6, 0), P.iron, M.Metal },
		TunMash = { Vector3.new(0, 3.06, 0), P.ale, M.SmoothPlastic },
		TunPaddle = { Vector3.new(-0.7421, 3.3496, 1.1229), P.woodLight, M.Wood },
		TunSacks = { Vector3.new(-2.1485, 0.6966, 2.2569), rgb(150, 130, 96), M.Fabric },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			p.CFrame = at * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function mashTun(c: Ctx, x: number, z: number): Model?
	local P = c.pal
	return place(c, "MashTun", x, z, 0, 5, 5, 4, function(m, at)
		cyl(m, at * CFrame.new(0, 1.6, 0), 4.4, 3.2, P.wood, M.Wood, true)
		for _, y in { 0.5, 1.6, 2.7 } do
			cyl(m, at * CFrame.new(0, y, 0), 4.6, 0.22, P.iron, M.Metal)
		end
		cyl(m, at * CFrame.new(0, 3.1, 0), 3.8, 0.1, P.ale, M.SmoothPlastic)
		bx(
			m,
			at * CFrame.new(0.8, 3.6, 0.4) * CFrame.Angles(0, 0.5, 0.5),
			Vector3.new(0.25, 3.6, 0.25),
			P.woodLight,
			M.Wood
		)
		for i = 1, 3 do
			local sack = at * CFrame.new(-2.4 + i * 0.1, 0.7, 2.6 - i * 0.2) * CFrame.Angles(0, i, 0)
			bx(m, sack, Vector3.new(1.4, 1.4, 1), rgb(150, 130, 96), M.Fabric)
		end
		dressMashTun(m, at, P)
	end)
end

-- loose dressing along the walls until the room reads lived in; every item still has to find free floor
local function forgeDressing(c: Ctx, kinds: { string }, n: number)
	local r = c.room
	local P = c.pal
	local placed = 0
	for _ = 1, n * 6 do
		if placed >= n then
			break
		end
		local wl = ({ "left", "right", "back" })[c.rng:NextInteger(1, 3)]
		local L = wallLen(r, wl)
		local kind = kinds[c.rng:NextInteger(1, #kinds)]
		local t = c.rng:NextNumber(-L / 2 + 3, L / 2 - 3)
		local ok: Model? = nil
		if kind == "barrels" then
			local x, z, yaw = wallAt(r, wl, t, 3)
			ok = place(c, "Barrels", x, z, yaw, 5, 3, 4, function(m, at)
				for i = -1, 1 do
					barrel(m, at * CFrame.new(i * 1.6, 0, 0), 1.6, 2.6 + (i % 2) * 0.4, P.wood, P.iron, true)
				end
			end)
		elseif kind == "kegs" then
			local x, z, yaw = wallAt(r, wl, t, 2.8)
			ok = place(c, "KegStack", x, z, yaw, 6.6, 2.8, 5, function(m, at)
				kegStack(m, at, P)
			end)
		elseif kind == "crates" then
			local x, z, yaw = wallAt(r, wl, t, 5)
			ok = place(c, "Crates", x, z, yaw, 5, 5, 5, function(m, at)
				crate(m, at * CFrame.new(-1, 0, -0.8), 2.6, P.wood, P.iron, true)
				crate(m, at * CFrame.new(1.4, 0, 0.6), 2.2, P.woodLight, P.iron, true)
				crate(m, at * CFrame.new(-0.8, 2.6, -0.6) * CFrame.Angles(0, 0.3, 0), 1.9, P.woodLight, P.iron, false)
			end)
		elseif kind == "bench" then
			ok = forgeBench(c, wl, t, 5)
		elseif kind == "rack" then
			local x, z, yaw = wallAt(r, wl, t, 1.6)
			ok = place(c, "WeaponRack", x, z, yaw, 5, 1.6, 7, function(m, at)
				bx(m, at * CFrame.new(0, 3.4, -0.5), Vector3.new(5, 6.4, 0.3), P.wood, M.WoodPlanks, true)
				bx(m, at * CFrame.new(0, 0.6, 0), Vector3.new(5, 1.2, 1.4), P.basaltMid, M.Slate, true)
				for i = 1, 3 do
					sword(m, at * CFrame.new(-2.5 + (i - 0.5) * (5 / 3), 1.3, -0.1), P, 3.4)
				end
			end)
		end
		if ok then
			placed += 1
			local x, z, yaw = wallAt(r, wl, t, 0.3)
			local spot = r.cf:PointToWorldSpace(Vector3.new(x, 0, z))
			local crowded = false
			for _, h in c.props:GetChildren() do
				if h.Name == "Banner" or h.Name == "Trophy" or h.Name == "ShieldWall" then
					local p = (h :: Model):GetPivot().Position
					if Vector3.new(p.X - spot.X, 0, p.Z - spot.Z).Magnitude < 5 then
						crowded = true
					end
				end
			end
			if not crowded and c.rng:NextNumber() < 0.35 then
				hang(c, "Trophy", x, z, yaw, math.min(r.h - 3, 9), function(m, at)
					trophy(m, at, P)
				end)
			end
		end
	end
end

-- Elderwood (living wood, moss, gold and lantern-light) ------------------------------------------------------------

local function cushion(c: Ctx, m: Model, at: CFrame, color: Color3, h: number)
	local P = c.pal
	cyl(m, at * CFrame.new(0, h / 2, 0), 1.7, h, P.woodDark or P.timber, M.Wood, true)
	cyl(m, at * CFrame.new(0, h + 0.2, 0), 1.9, 0.45, color, M.Fabric)
	seat(c, m, at * CFrame.new(0, h + 0.3, 0))
end

local function elderTable(c: Ctx, x: number, z: number, seats: number, small: boolean?): Model?
	local P = c.pal
	local r = if small then 1.7 else c.rng:NextNumber(2, 2.6)
	local reach = r + 2.2
	if small then
		seats = math.min(seats, 3)
	end
	return place(c, "Table", x, z, 0, reach * 2, reach * 2, 4, function(m, at)
		cyl(m, at * CFrame.new(0, 2.85, 0), r * 2, 0.5, P.wood, M.Wood, true)
		cyl(m, at * CFrame.new(0, 2.85, 0), r * 2 - 0.6, 0.52, P.wood:Lerp(P.woodDark, 0.3), M.Wood)
		cyl(m, at * CFrame.new(0, 1.3, 0), 1.2, 2.6, P.bark, M.Wood, true)
		for i = 1, 3 do
			local a = i / 3 * math.pi * 2
			local root = at * CFrame.Angles(0, a, 0) * CFrame.new(0, 0.5, -1.1) * CFrame.Angles(0.6, 0, 0)
			bx(m, root, Vector3.new(0.6, 1.6, 0.6), P.bark, M.Wood)
		end
		local moss = cyl(m, at * CFrame.new(0, 0.12, 0), 2.6, 0.24, P.moss, M.Grass)
		moss.CastShadow = false
		for i = 1, seats do
			local a = (i / seats) * math.pi * 2 + c.rng:NextNumber(-0.2, 0.2)
			local sat = at * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -(r + 1.3)) * CFrame.Angles(0, math.pi, 0)
			cushion(c, m, sat, if i % 2 == 0 then P.moss else P.linen, 1.2)
		end
		local tea = at * CFrame.new(0, 3.1, 0)
		ball(m, tea * CFrame.new(0, 0.5, 0), 1.1, P.stone, M.SmoothPlastic)
		bx(
			m,
			tea * CFrame.new(0.65, 0.55, 0) * CFrame.Angles(0, 0, -0.7),
			Vector3.new(0.5, 0.16, 0.16),
			P.stone,
			M.SmoothPlastic
		)
		ball(m, tea * CFrame.new(0, 1.05, 0), 0.3, P.gold, M.Metal)
		for i = 1, 3 do
			local a = i / 3 * math.pi * 2 + 0.5
			cyl(
				m,
				tea * CFrame.new(math.cos(a) * r * 0.6, 0.2, math.sin(a) * r * 0.6),
				0.45,
				0.4,
				P.linen,
				M.SmoothPlastic
			)
		end
	end)
end

local function elderLantern(c: Ctx, x: number, z: number, lit: boolean)
	local P = c.pal
	local y = math.max(9.5, c.room.h - 3.5)
	hang(c, "Lantern", x, z, 0, y, function(m, at)
		local drop = c.room.h - y
		bx(m, at * CFrame.new(0, drop / 2 + 0.8, 0), Vector3.new(0.12, drop - 1.6, 0.12), P.bark, M.Wood)
		-- a small warm core inside a linen shade: a soft glow, never a glaring orb under the ceiling
		local g = ball(m, at, 0.6, P.glow, M.Neon)
		g.Transparency = 0.35
		local shade = ball(m, at, 1.3, P.linen, M.SmoothPlastic)
		shade.Transparency = 0.55
		shade.CastShadow = false
		for i = 1, 4 do
			local a = i / 4 * math.pi
			bx(m, at * CFrame.Angles(0, a, 0), Vector3.new(0.1, 1.7, 1.5), P.gold, M.Metal).Transparency = 0.7
		end
		cyl(m, at * CFrame.new(0, 0.85, 0), 1, 0.3, P.gold, M.Metal)
		wedge(m, at * CFrame.new(0, 1.2, 0), Vector3.new(0.8, 0.5, 0.8), P.leaf, M.Grass)
		if lit then
			-- a fill: it burns only while the camera is inside this house, so it never spills into the street
			fillLight(c, g, P.light, 12, 0.6)
		end
	end)
end

local function elderCounter(c: Ctx, wall: string, t: number, lenWanted: number, wares: string, menu: string?)
	local P = c.pal
	local depth = 6.6
	local m: Model? = nil
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		m = placeWall(c, "Counter", wall, t, depth, len, depth, 8, function(m, at)
			local back = at * CFrame.new(0, 0, -depth / 2 + 0.8)
			bx(m, back * CFrame.new(0, 3.5, -0.45), Vector3.new(len, 7, 0.3), P.woodDark, M.WoodPlanks, true)
			for row = 1, 3 do
				local shelf = back * CFrame.new(0, row * 2.05, 0)
				bx(m, shelf, Vector3.new(len, 0.22, 1.3), P.wood, M.Wood, true)
				bx(m, shelf * CFrame.new(0, -0.18, 0.6), Vector3.new(len, 0.14, 0.12), P.gold, M.Metal)
				local items = math.floor(len / 1.1)
				for i = 1, items do
					local px = -len / 2 + (i - 0.5) * (len / items)
					local k = (row * 5 + i) % 5
					local base = shelf * CFrame.new(px, 0.11, 0.1)
					if wares == "tea" then
						if k < 3 then
							cyl(
								m,
								base * CFrame.new(0, 0.5, 0),
								0.8,
								1,
								if k == 0 then P.amber elseif k == 1 then P.linen else P.stone,
								M.SmoothPlastic
							)
							cyl(m, base * CFrame.new(0, 1.05, 0), 0.6, 0.1, P.gold, M.Metal)
						elseif k == 3 then
							ball(m, base * CFrame.new(0, 0.45, 0), 0.9, P.stone, M.SmoothPlastic)
						end
					else
						local g = cyl(
							m,
							base * CFrame.new(0, 0.55, 0),
							0.7,
							1.1,
							if k % 2 == 0 then P.glass else P.amber,
							M.Glass
						)
						g.Transparency = 0.25
						cyl(m, base * CFrame.new(0, 1.15, 0), 0.5, 0.16, P.woodDark, M.Wood)
						if k == 4 then
							ball(m, base * CFrame.new(0, 0.5, 0), 0.4, P.spirit, M.Neon)
						end
					end
				end
			end
			local front = at * CFrame.new(0, 0, depth / 2 - 1.2)
			local segs = math.max(3, math.floor(len / 2.4))
			for i = 1, segs do
				local px = -len / 2 + (i - 0.5) * (len / segs)
				local bend = (i - (segs + 1) / 2) / segs
				local seg = front * CFrame.new(px, 0, -bend * bend * 1.2) * CFrame.Angles(0, -bend * 0.4, 0)
				bx(m, seg * CFrame.new(0, 1.65, 0), Vector3.new(len / segs + 0.25, 3.3, 2), P.bark, M.Wood, true)
				bx(m, seg * CFrame.new(0, 3.45, 0.1), Vector3.new(len / segs + 0.35, 0.36, 2.5), P.wood, M.Wood, true)
				bx(m, seg * CFrame.new(0, 0.25, 0.9), Vector3.new(len / segs + 0.3, 0.5, 0.5), P.moss, M.Grass)
			end
			for i = 1, 3 do
				local vx = -len / 2 + i * len / 4
				bx(m, front * CFrame.new(vx, 2, 1.05), Vector3.new(0.3, 2.6, 0.1), P.leaf, M.Grass)
			end
			local top = front * CFrame.new(0, 3.65, 0)
			if wares == "tea" then
				ball(m, top * CFrame.new(-len / 4, 0.5, 0), 1.1, P.stone, M.SmoothPlastic)
				ball(m, top * CFrame.new(-len / 4, 1.05, 0), 0.3, P.gold, M.Metal)
				for i = 1, 4 do
					cyl(m, top * CFrame.new(-len / 4 + 0.6 + i * 0.6, 0.2, 0.4), 0.45, 0.4, P.linen, M.SmoothPlastic)
				end
			else
				cyl(m, top * CFrame.new(-len / 4, 0.4, 0), 1.2, 0.8, P.stone, M.Slate)
				bx(
					m,
					top * CFrame.new(-len / 4 + 0.3, 0.9, 0) * CFrame.Angles(0, 0, -0.5),
					Vector3.new(0.3, 1.4, 0.3),
					P.stone,
					M.Slate
				)
				for i = 1, 3 do
					bx(m, top * CFrame.new(len / 6 + i * 0.4, 0.05, -0.2), Vector3.new(0.2, 0.1, 1.2), P.leaf, M.Grass).CFrame = top
						* CFrame.new(len / 6 + i * 0.4, 0.05, -0.2)
						* CFrame.Angles(0, i * 0.3, 0)
				end
			end
			local lamp = top * CFrame.new(len / 3, 0, 0)
			bx(m, lamp * CFrame.new(0, 0.1, 0), Vector3.new(0.7, 0.2, 0.7), P.gold, M.Metal)
			ball(m, lamp * CFrame.new(0, 0.7, 0), 0.9, P.glow, M.Neon).Transparency = 0.2
		end)
		if m then
			break
		end
	end
	if m then
		local local0 = c.room.cf:ToObjectSpace(m:GetPivot())
		local keeper = local0 * CFrame.new(0, 0, -depth / 2 + 2.7)
		local face = local0 * CFrame.new(0, 0, 4)
		npcSpot(c, keeper.X, keeper.Z, face.X, face.Z, if wares == "tea" then "Tea Keeper" else "Herbalist")
		if menu then
			counterMark(c, m:GetPivot() * CFrame.new(0, 3.7, depth / 2 - 1.2), menu)
		end
	end
end

local function fern(c: Ctx, x: number, z: number)
	local P = c.pal
	place(c, "Fern", x, z, c.rng:NextNumber(0, 360), 2.6, 2.6, 4, function(m, at)
		cyl(m, at * CFrame.new(0, 0.7, 0), 1.8, 1.4, P.stone, M.Slate, true)
		cyl(m, at * CFrame.new(0, 1.45, 0), 1.9, 0.16, P.gold, M.Metal)
		cyl(m, at * CFrame.new(0, 1.42, 0), 1.6, 0.1, P.bark, M.Ground)
		for i = 1, 7 do
			local a = i / 7 * math.pi * 2
			local leaf = at
				* CFrame.new(0, 1.5, 0)
				* CFrame.Angles(0, a, 0)
				* CFrame.Angles(-0.7 - (i % 3) * 0.15, 0, 0)
				* CFrame.new(0, 1.1, 0)
			wedge(m, leaf, Vector3.new(0.1, 2.4, 0.6), if i % 2 == 0 then P.leaf else P.leafDeep, M.Grass)
		end
	end)
end

local function herbBeam(c: Ctx, x: number, z: number, yaw: number, len: number)
	local P = c.pal
	local y = math.max(10, c.room.h - 2.5)
	hang(c, "HerbBeam", x, z, yaw, y, function(m, at)
		bx(m, at, Vector3.new(len, 0.5, 0.5), P.bark, M.Wood)
		for _, s in { -1, 1 } do
			bx(
				m,
				at * CFrame.new(s * len / 2.4, (c.room.h - y) / 2, 0),
				Vector3.new(0.12, c.room.h - y, 0.12),
				P.bark,
				M.Wood
			)
		end
		local n = math.floor(len / 1.3)
		for i = 1, n do
			local hx = -len / 2 + (i - 0.5) * (len / n)
			local d = 0.8 + (i % 3) * 0.3
			bx(m, at * CFrame.new(hx, -d / 2, 0), Vector3.new(0.06, d, 0.06), P.linen, M.Fabric)
			local bunch = at * CFrame.new(hx, -d - 0.5, 0)
			for k = 1, 3 do
				local a = k / 3 * math.pi * 2
				wedge(
					m,
					bunch * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, 0.12) * CFrame.Angles(0.2, 0, 0),
					Vector3.new(0.08, 1.1, 0.4),
					if (i + k) % 3 == 0 then P.amber else P.leaf,
					M.Grass
				)
			end
		end
	end)
end

local function cauldron(c: Ctx, x: number, z: number)
	local P = c.pal
	place(c, "Cauldron", x, z, 0, 3.8, 3.8, 4, function(m, at)
		ball(m, at * CFrame.new(0, 1.7, 0), 3, rgb(48, 46, 44), M.Metal).CanCollide = true
		cyl(m, at * CFrame.new(0, 2.9, 0), 2.6, 0.3, rgb(48, 46, 44), M.Metal)
		cyl(m, at * CFrame.new(0, 2.95, 0), 2.2, 0.1, P.spirit, M.Neon)
		for i = 1, 3 do
			local a = i / 3 * math.pi * 2
			bx(
				m,
				at * CFrame.Angles(0, a, 0) * CFrame.new(0, 0.4, -1.1),
				Vector3.new(0.4, 0.8, 0.4),
				rgb(48, 46, 44),
				M.Metal
			)
		end
		for i = 1, 5 do
			ball(
				m,
				at * CFrame.new(c.rng:NextNumber(-0.8, 0.8), 0.25, c.rng:NextNumber(-0.8, 0.8)),
				0.5,
				P.glow,
				M.Neon
			)
		end
	end)
end

local function bookNook(c: Ctx, wall: string, t: number, lenWanted: number)
	local P = c.pal
	local depth = 4.2
	local m: Model? = nil
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		m = placeWall(c, "ReadingNook", wall, t, depth, len, depth, 8, function(m, at)
			local back = at * CFrame.new(0, 0, -depth / 2 + 0.6)
			bx(m, back * CFrame.new(0, 4, -0.3), Vector3.new(len, 8, 0.3), P.woodDark, M.WoodPlanks, true)
			for row = 0, 2 do
				local y = 3.2 + row * 1.6
				bx(m, back * CFrame.new(0, y, 0.15), Vector3.new(len, 0.18, 0.9), P.wood, M.Wood, true)
				local x0 = -len / 2 + 0.4
				while x0 < len / 2 - 0.6 do
					local t2 = c.rng:NextNumber(0.3, 0.5)
					local h = c.rng:NextNumber(0.9, 1.3)
					local k = c.rng:NextInteger(1, 4)
					book(
						m,
						back * CFrame.new(x0, y + 0.09, 0.15),
						if k == 1 then P.moss elseif k == 2 then P.amber elseif k == 3 then P.woodDark else P.linen,
						h,
						t2
					)
					x0 += t2 + 0.04
				end
			end
			local bench = at * CFrame.new(0, 0, depth / 2 - 1.4)
			bx(m, bench * CFrame.new(0, 0.8, 0), Vector3.new(len, 1.6, 2.4), P.bark, M.Wood, true)
			bx(m, bench * CFrame.new(0, 1.75, 0), Vector3.new(len - 0.3, 0.3, 2.2), P.moss, M.Fabric)
			local n = math.max(1, math.floor(len / 3))
			for i = 1, n do
				seat(c, m, bench * CFrame.new(-len / 2 + (i - 0.5) * (len / n), 1.9, 0) * CFrame.Angles(0, math.pi, 0))
			end
		end)
		if m then
			break
		end
	end
end

-- Moonmere (Kyoto timber, tatami, paper and moonlit indigo) --------------------------------------------------------

local function moonLantern(c: Ctx, x: number, z: number, lit: boolean)
	local P = c.pal
	-- hangs a little above head height; machiya rooms are about 9.5 to the beams
	local y = math.max(6.8, c.room.h - 2.4)
	hang(c, "PaperLantern", x, z, 0, y, function(m, at)
		local drop = c.room.h - y
		bx(
			m,
			at * CFrame.new(0, drop / 2 + 1.1, 0),
			Vector3.new(0.1, math.max(drop - 2.2, 0.2), 0.1),
			P.lacquerDark,
			M.SmoothPlastic
		)
		local body = cyl(m, at, 1.8, 2.2, P.lantern, M.Neon)
		body.Transparency = 0.1
		-- NightGlow treats a Neon part named Paper as a lamp: plain paper by day, a dimmed glow after dusk
		body.Name = "Paper"
		for _, dy in { -1.15, 1.15 } do
			cyl(m, at * CFrame.new(0, dy, 0), 1.5, 0.2, P.lacquerDark, M.SmoothPlastic)
		end
		for _, dy in { -0.5, 0.5 } do
			cyl(m, at * CFrame.new(0, dy, 0), 1.86, 0.06, P.timber, M.SmoothPlastic)
		end
		if lit then
			-- a fill: only on while the camera is inside this house, short and dim so it stays in the room
			fillLight(c, body, P.light, 13, 0.7)
		end
	end)
end

local function tatami(c: Ctx, x: number, z: number, w: number, d: number)
	local P = c.pal
	place(c, "Tatami", x, z, 0, w, d, 1, function(m, at)
		bx(m, at * CFrame.new(0, 0.3, 0), Vector3.new(w, 0.6, d), P.timber, M.Wood, true)
		local mats = math.max(1, math.floor(w / 6))
		for i = 1, mats do
			local mx = -w / 2 + (i - 0.5) * (w / mats)
			bx(m, at * CFrame.new(mx, 0.62, 0), Vector3.new(w / mats - 0.2, 0.06, d - 0.4), P.tatami, M.Fabric)
			bx(
				m,
				at * CFrame.new(mx - w / mats / 2 + 0.15, 0.64, 0),
				Vector3.new(0.3, 0.06, d - 0.4),
				P.tatamiEdge,
				M.Fabric
			)
		end
	end)
end

local function lowTable(c: Ctx, x: number, z: number, floor: number)
	local P = c.pal
	place(c, "LowTable", x, z, 0, 4.4, 7.6, 2.4 + floor, function(m, at)
		local b = at * CFrame.new(0, floor, 0)
		bx(m, b * CFrame.new(0, 1.55, 0), Vector3.new(3.6, 0.3, 2.8), P.lacquerDark, M.SmoothPlastic, true)
		bx(m, b * CFrame.new(0, 1.42, 0), Vector3.new(3.8, 0.06, 3), P.lacquer, M.SmoothPlastic)
		for _, s in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
			bx(
				m,
				b * CFrame.new(s[1] * 1.5, 0.7, s[2] * 1.1),
				Vector3.new(0.3, 1.4, 0.3),
				P.lacquerDark,
				M.SmoothPlastic,
				true
			)
		end
		for _, s in { -1, 1 } do
			local z0 = b * CFrame.new(0, 0, s * 2.6)
			bx(m, z0 * CFrame.new(0, 0.2, 0), Vector3.new(2, 0.4, 2), P.indigo, M.Fabric)
			bx(m, z0 * CFrame.new(0, 0.42, 0), Vector3.new(1.4, 0.04, 1.4), P.cloth, M.Fabric)
			seat(c, m, z0 * CFrame.new(0, 0.3, 0) * CFrame.Angles(0, if s > 0 then 0 else math.pi, 0))
		end
		local set = b * CFrame.new(0, 1.7, 0)
		ball(m, set * CFrame.new(-0.6, 0.4, 0), 0.8, P.stone, M.SmoothPlastic)
		bx(m, set * CFrame.new(-0.6, 0.75, 0), Vector3.new(0.5, 0.12, 0.12), P.bamboo, M.Wood)
		for i = 1, 2 do
			cyl(m, set * CFrame.new(0.4 + i * 0.4, 0.15, (i - 1.5) * 0.6), 0.36, 0.3, P.plaster, M.SmoothPlastic)
		end
		bx(m, set * CFrame.new(0.2, 0.02, 0.8), Vector3.new(0.8, 0.04, 0.6), P.parchment, M.Fabric)
	end)
end

local function sakeCounter(c: Ctx, wall: string, t: number, lenWanted: number, menu: string)
	local P = c.pal
	local depth = 6.6
	local m: Model? = nil
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		m = placeWall(c, "SakeCounter", wall, t, depth, len, depth, 8.5, function(m, at)
			local back = at * CFrame.new(0, 0, -depth / 2 + 0.8)
			bx(m, back * CFrame.new(0, 3.6, -0.45), Vector3.new(len, 7.2, 0.3), P.timber, M.WoodPlanks, true)
			for row = 1, 2 do
				local shelf = back * CFrame.new(0, 1.6 + row * 1.9, 0)
				bx(m, shelf, Vector3.new(len, 0.2, 1.2), P.hinoki, M.Wood, true)
				local n = math.floor(len / 0.9)
				for i = 1, n do
					local bx0 = -len / 2 + (i - 0.5) * (len / n)
					if (i + row) % 4 ~= 0 then
						bottle(
							m,
							shelf * CFrame.new(bx0, 0.1, 0.1),
							if (i + row) % 3 == 0 then P.indigo else P.plaster,
							P.lacquerDark,
							1.2
						)
					end
				end
			end
			for i = 1, 2 do
				barrel(m, back * CFrame.new(-len / 2 + 1.4 + (i - 1) * 2.2, 0, 0.2), 1.8, 2, P.hinoki, P.cloth, true)
				bx(
					m,
					back * CFrame.new(-len / 2 + 1.4 + (i - 1) * 2.2, 1.2, 1.12),
					Vector3.new(1.2, 1.2, 0.05),
					P.plaster,
					M.Fabric
				)
			end
			local strips = math.max(3, math.floor(len / 2))
			for i = 1, strips do
				local sx = -len / 2 + (i - 0.5) * (len / strips)
				bx(m, back * CFrame.new(sx, 6.6, 0.4), Vector3.new(len / strips - 0.15, 1.6, 0.06), P.indigo, M.Fabric)
			end
			bx(m, back * CFrame.new(0, 7.45, 0.4), Vector3.new(len, 0.12, 0.12), P.timberLight, M.Wood)
			cyl(
				m,
				back * CFrame.new(0, 6.6, 0.45) * CFrame.Angles(math.pi / 2, 0, 0),
				1,
				0.04,
				P.silver,
				M.SmoothPlastic
			)
			local front = at * CFrame.new(0, 0, depth / 2 - 1.1)
			bx(m, front * CFrame.new(0, 1.7, 0), Vector3.new(len, 3.4, 1.8), P.timber, M.Wood, true)
			local slats = math.floor(len / 0.8)
			for i = 1, slats do
				bx(
					m,
					front * CFrame.new(-len / 2 + (i - 0.5) * (len / slats), 1.7, 0.92),
					Vector3.new(0.18, 3, 0.08),
					P.timberLight,
					M.Wood
				)
			end
			bx(m, front * CFrame.new(0, 3.55, 0.1), Vector3.new(len + 0.3, 0.3, 2.3), P.hinoki, M.Wood, true)
			local top = front * CFrame.new(0, 3.7, 0)
			for i = 1, 3 do
				bottle(m, top * CFrame.new(-len / 3 + i * 0.6, 0, 0), P.plaster, P.indigo, 0.9)
				cyl(m, top * CFrame.new(-len / 3 + i * 0.6, 0.12, 0.6), 0.3, 0.24, P.plaster, M.SmoothPlastic)
			end
			local vase = top * CFrame.new(len / 3, 0, -0.2)
			cyl(m, vase * CFrame.new(0, 0.6, 0), 0.8, 1.2, P.lacquerDark, M.SmoothPlastic)
			for i = 1, 3 do
				bx(
					m,
					vase * CFrame.new((i - 2) * 0.25, 1.9, 0) * CFrame.Angles(0, 0, (i - 2) * 0.25),
					Vector3.new(0.08, 2, 0.08),
					P.bamboo,
					M.Wood
				)
				ball(m, vase * CFrame.new((i - 2) * 0.55, 2.8 + (i % 2) * 0.3, 0), 0.4, P.orb, M.Neon)
			end
		end)
		if m then
			break
		end
	end
	if m then
		local local0 = c.room.cf:ToObjectSpace(m:GetPivot())
		local keeper = local0 * CFrame.new(0, 0, -depth / 2 + 2.7)
		local face = local0 * CFrame.new(0, 0, 4)
		npcSpot(c, keeper.X, keeper.Z, face.X, face.Z, "Host")
		counterMark(c, m:GetPivot() * CFrame.new(0, 3.75, depth / 2 - 1.1), menu)
	end
end

local function shoji(c: Ctx, wall: string, t: number, len: number)
	local P = c.pal
	local x, z, yaw = wallAt(c.room, wall, t, 0.4)
	local h = math.min(c.room.h - 1.5, 9)
	hang(c, "Shoji", x, z, yaw, 0, function(m, at)
		local panels = math.max(2, math.floor(len / 3))
		local pw = len / panels
		for i = 1, panels do
			local px = -len / 2 + (i - 0.5) * pw
			local p = at * CFrame.new(px, 0, 0.05)
			bx(m, p * CFrame.new(0, h / 2, 0), Vector3.new(pw - 0.3, h - 0.6, 0.06), P.paper, M.Fabric)
			for _, s in { -1, 1 } do
				bx(m, p * CFrame.new(s * (pw / 2 - 0.12), h / 2, 0.06), Vector3.new(0.24, h, 0.14), P.timber, M.Wood)
			end
			for k = 1, 3 do
				bx(m, p * CFrame.new(0, k * h / 4, 0.08), Vector3.new(pw - 0.3, 0.08, 0.06), P.timber, M.Wood)
			end
			bx(m, p * CFrame.new(0, h / 2, 0.08), Vector3.new(0.08, h - 0.6, 0.06), P.timber, M.Wood)
		end
		bx(m, at * CFrame.new(0, h + 0.15, 0.1), Vector3.new(len, 0.3, 0.3), P.timber, M.Wood)
		bx(m, at * CFrame.new(0, 0.15, 0.1), Vector3.new(len, 0.3, 0.3), P.timber, M.Wood)
	end)
end

local function hangingScroll(c: Ctx, wall: string, t: number, ink: string)
	local P = c.pal
	local x, z, yaw = wallAt(c.room, wall, t, 0.3)
	hang(c, "HangingScroll", x, z, yaw, 2.5, function(m, at)
		bx(m, at * CFrame.new(0, 3, 0.08), Vector3.new(2.2, 5.6, 0.06), P.parchment, M.Fabric)
		bx(m, at * CFrame.new(0, 3, 0.05), Vector3.new(2.6, 6, 0.04), P.indigo, M.Fabric)
		for _, dy in { 0, 6 } do
			cylX(m, at * CFrame.new(0, dy, 0.1), 0.24, 2.9, P.lacquerDark, M.SmoothPlastic)
		end
		if ink == "moon" then
			cyl(
				m,
				at * CFrame.new(0, 4.1, 0.12) * CFrame.Angles(math.pi / 2, 0, 0),
				1.2,
				0.03,
				P.silver,
				M.SmoothPlastic
			)
			for k = 1, 3 do
				bx(m, at * CFrame.new(0, 2.6 - k * 0.5, 0.12), Vector3.new(0.12, 0.36, 0.03), P.cloth, M.SmoothPlastic)
			end
		else
			bx(
				m,
				at * CFrame.new(0, 3.2, 0.12) * CFrame.Angles(0, 0, 0.5),
				Vector3.new(0.16, 3, 0.03),
				P.cloth,
				M.SmoothPlastic
			)
			bx(
				m,
				at * CFrame.new(0, 3.2, 0.12) * CFrame.Angles(0, 0, -0.5),
				Vector3.new(0.16, 3, 0.03),
				P.cloth,
				M.SmoothPlastic
			)
			bx(m, at * CFrame.new(0, 1.6, 0.12), Vector3.new(0.5, 0.5, 0.03), P.lacquer, M.SmoothPlastic)
		end
	end)
end

local function scrollShelf(c: Ctx, wall: string, t: number, lenWanted: number)
	local P = c.pal
	local m: Model? = nil
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		m = placeWall(c, "ScrollShelf", wall, t, 2, len, 2, 8, function(m, at)
			local cols = math.max(2, math.floor(len / 2))
			local rows = 4
			local cw = len / cols
			bx(m, at * CFrame.new(0, 3.8, -0.8), Vector3.new(len, 7.6, 0.2), P.timber, M.WoodPlanks, true)
			for r0 = 0, rows do
				bx(m, at * CFrame.new(0, 0.2 + r0 * 1.8, 0), Vector3.new(len, 0.2, 1.8), P.hinoki, M.Wood, true)
			end
			for k = 0, cols do
				bx(m, at * CFrame.new(-len / 2 + k * cw, 3.8, 0), Vector3.new(0.2, 7.4, 1.8), P.timber, M.Wood, true)
			end
			for r0 = 0, rows - 1 do
				for k = 1, cols do
					local cell = at * CFrame.new(-len / 2 + (k - 0.5) * cw, 0.3 + r0 * 1.8, 0)
					local n = c.rng:NextInteger(2, 4)
					for i = 1, n do
						local sc = cylX(
							m,
							cell * CFrame.new(0, 0.2 + ((i - 1) % 2) * 0.36, -0.5 + (i - 1) * 0.36),
							0.34,
							cw - 0.4,
							if (i + k) % 3 == 0 then P.indigo else P.parchment,
							M.Fabric
						)
						sc.CFrame = sc.CFrame * CFrame.Angles(0, c.rng:NextNumber(-0.15, 0.15), 0)
					end
				end
			end
		end)
		if m then
			break
		end
	end
end

local function writingDesk(c: Ctx, x: number, z: number, yaw: number)
	local P = c.pal
	place(c, "WritingDesk", x, z, yaw, 4.6, 5, 3, function(m, at)
		bx(m, at * CFrame.new(0, 1.6, 0), Vector3.new(4.4, 0.24, 2), P.lacquerDark, M.SmoothPlastic, true)
		for _, s in { -1, 1 } do
			bx(m, at * CFrame.new(s * 2, 0.75, 0), Vector3.new(0.3, 1.5, 1.8), P.lacquerDark, M.SmoothPlastic, true)
		end
		bx(m, at * CFrame.new(0, 1.74, 0.1), Vector3.new(2.4, 0.04, 1.4), P.parchment, M.Fabric)
		bx(m, at * CFrame.new(1.5, 1.78, -0.4), Vector3.new(0.8, 0.12, 0.6), P.stone, M.Slate)
		bx(m, at * CFrame.new(0.6, 1.8, 0.4) * CFrame.Angles(0, 0.6, 0), Vector3.new(1.2, 0.08, 0.08), P.bamboo, M.Wood)
		bx(m, at * CFrame.new(0, 1.77, 0.1), Vector3.new(0.12, 0.02, 0.9), P.cloth, M.SmoothPlastic)
		local z0 = at * CFrame.new(0, 0, 2)
		bx(m, z0 * CFrame.new(0, 0.2, 0), Vector3.new(2, 0.4, 2), P.indigo, M.Fabric)
		seat(c, m, z0 * CFrame.new(0, 0.3, 0))
	end)
end

local function ikebana(c: Ctx, x: number, z: number)
	local P = c.pal
	place(c, "Ikebana", x, z, 0, 2.4, 2.4, 4, function(m, at)
		bx(m, at * CFrame.new(0, 1.2, 0), Vector3.new(1.8, 2.4, 1.8), P.timber, M.Wood, true)
		bx(m, at * CFrame.new(0, 2.45, 0), Vector3.new(2, 0.1, 2), P.lacquerDark, M.SmoothPlastic)
		cyl(m, at * CFrame.new(0, 3, 0), 0.9, 1, P.stone, M.SmoothPlastic)
		for i = 1, 4 do
			local a = i * 1.4
			local stem = at
				* CFrame.new(0, 3.5, 0)
				* CFrame.Angles(math.cos(a) * 0.3, 0, math.sin(a) * 0.3)
				* CFrame.new(0, 0.8 + i * 0.2, 0)
			bx(m, stem, Vector3.new(0.08, 1.6 + i * 0.4, 0.08), P.bamboo, M.Wood)
			ball(
				m,
				stem * CFrame.new(0, 0.8 + i * 0.2, 0),
				0.45,
				if i % 2 == 0 then P.orb else P.plaster,
				if i % 2 == 0 then M.Neon else M.SmoothPlastic
			)
		end
	end)
end

local function charmCounter(c: Ctx, wall: string, t: number, lenWanted: number)
	local P = c.pal
	local depth = 5.6
	local m: Model? = nil
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		m = placeWall(c, "CharmCounter", wall, t, depth, len, depth, 8, function(m, at)
			local back = at * CFrame.new(0, 0, -depth / 2 + 0.5)
			bx(m, back * CFrame.new(0, 3.6, -0.2), Vector3.new(len, 7.2, 0.3), P.timber, M.WoodPlanks, true)
			local n = math.floor(len / 0.7)
			for row = 1, 3 do
				for i = 1, n do
					if (i * row) % 5 ~= 0 then
						local tag = back * CFrame.new(-len / 2 + (i - 0.5) * (len / n), 2.2 + row * 1.4, 0)
						bx(m, tag, Vector3.new(0.4, 1, 0.04), P.parchment, M.Fabric)
						bx(
							m,
							tag * CFrame.new(0, 0.1, 0.03),
							Vector3.new(0.1, 0.6, 0.02),
							if i % 2 == 0 then P.lacquer else P.cloth,
							M.SmoothPlastic
						)
					end
				end
				bx(m, back * CFrame.new(0, 2.85 + row * 1.4, 0), Vector3.new(len, 0.08, 0.08), P.timberLight, M.Wood)
			end
			local front = at * CFrame.new(0, 0, depth / 2 - 1)
			bx(m, front * CFrame.new(0, 1.6, 0), Vector3.new(len, 3.2, 1.8), P.lacquerDark, M.SmoothPlastic, true)
			bx(m, front * CFrame.new(0, 3.35, 0), Vector3.new(len + 0.3, 0.3, 2.1), P.hinoki, M.Wood, true)
			bx(m, front * CFrame.new(0, 2.6, 0.92), Vector3.new(len - 0.4, 0.12, 0.04), P.brass, M.Metal)
			local top = front * CFrame.new(0, 3.5, 0)
			for i = 1, 3 do
				local o = top * CFrame.new(-len / 3 + i * 0.9, 0, 0)
				cyl(m, o * CFrame.new(0, 0.1, 0), 0.7, 0.2, P.brass, M.Metal)
				ball(m, o * CFrame.new(0, 0.5, 0), 0.6, P.orb, M.Neon)
			end
			local bell = top * CFrame.new(len / 3, 0, 0)
			cyl(m, bell * CFrame.new(0, 0.5, 0), 0.9, 1, P.brass, M.Metal)
			cyl(m, bell * CFrame.new(0, 1.1, 0), 0.5, 0.2, P.brass, M.Metal)
		end)
		if m then
			break
		end
	end
	if m then
		local local0 = c.room.cf:ToObjectSpace(m:GetPivot())
		local keeper = local0 * CFrame.new(0, 0, -depth / 2 + 2.2)
		local face = local0 * CFrame.new(0, 0, 4)
		npcSpot(c, keeper.X, keeper.Z, face.X, face.Z, "Charm Seller")
		counterMark(c, m:GetPivot() * CFrame.new(0, 3.5, depth / 2 - 1), "Charms, Ofuda, Scrolls")
	end
end

-- designs ---------------------------------------------------------------------------------------------------------

-- the two side walls in a stable order for this building, so neighbours with the same design mirror differently
local function sides(c: Ctx): (string, string)
	if c.rng:NextNumber() < 0.5 then
		return "left", "right"
	end
	return "right", "left"
end

-- spots on a loose grid over the free floor, tried in order; the lane and walls are left by place()
local function floorSpots(c: Ctx, step: number): { Vector2 }
	local r = c.room
	local out = {}
	local nx = math.max(1, math.floor((r.w - 6) / step))
	local nz = math.max(1, math.floor((r.d - 6) / step))
	for i = 1, nx do
		for j = 1, nz do
			local x = -r.w / 2 + 3 + (i - 0.5) * ((r.w - 6) / nx) + c.rng:NextNumber(-0.8, 0.8)
			local z = -r.d / 2 + 3 + (j - 0.5) * ((r.d - 6) / nz) + c.rng:NextNumber(-0.8, 0.8)
			table.insert(out, Vector2.new(x, z))
		end
	end
	for k = #out, 2, -1 do
		local q = c.rng:NextInteger(1, k)
		out[k], out[q] = out[q], out[k]
	end
	return out
end

local DESIGNS: { [string]: (c: Ctx, opts: any) -> () } = {}

DESIGNS.alehall = function(c, o)
	local r = c.room
	local a, b = sides(c)
	forgeHearth(c, "back", (if a == "left" then 1 else -1) * r.w * 0.18)
	forgeBar(c, a, -r.d * 0.12, math.min(r.d * 0.62, 18), o.menu or "Ember Ale, Coal-stout, Ironroot Mead")
	if c.npcs == 0 then
		forgeCounter(c, b, 0, math.min(r.d * 0.5, 10), "mugs", o.menu or "Ember Ale, Coal-stout")
	end
	barrels(c, wallAt(r, b, -r.d / 2 + 3, 3))
	rug(c, 0, -r.d * 0.05, 0, math.min(r.w * 0.45, 16), math.min(r.d * 0.45, 12), c.pal.cloth, c.pal.bronze)
	local tables = 0
	for _, s in floorSpots(c, 6) do
		if tables >= (o.tables or 4) then
			break
		end
		local stools, square = c.rng:NextInteger(3, 4), c.rng:NextNumber() < 0.35
		if forgeTable(c, s.X, s.Y, stools, square) or forgeTable(c, s.X, s.Y, stools, square, true) then
			tables += 1
		end
	end
	if tables < 2 then
		for _, s in floorSpots(c, 3) do
			if tables >= 2 then
				break
			end
			if forgeTable(c, s.X, s.Y, 3, false, true) then
				tables += 1
			end
		end
	end
	if c.seats < 4 then
		forgeBench(c, b, r.d * 0.25, 8)
	end
	forgeBanner(c, b, r.d * 0.1, "swords")
	forgeBanner(c, "back", (if a == "left" then -1 else 1) * r.w * 0.3, "anvil")
	forgeDressing(c, { "kegs", "barrels", "bench", "crates" }, math.floor(r.w * r.d / 260))
	chandelier(c, 0, -r.d * 0.1, 2.6)
end

DESIGNS.smithy = function(c, o)
	local r = c.room
	local a, b = sides(c)
	forgeCounter(c, b, -r.d * 0.05, math.min(r.d * 0.55, 14), "ingots", o.menu or "Swords, Axes, Armour Repair")
	forgeFurnace(c, "back", (if a == "left" then -1 else 1) * r.w * 0.2)
	anvil(c, (if a == "left" then -1 else 1) * r.w * 0.2, -r.d / 2 + 9, 0)
	quench(c, (if a == "left" then -1 else 1) * (r.w * 0.2 + 5.5), -r.d / 2 + 9, 90)
	weaponRack(c, a, r.d * 0.08, math.min(r.d * 0.5, 12))
	weaponRack(c, "back", (if a == "left" then 1 else -1) * r.w * 0.25, math.min(r.w * 0.3, 9))
	armourStand(c, (if a == "left" then 1 else -1) * (r.w / 2 - 9), r.d * 0.12, if a == "left" then -90 else 90)
	armourStand(c, (if a == "left" then -1 else 1) * (r.w / 2 - 4), r.d / 2 - 5, if a == "left" then 90 else -90)
	crates(c, (if a == "left" then 1 else -1) * (r.w / 2 - 3.5), r.d / 2 - 4, 0, "Forge")
	for _, s in floorSpots(c, 6) do
		if forgeTable(c, s.X, s.Y, 3, false, true) then
			break
		end
	end
	forgeBench(c, b, r.d * 0.32, 6)
	forgeBanner(c, a, -r.d * 0.32, "anvil")
	forgeDressing(c, { "rack", "crates", "barrels" }, math.floor(r.w * r.d / 300))
	chandelier(c, 0, 0, 2.2)
end

DESIGNS.guildhall = function(c, o)
	local r = c.room
	local a, b = sides(c)
	highTable(c, math.min(r.w * 0.5, 16))
	local len = math.min(r.d * 0.42, 14)
	forgeBar(c, a, r.d * 0.25, math.min(r.d * 0.3, 10), o.menu or "Guild Stout, Smoked Mead")
	local feasts = 0
	for _, s in floorSpots(c, 4) do
		if feasts >= 2 then
			break
		end
		if
			feastTable(c, s.X, s.Y, 90, len)
			or feastTable(c, s.X, s.Y, 0, len)
			or feastTable(c, s.X, s.Y, 90, len * 0.7)
			or feastTable(c, s.X, s.Y, 0, len * 0.7)
		then
			feasts += 1
		end
	end
	for _, s in floorSpots(c, 4) do
		if mapTable(c, s.X, s.Y, 0) or mapTable(c, s.X, s.Y, 90) then
			break
		end
	end
	shieldWall(c, b, -r.d * 0.05, math.max(2, math.floor(r.d / 8)))
	for i, t in { -0.35, 0.35 } do
		forgeBanner(c, "back", t * r.w, if i == 1 then "swords" else "rune")
	end
	armourStand(c, (if a == "left" then 1 else -1) * (r.w / 2 - 2.6), r.d / 2 - 4, if a == "left" then -90 else 90)
	forgeDressing(c, { "rack", "kegs", "bench" }, math.floor(r.w * r.d / 300))
	chandelier(c, 0, -r.d * 0.2, 3, true)
	chandelier(c, 0, r.d * 0.2, 2.6)
end

DESIGNS.tradehall = function(c, o)
	local r = c.room
	local a, b = sides(c)
	forgeCounter(
		c,
		"back",
		(if a == "left" then -1 else 1) * r.w * 0.15,
		math.min(r.w * 0.4, 16),
		"ingots",
		o.menu or "Coal-stout, Ember Ale"
	)
	forgeCounter(c, a, r.d * 0.1, math.min(r.d * 0.4, 10), "tools", nil)
	local stacks = 0
	for _, s in floorSpots(c, 7) do
		if stacks >= (o.stacks or 5) then
			break
		end
		local before = #c.taken
		if c.rng:NextNumber() < 0.5 then
			crates(c, s.X, s.Y, c.rng:NextNumber(0, 90), "Forge")
		else
			barrels(c, s.X, s.Y, c.rng:NextNumber(0, 180))
		end
		if #c.taken > before then
			stacks += 1
		end
	end
	forgeTable(c, (if a == "left" then 1 else -1) * (r.w / 2 - 6), -r.d / 2 + 6, 3, true)
	forgeBench(c, b, -r.d * 0.25, 7)
	forgeBanner(c, b, 0, "anvil")
	forgeDressing(c, { "crates", "barrels", "kegs" }, math.floor(r.w * r.d / 220))
	chandelier(c, 0, 0, 2.4)
end

DESIGNS.bunkhouse = function(c, o)
	local r = c.room
	local a, b = sides(c)
	forgeHearth(c, "back", 0)
	local bunks = 0
	for _, wl in { a, b, "back" } do
		local L = wallLen(r, wl)
		local t = -L / 2 + 4.5
		while t < L / 2 - 4 and bunks < (o.bunks or 6) do
			if bunk(c, wl, t) then
				bunks += 1
			end
			t += 8.2
		end
	end
	forgeCounter(c, b, r.d * 0.25, math.min(r.d * 0.35, 9), "books", o.menu or "Ember Ale, Hot Broth")
	for _, s in floorSpots(c, 4) do
		if forgeTable(c, s.X, s.Y, 4, true) or forgeTable(c, s.X, s.Y, 3, false, true) then
			break
		end
	end
	rug(c, 0, -r.d * 0.15, 90, math.min(r.d * 0.4, 10), math.min(r.w * 0.3, 8), c.pal.leather, c.pal.cloth)
	if c.seats < 4 then
		forgeBench(c, a, r.d * 0.2, 7)
	end
	forgeBanner(c, a, r.d * 0.3, "rune")
	forgeDressing(c, { "barrels", "crates" }, math.floor(r.w * r.d / 350))
	chandelier(c, 0, 0, 2.2)
end

DESIGNS.runehall = function(c, o)
	local r = c.room
	local a, b = sides(c)
	runeShelf(c, "back", (if a == "left" then -1 else 1) * r.w * 0.22, math.min(r.w * 0.32, 10))
	runeShelf(c, a, -r.d * 0.15, math.min(r.d * 0.45, 12))
	runeShelf(c, b, -r.d * 0.2, math.min(r.d * 0.35, 9))
	forgeCounter(c, b, r.d * 0.25, math.min(r.d * 0.3, 8), "books", o.menu or "Runewine, Ember Tea")
	for _, s in floorSpots(c, 4) do
		if lectern(c, s.X, s.Y, 0) then
			break
		end
	end
	local n = 0
	for _, s in floorSpots(c, 4) do
		if n >= 2 then
			break
		end
		if forgeTable(c, s.X, s.Y, 3, true) or forgeTable(c, s.X, s.Y, 3, false, true) then
			n += 1
		end
	end
	rug(c, 0, -r.d * 0.1, 0, math.min(r.w * 0.4, 12), math.min(r.d * 0.4, 10), c.pal.basaltMid, rgb(112, 48, 30))
	forgeBanner(c, a, r.d * 0.3, "rune")
	chandelier(c, 0, 0, 2.4)
end

DESIGNS.brewery = function(c, o)
	local r = c.room
	local a, b = sides(c)
	brewVat(c, "back", (if a == "left" then -1 else 1) * r.w * 0.25)
	forgeBar(c, b, -r.d * 0.05, math.min(r.d * 0.5, 13), o.menu or "Copperhead Ale, Ember Ale, Ironroot Mead")
	if r.w * r.d > 900 then
		brewVat(c, a, -r.d * 0.15)
	end
	local n = 0
	for _, s in floorSpots(c, 4) do
		if n >= 2 then
			break
		end
		if forgeTable(c, s.X, s.Y, 3, false) or forgeTable(c, s.X, s.Y, 3, false, true) then
			n += 1
		end
	end
	for _, s in floorSpots(c, 4) do
		if mashTun(c, s.X, s.Y) then
			break
		end
	end
	forgeDressing(c, { "kegs", "barrels", "kegs" }, math.floor(r.w * r.d / 200))
	forgeBanner(c, "back", (if a == "left" then 1 else -1) * r.w * 0.3, "anvil")
	chandelier(c, 0, r.d * 0.1, 2.4)
end

DESIGNS.teahouse = function(c, o)
	local r = c.room
	local a, b = sides(c)
	elderCounter(
		c,
		a,
		-r.d * 0.1,
		math.min(r.d * 0.55, 14),
		"tea",
		o.menu or "Dewleaf Tea, Honeybark Cider, Moonpetal Brew"
	)
	local tables = 0
	for _, s in floorSpots(c, 3.5) do
		if tables >= (o.tables or 5) then
			break
		end
		local seats = c.rng:NextInteger(2, 4)
		if elderTable(c, s.X, s.Y, seats) or elderTable(c, s.X, s.Y, seats, true) then
			tables += 1
		end
	end
	bookNook(c, "back", (if a == "left" then 1 else -1) * r.w * 0.2, math.min(r.w * 0.4, 10))
	fern(c, wallAt(r, b, -r.d / 2 + 2, 2.6))
	fern(c, (if a == "left" then 1 else -1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	rug(c, 0, 0, 0, math.min(r.w * 0.5, 14), math.min(r.d * 0.5, 12), c.pal.moss, c.pal.gold)
	elderLantern(c, -r.w * 0.2, 0, true)
	elderLantern(c, r.w * 0.2, -r.d * 0.15, r.w * r.d > 500)
	herbBeam(c, 0, -r.d * 0.3, 0, math.min(r.w * 0.6, 14))
end

DESIGNS.apothecary = function(c, o)
	local r = c.room
	local a, b = sides(c)
	elderCounter(
		c,
		"back",
		(if a == "left" then -1 else 1) * r.w * 0.12,
		math.min(r.w * 0.5, 14),
		"jars",
		o.menu or "Healing Draught, Dewleaf Tea"
	)
	cauldron(c, (if a == "left" then 1 else -1) * r.w * 0.22, -r.d * 0.1)
	bookNook(c, a, r.d * 0.05, math.min(r.d * 0.45, 10))
	elderTable(c, (if a == "left" then 1 else -1) * r.w * 0.22, r.d * 0.22, 3)
	fern(c, wallAt(r, b, -r.d / 2 + 2, 2.6))
	fern(c, wallAt(r, b, r.d / 2 - 3, 2.6))
	herbBeam(c, 0, -r.d * 0.05, 0, math.min(r.w * 0.6, 14))
	herbBeam(c, 0, r.d * 0.2, 90, math.min(r.d * 0.4, 10))
	elderLantern(c, 0, -r.d * 0.25, true)
end

-- an elven blade rack: a living-wood frame against a wall with leaf-blades standing in a moss-lined trough
local function elderBlades(c: Ctx, wall: string, t: number, lenWanted: number)
	local P = c.pal
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		local m = placeWall(c, "BladeRack", wall, t, 1.6, len, 1.6, 7, function(m, at)
			bx(m, at * CFrame.new(0, 3.3, -0.5), Vector3.new(len, 6.4, 0.3), P.woodDark, M.WoodPlanks, true)
			bx(m, at * CFrame.new(0, 0.55, 0), Vector3.new(len, 1.1, 1.4), P.bark, M.Wood, true)
			bx(m, at * CFrame.new(0, 1.12, 0), Vector3.new(len - 0.3, 0.1, 1.1), P.moss, M.Grass)
			for _, s in { -1, 1 } do
				cyl(m, at * CFrame.new(s * (len / 2 - 0.2), 3.5, -0.3), 0.55, 7, P.bark, M.Wood, true)
				ball(m, at * CFrame.new(s * (len / 2 - 0.2), 7.1, -0.3), 0.8, P.leaf, M.Grass)
			end
			bx(m, at * CFrame.new(0, 6.7, -0.3), Vector3.new(len + 0.3, 0.35, 0.8), P.bark, M.Wood)
			bx(m, at * CFrame.new(0, 3.3, -0.25), Vector3.new(len - 0.8, 0.16, 0.4), P.gold, M.Metal)
			local n = math.max(2, math.floor(len / 1.3))
			for i = 1, n do
				sword(m, at * CFrame.new(-len / 2 + (i - 0.5) * (len / n), 1.2, -0.1), P, 3.2 + (i % 2) * 0.7)
			end
		end)
		if m then
			return
		end
	end
end

-- a fieldstone hearth with a living-wood mantel; its fire is a fill, lit only while the camera is inside
local function elderHearth(c: Ctx, wall: string, t: number)
	local P = c.pal
	placeWall(c, "Hearth", wall, t, 3, 8, 3, 10, function(m, at)
		bx(m, at * CFrame.new(0, 3.6, -0.6), Vector3.new(8, 7.2, 1.8), P.stone, M.Cobblestone, true)
		bx(m, at * CFrame.new(0, 1.7, 0.35), Vector3.new(4.4, 3.4, 0.4), rgb(44, 40, 36), M.Slate)
		bx(m, at * CFrame.new(0, 4.2, 0.5), Vector3.new(7.2, 0.7, 1.2), P.bark, M.Wood, true)
		bx(m, at * CFrame.new(0, 4.62, 0.5), Vector3.new(7, 0.14, 1.1), P.moss, M.Grass)
		bx(m, at * CFrame.new(0, 0.3, 0.6), Vector3.new(5.6, 0.6, 1.6), P.stone, M.Slate, true)
		for i = -1, 1 do
			cyl(m, at * CFrame.new(i * 0.6, 0.8, 0.6) * CFrame.Angles(0, 0, math.pi / 2) * CFrame.Angles(0.4 * i, 0, 0), 0.4, 2.2, P.bark, M.Wood)
		end
		local fire = bx(m, at * CFrame.new(0, 1.3, 0.55), Vector3.new(1.6, 0.9, 0.5), P.glow, M.Neon)
		fire.Transparency = 0.2
		fillLight(c, fire, P.light, 16, 0.8)
		cyl(m, at * CFrame.new(-2.4, 5.1, 0.5), 0.5, 0.8, P.amber, M.SmoothPlastic)
		cyl(m, at * CFrame.new(2.3, 5.1, 0.5), 0.6, 0.7, P.stone, M.SmoothPlastic)
		sword(m, at * CFrame.new(0, 5.0, 0.0) * CFrame.Angles(0, 0, math.pi / 2), P, 4.2)
	end)
end

-- an elven inn: tea and cider counter, a hearth, round root tables with cushions, a reading nook and herb beams
DESIGNS.elderinn = function(c, o)
	local r = c.room
	local a, b = sides(c)
	elderHearth(c, "back", (if a == "left" then 1 else -1) * r.w * 0.2)
	elderCounter(c, a, -r.d * 0.05, math.min(r.d * 0.55, 14), "tea", o.menu or "Honeybark Cider, Dewleaf Tea, Forest Stew")
	local tables = 0
	-- a fine grid packs the round tables closer than the 6-stud one, so a big hall is not left with one table
	for _, s in floorSpots(c, 3.5) do
		if tables >= (o.tables or 6) then
			break
		end
		local seats = c.rng:NextInteger(2, 4)
		if elderTable(c, s.X, s.Y, seats) or elderTable(c, s.X, s.Y, seats, true) then
			tables += 1
		end
	end
	bookNook(c, b, r.d * 0.15, math.min(r.d * 0.4, 9))
	fern(c, (if a == "left" then 1 else -1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	rug(c, 0, r.d * 0.05, 0, math.min(r.w * 0.45, 13), math.min(r.d * 0.45, 11), c.pal.moss, c.pal.gold)
	elderLantern(c, -r.w * 0.22, -r.d * 0.05, true)
	elderLantern(c, r.w * 0.22, r.d * 0.15, r.w * r.d > 450)
	herbBeam(c, 0, -r.d * 0.28, 0, math.min(r.w * 0.6, 14))
end

-- a bladewright: leaf-blades on living-wood racks along both side walls, a charm and oil counter at the back, a table
-- for trying a grip
DESIGNS.bladewright = function(c, o)
	local r = c.room
	local a, b = sides(c)
	elderCounter(c, "back", (if a == "left" then -1 else 1) * r.w * 0.12, math.min(r.w * 0.45, 12), "jars", o.menu or "Leafblade Oil, Whetstone, Healing Draught")
	elderBlades(c, a, -r.d * 0.05, math.min(r.d * 0.55, 12))
	elderBlades(c, b, -r.d * 0.05, math.min(r.d * 0.5, 11))
	elderTable(c, (if a == "left" then 1 else -1) * r.w * 0.12, r.d * 0.15, 2, true)
	rug(c, 0, 0, 0, math.min(r.w * 0.4, 10), math.min(r.d * 0.4, 9), c.pal.moss, c.pal.gold)
	fern(c, (if a == "left" then -1 else 1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	herbBeam(c, 0, r.d * 0.05, 90, math.min(r.d * 0.4, 9))
	elderLantern(c, 0, -r.d * 0.1, true)
end

DESIGNS.izakaya = function(c, o)
	local r = c.room
	local a, b = sides(c)
	sakeCounter(c, a, -r.d * 0.08, math.min(r.d * 0.55, 14), o.menu or "Moon Sake, Plum Wine, Mist Tea")
	local tw = math.min(r.w / 2 - 4.2, 16)
	local td = math.min(r.d * 0.45, 12)
	local tx = (if a == "left" then 1 else -1) * (r.w / 2 - tw / 2 - 0.6)
	local plat = place(c, "Tatami", tx, -r.d / 2 + td / 2 + 0.6, 0, tw, td, 1, function(m, at)
		bx(m, at * CFrame.new(0, 0.3, 0), Vector3.new(tw, 0.6, td), c.pal.timber, M.Wood, true)
		local mats = math.max(1, math.floor(tw / 6))
		for i = 1, mats do
			local mx = -tw / 2 + (i - 0.5) * (tw / mats)
			bx(m, at * CFrame.new(mx, 0.62, 0), Vector3.new(tw / mats - 0.2, 0.06, td - 0.4), c.pal.tatami, M.Fabric)
			bx(
				m,
				at * CFrame.new(mx - tw / mats / 2 + 0.15, 0.64, 0),
				Vector3.new(0.3, 0.06, td - 0.4),
				c.pal.tatamiEdge,
				M.Fabric
			)
		end
	end)
	if plat then
		-- low tables stand on the platform, so they are placed without a footprint of their own
		local base = c.room.cf:ToObjectSpace(plat:GetPivot())
		local n = math.max(1, math.floor(tw / 7.5))
		local taken = c.taken
		c.taken = {}
		for i = 1, n do
			lowTable(c, base.X - tw / 2 + (i - 0.5) * (tw / n), base.Z, 0.64)
		end
		c.taken = taken
	end
	for _, s in floorSpots(c, 5) do
		lowTable(c, s.X, s.Y, 0)
	end
	shoji(c, b, 0, math.min(r.d * 0.7, 18))
	hangingScroll(c, "back", (if a == "left" then -1 else 1) * r.w * 0.25, "moon")
	ikebana(c, (if a == "left" then -1 else 1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	moonLantern(c, -r.w * 0.2, -r.d * 0.1, true)
	moonLantern(c, r.w * 0.2, r.d * 0.1, r.w * r.d > 500)
end

DESIGNS.scrollshop = function(c, o)
	local r = c.room
	local a, b = sides(c)
	charmCounter(c, "back", (if a == "left" then -1 else 1) * r.w * 0.15, math.min(r.w * 0.45, 12))
	scrollShelf(c, a, -r.d * 0.05, math.min(r.d * 0.6, 14))
	scrollShelf(c, b, -r.d * 0.2, math.min(r.d * 0.35, 8))
	writingDesk(c, (if a == "left" then 1 else -1) * r.w * 0.18, r.d * 0.15, 0)
	writingDesk(c, (if a == "left" then 1 else -1) * r.w * 0.18 + 5, -r.d * 0.12, 0)
	hangingScroll(c, b, r.d * 0.25, "sword")
	ikebana(c, (if a == "left" then -1 else 1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	rug(c, 0, 0, 0, math.min(r.w * 0.45, 12), math.min(r.d * 0.45, 10), c.pal.indigo, c.pal.cloth)
	moonLantern(c, 0, 0, true)
end
-- a tea room: a raised tatami floor across the back with low tables, shoji along one side, a tea counter, and the
-- house blade on a stand beneath a sword scroll
DESIGNS.tearoom = function(c, o)
	local r = c.room
	local a, b = sides(c)
	local tw = math.min(r.w - 8, 22)
	local td = math.min(r.d * 0.4, 10)
	local plat = place(c, "Tatami", 0, -r.d / 2 + td / 2 + 0.6, 0, tw, td, 1, function(m, at)
		bx(m, at * CFrame.new(0, 0.3, 0), Vector3.new(tw, 0.6, td), c.pal.timber, M.Wood, true)
		local mats = math.max(1, math.floor(tw / 6))
		for i = 1, mats do
			local mx = -tw / 2 + (i - 0.5) * (tw / mats)
			bx(m, at * CFrame.new(mx, 0.62, 0), Vector3.new(tw / mats - 0.2, 0.06, td - 0.4), c.pal.tatami, M.Fabric)
			bx(
				m,
				at * CFrame.new(mx - tw / mats / 2 + 0.15, 0.64, 0),
				Vector3.new(0.3, 0.06, td - 0.4),
				c.pal.tatamiEdge,
				M.Fabric
			)
		end
	end)
	if plat then
		local base = c.room.cf:ToObjectSpace(plat:GetPivot())
		local n = math.max(1, math.floor(tw / 7.5))
		local taken = c.taken
		c.taken = {}
		for i = 1, n do
			lowTable(c, base.X - tw / 2 + (i - 0.5) * (tw / n), base.Z, 0.64)
		end
		c.taken = taken
	end
	sakeCounter(c, a, r.d * 0.12, math.min(r.d * 0.4, 10), o.menu or "Mist Tea, Moonpetal Tea, Plum Wine")
	shoji(c, b, r.d * 0.1, math.min(r.d * 0.5, 12))
	hangingScroll(c, "back", (if a == "left" then 1 else -1) * (tw / 2 + 1.6), "sword")
	place(c, "BladeStand", (if a == "left" then 1 else -1) * (r.w / 2 - 2.2), r.d * 0.3, 0, 2.6, 2.2, 5, function(m, at)
		bx(m, at * CFrame.new(0, 0.9, 0), Vector3.new(2.2, 1.8, 1.6), c.pal.lacquerDark, M.Wood, true)
		bx(m, at * CFrame.new(0, 1.84, 0), Vector3.new(2.4, 0.08, 1.8), c.pal.lacquer, M.SmoothPlastic)
		sword(m, at * CFrame.new(0, 1.9, 0), c.pal, 3.4)
	end)
	for _, s in floorSpots(c, 6) do
		lowTable(c, s.X, s.Y, 0)
	end
	ikebana(c, (if a == "left" then -1 else 1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	moonLantern(c, -r.w * 0.2, 0, true)
	moonLantern(c, r.w * 0.2, -r.d * 0.15, r.w * r.d > 520)
end

-- a blade shop: moon steel on racks along both side walls, a charm and whetstone counter at the back, a writing desk
-- for the smith's ledger and a sword scroll
DESIGNS.bladeshop = function(c, o)
	local r = c.room
	local a, b = sides(c)
	charmCounter(c, "back", (if a == "left" then -1 else 1) * r.w * 0.12, math.min(r.w * 0.45, 12))
	for _, wall in { a, b } do
		local len = math.min(r.d * 0.55, 12)
		placeWall(c, "BladeRack", wall, -r.d * 0.05, 1.4, len, 1.4, 6.5, function(m, at)
			bx(m, at * CFrame.new(0, 3.2, -0.45), Vector3.new(len, 6.2, 0.25), c.pal.timber, M.WoodPlanks, true)
			bx(m, at * CFrame.new(0, 0.55, 0), Vector3.new(len, 1.1, 1.2), c.pal.lacquerDark, M.Wood, true)
			bx(m, at * CFrame.new(0, 6.4, -0.25), Vector3.new(len + 0.3, 0.3, 0.8), c.pal.lacquerDark, M.Wood)
			local n = math.max(2, math.floor(len / 1.4))
			for i = 1, n do
				sword(m, at * CFrame.new(-len / 2 + (i - 0.5) * (len / n), 1.15, -0.1), c.pal, 3.2 + (i % 2) * 0.6)
			end
			bx(m, at * CFrame.new(0, 3.1, -0.2), Vector3.new(len, 0.16, 0.34), c.pal.brass, M.Metal)
		end)
	end
	writingDesk(c, (if a == "left" then 1 else -1) * r.w * 0.15, r.d * 0.12, 0)
	hangingScroll(c, "back", (if a == "left" then 1 else -1) * r.w * 0.3, "sword")
	rug(c, 0, 0, 0, math.min(r.w * 0.4, 10), math.min(r.d * 0.4, 9), c.pal.indigo, c.pal.cloth)
	ikebana(c, (if a == "left" then -1 else 1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	moonLantern(c, 0, -r.d * 0.1, true)
end
-- shared rooms (bakery, scribe, weaver, shrine, home, bath, kitchen) ----------------------------------------------
-- one set of builders for all three homelands; T picks each homeland's own tones from its palette, so a Moonmere home
-- is hinoki, indigo and paper while an Elderwood one is bark, moss and linen

type Tones = {
	kind: string,
	wood: Color3,
	dark: Color3,
	trim: Color3,
	metal: Color3,
	cloth: Color3,
	cloth2: Color3,
	linen: Color3,
	stone: Color3,
	glow: Color3,
	leaf: Color3,
	woodMat: Enum.Material,
}

local function T(c: Ctx): Tones
	local P = c.pal
	if P.hinoki then
		return {
			kind = "Moon",
			wood = P.hinoki,
			dark = P.timber,
			trim = P.brass,
			metal = P.silver,
			cloth = P.indigo,
			cloth2 = P.lacquer,
			linen = P.paper,
			stone = P.stone,
			glow = P.lantern,
			leaf = P.bamboo,
			woodMat = M.Wood,
		}
	elseif P.moss then
		return {
			kind = "Elder",
			wood = P.wood,
			dark = P.woodDark,
			trim = P.gold,
			metal = P.steel,
			cloth = P.moss,
			cloth2 = P.leafDeep,
			linen = P.linen,
			stone = P.stone,
			glow = P.glow,
			leaf = P.leaf,
			woodMat = M.Wood,
		}
	end
	return {
		kind = "Forge",
		wood = P.woodLight,
		dark = P.wood,
		trim = P.bronze,
		metal = P.iron,
		cloth = P.cloth,
		cloth2 = P.leather,
		linen = P.stoneLight,
		stone = P.stone,
		glow = P.glow,
		leaf = P.gold,
		woodMat = M.WoodPlanks,
	}
end

-- an NPC who works at a piece: stands in front of it, facing it; slides sideways when that floor is taken
local function workerAt(c: Ctx, m: Model?, ahead: number, role: string)
	if m then
		local l = c.room.cf:ToObjectSpace(m:GetPivot())
		for _, side in { 0, 1.8, -1.8, 3.6, -3.6 } do
			local p = l * CFrame.new(side, 0, ahead)
			if standFree(c, p.X, p.Z) then
				local face = l * CFrame.new(side * 0.5, 0, 0)
				npcSpot(c, p.X, p.Z, face.X, face.Z, role)
				table.insert(c.taken, { x0 = p.X - 0.9, x1 = p.X + 0.9, z0 = p.Z - 0.9, z1 = p.Z + 0.9 })
				return
			end
		end
	end
	-- no room beside the piece (or it did not fit): the worker still stands somewhere free on the floor, facing the room
	for _, s in floorSpots(c, 3) do
		if standFree(c, s.X, s.Y) then
			npcSpot(c, s.X, s.Y, 0, 0, role)
			table.insert(c.taken, { x0 = s.X - 0.9, x1 = s.X + 0.9, z0 = s.Y - 0.9, z1 = s.Y + 0.9 })
			return
		end
	end
end

-- a stool or cushion seat on its own: a loose piece with its sit prompt
local function stool(c: Ctx, x: number, z: number, yaw: number): Model?
	local t = T(c)
	return place(c, "Stool", x, z, yaw, 2, 2, 2.4, function(m, at)
		if t.kind == "Moon" then
			bx(m, at * CFrame.new(0, 0.2, 0), Vector3.new(2, 0.4, 2), t.cloth, M.Fabric)
			bx(m, at * CFrame.new(0, 0.42, 0), Vector3.new(1.4, 0.04, 1.4), c.pal.cloth, M.Fabric)
			seat(c, m, at * CFrame.new(0, 0.3, 0))
		else
			cyl(m, at * CFrame.new(0, 0.85, 0), 1.6, 1.7, t.dark, t.woodMat, true)
			cyl(m, at * CFrame.new(0, 1.78, 0), 1.7, 0.2, if t.kind == "Elder" then t.cloth else t.cloth2, M.Fabric)
			seat(c, m, at * CFrame.new(0, 1.8, 0))
		end
	end)
end

-- a bed against a wall, head to the wall; you can sit on its edge
local function bed(c: Ctx, wall: string, t0: number): Model?
	local t = T(c)
	local low = t.kind == "Moon"
	local m = placeWall(c, "Bed", wall, t0, 8.4, 5.2, 8.4, if low then 2 else 5, function(m, at)
		local base = at * CFrame.new(0, 0, 0.2)
		if low then
			-- a futon on a low tatami platform, quilt folded back, a buckwheat pillow
			bx(m, base * CFrame.new(0, 0.35, 0), Vector3.new(5, 0.7, 8), t.dark, M.Wood, true)
			bx(m, base * CFrame.new(0, 0.72, 0), Vector3.new(4.8, 0.06, 7.8), c.pal.tatami, M.Fabric)
			bx(m, base * CFrame.new(0, 0.95, 0.1), Vector3.new(4, 0.4, 7), t.linen, M.Fabric, true)
			bx(m, base * CFrame.new(0, 1.25, 1.4), Vector3.new(4.2, 0.3, 4.6), t.cloth, M.Fabric)
			bx(m, base * CFrame.new(0, 1.42, 1.4), Vector3.new(4.22, 0.06, 0.4), c.pal.cloth, M.Fabric)
			bx(m, base * CFrame.new(0, 1.3, -2.7), Vector3.new(2.2, 0.5, 1.1), t.linen:Lerp(t.cloth, 0.15), M.Fabric)
			seat(c, m, base * CFrame.new(1.4, 1.1, 2.6) * CFrame.Angles(0, math.pi / 2, 0))
		else
			local frameMat = if t.kind == "Forge" then M.Slate else t.woodMat
			local frameCol = if t.kind == "Forge" then c.pal.basaltMid else t.dark
			sw(bx(m, base * CFrame.new(0, 0.9, 0), Vector3.new(5, 1, 8), frameCol, frameMat, true))
			sw(bx(m, base * CFrame.new(0, 1.65, 0.1), Vector3.new(4.6, 0.5, 7.6), t.linen, M.Fabric, true))
			sw(bx(m, base * CFrame.new(0, 1.98, 1.2), Vector3.new(4.8, 0.2, 5.2), t.cloth, M.Fabric))
			sw(bx(m, base * CFrame.new(0, 2.05, -1.42), Vector3.new(4.8, 0.12, 0.4), t.cloth2, M.Fabric))
			sw(bx(m, base * CFrame.new(0, 2.15, -2.9), Vector3.new(2.6, 0.55, 1.2), t.linen, M.Fabric))
			-- headboard
			sw(bx(m, base * CFrame.new(0, 2.6, -3.85), Vector3.new(5.2, 3.6, 0.35), t.dark, t.woodMat, true))
			sw(bx(m, base * CFrame.new(0, 4.5, -3.85), Vector3.new(5.4, 0.3, 0.5), t.trim, M.Metal))
			for _, s in { -1, 1 } do
				sw(cyl(m, base * CFrame.new(s * 2.45, 2.3, -3.8), 0.45, 4.6, t.dark, t.woodMat, true))
				sw(cyl(m, base * CFrame.new(s * 2.45, 1.3, 3.8), 0.4, 2.6, t.dark, t.woodMat, true))
			end
			local modelled = swapProps(m, base, {
				{ "BedFrame", if t.kind == "Forge" then c.pal.wood else t.dark, t.woodMat },
				{ "BedTrim", t.trim, M.Metal },
				{ "BedLinen", t.linen, M.Fabric },
				{ "BedQuilt", t.cloth, M.Fabric },
				{ "BedFold", t.cloth2, M.Fabric },
			})
			local leafY = if modelled then 4.94 else 4.95
			if t.kind == "Elder" then
				for i = -1, 1 do
					wedge(m, base * CFrame.new(i * 1.3, leafY, -3.85), Vector3.new(0.12, 0.8, 0.9), t.leaf, M.Grass)
				end
			elseif t.kind == "Forge" then
				-- a fur thrown across the foot
				bx(m, base * CFrame.new(0, if modelled then 2.11 else 2.12, 2.8), Vector3.new(5.1, 0.16, 2.2), c.pal.leather, M.Fabric)
			end
			seat(c, m, base * CFrame.new(1.7, 1.9, 2.3) * CFrame.Angles(0, math.pi / 2, 0))
		end
	end, nil)
	return m
end

-- a wardrobe or chest of drawers against a wall
local function wardrobe(c: Ctx, wall: string, t0: number): Model?
	local t = T(c)
	local h = math.min(c.room.h - 2, 7)
	return placeWall(c, "Wardrobe", wall, t0, 2.4, 4.4, 2.4, h, function(m, at)
		if t.kind == "Moon" then
			-- a stepped tansu chest
			bx(m, at * CFrame.new(-0.9, 1.6, 0), Vector3.new(2.6, 3.2, 2.2), t.dark, M.Wood, true)
			bx(m, at * CFrame.new(1.3, 2.6, 0), Vector3.new(1.8, 5.2, 2.2), t.dark, M.Wood, true)
			for row = 0, 2 do
				bx(m, at * CFrame.new(-0.9, 0.55 + row * 1, 1.12), Vector3.new(2.4, 0.85, 0.04), t.wood, M.Wood)
				bx(m, at * CFrame.new(-0.9, 0.55 + row * 1, 1.16), Vector3.new(0.5, 0.12, 0.06), t.metal, M.Metal)
			end
			for row = 0, 4 do
				bx(m, at * CFrame.new(1.3, 0.55 + row * 1, 1.12), Vector3.new(1.6, 0.85, 0.04), t.wood, M.Wood)
				bx(m, at * CFrame.new(1.3, 0.55 + row * 1, 1.16), Vector3.new(0.4, 0.12, 0.06), t.metal, M.Metal)
			end
		else
			bx(m, at * CFrame.new(0, h / 2, 0), Vector3.new(4.2, h, 2.2), t.dark, t.woodMat, true)
			for _, s in { -1, 1 } do
				bx(m, at * CFrame.new(s * 1.02, h / 2 + 0.2, 1.12), Vector3.new(1.9, h - 1.2, 0.06), t.wood, t.woodMat)
				bx(m, at * CFrame.new(s * 0.25, h / 2 + 0.2, 1.18), Vector3.new(0.14, 0.7, 0.08), t.trim, M.Metal)
			end
			bx(m, at * CFrame.new(0, h + 0.15, 0.1), Vector3.new(4.5, 0.3, 2.5), t.trim, M.Metal)
			if t.kind == "Elder" then
				ball(m, at * CFrame.new(0, h + 0.5, 0.2), 0.6, t.leaf, M.Grass)
			end
		end
	end)
end

-- a lidded chest at the foot of something, or anywhere on the floor
local function chest(c: Ctx, x: number, z: number, yaw: number): Model?
	local t = T(c)
	return place(c, "Chest", x, z, yaw, 3.4, 2.2, 2.4, function(m, at)
		bx(m, at * CFrame.new(0, 0.8, 0), Vector3.new(3.2, 1.6, 2), t.dark, t.woodMat, true)
		cylX(m, at * CFrame.new(0, 1.6, 0), 2, 3.2, t.wood, t.woodMat)
		for _, s in { -1.2, 1.2 } do
			bx(m, at * CFrame.new(s, 1.1, 0), Vector3.new(0.2, 2.25, 2.1), t.trim, M.Metal)
		end
		bx(m, at * CFrame.new(0, 1.4, 1.02), Vector3.new(0.45, 0.5, 0.08), t.metal, M.Metal)
	end)
end

-- a hearth for a home: Moonmere keeps a sunken irori with a kettle on a hook, the others a wall fireplace
local function irori(c: Ctx, x: number, z: number): Model?
	local t = T(c)
	local m = place(c, "Irori", x, z, 0, 9, 9, 3, function(m, at)
		bx(m, at * CFrame.new(0, 0.25, 0), Vector3.new(4.4, 0.5, 4.4), t.dark, M.Wood, true)
		bx(m, at * CFrame.new(0, 0.3, 0), Vector3.new(3.4, 0.5, 3.4), c.pal.stone, M.Sand)
		for i = 1, 5 do
			ball(m, at * CFrame.new(c.rng:NextNumber(-0.6, 0.6), 0.55, c.rng:NextNumber(-0.6, 0.6)), 0.45, c.pal.light, M.Neon)
		end
		for _, a in { 0.3, 1.9, 3.4 } do
			cylX(m, at * CFrame.new(0, 0.65, 0) * CFrame.Angles(0, a, 0.08), 0.25, 1.8, t.dark, M.Wood)
		end
		local glow = ball(m, at * CFrame.new(0, 0.9, 0), 0.5, c.pal.light, M.Neon)
		glow.Transparency = 0.7
		fillLight(c, glow, c.pal.light, 12, 0.7)
		local top = c.room.h - 0.2
		bx(m, at * CFrame.new(0, (top + 3.4) / 2, 0), Vector3.new(0.1, top - 3.4, 0.1), t.dark, M.Wood)
		bx(m, at * CFrame.new(0, 3.6, 0), Vector3.new(1.2, 0.25, 0.25), t.dark, M.Wood)
		ball(m, at * CFrame.new(0, 2.5, 0), 1.3, c.pal.lacquerDark, M.Metal)
		cyl(m, at * CFrame.new(0, 3.15, 0), 0.5, 0.2, c.pal.lacquerDark, M.Metal)
		bx(m, at * CFrame.new(0.75, 2.6, 0) * CFrame.Angles(0, 0, -0.6), Vector3.new(0.6, 0.16, 0.16), c.pal.lacquerDark, M.Metal)
		for k = 0, 3 do
			local sat = at * CFrame.Angles(0, k * math.pi / 2, 0) * CFrame.new(0, 0, 3.4) * CFrame.Angles(0, 0, 0)
			bx(m, sat * CFrame.new(0, 0.2, 0), Vector3.new(2, 0.4, 2), t.cloth, M.Fabric)
			seat(c, m, sat * CFrame.new(0, 0.3, 0))
		end
	end)
	return m
end

local function fireplace(c: Ctx, wall: string, t0: number): Model?
	local t = T(c)
	local P = c.pal
	return placeWall(c, "Fireplace", wall, t0, 3, 7, 3, 9, function(m, at)
		bx(m, at * CFrame.new(0, 3.4, -0.6), Vector3.new(7, 6.8, 1.8), t.stone, M.Cobblestone, true)
		bx(m, at * CFrame.new(0, 1.6, 0.32), Vector3.new(3.6, 3.2, 0.4), if P.basalt then P.basalt else t.dark, M.Slate)
		bx(m, at * CFrame.new(0, 3.9, 0.45), Vector3.new(6.2, 0.6, 1.1), t.dark, t.woodMat, true)
		bx(m, at * CFrame.new(0, 0.3, 0.55), Vector3.new(4.8, 0.6, 1.5), t.stone, M.Slate, true)
		for i = -1, 1 do
			cylX(m, at * CFrame.new(i * 0.6, 0.8, 0.55) * CFrame.Angles(0, math.pi / 2 + i * 0.3, 0), 0.4, 2, t.dark, M.Wood)
		end
		local fire = bx(m, at * CFrame.new(0, 1.25, 0.5), Vector3.new(1.4, 0.8, 0.5), t.glow, M.Neon)
		fire.Transparency = 0.25
		fillLight(c, fire, P.light, 14, 0.75)
		-- a kettle and two cups on the mantel
		cyl(m, at * CFrame.new(-2, 4.6, 0.45), 0.8, 0.9, t.metal, M.Metal)
		for i = 1, 2 do
			cyl(m, at * CFrame.new(1.4 + i * 0.6, 4.4, 0.45), 0.36, 0.4, t.linen, M.SmoothPlastic)
		end
	end)
end

-- a bread oven or cooking range against a wall, with its fire as a fill
local function oven(c: Ctx, wall: string, t0: number): Model?
	local t = T(c)
	local P = c.pal
	local m = placeWall(c, "Oven", wall, t0, 4.6, 7, 4.6, 8, function(m, at)
		local o = at * CFrame.new(0, 0, -0.2)
		if t.kind == "Moon" then
			-- a clay kamado with two hobs, a rice pot and a kettle
			bx(m, o * CFrame.new(0, 1.5, 0), Vector3.new(6.6, 3, 3.8), t.stone, M.Plaster, true)
			bx(m, o * CFrame.new(0, 3.05, 0), Vector3.new(6.8, 0.15, 4), t.dark, M.Wood)
			for _, s in { -1.6, 1.6 } do
				bx(m, o * CFrame.new(s, 1.2, 1.92), Vector3.new(1.3, 1.1, 0.08), P.lacquerDark, M.Slate)
				local f = bx(m, o * CFrame.new(s, 1.0, 1.9), Vector3.new(0.9, 0.5, 0.08), P.light, M.Neon)
				f.Transparency = 0.3
			end
			ball(m, o * CFrame.new(-1.6, 3.6, 0), 1.6, P.lacquerDark, M.Metal)
			cyl(m, o * CFrame.new(-1.6, 4.3, 0), 1.3, 0.25, t.wood, M.Wood)
			cyl(m, o * CFrame.new(1.6, 3.6, 0), 1.2, 1, t.metal, M.Metal)
			local glow = ball(m, o * CFrame.new(0, 1.1, 1.6), 0.5, P.light, M.Neon)
			glow.Transparency = 0.8
			fillLight(c, glow, P.light, 12, 0.7)
		else
			-- a domed stone bread oven on a plinth, the mouth glowing, loaves on the peel
			sw(bx(m, o * CFrame.new(0, 1.2, 0), Vector3.new(6.6, 2.4, 4), t.stone, M.Cobblestone, true))
			local dome = sw(ball(m, o * CFrame.new(0, 2.4, -0.2), 5.6, t.stone, M.Cobblestone))
			dome.CanCollide = true
			sw(bx(m, o * CFrame.new(0, 3.2, 1.95), Vector3.new(2.2, 1.6, 0.6), if P.basalt then P.basalt else t.dark, M.Slate))
			local f = bx(m, o * CFrame.new(0, 3, 2.1), Vector3.new(1.6, 1, 0.12), t.glow, M.Neon)
			f.Transparency = 0.25
			sw(bx(m, o * CFrame.new(0, 4.15, 2.15), Vector3.new(2.6, 0.3, 0.5), t.dark, t.woodMat))
			sw(cyl(m, o * CFrame.new(1.8, 6.2, -1.2), 1, 3.2, t.stone, M.Cobblestone))
			local modelled = swapProps(m, o, {
				{ "OvenBase", t.stone, M.Slate },
				{ "OvenDome", t.stone, M.Slate },
				{ "OvenMouth", if P.basalt then P.basalt else t.dark, M.Slate },
				{ "OvenChimney", t.stone, M.Slate },
			})
			-- the modelled plinth's top is at 2.575, the blocks' at 2.4
			for i = 1, 3 do
				ball(m, o * CFrame.new(-2.6 + i * 0.5, if modelled then 2.87 else 2.55, 1.6), 0.6, P.amber or P.ale, M.SmoothPlastic)
			end
			-- wood stack beside
			for i = 0, 2 do
				for k = 0, 1 do
					cylX(m, o * CFrame.new(-2.6 + i * 0.45, 0.25 + k * 0.42, 2.5) * CFrame.Angles(0, math.pi / 2, 0), 0.4, 1.4, t.dark, M.Wood)
				end
			end
			local glow = ball(m, o * CFrame.new(0, 2.9, 2.6), 0.5, t.glow, M.Neon)
			glow.Transparency = 0.8
			fillLight(c, glow, P.light, 12, 0.75)
		end
	end)
	return m
end

-- a long work table: bread and dough, cloth and shears, or bowls and knives, with stools along one side
local function workTable(c: Ctx, x: number, z: number, yaw: number, len: number, what: string): Model?
	local t = T(c)
	local P = c.pal
	local h = if t.kind == "Moon" then 2.4 else 3.3
	return place(c, "WorkTable", x, z, yaw, len + 0.4, 6.4, 4, function(m, at)
		bx(m, at * CFrame.new(0, h - 0.15, 0), Vector3.new(len, 0.3, 2.8), t.wood, t.woodMat, true)
		for _, s in { -1, 1 } do
			bx(m, at * CFrame.new(s * (len / 2 - 0.4), (h - 0.3) / 2, 0), Vector3.new(0.4, h - 0.3, 2.4), t.dark, t.woodMat, true)
		end
		bx(m, at * CFrame.new(0, 0.6, 0), Vector3.new(len - 0.8, 0.2, 0.3), t.dark, t.woodMat)
		local top = at * CFrame.new(0, h, 0)
		local n = math.max(2, math.floor(len / 1.6))
		for i = 1, n do
			local px = -len / 2 + (i - 0.5) * (len / n)
			local k = (i * 7) % 4
			if what == "bread" then
				if k == 0 then
					bx(m, top * CFrame.new(px, 0.06, -0.2), Vector3.new(1.2, 0.12, 1.2), t.linen, M.Fabric)
					ball(m, top * CFrame.new(px, 0.35, -0.2), 0.8, t.linen, M.SmoothPlastic)
				elseif k == 1 then
					cylX(m, top * CFrame.new(px, 0.3, 0.3) * CFrame.Angles(0, 0.4, 0), 0.6, 1.2, P.amber or P.ale or t.wood, M.SmoothPlastic)
				elseif k == 2 then
					cyl(m, top * CFrame.new(px, 0.35, 0), 1.1, 0.7, t.stone, M.SmoothPlastic)
				else
					cylX(m, top * CFrame.new(px, 0.1, -0.5) * CFrame.Angles(0, 1.2, 0), 0.2, 1.4, t.dark, M.Wood)
				end
			elseif what == "cloth" then
				if k < 2 then
					bx(m, top * CFrame.new(px, 0.05, 0), Vector3.new(1.4, 0.1, 2.2), if k == 0 then t.cloth else t.cloth2, M.Fabric)
				elseif k == 2 then
					cylX(m, top * CFrame.new(px, 0.35, -0.6), 0.7, 1.4, t.linen, M.Fabric)
				else
					bx(m, top * CFrame.new(px, 0.05, 0.4) * CFrame.Angles(0, 0.6, 0), Vector3.new(0.9, 0.08, 0.16), t.metal, M.Metal)
				end
			elseif what == "books" then
				if k < 2 then
					book(m, top * CFrame.new(px, 0, -0.4) * CFrame.Angles(0, 0, math.pi / 2), if k == 0 then t.cloth else t.cloth2, 1.1, 0.3)
				elseif k == 2 then
					bx(m, top * CFrame.new(px, 0.04, 0.2), Vector3.new(1.4, 0.06, 1), c.pal.parchment or t.linen, M.Fabric)
				else
					cyl(m, top * CFrame.new(px, 0.3, 0.6), 0.4, 0.6, t.trim, M.Metal)
					ball(m, top * CFrame.new(px, 0.7, 0.6), 0.22, t.glow, M.Neon)
				end
			elseif what == "tools" then
				if k == 0 then
					-- a mallet lying across the top
					bx(m, top * CFrame.new(px, 0.06, 0.2) * CFrame.Angles(0, 0.5, 0), Vector3.new(1.3, 0.12, 0.14), t.dark, M.Wood)
					bx(m, top * CFrame.new(px + 0.5, 0.2, 0.45) * CFrame.Angles(0, 0.5, 0), Vector3.new(0.4, 0.4, 0.6), t.wood, M.Wood)
				elseif k == 1 then
					bx(m, top * CFrame.new(px, 0.12, -0.3), Vector3.new(1.4, 0.24, 0.9), t.wood, t.woodMat)
					bx(m, top * CFrame.new(px, 0.26, -0.3), Vector3.new(1.0, 0.04, 0.5), t.linen, M.Fabric)
				elseif k == 2 then
					cyl(m, top * CFrame.new(px, 0.3, 0.5), 0.5, 0.6, t.metal, M.Metal)
				else
					for q = -1, 1 do
						bx(m, top * CFrame.new(px + q * 0.25, 0.04, -0.6), Vector3.new(0.08, 0.06, 0.9), t.metal, M.Metal)
					end
				end
			else
				if k < 2 then
					cyl(m, top * CFrame.new(px, 0.2, 0), 1, 0.4, t.linen, M.SmoothPlastic)
				elseif k == 2 then
					bx(m, top * CFrame.new(px, 0.1, 0.2), Vector3.new(1.4, 0.2, 0.9), t.dark, M.Wood)
				else
					cyl(m, top * CFrame.new(px, 0.45, -0.3), 0.9, 0.9, t.metal, M.Metal)
				end
			end
		end
		local sn = math.max(1, math.floor(len / 3.2))
		for i = 1, sn do
			local sx = -len / 2 + (i - 0.5) * (len / sn)
			local sat = at * CFrame.new(sx, 0, 2.6) * CFrame.Angles(0, math.pi, 0)
			if t.kind == "Moon" then
				bx(m, sat * CFrame.new(0, 0.2, 0), Vector3.new(1.8, 0.4, 1.8), t.cloth, M.Fabric)
				seat(c, m, sat * CFrame.new(0, 0.3, 0))
			else
				cyl(m, sat * CFrame.new(0, 0.85, 0), 1.5, 1.7, t.dark, t.woodMat, true)
				cyl(m, sat * CFrame.new(0, 1.78, 0), 1.6, 0.2, t.cloth2, M.Fabric)
				seat(c, m, sat * CFrame.new(0, 1.8, 0))
			end
		end
	end)
end

-- shelves against a wall stocked by trade: loaves, cloth bolts, jars or bowls
local function wareShelf(c: Ctx, wall: string, t0: number, lenWanted: number, what: string): Model?
	local t = T(c)
	local P = c.pal
	local h = math.min(c.room.h - 1.5, 8)
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		local m = placeWall(c, "Shelf", wall, t0, 2, len, 2, h, function(m, at)
			bx(m, at * CFrame.new(0, h / 2, -0.85), Vector3.new(len, h, 0.25), t.dark, t.woodMat, true)
			for _, s in { -1, 1 } do
				bx(m, at * CFrame.new(s * (len / 2 - 0.12), h / 2, 0), Vector3.new(0.24, h, 1.9), t.dark, t.woodMat, true)
			end
			local rows = math.floor((h - 1) / 1.7)
			for row = 0, rows do
				local y = 0.4 + row * 1.7
				bx(m, at * CFrame.new(0, y, 0), Vector3.new(len, 0.18, 1.8), t.wood, t.woodMat, true)
				if row == rows then
					continue
				end
				local n = math.max(2, math.floor(len / 0.9))
				for i = 1, n do
					local px = -len / 2 + (i - 0.5) * (len / n)
					local q = (i + row * 3) % 5
					local base = at * CFrame.new(px, y + 0.09, 0.1)
					if what == "bread" then
						if q < 3 then
							cylX(m, base * CFrame.new(0, 0.3, 0) * CFrame.Angles(0, math.pi / 2, 0), 0.55, 1.1, P.amber or P.ale or t.wood, M.SmoothPlastic)
						elseif q == 3 then
							ball(m, base * CFrame.new(0, 0.35, 0), 0.7, t.linen:Lerp(P.amber or t.wood, 0.4), M.SmoothPlastic)
						end
					elseif what == "cloth" then
						cylX(m, base * CFrame.new(0, 0.38, 0) * CFrame.Angles(0, math.pi / 2, 0), 0.75, 1.5, if q == 0 then t.cloth elseif q == 1 then t.cloth2 elseif q == 2 then t.linen elseif q == 3 then t.trim else t.dark, M.Fabric)
					elseif what == "jars" then
						if q ~= 4 then
							local g = cyl(m, base * CFrame.new(0, 0.5, 0), 0.6, 1, if q % 2 == 0 then t.stone else t.linen, M.SmoothPlastic)
							g.Transparency = 0
							cyl(m, base * CFrame.new(0, 1.05, 0), 0.45, 0.12, t.trim, M.Metal)
						end
					else
						if q < 4 then
							cyl(m, base * CFrame.new(0, 0.15 + (q % 2) * 0.1, 0), 0.8, 0.3 + (q % 2) * 0.2, if q % 2 == 0 then t.linen else t.stone, M.SmoothPlastic)
						end
					end
				end
			end
		end)
		if m then
			return m
		end
	end
	c.skipped += 1
	return nil
end

-- a loom with its bench (you can sit at it)
local function loom(c: Ctx, x: number, z: number, yaw: number): Model?
	local t = T(c)
	return place(c, "Loom", x, z, yaw, 5.4, 6.4, 6, function(m, at)
		for _, s in { -1, 1 } do
			sw(bx(m, at * CFrame.new(s * 2.4, 2.8, -1.2), Vector3.new(0.35, 5.6, 0.35), t.dark, t.woodMat, true))
			sw(bx(m, at * CFrame.new(s * 2.4, 1.2, 0.4), Vector3.new(0.35, 2.4, 0.35), t.dark, t.woodMat, true))
			sw(bx(m, at * CFrame.new(s * 2.4, 2.4, -0.4), Vector3.new(0.3, 0.3, 1.9), t.dark, t.woodMat))
		end
		sw(cylX(m, at * CFrame.new(0, 5.4, -1.2), 0.45, 5.1, t.wood, t.woodMat))
		sw(cylX(m, at * CFrame.new(0, 2.4, 0.4), 0.6, 5.1, t.wood, t.woodMat))
		-- warp threads and the cloth already woven on the breast beam
		for i = 1, 14 do
			local px = -2 + (i - 0.5) * (4 / 14)
			sw(bx(m, at * CFrame.new(px, 3.9, -0.4) * CFrame.Angles(math.atan2(1.6, 3), 0, 0), Vector3.new(0.04, 3.4, 0.04), t.linen, M.Fabric))
		end
		sw(bx(m, at * CFrame.new(0, 2.75, 0.3) * CFrame.Angles(math.atan2(1.6, 3), 0, 0), Vector3.new(4, 0.9, 0.06), t.cloth, M.Fabric))
		sw(bx(m, at * CFrame.new(0, 3.05, 0.15) * CFrame.Angles(math.atan2(1.6, 3), 0, 0), Vector3.new(4, 0.2, 0.07), t.trim, M.Fabric))
		sw(bx(m, at * CFrame.new(0, 3.6, -0.3), Vector3.new(4.8, 0.2, 0.3), t.dark, t.woodMat))
		sw(bx(m, at * CFrame.new(1.2, 3.1, 0.1), Vector3.new(1.2, 0.2, 0.3), t.wood, M.Wood))
		-- bench
		sw(bx(m, at * CFrame.new(0, 1.1, 2.3), Vector3.new(3.6, 0.3, 1.3), t.wood, t.woodMat, true))
		for _, s in { -1.5, 1.5 } do
			sw(bx(m, at * CFrame.new(s, 0.5, 2.3), Vector3.new(0.3, 1, 1.1), t.dark, t.woodMat, true))
		end
		swapProps(m, at, {
			{ "LoomFrame", t.dark, t.woodMat },
			{ "LoomWarp", t.linen, M.Fabric },
			{ "LoomCloth", t.cloth, M.Fabric },
		})
		seat(c, m, at * CFrame.new(0, 1.25, 2.3) * CFrame.Angles(0, math.pi, 0))
	end)
end

-- a dress form with a robe on it
local function dressForm(c: Ctx, x: number, z: number, yaw: number): Model?
	local t = T(c)
	return place(c, "DressForm", x, z, yaw, 2.4, 2.4, 6, function(m, at)
		cyl(m, at * CFrame.new(0, 0.15, 0), 1.8, 0.3, t.dark, t.woodMat, true)
		cyl(m, at * CFrame.new(0, 1.6, 0), 0.25, 3, t.dark, t.woodMat, true)
		local robe = if c.rng:NextNumber() < 0.5 then t.cloth else t.cloth2
		bx(m, at * CFrame.new(0, 3.9, 0), Vector3.new(1.8, 2, 1), robe, M.Fabric)
		wedge(m, at * CFrame.new(0, 2.2, 0) * CFrame.Angles(0, 0, 0), Vector3.new(2.2, 1.4, 1.1), robe, M.Fabric)
		bx(m, at * CFrame.new(0, 3.2, 0), Vector3.new(1.9, 0.3, 1.05), t.trim, M.Fabric)
		ball(m, at * CFrame.new(0, 5.05, 0), 0.7, t.dark, t.woodMat)
	end)
end

-- the house shrine: Elderwood a sapling on a living-wood altar, Moonmere a kamidana over an offering box, the Forge
-- an anvil altar between rune stones. Its glow is a fill.
local function altar(c: Ctx, wall: string, t0: number): Model?
	local t = T(c)
	local P = c.pal
	local m = placeWall(c, "Altar", wall, t0, 4, 8, 4, math.min(c.room.h - 1, 9), function(m, at)
		local glowPart: BasePart
		if t.kind == "Moon" then
			bx(m, at * CFrame.new(0, 5.6, -1.3), Vector3.new(6, 0.25, 1.4), t.wood, M.Wood, true)
			bx(m, at * CFrame.new(0, 6.5, -1.4), Vector3.new(2.4, 1.6, 1), t.wood, M.Wood)
			wedge(m, at * CFrame.new(0, 7.6, -1.4), Vector3.new(3, 0.7, 1.4), t.dark, M.Wood)
			for _, s in { -2.4, 2.4 } do
				cyl(m, at * CFrame.new(s, 6.2, -1.2), 0.5, 1, t.linen, M.SmoothPlastic)
				bx(m, at * CFrame.new(s, 5.1, -1.45), Vector3.new(0.2, 1, 0.2), t.dark, M.Wood)
			end
			bx(m, at * CFrame.new(0, 5.25, -0.65), Vector3.new(5.6, 0.08, 0.08), P.lacquer, M.Fabric)
			for i = -2, 2 do
				bx(m, at * CFrame.new(i * 1.1, 4.95, -0.62), Vector3.new(0.3, 0.6, 0.03), t.linen, M.Fabric)
			end
			-- offering box and bell rope
			bx(m, at * CFrame.new(0, 1.2, 0.6), Vector3.new(4, 2.4, 2), t.dark, M.Wood, true)
			for i = -4, 4 do
				bx(m, at * CFrame.new(i * 0.42, 2.42, 0.6), Vector3.new(0.12, 0.06, 1.9), t.wood, M.Wood)
			end
			bx(m, at * CFrame.new(1.7, 4.2, 0.3), Vector3.new(0.18, 3.6, 0.18), P.lacquer, M.Fabric)
			ball(m, at * CFrame.new(1.7, 6.1, 0.3), 0.7, t.trim, M.Metal)
			glowPart = cyl(m, at * CFrame.new(0, 6.5, -0.85), 0.5, 0.6, P.lantern, M.Neon)
			glowPart.Name = "Paper"
		elseif t.kind == "Elder" then
			bx(m, at * CFrame.new(0, 1.4, -0.2), Vector3.new(6, 2.8, 3), P.bark, M.Wood, true)
			bx(m, at * CFrame.new(0, 2.9, -0.2), Vector3.new(6.4, 0.3, 3.3), t.wood, M.Wood, true)
			bx(m, at * CFrame.new(0, 3.08, -0.2), Vector3.new(6, 0.08, 3), t.cloth, M.Grass)
			cyl(m, at * CFrame.new(0, 3.6, -0.6), 1.6, 1.1, t.stone, M.Slate)
			cyl(m, at * CFrame.new(0, 5.1, -0.6), 0.35, 2.4, P.bark, M.Wood)
			for i = 1, 6 do
				local a = i / 6 * math.pi * 2
				ball(m, at * CFrame.new(math.cos(a) * 0.9, 6.3 + (i % 2) * 0.4, -0.6 + math.sin(a) * 0.9), 1.2, if i % 2 == 0 then t.leaf else P.leafDeep, M.Grass)
			end
			glowPart = ball(m, at * CFrame.new(0, 6.6, -0.6), 0.6, P.spirit, M.Neon)
			glowPart.Transparency = 0.2
			for _, s in { -2.2, 2.2 } do
				cyl(m, at * CFrame.new(s, 3.3, 0.3), 0.8, 0.3, t.trim, M.Metal)
				ball(m, at * CFrame.new(s, 3.55, 0.3), 0.5, P.amber, M.SmoothPlastic)
			end
		else
			bx(m, at * CFrame.new(0, 0.6, 0), Vector3.new(6.4, 1.2, 3.4), P.basaltMid, M.Slate, true)
			bx(m, at * CFrame.new(0, 1.6, 0), Vector3.new(2.4, 0.8, 1.4), P.iron, M.Metal, true)
			bx(m, at * CFrame.new(0, 2.25, 0), Vector3.new(3.4, 0.5, 1.2), P.iron, M.Metal, true)
			wedge(m, at * CFrame.new(-2.1, 2.25, 0) * CFrame.Angles(0, -math.pi / 2, 0), Vector3.new(1.2, 0.5, 0.8), P.iron, M.Metal)
			for _, s in { -2.6, 2.6 } do
				bx(m, at * CFrame.new(s, 2.4, -0.6), Vector3.new(1, 3.6, 0.8), P.stone, M.Slate, true)
				local rune = bx(m, at * CFrame.new(s, 2.8, -0.18), Vector3.new(0.35, 1.4, 0.06), P.rune, M.Neon)
				rune.Transparency = 0.2
			end
			sword(m, at * CFrame.new(0, 2.55, -0.2) * CFrame.Angles(0, 0, math.pi / 2), P, 3.2)
			glowPart = cyl(m, at * CFrame.new(0, 1.35, 1.2), 1, 0.3, P.ember, M.Neon)
		end
		fillLight(c, glowPart, if t.kind == "Elder" then P.spirit:Lerp(P.light, 0.5) else P.light, 12, 0.6)
	end)
	return m
end

-- rows of seating facing the altar: cushions in Moonmere, root benches in Elderwood, stone benches in the Forge. A
-- side cut by the walk lane from an off-centre door gets a shorter pew pushed to the wall instead.
local function pews(c: Ctx, rows: number)
	local t = T(c)
	local r = c.room
	local full = math.min(r.w * 0.32, 8)
	for i = 1, rows do
		local z = -r.d / 2 + 7.4 + (i - 1) * 3.8
		for _, s in { -1, 1 } do
			for _, len in { full, full * 0.6 } do
				local x = s * (r.w / 2 - 1.2 - len / 2)
				if len == full then
					x = s * (full / 2 + 2.2)
				end
				local placed = place(c, "Pew", x, z, 0, len, 2.6, 3, function(m, at)
					if t.kind == "Moon" then
						local n = math.max(1, math.floor(len / 2.4))
						for k = 1, n do
							local kx = -len / 2 + (k - 0.5) * (len / n)
							bx(m, at * CFrame.new(kx, 0.2, 0), Vector3.new(1.9, 0.4, 1.9), t.cloth, M.Fabric)
							seat(c, m, at * CFrame.new(kx, 0.3, 0) * CFrame.Angles(0, math.pi, 0))
						end
					else
						local mat = if t.kind == "Forge" then M.Slate else M.Wood
						local col = if t.kind == "Forge" then t.stone else c.pal.bark
						bx(m, at * CFrame.new(0, 1.3, 0), Vector3.new(len, 0.35, 1.6), col, mat, true)
						for _, e in { -1, 1 } do
							bx(m, at * CFrame.new(e * (len / 2 - 0.4), 0.6, 0), Vector3.new(0.5, 1.2, 1.4), col, mat, true)
						end
						bx(m, at * CFrame.new(0, 1.5, 0), Vector3.new(len - 0.3, 0.08, 1.4), t.cloth, M.Fabric)
						local n = math.max(1, math.floor(len / 2.6))
						for k = 1, n do
							seat(c, m, at * CFrame.new(-len / 2 + (k - 0.5) * (len / n), 1.55, 0) * CFrame.Angles(0, math.pi, 0))
						end
					end
				end)
				if placed then
					break
				end
			end
		end
	end
end

-- a stack of offering casks wrapped in paper and rope, the way Kyoto shrines show gifted sake
local function offeringCasks(c: Ctx, wall: string, t0: number)
	local P = c.pal
	placeWall(c, "OfferingCasks", wall, t0, 2.4, 6.4, 2.4, 5, function(m, at)
		bx(m, at * CFrame.new(0, 0.2, 0), Vector3.new(6.4, 0.4, 2.4), P.timber, M.Wood, true)
		for row = 0, 1 do
			local n = if row == 0 then 3 else 2
			for k = 1, n do
				local x = (k - (n + 1) / 2) * 2.05
				local b = at * CFrame.new(x, 0.4 + row * 2.05, 0)
				barrel(m, b, 2, 2, P.plaster, P.indigo, row == 0)
				bx(m, b * CFrame.new(0, 1, 1.02), Vector3.new(1.2, 1.3, 0.04), P.parchment, M.Fabric)
				bx(m, b * CFrame.new(0, 1.1, 1.05), Vector3.new(0.14, 0.8, 0.02), P.lacquer, M.SmoothPlastic)
			end
		end
	end)
end

-- a wooden bath tub with its water, a step and a bucket; Moonmere bath houses
local function tub(c: Ctx, x: number, z: number, w: number, d: number): Model?
	local t = T(c)
	local P = c.pal
	return place(c, "Tub", x, z, 0, w + 2.4, d + 2.4, 3, function(m, at)
		bx(m, at * CFrame.new(0, 0.15, 0), Vector3.new(w + 2, 0.3, d + 2), t.stone, M.Slate, true)
		for _, s in { -1, 1 } do
			sw(bx(m, at * CFrame.new(s * (w / 2), 1.4, 0), Vector3.new(0.5, 2.5, d + 0.5), t.wood, M.Wood, true))
			sw(bx(m, at * CFrame.new(0, 1.4, s * (d / 2)), Vector3.new(w + 0.5, 2.5, 0.5), t.wood, M.Wood, true))
		end
		sw(bx(m, at * CFrame.new(0, 2.7, -d / 2), Vector3.new(w + 0.7, 0.14, 0.7), t.dark, M.Wood))
		sw(bx(m, at * CFrame.new(0, 2.7, d / 2), Vector3.new(w + 0.7, 0.14, 0.7), t.dark, M.Wood))
		-- the modelled tub is 8 x 6, stretched to this size (staves and bands keep reading as staves)
		swapProps(m, at, {
			{ "TubStaves", t.wood, M.Wood },
			{ "TubBands", t.trim, M.Metal },
			{ "TubRim", t.dark, M.Wood },
		}, Vector3.new(w / 8, 1, d / 6))
		local water = bx(m, at * CFrame.new(0, 2.15, 0), Vector3.new(w - 0.5, 0.1, d - 0.5), P.indigo or P.glass or P.steel, M.Glass)
		water.Transparency = 0.35
		-- a step at the near side and a bucket on it
		bx(m, at * CFrame.new(0, 0.55, d / 2 + 0.85), Vector3.new(2.4, 0.5, 1), t.dark, M.Wood, true)
		cyl(m, at * CFrame.new(w / 2 + 0.6, 0.9, d / 2 + 0.6), 1.1, 1, t.wood, M.Wood)
		cyl(m, at * CFrame.new(w / 2 + 0.6, 1.0, d / 2 + 0.6), 1.15, 0.12, t.trim, M.Metal)
		-- seat on the rim to dangle your feet
		seat(c, m, at * CFrame.new(-w / 4, 2.75, d / 2) * CFrame.Angles(0, 0, 0))
		seat(c, m, at * CFrame.new(w / 4, 2.75, d / 2) * CFrame.Angles(0, 0, 0))
	end)
end

-- a stack of wash buckets and stools, bath house dressing
local function washStation(c: Ctx, wall: string, t0: number): Model?
	local t = T(c)
	return placeWall(c, "WashStation", wall, t0, 2.6, 6, 2.6, 4, function(m, at)
		bx(m, at * CFrame.new(0, 1.5, -1), Vector3.new(6, 3, 0.4), t.dark, M.Wood, true)
		bx(m, at * CFrame.new(0, 3.1, -0.9), Vector3.new(6.2, 0.2, 0.7), t.wood, M.Wood)
		for i = -1, 1 do
			cyl(m, at * CFrame.new(i * 2, 3.5, -0.9), 0.9, 0.7, t.wood, M.Wood)
			cyl(m, at * CFrame.new(i * 2, 0.4, 0.3), 1.1, 0.8, t.wood, M.Wood)
			cyl(m, at * CFrame.new(i * 2, 0.45, 0.3), 1.15, 0.1, t.trim, M.Metal)
		end
		bx(m, at * CFrame.new(-2.6, 2.4, -0.7), Vector3.new(0.12, 1.4, 0.12), t.metal, M.Metal)
	end)
end

-- a cloth curtain hung across part of a room (noren in Moonmere, woven hangings elsewhere)
local function curtain(c: Ctx, x: number, z: number, yaw: number, len: number)
	local t = T(c)
	local y = math.min(c.room.h - 0.5, 9)
	hang(c, "Curtain", x, z, yaw, y, function(m, at)
		bx(m, at, Vector3.new(len, 0.2, 0.2), t.dark, M.Wood)
		local n = math.max(2, math.floor(len / 1.6))
		for i = 1, n do
			local px = -len / 2 + (i - 0.5) * (len / n)
			bx(m, at * CFrame.new(px, -1.5, 0), Vector3.new(len / n - 0.1, 2.8, 0.05), if i % 2 == 0 then t.cloth else t.cloth:Lerp(t.dark, 0.25), M.Fabric)
		end
		bx(m, at * CFrame.new(0, -1, 0.04), Vector3.new(len * 0.3, 0.6, 0.03), t.linen, M.Fabric)
	end)
end

-- a writing desk with a seat for a scribe (Elderwood and Forge; Moonmere keeps its own low writing desk)
local function scribeDesk(c: Ctx, x: number, z: number, yaw: number): Model?
	local t = T(c)
	local P = c.pal
	return place(c, "ScribeDesk", x, z, yaw, 5, 5.4, 4, function(m, at)
		bx(m, at * CFrame.new(0, 3, 0), Vector3.new(4.6, 0.25, 2.4), t.wood, t.woodMat, true)
		bx(m, at * CFrame.new(0, 3.4, -1), Vector3.new(4.6, 0.6, 0.4), t.dark, t.woodMat)
		for _, s in { -1, 1 } do
			bx(m, at * CFrame.new(s * 2, 1.45, 0), Vector3.new(0.4, 2.9, 2.2), t.dark, t.woodMat, true)
		end
		bx(m, at * CFrame.new(-0.3, 3.15, 0.2), Vector3.new(1.8, 0.04, 1.2), P.parchment or t.linen, M.Fabric)
		cyl(m, at * CFrame.new(1.4, 3.35, -0.3), 0.4, 0.4, t.stone, M.SmoothPlastic)
		bx(m, at * CFrame.new(1.45, 3.75, -0.3) * CFrame.Angles(0, 0, 0.4), Vector3.new(0.06, 0.8, 0.14), t.linen, M.Fabric)
		book(m, at * CFrame.new(-1.8, 3.12, -0.3) * CFrame.Angles(0, 0, math.pi / 2), t.cloth, 1.2, 0.35)
		book(m, at * CFrame.new(-1.8, 3.47, -0.3) * CFrame.Angles(0, 0.2, math.pi / 2), t.cloth2, 1.1, 0.3)
		cyl(m, at * CFrame.new(0.8, 3.3, -0.7), 0.3, 0.4, t.trim, M.Metal)
		ball(m, at * CFrame.new(0.8, 3.65, -0.7), 0.2, t.glow, M.Neon)
		-- chair
		local ch = at * CFrame.new(0, 0, 2.2) * CFrame.Angles(0, math.pi, 0)
		bx(m, ch * CFrame.new(0, 1.7, 0), Vector3.new(1.8, 0.25, 1.8), t.dark, t.woodMat, true)
		bx(m, ch * CFrame.new(0, 2.9, 0.8), Vector3.new(1.8, 2.2, 0.2), t.dark, t.woodMat)
		bx(m, ch * CFrame.new(0, 0.8, 0), Vector3.new(1.4, 1.6, 1.4), t.dark, t.woodMat, true)
		bx(m, ch * CFrame.new(0, 1.86, 0), Vector3.new(1.6, 0.1, 1.6), t.cloth, M.Fabric)
		seat(c, m, ch * CFrame.new(0, 1.9, 0))
	end)
end

-- tall bookcases along a wall
local function bookcase(c: Ctx, wall: string, t0: number, lenWanted: number): Model?
	local t = T(c)
	local h = math.min(c.room.h - 1, 10)
	for _, k in { 1, 0.75, 0.55 } do
		local len = lenWanted * k
		local m = placeWall(c, "Bookcase", wall, t0, 2, len, 2, h, function(m, at)
			if propsReady({ "CaseFrame", "BooksA", "BooksB", "BooksC" }) then
				-- modelled bays side by side, each 3 to 4.5 studs: one invisible collider for the whole case, and the
				-- book tones turn over from bay to bay so neighbouring bays do not match
				local col = bx(m, at * CFrame.new(0, h / 2, -0.05), Vector3.new(len, h, 1.9), t.dark, t.woodMat, true, "Block")
				col.Transparency = 1
				col.CastShadow = false
				local cols = math.max(1, math.floor(len / 3))
				local cw = len / cols
				local tones = { t.cloth, t.cloth2, t.linen }
				local k = Vector3.new(cw / 3.8, h / 9.02, 1)
				for q = 1, cols do
					local bay = at * CFrame.new(-len / 2 + (q - 0.5) * cw, 0, 0)
					local r0 = (q + c.rng:NextInteger(0, 2)) % 3
					swapProps(m, bay, {
						{ "CaseFrame", t.dark, t.woodMat },
						{ "BooksA", tones[r0 + 1], M.Fabric },
						{ "BooksB", tones[(r0 + 1) % 3 + 1], M.Fabric },
						{ "BooksC", tones[(r0 + 2) % 3 + 1], M.Fabric },
					}, k)
				end
				if t.kind == "Elder" then
					bx(m, at * CFrame.new(0, h + 0.08, 0.05), Vector3.new(len, 0.16, 2.1), c.pal.moss, M.Grass)
				end
				return
			end
			bx(m, at * CFrame.new(0, h / 2, -0.85), Vector3.new(len, h, 0.25), t.dark, t.woodMat, true)
			local cols = math.max(1, math.floor(len / 3))
			for q = 0, cols do
				bx(m, at * CFrame.new(-len / 2 + q * (len / cols), h / 2, 0), Vector3.new(0.25, h, 1.9), t.dark, t.woodMat, true)
			end
			local rows = math.floor((h - 0.6) / 1.75)
			for row = 0, rows do
				local y = 0.3 + row * 1.75
				bx(m, at * CFrame.new(0, y, 0), Vector3.new(len, 0.16, 1.8), t.wood, t.woodMat, true)
				if row == rows then
					continue
				end
				local x0 = -len / 2 + 0.35
				while x0 < len / 2 - 0.5 do
					local th = c.rng:NextNumber(0.28, 0.48)
					local hh = c.rng:NextNumber(0.95, 1.4)
					local q = c.rng:NextInteger(1, 5)
					if q ~= 5 then
						book(m, at * CFrame.new(x0, y + 0.08, 0.1), if q == 1 then t.cloth elseif q == 2 then t.cloth2 elseif q == 3 then t.dark else t.linen, hh, th)
					end
					x0 += th + 0.05
				end
			end
			if t.kind == "Elder" then
				bx(m, at * CFrame.new(0, h - 0.1, 0.2), Vector3.new(len + 0.2, 0.2, 2.2), c.pal.moss, M.Grass)
			end
		end)
		if m then
			return m
		end
	end
	c.skipped += 1
	return nil
end

-- the room's lanterns in its homeland's own style
local function lamps(c: Ctx, spots: { Vector2 })
	local t = T(c)
	for i, s in spots do
		if t.kind == "Moon" then
			moonLantern(c, s.X, s.Y, true)
		elseif t.kind == "Elder" then
			elderLantern(c, s.X, s.Y, true)
		else
			chandelier(c, s.X, s.Y, 2.2, i == 1)
		end
	end
end

-- a small counter for a shop that pours or sells: reuses each homeland's own counter builder
local function shopCounter(c: Ctx, wall: string, t0: number, lenWanted: number, wares: string, menu: string?)
	local t = T(c)
	if t.kind == "Moon" then
		if menu then
			sakeCounter(c, wall, t0, lenWanted, menu)
		else
			charmCounter(c, wall, t0, lenWanted)
		end
	elseif t.kind == "Elder" then
		elderCounter(c, wall, t0, lenWanted, wares, menu)
	else
		forgeCounter(c, wall, t0, lenWanted, if wares == "tea" then "mugs" else "books", menu)
	end
end

local function ground(c: Ctx, w: number, d: number)
	local t = T(c)
	if t.kind == "Moon" then
		rug(c, 0, 0, 0, w, d, c.pal.indigo, c.pal.cloth)
	elseif t.kind == "Elder" then
		rug(c, 0, 0, 0, w, d, c.pal.moss, c.pal.gold)
	else
		rug(c, 0, 0, 0, w, d, c.pal.cloth, c.pal.bronze)
	end
end

-- a bakery and kitchen: oven at the back, flour and dough on a long table, loaves on shelves, a small counter that
-- pours a drink with the bread
local function bakery(c: Ctx, o: any, menu: string)
	local r = c.room
	local a, b = sides(c)
	local ov = oven(c, "back", (if a == "left" then -1 else 1) * r.w * 0.2)
	workerAt(c, ov, 3.6, "Baker")
	wareShelf(c, a, -r.d * 0.12, math.min(r.d * 0.45, 10), "bread")
	shopCounter(c, b, r.d * 0.12, math.min(r.d * 0.4, 9), "tea", o.menu or menu)
	for _, s in floorSpots(c, 4) do
		if workTable(c, s.X, s.Y, 0, math.min(r.w * 0.35, 9), "bread") or workTable(c, s.X, s.Y, 90, 6, "bread") then
			break
		end
	end
	wareShelf(c, "back", (if a == "left" then 1 else -1) * r.w * 0.28, math.min(r.w * 0.28, 8), "jars")
	local n = 0
	for _, s in floorSpots(c, 4) do
		if n >= 2 then
			break
		end
		if stool(c, s.X, s.Y, c.rng:NextNumber(0, 360)) then
			n += 1
		end
	end
	lamps(c, { Vector2.new(-r.w * 0.2, 0), Vector2.new(r.w * 0.2, -r.d * 0.15) })
end

-- a scribe's room or small library: bookcases along the walls, reading tables with seats, a desk for the scribe
local function scribe(c: Ctx, o: any)
	local r = c.room
	local t = T(c)
	local a, b = sides(c)
	if t.kind == "Moon" then
		scrollShelf(c, "back", (if a == "left" then -1 else 1) * r.w * 0.2, math.min(r.w * 0.45, 14))
		scrollShelf(c, a, -r.d * 0.1, math.min(r.d * 0.55, 13))
		bookcase(c, b, -r.d * 0.15, math.min(r.d * 0.45, 10))
		local desks = 0
		for _, s in floorSpots(c, 4) do
			if desks >= 3 then
				break
			end
			local before = c.seats
			writingDesk(c, s.X, s.Y, 0)
			if c.seats > before then
				desks += 1
			end
		end
		hangingScroll(c, b, r.d * 0.3, "moon")
	else
		bookcase(c, "back", 0, math.min(r.w * 0.7, 18))
		bookcase(c, a, -r.d * 0.1, math.min(r.d * 0.55, 12))
		local desk = scribeDesk(c, (if a == "left" then 1 else -1) * r.w * 0.22, -r.d * 0.12, 0)
		workerAt(c, desk, -2.4, "Scribe")
		local n = 0
		for _, s in floorSpots(c, 4) do
			if n >= 2 then
				break
			end
			if t.kind == "Elder" then
				if elderTable(c, s.X, s.Y, 3) or elderTable(c, s.X, s.Y, 2, true) then
					n += 1
				end
			elseif forgeTable(c, s.X, s.Y, 3, true) or forgeTable(c, s.X, s.Y, 3, false, true) then
				n += 1
			end
		end
		if t.kind == "Elder" then
			bookNook(c, b, r.d * 0.2, math.min(r.d * 0.35, 8))
		else
			forgeBench(c, b, r.d * 0.2, 7)
		end
	end
	ground(c, math.min(r.w * 0.4, 12), math.min(r.d * 0.4, 10))
	if c.npcs == 0 then
		for _, s in floorSpots(c, 3) do
			if standFree(c, s.X, s.Y) then
				npcSpot(c, s.X, s.Y, 0, 0, "Scribe")
				break
			end
		end
	end
	lamps(c, { Vector2.new(0, -r.d * 0.1), Vector2.new(-r.w * 0.25, r.d * 0.15) })
end

-- a weaver and tailor: a loom, cloth bolts on shelves, dress forms with robes, a cutting table and a fitting curtain
local function weaver(c: Ctx, o: any)
	local r = c.room
	local a, b = sides(c)
	wareShelf(c, "back", (if a == "left" then -1 else 1) * r.w * 0.18, math.min(r.w * 0.5, 14), "cloth")
	wareShelf(c, a, -r.d * 0.08, math.min(r.d * 0.45, 10), "cloth")
	local lm = nil
	for _, s in floorSpots(c, 4) do
		lm = loom(c, s.X, s.Y, 0) or loom(c, s.X, s.Y, 90)
		if lm then
			break
		end
	end
	workerAt(c, lm, 4.4, "Weaver")
	for _, s in floorSpots(c, 4) do
		if workTable(c, s.X, s.Y, 0, math.min(r.w * 0.3, 8), "cloth") or workTable(c, s.X, s.Y, 90, 6, "cloth") then
			break
		end
	end
	local forms = 0
	for _, s in floorSpots(c, 3) do
		if forms >= 3 then
			break
		end
		if dressForm(c, s.X, s.Y, c.rng:NextNumber(-30, 30)) then
			forms += 1
		end
	end
	curtain(c, (if a == "left" then 1 else -1) * (r.w / 2 - 3), -r.d * 0.25, 90, 5)
	ground(c, math.min(r.w * 0.4, 11), math.min(r.d * 0.35, 9))
	lamps(c, { Vector2.new(0, 0) })
end

-- a shrine room: the altar at the back, rows of seats facing it, lanterns and a keeper
local function shrine(c: Ctx, o: any)
	local r = c.room
	local t = T(c)
	local a, b = sides(c)
	local al = altar(c, "back", 0)
	workerAt(c, al, 3.6, if t.kind == "Moon" then "Shrine Keeper" elseif t.kind == "Elder" then "Grove Warden" else "Ancestor Keeper")
	pews(c, math.clamp(math.floor((r.d - 10) / 3.8), 1, 5))
	if t.kind == "Moon" then
		hangingScroll(c, a, -r.d * 0.2, "moon")
		hangingScroll(c, b, -r.d * 0.2, "sword")
		ikebana(c, (if a == "left" then -1 else 1) * (r.w / 2 - 2), -r.d / 2 + 3)
		offeringCasks(c, b, r.d * 0.05)
	elseif t.kind == "Elder" then
		fern(c, wallAt(r, a, -r.d / 2 + 2.5, 2.6))
		fern(c, wallAt(r, b, -r.d / 2 + 2.5, 2.6))
		herbBeam(c, 0, -r.d * 0.15, 0, math.min(r.w * 0.5, 12))
	else
		forgeBanner(c, a, -r.d * 0.2, "rune")
		forgeBanner(c, b, -r.d * 0.2, "anvil")
		shieldWall(c, a, r.d * 0.15, 2)
	end
	rug(c, 0, -r.d * 0.05, 90, math.min(r.d * 0.6, 16), 3.4, T(c).cloth, T(c).trim)
	lamps(c, { Vector2.new(0, -r.d * 0.2), Vector2.new(0, r.d * 0.15) })
end

-- a small home: bed, hearth, a table to eat at, a wardrobe and a chest
local function home(c: Ctx, o: any)
	local r = c.room
	local t = T(c)
	local a, b = sides(c)
	local beds = 0
	for _, tt in { -r.d * 0.2, r.d * 0.12 } do
		if beds < (if r.w * r.d > 650 then 2 else 1) and bed(c, a, tt) then
			beds += 1
		end
	end
	if t.kind == "Moon" then
		local ir = nil
		for _, s in floorSpots(c, 4) do
			ir = irori(c, s.X, s.Y)
			if ir then
				break
			end
		end
		workerAt(c, ir, 5.6, "Householder")
		for _, sp in floorSpots(c, 4) do
			local before = c.seats
			lowTable(c, sp.X, sp.Y, 0)
			if c.seats > before then
				break
			end
		end
		shoji(c, b, r.d * 0.1, math.min(r.d * 0.5, 12))
		hangingScroll(c, "back", (if a == "left" then 1 else -1) * r.w * 0.25, "moon")
	else
		local fp = fireplace(c, "back", (if a == "left" then 1 else -1) * r.w * 0.22)
		workerAt(c, fp, 3.4, "Householder")
		for _, s in floorSpots(c, 4) do
			if (t.kind == "Elder" and (elderTable(c, s.X, s.Y, 3) or elderTable(c, s.X, s.Y, 2, true)))
				or (t.kind == "Forge" and (forgeTable(c, s.X, s.Y, 3, true) or forgeTable(c, s.X, s.Y, 2, false, true)))
			then
				break
			end
		end
	end
	wardrobe(c, b, -r.d * 0.25)
	local cx, cz, cyaw = wallAt(r, a, r.d * 0.35, 2.2)
	chest(c, cx, cz, cyaw)
	wareShelf(c, "back", (if a == "left" then -1 else 1) * r.w * 0.25, math.min(r.w * 0.3, 7), "bowls")
	ground(c, math.min(r.w * 0.35, 10), math.min(r.d * 0.35, 9))
	if t.kind == "Elder" then
		fern(c, (if a == "left" then 1 else -1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	elseif t.kind == "Moon" then
		ikebana(c, (if a == "left" then 1 else -1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	end
	lamps(c, { Vector2.new(0, 0) })
end

DESIGNS.elderbakery = function(c, o)
	bakery(c, o, "Sunleaf Tea, Acorn Bread, Mossberry Tart")
end
DESIGNS.elderscribe = scribe
DESIGNS.elderweaver = weaver
DESIGNS.eldershrine = shrine
DESIGNS.elderhome = home

DESIGNS.moonkitchen = function(c, o)
	bakery(c, o, "Barley Tea, Mist Tea, Rice Cakes, Sweet Bean Bun")
end
DESIGNS.moonweaver = weaver
DESIGNS.moonshrine = shrine
DESIGNS.moonhome = home

-- a bath house: one or two big tubs, wash buckets, a noren curtain and a counter that pours barley tea
DESIGNS.moonbath = function(c, o)
	local r = c.room
	local a, b = sides(c)
	sakeCounter(c, a, r.d * 0.15, math.min(r.d * 0.35, 9), o.menu or "Barley Tea, Mist Tea, Plum Wine, Miso Soup")
	local tw = math.min(r.w * 0.4, 12)
	local td = math.min(r.d * 0.35, 9)
	local tubs = 0
	for _, s in floorSpots(c, 4) do
		if tubs >= (if r.w * r.d > 700 then 2 else 1) then
			break
		end
		if tub(c, s.X, s.Y, tw, td) or tub(c, s.X, s.Y, tw * 0.7, td * 0.8) then
			tubs += 1
		end
	end
	washStation(c, "back", (if a == "left" then 1 else -1) * r.w * 0.25)
	washStation(c, b, -r.d * 0.15)
	curtain(c, 0, r.d / 2 - 4, 0, math.min(r.w * 0.35, 8))
	local n = 0
	for _, s in floorSpots(c, 3) do
		if n >= 3 then
			break
		end
		if stool(c, s.X, s.Y, 0) then
			n += 1
		end
	end
	moonLantern(c, -r.w * 0.2, 0, true)
	moonLantern(c, r.w * 0.2, -r.d * 0.15, true)
end

DESIGNS.forgekitchen = function(c, o)
	local r = c.room
	local a, b = sides(c)
	forgeHearth(c, "back", (if a == "left" then 1 else -1) * r.w * 0.22)
	local ov = oven(c, a, -r.d * 0.15)
	workerAt(c, ov, 3.6, "Cook")
	forgeCounter(c, b, r.d * 0.1, math.min(r.d * 0.4, 10), "mugs", o.menu or "Hot Broth, Miner's Pie, Ember Ale, Ember Tea")
	local tables = 0
	for _, s in floorSpots(c, 5) do
		if tables >= 2 then
			break
		end
		if workTable(c, s.X, s.Y, 0, math.min(r.w * 0.35, 10), "bowls") or workTable(c, s.X, s.Y, 90, 7, "bowls") then
			tables += 1
		end
	end
	wareShelf(c, "back", (if a == "left" then -1 else 1) * r.w * 0.25, math.min(r.w * 0.3, 9), "bowls")
	barrels(c, wallAt(r, b, -r.d / 2 + 3, 3))
	forgeDressing(c, { "kegs", "barrels", "crates" }, math.floor(r.w * r.d / 320))
	chandelier(c, 0, 0, 2.4, true)
end

DESIGNS.forgeshrine = shrine

-- shared rooms, round two (infirmary, guild office, trophy room, workshop, bath) -------------------------------------

-- a notice board on a wall: a framed board with pinned papers under a little roof, at eye height
local function noticeBoard(c: Ctx, wall: string, t0: number, len: number): Model?
	local t = T(c)
	local P = c.pal
	return placeWall(c, "NoticeBoard", wall, t0, 0.8, len, 0.8, 6.4, function(m, at)
		local b = at * CFrame.new(0, 0, -0.1)
		bx(m, b * CFrame.new(0, 3.6, 0), Vector3.new(len, 3.4, 0.2), t.wood, t.woodMat)
		bx(m, b * CFrame.new(0, 5.4, 0.12), Vector3.new(len + 0.4, 0.25, 0.5), t.dark, t.woodMat)
		bx(m, b * CFrame.new(0, 1.82, 0.08), Vector3.new(len + 0.2, 0.2, 0.3), t.dark, t.woodMat)
		for _, s in { -1, 1 } do
			bx(m, b * CFrame.new(s * (len / 2 + 0.05), 3.6, 0.08), Vector3.new(0.2, 3.8, 0.3), t.dark, t.woodMat)
		end
		local n = math.max(3, math.floor(len / 1.1))
		for i = 1, n do
			local px = -len / 2 + (i - 0.5) * (len / n) + c.rng:NextNumber(-0.15, 0.15)
			local py = 3.6 + c.rng:NextNumber(-0.7, 0.7)
			local paper = if i % 3 == 0 then t.linen:Lerp(t.trim, 0.25) else (P.parchment or t.linen)
			bx(m, b * CFrame.new(px, py, 0.12) * CFrame.Angles(0, 0, c.rng:NextNumber(-0.12, 0.12)), Vector3.new(0.8, 1.0, 0.03), paper, M.Fabric)
			ball(m, b * CFrame.new(px, py + 0.4, 0.15), 0.1, t.trim, M.Metal)
		end
	end)
end

-- a cloth banner hung from a rod on a wall: crossed blades in the trim tone over a small star
local function wallBanner(c: Ctx, wall: string, t0: number): Model?
	local t = T(c)
	local top = math.min(c.room.h - 0.6, 9.5)
	return placeWall(c, "Banner", wall, t0, 0.6, 3.4, 0.6, top, function(m, at)
		local b = at * CFrame.new(0, top - 0.3, -0.05)
		cylX(m, b, 0.16, 3.4, t.dark, M.Wood)
		bx(m, b * CFrame.new(0, -2.4, 0), Vector3.new(2.6, 4.6, 0.06), t.cloth, M.Fabric)
		wedge(m, b * CFrame.new(-0.65, -5.05, 0) * CFrame.Angles(0, math.pi / 2, math.pi), Vector3.new(0.06, 0.7, 1.3), t.cloth, M.Fabric)
		wedge(m, b * CFrame.new(0.65, -5.05, 0) * CFrame.Angles(0, -math.pi / 2, math.pi), Vector3.new(0.06, 0.7, 1.3), t.cloth, M.Fabric)
		bx(m, b * CFrame.new(0, -0.2, 0.04), Vector3.new(2.6, 0.18, 0.04), t.trim, M.Fabric)
		for _, s in { -1, 1 } do
			bx(m, b * CFrame.new(0, -2.5, 0.05) * CFrame.Angles(0, 0, s * 0.6), Vector3.new(0.14, 2.6, 0.03), t.trim, M.Fabric)
		end
		bx(m, b * CFrame.new(0, -1.5, 0.06) * CFrame.Angles(0, 0, math.pi / 4), Vector3.new(0.45, 0.45, 0.03), t.trim, M.Fabric)
	end)
end

-- a rack of weapons against a wall: swords, a spear and an axe stood upright on a back board
local function weaponRack(c: Ctx, wall: string, t0: number, lenWanted: number): Model?
	local t = T(c)
	for _, k in { 1, 0.7 } do
		local len = math.max(4, lenWanted * k)
		local m = placeWall(c, "WeaponRack", wall, t0, 1.6, len, 1.6, 7.5, function(m, at)
			bx(m, at * CFrame.new(0, 3.6, -0.6), Vector3.new(len, 7.2, 0.25), t.dark, t.woodMat, true)
			bx(m, at * CFrame.new(0, 0.25, 0), Vector3.new(len, 0.5, 1.4), t.dark, t.woodMat, true)
			bx(m, at * CFrame.new(0, 4.2, -0.3), Vector3.new(len, 0.3, 0.5), t.wood, t.woodMat)
			local n = math.max(2, math.floor(len / 1.1))
			for i = 1, n do
				local px = -len / 2 + (i - 0.5) * (len / n)
				local w = at * CFrame.new(px, 0.5, -0.15) * CFrame.Angles(-0.06, 0, 0)
				local kind = (i + math.floor(len)) % 4
				if kind == 0 then
					-- spear
					cyl(m, w * CFrame.new(0, 3.3, 0), 0.16, 6.6, t.dark, M.Wood)
					wedge(m, w * CFrame.new(0, 6.95, 0), Vector3.new(0.06, 0.7, 0.3), t.metal, M.Metal)
				elseif kind == 1 then
					-- axe
					cyl(m, w * CFrame.new(0, 2.2, 0), 0.2, 4.4, t.dark, M.Wood)
					bx(m, w * CFrame.new(0.35, 4.0, 0), Vector3.new(0.7, 0.9, 0.08), t.metal, M.Metal)
				else
					-- sword, point down on the rest
					bx(m, w * CFrame.new(0, 1.9, 0), Vector3.new(0.3, 3.6, 0.06), t.metal, M.Metal)
					bx(m, w * CFrame.new(0, 3.8, 0), Vector3.new(1.0, 0.16, 0.18), t.trim, M.Metal)
					bx(m, w * CFrame.new(0, 4.35, 0), Vector3.new(0.16, 0.9, 0.16), c.pal.leather or t.dark, M.Fabric)
					ball(m, w * CFrame.new(0, 4.9, 0), 0.26, t.trim, M.Metal)
				end
			end
		end)
		if m then
			return m
		end
	end
	c.skipped += 1
	return nil
end

-- a display plinth with a relic under a glass case: a helm, a crystal or a crown
local function plinth(c: Ctx, x: number, z: number, which: number): Model?
	local t = T(c)
	local P = c.pal
	return place(c, "Plinth", x, z, 0, 2.6, 2.6, 5.4, function(m, at)
		bx(m, at * CFrame.new(0, 0.2, 0), Vector3.new(2.2, 0.4, 2.2), t.stone, M.Slate, true)
		bx(m, at * CFrame.new(0, 1.9, 0), Vector3.new(1.6, 3, 1.6), t.stone, M.Slate, true)
		bx(m, at * CFrame.new(0, 3.5, 0), Vector3.new(2.1, 0.25, 2.1), t.trim, M.Metal, true)
		local top = at * CFrame.new(0, 3.62, 0)
		if which % 3 == 0 then
			ball(m, top * CFrame.new(0, 0.55, 0), 1.1, t.metal, M.Metal)
			bx(m, top * CFrame.new(0, 0.3, 0), Vector3.new(1.15, 0.5, 1.15), t.metal, M.Metal)
			bx(m, top * CFrame.new(0, 1.05, 0), Vector3.new(0.12, 0.4, 1.0), t.trim, M.Metal)
		elseif which % 3 == 1 then
			cyl(m, top * CFrame.new(0, 0.1, 0), 0.9, 0.2, t.dark, M.Wood)
			local gem = wedge(m, top * CFrame.new(0, 0.6, 0), Vector3.new(0.5, 0.8, 0.5), P.spirit or P.orb or P.rune or t.glow, M.Glass)
			gem.Transparency = 0.2
		else
			cyl(m, top * CFrame.new(0, 0.25, 0), 1.0, 0.4, t.trim, M.Metal)
			for k = 0, 4 do
				local a = k / 5 * math.pi * 2
				wedge(m, top * CFrame.new(math.cos(a) * 0.42, 0.6, math.sin(a) * 0.42) * CFrame.Angles(0, -a, 0), Vector3.new(0.08, 0.35, 0.2), t.trim, M.Metal)
			end
		end
		local glass = bx(m, at * CFrame.new(0, 4.62, 0), Vector3.new(1.8, 1.9, 1.8), t.linen, M.Glass)
		glass.Transparency = 0.82
		bx(m, at * CFrame.new(0, 5.6, 0), Vector3.new(1.9, 0.1, 1.9), t.trim, M.Metal)
	end)
end

-- a sawhorse pair with a plank across it and a saw, for a workshop floor
local function sawhorse(c: Ctx, x: number, z: number, yaw: number): Model?
	local t = T(c)
	return place(c, "Sawhorse", x, z, yaw, 5.6, 2.6, 3, function(m, at)
		for _, s in { -1.8, 1.8 } do
			for _, e in { -1, 1 } do
				bx(m, at * CFrame.new(s, 1.15, e * 0.45) * CFrame.Angles(e * 0.3, 0, 0), Vector3.new(0.22, 2.4, 0.22), t.dark, t.woodMat, true)
			end
			bx(m, at * CFrame.new(s, 2.3, 0), Vector3.new(0.3, 0.25, 1.2), t.dark, t.woodMat, true)
		end
		bx(m, at * CFrame.new(0, 2.55, 0), Vector3.new(5.4, 0.25, 1.1), t.wood, t.woodMat, true)
		bx(m, at * CFrame.new(1.2, 2.72, 0.1) * CFrame.Angles(0, 0.3, 0), Vector3.new(1.8, 0.06, 0.45), t.metal, M.Metal)
		bx(m, at * CFrame.new(0.2, 2.75, 0.2) * CFrame.Angles(0, 0.3, 0), Vector3.new(0.4, 0.12, 0.3), t.dark, M.Wood)
		for _ = 1, 4 do
			bx(m, at * CFrame.new(c.rng:NextNumber(-2, 2), 0.04, c.rng:NextNumber(-0.8, 0.8)), Vector3.new(0.3, 0.06, 0.2), t.wood, M.Wood)
		end
	end)
end

-- a healer's house: beds along one wall, a herb table, jars on shelves, a wash station and a healer
local function infirmary(c: Ctx, _o: any)
	local r = c.room
	local t = T(c)
	local a, b = sides(c)
	local beds = 0
	local want = if r.w * r.d > 650 then 3 else 2
	for _, tt in { -r.d * 0.25, r.d * 0.05, r.d * 0.3 } do
		if beds < want and bed(c, a, tt) then
			beds += 1
		end
	end
	wareShelf(c, "back", (if a == "left" then 1 else -1) * r.w * 0.2, math.min(r.w * 0.4, 10), "jars")
	local tbl = nil
	for _, s in floorSpots(c, 4) do
		tbl = workTable(c, s.X, s.Y, 0, math.min(r.w * 0.3, 7), "bowls") or workTable(c, s.X, s.Y, 90, 6, "bowls")
		if tbl then
			break
		end
	end
	workerAt(c, tbl, -2.2, "Healer")
	washStation(c, b, -r.d * 0.2)
	local cx, cz, cyaw = wallAt(r, b, r.d * 0.25, 2.2)
	chest(c, cx, cz, cyaw)
	if t.kind == "Elder" then
		herbBeam(c, 0, -r.d * 0.2, 0, math.min(r.w * 0.45, 10))
		fern(c, (if a == "left" then 1 else -1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	elseif t.kind == "Moon" then
		hangingScroll(c, b, r.d * 0.05, "moon")
		ikebana(c, (if a == "left" then 1 else -1) * (r.w / 2 - 2), r.d / 2 - 2.5)
	else
		forgeBanner(c, b, r.d * 0.05, "rune")
	end
	local n = 0
	for _, s in floorSpots(c, 4) do
		if n >= 2 then
			break
		end
		if stool(c, s.X, s.Y, c.rng:NextNumber(0, 360)) then
			n += 1
		end
	end
	lamps(c, { Vector2.new(0, -r.d * 0.15), Vector2.new(0, r.d * 0.2) })
end

-- a guild office: the clerk's desk, a notice board of jobs, records on shelves, a map table and a bench to wait on
local function guildOffice(c: Ctx, _o: any)
	local r = c.room
	local t = T(c)
	local a, b = sides(c)
	noticeBoard(c, b, -r.d * 0.05, math.min(r.d * 0.4, 8))
	bookcase(c, "back", (if a == "left" then -1 else 1) * r.w * 0.2, math.min(r.w * 0.45, 12))
	local desk = nil
	if t.kind == "Moon" then
		for _, s in floorSpots(c, 4) do
			local before = c.seats
			writingDesk(c, s.X, s.Y, 0)
			if c.seats > before then
				break
			end
		end
	else
		desk = scribeDesk(c, (if a == "left" then 1 else -1) * r.w * 0.2, -r.d * 0.15, 0)
	end
	workerAt(c, desk, -2.4, "Guild Clerk")
	for _, s in floorSpots(c, 4) do
		if workTable(c, s.X, s.Y, 0, math.min(r.w * 0.3, 8), "books") or workTable(c, s.X, s.Y, 90, 6, "books") then
			break
		end
	end
	wallBanner(c, a, -r.d * 0.25)
	local cx, cz, cyaw = wallAt(r, a, r.d * 0.2, 2.2)
	chest(c, cx, cz, cyaw)
	if c.npcs == 0 then
		for _, s in floorSpots(c, 3) do
			if standFree(c, s.X, s.Y) then
				npcSpot(c, s.X, s.Y, 0, 0, "Guild Clerk")
				break
			end
		end
	end
	ground(c, math.min(r.w * 0.35, 10), math.min(r.d * 0.35, 8))
	lamps(c, { Vector2.new(0, -r.d * 0.1), Vector2.new(-r.w * 0.2, r.d * 0.15) })
end

-- a trophy room: weapon racks, relics on plinths under glass, banners and a bench to admire them from
local function trophyRoom(c: Ctx, _o: any)
	local r = c.room
	local t = T(c)
	local a, b = sides(c)
	weaponRack(c, "back", 0, math.min(r.w * 0.5, 12))
	weaponRack(c, a, -r.d * 0.1, math.min(r.d * 0.4, 9))
	if t.kind == "Forge" then
		shieldWall(c, b, -r.d * 0.15, 2)
	else
		wallBanner(c, b, -r.d * 0.2)
		wallBanner(c, b, r.d * 0.15)
	end
	local n = 0
	for i, s in floorSpots(c, 4) do
		if n >= (if r.w * r.d > 600 then 4 else 3) then
			break
		end
		if plinth(c, s.X, s.Y, i + c.rng:NextInteger(0, 2)) then
			n += 1
		end
	end
	local seats = 0
	for _, s in floorSpots(c, 4) do
		if seats >= 2 then
			break
		end
		if stool(c, s.X, s.Y, c.rng:NextNumber(0, 360)) then
			seats += 1
		end
	end
	if c.npcs == 0 then
		for _, s in floorSpots(c, 3) do
			if standFree(c, s.X, s.Y) then
				npcSpot(c, s.X, s.Y, 0, 0, "Curator")
				break
			end
		end
	end
	rug(c, 0, 0, 90, math.min(r.d * 0.55, 14), math.min(r.w * 0.3, 6), t.cloth, t.trim)
	lamps(c, { Vector2.new(0, -r.d * 0.15), Vector2.new(0, r.d * 0.15) })
end

-- a joiner's or tinker's workshop: tool tables, a sawhorse, stock on shelves, a chest of parts
local function workshop(c: Ctx, _o: any)
	local r = c.room
	local t = T(c)
	local a, b = sides(c)
	wareShelf(c, "back", (if a == "left" then -1 else 1) * r.w * 0.2, math.min(r.w * 0.45, 12), "jars")
	local bench = nil
	for _, s in floorSpots(c, 4) do
		bench = workTable(c, s.X, s.Y, 0, math.min(r.w * 0.35, 9), "tools") or workTable(c, s.X, s.Y, 90, 6, "tools")
		if bench then
			break
		end
	end
	workerAt(c, bench, -2.2, "Carpenter")
	for _, s in floorSpots(c, 4) do
		if sawhorse(c, s.X, s.Y, 0) or sawhorse(c, s.X, s.Y, 90) then
			break
		end
	end
	wareShelf(c, a, -r.d * 0.1, math.min(r.d * 0.4, 9), "bowls")
	local cx, cz, cyaw = wallAt(r, b, -r.d * 0.2, 2.2)
	chest(c, cx, cz, cyaw)
	if t.kind == "Forge" then
		barrels(c, wallAt(r, b, r.d * 0.2, 3))
	else
		wallBanner(c, b, r.d * 0.2)
	end
	local n = 0
	for _, s in floorSpots(c, 4) do
		if n >= 2 then
			break
		end
		if stool(c, s.X, s.Y, c.rng:NextNumber(0, 360)) then
			n += 1
		end
	end
	lamps(c, { Vector2.new(0, 0) })
end

-- a bath house for any homeland: tubs, wash buckets, a curtain and a small counter with tea and a bite
local function bath(c: Ctx, o: any)
	local r = c.room
	local t = T(c)
	local a, b = sides(c)
	local menu = if t.kind == "Elder" then "Dewleaf Tea, Honeybark Cider, Honeycake" elseif t.kind == "Moon" then "Barley Tea, Mist Tea, Miso Soup" else "Ember Tea, Hot Broth"
	shopCounter(c, a, r.d * 0.15, math.min(r.d * 0.35, 9), "tea", o.menu or menu)
	local tw = math.min(r.w * 0.4, 12)
	local td = math.min(r.d * 0.35, 9)
	local tubs = 0
	for _, s in floorSpots(c, 4) do
		if tubs >= (if r.w * r.d > 700 then 2 else 1) then
			break
		end
		if tub(c, s.X, s.Y, tw, td) or tub(c, s.X, s.Y, tw * 0.7, td * 0.8) then
			tubs += 1
		end
	end
	washStation(c, "back", (if a == "left" then 1 else -1) * r.w * 0.25)
	washStation(c, b, -r.d * 0.15)
	curtain(c, 0, r.d / 2 - 4, 0, math.min(r.w * 0.35, 8))
	if t.kind == "Elder" then
		fern(c, (if a == "left" then 1 else -1) * (r.w / 2 - 2), -r.d / 2 + 2.5)
	end
	if c.npcs == 0 then
		for _, s in floorSpots(c, 3) do
			if standFree(c, s.X, s.Y) then
				npcSpot(c, s.X, s.Y, 0, 0, "Bath Keeper")
				break
			end
		end
	end
	lamps(c, { Vector2.new(-r.w * 0.2, 0), Vector2.new(r.w * 0.2, -r.d * 0.15) })
end

DESIGNS.elderinfirmary = infirmary
DESIGNS.elderguild = guildOffice
DESIGNS.eldertrophy = trophyRoom
DESIGNS.elderworkshop = workshop
DESIGNS.elderbath = bath
DESIGNS.moonscribe = scribe
DESIGNS.mooninfirmary = infirmary
DESIGNS.moonguild = guildOffice
DESIGNS.moontrophy = trophyRoom
DESIGNS.moonworkshop = workshop
DESIGNS.forgeinfirmary = infirmary
DESIGNS.forgeguild = guildOffice
DESIGNS.forgetrophy = trophyRoom
DESIGNS.forgeworkshop = workshop

-- per-room variety on top of any Elderwood or Moonmere design: one to three small loose pieces picked by the room's
-- own seed (a chest, a pair of stools, a plant, a small shelf, a banner), each only where it fits, so two rooms of
-- the same design do not read as copies
local function extras(c: Ctx)
	local r = c.room
	local t = T(c)
	if t.kind == "Forge" then
		return
	end
	local kinds = { "chest", "stools", "plant", "shelf", "banner" }
	for k = #kinds, 2, -1 do
		local q = c.rng:NextInteger(1, k)
		kinds[k], kinds[q] = kinds[q], kinds[k]
	end
	local walls = { "back", "left", "right" }
	local function spot(wall: string): number
		local half = math.max(0, wallLen(r, wall) / 2 - 3)
		return c.rng:NextNumber(-half, half)
	end
	for i = 1, c.rng:NextInteger(1, 3) do
		local kind = kinds[i]
		local wall = walls[c.rng:NextInteger(1, 3)]
		if kind == "chest" then
			local x, z, yaw = wallAt(r, wall, spot(wall), 2.2)
			chest(c, x, z, yaw)
		elseif kind == "stools" then
			local n = 0
			for _, s in floorSpots(c, 4) do
				if n >= 2 then
					break
				end
				if stool(c, s.X, s.Y, c.rng:NextNumber(0, 360)) then
					n += 1
				end
			end
		elseif kind == "plant" then
			local x, z = wallAt(r, wall, spot(wall), 2.6)
			if t.kind == "Elder" then
				fern(c, x, z)
			else
				ikebana(c, x, z)
			end
		elseif kind == "shelf" then
			wareShelf(c, wall, spot(wall), 5, if c.rng:NextNumber() < 0.5 then "jars" else "bowls")
		else
			wallBanner(c, wall, spot(wall))
		end
	end
end

HomelandInteriors.DESIGNS = DESIGNS

-- rooms -----------------------------------------------------------------------------------------------------------

local function forgeRoom(model: Model): Room?
	local rc = model:GetAttribute("DwarfRoom")
	local size = model:GetAttribute("DwarfRoomSize")
	local dcf = model:GetAttribute("DwarfCF")
	if typeof(rc) ~= "CFrame" or typeof(size) ~= "Vector3" or typeof(dcf) ~= "CFrame" then
		return nil
	end
	local floor = rc * CFrame.new(0, -size.Y / 2, 0)
	local doorX = model:GetAttribute("DwarfDoorX")
	local d = model:GetAttribute("DwarfD")
	local dx = 0
	if typeof(doorX) == "number" and typeof(d) == "number" then
		dx = floor:PointToObjectSpace(dcf:PointToWorldSpace(Vector3.new(doorX, 0, d / 2))).X
	end
	return { cf = floor, w = size.X, d = size.Z, h = size.Y, doorX = dx, doorW = 12 }
end

local STEP = 1

-- probes the kit house from its NPC spot: free standing cells under its own ceiling make the room; free cells
-- outside the ceiling that touch the room are the doorway
local function probeRoom(model: Model, spot: BasePart): Room?
	local pivot = model:GetPivot()
	local probe = RaycastParams.new()
	probe.FilterType = Enum.RaycastFilterType.Include
	probe.FilterDescendantsInstances = { model }
	local fhit = workspace:Raycast(spot.Position + UP, -UP * 8, probe)
	if not fhit then
		return nil
	end
	local floorY = fhit.Position.Y
	local base = CFrame.new(pivot.Position.X, floorY, pivot.Position.Z) * pivot.Rotation
	local _, size = model:GetBoundingBox()
	local R = math.ceil(math.max(size.X, size.Z) / 2) + 6
	local own = RaycastParams.new()
	own.FilterType = Enum.RaycastFilterType.Include
	own.FilterDescendantsInstances = { model }
	local any = RaycastParams.new()
	any.FilterType = Enum.RaycastFilterType.Exclude
	any.FilterDescendantsInstances = {}
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = {}
	op.RespectCanCollide = true
	local cells: { [number]: { free: boolean, roof: number? } } = {}
	local function key(i: number, j: number): number
		return (i + 200) * 1000 + (j + 200)
	end
	for i = -R, R, STEP do
		for j = -R, R, STEP do
			local p = base:PointToWorldSpace(Vector3.new(i, 0, j))
			local down = workspace:Raycast(p + UP * 1.2, -UP * 2.4, any)
			local ok = down ~= nil and math.abs(down.Position.Y - floorY) < 1
			local roof: number? = nil
			if ok then
				local hits = workspace:GetPartBoundsInBox(CFrame.new(p + UP * 3.1), Vector3.new(1.4, 4.8, 1.4), op)
				ok = #hits == 0
			end
			if ok then
				local up = workspace:Raycast(p + UP * 3, UP * 40, own)
				if up then
					roof = up.Position.Y - floorY
				end
			end
			cells[key(i, j)] = { free = ok, roof = roof }
		end
	end
	local si = math.floor(base:PointToObjectSpace(spot.Position).X + 0.5)
	local sj = math.floor(base:PointToObjectSpace(spot.Position).Z + 0.5)
	local start = cells[key(si, sj)]
	if not start or not start.free or not start.roof then
		-- the spot may sit right against furniture: look for the nearest room cell
		local best, bd = nil, math.huge
		for di = -4, 4 do
			for dj = -4, 4 do
				local cc = cells[key(si + di, sj + dj)]
				if cc and cc.free and cc.roof and di * di + dj * dj < bd then
					best, bd = { si + di, sj + dj }, di * di + dj * dj
				end
			end
		end
		if not best then
			return nil
		end
		si, sj = best[1], best[2]
	end
	local inside: { [number]: boolean } = {}
	local queue = { { si, sj } }
	inside[key(si, sj)] = true
	local doorSum, doorN = Vector2.zero, 0
	local head = 1
	while head <= #queue do
		local q = queue[head]
		head += 1
		for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
			local ni, nj = q[1] + d[1], q[2] + d[2]
			local k = key(ni, nj)
			local cc = cells[k]
			if cc and cc.free and not inside[k] then
				if cc.roof then
					inside[k] = true
					table.insert(queue, { ni, nj })
				else
					doorSum += Vector2.new(ni, nj)
					doorN += 1
				end
			end
		end
	end
	if doorN == 0 or #queue < 40 then
		return nil
	end
	-- largest rectangle of room cells (histogram method over rows of j)
	local best = { area = 0, i0 = 0, i1 = 0, j0 = 0, j1 = 0 }
	local heights: { [number]: number } = {}
	for i = -R, R do
		heights[i] = 0
	end
	for j = -R, R do
		for i = -R, R do
			heights[i] = if inside[key(i, j)] then heights[i] + 1 else 0
		end
		local stack: { number } = {}
		for i = -R, R + 1 do
			local hgt = if i <= R then heights[i] else 0
			local startI = i
			while #stack > 0 and heights[stack[#stack]] >= hgt do
				local top = table.remove(stack) :: number
				local hh = heights[top]
				local left = if #stack > 0 then stack[#stack] + 1 else -R
				local width = i - left
				if hh * width > best.area and hh >= 6 and width >= 6 then
					best = { area = hh * width, i0 = left, i1 = i - 1, j0 = j - hh + 1, j1 = j }
				end
				startI = top
			end
			if i <= R then
				table.insert(stack, i)
			end
			local _ = startI
		end
	end
	if best.area == 0 then
		return nil
	end
	local minRoof = math.huge
	for i = best.i0, best.i1 do
		for j = best.j0, best.j1 do
			local cc = cells[key(i, j)]
			if cc and cc.roof then
				minRoof = math.min(minRoof, cc.roof)
			end
		end
	end
	local cx, cz = (best.i0 + best.i1) / 2, (best.j0 + best.j1) / 2
	local w, d = best.i1 - best.i0 + 1, best.j1 - best.j0 + 1
	local door = doorSum / doorN
	local vx, vz = door.X - cx, door.Y - cz
	local yaw, rw, rd, dx
	if math.abs(vx) / w > math.abs(vz) / d then
		yaw = if vx > 0 then math.pi / 2 else -math.pi / 2
		rw, rd = d, w
		dx = if vx > 0 then -(door.Y - cz) else door.Y - cz
	else
		yaw = if vz > 0 then 0 else math.pi
		rw, rd = w, d
		dx = if vz > 0 then door.X - cx else -(door.X - cx)
	end
	-- the doorway width: room cells on the door wall that open onto outside cells
	local cf = base * CFrame.new(cx, 0, cz) * CFrame.Angles(0, yaw, 0)
	return { cf = cf, w = rw, d = rd, h = math.min(minRoof, 40), doorX = dx, doorW = math.max(4, math.min(doorN, 10)) }
end
HomelandInteriors.probeRoom = probeRoom

-- verify ----------------------------------------------------------------------------------------------------------

local function reach(room: Room, target: Vector3): boolean
	local path = PathfindingService:CreatePath({
		AgentRadius = 1.5,
		AgentHeight = 5.5,
		AgentCanJump = false,
		WaypointSpacing = 4,
	})
	local from = room.cf:PointToWorldSpace(Vector3.new(room.doorX, 2.5, room.d / 2 - 1.5))
	local ok = pcall(function()
		path:ComputeAsync(from, target)
	end)
	return ok and path.Status == Enum.PathStatus.Success
end

-- runs ------------------------------------------------------------------------------------------------------------

local ROOTS = {
	Forge = { "ForgeVibe", "Houses" },
	Elder = { "ElderVibe", "Houses" },
	Moon = { "MoonVibe", "Houses" },
}

local function findBuilding(pick: any, within: Instance?): Model?
	local path = pick.root or ROOTS[pick.homeland]
	local folder: Instance? = within
	if not folder then
		folder = workspace
		for _, n in path do
			folder = folder and folder:FindFirstChild(n)
		end
	end
	if not folder then
		return nil
	end
	local best, bd = nil, 6
	for _, m in folder:GetChildren() do
		if m:IsA("Model") and (pick.name == nil or m.Name == pick.name) then
			local p = m:GetAttribute("DwarfRoom")
			local at = if typeof(p) == "CFrame" then p.Position else m:GetPivot().Position
			local dist = (Vector3.new(at.X, 0, at.Z) - Vector3.new(pick.at.X, 0, pick.at.Z)).Magnitude
			if dist < bd then
				best, bd = m, dist
			end
		end
	end
	return best
end

local function roomOf(model: Model, pick: any): Room?
	if pick.homeland == "Forge" then
		return forgeRoom(model)
	end
	local spot: BasePart? = nil
	for _, ch in model:GetChildren() do
		if ch.Name == "NpcSpot" and ch:IsA("BasePart") then
			spot = ch
			break
		end
	end
	if not spot then
		return nil
	end
	return probeRoom(model, spot)
end

-- the shell builders (ElderSylvan, MoonMachiya) pass a role design per house; each house then gets one of the designs
-- that fit that role, picked from where it stands, so a street shows many kinds of room and a rebuild keeps them
local VARIETY: { [string]: { [string]: { string } } } = {
	Elder = {
		EShop = {
			"bladewright",
			"teahouse",
			"apothecary",
			"elderbakery",
			"elderweaver",
			"elderscribe",
			"elderworkshop",
			"elderguild",
			"eldertrophy",
			"elderinfirmary",
		},
		house = {
			"teahouse",
			"elderinn",
			"elderhome",
			"eldershrine",
			"elderscribe",
			"elderbakery",
			"elderweaver",
			"elderhome",
			"elderbath",
			"elderinfirmary",
			"elderworkshop",
			"elderguild",
			"eldertrophy",
		},
	},
	Moon = {
		MTeahouse = { "tearoom", "izakaya", "moonbath", "moonkitchen", "moonguild", "mooninfirmary" },
		MShop = {
			"scrollshop",
			"bladeshop",
			"moonweaver",
			"moonkitchen",
			"moonhome",
			"moonshrine",
			"moonscribe",
			"moonworkshop",
			"moontrophy",
			"mooninfirmary",
		},
	},
}
HomelandInteriors.VARIETY = VARIETY

-- rooms already furnished, by house, so a new pick can avoid its neighbours' designs. Filled from the Interior folders
-- the first time a homeland is touched, then kept up to date by furnish().
local NEIGHBOUR = 46
local placed: { [Model]: { p: Vector3, design: string } } = {}
local scanned: { [Instance]: boolean } = {}

local function homeRoot(model: Model): Instance
	local node: Instance = model
	while node.Parent and node.Parent ~= workspace and node.Parent ~= game do
		node = node.Parent
	end
	return node
end

local function scan(root: Instance)
	if scanned[root] then
		return
	end
	scanned[root] = true
	for _, d in root:GetDescendants() do
		if d.Name == "Interior" and d:IsA("Folder") then
			local m, cf, design = d.Parent, d:GetAttribute("RoomCF"), d:GetAttribute("Design")
			if m and m:IsA("Model") and typeof(cf) == "CFrame" and typeof(design) == "string" then
				placed[m] = { p = cf.Position, design = design }
			end
		end
	end
end

local function neighbours(model: Model, at: Vector3): { [string]: boolean }
	scan(homeRoot(model))
	local out = {}
	for m, e in placed do
		if m ~= model and m.Parent then
			local dx, dz = e.p.X - at.X, e.p.Z - at.Z
			if dx * dx + dz * dz < NEIGHBOUR * NEIGHBOUR then
				out[e.design] = true
			end
		end
	end
	return out
end

local function variety(model: Model, pick: any, room: Room): string
	local byKind = VARIETY[pick.homeland]
	if pick.vary == false or not pick.room or not byKind or model.Name == "EHerbHall" then
		return pick.design
	end
	local pool = byKind[model.Name] or byKind.house
	if not pool then
		return pick.design
	end
	-- a hashed start in the pool, then the first design no house within NEIGHBOUR studs already shows
	local p = room.cf.Position
	local x = math.sin(math.floor(p.X) * 12.9898 + math.floor(p.Z) * 78.233 + 231 * 0.731) * 43758.5453
	local start = math.floor((x - math.floor(x)) * #pool)
	local near = neighbours(model, p)
	for k = 0, #pool - 1 do
		local d = pool[(start + k) % #pool + 1]
		if not near[d] then
			return d
		end
	end
	return pool[start + 1]
end

-- the ground-floor room of a composed kit house (Elderwood Sylvan, Moonmere machiya), measured from its own shell
-- colliders: the side and back walls, the front wall's inner face and the doorway. Used to refurnish in place.
function HomelandInteriors.shellRoom(model: Model): Room?
	local door, outA = model:GetAttribute("Door"), model:GetAttribute("Out")
	if typeof(door) ~= "Vector3" or typeof(outA) ~= "Vector3" then
		return nil
	end
	local walls, ceilings = {}, {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d.Name == "Collider" and d.Parent == model then
			table.insert(walls, d)
		elseif d:IsA("BasePart") and d.Name == "Ceiling" then
			table.insert(ceilings, d)
		end
	end
	local out = Vector3.new(outA.X, 0, outA.Z).Unit
	local frame = CFrame.lookAt(door, door + out)
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = walls
	local function cast(from: Vector3, dir: Vector3): Vector3?
		local hit = workspace:Raycast(frame:PointToWorldSpace(from), frame:VectorToWorldSpace(dir), rp)
		return hit and frame:PointToObjectSpace(hit.Position)
	end
	local back = cast(Vector3.new(0, 5, 3), Vector3.new(0, 0, 60))
	if not back then
		return nil
	end
	local zm = math.min(back.Z / 2, 5)
	local left, right = cast(Vector3.new(0, 5, zm), Vector3.new(-60, 0, 0)), cast(Vector3.new(0, 5, zm), Vector3.new(60, 0, 0))
	if not left or not right then
		return nil
	end
	local front = cast(Vector3.new(left.X + 0.6, 3, 2.5), Vector3.new(0, 0, -6))
	if not front then
		return nil
	end
	local runs: { { number } } = {}
	local cur: { number }? = nil
	local x = left.X + 0.3
	while x < right.X - 0.3 do
		if cast(Vector3.new(x, 3, 2.5), Vector3.new(0, 0, -6)) == nil then
			if cur then
				cur[2] = x
			else
				cur = { x, x }
			end
		elseif cur then
			table.insert(runs, cur)
			cur = nil
		end
		x += 0.1
	end
	if cur then
		table.insert(runs, cur)
	end
	local best: { number }? = nil
	for _, run in runs do
		if not best or run[2] - run[1] > best[2] - best[1] then
			best = run
		end
	end
	if not best then
		return nil
	end
	local mid = (left.X + right.X) / 2
	local cf = frame * CFrame.new(mid, 0.3, (front.Z + back.Z) / 2) * CFrame.Angles(0, math.pi, 0)
	local h = 9.4
	if #ceilings > 0 then
		local up = RaycastParams.new()
		up.FilterType = Enum.RaycastFilterType.Include
		up.FilterDescendantsInstances = ceilings
		local hit = workspace:Raycast(cf.Position + UP * 2, UP * 30, up)
		if hit then
			-- the shell builders keep hung fixtures below the ceiling beams: Sylvan 1 stud, machiya 0.7 under the boards
			h = hit.Position.Y - cf.Y - (if model:GetAttribute("Sylvan") then 1 else 0.7)
		end
	end
	return {
		cf = cf,
		w = right.X - left.X,
		d = back.Z - front.Z,
		h = h,
		doorX = -((best[1] + best[2]) / 2 - mid),
		doorW = best[2] - best[1] + 0.1,
	}
end

export type Result = {
	name: string,
	design: string,
	ok: boolean,
	why: string?,
	parts: number,
	seats: number,
	lights: number,
	npcs: number,
	counters: number,
	skipped: number,
	room: string?,
	reach: string?,
}

function HomelandInteriors.strip(model: Model)
	local old = model:FindFirstChild("Interior")
	if old then
		old:Destroy()
	end
end

function HomelandInteriors.furnish(model: Model, pick: any, check: boolean?): Result
	local res: Result = {
		name = model.Name,
		design = pick.design,
		ok = false,
		parts = 0,
		seats = 0,
		lights = 0,
		npcs = 0,
		counters = 0,
		skipped = 0,
	}
	HomelandInteriors.strip(model)
	local room = pick.room or roomOf(model, pick)
	if not room then
		res.why = "no room found"
		return res
	end
	if room.w < 14 or room.d < 14 or room.h < 9 then
		res.why = string.format("room too small %dx%dx%d", room.w, room.h, room.d)
		return res
	end
	local designName = variety(model, pick, room)
	res.design = designName
	local design = DESIGNS[designName]
	if not design then
		res.why = "unknown design"
		return res
	end
	local root = Instance.new("Folder")
	root.Name = "Interior"
	root:SetAttribute("Design", designName)
	-- what refurnish() needs to build this room again without the shell builder
	root:SetAttribute("Role", pick.design)
	root:SetAttribute("Homeland", pick.homeland)
	root:SetAttribute("Menu", pick.menu)
	root:SetAttribute("RoomCF", room.cf)
	root:SetAttribute("RoomSize", Vector3.new(room.w, room.h, room.d))
	root:SetAttribute("DoorX", room.doorX)
	root:SetAttribute("DoorW", room.doorW)
	root:SetAttribute("Shell", pick.room ~= nil)
	local props = Instance.new("Folder")
	props.Name = "Props"
	props.Parent = root
	local seed = pick.seed or math.floor(math.abs(room.cf.X * 3.7 + room.cf.Z * 1.9)) % 100000
	local c: Ctx = {
		room = room,
		rng = Random.new(seed),
		model = model,
		root = root,
		props = props,
		taken = {},
		pal = PAL[pick.homeland],
		n = 0,
		seats = 0,
		lights = 0,
		npcs = 0,
		counters = 0,
		skipped = 0,
		blockers = { root },
		lit = pick.light ~= false,
	}
	-- the building's own NPC spots and seats keep a clear circle
	for _, d in model:GetDescendants() do
		if (d.Name == "NpcSpot" or d:IsA("Seat")) and d:IsA("BasePart") then
			local l = room.cf:PointToObjectSpace(d.Position)
			if math.abs(l.X) < room.w / 2 and math.abs(l.Z) < room.d / 2 and l.Y < 6 then
				table.insert(c.taken, { x0 = l.X - 1.5, x1 = l.X + 1.5, z0 = l.Z - 1.5, z1 = l.Z + 1.5 })
			end
		end
	end
	-- the room box sits just inside the walls, so wall-hugging items get a sliver of the wall in their query box
	local wallTrim = 0.4
	room.w -= wallTrim
	room.d -= wallTrim
	-- a room varied away from its role does not take the role's menu (a tea room's menu on a bakery counter)
	local opts = pick
	if designName ~= pick.design and pick.menu ~= nil then
		opts = table.clone(pick)
		opts.menu = nil
	end
	design(c, opts)
	extras(c)
	if pick.homeland == "Forge" and c.seats < 2 then
		forgeBench(c, "left", 0, 6)
	end
	roomFill(c)
	room.w += wallTrim
	room.d += wallTrim
	root.Parent = model
	placed[model] = { p = room.cf.Position, design = designName }
	res.ok = true
	res.parts = c.n
	res.seats = c.seats
	res.lights = c.lights
	res.npcs = c.npcs
	res.counters = c.counters
	res.skipped = c.skipped
	res.room = string.format("%dx%dx%d door %.1f w%d", room.w, room.h, room.d, room.doorX, room.doorW)
	if check then
		local okN, total = 0, 0
		for _, d in root:GetDescendants() do
			if (d.Name == "Counter" or d:IsA("Seat")) and d:IsA("BasePart") then
				total += 1
				local offsets = if d.Name == "Counter"
					then { Vector3.new(0, 0, 2.6) }
					else {
						Vector3.new(0, 0, 2.2),
						Vector3.new(2.2, 0, 0),
						Vector3.new(-2.2, 0, 0),
						Vector3.new(0, 0, -2.6),
						Vector3.new(0, 0, -6.2),
					}
				for _, off in offsets do
					local p = (d.CFrame * CFrame.new(off)).Position
					if reach(room, Vector3.new(p.X, room.cf.Y + 2, p.Z)) then
						okN += 1
						break
					end
				end
			end
		end
		res.reach = string.format("%d/%d", okN, total)
	end
	return res
end

function HomelandInteriors.run(opts: any?): { Result }
	local o = opts or {}
	local out = {}
	for i, pick in Data.picks do
		if (o.only and not o.only[i]) or (o.homeland and pick.homeland ~= o.homeland) then
			continue
		end
		local model = findBuilding(pick, o.folder)
		if not model then
			table.insert(out, {
				name = pick.design,
				design = pick.design,
				ok = false,
				why = "building not found",
				parts = 0,
				seats = 0,
				lights = 0,
				npcs = 0,
				counters = 0,
				skipped = 0,
			})
			continue
		end
		table.insert(out, HomelandInteriors.furnish(model, pick, o.check))
		task.wait()
	end
	return out
end

-- builds one furnished room again in place, keeping its role and menu: from the room stored on its Interior folder,
-- else measured from the shell (kit houses) or the DwarfRoom attributes (Forge). pick fields override (design, vary).
function HomelandInteriors.refurnish(model: Model, homeland: string, over: any?): Result
	local old = model:FindFirstChild("Interior")
	local room: Room? = nil
	local role, menu = nil, nil
	if old then
		local cf, size = old:GetAttribute("RoomCF"), old:GetAttribute("RoomSize")
		if typeof(cf) == "CFrame" and typeof(size) == "Vector3" then
			room = {
				cf = cf,
				w = size.X,
				h = size.Y,
				d = size.Z,
				doorX = old:GetAttribute("DoorX") or 0,
				doorW = old:GetAttribute("DoorW") or 4.6,
			}
		end
		role = old:GetAttribute("Role") or old:GetAttribute("Design")
		menu = old:GetAttribute("Menu")
		-- legacy rooms kept their menu only on the counter; rooms with a Role keep the role's own (nil means the default)
		if menu == nil and old:GetAttribute("Role") == nil then
			for _, d in old:GetChildren() do
				if d.Name == "Counter" and typeof(d:GetAttribute("Menu")) == "string" then
					menu = d:GetAttribute("Menu")
					break
				end
			end
		end
	end
	local shell = homeland ~= "Forge"
	if not room then
		room = if shell then HomelandInteriors.shellRoom(model) else forgeRoom(model)
	end
	local pick: any = { homeland = homeland, design = role, menu = menu, room = if shell then room else nil }
	for k, v in over or {} do
		pick[k] = v
	end
	if not shell then
		pick.room = room
		pick.vary = false
	end
	return HomelandInteriors.furnish(model, pick, (over and over.check) or false)
end

return HomelandInteriors
