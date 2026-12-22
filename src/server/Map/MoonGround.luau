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

-- lamps whose base stands clear of the cobbles on a slope (placed from one probe at the post): each is lowered until
-- the lowest of five points under its base touches the ground. Gaps over 1.5 studs are left alone: such a lamp stands
-- on a canal wall or other non-colliding stonework that the ray does not see.
local function settleLamps(root: Instance): number
	local lamps = root:FindFirstChild("Lamps")
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Exclude
	local n = 0
	for _, m in if lamps then lamps:GetChildren() else {} do
		if not m:IsA("Model") then
			continue
		end
		local low, base = math.huge, nil :: BasePart?
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") and p.Transparency < 1 and p.Position.Y - p.Size.Y / 2 < low then
				low, base = p.Position.Y - p.Size.Y / 2, p
			end
		end
		if not base then
			continue
		end
		rays.FilterDescendantsInstances = { m }
		local gap = math.huge
		for _, o in { { 0, 0 }, { 0.4, 0.4 }, { -0.4, 0.4 }, { 0.4, -0.4 }, { -0.4, -0.4 } } do
			local q = base.CFrame:PointToWorldSpace(Vector3.new(o[1] * base.Size.X, 0, o[2] * base.Size.Z))
			local hit = workspace:Raycast(Vector3.new(q.X, low + 2, q.Z), Vector3.new(0, -30, 0), rays)
			if hit then
				gap = math.min(gap, low - hit.Position.Y)
			end
		end
		if gap > 0.3 and gap < 1.5 then
			m:PivotTo(m:GetPivot() - Vector3.new(0, gap, 0))
			n += 1
		end
	end
	return n
end

-- bushes and flower clumps that grew over a stair flight (placed before the stairs, or overhanging from the side)
-- go to HomelandOld.MoonStairGreenV1, so steps read as steps at eye level. Trees are left alone.
local function clearFlights(root: Instance): number
	local stairs = root:FindFirstChild("Stairs")
	local ramps = {}
	for _, r in if stairs then stairs:GetChildren() else {} do
		if r.Name == "Ramp" and r:IsA("BasePart") then
			table.insert(ramps, r)
		end
	end
	local store = game:GetService("ServerStorage"):FindFirstChild("HomelandOld")
	local n = 0
	for _, fname in { "Greenery", "Meadow" } do
		local f = root:FindFirstChild(fname)
		for _, m in if f then f:GetChildren() else {} do
			if not (m:IsA("Model") and (string.sub(m.Name, 1, 4) == "Bush" or string.sub(m.Name, 1, 7) == "Flowers")) then
				continue
			end
			local cf, size = m:GetBoundingBox()
			local reach = math.min(size.X, size.Z) * 0.35
			for _, r in ramps do
				local l = r.CFrame:PointToObjectSpace(cf.Position)
				local dx = math.max(0, math.abs(l.X) - r.Size.X / 2)
				local dz = math.max(0, math.abs(l.Z) - r.Size.Z / 2)
				if math.sqrt(dx * dx + dz * dz) < reach and l.Y > -2 and l.Y < size.Y / 2 + 3 then
					if store then
						local keep = store:FindFirstChild("MoonStairGreenV1")
						if not keep then
							keep = Instance.new("Folder")
							keep.Name = "MoonStairGreenV1"
							keep.Parent = store
						end
						m:SetAttribute("StairGreenFrom", fname)
						m.Parent = keep
					else
						m:Destroy()
					end
					n += 1
					break
				end
			end
		end
	end
	return n
end

-- trees whose trunk base stands clear of the ground (placed from one probe at the pivot, on a slope or rock edge): the
-- base is found by rays up into the Bark, the ground by rays down from each base point (colliding parts and terrain
-- only). A tree is lowered until its lowest base point touches, when every point has ground 0.4 to 3 studs below and
-- the ground under the base is even within 2.5 studs. A buried base (ground above it) is never moved, and a tree
-- hanging over a wall or cliff edge is left for a hand fix and counted in res.treesEdge.
-- trees that hang off a rock face with the slope under them falling 6 to 10 studs (seen in Play 2026-12-22): no drop
-- or shift seats them, so they go to HomelandOld.MoonTreeEdgeV1 (pivot x, z)
local TREE_ASIDE = { Vector2.new(2642, 5394) }

local function settleTrees(root: Instance): (number, number)
	local up = RaycastParams.new()
	up.FilterType = Enum.RaycastFilterType.Include
	local down = RaycastParams.new()
	down.FilterType = Enum.RaycastFilterType.Exclude
	down.RespectCanCollide = true
	local moved, edge, seen = 0, 0, 0
	for _, fname in { "Mountain", "Meadow", "Trees" } do
		local f = root:FindFirstChild(fname)
		for _, m in if f then f:GetChildren() else {} do
			local bark = m:IsA("Model") and m:FindFirstChild("Bark")
			if not (bark and bark:IsA("BasePart")) or m.Name == "Reeds" then
				continue
			end
			local pv = m:GetPivot().Position
			local aside = false
			for _, at in TREE_ASIDE do
				if (Vector2.new(pv.X, pv.Z) - at).Magnitude < 1.5 then
					aside = true
				end
			end
			local store = game:GetService("ServerStorage"):FindFirstChild("HomelandOld")
			if aside and store then
				local keep = store:FindFirstChild("MoonTreeEdgeV1")
				if not keep then
					keep = Instance.new("Folder")
					keep.Name = "MoonTreeEdgeV1"
					keep.Parent = store
				end
				m:SetAttribute("TreeEdgeFrom", fname)
				m.Parent = keep
				moved += 1
				continue
			end
			up.FilterDescendantsInstances = { bark }
			down.FilterDescendantsInstances = { m }
			local ex = bark.ExtentsSize
			local low = bark.Position.Y - ex.Y / 2
			-- a 1.5 grid finds candidates; a 0.4 grid confirms them, so a thin pine trunk between probes is not missed
			local function probe(step: number): (number, number, boolean, number)
				local minGap, maxGap, pts = math.huge, -math.huge, 0
				for x = -ex.X / 2, ex.X / 2, step do
					for z = -ex.Z / 2, ex.Z / 2, step do
						local o = Vector3.new(bark.Position.X + x, low - 1, bark.Position.Z + z)
						local hit = workspace:Raycast(o, Vector3.new(0, 4, 0), up)
						if not hit then
							continue
						end
						pts += 1
						if workspace:Raycast(hit.Position + Vector3.new(0, 14, 0), Vector3.new(0, -14, 0), down) then
							return 0, 0, true, pts
						end
						local g = workspace:Raycast(hit.Position, Vector3.new(0, -30, 0), down)
						local gap = if g then hit.Position.Y - g.Position.Y else 30
						minGap, maxGap = math.min(minGap, gap), math.max(maxGap, gap)
					end
				end
				return minGap, maxGap, false, pts
			end
			local minGap, maxGap, buried, pts = probe(1.5)
			if not buried and pts > 0 and minGap >= 0.4 then
				minGap, maxGap, buried, pts = probe(0.4)
			end
			seen += 1
			if seen % 60 == 0 then
				task.wait()
			end
			if buried or pts == 0 or minGap < 0.4 then
				continue
			end
			if minGap > 3 or maxGap - minGap > 2.5 then
				edge += 1
				continue
			end
			m:PivotTo(m:GetPivot() - Vector3.new(0, minGap - 0.1, 0))
			moved += 1
		end
	end
	return moved, edge
end

-- flight tops where the street settled below the top tread (top end x, z of the flight's Ramp): the drop needs a jump,
-- so stone steps go down from the tread edge in even rises, the ground taking the last one, under a ramp along their
-- nosings like the flight's own. Each landing is one Model "LandingStep" in Stairs, rebuilt on every run.
local LANDINGS = { Vector2.new(1910, 5140) }
local STEP_COL = Color3.new(1, 0.933333, 0.843137)
local CAP_COL = Color3.new(0.745098, 0.666667, 0.588235)

local function landFlights(root: Instance): number
	local stairs = root:FindFirstChild("Stairs")
	if not stairs then
		return 0
	end
	for _, m in stairs:GetChildren() do
		if m.Name == "LandingStep" then
			m:Destroy()
		end
	end
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Exclude
	local skip = {}
	for _, p in root:GetDescendants() do
		if p:IsA("BasePart") and (p.Name == "Ramp" or p.Transparency >= 1 or not p.CanCollide) then
			table.insert(skip, p)
		end
	end
	rays.FilterDescendantsInstances = skip
	local n = 0
	for _, at in LANDINGS do
		local ramp: BasePart? = nil
		local top = Vector3.zero
		for _, r in stairs:GetChildren() do
			if r.Name == "Ramp" and r:IsA("BasePart") then
				local t = r.CFrame * Vector3.new(0, r.Size.Y / 2, -r.Size.Z / 2)
				if (Vector2.new(t.X, t.Z) - at).Magnitude < 3 then
					ramp, top = r, t
				end
			end
		end
		if not ramp then
			continue
		end
		local look = ramp.CFrame.LookVector
		local h = Vector3.new(look.X, 0, look.Z).Unit
		local edge, ground = nil :: number?, 0
		for d = 0.1, 4, 0.1 do
			local q = top + h * d
			local hit = workspace:Raycast(Vector3.new(q.X, top.Y + 3, q.Z), Vector3.new(0, -12, 0), rays)
			if hit and top.Y - hit.Position.Y > 0.5 then
				edge = d - 0.1
				break
			end
		end
		if not edge then
			continue
		end
		local e = edge :: number
		-- the street level is the mean a little way out across the flight, not the first hit at the tread lip
		local side = Vector3.new(-h.Z, 0, h.X)
		local sum, hits = 0, 0
		for _, o in { -0.3, 0, 0.3 } do
			local q = top + h * (e + 0.7) + side * (o * ramp.Size.X)
			local hit = workspace:Raycast(Vector3.new(q.X, top.Y + 3, q.Z), Vector3.new(0, -12, 0), rays)
			if hit then
				sum, hits = sum + hit.Position.Y, hits + 1
			end
		end
		ground = if hits == 3 then sum / 3 else top.Y
		if top.Y - ground < 0.9 or top.Y - ground > 3.5 then
			continue
		end
		local k = math.ceil((top.Y - ground) / 0.75) - 1
		local rise = (top.Y - ground) / (k + 1)
		local run = 1.2
		local width = ramp.Size.X + 0.15
		local model = Instance.new("Model")
		model.Name = "LandingStep"
		local frame = CFrame.lookAt(Vector3.new(top.X, 0, top.Z), Vector3.new(top.X, 0, top.Z) + h)
		for i = 1, k do
			local y = top.Y - rise * i
			local mid = e + run * (i - 0.5)
			local bottom = ground - 0.8
			local stone = Instance.new("Part")
			stone.Name = "Step" .. i
			stone.Anchored = true
			stone.CanTouch = false
			stone.Material = Enum.Material.Brick
			stone.MaterialVariant = "FA_stone"
			stone.Color = STEP_COL
			stone.Size = Vector3.new(width, y - 0.3 - bottom, run)
			stone.CFrame = frame * CFrame.new(0, (y - 0.3 + bottom) / 2, -mid)
			stone.Parent = model
			local cap = Instance.new("Part")
			cap.Name = "Tread" .. i
			cap.Anchored = true
			cap.CanTouch = false
			cap.Material = Enum.Material.Cobblestone
			cap.MaterialVariant = "FA_cobble"
			cap.Color = CAP_COL
			cap.Size = Vector3.new(width, 0.3, run)
			cap.CFrame = frame * CFrame.new(0, y - 0.15, -mid)
			cap.Parent = model
		end
		local p0 = Vector3.new(top.X, top.Y, top.Z) + h * e
		local p1 = p0 + h * (run * (k + 1)) - Vector3.new(0, rise * (k + 1), 0)
		local slope = Instance.new("Part")
		slope.Name = "Ramp"
		slope.Anchored = true
		slope.CanTouch = false
		slope.Transparency = 1
		slope.Size = Vector3.new(ramp.Size.X, 0.4, (p1 - p0).Magnitude)
		slope.CFrame = CFrame.lookAt((p0 + p1) / 2, p0) * CFrame.new(0, -0.2, 0)
		slope.Parent = model
		model:SetAttribute("Drop", math.floor((top.Y - ground) * 100 + 0.5) / 100)
		model.Parent = stairs
		n += 1
	end
	return n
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
	c.res.roomCells = rooms.carved + rooms.painted + rooms.trimmed
	c.res.lampsSettled = settleLamps(root :: Instance)
	c.res.treesSettled, c.res.treesEdge = settleTrees(root :: Instance)
	c.res.stairGreens = clearFlights(root :: Instance)
	c.res.landings = landFlights(root :: Instance)
	return c.res
end

-- terrain that reaches into an enterable room: the rock or lawn under a ground-floor room can rise to the boards, and
-- its grass then shows through the floor. Cells centred inside the plinth are cut to 1.2 below the floor and turned
-- to rock (outside the wall that leaves at most a shallow slope down to the plinth); cells centred outside keep their
-- shape and only turn from grass to rock where their surface reaches the floor. The first change to a room keeps its old terrain in HomelandOld.MoonRoomTerrainV1 (TerrainRegion with
-- a Corner attribute in voxel cells). opts.dry counts without writing.
local GRASSY: { [Enum.Material]: boolean } = { [Enum.Material.Grass] = true, [Enum.Material.LeafyGrass] = true }

-- floor points (a 1-stud grid over the boards) where terrain stands above the boards
local function risen(cf: CFrame, s: Vector3, top: number): { Vector3 }
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	local out = {}
	for x = -s.X / 2 + 0.25, s.X / 2 - 0.25, 1 do
		for z = -s.Z / 2 + 0.25, s.Z / 2 - 0.25, 1 do
			local p = cf:PointToWorldSpace(Vector3.new(x, 0, z))
			local hit = workspace:Raycast(Vector3.new(p.X, top + 4, p.Z), Vector3.new(0, -4.01, 0), rays)
			if hit and hit.Position.Y > top + 0.02 then
				table.insert(out, hit.Position)
			end
		end
	end
	return out
end

-- smooth terrain swells across cell borders, so a full cell just outside the plinth can still rise through the boards
-- near a wall (mostly where a house backs onto a slope). Cells outside the plinth within one cell of such a point lose
-- a quarter of their fill per pass, down to the same cut as the cells inside, until no floor point is covered. Only
-- the cells next to the side and back walls change; the slope beyond keeps its shape.
local function trimRises(
	region: Region3,
	rlo: Vector3,
	cf: CFrame,
	s: Vector3,
	top: number,
	hx: number,
	hz: number,
	backup: () -> ()
): number
	local terrain = workspace.Terrain
	local trimmed = 0
	for _ = 1, 16 do
		local pts = risen(cf, s, top)
		if #pts == 0 then
			break
		end
		local mats, occ = terrain:ReadVoxels(region, 4)
		local size = mats.Size
		local changed = 0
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
					-- never the street side: the door steps were fitted to that ground
					if (math.abs(l.X) <= hx and math.abs(l.Z) <= hz) or math.abs(l.X) > hx + 4 or math.abs(l.Z) > hz + 4 or l.Z < -hz then
						continue
					end
					-- same surface reading as rooms(); a cell under a filled cell waits until the one above is cut
					if centre.Y + o * 4 < top - 0.6 or (iy < size.Y and occ[ix][iy + 1][iz] > 0.3) then
						continue
					end
					local near = false
					for _, p in pts do
						if math.abs(p.X - centre.X) <= 4.5 and math.abs(p.Z - centre.Z) <= 4.5 then
							near = true
							break
						end
					end
					if not near then
						continue
					end
					local cut = math.clamp((top - 1.2 - centre.Y) / 4, 0, 1)
					local n = math.max(cut, o - 0.25)
					if n < o - 0.02 then
						occ[ix][iy][iz] = n
						mats[ix][iy][iz] = if n <= 0 then Enum.Material.Air elseif GRASSY[m] then Enum.Material.Rock else m
						changed += 1
					end
				end
			end
		end
		if changed == 0 then
			break
		end
		backup()
		terrain:WriteVoxels(region, 4, mats, occ)
		trimmed += changed
		-- raycasts see written voxels only after a physics step
		task.wait()
	end
	return trimmed
end
function MoonGround.rooms(opts: { root: Instance?, dry: boolean? }?): { [string]: number }
	local root = (opts and opts.root) or workspace:FindFirstChild("MoonVibe")
	local houses = root and root:FindFirstChild("Houses")
	local res = { rooms = 0, changed = 0, carved = 0, painted = 0, trimmed = 0, risen = 0 }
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
		local name = house.Name .. "_" .. math.floor(cf.Position.X) .. "_" .. math.floor(cf.Position.Z)
		local function backup()
			if keep and not keep:FindFirstChild(name) then
				local a, b = rlo / 4, rhi / 4 - Vector3.one
				local saved =
					terrain:CopyRegion(Region3int16.new(Vector3int16.new(a.X, a.Y, a.Z), Vector3int16.new(b.X, b.Y, b.Z)))
				saved.Name = name
				saved:SetAttribute("Corner", a)
				saved.Parent = keep
			end
		end
		if carved + painted > 0 then
			res.changed += 1
			res.carved += carved
			res.painted += painted
			if not dry then
				backup()
				terrain:WriteVoxels(region, 4, mats, occ)
				task.wait()
			end
		end
		if not dry then
			local trimmed = trimRises(region, rlo, cf, s, top, hx, hz, backup)
			res.trimmed += trimmed
			if trimmed > 0 and carved + painted == 0 then
				res.changed += 1
			end
		end
		res.risen += #risen(cf, s, top)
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
