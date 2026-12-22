--!strict
-- Elderwood in the dockside sample's style: the world-tree city on its root plateau, the glade town, lake and meadow villages.
-- Run from Studio, not at game start: require(ElderVibeBuild).build() rewrites the terrain and lays the town street first
local InsertService = game:GetService("InsertService")
local PathfindingService = game:GetService("PathfindingService")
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
	terrain:SetMaterialSlot(SLOT.flag, Enum.Material.Cobblestone, "", Color3.fromRGB(136, 126, 104))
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

local KIT = 133541152406332
local STREET_KIT = 72334138876067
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
local NAN = 0 / 0

type Mark = { kind: string, cf: CFrame, r: number }

local Streets = require(script.Parent.ElderStreets) :: any
local LightPass = require(script.Parent.LightPass) :: any
local Flora = require(script.Parent.Flora) :: any
local Data: any
local kit: { [string]: MeshPart }
local rng = Random.new(2112)
local root: Folder
local count = 0
local ground = RaycastParams.new()
ground.FilterType = Enum.RaycastFilterType.Include
local stats = { buildings = 0, enterable = 0, seats = 0, npcs = 0, bridges = 0, trees = 0, flora = 0, lights = 0 }
local treeBase = 0
-- the spiral ramps and stairs, checked with the pathfinder once the build is done
local climbs: { { model: Model, from: Vector3, to: Vector3, centre: Vector3, reach: number } } = {}

local function W(x: number, z: number): Vector3
	return CENTRE + Vector3.new(x, 0, z)
end

-- a street point in island-local x, z; y is the street level there, or NaN to read it off the ground
local function P(x: number, z: number, y: number?): Vector3
	return Vector3.new(CENTRE.X + x, y or NAN, CENTRE.Z + z)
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

-- the street engine keeps one register of what stands where; everything placed here goes through it
local function free(p: Vector3, r: number): boolean
	return Streets.free(p, r) and not Streets.inZone(p, r + 1) and not Streets.onStreet(p, r) and not Streets.inBox(p, r)
end

local function claim(p: Vector3, r: number)
	Streets.claim(p, r, "old")
end

local function claimWide(p: Vector3, r: number)
	Streets.claim(p, r, "old")
end

local function group(name: string): Folder
	return Streets.group(name)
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

-- a light always sits inside the glowing part that is its source, so no lamp shines from thin air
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
	stats.lights += 1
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

-- a seat that only seats on purpose: touch is off and a short-range prompt sits the player down (SeatService)
local function seat(cf: CFrame, parent: Instance)
	local s = Instance.new("Seat")
	s.Name = "Seat"
	s.Anchored = true
	s.CanCollide = false
	s.CanTouch = false
	s.Transparency = 1
	s.Size = Vector3.new(2, 0.4, 2)
	s.CFrame = cf * CFrame.new(0, -0.2, 0)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "SitPrompt"
	prompt.ActionText = "Sit"
	prompt.ObjectText = ""
	prompt.MaxActivationDistance = 5
	prompt.RequiresLineOfSight = false
	prompt.KeyboardKeyCode = Enum.KeyCode.E
	prompt.Parent = s
	s.Parent = parent
	stats.seats += 1
end

-- the spot in front of the nearest glowing part: interior lights hang in a lantern, never in the air
local function nearestGlow(model: Model, near: Vector3, reach: number): BasePart?
	local best, bd = nil, reach
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and (d.Name == "Glow" or d.Name == "Spirit") then
			local dd = (d.Position - near).Magnitude
			if dd < bd then
				best, bd = d, dd
			end
		end
	end
	return best
end

-- one kit piece at a full CFrame; kv stretches it along its own axes (a number scales it evenly)
local function piece(name: string, at: CFrame, kv: any): Model
	local data = Data.pieces[name]
	assert(data, "no piece " .. name)
	local s: Vector3 = if typeof(kv) == "Vector3" then kv else Vector3.one * (kv or 1)
	local k = s.X
	local u = s * SCALE
	local model = Instance.new("Model")
	model.Name = name
	local first: BasePart? = nil
	for _, mesh in data.meshes do
		local mat: string = mesh[1]
		if Flora.isCard(mat) then
			Flora.card(model, name, mat, at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * u), u, "elder")
			continue
		end
		local source = kit[name .. "__" .. mat]
		assert(source, "missing mesh " .. name .. "__" .. mat)
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = mat
		dress(part, mat)
		part.Size = source.Size * u
		part.CFrame = at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * u)
		part.Parent = model
		if not first or mat == "Glow" then
			first = part
		end
	end
	local boxes = Data.colliders[name]
	if boxes then
		for _, mesh in model:GetChildren() do
			if mesh:IsA("BasePart") then
				mesh.CanCollide = false
			end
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
			local turned = math.abs(math.sin(box[7])) > 0.7
			local su = if turned then Vector3.new(u.Z, u.Y, u.X) else u
			wall.Size = Vector3.new(box[4], box[5], box[6]) * su
			wall.CFrame = at * CFrame.new(Vector3.new(box[1], box[2], box[3]) * u) * CFrame.Angles(0, box[7], 0) * CFrame.Angles(0, 0, box[8])
			wall.Parent = model
		end
	end
	local base = first :: BasePart
	local magic = name == "ETower" or name == "EShrine" or name == "EWaystone" or name == "ESwordStone" or name == "ESShrine"
	for _, l in data.lights or {} do
		local p = at:PointToWorldSpace(Vector3.new(l[1], l[2], l[3]) * u)
		local glow = nearestGlow(model, p, 3 * k) or base
		pointLight(glow, p, if magic then RUNE_LIGHT else LAMP, 20 * math.min(k, 1.4), 1.5)
	end
	for _, l in data.spirits or {} do
		local p = at:PointToWorldSpace(Vector3.new(l[1], l[2], l[3]) * u)
		local glow = nearestGlow(model, p, 3 * k) or base
		pointLight(glow, p, SPIRIT_LIGHT, 18 * math.min(k, 1.6), 1.3)
	end
	for _, sm in data.smoke or {} do
		local h = holder("Chimney", at * CFrame.new(Vector3.new(sm[1], sm[2], sm[3]) * u), model)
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
			seat(m.cf, model)
		elseif m.kind == "Npc" or m.kind == "Counter" then
			local spot = holder(if m.kind == "Npc" then "NpcSpot" else "Counter", m.cf + UP * (if m.kind == "Npc" then 3 else 0), model, Vector3.new(1, 1, 1))
			spot:SetAttribute("Elderwood", true)
			if m.kind == "Npc" then
				stats.npcs += 1
			end
		end
	end
	local props = Data.props[name]
	if props then
		local box = Instance.new("Folder")
		box.Name = "Props"
		box.Parent = model
		for _, prop in props do
			if Data.pieces[prop[1]] then
				piece(prop[1], at * CFrame.new(Vector3.new(prop[2], prop[3], prop[4]) * u) * CFrame.Angles(0, prop[5], 0), k).Parent = box
			end
		end
	end
	model.WorldPivot = at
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

local function place(where: string, name: string, at: CFrame, k: any?, roof: string?): Model
	local model = piece(name, at, k or 1)
	tint(model, roof)
	model:SetAttribute("Size", if typeof(k) == "number" then k else 1)
	model.Parent = group(where)
	count += 1
	if count % 20 == 0 then
		task.wait()
	end
	return model
end

local function put(where: string, name: string, pos: Vector3, yaw: number, k: any?, roof: string?): Model
	return place(where, name, CFrame.new(pos) * CFrame.Angles(0, yaw, 0), k, roof)
end

local function make(name: string, at: CFrame, kv: Vector3): Model
	local model = piece(name, at, kv)
	count += 1
	if count % 20 == 0 then
		task.wait()
	end
	return model
end

local function has(name: string): boolean
	return Data.pieces[name] ~= nil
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
	-- mostly lit by the scene, so after dark a fall reads as moonlit water instead of a glowing blue sheet
	beam.LightInfluence = 0.8
	beam.LightEmission = 0.1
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

-- a tree trunk's collider boxes stand proud of the bark and narrow the stair that winds round it;
-- bring each box's outer face back to the bark, read off the mesh itself
local function fitTrunk(model: Model, centre: Vector3)
	local vis = {}
	for _, d in model:GetChildren() do
		if d:IsA("MeshPart") and d.CanQuery then
			table.insert(vis, d)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = vis
	for _, t in model:GetChildren() do
		if not (t:IsA("BasePart") and t.Name == "Collider") or t.CFrame.UpVector.Y < 0.99 then
			continue
		end
		local off = flat(t.Position - centre)
		if off.Magnitude < 1 then
			continue
		end
		local out = off.Unit
		local radialX = math.abs(t.CFrame.RightVector:Dot(out)) > 0.9
		if not radialX and math.abs(t.CFrame.LookVector:Dot(out)) < 0.9 then
			continue
		end
		local half = (if radialX then t.Size.X else t.Size.Z) / 2
		local inner, outer = off.Magnitude - half, off.Magnitude + half
		local side = Vector3.new(-out.Z, 0, out.X)
		local tw = (if radialX then t.Size.Z else t.Size.X) / 2
		local bark = -math.huge
		for _, o in { Vector3.zero, side * tw * 0.6, -side * tw * 0.6, UP * t.Size.Y * 0.35, -UP * t.Size.Y * 0.35 } do
			local from = Vector3.new(centre.X, t.Position.Y, centre.Z) + o + out * (outer + 12)
			local hit = workspace:Raycast(from, -out * (outer + 12 - inner), params)
			bark = math.max(bark, if hit then flat(hit.Position - centre):Dot(out) else -math.huge)
		end
		if bark > inner + 1 and bark < outer - 0.25 then
			local width = bark - inner
			local mid = centre + out * (inner + width / 2)
			t.Size = if radialX then Vector3.new(width, t.Size.Y, t.Size.Z) else Vector3.new(t.Size.X, t.Size.Y, width)
			t.CFrame = CFrame.fromMatrix(Vector3.new(mid.X, t.Position.Y, mid.Z), t.CFrame.RightVector, t.CFrame.UpVector)
		end
	end
end

type Giant = { pos: Vector3, deck: Vector3, gaps: { Vector3 }, used: { boolean }, yaw: number }

-- a giant tree with its winding stair and a deck; the deck's bridge gaps open along local +X and -X
local function giant(p: Vector3, towards: Vector3, k: number): Giant?
	if not has("EGiant") or not has("EGiantDeck") then
		return nil
	end
	local g = onGround(p)
	if not g or not free(p, 22 * k) then
		return nil
	end
	local yaw = face(Vector3.new(towards.Z, 0, -towards.X))
	local cf = CFrame.new(g - UP * 0.6) * CFrame.Angles(0, yaw, 0)
	local trunk = place("Canopy", "EGiant", cf, k)
	fitTrunk(trunk, g)
	local deckAt: Vector3 = g
	for _, m in marksOf("EGiantStair", cf, 1) do
		if m.kind == "Top" then
			deckAt = m.cf.Position
		end
	end
	local stair = place("Canopy", "EGiantStair", cf, 1)
	local foot = g
	for _, m in marksOf("EGiantStair", cf, 1) do
		if m.kind == "Door" then
			foot = m.cf.Position
		end
	end
	table.insert(climbs, { model = stair, from = foot, to = deckAt, centre = g, reach = 40 })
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
local walkModel: Model? = nil

-- the crown floor's collider boxes run over the last turn of the ramp beneath them, leaving no headroom where
-- the ramp comes up through the stairwell; trim each such box back to the ramp's outer edge
local function openStairwell(walk: Model)
	local floors, ramps = {}, {}
	for _, c in walk:GetChildren() do
		if c:IsA("BasePart") and c.Name == "Collider" then
			if c.CFrame.UpVector.Y > 0.995 and c.Size.X > 20 then
				table.insert(floors, c)
			elseif c.CFrame.UpVector.Y < 0.99 and c.CFrame.UpVector.Y > 0.9 and c.Size.Y < 2 then
				table.insert(ramps, c)
			end
		end
	end
	for _, f in floors do
		local out = flat(f.Position - TREE).Unit
		local fr = flat(f.Position - TREE).Magnitude
		local inner, outer = fr - f.Size.X / 2, fr + f.Size.X / 2
		local cut = inner
		for _, r in ramps do
			local gap = (f.Position.Y - f.Size.Y / 2) - (r.Position.Y + r.Size.Y / 2)
			local local_ = f.CFrame:PointToObjectSpace(r.Position)
			if gap > -2 and gap < 6.5 and math.abs(local_.Z) < f.Size.Z / 2 + 1 and math.abs(local_.X) < f.Size.X / 2 then
				local rr = flat(r.Position - TREE).Magnitude
				cut = math.max(cut, rr + math.max(r.Size.X, r.Size.Z) / 2 * 0.7 + 1.5)
			end
		end
		if cut > inner and cut < outer - 4 then
			local width = outer - cut
			local centre = TREE + out * (cut + width / 2)
			f.Size = Vector3.new(width, f.Size.Y, f.Size.Z)
			f.CFrame = CFrame.fromMatrix(Vector3.new(centre.X, f.Position.Y, centre.Z), f.CFrame.RightVector, f.CFrame.UpVector)
			f:SetAttribute("Stairwell", true)
		end
	end
end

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
		if name == "EGreatWalk" then
			walkModel = m
		elseif name == "EGreatTrunk" then
			fitTrunk(m, TREE)
		end
		for _, mk in marksOf(name, treeCF, 1) do
			table.insert(treeMarks, mk)
		end
	end
	claimWide(TREE, 150)
	local foot, top = TREE, TREE
	for _, mk in treeMarks do
		if mk.kind == "Foot" then
			foot = mk.cf.Position
		elseif mk.kind == "Top" then
			top = mk.cf.Position
		end
	end
	if walkModel then
		table.insert(climbs, { model = walkModel, from = foot, to = top, centre = TREE, reach = 120 })
		openStairwell(walkModel)
	end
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


-- ---------------------------------------------------------------- the town, street first

-- house mixes: name, weight, roof holder
Streets.MIX = {
	market = { { "EShop", 5, "neutral" }, { "EHouseD", 3, "neutral" }, { "EHouseA", 3, "magic" }, { "ETerrace", 2, "neutral" }, { "EHouseE", 1, "magic" }, { "EHerbHall", 1, "magic" } },
	glade = { { "EHouseA", 3, "neutral" }, { "EHouseB", 3, "neutral" }, { "EHouseC", 3, "unclaimed" }, { "ETerrace", 3, "neutral" }, { "EHouseD", 2, "neutral" }, { "EShop", 2, "neutral" }, { "EHouseE", 1, "magic" } },
	swords = { { "EHouseA", 3, "swords" }, { "EHouseD", 3, "swords" }, { "EShop", 2, "swords" }, { "ETerrace", 2, "swords" }, { "EHouseB", 2, "swords" } },
	terrace = { { "ETerrace", 4, "magic" }, { "EHouseE", 3, "magic" }, { "EHouseB", 3, "neutral" }, { "EHouseA", 2, "neutral" }, { "EShop", 2, "magic" }, { "ERootHouse", 1, "magic" } },
	roots = { { "ERootHouse", 4, "magic" }, { "EHouseB", 2, "magic" }, { "ETerrace", 2, "magic" }, { "EHouseE", 2, "magic" }, { "EHerbHall", 1, "magic" }, { "EShop", 1, "magic" } },
	lake = { { "EHouseC", 3, "neutral" }, { "EHouseA", 3, "neutral" }, { "EHouseB", 3, "unclaimed" }, { "ETerrace", 2, "neutral" }, { "EShop", 1, "neutral" } },
	meadow = { { "EHouseC", 4, "unclaimed" }, { "EHouseB", 3, "neutral" }, { "EHouseA", 2, "neutral" }, { "ERootHouse", 1, "unclaimed" }, { "EHerbHall", 1, "unclaimed" }, { "ETerrace", 1, "neutral" } },
	vale = { { "EHouseE", 3, "magic" }, { "ERootHouse", 3, "magic" }, { "EHouseB", 2, "magic" }, { "EHerbHall", 2, "magic" }, { "ETerrace", 2, "magic" } },
}

-- a ring of street points round a centre, the last one back at the first
local function ring(cx: number, cz: number, r: number, from: number, to: number, n: number, wob: number): { Vector3 }
	local pts = {}
	for i = 0, n do
		local a = from + (to - from) * i / n
		local rr = r + math.noise(i * 0.7, r * 0.01, 2.2) * wob
		table.insert(pts, P(cx + math.cos(a) * rr, cz + math.sin(a) * rr))
	end
	return pts
end

-- streets running toward +z have side 1 toward -x; streets running toward +x have side 1 toward +z
local GLADE = {
	name = "GladeTown",
	streets = {
		{ name = "HighLane", width = 11, houses = { 1, -1 }, mix = "glade", lamps = 26,
			pts = { P(250, -204), P(330, -198), P(410, -206), P(480, -200), P(540, -196) } },
		{ name = "LanternRow", width = 11, houses = { 1, -1 }, mix = "swords", lamps = 24,
			pts = { P(236, -112), P(300, -116), P(380, -110), P(480, -112), P(560, -104) } },
		{ name = "MarketStreet", width = 13, houses = { 1, -1 }, mix = "market", lamps = 26,
			pts = { P(236, -24), P(300, -24), P(372, -20), P(446, -26), P(520, -22), P(560, -8) } },
		{ name = "CanalStreet", width = 25, canal = 6.4, houses = { 1, -1 }, mix = "glade", lamps = 28,
			pts = { P(240, 64), P(310, 68), P(380, 62), P(446, 66), P(540, 60) } },
		{ name = "WillowRow", width = 11, houses = { 1, -1 }, mix = "glade", lamps = 26,
			pts = { P(236, 150), P(300, 154), P(350, 150), P(420, 152), P(500, 144) } },
		{ name = "NorthLane", width = 10, mix = "glade", lamps = 26,
			pts = { P(300, -24), P(302, -112), P(298, -204), P(300, -236) } },
		{ name = "BellLane", width = 10, mix = "glade", lamps = 26,
			pts = { P(480, -236), P(480, -200), P(480, -112), P(478, -26), P(480, 64), P(484, 146) } },
		{ name = "SouthLane", width = 10, mix = "glade", lamps = 26,
			pts = { P(372, -20), P(366, 64), P(350, 150) } },
		{ name = "WestCross", width = 10, mix = "glade", lamps = 26,
			pts = { P(236, -204), P(236, -112), P(236, -24), P(240, 64), P(236, 150) } },
	},
	plazas = {
		{ c = P(300, -24), r = 26, kind = "market" },
		{ c = P(480, -112), r = 26, kind = "bell", back = Vector3.new(0.7071, 0, 0.7071) },
		{ c = P(350, 150), r = 16, kind = "trunk", back = Vector3.zAxis },
		{ c = P(480, 64), r = 13, kind = "well" },
	},
}

local RISE = {
	name = "TerraceRise",
	streets = {
		{ name = "ElderSteps", width = 14, houses = { 1, -1 }, mix = "terrace", lamps = 22,
			pts = { P(236, -24), P(196, -20), P(150, -16), P(104, -18), P(58, -22), P(12, -26), P(-40, -32), P(-100, -38) } },
		{ name = "RiseLaneA", width = 11, houses = { 1, -1 }, mix = "terrace", lamps = 24,
			pts = { P(186, -186), P(184, -108), P(180, -50), P(184, 10), P(190, 70), P(196, 140) } },
		{ name = "RiseLaneB", width = 11, houses = { 1 }, mix = "terrace", lamps = 24,
			pts = { P(114, -172), P(112, -100), P(110, -40), P(112, 2), P(116, 70), P(120, 130) } },
		{ name = "RiseLaneC", width = 11, houses = { 1 }, mix = "terrace", lamps = 24,
			pts = { P(48, -170), P(48, -100), P(44, -40), P(50, 20), P(52, 80) } },
		{ name = "NorthSteps", width = 11, houses = { 1, -1 }, mix = "terrace", lamps = 22,
			pts = { P(236, -112), P(184, -108), P(112, -100), P(48, -100), P(-20, -104) } },
		{ name = "SouthSteps", width = 11, houses = { 1, -1 }, mix = "terrace", lamps = 22,
			pts = { P(236, 150), P(196, 140), P(116, 100), P(52, 86), P(-10, 96) } },
	},
	plazas = {
		{ c = P(48, -170), r = 16, kind = "shrine", back = -Vector3.zAxis },
		{ c = P(184, -108), r = 12, kind = "lantern" },
		{ c = P(110, -18), r = 13, kind = "lantern" },
	},
}

local TC = Shape.Tree
local ROOTS = {
	name = "RootVillage",
	streets = {
		{ name = "RootRing", width = 11, houses = { 1, -1 }, mix = "roots", lamps = 26, pts = ring(TC.X, TC.Z, 248, -0.55, 4.4, 26, 8) },
		{ name = "HallWalk", width = 13, houses = { 1 }, mix = "roots", lamps = 22, pts = { P(-100, -38), P(-84, -120), P(-96, -186) } },
		{ name = "WestRoots", width = 11, houses = { 1, -1 }, mix = "roots", lamps = 24,
			pts = { P(-520, -150), P(-560, -60), P(-540, 40) } },
	},
	plazas = {
		{ c = P(-100, -38), r = 20, kind = "foot" },
		{ c = P(-96, -196), r = 22, kind = "hall" },
	},
}

local LAKE = {
	name = "Lakeside",
	streets = {
		{ name = "LakeSteps", width = 12, mix = "lake", lamps = 22,
			pts = { P(350, 150), P(334, 208), P(318, 240), P(312, 270) } },
		{ name = "WillowWalk", width = 11, houses = { 1 }, mix = "lake", lamps = 24,
			pts = { P(170, 206), P(240, 210), P(334, 208), P(400, 204), P(476, 214) } },
		{ name = "ShoreLane", width = 10, mix = "lake", lamps = 24,
			pts = { P(196, 270), P(262, 272), P(312, 270), P(372, 272), P(440, 276), P(486, 290) } },
	},
	plazas = {
		{ c = P(334, 208), r = 14, kind = "lantern" },
	},
}

local EAST = {
	name = "EastSteps",
	streets = {
		{ name = "EastStair", width = 12, houses = { 1, -1 }, mix = "swords", lamps = 22,
			pts = { P(560, 4), P(600, 10), P(640, 22), P(690, 34) } },
		{ name = "RimLane", width = 11, houses = { 1, -1 }, mix = "glade", lamps = 24,
			pts = { P(604, -176), P(616, -96), P(600, 10), P(612, 84), P(596, 150) } },
		{ name = "LowStair", width = 11, houses = { 1, -1 }, mix = "glade", lamps = 22,
			pts = { P(540, -96), P(574, -100), P(616, -96), P(660, -110) } },
	},
	plazas = {},
}

local FERN = {
	name = "Fernhollow",
	streets = {
		{ name = "FernRow", width = 11, houses = { 1, -1 }, mix = "meadow", lamps = 28,
			pts = { P(60, 604), P(150, 598), P(262, 606), P(370, 598), P(460, 610) } },
		{ name = "MillLane", width = 12, houses = { 1, -1 }, mix = "meadow", lamps = 28,
			pts = { P(40, 694), P(150, 688), P(262, 700), P(370, 690), P(470, 700) } },
		{ name = "BrookLane", width = 11, houses = { 1, -1 }, mix = "meadow", lamps = 28,
			pts = { P(60, 786), P(150, 780), P(262, 790), P(370, 782), P(460, 792) } },
		{ name = "HollowEnd", width = 11, houses = { 1, -1 }, mix = "meadow", lamps = 28,
			pts = { P(100, 874), P(150, 870), P(262, 878), P(370, 872), P(420, 880) } },
		{ name = "FernRoad", width = 12, houses = { 1, -1 }, mix = "meadow", lamps = 28,
			pts = { P(262, 540), P(262, 606), P(256, 650), P(262, 700), P(268, 750), P(262, 790), P(262, 878), P(258, 920) } },
		{ name = "WestFern", width = 11, houses = { 1, -1 }, mix = "meadow", lamps = 28,
			pts = { P(150, 560), P(150, 598), P(146, 688), P(150, 780), P(150, 870), P(146, 910) } },
		{ name = "EastFern", width = 11, houses = { 1, -1 }, mix = "meadow", lamps = 28,
			pts = { P(370, 560), P(370, 598), P(374, 690), P(370, 782), P(370, 872), P(374, 910) } },
	},
	plazas = { { c = P(262, 700), r = 18, kind = "well" }, { c = P(150, 780), r = 13, kind = "lantern" } },
}

local NORTH = {
	name = "Northfield",
	streets = {
		{ name = "NorthStair", width = 12, houses = { 1, -1 }, mix = "glade", lamps = 22,
			pts = { P(410, -206), P(412, -262), P(408, -316), P(412, -372), P(410, -460) } },
		{ name = "BarleyRow", width = 11, houses = { 1, -1 }, mix = "meadow", lamps = 26,
			pts = { P(150, -372), P(240, -376), P(330, -368), P(412, -372), P(500, -366), P(570, -372) } },
		{ name = "MeadRow", width = 11, houses = { 1, -1 }, mix = "meadow", lamps = 26,
			pts = { P(150, -462), P(240, -458), P(330, -464), P(410, -460), P(500, -456), P(570, -462) } },
		{ name = "MillCross", width = 10, mix = "meadow", lamps = 26,
			pts = { P(240, -330), P(240, -376), P(240, -458), P(242, -500) } },
		{ name = "BarnCross", width = 10, mix = "meadow", lamps = 26,
			pts = { P(500, -330), P(500, -366), P(500, -456), P(498, -500) } },
	},
	plazas = { { c = P(412, -372), r = 16, kind = "well" } },
}

local MARSH = {
	name = "Eastmarsh",
	streets = {
		{ name = "MarshRoad", width = 12, houses = { 1, -1 }, mix = "swords", lamps = 26,
			pts = { P(690, 34), P(760, 28), P(840, 34), P(890, 30) } },
		{ name = "ReedRow", width = 11, houses = { 1, -1 }, mix = "glade", lamps = 26,
			pts = { P(640, -200), P(700, -196), P(760, -204), P(840, -198), P(890, -204) } },
		{ name = "WaderRow", width = 11, houses = { 1, -1 }, mix = "lake", lamps = 26,
			pts = { P(640, 200), P(700, 196), P(760, 204), P(840, 198), P(880, 204) } },
		{ name = "HeronLane", width = 11, houses = { 1, -1 }, mix = "glade", lamps = 26,
			pts = { P(700, -380), P(704, -290), P(700, -196), P(696, -80), P(700, 34), P(704, 120), P(700, 196), P(704, 280) } },
		{ name = "OsierLane", width = 11, houses = { 1, -1 }, mix = "lake", lamps = 26,
			pts = { P(800, -380), P(796, -290), P(800, -200), P(804, -80), P(800, 30), P(796, 120), P(800, 200), P(796, 280) } },
		{ name = "NorthReed", width = 11, houses = { 1, -1 }, mix = "glade", lamps = 26,
			pts = { P(640, -380), P(700, -380), P(800, -380), P(880, -384) } },
	},
	plazas = { { c = P(700, 34), r = 18, kind = "trunk", back = Vector3.xAxis }, { c = P(800, -200), r = 13, kind = "lantern" } },
}

local VALE = {
	name = "Mossvale",
	streets = {
		{ name = "ValeRoad", width = 12, houses = { 1, -1 }, mix = "vale", lamps = 26,
			pts = { P(150, -540), P(134, -590), P(120, -626) } },
		{ name = "PondRing", width = 11, houses = { -1 }, mix = "vale", lamps = 26, pts = ring(120, -720, 96, math.pi / 2, math.pi / 2 + math.pi * 2, 20, 5) },
	},
	plazas = { { c = P(120, -816), r = 18, kind = "shrine", back = -Vector3.zAxis } },
}

local DISTRICTS = { RISE, GLADE, ROOTS, LAKE, EAST, FERN, MARSH, NORTH, VALE }

local function plazaPiece(where: string, name: string, at: Vector3, yaw: number, k: number?, half: number?): Model?
	if not has(name) then
		return nil
	end
	local m = put(where, name, at, yaw, k or 1)
	Streets.reserveBox(CFrame.new(at) * CFrame.Angles(0, yaw, 0), Vector3.new(half or 3, 0, half or 3))
	return m
end

-- a spot inside the square, as near the wanted side as it can be, that no street runs through
local function offStreet(c: Vector3, want: Vector3?, dist: number, clear: number): Vector3?
	local best, bs = nil, -math.huge
	for i = 0, 15 do
		local a = i / 16 * math.pi * 2
		local dir = Vector3.new(math.cos(a), 0, math.sin(a))
		local q = c + dir * dist
		if not Streets.onStreet(q, clear) then
			local score = if want then dir:Dot(want) else -i
			if score > bs then
				best, bs = q, score
			end
		end
	end
	return best
end

-- what stands in the middle of each kind of square
local function squareCentre(pz: any, c: Vector3)
	local kind = pz.kind
	local toTree = face(flat(TREE - c))
	if kind == "market" then
		local m = plazaPiece("Landmarks", "ESwordStone", c - UP * 0.5, toTree + 0.4, 1.3, 7)
		if m then
			m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		end
		plazaPiece("Props", "EWell", c + Vector3.new(16, 0, -12), 0.4, 1.0, 3.5)
	elseif kind == "bell" then
		local m = Streets.landmark("Landmarks", "EBellTower", c + pz.back * (pz.r - 8), face(-pz.back), 0.95, { force = true, pad = false, roof = "magic", village = "GladeTown", street = "square" })
		if m then
			m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		end
	elseif kind == "well" then
		local q = if Streets.onStreet(c, 2.5) then offStreet(c, nil, pz.r * 0.6, 2.5) else c
		if q then
			plazaPiece("Props", "EWell", q, rng:NextNumber(0, 6), 1.0, 3.5)
		end
	elseif kind == "trunk" then
		local t = offStreet(c, pz.back, pz.r * 0.55, 4)
		if not t then
			return
		end
		plazaPiece("Trees", "ETreeB", t, rng:NextNumber(0, 6), 1.6, 3)
		plazaPiece("Flora", "ESMoss", t, rng:NextNumber(0, 6), 1.3, 3)
		for i = 0, 2 do
			local a = i * 2.1 + 0.3
			local q = t + Vector3.new(math.cos(a), 0, math.sin(a)) * 6
			if not Streets.onStreet(q, 1) then
				plazaPiece("Props", "EBench", q, face(Vector3.new(math.cos(a), 0, math.sin(a))), 1, 2)
			end
		end
	elseif kind == "shrine" then
		local q = offStreet(c, pz.back, pz.r * 0.62, 4)
		if q then
			plazaPiece("Landmarks", "ESShrine", q, face(flat(c - q)), 1.2, 4)
		end
	elseif kind == "lantern" then
		local q = if Streets.onStreet(c, 1.5) then offStreet(c, nil, pz.r * 0.6, 1.5) else c
		if q then
			plazaPiece("Props", "ESStoneLantern", q, rng:NextNumber(0, 6), 1.2, 2)
		end
	elseif kind == "foot" then
		plazaPiece("Props", "EWaystone", c + Vector3.new(6, 0, 8), toTree, 1.2, 2)
	elseif kind == "hall" then
		local back = Vector3.new(0, 0, -1)
		local at = c + back * (pz.r + 66)
		local m = Streets.landmark("Landmarks", "EHall", Vector3.new(at.X, c.Y - 0.3, at.Z), face(-back), 1.0, { force = true, roof = "magic", village = "RootVillage", street = "HallSquare" })
		if m then
			m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		else
			warn("no Elder Hall")
		end
	end
end

-- lanterns, banners and stalls round a square's rim, never in a doorway or a street mouth
local function squareRim(pz: any, c: Vector3)
	local stalls = if pz.kind == "market" then 6 else 0
	local n = 0
	local steps = math.max(6, math.floor(pz.r / 3))
	for i = 0, steps - 1 do
		local a = i / steps * math.pi * 2 + rng:NextNumber(-0.15, 0.15)
		local q = c + Vector3.new(math.cos(a), 0, math.sin(a)) * (pz.r - 2.6)
		if Streets.inZone(q, 1.8) or Streets.inBox(q, 1.5) or Streets.onStreet(q, if i % 3 == 1 then 3.5 else 1.5) then
			continue
		end
		local inward = flat(c - q)
		if n < stalls and i % 3 == 1 then
			if Streets.landmark("Stalls", "EStall", Vector3.new(q.X, c.Y, q.Z) + inward.Unit * 1.5, face(inward), 1, { force = true, pad = false, house = false, roof = pick({ "magic", "neutral", "swords" }) }) then
				n += 1
			end
		elseif i % 3 == 0 then
			Streets.piece("Lamps", "ESLamp", CFrame.new(q.X, c.Y, q.Z) * CFrame.Angles(0, face(inward), 0), Vector3.one)
		elseif i % 3 == 2 then
			put("Props", pick({ "EBannerM", "EBannerS", "EPlanter", "EBench", "ESStoneLantern" }), Vector3.new(q.X, c.Y, q.Z), face(inward), 1)
		end
		Streets.claim(q, 2, "plaza")
	end
end

local function district(def: any)
	local laid = {}
	for _, sd in def.streets do
		table.insert(laid, Streets.lay(sd))
	end
	local means = {}
	for _, st in laid do
		local sum = 0
		for _, sp in st.spans do
			sum += (sp.y0 + sp.y1) / 2
		end
		means[st] = sum / #st.spans + (if #st.houses == 0 then 1000 else 0)
	end
	table.sort(laid, function(a, b)
		return means[a] < means[b]
	end)
	for _, st in laid do
		Streets.shape(st)
	end
	for _, pz in def.plazas do
		local y = if pz.c.Y ~= pz.c.Y then (Streets.groundY(pz.c.X, pz.c.Z)) else pz.c.Y
		pz.y = y
		Streets.plaza(pz.c, pz.r, y)
	end
	for _, st in laid do
		if st.canal then
			Streets.canal(st, 70)
		end
		Streets.flights(st)
	end
	for _, pz in def.plazas do
		squareCentre(pz, Vector3.new(pz.c.X, pz.y, pz.c.Z))
	end
	for _, st in laid do
		for _, side in st.houses do
			Streets.line(st, side, def.name)
		end
	end
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	local ylo, yhi = math.huge, -math.huge
	for _, st in laid do
		for _, sm in st.samples do
			lo, hi = lo:Min(flat(sm.p)), hi:Max(flat(sm.p))
		end
		for _, sp in st.spans do
			ylo, yhi = math.min(ylo, sp.y0, sp.y1), math.max(yhi, sp.y0, sp.y1)
		end
	end
	for _, pz in def.plazas do
		lo, hi = lo:Min(flat(pz.c) - Vector3.one * pz.r), hi:Max(flat(pz.c) + Vector3.one * pz.r)
	end
	def.bounds = { lo - Vector3.new(50, 0, 50), hi + Vector3.new(50, 0, 50) }
	def.ylo, def.yhi = ylo - 30, yhi + 60
	Streets.level(Vector3.new(lo.X - 50, def.ylo, lo.Z - 50), Vector3.new(hi.X + 50, def.yhi, hi.Z + 50))
	for _, st in laid do
		Streets.edges(st)
		Streets.lamps(st)
	end
	for _, pz in def.plazas do
		squareRim(pz, Vector3.new(pz.c.X, pz.y, pz.c.Z))
	end
end


local function trace(model: Model, from: Vector3, to: Vector3, centre: Vector3, reach: number): { Vector3 }
	local cols = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d.Name == "Collider" then
			table.insert(cols, d)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = cols
	local pts = {}
	local top = math.max(from.Y, to.Y) + 30
	local bottom = math.min(from.Y, to.Y) - 10
	for a = 0, 359, 4 do
		local r0 = math.rad(a)
		for r = 4, reach, 3 do
			local x, z = centre.X + math.cos(r0) * r, centre.Z + math.sin(r0) * r
			local y = top
			for _ = 1, 16 do
				local h = workspace:Raycast(Vector3.new(x, y, z), Vector3.new(0, bottom - y, 0), params)
				if not h then
					break
				end
				if h.Normal.Y > 0.6 then
					table.insert(pts, h.Position)
				end
				y = h.Position.Y - 0.6
			end
		end
		if a % 60 == 0 then
			task.wait()
		end
	end
	if #pts == 0 then
		return {}
	end
	table.sort(pts, function(p: Vector3, q: Vector3)
		return (p - from).Magnitude < (q - from).Magnitude
	end)
	local used = {}
	local cur = pts[1]
	local chain = { from, cur }
	for step = 1, 800 do
		local prev = chain[#chain - 1]
		local dir = Vector3.new(cur.X - prev.X, 0, cur.Z - prev.Z)
		dir = if dir.Magnitude > 0.01 then dir.Unit else Vector3.zero
		local best, bi, bs = nil, 0, -math.huge
		for i, p in pts do
			if not used[i] then
				local v = Vector3.new(p.X - cur.X, 0, p.Z - cur.Z)
				local d = v.Magnitude
				local dy = p.Y - cur.Y
				if d > 4 and d < 9 and dy > -0.5 and dy < d * 0.45 then
					local score = v.Unit:Dot(dir) * 3 + dy * 0.6
					if score > bs then
						best, bi, bs = p, i, score
					end
				end
			end
		end
		if not best then
			break
		end
		for i, p in pts do
			if (p - cur).Magnitude < 4 then
				used[i] = true
			end
		end
		used[bi] = true
		table.insert(chain, best)
		cur = best
		if (cur - to).Magnitude < 8 then
			table.insert(chain, to)
			break
		end
		if step % 60 == 0 then
			task.wait()
		end
	end
	-- move each point to the middle of the clear walking width across the ramp
	local over = OverlapParams.new()
	for n = 2, #chain - 1 do
		local p = chain[n]
		local out = flat(p - centre)
		out = if out.Magnitude > 0.01 then out.Unit else Vector3.xAxis
		local first, last, runStart = nil, nil, nil
		local k = -6
		while k <= 12 do
			local floor = workspace:Raycast(p + out * k + UP * 3, -UP * 6, params)
			local clear = false
			if floor and floor.Normal.Y > 0.6 then
				clear = true
				for _, b in workspace:GetPartBoundsInBox(CFrame.new(floor.Position + UP * 3.2), Vector3.new(1, 4.4, 1), over) do
					if b.CanCollide then
						clear = false
						break
					end
				end
			end
			if clear then
				runStart = runStart or k
				if not first or (k - runStart) > (last - first) then
					first, last = runStart, k
				end
			else
				runStart = nil
			end
			k += 0.5
		end
		if first then
			local mid = p + out * ((first + last) / 2)
			local floor = workspace:Raycast(mid + UP * 3, -UP * 6, params)
			chain[n] = if floor then floor.Position else mid
		end
		if n % 30 == 0 then
			task.wait()
		end
	end
	return chain
end

-- walks every spiral climb in short legs with the pathfinder and records any leg it cannot carry,
-- with the traced centreline route kept on the model for NPCs that climb by hand
local function climbCheck(): number
	local gaps = 0
	task.wait(2)
	local lift = UP * 2.5
	for _, c in climbs do
		local chain = trace(c.model, c.from, c.to, c.centre, c.reach)
		local all = {}
		for _, p in chain do
			table.insert(all, string.format("%.1f,%.1f,%.1f", p.X, p.Y, p.Z))
		end
		-- a long route is not a valid attribute once the place loads, so it rides on a StringValue
		local route = c.model:FindFirstChild("ClimbRoute") or Instance.new("StringValue")
		route.Name = "ClimbRoute";
		(route :: StringValue).Value = table.concat(all, ";")
		route.Parent = c.model
		c.model:SetAttribute("ClimbRoute", nil)
		local bad = 0
		local i = 1
		while i < #chain do
			local j = math.min(#chain, i + 4)
			local path = PathfindingService:CreatePath({ AgentRadius = 1.8, AgentHeight = 5, AgentCanJump = true, WaypointSpacing = 8 })
			local ok = pcall(function()
				path:ComputeAsync(chain[i] + lift, chain[j] + lift)
			end)
			if not ok or path.Status ~= Enum.PathStatus.Success then
				bad += 1
			end
			i = j
		end
		c.model:SetAttribute("ClimbGaps", bad)
		gaps += bad
	end
	return gaps
end

-- ---------------------------------------------------------------- build

local function loadKit(id: number)
	local model = InsertService:LoadAsset(id)
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			kit[d.Name] = d
		end
	end
end

ElderVibeBuild.LightRules = {
	lampFolders = { "Lamps" },
	rooms = { ETerrace = 2, ERootHouse = 2, EHerbHall = 2, EHall = 4 },
	bigRooms = { EHall = true, EHerbHall = true, ERootHouse = true },
	nearLamp = { Houses = 12 },
	sparse = { Houses = 10, Flora = 36, Rocks = 36, Canopy = 8, Tree = 8 },
	onePer = { Bridges = true, Stalls = true },
}

-- the piece data and the kits, ready for piece(); build() runs it, and so can a district dressed in place
function ElderVibeBuild.prepare(opts: any?)
	local o = opts or {}
	local VibeBuild = require(script.Parent.VibeBuild) :: any
	Data = table.clone(require(script.Parent.ElderVibeData) :: any)
	local StreetData = require(script.Parent.ElderStreetData) :: any
	for _, key in { "pieces", "colliders", "props", "marks", "mats" } do
		Data[key] = table.clone(Data[key])
		for name, v in StreetData[key] do
			Data[key][name] = v
		end
	end
	VibeBuild.variants()
	local vibe = VibeBuild.loadKit()
	kit = {}
	loadKit(o.kit or KIT)
	loadKit(o.streetKit or STREET_KIT)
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
end

function ElderVibeBuild.build(opts: any?)
	local o = opts or {}
	local VibeBuild = require(script.Parent.VibeBuild) :: any
	ElderVibeBuild.prepare(o)
	local backup = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local previous = workspace:FindFirstChild("ElderVibe")
	if previous then
		if previous:GetAttribute("StreetFirst") or backup:FindFirstChild("ElderVibeV1") then
			previous:Destroy()
		else
			previous.Name = "ElderVibeV1"
			previous.Parent = backup
		end
	end
	if o.terrain ~= false then
		ElderVibeBuild.terrain()
	end
	slots()
	ground.FilterDescendantsInstances = { terrain }
	rng = Random.new(2112)
	count, treeMarks, climbs = 0, {}, {}
	stats = { buildings = 0, enterable = 0, seats = 0, npcs = 0, bridges = 0, trees = 0, flora = 0, lights = 0 }
	root = Instance.new("Folder")
	root.Name = "ElderVibe"
	root:SetAttribute("StreetFirst", true)
	root.Parent = workspace
	Streets.begin({ root = root, put = put, make = make, pieceData = function(n: string) return Data.pieces[n] end,
		colliderData = function(n: string) return Data.colliders[n] end, markData = function(n: string) return Data.marks[n] end, rng = rng })
	for _, keep in { "ElderwoodVillage", "ElderwoodDock" } do
		local f = workspace:FindFirstChild(keep)
		if f then
			local list = if f:IsA("Model") and keep == "ElderwoodDock" then { f } else f:GetChildren()
			for _, m in list do
				if m:IsA("Model") then
					local cf, size = m:GetBoundingBox()
					Streets.reserveBox(CFrame.new(cf.Position), size / 2 + Vector3.new(4, 0, 4))
				end
			end
		end
	end
	elderTree()
	falls()
	for _, f in Shape.Falls do
		claim(W(f[1], f[2]), f[7] + 10)
	end
	for _, d in DISTRICTS do
		district(d)
	end
	local plateau = plateauGiants()
	closeGaps(plateau)
	lake()
	canopyVillage()
	footbridges()
	banks()
	Streets.frontage()
	local cover = Streets.groundCover()
	for _, d in DISTRICTS do
		local lo, hi = d.bounds[1], d.bounds[2]
		Streets.dressing((lo + hi) / 2, math.max(hi.X - lo.X, hi.Z - lo.Z) / 2, math.floor((hi.X - lo.X) * (hi.Z - lo.Z) / 900))
	end
	local wild = wilds()
	local cleared = Streets.clearDoors()
	for _, d in DISTRICTS do
		local lo, hi = d.bounds[1], d.bounds[2]
		Streets.paint(Vector3.new(lo.X, d.ylo, lo.Z), Vector3.new(hi.X, d.yhi, hi.Z))
	end
	local steps = Streets.fixDoorsteps()
	-- a house whose doorway still meets a root, a rail or a stair after all that is taken away whole
	local pruned = 0
	for i = #Streets.houses, 1, -1 do
		local h = Streets.houses[i]
		if h.name ~= "EHall" and #Streets.check({ h }) > 0 then
			h.model:Destroy()
			for _, e in h.extras do
				e:Destroy()
			end
			table.remove(Streets.houses, i)
			pruned += 1
		end
	end
	local houses = root:FindFirstChild("Houses")
	local rocks = root:FindFirstChild("Rocks")
	if houses and rocks then
		VibeBuild.clearRooms(houses:GetChildren() :: any, rocks)
	end
	local climbGaps = climbCheck()
	local doorList = Instance.new("Folder")
	doorList.Name = "Doors"
	doorList.Parent = root
	for i, h in Streets.houses do
		if h.model.Parent then
			local d = holder(h.name, CFrame.lookAt(h.door, h.door + h.out), doorList)
			d:SetAttribute("Index", i)
			d:SetAttribute("Street", h.street)
		end
	end
	-- the weapon kit's leaf-blades in the shrines and the plaza sword stone
	local Dress = require(script.Parent.WeaponDress) :: any
	Dress.elder(root)
	Dress.swordStone(root)
	local canopy = require(script.Parent.CanopyClear).run(root, backup)
	print("ElderVibeBuild: canopies off roofs, moved", canopy.moved, "scaled", canopy.scaled, "removed", canopy.removed)
	local PropSettle = require(script.Parent.PropSettle) :: any
	local settled = PropSettle.run(root, PropSettle.ELDER)
	print("ElderVibeBuild: settled", settled.settled, "of", settled.checked, "props onto the ground")
	local stairsCleared = require(script.Parent.StairClear).run({ root:FindFirstChild("Stairs") :: Instance })
	print("ElderVibeBuild: terrain cleared off", stairsCleared, "stair ramps")
	local melodin = require(script.Parent.MelodinQuarter).run(root, ElderVibeBuild)
	print("ElderVibeBuild: Melodin quarter", melodin.trees, "trees in blossom,", melodin.flora, "flowers,", melodin.props, "props")
	local canopyNet = require(script.Parent.CanopyBridges).run(root, ElderVibeBuild, { lights = false })
	print("ElderVibeBuild: canopy clusters", canopyNet.stats.clusters, "giants", canopyNet.stats.trees, "bridges", canopyNet.stats.bridges)
	local leaves = require(script.Parent.LeafDensity).run(root, ElderVibeBuild)
	print("ElderVibeBuild: leaf fill", leaves.stats.layers, "crown layers,", leaves.stats.vines, "vine curtains,", leaves.stats.bushes, "hedge bushes")
	local harbour = require(script.Parent.ElderHarbour).build({ fresh = true })
	print("ElderVibeBuild: harbour trees", harbour.trees, "trail lamps", harbour.trailLamps, "bridge deck", harbour.deckA, harbour.deckB)
	-- elven living-wood shells over the half-timber kit houses, with furnished rooms in the shops, halls and inns
	local sylvan = require(script.Parent.ElderSylvan).build({ root = root })
	print("ElderVibeBuild: sylvan houses", sylvan.houses, "enterable", sylvan.enterable, "furnished", sylvan.furnished, "seats", sylvan.seats)
	-- Lakeside terrace fill, loam round house pads dressed, street-front props
	local dressed = require(script.Parent.ElderDress).run(root)
	print("ElderVibeBuild: lakeside houses", dressed.lakeside.placed, "ground columns", dressed.ground.grass + dressed.ground.path, "props", dressed.props.placed)
	local lightReport = LightPass.run(root, ElderVibeBuild.LightRules, "ElderLightsDropped")
	local perf = (require(script.Parent.PerfPassElderwood) :: any).run()
	print("ElderVibeBuild: perf pass, shadows off", perf.shadow, "box collision", perf.box, "touch off", perf.touch)
	-- one merged mesh per house and window look instead of one draw call per translucent pane
	local paper = (require(script.Parent.PerfPassElderPaper) :: any).run()
	print("ElderVibeBuild: window paper merged", paper.merged, "groups,", paper.panes, "panes; unmatched", paper.missing)
	local s = Streets.stats
	return {
		lightReport = lightReport,
		houses = #Streets.houses, flights = s.flights, bridges = s.bridges, lamps = s.lamps, walls = s.walls, rejected = s.rejected, types = s.types, why = s.why,
		seats = stats.seats, npcs = stats.npcs, lights = stats.lights, trees = stats.trees, cover = cover, rocks = wild.rocks, cleared = cleared, steps = steps,
		climbGaps = climbGaps, pruned = pruned, parts = #root:GetDescendants(), treeBase = treeBase,
	}
end

ElderVibeBuild.Streets = Streets
ElderVibeBuild.W = W
ElderVibeBuild.piece = piece
ElderVibeBuild.seat = seat
ElderVibeBuild.Districts = DISTRICTS
ElderVibeBuild.marksOf = marksOf
ElderVibeBuild.fitTrunk = fitTrunk
ElderVibeBuild.Roofs = ROOFS

return ElderVibeBuild
