--!nonstrict
-- Elderwood: forested uplands round a crowning Elder Tree mound, a ravine to the west sea, a road from the east dock.
-- Island-local frame: +x faces Aster (dock side), radius about 760.
local N = require(script.Parent.IslandNoise)
local sm, lerp, fbm, ridged, seg = N.sm, N.lerp, N.fbm, N.ridged, N.seg
local M = Enum.Material

local R = 760
local ROAD = { { 690, 0 }, { 560, -110 }, { 420, -40 }, { 300, -130 }, { 140, -70 }, { 20, -20 } }
local RAVINE = { { -150, 30 }, { -350, 150 }, { -600, 120 }, { -820, 170 } }
local MOUND = { -170, 0 }

local Shape = { Name = "Elderwood", Centre = Vector3.new(-4690, 0, 0), Radius = R, DockAngle = 0 }

Shape.SURFACE = {
	water = { M.Basalt, M.Basalt },
	sand = { M.Sand, M.Ground },
	path = { M.Ground, M.Ground },
	rock = { M.Rock, M.Rock },
	mud = { M.Mud, M.Ground },
	grass = { M.Grass, M.Ground },
	leafy = { M.LeafyGrass, M.Ground },
}

function Shape.sample(x, z)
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
		h += 95 * sm(330, 60, md) * sm(40, 120, inl)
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
