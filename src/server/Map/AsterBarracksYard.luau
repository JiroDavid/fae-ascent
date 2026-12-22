--!strict
-- Studio-only: dresses the Barracks Yard as a drill ground (AsterBarracksYardKit, art/aster_barracks_yard.py).
--   West: the sword drill, two practice dummies. East: the spell drill, two mana target posts and two archery butts.
--   Centre: a sparring ring with a sword and rune medallion. North edge: yard banners and weapon racks borrowed from
--   the Royal Barracks armoury (AsterHighSet.Props_BarracksWeapons), each its own copy.
-- The Barracks Lane mouth at the north-west corner and every lane between the pieces stays open. Every piece is its
-- own Model so it can be moved or deleted. Rerun safe: it rebuilds workspace.AsterBarracksYard.
local ServerStorage = game:GetService("ServerStorage")

local AsterBarracksYard = {}

local KIT_ID = 113010824099215
local TEAL = Color3.fromHex("4DAFB5")
local RING = Vector3.new(795, 0, -186)

type Place = { name: string, x: number, z: number, face: { number }? }

local function f(name: string, x: number, z: number, tx: number, tz: number): Place
	return { name = name, x = x, z = z, face = { tx, tz } }
end

local PLACES: { Place } = {
	f("Yard_Ring", RING.X, RING.Z, RING.X, RING.Z - 1),
	f("Yard_Dummy", 761, -201, 761, -186),
	f("Yard_Dummy", 773, -201, 773, -186),
	f("Yard_ManaPost", 815, -202, 815, -186),
	f("Yard_ManaPost", 825, -202, 825, -186),
	f("Yard_Butt", 833, -182, 790, -182),
	f("Yard_Butt", 833, -192, 790, -192),
	f("Yard_Banner", 781, -166, 781, -200),
	f("Yard_Banner", 809, -166, 809, -200),
}

-- armoury pieces copied out to the yard's north edge, facing the ring
local RACKS: { Place } = {
	f("SwordRack", 789, -166, 789, -200),
	f("PolearmStand", 796, -166, 796, -200),
	f("PracticeRack", 802, -166, 802, -200),
}

-- flat pieces wider than the yard's fall: tilted onto the ground plane, sampled at this radius
local TILT: { [string]: number } = { Yard_Ring = 7.6 }

local groundRay = RaycastParams.new()

local function groundAt(x: number, z: number): number?
	local r = workspace:Raycast(Vector3.new(x, 520, z), Vector3.new(0, -600, 0), groundRay)
	return r and r.Position.Y
end

-- the plane through the ground round x, z, raised until no sample stands above it
local function tilted(x: number, z: number, radius: number, yaw: number): CFrame
	local function g(px: number, pz: number): number
		return assert(groundAt(px, pz), "no ground under " .. px .. "," .. pz)
	end
	local sx = (g(x + radius, z) - g(x - radius, z)) / (2 * radius)
	local sz = (g(x, z + radius) - g(x, z - radius)) / (2 * radius)
	local y0 = (g(x + radius, z) + g(x - radius, z) + g(x, z + radius) + g(x, z - radius)) / 4
	local rise = -math.huge
	for i = 0, 15 do
		local t = i * math.pi / 8
		for _, r in { 0, radius * 0.5, radius } do
			local px, pz = x + r * math.cos(t), z + r * math.sin(t)
			rise = math.max(rise, g(px, pz) - (y0 + sx * (px - x) + sz * (pz - z)))
		end
	end
	local n = Vector3.new(-sx, 1, -sz).Unit
	local axis = Vector3.new(0, 1, 0):Cross(n)
	local turn = if axis.Magnitude > 1e-5
		then CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(n.Y, -1, 1)))
		else CFrame.identity
	return CFrame.new(x, y0 + rise - 0.05, z) * turn * CFrame.Angles(0, yaw, 0)
end

-- the lowest ground under the footprint, so the rolling yard never leaves a corner hanging
local function base(x: number, z: number, size: Vector3, yaw: number): number
	local c, s = math.cos(yaw), math.sin(yaw)
	local h = math.huge
	for _, o in { { 0, 0 }, { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
		local lx, lz = o[1] * size.X * 0.45, o[2] * size.Z * 0.45
		local y = groundAt(x + lx * c + lz * s, z - lx * s + lz * c)
		if y then
			h = math.min(h, y)
		end
	end
	assert(h < math.huge, "no ground under " .. x .. "," .. z)
	return h - 0.05
end

local function yawOf(pl: Place): number
	local face = pl.face :: { number }
	return math.atan2(-(face[1] - pl.x), -(face[2] - pl.z))
end

local function piece(kit: Instance, data: any, name: string, parent: Instance, at: CFrame)
	local src = kit:FindFirstChild(name, true) :: MeshPart?
	if not src then
		return
	end
	local part = src:Clone()
	for _, d in part:GetChildren() do
		d:Destroy()
	end
	part.Anchored = true
	part.CanTouch = false
	part.CFrame = at * CFrame.new(data[name] :: Vector3)
	if string.sub(name, -5) == "_Glow" then
		part.TextureID = ""
		part.Color = TEAL
		part.Material = Enum.Material.Neon
		part.CanCollide = false
		part.CanQuery = false
		part.CastShadow = false
	else
		-- arms, shields, prongs and the ring's open centre: the hull would wall them in
		part.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
	end
	part.Parent = parent
end

function AsterBarracksYard.build(): number
	local kit = ServerStorage:FindFirstChild("AsterBarracksYardKit")
	assert(kit, "insert asset " .. KIT_ID .. " into ServerStorage as AsterBarracksYardKit")
	local data = require(script.Parent:FindFirstChild("AsterBarracksYardData") :: ModuleScript) :: any

	local inc: { Instance } = { workspace.Terrain }
	for _, n in { "AsterIsle", "AsterFoundation", "AsterPaving", "AsterDenseGround" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(inc, m)
		end
	end
	groundRay.FilterType = Enum.RaycastFilterType.Include
	groundRay.FilterDescendantsInstances = inc

	local old = workspace:FindFirstChild("AsterBarracksYard")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Model")
	root.Name = "AsterBarracksYard"
	local count: { [string]: number } = {}
	local function named(n: string): string
		count[n] = (count[n] or 0) + 1
		return n .. "_" .. count[n]
	end

	for _, pl in PLACES do
		local src = kit:FindFirstChild(pl.name, true) :: MeshPart?
		assert(src, "kit piece missing: " .. pl.name)
		local yaw = yawOf(pl)
		local m = Instance.new("Model")
		m.Name = named(pl.name)
		local at = if TILT[pl.name]
			then tilted(pl.x, pl.z, TILT[pl.name], yaw)
			else CFrame.new(pl.x, base(pl.x, pl.z, src.Size, yaw), pl.z) * CFrame.Angles(0, yaw, 0)
		piece(kit, data, pl.name, m, at)
		piece(kit, data, pl.name .. "_Glow", m, at)
		m.Parent = root
	end

	-- the armoury props stand on their own pivots; each copy keeps its upright and turns to face the ring
	local armoury = workspace:FindFirstChild("AsterHighSet")
	local props = armoury and armoury:FindFirstChild("Props_BarracksWeapons")
	if props then
		for _, pl in RACKS do
			local src = props:FindFirstChild(pl.name) :: Model?
			if not src then
				continue
			end
			local m = src:Clone()
			m.Name = named("Yard_" .. pl.name)
			local cf, size = m:GetBoundingBox()
			local pivot = m:GetPivot()
			local lift = pivot.Position.Y - (cf.Position.Y - size.Y / 2)
			-- each armoury prop's front is its pivot's look; turn that front to the ring
			local look = pivot.LookVector
			local spin = CFrame.Angles(0, yawOf(pl) - math.atan2(-look.X, -look.Z), 0)
			local rot = spin * pivot.Rotation
			m:PivotTo(CFrame.new(pl.x, base(pl.x, pl.z, size, yawOf(pl)) + lift, pl.z) * rot)
			m.Parent = root
		end
	end

	root.Parent = workspace
	local parts = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		end
	end
	return parts
end

-- the yard's west half lay under a stud of terrain dirt with grass beneath: cut the terrain to just under the flags
-- and turn what is left there to Ground, so no grass blades grow up through the stone. Applied 2026-12-22 (backup
-- ServerStorage.HomelandOld.AsterBarracksYardTerrainV1). A voxel's surface stands at its bottom + 2 + 4 * occupancy.
function AsterBarracksYard.clearGround(): (number, number)
	local terrain = workspace.Terrain
	local flags = RaycastParams.new()
	flags.FilterType = Enum.RaycastFilterType.Include
	flags.FilterDescendantsInstances = { workspace:FindFirstChild("AsterPaving") :: Instance }
	local function flagAt(x: number, z: number): number?
		local r = workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -300, 0), flags)
		return if r and (r.Instance.Name == "SquareFlags" or r.Instance.Name == "SquareBorder")
			then r.Position.Y
			else nil
	end
	local reg = Region3.new(Vector3.new(736, 212, -212), Vector3.new(844, 244, -160)):ExpandToGrid(4)
	local mats, occ = terrain:ReadVoxels(reg, 4)
	local size = mats.Size
	local mn = reg.CFrame.Position - reg.Size / 2
	local lowered, regrounded = 0, 0
	for i = 1, size.X do
		local cx = mn.X + (i - 0.5) * 4
		for k = 1, size.Z do
			local cz = mn.Z + (k - 0.5) * 4
			if not flagAt(cx, cz) then
				continue
			end
			-- cut only where flags cover the column and a stud past it, so the yard's edge never opens
			local lo = math.huge
			for _, d in { { -3, -3 }, { 3, -3 }, { -3, 3 }, { 3, 3 }, { 0, 0 }, { -3, 0 }, { 3, 0 }, { 0, -3 }, { 0, 3 } } do
				local y = flagAt(cx + d[1], cz + d[2])
				if not y then
					lo = math.huge
					break
				end
				lo = math.min(lo, y)
			end
			for j = 1, size.Y do
				if lo < math.huge then
					local want = math.clamp((lo - 0.35 - (mn.Y + (j - 1) * 4) - 2) / 4, 0, 1)
					if occ[i][j][k] > want + 0.005 then
						occ[i][j][k] = want
						if want <= 0 then
							mats[i][j][k] = Enum.Material.Air
						end
						lowered += 1
					end
				end
				if mats[i][j][k] == Enum.Material.Grass or mats[i][j][k] == Enum.Material.LeafyGrass then
					mats[i][j][k] = Enum.Material.Ground
					regrounded += 1
				end
			end
		end
	end
	terrain:WriteVoxels(reg, 4, mats, occ)
	return lowered, regrounded
end

return AsterBarracksYard
