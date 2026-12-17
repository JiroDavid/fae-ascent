--!nonstrict
-- Elderwood: forested uplands round a crowning Elder Tree mound, a ravine to the west sea, a road from the east dock.
-- Island-local frame: +x faces Aster (dock side), radius about 760.
local N = require(script.Parent.IslandNoise)
local sm, lerp, fbm, ridged, seg = N.sm, N.lerp, N.fbm, N.ridged, N.seg
local M = Enum.Material

local R = 760
-- the built island is this shape stretched by S sideways and SY upward, with a straight avenue to the world tree
local S, SY = 1.9, 1.3
local ROAD = { { 690, 0 }, { -170, 0 } }
local PLAZA_Y, PLAZA_R = 96, 230
local RAVINE = { { -150, 30 }, { -350, 150 }, { -600, 120 }, { -820, 170 } }
local MOUND = { -170, 0 }

local Shape = { Name = "Elderwood", Centre = Vector3.new(-5500, 0, 0), Radius = R * S, DockAngle = 0, Half = 2128, Scale = S, PlazaY = PLAZA_Y }
Shape.Tree = Shape.Centre + Vector3.new(MOUND[1] * S, 0, MOUND[2] * S)

Shape.SURFACE = {
	water = { M.Basalt, M.Basalt },
	sand = { M.Sand, M.Ground },
	path = { M.Ground, M.Ground },
	rock = { M.Rock, M.Rock },
	mud = { M.Mud, M.Ground },
	grass = { M.Grass, M.Ground },
	leafy = { M.LeafyGrass, M.Ground },
}

local function design(x, z)
	local r = math.sqrt(x * x + z * z)
	local ang = math.atan2(z, x)
	local gap = math.abs(math.atan2(math.sin(ang), math.cos(ang)))
	local edge = R * (1 + fbm(math.cos(ang) * 100, math.sin(ang) * 100, 62, 11, 3) * 0.22) - 60 * math.exp(-(gap / 0.25) ^ 2)
	local inl = edge - r + fbm(x, z, 140, 12, 3) * 30

	local h
	if inl < 0 then
		h = math.max(-70, -3 + inl * 0.22)
	else
		local top = 34 + fbm(x, z, 260, 13, 3) * 14 + ridged(x, z, 170, 14, 3) * 38 * sm(30, 220, inl)
		h = lerp(-3, top + 8, sm(2, 50, inl))
		h += math.abs(fbm(x, z, 22, 15, 2)) * 8 * (1 - sm(15, 90, inl))
		local md = math.sqrt((x - MOUND[1]) ^ 2 + (z - MOUND[2]) ^ 2)
		h += 70 * sm(330, 60, md) * sm(40, 120, inl)
	end

	local rv = 1e9
	local rav = 0
	if inl > 8 then
		rv = seg(x, z, RAVINE)
		rav = 1 - sm(8, 34, rv)
		h -= 16 * rav
	end
	local rd = 1e9
	if inl > 0 then
		rd = seg(x, z, ROAD)
		local blend = 1 - sm(10, 24, rd)
		if blend > 0 then
			h = lerp(h, math.max(h * 0.55, 10), blend * 0.5)
		end
	end
	return h, { inl = inl, rd = rd, rav = rav, n = fbm(x, z, 45, 16, 2) }
end

function Shape.sample(x, z)
	local h, info = design(x / S, z / S)
	if h > 0 then
		h *= SY
	end
	info.inl *= S
	info.rd *= S
	-- forested ridges rise away from the avenue, so it reads as a valley walk
	local hill = sm(90, 320, info.rd) * sm(80, 260, info.inl)
	h += (ridged(x, z, 210, 41, 4) - 0.55) * 90 * hill + fbm(x, z, 40, 42, 2) * 3 * hill
	-- avenue: an even climb from the quay to the tree
	local ax = x - MOUND[1] * S
	if info.inl > 30 then
		local climb = lerp(PLAZA_Y, 10, sm(0, 1, math.clamp((ax - PLAZA_R) / (1100 - PLAZA_R), 0, 1)))
		local road = (1 - sm(34, 110, math.abs(z))) * sm(-40, 40, ax) * sm(30, 110, info.inl)
		h = lerp(h, climb, road)
		local plaza = 1 - sm(PLAZA_R, PLAZA_R + 110, math.sqrt(ax * ax + z * z))
		h = lerp(h, PLAZA_Y, plaza)
		if plaza > 0.98 or (road > 0.9 and math.abs(z) < 22) then
			info.rd = 0
		end
	end
	return h, info
end

function Shape.classify(h, slope, info)
	if h < 0.5 and info.inl < 0 then
		return "water"
	end
	if info.rd < 7 and slope < 0.7 then
		return "path"
	end
	if slope > 0.85 then
		return "rock"
	end
	if info.inl < 18 and h < 9 then
		return "sand"
	end
	if info.rav > 0.5 then
		return "mud"
	end
	if info.n > 0.25 then
		return "grass"
	end
	return "leafy"
end

return Shape
