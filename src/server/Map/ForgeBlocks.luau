--!strict
-- Large Forge city blocks composed from the existing kit buildings: tenement courts, foundry works, guild halls,
-- garrisons and trade halls. Each block is laid out in piece units (studs / 1.6) at block scale 1, front toward -Z.
-- Every building in a block stays its own model with its own door, so door, light and NPC passes treat it as a house.
local ForgeBlocks = {}

local HALF_PI = math.pi / 2

export type Comp = { piece: string, ox: number, oz: number, yaw: number, k: number, roof: string?, door: boolean }
export type Prop = { piece: string, x: number, z: number, yaw: number, k: number }
export type Layout = {
	comps: { Comp },
	props: { Prop },
	yards: { { number } },
	foot: { half: Vector3, centre: Vector3, door: Vector3, eave: number, top: number },
	mouth: boolean,
}

-- court: three buildings round a shared yard open to the street; row: buildings shoulder to shoulder behind a work yard
ForgeBlocks.DEFS = {
	FTenementCourt = {
		kind = "court", cw = 17,
		left = { "FTerrace", 1.15, "neutral" }, right = { "FHouseC", 1.1, "unclaimed" }, back = { "FHouseD", 1.1 },
		props = { { "FTrough", 0.15, 0.55, 0, 1.1 }, { "FSEmberTree", -0.3, 0.82, 0, 1.1 }, { "FBench", 0.36, 0.7, -HALF_PI, 1 }, { "FBrazierLow", -0.3, 0.12, 0, 1 }, { "Barrel", 0.38, 0.95, 0, 0.9 } },
	},
	FTenementCourtB = {
		kind = "court", cw = 18,
		left = { "FHouseB", 1.15, "unclaimed" }, right = { "FTerrace", 1.15, "neutral" }, back = { "FHouseA", 1.05 },
		props = { { "FSEmberTreeB", 0.28, 0.75, 0, 1.15 }, { "FTrough", -0.2, 0.6, HALF_PI, 1.1 }, { "FBench", -0.34, 0.85, HALF_PI, 1 }, { "FCoal", 0.3, 0.15, 0, 1 }, { "Crate", -0.35, 0.3, 0.4, 0.9 } },
	},
	FTenementRise = {
		kind = "court", cw = 16,
		left = { "FHouseD", 1.05, "neutral" }, right = { "FHouseA", 1.0, "neutral" }, back = { "FTerrace", 1.3 },
		props = { { "FSEmberTree", 0.3, 0.8, 0, 1.0 }, { "FBench", -0.35, 0.75, HALF_PI, 1 }, { "FTrough", 0, 0.3, 0, 1.0 }, { "Barrel", -0.38, 0.1, 0, 0.9 } },
	},
	FFoundryWorks = {
		kind = "row", yard = 10, gap = 2, main = 2,
		comps = { { "FChimney", 1.15, nil, 7 }, { "FForgeHall", 1.4, "swords" }, { "FWarehouse", 1.05, "unclaimed" } },
		props = { { "FAnvil", -0.18, 0.45, 0.3, 1.25 }, { "FAnvil", 0.02, 0.62, -0.2, 1.25 }, { "FCoal", -0.33, 0.6, 0, 1 }, { "FTrough", 0.2, 0.32, 0, 1 }, { "FBoiler", -0.42, 0.25, HALF_PI, 1.1 }, { "FRack", 0.42, 0.7, 0, 1 }, { "FIngots", 0.32, 0.4, 0.5, 1 } },
	},
	FSmithYard = {
		kind = "row", yard = 9, gap = 2.5, main = 1,
		comps = { { "FSmithy", 1.25, "swords" }, { "FHouseA", 1.1, "neutral" } },
		props = { { "FAnvil", -0.3, 0.5, 0.2, 1.2 }, { "FGrind", -0.12, 0.35, 0, 1 }, { "FCoal", -0.42, 0.25, 0, 1 }, { "FTrough", 0.1, 0.6, 0, 1 }, { "FRack", 0.4, 0.35, 0, 1 } },
	},
	FGuildHall = {
		kind = "row", yard = 9, gap = 1.5, main = 2,
		comps = { { "FBellTower", 1.05, "neutral" }, { "FShop", 1.6, "neutral" } },
		props = { { "FBannerM", -0.46, 0.15, 0, 1 }, { "FBannerM", 0.46, 0.15, 0, 1 }, { "FBrazier", -0.15, 0.25, 0, 1.05 }, { "FBrazier", 0.32, 0.25, 0, 1.05 }, { "FBench", 0.08, 0.8, 0, 1 } },
	},
	FMinersGuild = {
		kind = "row", yard = 9, gap = 2, main = 1,
		comps = { { "FForgeHall", 1.6, "unclaimed" }, { "FChimney", 0.95, nil, 6 } },
		props = { { "FCart", -0.35, 0.45, 0.3, 1 }, { "FIngots", 0.2, 0.6, 0, 1 }, { "FCoal", -0.12, 0.7, 0, 1 }, { "FBannerS", 0.42, 0.2, 0, 1 }, { "Crate", 0.36, 0.55, 0.3, 0.95 } },
	},
	FGarrison = {
		kind = "row", yard = 9, gap = 0.6, main = 2,
		comps = { { "FTower", 0.95, nil }, { "FWarehouse", 1.35, "swords" }, { "FTower", 0.95, nil } },
		props = { { "FRack", -0.25, 0.5, 0, 1 }, { "FRack", 0.25, 0.5, 0, 1 }, { "FBannerM", -0.12, 0.15, 0, 1 }, { "FBannerM", 0.12, 0.15, 0, 1 }, { "FBrazier", -0.4, 0.3, 0, 1 }, { "FBrazier", 0.4, 0.3, 0, 1 } },
	},
	FTradeHall = {
		kind = "row", yard = 10, gap = 2, main = 1,
		comps = { { "FWarehouse", 1.5, "unclaimed" } },
		props = { { "FCrane", -0.38, 0.4, 0.4, 0.9 }, { "Crate", 0.25, 0.6, 0.2, 1 }, { "Barrel", 0.36, 0.45, 0, 0.95 }, { "FCart", 0.05, 0.3, -0.3, 1 }, { "Crate", -0.15, 0.7, 0.9, 0.9 } },
	},
	-- shallow blocks for the narrow terraces: joined buildings under one long run of roofs
	FTenementRow = {
		kind = "row", yard = 3, gap = 0.4, main = 2,
		comps = { { "FTerrace", 1.25, "neutral" }, { "FHouseD", 1.15 }, { "FHouseC", 1.15, "unclaimed" } },
		props = {},
	},
	FTenementRowB = {
		kind = "row", yard = 3, gap = 0.4, main = 2,
		comps = { { "FHouseA", 1.1, "unclaimed" }, { "FTerrace", 1.3 }, { "FHouseB", 1.2, "neutral" } },
		props = {},
	},
	FForgeRow = {
		kind = "row", yard = 6, gap = 0.6, main = 2,
		comps = { { "FChimney", 1.0, nil, 4 }, { "FForgeHall", 1.3, "swords" }, { "FSmithy", 1.15, "swords" } },
		props = { { "FAnvil", -0.05, 0.5, 0.2, 1.2 }, { "FCoal", 0.28, 0.4, 0, 1 }, { "FTrough", 0.45, 0.55, 0, 1 } },
	},
	FWorkshopRow = {
		kind = "row", yard = 4, gap = 0.5, main = 1,
		comps = { { "FShop", 1.35, "neutral" }, { "FHouseC", 1.15, "unclaimed" }, { "FTerrace", 1.2, "neutral" } },
		props = { { "Barrel", -0.45, 0.5, 0, 0.9 } },
	},
	FMarketHall = {
		kind = "row", yard = 8, gap = 2, main = 1,
		comps = { { "FShop", 1.7, "neutral" }, { "FHouseD", 1.1, "magic" } },
		props = { { "FStall", -0.3, 0.45, 0, 1 }, { "FStall", 0.1, 0.5, 0, 1 }, { "Barrel", 0.42, 0.3, 0, 0.9 }, { "FBannerS", -0.47, 0.15, 0, 1 } },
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

function ForgeBlocks.layout(name: string, footprint: (string) -> any): Layout
	local hit = cache[name]
	if hit then
		return hit
	end
	local def = (ForgeBlocks.DEFS :: any)[name]
	local comps: { Comp } = {}
	local props: { Prop } = {}
	local yards: { { number } } = {}
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	local top, eave = 0, 0
	local door: Vector3
	local mouth = false
	local function add(piece: string, k: number, roof: string?, yaw: number, boxC: Vector3)
		local f = footprint(piece)
		local c, h = boxOf(f, k, yaw)
		local origin = boxC - c
		table.insert(comps, { piece = piece, ox = origin.X, oz = origin.Z, yaw = yaw, k = k, roof = roof, door = f.door ~= nil and (piece ~= "FTower" and piece ~= "FChimney") })
		lo, hi = lo:Min(boxC - h), hi:Max(boxC + h)
		top = math.max(top, f.top * k)
		eave = math.max(eave, f.eave * k)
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
			local origin, f = add(c[1], c[2], c[3], 0, Vector3.new(x + widths[i] / 2, 0, h.Z + (c[4] or 0)))
			if i == def.main then
				door = origin + f.door * c[2]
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
		foot = { half = (hi - lo) / 2, centre = (hi + lo) / 2, door = door, eave = eave, top = top },
		mouth = mouth,
	}
	cache[name] = layout
	return layout
end

function ForgeBlocks.reset()
	cache = {}
end

function ForgeBlocks.isBlock(name: string): boolean
	return (ForgeBlocks.DEFS :: any)[name] ~= nil
end

return ForgeBlocks
