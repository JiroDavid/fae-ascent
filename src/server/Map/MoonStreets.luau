--!strict
-- Street-first town engine for Moonmere: streets are laid and the ground shaped to them, then houses front onto them
-- with a clear zone kept in front of every door, then lamps, walls, rails and greenery fill what is left.
local InsertService = game:GetService("InsertService")

local VibeData = require(script.Parent.VibeData) :: any
local StreetData = require(script.Parent.MoonStreetData) :: any
local Flora = require(script.Parent.Flora) :: any
local Buildings = require(script.Parent.MoonBuildings) :: any
local Blocks = require(script.Parent.MoonBlocks) :: any

local MoonStreets = {}

local KIT = 119278796631349
local SCALE = 1.6
local terrain = workspace.Terrain
local UP = Vector3.yAxis
local NAN = 0 / 0

MoonStreets.Kit = KIT
MoonStreets.SLOT = { street = 40, flag = 41, bank = 42, moss = 43 }

-- pale and only lightly warm: the old saturated orange at full strength washed the cobbles out to white beside a post
local LAMPLIGHT = Color3.fromRGB(255, 200, 152)
local CRYSTAL = Color3.fromRGB(176, 132, 255)
local NEON: { [string]: Color3 } = {
	Glow = Color3.fromRGB(255, 196, 132),
	Paper = Color3.fromRGB(236, 182, 122),
	Crystal = Color3.fromRGB(170, 128, 255),
}
local BASE: { [string]: Enum.Material } = {
	stone = Enum.Material.Brick,
	cobble = Enum.Material.Cobblestone,
	plank = Enum.Material.WoodPlanks,
	slate = Enum.Material.Slate,
	rock = Enum.Material.Rock,
	bark = Enum.Material.Wood,
}
local CARDS: { [string]: number } = {
	Leaves = 98514387800402,
	LeavesFine = 85305255509373,
	Vine = 100466183103562,
	FlowerPink = 81057870942438,
	FlowerWhite = 106034884840722,
	Blossom = 134949379720669,
}

-- house door positions in kit units (width, depth); the door sits at x = w/5 on the -Z face
local DOOR: { [string]: { number } } = { HouseA = { 14, 11 }, HouseB = { 11, 9 }, HouseC = { 12, 12 } }
local FLOORS: { [string]: number } = { HouseA = 2, HouseB = 1, HouseC = 1 }

export type Sample = { p: Vector3, t: Vector3, s: number }
export type Span = { s0: number, s1: number, y0: number, y1: number, flight: boolean }
export type Street = {
	name: string,
	width: number,
	samples: { Sample },
	length: number,
	spans: { Span },
	reach: { [number]: number },
	houses: { number },
	mix: string,
	canal: number?,
	lamps: number,
	start: number?,
	stop: number?,
	shopChance: number,
}
export type House = {
	model: Model,
	name: string,
	cf: CFrame,
	half: Vector3,
	door: Vector3,
	out: Vector3,
	extras: { Instance },
	k: number,
	village: string,
	street: string,
}
type Box = { cf: CFrame, half: Vector3 }
type Foot = { half: Vector3, centre: Vector3, door: Vector3?, eave: number, floors: number }
local FOOT: { [string]: Foot } = {}

local moonKit: { [string]: MeshPart } = {}
local putVibe: (string, string, Vector3, number, any) -> Model
local rng = Random.new(1)
local root: Folder
local folders: { [string]: Folder } = {}
local count = 0
local ground = RaycastParams.new()
ground.FilterType = Enum.RaycastFilterType.Include

MoonStreets.streets = {} :: { Street }
MoonStreets.houses = {} :: { House }
MoonStreets.boxes = {} :: { Box }
MoonStreets.zones = {} :: { Box }
MoonStreets.circles = {} :: { { any } }
MoonStreets.mask = {} :: { [number]: number }
MoonStreets.heights = {} :: { [number]: { number } }
MoonStreets.plazas = {} :: { { any } }
MoonStreets.stats = {
	houses = 0,
	shops = 0,
	flights = 0,
	bridges = 0,
	lamps = 0,
	walls = 0,
	rejected = 0,
	types = {} :: { [string]: number },
}

-- ---------------------------------------------------------------- setup

function MoonStreets.begin(opts: { root: Folder, put: any, rng: Random })
	root = opts.root
	putVibe = opts.put
	rng = opts.rng
	folders = {}
	count = 0
	ground.FilterDescendantsInstances = { terrain }
	MoonStreets.streets = {}
	MoonStreets.houses = {}
	MoonStreets.boxes = {}
	MoonStreets.zones = {}
	MoonStreets.circles = {}
	MoonStreets.mask = {}
	MoonStreets.heights = {}
	MoonStreets.plazas = {}
	MoonStreets.stats =
		{ houses = 0, shops = 0, flights = 0, bridges = 0, lamps = 0, walls = 0, rejected = 0, types = {} }
	FOOT = {}
	Blocks.reset()
	moonKit = {}
	local model = InsertService:LoadAsset(KIT)
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			moonKit[d.Name] = d
		end
	end
	terrain:SetMaterialSlot(
		MoonStreets.SLOT.street,
		Enum.Material.Cobblestone,
		"FA_cobble",
		Color3.fromRGB(118, 116, 130)
	)
	terrain:SetMaterialSlot(
		MoonStreets.SLOT.flag,
		Enum.Material.Cobblestone,
		"FA_cobble",
		Color3.fromRGB(126, 118, 126)
	)
	terrain:SetMaterialSlot(MoonStreets.SLOT.bank, Enum.Material.Rock, "FA_rock", Color3.fromRGB(112, 116, 132))
	terrain:SetMaterialSlot(MoonStreets.SLOT.moss, Enum.Material.LeafyGrass, "", Color3.fromRGB(82, 112, 86))
end

local function group(name: string): Folder
	local f = folders[name]
	if not f then
		local new = Instance.new("Folder")
		new.Name = name
		new.Parent = root
		folders[name] = new
		return new
	end
	return f
end
MoonStreets.group = group

-- reuse the folders a build already made, so a partial rebuild adds to them instead of making twins
function MoonStreets.adopt()
	for _, f in root:GetChildren() do
		if f:IsA("Folder") and not folders[f.Name] then
			folders[f.Name] = f
		end
	end
end

local function tick()
	count += 1
	if count % 30 == 0 then
		task.wait()
	end
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function face(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end
MoonStreets.face = face

local function probe(x: number, z: number): RaycastResult?
	return workspace:Raycast(Vector3.new(x, 600, z), Vector3.new(0, -700, 0), ground)
end
MoonStreets.probe = probe

local function groundY(x: number, z: number): (number, boolean)
	local hit = probe(x, z)
	if not hit then
		return -50, true
	end
	return hit.Position.Y, hit.Material == Enum.Material.Water
end
MoonStreets.groundY = groundY

-- ---------------------------------------------------------------- moon kit pieces

local function dress(part: MeshPart, mat: string)
	part.Anchored = true
	part.CanTouch = false
	part.TextureID = ""
	local card = CARDS[mat]
	if card then
		part.Material = Enum.Material.SmoothPlastic
		part.Color = Color3.new(1, 1, 1)
		part.DoubleSided = true
		part.CanCollide = false
		part.CanQuery = false
		part.CastShadow = mat ~= "Vine"
		local look = Instance.new("SurfaceAppearance")
		look.AlphaMode = Enum.AlphaMode.Transparency
		look.ColorMap = "rbxassetid://" .. card
		look.Color = if mat == "Vine" or mat == "LeavesFine" then Color3.fromRGB(196, 230, 200) else Color3.new(1, 1, 1)
		look.Parent = part
		return
	end
	local info = StreetData.mats[mat] or VibeData.mats[mat]
	if NEON[mat] then
		part.Material = Enum.Material.Neon
		part.Color = NEON[mat]
		part.CastShadow = false
		part.CanCollide = false
	elseif mat == "Iron" then
		part.Material = Enum.Material.Metal
		part.Color = Color3.fromRGB(46, 44, 56)
	elseif mat == "Cloth" then
		part.Material = Enum.Material.Fabric
		part.Color = Color3.fromRGB(60, 62, 128)
		part.CanCollide = false
	elseif mat == "Lacquer" then
		part.Material = Enum.Material.SmoothPlastic
		part.Color = Color3.fromRGB(88, 56, 96)
	elseif info and info.tex ~= "" then
		part.Material = BASE[info.tex]
		part.MaterialVariant = "FA_" .. info.tex
		part.Color = Color3.fromRGB(info.tint[1], info.tint[2], info.tint[3])
	else
		part.Material = Enum.Material.SmoothPlastic
		if info then
			part.Color = Color3.fromRGB(info.tint[1], info.tint[2], info.tint[3])
		end
	end
end

-- a moon street kit piece; size stretches the piece's own axes
function MoonStreets.piece(where: string, name: string, at: CFrame, size: Vector3, lightRange: number?): Model
	local piece = StreetData.pieces[name]
	local model = Instance.new("Model")
	model.Name = name
	for _, mesh in piece.meshes do
		local mat: string = mesh[1]
		if Flora.isCard(mat) then
			Flora.card(model, name, mat, at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * size * SCALE), size * SCALE, "moon")
			continue
		end
		local source = moonKit[name .. "__" .. mat]
		assert(source, "missing mesh " .. name .. "__" .. mat)
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = mat
		dress(part, mat)
		part.Size = source.Size * size * SCALE
		part.CFrame = at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * size * SCALE)
		part.Parent = model
	end
	local boxes = StreetData.colliders[name]
	if boxes then
		for _, mesh in model:GetChildren() do
			if mesh:IsA("BasePart") then
				mesh.CanCollide = false
			end
		end
		for _, box in boxes do
			local wall = Instance.new("Part")
			wall.Name = "Collider"
			wall.Anchored = true
			wall.CanTouch = false
			wall.CastShadow = false
			wall.Transparency = 1
			wall.Size = Vector3.new(box[4], box[5], box[6]) * size * SCALE
			wall.CFrame = at
				* CFrame.new(Vector3.new(box[1], box[2], box[3]) * size * SCALE)
				* CFrame.Angles(0, box[7], 0)
				* CFrame.Angles(0, 0, box[8])
			wall.Parent = model
		end
	end
	if lightRange ~= 0 then
		for _, l in piece.lights do
			local holder = Instance.new("Part")
			holder.Name = "Lamp"
			holder.Anchored = true
			holder.CanCollide = false
			holder.CanQuery = false
			holder.CanTouch = false
			holder.Transparency = 1
			holder.Size = Vector3.one * 0.5
			holder.CFrame = at * CFrame.new(Vector3.new(l[1], l[2], l[3]) * size * SCALE)
			local lamp = Instance.new("PointLight")
			lamp.Color = if name:match("^MCrystal") then CRYSTAL else LAMPLIGHT
			lamp.Range = lightRange or 16
			lamp.Brightness = if name:match("^MCrystal") then 1.2 elseif name == "MLamp" then 0.75 else 0.95
			lamp.Shadows = false
			lamp.Parent = holder
			holder.Parent = model
		end
	end
	model.WorldPivot = at
	model.Parent = group(where)
	tick()
	return model
end

-- ---------------------------------------------------------------- keep-out bookkeeping

local CELL = 16
local grid: { [number]: { { any } } } = {}

local function key(i: number, j: number): number
	return (i + 4096) * 8192 + (j + 4096)
end

-- circles are cheap keep-outs for decoration: streets, doors, houses
function MoonStreets.claim(p: Vector3, r: number, kind: string?)
	local item = { p, r, kind or "" }
	local i0, i1 = math.floor((p.X - r) / CELL), math.floor((p.X + r) / CELL)
	local j0, j1 = math.floor((p.Z - r) / CELL), math.floor((p.Z + r) / CELL)
	for i = i0, i1 do
		for j = j0, j1 do
			local k = key(i, j)
			local list = grid[k]
			if not list then
				list = {}
				grid[k] = list
			end
			table.insert(list, item)
		end
	end
end

function MoonStreets.free(p: Vector3, r: number): boolean
	local i, j = math.floor(p.X / CELL), math.floor(p.Z / CELL)
	for di = -2, 2 do
		for dj = -2, 2 do
			local list = grid[key(i + di, j + dj)]
			if list then
				for _, t in list do
					local q: Vector3 = t[1]
					if (p.X - q.X) ^ 2 + (p.Z - q.Z) ^ 2 < (r + t[2]) ^ 2 then
						return false
					end
				end
			end
		end
	end
	return true
end

function MoonStreets.resetGrid()
	grid = {}
end

-- 2D oriented boxes: cf is flat (yaw only), half.X across, half.Z deep
local function boxesOverlap(a: Box, b: Box): boolean
	local axes = { a.cf.RightVector, a.cf.LookVector, b.cf.RightVector, b.cf.LookVector }
	local d = flat(b.cf.Position - a.cf.Position)
	for _, ax in axes do
		local axis = flat(ax).Unit
		local ra = a.half.X * math.abs(flat(a.cf.RightVector):Dot(axis))
			+ a.half.Z * math.abs(flat(a.cf.LookVector):Dot(axis))
		local rb = b.half.X * math.abs(flat(b.cf.RightVector):Dot(axis))
			+ b.half.Z * math.abs(flat(b.cf.LookVector):Dot(axis))
		if math.abs(d:Dot(axis)) > ra + rb then
			return false
		end
	end
	return true
end
MoonStreets.boxesOverlap = boxesOverlap

local function pointBoxDistance(p: Vector3, b: Box): number
	local l = b.cf:PointToObjectSpace(Vector3.new(p.X, b.cf.Position.Y, p.Z))
	local dx = math.max(math.abs(l.X) - b.half.X, 0)
	local dz = math.max(math.abs(l.Z) - b.half.Z, 0)
	return math.sqrt(dx * dx + dz * dz)
end
MoonStreets.pointBoxDistance = pointBoxDistance

function MoonStreets.reserveBox(cf: CFrame, half: Vector3)
	table.insert(
		MoonStreets.boxes,
		{ cf = CFrame.new(cf.Position) * CFrame.Angles(0, select(2, cf:ToOrientation()), 0), half = half }
	)
	MoonStreets.claim(cf.Position, math.sqrt(half.X ^ 2 + half.Z ^ 2), "box")
end

local function inZone(p: Vector3, margin: number): boolean
	for _, z in MoonStreets.zones do
		if (flat(p - z.cf.Position)).Magnitude < 12 and pointBoxDistance(p, z) < margin then
			return true
		end
	end
	return false
end
MoonStreets.inZone = inZone

local function inBox(p: Vector3, margin: number): boolean
	for _, b in MoonStreets.boxes do
		if (flat(p - b.cf.Position)).Magnitude < 45 and pointBoxDistance(p, b) < margin then
			return true
		end
	end
	return false
end
MoonStreets.inBox = inBox

-- ---------------------------------------------------------------- street geometry

local function catmull(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, t: number): Vector3
	local t2, t3 = t * t, t * t * t
	return 0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (3 * p1 - p0 - 3 * p2 + p3) * t3)
end

local function at(st: Street, s: number): (Vector3, Vector3)
	local n = #st.samples
	local f = math.clamp(s, 0, st.length)
	local i = math.clamp(math.floor(f) + 1, 1, n - 1)
	local a, b = st.samples[i], st.samples[i + 1]
	local u = math.clamp(f - a.s, 0, 1)
	return a.p:Lerp(b.p, u), (a.t:Lerp(b.t, u)).Unit
end
MoonStreets.at = at

local function yAt(st: Street, s: number): number
	local f = math.clamp(s, 0, st.length)
	for _, sp in st.spans do
		if f <= sp.s1 + 1e-6 then
			if sp.s1 - sp.s0 < 1e-6 then
				return sp.y1
			end
			return sp.y0 + (sp.y1 - sp.y0) * (f - sp.s0) / (sp.s1 - sp.s0)
		end
	end
	return st.spans[#st.spans].y1
end
MoonStreets.yAt = yAt

local function onFlight(st: Street, s0: number, s1: number): boolean
	for _, sp in st.spans do
		if sp.flight and sp.s1 > s0 and sp.s0 < s1 then
			return true
		end
	end
	return false
end
MoonStreets.onFlight = onFlight

-- the median of the ground round a point, ignoring water
local function levelAt(p: Vector3): number
	local ys = {}
	for _, o in
		{ Vector3.zero, Vector3.new(5, 0, 0), Vector3.new(-5, 0, 0), Vector3.new(0, 0, 5), Vector3.new(0, 0, -5) }
	do
		local y, wet = groundY(p.X + o.X, p.Z + o.Z)
		if not wet then
			table.insert(ys, y)
		end
	end
	if #ys == 0 then
		return 10
	end
	table.sort(ys)
	return ys[math.ceil(#ys / 2)]
end

--[[ def: { name, pts = { Vector3 (Y = level, or NaN to read the ground) }, width, houses = { sides }, mix,
	canal = width?, lamps = spacing?, reach = { [1] = studs, [-1] = studs } } ]]
function MoonStreets.lay(def: any): Street
	local pts: { Vector3 } = {}
	local levels: { number } = {}
	for _, p in def.pts do
		table.insert(pts, flat(p))
		table.insert(levels, if p.Y ~= p.Y then levelAt(p) else p.Y)
	end
	local dense: { Vector3 } = { pts[1] }
	local ctrlS = { 0 }
	local total = 0
	for i = 1, #pts - 1 do
		local p0 = pts[i - 1] or (2 * pts[i] - pts[i + 1])
		local p3 = pts[i + 2] or (2 * pts[i + 1] - pts[i])
		local steps = math.max(4, math.ceil((pts[i + 1] - pts[i]).Magnitude / 0.5))
		for k = 1, steps do
			local q = catmull(p0, pts[i], pts[i + 1], p3, k / steps)
			total += (q - dense[#dense]).Magnitude
			table.insert(dense, q)
		end
		table.insert(ctrlS, total)
	end
	local samples: { Sample } = {}
	local acc, j = 0, 1
	local cum = { 0 }
	for i = 2, #dense do
		cum[i] = cum[i - 1] + (dense[i] - dense[i - 1]).Magnitude
	end
	local s = 0
	while s <= total do
		while j < #dense - 1 and cum[j + 1] < s do
			j += 1
		end
		local seg = cum[j + 1] - cum[j]
		local u = if seg > 0 then (s - cum[j]) / seg else 0
		table.insert(samples, { p = dense[j]:Lerp(dense[j + 1], u), t = Vector3.zero, s = s })
		s += 1
	end
	acc = total
	for i, sm in samples do
		local a = samples[math.max(1, i - 2)].p
		local b = samples[math.min(#samples, i + 2)].p
		sm.t = (b - a).Unit
	end
	-- height profile: gentle segments are ramps, steep ones become flights with landings
	local spans: { Span } = {}
	for i = 1, #pts - 1 do
		local s0, s1 = ctrlS[i], ctrlS[i + 1]
		local y0, y1 = levels[i], levels[i + 1]
		local L, H = s1 - s0, y1 - y0
		if math.abs(H) <= 0.11 * L then
			table.insert(spans, { s0 = s0, s1 = s1, y0 = y0, y1 = y1, flight = false })
		else
			local n = math.max(1, math.ceil(math.abs(H) / 6.5))
			local rise = math.abs(H) / n
			local run = rise * 2
			if L - run * n < (n + 1) * 5 then
				run = math.max(rise / 0.68, (L - (n + 1) * 5) / n)
			end
			local land = math.max(0, (L - run * n) / (n + 1))
			local sgn = if H > 0 then 1 else -1
			local cs, cy = s0, y0
			for k = 1, n do
				table.insert(spans, { s0 = cs, s1 = cs + land, y0 = cy, y1 = cy, flight = false })
				cs += land
				table.insert(spans, { s0 = cs, s1 = cs + run, y0 = cy, y1 = cy + sgn * rise, flight = true })
				cs += run
				cy += sgn * rise
			end
			table.insert(spans, { s0 = cs, s1 = s1, y0 = cy, y1 = y1, flight = false })
		end
	end
	local st: Street = {
		name = def.name,
		width = def.width or 14,
		samples = samples,
		length = acc,
		spans = spans,
		reach = def.reach or { [1] = 3, [-1] = 3 },
		houses = def.houses or {},
		mix = def.mix or "homes",
		canal = def.canal,
		lamps = def.lamps or 28,
		start = def.start,
		stop = def.stop,
		shopChance = def.shops or 0.3,
	}
	for _, side in st.houses do
		st.reach[side] = math.max(st.reach[side] or 0, 30)
	end
	table.insert(MoonStreets.streets, st)
	for _, sm in samples do
		if math.floor(sm.s) % 4 == 0 then
			MoonStreets.claim(sm.p, st.width / 2 + 0.5, "street")
		end
	end
	return st
end

local PRIORITY = { [40] = 4, [41] = 3, [43] = 2, [2] = 1 }

local function markCell(x: number, z: number, slot: number)
	local k = key(math.floor(x / 4), math.floor(z / 4))
	local old = MoonStreets.mask[k]
	if not old or (PRIORITY[slot] or 0) > (PRIORITY[old] or 0) then
		MoonStreets.mask[k] = slot
	end
end
MoonStreets.markCell = markCell

-- the surface height each 4-stud column should end up at; a higher rank wins, NaN keeps a column untouched (canals)
local function setHeight(x: number, z: number, y: number, rank: number)
	local k = key(math.floor(x / 4), math.floor(z / 4))
	local old = MoonStreets.heights[k]
	if not old or rank >= old[2] then
		MoonStreets.heights[k] = { y, rank }
	end
end
MoonStreets.setHeight = setHeight

local function stamp(p: Vector3, r: number, slot: number)
	for dx = -r, r, 2 do
		for dz = -r, r, 2 do
			if dx * dx + dz * dz <= r * r then
				markCell(p.X + dx, p.Z + dz, slot)
			end
		end
	end
end

-- ---------------------------------------------------------------- ground shaping

local function slab(centre: Vector3, across: Vector3, size: Vector3, mat: Enum.Material)
	terrain:FillBlock(CFrame.fromMatrix(centre, across, UP), size, mat)
end

function MoonStreets.shape(st: Street)
	local w = st.width / 2
	local s = 0
	while s <= st.length do
		local p, t = at(st, s)
		local y = yAt(st, s)
		local side = Vector3.new(-t.Z, 0, t.X)
		local flightHere = onFlight(st, s - 1, s + 1)
		local lo, hi = -(w + (st.reach[-1] or 3)), w + (st.reach[1] or 3)
		local bedTop = if flightHere then y - 1.2 else y
		slab(
			p + side * ((lo + hi) / 2) + Vector3.new(0, bedTop - 14, 0),
			side,
			Vector3.new(hi - lo, 28, 3),
			Enum.Material.Slate
		)
		local clo = -(w + (if table.find(st.houses, -1) then st.reach[-1] else 1.5))
		local chi = w + (if table.find(st.houses, 1) then st.reach[1] else 1.5)
		slab(
			p + side * ((clo + chi) / 2) + Vector3.new(0, bedTop + 30, 0),
			side,
			Vector3.new(chi - clo, 60, 3),
			Enum.Material.Air
		)
		-- terrace the cut behind the houses so the hill steps back instead of standing as a sheer wall
		for _, sgn in { -1, 1 } do
			if table.find(st.houses, sgn) then
				local edge = w + st.reach[sgn]
				for tier = 1, 3 do
					local mid = edge + (tier - 0.5) * 6
					slab(
						p + side * (sgn * mid) + Vector3.new(0, bedTop + tier * 5 + 30, 0),
						side,
						Vector3.new(6, 60, 3),
						Enum.Material.Air
					)
				end
			end
		end
		for o = -w, w, 2 do
			markCell(p.X + side.X * o, p.Z + side.Z * o, MoonStreets.SLOT.street)
			setHeight(p.X + side.X * o, p.Z + side.Z * o, bedTop, 3)
		end
		for o = clo, chi, 2 do
			if math.abs(o) > w then
				setHeight(p.X + side.X * o, p.Z + side.Z * o, bedTop, 1)
			end
		end
		for _, sgn in { -1, 1 } do
			local reach = st.reach[sgn] or 3
			for o = w, w + reach, 2 do
				markCell(
					p.X + side.X * o * sgn,
					p.Z + side.Z * o * sgn,
					if o <= w + 7 then MoonStreets.SLOT.flag else 2
				)
			end
		end
		s += 2
		if math.floor(s) % 24 == 0 then
			task.wait()
		end
	end
end

-- paving only: marks a street already shaped so paint() lays its cobbles and kerb flags again
function MoonStreets.markStreet(st: Street)
	local w = st.width / 2
	local s = 0
	while s <= st.length do
		local p, t = at(st, s)
		local side = Vector3.new(-t.Z, 0, t.X)
		for o = -w, w, 2 do
			markCell(p.X + side.X * o, p.Z + side.Z * o, MoonStreets.SLOT.street)
		end
		for _, sgn in { -1, 1 } do
			for o = w, w + 5, 2 do
				markCell(p.X + side.X * o * sgn, p.Z + side.Z * o * sgn, MoonStreets.SLOT.flag)
			end
		end
		s += 2
	end
end

function MoonStreets.plaza(c: Vector3, r: number, y: number)
	terrain:FillCylinder(CFrame.new(c.X, y - 14, c.Z), 28, r + 2, Enum.Material.Slate)
	terrain:FillCylinder(CFrame.new(c.X, y + 30, c.Z), 60, r, Enum.Material.Air)
	stamp(Vector3.new(c.X, y, c.Z), r, MoonStreets.SLOT.flag)
	for dx = -r, r, 2 do
		for dz = -r, r, 2 do
			if dx * dx + dz * dz <= r * r then
				setHeight(c.X + dx, c.Z + dz, y, 3)
			end
		end
	end
	table.insert(MoonStreets.plazas, { Vector3.new(c.X, y, c.Z), r })
	for a = 0, 6.28, 0.35 do
		MoonStreets.claim(Vector3.new(c.X + math.cos(a) * r * 0.55, y, c.Z + math.sin(a) * r * 0.55), r * 0.5, "plaza")
	end
end

-- a square that is already shaped: only its keep-outs, for a rebuild that leaves the ground alone
function MoonStreets.plazaMark(c: Vector3, r: number, y: number)
	stamp(Vector3.new(c.X, y, c.Z), r, MoonStreets.SLOT.flag)
	table.insert(MoonStreets.plazas, { Vector3.new(c.X, y, c.Z), r })
	for a = 0, 6.28, 0.35 do
		MoonStreets.claim(Vector3.new(c.X + math.cos(a) * r * 0.55, y, c.Z + math.sin(a) * r * 0.55), r * 0.5, "plaza")
	end
end

-- ---------------------------------------------------------------- stairs, canals, bridges

function MoonStreets.flights(st: Street)
	for _, sp in st.spans do
		if not sp.flight then
			continue
		end
		local a = at(st, sp.s0)
		local b = at(st, sp.s1)
		local low, high = a, b
		local ylow, yhigh = sp.y0, sp.y1
		if sp.y1 < sp.y0 then
			low, high, ylow, yhigh = b, a, sp.y1, sp.y0
		end
		local d = flat(high - low)
		local run = d.Magnitude
		d = d.Unit
		local rise = yhigh - ylow
		local foot = Vector3.new(low.X, ylow, low.Z)
		local cf = CFrame.lookAt(foot, foot - d)
		local across = (st.width - 1.2) / (StreetData.step.width * SCALE)
		local size = Vector3.new(
			across,
			rise / (StreetData.step.rise * StreetData.step.count * SCALE),
			run / (StreetData.step.run * StreetData.step.count * SCALE)
		)
		MoonStreets.piece("Stairs", "MFlight", cf, size, 0)
		local half = (st.width - 1.2) / 2 + 0.55
		for _, sgn in { -1, 1 } do
			MoonStreets.piece(
				"Stairs",
				"MRailStair",
				cf * CFrame.new(sgn * half, 0, 0),
				Vector3.new(1, size.Y, size.Z),
				0
			)
		end
		-- the walking surface is a smooth ramp along the stair nosings, run down to the street so the first step is no ledge
		local stepRun = run / StreetData.step.count
		local p0 = cf * Vector3.new(0, 0, -stepRun)
		local p1 = cf * Vector3.new(0, rise, run - stepRun)
		local ramp = Instance.new("Part")
		ramp.Name = "Ramp"
		ramp.Anchored = true
		ramp.CanTouch = false
		ramp.Transparency = 1
		ramp.Size = Vector3.new(st.width - 1.4, 0.4, (p1 - p0).Magnitude)
		ramp.CFrame = CFrame.lookAt((p0 + p1) / 2, p1) * CFrame.new(0, -0.2, 0)
		ramp.Parent = group("Stairs")
		MoonStreets.stats.flights += 1
		tick()
	end
end

function MoonStreets.canal(st: Street, bridgeEvery: number)
	local cw = st.canal :: number
	local s = 0
	local nextBridge = rng:NextNumber(18, bridgeEvery)
	local bridges = {}
	while s < st.length do
		local p, t = at(st, s)
		local y = yAt(st, s)
		local side = Vector3.new(-t.Z, 0, t.X)
		slab(p + Vector3.new(0, y - 3.5, 0), side, Vector3.new(cw, 7, 3), Enum.Material.Air)
		slab(p + Vector3.new(0, y - 9, 0), side, Vector3.new(cw + 2, 4, 3), Enum.Material.Slate)
		slab(p + Vector3.new(0, y - 5.7, 0), side, Vector3.new(cw, 2.6, 3), Enum.Material.Water)
		for o = -(cw / 2 + 1.6), cw / 2 + 1.6, 2 do
			setHeight(p.X + side.X * o, p.Z + side.Z * o, NAN, 5)
		end
		s += 2
	end
	s = 2
	while s < st.length - 6 do
		if s >= nextBridge and s < st.length - 14 then
			table.insert(bridges, s)
			nextBridge = s + rng:NextNumber(bridgeEvery * 0.7, bridgeEvery * 1.2)
		end
		s += 2
	end
	for _, bs in bridges do
		local p, t = at(st, bs)
		local y = yAt(st, bs)
		local cf = CFrame.fromMatrix(Vector3.new(p.X, y, p.Z), Vector3.new(-t.Z, 0, t.X), UP)
		MoonStreets.piece("Bridges", "MBridge", cf, Vector3.new(cw / 9.6, 1, 1), 14)
		table.insert(
			MoonStreets.boxes,
			{
				cf = CFrame.fromMatrix(Vector3.new(p.X, 0, p.Z), Vector3.new(-t.Z, 0, t.X), UP),
				half = Vector3.new(cw * 1.12 + 0.8, 0, 6.6),
			}
		)
		MoonStreets.stats.bridges += 1
	end
	-- channel walls and rails, leaving the bridge mouths open
	s = 0
	while s < st.length - 1 do
		local function clearOfBridges(c: number, half: number): boolean
			for _, bs in bridges do
				if math.abs(bs - c) < 6.2 + half then
					return false
				end
			end
			return true
		end
		local p, t = at(st, s + 3)
		local y = yAt(st, s + 3)
		local side = Vector3.new(-t.Z, 0, t.X)
		for _, sgn in { -1, 1 } do
			local q = p + side * sgn * (cw / 2 + 1.0)
			putVibe(
				"Canals",
				"WallB",
				Vector3.new(q.X, y - 6.6, q.Z),
				face(side * sgn),
				Vector3.new(6.4 / 19.2 * 1.02, 6.7 / 12.8, 1)
			)
			-- rails run right up to each bridge mouth so nobody can step into the channel beside it
			local pieces = if clearOfBridges(s + 3.2, 3.2)
				then { { s + 3.2, 1 } }
				else { { s + 1.6, 0.5 }, { s + 4.8, 0.5 } }
			for _, rail in pieces do
				if rail[2] == 1 or clearOfBridges(rail[1], 1.6) then
					local rp, rt = at(st, rail[1])
					local rside = Vector3.new(-rt.Z, 0, rt.X)
					local r = rp + rside * sgn * (cw / 2 + 0.5)
					local ry = yAt(st, rail[1])
					MoonStreets.piece(
						"Canals",
						"MRail",
						CFrame.lookAt(Vector3.new(r.X, ry, r.Z), Vector3.new(r.X, ry, r.Z) + rside * sgn),
						Vector3.new(rail[2], 1, 1),
						0
					)
				end
			end
		end
		s += 6.4
	end
	return bridges
end

-- ---------------------------------------------------------------- houses

local footprint: (string) -> Foot
footprint = function(name: string): Foot
	local f = FOOT[name]
	if f then
		return f
	end
	if Blocks.isBlock(name) then
		local foot = Blocks.layout(name, footprint).foot
		FOOT[name] = foot
		return foot
	end
	if Buildings.has(name) then
		FOOT[name] = Buildings.footprint(name)
		return FOOT[name]
	end
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	local boxes = VibeData.colliders[name]
	if boxes then
		for _, b in boxes do
			if b[8] == 0 and b[7] == 0 then
				local c, s = Vector3.new(b[1], 0, b[3]), Vector3.new(b[4], 0, b[6]) / 2
				lo, hi = lo:Min(c - s), hi:Max(c + s)
			end
		end
	end
	local door = DOOR[name]
	local new: Foot
	if lo.X == math.huge then
		local r = if name == "Tower" then 5.6 elseif name == "Stall" then 3.6 else 6
		new = {
			half = Vector3.new(r, 0, if name == "Stall" then 2.4 else r),
			centre = Vector3.zero,
			door = nil,
			eave = 30,
			floors = 3,
		}
	else
		new = {
			half = (hi - lo) / 2,
			centre = (hi + lo) / 2,
			door = if door then Vector3.new(door[1] / 5, 0, -door[2] / 2) else nil,
			eave = 5 + (FLOORS[name] or 1) * 4.6,
			floors = FLOORS[name] or 1,
		}
	end
	FOOT[name] = new
	return new
end
MoonStreets.footprint = footprint

-- the old kit's three houses mixed with the five Kyoto types; no type should pass about 30 percent of a town
local MIX: { [string]: { { any } } } = {
	shops = {
		{ "MShop", 4 },
		{ "HouseA", 2.5 },
		{ "HouseB", 2 },
		{ "HouseC", 1.5 },
		{ "MTeahouse", 1.6 },
		{ "MTerrace", 1.5 },
		{ "MCanal", 1.2 },
	},
	homes = {
		{ "MTerrace", 3 },
		{ "HouseB", 3 },
		{ "HouseC", 2.5 },
		{ "MCanal", 2 },
		{ "HouseA", 1.5 },
		{ "MShop", 1.2 },
	},
	tall = {
		{ "MCanal", 3 },
		{ "HouseA", 2.5 },
		{ "MTerrace", 2 },
		{ "MShop", 2 },
		{ "HouseC", 1.2 },
		{ "MMoonTower", 0.5 },
	},
	shore = {
		{ "MCanal", 4 },
		{ "MTerrace", 2 },
		{ "MShop", 2 },
		{ "MTeahouse", 1.2 },
		{ "HouseB", 1.5 },
		{ "HouseC", 1 },
	},
}
MoonStreets.MIX = MIX

-- a mix entry is { name, weight, roof?, kmin?, kmax? }
local function choose(mix: string): (string, string?, number, number)
	local list = MoonStreets.MIX[mix] or MoonStreets.MIX.homes
	local total = 0
	for _, e in list do
		total += e[2]
	end
	local roll = rng:NextNumber() * total
	for _, e in list do
		roll -= e[2]
		if roll <= 0 then
			return e[1], e[3], e[4] or 0.98, e[5] or 1.18
		end
	end
	local e = list[1]
	return e[1], e[3], e[4] or 0.98, e[5] or 1.18
end

-- within a run the buildings stand shoulder to shoulder; a run ends in a short break (a lane, a garden gap)
MoonStreets.GAP = { inner = { 0.3, 1.1 }, group = { 4.8, 6.8 }, run = { 2, 4 } }

local function streetClear(b: Box, ignore: Street?): boolean
	for _, st in MoonStreets.streets do
		local hw = st.width / 2 - 0.1
		for i = 1, #st.samples, 2 do
			local q = st.samples[i].p
			if (flat(q - b.cf.Position)).Magnitude < 40 and pointBoxDistance(q, b) < hw then
				return false
			end
		end
	end
	for _, pz in MoonStreets.plazas do
		if pointBoxDistance(pz[1], b) < pz[2] - 0.5 then
			return false
		end
	end
	return true
end

-- true when p lies on a street's walking width, plus margin
function MoonStreets.onStreet(p: Vector3, margin: number): boolean
	for _, st in MoonStreets.streets do
		local hw = st.width / 2 + margin
		for i = 1, #st.samples, 2 do
			if flat(st.samples[i].p - p).Magnitude < hw then
				return true
			end
		end
	end
	return false
end

local function boxClear(b: Box): boolean
	for _, o in MoonStreets.boxes do
		if (flat(o.cf.Position - b.cf.Position)).Magnitude < 60 and boxesOverlap(o, b) then
			return false
		end
	end
	return true
end

local function zoneClear(b: Box): boolean
	for _, z in MoonStreets.zones do
		if (flat(z.cf.Position - b.cf.Position)).Magnitude < 40 and boxesOverlap(z, b) then
			return false
		end
	end
	return true
end

-- level ground under a building so no terrain shows inside a room, and stone under it down to the slope
local function pad(cf: CFrame, half: Vector3, base: number, lowest: number)
	local flatCf = CFrame.new(cf.Position.X, 0, cf.Position.Z) * cf.Rotation
	local depth = math.max(8, base - lowest + 6)
	terrain:FillBlock(
		flatCf + Vector3.new(0, base - 2.6 - depth / 2, 0),
		Vector3.new(half.X * 2 - 1.5, depth, half.Z * 2 - 1.5),
		Enum.Material.Slate
	)
	terrain:FillBlock(
		flatCf + Vector3.new(0, base + 24, 0),
		Vector3.new(half.X * 2 - 1.5, 48, half.Z * 2 - 1.5),
		Enum.Material.Air
	)
	for dx = -half.X + 1, half.X - 1, 2 do
		for dz = -half.Z + 1, half.Z - 1, 2 do
			local q = flatCf * Vector3.new(dx, 0, dz)
			setHeight(q.X, q.Z, base - 1.4, 2)
		end
	end
end

local function decorateShop(h: House, k: number)
	if not DOOR[h.name] then
		return
	end
	local w, d = DOOR[h.name][1], DOOR[h.name][2]
	local u = SCALE * k
	local eave = MoonStreets.piece(
		"Shopfronts",
		"MEave",
		h.cf * CFrame.new(0, 5.0 * u - 0.3, -(d / 2 + 0.62) * u),
		Vector3.new((w + 0.8) / 12 * k, k, k),
		0
	)
	local noren = MoonStreets.piece(
		"Shopfronts",
		"MNoren",
		h.cf * CFrame.new(w / 5 * u, 4.62 * u, -(d / 2 + 0.66) * u),
		Vector3.one * k,
		0
	)
	for _, p in { eave, noren } do
		for _, part in p:GetDescendants() do
			if part:IsA("BasePart") then
				part.CanCollide = false
			end
		end
	end
	table.insert(h.extras, eave)
	table.insert(h.extras, noren)
	MoonStreets.stats.shops += 1
end

local PLASTER = Color3.fromRGB(226, 216, 200)
local WALL_CAP = Color3.fromRGB(96, 92, 140)
local WALL_FOOT = Color3.fromRGB(140, 134, 152)

local function wallPart(parent: Instance, name: string, cf: CFrame, size: Vector3, colour: Color3, mat: Enum.Material, variant: string?)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.Size = size
	p.CFrame = cf
	p.Color = colour
	p.Material = mat
	if variant then
		p.MaterialVariant = variant
	end
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- a Kyoto garden wall: stone footing, cream plaster, a dark tile cap overhanging both faces
function MoonStreets.gardenWall(cf: CFrame, length: number, height: number?): Model
	local h = height or 5.2
	local m = Instance.new("Model")
	m.Name = "GardenWall"
	wallPart(m, "Footing", cf * CFrame.new(0, 0.5, 0), Vector3.new(length, 1.4, 1.5), WALL_FOOT, Enum.Material.Brick, "FA_stone")
	wallPart(m, "Plaster", cf * CFrame.new(0, 0.6 + h / 2, 0), Vector3.new(length - 0.1, h - 0.2, 1.1), PLASTER, Enum.Material.Plaster)
	local cap = wallPart(m, "Cap", cf * CFrame.new(0, 0.6 + h + 0.15, 0), Vector3.new(length + 0.4, 0.5, 2.3), WALL_CAP, Enum.Material.Slate, "FA_slate")
	cap.CanCollide = false
	wallPart(m, "Ridge", cf * CFrame.new(0, 0.6 + h + 0.55, 0), Vector3.new(length + 0.4, 0.35, 0.6), WALL_CAP, Enum.Material.Slate, "FA_slate").CanCollide = false
	m.WorldPivot = cf
	m.Parent = group("Walls")
	tick()
	return m
end

-- every doorway of a block, in world space, for the clearance check before the block is placed
local function blockZones(name: string, c: Vector3, yaw: number, k: number): { Box }
	local layout = Blocks.layout(name, footprint)
	local u = SCALE * k
	local origin = CFrame.new(c) * CFrame.Angles(0, yaw, 0)
	local list: { Box } = {}
	for _, comp in layout.comps do
		local f = footprint(comp.piece)
		if comp.door and f.door then
			local cu = SCALE * comp.k * k
			local ct = CFrame.Angles(0, yaw + comp.yaw, 0)
			local pos = origin * (Vector3.new(comp.ox, 0, comp.oz) * u)
			local doorW = pos + ct:VectorToWorldSpace((f.door :: Vector3) * cu)
			table.insert(list, { cf = CFrame.new(doorW.X, 0, doorW.Z) * ct * CFrame.new(0, 0, -3.8), half = Vector3.new(3.0, 0, 3.6) })
		end
	end
	return list
end

-- a composed block: every building is its own house with its own door; the block box and its mouth keep others out
local blockId = 0
local function placeBlock(name: string, c: Vector3, yaw: number, k: number, roof: string?, village: string, street: string, yd: number, box: Box, lowest: number): { Model }
	local layout = Blocks.layout(name, footprint)
	local u = SCALE * k
	local turn = CFrame.Angles(0, yaw, 0)
	local origin = CFrame.new(c) * turn
	blockId += 1
	local id = name .. "_" .. blockId
	table.insert(MoonStreets.boxes, box)
	MoonStreets.claim(box.cf.Position, math.max(box.half.X, box.half.Z) + 0.5, "house")
	MoonStreets.stats.blocks = (MoonStreets.stats.blocks or 0) + 1
	pad(CFrame.new(box.cf.Position.X, c.Y, box.cf.Position.Z) * turn, box.half, c.Y, lowest)
	for _, y in layout.yards do
		for dx = -y[3], y[3], 1.25 do
			for dz = -y[4], y[4], 1.25 do
				local q = origin * (Vector3.new(y[1] + dx, 0, y[2] + dz) * u)
				setHeight(q.X, q.Z, yd - 0.05, 3)
				markCell(q.X, q.Z, MoonStreets.SLOT.flag)
			end
		end
	end
	local made: { Model } = {}
	for _, comp in layout.comps do
		local cyaw = yaw + comp.yaw
		local ck = comp.k * k
		local pos = origin * (Vector3.new(comp.ox, 0, comp.oz) * u)
		local model = putVibe("Houses", comp.piece, Vector3.new(pos.X, c.Y, pos.Z), cyaw, ck, comp.roof or roof)
		model:SetAttribute("Block", id)
		model:SetAttribute("Village", village)
		table.insert(made, model)
		local f = footprint(comp.piece)
		if comp.door and f.door then
			local cu = SCALE * ck
			local ct = CFrame.Angles(0, cyaw, 0)
			local doorW = pos + ct:VectorToWorldSpace((f.door :: Vector3) * cu)
			local out = ct:VectorToWorldSpace(Vector3.new(0, 0, -1))
			local zone: Box = { cf = CFrame.new(doorW.X, 0, doorW.Z) * ct * CFrame.new(0, 0, -3.8), half = Vector3.new(3.0, 0, 3.6) }
			for dx = -3, 3, 2 do
				for dz = 0, 7.6, 1.9 do
					local q = zone.cf * Vector3.new(dx, 0, dz - 3.8)
					setHeight(q.X, q.Z, yd - 0.05, 3)
				end
			end
			local h: House = { model = model, name = comp.piece, cf = CFrame.new(pos.X, c.Y, pos.Z) * ct, half = f.half * cu, door = Vector3.new(doorW.X, yd, doorW.Z), out = out, extras = {}, k = ck, village = village, street = street }
			model:SetAttribute("Street", street)
			model:SetAttribute("Door", h.door)
			model:SetAttribute("Out", out)
			table.insert(MoonStreets.houses, h)
			table.insert(MoonStreets.zones, zone)
			MoonStreets.claim(zone.cf.Position, 4.6, "door")
			MoonStreets.stats.houses += 1
		end
		MoonStreets.stats.types[comp.piece] = (MoonStreets.stats.types[comp.piece] or 0) + 1
	end
	MoonStreets.stats.types[name] = (MoonStreets.stats.types[name] or 0) + 1
	if layout.gate then
		local g = origin * (Vector3.new(layout.gate[1], 0, layout.gate[2]) * u)
		local gm = MoonStreets.piece("Landmarks", "MGate", CFrame.new(g.X, yd - 0.05, g.Z) * turn, Vector3.one * 0.9, 12)
		gm:SetAttribute("Block", id)
	end
	for _, w in layout.walls do
		local q = origin * (Vector3.new(w[1], 0, w[2]) * u)
		local len = w[3] * u + 0.6
		if len > 2 then
			MoonStreets.gardenWall(CFrame.new(q.X, yd - 0.6, q.Z) * turn, len):SetAttribute("Block", id)
		end
	end
	for _, p in layout.props do
		local q = origin * (Vector3.new(p.x, 0, p.z) * u)
		local tree = p.piece == "Sakura" or p.piece:match("^MWillow") ~= nil
		if inZone(q, if tree then 4.5 else 1.8) then
			continue
		end
		local m
		if StreetData.pieces[p.piece] then
			m = MoonStreets.piece("Props", p.piece, CFrame.new(q.X, yd - 0.05, q.Z) * CFrame.Angles(0, yaw + p.yaw, 0), Vector3.one * p.k, if p.piece == "MToro" then 12 else 0)
		else
			m = putVibe(if p.piece == "Sakura" then "Trees" else "Props", p.piece, Vector3.new(q.X, yd - 0.1, q.Z), yaw + p.yaw, p.k)
		end
		m:SetAttribute("Block", id)
		MoonStreets.claim(q, 1.6, "prop")
	end
	return made
end
MoonStreets.placeBlock = placeBlock

-- walks one side of a street, putting houses shoulder to shoulder with their doors on the street
-- one single house: ground pad, the model, its door record, its box and doorway kept free, sometimes a shopfront
local function addHouse(name: string, roof: string?, cf: CFrame, half: Vector3, base: number, lowest: number, C: Vector3, yaw: number, k: number, doorW: Vector3, yd: number, out: Vector3, box: Box, zone: Box, village: string, street: string, shopChance: number)
	local u = SCALE * k
	pad(cf, half, base, lowest)
	local model = putVibe("Houses", name, Vector3.new(C.X, base, C.Z), yaw, k, roof)
	local h: House = {
		model = model,
		name = name,
		cf = cf,
		half = half,
		door = Vector3.new(doorW.X, yd, doorW.Z),
		out = out,
		extras = {},
		k = k,
		village = village,
		street = street,
	}
	model:SetAttribute("Village", village)
	model:SetAttribute("Street", street)
	model:SetAttribute("Door", h.door)
	model:SetAttribute("Out", out)
	table.insert(MoonStreets.houses, h)
	table.insert(MoonStreets.boxes, box)
	table.insert(MoonStreets.zones, zone)
	MoonStreets.claim(box.cf.Position, math.max(half.X, half.Z) + 0.5, "house")
	MoonStreets.claim(zone.cf.Position, 4.6, "door")
	if rng:NextNumber() < shopChance then
		decorateShop(h, k)
	end
	if DOOR[name] then
		local step = Instance.new("Part")
		step.Name = "DoorStep"
		step.Anchored = true
		step.CanTouch = false
		step.Material = Enum.Material.Brick
		step.MaterialVariant = "FA_stone"
		step.Color = Color3.fromRGB(176, 170, 182)
		step.Size = Vector3.new(3.4 * u, 1.6, 1.5)
		step.CFrame = CFrame.lookAt(h.door, h.door + out) * CFrame.new(0, -0.62, -0.45)
		step.Parent = model
	end
	MoonStreets.stats.types[name] = (MoonStreets.stats.types[name] or 0) + 1
	MoonStreets.stats.houses += 1
end

function MoonStreets.line(st: Street, side: number, village: string, opts: any?)
	local o = opts or {}
	local s = st.start or 4
	local stop = st.stop or (st.length - 4)
	local G = MoonStreets.GAP
	local run, runLen = 0, rng:NextInteger(G.run[1], G.run[2])
	local prevEave, prevEnd = -100, -100
	local placed = 0
	local lastName = ""
	while s < stop do
		local done = false
		for try = 1, 10 do
			local name, roof, kmin, kmax = choose(if o.mix and side == o.side then o.mix else st.mix)
			-- the same building twice in a row reads as copy-paste from the street
			if name == lastName and try < 8 then
				continue
			end
			local isBlock = Blocks.isBlock(name)
			if isBlock and o.noBlocks then
				continue
			end
			local f = footprint(name)
			local k = rng:NextNumber(kmin, kmax)
			local u = SCALE * k
			local half = f.half * u + Vector3.new(0.15, 0, 0.15)
			local frontage = half.X * 2
			if s + frontage > stop then
				break
			end
			local sc = s + frontage / 2
			local P, T = at(st, sc)
			local n = Vector3.new(-T.Z, 0, T.X) * side
			local setback = if onFlight(st, sc - 14, sc + 14)
				then rng:NextNumber(0.4, 1.2)
				else rng:NextNumber(0.4, 2.6)
			local C = P + n * (st.width / 2 + setback + half.Z - f.centre.Z * u)
			local yaw = face(-n) + rng:NextNumber(-0.045, 0.045)
			local turn = CFrame.Angles(0, yaw, 0)
			local doorL = (f.door :: Vector3) * u
			local doorW = C + turn:VectorToWorldSpace(doorL)
			local sd = sc + (doorW - P):Dot(T)
			if onFlight(st, sd - 4, sd + 4) then
				continue
			end
			local yd = yAt(st, sd)
			local base = yd - 0.12
			local cf = CFrame.new(C.X, base, C.Z) * turn
			local box: Box = { cf = CFrame.new(C.X, 0, C.Z) * turn * CFrame.new(f.centre * u), half = half }
			if not boxClear(box) or not streetClear(box) or not zoneClear(box) then
				continue
			end
			local out = turn:VectorToWorldSpace(Vector3.new(0, 0, -1))
			local zone: Box = {
				cf = CFrame.new(doorW.X, 0, doorW.Z) * turn * CFrame.new(0, 0, -3.8),
				half = Vector3.new(3.0, 0, 3.6),
			}
			if not boxClear(zone) then
				continue
			end
			if isBlock then
				local blocked = false
				for _, z in blockZones(name, Vector3.new(C.X, 0, C.Z), yaw, k) do
					if not boxClear(z) then
						blocked = true
						break
					end
				end
				if blocked then
					continue
				end
			end
			local lowest, wet, highest = math.huge, false, -math.huge
			for _, c in
				{
					Vector3.zero,
					Vector3.new(1, 0, 1),
					Vector3.new(-1, 0, 1),
					Vector3.new(1, 0, -1),
					Vector3.new(-1, 0, -1),
				}
			do
				local q = box.cf * (c * half * 0.95)
				local gy, isWet = groundY(q.X, q.Z)
				lowest, highest = math.min(lowest, gy), math.max(highest, gy)
				wet = wet or isWet
			end
			if (wet and not o.overWater) or base - lowest > (o.maxFill or 16) or highest - base > (o.maxCut or 40) then
				continue
			end
			local eave = base + f.eave * u
			local gapBefore = s - prevEnd
			if gapBefore < 3 and math.abs(eave - prevEave) < 1.6 then
				continue
			end
			if isBlock then
				placeBlock(name, Vector3.new(C.X, base, C.Z), yaw, k, roof, village, st.name, yd, box, lowest)
				if Blocks.layout(name, footprint).mouth then
					table.insert(MoonStreets.zones, zone)
				end
				placed += 1
				prevEave = eave
				prevEnd = s + frontage
				lastName = name
				run, runLen = 0, rng:NextInteger(G.run[1], G.run[2])
				s = s + frontage + rng:NextNumber(G.group[1], G.group[2])
				done = true
				break
			end
			addHouse(name, roof, cf, half, base, lowest, C, yaw, k, doorW, yd, out, box, zone, village, st.name, st.shopChance)
			placed += 1
			prevEave = eave
			run += 1
			local gap = rng:NextNumber(G.inner[1], G.inner[2])
			if run >= runLen then
				gap = rng:NextNumber(G.group[1], G.group[2])
				run, runLen = 0, rng:NextInteger(G.run[1], G.run[2])
			end
			prevEnd = s + frontage
			lastName = name
			s = s + frontage + gap
			done = true
			break
		end
		if not done then
			MoonStreets.stats.rejected += 1
			s += 1.6
		end
	end
	return placed
end

-- back rows: free ground between the streets gets single houses facing the nearest street, so the town packs in
-- like a hillside city instead of lining its streets with lawn behind. Every spot must touch nothing standing
-- (trees, rocks, walls, other houses) and keep a level doorway; the door audit afterwards still has the last word.
local SOFT_FOLDERS = { Greenery = true, Meadow = true, Shore = true }
function MoonStreets.infill(lo: Vector3, hi: Vector3, village: string, mix: string, opts: any?): number
	local o = opts or {}
	local step = o.step or 6
	local spots: { Vector3 } = {}
	for x = lo.X, hi.X, step do
		for z = lo.Z, hi.Z, step do
			table.insert(spots, Vector3.new(x + rng:NextNumber(-2, 2), 0, z + rng:NextNumber(-2, 2)))
		end
	end
	for i = #spots, 2, -1 do
		local j = rng:NextInteger(1, i)
		spots[i], spots[j] = spots[j], spots[i]
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { terrain }
	local placed = 0
	for _, q in spots do
		local best, bestD = nil :: Vector3?, o.reach or 70
		for _, st in MoonStreets.streets do
			for i = 1, #st.samples, 2 do
				local d = flat(st.samples[i].p - q).Magnitude - st.width / 2
				if d < bestD then
					best, bestD = st.samples[i].p, d
				end
			end
		end
		if not best or bestD < 7 then
			continue
		end
		for _ = 1, 5 do
			local name, roof, kmin, kmax = choose(mix)
			if Blocks.isBlock(name) then
				continue
			end
			local f = footprint(name)
			local k = rng:NextNumber(kmin, kmax)
			local u = SCALE * k
			local half = f.half * u + Vector3.new(0.15, 0, 0.15)
			local towards = flat((best :: Vector3) - q).Unit
			local yaw = face(towards) + rng:NextNumber(-0.05, 0.05)
			local turn = CFrame.Angles(0, yaw, 0)
			local out = turn:VectorToWorldSpace(Vector3.new(0, 0, -1))
			local C = q
			local box: Box = { cf = CFrame.new(C.X, 0, C.Z) * turn * CFrame.new(f.centre * u), half = half }
			if not boxClear(box) or not streetClear(box) or not zoneClear(box) then
				continue
			end
			local doorW = C + turn:VectorToWorldSpace((f.door :: Vector3) * u)
			local zone: Box = { cf = CFrame.new(doorW.X, 0, doorW.Z) * turn * CFrame.new(0, 0, -3.8), half = Vector3.new(3.0, 0, 3.6) }
			if not boxClear(zone) then
				continue
			end
			local yd, wetDoor = groundY(doorW.X, doorW.Z)
			if wetDoor then
				continue
			end
			local flatOk = true
			for _, d in { 2.2, 4.4, 6.6 } do
				local g, w = groundY(doorW.X + out.X * d, doorW.Z + out.Z * d)
				if w or math.abs(g - yd) > 1.0 then
					flatOk = false
					break
				end
			end
			if not flatOk then
				continue
			end
			local base = yd - 0.12
			local lowest, highest, wet = math.huge, -math.huge, false
			for _, c in { Vector3.zero, Vector3.new(1, 0, 1), Vector3.new(-1, 0, 1), Vector3.new(1, 0, -1), Vector3.new(-1, 0, -1) } do
				local p = box.cf * (c * half * 0.95)
				local gy, w = groundY(p.X, p.Z)
				lowest, highest = math.min(lowest, gy), math.max(highest, gy)
				wet = wet or w
			end
			if wet or base - lowest > 10 or highest - base > 14 then
				continue
			end
			local solid = false
			local hits = workspace:GetPartBoundsInBox(CFrame.new(box.cf.Position.X, base + 10, box.cf.Position.Z) * turn, Vector3.new(half.X * 2 + 0.5, 19, half.Z * 2 + 5), params)
			for _, part in hits do
				local top = part
				while top.Parent and top.Parent ~= root and top.Parent ~= workspace do
					top = top.Parent :: any
				end
				if not (top.Parent == root and SOFT_FOLDERS[top.Name]) then
					solid = true
					break
				end
			end
			if solid then
				continue
			end
			local cf = CFrame.new(C.X, base, C.Z) * turn
			addHouse(name, roof, cf, half, base, lowest, C, yaw, k, doorW, yd, out, box, zone, village, "Back" .. village, o.shopChance or 0.15)
			placed += 1
			break
		end
	end
	return placed
end

-- street life on every front: a noren over most doors, eave lantern strings, potted pines and bamboo by the step,
-- and a red parasol with a cloth bench outside teahouses. Plain parts on the moon palette; lanterns are Neon Paper
-- lit by NightGlow, no lights are added, and nothing solid goes into a doorway.
local NOREN = { Color3.fromRGB(40, 38, 64), Color3.fromRGB(58, 46, 92), Color3.fromRGB(104, 52, 88), Color3.fromRGB(34, 58, 78) }
local PAPER = Color3.fromRGB(236, 182, 122)
local PARASOL = Color3.fromRGB(168, 52, 60)
local POT = Color3.fromRGB(96, 84, 98)
local PINE = Color3.fromRGB(56, 92, 78)
local function dressPart(parent: Instance, name: string, cf: CFrame, size: Vector3, colour: Color3, mat: Enum.Material, solid: boolean?, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.CanCollide = solid == true
	p.CanQuery = solid == true
	p.CastShadow = solid == true
	p.Size = size
	p.CFrame = cf
	p.Color = colour
	p.Material = mat
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then
		p.Shape = shape
	end
	p.Parent = parent
	return p
end

-- Blender noren (art/moon_noren.py, asset 106659369430305): rod, folded panels and a crescent crest replace the slab cloths
-- and stick; frame at the old cloth centre, front out from the door. Keeps the slabs if the asset will not load.
local NOREN_KIT = 106659369430305
local NOREN_CENTRES: { [string]: Vector3 } = {
	NorenRod = Vector3.new(0, 0.9, 0),
	NorenCloth = Vector3.new(0, 0.0779, 0),
	NorenMark = Vector3.new(-0.0584, 0.05, -0.0573),
}
local norenKit: { [string]: MeshPart }? = nil
local function norenMesh(m: Model, cf: CFrame, colour: Color3)
	if not norenKit then
		local found = {}
		local ok, asset = pcall(function()
			return InsertService:LoadAsset(NOREN_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		norenKit = found
	end
	local kit = norenKit :: { [string]: MeshPart }
	if not kit.NorenCloth then
		return
	end
	m:ClearAllChildren()
	for name, centre in NOREN_CENTRES do
		local p = kit[name]:Clone()
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.TextureID = ""
		if name == "NorenRod" then
			p.Material, p.Color = Enum.Material.Wood, Color3.fromRGB(78, 56, 54)
		elseif name == "NorenMark" then
			p.Material, p.Color = Enum.Material.Fabric, Color3.fromHex("D6C8AA")
		else
			p.Material, p.Color = Enum.Material.Fabric, colour
		end
		p.CFrame = cf * CFrame.new(centre)
		p.Parent = m
	end
end

-- Blender chochin (art/moon_chochin.py, asset 125737156013455): ribbed paper body (Neon) and lacquer caps replace the Neon
-- ball; a short drop cord ties each lantern to the string above it. Returns false to fall back to the ball.
local CHOCHIN_KIT = 125737156013455
local chochinKit: { [string]: MeshPart }? = nil
local function chochin(m: Model, q: Vector3, cordY: number): boolean
	if not chochinKit then
		local found = {}
		local ok, asset = pcall(function()
			return InsertService:LoadAsset(CHOCHIN_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		chochinKit = found
	end
	local kit = chochinKit :: { [string]: MeshPart }
	if not kit.ChochinBody then
		return false
	end
	for _, spec in { { "ChochinBody", 0, Enum.Material.Neon, PAPER }, { "ChochinCap", 0.0657, Enum.Material.Wood, Color3.fromRGB(46, 40, 58) } } do
		local p = kit[spec[1] :: string]:Clone()
		p.Name = if spec[1] == "ChochinBody" then "Paper" else "Cap"
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.TextureID = ""
		p.Material = spec[3] :: Enum.Material
		p.Color = spec[4] :: Color3
		p.CFrame = CFrame.new(q + Vector3.new(0, spec[2] :: number, 0))
		p.Parent = m
	end
	local top = q.Y + 0.53
	if cordY - top > 0.05 then
		dressPart(m, "Drop", CFrame.new(q.X, (cordY + top) / 2, q.Z), Vector3.new(0.035, cordY - top, 0.035), Color3.fromRGB(46, 40, 58), Enum.Material.Fabric)
	end
	return true
end

-- Blender wagasa (art/moon_wagasa.py, asset 139220608211106): a pleated paper canopy with ribs, runner and wrapped handle
-- replaces the eight flat panels; the old pole stays as the invisible collider. cf is the pole's centre.
local WAGASA_KIT = 139220608211106
local wagasaKit: { [string]: MeshPart }? = nil
local function wagasa(m: Model, cf: CFrame)
	if not wagasaKit then
		local found = {}
		local ok, asset = pcall(function()
			return InsertService:LoadAsset(WAGASA_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		wagasaKit = found
	end
	local kit = wagasaKit :: { [string]: MeshPart }
	if not (kit.WagasaCanopy and kit.WagasaFrame) then
		return
	end
	for _, d in m:GetChildren() do
		if d.Name == "Canopy" then
			d:Destroy()
		elseif d.Name == "Pole" and d:IsA("BasePart") then
			d.Transparency = 1
			d.CastShadow = false
		end
	end
	for _, spec in { { "WagasaCanopy", 2.4444, Enum.Material.Fabric, PARASOL }, { "WagasaFrame", 0.24, Enum.Material.Wood, Color3.fromRGB(78, 56, 54) } } do
		local p = kit[spec[1] :: string]:Clone()
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.TextureID = ""
		p.Material = spec[3] :: Enum.Material
		p.Color = spec[4] :: Color3
		p.CFrame = cf * CFrame.new(0, spec[2] :: number, 0)
		p.Parent = m
	end
end

function MoonStreets.dress(): { [string]: number }
	local stats = { noren = 0, strings = 0, pots = 0, parasols = 0 }
	local props = MoonStreets.group("Props")
	local lanterns = MoonStreets.group("Lanterns")
	for _, h in MoonStreets.houses do
		local f = footprint(h.name)
		local u = SCALE * h.k
		local look = CFrame.lookAt(h.door, h.door + h.out)
		local right = look.RightVector
		if rng:NextNumber() < 0.75 then
			local m = Instance.new("Model")
			m.Name = "Noren"
			local colour = NOREN[rng:NextInteger(1, #NOREN)]
			for i = -1, 1, 2 do
				dressPart(m, "Cloth", look * CFrame.new(i * 0.82, 6.15, -0.35), Vector3.new(1.55, 1.7, 0.06), colour, Enum.Material.Fabric)
			end
			dressPart(m, "Rod", look * CFrame.new(0, 7.05, -0.35), Vector3.new(3.6, 0.12, 0.12), Color3.fromRGB(78, 56, 54), Enum.Material.Wood)
			norenMesh(m, look * CFrame.new(0, 6.15, -0.35), colour)
			m.Parent = props
			table.insert(h.extras, m)
			stats.noren += 1
		end
		if rng:NextNumber() < 0.4 then
			local m = Instance.new("Model")
			m.Name = "LanternString"
			local w = f.half.X * u * 0.8
			local y = math.min(f.eave * u - 0.8, 8.6)
			local a = look * CFrame.new(-w, y, -1.1)
			local b = look * CFrame.new(w, y, -1.1)
			dressPart(m, "Cord", CFrame.lookAt((a.Position + b.Position) / 2, b.Position), Vector3.new(0.06, 0.06, (b.Position - a.Position).Magnitude), Color3.fromRGB(46, 40, 58), Enum.Material.Fabric)
			local n = math.max(3, math.floor(w / 1.6))
			for i = 0, n do
				local t = i / n
				local q = a.Position:Lerp(b.Position, t) - Vector3.new(0, 0.55 + math.sin(t * math.pi) * 0.35, 0)
				if not chochin(m, q, a.Position:Lerp(b.Position, t).Y) then
					dressPart(m, "Paper", CFrame.new(q), Vector3.new(0.7, 0.85, 0.7), PAPER, Enum.Material.Neon, false, Enum.PartType.Ball)
				end
			end
			m.Parent = lanterns
			table.insert(h.extras, m)
			stats.strings += 1
		end
		for _, sgn in { -1, 1 } do
			if rng:NextNumber() < 0.45 then
				local q0 = h.door + h.out * 0.9 + right * sgn * rng:NextNumber(3.7, 4.4)
				local q = Vector3.new(q0.X, (groundY(q0.X, q0.Z)), q0.Z)
				if not inZone(q, 0.5) and not MoonStreets.inBox(q, 0.4) then
					local m = Instance.new("Model")
					m.Name = "Potted"
					local base = CFrame.new(q)
					dressPart(m, "Pot", base * CFrame.new(0, 0.55, 0) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(1.1, 1.3, 1.3), POT, Enum.Material.Slate, true, Enum.PartType.Cylinder)
					if rng:NextNumber() < 0.5 then
						dressPart(m, "Trunk", base * CFrame.new(0, 1.6, 0) * CFrame.Angles(0, 0, math.rad(12)), Vector3.new(0.25, 1.4, 0.25), Color3.fromRGB(78, 56, 54), Enum.Material.Wood)
						dressPart(m, "Needles", base * CFrame.new(0.3, 2.3, 0), Vector3.new(1.6, 0.7, 1.3), PINE, Enum.Material.Grass, false, Enum.PartType.Ball)
						dressPart(m, "Needles", base * CFrame.new(-0.25, 1.9, 0.2), Vector3.new(1.1, 0.5, 1), PINE, Enum.Material.Grass, false, Enum.PartType.Ball)
					else
						for i = 1, 4 do
							local off = Vector3.new(rng:NextNumber(-0.3, 0.3), 0, rng:NextNumber(-0.3, 0.3))
							local hgt = rng:NextNumber(2.6, 3.8)
							dressPart(m, "Bamboo", base * CFrame.new(off + Vector3.new(0, 1 + hgt / 2, 0)), Vector3.new(0.16, hgt, 0.16), Color3.fromRGB(92, 128, 96), Enum.Material.Wood)
							dressPart(m, "Leaves", base * CFrame.new(off + Vector3.new(0, 1 + hgt, 0)), Vector3.new(0.9, 0.5, 0.9), Color3.fromRGB(66, 108, 88), Enum.Material.Grass, false, Enum.PartType.Ball)
						end
					end
					m.Parent = props
					MoonStreets.claim(q, 0.9, "prop")
					stats.pots += 1
				end
			end
		end
		if h.name == "MTeahouse" then
			local sgn = if rng:NextNumber() < 0.5 then -1 else 1
			local q0 = h.door + h.out * 3.2 + right * sgn * 5.2
			local q = Vector3.new(q0.X, (groundY(q0.X, q0.Z)), q0.Z)
			if not inZone(q, 1.2) and not MoonStreets.inBox(q, 2.2) and not MoonStreets.onStreet(q, -2.5) then
				local m = Instance.new("Model")
				m.Name = "Parasol"
				local base = CFrame.lookAt(q, q + h.out)
				dressPart(m, "Bench", base * CFrame.new(0, 0.75, 0.9), Vector3.new(3.4, 0.3, 1.3), Color3.fromRGB(78, 56, 54), Enum.Material.Wood, true)
				dressPart(m, "Cloth", base * CFrame.new(0, 0.93, 0.9), Vector3.new(3.5, 0.06, 1.4), PARASOL, Enum.Material.Fabric)
				for _, x in { -1.4, 1.4 } do
					dressPart(m, "Leg", base * CFrame.new(x, 0.3, 0.9), Vector3.new(0.25, 0.6, 1.1), Color3.fromRGB(78, 56, 54), Enum.Material.Wood)
				end
				dressPart(m, "Pole", base * CFrame.new(1.9, 2.6, 0.2), Vector3.new(0.14, 5.2, 0.14), Color3.fromRGB(78, 56, 54), Enum.Material.Wood, true)
				for i = 0, 7 do
					local a = i / 8 * math.pi * 2
					dressPart(m, "Canopy", base * CFrame.new(1.9, 5.05, 0.2) * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -1.25) * CFrame.Angles(math.rad(-18), 0, 0), Vector3.new(1.95, 0.08, 2.5), PARASOL, Enum.Material.Fabric)
				end
				wagasa(m, base * CFrame.new(1.9, 2.6, 0.2))
				m.Parent = props
				MoonStreets.claim(q, 2.4, "prop")
				stats.parasols += 1
			end
		end
		tick()
	end
	return stats
end

-- a single building put by hand (towers, stalls, shrines) that still respects streets and doors
function MoonStreets.landmark(where: string, name: string, c: Vector3, yaw: number, k: number, opts: any?): Model?
	local o = opts or {}
	local f = footprint(name)
	local half = f.half * SCALE * k + Vector3.new(0.3, 0, 0.3)
	local turn = CFrame.Angles(0, yaw, 0)
	local box: Box = { cf = CFrame.new(c.X, 0, c.Z) * turn * CFrame.new(f.centre * SCALE * k), half = half }
	if not o.force and (not boxClear(box) or not streetClear(box) or not zoneClear(box)) then
		return nil
	end
	if Blocks.isBlock(name) then
		local made = placeBlock(name, c, yaw, k, o.roof, o.village or where, o.street or "square", c.Y + 0.12, box, o.lowest or (c.Y - 4))
		return made[1]
	end
	local model = putVibe(where, name, c, yaw, k, o.roof)
	table.insert(MoonStreets.boxes, box)
	MoonStreets.claim(c, math.max(half.X, half.Z), "box")
	return model
end

-- ---------------------------------------------------------------- dressing

local function edgePoint(st: Street, s: number, sgn: number, off: number): (Vector3, Vector3, number)
	local p, t = at(st, s)
	local side = Vector3.new(-t.Z, 0, t.X) * sgn
	return p + side * off, side, yAt(st, s)
end

-- lamps along the street edge, never in a doorway
function MoonStreets.lamps(st: Street, kind: string?)
	local s = rng:NextNumber(4, st.lamps * 0.6)
	local sgn = if rng:NextNumber() < 0.5 then 1 else -1
	while s < st.length - 3 do
		local q, side, y = edgePoint(st, s, sgn, st.width / 2 - 0.9)
		local ok = not onFlight(st, s - 2, s + 2) and not inZone(q, 1.6) and not inBox(q, 0.8)
		if ok then
			local name = kind or "MLamp"
			MoonStreets.piece(
				"Lamps",
				name,
				CFrame.new(q.X, y, q.Z) * CFrame.Angles(0, face(side), 0),
				Vector3.one,
				if name == "MLamp" then 17 else 13
			)
			MoonStreets.claim(q, 1.2, "lamp")
			MoonStreets.stats.lamps += 1
			sgn = -sgn
			s += st.lamps * rng:NextNumber(0.85, 1.15)
		else
			s += 2
		end
	end
end

-- stone retaining walls where the shaped shelf leaves a bank, rails where it drops away
function MoonStreets.edges(st: Street)
	for _, sgn in { -1, 1 } do
		local hasHouses = table.find(st.houses, sgn) ~= nil
		local off = st.width / 2 + (if hasHouses then st.reach[sgn] else 1.5)
		local s = 2
		while s < st.length - 2 do
			local q, side, y = edgePoint(st, s, sgn, off)
			local beyond = q + side * 3.5
			local gy, wet = groundY(beyond.X, beyond.Z)
			local step = 9.6
			local blocked = inBox(q, 2.5) or inZone(q, 1.0)
			if not blocked then
				for _, other in MoonStreets.streets do
					if other ~= st then
						for i = 1, #other.samples, 3 do
							if (flat(other.samples[i].p - q)).Magnitude < other.width / 2 + 3 then
								blocked = true
								break
							end
						end
					end
					if blocked then
						break
					end
				end
			end
			if not blocked and not wet then
				local t = Vector3.new(side.Z, 0, -side.X)
				if gy - y > 2.4 then
					local h = gy - y + 1.5
					local c = q + side * 1.2
					putVibe(
						"Walls",
						if rng:NextNumber() < 0.5 then "WallA" else "WallB",
						Vector3.new(c.X, y - 1.2, c.Z),
						face(-side),
						Vector3.new(step / 19.2 * 1.04, math.max(0.3, h / 12.8), 1)
					)
					MoonStreets.stats.walls += 1
				elseif y - gy > 2.4 and not onFlight(st, s - 4, s + 4) then
					local h = y - gy + 2
					local c = q + side * 0.6
					putVibe(
						"Walls",
						"WallB",
						Vector3.new(c.X, y - h + 0.2, c.Z),
						face(side),
						Vector3.new(step / 19.2 * 1.04, math.max(0.3, h / 12.8), 1)
					)
					local r = q - side * 0.4
					MoonStreets.piece(
						"Walls",
						"MRail",
						CFrame.lookAt(Vector3.new(r.X, y, r.Z), Vector3.new(r.X, y, r.Z) + t),
						Vector3.new(step / 6.4, 1, 1),
						0
					)
					MoonStreets.stats.walls += 1
				end
			end
			s += step
		end
	end
end

-- barrels, crates, flower boxes and paper lanterns beside doors, kept out of every doorway
function MoonStreets.frontage()
	for _, h in MoonStreets.houses do
		local f = footprint(h.name)
		local right = h.cf.RightVector
		local corner = h.door + h.out * 1.6 - right * (f.half.X * SCALE * h.k * 0.62)
		local q = Vector3.new(corner.X, h.door.Y, corner.Z)
		if rng:NextNumber() < 0.7 and not inZone(q, 0.8) and MoonStreets.free(q, 0.2) then
			local pick = rng:NextNumber()
			if pick < 0.4 then
				MoonStreets.piece(
					"Props",
					"MFlowerBox",
					CFrame.new(q) * CFrame.Angles(0, face(h.out), 0),
					Vector3.one * rng:NextNumber(0.85, 1.05),
					0
				)
			else
				putVibe(
					"Props",
					if pick < 0.75 then "Barrel" else "Crate",
					q,
					rng:NextNumber(0, 6.28),
					rng:NextNumber(0.75, 0.95)
				)
			end
			MoonStreets.claim(q, 1.3, "prop")
		end
		if rng:NextNumber() < 0.35 then
			local wall = h.cf
				* CFrame.new(-(f.half.X * SCALE * h.k * 0.85), 6.4 * h.k, -(f.half.Z * SCALE * h.k + 0.05))
			table.insert(
				h.extras,
				MoonStreets.piece(
					"Lanterns",
					"MPaper",
					CFrame.new(wall.Position) * CFrame.Angles(0, face(h.out), 0),
					Vector3.one,
					11
				)
			)
		end
		tick()
	end
end

-- crystals, flowers and small trees in the spare ground round a town, never on streets or doorways
function MoonStreets.greenery(centre: Vector3, reach: number, amount: number)
	local made = 0
	for _ = 1, amount * 4 do
		if made >= amount then
			break
		end
		local q = centre + Vector3.new(rng:NextNumber(-reach, reach), 0, rng:NextNumber(-reach, reach))
		local hit = probe(q.X, q.Z)
		if not hit or hit.Material == Enum.Material.Water or hit.Position.Y < 1.5 then
			continue
		end
		local p = hit.Position
		local roll = rng:NextNumber()
		local r = if roll < 0.08 then 5 elseif roll < 0.2 then 1.6 else 0.8
		if not MoonStreets.free(p, r) or inZone(p, 2) then
			continue
		end
		if roll < 0.05 then
			MoonStreets.piece(
				"Trees",
				if rng:NextNumber() < 0.5 then "MWillow" else "MWillowB",
				CFrame.new(p) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0),
				Vector3.one * rng:NextNumber(0.9, 1.25),
				0
			)
		elseif roll < 0.08 then
			putVibe("Trees", "Sakura", p, rng:NextNumber(0, 6.28), rng:NextNumber(0.75, 1.05))
		elseif roll < 0.2 then
			MoonStreets.piece(
				"Crystals",
				if rng:NextNumber() < 0.5 then "MCrystal" else "MCrystalB",
				CFrame.new(p - Vector3.new(0, 0.3, 0)) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0),
				Vector3.one * rng:NextNumber(0.8, 1.4),
				if rng:NextNumber() < 0.5 then 10 else 0
			)
		else
			putVibe(
				"Greenery",
				({ "BushA", "BushB", "FlowersP", "FlowersW", "BushB" })[rng:NextInteger(1, 5)],
				p,
				rng:NextNumber(0, 6.28),
				rng:NextNumber(0.6, 1.05)
			)
		end
		MoonStreets.claim(p, r, "green")
		made += 1
	end
	return made
end

-- ---------------------------------------------------------------- terrain paint

-- FillBlock snaps to the 4-stud voxel grid and lands surfaces up to 2 studs off, so streets, squares and pads are
-- rewritten column by column; a solid run whose top cell is filled to fraction f renders its surface at f*4+2
-- above that cell's floor, measured in Studio
function MoonStreets.level(low: Vector3, high: Vector3)
	local heights = MoonStreets.heights
	for x = low.X, high.X - 1, 128 do
		for z = low.Z, high.Z - 1, 128 do
			local region = Region3.new(Vector3.new(x, low.Y, z), Vector3.new(x + 128, high.Y, z + 128)):ExpandToGrid(4)
			local v =
				terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy", "LiquidOccupancy" })
			local size = v.Size
			local corner = region.CFrame.Position - region.Size / 2
			local index, occ, liquid = v.SolidMaterialIndex, v.SolidOccupancy, v.LiquidOccupancy
			local changed = false
			for i = 1, size.X do
				for k = 1, size.Z do
					local wx, wz = corner.X + (i - 0.5) * 4, corner.Z + (k - 0.5) * 4
					local t = heights[key(math.floor(wx / 4), math.floor(wz / 4))]
					if not t or t[1] ~= t[1] then
						continue
					end
					local h = t[1] - 2
					for j = 1, size.Y do
						local y0 = corner.Y + (j - 1) * 4
						if y0 + 4 < h - 12 or y0 > h + 40 then
							continue
						end
						local f = math.clamp((h - y0) / 4, 0, 1)
						if f > 0 then
							if occ[i][j][k] <= 0 or index[i][j][k] == 1 then
								index[i][j][k] = 3
							end
							if y0 + 4 > h or occ[i][j][k] < f then
								occ[i][j][k] = f
							end
						else
							occ[i][j][k] = 0
							index[i][j][k] = 0
						end
						liquid[i][j][k] = 0
						changed = true
					end
				end
			end
			if changed then
				terrain:WriteVoxelChannels(
					region,
					4,
					{ SolidMaterialIndex = index, SolidOccupancy = occ, LiquidOccupancy = liquid }
				)
			end
			task.wait()
		end
	end
end

function MoonStreets.paint(low: Vector3, high: Vector3)
	local mask = MoonStreets.mask
	for x = low.X, high.X - 1, 128 do
		for z = low.Z, high.Z - 1, 128 do
			local region = Region3.new(Vector3.new(x, low.Y, z), Vector3.new(x + 128, high.Y, z + 128)):ExpandToGrid(4)
			local v = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" })
			local size = v.Size
			local corner = region.CFrame.Position - region.Size / 2
			local index, occ = v.SolidMaterialIndex, v.SolidOccupancy
			local changed = false
			for i = 1, size.X do
				for k = 1, size.Z do
					local wx, wz = corner.X + (i - 0.5) * 4, corner.Z + (k - 0.5) * 4
					local slot = mask[key(math.floor(wx / 4), math.floor(wz / 4))]
					for j = size.Y, 1, -1 do
						if occ[i][j][k] > 0 then
							local want = slot
							if not want and index[i][j][k] == 3 then
								want = MoonStreets.SLOT.bank
							end
							if want then
								for dd = 0, 2 do
									local jj = j - dd
									if jj >= 1 and occ[i][jj][k] > 0 and index[i][jj][k] ~= 1 then
										index[i][jj][k] = want
										changed = true
									end
								end
							end
							break
						end
					end
				end
			end
			if changed then
				terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = index, SolidOccupancy = occ })
			end
			task.wait()
		end
	end
end

-- ---------------------------------------------------------------- checks

-- every door needs a walkable, empty patch in front of it: 6 wide, 7 deep, 6.5 high
function MoonStreets.check(houses: { House }?): { string }
	local fails = {}
	local list = houses or MoonStreets.houses
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { terrain }
	for _, h in list do
		local turn = CFrame.lookAt(h.door, h.door + h.out)
		local centre = turn * Vector3.new(0, 3.9, -3.9)
		local params = OverlapParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		local skip: { Instance } = { h.model, terrain }
		for _, e in h.extras do
			table.insert(skip, e)
		end
		params.FilterDescendantsInstances = skip
		local hits =
			workspace:GetPartBoundsInBox(CFrame.new(centre) * turn.Rotation, Vector3.new(5.6, 6.6, 7.0), params)
		local blockers = {}
		for _, part in hits do
			if part.CanCollide or part.Transparency < 1 then
				local m = part:FindFirstAncestorOfClass("Model")
				table.insert(blockers, (if m then m.Name else part.Name) .. "." .. part.Name)
			end
		end
		local bad = ""
		for i = -1, 1 do
			for j = 1, 3 do
				local q = turn * Vector3.new(i * 2.4, 0, -j * 2.2)
				local hit = workspace:Raycast(Vector3.new(q.X, h.door.Y + 9, q.Z), Vector3.new(0, -30, 0), rays)
				if hit then
					local dy = hit.Position.Y - h.door.Y
					if dy > 1.1 then
						bad = string.format("bank %.1f", dy)
					elseif dy < -2.2 and hit.Material ~= Enum.Material.Water then
						bad = string.format("drop %.1f", dy)
					elseif hit.Material == Enum.Material.Water then
						bad = "water"
					end
				end
			end
		end
		if #blockers > 0 or bad ~= "" then
			table.insert(
				fails,
				string.format(
					"%s/%s %s @(%d,%d,%d) %s %s",
					h.village,
					h.street,
					h.name,
					h.door.X,
					h.door.Y,
					h.door.Z,
					table.concat(blockers, ","),
					bad
				)
			)
		end
	end
	return fails
end

return MoonStreets
