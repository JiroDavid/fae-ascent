--!nonstrict
-- Studio-only: writes a heightfield island into Terrain. A shape module gives sample(x, z) -> ground, class and a SURFACE table.
-- Run from Studio: local T = require(...IslandTerrain); T.clear(centre); T.build(shape)
local Terrain = workspace.Terrain
local M = Enum.Material
local CELL, BOTTOM, CH = 4, -48, 64

local IslandTerrain = {}

function IslandTerrain.clear(centre, reach)
	local half, tile = reach or 1700, 425
	for x = -half, half - tile, tile do
		for z = -half, half - tile, tile do
			local cx, cz = centre.X + x + tile / 2, centre.Z + z + tile / 2
			Terrain:FillBlock(CFrame.new(cx, (BOTTOM + 900) / 2, cz), Vector3.new(tile, 900 - BOTTOM, tile), M.Air)
			Terrain:FillBlock(CFrame.new(cx, BOTTOM / 2, cz), Vector3.new(tile, -BOTTOM, tile), M.Water)
		end
		task.wait()
	end
end

-- shape.Centre, shape.sample(x, z) -> ground, info (table passed to shape.classify), shape.classify(ground, slope, info) -> key, shape.SURFACE[key] = { top, under }
function IslandTerrain.build(shape)
	local c = shape.Centre
	local HALF = shape.Half or 1120
	local N = HALF * 2 // CELL
	local G, INFO = {}, {}
	for j = 1, N do
		local z = -HALF + (j - 0.5) * CELL
		for i = 1, N do
			local x = -HALF + (i - 0.5) * CELL
			local g, info = shape.sample(x, z)
			G[(j - 1) * N + i], INFO[(j - 1) * N + i] = g, info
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
	local peak = 0
	for j0 = 1, N, CH do
		for i0 = 1, N, CH do
			local nx, nz = math.min(CH, N - i0 + 1), math.min(CH, N - j0 + 1)
			local high = 24
			for jj = 0, nz - 1 do
				for ii = 0, nx - 1 do
					high = math.max(high, G[(j0 + jj - 1) * N + i0 + ii])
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
					local g = G[k]
					local key = shape.classify(g, slopeAt(i, j), INFO[k])
					local top, under = shape.SURFACE[key][1], shape.SURFACE[key][2]
					for iy = 1, ny do
						local low = BOTTOM + (iy - 1) * CELL
						local lo = math.clamp((g - low) / CELL, 0, 1)
						if lo > 0.02 then
							mats[ix][iy][iz] = if g - low > 14 then under else top
							occs[ix][iy][iz] = lo
						elseif low < 0 then
							mats[ix][iy][iz] = M.Water
							occs[ix][iy][iz] = math.clamp(-low / CELL, 0, 1)
						end
					end
				end
			end
			local x0, z0 = math.floor((c.X - HALF) / CELL) * CELL + (i0 - 1) * CELL, math.floor((c.Z - HALF) / CELL) * CELL + (j0 - 1) * CELL
			Terrain:WriteVoxels(Region3.new(Vector3.new(x0, BOTTOM, z0), Vector3.new(x0 + nx * CELL, BOTTOM + ny * CELL, z0 + nz * CELL)), CELL, mats, occs)
			task.wait()
		end
	end
	return string.format("%s: peak %d", shape.Name, peak)
end

return IslandTerrain
