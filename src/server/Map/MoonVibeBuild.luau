--!strict
-- Moonmere in the dockside sample's style, laid out street first like old Kyoto: streets and stair roads are shaped
-- into the shore slopes, houses front onto them with a clear doorway, then lamps, walls and greenery fill the rest.
-- Run from Studio, not at game start: require(MoonVibeBuild).build()
local ServerStorage = game:GetService("ServerStorage")

local VibeBuild = require(script.Parent.VibeBuild) :: any
local Streets = require(script.Parent.MoonStreets) :: any
local Buildings = require(script.Parent.MoonBuildings) :: any
local Mountain = require(script.Parent.MoonMountain) :: any
local Kyoto = require(script.Parent.MoonKyoto) :: any
local Blocks = require(script.Parent.MoonBlocks) :: any

local MoonVibeBuild = {}

local CENTRE = Vector3.new(2358, 0, 4418)
local SCALE = 1.6
local ROOFS = { Color3.fromRGB(104, 92, 176), Color3.fromRGB(70, 104, 170), Color3.fromRGB(132, 84, 160) }
local LAMP = Color3.fromRGB(150, 196, 255)
local GLASS = Color3.fromRGB(128, 180, 255)
local BLOSSOM = Color3.fromRGB(186, 170, 255)
local NAN = 0 / 0
-- the harbour cove (MoonHarbourSetting) keeps the lake in front of its mouth open
local COVE = Vector3.new(1878, 0, 5006)
-- roof colour by who holds the building, all inside the moon palette (blue-violet and lake teal): teal magic and money
-- and faith, plum violet neutral vendors and inns, moon-silver blue sword families, slate grey-blue unclaimed;
-- ordinary homes keep the violet and blue roofs. (Plum red, orange and brown were off the Moonmere family.)
local ROLE: { [string]: { Color3 } } = {
	magic = { Color3.fromRGB(56, 138, 150), Color3.fromRGB(48, 120, 140) },
	neutral = { Color3.fromRGB(110, 70, 140), Color3.fromRGB(96, 62, 128) },
	swords = { Color3.fromRGB(120, 130, 170) },
	unclaimed = { Color3.fromRGB(78, 80, 104) },
}

local kit: { [string]: MeshPart }
local rng = Random.new(2026)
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
	return Streets.free(p, radius) and not Streets.inZone(p, radius + 1)
end

local function claim(p: Vector3, radius: number)
	Streets.claim(p, radius, "old")
end

-- moon palette on a kit model: the given roof colour, cool lamps and glass, violet blossom
local function tint(model: Instance, roof: Color3)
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
end
MoonVibeBuild.tint = tint
MoonVibeBuild.Roofs = ROOFS

local function roleRoof(name: string): Color3
	local roll = rng:NextNumber()
	local list = ROOFS
	if name == "MMoonTower" then
		list = ROLE.magic
	elseif name == "MTeahouse" or (name == "MShop" and roll < 0.55) then
		list = ROLE.neutral
	elseif name == "MTerrace" and roll < 0.16 then
		list = ROLE.swords
	elseif (name == "MTerrace" or name == "HouseB") and roll > 0.9 then
		list = ROLE.unclaimed
	elseif name == "MCanal" and roll < 0.12 then
		list = ROLE.magic
	end
	return list[rng:NextInteger(1, #list)]
end

local function roofFor(name: string, role: string?): Color3
	local list = role and ROLE[role]
	if list then
		return list[rng:NextInteger(1, #list)]
	end
	return roleRoof(name)
end

local function put(where: string, name: string, pos: Vector3, yaw: number, size: any?, role: string?): Model
	if Buildings.has(name) then
		local kk = if typeof(size) == "number" then size else 1
		local model = Buildings.place(
			name,
			CFrame.new(pos) * CFrame.Angles(0, yaw, 0),
			kk,
			if name:match("^MPine") then nil else roofFor(name, role)
		)
		model.Parent = Streets.group(where)
		count += 1
		if count % 20 == 0 then
			task.wait()
		end
		return model
	end
	local k: Vector3 = if typeof(size) == "Vector3"
		then size
		elseif typeof(size) == "number" then Vector3.one * size
		else Vector3.one
	local model = VibeBuild.piece(kit, name, CFrame.new(pos) * CFrame.Angles(0, yaw, 0), k, SCALE, "moon")
	tint(model, roofFor(name, role))
	model.WorldPivot = CFrame.new(pos) * CFrame.Angles(0, yaw, 0)
	model.Parent = Streets.group(where)
	count += 1
	if count % 40 == 0 then
		task.wait()
	end
	return model
end

local function face(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end

local function rockName(): string
	return "Rock" .. ({ "A", "B", "C" })[rng:NextInteger(1, 3)]
end

-- ---------------------------------------------------------------- the towns

local function P(x: number, z: number, y: number?): Vector3
	return Vector3.new(x, y or NAN, z)
end

-- { name, weight, roof role, kmin, kmax }: Kyoto blocks (MoonBlocks) and the larger single machiya, no old-kit houses
Streets.MIX = {
	shops = {
		{ "MMachiyaRow", 3, nil, 0.96, 1.04 },
		{ "MMachiyaRowB", 3, nil, 0.96, 1.04 },
		{ "MLanternRow", 2, "neutral", 0.96, 1.04 },
		{ "MMerchantGuild", 1, "magic", 0.95, 1.0 },
		{ "MSakeBrewery", 1, "neutral", 0.96, 1.02 },
		{ "MTeaGarden", 1, "neutral", 0.95, 1.0 },
		{ "MShop", 2, "neutral", 1.06, 1.18 },
		{ "MTeahouse", 1, "neutral", 1.04, 1.14 },
		{ "MCanal", 1, nil, 1.06, 1.18 },
	},
	pilgrim = {
		{ "MLanternRow", 3, "neutral", 0.94, 1.0 },
		{ "MMachiyaPair", 2, nil, 0.94, 1.0 },
		{ "MShop", 3, "neutral", 1.02, 1.12 },
		{ "MTerrace", 2, nil, 1.04, 1.14 },
		{ "MCanal", 1, nil, 1.04, 1.12 },
	},
	homes = {
		{ "MMachiyaPair", 3, nil, 0.96, 1.04 },
		{ "MTownCourt", 2, nil, 0.95, 1.02 },
		{ "MRyokan", 1, "neutral", 0.95, 1.0 },
		{ "MTerrace", 3, nil, 1.06, 1.20 },
		{ "MCanal", 2, nil, 1.06, 1.18 },
		{ "MShop", 1, nil, 1.06, 1.16 },
		{ "MMachiyaRowB", 1, nil, 0.96, 1.02 },
	},
	tall = {
		{ "MCanal", 3, nil, 1.06, 1.20 },
		{ "MScholarHall", 1, "magic", 0.95, 1.0 },
		{ "MMachiyaRow", 2, nil, 0.96, 1.04 },
		{ "MMachiyaPair", 2, nil, 0.96, 1.04 },
		{ "MTerrace", 2, nil, 1.06, 1.18 },
		{ "MDojoHall", 0.7, "swords", 0.95, 1.0 },
		{ "MMoonTower", 0.6, "magic", 1.0, 1.1 },
	},
	shore = {
		{ "MCanalWarehouse", 2, "unclaimed", 0.96, 1.04 },
		{ "MBathhouse", 1, "neutral", 0.95, 1.0 },
		{ "MMachiyaRow", 2, nil, 0.96, 1.04 },
		{ "MCanal", 3, nil, 1.06, 1.18 },
		{ "MTeahouse", 1, "neutral", 1.04, 1.12 },
		{ "MSakeBrewery", 1, "neutral", 0.96, 1.02 },
		{ "MTerrace", 1, nil, 1.06, 1.16 },
	},
}
-- dense like the Forge: short breaks between runs, buildings close inside a run
Streets.GAP = { inner = { 0.25, 0.8 }, group = { 2.2, 3.8 }, run = { 3, 5 } }

local VILLAGES = {
	{
		name = "LanternHill",
		start = Vector3.new(2345, 11, 5300),
		centre = Vector3.new(2330, 0, 5330),
		reach = 230,
		streets = {
			{
				name = "CanalRow",
				width = 28,
				canal = 9.6,
				houses = { 1, -1 },
				shore = -1,
				mix = "shops",
				shops = 0.5,
				lamps = 30,
				pts = {
					P(1995, 5232, 10.5),
					P(2060, 5240, 10.5),
					P(2130, 5249, 10.5),
					P(2200, 5259, 10.5),
					P(2264, 5272, 10.5),
				},
			},
			{
				name = "ShoreLane",
				width = 14,
				houses = { 1, -1 },
				shore = -1,
				mix = "shops",
				shops = 0.45,
				lamps = 26,
				pts = {
					P(2250, 5268, 10.5),
					P(2300, 5284, 10.5),
					P(2345, 5300, 10.8),
					P(2400, 5295, 10.8),
					P(2460, 5282, 10.5),
					P(2520, 5274, 10.5),
					P(2578, 5270, 10.5),
				},
			},
			{
				name = "MoonSteps",
				width = 15,
				houses = { 1, -1 },
				mix = "homes",
				shops = 0.35,
				lamps = 22,
				pts = { P(2345, 5316, 10.8), P(2332, 5350, 15.3), P(2318, 5386, 21.3), P(2318, 5412, 30) },
			},
			{
				name = "RavineSteps",
				width = 14,
				houses = { 1, -1 },
				mix = "homes",
				shops = 0.2,
				lamps = 22,
				pts = { P(2425, 5292, 10.8), P(2416, 5326, 22.3), P(2401, 5362, 32), P(2386, 5404, 35) },
			},
			{
				name = "MiddleStreet",
				width = 14,
				houses = { 1, -1 },
				mix = "tall",
				shops = 0.35,
				lamps = 26,
				pts = {
					P(2230, 5386, 28),
					P(2270, 5396, 29),
					P(2318, 5412, 30),
					P(2386, 5404, 35),
					P(2416, 5428, 38),
					P(2428, 5450, 40.5),
				},
			},
			{
				name = "LakePromenade",
				width = 12,
				houses = { 1 },
				mix = "shops",
				shops = 0.5,
				lamps = 22,
				pts = {
					P(2296, 5175, 4.5),
					P(2340, 5170, 4.5),
					P(2400, 5170, 4.5),
					P(2460, 5188, 4.5),
					P(2520, 5185, 4.5),
					P(2580, 5177, 4.5),
					P(2618, 5162, 4.5),
				},
			},
			{
				name = "PierSteps",
				width = 11,
				houses = {},
				lamps = 24,
				pts = { P(2345, 5279, 10.8), P(2343, 5230, 7.6), P(2340, 5174, 4.5) },
			},
			{
				name = "BoatLane",
				width = 10,
				houses = {},
				lamps = 24,
				pts = { P(2522, 5268, 10.5), P(2522, 5228, 7.5), P(2520, 5187, 4.5) },
			},
			{
				name = "ShrineStair",
				width = 14,
				houses = {},
				lamps = 30,
				pts = { P(2318, 5412, 30), P(2310, 5435, 41), P(2302, 5462, 52) },
			},
			-- the landing walk from the harbour cove trail to the arrival square at the head of the canal street
			{
				name = "LandingWalk",
				width = 11,
				houses = {},
				lamps = 22,
				new = true,
				pts = { P(1953, 5158, 11), P(1966, 5172, 10.6), P(1979, 5185, 10.5) },
			},
			-- the pilgrims' slope street: shops up the lower half, a tunnel of torii up the upper half to the temple
			{
				name = "ToriiStair",
				width = 12,
				houses = { 1, -1 },
				mix = "pilgrim",
				shops = 0.5,
				lamps = 26,
				new = true,
				stop = 120,
				pts = { P(2578, 5270, 10.5), P(2628, 5296, 10.5), P(2664, 5336, 12), P(2676, 5376), P(2676, 5410), P(2664, 5438, 55.5) },
			},
			{
				name = "PilgrimLane",
				width = 12,
				houses = { 1, -1 },
				mix = "shops",
				shops = 0.5,
				lamps = 26,
				new = true,
				pts = { P(2600, 5282, 10.5), P(2650, 5262, 10.5), P(2700, 5250, 10.5), P(2748, 5244, 10.5) },
			},
		},
		plazas = {
			{ c = Vector3.new(2345, 10.8, 5300), r = 22, piece = "MWell", yaw = 0.3, stalls = 3 },
			{
				c = Vector3.new(2300, 52, 5476),
				r = 15,
				piece = "MShrine",
				yaw = face(Vector3.new(0.05, 0, -1)),
				stalls = 0,
			},
			-- the arrival square, the three race training grounds by the canal street, the scriptorium and the temple
			{ c = Vector3.new(1985, 10.5, 5197), r = 14, kind = "arrival", new = true, dir = Vector3.new(0.3, 0, 1) },
			{ c = Vector3.new(2092, 10.5, 5216), r = 15, kind = "water", new = true, dir = Vector3.new(0.14, 0, 1) },
			{ c = Vector3.new(2045, 10.5, 5270), r = 16, kind = "dojo", new = true, dir = Vector3.new(-0.14, 0, -1) },
			{ c = Vector3.new(2142, 10.5, 5281), r = 15, kind = "scriptorium", new = true, dir = Vector3.new(-0.14, 0, -1) },
			{ c = Vector3.new(2660, 55.5, 5472), r = 32, kind = "temple", new = true, dir = Vector3.new(0.05, 0, -1) },
		},
		piers = {
			{ street = "CanalRow", at = 0.25, side = -1 },
			{ street = "CanalRow", at = 0.7, side = -1 },
			{ street = "LakePromenade", at = 0.2, side = -1 },
			{ street = "LakePromenade", at = 0.62, side = -1 },
			{ street = "LakePromenade", at = 0.9, side = -1 },
		},
	},
	{
		name = "WillowCanal",
		start = Vector3.new(1545, 11, 4478),
		centre = Vector3.new(1540, 0, 4480),
		reach = 290,
		streets = {
			{
				name = "LakeWalk",
				width = 12,
				houses = { 1 },
				mix = "shops",
				shops = 0.4,
				lamps = 24,
				pts = {
					P(1612, 4212, 10.5),
					P(1560, 4282, 10.5),
					P(1556, 4352, 10.5),
					P(1606, 4408, 10.5),
					P(1646, 4470, 10.5),
					P(1654, 4560, 10.5),
					P(1653, 4660, 10.5),
					P(1690, 4760, 10.5),
				},
			},
			{
				name = "CanalStreet",
				width = 28,
				canal = 9.6,
				houses = { 1, -1 },
				mix = "shops",
				shops = 0.5,
				lamps = 30,
				pts = {
					P(1468, 4250, 10.5),
					P(1474, 4340, 10.5),
					P(1500, 4428, 10.5),
					P(1556, 4500, 10.5),
					P(1584, 4590, 10.5),
					P(1586, 4688, 10.5),
				},
			},
			{
				name = "InnerLane",
				width = 11,
				houses = { 1, -1 },
				mix = "homes",
				shops = 0.15,
				lamps = 26,
				pts = { P(1402, 4300), P(1410, 4400), P(1452, 4500), P(1490, 4600), P(1500, 4710) },
			},
			{
				name = "BridgeStreet",
				width = 12,
				houses = { 1, -1 },
				mix = "shops",
				shops = 0.5,
				lamps = 24,
				pts = {
					P(1432, 4470),
					P(1490, 4474, 10.5),
					P(1545, 4478, 10.5),
					P(1600, 4482, 10.5),
					P(1647, 4478, 10.5),
				},
			},
			{
				name = "FerryLane",
				width = 10,
				houses = {},
				lamps = 30,
				pts = { P(1474, 4302, 10.5), P(1512, 4300, 10.5), P(1550, 4304, 10.5) },
			},
			{
				name = "SouthLane",
				width = 11,
				houses = { 1, -1 },
				mix = "homes",
				shops = 0.2,
				lamps = 26,
				pts = { P(1492, 4624), P(1540, 4630, 10.5), P(1585, 4628, 10.5), P(1652, 4622, 10.5) },
			},
		},
		plazas = {
			{ c = Vector3.new(1545, 10.5, 4478), r = 24, piece = "MWillow", yaw = 0.5, stalls = 3 },
			{ c = Vector3.new(1468, 10.5, 4244), r = 15, piece = "MWell", yaw = 1.1, stalls = 1 },
		},
		piers = {
			{ street = "LakeWalk", at = 0.12, side = -1 },
			{ street = "LakeWalk", at = 0.55, side = -1 },
			{ street = "LakeWalk", at = 0.85, side = -1 },
		},
	},
	{
		name = "CausewayGate",
		start = Vector3.new(1956, 10, 3694),
		centre = Vector3.new(1960, 0, 3640),
		reach = 200,
		streets = {
			{
				name = "GateLanding",
				width = 13,
				houses = {},
				lamps = 40,
				pts = { P(1980, 3718, 4.6), P(1966, 3704, 10) },
			},
			{
				name = "CausewayStreet",
				width = 14,
				houses = { 1, -1 },
				mix = "shops",
				shops = 0.5,
				lamps = 24,
				pts = { P(1950, 3684, 10), P(1915, 3645), P(1878, 3606), P(1835, 3572), P(1790, 3546) },
			},
			{
				name = "MoonQuay",
				width = 12,
				houses = {},
				lamps = 22,
				pts = { P(1972, 3694, 10), P(2002, 3692, 10), P(2040, 3678, 10), P(2084, 3668, 10) },
			},
			{
				name = "ObservatoryLane",
				width = 12,
				houses = { -1 },
				mix = "homes",
				shops = 0.25,
				lamps = 26,
				pts = { P(1915, 3645), P(1965, 3630), P(2020, 3618), P(2080, 3606), P(2140, 3601), P(2192, 3606) },
			},
		},
		plazas = {
			{ c = Vector3.new(1956, 10, 3694), r = 18, piece = "MToro", yaw = 0, stalls = 2 },
		},
		piers = {},
	},
	{
		name = "KnollSteps",
		start = Vector3.new(3128, 11, 4140),
		centre = Vector3.new(3140, 0, 4180),
		reach = 250,
		streets = {
			{
				name = "EastQuay",
				width = 12,
				houses = { -1 },
				mix = "shops",
				shops = 0.45,
				lamps = 24,
				pts = {
					P(3030, 3955, 10.5),
					P(3028, 4050, 10.5),
					P(3042, 4150, 10.5),
					P(3074, 4250, 10.5),
					P(3108, 4350, 10.5),
					P(3116, 4448, 10.5),
				},
			},
			{
				name = "KnollStreet",
				width = 14,
				houses = { 1, -1 },
				mix = "tall",
				shops = 0.35,
				lamps = 26,
				pts = { P(3118, 3955), P(3122, 4050), P(3134, 4150), P(3160, 4250), P(3190, 4345) },
			},
			{
				name = "DellSteps",
				width = 12,
				houses = { 1, -1 },
				mix = "homes",
				shops = 0.2,
				lamps = 24,
				pts = {
					P(3122, 4032),
					P(3190, 4034, 11.5),
					P(3250, 4040, 13),
					P(3295, 4047, 19),
					P(3335, 4054, 25.5),
					P(3366, 4058, 29),
				},
			},
		},
		plazas = {
			{ c = Vector3.new(3134, NAN, 4150), r = 18, piece = "MWell", yaw = 0.8, stalls = 2 },
			{
				c = Vector3.new(3378, 29, 4060),
				r = 14,
				piece = "MShrine",
				yaw = face(Vector3.new(-1, 0, -0.05)),
				stalls = 0,
			},
		},
		piers = { { street = "EastQuay", at = 0.3, side = 1 }, { street = "EastQuay", at = 0.75, side = 1 } },
	},
	{
		name = "AcademyIsle",
		start = Vector3.new(2335, 13, 4370),
		centre = Vector3.new(2358, 0, 4418),
		reach = 220,
		streets = {
			{
				name = "IsleLanding",
				width = 13,
				houses = {},
				lamps = 40,
				pts = { P(2273, 4229, 4.6), P(2281, 4244, 12.5) },
			},
			{
				name = "AcademyAvenue",
				width = 16,
				houses = { 1, -1 },
				mix = "tall",
				shops = 0.45,
				lamps = 22,
				pts = { P(2281, 4244, 12.5), P(2298, 4292, 12.5), P(2318, 4340, 12.5), P(2335, 4370, 12.8) },
			},
			{
				name = "ScholarsLoop",
				width = 13,
				houses = { 1, -1 },
				shore = 1,
				mix = "homes",
				shops = 0.25,
				lamps = 26,
				pts = {
					P(2318, 4305, 12.5),
					P(2215, 4365, 12.5),
					P(2250, 4462, 12.5),
					P(2290, 4540, 12.5),
					P(2380, 4530, 12.5),
					P(2478, 4510, 12.5),
					P(2470, 4405, 12.5),
					P(2478, 4330, 12.5),
					P(2405, 4295, 12.5),
					P(2318, 4305, 12.5),
				},
			},
			{
				name = "BellLane",
				width = 11,
				houses = {},
				lamps = 26,
				pts = { P(2340, 4372, 12.8), P(2402, 4386, 12.5), P(2470, 4405, 12.5) },
			},
			{
				name = "WillowLane",
				width = 11,
				houses = {},
				lamps = 26,
				pts = { P(2330, 4374, 12.8), P(2292, 4428, 12.5), P(2250, 4462, 12.5) },
			},
			{
				name = "IsleWalk",
				width = 11,
				houses = { 1 },
				mix = "shops",
				shops = 0.4,
				lamps = 24,
				pts = {
					P(2337, 4216, 5),
					P(2413, 4226, 5),
					P(2479, 4264, 5),
					P(2528, 4320, 5),
					P(2558, 4390, 5),
					P(2558, 4468, 5),
					P(2523, 4538, 5),
					P(2458, 4579, 5),
					P(2390, 4601, 5),
					P(2319, 4601, 5),
					P(2250, 4579, 5),
					P(2190, 4531, 5),
					P(2156, 4461, 5),
					P(2156, 4382, 5),
					P(2188, 4312, 5),
				},
			},
			{
				name = "EastSteps",
				width = 10,
				houses = {},
				lamps = 30,
				pts = { P(2478, 4510, 12.5), P(2500, 4526), P(2521, 4539, 5) },
			},
			{
				name = "SouthSteps",
				width = 10,
				houses = {},
				lamps = 30,
				pts = { P(2290, 4540, 12.5), P(2278, 4563), P(2266, 4584, 5) },
			},
			{
				name = "WestSteps",
				width = 10,
				houses = {},
				lamps = 30,
				pts = { P(2215, 4365, 12.5), P(2192, 4357), P(2170, 4350, 5) },
			},
			{
				name = "NorthSteps",
				width = 10,
				houses = {},
				lamps = 30,
				pts = { P(2478, 4330, 12.5), P(2498, 4316), P(2516, 4304, 5) },
			},
		},
		plazas = {
			{ c = Vector3.new(2335, 12.8, 4370), r = 22, piece = "MToro", yaw = 0, stalls = 2 },
		},
		piers = {
			{ street = "IsleWalk", at = 0.15, side = -1 },
			{ street = "IsleWalk", at = 0.45, side = -1 },
			{ street = "IsleWalk", at = 0.75, side = -1 },
		},
	},
}

local function streetNamed(name: string)
	for _, st in Streets.streets do
		if st.name == name then
			return st
		end
	end
	return nil
end

-- a flight down from a quay edge to a timber pier over the water
local function landingPier(st: any, frac: number, side: number)
	local s = st.length * frac
	local p, t = Streets.at(st, s)
	local y = Streets.yAt(st, s)
	local out = Vector3.new(-t.Z, 0, t.X) * side
	local edge = p + out * (st.width / 2 + 0.2)
	if Streets.inZone(edge, 4) or Streets.inBox(edge, 3) then
		return
	end
	local deckY = 4.6
	local rise = y - deckY - 0.4
	if rise < 1.2 then
		-- a quay already at deck height: the boards start at its edge, no flight
		deckY = y - 0.4
		local hit = probe(edge.X + out.X * 6, edge.Z + out.Z * 6)
		if not hit or hit.Position.Y > deckY - 1 then
			return
		end
		local at = edge - out * 4
		for i = 1, rng:NextInteger(3, 5) do
			at += out * 8 * SCALE
			put("Piers", "Deck", Vector3.new(at.X, deckY, at.Z), face(out) + rng:NextNumber(-0.03, 0.03))
			local sideV = Vector3.new(-out.Z, 0, out.X)
			for _, sgn in { -1, 1 } do
				if rng:NextNumber() < 0.7 then
					put(
						"Piers",
						if i % 2 == 0 and rng:NextNumber() < 0.6 then "PostLamp" else "PostBare",
						at + sideV * sgn * 6.6 + Vector3.new(0, deckY - 0.6, 0) - Vector3.new(0, at.Y, 0),
						face(out)
					)
				end
			end
			claim(at, 8)
		end
		local q = at + Vector3.new(-out.Z, 0, out.X) * 14
		if not isLand(q.X, q.Z) and free(q, 9) then
			put("Piers", "Skiff", Vector3.new(q.X, 0, q.Z), face(out) + rng:NextNumber(-0.3, 0.3))
			claim(q, 9)
		end
		return
	end
	local run = rise / 0.5
	local foot = edge + out * run
	local hit = probe(foot.X, foot.Z)
	if not hit or hit.Position.Y > deckY - 1 then
		return
	end
	local cf = CFrame.lookAt(Vector3.new(foot.X, deckY + 0.4, foot.Z), Vector3.new(foot.X, deckY + 0.4, foot.Z) + out)
	Streets.piece("Piers", "MFlight", cf, Vector3.new(0.85, rise / 6, run / 12), 0)
	for _, sgn in { -1, 1 } do
		Streets.piece("Piers", "MRailStair", cf * CFrame.new(sgn * 6, 0, 0), Vector3.new(1, rise / 6, run / 12), 0)
	end
	local ramp = Instance.new("Part")
	ramp.Name = "Ramp"
	ramp.Anchored = true
	ramp.Transparency = 1
	ramp.CanTouch = false
	local a, b = cf * Vector3.new(0, 0, -run / 6), cf * Vector3.new(0, rise, run - run / 6)
	ramp.Size = Vector3.new(10.5, 0.4, (b - a).Magnitude)
	ramp.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -0.2, 0)
	ramp.Parent = Streets.group("Piers")
	workspace.Terrain:FillBlock(
		CFrame.lookAt(foot, foot + out) * CFrame.new(0, -6, run / 2),
		Vector3.new(10, 12, run),
		Enum.Material.Slate
	)
	workspace.Terrain:FillBlock(
		CFrame.lookAt(foot, foot + out) * CFrame.new(0, deckY + 6 - foot.Y, run / 2),
		Vector3.new(13, 12, run),
		Enum.Material.Air
	)
	local at = foot
	for i = 1, rng:NextInteger(3, 6) do
		at += out * 8 * SCALE
		local yaw = face(out)
		put("Piers", "Deck", Vector3.new(at.X, deckY, at.Z), yaw + rng:NextNumber(-0.03, 0.03))
		local sideV = Vector3.new(-out.Z, 0, out.X)
		for _, sgn in { -1, 1 } do
			if rng:NextNumber() < 0.7 then
				put(
					"Piers",
					if i % 2 == 0 and rng:NextNumber() < 0.6 then "PostLamp" else "PostBare",
					at + sideV * sgn * 6.6 + Vector3.new(0, deckY - 0.6, 0) - Vector3.new(0, at.Y, 0),
					yaw
				)
			end
		end
		claim(at, 8)
	end
	for _ = 1, rng:NextInteger(1, 2) do
		local q = at + Vector3.new(rng:NextNumber(-26, 26), 0, rng:NextNumber(-26, 26))
		if not isLand(q.X, q.Z) and free(q, 9) then
			put("Piers", "Skiff", Vector3.new(q.X, 0, q.Z), rng:NextNumber(0, 6.28))
			claim(q, 9)
		end
	end
end

-- toro lanterns, stalls and benches round a square's rim, never in a doorway
local function dressPlaza(pz: any, c: Vector3)
	local n = 0
	for i = 0, 9 do
		local a = i / 10 * math.pi * 2 + rng:NextNumber(-0.2, 0.2)
		local q = c + Vector3.new(math.cos(a), 0, math.sin(a)) * (pz.r - 2.6)
		if Streets.inZone(q, 1.8) or Streets.inBox(q, 1.5) or Streets.onStreet(q, if i % 3 == 1 then 3.5 else 1.5) then
			continue
		end
		local inward = (c - q) * Vector3.new(1, 0, 1)
		if n < (pz.stalls or 0) and i % 3 == 1 then
			local m = Streets.landmark(
				"Stalls",
				"Stall",
				Vector3.new(q.X, c.Y, q.Z) + inward.Unit * 0.5,
				face(inward),
				1,
				{ force = true }
			)
			if m then
				n += 1
			end
		elseif i % 3 == 0 then
			Streets.piece(
				"Lamps",
				"MToro",
				CFrame.new(q.X, c.Y, q.Z) * CFrame.Angles(0, face(inward), 0),
				Vector3.one,
				14
			)
		elseif i % 3 == 2 then
			Streets.piece(
				"Props",
				"MBench",
				CFrame.new(q.X, c.Y, q.Z) * CFrame.Angles(0, face(inward), 0),
				Vector3.one,
				0
			)
		end
		Streets.claim(q, 2, "plaza")
	end
end

-- a Kyoto ground on a square: the race training grounds, the arrival board and torii, the temple court
local function kyotoSquare(pz: any, c: Vector3)
	local dir = (pz.dir or Vector3.new(0, 0, -1)).Unit
	if pz.kind == "arrival" then
		Kyoto.questBoard(c - dir * (pz.r - 4) + Vector3.new(-dir.Z, 0, dir.X) * 5, dir)
		Streets.reserveBox(CFrame.lookAt(c - dir * (pz.r - 4), c) + Vector3.new(-dir.Z, 0, dir.X) * 5, Vector3.new(5.5, 0, 2.5))
		local gateAt = c + dir * (pz.r - 1.5)
		Kyoto.torii(CFrame.lookAt(gateAt, gateAt + dir), 13, 12)
		for _, s in { -1, 1 } do
			local q = c + Vector3.new(-dir.Z, 0, dir.X) * s * (pz.r - 2.5) + dir * 3
			Streets.piece("Lamps", "MToro", CFrame.new(q) * CFrame.Angles(0, face(dir), 0), Vector3.one * 1.15, 12)
			Streets.claim(q, 2, "plaza")
		end
	elseif pz.kind == "water" then
		Kyoto.waterPavilion(c, pz.r, dir)
	elseif pz.kind == "dojo" then
		Kyoto.shadowDojo(c, pz.r, dir)
	elseif pz.kind == "scriptorium" then
		-- the scholars' hall stands at the back of the square, the lectern yard in front of it
		local back = c - dir * (pz.r + 1)
		local f = Streets.footprint("MScholarHall")
		local k = 0.98
		local at = back - dir * ((f.half.Z - f.centre.Z) * SCALE * k)
		Streets.landmark("Houses", "MScholarHall", Vector3.new(at.X, c.Y - 0.12, at.Z), face(dir), k, { roof = "magic", village = "LanternHill", street = "Scriptorium", force = true, lowest = c.Y - 6 })
		Kyoto.scriptoriumYard(c + dir * 2, dir)
	elseif pz.kind == "temple" then
		Kyoto.temple(c, pz.r, dir)
	end
	Streets.claim(c, pz.r - 1, "plaza")
end

-- a tunnel of torii up the upper flights of a stair street, a grand torii at its foot
local function toriiProcession(st: any, from: number)
	local s = from
	local n = 0
	while s < st.length - 3 do
		local p, t = Streets.at(st, s)
		local y = Streets.yAt(st, s)
		if not Streets.inZone(p, 3) then
			local cf = CFrame.lookAt(Vector3.new(p.X, y, p.Z), Vector3.new(p.X, y, p.Z) + t)
			Kyoto.torii(cf, st.width + 1.6, 10.5, Streets.group("Torii"))
			n += 1
		end
		s += 7.5
	end
	local p, t = Streets.at(st, 3)
	local y = Streets.yAt(st, 3)
	Kyoto.torii(CFrame.lookAt(Vector3.new(p.X, y, p.Z), Vector3.new(p.X, y, p.Z) + t), st.width + 3, 14, Streets.group("Torii"))
	return n
end

local function town(def: any, retown: boolean?)
	local laid = {}
	local fresh: { [any]: boolean } = {}
	for _, sd in def.streets do
		local st = Streets.lay(sd)
		st.shore = sd.shore
		fresh[st] = not retown or sd.new == true
		table.insert(laid, st)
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
		if fresh[st] then
			Streets.shape(st)
		else
			Streets.markStreet(st)
		end
	end
	for _, pz in def.plazas do
		local y = if pz.c.Y ~= pz.c.Y then (Streets.groundY(pz.c.X, pz.c.Z)) else pz.c.Y
		pz.y = y
		if not retown or pz.new then
			Streets.plaza(pz.c, pz.r, y)
		else
			Streets.plazaMark(pz.c, pz.r, y)
		end
	end
	for _, st in laid do
		if fresh[st] then
			if st.canal then
				Streets.canal(st, 46)
			end
			Streets.flights(st)
		end
	end
	for _, pz in def.plazas do
		local c = Vector3.new(pz.c.X, pz.y, pz.c.Z)
		if retown and not pz.new then
			continue
		end
		if pz.kind then
			kyotoSquare(pz, c)
		elseif pz.piece == "MShrine" then
			local back = Vector3.new(math.sin(pz.yaw), 0, math.cos(pz.yaw))
			Streets.piece(
				"Landmarks",
				"MShrine",
				CFrame.new(c + back * (pz.r * 0.35)) * CFrame.Angles(0, pz.yaw, 0),
				Vector3.one * 1.15,
				16
			)
			Streets.reserveBox(
				CFrame.new(c + back * (pz.r * 0.35)) * CFrame.Angles(0, pz.yaw, 0),
				Vector3.new(6.5, 0, 7.5)
			)
			for _, sgn in { -1, 1 } do
				local side = Vector3.new(-back.Z, 0, back.X)
				Streets.piece(
					"Lamps",
					"MToro",
					CFrame.new(c - back * 2 + side * sgn * 6) * CFrame.Angles(0, pz.yaw, 0),
					Vector3.one,
					14
				)
			end
		elseif pz.piece == "MWillow" then
			Streets.piece(
				"Trees",
				"MWillow",
				CFrame.new(c + Vector3.new(9, 0, -9)) * CFrame.Angles(0, pz.yaw, 0),
				Vector3.one * 1.35,
				0
			)
			Streets.reserveBox(CFrame.new(c + Vector3.new(9, 0, -9)), Vector3.new(2, 0, 2))
		else
			Streets.piece("Landmarks", pz.piece, CFrame.new(c) * CFrame.Angles(0, pz.yaw, 0), Vector3.one * 1.1, 15)
			Streets.reserveBox(CFrame.new(c) * CFrame.Angles(0, pz.yaw, 0), Vector3.new(4, 0, 4))
		end
	end
	for _, st in laid do
		for _, side in st.houses do
			Streets.line(st, side, def.name, if st.shore then { mix = "shore", side = st.shore } else nil)
		end
	end
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, st in laid do
		for _, sm in st.samples do
			local q = Vector3.new(sm.p.X, 0, sm.p.Z)
			lo, hi = lo:Min(q), hi:Max(q)
		end
	end
	for _, pz in def.plazas do
		local q = Vector3.new(pz.c.X, 0, pz.c.Z)
		lo, hi = lo:Min(q - Vector3.one * pz.r), hi:Max(q + Vector3.one * pz.r)
	end
	def.bounds = { lo - Vector3.new(50, 0, 50), hi + Vector3.new(50, 0, 50) }
	Streets.level(Vector3.new(lo.X - 50, -24, lo.Z - 50), Vector3.new(hi.X + 50, 140, hi.Z + 50))
	for _, st in laid do
		if fresh[st] then
			Streets.edges(st)
			Streets.lamps(st)
		end
		if st.name == "ToriiStair" and fresh[st] then
			toriiProcession(st, (st.stop or 0) + 6)
		end
	end
	for _, pz in def.plazas do
		if (not retown or pz.new) and not pz.kind then
			dressPlaza(pz, Vector3.new(pz.c.X, pz.y, pz.c.Z))
		end
	end
	if not retown then
		for _, pr in def.piers do
			local st = streetNamed(pr.street)
			if st then
				landingPier(st, pr.at, pr.side)
			end
		end
	end
end

-- ---------------------------------------------------------------- the lake and its shores (kept from the first pass)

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

-- a stack of rock with a doorless tower or a tree on top, so the lake and shores have height
local function crag(base: Vector3, height: number, lakeward: Vector3, topper: string?)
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
				put(
					"Greenery",
					what,
					at + out * 7.5 * k + Vector3.new(0, rng:NextNumber(3, 9), 0),
					face(out),
					rng:NextNumber(0.9, 1.6)
				)
			end
		end
		y += 11
	end
	local top = base + Vector3.new(0, height + 9, 0)
	local pick = topper or (if rng:NextNumber() < 0.55 then "Tower" else "Sakura")
	if pick == "Tower" then
		put("Houses", "Tower", top - Vector3.new(0, 2, 0), face(lakeward), rng:NextNumber(1, 1.2))
	elseif pick == "Sakura" then
		put("Trees", "Sakura", top, rng:NextNumber(0, 6.28), rng:NextNumber(1, 1.6))
	elseif pick == "Pine" then
		put(
			"Trees",
			if rng:NextNumber() < 0.5 then "MPine" else "MPineB",
			top - Vector3.new(0, 1.5, 0),
			face(lakeward),
			rng:NextNumber(0.75, 1.0)
		)
	end
	for _ = 1, 7 do
		local q = top
			+ Vector3.new(rng:NextNumber(-width, width), rng:NextNumber(-3, 0), rng:NextNumber(-width, width))
				* Vector3.new(0.8, 1, 0.8)
		put(
			"Greenery",
			({ "BushA", "BushB", "VinesA", "FlowersW" })[rng:NextInteger(1, 4)],
			q,
			rng:NextNumber(0, 6.28),
			rng:NextNumber(0.9, 1.6)
		)
	end
	claim(base, width + 6)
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
						put(
							"Shore",
							"Reeds",
							Vector3.new(p.X, 0, p.Z),
							rng:NextNumber(0, 6.28),
							rng:NextNumber(0.8, 1.6)
						)
					elseif pick < 0.55 then
						put(
							"Shore",
							"Lilies",
							Vector3.new(p.X - out.X * 8, 0, p.Z - out.Z * 8),
							rng:NextNumber(0, 6.28),
							rng:NextNumber(0.8, 1.4)
						)
					elseif pick < 0.8 then
						put(
							"Shore",
							rockName(),
							Vector3.new(p.X, rng:NextNumber(-4, 1), p.Z),
							rng:NextNumber(0, 6.28),
							rng:NextNumber(0.5, 1.5)
						)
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
		if isLand(heart.X, heart.Z) and free(heart, 20) then
			made += 1
			local kind = ({ "OakA", "OakB", "Sakura" })[rng:NextInteger(1, 3)]
			for _ = 1, rng:NextInteger(5, 14) do
				local q = heart + Vector3.new(rng:NextNumber(-45, 45), 0, rng:NextNumber(-45, 45))
				local under = probe(q.X, q.Z)
				if under and under.Material ~= Enum.Material.Water and free(under.Position, 5) then
					put(
						"Trees",
						if rng:NextNumber() < 0.75 then kind else "OakB",
						under.Position,
						rng:NextNumber(0, 6.28),
						rng:NextNumber(0.8, 1.8)
					)
					claim(under.Position, 5)
				end
			end
		end
	end
end

local function undergrowth(heart: Vector3, reach: number, amount: number)
	for _ = 1, amount do
		local q = heart + Vector3.new(rng:NextNumber(-reach, reach), 0, rng:NextNumber(-reach, reach))
		local under = probe(q.X, q.Z)
		if under and under.Material ~= Enum.Material.Water and under.Position.Y > 0.5 and free(under.Position, 1.2) then
			local what = ({ "BushB", "BushB", "BushA", "FlowersP", "FlowersW", "Reeds" })[rng:NextInteger(1, 6)]
			put(
				"Greenery",
				what,
				under.Position + Vector3.new(0, 0.6, 0),
				rng:NextNumber(0, 6.28),
				rng:NextNumber(0.5, 1.1)
			)
			claim(under.Position, 0.8)
		end
	end
end

-- the academy crag in the middle of the isle, and the boardwalk causeway out to it
local function academyCrag()
	local top = probe(CENTRE.X, CENTRE.Z)
	local base = if top then top.Position else CENTRE + Vector3.new(0, 10, 0)
	Streets.reserveBox(CFrame.new(base), Vector3.new(30, 0, 30))
	crag(base, 48, Vector3.new(-0.5, 0, -0.866), "none")
	local tower = put("Landmarks", "Tower", base + Vector3.new(0, 54, 0), face(Vector3.new(-0.5, 0, -0.866)), 2.1)
	tower.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
end

local function academy()
	local top = probe(CENTRE.X, CENTRE.Z)
	local base = if top then top.Position else CENTRE + Vector3.new(0, 10, 0)
	for _ = 1, 40 do
		local bearing, r = rng:NextNumber(0, 6.28), rng:NextNumber(185, 225)
		local p = base + Vector3.new(math.cos(bearing) * r, 0, math.sin(bearing) * r)
		if not isLand(p.X, p.Z) or (probe(p.X, p.Z) :: RaycastResult).Position.Y < 4 then
			put(
				"Shore",
				rockName(),
				Vector3.new(p.X, rng:NextNumber(-3, 3), p.Z),
				rng:NextNumber(0, 6.28),
				rng:NextNumber(0.8, 1.8)
			)
		end
	end
	local angle = math.atan2(-0.866185586049, -0.499722453490)
	local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
	local side = Vector3.new(-out.Z, 0, out.X)
	local step = 8 * SCALE - 0.6
	local r = 170
	while r < 860 do
		local sway = math.sin(r / 95) * 26
		local slope = math.cos(r / 95) * 26 / 95
		local at = CENTRE + out * r + side * sway
		local hit = probe(at.X, at.Z)
		if not hit or hit.Material == Enum.Material.Water or hit.Position.Y < 5 then
			local yaw = face((out + side * slope).Unit)
			put("Piers", "Deck", Vector3.new(at.X, 4.6, at.Z), yaw)
			claim(at, 7)
			if math.floor(r / step) % 2 == 0 then
				for _, s in { -1, 1 } do
					put(
						"Piers",
						if math.floor(r / step) % 6 == 0 then "PostLamp" else "PostBare",
						Vector3.new(at.X, 4, at.Z) + side * s * 6.8,
						yaw
					)
				end
			end
		elseif r > 400 then
			break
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
				if under and free(under.Position, 3) then
					put(
						"Trees",
						if rng:NextNumber() < 0.8 then "OakB" else "Sakura",
						under.Position,
						rng:NextNumber(0, 6.28),
						rng:NextNumber(1, 2.2)
					)
				end
			end
		end
	end
end

-- a low rock bed under the water, so a stack or an outcrop rises out of a shoal and not straight out of deep water
local function shoal(c: Vector3, radius: number, top: number)
	local terrain = workspace.Terrain
	for i = 1, 5 do
		local a = rng:NextNumber(0, 6.28)
		local d = if i == 1 then 0 else rng:NextNumber(0.3, 0.8) * radius
		local q = c + Vector3.new(math.cos(a) * d, 0, math.sin(a) * d)
		local r = radius * (if i == 1 then 0.75 else rng:NextNumber(0.35, 0.55))
		terrain:FillBall(
			Vector3.new(q.X, top - r * 0.85, q.Z),
			r,
			if i % 2 == 0 then Enum.Material.Sand else Enum.Material.Rock
		)
	end
end

local function waterAt(p: Vector3): boolean
	local hit = probe(p.X, p.Z)
	return hit == nil or hit.Material == Enum.Material.Water or hit.Position.Y < 0.5
end

-- sea stacks only stand where a shore ridge runs out into the lake: each is the end of a chain of smaller rocks and
-- shoals that leads back to the land, ringed with reeds and lilies; the open middle of the lake keeps only boats
local function lake()
	local causeway = Vector3.new(-0.4997, 0, -0.8662)
	local stacks, boats = 0, 0
	for _ = 1, 900 do
		if stacks >= 8 then
			break
		end
		local bearing = rng:NextNumber(0, 6.28)
		local out = Vector3.new(math.cos(bearing), 0, math.sin(bearing))
		if out:Dot(causeway) > 0.75 then
			continue
		end
		local edge = shore(bearing)
		if not edge then
			continue
		end
		local reach = rng:NextNumber(34, 70)
		local p = Vector3.new(edge.X, 0, edge.Z) - out * reach
		if (p - COVE).Magnitude < 330 or not waterAt(p) or not free(p, 26) or Streets.inBox(p, 30) then
			continue
		end
		local clear = true
		for _, d in { Vector3.new(22, 0, 0), Vector3.new(-22, 0, 0), Vector3.new(0, 0, 22), Vector3.new(0, 0, -22) } do
			if not waterAt(p + d) then
				clear = false
			end
		end
		if not clear then
			continue
		end
		stacks += 1
		claim(p, 30)
		shoal(p, 20, -1.2)
		local height = rng:NextNumber(12, 24)
		crag(
			Vector3.new(p.X, -8, p.Z),
			height,
			out,
			if stacks % 3 == 0 then "Tower" elseif stacks % 3 == 1 then "Pine" else "Sakura"
		)
		-- the chain back to the shore: shoals and stepping rocks of falling size
		local back = Vector3.new(edge.X, 0, edge.Z) - p
		local n = math.max(2, math.floor(back.Magnitude / 14))
		for i = 1, n - 1 do
			local q = p + back * (i / n) + Vector3.new(-out.Z, 0, out.X) * rng:NextNumber(-5, 5)
			shoal(q, rng:NextNumber(8, 12), -0.8)
			local k = rng:NextNumber(0.9, 1.6) * (1 - i / n * 0.4)
			put("Shore", rockName(), Vector3.new(q.X, rng:NextNumber(-3.5, -1.5), q.Z), rng:NextNumber(0, 6.28), k)
			claim(q, 6)
		end
		for _ = 1, rng:NextInteger(5, 9) do
			local a = rng:NextNumber(0, 6.28)
			local q = p + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(18, 30)
			if waterAt(q) and free(q, 3) then
				local roll = rng:NextNumber()
				put(
					"Shore",
					if roll < 0.55 then "Reeds" elseif roll < 0.85 then "Lilies" else rockName(),
					Vector3.new(q.X, if roll < 0.85 then 0 else -2.5, q.Z),
					rng:NextNumber(0, 6.28),
					rng:NextNumber(0.8, 1.4)
				)
				claim(q, 2.5)
			end
		end
	end
	for _ = 1, 700 do
		if boats >= 22 then
			break
		end
		local bearing, r = rng:NextNumber(0, 6.28), rng:NextNumber(260, 700)
		local out = Vector3.new(math.cos(bearing), 0, math.sin(bearing))
		local p = CENTRE + out * r
		if out:Dot(causeway) < 0.75 and (p - COVE).Magnitude > 200 and waterAt(p) and free(p, 26) then
			boats += 1
			claim(p, 26)
			put("Piers", "Skiff", Vector3.new(p.X, 0, p.Z), rng:NextNumber(0, 6.28), rng:NextNumber(0.9, 1.2))
		end
	end
	return stacks
end

-- the academy isle is a round of land: rock outcrops with pines break its rim, shoals and reeds soften its edge
local function isleRim()
	local top = probe(CENTRE.X, CENTRE.Z)
	local base = if top then top.Position else CENTRE
	local made = 0
	for i = 0, 11 do
		local bearing = i / 12 * 6.28 + rng:NextNumber(-0.18, 0.18)
		local out = Vector3.new(math.cos(bearing), 0, math.sin(bearing))
		if out:Dot(Vector3.new(-0.4997, 0, -0.8662)) > 0.9 then
			continue
		end
		local rim: Vector3? = nil
		for r = 120, 320, 4 do
			local q = CENTRE + out * r
			if waterAt(q) then
				rim = Vector3.new(q.X, 0, q.Z)
				break
			end
		end
		if not rim then
			continue
		end
		local edge = rim :: Vector3
		if i % 2 == 0 and not Streets.onStreet(edge - out * 8, 6) and not Streets.inBox(edge - out * 8, 6) then
			-- a promontory: shoal, a heap of boulders, a pine leaning over the water
			shoal(edge + out * 10, 16, 1.2)
			for k = 1, rng:NextInteger(3, 5) do
				local q = edge + out * rng:NextNumber(2, 16) + Vector3.new(-out.Z, 0, out.X) * rng:NextNumber(-10, 10)
				put(
					"Shore",
					rockName(),
					Vector3.new(q.X, rng:NextNumber(-4, -1), q.Z),
					rng:NextNumber(0, 6.28),
					rng:NextNumber(1.1, 2.0)
				)
			end
			local tip = edge + out * 6
			local ground = probe(tip.X, tip.Z)
			if ground and ground.Material ~= Enum.Material.Water and free(ground.Position, 4) then
				put(
					"Trees",
					if rng:NextNumber() < 0.6 then "MPineB" else "MPine",
					ground.Position - Vector3.new(0, 0.5, 0),
					face(-out),
					rng:NextNumber(0.7, 0.95)
				)
			end
			claim(edge + out * 8, 14)
			made += 1
		end
		for _ = 1, rng:NextInteger(4, 7) do
			local q = edge + out * rng:NextNumber(-2, 14) + Vector3.new(-out.Z, 0, out.X) * rng:NextNumber(-26, 26)
			if waterAt(q) and free(q, 2.5) then
				put(
					"Shore",
					if rng:NextNumber() < 0.65 then "Reeds" else "Lilies",
					Vector3.new(q.X, 0, q.Z),
					rng:NextNumber(0, 6.28),
					rng:NextNumber(0.8, 1.3)
				)
				claim(q, 2)
			end
		end
	end
	return made
end

-- houses whose back looks on the lake: a stone quay wall from the water to the house, the bank between cut back to
-- water, a moored boat now and then, so the lake side reads as a waterfront and not as a blank wall on a mud bank
local function lakeBacks()
	local terrain = workspace.Terrain
	local made = 0
	for i, h in Streets.houses do
		local f = Streets.footprint(h.name)
		local u = SCALE * h.k
		local centre = h.cf * (f.centre * u)
		local back = -h.out
		local right = h.cf.RightVector
		local edge = Vector3.new(centre.X, 0, centre.Z) + back * (h.half.Z + 0.4)
		local wetAt = nil
		for d = 3, 22, 3 do
			local q = edge + back * d
			if waterAt(q) then
				wetAt = d
				break
			end
		end
		if not wetAt then
			continue
		end
		local base = h.cf.Position.Y
		local width = h.half.X * 2 + 1
		local ok = true
		for _, sx in { -0.5, 0, 0.5 } do
			for _, d in { 2, wetAt } do
				local q = edge + right * width * sx + back * d
				if Streets.onStreet(q, 1) or Streets.inBox(q, 0.5) then
					ok = false
				end
			end
		end
		if not ok then
			continue
		end
		made += 1
		local wallAt = edge + back * 1.2
		local frame = CFrame.lookAt(wallAt, wallAt + back)
		terrain:FillBlock(
			frame * CFrame.new(0, 20, -(wetAt + 2) / 2),
			Vector3.new(width, 40, wetAt + 2),
			Enum.Material.Air
		)
		terrain:FillBlock(
			frame * CFrame.new(0, -3, -(wetAt + 2) / 2),
			Vector3.new(width, 6, wetAt + 2),
			Enum.Material.Water
		)
		terrain:FillBlock(
			frame * CFrame.new(0, -10, -(wetAt + 2) / 2),
			Vector3.new(width + 2, 8, wetAt + 4),
			Enum.Material.Rock
		)
		local h0 = base + 0.6 + 4
		local segs = math.max(1, math.ceil(width / 9.6))
		for k = 1, segs do
			local x = -width / 2 + (k - 0.5) * width / segs
			local q = wallAt + right * x
			put(
				"Walls",
				"WallB",
				Vector3.new(q.X, -4, q.Z),
				face(back),
				Vector3.new(width / segs / 19.2 * 1.04, h0 / 12.8, 1)
			)
		end
		if i % 3 == 0 then
			local q = wallAt + back * 6 + right * (width * 0.25)
			put("Piers", "Skiff", Vector3.new(q.X, 0, q.Z), face(right) + rng:NextNumber(-0.2, 0.2), 0.9)
			local post = wallAt + back * 1.2 - right * (width * 0.35)
			put(
				"Piers",
				if i % 2 == 0 then "PostLamp" else "PostBare",
				Vector3.new(post.X, -0.6, post.Z),
				face(back),
				1
			)
		end
		for _ = 1, 2 do
			local q = wallAt + back * rng:NextNumber(3, 6) + right * rng:NextNumber(-width / 2, width / 2)
			put(
				"Shore",
				if rng:NextNumber() < 0.6 then "Reeds" else "Lilies",
				Vector3.new(q.X, 0, q.Z),
				rng:NextNumber(0, 6.28),
				rng:NextNumber(0.7, 1.1)
			)
		end
		if made % 20 == 0 then
			task.wait()
		end
	end
	return made
end

-- loose dressing (rocks, trees, reeds) from this build or the harbour setting must never stand in a doorway or a room;
-- harbour pieces are moved aside into HomelandOld, never deleted
local LOOSE = { Cliffs = true, Shore = true, Trees = true, Greenery = true, Rocks = true, Mountain = true, Meadow = true, Crystals = true }
local function clearDoors(): number
	local moved = 0
	local backup = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local aside = backup:FindFirstChild("MoonHarbourDisplaced")
	if not aside then
		aside = Instance.new("Folder")
		aside.Name = "MoonHarbourDisplaced"
		aside.Parent = backup
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { workspace.Terrain }
	local function sweep(cf: CFrame, size: Vector3)
		for _, part in workspace:GetPartBoundsInBox(cf, size, params) do
			if not part.Parent then
				continue
			end
			local m = part:FindFirstAncestorOfClass("Model")
			local holder = if m then m.Parent else nil
			if
				m
				and holder
				and LOOSE[holder.Name]
				and (
					m:IsDescendantOf(root)
					or (workspace:FindFirstChild("MoonHarbour") and m:IsDescendantOf(workspace.MoonHarbour))
				)
			then
				moved += 1
				if m:IsDescendantOf(root) then
					m:Destroy()
				else
					m.Parent = aside
				end
			end
		end
	end
	for i, h in Streets.houses do
		local turn = CFrame.lookAt(h.door, h.door + h.out)
		sweep(CFrame.new(turn * Vector3.new(0, 3.9, -4.2)) * turn.Rotation, Vector3.new(6.4, 6.6, 8.4))
		local cf, size = h.model:GetBoundingBox()
		sweep(cf, Vector3.new(size.X - 1, math.min(size.Y, 14), size.Z - 1))
		if i % 40 == 0 then
			task.wait()
		end
	end
	return moved
end

-- one light per real fixture, and fewer of them: rooms get one short lamp, wall lanterns next to a street lamp and
-- every second crystal go emissive only, bridges keep one lamp, everything else keeps its own
local SPILL_RANGE = 15
local SPILL_BRIGHT = 1.15
local function lightBudget(): { [string]: number }
	local before, after = 0, 0
	local streetLamps: { Vector3 } = {}
	local lamps = root:FindFirstChild("Lamps")
	if lamps then
		for _, d in lamps:GetDescendants() do
			if d:IsA("PointLight") then
				local p = (d.Parent :: any).Position
				table.insert(streetLamps, p)
			end
		end
	end
	local function nearLamp(p: Vector3, r: number): boolean
		for _, q in streetLamps do
			if (q - p).Magnitude < r then
				return true
			end
		end
		return false
	end
	local function holderPos(l: PointLight): Vector3
		local par = l.Parent
		if par and par:IsA("Attachment") then
			return par.WorldPosition
		end
		return (par :: BasePart).Position
	end
	local function drop(l: PointLight)
		local par = l.Parent
		if par and par:IsA("Part") and par.Name == "Lamp" then
			par:Destroy()
		else
			l:Destroy()
		end
	end
	for _, folder in root:GetChildren() do
		local keepCrystal = true
		for _, m in folder:GetChildren() do
			local lights = {}
			for _, d in m:GetDescendants() do
				if d:IsA("PointLight") then
					table.insert(lights, d)
				end
			end
			before += #lights
			if folder.Name == "Houses" and m:IsA("Model") and not Buildings.has(m.Name) and m.Name ~= "Tower" then
				-- old-kit house: the door lantern is the most forward light; rooms keep only their lowest lamp
				local pivot = m:GetPivot()
				local door, room = nil, nil
				local dz, ry = math.huge, math.huge
				for _, l in lights do
					local lp = pivot:PointToObjectSpace(holderPos(l))
					if lp.Z < dz then
						door, dz = l, lp.Z
					end
				end
				for _, l in lights do
					local lp = pivot:PointToObjectSpace(holderPos(l))
					if l ~= door and lp.Y < ry then
						room, ry = l, lp.Y
					end
				end
				for _, l in lights do
					if l == door and not nearLamp(holderPos(l), 9) then
						l.Range, l.Brightness = 13, 1.1
					elseif l == room then
						l.Range, l.Brightness = 9, 0.9
					else
						drop(l)
					end
				end
			elseif folder.Name == "Houses" and Buildings.has(m.Name) then
				local rooms = 0
				for _, l in lights do
					if l:GetAttribute("Interior") then
						rooms += 1
						if rooms > 2 then
							drop(l)
						end
					elseif nearLamp(holderPos(l), 8) then
						drop(l)
					end
				end
			elseif folder.Name == "Lanterns" then
				for _, l in lights do
					if nearLamp(holderPos(l), 14) then
						drop(l)
					end
				end
			elseif folder.Name == "Crystals" then
				for _, l in lights do
					if not keepCrystal then
						drop(l)
					end
					keepCrystal = not keepCrystal
				end
			elseif folder.Name == "Bridges" then
				for k, l in lights do
					if k > 1 then
						drop(l)
					end
				end
			end
		end
	end
	-- the pier, stall and harbour post lamps came from kits at range 22 / 1.6, twice a street lamp's reach, and
	-- washed the boards and the neighbours' walls; they now throw a pool about a street lamp's size
	for _, f in { root:FindFirstChild("Piers") or false, root:FindFirstChild("Stalls") or false, workspace:FindFirstChild("MoonHarbour") or false } do
		if f then
			for _, d in f:GetDescendants() do
				if d:IsA("PointLight") and d.Range > SPILL_RANGE then
					d.Range = SPILL_RANGE
					d.Brightness = math.min(d.Brightness, SPILL_BRIGHT)
				end
			end
		end
	end
	for _, d in root:GetDescendants() do
		if d:IsA("PointLight") then
			after += 1
		end
	end
	return { before = before, after = after }
end

-- the harbour and the older enterable buildings stay as they are; streets and houses keep clear of them
local function reserveExisting()
	local harbour = workspace:FindFirstChild("MoonHarbour")
	if harbour then
		for _, m in (harbour:FindFirstChild("Buildings") :: Instance):GetChildren() do
			if m:IsA("Model") then
				local cf, size = m:GetBoundingBox()
				Streets.reserveBox(cf, size / 2 + Vector3.new(2, 0, 2))
			end
		end
	end
	for _, name in { "MoonmereVillage", "MoonmereDock" } do
		local f = workspace:FindFirstChild(name)
		if f then
			for _, m in f:GetChildren() do
				if m:IsA("Model") then
					local cf, size = m:GetBoundingBox()
					Streets.reserveBox(CFrame.new(cf.Position), size / 2 + Vector3.new(1.5, 0, 1.5))
				end
			end
		end
	end
	-- the older buildings' doors: the emporium and observatory face the lake, the pier house faces inland
	for _, d in
		if workspace:FindFirstChild("MoonmereVillage") then {
			{ Vector3.new(2000, 10, 3677), Vector3.new(0, 0, 1) },
			{ Vector3.new(2008, 10, 3673), Vector3.new(0, 0, 1) },
			{ Vector3.new(2058, 10, 3656), Vector3.new(0, 0, 1) },
			{ Vector3.new(2116, 10, 3627), Vector3.new(0, 0, -1) },
		} else {}
	do
		local doorAt, out = d[1], d[2]
		table.insert(
			Streets.zones,
			{ cf = CFrame.lookAt(doorAt, doorAt + out) * CFrame.new(0, 0, -3.8), half = Vector3.new(3, 0, 3.6) }
		)
	end
end

function MoonVibeBuild.build()
	VibeBuild.variants()
	kit = VibeBuild.loadKit()
	local backup = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local previous = workspace:FindFirstChild("MoonVibe")
	if previous then
		if
			previous:GetAttribute("StreetFirst")
			and not previous:GetAttribute("KyotoTypes")
			and not backup:FindFirstChild("MoonVibeV2")
		then
			previous.Name = "MoonVibeV2"
			previous.Parent = backup
		elseif previous:GetAttribute("StreetFirst") or backup:FindFirstChild("MoonVibeV1") then
			previous:Destroy()
		else
			previous.Name = "MoonVibeV1"
			previous.Parent = backup
		end
	end
	ground.FilterDescendantsInstances = { workspace.Terrain }
	rng = Random.new(2026)
	count = 0
	root = Instance.new("Folder")
	root.Name = "MoonVibe"
	root:SetAttribute("StreetFirst", true)
	root:SetAttribute("KyotoTypes", true)
	root.Parent = workspace
	Streets.begin({ root = root, put = put, rng = rng })
	Streets.resetGrid()
	Kyoto.begin({ root = root, put = put, group = Streets.group, piece = Streets.piece, streets = Streets })
	reserveExisting()
	turf()
	academyCrag()
	for _, v in VILLAGES do
		town(v)
	end
	academy()
	for _, st in Streets.streets do
		Streets.claim(st.samples[1].p, 1, "street")
	end
	Streets.frontage()
	for _, v in VILLAGES do
		Streets.greenery(v.centre, v.reach, math.floor(v.reach * 1.2))
	end
	local backs = lakeBacks()
	shoreline()
	groves(46)
	local stacks = lake()
	local rim = isleRim()
	slopes()
	local townBounds = {}
	for _, v in VILLAGES do
		table.insert(townBounds, v.bounds)
	end
	local mountain = Mountain.build({
		root = root,
		put = put,
		rng = rng,
		streets = Streets,
		centre = CENTRE,
		cove = COVE,
		bounds = townBounds,
	})
	for _, v in VILLAGES do
		local lo, hi = v.bounds[1], v.bounds[2]
		-- an earlier mountain pass mossed some town ground; towns keep plain turf under their paving
		local region = Region3.new(Vector3.new(lo.X, -24, lo.Z), Vector3.new(hi.X, 140, hi.Z)):ExpandToGrid(4)
		workspace.Terrain:ReplaceMaterial(region, 4, Enum.Material.LeafyGrass, Enum.Material.Grass)
		Streets.paint(Vector3.new(lo.X, -24, lo.Z), Vector3.new(hi.X, 140, hi.Z))
	end
	local houses = root:FindFirstChild("Houses")
	local rocks = root:FindFirstChild("Cliffs")
	if houses and rocks then
		VibeBuild.clearRooms(houses:GetChildren() :: any, rocks)
	end
	for _, name in { "Landmarks" } do
		local f = root:FindFirstChild(name)
		if f then
			for _, m in f:GetChildren() do
				(m :: Model).ModelStreamingMode = Enum.ModelStreamingMode.Persistent
			end
		end
	end
	local cleared = clearDoors()
	Kyoto.settle()
	-- groves, boulders, flower meadows and reed beds on the open lowland lawn
	require(script.Parent.MoonMeadow).run(root)
	-- the moon-blade stone by the mountain shrine and blades on two market stalls
	require(script.Parent.WeaponDress).moon(root)
	require(script.Parent.BlossomFill).run(root)
	local PropSettle = require(script.Parent.PropSettle) :: any
	PropSettle.run(root, PropSettle.MOON)
	-- open the dojo square, then Kyoto machiya shells and interiors over the kit houses and bamboo screens on their fronts
	require(script.Parent.MoonDojoSquare).ease(root)
	local machiya = require(script.Parent.MoonMachiya).build({ root = root })
	local fronts = require(script.Parent.MoonFronts).build({ root = root })
	-- street props (pots, benches, buckets, casks, basins, shrines, tea stalls) where they fit after the screens
	local props = require(script.Parent.MoonProps).build({ root = root })
	-- gravel drip strips along the machiya plinths and stone footings under props on sloping ground
	local ground = require(script.Parent.MoonGround).build({ root = root })
	-- terrain under the enterable rooms cut below the boards, after the machiya floors exist
	local rooms = require(script.Parent.MoonGround).rooms({ root = root })
	local light = lightBudget()
	local out = table.clone(Streets.stats)
	out.lakeBacks, out.stacks, out.rim, out.mountain, out.lights = backs, stacks, rim, mountain, light
	out.machiya, out.fronts, out.props = machiya, fronts, props
	out.ground = ground
	out.rooms = rooms
	out.buildings = Buildings.stats
	out.cleared = cleared
	return out
end

-- the street buildings of the current town go to HomelandOld.MoonTownV<n>; towers on the lake crags stay
local TOWN_FOLDERS = { "Shopfronts", "Lanterns", "Props", "Training", "Kyoto", "Torii" }
local function backupTown(store: Instance): (string, { [string]: number })
	local keep = Instance.new("Folder")
	if root:GetAttribute("KyotoRetown") then
		-- an earlier Kyoto retown is kept once as MoonTownKyotoPrev; the street-first original stays in MoonTownV3
		local prev = store:FindFirstChild("MoonTownKyotoPrev")
		if prev then
			prev:Destroy()
		end
		keep.Name = "MoonTownKyotoPrev"
	else
		local n = 3
		while store:FindFirstChild("MoonTownV" .. n) do
			n += 1
		end
		keep.Name = "MoonTownV" .. n
	end
	local counts: { [string]: number } = {}
	local houses = root:FindFirstChild("Houses")
	if houses then
		local f = Instance.new("Folder")
		f.Name = "Houses"
		local moved = 0
		for _, m in houses:GetChildren() do
			if m:GetAttribute("Street") or m:GetAttribute("Block") then
				m.Parent = f
				moved += 1
			end
		end
		f.Parent = keep
		counts.Houses = moved
	end
	local marks = root:FindFirstChild("Landmarks")
	if marks then
		local f = Instance.new("Folder")
		f.Name = "Landmarks"
		local moved = 0
		for _, m in marks:GetChildren() do
			if m:GetAttribute("Block") then
				m.Parent = f
				moved += 1
			end
		end
		f.Parent = keep
		counts.Landmarks = moved
	end
	for _, name in TOWN_FOLDERS do
		local f = root:FindFirstChild(name)
		if f then
			counts[name] = #f:GetChildren()
			f.Parent = keep
		end
	end
	-- walls, lamps and trees a previous Kyoto rebuild added carry a Block or Kyoto mark
	for _, name in { "Walls", "Lamps", "Trees", "Stairs", "Greenery" } do
		local f = root:FindFirstChild(name)
		if f then
			local g = Instance.new("Folder")
			g.Name = name
			local moved = 0
			for _, m in f:GetChildren() do
				if m:GetAttribute("Block") or m:GetAttribute("Kyoto") then
					m.Parent = g
					moved += 1
				end
			end
			if moved > 0 then
				g.Parent = keep
				counts[name] = moved
			end
		end
	end
	local posts = root:FindFirstChild("TrainerPosts")
	if posts then
		counts.TrainerPosts = #posts:GetChildren()
		posts.Parent = keep
	end
	keep.Parent = store
	return keep.Name, counts
end

-- every existing street piece is a keep-out for the new buildings and their doorways
local function reserveTown()
	local n = 0
	for _, name in { "Bridges", "Walls", "Stalls", "Landmarks", "Lamps", "Canals", "Stairs", "Lanterns" } do
		local f = root:FindFirstChild(name)
		if not f then
			continue
		end
		for _, m in f:GetChildren() do
			if m:IsA("Model") then
				local cf, size = m:GetBoundingBox()
				local yaw = select(2, cf:ToOrientation())
				local half = size / 2
				if name == "Lamps" or name == "Lanterns" then
					half = Vector3.new(0.9, 0, 0.9)
				elseif name == "Canals" or name == "Stairs" then
					continue
				end
				table.insert(Streets.boxes, { cf = CFrame.new(cf.Position.X, 0, cf.Position.Z) * CFrame.Angles(0, yaw, 0), half = Vector3.new(half.X, 0, half.Z) })
				n += 1
			end
		end
	end
	return n
end

-- street lamps of the old town that now stand in a new doorway slide along the kerb, or are put aside if no spot is free
local function relampDoors(store: Instance): { [string]: number }
	local aside = store:FindFirstChild("MoonLampsDisplaced") or Instance.new("Folder")
	aside.Name = "MoonLampsDisplaced"
	aside.Parent = store
	local moved, parked = 0, 0
	local lamps = root:FindFirstChild("Lamps")
	for _, m in if lamps then lamps:GetChildren() else {} do
		if not m:IsA("Model") then
			continue
		end
		local pv = m:GetPivot()
		if not Streets.inZone(pv.Position, 1.4) then
			continue
		end
		local done = false
		for _, d in { 3, -3, 5, -5, 7, -7, 9, -9 } do
			local q = pv.Position + pv.RightVector * d
			if not Streets.inZone(q, 1.6) and not Streets.inBox(q, 0.8) then
				local hit = probe(q.X, q.Z)
				if hit and math.abs(hit.Position.Y - pv.Position.Y) < 1.5 and hit.Material ~= Enum.Material.Water then
					m:PivotTo(pv + pv.RightVector * d + Vector3.new(0, hit.Position.Y - pv.Position.Y, 0))
					moved += 1
					done = true
					break
				end
			end
		end
		if not done then
			m:SetAttribute("DisplacedFrom", pv.Position)
			m.Parent = aside
			parked += 1
		end
	end
	return { moved = moved, parked = parked }
end

-- the last doorways still blocked: a house standing in another's doorway is put aside, and a house whose doorway runs
-- into a stair, a wall or a bank is put aside itself. A block goes aside whole, never split up.
local function freeDoors(store: Instance): number
	local old = store:FindFirstChild("MoonDoorBlockers")
	if old then
		old:Destroy()
	end
	local aside = Instance.new("Folder")
	aside.Name = "MoonDoorBlockers"
	aside.Parent = store
	local houses = root:FindFirstChild("Houses") :: Instance
	local parked: { [Instance]: boolean } = {}
	local function park(m: Instance)
		local block = m:GetAttribute("Block")
		if block == nil then
			parked[m] = true
			return
		end
		for _, other in houses:GetChildren() do
			if other:GetAttribute("Block") == block then
				parked[other] = true
			end
		end
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	for _, h in Streets.houses do
		if parked[h.model] then
			continue
		end
		local turn = CFrame.lookAt(h.door, h.door + h.out)
		local skip: { Instance } = { h.model, workspace.Terrain }
		for _, e in h.extras do
			table.insert(skip, e)
		end
		params.FilterDescendantsInstances = skip
		local hits = workspace:GetPartBoundsInBox(CFrame.new(turn * Vector3.new(0, 3.9, -3.9)) * turn.Rotation, Vector3.new(5.6, 6.6, 7.0), params)
		local victim: Instance? = nil
		for _, part in hits do
			if not (part.CanCollide or part.Transparency < 1) then
				continue
			end
			local m: Instance? = part:FindFirstAncestorOfClass("Model")
			while m and m.Parent and m.Parent:IsA("Model") do
				m = m.Parent
			end
			victim = if m and m.Parent == houses and m:GetAttribute("Street") then m else h.model
			break
		end
		if not victim then
			for i = -1, 1 do
				for j = 1, 3 do
					local q = turn * Vector3.new(i * 2.4, 0, -j * 2.2)
					local hit = workspace:Raycast(Vector3.new(q.X, h.door.Y + 9, q.Z), Vector3.new(0, -30, 0), rays)
					if hit and (hit.Position.Y - h.door.Y > 1.1 or hit.Position.Y - h.door.Y < -2.2 or hit.Material == Enum.Material.Water) then
						victim = h.model
					end
				end
			end
		end
		if victim then
			park(victim)
		end
	end
	local n = 0
	for m in parked do
		m.Parent = aside
		n += 1
	end
	for i = #Streets.houses, 1, -1 do
		if parked[Streets.houses[i].model] then
			table.remove(Streets.houses, i)
		end
	end
	return n
end

-- rebuilds only the town's buildings on the streets already shaped: the old buildings are backed up first, new
-- streets and squares (landing walk, torii stair, training grounds, temple) are shaped, the rest of the ground,
-- the lake, mountain, meadow, harbour and flora are left as they are
function MoonVibeBuild.retown(): { [string]: any }
	VibeBuild.variants()
	kit = VibeBuild.loadKit()
	root = workspace:FindFirstChild("MoonVibe") :: Folder
	assert(root, "no MoonVibe")
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Folder
	local backupName, counts = backupTown(store)
	root:SetAttribute("KyotoRetown", true)
	ground.FilterDescendantsInstances = { workspace.Terrain }
	rng = Random.new(2031)
	count = 0
	Streets.begin({ root = root, put = put, rng = rng })
	Streets.adopt()
	Streets.resetGrid()
	Kyoto.begin({ root = root, put = put, group = Streets.group, piece = Streets.piece, streets = Streets })
	reserveExisting()
	local reserved = reserveTown()
	local before: { [Instance]: boolean } = {}
	for _, name in { "Walls", "Lamps", "Trees", "Stairs", "Greenery" } do
		local f = root:FindFirstChild(name)
		if f then
			for _, m in f:GetChildren() do
				before[m] = true
			end
		end
	end
	for _, v in VILLAGES do
		town(v, true)
	end
	local backRows = 0
	for _, v in VILLAGES do
		if v.name ~= "AcademyIsle" then
			backRows += Streets.infill(v.bounds[1], v.bounds[2], v.name, "homes")
		end
	end
	-- whatever this rebuild added to the shared folders is marked, so the next rebuild backs it up with the town
	for _, name in { "Walls", "Lamps", "Trees", "Stairs", "Greenery" } do
		local f = root:FindFirstChild(name)
		if f then
			for _, m in f:GetChildren() do
				if not before[m] then
					m:SetAttribute("Kyoto", true)
				end
			end
		end
	end
	for _, st in Streets.streets do
		Streets.claim(st.samples[1].p, 1, "street")
	end
	local relamped = relampDoors(store)
	Streets.frontage()
	local dressed = Streets.dress()
	for _, v in VILLAGES do
		local lo, hi = v.bounds[1], v.bounds[2]
		Streets.paint(Vector3.new(lo.X, -24, lo.Z), Vector3.new(hi.X, 140, hi.Z))
	end
	local houses = root:FindFirstChild("Houses")
	local rocks = root:FindFirstChild("Cliffs")
	if houses and rocks then
		VibeBuild.clearRooms(houses:GetChildren() :: any, rocks)
	end
	local cleared = clearDoors()
	local freed = freeDoors(store)
	local settled = Kyoto.settle()
	require(script.Parent.BlossomFill).run(root)
	local PropSettle = require(script.Parent.PropSettle) :: any
	PropSettle.run(root, PropSettle.MOON)
	require(script.Parent.MoonDojoSquare).ease(root)
	local machiya = require(script.Parent.MoonMachiya).build({ root = root })
	local fronts = require(script.Parent.MoonFronts).build({ root = root })
	-- street props (pots, benches, buckets, casks, basins, shrines, tea stalls) where they fit after the screens
	local props = require(script.Parent.MoonProps).build({ root = root })
	-- gravel drip strips along the machiya plinths and stone footings under props on sloping ground
	local ground = require(script.Parent.MoonGround).build({ root = root })
	-- terrain under the enterable rooms cut below the boards, after the machiya floors exist
	local rooms = require(script.Parent.MoonGround).rooms({ root = root })
	local light = lightBudget()
	local out = table.clone(Streets.stats)
	out.machiya, out.fronts, out.props = machiya, fronts, props
	out.ground = ground
	out.rooms = rooms
	out.backup, out.backedUp, out.reserved, out.cleared, out.settled = backupName, counts, reserved, cleared, settled
	out.posts = #Kyoto.posts
	out.relamped = relamped
	out.freed = freed
	out.backRows = backRows
	out.dressed = dressed
	out.lights = light
	return out
end

-- adds the switchback path up to the mountain shrine to the current build, without rebuilding the town
function MoonVibeBuild.shrinePath(): { [string]: any }
	VibeBuild.variants()
	kit = VibeBuild.loadKit()
	root = workspace:FindFirstChild("MoonVibe") :: Folder
	assert(root, "no MoonVibe")
	ground.FilterDescendantsInstances = { workspace.Terrain }
	rng = Random.new(2027)
	local mountain = root:FindFirstChild("Mountain") :: Folder
	local gate = mountain:FindFirstChild("MGate") :: Model
	assert(gate, "no shrine gate")
	local before = {}
	for _, f in root:GetChildren() do
		before[f] = true
	end
	Streets.begin({ root = root, put = put, rng = rng })
	Streets.resetGrid()
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Folder
	local displaced = store:FindFirstChild("MoonShrinePathDisplaced") or Instance.new("Folder")
	displaced.Name = "MoonShrinePathDisplaced"
	displaced.Parent = store
	local dressing = { mountain }
	for _, name in { "Trees", "Greenery", "Cliffs" } do
		local f = root:FindFirstChild(name)
		if f then
			table.insert(dressing, f)
		end
	end
	local out = Mountain.shrinePath({ streets = Streets, gate = gate, displaced = displaced, dressing = dressing })
	-- the street engine made fresh folders; fold them into the build's own
	for _, f in root:GetChildren() do
		if not before[f] then
			local home = nil
			for old in before do
				if old.Name == f.Name then
					home = old
				end
			end
			if home then
				for _, c in f:GetChildren() do
					c.Parent = home
				end
				f:Destroy()
			end
		end
	end
	out.street = nil
	return out
end

-- re-lays the shrine path's centreline on the current build (no terrain or pieces), clears the corridor and stores the
-- line on the gate so walk tests can follow it
function MoonVibeBuild.shrineLine(): { [string]: any }
	root = workspace:FindFirstChild("MoonVibe") :: Folder
	rng = Random.new(2027)
	local mountain = root:FindFirstChild("Mountain") :: Folder
	local gate = mountain:FindFirstChild("MGate") :: Model
	Streets.begin({ root = root, put = put, rng = rng })
	Streets.resetGrid()
	local pts = Mountain.shrinePoints(gate)
	local st = Streets.lay({ name = "ShrinePath", pts = pts, width = 8, lamps = 22, reach = { [1] = 2, [-1] = 2 } })
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Folder
	local displaced = store:FindFirstChild("MoonShrinePathDisplaced") or Instance.new("Folder")
	displaced.Name = "MoonShrinePathDisplaced"
	displaced.Parent = store
	local dressing = { mountain }
	for _, name in { "Trees", "Greenery", "Cliffs" } do
		local f = root:FindFirstChild(name)
		if f then
			table.insert(dressing, f)
		end
	end
	local cove = workspace:FindFirstChild("MoonHarbour")
	local setting = cove and cove:FindFirstChild("Setting")
	local coveTrees = setting and setting:FindFirstChild("Trees")
	if coveTrees then
		table.insert(dressing, coveTrees)
	end
	local moved = Mountain.clearCorridor(st, Streets, dressing, displaced)
	st.minY = pts[#pts].Y + 1.5
	local pruned = Mountain.pruneEdges(st, Streets, { root:FindFirstChild("Walls") :: Instance, root:FindFirstChild("Lamps") :: Instance }, displaced)
	local line = {}
	for i = 1, #st.samples, 4 do
		local sm = st.samples[i]
		table.insert(line, string.format("%.1f,%.1f,%.1f", sm.p.X, Streets.yAt(st, sm.s), sm.p.Z))
	end
	local pathLine = gate:FindFirstChild("PathLine") or Instance.new("StringValue")
	pathLine.Name = "PathLine";
	(pathLine :: StringValue).Value = table.concat(line, ";")
	pathLine.Parent = gate
	gate:SetAttribute("PathLine", nil)
	return { moved = moved, pruned = pruned, points = #line, length = st.length }
end

MoonVibeBuild.Villages = VILLAGES
MoonVibeBuild.Streets = Streets

return MoonVibeBuild
