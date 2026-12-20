--!strict
-- Studio-only: furnishes Aster's flagged civic squares, which stood empty.
--   Market Square: four stalls, each its own design (produce, cloth, potions for the mage trade, blades for the sword
--   trade), round a well, with crate and barrel clusters (AsterMarketKit, art/aster_market.py).
--   Cathedral Forecourt, Well Court, Guild Yard and Castle Forecourt: a crossed-swords fountain, the market's well,
--   crystal lamps, benches and planters (AsterSquaresKit, art/aster_squares.py).
-- Every aisle a street or door feeds stays open. Rerun safe: it rebuilds workspace.AsterSquares.
local ServerStorage = game:GetService("ServerStorage")

local MarketData = require(script.Parent.MarketData) :: any

local AsterSquares = {}

local MARKET_KIT_ID = 125914782000192
local SQUARES_KIT_ID = 73617961223134
local TEAL = Color3.fromHex("4DAFB5")

-- pieces a player walks against or onto get the precise shape; small loose props a hull
local PRECISE = {
	Stall_Produce = true,
	Stall_Cloth = true,
	Stall_Potions = true,
	Stall_Blades = true,
	Market_Well = true,
	Square_Fountain = true,
	Square_Bench = true,
	Square_Planter = true,
}

-- the cathedral forecourt is twice the size the fountain was drawn for
local SCALE: { [string]: number } = { Square_Fountain = 1.6, Square_Fountain_Glow = 1.6 }
local WATER = { Square_Fountain_Glow = true, Market_Well_Glow = true }

type Place = { name: string, x: number, z: number, yaw: number?, face: { number }? }

local function p(name: string, x: number, z: number, yaw: number?): Place
	return { name = name, x = x, z = z, yaw = yaw }
end

-- a piece turned so its front looks at a point
local function f(name: string, x: number, z: number, tx: number, tz: number): Place
	return { name = name, x = x, z = z, face = { tx, tz } }
end

local SQUARES: { [string]: { Place } } = {
	MarketSquare = (function(): { Place }
		local c = { -420, -22 }
		local designs = { "Stall_Produce", "Stall_Potions", "Stall_Cloth", "Stall_Blades" }
		local list: { Place } = { p("Market_Well", c[1], c[2], 0) }
		-- an inner ring of six round the well, facing it; the east-west aisle Harbour Road feeds stays clear
		for k = 0, 5 do
			local ang = math.rad(30 + k * 60)
			local x, z = c[1] + math.cos(ang) * 21, c[2] + math.sin(ang) * 21
			table.insert(list, f(designs[k % 4 + 1], x, z, c[1], c[2]))
		end
		-- outer rows on the north and south edges face the ring; the north doors' approaches and the south gap stay open
		for k, x in { -476, -461, -384, -367 } do
			table.insert(list, p(designs[(k + 1) % 4 + 1], x, 15, 0))
			table.insert(list, p(designs[(k + 2) % 4 + 1], x + 2, -59, math.pi))
		end
		for _, q in
			{
				{ "Market_Crates_1", -484, 13, 0.4 },
				{ "Market_Barrels_1", -359, 15, -0.3 },
				{ "Market_Crates_2", -358, -60, 2.6 },
				{ "Market_Barrels_1", -484, -61, 1.9 },
				{ "Market_Crates_2", -430, -2, 1.1 },
				{ "Market_Crates_1", -409, -43, 3.6 },
				{ "Market_Barrels_1", -454, -42, 0.8 },
				{ "Market_Crates_2", -388, -1, 2.2 },
			}
		do
			table.insert(list, p(q[1] :: string, q[2] :: number, q[3] :: number, q[4] :: number))
		end
		table.insert(list, f("Square_Lamp", -450, -31, c[1], c[2]))
		table.insert(list, f("Square_Lamp", -390, -13, c[1], c[2]))
		return list
	end)(),
	CathedralForecourt = {
		p("Square_Fountain", -3, -262, 0),
		f("Square_Bench", -21, -244, -3, -262),
		f("Square_Bench", 15, -244, -3, -262),
		f("Square_Bench", -21, -280, -3, -262),
		f("Square_Bench", 15, -280, -3, -262),
		p("Square_Lamp", -35, -222, 0),
		p("Square_Lamp", 29, -222, 0),
		p("Square_Lamp", -35, -302, math.pi),
		p("Square_Lamp", 29, -302, math.pi),
		p("Square_Planter", -40, -262, 0),
		p("Square_Planter", 34, -262, 0),
	},
	WellCourt = {
		p("Market_Well", -372, 303, 0.4),
		f("Square_Bench", -394, 292, -372, 303),
		f("Square_Bench", -350, 292, -372, 303),
		p("Square_Lamp", -398, 284, 0),
		p("Square_Lamp", -346, 284, 0),
		p("Square_Planter", -400, 322, 0),
		p("Square_Planter", -344, 322, 0),
	},
	GuildYard = {
		p("Square_Bench", -70, -5, math.pi),
		p("Square_Bench", -10, -5, math.pi),
		p("Square_Lamp", -56, -5, 0),
		p("Square_Lamp", -24, -5, 0),
		p("Square_Planter", -79, 8, 0),
		p("Square_Planter", -1, 8, 0),
	},
	HarbourQuay = {
		p("Market_Crates_1", -931, 125, 0.3),
		p("Market_Barrels_1", -938, 128, 2.1),
		p("Market_Crates_2", -894, 125, 1.4),
		p("Market_Barrels_1", -887, 129, -0.6),
		p("Square_Lamp", -941, 152, 0),
		p("Square_Lamp", -883, 152, 0),
	},
	BarracksYard = {
		p("Square_Lamp", 745, -205, math.pi),
		p("Square_Lamp", 835, -205, math.pi),
		p("Square_Lamp", 745, -167, 0),
		p("Square_Lamp", 835, -167, 0),
	},
	CastleForecourt = {
		f("Square_Lamp", 758, -40, 771, -28),
		f("Square_Lamp", 758, -16, 771, -28),
		f("Square_Lamp", 728, -56, 742, -25),
		f("Square_Lamp", 728, 6, 742, -25),
		p("Square_Planter", 762, -58, 0),
		p("Square_Planter", 762, 2, 0),
	},
}

local groundRay = RaycastParams.new()

local function kitFor(name: string): (Instance, any)
	local market = string.sub(name, 1, 7) == "Market_" or string.sub(name, 1, 6) == "Stall_"
	local kitName = if market then "AsterMarketKit" else "AsterSquaresKit"
	local k = ServerStorage:FindFirstChild(kitName)
	assert(
		k,
		"insert asset " .. (if market then MARKET_KIT_ID else SQUARES_KIT_ID) .. " into ServerStorage as " .. kitName
	)
	return k, if market then MarketData else require(script.Parent:FindFirstChild("SquaresData") :: ModuleScript) :: any
end

-- the lowest ground under the footprint, so a sloping square never leaves a corner hanging
local function base(x: number, z: number, size: Vector3, yaw: number): number
	local c, s = math.cos(yaw), math.sin(yaw)
	local h = math.huge
	for _, o in { { 0, 0 }, { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
		local lx, lz = o[1] * size.X * 0.45, o[2] * size.Z * 0.45
		local px, pz = x + lx * c + lz * s, z - lx * s + lz * c
		local r = workspace:Raycast(Vector3.new(px, 520, pz), Vector3.new(0, -600, 0), groundRay)
		if r then
			h = math.min(h, r.Position.Y)
		end
	end
	assert(h < math.huge, "no ground under " .. x .. "," .. z)
	return h - 0.05
end

local function piece(name: string, parent: Instance, at: CFrame): BasePart?
	local k, data = kitFor(name)
	local src = k:FindFirstChild(name, true) :: MeshPart?
	if not src then
		return nil
	end
	local part = src:Clone()
	for _, d in part:GetChildren() do
		d:Destroy()
	end
	part.Anchored = true
	part.CanTouch = false
	local sc = SCALE[name] or 1
	part.Size = src.Size * sc
	part.CFrame = at * CFrame.new((data[name] :: Vector3) * sc)
	if string.sub(name, -5) == "_Glow" then
		part.TextureID = ""
		part.Color = TEAL
		part.CanCollide = false
		part.CanQuery = false
		part.CastShadow = false
		-- fountain and well basins are water: flat Neon read as a lit plate, glass reads as a lit pool
		if WATER[name] then
			part.Material = Enum.Material.Glass
			part.Transparency = 0.3
			part.Reflectance = 0.15
		else
			part.Material = Enum.Material.Neon
		end
	elseif PRECISE[name] then
		part.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
	else
		part.CollisionFidelity = Enum.CollisionFidelity.Hull
	end
	part.Parent = parent
	return part
end

-- a bench gets a seat players can sit on, at its seat height
local function seat(m: Model, at: CFrame)
	local s = Instance.new("Seat")
	s.Name = "Seat"
	s.Anchored = true
	s.CanTouch = false
	s.Transparency = 1
	s.Size = Vector3.new(5.6, 0.4, 1.6)
	s.CFrame = at * CFrame.new(0, 1.8, 0)
	s.Parent = m
end

function AsterSquares.build(): number
	local inc: { Instance } = { workspace.Terrain }
	-- the laid stone stands up to a stud proud of the foundation floor, so pieces rest on the paving, not in it
	for _, n in { "AsterIsle", "AsterFoundation", "AsterPaving", "AsterDenseGround", "AsterPlaza" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(inc, m)
		end
	end
	groundRay.FilterType = Enum.RaycastFilterType.Include
	groundRay.FilterDescendantsInstances = inc

	local old = workspace:FindFirstChild("AsterSquares")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Model")
	root.Name = "AsterSquares"
	local onlyMarket = not ServerStorage:FindFirstChild("AsterSquaresKit")
	for square, places in SQUARES do
		local folder = Instance.new("Model")
		folder.Name = square
		local count: { [string]: number } = {}
		for _, pl in places do
			if onlyMarket and string.sub(pl.name, 1, 7) == "Square_" then
				continue
			end
			local k = kitFor(pl.name)
			local src = k:FindFirstChild(pl.name, true) :: MeshPart?
			assert(src, "kit piece missing: " .. pl.name)
			local yaw = pl.yaw or 0
			if pl.face then
				local dx, dz = pl.face[1] - pl.x, pl.face[2] - pl.z
				yaw = math.atan2(-dx, -dz)
			end
			count[pl.name] = (count[pl.name] or 0) + 1
			local m = Instance.new("Model")
			m.Name = pl.name .. "_" .. count[pl.name]
			local at = CFrame.new(pl.x, base(pl.x, pl.z, src.Size, yaw), pl.z) * CFrame.Angles(0, yaw, 0)
			piece(pl.name, m, at)
			piece(pl.name .. "_Glow", m, at)
			if pl.name == "Square_Bench" then
				seat(m, at)
			end
			m.Parent = folder
		end
		folder.Parent = root
		task.wait()
	end
	root.Parent = workspace
	local parts = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		end
	end
	return parts
end

return AsterSquares
