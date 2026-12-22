--!strict
-- Moonmere street props (art/moon_props.py, baked colour maps): pot clusters, street benches, fire-bucket stacks and
-- sake casks against the machiya lattice fronts, water basins by the teahouses, roadside shrines at the block ends
-- and tea stalls by the shrines, gates and torii. Every prop is its own Model in MoonVibe.StreetProps (move or delete
-- any one), placed only where it fits: level ground off the water, nothing solid or visible in its footprint, a
-- walkable strip kept in front of it, out of every door's clear box and off the townsfolk routes. Box collision on
-- the small props, the stall's own shape on the tea stalls. Paper lamps are named Paper so NightGlow lights them.
-- Called from MoonVibeBuild.build and retown after MoonFronts; runs alone too: require(...Map.MoonProps).build()
local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MoonProps = {}

MoonProps.KIT = 119682093813281
MoonProps.TEX = {
	MHokora = 84114857371939,
	MShogi = 99964713069851,
	MOke = 105578070052415,
	MPots = 80867573589132,
	MChaya = 139530625913567,
	MTsukubai = 133235065513936,
	MKomodaru = 81805504491515,
} :: { [string]: number }
-- mesh centres from the pivot at the base centre (art/out/moonprops/props.json), and footprint sizes
MoonProps.CENTRES = {
	MHokora = { c = Vector3.new(-0.0000, 2.5100, 0.0000), s = Vector3.new(2.8000, 5.0200, 2.4000) },
	MHokora_Glow = { c = Vector3.new(1.2000, 3.1800, -0.8600), s = Vector3.new(0.3200, 0.3600, 0.3043) },
	MShogi = { c = Vector3.new(0.0500, 0.9100, 0.0000), s = Vector3.new(5.9600, 1.8200, 1.9200) },
	MOke = { c = Vector3.new(-0.0000, 1.6350, -0.0350), s = Vector3.new(3.2000, 3.2700, 1.3700) },
	MPots = { c = Vector3.new(-0.0500, 1.0305, -0.1300), s = Vector3.new(2.9000, 2.0610, 1.5000) },
	MChaya = { c = Vector3.new(-0.0000, 4.4100, -0.2500), s = Vector3.new(6.2000, 8.8200, 4.5659) },
	MChaya_Glow = { c = Vector3.new(2.1500, 6.0500, -1.8000), s = Vector3.new(0.6000, 0.9000, 0.6000) },
	MTsukubai = { c = Vector3.new(0.0789, 0.8500, -0.0786), s = Vector3.new(2.6141, 2.1000, 2.5572) },
	MKomodaru = { c = Vector3.new(-0.0000, 1.8200, -0.0307), s = Vector3.new(4.2000, 3.6400, 1.7187) },
} :: { [string]: { c: Vector3, s: Vector3 } }

local PAPER = Color3.fromRGB(236, 222, 196)
local DOOR_BOX = Vector3.new(6.4, 6.6, 7.6)
local ROUTE_CLEAR = 3.5

local kit: { [string]: MeshPart } = {}

local function loadKit(): boolean
	if next(kit) then
		return true
	end
	if MoonProps.KIT == 0 then
		return false
	end
	local ok, asset = pcall(function()
		return InsertService:LoadAsset(MoonProps.KIT)
	end)
	if not ok or not asset then
		return false
	end
	for _, d in asset:GetDescendants() do
		if d:IsA("MeshPart") then
			kit[d.Name] = d
		end
	end
	return kit.MPots ~= nil
end

local function routePoints(): { Vector3 }
	local out: { Vector3 } = {}
	local ok, list = pcall(function()
		return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Data"):WaitForChild("NpcTownsfolk")) :: any
	end)
	for _, e in if ok then list else {} do
		if e.home == "moon" then
			if e.route then
				for i = 1, #e.route do
					local a, b = e.route[i], e.route[i % #e.route + 1]
					local pa, pb = Vector3.new(a[1], a[2], a[3]), Vector3.new(b[1], b[2], b[3])
					local n = math.max(1, math.ceil((pb - pa).Magnitude))
					for k = 0, n - 1 do
						table.insert(out, pa:Lerp(pb, k / n))
					end
				end
			end
			if e.pos then
				table.insert(out, e.pos)
			end
		end
	end
	return out
end

type Ctx = {
	root: Instance,
	folder: Folder,
	doors: { CFrame },
	route: { Vector3 },
	placed: { { cf: CFrame, s: Vector3 } },
	rays: RaycastParams,
	overlap: OverlapParams,
	res: { [string]: number },
}

-- ground under a footprint: the terrain height if all four corners and the centre are level and dry
local function ground(c: Ctx, cf: CFrame, s: Vector3, nearY: number, tol: number): number?
	local ys = {}
	for _, o in { Vector3.new(0, 0, 0), Vector3.new(-s.X / 2, 0, -s.Z / 2), Vector3.new(s.X / 2, 0, -s.Z / 2), Vector3.new(-s.X / 2, 0, s.Z / 2), Vector3.new(s.X / 2, 0, s.Z / 2) } do
		local p = cf:PointToWorldSpace(o)
		local hit = workspace:Raycast(Vector3.new(p.X, nearY + 5, p.Z), Vector3.new(0, -12, 0), c.rays)
		if not hit or hit.Material == Enum.Material.Water then
			return nil
		end
		table.insert(ys, hit.Position.Y)
	end
	local lo, hi = math.min(table.unpack(ys)), math.max(table.unpack(ys))
	if hi - lo > tol or math.abs(ys[1] - nearY) > 1.6 then
		return nil
	end
	-- sit on the highest point so no corner floats into a slope; the low side sinks a little into the ground
	return hi
end

local function boxesTouch(a: CFrame, sa: Vector3, b: CFrame, sb: Vector3): boolean
	-- separating axis test on the ground plane (both boxes upright)
	local axes = { a.RightVector, a.LookVector, b.RightVector, b.LookVector }
	local d = b.Position - a.Position
	for _, ax in axes do
		ax = Vector3.new(ax.X, 0, ax.Z).Unit
		local ra = math.abs(a.RightVector:Dot(ax)) * sa.X / 2 + math.abs(a.LookVector:Dot(ax)) * sa.Z / 2
		local rb = math.abs(b.RightVector:Dot(ax)) * sb.X / 2 + math.abs(b.LookVector:Dot(ax)) * sb.Z / 2
		if math.abs(d:Dot(ax)) > ra + rb then
			return false
		end
	end
	return math.abs(d.Y) < (sa.Y + sb.Y) / 2 + 2
end

-- whether a prop of size s fits at cf (cf at the base centre, -Z the open side): free footprint, a free strip in front,
-- off the door boxes, routes and other props
local function fits(c: Ctx, cf: CFrame, s: Vector3, strip: number, far: number?): (boolean, string)
	for _, d in c.doors do
		if boxesTouch(cf, s, d, DOOR_BOX) then
			return false, "door"
		end
	end
	for _, q in c.route do
		local p = cf:PointToObjectSpace(q)
		if math.abs(p.X) < s.X / 2 + ROUTE_CLEAR and math.abs(p.Z) < s.Z / 2 + ROUTE_CLEAR and math.abs(p.Y) < 8 then
			return false, "route"
		end
	end
	for _, o in c.placed do
		if boxesTouch(cf, s + Vector3.new(1, 0, 1), o.cf, o.s) then
			return false, "prop"
		end
	end
	local hits = workspace:GetPartBoundsInBox(cf * CFrame.new(0, s.Y / 2 + 0.35, 0), Vector3.new(s.X, s.Y - 0.3, s.Z), c.overlap)
	for _, h in hits do
		if h.CanCollide or h.Transparency < 1 then
			return false, "solid"
		end
	end
	-- the strip a player walks along in front stays open
	local front = workspace:GetPartBoundsInBox(cf * CFrame.new(0, 3.2, -s.Z / 2 - strip / 2), Vector3.new(s.X, 5.4, strip), c.overlap)
	for _, h in front do
		if h.CanCollide then
			return false, "strip"
		end
	end
	-- a prop standing in a gap between houses leaves a lane of 4 studs on its far side
	if far then
		local lane = workspace:GetPartBoundsInBox(cf * CFrame.new(far * (s.X / 2 + 2), 3.2, 0), Vector3.new(4, 5.4, s.Z + 2), c.overlap)
		for _, h in lane do
			if h.CanCollide then
				return false, "lane"
			end
		end
	end
	return true, ""
end

local function place(c: Ctx, name: string, cf: CFrame, collide: Enum.CollisionFidelity?)
	local m = Instance.new("Model")
	m.Name = name
	for _, key in { name, name .. "_Glow" } do
		local src = kit[key]
		local spec = MoonProps.CENTRES[key]
		if not (src and spec) then
			continue
		end
		local p = src:Clone()
		p.Anchored = true
		p.CanTouch = false
		p.CFrame = cf * CFrame.new(spec.c)
		if key == name then
			local tex = MoonProps.TEX[name]
			p.TextureID = if tex then "rbxassetid://" .. tex else ""
			p.Color = Color3.new(1, 1, 1)
			p.Material = Enum.Material.SmoothPlastic
			p.CollisionFidelity = collide or Enum.CollisionFidelity.Box
			p.CanCollide = true
			p.CanQuery = true
			p.Name = name
		else
			p.TextureID = ""
			p.Name = "Paper"
			p.Material = Enum.Material.Neon
			p.Color = PAPER:Lerp(Color3.new(), 0.25)
			p.CastShadow = false
			p.CanCollide = false
			p.CanQuery = false
		end
		p.Parent = m
	end
	if name == "MChaya" then
		-- one short warm light under the stall roof, switched by NightGlow; tight so it never reaches the next lamp
		local lamp = Instance.new("Part")
		lamp.Name = "Lamp"
		lamp.Size = Vector3.new(0.4, 0.4, 0.4)
		lamp.Transparency = 1
		lamp.Anchored = true
		lamp.CanCollide = false
		lamp.CanQuery = false
		lamp.CanTouch = false
		lamp.CFrame = cf * CFrame.new(0, 5.6, -0.6)
		local light = Instance.new("PointLight")
		light.Color = Color3.fromRGB(255, 190, 130)
		light.Range = 8
		light.Brightness = 0.5
		light.Shadows = false
		light.Enabled = false
		light.Parent = lamp
		lamp.Parent = m
	end
	m.WorldPivot = cf
	m:SetAttribute("StreetProp", true)
	m.Parent = c.folder
	local spec = MoonProps.CENTRES[name]
	table.insert(c.placed, { cf = cf, s = spec.s })
	c.res[name] = (c.res[name] or 0) + 1
end

local function try(c: Ctx, name: string, cf: CFrame, nearY: number, strip: number, collide: Enum.CollisionFidelity?, far: number?): boolean
	local spec = MoonProps.CENTRES[name]
	if not spec then
		return false
	end
	local y = ground(c, cf, spec.s, nearY, 0.85)
	if not y then
		c.res.slope += 1
		return false
	end
	local at = CFrame.new(cf.Position.X, y, cf.Position.Z) * cf.Rotation
	local ok, why = fits(c, at, spec.s, strip, far)
	if not ok then
		c.res[why] = (c.res[why] or 0) + 1
		return false
	end
	place(c, name, at, collide)
	return true
end

-- the lattice bays of a machiya front, from its FrontKeep marks: { x, w } in the door frame
local function latticeBays(house: Model, frame: CFrame): { { x: number, w: number } }
	local out = {}
	local shell = house:FindFirstChild("Machiya")
	for _, d in if shell then shell:GetChildren() else {} do
		if d.Name == "FrontKeep" and d:IsA("BasePart") and d:GetAttribute("Bay") == "GLattice" then
			local p = frame:PointToObjectSpace(d.Position)
			table.insert(out, { x = p.X, w = d.Size.X })
		end
	end
	return out
end

function MoonProps.build(opts: { root: Instance? }?): { [string]: number }
	local root = (opts and opts.root) or workspace:FindFirstChild("MoonVibe")
	assert(root, "workspace.MoonVibe missing")
	assert(loadKit(), "Moon prop kit did not load")
	local old = (root :: Instance):FindFirstChild("StreetProps")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "StreetProps"
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	overlap.FilterDescendantsInstances = { workspace.Terrain, folder }
	local c: Ctx = {
		root = root :: Instance,
		folder = folder,
		doors = {},
		route = routePoints(),
		placed = {},
		rays = rays,
		overlap = overlap,
		res = { slope = 0 },
	}
	-- every door's clear box, in Moonmere and the harbour
	for _, holder in { (root :: Instance):FindFirstChild("Houses"), workspace:FindFirstChild("MoonHarbour") } do
		for _, d in if holder then holder:GetDescendants() else {} do
			local door = d:GetAttribute("Door")
			local out = d:GetAttribute("Out")
			if typeof(door) == "Vector3" and typeof(out) == "Vector3" then
				local o = Vector3.new(out.X, 0, out.Z)
				if o.Magnitude > 0.1 then
					table.insert(c.doors, CFrame.lookAt(door, door + o.Unit) * CFrame.new(0, 3.3, -DOOR_BOX.Z / 2 + 0.6))
				end
			end
		end
	end
	folder.Parent = root
	local houses = (root :: Instance):FindFirstChild("Houses") :: Instance
	local n = 0
	for _, house in houses:GetChildren() do
		local door = house:GetAttribute("Door")
		local outA = house:GetAttribute("Out")
		if not (house:IsA("Model") and house:GetAttribute("Machiya") and typeof(door) == "Vector3" and typeof(outA) == "Vector3") then
			continue
		end
		local out = Vector3.new(outA.X, 0, outA.Z).Unit
		local frame = CFrame.lookAt(door, door + out)
		local seed = math.floor(math.abs(door.X * 5.13 + door.Z * 2.71)) % 100000
		local rng = Random.new(seed)
		local bays = latticeBays(house, frame)
		table.sort(bays, function(a, b)
			return math.abs(a.x) < math.abs(b.x)
		end)
		local kind = house.Name
		for i, b in bays do
			local roll = rng:NextNumber()
			local name: string? = nil
			local edge = 0
			if kind == "MTeahouse" and i == 1 then
				name = if roll < 0.6 then "MShogi" else "MTsukubai"
			elseif kind == "MShop" and roll < 0.16 then
				name = "MKomodaru"
			elseif (i == 1 and roll < 0.7) or (i == 2 and roll < 0.3) then
				-- pots crowd the doorstep: the edge of the bay nearest the door
				name = "MPots"
				edge = -math.sign(b.x)
			elseif roll >= 0.3 and roll < 0.4 then
				name = "MOke"
			elseif roll >= 0.4 and roll < 0.5 then
				name = "MShogi"
			end
			if name then
				local spec = MoonProps.CENTRES[name]
				if spec and spec.s.X <= b.w + 0.4 then
					local x = b.x + edge * (b.w - spec.s.X) / 2
					local cf = frame * CFrame.new(x, 0, -0.5 - spec.s.Z / 2)
					try(c, name, cf, door.Y, 3.5)
				end
			end
		end
		-- a roadside shrine beside the gable end of some houses, facing the street
		if rng:NextNumber() < 0.12 then
			local plinth = house:FindFirstChild("Machiya") and (house :: any).Machiya:FindFirstChild("Plinth")
			if plinth and plinth:IsA("BasePart") then
				local p = frame:PointToObjectSpace(plinth.Position)
				local half = plinth.Size.X / 2
				local side = if rng:NextNumber() < 0.5 then -1 else 1
				local spec = MoonProps.CENTRES.MHokora
				if spec then
					local cf = frame * CFrame.new(p.X + side * (half + 0.6 + spec.s.X / 2), 0, spec.s.Z / 2 + 0.6)
					try(c, "MHokora", cf, door.Y, 3, nil, side)
				end
			end
		end
		n += 1
		if n % 25 == 0 then
			task.wait()
		end
	end
	-- tea stalls near the shrines, gates and torii, set back to one side of the approach
	local anchors: { BasePart | Model } = {}
	for _, fname in { "Landmarks", "Torii", "Kyoto" } do
		local f = (root :: Instance):FindFirstChild(fname)
		for _, m in if f then f:GetChildren() else {} do
			if m:IsA("Model") and (m.Name == "MShrine" or m.Name == "MGate" or m.Name == "Torii") then
				table.insert(anchors, m)
			end
		end
	end
	for _, a in anchors do
		local pv = (a :: Model):GetPivot()
		local done = false
		for _, off in { Vector3.new(11, 0, -4), Vector3.new(-11, 0, -4), Vector3.new(12, 0, 6), Vector3.new(-12, 0, 6), Vector3.new(9, 0, -10), Vector3.new(-9, 0, -10) } do
			if done then
				break
			end
			local p = pv:PointToWorldSpace(off)
			-- the stall faces back toward the approach
			local look = Vector3.new(pv.Position.X - p.X, 0, pv.Position.Z - p.Z).Unit
			local cf = CFrame.lookAt(p, p + look)
			done = try(c, "MChaya", cf, p.Y, 4, Enum.CollisionFidelity.Hull)
			if not done then
				local hit = workspace:Raycast(p + Vector3.new(0, 20, 0), Vector3.new(0, -60, 0), rays)
				if hit then
					local q = Vector3.new(p.X, hit.Position.Y, p.Z)
					done = try(c, "MChaya", CFrame.lookAt(q, q + look), q.Y, 4, Enum.CollisionFidelity.Hull)
				end
			end
		end
		if done and (a :: Model).Name == "MShrine" then
			local q = pv:PointToWorldSpace(Vector3.new(5, 0, -7))
			local hit = workspace:Raycast(q + Vector3.new(0, 20, 0), Vector3.new(0, -60, 0), rays)
			if hit then
				local g = Vector3.new(q.X, hit.Position.Y, q.Z)
				try(c, "MTsukubai", CFrame.new(g) * pv.Rotation, g.Y, 2)
			end
		end
	end
	local count = 0
	for _, m in folder:GetChildren() do
		count += 1
	end
	c.res.total = count
	return c.res
end

-- every door's clear box: how many props stand in one (must stay 0)
function MoonProps.check(root: Instance?): { [string]: any }
	local r = root or workspace:FindFirstChild("MoonVibe")
	local folder = r and r:FindFirstChild("StreetProps")
	local res = { doors = 0, blocked = 0, list = {} :: { string } }
	if not folder then
		return res
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { folder }
	for _, d in (r :: Instance):FindFirstChild("Houses"):GetChildren() do
		local door = d:GetAttribute("Door")
		local out = d:GetAttribute("Out")
		if typeof(door) == "Vector3" and typeof(out) == "Vector3" then
			res.doors += 1
			local o = Vector3.new(out.X, 0, out.Z).Unit
			local cf = CFrame.lookAt(door, door + o) * CFrame.new(0, 3.9, -3.9)
			local hits = workspace:GetPartBoundsInBox(cf, Vector3.new(5.6, 6.6, 7.0), params)
			if #hits > 0 then
				res.blocked += 1
				table.insert(res.list, d.Name .. "@" .. tostring(door))
			end
		end
	end
	return res
end

return MoonProps
