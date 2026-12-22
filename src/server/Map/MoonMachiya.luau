--!strict
-- Kyoto machiya fronts for the Moonmere town houses (art/moon_machiya.py, kit v3 114026538891296; v2 119940527682473, v1 139105854715021). Each kit house
-- (MTerrace, MShop, MCanal, MTeahouse) keeps its Model and attributes (Door, Out, Street, Block) but its old
-- half-timber meshes, colliders, seats, lamps and chimneys move to ServerStorage.HomelandOld.MoonMachiyaV1 (one folder
-- per house, an ObjectValue pointing back), and a machiya is composed in its footprint: bays laid out from the
-- door, picked per house type and seed (lattice, boards, shop bench, open or shut door below; slot window, lattice
-- balcony or moon window above), a deep pent roof between the storeys, a tiled gable roof in the house's own roof
-- colour, plastered gables and side walls. Colliders are boxes and wedges that match the shell; the open door bay
-- leaves a 4.6 by 8.6 doorway. Enterable houses get a ground-floor room furnished by HomelandInteriors.
-- MoonMachiya.revert() puts the old houses back. Run from Studio: require(...Map.MoonMachiya).build()
-- v3 kit (2026-12-21 night): board-clad Kyoto gables with a tiled hood, the moon window as its own evenly scaled
-- module (UMoonR), deeper fronts (post footings, rafters under the pent roof, beam ends), and baked shading: each
-- timber, plaster and tile piece wears a baked colour map (AO, grain, edge light) per palette tone as its TextureID
-- (no SurfaceAppearance, so Studio never re-uploads texture packs for these houses). MoonMachiya.reshell() rebuilds only the shells of houses already built, from
-- their backups, keeping each house's interior; build() also drops backup folders whose house is gone.
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local Interiors = require(script.Parent.HomelandInteriors) :: any

local MoonMachiya = {}

MoonMachiya.KIT = 114026538891296
-- baked colour map per kit piece and tone (art/out/ids_swarm_1221_a4.json machiya_tone_maps): the v3 shading bake
-- (AO, grain, edge light) multiplied into each palette tone, set as TextureID so no SurfaceAppearance (and no
-- texture-pack upload per Studio session) is needed; _1/_2 follow TIMBER, SLAT and PLASTER, tile has the one slate tone
MoonMachiya.TONE_TEX = {
	GLattice_Wood_1 = 92001041298614,
	GLattice_Wood_2 = 129824933409916,
	GLattice_Slat_1 = 93425562474040,
	GLattice_Slat_2 = 113444367328528,
	GDoor_Wood_1 = 94195682914356,
	GDoor_Wood_2 = 85418294053098,
	GShut_Wood_1 = 138924141698378,
	GShut_Wood_2 = 120763802596259,
	GShut_Slat_1 = 130477806388768,
	GShut_Slat_2 = 76221949617141,
	GBoard_Wood_1 = 111915919763292,
	GBoard_Wood_2 = 99055981584529,
	GBoard_Slat_1 = 95166377765864,
	GBoard_Slat_2 = 121514776629980,
	GShop_Wood_1 = 99998709792526,
	GShop_Wood_2 = 107089811169762,
	GShop_Slat_1 = 107539222777679,
	GShop_Slat_2 = 72807685939738,
	Hisashi_Tile_1 = 128722743023239,
	Hisashi_Wood_1 = 87725715032522,
	Hisashi_Wood_2 = 98883357994226,
	UMushiko_Wood_1 = 105710827142719,
	UMushiko_Wood_2 = 100655119548233,
	UMushiko_Plaster_1 = 116106620713261,
	UMushiko_Plaster_2 = 83760343486805,
	UWindow_Wood_1 = 139078512172855,
	UWindow_Wood_2 = 96569905419827,
	UWindow_Plaster_1 = 116849186918763,
	UWindow_Plaster_2 = 102553947396977,
	UWindow_Slat_1 = 129711562146197,
	UWindow_Slat_2 = 92606477002571,
	UMoon_Wood_1 = 106384423907650,
	UMoon_Wood_2 = 73242668698278,
	UMoon_Plaster_1 = 95134056648804,
	UMoon_Plaster_2 = 127996780470697,
	UMoonR_Wood_1 = 118080081883744,
	UMoonR_Wood_2 = 125238029837360,
	Roof_Tile_1 = 123382120827946,
	Roof_Wood_1 = 132146376340036,
	Roof_Wood_2 = 89626992751414,
	Gable_Wood_1 = 124756806735107,
	Gable_Wood_2 = 110754567249267,
	Gable_Slat_1 = 121326742834065,
	Gable_Slat_2 = 101002171259241,
	Gable_Tile_1 = 129578298019859,
	Side_Wood_1 = 128466273122842,
	Side_Wood_2 = 84668847616782,
	Side_Slat_1 = 86604821345132,
	Side_Slat_2 = 135386151631186,
	Side_Plaster_1 = 103373739239483,
	Side_Plaster_2 = 124944972500060,
} :: { [string]: number }
MoonMachiya.BACKUP = "MoonMachiyaV1"
-- MCanal is the kit's three-storey townhouse. The name is historical: 64 of the 80 stand more than 60 studs from water.
-- It is only a model and kit name (never shown to players) and nothing in the shell is canal-specific.
local TYPES = { MTerrace = true, MShop = true, MCanal = true, MTeahouse = true }
local G = 11
local KIT_U = 7
local KIT_DEPTH = 24
local KIT_SIDE_H = 18
-- top of the side cladding boards in the kit (art/moon_machiya.py side() top_b)
local SIDE_BOARD_TOP = 14.2
local BAY = 6
local WALL = 0.8
-- per-house doorway fixes, keyed by the house's Door attribute rounded to whole studs. Both doors flipped to NoPath at
-- radius 1.5 under the general rule: one needs its sill off, the other keeps the first-rule steps (tops and bottoms in
-- the door frame, sill top at 0.3). The attributes they set make restep() and later checks honour them. lamp: a door
-- lantern on a house whose door stands more than 35 studs from any street light (back lanes that were dark at night).
-- depth: the most the shell may reach back from the door, for a house whose back ran into its neighbour (the MCanal
-- behind the KnollSteps teahouse showed its roof and wall inside the teahouse room).
local DOOR_FIX: { [string]: { sillOff: boolean?, steps: { { top: number, bottom: number } }?, lamp: boolean?, depth: number? } } = {
	["3092,4234"] = { depth = 12.2 },
	["1454,4339"] = { depth = 19.4 },
	["1956,3613"] = { depth = 13 },
	["1932,3627"] = { depth = 12 },
	["2245,4565"] = { sillOff = true },
	["2710,5198"] = { lamp = true },
	["2467,5440"] = { lamp = true },
	["3230,4308"] = { lamp = true },
	["3195,4357"] = { lamp = true },
	["1443,4726"] = { lamp = true },
	["1434,4687"] = { lamp = true },
	["1825,3513"] = { lamp = true },
	["3245,4341"] = { lamp = true },
	["3209,4385"] = { lamp = true },
	["2174,4487"] = {
		steps = { { top = -0.09, bottom = -1.855 }, { top = -0.48, bottom = -1.86 }, { top = -0.87, bottom = -1.855 } },
	},
}
local function doorFix(door: Vector3)
	return DOOR_FIX[math.floor(door.X + 0.5) .. "," .. math.floor(door.Z + 0.5)]
end
MoonMachiya.DOOR_FIX = DOOR_FIX
-- the moon palette: one timber hue in two tones, the town's plaster and stone, gold crests
local TIMBER = { Color3.fromRGB(104, 74, 66), Color3.fromRGB(84, 60, 56) }
local SLAT = { Color3.fromRGB(78, 58, 56), Color3.fromRGB(64, 48, 48) }
local PLASTER = { Color3.fromRGB(228, 218, 200), Color3.fromRGB(206, 200, 210) }
local PAPER = Color3.fromRGB(236, 222, 196)
local STONE = Color3.fromRGB(150, 144, 162)
local GOLD = Color3.fromRGB(226, 190, 110)
-- roofs: the moon slate with only a trace of the house's role hue (RoofWas on the old roof keeps its first colour)
local TILE_SLATE = Color3.fromRGB(86, 84, 88)
local TILE_ROLE = 0.1
local TONES: { [string]: { Color3 } } = { Wood = TIMBER, Slat = SLAT, Plaster = PLASTER, Tile = { TILE_SLATE } }
local LOOK: { [string]: { any } } = {
	Wood = { "timber", Enum.Material.WoodPlanks },
	Slat = { "slat", Enum.Material.Wood },
	Plaster = { "plaster", Enum.Material.Plaster },
	Paper = { "paper", Enum.Material.SmoothPlastic },
	Tile = { "tile", Enum.Material.Slate },
	Gold = { "gold", Enum.Material.Metal },
	Stone = { "stone", Enum.Material.Slate },
}

local kit: { [string]: { MeshPart } } = {}
local LOOSE = { "Greenery", "Trees", "Props", "Lamps", "Lanterns", "Stalls", "Meadow", "Crystals", "Kyoto", "Torii", "Training" }

local function loadKit(): boolean
	if next(kit) then
		return true
	end
	local ok, asset = pcall(function()
		return InsertService:LoadAsset(MoonMachiya.KIT)
	end)
	if not ok or not asset then
		return false
	end
	for _, d in asset:GetDescendants() do
		if d:IsA("MeshPart") then
			local mod = string.match(d.Name, "^(%w+)_")
			if mod then
				kit[mod] = kit[mod] or {}
				table.insert(kit[mod], d)
			end
		end
	end
	return kit.Roof ~= nil and kit.GDoor ~= nil
end

type Look = { timber: Color3, slat: Color3, plaster: Color3, paper: Color3, tile: Color3, gold: Color3, stone: Color3, glow: boolean }
type Ctx = { house: Model, frame: CFrame, look: Look, n: number }

-- one kit module at a local frame, scaled per axis; the pieces' kit positions are their centres in module space
local function put(c: Ctx, mod: string, at: CFrame, k: Vector3, folder: Instance)
	for _, src in kit[mod] or {} do
		local mat = string.match(src.Name, "_(%w+)$") :: string
		local spec = LOOK[mat]
		local p = src:Clone()
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.TextureID = ""
		p.Size = src.Size * k
		p.CFrame = c.frame * at * CFrame.new(src.Position * k)
		local colour = (c.look :: any)[spec[1]]
		p.Color = colour
		p.Material = spec[2]
		local tones = TONES[mat]
		if tones and MoonMachiya.TONE_TEX[src.Name .. "_1"] then
			local best, bestD = 1, math.huge
			for i, t in tones do
				local d = math.abs(t.R - colour.R) + math.abs(t.G - colour.G) + math.abs(t.B - colour.B)
				if d < bestD then
					best, bestD = i, d
				end
			end
			p.TextureID = "rbxassetid://" .. MoonMachiya.TONE_TEX[src.Name .. "_" .. best]
			p.Material = Enum.Material.SmoothPlastic
		end
		if mat == "Paper" then
			-- NightGlow lights parts named Paper (Neon) after dusk; unlit paper stays plain
			p.Name = if c.look.glow then "Paper" else "PaperShut"
			-- the big ground-floor screens burn lower than the small upper windows, so a lit front stays a soft glow
			if string.sub(mod, 1, 1) == "G" then
				p.Color = colour:Lerp(Color3.new(), 0.35)
			end
			p.Material = if c.look.glow then Enum.Material.Neon else Enum.Material.SmoothPlastic
			p.CastShadow = false
		else
			p.Name = mod .. mat
		end
		p.Parent = folder
		c.n += 1
	end
end

local function collider(c: Ctx, cf: CFrame, size: Vector3, wedge: boolean?)
	local p: BasePart = if wedge then Instance.new("WedgePart") else Instance.new("Part")
	p.Name = "Collider"
	p.Anchored = true
	p.CanCollide = true
	p.CanTouch = false
	p.Transparency = 1
	p.CastShadow = false
	p.Size = size
	p.CFrame = c.frame * cf
	p.Parent = c.house
end

local function boxAt(c: Ctx, lo: Vector3, hi: Vector3)
	local size = hi - lo
	if size.X < 0.05 or size.Y < 0.05 or size.Z < 0.05 then
		return
	end
	collider(c, CFrame.new((lo + hi) / 2), size)
end

-- the old shell's extent in the door frame (x along the street, z into the house, y from the door)
local function measure(house: Model, frame: CFrame): (number?, number, number, number)
	local x0, x1, z1, y0 = math.huge, -math.huge, -math.huge, math.huge
	local any = false
	for _, p in house:GetDescendants() do
		if p:IsA("BasePart") and p.Name == "Collider" then
			any = true
			local cf, s = p.CFrame, p.Size
			for _, sx in { -1, 1 } do
				for _, sy in { -1, 1 } do
					for _, sz in { -1, 1 } do
						local w = frame:PointToObjectSpace(cf:PointToWorldSpace(Vector3.new(sx * s.X / 2, sy * s.Y / 2, sz * s.Z / 2)))
						x0, x1 = math.min(x0, w.X), math.max(x1, w.X)
						z1 = math.max(z1, w.Z)
						y0 = math.min(y0, w.Y)
					end
				end
			end
		end
	end
	if not any then
		return nil, 0, 0, 0
	end
	return x0, x1, z1, y0
end

-- splits a run into bays of about 6 studs
local function split(len: number): { number }
	if len < 0.6 then
		return {}
	end
	local k = math.max(1, math.floor(len / BAY + 0.5))
	local out = {}
	for _ = 1, k do
		table.insert(out, len / k)
	end
	return out
end

local function pick(rng: Random, weights: { { any } }): string
	local total = 0
	for _, w in weights do
		total += w[2]
	end
	local r = rng:NextNumber() * total
	for _, w in weights do
		r -= w[2]
		if r <= 0 then
			return w[1]
		end
	end
	return weights[#weights][1]
end

export type Plan = { house: Model, kind: string, enter: boolean, design: string?, menu: string? }

local GROUND: { [string]: { { any } } } = {
	MShop = { { "GLattice", 4 }, { "GShop", 3 }, { "GBoard", 2 } },
	MTerrace = { { "GLattice", 5 }, { "GBoard", 4 } },
	MTeahouse = { { "GLattice", 7 }, { "GBoard", 1 } },
	MCanal = { { "GBoard", 6 }, { "GLattice", 4 } },
}
local UPPER: { [string]: { { any } } } = {
	MShop = { { "UMushiko", 6 }, { "UWindow", 2 } },
	MTerrace = { { "UMushiko", 5 }, { "UWindow", 3 } },
	MTeahouse = { { "UWindow", 1 } },
	MCanal = { { "UMushiko", 5 }, { "UWindow", 3 } },
}

type Loose = { model: Instance, at: Vector3 }

-- street dressing (bushes, props, lamps) whose pivot now falls inside the house goes aside with the backup
local function clearInside(frame: CFrame, xL: number, xR: number, D: number, top: number, loose: { Loose }, aside: Folder): number
	local n = 0
	for _, l in loose do
		if l.model.Parent and l.model.Parent ~= aside then
			local p = frame:PointToObjectSpace(l.at)
			if p.X > xL + 0.3 and p.X < xR - 0.3 and p.Z > 0.3 and p.Z < D - 0.3 and p.Y > -4 and p.Y < top then
				l.model:SetAttribute("MachiyaFrom", l.model.Parent and l.model.Parent:GetFullName())
				l.model.Parent = aside
				n += 1
			end
		end
	end
	return n
end

-- stone steps from the sill down to the street in even rises of at most 0.4: the street is read where the last step
-- lands, and no step may sit below the ground under it (the first rule took the lowest point in front, so in a dip or
-- gutter the bottom step sank under the cobbles and left a step down then up). Nil when no plan of 0 to 6 steps fits.
local RISE = 0.4
local function stepPlan(frame: CFrame, x: number, w: number): { { top: number, bottom: number } }?
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	local half = math.min(w, 5.6) / 2 - 0.3
	local function span(z0: number, z1: number): (number, number, number)
		local hi, lo, sum, cnt = -math.huge, math.huge, 0, 0
		for _, sx in { -half, 0, half } do
			for _, sz in { z0, (z0 + z1) / 2, z1 } do
				local q = frame * Vector3.new(x + sx, 0, sz)
				local hit = workspace:Raycast(q + Vector3.new(0, 4, 0), Vector3.new(0, -10, 0), rays)
				if hit then
					local y = hit.Position.Y - frame.Position.Y
					hi, lo = math.max(hi, y), math.min(lo, y)
					sum, cnt = sum + y, cnt + 1
				end
			end
		end
		return hi, lo, if cnt > 0 then sum / cnt else -math.huge
	end
	for n = 0, 6 do
		local _, _, g = span(-(n * 1.1 + 0.1), -(n * 1.1 + 1.6))
		local d = (0.3 - g) / (n + 1)
		if g <= 0.3 and d <= (if n == 0 then 0.45 else RISE) then
			local plan = {}
			local ok = true
			for k = 1, n do
				local top = 0.3 - k * d
				local hi, lo = span(-(k - 1) * 1.1 - 0.05, -k * 1.1 + 0.05)
				if hi > top + 0.05 then
					ok = false
					break
				end
				table.insert(plan, { top = top, bottom = math.min(lo, g) - 0.6 })
			end
			if ok then
				return plan
			end
		end
	end
	return nil
end

local function makeSteps(
	shell: Instance,
	frame: CFrame,
	x: number,
	w: number,
	plan: { { top: number, bottom: number } }
)
	for i, s in plan do
		local st = Instance.new("Part")
		st.Name = "Step"
		st.Anchored = true
		st.Material = Enum.Material.Slate
		st.Color = STONE
		st.Size = Vector3.new(math.min(w, 5.6), s.top - s.bottom, 1.1)
		st.CFrame = frame * CFrame.new(x, (s.top + s.bottom) / 2, -0.55 - (i - 1) * 1.1)
		st.Parent = shell
	end
end

-- reshell: the house is already a machiya; its old shell lies in that backup folder and its interior stays
local function compose(house: Model, plan: Plan, backup: Folder, loose: { Loose }, aside: Folder, reshell: Folder?): { [string]: any }?
	local door = house:GetAttribute("Door")
	local outAttr = house:GetAttribute("Out")
	if typeof(door) ~= "Vector3" or typeof(outAttr) ~= "Vector3" then
		return nil
	end
	local out = Vector3.new(outAttr.X, 0, outAttr.Z).Unit
	local frame = CFrame.lookAt(door, door + out)
	local x0, x1, z1, y0 = measure(reshell or house, frame)
	if not x0 then
		return nil
	end
	local xL, xR = (x0 :: number) + 0.5, (x1 :: number) - 0.5
	if xL > -2.4 or xR < 2.4 then
		return nil
	end
	xL, xR = math.min(xL, -3), math.max(xR, 3)
	local D = math.clamp((z1 :: number) - 0.5, 14, 30)
	local fix = doorFix(door :: Vector3)
	if fix and fix.depth then
		D = math.min(D, fix.depth)
	end
	local cleared = if reshell then 0 else clearInside(frame, xL, xR, D, 30, loose, aside)
	local seed = math.floor(math.abs(door.X * 7.31 + door.Z * 3.17)) % 100000
	local rng = Random.new(seed)
	local kind = plan.kind
	local shade = rng:NextInteger(1, 2)
	local roofPart = (reshell or house):FindFirstChild("Slate")
	local tile = if roofPart and roofPart:IsA("BasePart") then TILE_SLATE:Lerp(roofPart.Color, TILE_ROLE) else TILE_SLATE
	local look: Look = {
		timber = TIMBER[shade],
		slat = SLAT[shade],
		plaster = PLASTER[rng:NextInteger(1, 2)],
		paper = PAPER,
		tile = tile,
		gold = GOLD,
		stone = STONE,
		glow = plan.enter or rng:NextNumber() < 0.4,
	}
	if reshell then
		-- the old machiya shell and its colliders go; the interior and anything else stay
		for _, ch in house:GetChildren() do
			if ch.Name == "Machiya" or ch.Name == "Collider" then
				ch:Destroy()
			end
		end
	else
		-- back up everything the old house held
		local keep = Instance.new("Folder")
		keep.Name = house.Name .. "_" .. seed
		local ref = Instance.new("ObjectValue")
		ref.Name = "House"
		ref.Value = house
		ref.Parent = keep
		for _, ch in house:GetChildren() do
			ch.Parent = keep
		end
		keep.Parent = backup
	end
	house:SetAttribute("Machiya", true)
	house:SetAttribute("Enterable", plan.enter or nil)
	local shell = Instance.new("Folder")
	shell.Name = "Machiya"
	local c: Ctx = { house = house, frame = frame, look = look, n = 0 }
	local U = if kind == "MTeahouse" then 8 else ({ 6.5, 7, 7.5 })[rng:NextInteger(1, 3)]
	local ku = U / KIT_U
	local top = G + U
	-- bays: the door bay is centred on the door, the runs either side split into bays of about 6
	local bays: { { x: number, w: number, g: string, u: string } } = {}
	local left, right = split(-3 - xL), split(xR - 3)
	local doorW = BAY
	if #left == 0 then
		doorW += (-3 - xL)
	end
	if #right == 0 then
		doorW += (xR - 3)
	end
	local doorX = if #left == 0 and #right == 0 then (xL + xR) / 2 elseif #left == 0 then (xL + 3) / 2 elseif #right == 0 then (xR - 3) / 2 else 0
	local x = xL
	for i = #left, 1, -1 do
		local w = left[i]
		table.insert(bays, { x = x + w / 2, w = w, g = "", u = "" })
		x += w
	end
	table.insert(bays, { x = doorX, w = doorW, g = if plan.enter then "GDoor" else "GShut", u = "" })
	local doorIndex = #bays
	x = 3
	for _, w in right do
		table.insert(bays, { x = x + w / 2, w = w, g = "", u = "" })
		x += w
	end
	local moonDone = false
	for i, b in bays do
		if b.g == "" then
			if b.w < BAY * 0.7 then
				b.g = "GBoard"
			elseif kind == "MShop" and math.abs(i - doorIndex) == 1 and rng:NextNumber() < 0.7 then
				b.g = "GShop"
			else
				b.g = pick(rng, GROUND[kind])
			end
		end
		if kind == "MTeahouse" and i == doorIndex then
			b.u = "UMoon"
			moonDone = true
		elseif not moonDone and b.w >= BAY * 0.8 and rng:NextNumber() < (if i == doorIndex then 0.45 else 0.12) then
			b.u = "UMoon"
			moonDone = true
		elseif b.w < BAY * 0.7 then
			b.u = "UMushiko"
		else
			b.u = pick(rng, UPPER[kind])
		end
	end
	local hk = rng:NextNumber(0.85, 1.1)
	local roofK = D / KIT_DEPTH
	for _, b in bays do
		local sx = b.w / BAY
		put(c, b.g, CFrame.new(b.x, 0, 0), Vector3.new(sx, 1, 1), shell)
		put(c, "Hisashi", CFrame.new(b.x, G + 0.3, 0), Vector3.new(sx, 1, hk), shell)
		put(c, b.u, CFrame.new(b.x, G, 0), Vector3.new(sx, ku, 1), shell)
		if b.u == "UMoon" then
			-- the round window keeps its circle whatever the bay's width and storey height
			local r = math.clamp(math.min(sx, ku), 0.85, 1.1)
			put(c, "UMoonR", CFrame.new(b.x, G + 3.4 * ku, 0), Vector3.new(r, r, 1), shell)
		end
		put(c, "Roof", CFrame.new(b.x, top, 0), Vector3.new(sx, roofK, roofK), shell)
	end
	-- gables and side walls; a side module's face looks out of the house
	put(c, "Gable", CFrame.new(xR, top, D / 2), Vector3.new(1, roofK, roofK), shell)
	put(c, "Gable", CFrame.new(xL, top, D / 2) * CFrame.Angles(0, math.pi, 0), Vector3.new(1, roofK, roofK), shell)
	local sideK = top / KIT_SIDE_H
	-- a thin dark board behind each side module: the cladding has hairline gaps between its boards, and a lit room
	-- showed through them as bright streaks at night
	local function sideBack(at: CFrame, w: number)
		local b = Instance.new("Part")
		b.Name = "SideBack"
		b.Anchored = true
		b.CanCollide = false
		b.CanQuery = false
		b.CanTouch = false
		b.Material = Enum.Material.SmoothPlastic
		b.Color = SLAT[2]
		b.Size = Vector3.new(w - 0.3, (SIDE_BOARD_TOP - 0.55) * sideK, 0.04)
		b.CFrame = c.frame * at * CFrame.new(0, (SIDE_BOARD_TOP + 0.55) / 2 * sideK, 0.8)
		b.Parent = shell
		c.n += 1
	end
	for _, s in { { xL, -1 }, { xR, 1 } } do
		local z = 0
		for _, w in split(D) do
			-- local -Z of the module faces out: +x side turns the face toward +x
			local turn = CFrame.Angles(0, if s[2] > 0 then -math.pi / 2 else math.pi / 2, 0)
			put(c, "Side", CFrame.new(s[1], 0, z + w / 2) * turn, Vector3.new(w / BAY, sideK, 1), shell)
			sideBack(CFrame.new(s[1], 0, z + w / 2) * turn, w)
			z += w
		end
	end
	local xx = xL
	for _, w in split(xR - xL) do
		put(c, "Side", CFrame.new(xx + w / 2, 0, D) * CFrame.Angles(0, math.pi, 0), Vector3.new(w / BAY, sideK, 1), shell)
		sideBack(CFrame.new(xx + w / 2, 0, D) * CFrame.Angles(0, math.pi, 0), w)
		xx += w
	end
	-- plinth under the whole house down to the old base, and the ground-floor boards
	local plinth = Instance.new("Part")
	plinth.Name = "Plinth"
	plinth.Anchored = true
	plinth.Material = Enum.Material.Slate
	plinth.Color = STONE
	local bottom = math.min((y0 :: number) - 0.5, -1.5)
	-- where the ground falls away round the house (slopes, banks) the stone base goes down into it, so no wall floats
	local groundRays = RaycastParams.new()
	groundRays.FilterType = Enum.RaycastFilterType.Include
	groundRays.FilterDescendantsInstances = { workspace.Terrain }
	for i = 0, 10 do
		local t = i / 10
		for _, q in { Vector3.new(xL + (xR - xL) * t, 0, -0.6), Vector3.new(xL + (xR - xL) * t, 0, D + 0.6), Vector3.new(xL - 0.6, 0, D * t), Vector3.new(xR + 0.6, 0, D * t) } do
			local w = frame * q
			local hit = workspace:Raycast(w + Vector3.new(0, 6, 0), Vector3.new(0, -26, 0), groundRays)
			if hit then
				bottom = math.min(bottom, hit.Position.Y - frame.Position.Y - 0.6)
			end
		end
	end
	bottom = math.max(bottom, -16)
	plinth.Size = Vector3.new(xR - xL, -bottom, D)
	plinth.CFrame = frame * CFrame.new((xL + xR) / 2, bottom / 2, D / 2)
	plinth.Parent = shell
	local floor = Instance.new("Part")
	floor.Name = "Floor"
	floor.Anchored = true
	floor.Material = Enum.Material.WoodPlanks
	floor.Color = look.timber
	floor.Size = Vector3.new(xR - xL - 2 * WALL, 0.3, D - 2 * WALL)
	floor.CFrame = frame * CFrame.new((xL + xR) / 2, 0.15, D / 2)
	-- a sill-level board across the doorway so the step into the room is small
	local sill = floor:Clone()
	sill.Name = "Sill"
	sill.Size = Vector3.new(math.min(bays[doorIndex].w, 5), 0.3, WALL + 0.2)
	sill.CFrame = frame * CFrame.new(bays[doorIndex].x, 0.15, WALL / 2)
	sill.Parent = shell
	-- level with the floor anyway; as a collider it closed the teahouse doorways to pathfinding agents of radius 1 to 1.5
	if kind == "MTeahouse" then
		sill.CanCollide = false
	end
	if fix and fix.sillOff then
		sill.CanCollide = false
		house:SetAttribute("SillOff", true)
	end
	floor.Parent = shell
	-- the ground room's ceiling: planks under the upper floor, with two beams across
	local ceil = floor:Clone()
	ceil.Name = "Ceiling"
	ceil.CanCollide = true
	ceil.Size = Vector3.new(xR - xL - 2 * WALL, 0.4, D - 2 * WALL)
	ceil.CFrame = frame * CFrame.new((xL + xR) / 2, G - 0.4, D / 2)
	ceil.Color = look.timber:Lerp(Color3.new(), 0.15)
	ceil.Parent = shell
	for _, t in { 0.33, 0.66 } do
		local beam = floor:Clone()
		beam.Name = "Beam"
		beam.CanCollide = false
		beam.CanQuery = false
		beam.Material = Enum.Material.Wood
		beam.Color = look.slat
		beam.Size = Vector3.new(xR - xL - 2 * WALL, 0.7, 0.7)
		beam.CFrame = frame * CFrame.new((xL + xR) / 2, G - 0.95, D * t)
		beam.Parent = shell
	end
	-- colliders
	for i, b in bays do
		local bx0, bx1 = b.x - b.w / 2, b.x + b.w / 2
		if i == doorIndex and plan.enter then
			-- the collider opening is a hair wider than the frame lining (2.3), which keeps the pathfinding voxels open
			local half = 2.45 * math.max(1, b.w / BAY)
			half = math.min(half, b.w / 2 - 0.3)
			boxAt(c, Vector3.new(bx0, 0, 0), Vector3.new(b.x - half, G, WALL))
			boxAt(c, Vector3.new(b.x + half, 0, 0), Vector3.new(bx1, G, WALL))
			boxAt(c, Vector3.new(b.x - half, 8.6, 0), Vector3.new(b.x + half, G, WALL))
		else
			boxAt(c, Vector3.new(bx0, 0, 0), Vector3.new(bx1, G, WALL))
		end
	end
	boxAt(c, Vector3.new(xL, G, 0), Vector3.new(xR, top, WALL))
	boxAt(c, Vector3.new(xL, 0, 0), Vector3.new(xL + WALL, top, D))
	boxAt(c, Vector3.new(xR - WALL, 0, 0), Vector3.new(xR, top, D))
	boxAt(c, Vector3.new(xL, 0, D - WALL), Vector3.new(xR, top, D))
	boxAt(c, Vector3.new(xL, G - 0.6, 0), Vector3.new(xR, G, D))
	boxAt(c, Vector3.new(xL, G, 0), Vector3.new(xR, top, D))
	local rise = D / 2 * 0.5
	local roofW = xR - xL
	-- wedges: the low edge toward local -Z, so the street slope keeps the house frame and the back slope turns round
	collider(c, CFrame.new((xL + xR) / 2, top + rise / 2, D / 4), Vector3.new(roofW, rise, D / 2), true)
	collider(c, CFrame.new((xL + xR) / 2, top + rise / 2, D * 0.75) * CFrame.Angles(0, math.pi, 0), Vector3.new(roofW, rise, D / 2), true)
	collider(c, CFrame.new((xL + xR) / 2, G + 0.3 - 0.7, -1.6 * hk), Vector3.new(roofW, 1.4, 3.2 * hk), true)
	-- a paper lantern by the door of lit houses; NightGlow switches its light at dusk
	if look.glow or (fix and fix.lamp) then
		local lamp = Instance.new("Part")
		lamp.Name = "Lamp"
		lamp.Shape = Enum.PartType.Ball
		lamp.Size = Vector3.new(1.3, 1.3, 1.3)
		lamp.Material = Enum.Material.SmoothPlastic
		lamp.Color = PAPER
		lamp.Transparency = 1
		lamp.Anchored = true
		lamp.CanCollide = false
		lamp.CanQuery = false
		lamp.CanTouch = false
		-- a lamp added by DOOR_FIX draws no random number, so the rest of the house rolls as before
		local side = if not look.glow then 1 elseif rng:NextNumber() < 0.5 then -1 else 1
		local off = if look.glow then doorW / 2 - 0.2 else 2.8
		lamp.CFrame = frame * CFrame.new(doorX + side * off, 8.1, -1.1)
		local paper = lamp:Clone()
		paper.Name = "Paper"
		paper.Transparency = 0
		paper.Shape = Enum.PartType.Cylinder
		paper.Size = Vector3.new(1.6, 1.25, 1.25)
		paper.CFrame = lamp.CFrame * CFrame.Angles(0, 0, math.pi / 2)
		paper.Material = Enum.Material.Neon
		paper.CastShadow = false
		paper.Parent = shell
		local cord = lamp:Clone()
		cord.Name = "Cord"
		cord.Shape = Enum.PartType.Block
		cord.Transparency = 0
		cord.Color = look.slat
		cord.Size = Vector3.new(0.1, 1.1, 0.1)
		cord.CFrame = lamp.CFrame * CFrame.new(0, 1.3, 0)
		cord.Parent = shell
		local light = Instance.new("PointLight")
		light.Color = Color3.fromRGB(255, 190, 130)
		light.Range = 9
		light.Brightness = 0.55
		light.Shadows = false
		light.Enabled = false
		light.Parent = lamp
		lamp.Parent = shell
	end
	-- stone steps up to the doorway where the street falls away below the sill (pathfinding climbs no more than about
	-- half a stud without jumping)
	local db = bays[doorIndex]
	local stepped = stepPlan(frame, db.x, db.w)
	-- no steps by the new rule: the first rule decides (it gives none too, or keeps its steps over a dip)
	if stepped and #stepped == 0 then
		stepped = nil
	end
	if fix and fix.steps then
		stepped = table.clone(fix.steps)
		house:SetAttribute("KeepSteps", true)
	end
	if stepped then
		makeSteps(shell, frame, db.x, db.w, stepped)
	end
	local stepRays = RaycastParams.new()
	stepRays.FilterType = Enum.RaycastFilterType.Include
	stepRays.FilterDescendantsInstances = { workspace.Terrain }
	local low = 0
	for _, sx in { -1.5, 0, 1.5 } do
		for _, sz in { -1.2, -2.6 } do
			local q = frame * Vector3.new(db.x + sx, 0, sz)
			local hit = workspace:Raycast(q + Vector3.new(0, 4, 0), Vector3.new(0, -10, 0), stepRays)
			if hit then
				low = math.min(low, hit.Position.Y - frame.Position.Y)
			end
		end
	end
	local steps = if stepped then 0 else math.ceil((0.3 - low) / 0.45) - 1
	for i = 1, math.min(steps, 6) do
		local h = 0.3 - i * (0.3 - low) / (steps + 1)
		local st = Instance.new("Part")
		st.Name = "Step"
		st.Anchored = true
		st.Material = Enum.Material.Slate
		st.Color = STONE
		st.Size = Vector3.new(math.min(db.w, 5.6), h - low + 0.6, 1.1)
		st.CFrame = frame * CFrame.new(db.x, (h + low - 0.6) / 2, -0.55 - (i - 1) * 1.1)
		st.Parent = shell
	end
	-- keeps the bamboo screens (MoonFronts) off the shop benches, the doorway and the lattice fronts: in Kyoto an
	-- inuyarai guards a board wall, not a koshi lattice
	for i, b in bays do
		if b.g == "GShop" or b.g == "GLattice" or i == doorIndex then
			local keepOut = Instance.new("Part")
			keepOut.Name = "FrontKeep"
			keepOut.Anchored = true
			keepOut.CanCollide = false
			keepOut.CanTouch = false
			keepOut.CanQuery = false
			keepOut.Transparency = 1
			keepOut:SetAttribute("Bay", b.g)
			keepOut.Size = Vector3.new(b.w, 3, 2.4)
			keepOut.CFrame = frame * CFrame.new(b.x, 1.5, -1.2)
			keepOut.Parent = shell
		end
	end
	shell.Parent = house
	local res: { [string]: any } = { parts = c.n, bays = #bays, enter = plan.enter, cleared = cleared }
	if plan.enter and plan.design and not reshell then
		local inner = xR - xL - 2 * WALL
		local room = {
			cf = frame * CFrame.new((xL + xR) / 2, 0.3, D / 2) * CFrame.Angles(0, math.pi, 0),
			w = inner,
			d = D - 2 * WALL,
			h = G - 1.3 - 0.3,
			doorX = -(doorX - (xL + xR) / 2),
			doorW = 4.6,
		}
		local ok, r = pcall(Interiors.furnish, house, { homeland = "Moon", design = plan.design, menu = plan.menu, room = room }, false)
		res.interior = if ok then r else tostring(r)
	end
	return res
end

local MENUS = {
	"Moon Sake, Plum Wine, Mist Tea",
	"Mist Tea, Moonpetal Tea, Rice Cakes",
	"Lake Sake, Barley Tea, Grilled Eel",
	"Night-bloom Tea, Plum Wine",
}

-- which houses open their doors: every teahouse and the roomiest shops, spread out
local function plans(houses: { Model }): { Plan }
	local out: { Plan } = {}
	local open: { Vector3 } = {}
	local shops = {}
	for _, h in houses do
		if h.Name == "MTeahouse" then
			table.insert(open, h:GetPivot().Position)
		elseif h.Name == "MShop" then
			local _, size = h:GetBoundingBox()
			table.insert(shops, { h = h, a = size.X * size.Z })
		end
	end
	table.sort(shops, function(a, b)
		return a.a > b.a
	end)
	local chosen: { [Model]: boolean } = {}
	local n = 0
	for _, s in shops do
		if n >= 22 then
			break
		end
		local p = s.h:GetPivot().Position
		local far = true
		for _, q in open do
			if (p - q).Magnitude < 34 then
				far = false
				break
			end
		end
		if far then
			chosen[s.h] = true
			table.insert(open, p)
			n += 1
		end
	end
	local k = 0
	for _, h in houses do
		local enter = h.Name == "MTeahouse" or chosen[h] == true
		local design, menu = nil, nil
		if enter then
			k += 1
			if h.Name == "MTeahouse" then
				design = if k % 2 == 0 then "izakaya" else "tearoom"
				menu = MENUS[(k % #MENUS) + 1]
			else
				design = ({ "scrollshop", "bladeshop", "izakaya", "tearoom", "bladeshop" })[(k % 5) + 1]
				menu = MENUS[(k % #MENUS) + 1]
			end
		end
		table.insert(out, { house = h, kind = h.Name, enter = enter, design = design, menu = menu })
	end
	return out
end

function MoonMachiya.build(opts: { root: Instance?, only: { [Model]: boolean }? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("MoonVibe")
	assert(root, "workspace.MoonVibe missing")
	local houses = (root :: Instance):FindFirstChild("Houses")
	assert(houses, "MoonVibe.Houses missing")
	assert(loadKit(), "machiya kit did not load")
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local backup = store:FindFirstChild(MoonMachiya.BACKUP) :: Folder?
	if not backup then
		local f = Instance.new("Folder")
		f.Name = MoonMachiya.BACKUP
		f.Parent = store
		backup = f
	end
	-- a fresh MoonVibe build leaves backups of houses that no longer exist
	local stale = 0
	for _, keep in (backup :: Folder):GetChildren() do
		local ref = keep:FindFirstChild("House") :: ObjectValue?
		if not (ref and ref.Value and ref.Value.Parent) then
			keep:Destroy()
			stale += 1
		end
	end
	local list: { Model } = {}
	for _, h in (houses :: Instance):GetChildren() do
		if h:IsA("Model") and TYPES[h.Name] and not h:GetAttribute("Machiya") and not (opts and opts.only and not opts.only[h]) then
			table.insert(list, h)
		end
	end
	local res = { houses = 0, skipped = 0, parts = 0, enterable = 0, furnished = 0, seats = 0, npcs = 0, cleared = 0, stale = stale, failed = {} :: { string } }
	local aside = store:FindFirstChild(MoonMachiya.BACKUP .. "Cleared") :: Folder?
	if not aside then
		local f = Instance.new("Folder")
		f.Name = MoonMachiya.BACKUP .. "Cleared"
		f.Parent = store
		aside = f
	end
	local loose: { Loose } = {}
	for _, name in LOOSE do
		local f = (root :: Instance):FindFirstChild(name)
		for _, m in if f then f:GetChildren() else {} do
			if m:IsA("Model") then
				table.insert(loose, { model = m, at = m:GetPivot().Position })
			elseif m:IsA("BasePart") then
				table.insert(loose, { model = m, at = m.Position })
			end
		end
	end
	local n = 0
	for _, plan in plans(list) do
		local r = compose(plan.house, plan, backup :: Folder, loose, aside :: Folder)
		if r then
			res.houses += 1
			res.cleared += r.cleared
			res.parts += r.parts
			if r.enter then
				res.enterable += 1
				local it = r.interior
				if type(it) == "table" and it.ok then
					res.furnished += 1
					res.seats += it.seats
					res.npcs += it.npcs
				else
					table.insert(res.failed, plan.house.Name .. ": " .. (if type(it) == "table" then tostring(it.why) else tostring(it)))
				end
			end
		else
			res.skipped += 1
		end
		n += 1
		if n % 6 == 0 then
			task.wait()
		end
	end
	return res
end

-- rebuilds the shell (meshes, colliders, steps, lamp) of every machiya already built, with the current kit and code,
-- from the old house kept in the backup; same seed, same bays, interiors untouched. opts.only limits it to some houses.
function MoonMachiya.reshell(opts: { only: { [Model]: boolean }? }?): { [string]: any }
	assert(loadKit(), "machiya kit did not load")
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local backup = store:FindFirstChild(MoonMachiya.BACKUP) :: Folder
	assert(backup, "no machiya backup")
	local res = { houses = 0, skipped = 0, parts = 0 }
	local n = 0
	for _, keep in backup:GetChildren() do
		local ref = keep:FindFirstChild("House") :: ObjectValue?
		local house = ref and ref.Value
		if not (house and house:IsA("Model") and house:IsDescendantOf(workspace) and house:GetAttribute("Machiya")) then
			continue
		end
		if opts and opts.only and not opts.only[house] then
			continue
		end
		local plan: Plan = { house = house, kind = house.Name, enter = house:GetAttribute("Enterable") == true }
		local r = compose(house, plan, backup, {}, keep :: any, keep :: Folder)
		if r then
			res.houses += 1
			res.parts += r.parts
		else
			res.skipped += 1
		end
		n += 1
		if n % 6 == 0 then
			task.wait()
		end
	end
	return res
end

-- refits the door steps of machiya already built to the current step rule, in place. The old steps of every house
-- that changes go to HomelandOld.MoonStepsV1 (one folder per house, ObjectValue back to it); a house whose ground
-- fits no plan keeps its steps.
function MoonMachiya.restep(opts: { root: Instance? }?): { [string]: number }
	local root = (opts and opts.root) or workspace:FindFirstChild("MoonVibe")
	local houses = root and root:FindFirstChild("Houses")
	assert(houses, "MoonVibe.Houses missing")
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local keep = store:FindFirstChild("MoonStepsV1")
	if not keep then
		keep = Instance.new("Folder")
		keep.Name = "MoonStepsV1"
		keep.Parent = store
	end
	local res = { houses = 0, changed = 0, kept = 0, odd = 0 }
	for _, house in houses:GetChildren() do
		local shell = house:FindFirstChild("Machiya")
		local floor = shell and shell:FindFirstChild("Floor") :: BasePart?
		local sill = shell and shell:FindFirstChild("Sill") :: BasePart?
		if not (house:IsA("Model") and house:GetAttribute("Machiya") and shell and floor and sill) then
			continue
		end
		local old = {}
		for _, d in (shell :: Instance):GetChildren() do
			if d.Name == "Step" and d:IsA("BasePart") then
				table.insert(old, d)
			end
		end
		if #old == 0 then
			continue
		end
		-- set by hand where the new steps tipped a narrow doorway out of pathfinding at radius 1.5
		if house:GetAttribute("KeepSteps") then
			continue
		end
		res.houses += 1
		local look = sill.CFrame.LookVector
		table.sort(old, function(a, b)
			return a.Position:Dot(look) < b.Position:Dot(look)
		end)
		local first = old[1]
		local base = first.Position - first.CFrame.LookVector * 0.55
		local frame = (first.CFrame - first.Position) + Vector3.new(base.X, floor.Position.Y - 0.15, base.Z)
		-- the frame found from the steps must put the sill where the builder did
		local s = frame:PointToObjectSpace(sill.Position)
		if math.abs(s.X) > 0.05 or math.abs(s.Y - 0.15) > 0.05 or math.abs(s.Z - WALL / 2) > 0.05 then
			res.odd += 1
			continue
		end
		local plan = stepPlan(frame, 0, first.Size.X)
		if not plan or #plan == 0 then
			res.kept += 1
			continue
		end
		local folder = Instance.new("Folder")
		folder.Name = house.Name .. "_" .. math.floor(sill.Position.X) .. "_" .. math.floor(sill.Position.Z)
		local ref = Instance.new("ObjectValue")
		ref.Name = "House"
		ref.Value = house
		ref.Parent = folder
		for _, d in old do
			d.Parent = folder
		end
		folder.Parent = keep
		makeSteps(shell :: Instance, frame, 0, first.Size.X, plan)
		res.changed += 1
	end
	return res
end

-- puts the old half-timber houses back
function MoonMachiya.revert(): number
	local store = ServerStorage:FindFirstChild("HomelandOld")
	local backup = store and store:FindFirstChild(MoonMachiya.BACKUP)
	if not backup then
		return 0
	end
	local n = 0
	for _, keep in backup:GetChildren() do
		local ref = keep:FindFirstChild("House") :: ObjectValue?
		local house = ref and ref.Value
		if house and house.Parent then
			for _, ch in house:GetChildren() do
				ch:Destroy()
			end
			for _, ch in keep:GetChildren() do
				if ch ~= ref then
					ch.Parent = house
				end
			end
			house:SetAttribute("Machiya", nil)
			house:SetAttribute("Enterable", nil)
			keep:Destroy()
			n += 1
		end
	end
	return n
end

return MoonMachiya
