--!nonstrict
-- shared helpers for the homeland island generators (same hash noise as ForgeBuild)
local Noise = {}
local MOD = 2147483647

function Noise.sm(a, b, v)
	local t = math.clamp((v - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

function Noise.lerp(a, b, t)
	return a + (b - a) * t
end

local lerp = Noise.lerp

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

function Noise.fbm(x, z, scale, seed, oct)
	local s, amp, f = 0, 1, 1 / scale
	for i = 0, oct - 1 do
		s += vnoise(x * f + seed * 17.3 + i * 31.7, z * f + seed * 9.1 - i * 12.9) * amp
		amp *= 0.5
		f *= 2.05
	end
	return s
end

function Noise.ridged(x, z, scale, seed, oct)
	local s, amp, f = 0, 1, 1 / scale
	for i = 0, oct - 1 do
		s += (1 - math.abs(vnoise(x * f + seed * 17.3 + i * 31.7, z * f + seed * 9.1 - i * 12.9))) * amp
		amp *= 0.5
		f *= 2.05
	end
	return s / 1.9
end

-- distance to a polyline, and how far along it (0..1)
function Noise.seg(px, pz, pts)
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

return Noise
