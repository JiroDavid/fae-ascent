--!strict
-- Moonmere in the dockside sample's style, laid out street first like old Kyoto: streets and stair roads are shaped
-- into the shore slopes, houses front onto them with a clear doorway, then lamps, walls and greenery fill the rest.
-- Run from Studio, not at game start: require(MoonVibeBuild).build()
local ServerStorage = game:GetService("ServerStorage")

local VibeBuild = require(script.Parent.VibeBuild) :: any
local Streets = require(script.Parent.MoonStreets) :: any

local MoonVibeBuild = {}

local CENTRE = Vector3.new(2358, 0, 4418)
local SCALE = 1.6
local ROOFS = { Color3.fromRGB(104, 92, 176), Color3.fromRGB(70, 104, 170), Color3.fromRGB(132, 84, 160) }
local LAMP = Color3.fromRGB(150, 196, 255)
local GLASS = Color3.fromRGB(128, 180, 255)
local BLOSSOM = Color3.fromRGB(186, 170, 255)
local NAN = 0 / 0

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

local function put(where: string, name: string, pos: Vector3, yaw: number, size: any?): Model
	local k: Vector3 = if typeof(size) == "Vector3" then size elseif typeof(size) == "number" then Vector3.one * size else Vector3.one
	local model = VibeBuild.piece(kit, name, CFrame.new(pos) * CFrame.Angles(0, yaw, 0), k, SCALE)
	tint(model, ROOFS[rng:NextInteger(1, #ROOFS)])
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

local VILLAGES = {
	{
		name = "LanternHill",
		start = Vector3.new(2345, 11, 5300),
		centre = Vector3.new(2330, 0, 5330),
		reach = 230,
		streets = {
			{ name = "CanalRow", width = 28, canal = 9.6, houses = { 1, -1 }, mix = "shops", shops = 0.5, lamps = 30,
				pts = { P(1995, 5232, 10.5), P(2060, 5240, 10.5), P(2130, 5249, 10.5), P(2200, 5259, 10.5), P(2264, 5272, 10.5) } },
			{ name = "ShoreLane", width = 14, houses = { 1, -1 }, mix = "shops", shops = 0.45, lamps = 26,
				pts = { P(2250, 5268, 10.5), P(2300, 5284, 10.5), P(2345, 5300, 10.8), P(2400, 5295, 10.8), P(2460, 5282, 10.5), P(2520, 5274, 10.5), P(2578, 5270, 10.5) } },
			{ name = "MoonSteps", width = 15, houses = { 1, -1 }, mix = "homes", shops = 0.35, lamps = 22,
				pts = { P(2345, 5316, 10.8), P(2332, 5350, 15.3), P(2318, 5386, 21.3), P(2318, 5412, 30) } },
			{ name = "RavineSteps", width = 14, houses = { 1, -1 }, mix = "homes", shops = 0.2, lamps = 22,
				pts = { P(2425, 5292, 10.8), P(2416, 5326, 22.3), P(2401, 5362, 32), P(2386, 5404, 35) } },
			{ name = "MiddleStreet", width = 14, houses = { 1, -1 }, mix = "tall", shops = 0.35, lamps = 26,
				pts = { P(2230, 5386, 28), P(2270, 5396, 29), P(2318, 5412, 30), P(2386, 5404, 35), P(2416, 5428, 38), P(2428, 5450, 40.5) } },
			{ name = "ShrineStair", width = 14, houses = {}, lamps = 30,
				pts = { P(2318, 5412, 30), P(2310, 5435, 41), P(2302, 5462, 52) } },
		},
		plazas = {
			{ c = Vector3.new(2345, 10.8, 5300), r = 22, piece = "MWell", yaw = 0.3, stalls = 3 },
			{ c = Vector3.new(2300, 52, 5476), r = 15, piece = "MShrine", yaw = face(Vector3.new(0.05, 0, -1)), stalls = 0 },
		},
		piers = { { street = "CanalRow", at = 0.25, side = -1 }, { street = "CanalRow", at = 0.7, side = -1 } },
	},
	{
		name = "WillowCanal",
		start = Vector3.new(1545, 11, 4478),
		centre = Vector3.new(1540, 0, 4480),
		reach = 290,
		streets = {
			{ name = "LakeWalk", width = 12, houses = { 1 }, mix = "shops", shops = 0.4, lamps = 24,
				pts = { P(1612, 4212, 10.5), P(1560, 4282, 10.5), P(1556, 4352, 10.5), P(1606, 4408, 10.5), P(1646, 4470, 10.5), P(1654, 4560, 10.5), P(1653, 4660, 10.5), P(1690, 4760, 10.5) } },
			{ name = "CanalStreet", width = 28, canal = 9.6, houses = { 1, -1 }, mix = "shops", shops = 0.5, lamps = 30,
				pts = { P(1468, 4250, 10.5), P(1474, 4340, 10.5), P(1500, 4428, 10.5), P(1556, 4500, 10.5), P(1584, 4590, 10.5), P(1586, 4688, 10.5) } },
			{ name = "InnerLane", width = 11, houses = { 1, -1 }, mix = "homes", shops = 0.15, lamps = 26,
				pts = { P(1402, 4300), P(1410, 4400), P(1452, 4500), P(1490, 4600), P(1500, 4710) } },
			{ name = "BridgeStreet", width = 12, houses = { 1, -1 }, mix = "shops", shops = 0.5, lamps = 24,
				pts = { P(1432, 4470), P(1490, 4474, 10.5), P(1545, 4478, 10.5), P(1600, 4482, 10.5), P(1647, 4478, 10.5) } },
			{ name = "FerryLane", width = 10, houses = {}, lamps = 30,
				pts = { P(1474, 4302, 10.5), P(1512, 4300, 10.5), P(1550, 4304, 10.5) } },
			{ name = "SouthLane", width = 11, houses = { 1, -1 }, mix = "homes", shops = 0.2, lamps = 26,
				pts = { P(1492, 4624), P(1540, 4630, 10.5), P(1585, 4628, 10.5), P(1652, 4622, 10.5) } },
		},
		plazas = {
			{ c = Vector3.new(1545, 10.5, 4478), r = 24, piece = "MWillow", yaw = 0.5, stalls = 3 },
			{ c = Vector3.new(1468, 10.5, 4244), r = 15, piece = "MWell", yaw = 1.1, stalls = 1 },
		},
		piers = { { street = "LakeWalk", at = 0.12, side = -1 }, { street = "LakeWalk", at = 0.55, side = -1 }, { street = "LakeWalk", at = 0.85, side = -1 } },
	},
	{
		name = "CausewayGate",
		start = Vector3.new(1956, 10, 3694),
		centre = Vector3.new(1960, 0, 3640),
		reach = 200,
		streets = {
			{ name = "GateLanding", width = 13, houses = {}, lamps = 40,
				pts = { P(1980, 3718, 4.6), P(1966, 3704, 10) } },
			{ name = "CausewayStreet", width = 14, houses = { 1, -1 }, mix = "shops", shops = 0.5, lamps = 24,
				pts = { P(1950, 3684, 10), P(1915, 3645), P(1878, 3606), P(1835, 3572), P(1790, 3546) } },
			{ name = "MoonQuay", width = 12, houses = {}, lamps = 22,
				pts = { P(1972, 3694, 10), P(2002, 3692, 10), P(2040, 3678, 10), P(2084, 3668, 10) } },
			{ name = "ObservatoryLane", width = 12, houses = { -1 }, mix = "homes", shops = 0.25, lamps = 26,
				pts = { P(1915, 3645), P(1965, 3630), P(2020, 3618), P(2080, 3606), P(2140, 3601), P(2192, 3606) } },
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
			{ name = "EastQuay", width = 12, houses = { -1 }, mix = "shops", shops = 0.45, lamps = 24,
				pts = { P(3030, 3955, 10.5), P(3028, 4050, 10.5), P(3042, 4150, 10.5), P(3074, 4250, 10.5), P(3108, 4350, 10.5), P(3116, 4448, 10.5) } },
			{ name = "KnollStreet", width = 14, houses = { 1, -1 }, mix = "tall", shops = 0.35, lamps = 26,
				pts = { P(3118, 3955), P(3122, 4050), P(3134, 4150), P(3160, 4250), P(3190, 4345) } },
			{ name = "DellSteps", width = 12, houses = { 1, -1 }, mix = "homes", shops = 0.2, lamps = 24,
				pts = { P(3122, 4032), P(3190, 4034, 11.5), P(3250, 4040, 13), P(3295, 4047, 19), P(3335, 4054, 25.5), P(3366, 4058, 29) } },
		},
		plazas = {
			{ c = Vector3.new(3134, NAN, 4150), r = 18, piece = "MWell", yaw = 0.8, stalls = 2 },
			{ c = Vector3.new(3378, 29, 4060), r = 14, piece = "MShrine", yaw = face(Vector3.new(-1, 0, -0.05)), stalls = 0 },
		},
		piers = { { street = "EastQuay", at = 0.3, side = 1 }, { street = "EastQuay", at = 0.75, side = 1 } },
	},
	{
		name = "AcademyIsle",
		start = Vector3.new(2335, 13, 4370),
		centre = Vector3.new(2358, 0, 4418),
		reach = 220,
		streets = {
			{ name = "IsleLanding", width = 13, houses = {}, lamps = 40,
				pts = { P(2273, 4229, 4.6), P(2281, 4244, 12.5) } },
			{ name = "AcademyAvenue", width = 16, houses = { 1, -1 }, mix = "tall", shops = 0.45, lamps = 22,
				pts = { P(2281, 4244, 12.5), P(2298, 4292, 12.5), P(2318, 4340, 12.5), P(2335, 4370, 12.8) } },
			{ name = "ScholarsLoop", width = 13, houses = { 1, -1 }, mix = "homes", shops = 0.25, lamps = 26,
				pts = { P(2318, 4305, 12.5), P(2215, 4365, 12.5), P(2250, 4462, 12.5), P(2290, 4540, 12.5), P(2380, 4530, 12.5), P(2478, 4510, 12.5), P(2470, 4405, 12.5), P(2478, 4330, 12.5), P(2405, 4295, 12.5), P(2318, 4305, 12.5) } },
			{ name = "BellLane", width = 11, houses = {}, lamps = 26,
				pts = { P(2340, 4372, 12.8), P(2402, 4386, 12.5), P(2470, 4405, 12.5) } },
			{ name = "WillowLane", width = 11, houses = {}, lamps = 26,
				pts = { P(2330, 4374, 12.8), P(2292, 4428, 12.5), P(2250, 4462, 12.5) } },
		},
		plazas = {
			{ c = Vector3.new(2335, 12.8, 4370), r = 22, piece = "MToro", yaw = 0, stalls = 2 },
		},
		piers = {},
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
	workspace.Terrain:FillBlock(CFrame.lookAt(foot, foot + out) * CFrame.new(0, -6, run / 2), Vector3.new(10, 12, run), Enum.Material.Slate)
	workspace.Terrain:FillBlock(CFrame.lookAt(foot, foot + out) * CFrame.new(0, deckY + 6 - foot.Y, run / 2), Vector3.new(13, 12, run), Enum.Material.Air)
	local at = foot
	for i = 1, rng:NextInteger(3, 6) do
		at += out * 8 * SCALE
		local yaw = face(out)
		put("Piers", "Deck", Vector3.new(at.X, deckY, at.Z), yaw + rng:NextNumber(-0.03, 0.03))
		local sideV = Vector3.new(-out.Z, 0, out.X)
		for _, sgn in { -1, 1 } do
			if rng:NextNumber() < 0.7 then
				put("Piers", if i % 2 == 0 and rng:NextNumber() < 0.6 then "PostLamp" else "PostBare", at + sideV * sgn * 6.6 + Vector3.new(0, deckY - 0.6, 0) - Vector3.new(0, at.Y, 0), yaw)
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
			local m = Streets.landmark("Stalls", "Stall", Vector3.new(q.X, c.Y, q.Z) + inward.Unit * 0.5, face(inward), 1, { force = true })
			if m then
				n += 1
			end
		elseif i % 3 == 0 then
			Streets.piece("Lamps", "MToro", CFrame.new(q.X, c.Y, q.Z) * CFrame.Angles(0, face(inward), 0), Vector3.one, 14)
		elseif i % 3 == 2 then
			Streets.piece("Props", "MBench", CFrame.new(q.X, c.Y, q.Z) * CFrame.Angles(0, face(inward), 0), Vector3.one, 0)
		end
		Streets.claim(q, 2, "plaza")
	end
end

local function town(def: any)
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
			Streets.canal(st, 46)
		end
		Streets.flights(st)
	end
	for _, pz in def.plazas do
		local c = Vector3.new(pz.c.X, pz.y, pz.c.Z)
		if pz.piece == "MShrine" then
			local back = Vector3.new(math.sin(pz.yaw), 0, math.cos(pz.yaw))
			Streets.piece("Landmarks", "MShrine", CFrame.new(c + back * (pz.r * 0.35)) * CFrame.Angles(0, pz.yaw, 0), Vector3.one * 1.15, 16)
			Streets.reserveBox(CFrame.new(c + back * (pz.r * 0.35)) * CFrame.Angles(0, pz.yaw, 0), Vector3.new(6.5, 0, 7.5))
			for _, sgn in { -1, 1 } do
				local side = Vector3.new(-back.Z, 0, back.X)
				Streets.piece("Lamps", "MToro", CFrame.new(c - back * 2 + side * sgn * 6) * CFrame.Angles(0, pz.yaw, 0), Vector3.one, 14)
			end
		elseif pz.piece == "MWillow" then
			Streets.piece("Trees", "MWillow", CFrame.new(c + Vector3.new(9, 0, -9)) * CFrame.Angles(0, pz.yaw, 0), Vector3.one * 1.35, 0)
			Streets.reserveBox(CFrame.new(c + Vector3.new(9, 0, -9)), Vector3.new(2, 0, 2))
		else
			Streets.piece("Landmarks", pz.piece, CFrame.new(c) * CFrame.Angles(0, pz.yaw, 0), Vector3.one * 1.1, 15)
			Streets.reserveBox(CFrame.new(c) * CFrame.Angles(0, pz.yaw, 0), Vector3.new(4, 0, 4))
		end
	end
	for _, st in laid do
		for _, side in st.houses do
			Streets.line(st, side, def.name)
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
		Streets.edges(st)
		Streets.lamps(st)
	end
	for _, pz in def.plazas do
		dressPlaza(pz, Vector3.new(pz.c.X, pz.y, pz.c.Z))
	end
	for _, pr in def.piers do
		local st = streetNamed(pr.street)
		if st then
			landingPier(st, pr.at, pr.side)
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
				put("Greenery", what, at + out * 7.5 * k + Vector3.new(0, rng:NextNumber(3, 9), 0), face(out), rng:NextNumber(0.9, 1.6))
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
	end
	for _ = 1, 7 do
		local q = top + Vector3.new(rng:NextNumber(-width, width), rng:NextNumber(-3, 0), rng:NextNumber(-width, width)) * Vector3.new(0.8, 1, 0.8)
		put("Greenery", ({ "BushA", "BushB", "VinesA", "FlowersW" })[rng:NextInteger(1, 4)], q, rng:NextNumber(0, 6.28), rng:NextNumber(0.9, 1.6))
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
						put("Shore", "Reeds", Vector3.new(p.X, 0, p.Z), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.6))
					elseif pick < 0.55 then
						put("Shore", "Lilies", Vector3.new(p.X - out.X * 8, 0, p.Z - out.Z * 8), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.4))
					elseif pick < 0.8 then
						put("Shore", rockName(), Vector3.new(p.X, rng:NextNumber(-4, 1), p.Z), rng:NextNumber(0, 6.28), rng:NextNumber(0.5, 1.5))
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
					put("Trees", if rng:NextNumber() < 0.75 then kind else "OakB", under.Position, rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.8))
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
			put("Greenery", what, under.Position + Vector3.new(0, 0.6, 0), rng:NextNumber(0, 6.28), rng:NextNumber(0.5, 1.1))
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
			put("Shore", rockName(), Vector3.new(p.X, rng:NextNumber(-3, 3), p.Z), rng:NextNumber(0, 6.28), rng:NextNumber(0.8, 1.8))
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
					put("Piers", if math.floor(r / step) % 6 == 0 then "PostLamp" else "PostBare", Vector3.new(at.X, 4, at.Z) + side * s * 6.8, yaw)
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
					put("Trees", if rng:NextNumber() < 0.8 then "OakB" else "Sakura", under.Position, rng:NextNumber(0, 6.28), rng:NextNumber(1, 2.2))
				end
			end
		end
	end
end

-- rock stacks, lantern buoys and skiffs so the open lake is never bare
local function lake()
	local causeway = Vector3.new(-0.4997, 0, -0.8662)
	local stacks, boats = 0, 0
	for _ = 1, 700 do
		if stacks >= 14 and boats >= 26 then
			break
		end
		local bearing, r = rng:NextNumber(0, 6.28), rng:NextNumber(260, 700)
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
		Streets.reserveBox(CFrame.new(2340, 0, 5160), Vector3.new(125, 0, 45))
		Streets.reserveBox(CFrame.new(2335, 0, 5000), Vector3.new(125, 0, 120))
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
	for _, d in { { Vector3.new(2000, 10, 3677), Vector3.new(0, 0, 1) }, { Vector3.new(2008, 10, 3673), Vector3.new(0, 0, 1) }, { Vector3.new(2058, 10, 3656), Vector3.new(0, 0, 1) }, { Vector3.new(2116, 10, 3627), Vector3.new(0, 0, -1) } } do
		local doorAt, out = d[1], d[2]
		table.insert(Streets.zones, { cf = CFrame.lookAt(doorAt, doorAt + out) * CFrame.new(0, 0, -3.8), half = Vector3.new(3, 0, 3.6) })
	end
end

function MoonVibeBuild.build()
	VibeBuild.variants()
	kit = VibeBuild.loadKit()
	local backup = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local previous = workspace:FindFirstChild("MoonVibe")
	if previous then
		if previous:GetAttribute("StreetFirst") or backup:FindFirstChild("MoonVibeV1") then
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
	root.Parent = workspace
	Streets.begin({ root = root, put = put, rng = rng })
	Streets.resetGrid()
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
	shoreline()
	groves(46)
	lake()
	slopes()
	for _, v in VILLAGES do
		local lo, hi = v.bounds[1], v.bounds[2]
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
	return Streets.stats
end

MoonVibeBuild.Villages = VILLAGES
MoonVibeBuild.Streets = Streets

return MoonVibeBuild
