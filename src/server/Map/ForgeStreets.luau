--!strict
-- Street-first town engine for the Forge, adapted from MoonStreets: streets are laid and the ground shaped to them,
-- stair roads get flights with handrails, slag channels get stone bridges, then houses front onto the streets with a
-- clear zone kept in front of every door, and lamps, walls, rails and dressing fill what is left.
local StreetData = require(script.Parent.ForgeStreetData) :: any
local Blocks = require(script.Parent.ForgeBlocks) :: any

local ForgeStreets = {}

local SCALE = 1.6
local terrain = workspace.Terrain
local UP = Vector3.yAxis
local NAN = 0 / 0

-- terrain material slots private to the Forge, so Moonmere and Elderwood keep theirs
type Foot = { half: Vector3, centre: Vector3, door: Vector3, eave: number, top: number }
local FOOT: { [string]: Foot } = {}

ForgeStreets.SLOT = { street = 44, flag = 45, bank = 46, ash = 47 }
local LAVA_LIGHT = Color3.fromRGB(255, 96, 32)
-- an FWall at height 1 stands this tall
local WALL_H = 10.4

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

-- put(where, name, pos, yaw, size (number or Vector3), roof?) and make(name, cframe, size Vector3) come from ForgeVibeBuild
local put: (string, string, Vector3, number, any, string?) -> Model
local make: (string, CFrame, Vector3) -> Model
local pieceData: (string) -> any
local colliderData: (string) -> any
local markData: (string) -> any
local rng = Random.new(1)
local root: Folder
local folders: { [string]: Folder } = {}
local count = 0
local ground = RaycastParams.new()
ground.FilterType = Enum.RaycastFilterType.Include
local fillIndex = 0
local lavaIndex = -1
-- the caldera has a rock roof over its rim, so rays start just above the designed ground, not from the sky
local hint: (number, number) -> number = function()
	return 900
end
local roofAt: (number, number) -> number = function()
	return math.huge
end


ForgeStreets.streets = {} :: { Street }
ForgeStreets.houses = {} :: { House }
ForgeStreets.boxes = {} :: { Box }
ForgeStreets.zones = {} :: { Box }
ForgeStreets.mask = {} :: { [number]: number }
ForgeStreets.heights = {} :: { [number]: { number } }
ForgeStreets.plazas = {} :: { { any } }
ForgeStreets.stats = { houses = 0, flights = 0, bridges = 0, lamps = 0, walls = 0, rejected = 0, blocks = 0, types = {} :: { [string]: number } }
-- within a run of buildings the gap is narrow; between runs a wider break leaves room to breathe
ForgeStreets.GAP = { inner = { 0.3, 1.2 }, group = { 5.2, 7.5 }, run = { 2, 4 } }

-- ---------------------------------------------------------------- setup

function ForgeStreets.begin(opts: any)
	root = opts.root
	put = opts.put
	make = opts.make
	pieceData = opts.pieceData
	colliderData = opts.colliderData
	markData = opts.markData
	rng = opts.rng
	hint = opts.hint or hint
	roofAt = opts.roof or roofAt
	folders = {}
	count = 0
	ground.FilterDescendantsInstances = { terrain }
	ForgeStreets.streets = {}
	ForgeStreets.houses = {}
	ForgeStreets.boxes = {}
	ForgeStreets.zones = {}
	ForgeStreets.mask = {}
	ForgeStreets.heights = {}
	ForgeStreets.plazas = {}
	ForgeStreets.stats = { houses = 0, flights = 0, bridges = 0, lamps = 0, walls = 0, rejected = 0, blocks = 0, types = {} }
	ForgeStreets.resetGrid()
	FOOT = {}
	Blocks.reset()
	terrain:SetMaterialSlot(ForgeStreets.SLOT.street, Enum.Material.Cobblestone, "FA_cobble", Color3.fromRGB(132, 118, 110))
	-- wall stone on terrain renders black in the shade, so the plazas are cobble like the streets, a shade lighter
	terrain:SetMaterialSlot(ForgeStreets.SLOT.flag, Enum.Material.Cobblestone, "FA_cobble", Color3.fromRGB(150, 134, 124))
	terrain:SetMaterialSlot(ForgeStreets.SLOT.bank, Enum.Material.Rock, "FA_rock", Color3.fromRGB(92, 86, 92))
	-- ash ground is basalt: plain Ground read as a smooth flat surface at eye level
	terrain:SetMaterialSlot(ForgeStreets.SLOT.ash, Enum.Material.Basalt, "", Color3.fromRGB(84, 74, 70))
	-- the voxel index that Basalt reads back as, for filling under streets and pads
	local probeAt = Region3.new(Vector3.new(-8000, -400, -8000), Vector3.new(-7996, -396, -7996))
	terrain:FillBlock(CFrame.new(-7998, -398, -7998), Vector3.new(4, 4, 4), Enum.Material.Basalt)
	local v = terrain:ReadVoxelChannels(probeAt, 4, { "SolidMaterialIndex" })
	fillIndex = v.SolidMaterialIndex[1][1][1]
	terrain:FillBlock(CFrame.new(-7998, -398, -7998), Vector3.new(4, 4, 4), Enum.Material.CrackedLava)
	lavaIndex = terrain:ReadVoxelChannels(probeAt, 4, { "SolidMaterialIndex" }).SolidMaterialIndex[1][1][1]
	terrain:FillBlock(CFrame.new(-7998, -398, -7998), Vector3.new(4, 4, 4), Enum.Material.Air)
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
ForgeStreets.group = group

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
ForgeStreets.face = face

local function probe(x: number, z: number): RaycastResult?
	local top = hint(x, z)
	return workspace:Raycast(Vector3.new(x, top, z), Vector3.new(0, -(top + 100), 0), ground)
end
ForgeStreets.probe = probe

local function groundY(x: number, z: number): (number, boolean)
	local hit = probe(x, z)
	if not hit then
		return -50, true
	end
	return hit.Position.Y, hit.Material == Enum.Material.Water or hit.Material == Enum.Material.CrackedLava
end
ForgeStreets.groundY = groundY

-- a kit piece in the streets' folders; size stretches the piece's own axes
function ForgeStreets.piece(where: string, name: string, at: CFrame, size: Vector3): Model
	local model = make(name, at, size)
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

function ForgeStreets.claim(p: Vector3, r: number, kind: string?)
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

function ForgeStreets.free(p: Vector3, r: number): boolean
	local i, j = math.floor(p.X / CELL), math.floor(p.Z / CELL)
	local span = math.max(2, math.ceil(r / CELL) + 1)
	for di = -span, span do
		for dj = -span, span do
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

-- like free, but a street's own paving does not count against things standing on its edge
function ForgeStreets.freeOn(p: Vector3, r: number, own: string): boolean
	local i, j = math.floor(p.X / CELL), math.floor(p.Z / CELL)
	for di = -2, 2 do
		for dj = -2, 2 do
			local list = grid[key(i + di, j + dj)]
			if list then
				for _, t in list do
					local q: Vector3 = t[1]
					if t[3] ~= own and (p.X - q.X) ^ 2 + (p.Z - q.Z) ^ 2 < (r + t[2]) ^ 2 then
						return false
					end
				end
			end
		end
	end
	return true
end

function ForgeStreets.resetGrid()
	grid = {}
end

local function boxesOverlap(a: Box, b: Box): boolean
	local axes = { a.cf.RightVector, a.cf.LookVector, b.cf.RightVector, b.cf.LookVector }
	local d = flat(b.cf.Position - a.cf.Position)
	for _, ax in axes do
		local axis = flat(ax).Unit
		local ra = a.half.X * math.abs(flat(a.cf.RightVector):Dot(axis)) + a.half.Z * math.abs(flat(a.cf.LookVector):Dot(axis))
		local rb = b.half.X * math.abs(flat(b.cf.RightVector):Dot(axis)) + b.half.Z * math.abs(flat(b.cf.LookVector):Dot(axis))
		if math.abs(d:Dot(axis)) > ra + rb then
			return false
		end
	end
	return true
end
ForgeStreets.boxesOverlap = boxesOverlap

local function pointBoxDistance(p: Vector3, b: Box): number
	local l = b.cf:PointToObjectSpace(Vector3.new(p.X, b.cf.Position.Y, p.Z))
	local dx = math.max(math.abs(l.X) - b.half.X, 0)
	local dz = math.max(math.abs(l.Z) - b.half.Z, 0)
	return math.sqrt(dx * dx + dz * dz)
end
ForgeStreets.pointBoxDistance = pointBoxDistance

function ForgeStreets.reserveBox(cf: CFrame, half: Vector3)
	table.insert(ForgeStreets.boxes, { cf = CFrame.new(cf.Position) * CFrame.Angles(0, select(2, cf:ToOrientation()), 0), half = half })
	ForgeStreets.claim(cf.Position, math.sqrt(half.X ^ 2 + half.Z ^ 2), "box")
end

local function inZone(p: Vector3, margin: number): boolean
	for _, z in ForgeStreets.zones do
		if (flat(p - z.cf.Position)).Magnitude < 14 and pointBoxDistance(p, z) < margin then
			return true
		end
	end
	return false
end
ForgeStreets.inZone = inZone

local function inBox(p: Vector3, margin: number): boolean
	for _, b in ForgeStreets.boxes do
		if (flat(p - b.cf.Position)).Magnitude < b.half.Magnitude + margin + 1 and pointBoxDistance(p, b) < margin then
			return true
		end
	end
	return false
end
ForgeStreets.inBox = inBox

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
ForgeStreets.at = at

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
ForgeStreets.yAt = yAt

local function onFlight(st: Street, s0: number, s1: number): boolean
	for _, sp in st.spans do
		if sp.flight and sp.s1 > s0 and sp.s0 < s1 then
			return true
		end
	end
	return false
end
ForgeStreets.onFlight = onFlight

local function levelAt(p: Vector3): number
	local ys = {}
	for _, o in { Vector3.zero, Vector3.new(5, 0, 0), Vector3.new(-5, 0, 0), Vector3.new(0, 0, 5), Vector3.new(0, 0, -5) } do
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
function ForgeStreets.lay(def: any): Street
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
	local j = 1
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
			for _ = 1, n do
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
		length = total,
		spans = spans,
		reach = def.reach or { [1] = 3, [-1] = 3 },
		houses = def.houses or {},
		mix = def.mix or "homes",
		canal = def.canal,
		lamps = def.lamps or 30,
		start = def.start,
		stop = def.stop,
	}
	for _, side in st.houses do
		st.reach[side] = math.max(st.reach[side] or 0, 34)
	end
	table.insert(ForgeStreets.streets, st)
	for _, sm in samples do
		if math.floor(sm.s) % 4 == 0 then
			ForgeStreets.claim(sm.p, st.width / 2 + 0.5, "street:" .. st.name)
		end
	end
	return st
end

local PRIORITY = { [44] = 4, [45] = 3, [47] = 1 }

local function markCell(x: number, z: number, slot: number)
	local k = key(math.floor(x / 4), math.floor(z / 4))
	local old = ForgeStreets.mask[k]
	if not old or (PRIORITY[slot] or 0) > (PRIORITY[old] or 0) then
		ForgeStreets.mask[k] = slot
	end
end
ForgeStreets.markCell = markCell

-- the surface height each 4-stud column should end up at; a higher rank wins, NaN keeps a column untouched (channels)
local function setHeight(x: number, z: number, y: number, rank: number)
	local k = key(math.floor(x / 4), math.floor(z / 4))
	local old = ForgeStreets.heights[k]
	if not old or rank >= old[2] then
		ForgeStreets.heights[k] = { y, rank }
	end
end
ForgeStreets.setHeight = setHeight

local function stamp(p: Vector3, r: number, slot: number)
	for dx = -r, r, 2 do
		for dz = -r, r, 2 do
			if dx * dx + dz * dz <= r * r then
				markCell(p.X + dx, p.Z + dz, slot)
			end
		end
	end
end
ForgeStreets.stamp = stamp

-- ---------------------------------------------------------------- ground shaping

local function slab(centre: Vector3, across: Vector3, size: Vector3, mat: Enum.Material)
	terrain:FillBlock(CFrame.fromMatrix(centre, across, UP), size, mat)
end

function ForgeStreets.shape(st: Street)
	local w = st.width / 2
	local s = 0
	while s <= st.length do
		local p, t = at(st, s)
		local y = yAt(st, s)
		local side = Vector3.new(-t.Z, 0, t.X)
		local flightHere = onFlight(st, s - 1, s + 1)
		local lo, hi = -(w + (st.reach[-1] or 3)), w + (st.reach[1] or 3)
		local bedTop = if flightHere then y - 1.2 else y
		slab(p + side * ((lo + hi) / 2) + Vector3.new(0, bedTop - 14, 0), side, Vector3.new(hi - lo, 28, 3), Enum.Material.Basalt)
		local clo = -(w + (if table.find(st.houses, -1) then st.reach[-1] else 1.5))
		local chi = w + (if table.find(st.houses, 1) then st.reach[1] else 1.5)
		slab(p + side * ((clo + chi) / 2) + Vector3.new(0, bedTop + 30, 0), side, Vector3.new(chi - clo, 60, 3), Enum.Material.Air)
		-- terrace the cut behind the houses so the hill steps back instead of standing as a sheer wall
		for _, sgn in { -1, 1 } do
			if table.find(st.houses, sgn) then
				local edge = w + st.reach[sgn]
				for tier = 1, 3 do
					local mid = edge + (tier - 0.5) * 6
					slab(p + side * (sgn * mid) + Vector3.new(0, bedTop + tier * 5 + 30, 0), side, Vector3.new(6, 60, 3), Enum.Material.Air)
				end
			end
		end
		for o = -w, w, 2 do
			markCell(p.X + side.X * o, p.Z + side.Z * o, ForgeStreets.SLOT.street)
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
				markCell(p.X + side.X * o * sgn, p.Z + side.Z * o * sgn, if o <= w + 7 then ForgeStreets.SLOT.flag else ForgeStreets.SLOT.ash)
			end
		end
		s += 2
		if math.floor(s) % 24 == 0 then
			task.wait()
		end
	end
end

-- a level paved square; raised squares get a retaining kerb from the walls pass
function ForgeStreets.plaza(c: Vector3, r: number, y: number)
	terrain:FillCylinder(CFrame.new(c.X, y - 14, c.Z), 28, r + 2, Enum.Material.Basalt)
	terrain:FillCylinder(CFrame.new(c.X, y + 30, c.Z), 60, r, Enum.Material.Air)
	stamp(Vector3.new(c.X, y, c.Z), r, ForgeStreets.SLOT.flag)
	for dx = -r, r, 2 do
		for dz = -r, r, 2 do
			if dx * dx + dz * dz <= r * r then
				setHeight(c.X + dx, c.Z + dz, y, 3)
			end
		end
	end
	table.insert(ForgeStreets.plazas, { Vector3.new(c.X, y, c.Z), r })
	for a = 0, 6.28, 0.35 do
		ForgeStreets.claim(Vector3.new(c.X + math.cos(a) * r * 0.55, y, c.Z + math.sin(a) * r * 0.55), r * 0.5, "plaza")
	end
end

-- ---------------------------------------------------------------- stairs, slag channels, bridges

function ForgeStreets.flights(st: Street)
	local step = StreetData.step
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
		local across = (st.width - 1.4) / (step.width * SCALE)
		local size = Vector3.new(across, rise / (step.rise * step.count * SCALE), run / (step.run * step.count * SCALE))
		ForgeStreets.piece("Stairs", "FSFlight", cf, size)
		local half = (st.width - 1.4) / 2 + 0.7
		for _, sgn in { -1, 1 } do
			ForgeStreets.piece("Stairs", "FSRailStair", cf * CFrame.new(sgn * half, 0, 0), Vector3.new(1, size.Y, size.Z))
		end
		-- the walking surface is a smooth ramp along the nosings, run down to the street so the first step is no ledge
		local stepRun = run / step.count
		local p0 = cf * Vector3.new(0, 0, -stepRun)
		local p1 = cf * Vector3.new(0, rise, run - stepRun)
		local ramp = Instance.new("Part")
		ramp.Name = "Ramp"
		ramp.Anchored = true
		ramp.CanTouch = false
		ramp.Transparency = 1
		ramp.Size = Vector3.new(st.width - 1.6, 0.4, (p1 - p0).Magnitude)
		ramp.CFrame = CFrame.lookAt((p0 + p1) / 2, p1) * CFrame.new(0, -0.2, 0)
		ramp.Parent = group("Stairs")
		ForgeStreets.stats.flights += 1
		tick()
	end
end

-- cracked lava voxels read as dark rock at night, so a translucent molten skin lies on the slag; it is the visible
-- source of the channel's glow lights, and the channel walls hide its edges
function ForgeStreets.moltenSkin(st: Street, cw: number, parent: Instance)
	local only = RaycastParams.new()
	only.FilterType = Enum.RaycastFilterType.Include
	only.FilterDescendantsInstances = { terrain }
	local s = 0
	while s < st.length do
		local p, t = at(st, s + 2)
		local y = yAt(st, s + 2)
		local hit = workspace:Raycast(Vector3.new(p.X, y + 2, p.Z), Vector3.new(0, -12, 0), only)
		if hit and hit.Material == Enum.Material.CrackedLava then
			local skin = Instance.new("Part")
			skin.Name = "MoltenSkin"
			skin.Size = Vector3.new(cw + 0.4, 0.2, 4)
			skin.CFrame = CFrame.lookAlong(hit.Position + UP * 0.25, t)
			skin.Material = Enum.Material.Neon
			skin.Color = Color3.fromRGB(255, 116, 38)
			skin.Transparency = 0.68
			skin.Anchored = true
			skin.CanCollide = false
			skin.CanQuery = false
			skin.CanTouch = false
			skin.CastShadow = false
			skin.Parent = parent
		end
		s += 4
	end
end

-- a slag channel down the middle of a street: molten rock between stone walls, railed, with arch bridges
function ForgeStreets.canal(st: Street, bridgeEvery: number)
	local cw = st.canal :: number
	local s = 0
	local nextBridge = rng:NextNumber(18, bridgeEvery)
	local bridges = {}
	while s < st.length do
		local p, t = at(st, s)
		local y = yAt(st, s)
		local side = Vector3.new(-t.Z, 0, t.X)
		slab(p + Vector3.new(0, y + 16.5, 0), side, Vector3.new(cw + 0.6, 47, 3), Enum.Material.Air)
		slab(p + Vector3.new(0, y - 9, 0), side, Vector3.new(cw + 2, 4, 3), Enum.Material.Basalt)
		slab(p + Vector3.new(0, y - 5.4, 0), side, Vector3.new(cw + 0.6, 2.8, 3), Enum.Material.CrackedLava)
		for o = -(cw / 2 + 1.6), cw / 2 + 1.6, 2 do
			setHeight(p.X + side.X * o, p.Z + side.Z * o, NAN, 5)
		end
		s += 2
	end
	-- every street that crosses or meets the channel gets its own bridge
	for _, other in ForgeStreets.streets do
		if other == st then
			continue
		end
		local best, bestS = math.huge, 0
		for i = 1, #st.samples, 2 do
			local q = st.samples[i].p
			for j = 1, #other.samples, 3 do
				local d = flat(other.samples[j].p - q).Magnitude
				if d < best then
					best, bestS = d, st.samples[i].s
				end
			end
		end
		if best < other.width / 2 + 2 and bestS > 7 and bestS < st.length - 7 and not onFlight(st, bestS - 7, bestS + 7) then
			table.insert(bridges, bestS)
		end
	end
	local function nearBridge(c: number): boolean
		for _, bs in bridges do
			if math.abs(bs - c) < 34 then
				return true
			end
		end
		return false
	end
	s = 2
	while s < st.length - 6 do
		if s >= nextBridge and s < st.length - 14 and not onFlight(st, s - 8, s + 8) and not nearBridge(s) then
			table.insert(bridges, s)
			nextBridge = s + rng:NextNumber(bridgeEvery * 0.7, bridgeEvery * 1.2)
		end
		s += 2
	end
	for _, bs in bridges do
		local p, t = at(st, bs)
		local y = yAt(st, bs)
		local cf = CFrame.fromMatrix(Vector3.new(p.X, y, p.Z), Vector3.new(-t.Z, 0, t.X), UP)
		ForgeStreets.piece("Bridges", "FSBridge", cf, Vector3.new(cw / 9.6, 1, 1))
		table.insert(ForgeStreets.boxes, { cf = CFrame.fromMatrix(Vector3.new(p.X, 0, p.Z), Vector3.new(-t.Z, 0, t.X), UP), half = Vector3.new(cw * 1.12 + 0.8, 0, 6.6) })
		ForgeStreets.stats.bridges += 1
	end
	-- the slag lights the channel walls; one glow every few strides, sitting on the molten surface
	local glow = group("Slag")
	ForgeStreets.moltenSkin(st, cw, glow)
	s = rng:NextNumber(4, 10)
	while s < st.length - 2 do
		local p = at(st, s)
		local y = yAt(st, s)
		local h = Instance.new("Part")
		h.Name = "SlagGlow"
		h.Anchored = true
		h.CanCollide = false
		h.CanQuery = false
		h.CanTouch = false
		h.Transparency = 1
		h.Size = Vector3.one
		h.Position = Vector3.new(p.X, y - 3.4, p.Z)
		local l = Instance.new("PointLight")
		l.Color = LAVA_LIGHT
		l.Range = 16
		l.Brightness = 1.6
		l.Shadows = false
		l.Parent = h
		h.Parent = glow
		s += 44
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
			local q = p + side * sgn * (cw / 2 + 1.5)
			put("Canals", "FWall", Vector3.new(q.X, y - WALL_H - 0.6, q.Z), face(side * sgn), Vector3.new(6.4 / 19.2 * 1.04, 1, 1))
			if not onFlight(st, s, s + 6.4) then
				local pieces = if clearOfBridges(s + 3.2, 3.2) then { { s + 3.2, 1 } } else { { s + 1.6, 0.5 }, { s + 4.8, 0.5 } }
				for _, rail in pieces do
					if rail[2] == 1 or clearOfBridges(rail[1], 1.6) then
						local rp, rt = at(st, rail[1])
						local rside = Vector3.new(-rt.Z, 0, rt.X)
						local r = rp + rside * sgn * (cw / 2 + 0.5)
						local ry = yAt(st, rail[1])
						ForgeStreets.piece("Canals", "FSRail", CFrame.lookAt(Vector3.new(r.X, ry, r.Z), Vector3.new(r.X, ry, r.Z) + rside * sgn), Vector3.new(rail[2], 1, 1))
					end
				end
			end
		end
		s += 6.4
	end
	return bridges
end

-- ---------------------------------------------------------------- houses


-- the older forge houses keep their door a fifth across the front; the new types carry a Door mark
local OLD_DOOR: { [string]: { number } } = { FHouseA = { 14, 11 }, FHouseB = { 11, 9 }, FHouseC = { 12, 12 }, FHouseD = { 16, 11 } }
local EAVE: { [string]: number } = { FHouseA = 14, FHouseB = 9.6, FHouseC = 9.6, FHouseD = 14, FSmithy = 7.5 }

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
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	local top = 0
	for _, b in colliderData(name) or {} do
		top = math.max(top, b[2] + b[5] / 2)
		if b[8] == 0 and (b[7] == 0 or math.abs(math.abs(b[7]) - math.pi) < 1e-3) then
			local c, s = Vector3.new(b[1], 0, b[3]), Vector3.new(b[4], 0, b[6]) / 2
			lo, hi = lo:Min(c - s), hi:Max(c + s)
		elseif b[8] == 0 then
			local c, s = Vector3.new(b[1], 0, b[3]), Vector3.new(b[6], 0, b[4]) / 2
			lo, hi = lo:Min(c - s), hi:Max(c + s)
		end
	end
	local door: Vector3
	local old = OLD_DOOR[name]
	if old then
		door = Vector3.new(old[1] / 5, 0, -old[2] / 2 - 0.6)
	elseif name == "FSmithy" then
		door = Vector3.new(0, 0, lo.Z - 0.6)
	else
		door = Vector3.new(0, 0, lo.Z - 0.6)
		for _, m in markData(name) or {} do
			if m[1] == "Door" then
				door = Vector3.new(m[2], 0, m[4])
			end
		end
	end
	-- the zone in front of the door must not start inside the footprint rectangle
	lo = Vector3.new(lo.X, 0, math.min(lo.Z, door.Z + 0.6))
	local new: Foot = { half = (hi - lo) / 2, centre = (hi + lo) / 2, door = door, eave = EAVE[name] or 12, top = top }
	FOOT[name] = new
	return new
end
ForgeStreets.footprint = footprint

ForgeStreets.MIX = {} :: { [string]: { { any } } }

-- a mix entry is { name, weight, roof, kmin?, kmax? }
local function choose(mix: string): (string, string?, number, number)
	local list = ForgeStreets.MIX[mix] or ForgeStreets.MIX.homes
	local total = 0
	for _, e in list do
		total += e[2]
	end
	local roll = rng:NextNumber() * total
	for _, e in list do
		roll -= e[2]
		if roll <= 0 then
			return e[1], e[3], e[4] or 1.0, e[5] or 1.16
		end
	end
	local e = list[1]
	return e[1], e[3], e[4] or 1.0, e[5] or 1.16
end

local function streetClear(b: Box): boolean
	for _, st in ForgeStreets.streets do
		local hw = st.width / 2 - 0.1
		for i = 1, #st.samples, 2 do
			local q = st.samples[i].p
			if (flat(q - b.cf.Position)).Magnitude < 50 and pointBoxDistance(q, b) < hw then
				return false
			end
		end
	end
	for _, pz in ForgeStreets.plazas do
		if pointBoxDistance(pz[1], b) < pz[2] - 0.5 then
			return false
		end
	end
	return true
end
ForgeStreets.streetClear = streetClear

function ForgeStreets.onStreet(p: Vector3, margin: number): boolean
	for _, st in ForgeStreets.streets do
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
	for _, o in ForgeStreets.boxes do
		if (flat(o.cf.Position - b.cf.Position)).Magnitude < o.half.Magnitude + b.half.Magnitude + 1 and boxesOverlap(o, b) then
			return false
		end
	end
	return true
end
ForgeStreets.boxClear = boxClear

local function zoneClear(b: Box): boolean
	for _, z in ForgeStreets.zones do
		if (flat(z.cf.Position - b.cf.Position)).Magnitude < 50 and boxesOverlap(z, b) then
			return false
		end
	end
	return true
end

-- level ground under a building so no terrain shows inside a room, and stone under it down to the slope
local function pad(cf: CFrame, half: Vector3, centre: Vector3, base: number, lowest: number)
	local flatCf = CFrame.new(cf.Position.X, 0, cf.Position.Z) * cf.Rotation * CFrame.new(centre)
	local depth = math.max(8, base - lowest + 6)
	terrain:FillBlock(flatCf + Vector3.new(0, base - 2.6 - depth / 2, 0), Vector3.new(half.X * 2 - 1.5, depth, half.Z * 2 - 1.5), Enum.Material.Basalt)
	terrain:FillBlock(flatCf + Vector3.new(0, base + 30, 0), Vector3.new(half.X * 2 - 1.5, 60, half.Z * 2 - 1.5), Enum.Material.Air)
	for dx = -half.X + 1, half.X - 1, 2 do
		for dz = -half.Z + 1, half.Z - 1, 2 do
			local q = flatCf * Vector3.new(dx, 0, dz)
			setHeight(q.X, q.Z, base - 1.4, 2)
		end
	end
end
ForgeStreets.pad = pad

local function register(h: House, box: Box, zone: Box)
	h.model:SetAttribute("Village", h.village)
	h.model:SetAttribute("Street", h.street)
	h.model:SetAttribute("Door", h.door)
	h.model:SetAttribute("Out", h.out)
	table.insert(ForgeStreets.houses, h)
	table.insert(ForgeStreets.boxes, box)
	table.insert(ForgeStreets.zones, zone)
	ForgeStreets.claim(box.cf.Position, math.max(box.half.X, box.half.Z) + 0.5, "house")
	ForgeStreets.claim(zone.cf.Position, 4.6, "door")
	ForgeStreets.stats.houses += 1
	ForgeStreets.stats.types[h.name] = (ForgeStreets.stats.types[h.name] or 0) + 1
end

-- a composed block: every building is its own house with its own door; the block box and its mouth keep others out
local blockId = 0
local function placeBlock(name: string, c: Vector3, yaw: number, k: number, roof: string?, village: string, street: string, yd: number, box: Box, mouth: Box?): { Model }
	local layout = Blocks.layout(name, footprint)
	local u = SCALE * k
	local turn = CFrame.Angles(0, yaw, 0)
	local origin = CFrame.new(c) * turn
	blockId += 1
	local id = name .. "_" .. blockId
	table.insert(ForgeStreets.boxes, box)
	ForgeStreets.claim(box.cf.Position, math.max(box.half.X, box.half.Z) + 0.5, "house")
	if mouth then
		table.insert(ForgeStreets.zones, mouth)
	end
	ForgeStreets.stats.blocks += 1
	for _, y in layout.yards do
		for dx = -y[3], y[3], 1.25 do
			for dz = -y[4], y[4], 1.25 do
				local q = origin * (Vector3.new(y[1] + dx, 0, y[2] + dz) * u)
				setHeight(q.X, q.Z, yd - 0.05, 4)
			end
		end
	end
	local made: { Model } = {}
	for _, comp in layout.comps do
		local cyaw = yaw + comp.yaw
		local ck = comp.k * k
		local pos = origin * (Vector3.new(comp.ox, 0, comp.oz) * u)
		local model = put("Houses", comp.piece, Vector3.new(pos.X, c.Y, pos.Z), cyaw, ck, comp.roof or roof)
		model:SetAttribute("Block", id)
		table.insert(made, model)
		if comp.door then
			local f = footprint(comp.piece)
			local cu = SCALE * ck
			local ct = CFrame.Angles(0, cyaw, 0)
			local doorW = pos + ct:VectorToWorldSpace(f.door * cu)
			local out = ct:VectorToWorldSpace(Vector3.new(0, 0, -1))
			local zone: Box = { cf = CFrame.new(doorW.X, 0, doorW.Z) * ct * CFrame.new(0, 0, -3.6), half = Vector3.new(3.2, 0, 3.8) }
			for dx = -3, 3, 2 do
				for dz = 0, 7.6, 1.9 do
					local q = zone.cf * Vector3.new(dx, 0, dz - 3.8)
					setHeight(q.X, q.Z, yd, 4)
				end
			end
			local h: House = { model = model, name = comp.piece, cf = CFrame.new(pos.X, c.Y, pos.Z) * ct, half = f.half * cu, door = Vector3.new(doorW.X, yd, doorW.Z), out = out, extras = {}, k = ck, village = village, street = street }
			model:SetAttribute("Village", village)
			model:SetAttribute("Street", street)
			model:SetAttribute("Door", h.door)
			model:SetAttribute("Out", out)
			table.insert(ForgeStreets.houses, h)
			table.insert(ForgeStreets.zones, zone)
			ForgeStreets.claim(zone.cf.Position, 4.6, "door")
			ForgeStreets.stats.houses += 1
			ForgeStreets.stats.types[comp.piece] = (ForgeStreets.stats.types[comp.piece] or 0) + 1
		else
			model:SetAttribute("Village", village)
		end
	end
	ForgeStreets.stats.types[name] = (ForgeStreets.stats.types[name] or 0) + 1
	for _, p in layout.props do
		local q = origin * (Vector3.new(p.x, 0, p.z) * u)
		if inZone(q, 2.2) then
			continue
		end
		local m = put("Props", p.piece, Vector3.new(q.X, yd - 0.1, q.Z), yaw + p.yaw, if p.piece:sub(1, 1) == "F" then p.k else p.k)
		m:SetAttribute("Block", id)
		m:SetAttribute("Ground", yd)
		ForgeStreets.claim(q, 1.6, "prop")
	end
	return made
end
ForgeStreets.placeBlock = placeBlock

-- walks one side of a street, putting houses shoulder to shoulder with their doors on the street
function ForgeStreets.line(st: Street, side: number, village: string, opts: any?)
	local o = opts or {}
	local s = st.start or 4
	local stop = st.stop or (st.length - 4)
	local G = ForgeStreets.GAP
	local run, runLen = 0, rng:NextInteger(G.run[1], G.run[2])
	local prevEave, prevEnd = -100, -100
	local placed = 0
	local lastName = ""
	while s < stop do
		local done = false
		for try = 1, 6 do
			local name, roof, kmin, kmax = choose(st.mix)
			-- the same building twice in a row reads as copy-paste from the street
			if name == lastName and try < 5 then
				continue
			end
			local isBlock = Blocks.isBlock(name)
			if isBlock and o.noBlocks then
				continue
			end
			local f = footprint(name)
			local k = rng:NextNumber(kmin, kmax)
			local u = SCALE * k
			local half = f.half * u + (if isBlock then Vector3.new(2.5, 0, 1.5) else Vector3.new(0.15, 0, 0.15))
			local frontage = half.X * 2
			if s + frontage > stop then
				continue
			end
			local sc = s + frontage / 2
			local P, T = at(st, sc)
			local n = Vector3.new(-T.Z, 0, T.X) * side
			local setback = if onFlight(st, sc - 14, sc + 14) then rng:NextNumber(0.6, 1.4) else rng:NextNumber(0.6, 3.0)
			local C = P + n * (st.width / 2 + setback + half.Z - f.centre.Z * u)
			local yaw = face(-n) + rng:NextNumber(-0.04, 0.04)
			local turn = CFrame.Angles(0, yaw, 0)
			local doorW = C + turn:VectorToWorldSpace(f.door * u)
			local sd = sc + (doorW - P):Dot(T)
			if onFlight(st, sd - 9, sd + 9) then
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
			local zone: Box = { cf = CFrame.new(doorW.X, 0, doorW.Z) * turn * CFrame.new(0, 0, -3.6), half = Vector3.new(3.2, 0, 3.8) }
			if not boxClear(zone) then
				continue
			end
			local lowest, wet, highest = math.huge, false, -math.huge
			for _, c in { Vector3.zero, Vector3.new(1, 0, 1), Vector3.new(-1, 0, 1), Vector3.new(1, 0, -1), Vector3.new(-1, 0, -1) } do
				local q = box.cf * (c * half * 0.95)
				local gy, isWet = groundY(q.X, q.Z)
				lowest, highest = math.min(lowest, gy), math.max(highest, gy)
				wet = wet or isWet
			end
			if wet or base - lowest > (o.maxFill or 18) or highest - base > (o.maxCut or 44) then
				continue
			end
			local roofed = false
			for _, c in { Vector3.zero, Vector3.new(1, 0, 1), Vector3.new(-1, 0, 1), Vector3.new(1, 0, -1), Vector3.new(-1, 0, -1) } do
				local q = box.cf * (c * half)
				if roofAt(q.X, q.Z) - base < f.top * u + 3 then
					roofed = true
				end
			end
			if roofed then
				continue
			end
			local eave = base + f.eave * u
			if s - prevEnd < 3 and math.abs(eave - prevEave) < 1.6 then
				continue
			end
			pad(cf, half, f.centre * u, base, lowest)
			-- the doorstep strip between the house and the street sits flush with the door
			for dx = -3, 3, 2 do
				for dz = 0, 7.6, 1.9 do
					local q = zone.cf * Vector3.new(dx, 0, dz - 3.8)
					setHeight(q.X, q.Z, yd, 4)
				end
			end
			if isBlock then
				placeBlock(name, Vector3.new(C.X, base, C.Z), yaw, k, roof, village, st.name, yd, box, if Blocks.layout(name, footprint).mouth then zone else nil)
			else
				local model = put("Houses", name, Vector3.new(C.X, base, C.Z), yaw, k, roof)
				local h: House = { model = model, name = name, cf = cf, half = half, door = Vector3.new(doorW.X, yd, doorW.Z), out = out, extras = {}, k = k, village = village, street = st.name }
				register(h, box, zone)
			end
			placed += 1
			prevEave = eave
			run += 1
			local gap = rng:NextNumber(G.inner[1], G.inner[2])
			if run >= runLen or isBlock then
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
			ForgeStreets.stats.rejected += 1
			s += 2.5
		end
	end
	return placed
end

-- a single building at a set spot that still respects streets and doors; door faces `front`
function ForgeStreets.landmark(where: string, name: string, c: Vector3, yaw: number, k: number, opts: any?): Model?
	local o = opts or {}
	local f = footprint(name)
	local u = SCALE * k
	local half = f.half * u + Vector3.new(0.3, 0, 0.3)
	local turn = CFrame.Angles(0, yaw, 0)
	local box: Box = { cf = CFrame.new(c.X, 0, c.Z) * turn * CFrame.new(f.centre * u), half = half }
	if not o.force and (not boxClear(box) or not streetClear(box) or not zoneClear(box)) then
		return nil
	end
	local doorW = c + turn:VectorToWorldSpace(f.door * u)
	local out = turn:VectorToWorldSpace(Vector3.new(0, 0, -1))
	local zone: Box = { cf = CFrame.new(doorW.X, 0, doorW.Z) * turn * CFrame.new(0, 0, -3.6), half = Vector3.new(3.2, 0, 3.8) }
	if not o.force and not boxClear(zone) then
		return nil
	end
	if o.pad ~= false then
		local lowest = math.huge
		for _, q in { Vector3.zero, Vector3.new(1, 0, 1), Vector3.new(-1, 0, 1), Vector3.new(1, 0, -1), Vector3.new(-1, 0, -1) } do
			local w = box.cf * (q * half * 0.95)
			lowest = math.min(lowest, (groundY(w.X, w.Z)))
		end
		pad(CFrame.new(c) * turn, half, f.centre * u, c.Y, lowest)
	end
	if Blocks.isBlock(name) then
		local made = placeBlock(name, c, yaw, k, o.roof, o.village or where, o.street or "square", c.Y + 0.12, box, if Blocks.layout(name, footprint).mouth then zone else nil)
		return made[1]
	end
	local model = put(where, name, c, yaw, k, o.roof)
	if o.house ~= false and (OLD_DOOR[name] or markData(name)) then
		local h: House = { model = model, name = name, cf = CFrame.new(c) * turn, half = half, door = Vector3.new(doorW.X, c.Y + 0.12, doorW.Z), out = out, extras = {}, k = k, village = o.village or where, street = o.street or "square" }
		register(h, box, zone)
	else
		table.insert(ForgeStreets.boxes, box)
		ForgeStreets.claim(box.cf.Position, math.max(half.X, half.Z), "box")
	end
	return model
end

-- ---------------------------------------------------------------- dressing

local function edgePoint(st: Street, s: number, sgn: number, off: number): (Vector3, Vector3, number)
	local p, t = at(st, s)
	local side = Vector3.new(-t.Z, 0, t.X) * sgn
	return p + side * off, side, yAt(st, s)
end

-- lamps along the street edge, never in a doorway
function ForgeStreets.lamps(st: Street)
	local s = rng:NextNumber(4, st.lamps * 0.6)
	local sgn = if rng:NextNumber() < 0.5 then 1 else -1
	while s < st.length - 3 do
		local q, side, y = edgePoint(st, s, sgn, st.width / 2 - 0.9)
		local ok = not onFlight(st, s - 2, s + 2) and not inZone(q, 1.8) and not inBox(q, 0.8) and ForgeStreets.freeOn(q, 0.4, "street:" .. st.name)
		if ok then
			ForgeStreets.piece("Lamps", "FSLamp", CFrame.new(q.X, y, q.Z) * CFrame.Angles(0, face(side), 0), Vector3.one)
			ForgeStreets.claim(q, 1.2, "lamp")
			ForgeStreets.stats.lamps += 1
			sgn = -sgn
			s += st.lamps * rng:NextNumber(0.85, 1.15)
		else
			s += 2
		end
	end
end

-- stone retaining walls where the shaped shelf leaves a bank, walls and rails where it drops away
function ForgeStreets.edges(st: Street)
	for _, sgn in { -1, 1 } do
		local hasHouses = table.find(st.houses, sgn) ~= nil
		local off = st.width / 2 + (if hasHouses then st.reach[sgn] else 1.5)
		local s = 2
		while s < st.length - 2 do
			local q, side, y = edgePoint(st, s, sgn, off)
			local beyond = q + side * 3.5
			local gy, wet = groundY(beyond.X, beyond.Z)
			local step = 9.6
			local blocked = inBox(q, 2.5) or inZone(q, 4.0)
			if not blocked then
				for _, other in ForgeStreets.streets do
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
				for _, pz in ForgeStreets.plazas do
					if flat(pz[1] - q).Magnitude < pz[2] + 2 then
						blocked = true
					end
				end
			end
			if not blocked and not wet then
				local t = Vector3.new(side.Z, 0, -side.X)
				if gy - y > 2.4 then
					-- past this the bank is left as rock: a taller wall reads as a lone pillar
					local h = math.min(gy - y + 1.5, 40)
					local c = q + side * 1.2
					put("Walls", "FWall", Vector3.new(c.X, y - 1.6, c.Z), face(-side), Vector3.new(step / 19.2 * 1.04, math.max(0.3, h / WALL_H), 1))
					ForgeStreets.stats.walls += 1
				elseif y - gy > 2.4 and not onFlight(st, s - 4, s + 4) then
					local h = y - gy + 2
					local c = q + side * 0.6
					put("Walls", "FWall", Vector3.new(c.X, y - h + 0.4, c.Z), face(side), Vector3.new(step / 19.2 * 1.04, math.max(0.3, h / WALL_H), 1))
					local r = q - side * 0.4
					ForgeStreets.piece("Walls", "FSRail", CFrame.lookAt(Vector3.new(r.X, y, r.Z), Vector3.new(r.X, y, r.Z) + t), Vector3.new(step / 6.4, 1, 1))
					ForgeStreets.stats.walls += 1
				end
			end
			s += step
		end
	end
end

-- what a smith, a carter or a household leaves outside: beside the door, never in front of it
local YARD: { [string]: { string } } = {
	FForgeHall = { "FAnvil", "FCoal", "FTrough", "FRack" },
	FShop = { "FIngots", "Crate", "Barrel" },
	FWarehouse = { "Crate", "FCart", "FIngots", "Barrel" },
	FSmithy = { "FAnvil", "FCoal", "FTrough" },
}
local YARD_ANY = { "Barrel", "Crate", "FCoal", "Barrel", "FlowersP" }

function ForgeStreets.frontage()
	for _, h in ForgeStreets.houses do
		local right = h.cf.RightVector
		local hw = h.half.X
		for _, sgn in { -1, 1 } do
			local q = h.door + h.out * 1.4 + right * sgn * rng:NextNumber(5.2, math.max(5.4, hw * 0.8))
			q = Vector3.new(q.X, h.door.Y, q.Z)
			if rng:NextNumber() < 0.55 and not inZone(q, 2.8) and ForgeStreets.free(q, 0.3) and not ForgeStreets.onStreet(q, -1.5) then
				local list = YARD[h.name] or YARD_ANY
				local name = list[rng:NextInteger(1, #list)]
				put("Props", name, q - Vector3.new(0, 0.1, 0), face(h.out) + rng:NextNumber(-0.4, 0.4), if name:sub(1, 1) == "F" then 1 else rng:NextNumber(0.75, 0.95))
				ForgeStreets.claim(q, 1.4, "prop")
			end
		end
		if rng:NextNumber() < 0.45 and h.name:match("^FHouse") then
			local wall = h.cf * CFrame.new(-(h.half.X * 0.55), 6.4 * h.k, -(h.half.Z - 0.4))
			local m = ForgeStreets.piece("Lanterns", "FSWallLantern", CFrame.new(wall.Position) * CFrame.Angles(0, face(h.out), 0), Vector3.one)
			table.insert(h.extras, m)
		end
		tick()
	end
end

-- ember trees, basalt columns, scree, vents and shrines in the spare ground round a district, never on streets or doorways
function ForgeStreets.dressing(centre: Vector3, reach: number, amount: number)
	local made = 0
	for _ = 1, amount * 5 do
		if made >= amount then
			break
		end
		local q = centre + Vector3.new(rng:NextNumber(-reach, reach), 0, rng:NextNumber(-reach, reach))
		local hit = probe(q.X, q.Z)
		if not hit or hit.Material == Enum.Material.Water or hit.Material == Enum.Material.CrackedLava or hit.Position.Y < 2 then
			continue
		end
		local p = hit.Position
		local roll = rng:NextNumber()
		local r = if roll < 0.25 then 4 elseif roll < 0.45 then 3 else 1.5
		if not ForgeStreets.free(p, r) or inZone(p, 3) or inBox(p, r) or ForgeStreets.onStreet(p, r) then
			continue
		end
		if roll < 0.25 then
			ForgeStreets.piece("Trees", if rng:NextNumber() < 0.55 then "FSEmberTree" else "FSEmberTreeB", CFrame.new(p - UP * 0.4) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), Vector3.one * rng:NextNumber(0.9, 1.3))
		elseif roll < 0.35 then
			ForgeStreets.piece("Cliffs", if rng:NextNumber() < 0.5 then "FSColumns" else "FSColumnsB", CFrame.new(p - UP * 0.8) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), Vector3.one * rng:NextNumber(0.8, 1.2))
		elseif roll < 0.45 then
			ForgeStreets.piece("Cliffs", "FSScree", CFrame.new(p - UP * 0.3) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), Vector3.one * rng:NextNumber(0.7, 1.1))
		else
			put("Greenery", ({ "BushB", "BushA", "FlowersP", "BushB" })[rng:NextInteger(1, 4)], p, rng:NextNumber(0, 6.28), rng:NextNumber(0.6, 1.0))
		end
		ForgeStreets.claim(p, r, "green")
		made += 1
	end
	return made
end

-- the last word on doorways: any loose prop, tree or wall segment that ended up in a door's clear patch is taken away
function ForgeStreets.clearDoors(): number
	local removed = 0
	local loose = { Props = true, Greenery = true, Trees = true, Cliffs = true, Walls = true, Lanterns = true, Lamps = true }
	for _, h in ForgeStreets.houses do
		local turn = CFrame.lookAt(h.door, h.door + h.out)
		local params = OverlapParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { h.model, terrain }
		for _, part in workspace:GetPartBoundsInBox(CFrame.new(turn * Vector3.new(0, 3.9, -3.9)) * turn.Rotation, Vector3.new(5.8, 6.6, 7.2), params) do
			if not part.Parent or not (part.CanCollide or part.Transparency < 1) then
				continue
			end
			local m = part:FindFirstAncestorOfClass("Model")
			local top = m
			while top and top.Parent and top.Parent:IsA("Model") do
				top = top.Parent :: Model
			end
			local folder = top and top.Parent
			if m and folder and folder.Name == "Houses" and h.model.Parent and h.model.Parent.Name ~= "Houses" then
				-- a square's landmark keeps its doorway; the street house crowding it gives way
				top:Destroy()
				removed += 1
			elseif m and folder and loose[folder.Name] then
				m:Destroy()
				removed += 1
			elseif m and m.Parent and m.Parent.Name == "Props" and m.Parent:IsA("Folder") and m.Parent.Parent:IsA("Model") then
				m:Destroy()
				removed += 1
			end
		end
	end
	return removed
end

-- voxels round a surface to the 4-stud grid, so a doorstep can come out a step above or below its door; those
-- patches are levelled again to the sill once everything else is in place
function ForgeStreets.fixDoorsteps(): number
	local fixed = 0
	for _, h in ForgeStreets.houses do
		if not h.model.Parent then
			continue
		end
		local turn = CFrame.lookAt(h.door, h.door + h.out)
		local target = h.door.Y
		local function worstStep(): number
			local worst = 0
			for i = -1, 1 do
				for j = 1, 3 do
					local q = turn * Vector3.new(i * 2.4, 0, -j * 2.2)
					local hit = workspace:Raycast(Vector3.new(q.X, h.door.Y + 9, q.Z), Vector3.new(0, -30, 0), ground)
					if hit then
						local dy = hit.Position.Y - h.door.Y
						if math.abs(dy) > math.abs(worst) then
							worst = dy
						end
					end
				end
			end
			return worst
		end
		-- thin top voxels render higher than their fill says, so the target is walked down until the step reads flush
		for _ = 1, 4 do
			local worst = worstStep()
			if worst <= 0.8 and worst >= -1.8 then
				break
			end
			fixed += 1
			target -= if worst > 0 then worst - 0.3 else worst + 0.5
			local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
			for dx = -6, 6, 2 do
				for dz = 0, 11, 1.5 do
					local q = turn * Vector3.new(dx, 0, -dz)
					setHeight(q.X, q.Z, target, 9)
					lo, hi = lo:Min(q), hi:Max(q)
				end
			end
			ForgeStreets.level(Vector3.new(lo.X - 2, h.door.Y - 16, lo.Z - 2), Vector3.new(hi.X + 2, h.door.Y + 40, hi.Z + 2))
		end
		-- where the 4-stud grid cannot step down far enough, the house rises onto its plinth instead
		local worst = worstStep()
		if worst > 0.8 and worst < 2.6 then
			local lift = Vector3.new(0, worst - 0.2, 0)
			h.model:PivotTo(h.model:GetPivot() + lift)
			h.door += lift
			h.cf += lift
			h.model:SetAttribute("Door", h.door)
			fixed += 1
		end
	end
	return fixed
end

-- ---------------------------------------------------------------- terrain paint

-- FillBlock snaps to the 4-stud voxel grid and lands surfaces up to 2 studs off, so streets, squares and pads are
-- rewritten column by column; a solid run whose top cell is filled to fraction f renders its surface at f*4+2
-- above that cell's floor, measured in Studio
function ForgeStreets.level(low: Vector3, high: Vector3)
	local heights = ForgeStreets.heights
	for x = low.X, high.X - 1, 128 do
		for z = low.Z, high.Z - 1, 128 do
			local region = Region3.new(Vector3.new(x, low.Y, z), Vector3.new(x + 128, high.Y, z + 128)):ExpandToGrid(4)
			local v = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy", "LiquidOccupancy" })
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
								index[i][j][k] = fillIndex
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
				terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = index, SolidOccupancy = occ, LiquidOccupancy = liquid })
			end
			task.wait()
		end
	end
end

function ForgeStreets.paint(low: Vector3, high: Vector3)
	local mask = ForgeStreets.mask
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
							if not want and index[i][j][k] == fillIndex then
								want = ForgeStreets.SLOT.bank
							end
							if want and index[i][j][k] ~= 1 and index[i][j][k] ~= lavaIndex then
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

-- every door needs a walkable, empty patch in front of it: 5.6 wide, 7 deep, 6.6 high, no bank or drop
function ForgeStreets.check(houses: { House }?): { string }
	local fails = {}
	local list = houses or ForgeStreets.houses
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
		local hits = workspace:GetPartBoundsInBox(CFrame.new(centre) * turn.Rotation, Vector3.new(5.6, 6.6, 7.0), params)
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
					elseif dy < -2.2 then
						bad = string.format("drop %.1f", dy)
					elseif hit.Material == Enum.Material.CrackedLava or hit.Material == Enum.Material.Water then
						bad = "wet"
					end
				else
					bad = "void"
				end
			end
		end
		if #blockers > 0 or bad ~= "" then
			table.insert(fails, string.format("%s/%s %s @(%d,%d,%d) %s %s", h.village, h.street, h.name, h.door.X, h.door.Y, h.door.Z, table.concat(blockers, ","), bad))
		end
	end
	return fails
end

return ForgeStreets
