--!nonstrict
-- Moonmere: a crescent bay opening toward Aster, terraced districts round it, a cliff ridge behind.
-- Island-local frame: A runs inland (away from Aster), B sideways, in units of R = 760.
local N = require(script.Parent.IslandNoise)
local sm, lerp, fbm, ridged = N.sm, N.lerp, N.fbm, N.ridged
local M = Enum.Material

-- the built island is this shape stretched by S sideways and SY upward: a moon lake ringed by shore districts
local S, SY = 1.9, 1.2
local R = 760
local UX, UZ = -0.499722453490, -0.866185586049

local Shape = { Name = "Moonmere", Centre = Vector3.new(2358, 0, 4418), Radius = R * S, DockAngle = math.atan2(UZ, UX), Half = 2128, Scale = S, UX = UX, UZ = UZ, LakeR = 0.5 * R * S, IsleR = 0.14 * R * S }

Shape.SURFACE = {
	water = { M.Basalt, M.Basalt },
	shore = { M.Ground, M.Slate },
	plaza = { M.Cobblestone, M.Slate },
	rock = { M.Rock, M.Rock },
	slate = { M.Slate, M.Slate },
	leafy = { M.LeafyGrass, M.Slate },
}

local function design(x, z)
	local a, b = -(x * UX + z * UZ), (-x * UZ + z * UX)
	local A, B = a / R, b / R
	local r = math.sqrt(x * x + z * z)
	local ang = math.atan2(z, x)
	local gap = math.abs(math.atan2(math.sin(ang - Shape.DockAngle), math.cos(ang - Shape.DockAngle)))
	local edge = R * (1 + fbm(math.cos(ang) * 100, math.sin(ang) * 100, 62, 21, 3) * 0.18)
	local inl = edge - r + fbm(x, z, 140, 22, 3) * 30

	local h
	if inl < 0 then
		h = math.max(-70, -3 + inl * 0.22)
	else
		h = lerp(-3, 20 + fbm(x, z, 200, 23, 2) * 6, sm(2, 40, inl))
		-- districts climb in terraces away from the bay
		local steps = 8
		local tr = 16 + sm(-0.5, 0.35, A) * 34
		tr = math.floor(tr / steps) * steps + sm(0, 1, (tr / steps) % 1) * steps
		h = lerp(h, tr + fbm(x, z, 40, 24, 2) * 1.5, sm(20, 80, inl) * 0.85)
		-- cliff ridge round the back of the bay
		local d = math.sqrt((A + 0.62) ^ 2 + (B * 0.9) ^ 2)
		local ridge = 240 * math.exp(-((d - 1.1) / 0.17) ^ 2) * (0.75 + ridged(x, z, 150, 25, 3) * 0.5)
		h += ridge * sm(10, 90, inl)
	end

	-- the moon lake, a low shore ring round it and an islet in the middle
	local wob = 1 + fbm(x, z, 90, 26, 3) * 0.08
	local rb = math.sqrt(A * A + B * B) / wob
	if inl > 0 then
		h = lerp(h, 7, (1 - sm(0.66, 0.82, rb)) * sm(10, 60, inl))
	end
	h = lerp(h, -14, 1 - sm(0.47, 0.53, rb))
	h = lerp(h, 9, 1 - sm(0.13, 0.17, rb))
	return h, { inl = inl, A = A, B = B, n = fbm(x, z, 50, 27, 2), rb = rb }
end

function Shape.sample(x, z)
	local h, info = design(x / S, z / S)
	if h > 0 then
		h *= SY
	end
	info.inl *= S
	local climb = sm(55, 110, h) * sm(0.82, 0.95, info.rb)
	h += (ridged(x, z, 130, 51, 4) - 0.6) * 44 * climb
	return h, info
end

function Shape.classify(h, slope, info)
	if h < 0.5 and (info.inl < 0 or info.rb < 0.6) then
		return "water"
	end
	if slope > 0.9 then
		return "rock"
	end
	if h < 7 then
		return "shore"
	end
	if h > 50 and slope < 0.35 and info.n > 0 then
		return "leafy"
	end
	if h < 20 and slope < 0.3 and info.rb < 0.75 then
		return "plaza"
	end
	return "slate"
end

return Shape
