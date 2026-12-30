local Map = require("../src/shared/Data/MapLayout")
local function roadDist(x, z)
	local best = 1e9
	for _, road in Map.roads do
		for i = 1, #road - 1 do
			local ax, az, bx, bz = road[i][1], road[i][2], road[i+1][1], road[i+1][2]
			local dx, dz = bx-ax, bz-az
			local t = math.clamp(((x-ax)*dx+(z-az)*dz)/math.max(dx*dx+dz*dz,1e-6), 0, 1)
			best = math.min(best, math.sqrt((x-ax-dx*t)^2+(z-az-dz*t)^2))
		end
	end
	return best
end
local found = {}
for x = -5800, -4550, 4 do
for z = -640, -60, 4 do
	local rd = roadDist(x, z)
	if rd < 30 or rd > 170 then continue end
	local lo, hi, bad, trees = 1e9, -1e9, 0, 0
	for dx = -36, 36, 4 do for dz = -36, 36, 4 do
		local d = math.sqrt(dx*dx+dz*dz)
		local k = Map.kind(x+dx, z+dz)
		if d <= 22 then
			local h = Map.height(x+dx, z+dz)
			lo, hi = math.min(lo,h), math.max(hi,h)
			if k ~= "grass" and k ~= "rock" then bad += 1 end
		elseif d <= 34 then
			if k == "roof" or k == "water" or k == "sea" then bad += 1 end
			if k == "tree" or k == "rock" then trees += 1 end
		end
	end end
	if bad == 0 and hi - lo <= 5 then table.insert(found, {x=x,z=z,y=Map.height(x,z),rd=rd,flat=hi-lo,cover=trees}) end
end end
print(#found)
local function climb(x, z)
	local bx, bz, bd = 0, 0, 1e9
	for _, road in Map.roads do for i = 1, #road - 1 do
		for t = 0, 1, 0.1 do
			local px = road[i][1] + (road[i+1][1]-road[i][1])*t
			local pz = road[i][2] + (road[i+1][2]-road[i][2])*t
			local d = math.sqrt((x-px)^2+(z-pz)^2)
			if d < bd then bx, bz, bd = px, pz, d end
		end
	end end
	local worst, last = 0, Map.height(x, z)
	for s = 4, bd, 4 do
		local px, pz = x + (bx-x)*s/bd, z + (bz-z)*s/bd
		local h = Map.height(px, pz)
		local k = Map.kind(px, pz)
		if k == "water" or k == "sea" or k == "roof" then worst = 99 end
		worst = math.max(worst, math.abs(h - last))
		last = h
	end
	return worst, Map.height(bx, bz)
end
table.sort(found, function(a,b) return a.flat < b.flat end)
local kept = {}
for _, f in found do
	local ok = true
	for _, k in kept do if math.sqrt((f.x-k.x)^2+(f.z-k.z)^2) < 80 then ok = false end end
	f.climb, f.roady = climb(f.x, f.z)
	if ok and f.climb <= 6 then table.insert(kept, f) end
end
for _, k in kept do print(string.format("%d %d y=%.1f road=%.0f roady=%.1f flat=%.1f cover=%d climb=%.1f", k.x,k.z,k.y,k.rd,k.roady,k.flat,k.cover,k.climb)) end
