--!strict
-- Elven living-wood fronts for the Elderwood town houses (art/elder_sylvan.py, kit 100310309091029 with four roof
-- variants and soft moss cushions; v2 93458359724348, v1 89898243993586). Each kit house (EHouseA to EHouseE,
-- EShop, ETerrace, EHerbHall) keeps its Model and attributes (Door, Out, Street, Village) but its old half-timber
-- meshes, colliders, seats, lamps and flower rows move to ServerStorage.HomelandOld.ElderSylvanV1 (one folder per house,
-- an ObjectValue pointing back), and a sylvan house is composed in its footprint: a mossy fieldstone ground storey with
-- lancet bays laid out from the door (window, twin lancets, shop counter, a living trunk grown into the wall), a carved
-- band on branch brackets, one or two jettied board storeys above (lancet, twin, leaf-rose window, balcony), a steep
-- bell-cast leaf-shingle roof in one of the forest shingle tones, gables with a rose window and curled bargeboards,
-- living trunk posts at the front corners. Colliders are boxes and wedges that match the shell; the open door arch
-- leaves a 4.9 by 8.6 doorway. Enterable houses get a ground-floor room furnished by HomelandInteriors.
-- Lakeside (the Melodin terraces) is left as it is. ElderSylvan.revert() puts the old houses back.
-- Run from Studio: require(...Map.ElderSylvan).build()
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local Interiors = require(script.Parent.HomelandInteriors) :: any

local ElderSylvan = {}

ElderSylvan.KIT = 100310309091029
ElderSylvan.BACKUP = "ElderSylvanV1"
-- roof bays: four variants (moss, leaf tufts or carved sprigs on the ridge), never the same one twice in a row
local ROOFS = { "Roof", "RoofB", "RoofC", "RoofD" }
local TYPES = {
	EHouseA = true,
	EHouseB = true,
	EHouseC = true,
	EHouseD = true,
	EHouseE = true,
	EShop = true,
	ETerrace = true,
	EHerbHall = true,
}
local SKIP_VILLAGE = { Lakeside = true }
local G = 13.5
local U = 9
local JETTY = 0.7
local KIT_DEPTH = 24
local BAY = 6
local WALL = 0.9
-- the Elder palette: fieldstone, warm boards, dark living bark, moss, gold; shingles in four forest tones
local STONE = { Color3.fromRGB(132, 126, 108), Color3.fromRGB(120, 118, 102) }
local WOOD = { Color3.fromRGB(150, 108, 62), Color3.fromRGB(134, 96, 58) }
local BARK = { Color3.fromRGB(70, 52, 36), Color3.fromRGB(62, 46, 34) }
local MOSS = Color3.fromRGB(78, 104, 52)
local GOLD = Color3.fromRGB(196, 158, 82)
-- window panes burn low: NightGlow leans them amber and Neon brightens them again, so a full amber clipped to orange
local GLASS = Color3.fromRGB(190, 140, 90)
-- how much darker than GLASS a pane is stored: the ground arches are large, the upper lancets are seen up close from
-- the balconies and bridges, so both burn well under a lantern
local DIM_GROUND, DIM_UPPER = 0.5, 0.35
local PANE_GROUND, PANE_UPPER = 0.45, 0.5
-- ground-storey glass by kit module: the side walls' slits sit at ground height with the arches, while the gable
-- rounds sit up in the roof with the lancets; only the big arches get a room-side pane
local GROUND_GLASS = { GWin = true, GTwin = true, GRoot = true, Side = true }
local INNER_GLASS_MODS = { GWin = true, GTwin = true }
-- the room side of a lit ground window: tinted glass in front of the Neon pane, so from inside it reads as glass
-- with lamplight behind rather than a solid orange sheet
local INNER_GLASS = Color3.fromRGB(88, 74, 56)
local SHINGLE = {
	Color3.fromRGB(74, 88, 52),
	Color3.fromRGB(92, 78, 50),
	Color3.fromRGB(94, 78, 54),
	Color3.fromRGB(66, 80, 60),
}
local LOOK: { [string]: { any } } = {
	Stone = { "stone", Enum.Material.Cobblestone },
	Wood = { "wood", Enum.Material.WoodPlanks },
	Bark = { "bark", Enum.Material.Wood },
	Shingle = { "shingle", Enum.Material.Slate },
	Moss = { "moss", Enum.Material.Grass },
	Gold = { "gold", Enum.Material.Metal },
	Glass = { "glass", Enum.Material.SmoothPlastic },
}

local kit: { [string]: { MeshPart } } = {}
-- points the Elderwood townsfolk walk or stand on (shared/Data/NpcTownsfolk); a shell never grows over them
local paths: { Vector3 }? = nil

local function townsfolkPoints(): { Vector3 }
	if paths then
		return paths
	end
	local out: { Vector3 } = {}
	local ok, list = pcall(function()
		return require(game:GetService("ReplicatedStorage").Shared.Data.NpcTownsfolk) :: any
	end)
	for _, e in if ok then list else {} do
		if e.home == "elder" then
			if e.route then
				for i = 1, #e.route do
					local a, b = e.route[i], e.route[i % #e.route + 1]
					local pa, pb = Vector3.new(a[1], a[2], a[3]), Vector3.new(b[1], b[2], b[3])
					local n = math.max(1, math.ceil((pb - pa).Magnitude))
					for k = 0, n - 1 do
						table.insert(out, pa:Lerp(pb, k / n))
					end
				end
			end
			if e.pos then
				table.insert(out, e.pos)
			end
		end
	end
	paths = out
	return out
end

-- pulls the footprint back off any townsfolk point within a body width of it: the back wall forward, or a side in
local function keepPaths(frame: CFrame, xL: number, xR: number, D: number): (number, number, number)
	local centre = frame.Position
	for _, q in townsfolkPoints() do
		if (q - centre).Magnitude < 70 then
			local p = frame:PointToObjectSpace(q)
			if p.Y > -6 and p.Y < 10 and p.X > xL - 1.6 and p.X < xR + 1.6 and p.Z > 1 and p.Z < D + 1.6 then
				if p.Z > D * 0.5 and p.Z - 1.6 > 14 then
					D = math.min(D, p.Z - 1.6)
				elseif p.X > 0 then
					xR = math.min(xR, p.X - 1.6)
				else
					xL = math.max(xL, p.X + 1.6)
				end
			end
		end
	end
	return xL, xR, D
end
local LOOSE = { "Flora", "Props", "Rocks", "Trees", "Lamps", "LeafDensity", "Stalls" }

local function loadKit(): boolean
	if next(kit) then
		return true
	end
	local ok, asset = pcall(function()
		return InsertService:LoadAsset(ElderSylvan.KIT)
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

type Look = {
	stone: Color3,
	wood: Color3,
	bark: Color3,
	shingle: Color3,
	moss: Color3,
	gold: Color3,
	glass: Color3,
	glow: boolean,
}
type Ctx = { house: Model, frame: CFrame, look: Look, n: number, inner: boolean? }

-- a tinted glass copy of a ground window pane, set just inside the wall face (kit wall 0 to 0.9, the pane at 0.55 to
-- 0.67); z is the pane's centre depth in module space
function ElderSylvan.innerPane(pane: BasePart, z: number, folder: Instance): BasePart
	local q = pane:Clone()
	q.Name = "PaneInner"
	q.Material = Enum.Material.Glass
	q.Color = INNER_GLASS
	q.Transparency = 0.3
	q.Reflectance = 0.05
	q.CastShadow = false
	q.CFrame = pane.CFrame * CFrame.new(0, 0, 0.8 - z)
	q.Parent = folder
	return q
end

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
		if mat == "Glass" then
			-- NightGlow lights parts named Paper (Neon) after dusk; unlit windows stay a dim amber pane
			p.Name = if c.look.glow then "Paper" else "PaperShut"
			-- ground-floor arches burn lower than the small upper windows, so a lit front stays a soft glow
			p.Color = colour:Lerp(Color3.new(), if GROUND_GLASS[mod] then DIM_GROUND else DIM_UPPER)
			if not c.look.glow then
				p.Color = Color3.fromRGB(96, 84, 62)
			end
			p.Material = if c.look.glow then Enum.Material.Neon else Enum.Material.SmoothPlastic
			p.CastShadow = false
			-- a see-through pane: the Neon reads as lamplight behind glass with the room's depth, not a flat orange card
			p.Transparency = if GROUND_GLASS[mod] then PANE_GROUND else PANE_UPPER
			if c.inner and INNER_GLASS_MODS[mod] then
				ElderSylvan.innerPane(p, src.Position.Z * k.Z, folder)
			end
		else
			p.Name = mod .. mat
		end
		p.Parent = folder
		c.n += 1
	end
end

function ElderSylvan.roofVariant(rng: Random, last: string): string
	local list = {}
	for _, r in ROOFS do
		if r ~= last and kit[r] then
			table.insert(list, r)
		end
	end
	return if #list > 0 then list[rng:NextInteger(1, #list)] else "Roof"
end

function ElderSylvan.shingleShade(base: Color3, rng: Random): Color3
	local t = rng:NextNumber(-1, 1)
	return if t < 0 then base:Lerp(Color3.new(), -t * 0.1) else base:Lerp(Color3.fromRGB(150, 150, 120), t * 0.07)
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
local function measure(house: Model, frame: CFrame): (number?, number, number, number, number)
	local x0, x1, z1, y0, y1 = math.huge, -math.huge, -math.huge, math.huge, -math.huge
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
						y0, y1 = math.min(y0, w.Y), math.max(y1, w.Y)
					end
				end
			end
		end
	end
	if not any then
		return nil, 0, 0, 0, 0
	end
	return x0, x1, z1, y0, y1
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
	EShop = { { "GWin", 3 }, { "GShop", 4 }, { "GTwin", 2 } },
	EHerbHall = { { "GTwin", 4 }, { "GWin", 3 }, { "GShop", 2 } },
	default = { { "GWin", 5 }, { "GTwin", 4 } },
}
local UPPER: { { any } } = { { "UWin", 5 }, { "UTwin", 4 } }

type Loose = { model: Instance, at: Vector3, box: CFrame?, size: Vector3? }

-- forest dressing (flora, props, rocks) whose pivot now falls inside the house goes aside with the backup
-- the ElderVibe build a backup entry belongs to; a rebuild makes a new ElderVibe, and entries of the old one go stale
local stamp: string? = nil

local function clearInside(frame: CFrame, xL: number, xR: number, D: number, top: number, loose: { Loose }, aside: Folder): number
	local n = 0
	for _, l in loose do
		if l.model.Parent and l.model.Parent ~= aside then
			-- the pivot, or a point well inside the piece's bounds (a bush beside the wall whose crown reaches into the room)
			local pts = { l.at }
			if l.box and l.size then
				for _, sx in { -0.3, 0.3 } do
					for _, sz in { -0.3, 0.3 } do
						table.insert(pts, l.box:PointToWorldSpace(Vector3.new(sx * l.size.X, 0, sz * l.size.Z)))
					end
				end
			end
			local inside = false
			for _, q in pts do
				local p = frame:PointToObjectSpace(q)
				if p.X > xL + 0.3 and p.X < xR - 0.3 and p.Z > 0.3 and p.Z < D - 0.3 and p.Y > -4 and p.Y < top then
					inside = true
					break
				end
			end
			if inside then
				l.model:SetAttribute("SylvanFrom", l.model.Parent and l.model.Parent:GetFullName())
				l.model:SetAttribute("SylvanBuild", stamp)
				l.model.Parent = aside
				n += 1
			end
		end
	end
	return n
end

-- a flagstone pavement along the street front, in short runs that follow the ground; runs over water, slopes or
-- anything solid (stairs, walls, bridges) are left out. Flags do not collide, so pathfinding sees the street as before.
local function dressFront(house: Model): number
	local shell = house:FindFirstChild("Sylvan")
	local plinth = shell and shell:FindFirstChild("Plinth") :: BasePart?
	local door, outAttr = house:GetAttribute("Door"), house:GetAttribute("Out")
	if not shell or not plinth or shell:FindFirstChild("Apron") or typeof(door) ~= "Vector3" or typeof(outAttr) ~= "Vector3" then
		return 0
	end
	local frame = CFrame.lookAt(door, door + Vector3.new(outAttr.X, 0, outAttr.Z).Unit)
	local mid = frame:PointToObjectSpace(plinth.Position)
	local xL, xR = mid.X - plinth.Size.X / 2, mid.X + plinth.Size.X / 2
	local hasSteps = shell:FindFirstChild("Step") ~= nil
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	rays.IgnoreWater = false
	local solid = OverlapParams.new()
	solid.FilterType = Enum.RaycastFilterType.Exclude
	solid.FilterDescendantsInstances = { house }
	solid.RespectCanCollide = true
	local apron = Instance.new("Folder")
	apron.Name = "Apron"
	local n = 0
	local runs = math.max(1, math.floor((xR - xL) / 3 + 0.5))
	local w = (xR - xL) / runs
	local stone = plinth.Color
	for i = 1, runs do
		local x = xL + (i - 0.5) * w
		if not (hasSteps and math.abs(x) < 3.2) then
			local lo, hi, ok = math.huge, -math.huge, true
			for _, sx in { -w / 2 + 0.2, 0, w / 2 - 0.2 } do
				for _, sz in { -0.6, -2.4 } do
					local q = frame * Vector3.new(x + sx, 0, sz)
					local hit = workspace:Raycast(q + Vector3.new(0, 5, 0), Vector3.new(0, -12, 0), rays)
					if not hit or hit.Material == Enum.Material.Water then
						ok = false
					else
						local y = hit.Position.Y - frame.Position.Y
						lo, hi = math.min(lo, y), math.max(hi, y)
					end
				end
			end
			if ok and hi - lo <= 0.5 and hi < 0.4 and hi > -2.5 then
				local cf = frame * CFrame.new(x, (hi + 0.06 + lo - 1) / 2, -1.5)
				local size = Vector3.new(w - 0.12, hi + 0.06 - (lo - 1), 3)
				local clash = false
				for _, p in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 1.5, 0), Vector3.new(w - 0.3, 2, 2.8), solid) do
					if not p:IsA("Terrain") then
						clash = true
						break
					end
				end
				if not clash then
					local f = Instance.new("Part")
					f.Name = "Flags"
					f.Anchored = true
					f.CanCollide = false
					f.CanQuery = false
					f.CanTouch = false
					f.Material = Enum.Material.Pavement
					-- each run a shade off its neighbour so the pavement never reads as one poured slab
					f.Color = stone:Lerp(Color3.fromRGB(110, 104, 90), (i % 3) * 0.18)
					f.Size = size
					f.CFrame = cf
					f.Parent = apron
					n += 1
				end
			end
		end
	end
	apron.Parent = shell
	return n
end

-- dresses every composed house front that has none yet (a rebuild calls it from build())
function ElderSylvan.dressFronts(root: Instance?): number
	local houses = ((root or workspace:FindFirstChild("ElderVibe")) :: Instance):FindFirstChild("Houses")
	local n, k = 0, 0
	for _, h in if houses then houses:GetChildren() else {} do
		if h:IsA("Model") and h:GetAttribute("Sylvan") then
			n += dressFront(h)
			k += 1
			if k % 20 == 0 then
				task.wait()
			end
		end
	end
	return n
end

-- true when another house's collider stands inside a corner post's trunk and root spread (the post at cf, its foot)
function ElderSylvan.postClash(house: Model, cf: CFrame, top: number): boolean
	local houses = house.Parent
	if not houses then
		return false
	end
	local q = OverlapParams.new()
	q.FilterType = Enum.RaycastFilterType.Include
	local others = {}
	for _, h in houses:GetChildren() do
		if h ~= house then
			table.insert(others, h)
		end
	end
	q.FilterDescendantsInstances = others
	for _, p in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 1 + (top - 1) / 2, 0), Vector3.new(3.4, top - 1, 3.4), q) do
		if p.Name == "Collider" then
			return true
		end
	end
	return false
end

local function compose(house: Model, plan: Plan, backup: Folder, loose: { Loose }, aside: Folder): { [string]: any }?
	local door = house:GetAttribute("Door")
	local outAttr = house:GetAttribute("Out")
	if typeof(door) ~= "Vector3" or typeof(outAttr) ~= "Vector3" then
		return nil
	end
	local out = Vector3.new(outAttr.X, 0, outAttr.Z).Unit
	local frame = CFrame.lookAt(door, door + out)
	local x0, x1, z1, y0, y1 = measure(house, frame)
	if not x0 then
		return nil
	end
	local xL, xR = (x0 :: number) + 0.5, (x1 :: number) - 0.5
	if xL > -2.6 or xR < 2.6 then
		return nil
	end
	xL, xR = math.min(xL, -3), math.max(xR, 3)
	local D = math.clamp((z1 :: number) - 0.5, 14, 30)
	xL, xR, D = keepPaths(frame, xL, xR, D)
	if xL > -3 or xR < 3 then
		return nil
	end
	local seed = math.floor(math.abs(door.X * 7.31 + door.Z * 3.17)) % 100000
	local rng = Random.new(seed)
	local kind = plan.kind
	local uppers = if (y1 :: number) > 42 or kind == "EHouseD" then 2 else 1
	if kind == "EShop" or kind == "EHerbHall" then
		uppers = 1
	end
	local top = G + U * uppers
	local cleared = clearInside(frame, xL, xR, D, top, loose, aside)
	local shade = rng:NextInteger(1, 2)
	local look: Look = {
		stone = STONE[rng:NextInteger(1, 2)],
		wood = WOOD[shade],
		bark = BARK[rng:NextInteger(1, 2)],
		shingle = SHINGLE[rng:NextInteger(1, #SHINGLE)],
		moss = MOSS,
		gold = GOLD,
		glass = GLASS,
		glow = plan.enter or rng:NextNumber() < 0.45,
	}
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
	keep:SetAttribute("SylvanBuild", stamp)
	house:SetAttribute("Sylvan", true)
	house:SetAttribute("Enterable", plan.enter or nil)
	local shell = Instance.new("Folder")
	shell.Name = "Sylvan"
	local c: Ctx = { house = house, frame = frame, look = look, n = 0, inner = plan.enter }
	-- bays: the door bay is centred on the door, the runs either side split into bays of about 6
	local bays: { { x: number, w: number, g: string, u: { string } } } = {}
	local left, right = split(-3 - xL), split(xR - 3)
	local doorW = BAY
	if #left == 0 then
		doorW += (-3 - xL)
	end
	if #right == 0 then
		doorW += (xR - 3)
	end
	local doorX = if #left == 0 and #right == 0
		then (xL + xR) / 2
		elseif #left == 0 then (xL + 3) / 2
		elseif #right == 0 then (xR - 3) / 2
		else 0
	local x = xL
	for i = #left, 1, -1 do
		local w = left[i]
		table.insert(bays, { x = x + w / 2, w = w, g = "", u = {} })
		x += w
	end
	table.insert(bays, { x = doorX, w = doorW, g = if plan.enter then "GDoor" else "GShut", u = {} })
	local doorIndex = #bays
	x = 3
	for _, w in right do
		table.insert(bays, { x = x + w / 2, w = w, g = "", u = {} })
		x += w
	end
	local rootDone = kind == "EShop" or kind == "EHerbHall" or rng:NextNumber() < 0.45
	local roseDone, balcDone = false, false
	for i, b in bays do
		if b.g == "" then
			if not rootDone and math.abs(i - doorIndex) >= 2 and b.w >= BAY * 0.8 and (i == 1 or i == #bays) then
				b.g = "GRoot"
				rootDone = true
			elseif kind == "EShop" and math.abs(i - doorIndex) == 1 and rng:NextNumber() < 0.75 then
				b.g = "GShop"
			else
				b.g = pick(rng, GROUND[kind] or GROUND.default)
			end
		end
		for s = 1, uppers do
			local u: string
			if b.g == "GRoot" then
				u = "UTrunk"
			elseif s == 1 and i == doorIndex and not balcDone and rng:NextNumber() < 0.5 then
				u = "UBalc"
				balcDone = true
			elseif s == uppers and not roseDone and b.w >= BAY * 0.8 and rng:NextNumber() < (if i == doorIndex then 0.6 else 0.15) then
				u = "URose"
				roseDone = true
			else
				u = pick(rng, UPPER)
			end
			b.u[s] = u
		end
	end
	local S = D + JETTY
	local roofK = S / KIT_DEPTH
	local lastRoof = ""
	local baseShingle = look.shingle
	for _, b in bays do
		local sx = b.w / BAY
		put(c, b.g, CFrame.new(b.x, 0, 0), Vector3.new(sx, 1, 1), shell)
		put(c, "Brace", CFrame.new(b.x, G, 0), Vector3.new(sx, 1, 1), shell)
		for s, u in b.u do
			put(c, u, CFrame.new(b.x, G + U * (s - 1), -JETTY), Vector3.new(sx, 1, 1), shell)
		end
		local roof = ElderSylvan.roofVariant(rng, lastRoof)
		lastRoof = roof
		-- each bay's shingles a shade off the house tone, so a long roof never reads as one flat plane from above
		look.shingle = ElderSylvan.shingleShade(baseShingle, rng)
		put(c, roof, CFrame.new(b.x, top, -JETTY), Vector3.new(sx, roofK, roofK), shell)
		look.shingle = baseShingle
	end
	-- one or two lancet dormers on the street slope, never over the door bay's balcony or a trunk
	local dormers = 0
	for i, b in bays do
		if dormers < (if #bays >= 5 then 2 else 1) and i ~= doorIndex and b.g ~= "GRoot" and b.w >= BAY * 0.8 and rng:NextNumber() < 0.5 then
			put(c, "Dormer", CFrame.new(b.x, top + 2.6 * 0.85 - 0.15, -JETTY + 2.6), Vector3.new(1, 1, 1), shell)
			dormers += 1
		end
	end
	-- gables and side walls; a side module's face looks out of the house
	put(c, "Gable", CFrame.new(xR, top, -JETTY + S / 2), Vector3.new(1, roofK, roofK), shell)
	put(c, "Gable", CFrame.new(xL, top, -JETTY + S / 2) * CFrame.Angles(0, math.pi, 0), Vector3.new(1, roofK, roofK), shell)
	local function sideRun(at: (number) -> CFrame, len: number)
		local z = 0
		for _, w in split(len) do
			put(c, "Side", at(z + w / 2), Vector3.new(w / BAY, 1, 1), shell)
			for s = 2, uppers do
				put(c, if (s + math.floor(z)) % 2 == 0 then "UWin" else "UTwin", at(z + w / 2) * CFrame.new(0, G + U * (s - 1), 0), Vector3.new(w / BAY, 1, 1), shell)
			end
			z += w
		end
	end
	-- local -Z of a module faces out: the +x side turns the face toward +x
	sideRun(function(z)
		return CFrame.new(xR, 0, z) * CFrame.Angles(0, -math.pi / 2, 0)
	end, D)
	sideRun(function(z)
		return CFrame.new(xL, 0, D - z) * CFrame.Angles(0, math.pi / 2, 0)
	end, D)
	sideRun(function(z)
		return CFrame.new(xR - z, 0, D) * CFrame.Angles(0, math.pi, 0)
	end, xR - xL)
	-- living trunk posts at the front corners, standing to the eaves, except where a neighbour's wall stands so close
	-- that the trunk or its roots would grow through it
	local postK = top / (G + U)
	local posts: { number } = {}
	for _, px in { xL + 0.4, xR - 0.4 } do
		if not ElderSylvan.postClash(house, frame * CFrame.new(px, 0, -0.35), top) then
			table.insert(posts, px)
			put(c, "Post", CFrame.new(px, 0, -0.35) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0), Vector3.new(1, postK, 1), shell)
		end
	end
	-- plinth under the whole house down to the old base, and the ground-floor boards
	local plinth = Instance.new("Part")
	plinth.Name = "Plinth"
	plinth.Anchored = true
	plinth.Material = Enum.Material.Cobblestone
	plinth.Color = look.stone
	local bottom = math.min((y0 :: number) - 0.5, -1.5)
	plinth.Size = Vector3.new(xR - xL, -bottom, D)
	plinth.CFrame = frame * CFrame.new((xL + xR) / 2, bottom / 2, D / 2)
	plinth.Parent = shell
	local floor = Instance.new("Part")
	floor.Name = "Floor"
	floor.Anchored = true
	floor.Material = Enum.Material.WoodPlanks
	floor.Color = look.wood
	floor.Size = Vector3.new(xR - xL - 2 * WALL, 0.3, D - 2 * WALL)
	floor.CFrame = frame * CFrame.new((xL + xR) / 2, 0.15, D / 2)
	local sill = floor:Clone()
	sill.Name = "Sill"
	sill.Size = Vector3.new(math.min(bays[doorIndex].w, 5), 0.3, WALL + 0.2)
	sill.CFrame = frame * CFrame.new(bays[doorIndex].x, 0.15, WALL / 2)
	-- level with the floor and the plinth carries the step, so the board is looks only: as a collider its edges in the
	-- doorway broke pathfinding through two doors
	sill.CanCollide = false
	sill.Parent = shell
	floor.Parent = shell
	-- the ground room's ceiling: planks under the upper floor, with living-wood beams across
	local ceil = floor:Clone()
	ceil.Name = "Ceiling"
	ceil.CanCollide = true
	ceil.Size = Vector3.new(xR - xL - 2 * WALL, 0.4, D - 2 * WALL)
	ceil.CFrame = frame * CFrame.new((xL + xR) / 2, G - 0.4, D / 2)
	ceil.Color = look.wood:Lerp(Color3.new(), 0.2)
	ceil.Parent = shell
	for _, t in { 0.3, 0.55, 0.8 } do
		local beam = floor:Clone()
		beam.Name = "Beam"
		beam.Shape = Enum.PartType.Cylinder
		beam.CanCollide = false
		beam.CanQuery = false
		beam.Material = Enum.Material.Wood
		beam.Color = look.bark
		beam.Size = Vector3.new(xR - xL - 2 * WALL, 0.9, 0.9)
		beam.CFrame = frame * CFrame.new((xL + xR) / 2, G - 1.05, D * t)
		beam.Parent = shell
	end
	-- colliders
	for i, b in bays do
		local bx0, bx1 = b.x - b.w / 2, b.x + b.w / 2
		if i == doorIndex and plan.enter then
			-- the collider opening is a hair wider than the arch at 8.6, which keeps the pathfinding voxels open
			local half = math.min(2.45, b.w / 2 - 0.3)
			boxAt(c, Vector3.new(bx0, 0, 0), Vector3.new(b.x - half, G, WALL))
			boxAt(c, Vector3.new(b.x + half, 0, 0), Vector3.new(bx1, G, WALL))
			boxAt(c, Vector3.new(b.x - half, 8.6, 0), Vector3.new(b.x + half, G, WALL))
		else
			boxAt(c, Vector3.new(bx0, 0, 0), Vector3.new(bx1, G, WALL))
		end
		if b.g == "GRoot" then
			boxAt(c, Vector3.new(b.x - 2.1 * b.w / BAY, 0, -1.5), Vector3.new(b.x + 2.1 * b.w / BAY, G, 0))
		elseif b.g == "GShop" then
			boxAt(c, Vector3.new(b.x - 2.3 * b.w / BAY, 0, -1.4), Vector3.new(b.x + 2.3 * b.w / BAY, 3.3, 0))
		end
	end
	boxAt(c, Vector3.new(xL, G, -JETTY), Vector3.new(xR, top, WALL - JETTY))
	boxAt(c, Vector3.new(xL, 0, 0), Vector3.new(xL + WALL, top, D))
	boxAt(c, Vector3.new(xR - WALL, 0, 0), Vector3.new(xR, top, D))
	boxAt(c, Vector3.new(xL, 0, D - WALL), Vector3.new(xR, top, D))
	boxAt(c, Vector3.new(xL, G - 0.6, 0), Vector3.new(xR, G, D))
	boxAt(c, Vector3.new(xL, G, -JETTY), Vector3.new(xR, top, D))
	for _, px in posts do
		boxAt(c, Vector3.new(px - 0.85, 0, -1.2), Vector3.new(px + 0.85, top, 0.5))
	end
	local rise = S / 2 * 0.85
	local roofW = xR - xL
	-- wedges: the low edge toward local -Z, so the street slope keeps the house frame and the back slope turns round
	collider(c, CFrame.new((xL + xR) / 2, top + rise / 2, -JETTY + S / 4), Vector3.new(roofW, rise, S / 2), true)
	collider(c, CFrame.new((xL + xR) / 2, top + rise / 2, -JETTY + S * 0.75) * CFrame.Angles(0, math.pi, 0), Vector3.new(roofW, rise, S / 2), true)
	-- a gold-framed lantern on a curled bracket by the door of lit houses; NightGlow switches its light at dusk
	if look.glow then
		local side = if rng:NextNumber() < 0.5 then -1 else 1
		local at = frame * CFrame.new(doorX + side * (doorW / 2 + 0.2), 8.4, -1.2)
		local lamp = Instance.new("Part")
		lamp.Name = "Lamp"
		lamp.Size = Vector3.new(1, 1, 1)
		lamp.Transparency = 1
		lamp.Anchored = true
		lamp.CanCollide = false
		lamp.CanQuery = false
		lamp.CanTouch = false
		lamp.CFrame = at
		local paper = Instance.new("Part")
		paper.Name = "Paper"
		paper.Anchored = true
		paper.CanCollide = false
		paper.CanQuery = false
		paper.CanTouch = false
		paper.CastShadow = false
		paper.Material = Enum.Material.Neon
		paper.Color = GLASS
		paper.Size = Vector3.new(0.7, 0.95, 0.7)
		paper.CFrame = at
		paper.Parent = shell
		for _, dy in { 0.6, -0.6 } do
			local cap = paper:Clone()
			cap.Name = "LampCap"
			cap.Material = Enum.Material.Metal
			cap.Color = GOLD
			cap.Size = Vector3.new(1.0, 0.22, 1.0)
			cap.CFrame = at * CFrame.new(0, dy, 0)
			cap.Parent = shell
		end
		local arm = paper:Clone()
		arm.Name = "LampArm"
		arm.Material = Enum.Material.Wood
		arm.Color = look.bark
		arm.Size = Vector3.new(0.22, 0.22, 1.3)
		arm.CFrame = at * CFrame.new(0, 0.95, 0.6)
		arm.Parent = shell
		local light = Instance.new("PointLight")
		light.Color = Color3.fromRGB(255, 186, 118)
		light.Range = 9
		light.Brightness = 0.5
		light.Shadows = false
		light.Enabled = false
		light.Parent = lamp
		lamp.Parent = shell
	end
	-- stone steps up to the doorway where the street falls away below the sill (pathfinding climbs no more than about
	-- half a stud without jumping)
	local db = bays[doorIndex]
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
	local steps = math.ceil((0.3 - low) / 0.45) - 1
	for i = 1, math.min(steps, 6) do
		local h = 0.3 - i * (0.3 - low) / (steps + 1)
		local st = Instance.new("Part")
		st.Name = "Step"
		st.Anchored = true
		st.Material = Enum.Material.Cobblestone
		st.Color = look.stone
		st.Size = Vector3.new(math.min(db.w, 5.6), h - low + 0.6, 1.1)
		st.CFrame = frame * CFrame.new(db.x, (h + low - 0.6) / 2, -0.55 - (i - 1) * 1.1)
		st.Parent = shell
	end
	shell.Parent = house
	local res: { [string]: any } = { parts = c.n, bays = #bays, enter = plan.enter, cleared = cleared, uppers = uppers }
	if plan.enter and plan.design then
		local inner = xR - xL - 2 * WALL
		local room = {
			cf = frame * CFrame.new((xL + xR) / 2, 0.3, D / 2) * CFrame.Angles(0, math.pi, 0),
			w = inner,
			d = D - 2 * WALL,
			h = G - 1.6 - 0.3,
			doorX = -(doorX - (xL + xR) / 2),
			doorW = 4.6,
		}
		local ok, r = pcall(Interiors.furnish, house, { homeland = "Elder", design = plan.design, menu = plan.menu, room = room }, false)
		res.interior = if ok then r else tostring(r)
	end
	return res
end

local MENUS = {
	"Dewleaf Tea, Honeybark Cider, Moonpetal Brew",
	"Elderflower Wine, Acorn Bread, Mossberry Tart",
	"Sunleaf Tea, Honey Mead, Forest Stew",
	"Healing Draught, Dewleaf Tea, Spirit Tonic",
}

-- which houses open their doors: every shop and herb hall, plus the roomiest houses spread out
local function plans(houses: { Model }): { Plan }
	local out: { Plan } = {}
	local open: { Vector3 } = {}
	local others = {}
	for _, h in houses do
		if h.Name == "EShop" or h.Name == "EHerbHall" then
			table.insert(open, h:GetPivot().Position)
		else
			local _, size = h:GetBoundingBox()
			table.insert(others, { h = h, a = size.X * size.Z })
		end
	end
	table.sort(others, function(a, b)
		return a.a > b.a
	end)
	local chosen: { [Model]: boolean } = {}
	local n = 0
	for _, s in others do
		if n >= 40 then
			break
		end
		local p = s.h:GetPivot().Position
		local far = true
		for _, q in open do
			if (p - q).Magnitude < 40 then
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
		local enter = h.Name == "EShop" or h.Name == "EHerbHall" or chosen[h] == true
		local design, menu = nil, nil
		if enter then
			k += 1
			menu = MENUS[(k % #MENUS) + 1]
			if h.Name == "EHerbHall" then
				design = "apothecary"
				menu = MENUS[4]
			elseif h.Name == "EShop" then
				design = ({ "bladewright", "teahouse", "apothecary" })[(k % 3) + 1]
			else
				design = ({ "teahouse", "elderinn", "bladewright", "teahouse" })[(k % 4) + 1]
			end
		end
		table.insert(out, { house = h, kind = h.Name, enter = enter, design = design, menu = menu })
	end
	return out
end

function ElderSylvan.build(opts: { root: Instance?, only: { [Model]: boolean }? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("ElderVibe")
	assert(root, "workspace.ElderVibe missing")
	local houses = (root :: Instance):FindFirstChild("Houses")
	assert(houses, "ElderVibe.Houses missing")
	assert(loadKit(), "sylvan kit did not load")
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	stamp = (root :: Instance):GetAttribute("SylvanBuild") :: string?
	if not stamp then
		stamp = game:GetService("HttpService"):GenerateGUID(false)
		;(root :: Instance):SetAttribute("SylvanBuild", stamp)
	end
	ElderSylvan.prune(root :: Instance)
	local backup = store:FindFirstChild(ElderSylvan.BACKUP) :: Folder?
	if not backup then
		local f = Instance.new("Folder")
		f.Name = ElderSylvan.BACKUP
		f.Parent = store
		backup = f
	end
	local list: { Model } = {}
	for _, h in (houses :: Instance):GetChildren() do
		if
			h:IsA("Model")
			and TYPES[h.Name]
			and not SKIP_VILLAGE[h:GetAttribute("Village") or ""]
			and not h:GetAttribute("Sylvan")
			and not (opts and opts.only and not opts.only[h])
		then
			table.insert(list, h)
		end
	end
	local res = { houses = 0, skipped = 0, parts = 0, enterable = 0, furnished = 0, seats = 0, npcs = 0, cleared = 0, failed = {} :: { string } }
	local aside = store:FindFirstChild(ElderSylvan.BACKUP .. "Cleared") :: Folder?
	if not aside then
		local f = Instance.new("Folder")
		f.Name = ElderSylvan.BACKUP .. "Cleared"
		f.Parent = store
		aside = f
	end
	local loose: { Loose } = {}
	for _, name in LOOSE do
		local f = (root :: Instance):FindFirstChild(name)
		for _, m in if f then f:GetChildren() else {} do
			if m:IsA("Model") and name == "Trees" then
				-- a tree goes only when its trunk stands inside; its crown over a roof is CanopyClear's business
				table.insert(loose, { model = m, at = m:GetPivot().Position })
			elseif m:IsA("Model") then
				local cf, size = m:GetBoundingBox()
				table.insert(loose, { model = m, at = m:GetPivot().Position, box = cf, size = size })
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
	res.flags = ElderSylvan.dressFronts(root)
	res.cross = ElderSylvan.crossGables(root)
	return res
end

-- cross gables: a street-facing gable over the door bays of some of the wider houses, so the long roofs break up
-- seen from high up. It reads the composed shell (the street roof wedge gives the frame, the eave height and the
-- depth), so build() runs it last and it also runs on a town already in place. The cross roof stays inside the main
-- roof's footprint and under its ridge, so it cannot reach a neighbour or a tree. Lancet dormers it would cover go to
-- HomelandOld.ElderSylvanV1Cross (uncross() puts them back); the new pieces carry the Cross attribute.
local CROSS_SHARE = 0.45
local CROSS_MIN_ROOF = 16

local function hash01(v: Vector3, salt: number): number
	local f = math.sin(v.X * 12.9898 + v.Z * 78.233 + salt * 37.719) * 43758.5453
	return f - math.floor(f)
end

local function crossOne(house: Model, store: Instance, res: { [string]: number })
	local shell = house:FindFirstChild("Sylvan")
	local door, out = house:GetAttribute("Door"), house:GetAttribute("Out")
	if not shell or typeof(door) ~= "Vector3" or typeof(out) ~= "Vector3" or hash01(door, 1) >= CROSS_SHARE then
		return
	end
	local wedge: BasePart? = nil
	for _, ch in house:GetChildren() do
		if ch:IsA("WedgePart") and ch.Name == "Collider" and ch.CFrame.LookVector:Dot(Vector3.new(out.X, 0, out.Z).Unit) > 0.5 then
			wedge = ch
		end
	end
	if not wedge then
		res.skipped += 1
		return
	end
	local rise, S, roofW = wedge.Size.Y, wedge.Size.Z * 2, wedge.Size.X
	if roofW < CROSS_MIN_ROOF then
		return
	end
	-- the street eave line at the middle of the roof, x along the street, -z toward it
	local F = wedge.CFrame * CFrame.new(0, -rise / 2, -S / 4)
	local w = math.min(math.clamp(roofW * 0.42, 10, 15), S * 0.8)
	local dx = F:PointToObjectSpace(door :: Vector3).X
	local xs0 = math.clamp(dx - w / 2, -roofW / 2 + 1.5, roofW / 2 - 1.5 - w)
	local len = S / 2
	local look: { [string]: any } = { moss = MOSS, gold = GOLD, glass = GLASS, glow = false }
	local bestShingle = math.huge
	for _, p in shell:GetChildren() do
		if p:IsA("BasePart") then
			local mat = string.match(p.Name, "(%u%l+)$")
			if p.Name == "Paper" then
				look.glow = true
			elseif mat == "Stone" and not look.stone then
				look.stone = p.Color
			elseif mat == "Wood" and string.sub(p.Name, 1, 5) == "Gable" then
				look.wood = p.Color
			elseif mat == "Bark" and string.sub(p.Name, 1, 5) == "Gable" then
				look.bark = p.Color
			elseif mat == "Shingle" and string.sub(p.Name, 1, 4) == "Roof" then
				local d = math.abs(F:PointToObjectSpace(p.Position).X - (xs0 + w / 2))
				if d < bestShingle then
					bestShingle = d
					look.shingle = p.Color
				end
			end
		end
	end
	look.stone = look.stone or STONE[1]
	look.wood = look.wood or WOOD[1]
	look.bark = look.bark or BARK[1]
	look.shingle = look.shingle or SHINGLE[1]
	-- lancet dormers under the new gable: their glass marks each one's centre
	local lo, hi = xs0 - 3.5, xs0 + w + 3.5
	local centres: { number } = {}
	for _, p in shell:GetChildren() do
		if (p.Name == "Paper" or p.Name == "PaperShut") and p:IsA("BasePart") and math.abs(p.Size.Y - 2.486) < 0.01 and math.abs(p.Size.Z - 0.08) < 0.005 then
			table.insert(centres, F:PointToObjectSpace(p.Position).X)
		end
	end
	local moved: { Instance } = {}
	for _, p in shell:GetChildren() do
		local isGlass = (p.Name == "Paper" or p.Name == "PaperShut") and p:IsA("BasePart") and math.abs(p.Size.Y - 2.486) < 0.01
		if p:IsA("BasePart") and (string.sub(p.Name, 1, 6) == "Dormer" or isGlass) then
			local px = F:PointToObjectSpace(p.Position).X
			local best, bd = nil, math.huge
			for _, cx in centres do
				if math.abs(cx - px) < bd then
					best, bd = cx, math.abs(cx - px)
				end
			end
			if best and best > lo and best < hi then
				table.insert(moved, p)
			end
		end
	end
	if #moved > 0 then
		local keep = Instance.new("Folder")
		keep.Name = house.Name .. "_" .. string.format("%d_%d", math.floor((door :: Vector3).X), math.floor((door :: Vector3).Z))
		local ref = Instance.new("ObjectValue")
		ref.Name = "House"
		ref.Value = house
		ref.Parent = keep
		for _, p in moved do
			p.Parent = keep
		end
		keep:SetAttribute("SylvanBuild", stamp)
		keep.Parent = store
		res.dormers += #moved
	end
	local before: { [Instance]: boolean } = {}
	for _, ch in shell:GetChildren() do
		before[ch] = true
	end
	local c: Ctx = { house = house, frame = F, look = look :: any, n = 0 }
	local roof = ROOFS[math.floor(hash01(door :: Vector3, 2) * #ROOFS) + 1]
	if not kit[roof] then
		roof = "Roof"
	end
	local k = w / KIT_DEPTH
	-- the roof bay turned a quarter: its length runs from the street eave back to the main ridge, its pitch across
	put(c, roof, CFrame.new(xs0, 0, len / 2) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(len / BAY, k, k), shell)
	put(c, "Gable", CFrame.new(xs0 + w / 2, 0, 0) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(1, k, k), shell)
	for _, ch in shell:GetChildren() do
		if not before[ch] then
			ch:SetAttribute("Cross", true)
		end
	end
	local rise2 = w / 2 * 0.85
	local n0 = #house:GetChildren()
	collider(c, CFrame.new(xs0 + w / 4, rise2 / 2, len / 2) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(len, rise2, w / 2), true)
	collider(c, CFrame.new(xs0 + w * 0.75, rise2 / 2, len / 2) * CFrame.Angles(0, -math.pi / 2, 0), Vector3.new(len, rise2, w / 2), true)
	local kids = house:GetChildren()
	for i = n0 + 1, #kids do
		kids[i]:SetAttribute("Cross", true)
	end
	house:SetAttribute("CrossGable", true)
	res.houses += 1
end

function ElderSylvan.crossGables(root: Instance?): { [string]: number }
	local live = root or workspace:FindFirstChild("ElderVibe")
	assert(live, "workspace.ElderVibe missing")
	local houses = live:FindFirstChild("Houses")
	assert(houses, "ElderVibe.Houses missing")
	assert(loadKit(), "sylvan kit did not load")
	stamp = stamp or live:GetAttribute("SylvanBuild") :: string?
	local home = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local store = home:FindFirstChild(ElderSylvan.BACKUP .. "Cross")
	if not store then
		local f = Instance.new("Folder")
		f.Name = ElderSylvan.BACKUP .. "Cross"
		f.Parent = home
		store = f
	end
	local res = { houses = 0, skipped = 0, dormers = 0 }
	local n = 0
	for _, h in houses:GetChildren() do
		if h:IsA("Model") and h:GetAttribute("Sylvan") and not h:GetAttribute("CrossGable") then
			crossOne(h, store :: Instance, res)
			n += 1
			if n % 20 == 0 then
				task.wait()
			end
		end
	end
	return res
end

-- takes the cross gables off again and puts their dormers back
function ElderSylvan.uncross(root: Instance?): number
	local live = root or workspace:FindFirstChild("ElderVibe")
	local n = 0
	for _, h in if live and live:FindFirstChild("Houses") then (live :: any).Houses:GetChildren() else {} do
		if h:GetAttribute("CrossGable") then
			for _, d in h:GetDescendants() do
				if d:GetAttribute("Cross") then
					d:Destroy()
				end
			end
			h:SetAttribute("CrossGable", nil)
			n += 1
		end
	end
	local home = ServerStorage:FindFirstChild("HomelandOld")
	local store = home and home:FindFirstChild(ElderSylvan.BACKUP .. "Cross")
	for _, keep in if store then store:GetChildren() else {} do
		local ref = keep:FindFirstChild("House") :: ObjectValue?
		local house = ref and ref.Value
		local shell = house and house:FindFirstChild("Sylvan")
		if shell then
			for _, p in keep:GetChildren() do
				if p ~= ref then
					p.Parent = shell
				end
			end
			keep:Destroy()
		end
	end
	return n
end

local function resolve(path: string): Instance?
	local node: Instance? = game
	for name in string.gmatch(path, "[^%.]+") do
		node = node and node:FindFirstChild(name)
	end
	return node
end

-- backup entries left behind by an earlier ElderVibe (its houses are gone, so revert cannot use them) move to
-- HomelandOld.ElderSylvanStale, replacing what an earlier prune put there; the live build's entries stay
function ElderSylvan.prune(root: Instance?): number
	local store = ServerStorage:FindFirstChild("HomelandOld")
	if not store then
		return 0
	end
	local live = root or workspace:FindFirstChild("ElderVibe")
	local current = live and live:GetAttribute("SylvanBuild")
	local stale: Folder? = nil
	local n = 0
	local function move(x: Instance)
		if not stale then
			local old = store:FindFirstChild(ElderSylvan.BACKUP .. "Stale")
			if old then
				old:Destroy()
			end
			local f = Instance.new("Folder")
			f.Name = ElderSylvan.BACKUP .. "Stale"
			f.Parent = store
			stale = f
		end
		x.Parent = stale
		n += 1
	end
	local backup = store:FindFirstChild(ElderSylvan.BACKUP)
	for _, keep in if backup then backup:GetChildren() else {} do
		local ref = keep:FindFirstChild("House") :: ObjectValue?
		local house = ref and ref.Value
		if not house or not live or not house:IsDescendantOf(live) then
			move(keep)
		end
	end
	local aside = store:FindFirstChild(ElderSylvan.BACKUP .. "Cleared")
	for _, m in if aside then aside:GetChildren() else {} do
		local from = m:GetAttribute("SylvanFrom")
		local tag = m:GetAttribute("SylvanBuild")
		if (tag ~= nil and tag ~= current) or typeof(from) ~= "string" or not resolve(from :: string) then
			move(m)
		end
	end
	local cross = store:FindFirstChild(ElderSylvan.BACKUP .. "Cross")
	for _, keep in if cross then cross:GetChildren() else {} do
		local ref = keep:FindFirstChild("House") :: ObjectValue?
		local house = ref and ref.Value
		if not house or not live or not house:IsDescendantOf(live) then
			move(keep)
		end
	end
	return n
end

-- puts the old half-timber houses back, and the flora and props the shells had cleared
function ElderSylvan.revert(): number
	local store = ServerStorage:FindFirstChild("HomelandOld")
	local backup = store and store:FindFirstChild(ElderSylvan.BACKUP)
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
			-- the kit house goes back without the shell's posts kept aside for clashing a neighbour
			local posts = store and store:FindFirstChild(ElderSylvan.BACKUP .. "Posts")
			local mine = posts and posts:FindFirstChild(keep.Name)
			if mine then
				mine:Destroy()
			end
			for _, ch in keep:GetChildren() do
				if ch ~= ref then
					ch.Parent = house
				end
			end
			house:SetAttribute("Sylvan", nil)
			house:SetAttribute("Enterable", nil)
			house:SetAttribute("CrossGable", nil)
			keep:Destroy()
			n += 1
		end
	end
	-- dormers a cross gable had covered belonged to the shells just taken off
	local cross = store and store:FindFirstChild(ElderSylvan.BACKUP .. "Cross")
	for _, keep in if cross then cross:GetChildren() else {} do
		local ref = keep:FindFirstChild("House") :: ObjectValue?
		local house = ref and ref.Value
		if not house or not house:GetAttribute("Sylvan") then
			keep:Destroy()
		end
	end
	local aside = store and store:FindFirstChild(ElderSylvan.BACKUP .. "Cleared")
	for _, m in if aside then aside:GetChildren() else {} do
		local from = m:GetAttribute("SylvanFrom")
		local to = if typeof(from) == "string" then resolve(from) else nil
		if to then
			m:SetAttribute("SylvanFrom", nil)
			m:SetAttribute("SylvanBuild", nil)
			m.Parent = to
		end
	end
	return n
end

return ElderSylvan
