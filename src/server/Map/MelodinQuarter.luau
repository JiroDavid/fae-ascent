--!strict
-- The Melodin quarter: the music folk's corner of Elderwood, from the three WillowWalk terraces down the lake bank
-- to a lakeside stage. Pink lives only here: blossoming trees, pink 3D flowers, rose and cream cloth, gold lanterns.
-- Pink is full within CORE studs of the quarter's spine and fades to Elderwood green over FADE studs, so there is
-- no hard edge. ElderVibeBuild.build() runs it; run(root, ElderVibeBuild, { prepare = true }) dresses a built place.
-- Everything it adds sits in ElderVibe.MelodinQuarter or carries a Melodin attribute, so clear() undoes it.
local ServerStorage = game:GetService("ServerStorage")

local Flora = require(script.Parent.Flora) :: any

local MelodinQuarter = {}

local SPINE = { Vector2.new(-5104, 222), Vector2.new(-5086, 280), Vector2.new(-5056, 316), Vector2.new(-5040, 350) }
local CORE, FADE = 30, 28
local LO, HI = Vector2.new(-5200, 160), Vector2.new(-4960, 420)

local STAGE = Vector3.new(-5068, 43.4, 326)
local STAGE_R = 9.5
local GARDEN = Vector2.new(-5022, 314)

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local ROSE = rgb(212, 104, 142)
local BLUSH = rgb(240, 168, 190)
local CREAM = rgb(250, 228, 218)
local GOLD = rgb(230, 190, 98)
local BRASS = rgb(196, 156, 84)
local LANTERN = rgb(255, 190, 118)
local PLANK = rgb(192, 146, 98)
local TIMBER = rgb(116, 82, 56)
local ASHLAR = rgb(214, 204, 180)
local PENNANTS = { ROSE, CREAM, BLUSH, GOLD, BLUSH, CREAM }

-- a blossoming crown: the leaf cards go a deep bronze-green under the flowers, as a cherry's young leaves do
local LEAF_TINT: { [string]: Color3 } = {
	Leaves = rgb(214, 150, 128),
	LeavesGold = rgb(236, 172, 142),
	LeavesDeep = rgb(150, 96, 88),
	LeavesFine = rgb(214, 150, 128),
}
local PETALS = { rgb(232, 120, 160), rgb(242, 148, 180), rgb(222, 98, 142), rgb(246, 170, 196) }
local TIP = rgb(250, 180, 202)

local GROUND_PICK = { { "FlRose", 4 }, { "FlClumpA", 3 }, { "FlClumpB", 3 }, { "FlBuds", 2 }, { "FlLily", 1 }, { "FlGlow", 1 } }
local HERO = { FlLily = true, FlGlow = true, FlRose = true }

local terrainOnly = RaycastParams.new()
terrainOnly.FilterType = Enum.RaycastFilterType.Include
terrainOnly.FilterDescendantsInstances = { workspace.Terrain }

local stats = { trees = 0, clusters = 0, flora = 0, recoloured = 0, props = 0, seats = 0 }

-- ---------------------------------------------------------------- helpers

local function hash01(p: Vector3, salt: number): number
	local x = math.sin(p.X * 12.9898 + p.Z * 78.233 + p.Y * 3.17 + salt * 1.618) * 43758.5453
	return x - math.floor(x)
end

local function distToSpine(x: number, z: number): number
	local p = Vector2.new(x, z)
	local best = math.huge
	for i = 1, #SPINE - 1 do
		local a, b = SPINE[i], SPINE[i + 1]
		local ab = b - a
		local t = math.clamp((p - a):Dot(ab) / ab:Dot(ab), 0, 1)
		best = math.min(best, (a + ab * t - p).Magnitude)
	end
	return best
end

-- 1 in the heart of the quarter, 0 outside it; smoothstep through the fade so the edge is soft
function MelodinQuarter.weight(p: Vector3): number
	local d = distToSpine(p.X, p.Z)
	local t = math.clamp((CORE + FADE - d) / FADE, 0, 1)
	return t * t * (3 - 2 * t)
end
local weight = MelodinQuarter.weight

local function groundAt(x: number, z: number): RaycastResult?
	return workspace:Raycast(Vector3.new(x, 200, z), Vector3.new(0, -260, 0), terrainOnly)
end

local function groundY(x: number, z: number): number
	local hit = groundAt(x, z)
	return if hit then hit.Position.Y else 40
end

local function remember(part: Instance, colour: Color3)
	if part:GetAttribute("MelodinOrig") == nil then
		part:SetAttribute("MelodinOrig", colour)
	end
end

local function block(parent: Instance, name: string, size: Vector3, cf: CFrame, colour: Color3, material: Enum.Material?, variant: string?, solid: boolean?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = solid == true
	p.CanTouch = false
	p.CanQuery = solid == true
	p.Size = size
	p.CFrame = cf
	p.Color = colour
	p.Material = material or Enum.Material.SmoothPlastic
	if variant then
		p.MaterialVariant = variant
	end
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if not solid then
		p.CastShadow = size.Magnitude > 3
	end
	p.Parent = parent
	stats.props += 1
	return p
end

local function cylinder(parent: Instance, name: string, length: number, dia: number, from: Vector3, to: Vector3, colour: Color3, material: Enum.Material?, variant: string?, solid: boolean?): Part
	local mid = (from + to) / 2
	local dir = to - from
	local cf = CFrame.lookAt(mid, mid + dir) * CFrame.Angles(0, math.pi / 2, 0)
	local p = block(parent, name, Vector3.new(if length > 0 then length else dir.Magnitude, dia, dia), cf, colour, material, variant, solid)
	p.Shape = Enum.PartType.Cylinder
	return p
end

local function ball(parent: Instance, name: string, dia: number, at: Vector3, colour: Color3, material: Enum.Material?): Part
	local p = block(parent, name, Vector3.one * dia, CFrame.new(at), colour, material)
	p.Shape = Enum.PartType.Ball
	return p
end

local function ellipsoid(parent: Instance, name: string, size: Vector3, cf: CFrame, colour: Color3, material: Enum.Material?): Part
	local p = block(parent, name, size, cf, colour, material)
	local m = Instance.new("SpecialMesh")
	m.MeshType = Enum.MeshType.Sphere
	m.Parent = p
	return p
end

local function folder(parent: Instance, name: string): Folder
	local f = parent:FindFirstChild(name)
	if f and f:IsA("Folder") then
		return f
	end
	local n = Instance.new("Folder")
	n.Name = name
	n.Parent = parent
	return n
end

-- kit pieces arrive with their PointLights; the quarter adds no lights of its own, so they come out
local function unlit(model: Instance)
	for _, d in model:GetDescendants() do
		if d:IsA("PointLight") or d:IsA("SpotLight") then
			local holder = d.Parent
			d:Destroy()
			if holder and holder:IsA("Attachment") and #holder:GetChildren() == 0 then
				holder:Destroy()
			end
		end
	end
end

local function pick(rng: Random, list: { { any } }): string
	local total = 0
	for _, c in list do
		total += c[2]
	end
	local roll = rng:NextNumber() * total
	for _, c in list do
		roll -= c[2]
		if roll <= 0 then
			return c[1]
		end
	end
	return list[1][1]
end

local function upright(up: Vector3, yaw: number, at: Vector3): CFrame
	local side = up:Cross(if math.abs(up.Y) > 0.9 then Vector3.zAxis else Vector3.yAxis).Unit
	return CFrame.fromMatrix(at, side, up) * CFrame.Angles(0, yaw, 0)
end

-- ---------------------------------------------------------------- clear

function MelodinQuarter.clear(root: Instance)
	local q = root:FindFirstChild("MelodinQuarter")
	if q then
		q:Destroy()
	end
	local drop: { Instance } = {}
	for _, d in root:GetDescendants() do
		if d:GetAttribute("Melodin") then
			table.insert(drop, d)
		else
			local orig = d:GetAttribute("MelodinOrig")
			if typeof(orig) == "Color3" then
				if d:IsA("SurfaceAppearance") then
					d.Color = orig
				elseif d:IsA("BasePart") then
					d.Color = orig
				end
				d:SetAttribute("MelodinOrig", nil)
			end
			if d:GetAttribute("MelodinBloom") then
				d:SetAttribute("MelodinBloom", nil)
			end
		end
	end
	for _, d in drop do
		d:Destroy()
	end
end

-- ---------------------------------------------------------------- trees in blossom

local function leafParts(tree: Model): { MeshPart }
	local list = {}
	for _, c in tree:GetChildren() do
		if c:IsA("MeshPart") and LEAF_TINT[c.Name] and c:FindFirstChildOfClass("SurfaceAppearance") then
			table.insert(list, c)
		end
	end
	return list
end

local function bloom(tree: Model, w: number, houses: Instance?)
	local leaves = leafParts(tree)
	if #leaves == 0 then
		return
	end
	tree:SetAttribute("MelodinBloom", w)
	for _, l in leaves do
		local look = l:FindFirstChildOfClass("SurfaceAppearance") :: SurfaceAppearance
		remember(look, look.Color)
		look.Color = look.Color:Lerp(LEAF_TINT[l.Name], w)
	end
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, l in leaves do
		lo = lo:Min(l.Position - l.Size / 2)
		hi = hi:Max(l.Position + l.Size / 2)
	end
	local centre, ext = (lo + hi) / 2, (hi - lo) / 2
	local want = math.clamp(math.floor(w ^ 1.3 * 0.045 * (hi.X - lo.X) * (hi.Z - lo.Z) + 0.5), 0, 110)
	if want == 0 then
		return
	end
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = leaves
	local near = OverlapParams.new()
	near.FilterType = Enum.RaycastFilterType.Include
	near.FilterDescendantsInstances = if houses then { houses } else {}
	local was: { [MeshPart]: boolean } = {}
	for _, l in leaves do
		was[l] = l.CanQuery
		l.CanQuery = true
	end
	local rng = Random.new(math.floor(centre.X * 7 + centre.Z * 13) % 100000)
	local placed = 0
	for _ = 1, want * 7 do
		if placed >= want then
			break
		end
		local turn = rng:NextNumber(0, math.pi * 2)
		local lift = rng:NextNumber(-0.4, 1)
		local flat = math.sqrt(1 - lift * lift)
		local dir = Vector3.new(math.cos(turn) * flat, lift, math.sin(turn) * flat)
		local from = centre + dir * ext.Magnitude * 1.3
		local hit = workspace:Raycast(from, centre - from, rays)
		if hit and (not houses or #workspace:GetPartBoundsInRadius(hit.Position, 3.5, near) == 0) then
			local up = (hit.Normal + dir + Vector3.new(0, 0.8, 0)).Unit
			local right = up:Cross(Vector3.new(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1)).Unit)
			right = if right.Magnitude < 0.1 then Vector3.xAxis else right.Unit
			local name = if rng:NextNumber() < 0.6 then "FlBlossomA" else "FlBlossomB"
			local skip = { Green = true, Glow = rng:NextNumber() > 0.1 }
			local m = Flora.place(name, CFrame.fromMatrix(hit.Position + hit.Normal * 0.2, right, up), rng:NextNumber(1.9, 2.8), "melodin", tree, rng, skip)
			m:SetAttribute("Melodin", true)
			local petal = PETALS[rng:NextInteger(1, #PETALS)]
			for _, p in m:GetChildren() do
				if p:IsA("BasePart") then
					if p.Name == "Petal" then
						p.Color = petal
					elseif p.Name == "Tip" then
						p.Color = TIP:Lerp(petal, rng:NextNumber(0, 0.4))
					end
				end
			end
			placed += 1
		end
	end
	for l, q in was do
		l.CanQuery = q
	end
	stats.trees += 1
	stats.clusters += placed
end

-- a few young blossom trees on open ground in the heart of the quarter, each kept clear of roofs and streets
local NEW_TREES = {
	{ "ETreeD", -5085, 257, 1.0 },
	{ "ETreeB", -5040, 300, 0.75 },
	{ "ETreeD", -5032, 342, 1.1 },
	{ "ETreeB", -5045, 357, 0.7 },
	{ "ETreeD", -5128, 262, 0.9 },
}

local function plantTrees(root: Instance, B: any)
	local into = root:FindFirstChild("Trees")
	if not into then
		return
	end
	local near = OverlapParams.new()
	near.FilterType = Enum.RaycastFilterType.Include
	local keep = {}
	for _, n in { "Houses", "Stairs", "Walls", "Lamps", "Landmarks" } do
		local f = root:FindFirstChild(n)
		if f then
			table.insert(keep, f)
		end
	end
	near.FilterDescendantsInstances = keep
	for i, t in NEW_TREES do
		local g = groundY(t[2], t[3])
		local tree = B.piece(t[1], CFrame.new(t[2], g - 0.4, t[3]) * CFrame.Angles(0, i * 2.1, 0), t[4])
		tree:SetAttribute("Melodin", true)
		tree:SetAttribute("Size", t[4])
		unlit(tree)
		local clear = true
		for _, l in leafParts(tree) do
			if #workspace:GetPartBoundsInBox(l.CFrame, l.Size * 0.85, near) > 0 then
				clear = false
			end
		end
		if clear then
			tree.Parent = into
		else
			tree:Destroy()
		end
	end
end

local function trees(root: Instance)
	local folderOf = root:FindFirstChild("Trees")
	if not folderOf then
		return
	end
	local houses = root:FindFirstChild("Houses")
	local n = 0
	for _, tree in folderOf:GetChildren() do
		if tree:IsA("Model") and not tree:GetAttribute("MelodinBloom") then
			local p = tree:GetPivot().Position
			if p.X > LO.X and p.X < HI.X and p.Z > LO.Y and p.Z < HI.Y then
				local w = weight(p)
				if w > 0.04 then
					bloom(tree, w, houses)
					n += 1
					if n % 3 == 0 then
						task.wait()
					end
				end
			end
		end
	end
end

-- ---------------------------------------------------------------- the flora already standing turns pink

local function recolour(root: Instance, out: Folder)
	for _, m in root:GetDescendants() do
		if m:IsA("Model") and string.sub(m.Name, 1, 5) == "Flora" and not m:GetAttribute("Melodin") and not m:IsDescendantOf(out) then
			local p = m:GetPivot().Position
			if p.X > LO.X and p.X < HI.X and p.Z > LO.Y and p.Z < HI.Y then
				local w = weight(p)
				if w > 0 and hash01(p, 3) < w then
					local name = "Fl" .. string.sub(m.Name, 6)
					local rng = Random.new(math.floor(hash01(p, 9) * 1e6))
					local shade = rng:NextNumber(0.92, 1.05)
					for _, part in m:GetChildren() do
						if part:IsA("BasePart") and part.Name ~= "Green" then
							remember(part, part.Color)
							local c: Color3 = Flora.colour("melodin", name, part.Name)
							if part.Material ~= Enum.Material.Neon then
								c = Color3.new(math.min(1, c.R * shade), math.min(1, c.G * shade), math.min(1, c.B * shade))
							end
							part.Color = c
						end
					end
					stats.recoloured += 1
				end
			end
		end
	end
end

-- ---------------------------------------------------------------- pink flowers on the ground

local function doorList(root: Instance): { Vector3 }
	local list = {}
	local doors = root:FindFirstChild("Doors")
	if doors then
		for _, d in doors:GetChildren() do
			if d:IsA("BasePart") then
				table.insert(list, d.Position)
			end
		end
	end
	return list
end

local function nearDoor(doors: { Vector3 }, p: Vector3, r: number): boolean
	for _, d in doors do
		if (d - p).Magnitude < r then
			return true
		end
	end
	return false
end

local SOFT = {
	[Enum.Material.Grass] = true,
	[Enum.Material.LeafyGrass] = true,
	[Enum.Material.Ground] = true,
	[Enum.Material.Mud] = true,
}

-- the open ground: soft terrain, nothing built over it, off the streets and clear of doorways
local function openGround(x: number, z: number, exclude: RaycastParams, doors: { Vector3 }): RaycastResult?
	local hit = workspace:Raycast(Vector3.new(x, 200, z), Vector3.new(0, -260, 0), exclude)
	if not hit or hit.Instance ~= workspace.Terrain or not SOFT[hit.Material] or hit.Normal.Y < 0.82 then
		return nil
	end
	if nearDoor(doors, hit.Position, 8) then
		return nil
	end
	return hit
end

local function plantOne(parent: Instance, at: Vector3, up: Vector3, rng: Random, home: string, name: string?)
	local n = name or pick(rng, GROUND_PICK)
	local s = if HERO[n] then rng:NextNumber(0.8, 1.1) else rng:NextNumber(0.7, 1.3)
	local m = Flora.place(n, upright(up, rng:NextNumber(0, 6.28), at - up * 0.12), s, home, parent, rng)
	if home == "melodin" and m:FindFirstChild("Petal") then
		local petal = PETALS[rng:NextInteger(1, #PETALS)]
		local pp = m:FindFirstChild("Petal") :: BasePart
		if n == "FlRose" or n == "FlClumpA" or n == "FlClumpB" then
			pp.Color = pp.Color:Lerp(petal, 0.6)
		end
	end
	stats.flora += 1
end

local COVER = { { "EGrass", 5 }, { "EFern", 3 }, { "EFernB", 2 } }

local function plant(root: Instance, out: Folder, B: any, keepOut: (Vector3) -> boolean)
	local beds = folder(out, "Flowers")
	local exclude = RaycastParams.new()
	exclude.FilterType = Enum.RaycastFilterType.Exclude
	exclude.FilterDescendantsInstances = { beds }
	local doors = doorList(root)
	local rng = Random.new(5150)
	local n = 0
	for x = LO.X, HI.X, 5 do
		for z = LO.Y, HI.Y, 5 do
			local px, pz = x + rng:NextNumber(-2, 2), z + rng:NextNumber(-2, 2)
			local w = weight(Vector3.new(px, 0, pz))
			if w > 0 and rng:NextNumber() < 0.42 * w then
				local hit = openGround(px, pz, exclude, doors)
				if hit and not keepOut(hit.Position) then
					local home = if rng:NextNumber() < 0.25 + 0.75 * w then "melodin" else "elder"
					for i = 1, rng:NextInteger(1, 3) do
						local off = if i == 1 then Vector3.zero else Vector3.new(rng:NextNumber(-1.6, 1.6), 0, rng:NextNumber(-1.6, 1.6))
						local h2 = if i == 1 then hit else openGround(px + off.X, pz + off.Z, exclude, doors)
						if h2 then
							plantOne(beds, h2.Position, h2.Normal, rng, home)
						end
					end
					n += 1
					if n % 40 == 0 then
						task.wait()
					end
				end
			end
		end
	end
	-- green ground cover between the flowers, so the bank is not bare soil
	local cover = folder(out, "Cover")
	exclude.FilterDescendantsInstances = { beds, cover }
	local crng = Random.new(6262)
	for x = LO.X, HI.X, 4 do
		for z = LO.Y, HI.Y, 4 do
			local px, pz = x + crng:NextNumber(-1.8, 1.8), z + crng:NextNumber(-1.8, 1.8)
			local w = weight(Vector3.new(px, 0, pz))
			if w > 0.25 and crng:NextNumber() < 0.5 * w then
				local hit = openGround(px, pz, exclude, doors)
				if hit and not keepOut(hit.Position) then
					local m = B.piece(pick(crng, COVER), upright(hit.Normal, crng:NextNumber(0, 6.28), hit.Position - hit.Normal * 0.1), crng:NextNumber(0.8, 1.25))
					unlit(m)
					m.Parent = cover
					stats.props += 1
					n += 1
					if n % 40 == 0 then
						task.wait()
					end
				end
			end
		end
	end
end

-- ---------------------------------------------------------------- music motifs

-- a carved lute: pear body, rose-gold soundhole, neck, pegbox bent back, gold strings. Body faces cf.LookVector
local function lute(parent: Instance, cf: CFrame, s: number): Model
	local m = Instance.new("Model")
	m.Name = "CarvedLute"
	local wood = rgb(176, 120, 76)
	ellipsoid(m, "Body", Vector3.new(2.6, 3.2, 1.3) * s, cf * CFrame.new(0, 0, 0), wood, Enum.Material.Wood)
	ellipsoid(m, "Shoulder", Vector3.new(1.8, 1.9, 1.0) * s, cf * CFrame.new(0, 1.35 * s, 0), wood, Enum.Material.Wood)
	block(m, "Face", Vector3.new(2.2, 3.4, 0.12) * s, cf * CFrame.new(0, 0.3 * s, -0.5 * s), rgb(226, 188, 140), Enum.Material.Wood).Transparency = 1
	local hole = cylinder(m, "Rosette", 0.08 * s, 0.9 * s, (cf * CFrame.new(0, 0.5 * s, -0.66 * s)).Position, (cf * CFrame.new(0, 0.5 * s, -0.7 * s)).Position, rgb(70, 40, 34))
	hole.Material = Enum.Material.Wood
	cylinder(m, "RosetteRing", 0.06 * s, 1.15 * s, (cf * CFrame.new(0, 0.5 * s, -0.64 * s)).Position, (cf * CFrame.new(0, 0.5 * s, -0.68 * s)).Position, GOLD, Enum.Material.Metal)
	block(m, "Bridge", Vector3.new(0.9, 0.16, 0.16) * s, cf * CFrame.new(0, -0.8 * s, -0.66 * s), GOLD, Enum.Material.Metal)
	block(m, "Neck", Vector3.new(0.5, 2.6, 0.32) * s, cf * CFrame.new(0, 3.1 * s, -0.3 * s), rgb(120, 78, 52), Enum.Material.Wood)
	block(m, "Pegbox", Vector3.new(0.55, 1.3, 0.34) * s, cf * CFrame.new(0, 4.55 * s, -0.1 * s) * CFrame.Angles(math.rad(-38), 0, 0) * CFrame.new(0, 0.4 * s, 0), rgb(120, 78, 52), Enum.Material.Wood)
	for i = -1, 1 do
		block(m, "String", Vector3.new(0.05, 4.4, 0.05) * s, cf * CFrame.new(i * 0.13 * s, 1.95 * s, -0.68 * s), GOLD, Enum.Material.Metal)
	end
	local face = m:FindFirstChild("Face")
	if face then
		face:Destroy()
	end
	m.Parent = parent
	return m
end

-- small brass wind chimes hanging from a point: a disc, five tubes, a rose clapper
local function chimes(parent: Instance, top: Vector3, s: number, seed: number): Model
	local m = Instance.new("Model")
	m.Name = "WindChimes"
	local rng = Random.new(seed)
	local disc = top - Vector3.new(0, 0.6 * s, 0)
	cylinder(m, "Cord", 0, 0.06 * s, top, disc, rgb(168, 140, 96), Enum.Material.Fabric)
	cylinder(m, "Disc", 0.18 * s, 1.5 * s, disc, disc - Vector3.new(0, 0.18 * s, 0), GOLD, Enum.Material.Metal)
	for i = 1, 5 do
		local a = i / 5 * math.pi * 2 + rng:NextNumber(-0.2, 0.2)
		local len = (1.1 + i * 0.28) * s
		local at = disc + Vector3.new(math.cos(a) * 0.55 * s, -0.35 * s, math.sin(a) * 0.55 * s)
		cylinder(m, "Tube", 0, 0.16 * s, at, at - Vector3.new(0, len, 0), BRASS, Enum.Material.Metal)
	end
	ball(m, "Clapper", 0.4 * s, disc - Vector3.new(0, 1.3 * s, 0), ROSE, Enum.Material.SmoothPlastic)
	m.Parent = parent
	return m
end

-- a paper lantern: Paper glows only from dusk (NightGlow), a gold cap and a short cord
local function lantern(parent: Instance, hang: Vector3, s: number)
	local body = hang - Vector3.new(0, 0.9 * s, 0)
	cylinder(parent, "Cord", 0, 0.05, hang, body + Vector3.new(0, 0.55 * s, 0), rgb(168, 140, 96), Enum.Material.Fabric)
	cylinder(parent, "Cap", 0.22 * s, 0.7 * s, body + Vector3.new(0, 0.6 * s, 0), body + Vector3.new(0, 0.38 * s, 0), GOLD, Enum.Material.Metal)
	local p = ellipsoid(parent, "Paper", Vector3.new(1.1, 1.3, 1.1) * s, CFrame.new(body), LANTERN, Enum.Material.Neon)
	p.CastShadow = false
	cylinder(parent, "Tassel", 0, 0.12 * s, body - Vector3.new(0, 0.6 * s, 0), body - Vector3.new(0, 1.1 * s, 0), ROSE, Enum.Material.Fabric)
end

-- a sagging string of rose, cream and gold pennants between two points, with lanterns now and then
local function bunting(parent: Instance, a: Vector3, b: Vector3, seed: number, lanterns: boolean?)
	local m = Instance.new("Model")
	m.Name = "Bunting"
	local len = (b - a).Magnitude
	local sag = math.min(len * 0.09, 3.2)
	local steps = math.max(2, math.floor(len / 3))
	local function at(t: number): Vector3
		return a:Lerp(b, t) - Vector3.new(0, sag * 4 * t * (1 - t), 0)
	end
	for i = 0, steps - 1 do
		cylinder(m, "Rope", 0, 0.08, at(i / steps), at((i + 1) / steps), rgb(168, 140, 96), Enum.Material.Fabric)
	end
	local flat = Vector3.new(b.X - a.X, 0, b.Z - a.Z)
	local along = if flat.Magnitude > 0.01 then flat.Unit else Vector3.xAxis
	local count = math.floor(len / 1.7)
	local rng = Random.new(seed)
	for i = 1, count - 1 do
		local t = i / count
		local top = at(t)
		local colour = PENNANTS[(i + seed) % #PENNANTS + 1]
		local w, h = 0.55, 1.25
		local base = CFrame.fromMatrix(top, along, Vector3.yAxis) * CFrame.Angles(0, 0, rng:NextNumber(-0.06, 0.06))
		for side = -1, 1, 2 do
			local wedge = Instance.new("WedgePart")
			wedge.Name = "Pennant"
			wedge.Anchored = true
			wedge.CanCollide = false
			wedge.CanQuery = false
			wedge.CanTouch = false
			wedge.CastShadow = false
			wedge.Material = Enum.Material.Fabric
			wedge.Color = colour
			wedge.Size = Vector3.new(0.06, h, w)
			-- each half is a right triangle, its long edge on the rope; mirrored halves meet at the point
			wedge.CFrame = base * CFrame.new(side * w / 2, -h / 2, 0) * CFrame.Angles(0, math.rad(90 * -side), 0) * CFrame.Angles(math.pi, 0, 0)
			wedge.Parent = m
			stats.props += 1
		end
		if lanterns and i % 4 == 2 then
			lantern(m, top, 0.9)
		end
	end
	m.Parent = parent
	return m
end

-- ---------------------------------------------------------------- the lakeside stage

local function stage(out: Folder, B: any)
	local m = folder(out, "Stage")
	local top = STAGE.Y
	local c = Vector3.new(STAGE.X, top, STAGE.Z)
	local floor = cylinder(m, "Deck", 1.4, STAGE_R * 2, c, c - Vector3.new(0, 1.4, 0), PLANK, Enum.Material.WoodPlanks, "FA_plank", true)
	floor.CanQuery = true
	cylinder(m, "Kerb", 1.1, STAGE_R * 2 + 1, c - Vector3.new(0, 1.2, 0), c - Vector3.new(0, 2.3, 0), ASHLAR, Enum.Material.Brick, "FA_stone", true)
	cylinder(m, "GoldBand", 0.25, STAGE_R * 2 + 0.3, c - Vector3.new(0, 0.05, 0), c - Vector3.new(0, 0.3, 0), GOLD, Enum.Material.Metal)
	-- piles down into the lake
	for i = 0, 9 do
		local a = i / 10 * math.pi * 2
		local p = c + Vector3.new(math.cos(a), 0, math.sin(a)) * (STAGE_R - 0.6)
		local foot = groundY(p.X, p.Z)
		if foot < top - 2.6 then
			cylinder(m, "Pile", 0, 1.3, p - Vector3.new(0, 2.2, 0), Vector3.new(p.X, foot - 2, p.Z), TIMBER, Enum.Material.Wood, "FA_bark", true)
		end
	end
	-- the stage front faces up the bank (east); steps down where the bank falls below the deck
	local front = Vector3.xAxis
	for i = 1, 3 do
		local p = c + front * (STAGE_R + 1.2 * i - 0.4)
		local g = groundY(p.X, p.Z)
		local stepTop = top - 0.85 * i
		if g < stepTop - 0.3 then
			block(m, "Step", Vector3.new(1.4, stepTop - g + 1.5, 9 - i), CFrame.new(p.X, (stepTop + g - 1.5) / 2, p.Z), PLANK, Enum.Material.WoodPlanks, "FA_plank", true)
		end
	end
	-- a roof of the pavilion kit over the stage: its timber frame, rose slate and gold crown, nothing inside
	local k = 0.62
	local roof = B.piece("EPavilion", CFrame.new(c) * CFrame.Angles(0, math.pi / 2, 0), k)
	roof.Name = "StageRoof"
	local keep = { Timber = true, Slate = true, Gold = true, Rune = true, Vine = true }
	for _, d in roof:GetChildren() do
		if d:IsA("BasePart") and d.Name ~= "Collider" and not keep[d.Name] then
			d:Destroy()
		elseif d:IsA("Model") or d:IsA("Folder") or d:IsA("Seat") then
			d:Destroy()
		elseif d.Name == "Collider" or d.Name == "NpcSpot" or d.Name == "Counter" then
			d:Destroy()
		end
	end
	for _, d in roof:GetChildren() do
		if d:IsA("BasePart") then
			d.CanCollide = false
			if d.Name == "Slate" then
				d.Color = rgb(196, 104, 132)
			elseif d.Name == "Timber" then
				d.Color = rgb(156, 110, 74)
			elseif d.Name == "Rune" then
				d.Color = LANTERN
			end
		end
	end
	unlit(roof)
	roof.Parent = m
	-- carved lutes stand at the back of the stage either side, facing the audience
	for side = -1, 1, 2 do
		local p = c + Vector3.new(-STAGE_R + 2.2, 3.4, side * 4.2)
		local foot = CFrame.lookAt(p, p + front) * CFrame.Angles(0, 0, math.rad(8 * side))
		lute(m, foot, 1.25)
	end
	-- glowing paper lanterns under the roof and footlights along the front edge: meshes only, no lights
	for i = 0, 3 do
		local a = (i + 0.5) / 4 * math.pi * 2
		lantern(m, c + Vector3.new(math.cos(a) * 4.6, 6.3, math.sin(a) * 4.6), 1.1)
	end
	for i = -3, 3 do
		local a = i * 0.32
		local p = c + Vector3.new(math.cos(a), 0, math.sin(a)) * (STAGE_R - 0.9)
		cylinder(m, "FootCup", 0.5, 0.9, p, p + Vector3.new(0, 0.5, 0), GOLD, Enum.Material.Metal)
		local glow = ellipsoid(m, "Paper", Vector3.new(0.6, 0.45, 0.6), CFrame.new(p + Vector3.new(0, 0.6, 0)), LANTERN, Enum.Material.Neon)
		glow.CastShadow = false
	end
	-- a ring of small lanterns round the lower eave, so the pavilion's outline reads after dark
	for i = 0, 11 do
		local a = (i + 0.25) / 12 * math.pi * 2
		lantern(m, c + Vector3.new(math.cos(a) * (STAGE_R - 0.3), 8.6, math.sin(a) * (STAGE_R - 0.3)), 0.8)
	end
	-- chimes from the eaves
	for i = 0, 5 do
		local a = (i + 0.5) / 6 * math.pi * 2
		local p = c + Vector3.new(math.cos(a), 0, math.sin(a)) * (STAGE_R - 0.8) + Vector3.new(0, 9.2, 0)
		chimes(m, p, 0.8, 70 + i)
	end
	-- a flower ring along the stage kerb, land side only
	for i = 0, 22 do
		local a = i / 23 * math.pi * 2
		local p = c + Vector3.new(math.cos(a), 0, math.sin(a)) * (STAGE_R + 1.6)
		local hit = groundAt(p.X, p.Z)
		if hit and hit.Material ~= Enum.Material.Water and math.abs(a) > 0.35 and math.abs(a - math.pi * 2) > 0.35 then
			local rng = Random.new(300 + i)
			plantOne(m, hit.Position, hit.Normal, rng, "melodin")
		end
	end
	return c
end

-- ---------------------------------------------------------------- the listening tiers

local TIER_R = { 14.5, 19.5, 24.5, 29.5 }
local ARC = { math.rad(-84), math.rad(62) }
local AISLES = { math.rad(-30), math.rad(18) }

local function onStreet(p: Vector3): boolean
	local hit = groundAt(p.X, p.Z)
	return hit == nil or hit.Material == Enum.Material.Cobblestone or hit.Material == Enum.Material.Water
end

local function tiers(out: Folder, B: any)
	local m = folder(out, "Tiers")
	local c = Vector3.new(STAGE.X, 0, STAGE.Z)
	local rng = Random.new(4242)
	for row, r in TIER_R do
		local seg = 4.4
		local n = math.floor((ARC[2] - ARC[1]) * r / seg)
		for i = 0, n - 1 do
			local a = ARC[1] + (i + 0.5) / n * (ARC[2] - ARC[1])
			local inAisle = false
			for _, aisle in AISLES do
				if math.abs(a - aisle) * r < 3.2 then
					inAisle = true
				end
			end
			if not inAisle then
				local dir = Vector3.new(math.cos(a), 0, math.sin(a))
				local p = c + dir * r
				local side = Vector3.new(-dir.Z, 0, dir.X)
				local corners = { p + side * 2.2 + dir * 1.6, p - side * 2.2 + dir * 1.6, p + side * 2.2 - dir * 1.6, p - side * 2.2 - dir * 1.6 }
				local hi, lo, wet = -math.huge, math.huge, false
				for _, q in corners do
					local hit = groundAt(q.X, q.Z)
					if not hit or hit.Material == Enum.Material.Water or hit.Material == Enum.Material.Cobblestone then
						wet = true
					else
						hi = math.max(hi, hit.Position.Y)
						lo = math.min(lo, hit.Position.Y)
					end
				end
				if not wet and hi - lo < 4 then
					local seatTop = hi + 1.1
					local cf = CFrame.lookAt(Vector3.new(p.X, 0, p.Z), Vector3.new(c.X, 0, c.Z))
					local slab = block(m, "Tier", Vector3.new(seg - 0.15, seatTop - lo + 2, 3.2), cf.Rotation + Vector3.new(p.X, (seatTop + lo - 2) / 2, p.Z), rgb(168, 156, 132):Lerp(rgb(150, 140, 118), rng:NextNumber()), Enum.Material.Cobblestone, "FA_cobble", true)
					slab.CanQuery = true
					-- a cushion per place: rose with a gold button, every other one a seat
					for j = -1, 1, 2 do
						local at = cf.Rotation + Vector3.new(p.X, seatTop, p.Z) + side * (j * 1.05)
						local cushion = ellipsoid(m, "Cushion", Vector3.new(1.35, 0.62, 1.35), at * CFrame.new(0, 0.24, 0.1), if rng:NextNumber() < 0.6 then ROSE else rgb(226, 140, 170), Enum.Material.Fabric)
						cushion.CastShadow = true
						cylinder(m, "Button", 0.08, 0.4, (at * CFrame.new(0, 0.46, 0.1)).Position, (at * CFrame.new(0, 0.5, 0.1)).Position, GOLD, Enum.Material.Metal)
						if (i + j + row) % 2 == 0 then
							B.seat(at * CFrame.new(0, 0.45, 0.1) * CFrame.Angles(0, 0, 0), m)
							stats.seats += 1
						end
					end
				end
			end
		end
		task.wait()
	end
end

-- ---------------------------------------------------------------- the listening garden

local function garden(out: Folder, B: any): Vector3
	local m = folder(out, "ListeningGarden")
	local cy = groundY(GARDEN.X, GARDEN.Y)
	local c = Vector3.new(GARDEN.X, cy, GARDEN.Y)
	local rng = Random.new(808)
	-- a low ring of stone round a flower bed, a carved lute standing in the middle
	local R = 6
	for i = 0, 15 do
		local a = i / 16 * math.pi * 2
		local p = c + Vector3.new(math.cos(a), 0, math.sin(a)) * R
		local g = groundY(p.X, p.Z)
		local cf = CFrame.lookAt(Vector3.new(p.X, g + 0.2, p.Z), Vector3.new(c.X, g + 0.2, c.Z))
		block(m, "Edging", Vector3.new(2.5, 1.6, 0.9), cf, ASHLAR, Enum.Material.Brick, "FA_stone", false)
	end
	for _ = 1, 26 do
		local a, r = rng:NextNumber(0, math.pi * 2), math.sqrt(rng:NextNumber()) * (R - 1.2)
		local p = c + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)
		if r > 1.8 then
			local hit = groundAt(p.X, p.Z)
			if hit then
				plantOne(m, hit.Position, hit.Normal, rng, "melodin")
			end
		end
	end
	local plinth = block(m, "Plinth", Vector3.new(2.6, 3, 2.6), CFrame.new(c + Vector3.new(0, 0.5, 0)), ASHLAR, Enum.Material.Brick, "FA_stone", true)
	plinth.CanQuery = true
	lute(m, CFrame.lookAt(c + Vector3.new(0, 5.6, 0), c + Vector3.new(0, 5.6, 0) + Vector3.new(STAGE.X - c.X, 0, STAGE.Z - c.Z).Unit), 1.6)
	-- four benches face the lute, two chime frames between them
	local seats = 0
	for i = 0, 3 do
		local a = i / 4 * math.pi * 2 + math.pi / 4
		local p = c + Vector3.new(math.cos(a), 0, math.sin(a)) * (R + 3.2)
		local g = groundY(p.X, p.Z)
		local bench = B.piece("EBench", CFrame.lookAt(Vector3.new(p.X, g, p.Z), Vector3.new(c.X, g, c.Z)) * CFrame.Angles(0, math.pi, 0), 1)
		unlit(bench)
		bench.Parent = m
		seats += 2
	end
	for i = 0, 1 do
		local a = i * math.pi
		local p = c + Vector3.new(math.cos(a), 0, math.sin(a)) * (R + 3.6)
		local g = groundY(p.X, p.Z)
		local frame = B.piece("EChimes", CFrame.lookAt(Vector3.new(p.X, g, p.Z), Vector3.new(c.X, g, c.Z)), 1.3)
		for _, d in frame:GetChildren() do
			if d:IsA("BasePart") and d.Name == "Spirit" then
				d.Color = LANTERN
				d.Name = "Paper"
			elseif d:IsA("MeshPart") and d.Name == "LeavesFine" then
				local look = d:FindFirstChildOfClass("SurfaceAppearance")
				if look then
					look.Color = LEAF_TINT.LeavesFine
				end
			end
		end
		unlit(frame)
		frame.Parent = m
	end
	stats.seats += seats
	return c
end

-- ---------------------------------------------------------------- the terraces and the lane

local function terraceDress(root: Instance, out: Folder): { { door: Vector3, out: Vector3 } }
	local m = folder(out, "Terraces")
	local fronts = {}
	local houses = root:FindFirstChild("Houses")
	local doors = root:FindFirstChild("Doors")
	if not houses or not doors then
		return fronts
	end
	for _, d in doors:GetChildren() do
		if d:IsA("BasePart") and weight(d.Position) > 0.6 and d.Position.Z > 200 and d.Position.Z < 240 then
			table.insert(fronts, { door = d.Position, out = d.CFrame.LookVector })
		end
	end
	table.sort(fronts, function(a, b)
		return a.door.X < b.door.X
	end)
	for _, h in houses:GetChildren() do
		if h:IsA("Model") then
			local p = h:GetPivot().Position
			local w = weight(p)
			if w > 0.6 then
				for _, part in h:GetDescendants() do
					if part:IsA("BasePart") and part.Name == "Cloth" then
						remember(part, part.Color)
						part.Color = ROSE
					elseif part:IsA("BasePart") and part.Name == "Sail" then
						remember(part, part.Color)
						part.Color = CREAM
					end
				end
			end
		end
	end
	for i, f in fronts do
		local side = Vector3.new(-f.out.Z, 0, f.out.X)
		-- a lute sign on a gold bracket beside the door
		local wall = f.door - f.out * 0.4 + side * 4.6 + Vector3.new(0, 8.2, 0)
		cylinder(m, "Bracket", 0, 0.22, wall, wall + f.out * 2.2, GOLD, Enum.Material.Metal)
		local hang = wall + f.out * 1.6
		cylinder(m, "Chain", 0, 0.08, hang, hang - Vector3.new(0, 0.8, 0), GOLD, Enum.Material.Metal)
		lute(m, CFrame.fromMatrix(hang - Vector3.new(0, 3.1, 0), f.out, Vector3.yAxis), 0.7)
		-- a rose and cream striped awning over the door, above head height and clear of the doorway
		local eave = f.door - f.out * 0.2 + Vector3.new(0, 8.9, 0)
		local depth, drop, width = 3.4, 1.0, 7.2
		local slope = CFrame.fromMatrix(eave + f.out * depth / 2 - Vector3.new(0, drop / 2, 0), side, (Vector3.yAxis * depth + f.out * drop).Unit)
		for k = 0, 5 do
			local x = (k - 2.5) * width / 6
			block(m, "Awning", Vector3.new(width / 6, 0.14, math.sqrt(depth * depth + drop * drop)), slope * CFrame.new(x, 0, 0), if k % 2 == 0 then ROSE else CREAM, Enum.Material.Fabric)
		end
		cylinder(m, "AwningRod", width + 0.4, 0.2, eave + f.out * depth - Vector3.new(0, drop, 0) - side * (width / 2 + 0.2), eave + f.out * depth - Vector3.new(0, drop, 0) + side * (width / 2 + 0.2), GOLD, Enum.Material.Metal)
		for k = 0, 5 do
			local x = (k - 2.5) * width / 6
			local tip = eave + f.out * (depth + 0.05) - Vector3.new(0, drop, 0) + side * x
			block(m, "Valance", Vector3.new(width / 6 - 0.05, 0.55, 0.08), CFrame.fromMatrix(tip - Vector3.new(0, 0.3, 0), side, Vector3.yAxis), if k % 2 == 0 then ROSE else CREAM, Enum.Material.Fabric)
		end
		-- bunting from this terrace's front to the next one's
		local nextF = fronts[i + 1]
		if nextF then
			local sideN = Vector3.new(-nextF.out.Z, 0, nextF.out.X)
			local a = f.door + f.out * 1.2 + side * 9 + Vector3.new(0, 10.5, 0)
			local b = nextF.door + nextF.out * 1.2 - sideN * 9 + Vector3.new(0, 10.5, 0)
			bunting(m, a, b, 10 + i, true)
		end
	end
	return fronts
end

local function laneBunting(root: Instance, out: Folder)
	local m = folder(out, "Lane")
	local lamps = root:FindFirstChild("Lamps")
	if not lamps then
		return
	end
	local list = {}
	for _, l in lamps:GetChildren() do
		if l:IsA("Model") then
			local p = l:GetPivot().Position
			if p.X > -5100 and p.X < -5015 and p.Z > 262 and p.Z < 292 then
				local cf, s = l:GetBoundingBox()
				table.insert(list, Vector3.new(p.X, cf.Position.Y + s.Y / 2 - 1.8, p.Z))
			end
		end
	end
	table.sort(list, function(a, b)
		return a.X < b.X
	end)
	for i = 1, #list - 1 do
		bunting(m, list[i], list[i + 1], 30 + i, true)
	end
end

-- tall festival poles behind the top tier; bunting runs from the stage roof out to them
local function festival(out: Folder, c: Vector3)
	local m = folder(out, "Festival")
	local roofTop = c + Vector3.new(0, 10.6, 0)
	local angles = { math.rad(-70), math.rad(-14), math.rad(34) }
	for i, a in angles do
		local dir = Vector3.new(math.cos(a), 0, math.sin(a))
		local p = c + dir * 35
		if not onStreet(p) then
			local g = groundY(p.X, p.Z)
			local h = 13
			cylinder(m, "Pole", 0, 0.9, Vector3.new(p.X, g - 1.5, p.Z), Vector3.new(p.X, g + h, p.Z), TIMBER, Enum.Material.Wood, "FA_bark", true)
			cylinder(m, "PoleFoot", 0.8, 2.2, Vector3.new(p.X, g + 0.4, p.Z), Vector3.new(p.X, g - 0.4, p.Z), ASHLAR, Enum.Material.Brick, "FA_stone", false)
			ball(m, "Finial", 0.9, Vector3.new(p.X, g + h + 0.4, p.Z), GOLD, Enum.Material.Metal)
			local edge = roofTop + dir * 5.5 - Vector3.new(0, 2.6, 0)
			bunting(m, edge, Vector3.new(p.X, g + h - 0.8, p.Z), 50 + i, true)
		end
	end
end

-- ---------------------------------------------------------------- NPC posts

local function post(parent: Instance, name: string, at: Vector3, face: Vector3, attrs: { [string]: any })
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Size = Vector3.new(2, 1, 1)
	local flat = Vector3.new(face.X, 0, face.Z)
	p.CFrame = CFrame.lookAt(at, at + (if flat.Magnitude > 0.01 then flat.Unit else Vector3.zAxis))
	for k, v in attrs do
		p:SetAttribute(k, v)
	end
	p.Parent = parent
end

local function posts(out: Folder, stageC: Vector3, gardenC: Vector3, fronts: { { door: Vector3, out: Vector3 } })
	local m = folder(out, "Posts")
	local base = { Homeland = "Elderwood", Race = "Melodin" }
	local t = table.clone(base)
	t.Skill = "Music"
	post(m, "TrainerPost_Music", stageC + Vector3.new(3.5, 3, 0), Vector3.xAxis, t)
	local g1 = gardenC + Vector3.new(-5.5, 0, -7.5)
	post(m, "QuestPost_Melodin1", Vector3.new(g1.X, groundY(g1.X, g1.Z) + 3, g1.Z), gardenC - g1, base)
	local q2 = Vector3.new(-5079, 0, 289)
	post(m, "QuestPost_Melodin2", Vector3.new(q2.X, groundY(q2.X, q2.Z) + 3, q2.Z), Vector3.new(-1, 0, -1), base)
	local mid = fronts[2] or fronts[1]
	if mid then
		local side = Vector3.new(-mid.out.Z, 0, mid.out.X)
		local q3 = mid.door + mid.out * 3.5 - side * 6
		post(m, "QuestPost_Melodin3", Vector3.new(q3.X, groundY(q3.X, q3.Z) + 3, q3.Z), -side, base)
	end
end

-- ---------------------------------------------------------------- run

-- opts.prepare loads the kit (in place, outside a build); opts.backup copies the trees it changes first
function MelodinQuarter.run(root: Instance, B: any, opts: any?): { [string]: number }
	local o = opts or {}
	for k in stats do
		stats[k] = 0
	end
	if o.prepare then
		B.prepare()
	end
	MelodinQuarter.clear(root)
	if o.backup then
		local store = ServerStorage:FindFirstChild("HomelandOld")
		if store and not store:FindFirstChild("MelodinQuarterV") then
			local keep = Instance.new("Folder")
			keep.Name = "MelodinQuarterV"
			keep:SetAttribute("Note", "trees and flora of the Melodin quarter before it turned pink")
			for _, tree in (root:FindFirstChild("Trees") :: Instance):GetChildren() do
				if tree:IsA("Model") and weight(tree:GetPivot().Position) > 0.04 then
					tree:Clone().Parent = keep
				end
			end
			keep.Parent = store
		end
	end
	local out = Instance.new("Folder")
	out.Name = "MelodinQuarter"
	out.Parent = root
	local stageC = stage(out, B)
	task.wait()
	tiers(out, B)
	local gardenC = garden(out, B)
	task.wait()
	local fronts = terraceDress(root, out)
	laneBunting(root, out)
	festival(out, stageC)
	posts(out, stageC, gardenC, fronts)
	task.wait()
	plantTrees(root, B)
	trees(root)
	recolour(root, out)
	local tierR = TIER_R[#TIER_R] + 2.5
	plant(root, out, B, function(p: Vector3): boolean
		local d = Vector3.new(p.X - STAGE.X, 0, p.Z - STAGE.Z)
		if d.Magnitude < STAGE_R + 2.5 then
			return true
		end
		if d.Magnitude < tierR then
			local a = math.atan2(d.Z, d.X)
			return a > ARC[1] - 0.15 and a < ARC[2] + 0.15
		end
		return (Vector3.new(p.X, 0, p.Z) - Vector3.new(GARDEN.X, 0, GARDEN.Y)).Magnitude < 12
	end)
	return { trees = stats.trees, clusters = stats.clusters, flora = stats.flora, recoloured = stats.recoloured, props = stats.props, seats = stats.seats, parts = #out:GetDescendants() }
end

return MelodinQuarter
