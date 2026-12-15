--!strict
-- places the Blender kit; templates live in ServerStorage.FaeKit, imported from art/out/kit.fbx
local ServerStorage = game:GetService("ServerStorage")

local Data: { [string]: Vector3 } = {}
for _, source in
	{
		require(script.Parent.KitData),
		require(script.Parent.LandData),
		require(script.Parent.HallData),
		require(script.Parent.SpireData),
		require(script.Parent.TowerData),
		require(script.Parent.ViaductData),
		require(script.Parent.RuinData),
		require(script.Parent.HomeData),
		require(script.Parent.GrandData),
		require(script.Parent.WildData),
		require(script.Parent.FloraData),
		require(script.Parent.CityHallData),
		require(script.Parent.CityHomeData),
		require(script.Parent.CityGreatData),
		require(script.Parent.CottageData),
		require(script.Parent.WallData),
		require(script.Parent.HarbourData),
		require(script.Parent.LifeData),
	}
do
	for name, offset in source :: any do
		Data[name] = offset
	end
end

local GLOW = Color3.fromRGB(196, 112, 58)
local SEAL = Color3.fromRGB(176, 124, 255)

-- what you bump into, in the asset's own studs: size, centre, and whether it shows.
-- Shown ones sit just inside the walls so the camera stops at them too.
type Collider = { any } -- size, centre, shows, class ("Part" unless given)
local function house(eave: number): { Collider }
	local ground = 10.2
	local list: { Collider } = {
		{ Vector3.new(16.6, ground, 14.6), Vector3.new(0, ground / 2, 0), true },
		-- the two porch steps, walkable
		{ Vector3.new(5.6, 0.7, 2), Vector3.new(4, 0.35, -8.8), false },
		{ Vector3.new(6.4, 0.35, 1.2), Vector3.new(4, 0.17, -10.1), false },
		-- barrel by the door
		{ Vector3.new(1.8, 2.4, 1.8), Vector3.new(7.6, 1.2, -8.7), false },
	}
	if eave > ground then
		local size = Vector3.new(17.2, eave - ground, 15.9)
		table.insert(list, { size, Vector3.new(0, (eave + ground) / 2, 0), true })
	end
	return list
end

local function watch(): { Collider }
	local list: { Collider } = {
		{ Vector3.new(15, 0.8, 15), Vector3.new(0, 28, 0), false },
		{ Vector3.new(0.6, 4, 15), Vector3.new(-7.1, 30.4, 0), false },
		{ Vector3.new(0.6, 4, 15), Vector3.new(7.1, 30.4, 0), false },
		{ Vector3.new(15, 4, 0.6), Vector3.new(0, 30.4, 7.1), false },
		{ Vector3.new(5.4, 4, 0.6), Vector3.new(-4.7, 30.4, -7.1), false },
		{ Vector3.new(5.4, 4, 0.6), Vector3.new(4.7, 30.4, -7.1), false },
		{ Vector3.new(3, 34, 1), Vector3.new(0, 13, -7.9), false, "Ladder" },
	}
	for _, x in { -5.5, 5.5 } do
		for _, z in { -5.5, 5.5 } do
			table.insert(list, { Vector3.new(1.4, 28, 1.4), Vector3.new(x, 14, z), false })
		end
	end
	return list
end

-- one solid block: size, centre
local function solid(size: Vector3, centre: Vector3): { Collider }
	return { { size, centre, false } }
end

local function roof(): { Collider }
	return { { Vector3.new(45, 0.4, 37), Vector3.new(0, 20.2, 0), false } }
end

-- the gate of the world tree: sealed doors, stepped arches, monoliths and stairs
local function portal(): { Collider }
	local list: { Collider } = {
		{ Vector3.new(230, 330, 16), Vector3.new(0, 165, 22), false },
		{ Vector3.new(430, 430, 90), Vector3.new(0, 215, 75), false },
		{ Vector3.new(260, 12, 72), Vector3.new(0, 6, -18), false },
	}
	for k = 0, 7 do
		local size = Vector3.new(340 - k * 10, 1.5, 12)
		table.insert(list, { size, Vector3.new(0, k * 1.5 + 0.75, -48 - (8 - k) * 6), false })
	end
	for _, side in { -1, 1 } do
		for i = 0, 3 do
			local half = 110 + (3 - i) * 24
			table.insert(list, { Vector3.new(26, 220, 18), Vector3.new(side * (half + 13), 110, -36 + i * 18), false })
		end
		table.insert(list, { Vector3.new(84, 460, 72), Vector3.new(side * 244, 230, -30), false })
		table.insert(list, { Vector3.new(56, 130, 48), Vector3.new(side * 300, 60, -84), false })
	end
	return list
end

local COLLIDERS: { [string]: { Collider } } = {
	Portal = portal(),
	Fountain = {
		{ Vector3.new(33.6, 3, 33.6), Vector3.new(0, 1.5, 0), false, "Cylinder" },
		{ Vector3.new(6, 17, 6), Vector3.new(0, 8.5, 0), false, "Cylinder" },
	},
	RuinColumn = solid(Vector3.new(5, 10, 5), Vector3.new(0, 5, 0)),
	RuinPillar = solid(Vector3.new(5, 19, 5), Vector3.new(0, 9.5, 0)),
	RuinArch = {
		{ Vector3.new(4, 17, 3.8), Vector3.new(-9, 8.5, 0), false },
		{ Vector3.new(4, 17, 3.8), Vector3.new(9, 8.5, 0), false },
	},
	RuinWall = {
		{ Vector3.new(7.6, 22, 2.6), Vector3.new(7.2, 11, 0), false },
		{ Vector3.new(7.6, 12, 2.6), Vector3.new(-7.2, 6, 0), false },
		{ Vector3.new(7, 6, 2.6), Vector3.new(0, 3, 0), false },
	},
	RuinFallen = solid(Vector3.new(15, 3.6, 4), Vector3.new(-0.7, 1.8, 0.5)),
	Rune = solid(Vector3.new(6, 12, 2.4), Vector3.new(0, 6, 0)),
	-- hall walls: shown ones hide inside the wall so the camera stops there
	HallFront = {
		{ Vector3.new(18.4, 20, 1), Vector3.new(-14.8, 10, -19.2), true },
		{ Vector3.new(18.4, 20, 1), Vector3.new(14.8, 10, -19.2), true },
		{ Vector3.new(11.2, 6, 1), Vector3.new(0, 17, -19.2), true },
	},
	HallSides = {
		{ Vector3.new(1, 20, 38), Vector3.new(-23.2, 10, 0), true },
		{ Vector3.new(1, 20, 38), Vector3.new(23.2, 10, 0), true },
	},
	HallBack = { { Vector3.new(46, 20, 1), Vector3.new(0, 10, 19.2), true } },
	HallFloor = {
		{ Vector3.new(47.4, 1.1, 39.4), Vector3.new(0, 0.55, 0), false },
		{ Vector3.new(15, 0.56, 4), Vector3.new(0, 0.28, -22), false },
	},
	HallRoof = roof(),
	HallRoofR = roof(),
	HallRoofG = roof(),
	Table = solid(Vector3.new(5.6, 3, 5.6), Vector3.new(0, 1.5, 0)),
	Counter = solid(Vector3.new(13, 4.1, 3), Vector3.new(0, 2.05, 0)),
	Shelf = solid(Vector3.new(9, 10.4, 2), Vector3.new(0, 5.2, 0)),
	Goods = solid(Vector3.new(9, 10.4, 2), Vector3.new(0, 5.2, 0)),
	Bed = solid(Vector3.new(4.6, 2.4, 8), Vector3.new(0, 1.2, 0)),
	Hearth = solid(Vector3.new(9, 19, 3.2), Vector3.new(0, 9.5, 0)),
	Forge = solid(Vector3.new(9, 19, 3.2), Vector3.new(0, 9.5, 0)),
	Anvil = solid(Vector3.new(2.8, 3.7, 1.8), Vector3.new(0, 1.85, 0)),
	Wall = {
		{ Vector3.new(24, 24, 6.4), Vector3.new(0, 12, 0), true },
		{ Vector3.new(24, 1.2, 8.4), Vector3.new(0, 24.6, 0), false },
	},
	WallTower = { { Vector3.new(19.4, 40, 19.4), Vector3.new(0, 20, 0), true, "Cylinder" } },
	Gate = { { Vector3.new(24, 11, 9.6), Vector3.new(0, 28.5, 0), true } },
	Watch = watch(),
	Doors = { { Vector3.new(50, 60, 2), Vector3.new(0, 30, 0.5), false } },
	HouseA = house(18.6),
	HouseB = house(10.2),
	HouseC = house(27),
	Stall = { { Vector3.new(9.4, 3.3, 4.4), Vector3.new(0, 1.65, 0), false } },
	Barrel = { { Vector3.new(2.2, 3, 2.2), Vector3.new(0, 1.5, 0), false } },
	Lamp = { { Vector3.new(0.9, 11, 0.9), Vector3.new(0, 5.5, 0), false } },
	Bench = { { Vector3.new(6.2, 1.7, 1.7), Vector3.new(0, 0.85, 0), false } },
}

local ROUND = { WallTurret = true, GateHouse = true, WaterGate = true, Citadel = true, Library = true, Beacon = true }

-- sets built from parts.py carry their own colliders
for _, solids in
	{
		require(script.Parent.HomeSolids),
		require(script.Parent.GrandSolids),
		require(script.Parent.WildSolids),
		require(script.Parent.FloraSolids),
		require(script.Parent.CityHallSolids),
		require(script.Parent.CityHomeSolids),
		require(script.Parent.CityGreatSolids),
		require(script.Parent.ViaductSolids),
		require(script.Parent.CottageSolids),
		require(script.Parent.WallSolids),
		require(script.Parent.HarbourSolids),
		require(script.Parent.LifeSolids),
	}
do
	for name, rows in solids :: any do
		local list: { Collider } = {}
		for _, row in rows do
			-- a square block pokes out of a round tower, so those stay unseen
			table.insert(list, { row[1], row[2], row[4] and not ROUND[name], "Part", row[3] })
		end
		COLLIDERS[name] = list
	end
end

local ELVEN = { HutA = true, HutB = true, HutC = true, Lantern = true, Ring = true }

local templates: { [string]: MeshPart } = {}
local folder = ServerStorage:FindFirstChild("FaeKit")
if folder then
	for _, d in folder:GetDescendants() do
		if d:IsA("MeshPart") then
			templates[d.Name] = d
		end
	end
end

-- an asset is every mesh called Name_Something, however many it was cut into
local suffixes: { [string]: { string } } = {}
for key in templates do
	local name, suffix = key:match("^(.-)_(%w+)$")
	if name and Data[key] then
		suffixes[name] = suffixes[name] or {}
		table.insert(suffixes[name], suffix)
	end
end

local Kit = {}

function Kit.has(name: string): boolean
	return suffixes[name] ~= nil
end

-- origin is the ground point; the parts never collide unless the caller turns it on
function Kit.place(name: string, origin: CFrame, parent: Instance, scale: Vector3?): { [string]: MeshPart }
	local by = scale or Vector3.one
	local placed = {}
	for _, suffix in suffixes[name] or {} do
		local key = name .. "_" .. suffix
		local template = templates[key]
		if template then
			local p = template:Clone()
			p.Size = template.Size * by
			p.CFrame = origin * CFrame.new(Data[key] * by)
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			if suffix == "Glow" then
				for _, child in p:GetChildren() do
					if child:IsA("SurfaceAppearance") then
						child:Destroy()
					end
				end
				p.TextureID, p.Material, p.Color, p.CastShadow = "", Enum.Material.Neon, GLOW, false
				if name == "Tower" then
					-- always lit: the windows and halos of the floor's tower
					p.Color = Color3.fromRGB(190, 224, 255)
				elseif name == "Doors" or name == "Rune" then
					-- old magic, so it stays lit and violet
					p.Color = SEAL
				elseif ELVEN[name] then
					p.Color = Color3.fromRGB(150, 236, 190)
				else
					p:SetAttribute("NightColor", GLOW)
					p:AddTag("NightLight")
				end
			end
			p.Parent = parent
			placed[suffix] = p
		end
	end
	return placed
end

function Kit.collide(name: string, origin: CFrame, parent: Instance, scale: Vector3?)
	local by = scale or Vector3.one
	for _, c in COLLIDERS[name] or {} do
		local size, centre = c[1] * by, c[2] * by
		local p: BasePart = Instance.new("Part")
		p.Name = "Collider"
		p.Anchored = true
		p.Size = size
		p.CFrame = origin * CFrame.new(centre)
		if c[4] == "Cylinder" then
			-- a cylinder's long axis is X, so stand it on end
			(p :: Part).Shape = Enum.PartType.Cylinder
			p.Size = Vector3.new(size.Y, size.X, size.Z)
			p.CFrame *= CFrame.Angles(0, 0, math.pi / 2)
		end
		if c[5] then
			p.CFrame *= CFrame.Angles(0, c[5], 0)
		end
		p.Transparency = if c[3] then 0 else 1
		p.Color, p.Material = Color3.fromRGB(214, 200, 176), Enum.Material.SmoothPlastic
		p.CastShadow, p.CanTouch = false, false
		if c[4] == "Ladder" then
			-- the client climbs it; solid, it would block the way onto the deck
			p.CanCollide, p.CanQuery = false, false
			p:AddTag("Ladder")
		end
		p.Parent = parent
	end
end

function Kit.solid(p: MeshPart, fidelity: Enum.CollisionFidelity)
	p.CollisionFidelity = fidelity
	p.CanCollide, p.CanQuery = true, true
end

return Kit
