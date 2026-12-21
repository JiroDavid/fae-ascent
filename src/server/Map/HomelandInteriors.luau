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

local function light(c: Ctx, on: BasePart, color: Color3, range: number, brightness: number)
	if not c.lit then
		return
	end
	local l = Instance.new("PointLight")
	l.Color = color
	l.Range = range
	l.Brightness = brightness
	l.Shadows = false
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

local function npcSpot(c: Ctx, x: number, z: number, faceX: number, faceZ: number, role: string)
	local r = c.room
	local p = r.cf:PointToWorldSpace(Vector3.new(x, 3, z))
	local f = r.cf:PointToWorldSpace(Vector3.new(faceX, 3, faceZ))
	local h = holder(c, "NpcSpot", CFrame.lookAt(p, f))
	h:SetAttribute("Role", role)
	c.npcs += 1
end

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
	local k = Vector3.new(len / 12, 1, 1)
	feastPut(m, kit, "FeastTop", at * CFrame.new(0, 2.825, 0), k, P.wood, M.WoodPlanks)
	feastPut(m, kit, "FeastIron", at * CFrame.new(0, 2.94, 0), k, P.iron, M.Metal)
	feastPut(m, kit, "FeastRunner", at * CFrame.new(0, 2.7775, 0), k, P.cloth, M.Fabric)
	for _, lx in { -len / 2 + 1, 0, len / 2 - 1 } do
		feastPut(m, kit, "FeastLeg", at * CFrame.new(lx, 1.3125, 0), Vector3.one, P.stone, M.Slate)
	end
	for _, s in { -1, 1 } do
		feastPut(m, kit, "BenchSeat", at * CFrame.new(0, 1.515, s * 3.1), k, P.woodLight, M.WoodPlanks)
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
	local wide = Vector3.new((len + 2) / 14, 1, 1)
	local k = Vector3.new(len / 12, 1, 1)
	feastPut(m, kit, "HighDais", at * CFrame.new(0, 0.29, 0), wide, P.basaltMid, M.Slate)
	feastPut(m, kit, "HighGold", at * CFrame.new(0, 0.5275, 3.295), wide, P.gold, M.Metal)
	feastPut(m, kit, "FeastTop", at * CFrame.new(0, 0.6 + 2.825, 1.2), Vector3.new(len / 12, 1, 2.8 / 3.5), P.wood, M.WoodPlanks)
	feastPut(m, kit, "HighCloth", at * CFrame.new(0, 2, 2.15), k, P.cloth, M.Fabric)
	feastPut(m, kit, "HighClothGold", at * CFrame.new(0, 1.83, 2.36), k, P.gold, M.Metal)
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
		end, pass <= 3)
		if m then
			break
		end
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
		local g = ball(m, at, 1.3, P.glow, M.Neon)
		g.Transparency = 0.15
		for i = 1, 4 do
			local a = i / 4 * math.pi
			bx(m, at * CFrame.Angles(0, a, 0), Vector3.new(0.1, 1.7, 1.5), P.gold, M.Metal).Transparency = 0.7
		end
		cyl(m, at * CFrame.new(0, 0.85, 0), 1, 0.3, P.gold, M.Metal)
		wedge(m, at * CFrame.new(0, 1.2, 0), Vector3.new(0.8, 0.5, 0.8), P.leaf, M.Grass)
		if lit then
			-- a fill: it burns only while the camera is inside this house, so it never spills into the street
			fillLight(c, g, P.light, 18, 0.9)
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
	local design = DESIGNS[pick.design]
	if not design then
		res.why = "unknown design"
		return res
	end
	local root = Instance.new("Folder")
	root.Name = "Interior"
	root:SetAttribute("Design", pick.design)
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
	design(c, pick)
	if pick.homeland == "Forge" and c.seats < 2 then
		forgeBench(c, "left", 0, 6)
	end
	room.w += wallTrim
	room.d += wallTrim
	root.Parent = model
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

return HomelandInteriors
