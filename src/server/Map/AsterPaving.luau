--!strict
-- Studio-only: stone paving laid over the foundation's smooth squares and flagged street runs.
-- require(AsterPaving).build(); deleting workspace.AsterPaving undoes it.
local Plan = require(script.Parent.AsterGardenData) :: any
local AsterSeam = require(script.Parent.AsterSeam)

local KERB_STONE = Color3.fromHex("A99E89")
local SQUARE = { colour = Color3.fromHex("E4D8C0"), variant = "FA_cobble", material = Enum.Material.Cobblestone }
local STREET = { colour = Color3.fromHex("BFB6A4"), variant = "FA_cobble", material = Enum.Material.Cobblestone }
local KERB = { colour = KERB_STONE, variant = "", material = Enum.Material.Limestone }

-- the stone texture repeats every 12.8 studs, so tiles this size join without a seam
local TILE = 12.8

local floorRay = RaycastParams.new()

local function height(x: number, z: number): number?
	local hit = workspace:Raycast(Vector3.new(x, 520, z), Vector3.new(0, -600, 0), floorRay)
	return if hit then hit.Position.Y else nil
end

local function slab(root: Instance, name: string, cf: CFrame, size: Vector3, look: typeof(SQUARE))
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.Material = look.material
	p.MaterialVariant = look.variant
	p.Color = look.colour
	p.Size = size
	p.CFrame = cf
	p.Parent = root
end

local function span(poly: { { number } }, x: number): (number?, number?)
	local lo, hi = math.huge, -math.huge
	for n, a in poly do
		local b = poly[n % #poly + 1]
		if (a[1] - x) * (b[1] - x) <= 0 and a[1] ~= b[1] then
			local z = a[2] + (b[2] - a[2]) * (x - a[1]) / (b[1] - a[1])
			lo, hi = math.min(lo, z), math.max(hi, z)
		end
	end
	if lo > hi then
		return nil, nil
	end
	return lo, hi
end

-- the floor under a point, ignoring the odd hole or bollard a single ray can hit
local function level(x: number, z: number): number?
	local found = {}
	for _, o in { { 0, 0 }, { 1.5, 0 }, { -1.5, 0 }, { 0, 1.5 }, { 0, -1.5 } } do
		local y = height(x + o[1], z + o[2])
		if y then
			table.insert(found, y)
		end
	end
	table.sort(found)
	return found[math.ceil(#found / 2)]
end

-- a slab whose top follows the floor at the four corners of a rectangle
local function tile(root: Instance, x0: number, x1: number, z0: number, z1: number)
	local a, b, c, d = level(x0, z0), level(x1, z0), level(x0, z1), level(x1, z1)
	if not (a and b and c and d) then
		return
	end
	local along = Vector3.new(x1 - x0, ((b - a) + (d - c)) / 2, 0)
	local across = Vector3.new(0, ((c - a) + (d - b)) / 2, z1 - z0)
	local up = across:Cross(along).Unit
	local centre = Vector3.new((x0 + x1) / 2, (a + b + c + d) / 4, (z0 + z1) / 2)
	local cf = CFrame.fromMatrix(centre - up * 0.02, along.Unit, up)
	slab(root, "Paving", cf, Vector3.new(along.Magnitude + 0.05, 0.4, across.Magnitude + 0.05), SQUARE)
end

local function square(root: Instance, area: any)
	local poly = area.poly
	local x0, x1 = math.huge, -math.huge
	for _, p in poly do
		x0, x1 = math.min(x0, p[1]), math.max(x1, p[1])
	end
	local x = x0
	while x < x1 - 0.5 do
		local to = math.min(x + TILE, x1)
		local z0, z1 = span(poly, (x + to) / 2)
		if z0 and z1 then
			local z = z0
			while z < z1 - 0.5 do
				local far = math.min(z + TILE, z1)
				tile(root, x, to, z, far)
				z = far
			end
		end
		x = to
	end
	for n, a in poly do
		local b = poly[n % #poly + 1]
		local from, goal = Vector3.new(a[1], 0, a[2]), Vector3.new(b[1], 0, b[2])
		local steps = math.max(1, math.ceil((goal - from).Magnitude / 8))
		for k = 1, steps do
			local u, v = from:Lerp(goal, (k - 1) / steps), from:Lerp(goal, k / steps)
			local uy, vy = level(u.X, u.Z), level(v.X, v.Z)
			if uy and vy then
				local s, e = Vector3.new(u.X, uy, u.Z), Vector3.new(v.X, vy, v.Z)
				local cf = CFrame.lookAt(s:Lerp(e, 0.5), e) * CFrame.new(0, 0.05, 0)
				slab(root, "Kerb", cf, Vector3.new(3, 0.45, (e - s).Magnitude + 0.8), KERB)
			end
		end
	end
end

local function street(root: Instance, st: any, list: { any }, a: number, b: number)
	local n = a
	while n < b do
		local m = math.min(n + 6, b)
		local p, q = list[n], list[m]
		local py, qy = height(p.x, p.z), height(q.x, q.z)
		if py and qy then
			local from, goal = Vector3.new(p.x, py, p.z), Vector3.new(q.x, qy, q.z)
			local len = (goal - from).Magnitude
			-- steps and ledges are left alone, only walkable slopes are paved
			if len > 0.5 and math.abs(qy - py) / len < 0.2 then
				local cf = CFrame.lookAt(from:Lerp(goal, 0.5), goal) * CFrame.new(0, -0.11, 0)
				slab(root, "Lane", cf, Vector3.new(st.w - 2, 0.4, len + 0.3), STREET)
			end
		end
		n = m
	end
end

local AsterPaving = {}

function AsterPaving.build(): { squares: number, lanes: number, parts: number }
	local floors = {}
	for _, c in workspace.AsterFoundation:GetChildren() do
		if string.sub(c.Name, 1, 10) == "AsterFloor" then
			table.insert(floors, c)
		end
	end
	floorRay.FilterType = Enum.RaycastFilterType.Include
	floorRay.FilterDescendantsInstances = floors
	local old = workspace:FindFirstChild("AsterPaving")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Model")
	root.Name = "AsterPaving"
	local squares, lanes = 0, 0
	for _, area in Plan.areas do
		if area.kind == "square" then
			square(root, area)
			squares += 1
		end
	end
	for _, e in AsterSeam.plan() do
		for _, r in e.runs do
			if not r.cobble then
				street(root, e.street, e.list, r.a, r.b)
				lanes += 1
			end
		end
	end
	root.Parent = workspace
	return { squares = squares, lanes = lanes, parts = #root:GetChildren() }
end

return AsterPaving
