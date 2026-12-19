--!strict
-- Kyoto-style Moonmere blocks composed from the moon building kit: machiya rows, merchant guild houses, ryokan and
-- tea-garden courts behind a roofed gate, a bathhouse, a sake brewery, canal warehouses, a scholars' hall and a dojo.
-- Laid out in kit units (studs / 1.6) at block scale 1, front toward -Z. Every building keeps its own model and door,
-- so the door, light and NPC passes treat it as a house; the block box keeps other buildings and dressing out.
local MoonBlocks = {}

local HALF_PI = math.pi / 2

export type Comp = { piece: string, ox: number, oz: number, yaw: number, k: number, roof: string?, door: boolean }
export type Prop = { piece: string, x: number, z: number, yaw: number, k: number }
export type Layout = {
	comps: { Comp },
	props: { Prop },
	yards: { { number } },
	walls: { { number } },
	gate: { number }?,
	foot: { half: Vector3, centre: Vector3, door: Vector3, eave: number, floors: number },
	mouth: boolean,
}

-- court: two wings and a back hall round a garden yard, a roofed gate and plaster walls on the street side;
-- row: buildings shoulder to shoulder behind a shallow work yard or forecourt
MoonBlocks.DEFS = {
	MMachiyaRow = {
		kind = "row", yard = 2.5, gap = 0.35, main = 2,
		comps = { { "MCanal", 0.9 }, { "MShop", 0.86, "neutral" }, { "MCanal", 0.9 } },
		props = { { "MFlowerBox", -0.47, 0.5, 0, 0.9 } },
	},
	MMachiyaRowB = {
		kind = "row", yard = 2.5, gap = 0.35, main = 1,
		comps = { { "MShop", 0.86, "neutral" }, { "MTerrace", 0.9 }, { "MShop", 0.86 } },
		props = {},
	},
	MMachiyaPair = {
		kind = "row", yard = 2.5, gap = 0.4, main = 1,
		comps = { { "MTerrace", 0.92 }, { "MCanal", 0.9 } },
		props = {},
	},
	MLanternRow = {
		kind = "row", yard = 3.5, gap = 0.4, main = 1,
		comps = { { "MShop", 0.88, "neutral" }, { "MShop", 0.84, "neutral" } },
		props = { { "MToro", 0, 0.35, 0, 1 } },
	},
	MMerchantGuild = {
		kind = "row", yard = 8, gap = 1.2, main = 2,
		comps = { { "MCanal", 0.95, "magic" }, { "MTeahouse", 1.05, "magic" }, { "MCanal", 0.95, "magic" } },
		props = { { "MToro", -0.18, 0.55, 0, 1.1 }, { "MToro", 0.18, 0.55, 0, 1.1 }, { "MBench", -0.36, 0.8, 0, 1 }, { "Barrel", 0.4, 0.75, 0, 0.9 }, { "Crate", 0.44, 0.45, 0.4, 0.85 } },
	},
	MScholarHall = {
		kind = "row", yard = 8, gap = 1.0, main = 2,
		comps = { { "MCanal", 0.95, "magic" }, { "MMoonTower", 1.05, "magic" }, { "MCanal", 0.95, "magic" } },
		props = { { "MCrystal", -0.2, 0.45, 0.4, 1.3 }, { "MCrystalB", 0.22, 0.5, 1.1, 1.2 }, { "MBench", -0.38, 0.75, 0, 1 }, { "MBench", 0.38, 0.75, 0, 1 } },
	},
	MBathhouse = {
		kind = "row", yard = 7, gap = 1.0, main = 1,
		comps = { { "MTeahouse", 1.1, "neutral" }, { "MMoonTower", 0.82, "neutral" } },
		props = { { "MWell", 0.3, 0.45, 0, 1.0 }, { "Barrel", -0.42, 0.7, 0, 0.85 }, { "Barrel", -0.36, 0.78, 0, 0.8 }, { "MBench", -0.05, 0.75, 0, 1 } },
	},
	MSakeBrewery = {
		kind = "row", yard = 6, gap = 0.6, main = 1,
		comps = { { "MCanal", 0.98, "neutral" }, { "MTerrace", 0.95, "unclaimed" } },
		props = { { "Barrel", -0.38, 0.45, 0, 0.95 }, { "Barrel", -0.3, 0.6, 0, 0.9 }, { "Barrel", -0.22, 0.4, 0, 0.95 }, { "Crate", 0.3, 0.55, 0.3, 0.9 }, { "MToro", 0.05, 0.35, 0, 1 } },
	},
	MCanalWarehouse = {
		kind = "row", yard = 5, gap = 0.8, main = 1,
		comps = { { "MCanal", 0.96, "unclaimed" }, { "MCanal", 0.92, "unclaimed" } },
		props = { { "Crate", -0.3, 0.5, 0.2, 1 }, { "Crate", -0.24, 0.62, 0.9, 0.9 }, { "Barrel", 0.32, 0.5, 0, 0.9 } },
	},
	MDojoHall = {
		kind = "row", yard = 9, gap = 0.8, main = 2,
		comps = { { "Tower", 0.72 }, { "MTeahouse", 1.05, "swords" }, { "Tower", 0.72 } },
		props = { { "MToro", -0.22, 0.4, 0, 1.1 }, { "MToro", 0.22, 0.4, 0, 1.1 }, { "MBench", -0.05, 0.8, 0, 1 } },
	},
	MRyokan = {
		kind = "court", cw = 13,
		left = { "MTerrace", 0.86, "neutral" }, right = { "MTerrace", 0.86, "neutral" }, back = { "MTeahouse", 0.98, "neutral" },
		props = { { "MWillowB", -0.32, 0.6, 0, 0.85 }, { "MToro", 0.3, 0.3, 0, 1 }, { "MBench", 0.3, 0.75, -HALF_PI, 1 }, { "MFlowerBox", -0.3, 0.92, 0, 0.9 } },
	},
	MTeaGarden = {
		kind = "court", cw = 15,
		left = { "MShop", 0.78, "neutral" }, right = { "MTerrace", 0.84 }, back = { "MTeahouse", 0.95, "neutral" },
		props = { { "Sakura", 0.3, 0.62, 0, 0.75 }, { "MToro", -0.3, 0.3, 0, 1 }, { "MToro", -0.3, 0.75, 0, 1 }, { "MBench", 0.0, 0.85, 0, 1 }, { "MWell", 0.32, 0.25, 0, 0.75 } },
	},
	MTownCourt = {
		kind = "court", cw = 12,
		left = { "MCanal", 0.82 }, right = { "MShop", 0.8 }, back = { "MTerrace", 0.9 },
		props = { { "MWillow", 0.28, 0.6, 0, 0.8 }, { "MToro", -0.3, 0.4, 0, 1 }, { "MFlowerBox", -0.3, 0.9, 0, 0.9 } },
	},
}

local cache: { [string]: Layout } = {}

local function rotate(v: Vector3, yaw: number): Vector3
	return CFrame.Angles(0, yaw, 0):VectorToWorldSpace(v)
end

-- a building's box in block units once turned by yaw (quarter turns only) and scaled by k
local function boxOf(f: any, k: number, yaw: number): (Vector3, Vector3)
	local c = rotate(f.centre * k, yaw)
	local h = f.half * k
	if math.abs(math.sin(yaw)) > 0.7 then
		h = Vector3.new(h.Z, 0, h.X)
	end
	return c, h
end

function MoonBlocks.layout(name: string, footprint: (string) -> any): Layout
	local hit = cache[name]
	if hit then
		return hit
	end
	local def = (MoonBlocks.DEFS :: any)[name]
	local comps: { Comp } = {}
	local props: { Prop } = {}
	local yards: { { number } } = {}
	local walls: { { number } } = {}
	local gate: { number }? = nil
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	local eave, floors = 0, 1
	local door: Vector3 = Vector3.zero
	local mouth = false
	local function add(piece: string, k: number, roof: string?, yaw: number, boxC: Vector3)
		local f = footprint(piece)
		local c, h = boxOf(f, k, yaw)
		local origin = boxC - c
		table.insert(comps, { piece = piece, ox = origin.X, oz = origin.Z, yaw = yaw, k = k, roof = roof, door = f.door ~= nil })
		lo, hi = lo:Min(boxC - h), hi:Max(boxC + h)
		eave = math.max(eave, f.eave * k)
		floors = math.max(floors, f.floors or 1)
		return origin, f
	end
	if def.kind == "court" then
		local cw = def.cw
		local fl, fr, fb = footprint(def.left[1]), footprint(def.right[1]), footprint(def.back[1])
		local _, hl = boxOf(fl, def.left[2], -HALF_PI)
		local _, hr = boxOf(fr, def.right[2], HALF_PI)
		local _, hb = boxOf(fb, def.back[2], 0)
		local wingLen = math.max(hl.Z, hr.Z)
		local front = -wingLen
		add(def.left[1], def.left[2], def.left[3], -HALF_PI, Vector3.new(-cw / 2 - hl.X, 0, front + hl.Z))
		add(def.right[1], def.right[2], def.right[3], HALF_PI, Vector3.new(cw / 2 + hr.X, 0, front + hr.Z))
		local backFront = wingLen + 1.2
		add(def.back[1], def.back[2], def.back[3], 0, Vector3.new(0, 0, backFront + hb.Z))
		table.insert(yards, { 0, (front + backFront) / 2, cw / 2 + 0.5, (backFront - front) / 2 })
		-- the street side of the yard: a roofed gate in the middle, a tile-capped plaster wall either side of it
		gate = { 0, front - 0.2 }
		local gateHalf = 4.9
		for _, s in { -1, 1 } do
			local x0, x1 = s * gateHalf, s * (cw / 2)
			table.insert(walls, { (x0 + x1) / 2, front - 0.2, math.abs(x1 - x0) })
		end
		door = Vector3.new(0, 0, front - 0.6)
		mouth = true
		for _, p in def.props do
			table.insert(props, { piece = p[1], x = p[2] * cw, z = front + p[3] * (backFront - front), yaw = p[4], k = p[5] })
		end
	else
		local widths = {}
		local total = 0
		for i, c in def.comps do
			local _, h = boxOf(footprint(c[1]), c[2], 0)
			widths[i] = h.X * 2
			total += widths[i] + (if i > 1 then def.gap else 0)
		end
		local x = -total / 2
		for i, c in def.comps do
			local _, h = boxOf(footprint(c[1]), c[2], 0)
			local origin, f = add(c[1], c[2], c[3], 0, Vector3.new(x + widths[i] / 2, 0, h.Z))
			if i == def.main then
				door = origin + (f.door or Vector3.new(0, 0, -h.Z)) * c[2]
			end
			x += widths[i] + def.gap
		end
		local yard = def.yard
		table.insert(yards, { 0, -yard / 2, total / 2, yard / 2 + 0.6 })
		lo = Vector3.new(lo.X, 0, math.min(lo.Z, -yard))
		for _, p in def.props do
			table.insert(props, { piece = p[1], x = p[2] * total, z = -yard + p[3] * yard, yaw = p[4], k = p[5] })
		end
	end
	lo = Vector3.new(lo.X, 0, math.min(lo.Z, door.Z + 0.6))
	local layout: Layout = {
		comps = comps,
		props = props,
		yards = yards,
		walls = walls,
		gate = gate,
		foot = { half = (hi - lo) / 2, centre = (hi + lo) / 2, door = door, eave = eave, floors = floors },
		mouth = mouth,
	}
	cache[name] = layout
	return layout
end

function MoonBlocks.reset()
	cache = {}
end

function MoonBlocks.isBlock(name: string): boolean
	return (MoonBlocks.DEFS :: any)[name] ~= nil
end

return MoonBlocks
