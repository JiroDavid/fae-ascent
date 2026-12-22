--!nocheck
-- Picks the fixed perf camera spots. Run once through execute_luau in Edit; it returns JSON for tests/perf/spots.json.
-- Spots are kept only if the eye point is outside every visible part box, has open sky (no roof, canopy or rock)
-- for 120 studs above, stands on collidable ground that is not a roof, tree or cliff, and its view does not hit
-- a wall within 25 studs. CanQuery=false meshes are invisible to engine raycasts, so visible geometry is tested
-- against a private grid of part boxes instead.
local HttpService = game:GetService("HttpService")

local CELL = 32
local grid = {}
local function key(x, z)
	return x * 100003 + z
end

local function addPart(p)
	local cf, s = p.CFrame, p.Size
	local h = s / 2
	local r = math.max(h.X, h.Y, h.Z) * 1.74
	local c = cf.Position
	for gx = math.floor((c.X - r) / CELL), math.floor((c.X + r) / CELL) do
		for gz = math.floor((c.Z - r) / CELL), math.floor((c.Z + r) / CELL) do
			local k = key(gx, gz)
			local b = grid[k]
			if not b then
				b = {}
				grid[k] = b
			end
			table.insert(b, p)
		end
	end
end

local skipFolders = { Water = true, Canals = true }
local n = 0
for _, top in workspace:GetChildren() do
	if top:IsA("Terrain") or top:IsA("Camera") then
		continue
	end
	for _, d in top:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 0.95 then
			local s = d.Size
			if math.max(s.X, s.Y, s.Z) <= 400 and not (d.Parent and skipFolders[d.Parent.Name]) then
				addPart(d)
			end
			n += 1
			if n % 20000 == 0 then
				task.wait()
			end
		end
	end
end

local function inside(p, pt, pad)
	local l = p.CFrame:PointToObjectSpace(pt)
	local h = p.Size / 2 + Vector3.new(pad, pad, pad)
	return math.abs(l.X) <= h.X and math.abs(l.Y) <= h.Y and math.abs(l.Z) <= h.Z
end

local function cellParts(pt)
	return grid[key(math.floor(pt.X / CELL), math.floor(pt.Z / CELL))] or {}
end

local function blockedAt(pt, pad)
	for _, p in cellParts(pt) do
		if inside(p, pt, pad) then
			return p
		end
	end
	return nil
end

-- ray against part boxes, returns nearest distance or nil
local function rayBox(p, o, dir, maxd)
	local cf = p.CFrame
	local lo = cf:PointToObjectSpace(o)
	local ld = cf:VectorToObjectSpace(dir)
	local h = p.Size / 2
	local tmin, tmax = 0, maxd
	for _, ax in { "X", "Y", "Z" } do
		local oo, dd, hh = lo[ax], ld[ax], h[ax]
		if math.abs(dd) < 1e-6 then
			if oo < -hh or oo > hh then
				return nil
			end
		else
			local t1, t2 = (-hh - oo) / dd, (hh - oo) / dd
			if t1 > t2 then
				t1, t2 = t2, t1
			end
			tmin, tmax = math.max(tmin, t1), math.min(tmax, t2)
			if tmin > tmax then
				return nil
			end
		end
	end
	return tmin
end

local function gridRay(o, dir, maxd)
	local best, bestP = maxd + 1, nil
	local seen = {}
	local step = CELL / 2
	local t = 0
	while t <= math.min(maxd, best) do
		local pt = o + dir * t
		for _, p in cellParts(pt) do
			if not seen[p] then
				seen[p] = true
				local d = rayBox(p, o, dir, maxd)
				if d and d < best then
					best, bestP = d, p
				end
			end
		end
		t += step
	end
	if bestP then
		return best, bestP
	end
	return nil
end

local groundParams = RaycastParams.new()
groundParams.RespectCanCollide = true
groundParams.IgnoreWater = true
local exclude = {}
for _, n2 in { "Npcs", "Townsfolk" } do
	local f = workspace:FindFirstChild(n2)
	if f then
		table.insert(exclude, f)
	end
end
groundParams.FilterDescendantsInstances = exclude
groundParams.FilterType = Enum.RaycastFilterType.Exclude

local waterParams = RaycastParams.new()
waterParams.IgnoreWater = false
waterParams.FilterType = Enum.RaycastFilterType.Include
waterParams.FilterDescendantsInstances = { workspace.Terrain }

local badAnc = { "Houses", "Buildings", "Walls", "Roof", "Trees", "Tree", "Canopy", "Cliffs", "Rocks", "Mountain", "Flanks", "Landmarks", "Greenery", "Flora", "Crucible", "LavaLakeBasin", "Lava" }
local function badGround(inst)
	if inst:IsA("Terrain") then
		return false
	end
	local a = inst
	while a and a ~= workspace do
		for _, b in badAnc do
			if a.Name == b or a.Name:find("Roof") then
				return true
			end
		end
		a = a.Parent
	end
	return false
end

local function density(pos, dir)
	local c = 0
	for gx = -6, 6 do
		for gz = -6, 6 do
			local b = grid[key(math.floor(pos.X / CELL) + gx, math.floor(pos.Z / CELL) + gz)]
			if b then
				for _, p in b do
					local v = p.Position - pos
					local m = v.Magnitude
					if m > 8 and m < 200 and v.Unit:Dot(dir) > 0.82 then
						c += 1
					end
				end
			end
		end
	end
	return c
end

local function tryStreet(x, z, topY)
	local hit = workspace:Raycast(Vector3.new(x, topY, z), Vector3.new(0, -topY - 400, 0), groundParams)
	if not hit or badGround(hit.Instance) or hit.Normal.Y < 0.8 then
		return nil
	end
	local eye = hit.Position + Vector3.new(0, 6, 0)
	local wet = workspace:Raycast(eye + Vector3.new(0, 200, 0), Vector3.new(0, -260, 0), waterParams)
	if wet and wet.Material == Enum.Material.Water and wet.Position.Y > hit.Position.Y + 0.5 then
		return nil
	end
	if blockedAt(eye, 2) then
		return nil
	end
	if gridRay(eye, Vector3.new(0, 1, 0), 120) then
		return nil
	end
	local up = workspace:Raycast(eye, Vector3.new(0, 120, 0))
	if up then
		return nil
	end
	local bestScore, bestDir = -1, nil
	for i = 0, 7 do
		local a = i * math.pi / 4
		local dir = Vector3.new(math.cos(a), -0.08, math.sin(a)).Unit
		local d = gridRay(eye, dir, 25)
		local eng = workspace:Raycast(eye, dir * 25)
		if not d and not eng then
			local s = density(eye, dir)
			if s > bestScore then
				bestScore, bestDir = s, dir
			end
		end
	end
	if not bestDir then
		return nil
	end
	return { cam = eye, look = eye + bestDir * 60, score = bestScore }
end

local function tryHigh(x, z, topY, centre)
	local hit = workspace:Raycast(Vector3.new(x, topY, z), Vector3.new(0, -topY - 400, 0), groundParams)
	if not hit then
		return nil
	end
	local eye = Vector3.new(x, math.max(hit.Position.Y, 0) + 70, z)
	if blockedAt(eye, 3) or gridRay(eye, Vector3.new(0, 1, 0), 120) or workspace:Raycast(eye, Vector3.new(0, 120, 0)) then
		return nil
	end
	local flat = Vector3.new(centre.X - x, 0, centre.Z - z)
	if flat.Magnitude < 1 then
		return nil
	end
	local dir = (flat.Unit + Vector3.new(0, -0.35, 0)).Unit
	if gridRay(eye, dir, 30) then
		return nil
	end
	return { cam = eye, look = eye + dir * 80, score = density(eye, dir) }
end

local function farthestPick(cands, k, minScoreFrac)
	table.sort(cands, function(a, b)
		return a.score > b.score
	end)
	local pool = {}
	local cutoff = math.max(1, math.floor(#cands * minScoreFrac))
	for i = 1, cutoff do
		table.insert(pool, cands[i])
	end
	local chosen = {}
	if #pool == 0 then
		return chosen
	end
	table.insert(chosen, pool[1])
	while #chosen < k and #chosen < #pool do
		local bestD, best = -1, nil
		for _, c in pool do
			local md = math.huge
			for _, s in chosen do
				md = math.min(md, (c.cam - s.cam).Magnitude)
			end
			if md > bestD then
				bestD, best = md, c
			end
		end
		table.insert(chosen, best)
	end
	return chosen
end

local regions = {
	{ name = "aster", min = Vector2.new(-1500, -560), max = Vector2.new(950, 600), topY = 600 },
	{ name = "forge", min = Vector2.new(1000, -5750), max = Vector2.new(3700, -3050), topY = 900 },
	{ name = "moon", min = Vector2.new(800, 2950), max = Vector2.new(3800, 5700), topY = 600 },
	{ name = "elder", min = Vector2.new(-6750, -1250), max = Vector2.new(-4400, 1250), topY = 800 },
}

local out = {}
for _, r in regions do
	local street, high = {}, {}
	local centre = Vector3.new((r.min.X + r.max.X) / 2, 0, (r.min.Y + r.max.Y) / 2)
	local step = 45
	local cnt = 0
	for x = r.min.X, r.max.X, step do
		for z = r.min.Y, r.max.Y, step do
			cnt += 1
			if cnt % 40 == 0 then
				task.wait()
			end
			local jx, jz = x + (cnt * 7919 % 17) - 8, z + (cnt * 104729 % 17) - 8
			local s = tryStreet(jx, jz, r.topY)
			if s then
				table.insert(street, s)
			end
			if cnt % 3 == 0 then
				local h = tryHigh(jx, jz, r.topY, centre)
				if h then
					table.insert(high, h)
				end
			end
		end
	end
	local st = farthestPick(street, 6, 0.12)
	local hi = farthestPick(high, 2, 0.2)
	local i = 0
	for _, list in { st, hi } do
		for _, s in list do
			i += 1
			table.insert(out, {
				id = string.format("%s_%02d", r.name, i),
				area = r.name,
				kind = if list == st then "street" else "high",
				cam = { math.floor(s.cam.X * 10) / 10, math.floor(s.cam.Y * 10) / 10, math.floor(s.cam.Z * 10) / 10 },
				look = { math.floor(s.look.X * 10) / 10, math.floor(s.look.Y * 10) / 10, math.floor(s.look.Z * 10) / 10 },
				score = s.score,
				candidates = #street,
			})
		end
	end
end
return HttpService:JSONEncode(out)
