--!strict
-- Studio-only: a stone planter of clipped box hedge against the wall beside Aster's front doors, so the streets have
-- green at eye level the way Elderwood's lanes do. One planter per door, on whichever side has room; the doorway stays
-- 7 studs clear, nothing stands out in a street's carriageway, on a slope or against another piece. Each planter is
-- its own Model (a loose prop). require(AsterDoorPlants).build() rebuilds workspace.AsterDoorPlants; run it after
-- AsterPaving and AsterGarden.
local Garden = require(script.Parent.AsterGardenData) :: any
local Paving = require(script.Parent.AsterPavingData) :: any
local Trees = require(script.Parent.AsterTrees) :: any

local AsterDoorPlants = {}

-- art/city_palette.py: CITY_STONE_DARK trough and cap, CITY_TIMBER_DARK soil
local BODY = Color3.fromHex("B9AD97")
local CAP = Color3.fromHex("C3B7A1")
local SOIL = Color3.fromHex("523A28")
local LEN, DEPTH, HIGH = 4.2, 1.7, 1.2
local SIDE = 6.0
local OUT = 0.5
-- tried in turn when a base course stands proud of the wall at the first spot
local OUTS = { OUT, OUT + 0.4, OUT + 0.8, OUT + 1.2 }
local HEDGE = Vector3.new(0.42, 0.5, 0.38)
-- inner leaf layers are dropped: a hedge this small reads the same with the outer cards only
local DROP = { LeavesDeep = true, LeavesFine = true }

-- the long trough first, nudged further along the wall if the first spot is taken, then a square pot of clipped
-- topiary where only a narrow strip of wall is free
local TRIES = {
	{ len = LEN, depth = DEPTH, high = HIGH, side = SIDE, kind = "AHedge", scale = HEDGE },
	{ len = LEN, depth = DEPTH, high = HIGH, side = SIDE + 1.6, kind = "AHedge", scale = HEDGE },
	{ len = 1.9, depth = 1.9, high = 1.5, side = 5.0, kind = "ATopiary", scale = Vector3.new(0.3, 0.3, 0.3), pot = true },
	{ len = 1.9, depth = 1.9, high = 1.5, side = 6.4, kind = "ATopiary", scale = Vector3.new(0.3, 0.3, 0.3), pot = true },
}

type Seg = { a: Vector2, b: Vector2, half: number }

local function streetSegs(): { Seg }
	local out = {}
	for _, st in Paving.streets do
		local half = st.w / 2 - 2.5
		for i = 1, #st.pts - 1 do
			local p, q = st.pts[i], st.pts[i + 1]
			table.insert(out, { a = Vector2.new(p[1], p[2]), b = Vector2.new(q[1], q[2]), half = half })
		end
	end
	return out
end

local function inCarriageway(segs: { Seg }, p: Vector2): boolean
	for _, s in segs do
		local ab = s.b - s.a
		local len2 = ab:Dot(ab)
		local t = if len2 > 0 then math.clamp((p - s.a):Dot(ab) / len2, 0, 1) else 0
		if (s.a + ab * t - p).Magnitude < s.half then
			return true
		end
	end
	return false
end

local function nearDoor(p: Vector2, len: number, depth: number): boolean
	for _, d in Garden.doors do
		local dx, dz = p.X - d[1], p.Y - d[2]
		local along = dx * d[3] + dz * d[4]
		local side = math.abs(dz * d[3] - dx * d[4])
		if along > -14 and along < 6 + depth and side < 3.5 + len / 2 then
			return true
		end
	end
	return false
end

local function block(name: string, cf: CFrame, size: Vector3, colour: Color3, material: Enum.Material, parent: Instance)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.Material = material
	p.Color = colour
	p.Size = size
	p.CFrame = cf
	p.Parent = parent
	return p
end

function AsterDoorPlants.build(): { [string]: any }
	local old = workspace:FindFirstChild("AsterDoorPlants")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Model")
	root.Name = "AsterDoorPlants"
	local segs = streetSegs()
	local ground: { Instance } = { workspace.Terrain }
	for _, n in { "AsterPaving", "AsterFoundation", "AsterDenseGround", "AsterPlaza", "AsterIsle" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(ground, m)
		end
	end
	local skip: { Instance } = { root, workspace.CurrentCamera }
	for _, n in { "AsterGarden", "AsterBanners" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(skip, m)
		end
	end
	local downRays = RaycastParams.new()
	downRays.FilterType = Enum.RaycastFilterType.Exclude
	downRays.FilterDescendantsInstances = skip
	-- a wall is a building: kerbs, copings and floor edges are ground and never count
	local wallRays = RaycastParams.new()
	wallRays.FilterType = Enum.RaycastFilterType.Exclude
	wallRays.FilterDescendantsInstances = table.move(ground, 1, #ground, #skip + 1, table.clone(skip))
	-- trunks and hedges (their colliders) do block a planter; leaves never answer queries
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	overlap.FilterDescendantsInstances = table.move(ground, 1, #ground, 3, { root, workspace.CurrentCamera })
	local probe = Instance.new("Part")
	probe.Anchored = true
	probe.CanQuery = false
	probe.CanCollide = false
	probe.Transparency = 1
	probe.Parent = workspace.CurrentCamera
	local stats: { [string]: any } =
		{ doors = #Garden.doors, placed = 0, pots = 0, noGround = 0, blocked = 0, street = 0, door = 0, crowd = 0 }
	for _, d in Garden.doors do
		local face = Vector3.new(d[3], 0, d[4]).Unit
		local lat = Vector3.new(-face.Z, 0, face.X)
		local top = workspace:Raycast(Vector3.new(d[1], 520, d[2]) + face * 3, Vector3.new(0, -600, 0), downRays)
		if not top then
			stats.noGround += 1
			continue
		end
		local placed = false
		for _, try in TRIES do
		if placed then
			break
		end
		local len, depth, high, side = try.len, try.depth, try.high, try.side
		probe.Size = Vector3.new(len + 0.2, 3.4, depth + 0.2)
		for _, sgn in { 1, -1 } do
			-- the wall beside the door, found from outside (a ray through the doorway meets the furniture), at knee
			-- height so a plinth or base course is the face the planter stands off
			local from = top.Position + Vector3.new(0, 0.9, 0) + face * 8 + lat * (side * sgn)
			local wall = workspace:Raycast(from, -face * 24, wallRays)
			if not wall or wall.Normal:Dot(face) < 0.85 then
				continue
			end
			-- a plinth or base course below knee height can stand proud of the wall: step the planter out from it
			local frame: CFrame? = nil
			for _, out in OUTS do
				local c = wall.Position - Vector3.new(0, 0.9, 0) + face * (out + depth / 2)
				local c2 = Vector2.new(c.X, c.Z)
				if inCarriageway(segs, c2) then
					stats.street += 1
					break
				end
				if nearDoor(c2, len, depth) then
					stats.door += 1
					break
				end
				local g = workspace:Raycast(Vector3.new(c.X, c.Y + 4, c.Z), Vector3.new(0, -10, 0), downRays)
				if not g or g.Normal.Y < 0.96 or math.abs(g.Position.Y - top.Position.Y) > 1.2 then
					break
				end
				local f = CFrame.fromMatrix(Vector3.new(c.X, g.Position.Y, c.Z), lat, Vector3.yAxis)
				-- exact shapes, not bounding boxes: a building's box reaches well past its walls
				probe.CFrame = f * CFrame.new(0, 1.9, 0)
				if #workspace:GetPartsInPart(probe, overlap) == 0 then
					frame = f
					break
				end
				stats.crowd += 1
			end
			if not frame then
				continue
			end
			local m = Instance.new("Model")
			m.Name = if try.pot then "DoorPot" else "DoorPlanter"
			local body = block(
				"Trough",
				frame * CFrame.new(0, high / 2 - 0.05, 0),
				Vector3.new(len, high, depth),
				BODY,
				Enum.Material.Sandstone,
				m
			)
			local cap = block(
				"Cap",
				frame * CFrame.new(0, high - 0.05, 0),
				Vector3.new(len + 0.3, 0.22, depth + 0.3),
				CAP,
				Enum.Material.Sandstone,
				m
			)
			cap.CanCollide = false
			local soil = block(
				"Soil",
				frame * CFrame.new(0, high + 0.07, 0),
				Vector3.new(len - 0.3, 0.06, depth - 0.3),
				SOIL,
				Enum.Material.Ground,
				m
			)
			soil.CanCollide = false
			soil.CanQuery = false
			soil.CastShadow = false
			local hedge = Trees.place(
				try.kind,
				frame * CFrame.new(0, high - 0.1, 0),
				try.scale,
				nil,
				false
			)
			for _, p in hedge:GetChildren() do
				if DROP[p.Name] then
					p:Destroy()
				else
					p.Parent = m
				end
			end
			hedge:Destroy()
			m.PrimaryPart = body
			m.Parent = root
			stats.placed += 1
			if try.pot then
				stats.pots += 1
			end
			placed = true
			break
		end
		end
		if not placed then
			stats.blocked += 1
		end
	end
	probe:Destroy()
	root.Parent = workspace
	local parts = 0
	for _, p in root:GetDescendants() do
		if p:IsA("BasePart") then
			parts += 1
		end
	end
	stats.parts = parts
	return stats
end

return AsterDoorPlants
