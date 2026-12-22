--!strict
-- Studio-only: real laid stone over every walkable floor of Aster. The foundation, plaza and dense-ground meshes carry
-- a flat colour atlas (no material shows through a TextureID), so each surface a player sees gets textured parts:
--   streets: cobbled carriageway in 4-stud courses, sett gutters, limestone kerbs, iron drains, sett bands every few
--     courses, flag wheel tracks on Main Street and Harbour Road, a sett channel down the lanes; dropped kerbs at
--     junctions; the street rides smoothly over the odd hump of island rock instead of letting it poke through
--   stairs: a dressed limestone block per tread (nosing proud of the riser), flag landings, stone rail caps
--   squares: flag field, sett border inside a limestone kerb
--   everything else still flat (terraces, landings, plaza rings, the east quarter's ground): a quadtree of flags laid
--     plane by plane over the exposed mesh, its look taken from the mesh it covers
-- Terrain in street corridors is lowered under the stone. require(AsterPaving).build(); deleting workspace.AsterPaving
-- undoes the parts (the terrain lowering is backed up by AsterPaving.backup()).
local ServerStorage = game:GetService("ServerStorage")

local Data = require(script.Parent.AsterPavingData) :: any
local Garden = require(script.Parent.AsterGardenData) :: any

local AsterPaving = {}

type Look = { material: Enum.Material, variant: string, colours: { Color3 } }

local function hexes(list: { string }): { Color3 }
	local out = {}
	for _, h in list do
		table.insert(out, Color3.fromHex(h))
	end
	return out
end

-- art/city_palette.py: CITY_STONE, CITY_STONE_DARK, CITY_PAVE, CITY_IRON
local LOOK: { [string]: Look } = {
	cobble = {
		material = Enum.Material.Cobblestone,
		variant = "FA_cobble",
		colours = hexes({ "C3B7A1", "B9AD97", "CABEA8", "BDB19B" }),
	},
	-- setts read as a darker cobble course (CITY_STONE_DARK); FA_slate on a narrow strip read as wooden boards
	sett = {
		material = Enum.Material.Cobblestone,
		variant = "FA_cobble",
		colours = hexes({ "B9AD97", "B9AD97", "C3B7A1" }),
	},
	-- Sandstone read near white in full sun even in the darkest CITY_STONE_DARK, and so did granite; plain Cobblestone
	-- (not FA_cobble) gives the kerb a dressed-sett face that reads a shade darker and keeps its texture in sun
	kerb = { material = Enum.Material.Cobblestone, variant = "", colours = hexes({ "B9AD97", "B9AD97", "C3B7A1" }) },
	track = {
		material = Enum.Material.Cobblestone,
		variant = "FA_cobble",
		colours = hexes({ "DCD5C5", "D5CEBE", "E1DBCC" }),
	},
	flag = {
		material = Enum.Material.Cobblestone,
		variant = "FA_cobble",
		colours = hexes({ "DCD5C5", "D5CEBE", "E1DBCC", "D0C8B7", "D8D0BF" }),
	},
	square = { material = Enum.Material.Cobblestone, variant = "FA_cobble", colours = hexes({ "CDBFA5", "C6B89E" }) },
	ashlar = {
		material = Enum.Material.Sandstone,
		variant = "",
		colours = hexes({ "D3C8B2", "CABEA8", "CFC4AE" }),
	},
	-- plain Cobblestone like the kerbs: Sandstone steps read pale and smooth in sun
	step = {
		material = Enum.Material.Cobblestone,
		variant = "",
		colours = hexes({ "B9AD97", "C3B7A1", "B9AD97", "B9AD97" }),
	},
	cap = { material = Enum.Material.Sandstone, variant = "", colours = hexes({ "C8BCA6", "C3B7A1" }) },
	drain = { material = Enum.Material.DiamondPlate, variant = "", colours = hexes({ "3A3634" }) },
	dirt = { material = Enum.Material.Ground, variant = "", colours = hexes({ "8C7A5C", "857356" }) },
	brick = { material = Enum.Material.Brick, variant = "", colours = hexes({ "C9644A", "BF5C41" }) },
}

local THICK = 1.2
local LIFT = 0.07
local STRIP = 4
-- FA_cobble repeats every 12.8 studs: pieces this long join without a seam
local TEX = 12.8
local BAND = 2.4
-- studs of cobble between sett bands
local BAND_EVERY = 30
local RAMP = 0.12
local ISLE_CAP = 0.12
-- streets whose floor mesh collision has holes under the paving (survey skips floor samples well below the rock)
local FLOOR_HOLES: { [string]: boolean } = { ["Observatory Walk"] = true }

local root: Model = nil :: any
local floorRay, isleRay, terrainRay = RaycastParams.new(), RaycastParams.new(), RaycastParams.new()
local floors: { Instance } = {}
local FILL_LIFT = 0.03
-- the height two lapping pieces differ by: enough to settle which one draws, too little to show as a step
local LAP = 0.006
local MIN_CELL = 2
local PLANE_TOL = 0.25

local function setupRays()
	floors = {}
	for _, c in workspace.AsterFoundation:GetChildren() do
		if string.sub(c.Name, 1, 10) == "AsterFloor" then
			table.insert(floors, c)
		end
	end
	floorRay.FilterType = Enum.RaycastFilterType.Include
	floorRay.FilterDescendantsInstances = floors
	isleRay.FilterType = Enum.RaycastFilterType.Include
	isleRay.FilterDescendantsInstances = { workspace.AsterIsle }
	terrainRay.FilterType = Enum.RaycastFilterType.Include
	terrainRay.FilterDescendantsInstances = { workspace.Terrain }
end

local function height(x: number, z: number, params: RaycastParams): number?
	local r = workspace:Raycast(Vector3.new(x, 520, z), Vector3.new(0, -600, 0), params)
	return if r then r.Position.Y else nil
end

local rng = Random.new(1220)

local function piece(name: string, look: Look, cf: CFrame, size: Vector3, tint: number?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = look.material
	p.MaterialVariant = look.variant
	local cols = look.colours
	p.Color = cols[(tint or rng:NextInteger(1, #cols)) % #cols + 1]
	p.Size = size
	p.CFrame = cf
	p.Parent = root
	return p
end

-- a slab whose top is the plane z = z0 + pa * a + pu * u in the frame (centre c, along t, across n)
local function planeSlab(
	name: string,
	look: Look,
	c: Vector3,
	t: Vector3,
	n: Vector3,
	a0: number,
	a1: number,
	u0: number,
	u1: number,
	z0: number,
	pa: number,
	pu: number,
	tint: number?,
	thick: number?
): Part
	local th = thick or THICK
	local tt = (t + Vector3.yAxis * pa).Unit
	local nn = (n + Vector3.yAxis * pu).Unit
	local up = tt:Cross(nn).Unit
	if up.Y < 0 then
		up = -up
	end
	local am, um = (a0 + a1) / 2, (u0 + u1) / 2
	local top = Vector3.new(c.X, 0, c.Z) + t * am + n * um + Vector3.new(0, z0 + pa * am + pu * um, 0)
	local cf = CFrame.fromMatrix(top - up * (th / 2), tt, up)
	local along = (a1 - a0) * math.sqrt(1 + pa * pa)
	local across = (u1 - u0) * math.sqrt(1 + pu * pu)
	return piece(name, look, cf, Vector3.new(along, th, across), tint)
end

-- least squares plane z = z0 + pa * a + pu * u through samples { a, u, z }, raised so every sample lies under it
local function fit(samples: { { number } }): (number, number, number)
	local n, sa, su, sz, saa, suu, sau, saz, suz = 0, 0, 0, 0, 0, 0, 0, 0, 0
	for _, s in samples do
		local a, u, z = s[1], s[2], s[3]
		n += 1
		sa += a
		su += u
		sz += z
		saa += a * a
		suu += u * u
		sau += a * u
		saz += a * z
		suz += u * z
	end
	local ma, mu, mz = sa / n, su / n, sz / n
	local caa, cuu, cau = saa / n - ma * ma, suu / n - mu * mu, sau / n - ma * mu
	local caz, cuz = saz / n - ma * mz, suz / n - mu * mz
	local det = caa * cuu - cau * cau
	local pa, pu = 0, 0
	if math.abs(det) > 1e-9 then
		pa = (caz * cuu - cuz * cau) / det
		pu = (cuz * caa - caz * cau) / det
	elseif caa > 1e-9 then
		pa = caz / caa
	elseif cuu > 1e-9 then
		pu = cuz / cuu
	end
	local z0 = mz - pa * ma - pu * mu
	local over = 0
	for _, s in samples do
		over = math.max(over, s[3] - (z0 + pa * s[1] + pu * s[2]))
	end
	return z0 + over, pa, pu
end

-- footprints used to settle junctions ------------------------------------------------------------------------------
type Line = { name: string, w: number, rank: number, pts: { Vector2 }, cum: { number }, lo: Vector2, hi: Vector2 }
local lines: { Line } = {}
local squares: { { Vector2 } } = {}
local stairsFoot: { { c: Vector2, t: Vector2, half: number, len: number } } = {}

local RANK: { [string]: number } = {
	["Main Street"] = 1,
	["Harbour Road"] = 2,
	["North Bridge"] = 2,
	["Forge Lane"] = 3,
	["Garden Lane"] = 3,
}

local function lineOf(st: any): Line
	local pts, cum = {}, {}
	local lo, hi = Vector2.one * math.huge, -Vector2.one * math.huge
	for k, p in st.pts do
		local v = Vector2.new(p[1], p[2])
		pts[k] = v
		cum[k] = if k == 1 then 0 else cum[k - 1] + (v - pts[k - 1]).Magnitude
		lo, hi = lo:Min(v), hi:Max(v)
	end
	return { name = st.name, w = st.w, rank = RANK[st.name] or 4, pts = pts, cum = cum, lo = lo, hi = hi }
end

-- signed offset across a line and whether the point lies alongside it (not beyond its ends)
local function across(l: Line, p: Vector2): (number, boolean)
	if p.X < l.lo.X - l.w or p.X > l.hi.X + l.w or p.Y < l.lo.Y - l.w or p.Y > l.hi.Y + l.w then
		return math.huge, false
	end
	local best, lat, inside = math.huge, math.huge, false
	for k = 1, #l.pts - 1 do
		local a, b = l.pts[k], l.pts[k + 1]
		local ab = b - a
		local len2 = ab:Dot(ab)
		if len2 < 1e-6 then
			continue
		end
		local f = (p - a):Dot(ab) / len2
		local fc = math.clamp(f, 0, 1)
		local q = a + ab * fc
		local d = (p - q).Magnitude
		if d < best then
			best = d
			local cr = ab.X * (p - a).Y - ab.Y * (p - a).X
			lat = if cr >= 0 then d else -d
			-- a street's end reaches a little past its last point, into whatever it meets
			local reach = 3 / math.sqrt(len2)
			inside = not ((k == 1 and f < -reach) or (k == #l.pts - 1 and f > 1 + reach))
		end
	end
	return lat, inside
end

local function inPoly(poly: { Vector2 }, p: Vector2): boolean
	local hit = false
	local j = #poly
	for i = 1, #poly do
		local a, b = poly[i], poly[j]
		if (a.Y > p.Y) ~= (b.Y > p.Y) and p.X < (b.X - a.X) * (p.Y - a.Y) / (b.Y - a.Y) + a.X then
			hit = not hit
		end
		j = i
	end
	return hit
end

local function inSquare(p: Vector2): boolean
	for _, poly in squares do
		if inPoly(poly, p) then
			return true
		end
	end
	return false
end

local function onStair(p: Vector2, pad: number): boolean
	for _, s in stairsFoot do
		local d = p - s.c
		local a = d:Dot(s.t)
		local u = d.X * s.t.Y - d.Y * s.t.X
		if math.abs(a) <= s.len / 2 + pad and math.abs(u) <= s.half + pad then
			return true
		end
	end
	return false
end

-- "skip": a higher street, a square or a stair owns this spot; "drop": another street crosses (no kerb here)
local function claim(p: Vector2, me: Line): string?
	if inSquare(p) or onStair(p, 0.3) then
		return "skip"
	end
	local drop: string? = nil
	for _, l in lines do
		if l == me then
			continue
		end
		local lat, alongside = across(l, p)
		if alongside and math.abs(lat) <= l.w / 2 + 0.05 then
			if l.rank < me.rank or (l.rank == me.rank and l.name < me.name) then
				return "skip"
			end
			drop = "drop"
		end
	end
	return drop
end

-- streets -----------------------------------------------------------------------------------------------------------
type Station = { s: number, b: number, g: number, x: number, kl: number?, kr: number?, ter: number }

local function posAt(l: Line, s: number): (Vector2, Vector2)
	local cum, pts = l.cum, l.pts
	s = math.clamp(s, 0, cum[#cum])
	local lo, hi = 1, #cum
	while hi - lo > 1 do
		local mid = (lo + hi) // 2
		if cum[mid] <= s then
			lo = mid
		else
			hi = mid
		end
	end
	local a, b = pts[lo], pts[hi]
	local seg = cum[hi] - cum[lo]
	local f = if seg > 1e-6 then (s - cum[lo]) / seg else 0
	local dir = if (b - a).Magnitude > 1e-6 then (b - a).Unit else Vector2.new(1, 0)
	return a:Lerp(b, f), dir
end

-- AsterGarden's paving slots (kerb, gravel, street, flag, apron): terrain laid as street, which the stone replaces
local PAVED_SLOTS = { [54] = true, [55] = true, [57] = true, [58] = true, [59] = true }

local function paved(x: number, y: number, z: number): boolean
	-- the top solid voxel of the column under a terrain hit (a surface renders up to half a voxel above its cell)
	local region = Region3.new(Vector3.new(x - 0.05, y - 7, z - 0.05), Vector3.new(x + 0.05, y + 1, z + 0.05))
		:ExpandToGrid(4)
	local v = workspace.Terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex" }) :: any
	local col = v.SolidMaterialIndex
	for yy = v.Size.Y, 1, -1 do
		local m = col[1][yy][1]
		if m ~= 0 then
			return PAVED_SLOTS[m] == true
		end
	end
	return false
end

local function survey(st: any, l: Line): { Station }
	local w, kerb = st.w, st.kerb
	local cw = if kerb then w / 2 - 1.7 else w / 2 - 0.4
	local list: { Station } = {}
	local total = l.cum[#l.cum]
	local s = 0
	while s <= total + 1e-3 do
		local p, d = posAt(l, s)
		local n = Vector2.new(-d.Y, d.X)
		local fitPts, tops = {}, {}
		local ter = -math.huge
		local u = -cw
		while u <= cw + 1e-3 do
			local q = p + n * u
			local f = height(q.X, q.Y, floorRay)
			local i = height(q.X, q.Y, isleRay)
			local tr = height(q.X, q.Y, terrainRay)
			if f and i and FLOOR_HOLES[st.name] and f < i - 1 then
				-- the floor mesh's collision has holes here: the ray falls 2 to 4 studs to a lower piece and the
				-- courses tilt in a zigzag; the island rock just above the floor is the true surface
				f = nil
			end
			if f then
				table.insert(fitPts, { 0, u, f })
			end
			table.insert(tops, { u, math.max(f or -math.huge, i or -math.huge) })
			if tr and not paved(q.X, tr, q.Y) then
				ter = math.max(ter, tr)
			end
			u += math.max(1.2, cw / 5)
		end
		local b, g = 0, 0
		if #fitPts >= 2 then
			-- raised over every sample, so no part of the mesh's own surface shows through; a sample standing well
			-- clear of the rest (a lamp base, a step, a platform edge) is not street and is left out
			local z0, _, pu = fit(fitPts)
			for _ = 1, 2 do
				local sorted = {}
				for _, q in fitPts do
					table.insert(sorted, q[3] - pu * q[2])
				end
				table.sort(sorted)
				local med = sorted[math.ceil(#sorted / 2)]
				local kept = {}
				for _, q in fitPts do
					if q[3] - pu * q[2] - med < 0.35 then
						table.insert(kept, q)
					end
				end
				if #kept >= 2 and #kept < #fitPts then
					fitPts = kept
					z0, _, pu = fit(fitPts)
				end
			end
			if math.abs(pu) > 0.08 then
				-- no street leans like that: a step or platform edge is in the samples; level it on the higher side
				local sorted = {}
				for _, q in fitPts do
					table.insert(sorted, q[3])
				end
				table.sort(sorted)
				z0, pu = sorted[math.ceil(#sorted / 2)], 0
				for _, q in fitPts do
					if q[3] - z0 < 0.35 then
						z0 = math.max(z0, q[3])
					end
				end
			end
			b, g = z0, pu
		elseif #fitPts == 1 then
			b = fitPts[1][3]
		else
			b = -math.huge
		end
		local x = 0
		for _, q in tops do
			x = math.max(x, q[2] - (b + g * q[1]))
		end
		-- the island's collision hulls bridge its hollows, so a ray reads rock well above the rendered rock; the street
		-- mesh was built 0.45 above the island's own heightfield, so only a small rise is ever real
		local st2: Station = { s = s, b = b, g = g, x = math.min(x, ISLE_CAP), kl = nil, kr = nil, ter = ter }
		if kerb then
			for side = -1, 1, 2 do
				local q = p + n * (side * (w / 2 - 0.6))
				local f = height(q.X, q.Y, floorRay)
				local i = height(q.X, q.Y, isleRay)
				local top = if f then math.max(f, (i or -math.huge) - 0.0) else nil
				if side < 0 then
					st2.kl = top
				else
					st2.kr = top
				end
			end
		end
		table.insert(list, st2)
		s += 2
	end
	-- missing floor (a gap in the mesh): borrow the neighbours
	for k, q in list do
		if q.b == -math.huge then
			local prev, nxt = list[k - 1], list[k + 1]
			if prev and prev.b > -math.huge then
				q.b, q.g = prev.b, prev.g
			elseif nxt and nxt.b > -math.huge then
				q.b, q.g = nxt.b, nxt.g
			end
		end
	end
	-- humps of island rock: the street rises over them on a gentle ramp instead of letting them through
	local env = table.create(#list, 0)
	for k, q in list do
		if q.x > 0.02 then
			local reach = math.ceil(q.x / (RAMP * 2))
			for j = math.max(1, k - reach), math.min(#list, k + reach) do
				env[j] = math.max(env[j], q.x - math.abs(j - k) * 2 * RAMP)
			end
		end
	end
	for k, q in list do
		q.x = env[k]
	end
	return list
end

local function stationAt(list: { Station }, s: number): (number, number, number, number?, number?, number)
	local k = math.clamp(s / 2 + 1, 1, #list)
	local i = math.floor(k)
	local j = math.min(#list, i + 1)
	local f = k - i
	local a, b = list[i], list[j]
	local function mix(x: number?, y: number?): number?
		if x and y then
			return x + (y - x) * f
		end
		return x or y
	end
	return a.b + (b.b - a.b) * f,
		a.g + (b.g - a.g) * f,
		a.x + (b.x - a.x) * f,
		mix(a.kl, b.kl),
		mix(a.kr, b.kr),
		math.max(a.ter, b.ter)
end

type Band = { u0: number, u1: number, kind: string }

-- the cross-section of a street, left to right
local function bands(st: any): { Band }
	local w = st.w
	local h = w / 2
	local out: { Band } = {}
	if st.kerb then
		table.insert(out, { u0 = -h - 0.2, u1 = -h + 1.35, kind = "kerb" })
		table.insert(out, { u0 = -h + 1.35, u1 = -h + 2.5, kind = "gutter" })
	else
		table.insert(out, { u0 = -h - 0.1, u1 = -h + 1.2, kind = "edge" })
	end
	local cw = if st.kerb then h - 2.5 else h - 1.2
	if st.kind == "main" then
		local tc = if st.name == "Main Street" then 4.6 else 3.4
		local tw = if st.name == "Main Street" then 2.6 else 2.2
		table.insert(out, { u0 = -cw, u1 = -tc - tw / 2, kind = "cobble" })
		table.insert(out, { u0 = -tc - tw / 2, u1 = -tc + tw / 2, kind = "track" })
		table.insert(out, { u0 = -tc + tw / 2, u1 = tc - tw / 2, kind = "cobble" })
		table.insert(out, { u0 = tc - tw / 2, u1 = tc + tw / 2, kind = "track" })
		table.insert(out, { u0 = tc + tw / 2, u1 = cw, kind = "cobble" })
	elseif st.kind == "bridge" or not st.kerb then
		table.insert(out, { u0 = -cw, u1 = cw, kind = if st.kind == "bridge" then "cobble" else "flag" })
	else
		table.insert(out, { u0 = -cw, u1 = -0.6, kind = "cobble" })
		table.insert(out, { u0 = -0.6, u1 = 0.6, kind = "channel" })
		table.insert(out, { u0 = 0.6, u1 = cw, kind = "cobble" })
	end
	if st.kerb then
		table.insert(out, { u0 = h - 2.5, u1 = h - 1.35, kind = "gutter" })
		table.insert(out, { u0 = h - 1.35, u1 = h + 0.2, kind = "kerb" })
	else
		table.insert(out, { u0 = h - 1.2, u1 = h + 0.1, kind = "edge" })
	end
	return out
end

local stats = { streets = 0, strips = 0, skipped = 0, dropped = 0, stairs = 0, flags = 0, square = 0 }
local corridors: { { line: Line, list: { Station }, st: any } } = {}

local function street(st: any, l: Line)
	local list = survey(st, l)
	table.insert(corridors, { line = l, list = list, st = st })
	local total = l.cum[#l.cum]
	local cross = bands(st)
	local rankLift = 0.012 * (4 - l.rank)
	local s, k, course, sinceBand = 0, 0, 0, 0
	while s < total - 0.3 do
		course += 1
		local isBand = sinceBand >= BAND_EVERY
		local len = BAND
		if isBand then
			sinceBand = 0
		else
			-- a full texture repeat on straight runs, so the stone carries on unbroken; short courses round bends
			local p0 = posAt(l, s)
			local p1 = posAt(l, math.min(total, s + TEX))
			local chord = p1 - p0
			local dev = 0
			if chord.Magnitude > 1e-3 then
				local cu = chord.Unit
				for f = 0.25, 0.75, 0.25 do
					local q = posAt(l, s + TEX * f) - p0
					dev = math.max(dev, math.abs(q.X * cu.Y - q.Y * cu.X))
				end
			end
			-- and the street's own rise and fall must stay a straight line over the course
			local function prof(at: number): number
				local b, _, x = stationAt(list, at)
				return b + x
			end
			local e = math.min(total, s + TEX)
			local za, ze = prof(s), prof(e)
			for f = 0.25, 0.75, 0.25 do
				dev = math.max(dev, math.abs(prof(s + (e - s) * f) - (za + (ze - za) * f)) * 3)
			end
			len = if dev < 0.12 then TEX else STRIP
			-- short courses where another street or a square takes over, so the hand-over leaves no gap
			for f = 0, 1, 0.5 do
				local q, d = posAt(l, math.min(total, s + len * f))
				local side = Vector2.new(-d.Y, d.X) * (st.w / 2)
				if claim(q, l) == "skip" or claim(q + side, l) ~= nil or claim(q - side, l) ~= nil then
					len = 2
					break
				end
			end
			sinceBand += len
		end
		len = math.min(len, total - s)
		local sa, sb = s, s + len
		s = sb
		k += 1
		local pa2, da = posAt(l, sa)
		local pb2, db = posAt(l, sb)
		local chord = pb2 - pa2
		local t2 = if chord.Magnitude > 1e-4 then chord.Unit else da
		-- courses overlap more on bends so the outside of a curve stays closed
		local bend = math.acos(math.clamp(da:Dot(db), -1, 1))
		local curved = bend > 0.004
		local ext = if curved then 0.1 + (st.w / 2 + 0.3) * math.tan(math.min(bend, 0.6) / 2) * 1.2 else 0
		local c2 = (pa2 + pb2) / 2
		local t = Vector3.new(t2.X, 0, t2.Y)
		local n = Vector3.new(-t2.Y, 0, t2.X)
		local c = Vector3.new(c2.X, 0, c2.Y)
		-- every course and piece laps its neighbours a little, a hair higher or lower in turn, so no hairline shows
		local half = len / 2 + ext + 0.04
		local lift = LIFT + rankLift + (k % 2) * LAP
		for _, bd in cross do
			local um = (bd.u0 + bd.u1) / 2
			local mid = c2 + Vector2.new(n.X, n.Z) * um
			local owner = claim(mid, l)
			if owner == "skip" then
				stats.skipped += 1
				continue
			end
			local kind = bd.kind
			-- the foundation's kerb runs on across a side street's mouth, so there it becomes a raised sett threshold
			if owner == "drop" and kind == "kerb" then
				kind = "threshold"
				stats.dropped += 1
			elseif owner == "drop" and (kind == "gutter" or kind == "edge") then
				kind = "sett"
			end
			-- the plane runs through the street's surface at both ends of the course, so courses meet edge to edge
			local bA, gA, xA, _, _, terA = stationAt(list, sa)
			local bB, gB, xB, _, _, terB = stationAt(list, sb)
			local zA, zB = bA + xA, bB + xB
			local pu = (gA + gB) / 2
			local pa = (zB - zA) / math.max(sb - sa, 0.1)
			local z0 = (zA + zB) / 2
			if kind == "kerb" or kind == "threshold" then
				z0 += 0.5
			end
			local here = z0 + pu * um
			if kind ~= "kerb" and kind ~= "threshold" and math.max(terA, terB) > here + 1.5 then
				-- terrain standing well above the street here is something else's ground (a bank, a flight)
				stats.skipped += 1
				continue
			end
			z0 += lift
			local look, name = LOOK.cobble, "Cobble"
			if kind == "kerb" then
				look, name = LOOK.kerb, "Kerb"
				z0 += 0.04
			elseif kind == "gutter" or kind == "channel" then
				look, name = LOOK.sett, "Gutter"
				z0 -= 0.03
			elseif kind == "track" then
				look, name = LOOK.track, "Track"
				z0 += LAP
			elseif kind == "edge" or kind == "sett" or kind == "threshold" then
				look, name = LOOK.sett, if kind == "threshold" then "Threshold" else "Sett"
				if kind == "threshold" then
					z0 += 0.04
				end
			elseif kind == "flag" then
				look, name = LOOK.flag, "Flags"
			end
			if isBand and (kind == "cobble" or kind == "track" or kind == "flag") then
				look, name = LOOK.sett, "Band"
				z0 += 0.01
			end
			planeSlab(name, look, c, t, n, -half, half, bd.u0 - 0.03, bd.u1 + 0.03, z0, pa, pu, k + math.floor(um))
			stats.strips += 1
			if kind == "threshold" then
				-- sett ramps either side, so the old kerb line reads as a raised crossing, not a trip step
				local RISE, RUN = 0.54, 1.6
				local slope = RISE / RUN
				planeSlab(
					"Ramp",
					LOOK.sett,
					c,
					t,
					n,
					-half,
					half,
					bd.u0 - RUN,
					bd.u0,
					z0 - slope * bd.u0,
					pa,
					pu + slope,
					k,
					0.8
				)
				planeSlab(
					"Ramp",
					LOOK.sett,
					c,
					t,
					n,
					-half,
					half,
					bd.u1,
					bd.u1 + RUN,
					z0 + slope * bd.u1,
					pa,
					pu - slope,
					k,
					0.8
				)
			end
			-- an iron drain in each gutter every 30 studs
			if kind == "gutter" and not isBand and course % 3 == 1 then
				local top = Vector3.new(mid.X, z0 + pu * um + 0.04, mid.Y)
				piece(
					"Drain",
					LOOK.drain,
					CFrame.lookAt(top, top + t) * CFrame.new(0, -0.08, 0),
					Vector3.new(0.9, 0.16, 1.9),
					1
				)
			end
		end
	end
	stats.streets += 1
end

-- stairs --------------------------------------------------------------------------------------------------------------
local function stair(wk: any)
	local a = Vector2.new(wk.a[1], wk.a[2])
	local b = Vector2.new(wk.b[1], wk.b[2])
	local t2 = (b - a).Unit
	local t = Vector3.new(t2.X, 0, t2.Y)
	local n = Vector3.new(-t2.Y, 0, t2.X)
	local w = wk.w
	local inset = if wk.rails then 0.04 else 0
	local u0, u1 = -w / 2 + inset, w / 2 - inset
	local treads = wk.treads
	for idx, tr in treads do
		local s0, s1, z = tr[1], tr[2], tr[3]
		if wk.kind == "wallstair" and idx == #treads then
			s1 -= 0.12
		end
		if s1 - s0 < 0.05 then
			continue
		end
		local prev, nxt = treads[idx - 1], treads[idx + 1]
		-- a nosing on each edge that drops to a lower tread, and a block deep enough to face the riser below it
		local lowA = prev and prev[3] < z - 0.05
		local lowB = nxt and nxt[3] < z - 0.05
		local e0 = s0 - (if lowA then 0.12 else 0)
		local e1 = s1 + (if lowB then 0.12 else 0)
		local bottom = z - 0.6
		if lowA then
			bottom = math.min(bottom, prev[3] - 0.3)
		end
		if lowB then
			bottom = math.min(bottom, nxt[3] - 0.3)
		end
		local th = z + 0.08 - bottom
		local c0 = Vector3.new(a.X, 0, a.Y)
		local long = s1 - s0 > 6
		if long then
			-- a landing: flag field with a limestone edge where it drops to a step
			local f0 = if lowA then s0 + 1.2 else e0
			local f1 = if lowB then s1 - 1.2 else e1
			planeSlab("Landing", LOOK.flag, c0, t, n, f0, f1, u0, u1, z + 0.08, 0, 0, idx, th)
			if lowA then
				planeSlab("Nosing", LOOK.step, c0, t, n, e0, f0, u0, u1, z + 0.08, 0, 0, idx, th)
			end
			if lowB then
				planeSlab("Nosing", LOOK.step, c0, t, n, f1, e1, u0, u1, z + 0.08, 0, 0, idx, th)
			end
			stats.stairs += 1
		else
			-- one tread of dressed stones, each its own length and shade
			local u = u0
			local r = Random.new(idx * 7919 + #wk.name)
			while u < u1 - 1e-3 do
				local len = if w <= 8 then u1 - u0 else r:NextNumber(3.2, 6.4)
				local v = math.min(u + len, u1)
				if u1 - v < 1.6 then
					v = u1
				end
				local stone = (stats.stairs % 2) * LAP
				planeSlab(
					"Step",
					LOOK.step,
					c0,
					t,
					n,
					e0,
					e1,
					u - 0.04,
					v + 0.04,
					z + 0.08 + stone,
					0,
					0,
					r:NextInteger(1, 4),
					th
				)
				stats.stairs += 1
				u = v
			end
		end
	end
end

-- squares -------------------------------------------------------------------------------------------------------------
local floorAll = RaycastParams.new()

local function span(poly: { { number } }, x: number): (number?, number?)
	local lo, hi = math.huge, -math.huge
	for n, a in poly do
		local b = poly[n % #poly + 1]
		if (a[1] - x) * (b[1] - x) <= 0 and a[1] ~= b[1] then
			local z = a[2] + (b[2] - a[2]) * (x - a[1]) / (b[1] - a[1])
			lo, hi = math.min(lo, z), math.max(hi, z)
		end
	end
	if lo > hi then
		return nil, nil
	end
	return lo, hi
end

local function shrink(poly: { { number } }, d: number): { Vector2 }
	local cx, cz = 0, 0
	for _, p in poly do
		cx += p[1]
		cz += p[2]
	end
	cx, cz = cx / #poly, cz / #poly
	local out = {}
	for _, p in poly do
		local v = Vector2.new(p[1] - cx, p[2] - cz)
		table.insert(out, Vector2.new(cx, cz) + v - v.Unit * d)
	end
	return out
end

-- the raised coping round a square's edge is left out of a tile's plane; a tile with no field under it is not laid
local quadSlab: (string, Look, number, number, number, number, number?, number?, { Vector2 }?) -> ()
function quadSlab(
	name: string,
	look: Look,
	x0: number,
	x1: number,
	z0: number,
	z1: number,
	tint: number?,
	extra: number?,
	field: { Vector2 }?
)
	local samples = {}
	for _, fx in { 0, 0.25, 0.5, 0.75, 1 } do
		for _, fz in { 0, 0.25, 0.5, 0.75, 1 } do
			local x, z = x0 + (x1 - x0) * fx, z0 + (z1 - z0) * fz
			local y = if field and not inPoly(field, Vector2.new(x, z)) then nil else height(x, z, floorRay)
			if y then
				table.insert(samples, { x - (x0 + x1) / 2, z - (z0 + z1) / 2, y })
			end
		end
	end
	if #samples < 3 then
		return
	end
	local y0, pa, pu = fit(samples)
	if (math.abs(pa) > 0.12 or math.abs(pu) > 0.12) and x1 - x0 > 1.7 then
		-- a step or a kerb inside the tile: lay it as four smaller tiles
		local xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
		for _, q in { { x0, xm, z0, zm }, { xm, x1, z0, zm }, { x0, xm, zm, z1 }, { xm, x1, zm, z1 } } do
			quadSlab(name, look, q[1], q[2], q[3], q[4], tint, extra, field)
		end
		return
	end
	if math.abs(pa) > 0.18 or math.abs(pu) > 0.18 then
		-- still straddling a step or hole at the smallest size: lay it level rather than as a standing shard
		local ys = {}
		for _, p in samples do
			table.insert(ys, p[3])
		end
		table.sort(ys)
		y0, pa, pu = ys[math.ceil(#ys / 2)], 0, 0
	end
	local c = Vector3.new((x0 + x1) / 2, 0, (z0 + z1) / 2)
	planeSlab(
		name,
		look,
		c,
		Vector3.xAxis,
		Vector3.zAxis,
		-(x1 - x0) / 2 - 0.05,
		(x1 - x0) / 2 + 0.05,
		-(z1 - z0) / 2 - 0.05,
		(z1 - z0) / 2 + 0.05,
		y0 + LIFT + 0.1 + (extra or 0),
		pa,
		pu,
		tint
	)
end

local function square(area: any)
	local poly = area.poly
	local x0, x1 = math.huge, -math.huge
	for _, p in poly do
		x0, x1 = math.min(x0, p[1]), math.max(x1, p[1])
	end
	local TILE = 6.4
	local field = shrink(poly, 2.0)
	local x = x0
	local i = 0
	while x < x1 - 0.5 do
		local to = math.min(x + TILE, x1)
		local za, zb = span(poly, (x + to) / 2)
		i += 1
		if za and zb then
			local z = za
			local j = 0
			while z < zb - 0.5 do
				local far = math.min(z + TILE, zb)
				j += 1
				-- a sett border round the field, the field laid in a chequer of two shades
				local border = (z - za) < 3 or (zb - far) < 3 or (x - x0) < 3 or (x1 - to) < 3
				if border then
					quadSlab("SquareBorder", LOOK.sett, x, to, z, far, i + j, ((i + j) % 2) * LAP * 2, field)
				else
					quadSlab(
						"SquareFlags",
						LOOK.square,
						x,
						to,
						z,
						far,
						(i + j) % 2,
						LAP + ((i + j) % 2) * LAP * 2,
						field
					)
				end
				stats.square += 1
				z = far
			end
		end
		x = to
	end
	-- limestone kerb stones over the foundation's raised coping (grow(poly, 0.12) to grow(poly, -1.75), 0.45 up)
	local cx, cz = 0, 0
	for _, p in poly do
		cx += p[1]
		cz += p[2]
	end
	cx, cz = cx / #poly, cz / #poly
	for n, a in poly do
		local b = poly[n % #poly + 1]
		local from, goal = Vector2.new(a[1], a[2]), Vector2.new(b[1], b[2])
		local len = (goal - from).Magnitude
		if len < 0.5 then
			continue
		end
		local dir = (goal - from) / len
		local inward = Vector2.new(-dir.Y, dir.X)
		if inward:Dot(Vector2.new(cx, cz) - from) < 0 then
			inward = -inward
		end
		local steps = math.max(1, math.ceil(len / 3))
		for k = 1, steps do
			local u, v = from:Lerp(goal, (k - 1) / steps), from:Lerp(goal, k / steps)
			local c = (u + v) / 2 + inward * 0.8
			local top = -math.huge
			for _, f in { 0.15, 0.5, 0.85 } do
				local q = u:Lerp(v, f) + inward * 0.8
				top = math.max(top, height(q.X, q.Y, floorRay) or -math.huge)
			end
			if top == -math.huge then
				continue
			end
			local t3 = Vector3.new(dir.X, 0, dir.Y)
			local n3 = Vector3.new(inward.X, 0, inward.Y)
			planeSlab(
				"SquareKerb",
				LOOK.kerb,
				Vector3.new(c.X, 0, c.Y),
				t3,
				n3,
				-(v - u).Magnitude / 2 - 0.25,
				(v - u).Magnitude / 2 + 0.25,
				-1.1,
				1.1,
				top + 0.06 + (k % 2) * 0.02,
				0,
				0,
				k,
				1.4
			)
		end
	end
end

-- the plaza --------------------------------------------------------------------------------------------------------------
-- the round plaza (AsterPlaza, centre 300, -25) is flat flagging inside r 147.5 at 173.4, six ring steps down to an outer
-- ring at 166.9 out to r 178; laid as stacked stone discs, each disc's rim facing the riser below it, with sett rings, a
-- teal-green inlay circle and the four dashed cardinal lines over the field
local PLAZA = Vector3.new(300, 0, -25)
local PLAZA_GREEN: Look = {
	material = Enum.Material.Cobblestone,
	variant = "FA_cobble",
	colours = hexes({ "5E7F72", "67897B", "567569" }),
}

local function disc(name: string, look: Look, r: number, top: number, depth: number, tint: number?)
	local cf = CFrame.new(PLAZA.X, top - depth / 2, PLAZA.Z) * CFrame.Angles(0, 0, math.pi / 2)
	local p = piece(name, look, cf, Vector3.new(depth, r * 2, r * 2), tint)
	p.Shape = Enum.PartType.Cylinder
end

local function plaza()
	local FIELD = 173.4
	-- outer ring and the six ring steps, outermost first
	local steps = {
		{ 178, 166.9 },
		{ 157, 167.82 },
		{ 155.5, 168.75 },
		{ 154, 169.68 },
		{ 152.5, 170.61 },
		{ 151, 171.54 },
		{ 149.5, 172.47 },
	}
	for k, st in steps do
		local below = if k == 1 then st[2] - 1 else steps[k - 1][2]
		disc("PlazaStep", if k == 1 then LOOK.flag else LOOK.step, st[1], st[2] + 0.06, st[2] + 0.06 - below + 0.4, k)
	end
	-- the field: flags with rings laid as discs stacked a hair apart, largest lowest
	local rings = {
		{ 147.5, LOOK.sett },
		{ 145.3, LOOK.square },
		{ 107.2, PLAZA_GREEN },
		{ 105.0, LOOK.square },
		{ 66.0, LOOK.sett },
		{ 63.6, LOOK.square },
		{ 30.0, LOOK.sett },
		{ 28.0, LOOK.square },
	}
	for k, rg in rings do
		local top = FIELD + 0.06 + (k - 1) * 0.02
		disc("PlazaField", rg[2], rg[1], top, top - (FIELD - 1.2), k)
	end
	-- dashed cardinal lines from the inner sett ring to the field's edge
	local lineTop = FIELD + 0.06 + #rings * 0.02 + 0.02
	for q = 0, 3 do
		local ang = q * math.pi / 2
		local dir = Vector3.new(math.cos(ang), 0, math.sin(ang))
		local side = Vector3.new(-dir.Z, 0, dir.X)
		local r = 34
		local k = 0
		while r < 144 do
			local len = math.min(8, 144 - r)
			local c = PLAZA + dir * (r + len / 2)
			planeSlab("PlazaLine", PLAZA_GREEN, c, dir, side, -len / 2, len / 2, -1.2, 1.2, lineTop, 0, 0, k, 0.5)
			k += 1
			r += len + 4
		end
	end
end

-- everything else: a quadtree of flags over the exposed mesh ----------------------------------------------------------
local LOOK_BY_NAME: { { string } } = {
	{ "Cobble", "cobble" },
	{ "Court", "flag" },
	{ "Flag", "flag" },
	{ "Pave", "flag" },
	{ "Kerb", "kerb" },
	{ "Stair", "step" },
	{ "Brick", "brick" },
	{ "Dirt", "dirt" },
	{ "Wall", "kerb" },
	{ "PlazaFloor_Stone5", "sett" },
	{ "PlazaFloor_Stone4", "kerb" },
	{ "PlazaFloor_Stone3", "cobble" },
	{ "PlazaFloor_Stone2", "flag" },
	{ "PlazaFloor_Stone", "square" },
	{ "PlazaFloor_Body", "step" },
	{ "AsterFloor", "flag" },
}

local targets: { [Instance]: string } = {}
local coverParams = RaycastParams.new()

local function lookOf(inst: Instance): string?
	return targets[inst]
end

-- what the ground at a spot is: the look to lay, the height, or nil when it is already textured or under a building
local function probe(x: number, z: number): (string?, number?, Vector3?)
	local r = workspace:Raycast(Vector3.new(x, 520, z), Vector3.new(0, -600, 0), floorAll)
	if not r then
		return nil, nil, nil
	end
	local look = lookOf(r.Instance)
	if not look or r.Normal.Y < 0.85 then
		return nil, nil, nil
	end
	local u = workspace:Raycast(r.Position + Vector3.new(0, 0.3, 0), Vector3.new(0, 30, 0), coverParams)
	if u and u.Instance:IsA("BasePart") then
		local sz = u.Instance.Size
		if u.Instance.CanCollide and sz.X * sz.Z > 150 then
			return nil, nil, nil
		end
	end
	return look, r.Position.Y, r.Normal
end

local function layFlags(look: string, x0: number, z0: number, size: number, y0: number, pa: number, pu: number)
	local c = Vector3.new(x0 + size / 2, 0, z0 + size / 2)
	local h = size / 2 + 0.05
	local checker = (math.floor(x0 / size) + math.floor(z0 / size)) % 2 * LAP
	planeSlab(
		"Flags",
		LOOK[look],
		c,
		Vector3.xAxis,
		Vector3.zAxis,
		-h,
		h,
		-h,
		h,
		y0 + FILL_LIFT + checker,
		pa,
		pu,
		math.floor(x0 / size) + math.floor(z0 / size) * 3,
		0.9
	)
	stats.flags += 1
end

-- small cells wait here and are merged along rows into runs that share one plane before any part is made
type Cell = { look: string, x0: number, z0: number, y0: number, pa: number, pu: number }
local pending: { Cell } = {}

local function flushCells()
	local rows: { [string]: { Cell } } = {}
	for _, c in pending do
		local key = c.look .. ":" .. c.z0
		rows[key] = rows[key] or {}
		table.insert(rows[key], c)
	end
	for _, row in rows do
		table.sort(row, function(a, b)
			return a.x0 < b.x0
		end)
		local i = 1
		local runs = 0
		while i <= #row do
			local first = row[i]
			local j = i
			-- corner heights of every cell in the run, as samples for one plane
			local function corners(c: Cell, into: { { number } })
				local h = MIN_CELL / 2
				for _, d in { { -h, -h }, { h, -h }, { -h, h }, { h, h } } do
					local cx = c.x0 + h + d[1]
					local cz = c.z0 + h + d[2]
					table.insert(into, { cx, cz, c.y0 + c.pa * d[1] + c.pu * d[2] })
				end
			end
			local samples = {}
			corners(first, samples)
			while j < #row and row[j + 1].x0 - row[j].x0 < MIN_CELL + 0.01 and (j - i + 2) * MIN_CELL <= 16 do
				local trial = table.clone(samples)
				corners(row[j + 1], trial)
				local x0 = first.x0
				local mx = x0 + (j - i + 2) * MIN_CELL / 2
				local mz = first.z0 + MIN_CELL / 2
				local local_ = {}
				for _, q in trial do
					table.insert(local_, { q[1] - mx, q[2] - mz, q[3] })
				end
				local y0, pa, pu = fit(local_)
				local worst = 0
				for _, q in local_ do
					worst = math.max(worst, (y0 + pa * q[1] + pu * q[2]) - q[3])
				end
				if worst > 0.08 then
					break
				end
				samples = trial
				j += 1
			end
			local n = j - i + 1
			local mx = first.x0 + n * MIN_CELL / 2
			local mz = first.z0 + MIN_CELL / 2
			local local_ = {}
			for _, q in samples do
				table.insert(local_, { q[1] - mx, q[2] - mz, q[3] })
			end
			local y0, pa, pu = fit(local_)
			planeSlab(
				"Flags",
				LOOK[first.look],
				Vector3.new(mx, 0, mz),
				Vector3.xAxis,
				Vector3.zAxis,
				-n * MIN_CELL / 2 - 0.05,
				n * MIN_CELL / 2 + 0.05,
				-MIN_CELL / 2 - 0.05,
				MIN_CELL / 2 + 0.05,
				y0 + FILL_LIFT + ((math.floor(first.z0 / MIN_CELL) + runs) % 2) * LAP,
				pa,
				pu,
				math.floor(first.x0 / 4) + math.floor(first.z0 / 2),
				0.9
			)
			stats.flags += 1
			runs += 1
			i = j + 1
		end
	end
	pending = {}
end

local function cover(x0: number, z0: number, size: number, depth: number)
	-- sampled on a lattice inside the block; a block is laid whole when it is one look on one plane, small blocks
	-- at an edge or a pattern change go to the look most of them show
	local step = if size >= 8 then 2 else 1
	local samples = {}
	local votes: { [string]: number } = {}
	local count, hits = 0, 0
	local o = step / 2
	local xx = x0 + o
	while xx < x0 + size do
		local zz = z0 + o
		while zz < z0 + size do
			count += 1
			local lk, y = probe(xx, zz)
			if lk and y then
				hits += 1
				votes[lk] = (votes[lk] or 0) + 1
				table.insert(samples, { xx - (x0 + size / 2), zz - (z0 + size / 2), y })
			end
			zz += step
		end
		xx += step
	end
	if hits == 0 then
		return
	end
	local look, best, kinds = "flag", 0, 0
	for k, v in votes do
		kinds += 1
		if v > best then
			look, best = k, v
		end
	end
	local function spread(y0: number, pa: number, pu: number): number
		local worst = 0
		for _, q in samples do
			worst = math.max(worst, (y0 + pa * q[1] + pu * q[2]) - q[3])
		end
		return worst
	end
	if size <= MIN_CELL then
		if hits * 2 < count then
			return
		end
		local y0, pa, pu = 0, 0, 0
		if #samples >= 3 then
			y0, pa, pu = fit(samples)
		else
			for _, q in samples do
				y0 = math.max(y0, q[3])
			end
		end
		if #samples >= 3 and (spread(y0, pa, pu) > 0.35 or math.abs(pa) > 0.2 or math.abs(pu) > 0.2) and depth <= 6 then
			-- a step edge runs through the cell: lay only the higher part's cells
			for _, q in samples do
				if (y0 + pa * q[1] + pu * q[2]) - q[3] < 0.2 then
					local cx = x0 + size / 2 + q[1] - 0.5
					local cz = z0 + size / 2 + q[2] - 0.5
					layFlags(look, cx, cz, 1, q[3], 0, 0)
				end
			end
			return
		end
		table.insert(pending, { look = look, x0 = x0, z0 = z0, y0 = y0, pa = pa, pu = pu })
		return
	end
	if kinds == 1 and hits == count and #samples >= 4 then
		local y0, pa, pu = fit(samples)
		if spread(y0, pa, pu) <= PLANE_TOL and math.abs(pa) <= 0.2 and math.abs(pu) <= 0.2 then
			layFlags(look, x0, z0, size, y0, pa, pu)
			return
		end
	end
	local h = size / 2
	for _, d in { { 0, 0 }, { h, 0 }, { 0, h }, { h, h } } do
		cover(x0 + d[1], z0 + d[2], h, depth + 1)
	end
end

function AsterPaving.fill(bounds: { number }?): number
	setupRays()
	targets = {}
	local include: { Instance } = {}
	for _, f in floors do
		targets[f] = "flag"
		table.insert(include, f)
	end
	for _, c in workspace.AsterDenseGround:GetChildren() do
		local skip = false
		for _, word in { "Water", "Glow", "Props", "Fountain", "Well", "Wall" } do
			if string.find(c.Name, word, 1, true) then
				skip = true
			end
		end
		for _, pair in if skip then {} else LOOK_BY_NAME do
			if string.find(c.Name, pair[1], 1, true) then
				targets[c] = pair[2]
				break
			end
		end
		table.insert(include, c)
	end
	for _, c in workspace.AsterPlaza:GetChildren() do
		if string.find(c.Name, "PlazaFloor_Stone") or c.Name == "PlazaFloor_Body" then
			for _, pair in LOOK_BY_NAME do
				if string.find(c.Name, pair[1], 1, true) then
					targets[c] = pair[2]
					break
				end
			end
			table.insert(include, c)
		end
	end
	-- the island is left out: its collision hulls bridge hollows and would hide floor that is in plain sight
	for _, n in { "AsterPaving" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(include, m)
		end
	end
	table.insert(include, workspace.Terrain)
	floorAll.FilterType = Enum.RaycastFilterType.Include
	floorAll.FilterDescendantsInstances = include
	local excl = table.clone(include)
	for _, n in
		{ "AsterGarden", "AsterGreen", "AsterDenseGreen", "AsterBanners", "Camera", "AsterFoundation", "AsterIsle" }
	do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(excl, m)
		end
	end
	coverParams.FilterType = Enum.RaycastFilterType.Exclude
	coverParams.FilterDescendantsInstances = excl
	local b = bounds or { -1300, -620, 1100, 560 }
	local before = stats.flags
	local B = 16
	local t0 = os.clock()
	local x = b[1]
	while x < b[3] do
		local z = b[2]
		while z < b[4] do
			cover(x, z, B, 0)
			z += B
			if os.clock() - t0 > 0.2 then
				task.wait()
				t0 = os.clock()
			end
		end
		x += B
	end
	flushCells()
	return stats.flags - before
end

-- the dense quarter's stair flights and their side walls: every upright face clad in dressed stone ------------------
-- each mesh is scanned with level rays from its four sides on a 1-stud lattice; faces that stand square to an axis are
-- grouped by plane and laid as merged rectangles a hair proud of the face
local function clad(mesh: BasePart, look: Look): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { mesh }
	local cf, size = mesh.CFrame, mesh.Size
	local lo, hi = cf.Position - size / 2, cf.Position + size / 2
	local reach = math.max(size.X, size.Z) * 2 + 8
	local C = 0.5
	local made = 0
	for _, dir in { Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis } do
		local alongZ = dir.X ~= 0
		local start = cf.Position - dir * (reach / 2)
		-- depths of every face square to the ray along the line at (y, a), inner faces as well as the first one met
		-- rays run against collision hulls, and a ray that starts inside a hull misses its faces, so rays start from a row
		-- of origins across the mesh and every face square to the ray is collected
		local thick = if alongZ then size.X else size.Z
		local function faces(y: number, a: number): { number }
			local found = {}
			local k = -2
			while k <= thick + 2 do
				local o = start + dir * (reach / 2 - thick / 2 - 2 + k)
				o = if alongZ then Vector3.new(o.X, y, a) else Vector3.new(a, y, o.Z)
				local r = workspace:Raycast(o, dir * 2.5, params)
				if r and r.Normal:Dot(-dir) > 0.98 then
					local v = if alongZ then r.Position.X else r.Position.Z
					local dup = false
					for _, w in found do
						if math.abs(w - v) < 0.05 then
							dup = true
						end
					end
					if not dup then
						table.insert(found, v)
					end
				end
				k += 2
			end
			return found
		end
		local planes: { [number]: { [number]: { [number]: boolean } } } = {}
		local outer: { [number]: number } = {}
		local sign = dir.X + dir.Z
		local a0 = if alongZ then lo.Z else lo.X
		local a1 = if alongZ then hi.Z else hi.X
		local y = math.floor(lo.Y / C) * C
		while y < hi.Y do
			local a = math.floor(a0 / C) * C
			while a < a1 do
				-- a cell is clad only where all four of its corners lie on the same face: nothing pokes past an edge
				local f1 = faces(y + 0.04, a + 0.04)
				if #f1 > 0 then
					local f2 = faces(y + C - 0.04, a + 0.04)
					local f3 = faces(y + 0.04, a + C - 0.04)
					local f4 = faces(y + C - 0.04, a + C - 0.04)
					local function near(list: { number }, v: number): boolean
						for _, w in list do
							if math.abs(w - v) < 0.12 then
								return true
							end
						end
						return false
					end
					for _, v in f1 do
						-- planes are keyed to a 0.5-stud grid of depth, so a face that wanders slightly stays one face
						local d = math.floor(v * 2 + 0.5)
						if near(f2, v) and near(f3, v) and near(f4, v) then
							if outer[d] == nil or v * sign < outer[d] * sign then
								outer[d] = v
							end
							planes[d] = planes[d] or {}
							local row = math.floor(y / C + 0.5)
							planes[d][row] = planes[d][row] or {}
							planes[d][row][math.floor(a / C + 0.5)] = true
						end
					end
				end
				a += C
			end
			y += C
		end
		for d, rows in planes do
			local depth = outer[d]
			-- runs of cells per row, then runs with the same span stacked across consecutive rows into one stone face
			local open: { [string]: { r0: number, r1: number, u0: number, u1: number } } = {}
			local rects = {}
			local rowKeys = {}
			for row in rows do
				table.insert(rowKeys, row)
			end
			table.sort(rowKeys)
			for _, row in rowKeys do
				local cells = rows[row]
				local keys = {}
				for k in cells do
					table.insert(keys, k)
				end
				table.sort(keys)
				local seen = {}
				local i = 1
				while i <= #keys do
					local j = i
					while j < #keys and keys[j + 1] == keys[j] + 1 do
						j += 1
					end
					local id = keys[i] .. ":" .. keys[j]
					seen[id] = true
					local o = open[id]
					if o and o.r1 == row - 1 then
						o.r1 = row
					else
						if o then
							table.insert(rects, o)
						end
						open[id] = { r0 = row, r1 = row, u0 = keys[i], u1 = keys[j] }
					end
					i = j + 1
				end
				for id, o in open do
					if not seen[id] and o.r1 < row then
						table.insert(rects, o)
						open[id] = nil
					end
				end
			end
			for _, o in open do
				table.insert(rects, o)
			end
			for _, o in rects do
				local u0, u1 = o.u0 * C, (o.u1 + 1) * C
				local y0, y1 = o.r0 * C, (o.r1 + 1) * C
				local mid, yc = (u0 + u1) / 2, (y0 + y1) / 2
				local pos = if alongZ
					then Vector3.new(depth - dir.X * 0.06, yc, mid)
					else Vector3.new(mid, yc, depth - dir.Z * 0.06)
				local len, tall = u1 - u0 + 0.02, y1 - y0 + 0.02
				local sz = if alongZ then Vector3.new(0.1, tall, len) else Vector3.new(len, tall, 0.1)
				piece("Cladding", look, CFrame.new(pos), sz, d)
				made += 1
			end
		end
		task.wait()
	end
	return made
end

function AsterPaving.cladDense(): number
	local n = 0
	for _, c in workspace.AsterDenseGround:GetChildren() do
		if c:IsA("BasePart") and (string.find(c.Name, "_Wall_%d") or string.find(c.Name, "_Stair_%d")) then
			n += clad(c, if string.find(c.Name, "Stair") then LOOK.step else LOOK.ashlar)
		end
	end
	return n
end

-- terrain under the stone ---------------------------------------------------------------------------------------------
local function lowerTerrain(entry: { line: Line, list: { Station }, st: any })
	local l, list, st = entry.line, entry.list, entry.st
	local t = workspace.Terrain
	local half = st.w / 2 - 0.5
	local lo2, hi2 = l.lo - Vector2.one * (st.w / 2 + 4), l.hi + Vector2.one * (st.w / 2 + 4)
	local i0, i1 = math.floor(lo2.X / 4), math.ceil(hi2.X / 4)
	local j0, j1 = math.floor(lo2.Y / 4), math.ceil(hi2.Y / 4)
	for tj = j0, j1, 32 do
		for ti = i0, i1, 32 do
			local ti1, tj1 = math.min(ti + 31, i1), math.min(tj + 31, j1)
			local want: { [number]: number } = {}
			local ylo, yhi = math.huge, -math.huge
			for j = tj, tj1 do
				for i = ti, ti1 do
					local p = Vector2.new((i + 0.5) * 4, (j + 0.5) * 4)
					local lat, alongside = across(l, p)
					if not alongside or math.abs(lat) > half then
						continue
					end
					if inSquare(p) then
						continue
					end
					-- the street height here: nearest station along the line
					local best, bs = math.huge, 0
					for _, q in list do
						local pp = posAt(l, q.s)
						local d = (pp - p).Magnitude
						if d < best then
							best, bs = d, q.s
						end
					end
					local b, g, x, _, _, ter = stationAt(list, bs)
					local top = b + g * lat + x + LIFT
					if ter > top + 1.5 then
						continue
					end
					want[(i - ti) * 1000 + (j - tj)] = top - 0.9
					ylo, yhi = math.min(ylo, top), math.max(yhi, top)
				end
			end
			if ylo == math.huge then
				continue
			end
			local y0 = math.floor((ylo - 16) / 4) * 4
			local y1 = math.ceil((yhi + 12) / 4) * 4
			local region = Region3.new(Vector3.new(ti * 4, y0, tj * 4), Vector3.new((ti1 + 1) * 4, y1, (tj1 + 1) * 4))
			local v = t:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" }) :: any
			local mi, occ = v.SolidMaterialIndex, v.SolidOccupancy
			local changed = false
			for xx = 1, v.Size.X do
				for zz = 1, v.Size.Z do
					local target = want[(xx - 1) * 1000 + (zz - 1)]
					if not target then
						continue
					end
					-- a voxel's surface renders half a voxel above its occupancy level
					local lvl = target - 2
					for yy = 1, v.Size.Y do
						local vy = y0 + (yy - 1) * 4
						if mi[xx][yy][zz] == 0 or occ[xx][yy][zz] == 0 then
							continue
						end
						if vy >= lvl then
							mi[xx][yy][zz] = 0
							occ[xx][yy][zz] = 0
							changed = true
						elseif vy + 4 > lvl then
							local o = math.max(0, (lvl - vy) / 4)
							if o < occ[xx][yy][zz] then
								occ[xx][yy][zz] = o
								if o == 0 then
									mi[xx][yy][zz] = 0
								end
								changed = true
							end
						end
					end
				end
			end
			if changed then
				t:WriteVoxelChannels(region, 4, { SolidMaterialIndex = mi, SolidOccupancy = occ })
			end
			task.wait()
		end
	end
end

-- merging and collision -----------------------------------------------------------------------------------------------
-- pieces that share a look, a thickness, an orientation and a plane and that meet edge to edge become one piece: the
-- material texture carries the stone pattern, so a 3-stud flag and a 40-stud run of flags look the same
local MERGE_MAX = 96
local MERGE_SKIP = { Drain = true, Ramp = true }

type Rect = { part: BasePart, a0: number, a1: number, b0: number, b1: number, d: number, area: number }

local function q(v: number, s: number): number
	return math.floor(v / s + 0.5)
end

local function mergeGroup(list: { Rect }, alongA: boolean): ({ Rect }, number)
	local buckets: { [string]: { Rect } } = {}
	for _, r in list do
		local key = if alongA then q(r.b0, 0.05) .. ":" .. q(r.b1, 0.05) else q(r.a0, 0.05) .. ":" .. q(r.a1, 0.05)
		buckets[key] = buckets[key] or {}
		table.insert(buckets[key], r)
	end
	local out, merges = {}, 0
	for _, b in buckets do
		table.sort(b, function(x, y)
			return if alongA then x.a0 < y.a0 else x.b0 < y.b0
		end)
		local cur: Rect? = nil
		for _, r in b do
			if cur then
				local c = cur :: Rect
				local touches = if alongA then r.a0 <= c.a1 + 0.02 else r.b0 <= c.b1 + 0.02
				local long = if alongA then math.max(c.a1, r.a1) - c.a0 else math.max(c.b1, r.b1) - c.b0
				if touches and long <= MERGE_MAX then
					if alongA then
						c.a1 = math.max(c.a1, r.a1)
					else
						c.b1 = math.max(c.b1, r.b1)
					end
					if r.area > c.area then
						c.part.Color = r.part.Color
					end
					c.area += r.area
					c.d = math.max(c.d, r.d)
					r.part:Destroy()
					merges += 1
					continue
				end
				table.insert(out, c)
			end
			cur = r
		end
		if cur then
			table.insert(out, cur)
		end
	end
	return out, merges
end

function AsterPaving.consolidate(model: Model?): { [string]: number }
	local target = model or workspace:FindFirstChild("AsterPaving") :: Model
	local before = 0
	local groups: { [string]: { Rect } } = {}
	local axes: { [string]: { Vector3 } } = {}
	for _, p in target:GetChildren() do
		if not p:IsA("Part") or p.Shape ~= Enum.PartType.Block or MERGE_SKIP[p.Name] then
			continue
		end
		before += 1
		local cf, s = p.CFrame, p.Size
		local v = { cf.XVector, cf.YVector, cf.ZVector }
		local sz = { s.X, s.Y, s.Z }
		local k = if s.Y <= s.X and s.Y <= s.Z then 2 elseif s.X <= s.Z then 1 else 3
		local i = if k == 1 then 2 else 1
		local j = if k == 3 then 2 else 3
		local vi, vj, vn = v[i], v[j], v[k]
		local rot = ""
		for _, vec in { vi, vj, vn } do
			rot ..= q(vec.X, 0.0005) .. "," .. q(vec.Y, 0.0005) .. "," .. q(vec.Z, 0.0005) .. ";"
		end
		local pos = cf.Position
		local d = vn:Dot(pos)
		local key = table.concat({
			p.Name,
			p.Material.Name,
			p.MaterialVariant,
			tostring(q(sz[k], 0.01)),
			rot,
			tostring(q(d, 0.03)),
		}, "|")
		if not groups[key] then
			groups[key] = {}
			axes[key] = { vi, vj, vn, Vector3.new(i, j, k) }
		end
		local a, b = vi:Dot(pos), vj:Dot(pos)
		table.insert(groups[key], {
			part = p,
			a0 = a - sz[i] / 2,
			a1 = a + sz[i] / 2,
			b0 = b - sz[j] / 2,
			b1 = b + sz[j] / 2,
			d = d,
			area = sz[i] * sz[j],
		})
	end
	local merges = 0
	local t0 = os.clock()
	for key, list in groups do
		if #list < 2 then
			continue
		end
		local cur = list
		for _ = 1, 3 do
			local m1, m2
			cur, m1 = mergeGroup(cur, true)
			cur, m2 = mergeGroup(cur, false)
			merges += m1 + m2
			if m1 + m2 == 0 then
				break
			end
		end
		local ax = axes[key]
		local vi, vj, vn, idx = ax[1], ax[2], ax[3], ax[4]
		for _, r in cur do
			local p = r.part
			local s = p.Size
			local sz = { s.X, s.Y, s.Z }
			sz[idx.X] = r.a1 - r.a0
			sz[idx.Y] = r.b1 - r.b0
			local pos = vi * ((r.a0 + r.a1) / 2) + vj * ((r.b0 + r.b1) / 2) + vn * r.d
			local rot = p.CFrame - p.CFrame.Position
			p.Size = Vector3.new(sz[1], sz[2], sz[3])
			p.CFrame = rot + pos
		end
		if os.clock() - t0 > 0.2 then
			task.wait()
			t0 = os.clock()
		end
	end
	return { before = before, merges = merges, after = #target:GetChildren() }
end

-- the floor meshes themselves take the stone material ---------------------------------------------------------------
-- a MeshPart shows its Material once its TextureID is cleared, so the foundation floors, the dense quarter's ground,
-- walls and stairs and the plaza's stone rings carry the stone texture directly instead of thousands of flag and
-- cladding parts laid over them. The old atlas is kept in attributes; undressMeshes() puts it back.
local DRESS_COLOUR: { [string]: string } = {
	flag = "D5CEBE",
	cobble = "C3B7A1",
	kerb = "B9AD97",
	step = "B9AD97",
	sett = "BDB19B",
	square = "CDBFA5",
	brick = "C9644A",
	dirt = "8C7A5C",
	ashlar = "C3B7A1",
}

local function dressTargets(): { [BasePart]: string }
	local out: { [BasePart]: string } = {}
	for _, c in workspace.AsterFoundation:GetChildren() do
		if c:IsA("MeshPart") and string.sub(c.Name, 1, 10) == "AsterFloor" then
			out[c] = "flag"
		end
	end
	for _, c in workspace.AsterDenseGround:GetChildren() do
		if not c:IsA("MeshPart") then
			continue
		end
		local skip = false
		for _, word in { "Water", "Glow", "Props", "Fountain", "Well" } do
			if string.find(c.Name, word, 1, true) then
				skip = true
			end
		end
		if skip then
			continue
		end
		if string.find(c.Name, "_Wall_%d") then
			out[c] = "ashlar"
			continue
		end
		for _, pair in LOOK_BY_NAME do
			if string.find(c.Name, pair[1], 1, true) then
				out[c] = pair[2]
				break
			end
		end
	end
	for _, c in workspace.AsterPlaza:GetChildren() do
		-- PlazaFloor_Body also holds the planter soil and the tree trunks, so it keeps its atlas
		if c:IsA("MeshPart") and string.find(c.Name, "PlazaFloor_Stone") then
			for _, pair in LOOK_BY_NAME do
				if string.find(c.Name, pair[1], 1, true) then
					out[c] = pair[2]
					break
				end
			end
		end
	end
	return out
end

function AsterPaving.dressMeshes(): number
	local n = 0
	for mesh, look in dressTargets() do
		local lk = LOOK[look]
		if not lk then
			continue
		end
		if mesh:GetAttribute("PaveOrigTextureID") == nil then
			mesh:SetAttribute("PaveOrigTextureID", mesh.TextureID)
			mesh:SetAttribute("PaveOrigMaterial", mesh.Material.Name)
			mesh:SetAttribute("PaveOrigVariant", mesh.MaterialVariant)
			mesh:SetAttribute("PaveOrigColor", mesh.Color)
		end
		mesh.TextureID = ""
		mesh.Material = lk.material
		mesh.MaterialVariant = lk.variant
		mesh.Color = Color3.fromHex(DRESS_COLOUR[look] or lk.colours[1]:ToHex())
		n += 1
	end
	return n
end

function AsterPaving.undressMeshes(): number
	local n = 0
	for mesh in dressTargets() do
		local tex = mesh:GetAttribute("PaveOrigTextureID")
		if tex == nil then
			continue
		end
		mesh.TextureID = tex
		mesh.Material = (Enum.Material :: any)[mesh:GetAttribute("PaveOrigMaterial")]
		mesh.MaterialVariant = mesh:GetAttribute("PaveOrigVariant") or ""
		mesh.Color = mesh:GetAttribute("PaveOrigColor")
		for _, a in { "PaveOrigTextureID", "PaveOrigMaterial", "PaveOrigVariant", "PaveOrigColor" } do
			mesh:SetAttribute(a, nil)
		end
		n += 1
	end
	return n
end

-- a piece lying on collidable ground within a hair needs no collision of its own; raised stone (kerbs, steps, ramps, the
-- odd piece bridging a hollow) keeps it so the feet stay on the stone
local KEEP_SOLID = {
	Kerb = true,
	SquareKerb = true,
	Threshold = true,
	Ramp = true,
	Step = true,
	Nosing = true,
	Landing = true,
	PlazaStep = true,
}

function AsterPaving.collision(model: Model?): { [string]: number }
	local target = model or workspace:FindFirstChild("AsterPaving") :: Model
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { target }
	local function solidBelow(top: Vector3): number?
		local o = top + Vector3.new(0, 1.5, 0)
		for _ = 1, 8 do
			local r = workspace:Raycast(o, Vector3.new(0, -6, 0), params)
			if not r then
				return nil
			end
			if r.Instance == workspace.Terrain or (r.Instance :: BasePart).CanCollide then
				return r.Position.Y
			end
			o = r.Position - Vector3.new(0, 0.01, 0)
		end
		return nil
	end
	local kept, off = 0, 0
	local t0 = os.clock()
	for _, p in target:GetChildren() do
		if not p:IsA("BasePart") then
			continue
		end
		p.CanTouch = false
		p.CastShadow = false
		if KEEP_SOLID[p.Name] or p.Name == "Cladding" then
			p.CanCollide = p.Name ~= "Cladding"
			if p.CanCollide then
				kept += 1
			else
				off += 1
			end
			continue
		end
		local cf, s = p.CFrame, p.Size
		local flat = cf.YVector.Y > 0.9 and s.Y <= math.min(s.X, s.Z)
		local ok = flat
		if flat then
			local hx, hz = math.max(s.X / 2 - 0.3, 0), math.max(s.Z / 2 - 0.3, 0)
			for _, c in { { 0, 0 }, { hx, hz }, { -hx, hz }, { hx, -hz }, { -hx, -hz } } do
				local top = cf * Vector3.new(c[1], s.Y / 2, c[2])
				local y = solidBelow(top)
				-- feet stand on the collider below, so more than a few hundredths shows as sunk shoes
				if not y or math.abs(top.Y - y) > 0.08 then
					ok = false
					break
				end
			end
		end
		p.CanCollide = not ok
		if ok then
			off += 1
		else
			kept += 1
		end
		if os.clock() - t0 > 0.2 then
			task.wait()
			t0 = os.clock()
		end
	end
	return { solid = kept, ghost = off }
end

function AsterPaving.backup(): string
	local old = ServerStorage:FindFirstChild("HomelandOld") or Instance.new("Folder")
	old.Name = "HomelandOld"
	old.Parent = ServerStorage
	local n = 1
	while old:FindFirstChild("AsterPavingTerrainV" .. n) do
		n += 1
	end
	local region = Region3int16.new(Vector3int16.new(-330, 4, -160), Vector3int16.new(280, 75, 145))
	local copy = workspace.Terrain:CopyRegion(region)
	copy.Name = "AsterPavingTerrainV" .. n
	copy.Parent = old
	return copy.Name
end

local function prepare()
	setupRays()
	lines, squares, stairsFoot, corridors = {}, {}, {}, {}
	for _, st in Data.streets do
		table.insert(lines, lineOf(st))
	end
	for _, a in Garden.areas do
		if a.kind == "square" then
			local poly = {}
			for _, p in a.poly do
				table.insert(poly, Vector2.new(p[1], p[2]))
			end
			table.insert(squares, poly)
		end
	end
	for _, wk in Data.walks do
		local a = Vector2.new(wk.a[1], wk.a[2])
		local b = Vector2.new(wk.b[1], wk.b[2])
		local t = (b - a).Unit
		local s0, s1 = math.huge, -math.huge
		for _, tr in wk.treads do
			s0, s1 = math.min(s0, tr[1]), math.max(s1, tr[2])
		end
		table.insert(stairsFoot, { c = a + t * ((s0 + s1) / 2), t = t, half = wk.w / 2, len = s1 - s0 })
	end
end

-- terrain under every street corridor lowered again (AsterGarden's repaint and AsterSeam raise it over the stone)
function AsterPaving.lowerCorridors(): number
	prepare()
	corridors = {}
	local saved = root
	root = Instance.new("Model")
	for n, st in Data.streets do
		table.insert(corridors, { line = lines[n], list = survey(st, lines[n]), st = st })
		task.wait()
	end
	root:Destroy()
	root = saved
	for _, e in corridors do
		lowerTerrain(e)
	end
	return #corridors
end

-- squares re-laid on one smooth surface through the rendered ground --------------------------------------------------
-- square tiles were fitted to the floor mesh's collision hull, which bridges hollows and has holes, so where the ground
-- under a square changed from floor mesh to island rock the tiles stepped 0.2 to 0.8 and rock showed between them; this
-- fits a quadratic surface to the rendered floor and rock (read from the meshes themselves), raises it over the highest
-- rendered point of the field and lays every tile of the square on it
-- Harbour Quay and Castle Forecourt each lie on one even slope, but their polys take in the foot of a wall or stair
-- (raw spread 1.9 and 8.3 studs), which left single flags sunk 3.5 or raised a stud: those two are fitted robustly,
-- dropping samples more than ROBUST_TOL off the surface, and are laid only if ROBUST_SHARE of the field stays on it
local SMOOTH_SQUARES: { [string]: boolean } = {
	["Well Court"] = true,
	["Market Square"] = true,
	["Guild Yard"] = true,
	["Barracks Yard"] = true,
	["Cathedral Forecourt"] = true,
	["Harbour Quay"] = true,
	["Castle Forecourt"] = true,
}
local ROBUST_SQUARES: { [string]: boolean } = { ["Harbour Quay"] = true, ["Castle Forecourt"] = true }
local ROBUST_TOL = 0.6
local ROBUST_SHARE = 0.8

function AsterPaving.smoothSquares(model: Model?, names: { [string]: boolean }?): { [string]: any }
	local m = model or workspace:FindFirstChild("AsterPaving") :: Model
	local want = names or SMOOTH_SQUARES
	local AssetService = game:GetService("AssetService")
	local meshes: { [string]: any } = {}
	local ground: { MeshPart } = {}
	for _, c in workspace.AsterFoundation:GetChildren() do
		if c:IsA("MeshPart") and string.sub(c.Name, 1, 10) == "AsterFloor" then
			table.insert(ground, c)
		end
	end
	for _, c in workspace.AsterIsle:GetChildren() do
		if c:IsA("MeshPart") and c.Transparency < 1 then
			table.insert(ground, c)
		end
	end
	local function rendered(x: number, z: number): number?
		local best: number? = nil
		for _, mp in ground do
			local cf, sz = mp.CFrame, mp.Size
			local ext = sz.Magnitude / 2
			if math.abs(x - cf.X) > ext or math.abs(z - cf.Z) > ext then
				continue
			end
			local em = meshes[mp.MeshId]
			if em == nil then
				local ok, made = pcall(function()
					return AssetService:CreateEditableMeshAsync(Content.fromUri(mp.MeshId), { FixedSize = true })
				end)
				em = if ok then made else false
				meshes[mp.MeshId] = em
			end
			if not em then
				continue
			end
			local scale = sz / mp.MeshSize
			local o = cf:PointToObjectSpace(Vector3.new(x, cf.Y + ext + 5, z)) / scale
			local d = cf:VectorToObjectSpace(Vector3.new(0, -(2 * ext + 10), 0)) / scale
			local face, at = em:RaycastLocal(o, d)
			if face then
				local y = cf:PointToWorldSpace(at * scale).Y
				if not best or y > best then
					best = y
				end
			end
		end
		return best
	end
	local out: { [string]: any } = {}
	for _, a in Garden.areas do
		if a.kind ~= "square" or not want[a.name] then
			continue
		end
		local poly = a.poly
		local polyV: { Vector2 } = {}
		local x0, x1, cx, cz = math.huge, -math.huge, 0, 0
		for _, p in poly do
			table.insert(polyV, Vector2.new(p[1], p[2]))
			x0, x1 = math.min(x0, p[1]), math.max(x1, p[1])
			cx += p[1]
			cz += p[2]
		end
		cx, cz = cx / #poly, cz / #poly
		local field = shrink(poly, 2.0)
		-- least squares y = c1 + c2 u + c3 v + c4 u^2 + c5 u v + c6 v^2, u and v in tens of studs from the centre
		local samples = {}
		local zLo, zHi = math.huge, -math.huge
		for _, p in poly do
			zLo, zHi = math.min(zLo, p[2]), math.max(zHi, p[2])
		end
		for x = x0 + 1, x1 - 1, 2 do
			for z = zLo + 1, zHi - 1, 2 do
				if inPoly(field, Vector2.new(x, z)) then
					local y = rendered(x, z)
					if y then
						table.insert(samples, { (x - cx) / 10, (z - cz) / 10, y })
					end
				end
			end
		end
		if #samples < 12 then
			out[a.name] = "too few samples"
			continue
		end
		local function fitSurface(list: { { number } }): { number }
			local N: { { number } } = {}
			for r = 1, 6 do
				N[r] = table.create(7, 0)
			end
			for _, s in list do
				local u, v = s[1], s[2]
				local f = { 1, u, v, u * u, u * v, v * v }
				for r = 1, 6 do
					for c = 1, 6 do
						N[r][c] += f[r] * f[c]
					end
					N[r][7] += f[r] * s[3]
				end
			end
			for c = 1, 6 do
				local piv = c
				for r = c + 1, 6 do
					if math.abs(N[r][c]) > math.abs(N[piv][c]) then
						piv = r
					end
				end
				N[c], N[piv] = N[piv], N[c]
				for r = 1, 6 do
					if r ~= c and N[c][c] ~= 0 then
						local k = N[r][c] / N[c][c]
						for cc = c, 7 do
							N[r][cc] -= k * N[c][cc]
						end
					end
				end
			end
			local fitted: { number } = {}
			for r = 1, 6 do
				fitted[r] = N[r][7] / N[r][r]
			end
			return fitted
		end
		local co = fitSurface(samples)
		local function surf(x: number, z: number): number
			local u, v = (x - cx) / 10, (z - cz) / 10
			return co[1] + co[2] * u + co[3] * v + co[4] * u * u + co[5] * u * v + co[6] * v * v
		end
		if ROBUST_SQUARES[a.name] then
			-- the field is one slope, but the poly also takes in the foot of a wall or stair: drop samples well off the
			-- fit and refit, and only go on when nearly all of the field lies on the one surface
			local total = #samples
			for _ = 1, 3 do
				local keep = {}
				for _, s in samples do
					if math.abs(s[3] - surf(s[1] * 10 + cx, s[2] * 10 + cz)) <= ROBUST_TOL then
						table.insert(keep, s)
					end
				end
				samples = keep
				co = fitSurface(samples)
			end
			if #samples < total * ROBUST_SHARE then
				out[a.name] = string.format("skipped, only %d of %d samples on one surface", #samples, total)
				continue
			end
		end
		local raise, low = 0, 0
		for _, s in samples do
			local r = s[3] - surf(s[1] * 10 + cx, s[2] * 10 + cz)
			raise = math.max(raise, r)
			low = math.min(low, r)
		end
		if raise - low > 1.6 then
			-- a real step or terrace inside the square: one surface would float over it, leave the square alone
			out[a.name] = string.format("skipped, ground spread %.2f", raise - low)
			continue
		end
		local moved = 0
		for _, p in m:GetChildren() do
			if not p:IsA("BasePart") or (p.Name ~= "SquareFlags" and p.Name ~= "SquareBorder") then
				continue
			end
			local pc = p.Position
			if not inPoly(polyV, Vector2.new(pc.X, pc.Z)) then
				continue
			end
			-- the chequer: neighbouring tiles differ by a hair so their lapped edges never flicker
			local za = span(poly, pc.X) or zLo
			local i = math.floor((pc.X - x0) / 6.4)
			local j = math.floor((pc.Z - za) / 6.4)
			local sub = 0
			if math.min(p.Size.X, p.Size.Z) < 5 then
				sub = (math.floor((pc.X - x0) / 3.2) + math.floor((pc.Z - za) / 3.2)) % 2
			end
			local level = ((i + j) % 2) * 2 + sub
			local extra = LAP * level + (if p.Name == "SquareFlags" then LAP / 2 else 0)
			-- the tile's own plane through the surface at its four corners
			-- the footprint on the ground, so laying a tile twice gives the same tile
			local rv, lv = p.CFrame.RightVector, p.CFrame.LookVector
			local hx = p.Size.X / 2 * Vector2.new(rv.X, rv.Z).Magnitude
			local hz = p.Size.Z / 2 * Vector2.new(lv.X, lv.Z).Magnitude
			local ys = {}
			for _, c in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
				table.insert(ys, surf(pc.X + c[1] * hx, pc.Z + c[2] * hz))
			end
			local yc = (ys[1] + ys[2] + ys[3] + ys[4]) / 4
			local pa = ((ys[2] + ys[4]) - (ys[1] + ys[3])) / (4 * hx)
			local pu = ((ys[3] + ys[4]) - (ys[1] + ys[2])) / (4 * hz)
			local top = yc + raise + LIFT + 0.1 + extra
			local tt = (Vector3.xAxis + Vector3.yAxis * pa).Unit
			local nn = (Vector3.zAxis + Vector3.yAxis * pu).Unit
			local up = nn:Cross(tt).Unit
			if up.Y < 0 then
				up = -up
			end
			p.Size = Vector3.new(2 * hx * math.sqrt(1 + pa * pa), p.Size.Y, 2 * hz * math.sqrt(1 + pu * pu))
			p.CFrame = CFrame.fromMatrix(Vector3.new(pc.X, top, pc.Z) - up * (p.Size.Y / 2), tt, up)
			moved += 1
		end
		-- the limestone kerb round the edge stays at least 0.3 proud of the tiles beside it
		local lifted = 0
		for _, p in m:GetChildren() do
			if not p:IsA("BasePart") or p.Name ~= "SquareKerb" then
				continue
			end
			local pc = p.Position
			local in2 = Vector2.new(cx - pc.X, cz - pc.Z)
			if in2.Magnitude < 1e-3 or not inPoly(polyV, Vector2.new(pc.X, pc.Z)) then
				continue
			end
			local q = Vector2.new(pc.X, pc.Z) + in2.Unit * 1.8
			if inPoly(polyV, q) then
				local kerbTop = (p.CFrame * Vector3.new(0, p.Size.Y / 2, 0)).Y
				local want2 = surf(q.X, q.Y) + raise + LIFT + 0.1 + LAP * 4 + 0.3
				if want2 > kerbTop then
					p.CFrame += Vector3.new(0, want2 - kerbTop, 0)
					lifted += 1
				end
			end
		end
		out[a.name] = string.format(
			"tiles %d raise %.2f spread %.2f samples %d kerbs lifted %d",
			moved,
			raise,
			raise - low,
			#samples,
			lifted
		)
	end
	for _, em in meshes do
		if em then
			em:Destroy()
		end
	end
	return out
end

-- grass voxels within 1.5 studs under the stone grew blades up through the joins: each one takes the commonest
-- non-grass slot of its neighbours (the street's own cobble or ground slot), occupancy kept. Raycasts report custom
-- cobble slots as Grass, so the slot index is read from the voxel itself. Applied 2026-12-22 (38 voxels, nearly all
-- along the Barracks Yard edge; backup ServerStorage.HomelandOld.A1cGrassUnderPavingV1 lists cell and old slot).
local GRASS_SLOTS: { [number]: boolean } =
	{ [2] = true, [19] = true, [27] = true, [28] = true, [37] = true, [43] = true, [52] = true, [53] = true }

function AsterPaving.groundUnderPaving(model: Model?): number
	local terrain = workspace.Terrain
	local m = model or workspace:FindFirstChild("AsterPaving") :: Model
	local onlyTerrain = RaycastParams.new()
	onlyTerrain.FilterType = Enum.RaycastFilterType.Include
	onlyTerrain.FilterDescendantsInstances = { terrain }
	local cells: { [string]: Vector3 } = {}
	for i, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 and p.CFrame.UpVector.Y > 0.9 then
			local sx, sz = p.Size.X, p.Size.Z
			local nx, nz = math.max(1, math.floor(sx / 3)), math.max(1, math.floor(sz / 3))
			for a = 1, nx do
				for b = 1, nz do
					local top = p.CFrame:PointToWorldSpace(
						Vector3.new((a - 0.5) / nx * sx - sx / 2, p.Size.Y / 2, (b - 0.5) / nz * sz - sz / 2)
					)
					local r = workspace:Raycast(top + Vector3.new(0, 0.02, 0), Vector3.new(0, -(p.Size.Y + 1.5), 0), onlyTerrain)
					if r then
						local c = Vector3.new(
							math.floor(r.Position.X / 4),
							math.floor((r.Position.Y - 0.01) / 4),
							math.floor(r.Position.Z / 4)
						)
						cells[tostring(c)] = c
					end
				end
			end
		end
		if i % 3000 == 0 then
			task.wait()
		end
	end
	local changed = 0
	for _, c in cells do
		-- the hit voxel and the one under it, so a surface just over a voxel boundary is still caught
		local reg = Region3.new((c - Vector3.new(1, 1, 1)) * 4, (c + Vector3.new(2, 1, 2)) * 4)
		local ch = terrain:ReadVoxelChannels(reg, 4, { "SolidMaterialIndex", "SolidOccupancy", "LiquidOccupancy" }) :: any
		local idx, occ = ch.SolidMaterialIndex, ch.SolidOccupancy
		local dirty = false
		for y = 1, 2 do
			if GRASS_SLOTS[idx[2][y][2]] then
				local count: { [number]: number } = {}
				for a = 1, 3 do
					for b = 1, 2 do
						for k = 1, 3 do
							local j = idx[a][b][k]
							if j > 1 and not GRASS_SLOTS[j] and occ[a][b][k] > 0 then
								count[j] = (count[j] or 0) + 1
							end
						end
					end
				end
				local best, most = 14, 0
				for j, n in count do
					if n > most then
						best, most = j, n
					end
				end
				idx[2][y][2] = best
				dirty = true
				changed += 1
			end
		end
		if dirty then
			terrain:WriteVoxelChannels(
				reg,
				4,
				{ SolidMaterialIndex = idx, SolidOccupancy = occ, LiquidOccupancy = ch.LiquidOccupancy }
			)
		end
	end
	return changed
end

-- door steps: where the lane was raised over the foot of a house's stair, the door's front riser stood 2.5 studs proud
-- of the paving and the only way up was a narrow side flight. Each entry adds front treads in ashlar across
-- the riser (laterals l0..l1 from the door point, riser at `riser` studs out, `n` equal risers up to `top`).
-- workspace.AsterDoorSteps, one Model per door; rerunning replaces it.
local DOOR_STEPS = {
	{ door = 53, l0 = -1.3, l1 = 4.2, riser = -0.82, n = 3, tread = 1.2 },
}

function AsterPaving.doorSteps(): number
	local old = workspace:FindFirstChild("AsterDoorSteps")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Model")
	root.Name = "AsterDoorSteps"
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Exclude
	rays.FilterDescendantsInstances = { root }
	rays.RespectCanCollide = true
	local placed = 0
	for _, e in DOOR_STEPS do
		local d = Garden.doors[e.door]
		local face = Vector3.new(d[3], 0, d[4]).Unit
		local lat = Vector3.new(-face.Z, 0, face.X)
		local mid = Vector3.new(d[1], 0, d[2]) + lat * ((e.l0 + e.l1) / 2)
		local width = e.l1 - e.l0
		-- the landing top just inside the riser and the lane just outside the lowest tread
		local topHit = workspace:Raycast(mid + face * (e.riser - 0.4) + Vector3.new(0, 400, 0), Vector3.new(0, -400, 0), rays)
		local footHit = workspace:Raycast(
			mid + face * (e.riser + e.tread * (e.n - 1) + 0.3) + Vector3.new(0, 400, 0),
			Vector3.new(0, -400, 0),
			rays
		)
		if not topHit or not footHit then
			continue
		end
		local top, foot = topHit.Position.Y, footHit.Position.Y
		local rise = (top - foot) / e.n
		local m = Instance.new("Model")
		m.Name = "DoorSteps_" .. e.door
		for s = 1, e.n - 1 do
			-- tread s runs from the riser out to its own nosing, sunk half a stud into the lane
			local depth = e.tread * (e.n - s)
			local h = rise * s + 0.5
			local c = mid + face * (e.riser + depth / 2)
			local p = Instance.new("Part")
			p.Name = "Tread"
			p.Anchored = true
			p.CanTouch = false
			p.Size = Vector3.new(width, h, depth)
			p.CFrame = CFrame.fromMatrix(Vector3.new(c.X, foot - 0.5 + h / 2, c.Z), lat, Vector3.yAxis)
			-- dressed ashlar like the house's own pale stair, not the lane's darker step setts
			p.Material = LOOK.ashlar.material
			p.Color = LOOK.ashlar.colours[1]
			p.TopSurface = Enum.SurfaceType.Smooth
			p.BottomSurface = Enum.SurfaceType.Smooth
			p.Parent = m
			placed += 1
		end
		m.Parent = root
	end
	root.Parent = workspace
	return placed
end

-- fill and clad are the old part-by-part passes; the floor meshes now carry the material themselves (dressMeshes)
function AsterPaving.build(opts: { fill: boolean?, clad: boolean?, terrain: boolean? }?): { [string]: number }
	local o = opts or {}
	prepare()
	for k in stats do
		stats[k] = 0
	end
	local old = workspace:FindFirstChild("AsterPaving")
	if old then
		old:Destroy()
	end
	root = Instance.new("Model")
	root.Name = "AsterPaving"
	root.Parent = workspace
	for n, st in Data.streets do
		street(st, lines[n])
		task.wait()
	end
	for _, wk in Data.walks do
		stair(wk)
	end
	task.wait()
	for _, a in Garden.areas do
		if a.kind == "square" then
			square(a)
			task.wait()
		end
	end
	plaza()
	AsterPaving.smoothSquares(root)
	if o.terrain ~= false then
		for _, e in corridors do
			lowerTerrain(e)
		end
	end
	AsterPaving.dressMeshes()
	if o.fill then
		AsterPaving.fill()
	end
	if o.clad then
		AsterPaving.cladDense()
	end
	local out = table.clone(stats) :: any
	local merged = AsterPaving.consolidate(root)
	local solid = AsterPaving.collision(root)
	out.merges = merged.merges
	out.solid = solid.solid
	out.bevels = AsterPaving.bevelJoins(root)
	out.parts = #root:GetChildren()
	return out
end

-- where a course ends above the next one (a slope change, or paving running onto a lower floor) its end face shows as a
-- short dark dash; a thin wedge of the same stone over that face turns the step into a chamfer
local BEVEL_KINDS = { Cobble = true, Track = true, Gutter = true, Band = true, Sett = true, Flags = true }
function AsterPaving.bevelJoins(model: Model?): number
	local m = model or workspace:FindFirstChild("AsterPaving") :: Model
	for _, p in m:GetChildren() do
		if p.Name == "JoinBevel" then
			p:Destroy()
		end
	end
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Exclude
	rays.FilterDescendantsInstances = { workspace.CurrentCamera }
	rays.RespectCanCollide = false
	local made = 0
	local list = m:GetChildren()
	for i, p in list do
		if p:IsA("Part") and BEVEL_KINDS[p.Name] then
			for _, sgn in { 1, -1 } do
				local cf = p.CFrame
				local endTop = cf:PointToWorldSpace(Vector3.new(sgn * p.Size.X / 2, p.Size.Y / 2, 0))
				local beyond = cf:PointToWorldSpace(Vector3.new(sgn * (p.Size.X / 2 + 0.15), p.Size.Y / 2, 0))
				local hit = workspace:Raycast(beyond + Vector3.new(0, 3, 0), Vector3.new(0, -6, 0), rays)
				if hit and hit.Instance ~= p then
					local d = endTop.Y - hit.Position.Y
					if d > 0.035 and d < 0.7 then
						local out = cf.RightVector * sgn
						local up = cf.UpVector
						local h = d + 0.012
						local len = math.clamp(d * 5, 0.35, 1.5)
						local w = Instance.new("WedgePart")
						w.Name = "JoinBevel"
						w.Anchored = true
						w.CanCollide = false
						w.CanTouch = false
						w.CanQuery = false
						w.CastShadow = false
						w.Material = p.Material
						w.MaterialVariant = p.MaterialVariant
						w.Color = p.Color
						w.Size = Vector3.new(p.Size.Z, h, len)
						local centre = endTop + out * (len / 2) - up * (h / 2)
						w.CFrame = CFrame.lookAt(centre, centre + out, up)
						w.Parent = m
						made += 1
					end
				end
			end
		end
		if i % 1500 == 0 then
			task.wait()
		end
	end
	return made
end

-- one street (and nothing else) rebuilt into workspace.AsterPaving, for checking a change
function AsterPaving.street(name: string): number
	prepare()
	root = workspace:FindFirstChild("AsterPaving") :: any
	for n, st in Data.streets do
		if st.name == name then
			street(st, lines[n])
		end
	end
	return stats.strips
end

return AsterPaving
