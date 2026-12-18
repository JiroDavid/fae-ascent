--!strict
-- Moonmere in the dockside sample's style: uneven villages that follow the real shoreline
local VibeBuild = require(script.Parent.VibeBuild) :: any

local MoonVibeBuild = {}

local CENTRE = Vector3.new(2358, 0, 4418)
local SCALE = 1.6
local ROOFS = { Color3.fromRGB(104, 92, 176), Color3.fromRGB(70, 104, 170), Color3.fromRGB(132, 84, 160) }
local LAMP = Color3.fromRGB(150, 196, 255)
local GLASS = Color3.fromRGB(128, 180, 255)
local BLOSSOM = Color3.fromRGB(186, 170, 255)

local kit: { [string]: MeshPart }
local rng = Random.new(2026)
local taken: { { any } } = {}
local folders: { [string]: Folder } = {}
local root: Folder
local count = 0

local ground = RaycastParams.new()
ground.FilterType = Enum.RaycastFilterType.Include

local function probe(x: number, z: number): RaycastResult?
	return workspace:Raycast(Vector3.new(x, 500, z), Vector3.new(0, -600, 0), ground)
end

local function isLand(x: number, z: number): boolean
	local r = probe(x, z)
	return r ~= nil and r.Material ~= Enum.Material.Water and r.Position.Y > 0.5
end

local function free(p: Vector3, radius: number): boolean
	for _, t in taken do
		local q: Vector3 = t[1]
		if (p.X - q.X) ^ 2 + (p.Z - q.Z) ^ 2 < (radius + t[2]) ^ 2 then
			return false
		end
	end
	return true
end

local function claim(p: Vector3, radius: number)
	table.insert(taken, { p, radius })
end

local function group(name: string): Folder
	local f = folders[name]
	if not f then
		local new = Instance.new("Folder")
		new.Name = name
		new.Parent = root
		folders[name] = new
		return new
	end
	return f
end

local function put(where: string, name: string, pos: Vector3, yaw: number, size: number?): Model
	local k = size or 1
	local model = VibeBuild.piece(kit, name, CFrame.new(pos) * CFrame.Angles(0, yaw, 0), Vector3.one * k, SCALE)
	local roof = ROOFS[rng:NextInteger(1, #ROOFS)]
	for _, d in model:GetDescendants() do
		if d:IsA("PointLight") then
			d.Color = LAMP
		elseif d:IsA("MeshPart") then
			if d.Name == "Slate" or d.Name == "SlateRed" then
				d.Color = roof
			elseif d.Name == "Glow" then
				d.Color = GLASS
			elseif d.Name == "Blossom" then
				local look = d:FindFirstChildOfClass("SurfaceAppearance")
				if look then
					look.Color = BLOSSOM
				end
			end
		end
	end
	model.Parent = group(where)
	count += 1
	if count % 40 == 0 then
		task.wait()
	end
	return model
end

-- walks outward from the lake centre until the water ends
local function shore(angle: number): Vector3?
	local dir = Vector3.new(math.cos(angle), 0, math.sin(angle))
	for r = 260, 1100, 6 do
		local p = CENTRE + dir * r
		if isLand(p.X, p.Z) then
			local hit = probe(p.X, p.Z) :: RaycastResult
			return hit.Position
		end
	end
	return nil
end

-- yaw that turns a piece's front (local -Z) towards dir
local function face(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end

local function pier(start: Vector3, angle: number)
	local dir = Vector3.new(math.cos(angle), 0, math.sin(angle))
	local yaw = face(dir)
	local at = Vector3.new(start.X, 4.6, start.Z)
	local pieces = rng:NextInteger(4, 8)
	for i = 1, pieces do
		at += dir * 8 * SCALE
		if i > 1 and isLand(at.X, at.Z) then
			break
		end
		put("Piers", "Deck", at, yaw + rng:NextNumber(-0.04, 0.04))
		local side = Vector3.new(-dir.Z, 0, dir.X)
		for _, s in { -1, 1 } do
			if rng:NextNumber() < 0.75 then
				put("Piers", if rng:NextNumber() < 0.3 then "PostLamp" else "PostBare", at + side * s * 6.6 + Vector3.new(0, -0.6, 0), yaw)
			end
		end
		if rng:NextNumber() < 0.3 then
			put("Piers", if rng:NextNumber() < 0.5 then "Barrel" else "Crate", at + side * rng:NextNumber(-4, 4), rng:NextNumber(0, 6))
		end
		claim(at, 8)
		if i == pieces and rng:NextNumber() < 0.55 then
			dir = side
			yaw = face(dir)
		end
	end
	for _ = 1, rng:NextInteger(1, 3) do
		local p = at + Vector3.new(rng:NextNumber(-30, 30), 0, rng:NextNumber(-30, 30))
		if not isLand(p.X, p.Z) and free(p, 9) then
			put("Piers", "Skiff", Vector3.new(p.X, 0, p.Z), rng:NextNumber(0, 6.28))
			claim(p, 9)
		end
	end
end

local function rockName(): string
	return "Rock" .. ({ "A", "B", "C" })[rng:NextInteger(1, 3)]
end

-- a stack of rock with a house or grove on top, so villages have height behind them
local function crag(base: Vector3, height: number, lakeward: Vector3)
	local width = rng:NextNumber(14, 24)
	local y = -4.0
	while y < height do
		for _ = 1, 3 do
			local k = rng:NextNumber(1.5, 2.3)
			local at = base + Vector3.new(rng:NextNumber(-width, width) * 0.6, y, rng:NextNumber(-width, width) * 0.6)
			put("Cliffs", rockName(), at, rng:NextNumber(0, 6.28), k)
			if rng:NextNumber() < 0.45 then
				local out = Vector3.new(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1)).Unit
				local what = ({ "BushA", "BushB", "FlowersP", "VinesB", "VinesA" })[rng:NextInteger(1, 5)]
				put("Greenery", what, at + out * 7.5 * k + Vector3.new(0, rng:NextNumber(3, 9), 0), face(out), rng:NextNumber(0.9, 1.6))
			end
		end
		y += 11
	end
	local top = base + Vector3.new(0, height + 9, 0)
	if rng:NextNumber() < 0.7 then
		put("Houses", ({ "HouseB", "HouseC", "Tower" })[rng:NextInteger(1, 3)], top - Vector3.new(0, 2, 0), face(lakeward), rng:NextNumber(1, 1.15))
	else
		put("Trees", "Sakura", top, rng:NextNumber(0, 6.28), rng:NextNumber(1, 1.6))
	end
	for _ = 1, 7 do
		local q = top + Vector3.new(rng:NextNumber(-width, width), rng:NextNumber(-3, 0), rng:NextNumber(-width, width)) * Vector3.new(0.8, 1, 0.8)
		put("Greenery", ({ "BushA", "BushB", "VinesA", "FlowersW" })[rng:NextInteger(1, 4)], q, rng:NextNumber(0, 6.28), rng:NextNumber(0.9, 1.6))
	end
	claim(base, width + 6)
end

local function undergrowth(heart: Vector3, reach: number, amount: number)
	for _ = 1, amount do
		local q = heart + Vector3.new(rng:NextNumber(-reach, reach), 0, rng:NextNumber(-reach, reach))
		local under = probe(q.X, q.Z)
		if under and under.Material ~= Enum.Material.Water and under.Position.Y > 0.5 and free(under.Position, 0.5) then
			local what = ({ "BushB", "BushB", "BushA", "FlowersP", "FlowersW", "Reeds" })[rng:NextInteger(1, 6)]
			put("Greenery", what, under.Position + Vector3.new(0, 0.6, 0), rng:NextNumber(0, 6.28), rng:NextNumber(0.5, 1.1))
		end
	end
end

local function village(angle: number, reach: number, houses: number)
	local heart = shore(angle)
	if not heart then
		return
	end
	local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
	local lakeward = -out
	for _ = 1, rng:NextInteger(1, 3) do
		local edge = shore(angle + rng:NextNumber(-0.1, 0.1))
		if edge then
			pier(edge, angle + math.pi + rng:NextNumber(-0.5, 0.5))
		end
	end
	local built, tries = 0, 0
	while built < houses and tries < houses * 14 do
		tries += 1
		local bearing = rng:NextNumber(0, 6.28)
		local d = reach * rng:NextNumber() ^ 0.7
		local p = heart + out * reach * 0.35 + Vector3.new(math.cos(bearing) * d, 0, math.sin(bearing) * d)
		local name = ({ "HouseA", "HouseB", "HouseB", "HouseC", "HouseC" })[rng:NextInteger(1, 5)]
		if built == 0 then
			name = "Tower"
		end
		local k = rng:NextNumber(1, 1.25)
		local radius = (if name == "HouseA" then 13 elseif name == "Tower" then 10 else 11) * k
		local hit = probe(p.X, p.Z)
		if hit and hit.Material ~= Enum.Material.Water and hit.Position.Y > 1 and hit.Position.Y < 140 and free(hit.Position, radius) then
			local towards = (lakeward + Vector3.new(rng:NextNumber(-0.8, 0.8), 0, rng:NextNumber(-0.8, 0.8))).Unit
			local base = hit.Position - Vector3.new(0, 1.2, 0)
			put("Houses", name, base, face(towards), k)
			claim(hit.Position, radius)
			built += 1
			-- rocks hide the gap a slope leaves under a wall
			local low = probe(p.X + towards.X * radius, p.Z + towards.Z * radius)
			if low and hit.Position.Y - low.Position.Y > 3 then
				put("Cliffs", "Rock" .. ({ "A", "B", "C" })[rng:NextInteger(1, 3)], hit.Position + towards * radius * 0.7 - Vector3.new(0, 7, 0), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.1))
			end
			for _ = 1, rng:NextInteger(1, 4) do
				local q = hit.Position + Vector3.new(rng:NextNumber(-radius, radius), 0, rng:NextNumber(-radius, radius))
				local under = probe(q.X, q.Z)
				if under and under.Material ~= Enum.Material.Water and free(q, 1) then
					local what = ({ "BushA", "BushB", "FlowersP", "FlowersW", "Barrel", "Crate", "LampPost" })[rng:NextInteger(1, 7)]
					put("Props", what, under.Position, rng:NextNumber(0, 6.28), rng:NextNumber(0.7, 1.15))
				end
			end
		end
	end
	for _ = 1, rng:NextInteger(2, 5) do
		local side = Vector3.new(-out.Z, 0, out.X)
		local p = heart + out * reach * rng:NextNumber(0.7, 1.5) + side * reach * rng:NextNumber(-1.1, 1.1)
		local hit = probe(p.X, p.Z)
		if hit and hit.Material ~= Enum.Material.Water and hit.Position.Y < 120 and free(hit.Position, 18) then
			crag(hit.Position, rng:NextNumber(20, 75), lakeward)
		end
	end
	undergrowth(heart + out * reach * 0.35, reach * 1.25, math.floor(reach * 3))
	for _ = 1, 3 do
		local q = heart + Vector3.new(rng:NextNumber(-reach, reach), 0, rng:NextNumber(-reach, reach)) * 0.6
		local under = probe(q.X, q.Z)
		if under and under.Material ~= Enum.Material.Water and free(under.Position, 7) then
			put("Props", "Stall", under.Position, face(lakeward) + rng:NextNumber(-0.7, 0.7))
			claim(under.Position, 7)
		end
	end
end

-- swaps bare ground for grass without changing its shape
local function turf()
	local terrain = workspace.Terrain
	for x = -1536, 1536 - 256, 256 do
		for z = -1536, 1536 - 256, 256 do
			local low = CENTRE + Vector3.new(x, -2, z)
			low = Vector3.new(math.floor(low.X / 4) * 4, -4, math.floor(low.Z / 4) * 4)
			local region = Region3.new(low + Vector3.new(0, 4, 0), low + Vector3.new(256, 164, 256))
			for _, from in { Enum.Material.Ground, Enum.Material.Slate, Enum.Material.Cobblestone } do
				terrain:ReplaceMaterial(region, 4, from, Enum.Material.Grass)
			end
			task.wait()
		end
	end
end

local function shoreline()
	local angle = 0.0
	while angle < 6.28 do
		local edge = shore(angle)
		if edge then
			local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
			local side = Vector3.new(-out.Z, 0, out.X)
			for _ = 1, rng:NextInteger(1, 4) do
				local p = edge + out * rng:NextNumber(-10, 6) + side * rng:NextNumber(-12, 12)
				local pick = rng:NextNumber()
				if free(p, 4) then
					if pick < 0.35 then
						put("Shore", "Reeds", Vector3.new(p.X, 0, p.Z), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.6))
					elseif pick < 0.55 then
						put("Shore", "Lilies", Vector3.new(p.X - out.X * 8, 0, p.Z - out.Z * 8), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.4))
					elseif pick < 0.8 then
						put("Shore", "Rock" .. ({ "A", "B", "C" })[rng:NextInteger(1, 3)], Vector3.new(p.X, rng:NextNumber(-4, 1), p.Z), rng:NextNumber(0, 6.28), rng:NextNumber(0.5, 1.5))
					else
						put("Shore", "BushA", p, rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.4))
					end
				end
			end
		end
		angle += rng:NextNumber(0.02, 0.05)
	end
end

local function groves(groveCount: number)
	local made = 0
	for _ = 1, groveCount * 6 do
		if made >= groveCount then
			break
		end
		local bearing, r = rng:NextNumber(0, 6.28), rng:NextNumber(720, 1500)
		local heart = CENTRE + Vector3.new(math.cos(bearing) * r, 0, math.sin(bearing) * r)
		if isLand(heart.X, heart.Z) then
			made += 1
			local kind = ({ "OakA", "OakB", "Sakura" })[rng:NextInteger(1, 3)]
			for _ = 1, rng:NextInteger(5, 14) do
				local q = heart + Vector3.new(rng:NextNumber(-45, 45), 0, rng:NextNumber(-45, 45))
				local under = probe(q.X, q.Z)
				if under and under.Material ~= Enum.Material.Water and free(under.Position, 5) then
					put("Trees", if rng:NextNumber() < 0.75 then kind else "OakB", under.Position, rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.8))
					claim(under.Position, 5)
				end
			end
		end
	end
end

-- lantern strings, lamp posts and worn paths tie neighbouring houses together
local function connect()
	local houses = folders.Houses
	if not houses then
		return
	end
	local spots = {}
	for _, h in houses:GetChildren() do
		if h.Name ~= "Tower" then
			table.insert(spots, (h :: Model):GetPivot().Position)
		end
	end
	local terrain = workspace.Terrain
	for i, a in spots do
		local nearest, gap = nil, 70
		for j = i + 1, #spots do
			local d = (spots[j] - a).Magnitude
			if d < gap and d > 24 and math.abs(spots[j].Y - a.Y) < 7 then
				nearest, gap = spots[j], d
			end
		end
		if not nearest then
			continue
		end
		local along = nearest - a
		if rng:NextNumber() < 0.45 then
			local mid = a + along / 2 + Vector3.new(0, 15, 0)
			put("Props", "Garland", mid, math.atan2(-along.Z, along.X), along.Magnitude / (46 * SCALE))
		end
		for t = 0.1, 0.9, 6 / along.Magnitude do
			local p = a + along * t + Vector3.new(rng:NextNumber(-2, 2), 0, rng:NextNumber(-2, 2))
			local hit = probe(p.X, p.Z)
			if hit and hit.Material == Enum.Material.Grass then
				terrain:FillBall(hit.Position - Vector3.new(0, 3.2, 0), 4, Enum.Material.Cobblestone)
			end
		end
		if rng:NextNumber() < 0.5 then
			local p = a + along / 2 + Vector3.new(-along.Z, 0, along.X).Unit * 7
			local hit = probe(p.X, p.Z)
			if hit and hit.Material ~= Enum.Material.Water and free(hit.Position, 2) then
				put("Props", "LampPost", hit.Position, rng:NextNumber(0, 6.28))
				claim(hit.Position, 2)
			end
		end
	end
end

-- the academy on the islet and the winding boardwalk out to it
local function academy()
	local top = probe(CENTRE.X, CENTRE.Z)
	local base = if top then top.Position else CENTRE + Vector3.new(0, 10, 0)
	for i = 0, 5 do
		local bearing = i * 1.19 + 0.4
		local out = Vector3.new(math.cos(bearing), 0, math.sin(bearing))
		crag(base + out * (if i == 0 then 0 else rng:NextNumber(55, 120)), if i == 0 then 48 else rng:NextNumber(12, 34), out)
	end
	put("Houses", "Tower", base + Vector3.new(0, 54, 0), rng:NextNumber(0, 6.28), 2.1)
	for i = 4, 34 do
		local bearing = i * 2.399
		local r = 12 + 6.6 * i * 0.9
		local hit = probe(base.X + math.cos(bearing) * r, base.Z + math.sin(bearing) * r)
		if not hit or hit.Material == Enum.Material.Water or hit.Position.Y < 2 then
			continue
		end
		local radius = if i <= 8 then 10 else 14
		if free(hit.Position, radius) then
			local name = if i <= 8 or i % 7 == 0 then "Tower" else ({ "HouseA", "HouseC", "HouseA" })[rng:NextInteger(1, 3)]
			local k = if i <= 8 then rng:NextNumber(1.25, 1.6) else rng:NextNumber(1, 1.25)
			put("Houses", name, hit.Position - Vector3.new(0, 1, 0), face(hit.Position - base) + rng:NextNumber(-0.3, 0.3), k)
			claim(hit.Position, radius * k)
		end
	end
	undergrowth(base, 190, 420)
	for _ = 1, 40 do
		local bearing, r = rng:NextNumber(0, 6.28), rng:NextNumber(150, 215)
		local p = base + Vector3.new(math.cos(bearing) * r, 0, math.sin(bearing) * r)
		put("Shore", rockName(), Vector3.new(p.X, rng:NextNumber(-3, 3), p.Z), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.8))
	end
	local angle = math.atan2(-0.866185586049, -0.499722453490)
	local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
	local side = Vector3.new(-out.Z, 0, out.X)
	local step = 8 * SCALE - 0.6
	local r = 170
	while r < 760 do
		local sway = math.sin(r / 95) * 26
		local slope = math.cos(r / 95) * 26 / 95
		local at = CENTRE + out * r + side * sway
		local hit = probe(at.X, at.Z)
		if not hit or hit.Material == Enum.Material.Water or hit.Position.Y < 5 then
			local yaw = face((out + side * slope).Unit)
			put("Piers", "Deck", Vector3.new(at.X, 4.6, at.Z), yaw)
			if math.floor(r / step) % 2 == 0 then
				for _, s in { -1, 1 } do
					put("Piers", if math.floor(r / step) % 6 == 0 then "PostLamp" else "PostBare", Vector3.new(at.X, 4, at.Z) + side * s * 6.8, yaw)
				end
			end
		end
		r += step / math.sqrt(1 + slope * slope)
	end
end

-- outcrops and woods up the ridge so the skyline is never a bare slope
local function slopes()
	local made = 0
	for _ = 1, 900 do
		if made >= 120 then
			break
		end
		local bearing, r = rng:NextNumber(0, 6.28), rng:NextNumber(880, 1620)
		local p = CENTRE + Vector3.new(math.cos(bearing) * r, 0, math.sin(bearing) * r)
		local hit = probe(p.X, p.Z)
		if hit and hit.Material ~= Enum.Material.Water and hit.Position.Y > 28 and free(hit.Position, 16) then
			made += 1
			claim(hit.Position, 16)
			local rockSize = rng:NextNumber(1.6, 3.6)
			put("Cliffs", rockName(), hit.Position - Vector3.new(0, 4 * rockSize, 0), rng:NextNumber(0, 6.28), rockSize)
			for _ = 1, rng:NextInteger(1, 4) do
				local q = p + Vector3.new(rng:NextNumber(-28, 28), 0, rng:NextNumber(-28, 28))
				local under = probe(q.X, q.Z)
				if under then
					put("Trees", if rng:NextNumber() < 0.8 then "OakB" else "Sakura", under.Position, rng:NextNumber(0, 6.28), rng:NextNumber(1, 2.2))
				end
			end
		end
	end
	local top = probe(CENTRE.X + 90, CENTRE.Z)
	local base = if top then top.Position else CENTRE + Vector3.new(0, 10, 0)
	for _ = 1, 90 do
		local q = base + Vector3.new(rng:NextNumber(-220, 130), 0, rng:NextNumber(-170, 170))
		local under = probe(q.X, q.Z)
		if under and under.Material ~= Enum.Material.Water and under.Position.Y > 2 and under.Position.Y < 30 and free(under.Position, 3.5) then
			local what = ({ "OakB", "Sakura", "OakB", "Stall", "LampPost", "Barrel", "Crate" })[rng:NextInteger(1, 7)]
			put("Props", what, under.Position, rng:NextNumber(0, 6.28), rng:NextNumber(0.75, 1.15))
			claim(under.Position, 3.5)
		end
	end
end

local function recolour(root: Instance)
	for _, d in root:GetDescendants() do
		if d:IsA("PointLight") then
			d.Color = LAMP
		elseif d:IsA("MeshPart") then
			if d.Name == "Slate" or d.Name == "SlateRed" then
				d.Color = ROOFS[rng:NextInteger(1, #ROOFS)]
			elseif d.Name == "Glow" then
				d.Color = GLASS
			elseif d.Name == "Blossom" then
				local look = d:FindFirstChildOfClass("SurfaceAppearance")
				if look then
					look.Color = BLOSSOM
				end
			end
		end
	end
end

-- the lantern harbour from the dockside showcase, set into the south shore of the lake
local function harbour(): Vector3?
	local edge = shore(math.pi / 2)
	if not edge then
		return nil
	end
	local origin = Vector3.new(CENTRE.X, 0, edge.Z - 160)
	VibeBuild.build({ origin = origin, name = "MoonHarbour", onLake = true, noPeaks = true })
	local root = workspace:FindFirstChild("MoonHarbour")
	if root then
		recolour(root)
	end
	for k = -1, 4 do
		claim(origin + Vector3.new(0, 0, k * 80), 150)
	end
	return origin
end

-- rock stacks, lantern buoys and skiffs so the open lake is never bare
local function lake()
	local causeway = Vector3.new(-0.4997, 0, -0.8662)
	local stacks, boats = 0, 0
	for _ = 1, 700 do
		if stacks >= 14 and boats >= 26 then
			break
		end
		local bearing, r = rng:NextNumber(0, 6.28), rng:NextNumber(230, 720)
		local out = Vector3.new(math.cos(bearing), 0, math.sin(bearing))
		local p = CENTRE + out * r
		if out:Dot(causeway) < 0.75 and not isLand(p.X, p.Z) and free(p, 30) then
			local deep = true
			for _, d in { Vector3.new(34, 0, 0), Vector3.new(-34, 0, 0), Vector3.new(0, 0, 34), Vector3.new(0, 0, -34) } do
				if isLand(p.X + d.X, p.Z + d.Z) then
					deep = false
				end
			end
			if deep and stacks < 14 and rng:NextNumber() < 0.4 then
				stacks += 1
				claim(p, 38)
				crag(Vector3.new(p.X, -12, p.Z), rng:NextNumber(14, 34), out)
			elseif deep and boats < 26 then
				boats += 1
				claim(p, 26)
				put("Piers", "Skiff", Vector3.new(p.X, 0, p.Z), rng:NextNumber(0, 6.28), rng:NextNumber(0.9, 1.2))
			end
		end
	end
end

function MoonVibeBuild.build()
	VibeBuild.variants()
	kit = VibeBuild.loadKit()
	local backup = game:GetService("ServerStorage"):FindFirstChild("HomelandOld") :: Instance
	local old = workspace:FindFirstChild("MoonTown")
	if old then
		old.Name = "MoonTownBoxKit"
		old.Parent = backup
	end
	local previous = workspace:FindFirstChild("MoonVibe")
	if previous then
		previous:Destroy()
	end
	ground.FilterDescendantsInstances = { workspace.Terrain }
	rng = Random.new(2026)
	taken, folders, count = {}, {}, 0
	root = Instance.new("Folder")
	root.Name = "MoonVibe"
	for _, keep in { "MoonmereVillage", "MoonmereDock" } do
		local f = workspace:FindFirstChild(keep)
		if f then
			for _, m in f:GetChildren() do
				if m:IsA("Model") then
					local cf, size = m:GetBoundingBox()
					claim(cf.Position, math.max(size.X, size.Z) / 2 + 3)
				end
			end
		end
	end
	turf()
	local harbourAt = harbour()
	local angle = rng:NextNumber(0, 1)
	while angle < 6.5 do
		village(angle, rng:NextNumber(55, 140), rng:NextInteger(6, 24))
		angle += rng:NextNumber(0.42, 0.95)
	end
	shoreline()
	groves(46)
	academy()
	connect()
	slopes()
	lake()
	root.Parent = workspace
	local houses = root:FindFirstChild("Houses")
	local rocks = root:FindFirstChild("Cliffs")
	if houses and rocks then
		VibeBuild.clearRooms(houses:GetChildren() :: any, rocks)
	end
	return count
end

return MoonVibeBuild
