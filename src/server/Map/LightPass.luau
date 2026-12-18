--!strict
-- every point light in a homeland must sit at a visible glowing fixture, and lamps inside houses must stay in the room.
-- audit() tags each light with Fixture (distance to the nearest emissive surface) and Inside (enclosed by its own
-- building's walls); the builders then trim the budget and shorten room lamps so walls and shadows can hold them.
local AssetService = game:GetService("AssetService")

local LightPass = {}

local REACH = 2.5
local CELL = 32

type Tri = { Vector3 }
local triCache: { [string]: { Tri } | false } = {}

local function emissive(p: BasePart): boolean
	if p.Transparency >= 1 then
		return false
	end
	if p.Material == Enum.Material.Neon or p.Material == Enum.Material.CrackedLava then
		return true
	end
	local n = p.Name
	return n == "Glow" or n == "Spirit" or n == "Rune" or n == "Coals" or n == "Ember" or n == "Magma" or n == "Crystal"
end
LightPass.emissive = emissive

local function triangles(meshId: string): { Tri }?
	local cached = triCache[meshId]
	if cached ~= nil then
		return if cached then cached else nil
	end
	local ok, em = pcall(function()
		return AssetService:CreateEditableMeshAsync(Content.fromUri(meshId))
	end)
	if not ok or not em then
		triCache[meshId] = false
		return nil
	end
	local list: { Tri } = {}
	for _, f in em:GetFaces() do
		local vs = em:GetFaceVertices(f)
		if #vs >= 3 then
			table.insert(list, { em:GetPosition(vs[1]), em:GetPosition(vs[2]), em:GetPosition(vs[3]) })
		end
	end
	em:Destroy()
	triCache[meshId] = list
	return list
end

local function closestOnTri(p: Vector3, a: Vector3, b: Vector3, c: Vector3): Vector3
	local ab, ac, ap = b - a, c - a, p - a
	local d1, d2 = ab:Dot(ap), ac:Dot(ap)
	if d1 <= 0 and d2 <= 0 then
		return a
	end
	local bp = p - b
	local d3, d4 = ab:Dot(bp), ac:Dot(bp)
	if d3 >= 0 and d4 <= d3 then
		return b
	end
	local vc = d1 * d4 - d3 * d2
	if vc <= 0 and d1 >= 0 and d3 <= 0 then
		return a + ab * (d1 / (d1 - d3))
	end
	local cp = p - c
	local d5, d6 = ab:Dot(cp), ac:Dot(cp)
	if d6 >= 0 and d5 <= d6 then
		return c
	end
	local vb = d5 * d2 - d1 * d6
	if vb <= 0 and d2 >= 0 and d6 <= 0 then
		return a + ac * (d2 / (d2 - d6))
	end
	local va = d3 * d6 - d5 * d4
	if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0 then
		return b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)))
	end
	local denom = 1 / (va + vb + vc)
	return a + ab * (vb * denom) + ac * (vc * denom)
end

-- nearest point on the visible surface of a glowing part (box parts by their box) and its distance
local function closest(part: BasePart, p: Vector3, limit: number): (number, Vector3)
	local lp = part.CFrame:PointToObjectSpace(p)
	local half = part.Size / 2
	local clamped = Vector3.new(math.clamp(lp.X, -half.X, half.X), math.clamp(lp.Y, -half.Y, half.Y), math.clamp(lp.Z, -half.Z, half.Z))
	local boxD = (lp - clamped).Magnitude
	if boxD > limit or not part:IsA("MeshPart") then
		return boxD, part.CFrame:PointToWorldSpace(clamped)
	end
	local mp = part :: MeshPart
	local tris = triangles(mp.MeshId)
	if not tris then
		return boxD, part.CFrame:PointToWorldSpace(clamped)
	end
	local scale = mp.Size / mp.MeshSize
	local best, bestP = math.huge, clamped
	for _, t in tris do
		local q = closestOnTri(lp, t[1] * scale, t[2] * scale, t[3] * scale)
		local d = (q - lp).Magnitude
		if d < best then
			best, bestP = d, q
			if best < 0.05 then
				break
			end
		end
	end
	return best, part.CFrame:PointToWorldSpace(bestP)
end
LightPass.closest = closest

local function distanceTo(part: BasePart, p: Vector3, limit: number): number
	return (closest(part, p, limit))
end
LightPass.distanceTo = distanceTo

local function key(x: number, y: number, z: number): string
	return x .. "," .. y .. "," .. z
end

-- spatial hash of every glowing part under the root, by bounding box
local function glowGrid(root: Instance): { [string]: { BasePart } }
	local grid: { [string]: { BasePart } } = {}
	local n = 0
	for _, d in root:GetDescendants() do
		n += 1
		if n % 20000 == 0 then
			task.wait()
		end
		if d:IsA("BasePart") and emissive(d) then
			local cf, size = d.CFrame, d.Size
			local ext = (Vector3.new(math.abs(cf.RightVector.X), math.abs(cf.UpVector.X), math.abs(cf.LookVector.X)):Dot(size) / 2)
			local exty = (Vector3.new(math.abs(cf.RightVector.Y), math.abs(cf.UpVector.Y), math.abs(cf.LookVector.Y)):Dot(size) / 2)
			local extz = (Vector3.new(math.abs(cf.RightVector.Z), math.abs(cf.UpVector.Z), math.abs(cf.LookVector.Z)):Dot(size) / 2)
			local lo = cf.Position - Vector3.new(ext, exty, extz) - Vector3.one * REACH
			local hi = cf.Position + Vector3.new(ext, exty, extz) + Vector3.one * REACH
			for x = math.floor(lo.X / CELL), math.floor(hi.X / CELL) do
				for y = math.floor(lo.Y / CELL), math.floor(hi.Y / CELL) do
					for z = math.floor(lo.Z / CELL), math.floor(hi.Z / CELL) do
						local k = key(x, y, z)
						local bucket = grid[k]
						if not bucket then
							bucket = {}
							grid[k] = bucket
						end
						table.insert(bucket, d)
					end
				end
			end
		end
	end
	return grid
end

function LightPass.holderPos(l: Light): Vector3
	local par = l.Parent
	if par and par:IsA("Attachment") then
		return par.WorldPosition
	end
	return (par :: BasePart).Position
end

-- the building a light belongs to: the outermost model directly inside a homeland folder
function LightPass.owner(l: Instance, root: Instance): Model?
	local m: Instance? = l
	local last: Model? = nil
	while m and m ~= root do
		if m:IsA("Model") then
			last = m
		end
		m = m.Parent
	end
	return last
end

local DIRS = {}
for i = 0, 7 do
	local a = i * math.pi / 4
	table.insert(DIRS, Vector3.new(math.cos(a), 0, math.sin(a)))
end

-- enclosed by the walls of its own building on at least 6 of 8 sides
function LightPass.inside(l: Light, building: Model): boolean
	local walls = {}
	for _, d in building:GetDescendants() do
		if d:IsA("BasePart") and d.Name == "Collider" then
			table.insert(walls, d)
		end
	end
	if #walls == 0 then
		for _, d in building:GetDescendants() do
			if d:IsA("BasePart") and d.CanCollide and not emissive(d) then
				table.insert(walls, d)
			end
		end
	end
	if #walls == 0 then
		return false
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = walls
	local p = LightPass.holderPos(l)
	local hits = 0
	for _, dir in DIRS do
		if workspace:Raycast(p, dir * 40, params) then
			hits += 1
		end
	end
	return hits >= 6
end

export type Record = { light: Light, pos: Vector3, fixture: number, inside: boolean, building: Model? }

-- tags every light: Fixture = studs to the nearest glowing surface, Inside = a room lamp
function LightPass.audit(root: Instance): { Record }
	local grid = glowGrid(root)
	local out: { Record } = {}
	local n = 0
	for _, d in root:GetDescendants() do
		if d:IsA("PointLight") or d:IsA("SpotLight") or d:IsA("SurfaceLight") then
			local l = d :: Light
			local p = LightPass.holderPos(l)
			local best = math.huge
			local bucket = grid[key(math.floor(p.X / CELL), math.floor(p.Y / CELL), math.floor(p.Z / CELL))]
			for _, g in bucket or {} do
				local dd = distanceTo(g, p, REACH)
				if dd < best then
					best = dd
					if best < 0.05 then
						break
					end
				end
			end
			local building = LightPass.owner(l, root)
			local inside = building ~= nil and LightPass.inside(l, building)
			l:SetAttribute("Fixture", math.floor(math.min(best, 99) * 100) / 100)
			l:SetAttribute("Inside", inside)
			table.insert(out, { light = l, pos = p, fixture = best, inside = inside, building = building })
			n += 1
			if n % 150 == 0 then
				task.wait()
			end
		end
	end
	return out
end

function LightPass.summary(records: { Record }): string
	local c = { total = #records, fixture = 0, fixtureless = 0, inside = 0, outside = 0 }
	local bad: { [string]: number } = {}
	for _, r in records do
		if r.fixture <= REACH then
			c.fixture += 1
		else
			c.fixtureless += 1
			local name = if r.building then r.building.Name else (r.light.Parent and r.light.Parent.Parent and r.light.Parent.Parent.Name or "?")
			bad[name] = (bad[name] or 0) + 1
		end
		if r.inside then
			c.inside += 1
		else
			c.outside += 1
		end
	end
	local s = {}
	for k, v in bad do
		table.insert(s, k .. "=" .. v)
	end
	table.sort(s)
	return string.format("total %d fixture %d fixtureless %d inside %d outside %d | fixtureless by model: %s", c.total, c.fixture, c.fixtureless, c.inside, c.outside, table.concat(s, ", "))
end

local function backupFolder(name: string): Folder
	local store = game:GetService("ServerStorage")
	local old = store:FindFirstChild("HomelandOld") or Instance.new("Folder")
	old.Name = "HomelandOld"
	old.Parent = store
	local f = old:FindFirstChild(name) :: Folder?
	if not f then
		f = Instance.new("Folder")
		f.Name = name;
		(f :: Folder).Parent = old
	end
	return f :: Folder
end

-- a dropped light is kept, not destroyed: its holder goes to the backup folder at the same world spot
local function drop(l: Light, backup: Folder, why: string)
	local par = l.Parent
	if not par then
		return
	end
	local owner = par:FindFirstAncestorOfClass("Model")
	local from = (owner and owner:GetFullName() or par:GetFullName())
	if par:IsA("Part") and #par:GetChildren() == 1 then
		par:SetAttribute("From", from)
		par:SetAttribute("Why", why)
		par.Parent = backup
		return
	end
	local h = Instance.new("Part")
	h.Name = "Lamp"
	h.Anchored = true
	h.CanCollide = false
	h.CanQuery = false
	h.CanTouch = false
	h.Transparency = 1
	h.Size = Vector3.one
	h.Position = LightPass.holderPos(l)
	h:SetAttribute("From", from)
	h:SetAttribute("Why", why)
	l.Parent = h
	h.Parent = backup
	if par:IsA("Attachment") and #par:GetChildren() == 0 then
		par:Destroy()
	end
end
LightPass.drop = drop

local function moveTo(l: Light, p: Vector3)
	local par = l.Parent
	if par and par:IsA("Attachment") then
		par.WorldPosition = p
	elseif par and par:IsA("BasePart") then
		par.Position = p
	end
end

local function glowsIn(container: Instance): { BasePart }
	local list = {}
	for _, d in container:GetDescendants() do
		if d:IsA("BasePart") and emissive(d) then
			table.insert(list, d)
		end
	end
	return list
end

-- a light standing off its fixture moves onto the nearest glowing surface of its own building (or of anything within
-- 25 studs for loose lights), just in front of it; if nothing glows nearby the light is dropped
function LightPass.snap(root: Instance, records: { Record }, backup: Folder): { [string]: number }
	local res = { moved = 0, dropped = 0 }
	local loose: { BasePart }? = nil
	for _, r in records do
		if r.fixture <= REACH or not r.light.Parent then
			continue
		end
		local cands: { BasePart }
		if r.building then
			cands = glowsIn(r.building)
		else
			if not loose then
				loose = glowsIn(root)
			end
			cands = {}
			for _, g in loose :: { BasePart } do
				if (g.Position - r.pos).Magnitude < g.Size.Magnitude / 2 + 25 then
					table.insert(cands, g)
				end
			end
		end
		local best, bestP = 25, nil
		for _, g in cands do
			local d, q = closest(g, r.pos, best)
			if d < best then
				best, bestP = d, q
			end
		end
		if bestP then
			local away = r.pos - bestP
			local p = bestP + (if away.Magnitude > 0.01 then away.Unit * 0.4 else Vector3.zero)
			moveTo(r.light, p)
			r.pos = p
			r.fixture = 0.4
			r.light:SetAttribute("Fixture", 0.4)
			r.light:SetAttribute("Snapped", true)
			res.moved += 1
		else
			drop(r.light, backup, "no fixture")
			r.light = nil :: any
			res.dropped += 1
		end
		task.wait()
	end
	return res
end

export type Rules = {
	lampFolders: { string },
	rooms: { [string]: number }?,
	bigRooms: { [string]: boolean }?,
	sparse: { [string]: number }?,
	everySecond: { [string]: boolean }?,
	onePer: { [string]: boolean }?,
	nearLamp: { [string]: number }?,
}

local function grid2(): any
	return {}
end
local function gkey(p: Vector3, c: number): (number, number, number)
	return math.floor(p.X / c), math.floor(p.Y / c), math.floor(p.Z / c)
end
local function gadd(g: any, p: Vector3)
	local x, y, z = gkey(p, 16)
	local k = x .. "," .. y .. "," .. z
	g[k] = g[k] or {}
	table.insert(g[k], p)
end
local function gnear(g: any, p: Vector3, r: number): boolean
	local x, y, z = gkey(p, 16)
	local span = math.ceil(r / 16)
	for i = x - span, x + span do
		for j = y - span, y + span do
			for k = z - span, z + span do
				for _, q in g[i .. "," .. j .. "," .. k] or {} do
					if (q - p).Magnitude < r then
						return true
					end
				end
			end
		end
	end
	return false
end

-- the Moonmere budget: one light per real fixture. Rooms keep their best lamp(s), short enough to stay in the room;
-- door and wall lanterns beside a street lamp, every second crystal, extra bridge bulbs and glowing plants closer than
-- the spacing to another light go emissive only
function LightPass.budget(root: Instance, records: { Record }, rules: Rules, backup: Folder): { [string]: number }
	local kept = grid2()
	local lamps = grid2()
	local res = { before = 0, after = 0, rooms = 0 }
	for _, r in records do
		if r.light and r.light.Parent then
			res.before += 1
		end
	end
	local lampSet: { [Light]: boolean } = {}
	for _, fname in rules.lampFolders do
		local f = root:FindFirstChild(fname)
		for _, d in (if f then f:GetDescendants() else {}) do
			if d:IsA("PointLight") then
				lampSet[d] = true
				local p = LightPass.holderPos(d)
				gadd(lamps, p)
				gadd(kept, p)
			end
		end
	end
	local byBuilding: { [Model]: { Record } } = {}
	local order: { Model } = {}
	local loose: { Record } = {}
	for _, r in records do
		if not r.light or not r.light.Parent or lampSet[r.light] then
			continue
		end
		if r.building then
			if not byBuilding[r.building] then
				byBuilding[r.building] = {}
				table.insert(order, r.building)
			end
			table.insert(byBuilding[r.building], r)
		else
			table.insert(loose, r)
		end
	end
	local rooms = rules.rooms or {}
	local nearLamp = rules.nearLamp or {}
	local sparse = rules.sparse or {}
	local every = rules.everySecond or {}
	local onePer = rules.onePer or {}
	local flip: { [string]: boolean } = {}
	local n = 0
	for _, b in order do
		local list = byBuilding[b]
		local folder = b.Parent and b.Parent.Name or ""
		local inside, outside = {}, {}
		for _, r in list do
			table.insert(if r.inside then inside else outside, r)
		end
		-- rooms: the lowest lamp first, then the ones farthest from those already kept
		local want = rooms[b.Name] or rooms[folder] or 1
		local big = rules.bigRooms and rules.bigRooms[b.Name]
		table.sort(inside, function(a, c)
			return a.pos.Y < c.pos.Y
		end)
		local keepIn: { Record } = {}
		while #keepIn < want and #keepIn < #inside do
			local best, bestD = nil, -math.huge
			for _, r in inside do
				if table.find(keepIn, r) then
					continue
				end
				local d = if #keepIn == 0 then -r.pos.Y else math.huge
				for _, k in keepIn do
					d = math.min(d, (k.pos - r.pos).Magnitude)
				end
				if d > bestD then
					best, bestD = r, d
				end
			end
			if not best or (#keepIn > 0 and bestD < 10) then
				break
			end
			table.insert(keepIn, best)
		end
		for _, r in inside do
			if table.find(keepIn, r) then
				r.light.Range = if big then 16 else 12
				r.light.Brightness = 1.4
				r.light:SetAttribute("Inside", true)
				res.rooms += 1
			else
				drop(r.light, backup, "room duplicate")
			end
		end
		-- outside: door lanterns, facade lights, plants, crystals
		local lampReach = nearLamp[folder] or nearLamp[b.Name] or 0
		local gap = sparse[b.Name] or sparse[folder] or 5
		local keepOut = 0
		for _, r in outside do
			r.light:SetAttribute("Inside", false)
			local why: string? = nil
			if onePer[b.Name] or onePer[folder] then
				if keepOut >= 1 then
					why = "one per piece"
				end
			end
			if not why and (every[b.Name] or every[folder]) then
				local key = folder
				flip[key] = not flip[key]
				if not flip[key] then
					why = "every second"
				end
			end
			if not why and lampReach > 0 and gnear(lamps, r.pos, lampReach) then
				why = "beside street lamp"
			end
			if not why and gnear(kept, r.pos, gap) then
				why = "near another light"
			end
			if why then
				drop(r.light, backup, why)
			else
				gadd(kept, r.pos)
				keepOut += 1
			end
		end
		n += 1
		if n % 60 == 0 then
			task.wait()
		end
	end
	for _, r in loose do
		r.light:SetAttribute("Inside", false)
		if gnear(kept, r.pos, 3) then
			drop(r.light, backup, "duplicate")
		else
			gadd(kept, r.pos)
		end
	end
	for _, d in root:GetDescendants() do
		if d:IsA("PointLight") then
			res.after += 1
		end
	end
	return res
end

-- whole pass for one homeland root: audit, snap fixtureless lights onto their glow, trim the budget, re-audit
function LightPass.run(root: Instance, rules: Rules, backupName: string): string
	local backup = backupFolder(backupName)
	local recs = LightPass.audit(root)
	local before = LightPass.summary(recs)
	local snapped = LightPass.snap(root, recs, backup)
	local budget = LightPass.budget(root, recs, rules, backup)
	local after = LightPass.summary(LightPass.audit(root))
	return string.format("BEFORE %s\nSNAP moved %d dropped %d\nBUDGET %d -> %d (rooms %d)\nAFTER %s", before, snapped.moved, snapped.dropped, budget.before, budget.after, budget.rooms, after)
end

LightPass.REACH = REACH

return LightPass
