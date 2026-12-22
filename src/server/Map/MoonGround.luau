--!strict
-- Moonmere ground dressing, built over the finished town. Kyoto drip strips (amadare-ochi): a band of gravel with a
-- slate kerb along the sides and back of every machiya plinth, fitted piece by piece to the terrain slope, so the houses
-- no longer stand straight on bare rock and grass. Stone footings under street props that sit on sloping ground, so no
-- corner floats. All pieces are visual only (CanCollide, CanQuery and CanTouch off): nothing here changes where
-- players or pathfinding can walk. Pieces skip streets (cobble and slate terrain), water, and any spot where something
-- solid already stands. Each house's strip is its own Model in MoonVibe.GroundDressing (move or delete any one).
-- Called from MoonVibeBuild.build and retown after MoonProps; runs alone too: require(...Map.MoonGround).build()
local MoonGround = {}

local BAND = 1.7
local KERB = 0.35
local THICK = 0.9
local PIECE = 6
local SPREAD = 1.3
local LIFT = 0.34
local GRAVEL = Color3.fromRGB(98, 96, 112)
local KERB_COL = Color3.fromRGB(122, 118, 136)
local FOOT_COL = Color3.fromRGB(128, 123, 142)
local SKIP: { [Enum.Material]: boolean } = {
	[Enum.Material.Cobblestone] = true,
	[Enum.Material.Slate] = true,
	[Enum.Material.Water] = true,
	[Enum.Material.Pavement] = true,
}

local function visual(p: BasePart)
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
end

type Ctx = {
	rays: RaycastParams,
	overlap: OverlapParams,
	res: { [string]: number },
}

local function groundAt(c: Ctx, p: Vector3, top: number): RaycastResult?
	return workspace:Raycast(Vector3.new(p.X, top + 4, p.Z), Vector3.new(0, -40, 0), c.rays)
end

-- one strip piece: centre m and tangent t / outward normal n on the ground plane, length len
local function piece(c: Ctx, model: Model, m: Vector3, t: Vector3, n: Vector3, len: number, top: number): boolean
	local hs = {}
	for _, o in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
		local p = m + t * (o[1] * len / 2) + n * (o[2] * BAND / 2)
		local hit = groundAt(c, p, top)
		if not hit or SKIP[hit.Material] then
			c.res.ground += 1
			return false
		end
		table.insert(hs, hit.Position.Y)
	end
	local lo, hi = math.min(table.unpack(hs)), math.max(table.unpack(hs))
	if hi - lo > SPREAD then
		c.res.slope += 1
		return false
	end
	if hi > top - 0.4 then
		c.res.high += 1
		return false
	end
	local mid = groundAt(c, m, top)
	if not mid or SKIP[mid.Material] then
		c.res.ground += 1
		return false
	end
	local avg = (hs[1] + hs[2] + hs[3] + hs[4]) / 4
	local st = ((hs[2] + hs[4]) - (hs[1] + hs[3])) / 2 / len
	local sn = ((hs[3] + hs[4]) - (hs[1] + hs[2])) / 2 / BAND
	local right = (t + Vector3.yAxis * st).Unit
	local back = (n + Vector3.yAxis * sn).Unit
	local up = back:Cross(right).Unit
	-- on the side runs t and n turn the other way round, which would lay the piece upside down
	if up.Y < 0 then
		right = -right
		up = -up
	end
	back = right:Cross(up).Unit
	local surf = CFrame.fromMatrix(Vector3.new(m.X, avg, m.Z), right, up, back)
	-- the ground bends under a flat piece: no edge may stand clear of it, or its side face shows as a dark step
	for _, fx in { -0.5, -0.25, 0, 0.25, 0.5 } do
		for _, fz in { -0.5, 0, 0.5 } do
			local q = surf:PointToWorldSpace(Vector3.new(fx * len, 0.22, fz * BAND))
			local hit = groundAt(c, q, top)
			if not hit or q.Y - hit.Position.Y > LIFT then
				c.res.bumpy += 1
				return false
			end
		end
	end
	-- something solid already here (a neighbour's plinth, steps, a wall, a prop): leave the ground to it
	local hits =
		workspace:GetPartBoundsInBox(surf * CFrame.new(0, 1, 0), Vector3.new(len - 0.2, 1.6, BAND - 0.1), c.overlap)
	for _, h in hits do
		if h.CanCollide and not h:IsDescendantOf(model) then
			c.res.solid += 1
			return false
		end
	end
	local g = Instance.new("Part")
	g.Name = "Gravel"
	g.Material = Enum.Material.Pebble
	g.Color = GRAVEL
	g.Size = Vector3.new(len, THICK, BAND - KERB)
	g.CFrame = surf * CFrame.new(0, 0.12 - THICK / 2, -KERB / 2)
	visual(g)
	g.Parent = model
	local k = Instance.new("Part")
	k.Name = "Kerb"
	k.Material = Enum.Material.Slate
	k.MaterialVariant = "FA_slate"
	k.Color = KERB_COL
	k.Size = Vector3.new(len, THICK + 0.1, KERB)
	k.CFrame = surf * CFrame.new(0, 0.22 - (THICK + 0.1) / 2, BAND / 2 - KERB / 2)
	visual(k)
	k.Parent = model
	c.res.pieces += 1
	return true
end

-- a straight run of strip from a to b (ground-plane points on the plinth face), split into pieces of at most PIECE
local function run(c: Ctx, model: Model, a: Vector3, b: Vector3, n: Vector3, top: number)
	local d = Vector3.new(b.X - a.X, 0, b.Z - a.Z)
	local L = d.Magnitude
	if L < 1 then
		return
	end
	local t = d.Unit
	local count = math.max(1, math.ceil(L / PIECE))
	local len = L / count
	-- a piece that will not fit whole may fit as halves on a bend, and those as quarters, down to about 1.2 studs
	local function fit(m: Vector3, l: number)
		if piece(c, model, m, t, n, l, top) or l < 2.2 then
			return
		end
		for _, f in { -0.25, 0.25 } do
			fit(m + t * (f * l), l / 2)
		end
	end
	for i = 1, count do
		fit(a + t * ((i - 0.5) * len) + n * (BAND / 2), len)
	end
end

local function apron(c: Ctx, house: Model, folder: Folder)
	local shell = house:FindFirstChild("Machiya")
	local plinth = shell and shell:FindFirstChild("Plinth")
	if not (plinth and plinth:IsA("BasePart")) then
		return
	end
	local cf, s = plinth.CFrame, plinth.Size
	local top = cf.Position.Y + s.Y / 2
	local model = Instance.new("Model")
	model.Name = "Apron"
	-- plinth axes on the ground plane: -Z is the street front (LookVector is the house's Out), so dress X sides and +Z back
	local rx, rz = cf.RightVector, -cf.LookVector
	local function w(x: number, z: number): Vector3
		local p = cf.Position + rx * x + rz * z
		return Vector3.new(p.X, 0, p.Z)
	end
	local hx, hz = s.X / 2, s.Z / 2
	run(c, model, w(-hx - BAND, hz), w(hx + BAND, hz), rz, top)
	run(c, model, w(hx, -hz), w(hx, hz), rx, top)
	run(c, model, w(-hx, hz), w(-hx, -hz), -rx, top)
	if #model:GetChildren() > 0 then
		model:SetAttribute("House", house:GetFullName())
		model.Parent = folder
		c.res.houses += 1
	else
		model:Destroy()
	end
end

-- stone footing under a street prop whose base floats over sloping ground
local function footing(c: Ctx, prop: Model, folder: Folder, centres: { [string]: { c: Vector3, s: Vector3 } })
	local spec = centres[prop.Name]
	if not spec then
		return
	end
	local cf = prop.WorldPivot
	local fs = Vector3.new(spec.s.X + 0.3, 0, spec.s.Z + 0.3)
	local lo = math.huge
	for _, o in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 }, { 0, 0 } } do
		local p = cf:PointToWorldSpace(Vector3.new(spec.c.X + o[1] * fs.X / 2, 0, spec.c.Z + o[2] * fs.Z / 2))
		local hit = groundAt(c, p, cf.Position.Y)
		if hit then
			lo = math.min(lo, hit.Position.Y)
		end
	end
	if lo == math.huge or cf.Position.Y - lo < 0.15 then
		return
	end
	local depth = cf.Position.Y - lo + 0.6
	local f = Instance.new("Part")
	f.Name = "Footing"
	f.Material = Enum.Material.Slate
	f.MaterialVariant = "FA_slate"
	f.Color = FOOT_COL
	f.Size = Vector3.new(fs.X, depth, fs.Z)
	f.CFrame = cf * CFrame.new(spec.c.X, -0.02 - depth / 2, spec.c.Z)
	visual(f)
	f:SetAttribute("Prop", prop.Name)
	f.Parent = folder
	c.res.footings += 1
end

function MoonGround.build(opts: { root: Instance? }?): { [string]: number }
	local root = (opts and opts.root) or workspace:FindFirstChild("MoonVibe")
	assert(root, "workspace.MoonVibe missing")
	local old = (root :: Instance):FindFirstChild("GroundDressing")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "GroundDressing"
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	overlap.FilterDescendantsInstances = { workspace.Terrain, folder }
	local c: Ctx = {
		rays = rays,
		overlap = overlap,
		res = { pieces = 0, houses = 0, footings = 0, ground = 0, slope = 0, high = 0, solid = 0, bumpy = 0 },
	}
	folder.Parent = root
	local houses = (root :: Instance):FindFirstChild("Houses")
	local n = 0
	for _, house in if houses then houses:GetChildren() else {} do
		if house:IsA("Model") and house:GetAttribute("Machiya") then
			apron(c, house, folder)
			n += 1
			if n % 20 == 0 then
				task.wait()
			end
		end
	end
	local props = (root :: Instance):FindFirstChild("StreetProps")
	if props then
		local feet = Instance.new("Folder")
		feet.Name = "PropFootings"
		local centres = require(script.Parent.MoonProps).CENTRES
		for _, p in props:GetChildren() do
			if p:IsA("Model") then
				footing(c, p, feet, centres)
			end
		end
		feet.Parent = folder
	end
	local rooms = MoonGround.rooms({ root = root :: Instance })
	c.res.roomCells = rooms.carved + rooms.painted
	return c.res
end

-- terrain that reaches into an enterable room: the rock or lawn under a ground-floor room can rise to the boards, and
-- its grass then shows through the floor. Cells centred inside the plinth are cut to 1.2 below the floor and turned
-- to rock (outside the wall that leaves at most a shallow slope down to the plinth); cells centred outside keep their
-- shape and only turn from grass to rock where their surface reaches the floor. The first change to a room keeps its old terrain in HomelandOld.MoonRoomTerrainV1 (TerrainRegion with
-- a Corner attribute in voxel cells). opts.dry counts without writing.
local GRASSY: { [Enum.Material]: boolean } = { [Enum.Material.Grass] = true, [Enum.Material.LeafyGrass] = true }
function MoonGround.rooms(opts: { root: Instance?, dry: boolean? }?): { [string]: number }
	local root = (opts and opts.root) or workspace:FindFirstChild("MoonVibe")
	local houses = root and root:FindFirstChild("Houses")
	local res = { rooms = 0, changed = 0, carved = 0, painted = 0 }
	if not houses then
		return res
	end
	local dry = opts and opts.dry
	local terrain = workspace.Terrain
	local store = game:GetService("ServerStorage"):FindFirstChild("HomelandOld")
	local keep = store and store:FindFirstChild("MoonRoomTerrainV1")
	if store and not keep and not dry then
		keep = Instance.new("Folder")
		keep.Name = "MoonRoomTerrainV1"
		keep.Parent = store
	end
	for _, house in houses:GetChildren() do
		local shell = house:FindFirstChild("Machiya")
		local floor = shell and shell:FindFirstChild("Floor")
		if not (house:FindFirstChild("Interior") and floor and floor:IsA("BasePart")) then
			continue
		end
		res.rooms += 1
		local cf, s = floor.CFrame, floor.Size
		local top = cf.Position.Y + s.Y / 2
		-- the plinth runs a wall's thickness past the floor boards
		local hx, hz = s.X / 2 + 0.8, s.Z / 2 + 0.8
		local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
		for _, sx in { -1, 1 } do
			for _, sz in { -1, 1 } do
				local p = cf:PointToWorldSpace(Vector3.new(sx * hx, 0, sz * hz))
				lo, hi = lo:Min(p), hi:Max(p)
			end
		end
		local rlo = Vector3.new(math.floor((lo.X - 2) / 4), math.floor((top - 8) / 4), math.floor((lo.Z - 2) / 4)) * 4
		local rhi = Vector3.new(math.ceil((hi.X + 2) / 4), math.ceil((top + 12) / 4), math.ceil((hi.Z + 2) / 4)) * 4
		local region = Region3.new(rlo, rhi)
		local mats, occ = terrain:ReadVoxels(region, 4)
		local size = mats.Size
		local carved, painted = 0, 0
		for ix = 1, size.X do
			for iy = 1, size.Y do
				for iz = 1, size.Z do
					local o = occ[ix][iy][iz]
					local m = mats[ix][iy][iz]
					if o <= 0 or m == Enum.Material.Air or m == Enum.Material.Water then
						continue
					end
					local centre = rlo + Vector3.new(ix - 0.5, iy - 0.5, iz - 0.5) * 4
					local l = cf:PointToObjectSpace(centre)
					-- the surface stands half a cell above the fill: a full cell under air reads 2 studs over its top
					local surface = centre.Y + o * 4
					if math.abs(l.X) <= hx and math.abs(l.Z) <= hz then
						local cut = math.clamp((top - 1.2 - centre.Y) / 4, 0, 1)
						-- occupancy is stored in steps, so a cell already cut reads back a hair above its cut
						if cut < o - 0.02 then
							occ[ix][iy][iz] = cut
							mats[ix][iy][iz] = if cut > 0 then Enum.Material.Rock else Enum.Material.Air
							carved += 1
						elseif GRASSY[m] and surface > top - 0.1 then
							mats[ix][iy][iz] = Enum.Material.Rock
							painted += 1
						end
					elseif math.abs(l.X) <= hx + 2 and math.abs(l.Z) <= hz + 2 then
						if GRASSY[m] and surface > top - 0.1 then
							mats[ix][iy][iz] = Enum.Material.Rock
							painted += 1
						end
					end
				end
			end
		end
		if carved + painted == 0 then
			continue
		end
		res.changed += 1
		res.carved += carved
		res.painted += painted
		if dry then
			continue
		end
		local name = house.Name .. "_" .. math.floor(cf.Position.X) .. "_" .. math.floor(cf.Position.Z)
		if keep and not keep:FindFirstChild(name) then
			local a, b = rlo / 4, rhi / 4 - Vector3.one
			local saved =
				terrain:CopyRegion(Region3int16.new(Vector3int16.new(a.X, a.Y, a.Z), Vector3int16.new(b.X, b.Y, b.Z)))
			saved.Name = name
			saved:SetAttribute("Corner", a)
			saved.Parent = keep
		end
		terrain:WriteVoxels(region, 4, mats, occ)
	end
	return res
end

function MoonGround.revert(opts: { root: Instance? }?)
	local root = (opts and opts.root) or workspace:FindFirstChild("MoonVibe")
	local old = root and root:FindFirstChild("GroundDressing")
	if old then
		old:Destroy()
	end
end

return MoonGround
