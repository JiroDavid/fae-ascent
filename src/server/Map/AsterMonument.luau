--!strict
-- Studio-only: the sword x magic set pieces of Aster, from the AsterMonumentKit upload (art/aster_monument.py) and the
-- two carved gate statues (AsterStatueKit, Roblox Cube generations).
--   Gate Green, the sunken lawn below the Main Gate terrace steps: the Oath Blade monument on its stepped dais, four
--   crystal lamps and a plaque, a flagged forecourt joining it to the steps, and the knight and sorceress statues on
--   carved plinths either side of the steps' foot.
--   Castle Lawn: an arcane circle with rune inlays, a crowned obelisk under a floating crystal and four stone benches.
-- Garden pieces in the way move to ServerStorage.HomelandOld.AsterSetPiecesGardenV<n>. Rerun safe: it rebuilds its
-- own model and reads the moved garden pieces from nowhere else.
local ServerStorage = game:GetService("ServerStorage")

local Data = require(script.Parent.MonumentData) :: any

local AsterMonument = {}

local KIT_ID = 86008662057533
local TEAL = Color3.fromHex("4DAFB5")
-- AsterGarden's kerb cobble, the same stone as the street edges
local FLAG_SLOT = 54
-- the kit is modelled at human scale; the gate monument stands larger so it holds the sunken lawn
local MONUMENT_SCALE = 1.3
local LAWN_SLOT = 52
local CIRCLE_SCALE = 1.25
local PARK_BOX = { -887, -191, -821, -125 }

local GATE_GREEN = Vector3.new(-903.6, 0, -158)
local STEPS_FOOT_Z = -190.1
local STEPS_X0, STEPS_X1 = -911.6, -895.6
local PLINTHS = {
	{ name = "Gate_PlinthA", statue = "StatueKnight", x = -920.6 },
	{ name = "Gate_PlinthB", statue = "StatueMage", x = -886.6 },
}
local PLINTH_Z = -197
local CASTLE_LAWN = Vector3.new(674, 0, 118)

local STRUCTURAL = {
	Monument_Steps = true,
	Monument_Dais = true,
	Monument_Plaque = true,
	Gate_PlinthA = true,
	Gate_PlinthB = true,
	Circle_Floor = true,
	Circle_Obelisk = true,
	Monument_Blade = true,
}

-- art/out/ids_surface.json: the SetPieces surface kit with the steel blade (97294994371081 is superseded)
local SETPIECES_SURFACE_ID = 111549278987611

local groundRay = RaycastParams.new()
local function setupRays()
	local inc: { Instance } = { workspace.Terrain }
	for _, n in { "AsterIsle", "AsterFoundation" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(inc, m)
		end
	end
	groundRay.FilterType = Enum.RaycastFilterType.Include
	groundRay.FilterDescendantsInstances = inc
end

local function groundAt(x: number, z: number): number?
	local r = workspace:Raycast(Vector3.new(x, 520, z), Vector3.new(0, -600, 0), groundRay)
	return if r then r.Position.Y else nil
end

-- a level for a footprint: high enough that little ground shows through, low enough that nothing floats
local function level(c: Vector3, radius: number): number
	local hs = {}
	for a = 0, 11 do
		for _, r in { radius * 0.35, radius * 0.7, radius } do
			local h = groundAt(c.X + math.cos(a * math.pi / 6) * r, c.Z + math.sin(a * math.pi / 6) * r)
			if h then
				table.insert(hs, h)
			end
		end
	end
	local h0 = groundAt(c.X, c.Z)
	if h0 then
		table.insert(hs, h0)
	end
	table.sort(hs)
	return hs[math.max(1, math.floor(#hs * 0.6))]
end

local function kit(): Instance
	local k = ServerStorage:FindFirstChild("AsterMonumentKit")
	assert(k, "insert asset " .. KIT_ID .. " into ServerStorage as AsterMonumentKit first")
	return k
end

local function piece(name: string, parent: Instance, at: CFrame, scale: number?): MeshPart
	local src = kit():FindFirstChild(name, true) :: MeshPart
	assert(src, "kit piece missing: " .. name)
	local p = src:Clone()
	for _, d in p:GetChildren() do
		d:Destroy()
	end
	p.Anchored = true
	p.CanTouch = false
	local k = scale or 1
	local off = Data[name] :: Vector3
	p.Size = src.Size * k
	p.CFrame = at * CFrame.new(off * k)
	if string.sub(name, -5) == "_Glow" then
		p.TextureID = ""
		p.Material = Enum.Material.Neon
		p.Color = TEAL
		p.CanCollide = false
		p.CanQuery = false
		p.CastShadow = false
	elseif STRUCTURAL[name] then
		p.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
		-- a cleared texture loses the hilt and banner colours, so the blade keeps it and only gains a metal sheen
		if name == "Monument_Blade" then
			p.Material = Enum.Material.Metal
		end
	else
		p.CollisionFidelity = Enum.CollisionFidelity.Hull
	end
	p.Parent = parent
	return p
end

local function group(name: string, parent: Instance): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

local function backupFolder(): Folder
	local old = ServerStorage:FindFirstChild("HomelandOld") or Instance.new("Folder")
	old.Name = "HomelandOld"
	old.Parent = ServerStorage
	local n = 1
	while old:FindFirstChild("AsterSetPiecesGardenV" .. n) do
		n += 1
	end
	local f = Instance.new("Folder")
	f.Name = "AsterSetPiecesGardenV" .. n
	f.Parent = old
	return f
end

-- garden and street dressing standing inside a footprint moves to the backup
local function clear(c: Vector3, radius: number, into: Folder, box: { number }?): number
	local roots = {}
	for _, n in { "AsterGarden", "AsterGreen", "AsterDenseGreen" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(roots, m)
		end
	end
	local moved = 0
	for _, root in roots do
		local items = {}
		for _, child in root:GetChildren() do
			if child:IsA("Folder") then
				for _, g in child:GetChildren() do
					table.insert(items, g)
				end
			else
				table.insert(items, child)
			end
		end
		for _, item in items do
			local p: Vector3
			if item:IsA("Model") then
				p = item:GetPivot().Position
			elseif item:IsA("BasePart") then
				p = item.Position
			else
				continue
			end
			local inside = math.sqrt((p.X - c.X) ^ 2 + (p.Z - c.Z) ^ 2) < radius
			if box then
				inside = inside or (p.X > box[1] and p.X < box[3] and p.Z > box[2] and p.Z < box[4])
			end
			if inside then
				local tag = Instance.new("ObjectValue")
				tag.Name = "From"
				tag.Value = item.Parent
				tag.Parent = item
				item.Parent = into
				moved += 1
			end
		end
	end
	return moved
end

-- terrain flagstones, level at h, in a disc and an optional box; anything above is cut away, hollows filled
local function pave(c: Vector3, radius: number, h: number, box: { number }?)
	local t = workspace.Terrain
	local x0, z0, x1, z1 = c.X - radius, c.Z - radius, c.X + radius, c.Z + radius
	if box then
		x0, z0, x1, z1 = math.min(x0, box[1]), math.min(z0, box[2]), math.max(x1, box[3]), math.max(z1, box[4])
	end
	local region = Region3.new(
		Vector3.new(math.floor(x0 / 4) * 4, math.floor((h - 16) / 4) * 4, math.floor(z0 / 4) * 4),
		Vector3.new(math.ceil(x1 / 4) * 4, math.ceil((h + 24) / 4) * 4, math.ceil(z1 / 4) * 4)
	)
	local v = t:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" }) :: any
	local mi, occ = v.SolidMaterialIndex, v.SolidOccupancy
	local lo = region.CFrame.Position - region.Size / 2
	-- a voxel's surface renders half a voxel above its occupancy level
	local top = h - 2
	for x = 1, v.Size.X do
		for z = 1, v.Size.Z do
			local cx, cz = lo.X + (x - 0.5) * 4, lo.Z + (z - 0.5) * 4
			local inside = math.sqrt((cx - c.X) ^ 2 + (cz - c.Z) ^ 2) <= radius
			if box then
				inside = inside or (cx >= box[1] and cx <= box[3] and cz >= box[2] and cz <= box[4])
			end
			if not inside then
				continue
			end
			for y = 1, v.Size.Y do
				local vy = lo.Y + (y - 1) * 4
				if vy >= top then
					mi[x][y][z] = 0
					occ[x][y][z] = 0
				elseif vy + 4 <= top then
					mi[x][y][z] = FLAG_SLOT
					occ[x][y][z] = 1
				else
					mi[x][y][z] = FLAG_SLOT
					occ[x][y][z] = math.max(0.15, (top - vy) / 4)
				end
			end
		end
	end
	t:WriteVoxelChannels(region, 4, { SolidMaterialIndex = mi, SolidOccupancy = occ })
end

-- lawn laid back over ground a removed park had painted as walks and beds: it follows the isle and floor meshes
-- under it, a little clear of them, and leaves the paved disc and box alone
local function turf(box: { number }, keepC: Vector3, keepR: number, keepBox: { number })
	local t = workspace.Terrain
	local solid = RaycastParams.new()
	solid.FilterType = Enum.RaycastFilterType.Include
	local inc: { Instance } = {}
	for _, n in { "AsterIsle", "AsterFoundation" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(inc, m)
		end
	end
	solid.FilterDescendantsInstances = inc
	local x0, z0 = math.floor(box[1] / 4) * 4, math.floor(box[2] / 4) * 4
	local x1, z1 = math.ceil(box[3] / 4) * 4, math.ceil(box[4] / 4) * 4
	local tops: { [number]: number } = {}
	local lo, hi = math.huge, -math.huge
	for x = x0, x1 - 4, 4 do
		for z = z0, z1 - 4, 4 do
			local cx, cz = x + 2, z + 2
			local inKeep = math.sqrt((cx - keepC.X) ^ 2 + (cz - keepC.Z) ^ 2) <= keepR + 2
				or (cx >= keepBox[1] - 2 and cx <= keepBox[3] + 2 and cz >= keepBox[2] - 2 and cz <= keepBox[4] + 2)
			if inKeep then
				continue
			end
			local top = -math.huge
			for _, o in { { 0, 0 }, { 1.8, 1.8 }, { -1.8, 1.8 }, { 1.8, -1.8 }, { -1.8, -1.8 } } do
				local r = workspace:Raycast(Vector3.new(cx + o[1], 520, cz + o[2]), Vector3.new(0, -600, 0), solid)
				if r then
					top = math.max(top, r.Position.Y)
				end
			end
			if top > -math.huge then
				tops[x * 100000 + z] = top + 0.6
				lo, hi = math.min(lo, top), math.max(hi, top)
			end
		end
	end
	if lo == math.huge then
		return
	end
	local y0, y1 = math.floor((lo - 16) / 4) * 4, math.ceil((hi + 24) / 4) * 4
	local region = Region3.new(Vector3.new(x0, y0, z0), Vector3.new(x1, y1, z1))
	local v = t:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" }) :: any
	local mi, occ = v.SolidMaterialIndex, v.SolidOccupancy
	for xi = 1, v.Size.X do
		for zi = 1, v.Size.Z do
			local h = tops[(x0 + (xi - 1) * 4) * 100000 + z0 + (zi - 1) * 4]
			if not h then
				continue
			end
			local top = h - 2
			for yi = 1, v.Size.Y do
				local vy = y0 + (yi - 1) * 4
				if vy >= top then
					mi[xi][yi][zi] = 0
					occ[xi][yi][zi] = 0
				elseif vy + 4 <= top then
					mi[xi][yi][zi] = LAWN_SLOT
					occ[xi][yi][zi] = 1
				else
					mi[xi][yi][zi] = LAWN_SLOT
					occ[xi][yi][zi] = math.max(0.15, (top - vy) / 4)
				end
			end
		end
	end
	t:WriteVoxelChannels(region, 4, { SolidMaterialIndex = mi, SolidOccupancy = occ })
end

local function plaque(p: BasePart)
	local gui = Instance.new("SurfaceGui")
	gui.Name = "Inscription"
	gui.Face = Enum.NormalId.Top
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 60
	gui.LightInfluence = 1
	gui.MaxDistance = 60
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(0.78, 0.6)
	label.Position = UDim2.fromScale(0.11, 0.2)
	label.Font = Enum.Font.Fantasy
	label.TextScaled = true
	label.TextColor3 = Color3.fromHex("2C2216")
	label.Text =
		"THE OATH BLADE\nHere the first sword was set in stone and the first spell was spoken.\nAster stands where both were sworn."
	label.Parent = gui
	gui.Parent = p
end

-- a template from the garden pieces this build moved aside (the garden's own trees and flowers, not new designs)
local function template(name: string): Instance?
	local old = ServerStorage:FindFirstChild("HomelandOld")
	if not old then
		return nil
	end
	for _, f in old:GetChildren() do
		if string.sub(f.Name, 1, 21) == "AsterSetPiecesGardenV" then
			local t = f:FindFirstChild(name)
			if t then
				return t
			end
		end
	end
	return nil
end

local function clearSpot(at: Vector3, r: number, skip: { Instance }): boolean
	local o = OverlapParams.new()
	o.FilterType = Enum.RaycastFilterType.Exclude
	o.FilterDescendantsInstances = skip
	for _, p in workspace:GetPartBoundsInRadius(at + Vector3.new(0, 4, 0), r, o) do
		if p.CanCollide and p.Transparency < 1 then
			return false
		end
	end
	return true
end

local function settle(m: Instance, x: number, z: number, parent: Instance, yaw: number): boolean
	local h = groundAt(x, z)
	if not h then
		return false
	end
	local c = m:Clone()
	local tag = c:FindFirstChild("From")
	if tag then
		tag:Destroy()
	end
	if c:IsA("Model") then
		local pivot = c:GetPivot()
		local lowest = math.huge
		for _, d in c:GetDescendants() do
			if d:IsA("BasePart") then
				lowest = math.min(lowest, d.Position.Y - d.Size.Y / 2)
			end
		end
		local sink = pivot.Position.Y - lowest
		c:PivotTo(CFrame.new(x, h + sink - 0.3, z) * CFrame.Angles(0, yaw, 0))
	end
	-- leaf texture on flower stems and leaves, as in the garden's beds, so they do not read as flat plastic
	for _, d in c:GetDescendants() do
		if d:IsA("BasePart") and d.Name == "Green" and d.Material == Enum.Material.SmoothPlastic then
			d.Material = Enum.Material.LeafyGrass
		end
	end
	c.Parent = parent
	return true
end

-- the forecourt's frame: benches facing the blade, a ring of the garden's oaks and flower beds between them
local function dress(gate: Instance, base: CFrame, root: Instance)
	local skip: { Instance } = { workspace.Terrain, root }
	for _, n in { "AsterGarden", "AsterIsle", "AsterFoundation", "AsterGreen", "AsterUnity" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(skip, m)
		end
	end
	local frame = group("Frame", gate)
	local c = base.Position
	for k = 1, 4 do
		-- bench 4 slides 30 deg round the ring so it clears the barracks yard gate (door 26)
		local a = math.rad(45 + (k - 1) * 90 + (if k == 4 then 30 else 0))
		local pos = Vector3.new(c.X + math.sin(a) * 23.5, c.Y, c.Z - math.cos(a) * 23.5)
		local at = CFrame.lookAt(pos, Vector3.new(c.X, c.Y, c.Z))
		local b = group("Bench_" .. k, frame)
		piece("Circle_Bench_" .. k, b, at)
		local seat = Instance.new("Seat")
		seat.Name = "Seat"
		seat.Anchored = true
		seat.CanTouch = false
		seat.Transparency = 1
		seat.Size = Vector3.new(6, 0.4, 1.8)
		seat.CFrame = at * CFrame.new(0, 1.8, 0.2)
		seat.Parent = b
	end
	local ok, Trees = pcall(require, script.Parent.AsterTrees)
	local oak = if ok then (Trees :: any).place("AParkOakB", CFrame.new(), 0.7) else template("TreeOakB")
	local bloom = template("FloraClumpA")
	local row = template("FloraRow") or bloom
	local trees, beds = 0, 0
	for k = 0, 9 do
		local a = math.rad(18 + k * 36)
		local x, z = c.X + math.sin(a) * 34, c.Z - math.cos(a) * 34
		-- oaks only behind the blade, seen from the gate as its backdrop; the steps side and the flanks stay open
		local deg = math.deg(a)
		if
			oak
			and deg > 110
			and deg < 250
			and clearSpot(Vector3.new(x, c.Y, z), 5, skip)
			and settle(oak, x, z, frame, a)
		then
			trees += 1
		end
		local b = math.rad(36 + k * 36)
		local bx, bz = c.X + math.sin(b) * 29, c.Z - math.cos(b) * 29
		if math.abs(math.deg(b) - 360) % 360 < 30 or math.abs(math.deg(b)) < 30 then
			continue
		end
		if bloom and clearSpot(Vector3.new(bx, c.Y, bz), 3, skip) then
			for j = -1, 1 do
				local t = if j == 0 then bloom else row
				local q = b + math.rad(j * 4)
				if t and settle(t, c.X + math.sin(q) * 29, c.Z - math.cos(q) * 29, frame, q) then
					beds += 1
				end
			end
		end
	end
	return trees, beds
end

local function statue(name: string, parent: Instance, top: CFrame)
	-- kit 2 (art/aster_statues.py, asset 140486867000483): bronze body plus gilded accents, pivot at the base bottom
	local kit2 = ServerStorage:FindFirstChild("AsterStatueKit2")
	local m2 = kit2 and kit2:FindFirstChild(name)
	if m2 and m2:IsA("Model") then
		local c = m2:Clone()
		c:PivotTo(top)
		for _, p in c:GetChildren() do
			p.Parent = parent
		end
		c:Destroy()
		return
	end
	local src = ServerStorage:FindFirstChild("AsterStatueKit")
	local m = src and src:FindFirstChild(name)
	if not m then
		return
	end
	local s = (m:FindFirstChildWhichIsA("MeshPart", true) :: MeshPart):Clone()
	s.Name = name
	s.Anchored = true
	s.CanTouch = false
	s.CollisionFidelity = Enum.CollisionFidelity.Hull
	-- the Cube texture holds the armour and robe detail; metal gives it the sheen plain plastic lacked
	s.Material = Enum.Material.Metal
	s.CFrame = top * CFrame.new(0, s.Size.Y / 2, 0)
	s.Parent = parent
end

function AsterMonument.build(): { [string]: number }
	setupRays()
	local old = workspace:FindFirstChild("AsterSetPieces")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Model")
	root.Name = "AsterSetPieces"
	local backup = backupFolder()
	local counts: { [string]: number } = {}

	-- Gate Green
	local gate = group("GateGreen", root)
	local S = MONUMENT_SCALE
	local hG = level(GATE_GREEN, 15 * S)
	local forecourt = { STEPS_X0 - 14, STEPS_FOOT_Z - 2, STEPS_X1 + 14, GATE_GREEN.Z - 18 * S }
	counts.gateCleared = clear(GATE_GREEN, 21 * S, backup, forecourt)
		-- the park green that straddled the bank beside it would be cut in half by the monument: it goes whole
		+ clear(GATE_GREEN, 0, backup, PARK_BOX)
	turf(PARK_BOX, GATE_GREEN, 20 * S, forecourt)
	pave(GATE_GREEN, 20 * S, hG, forecourt)
	local base = CFrame.new(GATE_GREEN.X, hG, GATE_GREEN.Z)
	local mon = group("OathBlade", gate)
	piece("Monument_Steps", mon, base, S)
	piece("Monument_Dais", mon, base, S)
	for _, n in { "Monument_Blade", "Monument_Blade_Glow", "Monument_Rings_Glow", "Monument_RingFrame" } do
		piece(n, mon, base * CFrame.new(0, 3 * S, 0), S)
	end
	plaque(piece("Monument_Plaque", mon, base * CFrame.new(0, 3 * S, -8.2 * S), S))
	for k, o in { { 8, 8 }, { -8, 8 }, { -8, -8 }, { 8, -8 } } do
		local lamp = group("Lamp_" .. k, mon)
		local at = base * CFrame.new(o[1] * S, 2 * S, o[2] * S)
		piece("Monument_Lamp_" .. k, lamp, at, S)
		piece("Monument_Lamp_" .. k .. "_Glow", lamp, at, S)
	end
	-- statues face each other across the steps, turned a little towards the city, so arrivals coming down from the
	-- gate and people at the blade both see them side on rather than from behind
	for _, pl in PLINTHS do
		local h = level(Vector3.new(pl.x, 0, PLINTH_Z), 4.5)
		local g = group(pl.name, gate)
		local inward = if pl.x < STEPS_X0 then 1 else -1
		local pos = Vector3.new(pl.x, h - 0.2, PLINTH_Z)
		local at = CFrame.lookAt(pos, pos + Vector3.new(0.866 * inward, 0, 0.5))
		piece(pl.name, g, at)
		piece(pl.name .. "_Glow", g, at)
		statue(pl.statue, g, at * CFrame.new(0, 6.8, 0))
	end

	counts.trees, counts.blooms = dress(gate, base, root)

	-- Castle Lawn
	local lawn = group("ArcaneCircle", root)
	local C = CIRCLE_SCALE
	local hC = level(CASTLE_LAWN, 20 * C)
	counts.castleCleared = clear(CASTLE_LAWN, 24 * C, backup)
	pave(CASTLE_LAWN, 21 * C, hC - 0.3)
	local cbase = CFrame.new(CASTLE_LAWN.X, hC - 0.1, CASTLE_LAWN.Z)
	for _, n in { "Circle_Floor", "Circle_Runes_Glow", "Circle_Obelisk", "Circle_Obelisk_Glow" } do
		piece(n, lawn, cbase, C)
	end
	for k = 1, 4 do
		local a = math.rad(45 + (k - 1) * 90)
		local pos = cbase * CFrame.new(math.sin(a) * 17.2 * C, 0.6 * C, -math.cos(a) * 17.2 * C)
		local at = CFrame.lookAt(pos.Position, cbase.Position + Vector3.new(0, 0.6 * C, 0))
		local b = group("Bench_" .. k, lawn)
		piece("Circle_Bench_" .. k, b, at, C)
		local seat = Instance.new("Seat")
		seat.Name = "Seat"
		seat.Anchored = true
		seat.CanTouch = false
		seat.Transparency = 1
		seat.Size = Vector3.new(6 * C, 0.4, 1.8 * C)
		seat.CFrame = at * CFrame.new(0, 1.8 * C, 0.2 * C)
		seat.Parent = b
	end

	root.Parent = workspace
	if #backup:GetChildren() == 0 then
		backup:Destroy()
	end
	-- the kit pieces come in with the flat atlas; the surfaces pass (stone, steel blade, metal) goes back on
	local Surface = require(script.Parent.AsterSurface) :: any
	local data = require(script.Parent.AsterSurfaceData.SetPieces) :: any
	counts.surface = Surface.apply("AsterSetPieces", data, SETPIECES_SURFACE_ID) :: any
	local parts = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		end
	end
	counts.parts = parts
	counts.gateLevel = hG
	counts.castleLevel = hC
	return counts
end

return AsterMonument
