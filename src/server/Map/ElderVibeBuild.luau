--!strict
-- Elderwood in the dockside sample's style: the world-tree city on its root plateau, the glade town, lake and meadow villages.
-- Run from Studio, not at game start: require(ElderVibeBuild).terrain() once, then require(ElderVibeBuild).build()
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local Shape = require(script.Parent.ElderVibeShape) :: any

local ElderVibeBuild = {}

local CENTRE: Vector3 = Shape.Centre
local terrain = workspace.Terrain
local UP = Vector3.yAxis

-- Elderwood's own terrain slots; 23 to 26 belong to the Forge and the sample
local SLOT = {
	grass = 27, moss = 28, loam = 29, path = 30, flag = 31, rock = 32, cliff = 33, sand = 34, pebble = 35, mud = 36, glade = 37, soil = 38,
}

local function slots()
	terrain:SetMaterialSlot(SLOT.grass, Enum.Material.Grass, "", Color3.fromRGB(86, 138, 56))
	terrain:SetMaterialSlot(SLOT.moss, Enum.Material.LeafyGrass, "", Color3.fromRGB(112, 156, 60))
	terrain:SetMaterialSlot(SLOT.loam, Enum.Material.Ground, "", Color3.fromRGB(138, 114, 78))
	terrain:SetMaterialSlot(SLOT.path, Enum.Material.Ground, "", Color3.fromRGB(164, 134, 94))
	terrain:SetMaterialSlot(SLOT.flag, Enum.Material.Cobblestone, "", Color3.fromRGB(200, 188, 158))
	terrain:SetMaterialSlot(SLOT.rock, Enum.Material.Rock, "", Color3.fromRGB(140, 146, 128))
	terrain:SetMaterialSlot(SLOT.cliff, Enum.Material.Slate, "", Color3.fromRGB(98, 110, 86))
	terrain:SetMaterialSlot(SLOT.sand, Enum.Material.Sand, "", Color3.fromRGB(216, 202, 160))
	terrain:SetMaterialSlot(SLOT.pebble, Enum.Material.Cobblestone, "FA_cobble", Color3.fromRGB(150, 144, 124))
	terrain:SetMaterialSlot(SLOT.mud, Enum.Material.Mud, "", Color3.fromRGB(84, 74, 52))
	terrain:SetMaterialSlot(SLOT.glade, Enum.Material.LeafyGrass, "", Color3.fromRGB(104, 168, 70))
	terrain:SetMaterialSlot(SLOT.soil, Enum.Material.Ground, "", Color3.fromRGB(112, 94, 64))
end
ElderVibeBuild.Slot = SLOT
ElderVibeBuild.slots = slots

-- the east corner keeps its older ground: the dock and the four village buildings stand on it
local function keepOld(x: number, z: number): number
	return math.clamp((x - 860) / 120, 0, 1) * (1 - math.clamp((math.abs(z) - 260) / 120, 0, 1))
end

local function surface(h: number, water: number, slope: number, info: { [string]: number }, x: number, z: number): number
	local n = math.noise(x / 46, z / 46, 3.3) + math.noise(x / 13, z / 13, 5.1) * 0.35
	if h < water - 0.6 then
		if info.inl < 0 then
			return SLOT.sand
		end
		return if n > 0.25 then SLOT.mud else SLOT.pebble
	end
	if slope > 1.15 then
		return if n > 0.3 then SLOT.rock else SLOT.cliff
	end
	if info.bank < 4 and h < water + 3 then
		return if n > 0 then SLOT.mud else SLOT.moss
	end
	if slope > 0.95 then
		return if n > 0.1 then SLOT.rock else SLOT.moss
	elseif slope > 0.7 then
		return SLOT.moss
	end
	if info.inl < 46 and h < 7 then
		return SLOT.sand
	end
	if info.plateau > 0.5 then
		return if n > 0.3 then SLOT.moss elseif n < -0.7 then SLOT.loam else SLOT.glade
	end
	if h > 190 and n > 0 then
		return SLOT.rock
	end
	return if n > 0.05 then SLOT.grass elseif n < -0.62 then SLOT.loam else SLOT.moss
end

local LOW, HIGH = -76, 352

function ElderVibeBuild.terrain()
	slots()
	local half = Shape.Half
	local x0, z0 = CENTRE.X - half, CENTRE.Z - half
	local cells = math.ceil(half * 2 / 4)
	local ny = (HIGH - LOW) // 4
	local CH = 64
	local written = 0
	for ci = 0, cells - 1, CH do
		for cj = 0, cells - 1, CH do
			local nx, nz = math.min(CH, cells - ci), math.min(CH, cells - cj)
			local lo = Vector3.new(x0 + ci * 4, LOW, z0 + cj * 4)
			local region = Region3.new(lo, lo + Vector3.new(nx * 4, ny * 4, nz * 4))
			local old = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy", "LiquidOccupancy" })
			local mats, occ, liq = old.SolidMaterialIndex, old.SolidOccupancy, old.LiquidOccupancy
			-- heights with a one-cell border for slopes
			local hs, ws, infos = {}, {}, {}
			for i = 0, nx + 1 do
				hs[i], ws[i], infos[i] = {}, {}, {}
				for k = 0, nz + 1 do
					local lx = lo.X + (i - 0.5) * 4 - CENTRE.X
					local lz = lo.Z + (k - 0.5) * 4 - CENTRE.Z
					local h, w, info = Shape.sample(lx, lz)
					hs[i][k], ws[i][k], infos[i][k] = h, w, info
				end
			end
			for i = 1, nx do
				for k = 1, nz do
					local lx = lo.X + (i - 0.5) * 4 - CENTRE.X
					local lz = lo.Z + (k - 0.5) * 4 - CENTRE.Z
					local keep = keepOld(lx, lz)
					if keep >= 0.999 then
						continue
					end
					local h, w = hs[i][k], ws[i][k]
					if keep > 0 then
						local top = LOW
						for y = ny, 1, -1 do
							if occ[i][y][k] > 0 then
								top = LOW + (y - 1) * 4 + occ[i][y][k] * 4
								break
							end
						end
						h = h + (top - h) * keep
						if keep > 0.5 then
							w = if top < 0.5 then 0 else -math.huge
						end
					end
					local slope = math.max(math.abs(hs[i + 1][k] - hs[i - 1][k]), math.abs(hs[i][k + 1] - hs[i][k - 1])) / 8
					local mat = surface(h, w, slope, infos[i][k], lx, lz)
					local deep = if slope > 0.7 then SLOT.rock else SLOT.soil
					for y = 1, ny do
						local by = LOW + (y - 1) * 4
						local fill = math.clamp((h - by) / 4, 0, 1)
						if fill > 0 then
							occ[i][y][k] = fill
							mats[i][y][k] = if h - by < 8 then mat elseif h - by < 12 + slope * 16 then (if slope > 0.7 then mat else deep) else deep
						else
							occ[i][y][k] = 0
							mats[i][y][k] = 0
						end
						local wet = math.clamp((w - by) / 4, 0, 1)
						liq[i][y][k] = if wet > 0 and fill < 1 then wet else 0
					end
				end
			end
			terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = mats, SolidOccupancy = occ, LiquidOccupancy = liq })
			written += 1
			task.wait()
		end
	end
	return written
end

-- ================================================================ the build

local KIT = 121837508493951
local SCALE = 1.6
local FALL_TEXTURE = "rbxassetid://137011369076839"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"

local TEX: { [string]: number } = {
	leaves = 98514387800402,
	leaves_fine = 85305255509373,
	vine = 100466183103562,
	flowers_pink = 81057870942438,
	flowers_white = 106034884840722,
	blossom = 134949379720669,
}
local BASE: { [string]: Enum.Material } = {
	stone = Enum.Material.Brick,
	cobble = Enum.Material.Cobblestone,
	plank = Enum.Material.WoodPlanks,
	slate = Enum.Material.Slate,
	rock = Enum.Material.Rock,
	bark = Enum.Material.Wood,
}
local NEON: { [string]: Color3 } = {
	Glow = Color3.fromRGB(240, 172, 92),
	Spirit = Color3.fromRGB(130, 255, 190),
	Rune = Color3.fromRGB(120, 228, 255),
}
-- roof colour by who holds the building: teal magic and money and faith, red neutral, orange sword houses, brown unclaimed
local ROOFS: { [string]: { Color3 } } = {
	magic = { Color3.fromRGB(58, 140, 142), Color3.fromRGB(48, 124, 134), Color3.fromRGB(70, 152, 140) },
	neutral = { Color3.fromRGB(156, 64, 50), Color3.fromRGB(138, 54, 46), Color3.fromRGB(148, 72, 54) },
	swords = { Color3.fromRGB(204, 110, 46), Color3.fromRGB(186, 96, 40) },
	unclaimed = { Color3.fromRGB(116, 88, 62), Color3.fromRGB(98, 78, 58) },
}
local LAMP = Color3.fromRGB(255, 184, 104)
local SPIRIT_LIGHT = Color3.fromRGB(120, 255, 180)
local RUNE_LIGHT = Color3.fromRGB(110, 214, 255)

type Opts = { roof: string?, pad: boolean?, keep: boolean?, slack: number?, below: number?, above: number?, where: string? }
type Mark = { kind: string, cf: CFrame, r: number }

local Data: any
local kit: { [string]: MeshPart }
local rng = Random.new(2112)
local root: Folder
local folders: { [string]: Folder } = {}
local count = 0
local grid: { [number]: { { any } } } = {}
local GRID = 64
local ground = RaycastParams.new()
ground.FilterType = Enum.RaycastFilterType.Include
local stats = { buildings = 0, enterable = 0, seats = 0, npcs = 0, bridges = 0, trees = 0, flora = 0 }
local foot: { [string]: { number } } = {}
local doors: { { any } } = {}
local treeBase = 0

local function W(x: number, z: number): Vector3
	return CENTRE + Vector3.new(x, 0, z)
end

local function face(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function pick<T>(list: { T }): T
	return list[rng:NextInteger(1, #list)]
end

local function probe(p: Vector3): RaycastResult?
	local h = Shape.sample(p.X - CENTRE.X, p.Z - CENTRE.Z)
	return workspace:Raycast(Vector3.new(p.X, math.max(h, 0) + 60, p.Z), Vector3.new(0, -200, 0), ground)
end

local function dry(hit: RaycastResult?): boolean
	return hit ~= nil and hit.Material ~= Enum.Material.Water and hit.Position.Y > 2
end

local function onGround(p: Vector3): Vector3?
	local hit = probe(p)
	if dry(hit) then
		return (hit :: RaycastResult).Position
	end
	return nil
end

local function cellKey(i: number, j: number): number
	return i * 100000 + j
end

local function free(p: Vector3, r: number): boolean
	local ci, cj = math.floor(p.X / GRID), math.floor(p.Z / GRID)
	local span = math.ceil((r + 70) / GRID)
	for i = ci - span, ci + span do
		for j = cj - span, cj + span do
			local list = grid[cellKey(i, j)]
			if list then
				for _, t in list do
					local q: Vector3 = t[1]
					if (p.X - q.X) ^ 2 + (p.Z - q.Z) ^ 2 < (r + t[2]) ^ 2 then
						return false
					end
				end
			end
		end
	end
	return true
end

local function claim(p: Vector3, r: number)
	local k = cellKey(math.floor(p.X / GRID), math.floor(p.Z / GRID))
	local list = grid[k]
	if not list then
		list = {}
		grid[k] = list
	end
	table.insert(list, { p, math.min(r, 70) })
end

-- big claims are split into rings of smaller discs so the grid lookup span stays small
local function claimWide(p: Vector3, r: number)
	if r <= 60 then
		claim(p, r)
		return
	end
	for rr = 0, r, 50 do
		local n = math.max(1, math.floor(2 * math.pi * rr / 50))
		for i = 1, n do
			local a = i / n * math.pi * 2
			claim(p + Vector3.new(math.cos(a) * rr, 0, math.sin(a) * rr), 40)
		end
	end
end

local function group(name: string): Folder
	local f = folders[name]
	if not f then
		f = Instance.new("Folder")
		f.Name = name
		f.Parent = root
		folders[name] = f
	end
	return f
end

-- ---------------------------------------------------------------- pieces

local function dress(part: MeshPart, mat: string)
	part.Anchored = true
	part.CanTouch = false
	part.TextureID = ""
	local card = Data.cards[mat]
	if card then
		part.Material = Enum.Material.SmoothPlastic
		part.Color = Color3.new(1, 1, 1)
		part.DoubleSided = true
		part.CanCollide = false
		part.CanQuery = false
		part.CastShadow = mat ~= "Vine" and mat ~= "Wisteria" and mat ~= "Fern"
		local look = Instance.new("SurfaceAppearance")
		look.AlphaMode = Enum.AlphaMode.Transparency
		look.ColorMap = "rbxassetid://" .. TEX[card[1]]
		look.Color = Color3.fromRGB(card[2], card[3], card[4])
		look.Parent = part
		return
	end
	local info = Data.mats[mat]
	part.Color = Color3.fromRGB(info.tint[1], info.tint[2], info.tint[3])
	local neon = NEON[mat]
	if neon then
		part.Material = Enum.Material.Neon
		part.Color = neon
		part.CanCollide = false
		part.CastShadow = false
		part.CanQuery = false
	elseif info.tex:sub(1, 1) == "@" then
		part.Material = (Enum.Material :: any)[info.tex:sub(2)]
		if mat == "Water" then
			part.Transparency = 0.35
			part.CanCollide = false
		elseif mat == "Sail" or mat == "Cloth" or mat == "ClothRed" or mat == "RockFar" then
			part.DoubleSided = true
		end
	elseif info.tex ~= "" then
		part.Material = BASE[info.tex]
		part.MaterialVariant = "FA_" .. info.tex
	else
		part.Material = Enum.Material.SmoothPlastic
	end
end

local function pointLight(parent: BasePart, at: Vector3, color: Color3, range: number, bright: number)
	local a = Instance.new("Attachment")
	a.Name = "Lamp"
	a.Parent = parent
	a.WorldPosition = at
	local l = Instance.new("PointLight")
	l.Color = color
	l.Range = range
	l.Brightness = bright
	l.Shadows = false
	l.Parent = a
end

local function holder(name: string, at: CFrame, parent: Instance, size: Vector3?): Part
	local h = Instance.new("Part")
	h.Name = name
	h.Anchored = true
	h.CanCollide = false
	h.CanQuery = false
	h.CanTouch = false
	h.CastShadow = false
	h.Transparency = 1
	h.Size = size or Vector3.one
	h.CFrame = at
	h.Parent = parent
	return h
end

local function marksOf(name: string, at: CFrame, k: number): { Mark }
	local out: { Mark } = {}
	local list = Data.marks[name]
	if list then
		for _, m in list do
			local cf = at * CFrame.new(Vector3.new(m[2], m[3], m[4]) * k * SCALE) * CFrame.Angles(0, m[5], 0)
			table.insert(out, { kind = m[1], cf = cf, r = m[3] * k * SCALE })
		end
	end
	return out
end

-- one kit piece at a full CFrame; k scales it
local function piece(name: string, at: CFrame, k: number): Model
	local data = Data.pieces[name]
	assert(data, "no piece " .. name)
	local model = Instance.new("Model")
	model.Name = name
	local first: BasePart? = nil
	for _, mesh in data.meshes do
		local mat: string = mesh[1]
		local source = kit[name .. "__" .. mat]
		assert(source, "missing mesh " .. name .. "__" .. mat)
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = mat
		dress(part, mat)
		part.Size = source.Size * k * SCALE
		part.CFrame = at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * k * SCALE)
		part.Parent = model
		if not first or mat == "Glow" then
			first = part
		end
	end
	local boxes = Data.colliders[name]
	if boxes then
		for _, mesh in model:GetChildren() do
			(mesh :: BasePart).CanCollide = false
		end
		-- a tree's high limbs are out of reach, only its trunk and roots need to stop a player
		local tall = name == "EFir" or name == "ETreeA" or name == "ETreeB" or name == "ETreeC" or name == "ETreeD"
		for _, box in boxes do
			if tall and box[2] - box[5] / 2 > 5 then
				continue
			end
			local wall = Instance.new("Part")
			wall.Name = "Collider"
			wall.Anchored = true
			wall.CanTouch = false
			wall.CastShadow = false
			wall.Transparency = 1
			wall.Size = Vector3.new(box[4], box[5], box[6]) * k * SCALE
			wall.CFrame = at * CFrame.new(Vector3.new(box[1], box[2], box[3]) * k * SCALE) * CFrame.Angles(0, box[7], 0) * CFrame.Angles(0, 0, box[8])
			wall.Parent = model
		end
	end
	local base = first :: BasePart
	local magic = name == "ETower" or name == "EShrine" or name == "EWaystone" or name == "ESwordStone"
	for _, l in data.lights or {} do
		pointLight(base, at:PointToWorldSpace(Vector3.new(l[1], l[2], l[3]) * k * SCALE), if magic then RUNE_LIGHT else LAMP, 20 * math.min(k, 1.4), 1.5)
	end
	for _, l in data.spirits or {} do
		pointLight(base, at:PointToWorldSpace(Vector3.new(l[1], l[2], l[3]) * k * SCALE), SPIRIT_LIGHT, 18 * math.min(k, 1.6), 1.3)
	end
	for _, s in data.smoke or {} do
		local h = holder("Chimney", at * CFrame.new(Vector3.new(s[1], s[2], s[3]) * k * SCALE), model)
		local puff = Instance.new("ParticleEmitter")
		puff.Texture = SMOKE
		puff.Color = ColorSequence.new(Color3.fromRGB(200, 196, 186), Color3.fromRGB(150, 150, 146))
		puff.Size = NumberSequence.new(1.2 * k, 6 * k)
		puff.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.6, 0.85), NumberSequenceKeypoint.new(1, 1) })
		puff.Lifetime = NumberRange.new(5, 8)
		puff.Rate = 1.5
		puff.Speed = NumberRange.new(2, 3.5)
		puff.Acceleration = Vector3.new(0.8, 0.4, -0.3)
		puff.Rotation = NumberRange.new(0, 360)
		puff.RotSpeed = NumberRange.new(-15, 15)
		puff.Parent = h
	end
	for _, m in marksOf(name, at, k) do
		if m.kind == "Seat" then
			local seat = Instance.new("Seat")
			seat.Name = "Seat"
			seat.Anchored = true
			seat.CanCollide = false
			seat.Transparency = 1
			seat.Size = Vector3.new(2, 0.4, 2)
			seat.CFrame = m.cf * CFrame.new(0, -0.2, 0)
			seat.Parent = model
			stats.seats += 1
		elseif m.kind == "Npc" or m.kind == "Counter" then
			local spot = holder(if m.kind == "Npc" then "NpcSpot" else "Counter", m.cf + UP * (if m.kind == "Npc" then 3 else 0), model, Vector3.new(1, 1, 1))
			spot:SetAttribute("Elderwood", true)
			if m.kind == "Npc" then
				stats.npcs += 1
				pointLight(spot, spot.Position + UP * 4, Color3.fromRGB(255, 194, 128), 22, 0.75)
			end
		elseif m.kind == "Door" then
			table.insert(doors, { name, m.cf.Position })
		end
	end
	local props = Data.props[name]
	if props then
		local box = Instance.new("Folder")
		box.Name = "Props"
		box.Parent = model
		for _, prop in props do
			piece(prop[1], at * CFrame.new(Vector3.new(prop[2], prop[3], prop[4]) * k * SCALE) * CFrame.Angles(0, prop[5], 0), k).Parent = box
		end
	end
	return model
end

local function tint(model: Model, roof: string?)
	if not roof then
		return
	end
	local colour = pick(ROOFS[roof])
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") and d.Name == "Slate" then
			d.Color = colour
		end
	end
end

local function place(where: string, name: string, at: CFrame, k: number?, roof: string?): Model
	local size = k or 1
	local model = piece(name, at, size)
	tint(model, roof)
	model:SetAttribute("Size", size)
	model.Parent = group(where)
	count += 1
	if count % 20 == 0 then
		task.wait()
	end
	return model
end

local function put(where: string, name: string, pos: Vector3, yaw: number, k: number?, roof: string?): Model
	return place(where, name, CFrame.new(pos) * CFrame.Angles(0, yaw, 0), k, roof)
end

-- footprint across and deep in studs at size 1, from the piece's colliders (or meshes)
local function footprint(name: string): { number }
	local f = foot[name]
	if f then
		return f
	end
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	local boxes = Data.colliders[name]
	if boxes then
		for _, b in boxes do
			local c = Vector3.new(b[1], b[2], b[3])
			local r = math.max(b[4], b[6]) / 2
			if b[2] - b[5] / 2 < 1.5 then
				lo = lo:Min(c - Vector3.new(r, 0, r))
				hi = hi:Max(c + Vector3.new(r, 0, r))
			end
		end
	end
	if lo.X > hi.X then
		for _, m in Data.pieces[name].meshes do
			local src = kit[name .. "__" .. m[1]]
			if src then
				local c = Vector3.new(m[2], m[3], m[4])
				lo = lo:Min(c - src.Size / 2)
				hi = hi:Max(c + src.Size / 2)
			end
		end
	end
	f = { (hi.X - lo.X) * SCALE, (hi.Z - lo.Z) * SCALE }
	foot[name] = f
	return f
end

-- ---------------------------------------------------------------- terrain helpers

local function repaint(low: Vector3, high: Vector3, pickSlot: (Vector3, number) -> number?)
	local region = Region3.new(low, high):ExpandToGrid(4)
	local v = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" })
	local size = v.Size
	local corner = region.CFrame.Position - region.Size / 2
	local index, occ = v.SolidMaterialIndex, v.SolidOccupancy
	local changed = false
	for x = 1, size.X do
		for z = 1, size.Z do
			for y = size.Y, 1, -1 do
				if occ[x][y][z] > 0 then
					for d = 0, 2 do
						local yy = y - d
						if yy >= 1 and occ[x][yy][z] > 0 then
							local s = pickSlot(corner + Vector3.new(x - 0.5, yy - 0.5, z - 0.5) * 4, index[x][yy][z])
							if s and s ~= index[x][yy][z] then
								index[x][yy][z] = s
								changed = true
							end
						end
					end
					break
				end
			end
		end
	end
	if changed then
		terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = index, SolidOccupancy = occ })
	end
end

local function paintDisc(p: Vector3, radius: number, slot: number, keepRock: boolean?)
	repaint(p - Vector3.new(radius, 14, radius), p + Vector3.new(radius, 12, radius), function(at: Vector3, current: number): number?
		if keepRock and (current == SLOT.rock or current == SLOT.cliff) then
			return nil
		end
		local d = flat(at - p).Magnitude
		if d < radius - 1 + math.noise(at.X / 9, at.Z / 9) * 2.5 then
			return slot
		end
		return nil
	end)
end

-- level ground under a building so no terrain shows inside a room; the skirt is painted as packed earth
local function pad(cf: CFrame, across: number, deep: number, base: number)
	local level = CFrame.new(cf.Position.X, 0, cf.Position.Z) * cf.Rotation
	terrain:FillBlock(level + Vector3.new(0, base - 10, 0), Vector3.new(across - 2, 14, deep - 2), Enum.Material.Ground)
	terrain:FillBlock(level + Vector3.new(0, base + 22, 0), Vector3.new(across - 2, 50, deep - 2), Enum.Material.Air)
	repaint(Vector3.new(cf.Position.X, base, cf.Position.Z) - Vector3.new(across, 12, across), Vector3.new(cf.Position.X, base, cf.Position.Z) + Vector3.new(across, 6, across), function(_: Vector3, cur: number): number?
		return if cur < SLOT.grass then SLOT.loam else nil
	end)
end

-- ---------------------------------------------------------------- buildings

local DOORS: { [string]: boolean } = {}

-- places a building centred at c with its front toward `front`; returns the model or nil when the ground is wrong
local function building(name: string, c: Vector3, front: Vector3, k: number, opts: Opts?): Model?
	if not Data.pieces[name] then
		return nil
	end
	local o: Opts = opts or {}
	local f = footprint(name)
	local across, deep = f[1] * k, f[2] * k
	local radius = math.max(across, deep) * 0.5 + 1.5
	if not o.keep and not free(c, radius) then
		return nil
	end
	local yaw = face(front)
	local turn = CFrame.Angles(0, yaw, 0)
	local high, low = -math.huge, math.huge
	for _, off in { Vector3.zero, Vector3.new(across / 2, 0, deep / 2), Vector3.new(-across / 2, 0, deep / 2), Vector3.new(across / 2, 0, -deep / 2), Vector3.new(-across / 2, 0, -deep / 2) } do
		local hit = probe(c + turn:VectorToWorldSpace(off))
		if not dry(hit) then
			return nil
		end
		local y = (hit :: RaycastResult).Position.Y
		high, low = math.max(high, y), math.min(low, y)
	end
	if high - low > (o.slack or 8) or (o.below and high > o.below) or (o.above and low < o.above) then
		return nil
	end
	local base = high - 0.4
	local cf = CFrame.new(c.X, base, c.Z) * turn
	if o.pad ~= false then
		pad(cf, across, deep, base)
	end
	local model = place(o.where or "Buildings", name, cf, k, o.roof)
	claim(c, radius)
	stats.buildings += 1
	local entered = false
	for _, m in marksOf(name, cf, k) do
		if m.kind == "Door" then
			entered = true
			-- steps down from the door when the ground falls away in front of it
			local out = flat(m.cf.Position - c)
			out = if out.Magnitude > 0.1 then out.Unit else turn.LookVector
			local hit = probe(m.cf.Position + out * 3)
			local drop = if hit then m.cf.Position.Y - hit.Position.Y else 0
			if drop > 1.4 and Data.pieces.EStairs then
				local s = math.clamp(drop / (6 * 0.55 * SCALE), 0.3, 1.6)
				local run = 6 * 1.4 * SCALE * s
				local footAt = m.cf.Position + out * (run + 0.6)
				put("Props", "EStairs", Vector3.new(footAt.X, m.cf.Position.Y - 6 * 0.55 * SCALE * s, footAt.Z), face(out), s)
			end
		end
	end
	if entered then
		stats.enterable += 1
		DOORS[name] = true
	end
	return model
end

local MIX: { [string]: { { any } } } = {
	glade = { { "EHouseA", 4, "neutral" }, { "EHouseD", 3, "neutral" }, { "EHouseC", 3, "unclaimed" }, { "EHouseB", 3, "neutral" }, { "EHouseE", 2, "magic" }, { "ERootHouse", 1, "magic" } },
	market = { { "EHouseD", 4, "neutral" }, { "EHouseA", 3, "magic" }, { "EHouseE", 2, "magic" }, { "EHouseB", 2, "swords" }, { "EHouseC", 1, "neutral" } },
	swords = { { "EHouseA", 3, "swords" }, { "EHouseD", 3, "swords" }, { "EHouseB", 2, "swords" }, { "EHouseC", 2, "neutral" } },
	terrace = { { "EHouseE", 3, "magic" }, { "EHouseA", 3, "neutral" }, { "EHouseB", 3, "neutral" }, { "ERootHouse", 2, "magic" }, { "EHouseC", 2, "unclaimed" } },
	roots = { { "ERootHouse", 5, "magic" }, { "EHouseB", 2, "magic" }, { "EHouseC", 2, "neutral" }, { "EHouseE", 1, "magic" } },
	meadow = { { "EHouseC", 5, "unclaimed" }, { "EHouseB", 4, "neutral" }, { "EHouseA", 3, "neutral" }, { "ERootHouse", 1, "unclaimed" }, { "EHouseD", 1, "neutral" }, { "ETreeHouse", 1, "unclaimed" } },
	lake = { { "EHouseC", 3, "neutral" }, { "EHouseA", 3, "neutral" }, { "EHouseB", 3, "unclaimed" }, { "EHouseD", 2, "neutral" } },
	vale = { { "EHouseE", 4, "magic" }, { "ERootHouse", 3, "magic" }, { "EHouseB", 3, "magic" }, { "EHouseC", 2, "neutral" }, { "ETreeHouse", 1, "magic" } },
	west = { { "EHouseB", 3, "unclaimed" }, { "EHouseC", 3, "unclaimed" }, { "EHouseA", 2, "neutral" }, { "EHouseD", 1, "swords" } },
}

local function choose(mix: string): (string, string?)
	local list = MIX[mix]
	local total = 0
	for _, e in list do
		if Data.pieces[e[1]] then
			total += e[2]
		end
	end
	local roll = rng:NextNumber() * total
	for _, e in list do
		if Data.pieces[e[1]] then
			roll -= e[2]
			if roll <= 0 then
				return e[1], e[3]
			end
		end
	end
	return list[1][1], list[1][3]
end

local FLORA_NEAR = { "EFern", "EFernB", "EBushE", "EGrass", "EGlowFlower", "EFern", "EGrass" }
local YARD: { [string]: { string } } = {
	glade = { "EBarrel", "ECrate", "EPlanter", "EBench", "EGardenBed" },
	market = { "EBarrel", "ECrate", "ECart", "EPlanter", "EBannerM" },
	swords = { "EBarrel", "ECrate", "EBannerS", "EBench" },
	terrace = { "EPlanter", "EHerbRack", "EBench", "EGardenBed" },
	roots = { "EHerbRack", "EPlanter", "EGlowShroom", "EChimes" },
	meadow = { "EGardenBed", "EFence", "EHerbRack", "EBarrel", "ECart", "EFence" },
	lake = { "EBarrel", "ECrate", "EBench", "EPlanter" },
	vale = { "EChimes", "EWaystone", "EHerbRack", "EPlanter" },
	west = { "EBarrel", "ECrate", "EFence", "EGardenBed" },
}

local function has(name: string): boolean
	return Data.pieces[name] ~= nil
end

-- the ground round a house: a prop or two, then ferns and flowers against the walls so no bare earth shows
local function yard(model: Model, mix: string)
	local cf, size = model:GetBoundingBox()
	for _ = 1, rng:NextInteger(1, 2) do
		local side = if rng:NextNumber() < 0.5 then -1 else 1
		local off = Vector3.new(side * (size.X / 2 + rng:NextNumber(2.5, 5)), 0, rng:NextNumber(-size.Z / 3, size.Z / 3))
		local p = (cf * CFrame.new(off)).Position
		local g = onGround(p)
		local name = pick(YARD[mix])
		if g and has(name) and free(p, 2.6) then
			put("Props", name, g, face(flat(cf.Position - p)) + rng:NextNumber(-0.3, 0.3), rng:NextNumber(0.9, 1.05))
			claim(p, 2.6)
		end
	end
	for _ = 1, rng:NextInteger(3, 6) do
		local edge = rng:NextInteger(1, 4)
		local u = rng:NextNumber(-0.5, 0.5)
		local off = if edge == 1 then Vector3.new(size.X / 2 + 1.2, 0, u * size.Z)
			elseif edge == 2 then Vector3.new(-size.X / 2 - 1.2, 0, u * size.Z)
			elseif edge == 3 then Vector3.new(u * size.X, 0, size.Z / 2 + 1.2)
			else Vector3.new(u * size.X * 0.4 + size.X * 0.3, 0, -size.Z / 2 - 1.2)
		local p = (cf * CFrame.new(off)).Position
		local g = onGround(p)
		local name = pick(FLORA_NEAR)
		if g and has(name) then
			put("Flora", name, g, rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.2))
			stats.flora += 1
		end
	end
end

-- ---------------------------------------------------------------- streets

type Street = { pts: { Vector3 }, half: number, mix: string, length: number }

local function street(ab: { { number } }, half: number, mix: string): Street
	local raw = {}
	for _, q in ab do
		table.insert(raw, W(q[1], q[2]))
	end
	local pts = {}
	for i = 1, #raw - 1 do
		local p0, p1, p2, p3 = raw[math.max(i - 1, 1)], raw[i], raw[i + 1], raw[math.min(i + 2, #raw)]
		local n = math.max(2, math.floor((p2 - p1).Magnitude / 6))
		for s = 0, n - 1 do
			local t = s / n
			local t2, t3 = t * t, t * t * t
			table.insert(pts, 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
		end
	end
	table.insert(pts, raw[#raw])
	local length = 0
	for i = 2, #pts do
		length += (pts[i] - pts[i - 1]).Magnitude
	end
	return { pts = pts, half = half, mix = mix, length = length }
end

local function along(s: Street, t: number): (Vector3, Vector3)
	local run = 0
	for i = 2, #s.pts do
		local d = (s.pts[i] - s.pts[i - 1]).Magnitude
		if run + d >= t then
			local f = (t - run) / d
			return s.pts[i - 1]:Lerp(s.pts[i], f), (s.pts[i] - s.pts[i - 1]).Unit
		end
		run += d
	end
	return s.pts[#s.pts], (s.pts[#s.pts] - s.pts[#s.pts - 1]).Unit
end

-- town streets are flagstone with a worn earth edge, lanes are packed earth
local function pave(s: Street, slot: number)
	for t = 0, s.length, 6 do
		local p = along(s, t)
		local hit = probe(p)
		if dry(hit) then
			local at = (hit :: RaycastResult).Position
			if slot == SLOT.flag then
				paintDisc(at, s.half + 2.5, SLOT.path, true)
			end
			paintDisc(at, s.half, slot, true)
		end
		claim(p, s.half + 1)
	end
end

local function lamps(s: Street, gapLo: number, gapHi: number)
	local t, side = rng:NextNumber(0, 16), 1
	while t < s.length do
		local p, dir = along(s, t)
		local normal = Vector3.new(-dir.Z, 0, dir.X) * side
		local q = p + normal * (s.half + 1.2)
		local g = onGround(q)
		if g and free(q, 1.6) then
			put("Props", "ELamp", g, face(-normal), 1)
			claim(q, 1.6)
		end
		side = -side
		t += rng:NextNumber(gapLo, gapHi)
	end
end

local function frontage(s: Street, density: number)
	for _, side in { -1, 1 } do
		local t = rng:NextNumber(4, 18)
		while t < s.length - 6 do
			local p, dir = along(s, t)
			local normal = Vector3.new(-dir.Z, 0, dir.X) * side
			local name, roof = choose(s.mix)
			local k = rng:NextNumber(0.98, 1.15)
			local f = footprint(name)
			local setback = s.half + f[2] * k / 2 + rng:NextNumber(2, 7)
			local c = p + normal * setback + dir * rng:NextNumber(-2, 2)
			local front = (-normal + dir * rng:NextNumber(-0.2, 0.2)).Unit
			local model = if rng:NextNumber() < density then building(name, c, front, k, { roof = roof }) else nil
			if model then
				yard(model, s.mix)
				t += f[1] * k + rng:NextNumber(3, 12)
			else
				t += rng:NextNumber(6, 14)
			end
		end
	end
end

-- houses filling the ground between streets in loose clusters; reach shapes an ellipse
local function infill(centre: Vector3, reach: number, amount: number, mix: string, faceTo: Vector3?, opts: Opts?)
	local made, tries = 0, 0
	while made < amount and tries < amount * 14 do
		tries += 1
		local a = rng:NextNumber(0, math.pi * 2)
		local r = math.sqrt(rng:NextNumber()) * reach
		local cluster = centre + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)
		for _ = 1, rng:NextInteger(2, 4) do
			local p = cluster + Vector3.new(rng:NextNumber(-30, 30), 0, rng:NextNumber(-30, 30))
			local name, roof = choose(mix)
			local towards = if faceTo then flat(faceTo - p) else Vector3.new(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1))
			if towards.Magnitude < 1e-3 then
				towards = Vector3.xAxis
			end
			local o: Opts = table.clone(opts or {})
			o.roof = roof
			local m = building(name, p, towards.Unit + Vector3.new(rng:NextNumber(-0.35, 0.35), 0, rng:NextNumber(-0.35, 0.35)), rng:NextNumber(0.95, 1.15), o)
			if m then
				made += 1
				yard(m, mix)
			end
		end
	end
	return made
end

local function plaza(centre: Vector3, radius: number, slot: number)
	for r = 0, radius, 12 do
		local n = math.max(1, math.floor(2 * math.pi * r / 14))
		for i = 1, n do
			local a = i / n * math.pi * 2 + r
			local p = centre + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)
			local hit = probe(p)
			if dry(hit) then
				paintDisc((hit :: RaycastResult).Position, 10, slot, true)
			end
		end
		task.wait()
	end
	paintDisc((onGround(centre) or centre), radius + 4, SLOT.path, true)
	for r = 0, radius, 12 do
		local n = math.max(1, math.floor(2 * math.pi * r / 14))
		for i = 1, n do
			local a = i / n * math.pi * 2 + r
			local p = centre + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)
			local hit = probe(p)
			if dry(hit) then
				paintDisc((hit :: RaycastResult).Position, 10, slot, true)
			end
		end
	end
end

local function drop(where: string, name: string, p: Vector3, yaw: number, k: number?, r: number?): Model?
	local g = onGround(p)
	if not g or not free(p, r or 2) or not has(name) then
		return nil
	end
	claim(p, r or 2)
	return put(where, name, g, yaw, k)
end

-- ---------------------------------------------------------------- water

local function attach(part: BasePart, cf: CFrame): Attachment
	local a = Instance.new("Attachment")
	a.Parent = part
	a.WorldCFrame = cf
	return a
end

local function fade(head: number, body: number, tail: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, head),
		NumberSequenceKeypoint.new(0.12, body),
		NumberSequenceKeypoint.new(0.85, body),
		NumberSequenceKeypoint.new(1, tail),
	})
end

local function sheet(part: BasePart, top: Vector3, foot0: Vector3, out: Vector3, w0: number, w1: number, color: Color3, alpha: number, speed: number, length: number, z: number)
	local beam = Instance.new("Beam")
	beam.Attachment0 = attach(part, CFrame.fromMatrix(top, out, UP))
	beam.Attachment1 = attach(part, CFrame.fromMatrix(foot0, -UP, out))
	beam.CurveSize0 = math.max(flat(foot0 - top).Magnitude * 1.1, 2)
	beam.CurveSize1 = (top.Y - foot0.Y) * 0.5
	beam.Segments = 16
	beam.FaceCamera = true
	beam.Texture = FALL_TEXTURE
	beam.TextureMode = Enum.TextureMode.Static
	beam.TextureLength = length
	beam.TextureSpeed = speed
	beam.Width0, beam.Width1 = w0, w1
	beam.Color = ColorSequence.new(color)
	beam.Transparency = fade(math.min(alpha + 0.2, 1), alpha, math.min(alpha + 0.35, 1))
	beam.LightInfluence = 0.55
	beam.LightEmission = 0.25
	beam.Brightness = 1.4
	beam.ZOffset = z
	beam.Parent = part
end

local function emitter(parent: Instance, texture: string, rate: number, life: NumberRange, size: NumberSequence, alpha: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = texture
	e.Rate = rate
	e.Lifetime = life
	e.Size = size
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, alpha), NumberSequenceKeypoint.new(1, 1) })
	e.Color = ColorSequence.new(Color3.fromRGB(232, 250, 244))
	e.LightInfluence = 0.7
	e.Parent = parent
	return e
end

local function falls()
	local parent = group("Water")
	for i, f in Shape.Falls do
		local out = Vector3.new(f[5], 0, f[6]).Unit
		local lip = W(f[1], f[2])
		-- the lip and the plunge pool are found on the carved ground, not assumed
		local run = 0
		local top = Vector3.new(lip.X, f[3] + 0.3, lip.Z)
		for d = 4, 90, 3 do
			local hit = probe(lip + out * d)
			if hit and hit.Position.Y < f[4] + 3 then
				run = d
				break
			end
		end
		run = math.max(run, 18)
		local footAt = Vector3.new(lip.X, f[4] + 0.4, lip.Z) + out * (run + 4)
		local width = f[7] * 1.15
		local part = holder("Fall" .. i, CFrame.new(lip), parent)
		local r = Random.new(i * 7)
		sheet(part, top, footAt, out, width * 0.9, width * 1.25, Color3.fromRGB(110, 206, 206), 0.12, 0.5, 30, 0)
		sheet(part, top - out * 0.3, footAt - out * 0.8, out, width * 0.66, width * 1.0, Color3.fromRGB(196, 240, 236), 0.08, 0.85, 19, 0.4)
		for j = 1, 3 do
			local side = Vector3.new(-out.Z, 0, out.X) * width * ((j - 2) * 0.3 + r:NextNumber(-0.08, 0.08))
			local thin = width * r:NextNumber(0.1, 0.2)
			sheet(part, top + side - out * 0.5, footAt + side * 1.2 - out * 1.4, out, thin, thin * 2.2, Color3.new(1, 1, 1), 0.04, r:NextNumber(1.1, 1.6), r:NextNumber(9, 15), 0.8 + j * 0.1)
		end
		local base = holder("Splash", CFrame.lookAt(footAt, footAt + out), parent, Vector3.new(width, 0.4, 4))
		local drops = emitter(base, SMOKE, 18, NumberRange.new(0.6, 1.1), NumberSequence.new(1, 3), 0.25)
		drops.Speed = NumberRange.new(8, 16)
		drops.SpreadAngle = Vector2.new(40, 40)
		drops.Acceleration = Vector3.new(0, -30, 0)
		local foam = emitter(base, SMOKE, 5, NumberRange.new(2, 3), NumberSequence.new(width * 0.25, width * 0.6), 0.45)
		foam.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
		foam.Speed = NumberRange.new(0.05, 0.1)
		foam.Rotation = NumberRange.new(0, 360)
		local mist = emitter(base, SMOKE, 4, NumberRange.new(3, 5), NumberSequence.new(width * 0.5, width * 1.4), 0.78)
		mist.Speed = NumberRange.new(1, 4)
		mist.SpreadAngle = Vector2.new(65, 65)
		mist.Rotation = NumberRange.new(0, 360)
		mist.RotSpeed = NumberRange.new(-12, 12)
		local glints = emitter(base, SPARKLE, 3, NumberRange.new(1.5, 2.5), NumberSequence.new(0.6, 0), 0.2)
		glints.Speed = NumberRange.new(2, 6)
		glints.SpreadAngle = Vector2.new(60, 60)
		glints.LightEmission = 1
		glints.Color = ColorSequence.new(Color3.fromRGB(190, 255, 220))
		claim(footAt, width)
		claim(lip, width)
	end
end

-- fireflies over still water and in the glades
local function motes(at: Vector3, size: Vector3, rate: number)
	local h = holder("Motes", CFrame.new(at), group("Water"), size)
	local e = Instance.new("ParticleEmitter")
	e.Texture = SPARKLE
	e.Color = ColorSequence.new(Color3.fromRGB(210, 255, 170), Color3.fromRGB(140, 255, 200))
	e.LightEmission = 1
	e.LightInfluence = 0
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, 0.35), NumberSequenceKeypoint.new(0.7, 0.3), NumberSequenceKeypoint.new(1, 0) })
	e.Lifetime = NumberRange.new(4, 7)
	e.Rate = rate
	e.Speed = NumberRange.new(0.3, 1)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Acceleration = Vector3.new(0, 0.15, 0)
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	e.Parent = h
end

-- ---------------------------------------------------------------- bridges and giant trees

local BRIDGE_SEG = 8 * SCALE

local function ropeBridge(a: Vector3, b: Vector3)
	local span = (b - a).Magnitude
	local sag = span * 0.045
	local n = math.max(2, math.ceil(span / BRIDGE_SEG))
	local function at(t: number): Vector3
		return a:Lerp(b, t) - UP * sag * 4 * t * (1 - t)
	end
	for i = 0, n - 1 do
		local p, q = at(i / n), at((i + 1) / n)
		local x = (q - p).Unit
		local y = (UP - x * x.Y).Unit
		local cf = CFrame.fromMatrix((p + q) / 2, x, y)
		place("Bridges", "ERopeBridge", cf, (q - p).Magnitude / BRIDGE_SEG + 0.02)
	end
	local dir = flat(b - a).Unit
	for _, e in { { a, dir }, { b, -dir } } do
		local yaw = face(Vector3.new(-e[2].Z, 0, e[2].X))
		put("Bridges", "EBridgePost", e[1] - e[2] * 0.6, yaw, 1)
	end
	stats.bridges += 1
end

type Giant = { pos: Vector3, deck: Vector3, gaps: { Vector3 }, used: { boolean }, yaw: number }

-- a giant tree with its winding stair and a deck; the deck's bridge gaps open along local +X and -X
local function giant(p: Vector3, towards: Vector3, k: number): Giant?
	if not has("EGiant") or not has("EGiantDeck") then
		return nil
	end
	local g = onGround(p)
	if not g then
		return nil
	end
	local yaw = face(Vector3.new(towards.Z, 0, -towards.X))
	local cf = CFrame.new(g - UP * 0.6) * CFrame.Angles(0, yaw, 0)
	place("Canopy", "EGiant", cf, k)
	local deckAt: Vector3 = g
	for _, m in marksOf("EGiantStair", cf, 1) do
		if m.kind == "Top" then
			deckAt = m.cf.Position
		end
	end
	place("Canopy", "EGiantStair", cf, 1)
	local deck = place("Canopy", "EGiantDeck", CFrame.new(deckAt) * CFrame.Angles(0, yaw, 0), 1)
	local gaps = {}
	for _, m in marksOf("EGiantDeck", CFrame.new(deckAt) * CFrame.Angles(0, yaw, 0), 1) do
		if m.kind == "Bridge" then
			table.insert(gaps, m.cf.Position)
		elseif m.kind == "Pod" and has("EPod") then
			place("Canopy", "EPod", m.cf, 1, "neutral")
		end
	end
	claimWide(g, 22 * k)
	stats.trees += 1
	deck:SetAttribute("Deck", true)
	return { pos = g, deck = deckAt, gaps = gaps, used = { false, false }, yaw = yaw }
end

local function closeGaps(list: { Giant })
	for _, gi in list do
		for i, gap in gi.gaps do
			if not gi.used[i] and has("EDeckGate") then
				local out = flat(gap - gi.deck).Unit
				put("Canopy", "EDeckGate", gi.deck, math.atan2(out.Z, -out.X), 1)
			end
		end
	end
end

local function nearestGap(gi: Giant, to: Vector3): number
	local best, bi = -math.huge, 1
	for i, gap in gi.gaps do
		local d = flat(gap - gi.deck).Unit:Dot(flat(to - gi.deck).Unit)
		if d > best and not gi.used[i] then
			best, bi = d, i
		end
	end
	return bi
end

local function link(a: Giant, b: Giant)
	local ia, ib = nearestGap(a, b.deck), nearestGap(b, a.deck)
	a.used[ia], b.used[ib] = true, true
	ropeBridge(a.gaps[ia], b.gaps[ib])
end

-- ---------------------------------------------------------------- the elder tree

local TREE = W(Shape.Tree.X, Shape.Tree.Z)
local treeCF: CFrame
local treeMarks: { Mark } = {}

local function elderTree()
	-- a level root floor round the trunk
	local samples = {}
	for i = 0, 11 do
		local a = i / 12 * math.pi * 2
		local g = onGround(TREE + Vector3.new(math.cos(a), 0, math.sin(a)) * 120)
		if g then
			table.insert(samples, g.Y)
		end
	end
	table.sort(samples)
	treeBase = samples[math.max(1, #samples // 2)] or Shape.PlateauY
	terrain:FillCylinder(CFrame.new(TREE.X, treeBase + 40, TREE.Z), 80, 205, Enum.Material.Air)
	terrain:FillCylinder(CFrame.new(TREE.X, treeBase - 12, TREE.Z), 24, 205, Enum.Material.LeafyGrass)
	repaint(TREE + Vector3.new(-215, treeBase - 12, -215), TREE + Vector3.new(215, treeBase + 6, 215), function(at: Vector3, cur: number): number?
		if cur >= SLOT.grass then
			return nil
		end
		local n = math.noise(at.X / 30, at.Z / 30, 8.8)
		return if n > 0.25 then SLOT.moss elseif n < -0.45 then SLOT.loam else SLOT.glade
	end)
	-- the walkway's foot looks down the avenue toward the glade town
	local footLocal = Vector3.zero
	for _, m in Data.marks.EGreatWalk do
		if m[1] == "Foot" then
			footLocal = Vector3.new(m[2], 0, m[4])
		end
	end
	local want = flat(W(250, 20) - TREE).Unit
	local yaw = face(want) - face(footLocal.Unit)
	treeCF = CFrame.new(TREE.X, treeBase - 0.3, TREE.Z) * CFrame.Angles(0, yaw, 0)
	for _, name in { "EGreatRoots", "EGreatTrunk", "EGreatWalk", "EGreatLimbs", "EGreatCanopy" } do
		local m = place("Landmarks", name, treeCF, 1)
		m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		for _, mk in marksOf(name, treeCF, 1) do
			table.insert(treeMarks, mk)
		end
	end
	claimWide(TREE, 150)
	for _, mk in treeMarks do
		if mk.kind == "Root" then
			claim(mk.cf.Position, mk.r + 6)
		end
	end
	-- cabins on the landings, the crown terrace and the limb tips
	for _, mk in treeMarks do
		if mk.kind == "Foot" or mk.kind == "Top" then
			root:SetAttribute("Tree" .. mk.kind, mk.cf.Position)
		end
		if mk.kind == "Pod" and has("EPod") then
			place("Tree", "EPod", mk.cf, 1, if mk.cf.Position.Y > treeBase + 200 then "magic" else "neutral")
		elseif mk.kind == "Shrine" and has("EShrine") then
			place("Tree", "EShrine", mk.cf, 0.9, "magic")
		end
	end
end

local function treeFoot(): Vector3
	for _, mk in treeMarks do
		if mk.kind == "Foot" then
			return mk.cf.Position
		end
	end
	return TREE + Vector3.new(130, 0, 0)
end

-- giants on the plateau carry decks at the first landing's height, joined to the tree by long rope bridges
local function plateauGiants(): { Giant }
	local list: { Giant } = {}
	for _, mk in treeMarks do
		if mk.kind == "Bridge" then
			local dir = flat(mk.cf.Position - TREE).Unit
			for d = 300, 215, -12 do
				local p = TREE + dir * d
				local g = onGround(p)
				if g and math.abs(g.Y - treeBase) < 10 then
					local gi = giant(p, -dir, 1)
					if gi then
						local i = nearestGap(gi, mk.cf.Position)
						gi.used[i] = true
						ropeBridge(mk.cf.Position + dir * 0.5, gi.gaps[i])
						table.insert(list, gi)
					end
					break
				end
			end
		end
	end
	return list
end

-- ---------------------------------------------------------------- districts

local SQUARE = W(232, 12)

local function avenue(): Street
	local foot0 = treeFoot()
	local f = foot0 - CENTRE
	local s = street({ { 214, 14 }, { 140, 6 }, { 60, -6 }, { -20, -22 }, { -90, -36 }, { f.X + 18, f.Z + 2 }, { f.X + 2, f.Z } }, 10, "terrace")
	-- the avenue climbs the terraces on a smoothed ramp: it follows the ground, cut and built up only where a step is too steep
	local y0 = (onGround(s.pts[1]) or s.pts[1]).Y
	local y1 = foot0.Y
	local hs = {}
	local n = math.floor(s.length / 4)
	for i = 0, n do
		local p = along(s, i * 4)
		hs[i] = (onGround(p) or p + UP * y0).Y
	end
	hs[0], hs[n] = y0, y1
	for _ = 1, 4 do
		local sm = {}
		for i = 0, n do
			local sum, c = 0, 0
			for j = math.max(0, i - 7), math.min(n, i + 7) do
				sum += hs[j]
				c += 1
			end
			sm[i] = sum / c
		end
		sm[0], sm[n] = y0, y1
		hs = sm
	end
	for _ = 1, 3 do
		for i = 1, n do
			hs[i] = math.clamp(hs[i], hs[i - 1] - 1.2, hs[i - 1] + 1.2)
		end
		for i = n - 1, 0, -1 do
			hs[i] = math.clamp(hs[i], hs[i + 1] - 1.2, hs[i + 1] + 1.2)
		end
		hs[0], hs[n] = y0, y1
	end
	for i = 0, n do
		local t = i * 4
		local p, dir = along(s, t)
		local y = hs[i]
		local cf = CFrame.lookAt(Vector3.new(p.X, 0, p.Z), Vector3.new(p.X, 0, p.Z) + dir)
		terrain:FillBlock(cf + UP * (y + 26), Vector3.new(s.half * 2 + 8, 52, 6), Enum.Material.Air)
		terrain:FillBlock(cf + UP * (y - 8), Vector3.new(s.half * 2 + 14, 16, 6), Enum.Material.Ground)
		if i % 10 == 0 then
			task.wait()
		end
	end
	for t = 0, s.length, 16 do
		local p = along(s, t)
		repaint(p + Vector3.new(-20, y0 - 30, -20), p + Vector3.new(20, y1 + 20, 20), function(_: Vector3, cur: number): number?
			return if cur < SLOT.grass then SLOT.moss else nil
		end)
	end
	pave(s, SLOT.flag)
	return s
end

local function elderHall()
	if not has("EHall") then
		return
	end
	local foot0 = treeFoot()
	local dir = flat(foot0 - TREE).Unit
	local side = Vector3.new(-dir.Z, 0, dir.X)
	for d = 200, 270, 14 do
		for _, sd in { -84, 84, -104, 104, -124, 124, -64, 64 } do
			local p = TREE + dir * d + side * sd
			local hall = building("EHall", p, dir - side * 0.3 * math.sign(sd), 1.0, { roof = "magic", slack = 16, where = "Landmarks" })
			if hall then
				hall.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
				return
			end
		end
	end
	warn("no ground for the Elder Hall")
end

local function rootVillage()
	-- dwellings between the great roots and along the plateau rim
	local made = 0
	for i = 1, 400 do
		if made >= 34 then
			break
		end
		local a = rng:NextNumber(0, math.pi * 2)
		local d = rng:NextNumber(165, 300)
		local p = TREE + Vector3.new(math.cos(a), 0, math.sin(a)) * d
		local name, roof = choose("roots")
		local m = building(name, p, flat(TREE - p).Unit + Vector3.new(rng:NextNumber(-0.4, 0.4), 0, rng:NextNumber(-0.4, 0.4)), rng:NextNumber(0.95, 1.15), { roof = roof, above = treeBase - 12, slack = 6 })
		if m then
			made += 1
			yard(m, "roots")
		end
	end
	-- a ring path round the roots, lamps and spirit glow along it
	local ring = {}
	for i = 0, 24 do
		local a = i / 24 * math.pi * 2
		local r = 232 + math.noise(i * 0.4, 3.1) * 20
		local q = TREE + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r) - CENTRE
		table.insert(ring, { q.X, q.Z })
	end
	local s = street(ring, 5, "roots")
	for t = 0, s.length, 6 do
		local p = along(s, t)
		local g = onGround(p)
		if g and math.abs(g.Y - treeBase) < 14 then
			paintDisc(g, s.half, SLOT.path, true)
		end
	end
	lamps(s, 40, 60)
	for i = 1, 170 do
		local a = rng:NextNumber(0, math.pi * 2)
		local p = TREE + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(130, 300)
		local list = if i % 6 == 0 then { "EChimes", "EWaystone", "EMossRockA", "EBench" } else { "EGlowShroom", "EGlowFlower", "EFern", "EFernB", "EBushE", "EGrass", "EFern" }
		drop("Flora", pick(list), p, rng:NextNumber(0, 6.28), rng:NextNumber(0.9, 1.4), 2)
	end
	-- mage spires along the cliff rim, looking out to sea
	local spires = 0
	for i = 1, 120 do
		if spires >= 4 then
			break
		end
		local a = rng:NextNumber(math.pi * 0.55, math.pi * 1.45)
		local dir = Vector3.new(math.cos(a), 0, math.sin(a))
		for d = 320, 230, -10 do
			local p = TREE + dir * d
			local g = onGround(p)
			if g and math.abs(g.Y - treeBase) < 12 then
				if building("ETower", p, dir, rng:NextNumber(1.1, 1.4), { roof = "magic", where = "Landmarks", slack = 10 }) then
					spires += 1
				end
				break
			end
		end
	end
	motes(TREE + UP * (treeBase + 12), Vector3.new(420, 20, 420), 24)
end

local function market()
	plaza(SQUARE, 56, SLOT.flag)
	claim(SQUARE, 14)
	local g = onGround(SQUARE) :: Vector3
	if has("ESwordStone") then
		put("Landmarks", "ESwordStone", g - UP * 0.5, face(flat(TREE - SQUARE)) + 0.4, 1.3)
	end
	for i = 0, 6 do
		local a = i * 0.9 + 0.3 + rng:NextNumber(-0.15, 0.15)
		local p = SQUARE + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(20, 26)
		drop("Props", if i % 3 == 0 then "EBannerM" elseif i % 3 == 1 then "ELampStone" else "EBannerS", p, face(flat(SQUARE - p)), 1, 2.5)
	end
	for _ = 1, 14 do
		local a = rng:NextNumber(0, 6.28)
		local p = SQUARE + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(34, 50)
		if has("EStall") then
			building("EStall", p, flat(SQUARE - p), rng:NextNumber(0.95, 1.1), { pad = false, roof = pick({ "magic", "neutral", "swords" }) })
		end
	end
	drop("Props", "EWell", SQUARE + Vector3.new(30, 0, -26), 0.4, 1.1, 4)
	-- the tea pavilion and the guild towers frame the square
	if has("EPavilion") then
		building("EPavilion", SQUARE + Vector3.new(-6, 0, 74), Vector3.new(0, 0, -1), 1.1, { roof = "magic", where = "Landmarks" })
	end
	for _, e in { { 70, -62, 1.25 }, { -58, -70, 1.1 } } do
		building("ETower", SQUARE + Vector3.new(e[1], 0, e[2]), flat(SQUARE - (SQUARE + Vector3.new(e[1], 0, e[2]))), e[3], { roof = "magic", where = "Landmarks" })
	end
	for _ = 1, 30 do
		local p = SQUARE + Vector3.new(rng:NextNumber(-50, 50), 0, rng:NextNumber(-50, 50))
		drop("Props", pick({ "EBarrel", "ECrate", "ECart", "EBench", "EPlanter", "ECrate" }), p, rng:NextNumber(0, 6.28), nil, 2.5)
	end
	motes(g + UP * 6, Vector3.new(120, 10, 120), 6)
end

local function lake()
	local c = W(330, 395)
	-- piers out from the north shore, by the town
	for _, e in { { 300, 278, 0.15 }, { 398, 290, -0.25 } } do
		local start = W(e[1], e[2])
		local dir = (c - start) * Vector3.new(1, 0, 1)
		dir = (dir.Unit + Vector3.new(e[3], 0, 0)).Unit
		local shore: Vector3? = nil
		for d = -20, 40, 2 do
			local hit = probe(start + dir * d)
			if hit and hit.Material == Enum.Material.Water then
				shore = start + dir * (d - 6)
				break
			end
		end
		if shore then
			local water = 41 + CENTRE.Y
			for i = 0, 6 do
				local p = (shore :: Vector3) + dir * i * 8 * SCALE
				put("Piers", "Deck", Vector3.new(p.X, water + 3.8, p.Z), face(dir) + rng:NextNumber(-0.03, 0.03))
				local side = Vector3.new(-dir.Z, 0, dir.X)
				if i % 2 == 0 then
					for _, s in { -1, 1 } do
						put("Piers", if i % 4 == 0 then "PostLamp" else "PostBare", p + side * s * 6.6 + Vector3.new(0, water + 3.2 - p.Y, 0), face(dir))
					end
				end
				claim(p, 8)
			end
			local tip = (shore :: Vector3) + dir * 7 * 8 * SCALE
			put("Piers", "Skiff", Vector3.new(tip.X, water, tip.Z) + Vector3.new(-dir.Z, 0, dir.X) * 14, face(dir) + 0.2, 1)
		end
	end
	-- lily pads, willows on the banks, fireflies over the water
	for _ = 1, 60 do
		local a = rng:NextNumber(0, 6.28)
		local p = c + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(40, 118)
		local hit = probe(p)
		if hit and hit.Material == Enum.Material.Water and has("ELilyPads") then
			put("Flora", "ELilyPads", hit.Position + UP * 0.05, rng:NextNumber(0, 6.28), rng:NextNumber(0.9, 1.6))
		end
	end
	motes(c + UP * (41 + 5), Vector3.new(220, 8, 220), 14)
end

-- willows and lilies wherever the land meets still or running water
local function banks()
	local made = 0
	for _ = 1, 6000 do
		if made >= 140 then
			break
		end
		local x, z = rng:NextNumber(-1250, 1250), rng:NextNumber(-1250, 1250)
		local _, w, info = Shape.sample(x, z)
		if info.bank > 2 and info.bank < 14 and w > 1 and info.inl > 60 then
			local p = W(x, z)
			local g = onGround(p)
			if g and free(p, 6) and has("ETreeC") then
				put("Trees", "ETreeC", g - UP * 0.4, rng:NextNumber(0, 6.28), rng:NextNumber(0.85, 1.25))
				claim(p, 6)
				made += 1
				stats.trees += 1
			end
		elseif info.bank < -3 and info.bank > -14 and w > 1 and rng:NextNumber() < 0.35 then
			local hit = probe(W(x, z))
			if hit and hit.Material == Enum.Material.Water and has("ELilyPads") then
				put("Flora", "ELilyPads", hit.Position + UP * 0.05, rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.3))
			end
		end
	end
end

local function footbridges()
	if not has("EFootBridge") then
		return
	end
	for _, river in Shape.Rivers do
		local pts = river.pts
		for i = 1, #pts - 1 do
			if river.falls[i] or pts[i][4] > 22 or pts[i + 1][4] > 22 then
				continue
			end
			local a, b = pts[i], pts[i + 1]
			local mid = W((a[1] + b[1]) / 2, (a[2] + b[2]) / 2)
			local dir = Vector3.new(b[1] - a[1], 0, b[2] - a[2]).Unit
			local across = Vector3.new(-dir.Z, 0, dir.X)
			local half = (a[4] + b[4]) / 2
			local k = math.clamp((half * 2 + 10) / (18 * SCALE), 0.8, 1.6)
			local e1, e2 = onGround(mid + across * (half + 8)), onGround(mid - across * (half + 8))
			if e1 and e2 and math.abs(e1.Y - e2.Y) < 6 and free(mid, 6) and (i % 2 == 0) then
				local y = math.max(e1.Y, e2.Y) - 0.3
				place("Bridges", "EFootBridge", CFrame.fromMatrix(Vector3.new(mid.X, y, mid.Z), across, UP), k)
				claim(mid, 10)
				paintDisc(e1, 4, SLOT.path, true)
				paintDisc(e2, 4, SLOT.path, true)
			end
		end
	end
end

-- the canopy village: giants in the old wood under the south cliff, linked by rope bridges
local function canopyVillage()
	local spots = { { -190, 420 }, { -110, 470 }, { -40, 420 }, { -120, 560 }, { -240, 520 }, { -30, 540 }, { -200, 620 } }
	local list: { Giant } = {}
	for i, s in spots do
		local p = W(s[1], s[2])
		local nextAt = if spots[i + 1] then W(spots[i + 1][1], spots[i + 1][2]) else W(spots[1][1], spots[1][2])
		local gi = giant(p, flat(nextAt - p).Unit, 1)
		if gi then
			table.insert(list, gi)
		end
	end
	for i = 1, #list - 1 do
		local a, b = list[i], list[i + 1]
		if flat(a.deck - b.deck).Magnitude < 180 and math.abs(a.deck.Y - b.deck.Y) < 30 then
			link(a, b)
		end
	end
	closeGaps(list)
	-- the floor of the old wood: ferns, glowing mushrooms, logs
	for _ = 1, 160 do
		local p = W(rng:NextNumber(-300, 40), rng:NextNumber(360, 680))
		drop("Flora", pick({ "EFern", "EFernB", "EGlowShroom", "EFern", "ELog", "EStump", "EMossRockA", "EMossRockB", "EGlowFlower" }), p, rng:NextNumber(0, 6.28), rng:NextNumber(0.85, 1.3), 2)
		stats.flora += 1
	end
	motes(W(-130, 520) + UP * 90, Vector3.new(260, 30, 260), 16)
end

local function hamlet(c: Vector3, reach: number, amount: number, mix: string, roads: { { { number } } }, opts: Opts?)
	for _, r in roads do
		local s = street(r, 5, mix)
		pave(s, SLOT.path)
		frontage(s, 0.55)
		lamps(s, 46, 70)
	end
	infill(c, reach, amount, mix, nil, opts)
end

-- ---------------------------------------------------------------- the wilds

local function wilds()
	local made = { trees = 0, rocks = 0, flora = 0 }
	local TREES = 1300
	for _ = 1, 26000 do
		if made.trees >= TREES and made.flora >= 2400 then
			break
		end
		local x, z = rng:NextNumber(-1300, 1300), rng:NextNumber(-1300, 1300)
		local h, w, info = Shape.sample(x, z)
		if info.inl < 30 or h < w + 0.5 or keepOld(x, z) > 0.5 then
			continue
		end
		-- groves and clearings: the wood thickens and thins with a slow noise
		local dense = math.noise(x / 260, z / 260, 4.4) * 1.3 + math.noise(x / 90, z / 90, 6.6) * 0.5
		local p = W(x, z)
		local hit = probe(p)
		if not dry(hit) then
			continue
		end
		local at = (hit :: RaycastResult).Position
		local m = (hit :: RaycastResult).Material
		if m == Enum.Material.Brick or m == Enum.Material.Cobblestone then
			continue
		end
		local e = probe(p + Vector3.new(8, 0, 0))
		local n = probe(p + Vector3.new(0, 0, 8))
		local slope = if e and n then math.max(math.abs(e.Position.Y - at.Y), math.abs(n.Position.Y - at.Y)) / 8 else 1
		if slope > 0.9 then
			if made.rocks < 260 and free(at, 8) and rng:NextNumber() < 0.4 then
				put("Rocks", pick({ "EMossRockA", "EMossRockB", "EMossRockC" }), at - UP * 2, rng:NextNumber(0, 6.28), rng:NextNumber(0.9, 1.6))
				claim(at, 8)
				made.rocks += 1
			end
			continue
		end
		if made.trees < TREES and dense > -0.35 and rng:NextNumber() < 0.45 + dense * 0.4 and free(at, 6) then
			local north = z < -420 or x < -800 or h > 175
			local name = if north then pick({ "EFir", "EFir", "EFir", "ETreeA", "ETreeB" })
				elseif info.bank < 22 and w > 0 then pick({ "ETreeC", "ETreeD", "ETreeA" })
				else pick({ "ETreeA", "ETreeA", "ETreeB", "ETreeD", "ETreeD", "ETreeB", "EFir" })
			if dense > 0.7 and rng:NextNumber() < 0.04 and free(at, 26) then
				name = "EGiant"
			end
			if has(name) then
				put("Trees", name, at - UP * 0.5, rng:NextNumber(0, 6.28), if name == "EGiant" then rng:NextNumber(0.85, 1.05) else rng:NextNumber(0.8, 1.35))
				claim(at, if name == "EGiant" then 22 elseif name == "ETreeD" then 4 else 6)
				made.trees += 1
				stats.trees += 1
			end
		elseif made.flora < 2400 and free(at, 1.5) then
			local name = if dense > 0.2 then pick({ "EFern", "EFernB", "EFern", "EGlowShroom", "ELog", "EStump", "EMossRockA", "EBushE" })
				else pick({ "EGrass", "EGrass", "EBushE", "EGlowFlower", "EFern", "EMossRockB", "EGrass" })
			if has(name) then
				put("Flora", name, at - UP * 0.2, rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.4))
				made.flora += 1
				stats.flora += 1
			end
		end
		if (made.trees + made.flora) % 40 == 0 then
			task.wait()
		end
	end
	return made
end

-- ---------------------------------------------------------------- build

function ElderVibeBuild.build(kitId: number?)
	local VibeBuild = require(script.Parent.VibeBuild) :: any
	Data = require(script.Parent.ElderVibeData) :: any
	VibeBuild.variants()
	local vibe = VibeBuild.loadKit()
	kit = {}
	if kitId == -1 then
		-- a dry run before the kit is uploaded: plain blocks the size of each mesh
		for name, data in Data.pieces do
			for _, m in data.meshes do
				local part = Instance.new("MeshPart")
				part.Name = name .. "__" .. m[1]
				part.Size = Vector3.new(m[5] or 1, m[6] or 1, m[7] or 1)
				kit[part.Name] = part
			end
		end
	else
		local model = InsertService:LoadAsset(kitId or KIT)
		for _, d in model:GetDescendants() do
			if d:IsA("MeshPart") then
				kit[d.Name] = d
			end
		end
	end
	-- the dockside kit's piers and boats are reused on the lake
	for name, part in vibe do
		if name:match("^Deck__") or name:match("^Post") or name:match("^Skiff__") then
			kit[name] = part
		end
	end
	local VibeData = require(script.Parent.VibeData) :: any
	for _, name in { "Deck", "PostLamp", "PostBare", "Skiff" } do
		if VibeData.pieces[name] and not Data.pieces[name] then
			Data.pieces[name] = VibeData.pieces[name]
			Data.colliders[name] = VibeData.colliders[name]
			for _, mesh in VibeData.pieces[name].meshes do
				if not Data.mats[mesh[1]] then
					Data.mats[mesh[1]] = VibeData.mats[mesh[1]]
				end
			end
		end
	end
	local backup = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local old = workspace:FindFirstChild("ElderTown")
	if old and backup then
		old.Name = "ElderTownBoxKit"
		old.Parent = backup
	end
	local previous = workspace:FindFirstChild("ElderVibe")
	if previous then
		previous:Destroy()
	end
	ground.FilterDescendantsInstances = { workspace.Terrain }
	rng = Random.new(2112)
	grid, folders, count, foot, doors, treeMarks = {}, {}, 0, {}, {}, {}
	stats = { buildings = 0, enterable = 0, seats = 0, npcs = 0, bridges = 0, trees = 0, flora = 0 }
	root = Instance.new("Folder")
	root.Name = "ElderVibe"
	for _, keep in { "ElderwoodVillage", "ElderwoodDock" } do
		local f = workspace:FindFirstChild(keep)
		if f then
			local list = if f:IsA("Model") and keep == "ElderwoodDock" then { f } else f:GetChildren()
			for _, m in list do
				if m:IsA("Model") then
					local cf, size = m:GetBoundingBox()
					claim(cf.Position, math.max(size.X, size.Z) / 2 + 4)
				end
			end
		end
	end
	slots()
	elderTree()
	local av = avenue()
	elderHall()
	falls()
	for _, f in Shape.Falls do
		claim(W(f[1], f[2]), f[7] + 10)
	end
	market()
	local plateau = plateauGiants()
	closeGaps(plateau)
	rootVillage()
	-- the town's streets out of the square
	local roads = {
		{ { { 232, 12 }, { 262, -80 }, { 246, -180 }, { 206, -290 }, { 170, -420 }, { 140, -560 } }, 8, "market", SLOT.flag },
		{ { { 232, 12 }, { 268, 108 }, { 300, 196 }, { 318, 262 } }, 8, "market", SLOT.flag },
		{ { { 232, 12 }, { 360, 30 }, { 500, 44 }, { 650, 24 }, { 790, 6 }, { 900, -6 } }, 8, "swords", SLOT.flag },
		{ { { 214, 40 }, { 150, 120 }, { 84, 184 }, { 40, 236 } }, 6, "glade", SLOT.path },
		{ { { 300, -40 }, { 410, -130 }, { 520, -196 }, { 640, -230 } }, 6, "glade", SLOT.path },
		{ { { 268, 108 }, { 380, 120 }, { 500, 150 }, { 590, 230 }, { 600, 330 } }, 6, "glade", SLOT.path },
		{ { { 246, -180 }, { 120, -180 }, { 20, -160 }, { -60, -150 } }, 6, "terrace", SLOT.path },
		{ { { 500, 44 }, { 560, 140 }, { 640, 200 } }, 6, "swords", SLOT.path },
	}
	local streets = { av }
	for _, r in roads do
		local s = street(r[1], r[2], r[3])
		pave(s, r[4])
		table.insert(streets, s)
	end
	for _, s in streets do
		frontage(s, if s.mix == "market" or s.mix == "swords" then 0.92 else 0.78)
		lamps(s, 34, 50)
	end
	-- the terraces between the plateau and the square, and the town's back lanes
	infill(W(60, -120), 130, 30, "terrace", TREE, { slack = 6 })
	infill(W(40, 110), 100, 18, "terrace", nil, { slack = 6 })
	infill(W(380, -60), 170, 48, "glade", SQUARE)
	infill(W(420, 140), 120, 28, "glade", nil)
	infill(W(150, -260), 120, 24, "glade", nil)
	lake()
	-- Fernhollow, the meadow village south of the lake
	hamlet(W(260, 720), 210, 46, "meadow", {
		{ { 470, 440 }, { 420, 560 }, { 320, 650 }, { 210, 760 }, { 120, 860 } },
		{ { 120, 620 }, { 260, 690 }, { 400, 790 }, { 470, 880 } },
	})
	if has("EPavilion") then
		building("EPavilion", W(250, 700), Vector3.new(0, 0, -1), 1.0, { roof = "neutral", where = "Landmarks" })
	end
	drop("Props", "EWell", W(300, 690), 1.2, 1, 4)
	-- Mossvale, the mages' hollow in the northern hills
	hamlet(W(110, -720), 160, 30, "vale", {
		{ { 140, -560 }, { 120, -640 }, { 60, -700 }, { 40, -800 }, { 120, -860 } },
		{ { 120, -640 }, { 220, -700 }, { 230, -800 } },
	})
	for _, e in { { 230, -640 }, { -20, -760 } } do
		building("ETower", W(e[1], e[2]), flat(W(110, -720) - W(e[1], e[2])), 1.3, { roof = "magic", where = "Landmarks", slack = 12 })
	end
	-- fisher folk at the west gorge mouth, and a road to the harbour corner
	hamlet(W(-930, -40), 90, 12, "west", { { { -760, -230 }, { -860, -120 }, { -960, -20 }, { -1080, 20 } } })
	hamlet(W(720, 120), 120, 16, "lake", { { { 640, 200 }, { 740, 160 }, { 860, 120 }, { 960, 60 } } })
	canopyVillage()
	footbridges()
	banks()
	local wild = wilds()
	root.Parent = workspace
	local houses = {}
	for _, d in root:GetDescendants() do
		if d:IsA("Model") and (d.Name:match("^EHouse") or d.Name == "ERootHouse") then
			table.insert(houses, d)
		end
	end
	local rocks = root:FindFirstChild("Rocks")
	if rocks then
		VibeBuild.clearRooms(houses, rocks)
	end
	local doorList = Instance.new("Folder")
	doorList.Name = "Doors"
	doorList.Parent = root
	for i, d in doors do
		local h = holder(d[1], CFrame.new(d[2]), doorList)
		h:SetAttribute("Index", i)
	end
	return {
		placed = count, buildings = stats.buildings, enterable = stats.enterable, seats = stats.seats, npcs = stats.npcs,
		bridges = stats.bridges, trees = stats.trees, flora = stats.flora, rocks = wild.rocks, parts = #root:GetDescendants(), treeBase = treeBase,
	}
end

return ElderVibeBuild
