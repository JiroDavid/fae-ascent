-- Data/InfectedSite against the built world: dry, level ground, no street, and fields that leave the tent alone
local Map = require("../src/shared/Data/MapLayout")
local Mobs = require("../src/shared/Data/Mobs")
local Site = require("../src/shared/Data/InfectedSite")
local WorldMap = require("../src/shared/Data/WorldMap")
local Infected = require("../src/shared/Rules/InfectedGround")

local function gap(ax, az, bx, bz)
	return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2)
end

local function dry(x, z, what)
	local kind = WorldMap.kind(x, z)
	assert(kind ~= "water" and kind ~= "sea", `{what} in water at {math.floor(x)}, {math.floor(z)}`)
	assert(kind ~= "path" and kind ~= "roof", `{what} on a street or roof at {math.floor(x)}, {math.floor(z)}`)
end

local function disc(cx, cz, r, what)
	for x = cx - r, cx + r, 16 do
		for z = cz - r, cz + r, 16 do
			if gap(x, z, cx, cz) <= r then
				dry(x, z, what)
			end
		end
	end
end

return {
	["forest and court stand on dry open ground"] = function()
		disc(Site.forest.x, Site.forest.z, Site.radius, "forest")
		disc(Site.court.x, Site.court.z, Site.courtClear, "court")
	end,
	["forty studs lie between Vaelith's court and Thorn Court"] = function()
		local thorn = Map.areas.court
		local edges = gap(Site.court.x, Site.court.z, thorn.x, thorn.z) - Site.courtOuter - thorn.r
		assert(edges >= 40, `only {edges}`)
	end,
	["every enemy stands on the forest floor"] = function()
		for _, field in Site.fields do
			local x, z = Infected.world(Site.forest, field.x, field.z)
			assert(gap(x, z, Site.forest.x, Site.forest.z) + field.half <= Site.radius, field.kind)
			dry(x, z, field.kind)
			local height = WorldMap.height(x, z)
			assert(height > 40 and height < 56, `{field.kind} at height {height}`)
			assert(Mobs[field.kind], `no such enemy as {field.kind}`)
		end
	end,
	["nothing sees the resting place"] = function()
		for _, field in Site.fields do
			local d = gap(field.x, field.z, Site.rest.x, Site.rest.z) - field.half
			assert(d >= Mobs[field.kind].sight, `{field.kind} sees the tent from {d}`)
		end
	end,
	["more players meet more of them, never fewer"] = function()
		for _, field in Site.fields do
			for n = 2, 3 do
				assert(Infected.count(field, n) >= Infected.count(field, n - 1), field.kind)
			end
			assert(Infected.count(field, 0) == field.count[1] and Infected.count(field, 9) == field.count[3])
		end
	end,
	["old trees fade into sick ones over sixty studs"] = function()
		local f = Site.forest
		assert(Infected.sickness(f.x, f.z - Site.radius + 1) == 1)
		assert(math.abs(Infected.sickness(f.x, f.z - Site.radius - 30) - 0.5) < 1e-6)
		assert(Infected.sickness(f.x, f.z - Site.radius - Site.fade) == 0)
		assert(Infected.sickness(Site.court.x, Site.court.z) == 1)
		-- the hunting fields of the old woods stay as they are
		for _, name in { "woods", "court" } do
			local area = Map.areas[name]
			assert(Infected.sickness(area.x, area.z) == 0, name)
		end
	end,
	["the path begins at Boar Woods, stays dry and ends at the forest"] = function()
		local woods, first, last = Map.areas.woods, Site.path[1], Site.path[#Site.path]
		assert(gap(first[1], first[2], woods.x, woods.z) <= woods.r + 8)
		assert(gap(last[1], last[2], Site.forest.x, Site.forest.z) < Site.radius + 30)
		for i = 2, #Site.path do
			local a, b = Site.path[i - 1], Site.path[i]
			for s = 0, 1, 0.1 do
				dry(a[1] + (b[1] - a[1]) * s, a[2] + (b[2] - a[2]) * s, "path")
			end
		end
	end,
	["red roots thicken towards the forest"] = function()
		local roots = Infected.roots()
		assert(#roots >= 8 and roots[1][3] > roots[#roots][3], `{#roots} roots`)
		for _, root in roots do
			dry(root[1], root[2], "root")
		end
	end,
}
