--!strict
-- modelled 3D flowers, buds, blossom clusters, racemes, fruit and pods in place of the flat flower cards.
-- One kit (art/flora_kit.py) serves every homeland: each part takes its colour from the homeland palette.
-- Builders call Flora.card where they used to clone a flower card; Flora.replaceLive swaps cards in a built place.
local InsertService = game:GetService("InsertService")

local KitData = require(script.Parent.FloraKitData) :: any
local Spots = require(script.Parent.FloraSpots) :: any

local Flora = {}
Flora.KIT = 84366911843593
Flora.homeland = "sample"

local CARD = { FlowerPink = true, FlowerWhite = true, Blossom = true, Wisteria = true }
local GLOW = { Glow = true, Glow2 = true }
local LEAVES = 98514387800402

type Pal = { [string]: Color3 }
local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- per homeland: the base palette, then the overrides of each kind of flora
local PALETTES: { [string]: { [string]: Pal } } = {
	elder = {
		base = { Petal = rgb(236, 178, 74), Tip = rgb(250, 236, 196), Green = rgb(80, 122, 58), Glow = rgb(255, 214, 120), Glow2 = rgb(126, 236, 206), Fruit = rgb(226, 160, 52) },
		blossom = { Petal = rgb(244, 226, 176), Tip = rgb(255, 248, 226), Glow = rgb(255, 214, 120) },
		raceme = { Petal = rgb(216, 206, 128), Tip = rgb(246, 240, 204), Green = rgb(104, 126, 62), Glow = rgb(255, 226, 150) },
		pod = { Fruit = rgb(186, 140, 66), Glow = rgb(140, 240, 204), Green = rgb(110, 96, 60) },
		fruit = { Fruit = rgb(234, 170, 54), Green = rgb(96, 120, 58), Glow = rgb(255, 226, 150) },
		head = { Petal = rgb(238, 196, 104), Tip = rgb(252, 240, 206), Fruit = rgb(160, 116, 62) },
		row = { Petal = rgb(242, 214, 140), Tip = rgb(255, 246, 220) },
	},
	moon = {
		base = { Petal = rgb(58, 104, 196), Tip = rgb(150, 214, 236), Green = rgb(54, 112, 104), Glow = rgb(150, 206, 255), Glow2 = rgb(196, 176, 255), Fruit = rgb(112, 98, 206) },
		blossom = { Petal = rgb(150, 136, 236), Tip = rgb(214, 222, 255), Glow = rgb(190, 204, 255), Green = rgb(70, 64, 92) },
		raceme = { Petal = rgb(124, 112, 222), Tip = rgb(194, 204, 255), Glow = rgb(170, 214, 255) },
		pod = { Fruit = rgb(92, 86, 176), Glow = rgb(160, 216, 255) },
		fruit = { Fruit = rgb(120, 104, 214), Glow = rgb(170, 214, 255) },
		row = { Petal = rgb(110, 140, 226), Tip = rgb(200, 226, 250) },
		pads = { Petal = rgb(170, 190, 255), Tip = rgb(228, 236, 255), Glow = rgb(170, 220, 255), Glow2 = rgb(200, 186, 255) },
	},
	forge = {
		base = { Petal = rgb(178, 44, 26), Tip = rgb(255, 148, 52), Green = rgb(52, 58, 42), Glow = rgb(255, 168, 60), Glow2 = rgb(255, 112, 40), Fruit = rgb(214, 84, 30) },
		blossom = { Petal = rgb(204, 72, 36), Tip = rgb(255, 172, 72), Glow = rgb(255, 196, 90), Green = rgb(60, 44, 38) },
		fruit = { Fruit = rgb(226, 92, 30), Green = rgb(60, 50, 40), Glow = rgb(255, 170, 60) },
		row = { Petal = rgb(196, 60, 32), Tip = rgb(250, 150, 60) },
	},
	-- the Melodin quarter in Elderwood: rose, blush and cream-pink with warm gold hearts
	melodin = {
		base = { Petal = rgb(222, 100, 146), Tip = rgb(246, 164, 192), Green = rgb(88, 124, 64), Glow = rgb(255, 204, 128), Glow2 = rgb(255, 150, 188), Fruit = rgb(232, 176, 82) },
		blossom = { Petal = rgb(236, 136, 170), Tip = rgb(250, 186, 206), Glow = rgb(255, 210, 156), Green = rgb(116, 84, 78) },
		raceme = { Petal = rgb(226, 120, 164), Tip = rgb(246, 170, 198), Green = rgb(110, 120, 70), Glow = rgb(255, 218, 166) },
		pod = { Fruit = rgb(214, 152, 92), Glow = rgb(255, 186, 208), Green = rgb(112, 92, 66) },
		fruit = { Fruit = rgb(238, 182, 76), Green = rgb(100, 118, 62), Glow = rgb(255, 224, 158) },
		head = { Petal = rgb(230, 128, 166), Tip = rgb(248, 180, 202), Fruit = rgb(196, 138, 82) },
		row = { Petal = rgb(232, 128, 168), Tip = rgb(250, 186, 206) },
	},
	-- Aster takes its flowers from art/city_palette.py: terracotta, gold, cream, navy, and wine roses
	aster = {
		base = { Petal = rgb(210, 112, 79), Tip = rgb(236, 228, 212), Green = rgb(143, 166, 110), Glow = rgb(185, 138, 62), Glow2 = rgb(185, 138, 62), Fruit = rgb(222, 138, 69) },
		row = { Petal = rgb(219, 127, 94), Tip = rgb(236, 228, 212) },
	},
	astergold = {
		base = { Petal = rgb(185, 138, 62), Tip = rgb(239, 227, 200), Green = rgb(149, 172, 116), Glow = rgb(185, 138, 62), Glow2 = rgb(185, 138, 62), Fruit = rgb(222, 138, 69) },
	},
	astercream = {
		base = { Petal = rgb(236, 228, 212), Tip = rgb(239, 227, 200), Green = rgb(143, 166, 110), Glow = rgb(185, 138, 62), Glow2 = rgb(185, 138, 62), Fruit = rgb(185, 138, 62) },
	},
	asternavy = {
		base = { Petal = rgb(44, 74, 134), Tip = rgb(52, 151, 159), Green = rgb(143, 166, 110), Glow = rgb(185, 138, 62), Glow2 = rgb(185, 138, 62), Fruit = rgb(44, 74, 134) },
	},
	asterrose = {
		base = { Petal = rgb(140, 47, 58), Tip = rgb(216, 134, 102), Green = rgb(143, 166, 110), Glow = rgb(185, 138, 62), Glow2 = rgb(185, 138, 62), Fruit = rgb(140, 47, 58) },
	},
	sample = {
		base = { Petal = rgb(240, 226, 196), Tip = rgb(252, 248, 236), Green = rgb(96, 140, 70), Glow = rgb(255, 206, 120), Glow2 = rgb(255, 226, 150), Fruit = rgb(222, 150, 70) },
		blossom = { Petal = rgb(246, 236, 214), Tip = rgb(255, 252, 244), Green = rgb(110, 90, 70) },
	},
}
-- a blossom tree keeps its card canopy as plain leaves, in the homeland's foliage tint
local FOLIAGE: { [string]: Color3 } = {
	moon = rgb(176, 214, 214),
	forge = rgb(196, 150, 116),
	sample = rgb(255, 255, 255),
	elder = rgb(255, 255, 255),
	melodin = rgb(255, 196, 212),
}

local GROUP: { [string]: string } = {
	FlBlossomA = "blossom", FlBlossomB = "blossom", FlRacemeS = "raceme", FlRacemeL = "raceme",
	FlPod = "pod", FlFruit = "fruit", FlHead = "head", FlGlow = "head", FlRow = "row", FlPads = "pads",
}

type Choice = { { any } }
local GROUND: { [string]: Choice } = {
	elder = { { "FlClumpA", 3 }, { "FlClumpB", 2 }, { "FlLily", 2 }, { "FlGlow", 1 } },
	moon = { { "FlRose", 3 }, { "FlClumpB", 3 }, { "FlBuds", 2 } },
	forge = { { "FlLily", 3 }, { "FlShrub", 3 }, { "FlBuds", 1 } },
	sample = { { "FlClumpA", 3 }, { "FlClumpB", 2 }, { "FlLily", 1 } },
	melodin = { { "FlRose", 3 }, { "FlClumpA", 2 }, { "FlClumpB", 2 }, { "FlBuds", 1 }, { "FlLily", 1 }, { "FlGlow", 1 } },
}
local TREE: { [string]: Choice } = {
	forge = { { "FlBlossomA", 3 }, { "FlBlossomB", 2 }, { "FlFruit", 1 } },
	default = { { "FlBlossomA", 3 }, { "FlBlossomB", 2 } },
}
local CANOPY: Choice = { { "FlRacemeL", 4 }, { "FlRacemeS", 2 }, { "FlPod", 2 }, { "FlFruit", 2 } }
-- the big upright flowers stand alone; the rest are small enough to sit in a patch of moss
local HERO = { FlLily = true, FlGlow = true, FlRose = true, FlShrub = true }
-- how many of these pieces get flowers at all, so a field of moss is not one carpet
local KEEP: { [string]: number } = { ESMoss = 0.55, ESMossB = 0.4, EBushE = 0.45 }
local KEEP_HOME: { [string]: number } = { forge = 0.65 }
local TREE_MAX = 5
-- the Forge is a hard place: only some of its window boxes are planted
local BOX_KEEP: { [string]: number } = { forge = 0.4 }
local SKIP: { [string]: { [string]: boolean } } = { tree = { Green = true }, bush = { Green = true }, pads = { Glow2 = true }, box = { Glow = true }, head = { Green = true } }
local NONE: { [string]: { [string]: boolean } } = { ESMoss = { FlowerPink = true }, ESMossB = { FlowerPink = true } }

local kit: { [string]: MeshPart }? = nil

-- pink and white cards often share one window box; the white one gives way so a box is planted once
local SHARED: { [any]: boolean } = {}
for _, mats in Spots do
	local pink, white = mats.FlowerPink, mats.FlowerWhite
	if pink and white then
		for _, w in white do
			for _, p in pink do
				if p[1] == w[1] and (Vector3.new(p[2], p[3], p[4]) - Vector3.new(w[2], w[3], w[4])).Magnitude < 1.2 then
					SHARED[w] = true
				end
			end
		end
	end
end

function Flora.loadKit(): { [string]: MeshPart }
	if kit then
		return kit
	end
	local found: { [string]: MeshPart } = {}
	local model = InsertService:LoadAsset(Flora.KIT)
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			found[d.Name] = d
		end
	end
	kit = found
	return found
end

function Flora.isCard(mat: string): boolean
	return CARD[mat] == true
end

-- a card that stays as foliage: the blossom canopies of trees
function Flora.keepsCard(piece: string, mat: string): boolean
	local list = Spots[piece] and Spots[piece][mat]
	return list ~= nil and list[1] ~= nil and list[1][1] == "tree"
end

function Flora.foliage(part: BasePart, home: string?)
	local look = part:FindFirstChildOfClass("SurfaceAppearance")
	if look then
		look:Destroy()
	end
	local new = Instance.new("SurfaceAppearance")
	new.AlphaMode = Enum.AlphaMode.Transparency
	new.ColorMap = "rbxassetid://" .. LEAVES
	new.Color = FOLIAGE[home or Flora.homeland] or FOLIAGE.sample
	new.Parent = part
	part:SetAttribute("FloraCard", part.Name)
	part.Name = "Leaves"
end

local function hash(v: Vector3): number
	return math.floor(math.abs(v.X * 73.1 + v.Y * 19.7 + v.Z * 37.3) * 10) % 2147483
end

local function pick(rng: Random, list: Choice): string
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

local function colour(home: string, name: string, mat: string): Color3
	local pals = PALETTES[home] or PALETTES.sample
	local over = pals[GROUP[name] or ""]
	return (over and over[mat]) or pals.base[mat] or Color3.new(1, 1, 1)
end

Flora.colour = colour

local ground = RaycastParams.new()
ground.FilterType = Enum.RaycastFilterType.Exclude
ground.RespectCanCollide = false

-- one kit piece at cf, scaled by s; returns the model
-- skip names materials left out where nobody would see them (twigs inside a crown)
function Flora.place(name: string, cf: CFrame, s: number, home: string, parent: Instance, rng: Random?, skip: { [string]: boolean }?): Model
	local parts = Flora.loadKit()
	local r = rng or Random.new(hash(cf.Position))
	local model = Instance.new("Model")
	model.Name = "Flora" .. name:sub(3)
	local shade = r:NextNumber(0.9, 1.06)
	local blend = r:NextNumber(0, 0.22)
	local shadow = HERO[name] == true or s > 1.6
	for _, m in KitData[name] do
		local mat: string = m[1]
		if skip and skip[mat] then
			continue
		end
		local source = parts[name .. "__" .. mat]
		assert(source, "missing flora mesh " .. name .. "__" .. mat)
		local p = source:Clone()
		p:ClearAllChildren()
		p.Name = mat
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.TextureID = ""
		p.Size = Vector3.new(m[5], m[6], m[7]) * s
		p.CFrame = cf * CFrame.new(Vector3.new(m[2], m[3], m[4]) * s)
		local c = colour(home, name, mat)
		if GLOW[mat] then
			p.Material = Enum.Material.Neon
			p.CastShadow = false
			p.Color = c
		else
			p.Material = Enum.Material.SmoothPlastic
			p.DoubleSided = true
			p.CastShadow = shadow and mat ~= "Tip"
			if mat == "Petal" then
				c = c:Lerp(colour(home, name, "Tip"), blend)
			end
			p.Color = Color3.new(math.min(1, c.R * shade), math.min(1, c.G * shade), math.min(1, c.B * shade))
		end
		p.Parent = model
	end
	model.Parent = parent
	return model
end

local function upright(up: Vector3, yaw: number, at: Vector3): CFrame
	local side = up:Cross(if math.abs(up.Y) > 0.9 then Vector3.zAxis else Vector3.yAxis).Unit
	return CFrame.fromMatrix(at, side, up) * CFrame.Angles(0, yaw, 0)
end

-- the flora for one flower card mesh. cf is where the card mesh centre sits, u the stretch of the piece
-- (kit units to studs on each axis), parent the piece model. Returns how many were placed.
function Flora.card(parent: Instance, piece: string, mat: string, cf: CFrame, u: Vector3, home: string?): number
	local where = home or Flora.homeland
	local list = Spots[piece] and Spots[piece][mat]
	if not list or (NONE[piece] and NONE[piece][mat]) then
		return 0
	end
	local seed = Random.new(hash(cf.Position) + #piece)
	local keep = (KEEP[piece] or 1) * (if piece:match("House") then 1 else (KEEP_HOME[where] or 1))
	if seed:NextNumber() > keep then
		return 0
	end
	local up = cf.UpVector
	local k = (u.X + u.Y + u.Z) / 3
	local placed = 0
	local hung = 0
	local exclude = { parent }
	ground.FilterDescendantsInstances = exclude
	for i, spot in list do
		local kind: string = spot[1]
		if (kind == "tree" and i > TREE_MAX) or SHARED[spot] then
			continue
		end
		if kind == "hang" and piece ~= "EGreatCanopy" and piece ~= "EGreatWalk" then
			-- a few flowering vines down a wall, not a curtain
			hung += 1
			if hung > 3 then
				continue
			end
		end
		if kind == "box" and BOX_KEEP[where] and Random.new(hash(cf.Position) + i * 7):NextNumber() > BOX_KEEP[where] then
			continue
		end
		local local_ = Vector3.new(spot[2], spot[3], spot[4]) * u
		local size = Vector3.new(spot[5], spot[6], spot[7]) * u
		local at = cf:PointToWorldSpace(local_)
		local rng = Random.new(hash(at) + i)
		local yaw = rng:NextNumber(0, math.pi * 2)
		local wide = math.max(size.X, size.Z)
		local jitter = rng:NextNumber(0.88, 1.12)
		local name, s, frame
		if kind == "ground" then
			name = pick(rng, GROUND[where] or GROUND.sample)
			if HERO[name] then
				s = math.clamp(wide / 3.2, 0.75, 1.15) * jitter
			else
				s = math.clamp(wide / 2.6, 0.55, 1.45) * jitter
			end
			local hit = workspace:Raycast(at + up * 2.5, -up * 6, ground)
			if hit then
				at = hit.Position - up * 0.12
			end
			frame = upright(up, yaw, at)
		elseif kind == "box" then
			local lx, lz = spot[5] * u.X, spot[7] * u.Z
			local long = math.max(lx, lz)
			if long >= 1.5 then
				name = "FlRow"
				s = math.clamp(long / 3.0, 0.75, 1.3)
				-- the cards were sunk into the soil of the box: lift the planting to sit on it
				at += up * 0.35 * u.Y
				frame = CFrame.fromMatrix(at, if lx >= lz then cf.RightVector else cf.LookVector, up) * CFrame.Angles(0, if rng:NextNumber() < 0.5 then 0 else math.pi, 0)
			else
				name = if rng:NextNumber() < 0.5 then "FlClumpA" else "FlClumpB"
				s = math.clamp(long / 2.0, 0.5, 0.9) * jitter
				frame = upright(up, yaw, at + up * 0.3 * u.Y)
			end
		elseif kind == "tree" then
			name = pick(rng, TREE[where] or TREE.default)
			s = math.clamp(wide * 0.2, 0.6, 2.6) * jitter
			if name == "FlFruit" then
				s = math.clamp(s * 0.7, 0.9, 1.7)
				frame = upright(up, yaw, at - up * 0.6 * k)
			else
				-- the card centres sit inside the leaf mass: push the cluster out to the crown's surface
				local out = cf:VectorToWorldSpace(Vector3.new(spot[2], spot[3] * 0.5, spot[4]) * u)
				local dir = (if out.Magnitude > 0.01 then out.Unit else up) * 0.8 + up * 0.6
				frame = upright(dir.Unit, yaw, at + out * 0.3)
			end
		elseif kind == "bush" then
			name = if rng:NextNumber() < 0.65 then "FlBlossomA" else "FlBlossomB"
			s = math.clamp(wide / 2.7 * 0.6, 0.8, 1.5) * jitter
			frame = upright(up, yaw, at + up * size.Y * 0.25)
		elseif kind == "hang" then
			local len = size.Y
			if piece == "EGreatCanopy" then
				-- the world tree is hundreds of studs across: its flowers are scaled to read from the ground
				name = pick(rng, CANOPY)
				s = if name == "FlRacemeL" or name == "FlRacemeS" then math.clamp(len / 6.2, 2.6, 4.2) else math.clamp(k * 2.6, 3.4, 5)
				s *= jitter
			else
				name = if len < 4.5 then "FlRacemeS" else "FlRacemeL"
				s = if name == "FlRacemeS" then math.clamp(len / 3.2, 0.5, 1.4) else math.clamp(len / 6.2, 0.7, 1.6)
				s *= jitter
			end
			frame = upright(up, yaw, at)
		elseif kind == "pads" then
			name = "FlPads"
			s = math.clamp(wide / 1.3, 0.55, 1.05) * jitter
			frame = upright(up, yaw, at)
		elseif kind == "head" then
			name = "FlHead"
			s = math.clamp(wide / 2.7, 0.5, 1.6)
			frame = upright(up, yaw, at)
		else
			continue
		end
		Flora.place(name, frame, s, where, parent, rng, SKIP[kind])
		placed += 1
	end
	return placed
end

-- a card part already standing in a built place: put its flora in, keep tree canopies as leaves,
-- and hand the card back to the caller to back up (nil when it stays). kitSize is the card mesh size in the kit.
function Flora.replaceLive(card: BasePart, piece: string, kitSize: Vector3, home: string): (number, BasePart?)
	local u = card.Size / kitSize
	local placed = Flora.card(card.Parent :: Instance, piece, card.Name, card.CFrame, u, home)
	if Flora.keepsCard(piece, card.Name) then
		Flora.foliage(card, home)
		return placed, nil
	end
	return placed, card
end

return Flora
