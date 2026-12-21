--!strict
-- Aster's civic layer: the nine race banners around the star fountain, a unity monument, hero statues, a bandstand,
-- unity bunting along the main avenue, benches, notice boards, drinking fountains, stalls and a welcome arch.
-- Every piece is its own Model under workspace.AsterUnity so Jiro can move or delete it. Lanterns are Paper parts,
-- so NightGlow switches them with the rest of the city; mana crystals always glow. There are no PointLights here:
-- the client's AsterLife lamp pool lights the nearest fixtures instead.
local AsterUnity = {}

local function hex(h: string): Color3
	return Color3.fromHex(h)
end
local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- art/city_palette.py
local STONE = hex("DCD2BF")
local STONE_DARK = hex("C3B7A1")
local TRIM = hex("ECE4D4")
local IRON = hex("3A3634")
local GOLD = hex("B98A3E")
local TEAL = hex("34979F")
local TEAL_DARK = hex("2A7D85")
local TERRA = hex("D2704F")
local TIMBER = hex("7A5A3C")
local TIMBER_DARK = hex("5E4531")
local PLASTER = hex("EFE3C8")
local NAVY = hex("2C4A86")
local WINE = hex("8C2F3A")
local LANTERN = rgb(255, 186, 112)
local CRYSTAL = rgb(77, 175, 181)
local CREAM = rgb(250, 236, 196)

-- src/shared/Data/RaceDesign.luau, in the order of the race sheet
type Race = { name: string, cloth: Color3, mark: Color3, edge: Color3 }
local RACES: { Race } = {
	{ name = "Cindren", cloth = rgb(168, 40, 30), mark = rgb(232, 182, 84), edge = rgb(44, 36, 34) },
	{ name = "Terran", cloth = rgb(120, 96, 74), mark = rgb(200, 186, 160), edge = rgb(88, 70, 56) },
	{ name = "Forgekin", cloth = rgb(170, 172, 180), mark = rgb(88, 60, 46), edge = rgb(232, 182, 84) },
	{ name = "Zephyrin", cloth = rgb(96, 168, 80), mark = rgb(250, 236, 196), edge = rgb(74, 104, 58) },
	{ name = "Felyn", cloth = rgb(214, 172, 84), mark = rgb(88, 62, 44), edge = rgb(116, 88, 60) },
	{ name = "Melodin", cloth = rgb(232, 170, 186), mark = rgb(214, 172, 84), edge = rgb(250, 236, 196) },
	{ name = "Undra", cloth = rgb(58, 104, 196), mark = rgb(200, 210, 228), edge = rgb(36, 40, 78) },
	{ name = "Noxling", cloth = rgb(110, 80, 170), mark = rgb(150, 120, 230), edge = rgb(40, 30, 58) },
	{ name = "Umbral", cloth = rgb(30, 30, 40), mark = rgb(200, 210, 228), edge = rgb(150, 206, 255) },
}

local PLAZA = Vector3.new(300, 173.4, -25)

local root: Model
local params = RaycastParams.new()
params.RespectCanCollide = true

local function part(props: { [string]: any }, parent: Instance): BasePart
	local class = props.Class or "Part"
	local p = Instance.new(class) :: BasePart
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = Enum.Material.SmoothPlastic
	for k, v in props do
		if k ~= "Class" then
			(p :: any)[k] = v
		end
	end
	if not p.CanCollide then
		p.CanQuery = false
	end
	p.Parent = parent
	return p
end

local function block(
	parent: Instance,
	cf: CFrame,
	size: Vector3,
	colour: Color3,
	material: Enum.Material?,
	solid: boolean?,
	name: string?
): BasePart
	return part({
		Name = name or "Piece",
		CFrame = cf,
		Size = size,
		Color = colour,
		Material = material or Enum.Material.SmoothPlastic,
		CanCollide = solid == true,
		CastShadow = solid == true or size.Magnitude > 6,
	}, parent)
end

-- a cylinder standing upright (Roblox cylinders lie along X)
local function column(
	parent: Instance,
	at: CFrame,
	height: number,
	width: number,
	colour: Color3,
	material: Enum.Material?,
	solid: boolean?,
	name: string?
): BasePart
	return part({
		Name = name or "Piece",
		Shape = Enum.PartType.Cylinder,
		CFrame = at * CFrame.Angles(0, 0, math.pi / 2),
		Size = Vector3.new(height, width, width),
		Color = colour,
		Material = material or Enum.Material.SmoothPlastic,
		CanCollide = solid == true,
		CastShadow = solid == true or height > 4,
	}, parent)
end

local function ball(
	parent: Instance,
	at: Vector3,
	width: number,
	colour: Color3,
	material: Enum.Material?,
	name: string?
): BasePart
	return part({
		Name = name or "Piece",
		Shape = Enum.PartType.Ball,
		CFrame = CFrame.new(at),
		Size = Vector3.one * width,
		Color = colour,
		Material = material or Enum.Material.SmoothPlastic,
	}, parent)
end

-- Blender globe (art/aster_lantern.py, asset 121836962074849): ribbed paper globe named Paper (the night glow and
-- AsterLife look for that name) with gold caps and ring; the plain ball is the fallback
local LANTERN_KIT = 121836962074849
local lanternKit: { [string]: MeshPart }? = nil
local function lanternMesh(parent: Instance, at: Vector3, w: number): boolean
	if not lanternKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(LANTERN_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		lanternKit = found
	end
	local kit = lanternKit :: { [string]: MeshPart }
	if not (kit.ALanternGlobe and kit.ALanternGold) then
		return false
	end
	local k = w / 1.2
	for _, spec in { { "ALanternGlobe", 0, "Paper", LANTERN, Enum.Material.Neon }, { "ALanternGold", -0.0375, "Cap", GOLD, Enum.Material.Metal } } do
		local p = kit[spec[1] :: string]:Clone()
		p.Name = spec[3] :: string
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.TextureID = ""
		p.Size = p.Size * k
		p.Color = spec[4] :: Color3
		p.Material = spec[5] :: Enum.Material
		p.CFrame = CFrame.new(at + Vector3.new(0, (spec[2] :: number) * k, 0))
		p.Parent = parent
	end
	return true
end

local function lantern(parent: Instance, at: Vector3, width: number?, bare: boolean?)
	local w = width or 1.3
	if lanternMesh(parent, at, w) then
		return
	end
	ball(parent, at, w, LANTERN, Enum.Material.Neon, "Paper")
	if bare then
		return
	end
	block(parent, CFrame.new(at + Vector3.new(0, w * 0.5, 0)), Vector3.new(w * 0.55, 0.18, w * 0.55), IRON)
end

local function crystal(parent: Instance, at: Vector3, width: number)
	local p = ball(parent, at, width, CRYSTAL, Enum.Material.Neon, "Crystal")
	p.CastShadow = false
end

local function model(name: string, parent: Instance?): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent or root
	return m
end

local SOFT = {
	[Enum.Material.Grass] = true,
	[Enum.Material.LeafyGrass] = true,
	[Enum.Material.Ground] = true,
	[Enum.Material.Mud] = true,
	[Enum.Material.Sand] = true,
}
local SOFT_ROOTS = { "AsterGreen", "AsterDenseGreen" }

-- the paved floor under (x, z), or nil on soft ground
local function floor(x: number, z: number, near: number): number?
	local hit = workspace:Raycast(Vector3.new(x, near + 40, z), Vector3.new(0, -100, 0), params)
	if not hit then
		return nil
	end
	if hit.Instance == workspace.Terrain then
		return if SOFT[hit.Material] then nil else hit.Position.Y
	end
	for _, name in SOFT_ROOTS do
		local r = workspace:FindFirstChild(name)
		if r and hit.Instance:IsDescendantOf(r) then
			return nil
		end
	end
	local low = string.lower(hit.Instance.Name)
	if string.find(low, "grass") or string.find(low, "lawn") or string.find(low, "leaf") then
		return nil
	end
	return hit.Position.Y
end

-- nothing standing in this box: a grid of rays down from its top must all reach the floor. Rays, not bounds queries,
-- because the plaza props are merged meshes whose bounds cover the whole plaza
local probe = RaycastParams.new()
probe.RespectCanCollide = false
local function clear(cf: CFrame, size: Vector3): boolean
	local floorY = cf.Y - size.Y / 2 - 0.4
	for i = 0, 4 do
		for j = 0, 4 do
			local o = cf * Vector3.new((i / 4 - 0.5) * size.X, size.Y / 2, (j / 4 - 0.5) * size.Z)
			local hit = workspace:Raycast(o, Vector3.new(0, -(size.Y + 2), 0), probe)
			if hit and hit.Position.Y > floorY + 0.35 then
				return false
			end
		end
	end
	return true
end

-- the nearest free paved spot to (x, z) for a footprint, searched in rings; returns a CFrame on the floor
local function spot(x: number, z: number, near: number, foot: Vector3, face: Vector3?): CFrame?
	for ring = 0, 4 do
		local steps = if ring == 0 then 1 else ring * 6
		for k = 0, steps - 1 do
			local a = k / steps * math.pi * 2
			local px, pz = x + math.cos(a) * ring * 3, z + math.sin(a) * ring * 3
			local y = floor(px, pz, near)
			if y then
				local base = CFrame.new(px, y, pz)
				if face then
					local look = Vector3.new(face.X, y, face.Z)
					if (look - base.Position).Magnitude > 0.1 then
						base = CFrame.lookAt(base.Position, look)
					end
				end
				if clear(base * CFrame.new(0, foot.Y / 2 + 0.4, 0), foot) then
					return base
				end
			end
		end
	end
	return nil
end

-- an emblem centred on cf (its -Z face out), sized s, cut deep enough to show on both faces of thin cloth
local function emblem(parent: Instance, race: string, cf: CFrame, s: number, colour: Color3, depth: number)
	local function bit(off: Vector3, size: Vector3, turn: number?, shape: Enum.PartType?)
		local p = part({
			Name = "Emblem",
			CFrame = cf * CFrame.new(off * s) * CFrame.Angles(0, 0, math.rad(turn or 0)),
			Size = Vector3.new(size.X * s, size.Y * s, depth),
			Color = colour,
			Material = if colour == GOLD then Enum.Material.Metal else Enum.Material.SmoothPlastic,
		}, parent)
		if shape then
			p.Shape = shape
			if shape == Enum.PartType.Cylinder then
				p.CFrame = cf * CFrame.new(off * s) * CFrame.Angles(0, math.pi / 2, 0)
				p.Size = Vector3.new(depth, size.X * s, size.X * s)
			end
		end
	end
	if race == "Cindren" then
		bit(Vector3.new(-0.32, 0.05, 0), Vector3.new(0.22, 0.75, 1), -28)
		bit(Vector3.new(-0.18, 0.5, 0), Vector3.new(0.16, 0.4, 1), 20)
		bit(Vector3.new(0.32, 0.05, 0), Vector3.new(0.22, 0.75, 1), 28)
		bit(Vector3.new(0.18, 0.5, 0), Vector3.new(0.16, 0.4, 1), -20)
	elseif race == "Terran" then
		bit(Vector3.new(0, 0.15, 0), Vector3.new(0.75, 0.6, 1))
		bit(Vector3.new(0, -0.25, 0), Vector3.new(0.53, 0.53, 1), 45)
		bit(Vector3.new(0, 0.05, 0), Vector3.new(0.26, 0, 1), nil, Enum.PartType.Cylinder)
	elseif race == "Forgekin" then
		bit(Vector3.new(0, -0.12, 0), Vector3.new(0.13, 0.95, 1))
		bit(Vector3.new(0, 0.38, 0), Vector3.new(0.72, 0.3, 1))
	elseif race == "Zephyrin" then
		bit(Vector3.new(0, 0.05, 0), Vector3.new(0.42, 0.72, 1), 45)
		bit(Vector3.new(0, -0.38, 0), Vector3.new(0.08, 0.4, 1))
	elseif race == "Felyn" then
		for i = -1, 1 do
			bit(Vector3.new(i * 0.24, 0, 0), Vector3.new(0.1, 0.85, 1), 18)
		end
	elseif race == "Melodin" then
		bit(Vector3.new(0, -0.22, 0), Vector3.new(0.55, 0, 1), nil, Enum.PartType.Cylinder)
		bit(Vector3.new(0, 0.28, 0), Vector3.new(0.11, 0.7, 1))
		bit(Vector3.new(0, 0.62, 0), Vector3.new(0.24, 0.12, 1))
	elseif race == "Undra" then
		bit(Vector3.new(0, -0.3, 0), Vector3.new(0.75, 0.16, 1))
		bit(Vector3.new(0, 0.05, 0), Vector3.new(0.12, 0.6, 1))
		bit(Vector3.new(-0.27, 0, 0), Vector3.new(0.1, 0.5, 1), 14)
		bit(Vector3.new(0.27, 0, 0), Vector3.new(0.1, 0.5, 1), -14)
	elseif race == "Noxling" then
		bit(Vector3.new(-0.2, 0.05, 0), Vector3.new(0.2, 0.8, 1), 22)
		bit(Vector3.new(0.2, 0.05, 0), Vector3.new(0.2, 0.8, 1), -22)
		bit(Vector3.new(0, -0.38, 0), Vector3.new(0.5, 0.14, 1))
	else
		bit(Vector3.new(0, 0.12, 0), Vector3.new(0.12, 0.8, 1))
		bit(Vector3.new(0, -0.3, 0), Vector3.new(0.5, 0.1, 1))
		bit(Vector3.new(0, -0.45, 0), Vector3.new(0.12, 0.22, 1))
	end
end

-- a sagging string between two points with race pennants and paper lanterns
local function bunting(
	parent: Instance,
	a: Vector3,
	b: Vector3,
	sag: number,
	pennants: number,
	lanterns: number,
	start: number
)
	local SEG = 3
	local function at(t: number): Vector3
		return a:Lerp(b, t) - Vector3.new(0, 4 * sag * t * (1 - t), 0)
	end
	for i = 0, SEG - 1 do
		local p0, p1 = at(i / SEG), at((i + 1) / SEG)
		part({
			Name = "Rope",
			CFrame = CFrame.lookAt((p0 + p1) / 2, p1),
			Size = Vector3.new(0.12, 0.12, (p1 - p0).Magnitude + 0.1),
			Color = TIMBER_DARK,
			Material = Enum.Material.Fabric,
		}, parent)
	end
	local across = (b - a) * Vector3.new(1, 0, 1)
	local dir = if across.Magnitude > 0 then across.Unit else Vector3.xAxis
	for i = 1, pennants do
		local t = i / (pennants + 1)
		local p = at(t)
		local race = RACES[(start + i - 1) % #RACES + 1]
		part({
			Class = "WedgePart",
			Name = "Pennant",
			CFrame = CFrame.lookAt(p, p + dir) * CFrame.new(0, -0.75, 0) * CFrame.Angles(0, 0, math.pi),
			Size = Vector3.new(0.06, 1.4, 1.1),
			Color = race.cloth,
			Material = Enum.Material.Fabric,
		}, parent)
	end
	for i = 1, lanterns do
		local t = (i - 0.5) / lanterns
		lantern(parent, at(t) - Vector3.new(0, 0.8, 0), 1.2, true)
	end
end

-- Blender banner poles (art/unity_banners.py, asset 115379263900835) over the block ones: plinth, cap and pole stay as invisible
-- colliders, the crossbar, cloth, hems, finial and crystal are replaced; the emblems stay. Cloth and hem take the race's
-- colours. Authored upright about the pole's middle, 12.9 above the base.
local BANNER_KIT = 115379263900835
local BANNER_CENTRES: { [string]: Vector3 } = {
	BanStone = Vector3.new(0, -11.7875, 0),
	BanCap = Vector3.new(0, -11.175, 0),
	BanPole = Vector3.new(0, -0.225, 0),
	BanGold = Vector3.new(0, 3.55, 0),
	BanCloth = Vector3.new(0, 3.5417, -0.45),
	BanHem = Vector3.new(0, 8.4, -0.45),
	BanGlow = Vector3.new(0, 10.75, 0),
}
local bannerKit: { [string]: MeshPart }? = nil
local function dressBanner(m: Model, base: CFrame, cloth: Color3, edge: Color3)
	if not bannerKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(BANNER_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		bannerKit = found
	end
	local kit = bannerKit :: { [string]: MeshPart }
	if not kit.BanPole then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			local n = d.Name
			if n == "Plinth" or n == "Cap" or n == "Pole" then
				d.Transparency = 1
				d.CastShadow = false
			elseif n == "Cloth" or n == "Crystal" or n == "Piece" then
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		BanStone = { Enum.Material.Limestone, STONE_DARK },
		BanCap = { Enum.Material.Limestone, TRIM },
		BanPole = { Enum.Material.Metal, IRON },
		BanGold = { Enum.Material.Metal, GOLD },
		BanCloth = { Enum.Material.Fabric, cloth },
		BanHem = { Enum.Material.Fabric, edge },
		BanGlow = { Enum.Material.Neon, CRYSTAL },
	}
	local frame = base * CFrame.new(0, 12.9, 0)
	for name, centre in BANNER_CENTRES do
		local src = kit[name]
		if src then
			local p = src:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[name][1]
			p.Color = look[name][2]
			p.CFrame = frame * CFrame.new(centre)
			p.Parent = m
		end
	end
end

local function banner(race: Race, index: number, base: CFrame)
	local m = model("RaceBanner_" .. race.name)
	m:SetAttribute("Race", race.name)
	block(m, base * CFrame.new(0, 1.2, 0), Vector3.new(5, 2.4, 5), STONE_DARK, Enum.Material.Limestone, true, "Plinth")
	block(m, base * CFrame.new(0, 2.65, 0), Vector3.new(5.6, 0.5, 5.6), TRIM, Enum.Material.Limestone, true, "Cap")
	local pole = column(m, base * CFrame.new(0, 2.9 + 10, 0), 20, 0.7, IRON, Enum.Material.Metal, true, "Pole")
	pole.CastShadow = true
	block(m, base * CFrame.new(0, 21.6, 0), Vector3.new(6.2, 0.4, 0.4), IRON, Enum.Material.Metal)
	local cloth = block(
		m,
		base * CFrame.new(0, 16.4, -0.45),
		Vector3.new(5, 10, 0.15),
		race.cloth,
		Enum.Material.Fabric,
		false,
		"Cloth"
	)
	cloth.CastShadow = true
	block(m, base * CFrame.new(0, 21.3, -0.45), Vector3.new(5.3, 0.45, 0.25), race.edge, Enum.Material.Fabric)
	block(m, base * CFrame.new(0, 11.5, -0.45), Vector3.new(5.3, 0.3, 0.25), race.edge, Enum.Material.Fabric)
	emblem(m, race.name, base * CFrame.new(0, 16.8, -0.45), 3.2, race.mark, 0.3)
	-- the finial: a gold sword point up, a mana crystal at the guard
	block(m, base * CFrame.new(0, 24.2, 0), Vector3.new(0.3, 3, 0.15), GOLD, Enum.Material.Metal)
	block(m, base * CFrame.new(0, 22.75, 0), Vector3.new(1.4, 0.25, 0.3), GOLD, Enum.Material.Metal)
	crystal(m, (base * CFrame.new(0, 22.75, -0.3)).Position, 0.6)
	dressBanner(m, base, race.cloth, race.edge)
	m:SetAttribute("Index", index)
	m.PrimaryPart = pole
end

local function unityRing()
	local R = 48
	local tops: { Vector3 } = {}
	for i, race in RACES do
		local a = math.rad(-90 + (i - 1) * 40)
		local x, z = PLAZA.X + math.cos(a) * R, PLAZA.Z + math.sin(a) * R
		local base = CFrame.lookAt(Vector3.new(x, PLAZA.Y, z), Vector3.new(PLAZA.X, PLAZA.Y, PLAZA.Z))
			* CFrame.Angles(0, math.pi, 0)
		local y = floor(x, z, PLAZA.Y) or PLAZA.Y
		base = base - Vector3.new(0, base.Y - y, 0)
		banner(race, i, base)
		tops[i] = (base * CFrame.new(0, 20.6, 0)).Position
	end
	local garland = model("UnityGarland")
	for i = 1, #tops do
		local a, b = tops[i], tops[i % #tops + 1]
		bunting(garland, a, b, 3.2, 4, 1, i)
	end
	task.wait()
end

local function shield(parent: Instance, race: Race, face: CFrame, s: number)
	block(
		parent,
		face * CFrame.new(0, 0.25 * s, 0),
		Vector3.new(1.5 * s, 1.3 * s, 0.3),
		race.cloth,
		Enum.Material.SmoothPlastic,
		false,
		"Shield_" .. race.name
	)
	block(
		parent,
		face * CFrame.new(0, -0.45 * s, 0) * CFrame.Angles(0, 0, math.rad(45)),
		Vector3.new(1.06 * s, 1.06 * s, 0.3),
		race.cloth,
		Enum.Material.SmoothPlastic
	)
	emblem(parent, race.name, face * CFrame.new(0, 0.1 * s, -0.17), 1.05 * s, GOLD, 0.1)
end

local function ringSegments(
	parent: Instance,
	centre: CFrame,
	radius: number,
	count: number,
	width: number,
	colour: Color3
)
	for k = 0, count - 1 do
		local a0, a1 = k / count * math.pi * 2, (k + 1) / count * math.pi * 2
		local p0 = centre * Vector3.new(math.cos(a0) * radius, math.sin(a0) * radius, 0)
		local p1 = centre * Vector3.new(math.cos(a1) * radius, math.sin(a1) * radius, 0)
		part({
			Name = "Ring",
			CFrame = CFrame.lookAt((p0 + p1) / 2, p1),
			Size = Vector3.new(width, width, (p1 - p0).Magnitude + width * 0.6),
			Color = colour,
			Material = Enum.Material.Metal,
		}, parent)
	end
end

-- Blender monument (art/unity_monument.py, asset 104613227197193) over the block one: the steps, drum, cornice and blade
-- stay as invisible colliders, the hilt, staff, crystals and rings are replaced; the shields and plaque stay. The meshes
-- were authored with the monument facing +X, so the frame turns a quarter from the base.
local MONUMENT_KIT = 104613227197193
local MONUMENT_LOOK: { [string]: { any } } = {
	MonStep = { Vector3.new(0, -13.18, 0), Enum.Material.Limestone, STONE_DARK },
	MonDrum = { Vector3.new(-0.015, -9.98, 0), Enum.Material.Limestone, STONE },
	MonCornice = { Vector3.new(0, -7.43, 0), Enum.Material.Limestone, TRIM },
	MonBlade = { Vector3.new(0, -0.915, 0), Enum.Material.Marble, TRIM },
	MonGold = { Vector3.new(0, 3.2591, -0.1792), Enum.Material.Metal, GOLD },
	MonGrip = { Vector3.new(0, 7.335, 0), Enum.Material.Wood, TIMBER_DARK },
	MonStaff = { Vector3.new(0.7, 0.86, -0.4009), Enum.Material.Wood, TIMBER },
	MonGlow = { Vector3.new(-0.1338, 11.7248, 1.9496), Enum.Material.Neon, CRYSTAL },
}
local function dressMonument(m: Model, base: CFrame)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(MONUMENT_KIT)
	end)
	if not ok or not asset then
		return
	end
	local frame = base * CFrame.new(0, 14.38, 0) * CFrame.Angles(0, math.pi / 2, 0)
	for _, d in m:GetChildren() do
		if d.Name == "Step" or d.Name == "Drum" or d.Name == "Cornice" or d.Name == "Blade" then
			d.Transparency = 1
			d.CastShadow = false
		elseif d.Name == "Guard" or d.Name == "Grip" or d.Name == "Pommel" or d.Name == "Staff" or d.Name == "Crystal" or d.Name == "Ring" then
			d:Destroy()
		elseif d.Name == "Piece" and d:IsA("BasePart") and (d.Material == Enum.Material.Marble or d.Size.X < 1) then
			d:Destroy()
		end
	end
	for _, d in asset:GetDescendants() do
		local look = MONUMENT_LOOK[d.Name]
		if d:IsA("MeshPart") and look then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[2]
			p.Color = look[3]
			p.CFrame = frame * CFrame.new(look[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function monument()
	local x, z = PLAZA.X - 100, PLAZA.Z
	local base = spot(x, z, PLAZA.Y, Vector3.new(18, 10, 18), PLAZA)
	if not base then
		warn("AsterUnity: no room for the unity monument")
		return
	end
	local m = model("UnityMonument")
	column(m, base * CFrame.new(0, 0.6, 0), 1.2, 18, STONE_DARK, Enum.Material.Limestone, true, "Step")
	column(m, base * CFrame.new(0, 1.8, 0), 1.2, 14.5, STONE, Enum.Material.Limestone, true, "Step")
	column(m, base * CFrame.new(0, 4.4, 0), 4, 11, STONE, Enum.Material.Limestone, true, "Drum")
	column(m, base * CFrame.new(0, 6.7, 0), 0.6, 12, TRIM, Enum.Material.Limestone, true, "Cornice")
	for i, race in RACES do
		local a = (i - 1) / #RACES * math.pi * 2
		local face = base * CFrame.Angles(0, a, 0) * CFrame.new(0, 4.3, -5.6)
		shield(m, race, face, 1.7)
	end
	-- a great sword driven point first into the stone, a mage's staff crossed over it, a mana orb held between rings
	local top = base * CFrame.new(0, 7, 0)
	block(m, top * CFrame.new(0, 6.5, 0), Vector3.new(1.3, 13, 0.4), TRIM, Enum.Material.Marble, true, "Blade")
	block(m, top * CFrame.new(0, 6.5, 0), Vector3.new(0.3, 12.4, 0.5), STONE_DARK, Enum.Material.Marble)
	block(m, top * CFrame.new(0, 13.3, 0), Vector3.new(5.2, 0.6, 0.8), GOLD, Enum.Material.Metal, false, "Guard")
	block(m, top * CFrame.new(0, 14.8, 0), Vector3.new(0.6, 2.6, 0.6), TIMBER_DARK, Enum.Material.Wood, false, "Grip")
	ball(m, (top * CFrame.new(0, 16.3, 0)).Position, 1, GOLD, Enum.Material.Metal, "Pommel")
	local staff = part({
		Name = "Staff",
		Shape = Enum.PartType.Cylinder,
		CFrame = top * CFrame.new(0, 9, -0.7) * CFrame.Angles(0, 0, math.rad(90 - 28)),
		Size = Vector3.new(17, 0.55, 0.55),
		Color = TIMBER,
		Material = Enum.Material.Wood,
	}, m)
	staff.CastShadow = true
	local tip = top * CFrame.new(0, 9, -0.7) * CFrame.Angles(0, 0, math.rad(-28)) * CFrame.new(0, 8.5, 0)
	block(m, tip, Vector3.new(0.9, 0.9, 0.9), GOLD, Enum.Material.Metal)
	crystal(m, (tip * CFrame.new(0, 0.9, 0)).Position, 1.1)
	local orb = top * CFrame.new(0, 19.4, 0)
	crystal(m, orb.Position, 2.2)
	ringSegments(m, orb * CFrame.Angles(0, math.rad(35), math.rad(20)), 2.4, 8, 0.18, GOLD)
	ringSegments(m, orb * CFrame.Angles(math.rad(70), math.rad(-35), 0), 2.7, 8, 0.18, GOLD)
	local plaque = block(
		m,
		base * CFrame.new(0, 2.3, -7.9) * CFrame.Angles(math.rad(-25), 0, 0),
		Vector3.new(6, 1.5, 0.3),
		GOLD,
		Enum.Material.Metal,
		false,
		"Plaque"
	)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.PixelsPerStud = 40
	gui.LightInfluence = 1
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Font = Enum.Font.Antique
	label.TextScaled = true
	label.TextColor3 = IRON
	label.Text = "NINE PEOPLES, ONE CITY"
	label.Parent = gui
	gui.Parent = plaque
	dressMonument(m, base)
	task.wait()
end

-- Blender figures (art/unity_heroes.py, asset HEROES_KIT) replace the block marble figures on the pedestals; the
-- pedestal, cap, race cloth and emblem stay. Centres are the mesh bounding-box centres from the export, in Roblox axes,
-- relative to the plinth's bottom centre (the top of the cap).
local HEROES_KIT = 93194059767044
local HERO_CENTRES: { [string]: Vector3 } = {
	HeroSwordbearer = Vector3.new(0, 4.5472, 0),
	HeroSwordbearer_Gold = Vector3.new(-0.5184, 9.5670, -0.0775),
	HeroTidemage = Vector3.new(0, 4.9459, -0.0105),
	HeroTidemage_Gold = Vector3.new(-0.1162, 5.6401, 0),
	HeroTidemage_Glow = Vector3.new(-0.3563, 8.8132, -0.7985),
	HeroSongkeeper = Vector3.new(0, 4.3977, 0),
	HeroSongkeeper_Gold = Vector3.new(0.3473, 6.8229, -0.4377),
	HeroWindarcher = Vector3.new(0, 4.3798, -0.0809),
	HeroWindarcher_Gold = Vector3.new(0, 7.4826, -1.2186),
}
local heroKit: { [string]: MeshPart }? = nil
local function heroFigure(m: Model, name: string, f: CFrame): boolean
	if not heroKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(HEROES_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		heroKit = found
	end
	local kit = heroKit :: { [string]: MeshPart }
	local key = "Hero" .. name
	if not kit[key] then
		return false
	end
	for _, suffix in { "", "_Gold", "_Glow" } do
		local src = kit[key .. suffix]
		if src then
			local p = src:Clone()
			p.Name = "Figure" .. suffix
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			if suffix == "_Gold" then
				p.Material, p.Color = Enum.Material.Metal, GOLD
			elseif suffix == "_Glow" then
				p.Material, p.Color = Enum.Material.Neon, CRYSTAL
			else
				p.Material, p.Color = Enum.Material.Marble, STONE
			end
			p.CFrame = f * CFrame.new(HERO_CENTRES[key .. suffix])
			p.Parent = m
		end
	end
	local col = block(m, f * CFrame.new(0, 4.4, 0), Vector3.new(2.6, 8.8, 1.8), STONE, Enum.Material.Marble, true, "FigureCollider")
	col.Transparency = 1
	col.CastShadow = false
	return true
end

type Pose = { race: string, weapon: string }
local function statue(name: string, pose: Pose, base: CFrame)
	local m = model("HeroStatue_" .. name)
	m:SetAttribute("Race", pose.race)
	block(
		m,
		base * CFrame.new(0, 1.6, 0),
		Vector3.new(6, 3.2, 6),
		STONE_DARK,
		Enum.Material.Limestone,
		true,
		"Pedestal"
	)
	block(m, base * CFrame.new(0, 3.45, 0), Vector3.new(6.6, 0.5, 6.6), TRIM, Enum.Material.Limestone, true, "Cap")
	local race = RACES[1]
	for _, r in RACES do
		if r.name == pose.race then
			race = r
		end
	end
	block(m, base * CFrame.new(0, 1.7, -3.05), Vector3.new(3.4, 1.6, 0.15), race.cloth, Enum.Material.SmoothPlastic)
	emblem(m, race.name, base * CFrame.new(0, 1.7, -3.15), 1.3, GOLD, 0.1)
	local f = base * CFrame.new(0, 3.7, 0)
	if heroFigure(m, name, f) then
		return
	end
	local S, M = STONE, Enum.Material.Marble
	block(m, f * CFrame.new(-0.55, 2, 0), Vector3.new(0.9, 4, 1), S, M, true, "Legs")
	block(m, f * CFrame.new(0.55, 2, 0.3) * CFrame.Angles(math.rad(-10), 0, 0), Vector3.new(0.9, 4, 1), S, M)
	block(m, f * CFrame.new(0, 5.6, 0), Vector3.new(2.4, 3.4, 1.3), S, M, false, "Torso")
	block(m, f * CFrame.new(0, 4.4, 0.1), Vector3.new(2.7, 1.6, 1.5), S, M, false, "Cloak")
	ball(m, (f * CFrame.new(0, 8, 0)).Position, 1.5, S, M, "Head")
	if pose.race == "Cindren" or pose.race == "Noxling" then
		block(
			m,
			f * CFrame.new(-0.5, 8.9, 0.2) * CFrame.Angles(math.rad(-30), 0, math.rad(25)),
			Vector3.new(0.25, 1.1, 0.25),
			S,
			M
		)
		block(
			m,
			f * CFrame.new(0.5, 8.9, 0.2) * CFrame.Angles(math.rad(-30), 0, math.rad(-25)),
			Vector3.new(0.25, 1.1, 0.25),
			S,
			M
		)
	elseif pose.race == "Zephyrin" or pose.race == "Melodin" or pose.race == "Felyn" then
		block(m, f * CFrame.new(-0.55, 8.8, 0) * CFrame.Angles(0, 0, math.rad(20)), Vector3.new(0.35, 0.7, 0.2), S, M)
		block(m, f * CFrame.new(0.55, 8.8, 0) * CFrame.Angles(0, 0, math.rad(-20)), Vector3.new(0.35, 0.7, 0.2), S, M)
	elseif pose.race == "Undra" then
		block(m, f * CFrame.new(0, 8.95, 0), Vector3.new(1.6, 0.5, 0.25), S, M)
	end
	if pose.weapon == "sword" then
		block(m, f * CFrame.new(1.4, 7.6, -0.4) * CFrame.Angles(0, 0, math.rad(-150)), Vector3.new(0.7, 3, 0.7), S, M)
		block(m, f * CFrame.new(-1.4, 5.4, -0.2) * CFrame.Angles(math.rad(20), 0, 0), Vector3.new(0.7, 2.8, 0.7), S, M)
		block(
			m,
			f * CFrame.new(1.9, 12.4, -0.4) * CFrame.Angles(0, 0, math.rad(-12)),
			Vector3.new(0.6, 7, 0.2),
			GOLD,
			Enum.Material.Metal,
			false,
			"Sword"
		)
		block(
			m,
			f * CFrame.new(1.6, 9.1, -0.4) * CFrame.Angles(0, 0, math.rad(-12)),
			Vector3.new(1.8, 0.3, 0.3),
			GOLD,
			Enum.Material.Metal
		)
	elseif pose.weapon == "staff" then
		block(m, f * CFrame.new(1.4, 6, -0.3), Vector3.new(0.7, 2.6, 0.7), S, M)
		block(
			m,
			f * CFrame.new(-1.4, 6.8, -0.5) * CFrame.Angles(math.rad(-40), 0, math.rad(-20)),
			Vector3.new(0.7, 2.6, 0.7),
			S,
			M
		)
		column(m, f * CFrame.new(1.9, 6, -0.6), 11, 0.35, TIMBER, Enum.Material.Wood)
		crystal(m, (f * CFrame.new(1.9, 11.9, -0.6)).Position, 1)
	elseif pose.weapon == "bow" then
		block(m, f * CFrame.new(-1.4, 7, -0.9) * CFrame.Angles(math.rad(-80), 0, 0), Vector3.new(0.7, 2.6, 0.7), S, M)
		block(
			m,
			f * CFrame.new(1.3, 7, -0.6) * CFrame.Angles(math.rad(-70), 0, math.rad(15)),
			Vector3.new(0.7, 2.4, 0.7),
			S,
			M
		)
		block(m, f * CFrame.new(-1.4, 7, -2.4), Vector3.new(0.25, 6.5, 0.3), GOLD, Enum.Material.Metal, false, "Bow")
		block(
			m,
			f * CFrame.new(-1.4, 9.9, -2.15) * CFrame.Angles(math.rad(-25), 0, 0),
			Vector3.new(0.25, 1.4, 0.3),
			GOLD,
			Enum.Material.Metal
		)
		block(
			m,
			f * CFrame.new(-1.4, 4.1, -2.15) * CFrame.Angles(math.rad(25), 0, 0),
			Vector3.new(0.25, 1.4, 0.3),
			GOLD,
			Enum.Material.Metal
		)
	else
		block(
			m,
			f * CFrame.new(-1.3, 5.8, -0.6) * CFrame.Angles(math.rad(-50), 0, math.rad(-30)),
			Vector3.new(0.7, 2.4, 0.7),
			S,
			M
		)
		block(
			m,
			f * CFrame.new(1.3, 5.6, -0.6) * CFrame.Angles(math.rad(-50), 0, math.rad(30)),
			Vector3.new(0.7, 2.4, 0.7),
			S,
			M
		)
		part({
			Name = "Lute",
			Shape = Enum.PartType.Cylinder,
			CFrame = f * CFrame.new(0.3, 5, -1.3) * CFrame.Angles(0, math.pi / 2, 0),
			Size = Vector3.new(0.5, 2.2, 2.2),
			Color = GOLD,
			Material = Enum.Material.Metal,
		}, m)
		block(
			m,
			f * CFrame.new(-1, 6.4, -1.3) * CFrame.Angles(0, 0, math.rad(-50)),
			Vector3.new(0.35, 2.6, 0.3),
			GOLD,
			Enum.Material.Metal
		)
	end
end

local function statues()
	local poses: { { string | Pose | number } } = {
		{ "Swordbearer", { race = "Cindren", weapon = "sword" }, 45 },
		{ "Tidemage", { race = "Undra", weapon = "staff" }, 135 },
		{ "Windarcher", { race = "Zephyrin", weapon = "bow" }, 225 },
		{ "Songkeeper", { race = "Melodin", weapon = "lute" }, 315 },
	}
	for _, entry in poses do
		local a = math.rad(entry[3] :: number)
		local x, z = PLAZA.X + math.cos(a) * 96, PLAZA.Z + math.sin(a) * 96
		local base = spot(x, z, PLAZA.Y, Vector3.new(7, 12, 7), PLAZA)
		if base then
			statue(entry[1] :: string, entry[2] :: Pose, base)
		else
			warn("AsterUnity: no room for statue " .. tostring(entry[1]))
		end
	end
	task.wait()
end

-- Blender bandstand (art/unity_bandstand.py, asset 116726484716048) over the block one: step, stage, columns, eave and roof
-- discs stay as invisible colliders, the gilded finial is replaced (the crystal stays inside the new lyre); harp, stands,
-- boards and lanterns stay. Authored in world axes around the stage centre, 9.08 above the base.
local BANDSTAND_KIT = 116726484716048
local BANDSTAND_LOOK: { [string]: { any } } = {
	BandStep = { Vector3.new(0, -8.69, 0), Enum.Material.Limestone, STONE_DARK },
	BandStage = { Vector3.new(0, -7.89, 0), Enum.Material.Limestone, STONE },
	BandTrim = { Vector3.new(0, -0.305, 0), Enum.Material.Limestone, TRIM },
	BandRoof = { Vector3.new(0, 4.81, 0), Enum.Material.Slate, TERRA },
	BandGold = { Vector3.new(0, 5.85, 0), Enum.Material.Metal, GOLD },
	BandIron = { Vector3.new(0, 1.405, 0), Enum.Material.Metal, IRON },
}
local function dressBandstand(m: Model, base: CFrame)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(BANDSTAND_KIT)
	end)
	if not ok or not asset then
		return
	end
	local frame = CFrame.new((base * CFrame.new(0, 9.08, 0)).Position)
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			local n = d.Name
			if n == "Step" or n == "Stage" or n == "Column" or n == "Eave" or n == "Roof" then
				d.Transparency = 1
				d.CastShadow = false
			elseif n == "Piece" and d.Color == GOLD and frame:PointToObjectSpace(d.Position).Y > 4 then
				d:Destroy()
			end
		end
	end
	for _, d in asset:GetDescendants() do
		local look = BANDSTAND_LOOK[d.Name]
		if d:IsA("MeshPart") and look then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[2]
			p.Color = look[3]
			p.CFrame = frame * CFrame.new(look[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function bandstand()
	local a = math.rad(-30)
	local base = spot(PLAZA.X + math.cos(a) * 118, PLAZA.Z + math.sin(a) * 118, PLAZA.Y, Vector3.new(24, 14, 24), PLAZA)
	if not base then
		warn("AsterUnity: no room for the bandstand")
		return
	end
	local m = model("Bandstand")
	column(m, base * CFrame.new(0, 0.4, 0), 0.8, 23, STONE_DARK, Enum.Material.Limestone, true, "Step")
	column(m, base * CFrame.new(0, 1.2, 0), 0.8, 20, STONE, Enum.Material.Limestone, true, "Stage")
	block(m, base * CFrame.new(0, 1.62, 0), Vector3.new(19.5, 0.05, 6), TIMBER, Enum.Material.WoodPlanks)
	for k = 0, 7 do
		local c = base * CFrame.Angles(0, k * math.pi / 4 + math.pi / 8, 0) * CFrame.new(0, 0, -9)
		column(m, c * CFrame.new(0, 6.1, 0), 9, 0.8, TRIM, Enum.Material.Limestone, true, "Column")
		lantern(m, (c * CFrame.new(0, 9.4, 0.9)).Position, 1.1)
	end
	column(m, base * CFrame.new(0, 10.9, 0), 0.6, 22.5, TRIM, Enum.Material.Limestone, true, "Eave")
	column(m, base * CFrame.new(0, 11.6, 0), 0.9, 21, TERRA, Enum.Material.Slate, true, "Roof")
	column(m, base * CFrame.new(0, 12.5, 0), 0.9, 15, TERRA, Enum.Material.Slate, true, "Roof")
	column(m, base * CFrame.new(0, 13.4, 0), 0.9, 9, TERRA, Enum.Material.Slate, true, "Roof")
	column(m, base * CFrame.new(0, 14.2, 0), 0.7, 3.5, GOLD, Enum.Material.Metal)
	block(m, base * CFrame.new(0, 16, 0), Vector3.new(0.3, 3, 0.15), GOLD, Enum.Material.Metal)
	block(m, base * CFrame.new(0, 15.2, 0), Vector3.new(1.4, 0.25, 0.3), GOLD, Enum.Material.Metal)
	crystal(m, (base * CFrame.new(0, 17.7, 0)).Position, 0.9)
	-- music stands and a harp for the players to come
	for _, off in { -4, 0, 4 } do
		local s = base * CFrame.new(off, 1.65, 2)
		block(m, s * CFrame.new(0, 1.6, 0), Vector3.new(0.15, 3.2, 0.15), IRON, Enum.Material.Metal)
		block(
			m,
			s * CFrame.new(0, 3.3, 0) * CFrame.Angles(math.rad(-25), 0, 0),
			Vector3.new(1.4, 1, 0.1),
			IRON,
			Enum.Material.Metal
		)
	end
	local h = base * CFrame.new(5.5, 1.65, -3)
	block(m, h * CFrame.new(0, 2.2, 0), Vector3.new(0.3, 4.4, 0.4), GOLD, Enum.Material.Metal, false, "Harp")
	block(
		m,
		h * CFrame.new(0, 4.2, -1) * CFrame.Angles(math.rad(30), 0, 0),
		Vector3.new(0.3, 0.3, 2.4),
		GOLD,
		Enum.Material.Metal
	)
	block(
		m,
		h * CFrame.new(0, 1.2, -1.4) * CFrame.Angles(math.rad(-12), 0, 0),
		Vector3.new(0.3, 2.8, 0.3),
		GOLD,
		Enum.Material.Metal
	)
	dressBandstand(m, base)
	task.wait()
end

-- Blender bench (art/aster_bench.py, asset 83423104787095) over the slab bench: the Seat, back and legs stay as
-- invisible parts so sitting and collision are unchanged. seatCf is the Seat's CFrame.
local BENCH_KIT = 83423104787095
local benchKit: { [string]: MeshPart }? = nil
local function dressBench(m: Model, seatCf: CFrame)
	if not benchKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(BENCH_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		benchKit = found
	end
	local kit = benchKit :: { [string]: MeshPart }
	if not kit.BenchWood then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			d.Transparency = 1
			d.CastShadow = false
		end
	end
	for _, spec in {
		{ "BenchStone", Vector3.new(0, -0.5109, 0), STONE_DARK, Enum.Material.Limestone },
		{ "BenchWood", Vector3.new(0, 0.8277, 0.1582), TIMBER, Enum.Material.Wood },
		{ "BenchGold", Vector3.new(0, 1.5671, 0.934), GOLD, Enum.Material.Metal },
	} do
		local src = kit[spec[1] :: string]
		if src then
			local p = src:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = spec[3] :: Color3
			p.Material = spec[4] :: Enum.Material
			p.CFrame = seatCf * CFrame.new(spec[2] :: Vector3)
			p.Parent = m
		end
	end
end

local function bench(parent: Instance, base: CFrame)
	local m = model("Bench", parent)
	local seat = Instance.new("Seat")
	seat.Name = "Seat"
	seat.Anchored = true
	seat.CanTouch = false
	seat.Size = Vector3.new(5, 0.4, 1.6)
	seat.CFrame = base * CFrame.new(0, 1.6, 0)
	seat.Color = TIMBER
	seat.Material = Enum.Material.Wood
	seat.TopSurface = Enum.SurfaceType.Smooth
	seat.Parent = m
	block(
		m,
		base * CFrame.new(0, 2.7, 0.75) * CFrame.Angles(math.rad(-10), 0, 0),
		Vector3.new(5, 1.4, 0.25),
		TIMBER,
		Enum.Material.Wood,
		true,
		"Back"
	)
	block(
		m,
		base * CFrame.new(-2, 0.7, 0),
		Vector3.new(0.6, 1.4, 1.6),
		STONE_DARK,
		Enum.Material.Limestone,
		true,
		"Leg"
	)
	block(m, base * CFrame.new(2, 0.7, 0), Vector3.new(0.6, 1.4, 1.6), STONE_DARK, Enum.Material.Limestone, true, "Leg")
	dressBench(m, seat.CFrame)
end

local function benches()
	local f = model("Benches")
	for i = 1, 9 do
		local a = math.rad(-90 + (i - 1) * 40 + 20)
		local x, z = PLAZA.X + math.cos(a) * 60, PLAZA.Z + math.sin(a) * 60
		local base = spot(x, z, PLAZA.Y, Vector3.new(5.5, 3, 2.2), PLAZA)
		if base then
			bench(f, base)
		end
	end
	task.wait()
end

local function noticeBoard(base: CFrame)
	local m = model("NoticeBoard")
	block(m, base * CFrame.new(-2.6, 3.5, 0), Vector3.new(0.5, 7, 0.5), TIMBER_DARK, Enum.Material.Wood, true, "Post")
	block(m, base * CFrame.new(2.6, 3.5, 0), Vector3.new(0.5, 7, 0.5), TIMBER_DARK, Enum.Material.Wood, true, "Post")
	block(m, base * CFrame.new(0, 4.4, 0), Vector3.new(5, 3.4, 0.3), TIMBER, Enum.Material.WoodPlanks, true, "Board")
	part({
		Class = "WedgePart",
		Name = "Roof",
		CFrame = base * CFrame.new(0, 7.3, -0.45),
		Size = Vector3.new(6.2, 0.9, 1.4),
		Color = TERRA,
		Material = Enum.Material.Slate,
		CastShadow = true,
	}, m)
	local papers = { { -1.4, 4.9, 1.2, 1.5 }, { 0.2, 4.3, 1.1, 1.4 }, { 1.6, 4.9, 1, 1.2 }, { -0.6, 3.3, 1.4, 0.9 } }
	for _, p in papers do
		block(
			m,
			base * CFrame.new(p[1], p[2], -0.18),
			Vector3.new(p[3], p[4], 0.04),
			PLASTER,
			Enum.Material.SmoothPlastic,
			false,
			"Notice"
		)
	end
	block(m, base * CFrame.new(1.6, 5.5, -0.22), Vector3.new(0.18, 0.18, 0.06), WINE)
	-- Blender board (art/aster_notice.py, asset 135920749619411) over the blocks; posts and board stay as invisible colliders
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(135920749619411)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if d.Name == "Post" or d.Name == "Board" then
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		QBAster_Stone = { Vector3.new(0, 0.25, 0), Enum.Material.Limestone, STONE_DARK },
		QBAster_Post = { Vector3.new(0, 3.98, 0), Enum.Material.Wood, TIMBER_DARK },
		QBAster_Timber = { Vector3.new(0, 4.36, 0.02), Enum.Material.WoodPlanks, TIMBER },
		QBAster_Roof = { Vector3.new(0, 7.5181, -0.0507), Enum.Material.Slate, TERRA },
		QBAster_Gold = { Vector3.new(-0.1, 5.6646, -0.25), Enum.Material.Metal, GOLD },
		QBAster_Paper = { Vector3.new(-0.0573, 4.366, -0.2151), Enum.Material.Cardboard, PLASTER },
		QBAster_Seal = { Vector3.new(-0.1, 3.97, -0.2), Enum.Material.Plastic, WINE },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = l[2]
			p.Color = l[3]
			p.CFrame = base * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

-- Blender fountain (art/aster_fountain.py, asset 134750707396609): pillar and basin stay as invisible colliders,
-- the water disc and the gold stick go
local FOUNTAIN_KIT = 134750707396609
local function dressFountain(m: Model, base: CFrame)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(FOUNTAIN_KIT)
	end)
	if not ok or not asset then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if d.Name == "Pillar" or d.Name == "Basin" then
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	local look: { [string]: { any } } = {
		FtnStone = { Vector3.new(0, 2.51, 0.36), STONE, Enum.Material.Limestone },
		FtnBasin = { Vector3.new(0, 1.81, 0), STONE_DARK, Enum.Material.Limestone },
		FtnGold = { Vector3.new(0, 4.1661, 0.8215), GOLD, Enum.Material.Metal },
		FtnWater = { Vector3.new(0, 3.47, 0), rgb(108, 190, 196), Enum.Material.Glass },
	}
	for _, d in asset:GetDescendants() do
		local l = look[d.Name]
		if d:IsA("MeshPart") and l then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Color = l[2]
			p.Material = l[3]
			if d.Name == "FtnWater" then
				p.Transparency = 0.25
			end
			p.CFrame = base * CFrame.new(l[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function drinkingFountain(base: CFrame)
	local m = model("DrinkingFountain")
	column(m, base * CFrame.new(0, 1.6, 0), 3.2, 1.4, STONE, Enum.Material.Limestone, true, "Pillar")
	column(m, base * CFrame.new(0, 3.35, 0), 0.5, 2.6, STONE_DARK, Enum.Material.Limestone, true, "Basin")
	column(m, base * CFrame.new(0, 3.55, 0), 0.1, 2.1, rgb(108, 190, 196), Enum.Material.Glass, false, "Water")
	block(
		m,
		base * CFrame.new(0, 4.3, 0.6) * CFrame.Angles(math.rad(30), 0, 0),
		Vector3.new(0.25, 0.25, 1),
		GOLD,
		Enum.Material.Metal,
		false,
		"Spout"
	)
	dressFountain(m, base)
end

-- Blender stall (art/aster_unity_stall.py, asset 112397178815650): posts, counter and crate stay as invisible colliders, the awning and
-- goods are replaced; the gold stripes and the cloth bolts take the stall's stripe colour
local STALL_KIT = 112397178815650
local STALL_LOOK: { [string]: { any } } = {
	UStall_Timber = { Vector3.new(0, 1.8725, -0.3625), Enum.Material.WoodPlanks, TIMBER },
	UStall_Post = { Vector3.new(0, 3.85, -0.1), Enum.Material.Wood, TIMBER_DARK },
	UStall_Cream = { Vector3.new(0.45, 7.0496, -0.14), Enum.Material.Fabric, PLASTER },
	UStall_Gold = { Vector3.new(-0.45, 5.4346, -0.14), Enum.Material.Fabric, GOLD },
	UStall_Basket = { Vector3.new(1.0294, 3.605, -1.5), Enum.Material.Wood, TIMBER },
	UStall_Fruit = { Vector3.new(1.9589, 3.8, -1.498), Enum.Material.Plastic, WINE },
	UStall_Bottle = { Vector3.new(0.01, 3.63, -1.35), Enum.Material.Glass, TEAL },
}
local stallKit: { [string]: MeshPart }? = nil
local function dressStall(m: Model, base: CFrame, stripe: Color3)
	if not stallKit then
		local found = {}
		local ok, asset = pcall(function()
			return game:GetService("InsertService"):LoadAsset(STALL_KIT)
		end)
		if ok and asset then
			for _, d in asset:GetDescendants() do
				if d:IsA("MeshPart") then
					found[d.Name] = d
				end
			end
		end
		stallKit = found
	end
	local kit = stallKit :: { [string]: MeshPart }
	if not kit.UStall_Post then
		return
	end
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if d.Name == "Post" or d.Name == "Counter" or d.Name == "Crate" then
				d.Transparency = 1
				d.CastShadow = false
			else
				d:Destroy()
			end
		end
	end
	for name, look in STALL_LOOK do
		local src = kit[name]
		if src then
			local p = src:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[2]
			p.Color = if name == "UStall_Gold" then stripe else look[3]
			p.CFrame = base * CFrame.new(look[1])
			p.Parent = m
		end
	end
end

local function stall(base: CFrame, stripe: Color3)
	local m = model("Stall")
	for _, x in { -3.2, 3.2 } do
		for _, z in { -1.8, 1.8 } do
			block(
				m,
				base * CFrame.new(x, 3.6, z),
				Vector3.new(0.4, 7.2, 0.4),
				TIMBER_DARK,
				Enum.Material.Wood,
				true,
				"Post"
			)
		end
	end
	block(
		m,
		base * CFrame.new(0, 1.6, -1.5),
		Vector3.new(6.6, 3.2, 1.2),
		TIMBER,
		Enum.Material.WoodPlanks,
		true,
		"Counter"
	)
	for k = 0, 3 do
		block(
			m,
			base * CFrame.new(-2.55 + k * 1.7, 7.5, 0) * CFrame.Angles(math.rad(14), 0, 0),
			Vector3.new(1.72, 0.12, 4.8),
			if k % 2 == 0 then PLASTER else stripe,
			Enum.Material.Fabric,
			false,
			"Awning"
		)
	end
	local goods = { GOLD, TEAL_DARK, WINE, CREAM }
	for k = 0, 2 do
		block(
			m,
			base * CFrame.new(-2 + k * 2, 3.55, -1.5),
			Vector3.new(1.4, 0.7, 0.9),
			goods[(k % #goods) + 1],
			Enum.Material.Wood,
			false,
			"Goods"
		)
	end
	block(m, base * CFrame.new(2.4, 0.6, 1), Vector3.new(1.2, 1.2, 1.2), TIMBER, Enum.Material.Wood, true, "Crate")
	dressStall(m, base, stripe)
end

local function civicDress()
	-- notice boards and drinking fountains by the west entrance, stalls on the quiet quadrants
	local west = PLAZA - Vector3.new(130, 0, 0)
	for _, side in { -1, 1 } do
		local nb =
			spot(west.X + 4, west.Z + side * 24, PLAZA.Y, Vector3.new(6, 8, 1.6), Vector3.new(west.X + 40, 0, west.Z))
		if nb then
			noticeBoard(nb)
		end
		local df = spot(west.X + 12, west.Z + side * 30, PLAZA.Y, Vector3.new(3, 4, 3))
		if df then
			drinkingFountain(df)
		end
	end
	local stripes = { TERRA, TEAL, GOLD, NAVY }
	for i, deg in { 20, 70, 110, 250 } do
		local a = math.rad(deg)
		local base =
			spot(PLAZA.X + math.cos(a) * 124, PLAZA.Z + math.sin(a) * 124, PLAZA.Y, Vector3.new(7.5, 8, 5), PLAZA)
		if base then
			stall(base, stripes[i])
		end
	end
	task.wait()
end

-- Blender arch (art/unity_arch.py, asset 100539450244083) over the block one: plinths, pillars, voussoirs, beam and cornice stay as
-- invisible colliders (the beam keeps its welcome texts), bands, capitals and the crest are replaced; shields and
-- lanterns stay. Authored in world axes with the arch facing -X, so the frame turns a quarter from the base.
local ARCH_KIT = 100539450244083
local ARCH_LOOK: { [string]: { any } } = {
	ArchMain = { Vector3.new(0, -0.145, 0), Enum.Material.Limestone, STONE },
	ArchTrim = { Vector3.new(0, 0, 0), Enum.Material.Limestone, TRIM },
	ArchDark = { Vector3.new(0, -6.1325, 0), Enum.Material.Limestone, STONE_DARK },
	ArchGold = { Vector3.new(0.165, 10.4696, -0.2926), Enum.Material.Metal, GOLD },
	ArchWood = { Vector3.new(-0.35, 10.6081, 0.0041), Enum.Material.Wood, TIMBER },
	ArchGlow = { Vector3.new(-0.5, 11.8197, -0.8318), Enum.Material.Neon, CRYSTAL },
}
local function dressArch(m: Model, base: CFrame)
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(ARCH_KIT)
	end)
	if not ok or not asset then
		return
	end
	local frame = base * CFrame.new(0, 13.71, 0) * CFrame.Angles(0, -math.pi / 2, 0)
	for _, d in m:GetChildren() do
		local n = d.Name
		if d:IsA("BasePart") and (n == "Plinth" or n == "Pillar" or n == "Voussoir" or n == "Beam" or n == "Cornice") then
			d.Transparency = 1
			d.CastShadow = false
		elseif n == "Band" or n == "Capital" or n == "Sword" or n == "Staff" or n == "Crystal" then
			d:Destroy()
		elseif n == "Piece" and d:IsA("BasePart") and d.Material == Enum.Material.Metal and d.Size.X > 1.5 then
			d:Destroy()
		end
	end
	for _, d in asset:GetDescendants() do
		local look = ARCH_LOOK[d.Name]
		if d:IsA("MeshPart") and look then
			local p = d:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[2]
			p.Color = look[3]
			p.CFrame = frame * CFrame.new(look[1])
			p.Parent = m
		end
	end
	asset:Destroy()
end

local function welcomeArch()
	local x = PLAZA.X - 142
	local y = floor(x, PLAZA.Z, PLAZA.Y) or PLAZA.Y
	local base = CFrame.lookAt(Vector3.new(x, y, PLAZA.Z), Vector3.new(x - 10, y, PLAZA.Z))
	local m = model("WelcomeArch")
	local W = 13
	for _, side in { -1, 1 } do
		local p = base * CFrame.new(side * W, 0, 0)
		block(m, p * CFrame.new(0, 0.8, 0), Vector3.new(4, 1.6, 4), STONE_DARK, Enum.Material.Limestone, true, "Plinth")
		block(m, p * CFrame.new(0, 8.4, 0), Vector3.new(3, 13.6, 3), STONE, Enum.Material.Limestone, true, "Pillar")
		for _, h in { 5, 10.5 } do
			block(
				m,
				p * CFrame.new(0, h, 0),
				Vector3.new(3.3, 0.6, 3.3),
				STONE_DARK,
				Enum.Material.Limestone,
				true,
				"Band"
			)
		end
		block(m, p * CFrame.new(0, 15.5, 0), Vector3.new(3.9, 0.8, 3.9), TRIM, Enum.Material.Limestone, true, "Capital")
		lantern(m, (p * CFrame.new(-side * 2.3, 11.6, -1.2)).Position, 1.3)
		block(m, p * CFrame.new(-side * 1.9, 12.6, -1.2), Vector3.new(0.9, 0.2, 0.2), IRON, Enum.Material.Metal)
	end
	-- a shallow arch of nine voussoirs springing from the pillars at 10 studs, crown under the beam
	local R, cy = 15.7, -0.5
	local half = math.asin((W - 1.5) / R)
	for k = 0, 8 do
		local t0 = -half + (k / 9) * half * 2
		local t1 = -half + ((k + 1) / 9) * half * 2
		local tm = (t0 + t1) / 2
		local c = base
			* CFrame.new(math.sin(tm) * (R + 0.7), cy + math.cos(tm) * (R + 0.7), 0)
			* CFrame.Angles(0, 0, -tm)
		block(
			m,
			c,
			Vector3.new(R * (t1 - t0) + 0.15, 1.4, 2.6),
			if k == 4 then TRIM else STONE,
			Enum.Material.Limestone,
			true,
			"Voussoir"
		)
	end
	local beam = block(
		m,
		base * CFrame.new(0, 17.2, 0),
		Vector3.new(W * 2 + 4, 2.6, 2.8),
		STONE,
		Enum.Material.Limestone,
		true,
		"Beam"
	)
	block(
		m,
		base * CFrame.new(0, 18.75, 0),
		Vector3.new(W * 2 + 5, 0.5, 3.3),
		TRIM,
		Enum.Material.Limestone,
		true,
		"Cornice"
	)
	for i, race in RACES do
		local off = (i - 5) * 2.85
		shield(m, race, base * CFrame.new(off, 20.6, 0), 1.45)
	end
	-- crest: a sword and a staff crossed behind a mana crystal
	local c = base * CFrame.new(0, 24.4, 0.3)
	block(
		m,
		c * CFrame.Angles(0, 0, math.rad(35)),
		Vector3.new(0.55, 5.6, 0.25),
		GOLD,
		Enum.Material.Metal,
		false,
		"Sword"
	)
	block(
		m,
		c * CFrame.Angles(0, 0, math.rad(35)) * CFrame.new(0, -1.7, 0),
		Vector3.new(1.9, 0.28, 0.3),
		GOLD,
		Enum.Material.Metal
	)
	block(
		m,
		c * CFrame.new(0, 0, 0.15) * CFrame.Angles(0, 0, math.rad(-35)),
		Vector3.new(0.3, 6, 0.3),
		TIMBER,
		Enum.Material.Wood,
		false,
		"Staff"
	)
	crystal(m, (c * CFrame.Angles(0, 0, math.rad(-35)) * CFrame.new(0, 3.2, 0.15)).Position, 0.8)
	crystal(m, (c * CFrame.new(0, 0, -0.4)).Position, 1.4)
	for _, spec in
		{ { Enum.NormalId.Front, "ALL ARE WELCOME IN ASTER" }, { Enum.NormalId.Back, "WALK IN PEACE, FRIEND" } }
	do
		local gui = Instance.new("SurfaceGui")
		gui.Face = spec[1] :: Enum.NormalId
		gui.PixelsPerStud = 40
		gui.LightInfluence = 1
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.Size = UDim2.fromScale(0.86, 0.7)
		label.Position = UDim2.fromScale(0.07, 0.15)
		label.Font = Enum.Font.Antique
		label.TextScaled = true
		label.TextWrapped = false
		label.TextColor3 = rgb(92, 70, 40)
		label.Text = spec[2] :: string
		label.Parent = gui
		gui.Parent = beam
	end
	dressArch(m, base)
	task.wait()
end

-- unity bunting between the paired banner poles of the main avenue (AsterTheme BannerPole_01 to _20)
local function avenue()
	local theme = workspace:FindFirstChild("AsterTheme")
	if not theme then
		return
	end
	local f = model("AvenueBunting")
	for i = 1, 19, 2 do
		local a = theme:FindFirstChild(string.format("BannerPole_%02d", i))
		local b = theme:FindFirstChild(string.format("BannerPole_%02d", i + 1))
		if a and b and a:IsA("Model") and b:IsA("Model") then
			local ca, cb = a:GetBoundingBox(), b:GetBoundingBox()
			local pa = ca.Position + Vector3.new(0, 5.4, 0)
			local pb = cb.Position + Vector3.new(0, 5.4, 0)
			local span = model(string.format("Span_%02d", (i + 1) / 2), f)
			bunting(span, pa, pb, 1.5, 4, 2, i)
		end
	end
	task.wait()
end

function AsterUnity.build(): Model
	local old = workspace:FindFirstChild("AsterUnity")
	if old then
		old:Destroy()
	end
	root = Instance.new("Model")
	root.Name = "AsterUnity"
	probe.FilterType = Enum.RaycastFilterType.Exclude
	probe.FilterDescendantsInstances = { workspace:FindFirstChild("Ambience") or root }
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { root }
	root.Parent = workspace
	unityRing()
	monument()
	statues()
	bandstand()
	benches()
	civicDress()
	welcomeArch()
	avenue()
	return root
end

return AsterUnity
