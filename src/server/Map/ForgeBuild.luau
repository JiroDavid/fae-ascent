--!nonstrict
-- Studio-only generator: rebuilds the Forge Mountains island from the plan in art/plan/forge_heightmap.py.
-- Same rules and the same hash noise as the Python plan, so the preview picture is what gets built. Constants live in ForgeData (generated).
-- Run from Studio: local F = require(game.ServerScriptService.Server.Map.ForgeBuild); F.clear(); F.build()
local D = require(script.Parent.ForgeData)

local ForgeBuild = {}

local Terrain = workspace.Terrain
local M = Enum.Material
local CELL, HALF, R, BOTTOM = 4, 1120, 760, -48
local N = HALF * 2 // CELL
local CH = 64
local MOD = 2147483647
local UX, UZ = D.UX, D.UZ
ForgeBuild.Centre = Vector3.new(2060, 0, -3900)

local function sm(a, b, v)
	local t = math.clamp((v - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

local function lerp(a, b, t)
	return a + (b - a) * t
end

local function lat(xi, zi)
	local h = (xi * 73856093 + zi * 19349663 + 1013904223) % MOD
	for _ = 1, 3 do
		h = (h * 48271) % MOD
	end
	return h / MOD
end

local function vnoise(x, z)
	local xi, zi = math.floor(x), math.floor(z)
	local fx, fz = x - xi, z - zi
	fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
	local a, b, c, d = lat(xi, zi), lat(xi + 1, zi), lat(xi, zi + 1), lat(xi + 1, zi + 1)
	return (lerp(lerp(a, b, fx), lerp(c, d, fx), fz) - 0.5) * 2
end

local function fbm(x, z, scale, seed, oct)
	local s, amp, f = 0, 1, 1 / scale
	for i = 0, oct - 1 do
		s += vnoise(x * f + seed * 17.3 + i * 31.7, z * f + seed * 9.1 - i * 12.9) * amp
		amp *= 0.5
		f *= 2.05
	end
	return s
end

local function ridged(x, z, scale, seed, oct)
	local s, amp, f = 0, 1, 1 / scale
	for i = 0, oct - 1 do
		s += (1 - math.abs(vnoise(x * f + seed * 17.3 + i * 31.7, z * f + seed * 9.1 - i * 12.9))) * amp
		amp *= 0.5
		f *= 2.05
	end
	return s / 1.9
end

local function seg(px, pz, pts)
	local best, along, total, run = 1e9, 0, 0, 0
	for i = 1, #pts - 1 do
		total += math.sqrt((pts[i + 1][1] - pts[i][1]) ^ 2 + (pts[i + 1][2] - pts[i][2]) ^ 2)
	end
	for i = 1, #pts - 1 do
		local ax, az, bx, bz = pts[i][1], pts[i][2], pts[i + 1][1], pts[i + 1][2]
		local vx, vz = bx - ax, bz - az
		local ln = math.sqrt(vx * vx + vz * vz)
		local t = math.clamp(((px - ax) * vx + (pz - az) * vz) / (ln * ln), 0, 1)
		local d = math.sqrt((px - ax - vx * t) ^ 2 + (pz - az - vz * t) ^ 2)
		if d < best then
			best, along = d, (run + ln * t) / total
		end
		run += ln
	end
	return best, along
end

local function toXZ(A, B)
	local a, b = A * R, B * R
	return -UX * a + -UZ * b, -UZ * a + UX * b
end

local function fromXZ(x, z)
	return -(x * UX + z * UZ) / R, (-x * UZ + z * UX) / R
end

local DOCK = D.DockAngle
local POOL = D.Pool

-- ground, roof underside (nil = open), lava, crater, A, B, inland distance, road, mountain top
local function sample(x, z)
	local A, B = fromXZ(x, z)
	local r = math.sqrt(x * x + z * z)
	local ang = math.atan2(z, x)
	local gap = math.abs(math.atan2(math.sin(ang - DOCK), math.cos(ang - DOCK)))
	local edge = R * (1 + fbm(math.cos(ang) * 100, math.sin(ang) * 100, 62, 3, 4) * 0.2) - 70 * math.exp(-(gap / 0.2) ^ 2)
	local inl = edge - r + fbm(x, z, 140, 9, 3) * 30

	local top = 38 + fbm(x, z, 300, 2, 3) * 16
	local h
	if inl < 0 then
		h = math.max(-70, -3 + inl * 0.22)
	else
		h = lerp(-3, top + 10, sm(4, 56, inl))
		h += math.abs(fbm(x, z, 22, 5, 2)) * 10 * (1 - sm(15, 90, inl))
	end

	local rl = math.sqrt(((A + 0.70) / 0.31) ^ 2 + (B / 0.50) ^ 2) / (1 + fbm(x, z, 70, 14, 3) * 0.55 + fbm(x, z, 190, 41, 2) * 0.3)
	local w1 = (1 - sm(0.82, 1.0, rl)) * sm(10, 70, inl)
	local steps = 6
	local t1 = 8 + sm(-0.92, -0.46, A) * 26 + fbm(x, z, 40, 16, 2) * 2
	t1 = math.floor(t1 / steps) * steps + sm(0, 1, (t1 / steps) % 1) * steps
	h = lerp(h, t1, w1)
	local qn = math.sqrt(((A + 0.97) / 0.13) ^ 2 + (B / 0.15) ^ 2) / (1 + fbm(x, z, 30, 17, 2) * 0.25)
	local q = (1 - sm(0.7, 1.0, qn)) * sm(0, 25, inl)
	h = lerp(h, 6.0, q)

	local w2 = sm(-0.52, -0.44, A) * (1 - sm(0.00, 0.08, A)) * (1 - sm(0.24, 0.50, math.abs(B)))
	local t2 = lerp(34, 150, sm(-0.48, 0.02, A))
	h = lerp(h, t2, w2)
	local rd, ralong = seg(x, z, D.Road)
	local road = 0
	if rd < 26 and w2 > 0.05 then
		h = lerp(h, lerp(34, 150, ralong), 1 - sm(14, 30, rd))
		road = 1 - sm(14, 20, rd)
	end

	local d = math.sqrt((A - 0.34) ^ 2 + (B * 1.05) ^ 2)
	local cone = 430 * math.max(0, 1 - d / 0.82) ^ 1.1
	cone += ridged(x, z, 150, 6, 3) * 70 * sm(0.18, 0.5, d) * (1 - sm(0.6, 0.85, d))
	cone *= sm(-0.5, -0.05, A)
	local ground = if cone > 0 and cone > h then cone else h
	local roadH = lerp(34, 150, math.min(1, ralong))
	if A > -0.17 and A < -0.02 then
		local val = (1 - sm(0.07, 0.16, math.abs(B))) * sm(-0.17, -0.11, A)
		ground = lerp(ground, lerp(130, 150, sm(-0.12, 0.06, A)), val)
	end
	if A < -0.02 and rd < 44 then
		ground = lerp(ground, roadH, 1 - sm(14, 44, rd))
	end

	local wob = 1 + fbm(x, z, 38, 21, 3) * 0.16 + fbm(x, z, 120, 22, 2) * 0.10
	local rn = math.sqrt(((A - 0.34) / 0.27) ^ 2 + ((B - 0.0) / 0.25) ^ 2) / wob
	local roof = nil
	local mtop = ground
	if rn < 1.0 then
		local floorH = 150 + sm(0, 1, rn) * 8
		floorH = math.floor(floorH / 10) * 10 + sm(0, 1, (floorH / 10) % 1) * 10
		ground = lerp(ground, floorH, 1 - sm(0.93, 1.0, rn))
		local ring = sm(0.55, 0.95, rn)
		local tier = math.floor(ring * 5) / 5 * 46 + sm(0, 1, (ring * 5) % 1) * 9
		ground += tier * (1 - sm(0.94, 1.0, rn))
		local rb = ground + 52 + 60 * math.sqrt(math.max(0, 1 - rn * rn))
		if mtop - rb >= 24 and rn > 0.52 + fbm(x, z, 60, 23, 2) * 0.07 + fbm(x, z, 26, 24, 2) * 0.06 then
			roof = rb
		end
	end

	if rn < 2.2 then
		local rbn = if rn < 1.0 then ground + 52 + 60 * math.sqrt(math.max(0, 1 - rn * rn)) else ground + 52
		mtop = math.min(mtop, lerp(rbn + 30, mtop, sm(0.5, 2.2, rn)))
		if rn >= 1.0 then
			ground = math.min(ground, mtop)
		end
	end

	local tw = math.abs(B) / (1 + fbm(x, z, 16, 25, 3) * 0.3)
	if A > -0.02 and A < 0.10 and tw < 0.06 then
		local cut = 1 - sm(0.035, 0.06, tw)
		ground = lerp(ground, 150.0, cut)
		local arch = 150 + 36 + 28 * math.sqrt(math.max(0, 1 - (tw / 0.06) ^ 2)) + fbm(x, z, 14, 27, 3) * 12
		if mtop - arch >= 24 and cut > 0.5 then
			roof = arch
		end
	end

	local lava = false
	for i, flow in D.LavaFlows do
		local dd, along = seg(x + fbm(x, z, 90, i, 2) * 30, z + fbm(x, z, 90, i + 4, 2) * 30, flow)
		local width = 5 + along * 9
		if dd < width * 2 then
			ground -= (1 - sm(width * 0.4, width * 2, dd)) * 9
			if dd < width and ground > -1 then
				lava = true
			end
		end
	end

	local pd = math.sqrt((x - POOL[1]) ^ 2 + (z - POOL[2]) ^ 2)
	if pd < POOL[3] * 1.5 and rn < 0.75 then
		ground -= (1 - sm(POOL[3] * 0.5, POOL[3] * 1.5, pd)) * 8
		if pd < POOL[3] then
			lava = true
		end
	end

	local crater = 0
	for _, c in D.Craters do
		local cd = math.sqrt((x - c[1]) ^ 2 + (z - c[2]) ^ 2)
		local cr = c[3]
		if cd < cr * 1.6 then
			local rim = sm(cr * 1.6, cr * 1.0, cd)
			local bowl = 1 - sm(cr * 0.2, cr * 1.0, cd)
			ground += rim * 6 - bowl * 38
			crater = math.max(crater, 1 - sm(cr * 0.7, cr * 1.2, cd))
			if cd < cr * 0.55 then
				lava = true
			end
		end
	end

	for _, s in D.Stacks do
		local sd = math.sqrt((x - s[1]) ^ 2 + (z - s[2]) ^ 2)
		if sd < s[3] * 2 then
			local w = 1 + fbm(x, z, 18, 12, 2) * 0.25
			local hh = s[4] * math.max(0, 1 - sd / (s[3] * w)) ^ 0.6 - 3
			if hh > ground then
				ground = hh
			end
		end
	end

	return ground, roof, lava, crater, A, B, inl, road, mtop
end

ForgeBuild.sample = sample

local function classify(h, slope, lava, crater, A, B, inl, hasRoof, road)
	if h < 0.5 and inl < 0 then
		return "water"
	end
	if crater > 0.3 or (lava and h > -1) then
		return "lava"
	end
	if A < -0.82 and math.abs(B) < 0.16 and h > 3 and h < 10 then
		return "quay"
	end
	if road > 0.5 and slope < 0.7 then
		return "cobble"
	end
	local landing = math.sqrt(((A + 0.70) / 0.34) ^ 2 + (B / 0.52) ^ 2) / (1 + fbm(A * 760, B * 760, 70, 14, 3) * 0.45 + fbm(A * 760, B * 760, 190, 41, 2) * 0.25) < 1.0
	if landing and slope < 0.6 then
		return "cobble"
	end
	if slope > 1.0 then
		return "rock"
	end
	if slope < 0.28 and (landing or hasRoof or (A > 0 and h > 140)) then
		if landing or (A > 0 and h > 140 and h < 175) then
			return "cobble"
		end
		return "slate"
	end
	return "basalt"
end

local SURFACE = {
	water = { M.Basalt, M.Basalt },
	lava = { M.CrackedLava, M.Basalt },
	quay = { M.Asphalt, M.Basalt },
	cobble = { M.Cobblestone, M.Basalt },
	slate = { M.Slate, M.Basalt },
	rock = { M.Rock, M.Rock },
	basalt = { M.Basalt, M.Basalt },
}

-- Empties the old island area and refills the sea there.
function ForgeBuild.clear()
	local c = ForgeBuild.Centre
	local half, tile = 1600, 400
	for x = -half, half - tile, tile do
		for z = -half, half - tile, tile do
			local cx, cz = c.X + x + tile / 2, c.Z + z + tile / 2
			Terrain:FillBlock(CFrame.new(cx, (BOTTOM + 560) / 2, cz), Vector3.new(tile, 560 - BOTTOM, tile), M.Air)
			Terrain:FillBlock(CFrame.new(cx, BOTTOM / 2, cz), Vector3.new(tile, -BOTTOM, tile), M.Water)
		end
		task.wait()
	end
end

function ForgeBuild.build()
	local c = ForgeBuild.Centre
	local G, RF, TP, LV, CR, AA, BB, IN, RD = {}, {}, {}, {}, {}, {}, {}, {}, {}
	for j = 1, N do
		local z = -HALF + (j - 0.5) * CELL
		for i = 1, N do
			local x = -HALF + (i - 0.5) * CELL
			local g, rf, lv, cr, A, B, inl, rd, tp = sample(x, z)
			local k = (j - 1) * N + i
			G[k], RF[k], TP[k], LV[k], CR[k], AA[k], BB[k], IN[k], RD[k] = g, rf or -1, tp, lv, cr, A, B, inl, rd
		end
		if j % 6 == 0 then
			task.wait()
		end
	end

	local function slopeAt(i, j)
		local ia, ib = math.max(i - 1, 1), math.min(i + 1, N)
		local ja, jb = math.max(j - 1, 1), math.min(j + 1, N)
		local gx = (G[(j - 1) * N + ib] - G[(j - 1) * N + ia]) / ((ib - ia) * CELL)
		local gz = (G[(jb - 1) * N + i] - G[(ja - 1) * N + i]) / ((jb - ja) * CELL)
		return math.sqrt(gx * gx + gz * gz)
	end

	local function topSlopeAt(i, j)
		local ia, ib = math.max(i - 1, 1), math.min(i + 1, N)
		local ja, jb = math.max(j - 1, 1), math.min(j + 1, N)
		local gx = (TP[(j - 1) * N + ib] - TP[(j - 1) * N + ia]) / ((ib - ia) * CELL)
		local gz = (TP[(jb - 1) * N + i] - TP[(ja - 1) * N + i]) / ((jb - ja) * CELL)
		return math.sqrt(gx * gx + gz * gz)
	end

	local written, peak = 0, 0
	for j0 = 1, N, CH do
		for i0 = 1, N, CH do
			local nx, nz = math.min(CH, N - i0 + 1), math.min(CH, N - j0 + 1)
			local high = 24
			for jj = 0, nz - 1 do
				for ii = 0, nx - 1 do
					local k = (j0 + jj - 1) * N + (i0 + ii)
					high = math.max(high, G[k], if RF[k] >= 0 then TP[k] else 0)
				end
			end
			peak = math.max(peak, high)
			local ny = math.ceil((high - BOTTOM) / CELL) + 2
			local mats, occs = table.create(nx), table.create(nx)
			for ix = 1, nx do
				mats[ix], occs[ix] = table.create(ny), table.create(ny)
				for iy = 1, ny do
					mats[ix][iy], occs[ix][iy] = table.create(nz, M.Air), table.create(nz, 0)
				end
			end
			for iz = 1, nz do
				for ix = 1, nx do
					local i, j = i0 + ix - 1, j0 + iz - 1
					local k = (j - 1) * N + i
					local cls = classify(G[k], slopeAt(i, j), LV[k], CR[k], AA[k], BB[k], IN[k], RF[k] >= 0, RD[k])
					local sMat, uMat = SURFACE[cls][1], SURFACE[cls][2]
					local g, rf, tp = G[k], RF[k], TP[k]
					local tMat, tuMat = sMat, uMat
					if RF[k] >= 0 then
						local tc = classify(TP[k], topSlopeAt(i, j), false, 0, AA[k], BB[k], IN[k], false, 0)
						tMat, tuMat = SURFACE[tc][1], SURFACE[tc][2]
					end
					for iy = 1, ny do
						local low = BOTTOM + (iy - 1) * CELL
						local mat, occ = M.Air, 0
						local lo = math.clamp((g - low) / CELL, 0, 1)
						if rf < 0 then
							if lo > 0.02 then
								mat, occ = if g - low > 14 then uMat else sMat, lo
							elseif low < 0 then
								mat, occ = M.Water, math.clamp(-low / CELL, 0, 1)
							end
						else
							local hi = math.clamp((low + CELL - rf) / CELL, 0, 1) * math.clamp((tp - low) / CELL, 0, 1)
							if lo > 0.02 and lo >= hi then
								mat, occ = if g - low > 14 then uMat else sMat, lo
							elseif hi > 0.02 then
								mat, occ = if tp - low > 14 then tuMat else tMat, hi
							end
						end
						mats[ix][iy][iz] = mat
						occs[ix][iy][iz] = occ
					end
				end
			end
			local x0 = c.X - HALF + (i0 - 1) * CELL
			local z0 = c.Z - HALF + (j0 - 1) * CELL
			Terrain:WriteVoxels(Region3.new(Vector3.new(x0, BOTTOM, z0), Vector3.new(x0 + nx * CELL, BOTTOM + ny * CELL, z0 + nz * CELL)), CELL, mats, occs)
			written += 1
			task.wait()
		end
	end
	return `Forge: {written} chunks, peak {math.floor(peak)}`
end

return ForgeBuild
