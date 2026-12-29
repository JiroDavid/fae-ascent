local fs = require("@lune/fs")
local serde = require("@lune/serde")
local Arenas = require("../src/shared/Data/Arenas")
local ArenaData = require("../src/server/Map/ArenaData")
local Bosses = require("../src/shared/Data/Bosses")
local Map = require("../src/shared/Data/MapLayout")
local Mobs = require("../src/shared/Data/Mobs")
local Spawns = require("../src/shared/Data/Spawns")
local TowerGate = require("../src/shared/Data/TowerGate")

local GROUND = serde.decode("json", fs.readFile("art/arenas/ground.json"))
for kind, ground in serde.decode("json", fs.readFile("art/arenas/ground_homes.json")) do
	GROUND[kind] = ground
end

local function height(area: string, x: number, z: number): number
	local g = GROUND[area].wide
	local n = #g.rows
	local i = math.clamp((x + g.half) / g.step, 0, n - 1.001)
	local j = math.clamp((z + g.half) / g.step, 0, n - 1.001)
	local a, b = i // 1, j // 1
	local u, v = i - a, j - b
	local top, low = g.rows[b + 1], g.rows[b + 2]
	return (top[a + 1] * (1 - u) + top[a + 2] * u) * (1 - v) + (low[a + 1] * (1 - u) + low[a + 2] * u) * v
end

type Box = { drum: boolean, x: number, y: number, z: number, half: { number }, turn: { number } }
local function boxes(arena): { Box }
	local out = {}
	for name in arena.kits do
		for _, s in ArenaData.kits[name].solids do
			table.insert(out, {
				drum = s[1] == "drum",
				x = s[2],
				y = s[3],
				z = s[4],
				half = { s[5] / 2, s[6] / 2, s[7] / 2 },
				turn = table.move(s, 8, 16, 1, {}),
			})
		end
	end
	return out
end

-- is a point (from the middle of the arena, height above its datum) within so far of a box
local function inside(b: Box, x: number, y: number, z: number, room: number): boolean
	local dx, dy, dz = x - b.x, y - b.y, z - b.z
	for k = 1, 3 do
		local along = dx * b.turn[k] + dy * b.turn[k + 3] + dz * b.turn[k + 6]
		if math.abs(along) > b.half[k] + room then
			return false
		end
	end
	return true
end

-- the boss places by boss and the homes by enemy, in one shape
local function everything(): { [string]: any }
	local out: { [string]: any } = table.clone(Arenas.list)
	for kind, home in Arenas.homes do
		out[kind] = { area = kind, kits = home.kits, hidden = home.hidden }
	end
	return out
end

-- where one comes to a home from: steps of two studs from its middle, on open ground
local OPEN = {
	slime = { 0, 9 },
	boar = { 0, -13 },
	wolf = { 0, 13 },
	spitter = { 13, 0 },
	wendigo = { 13, 0 },
	oni = { -13, 0 },
}

-- where a player of 1.4 studs round cannot stand
local BODY = 1.4
local function walls(arena, heights: { number })
	local list, datum = boxes(arena), ArenaData.middles[arena.area][2]
	return function(x: number, z: number): boolean
		local foot = height(arena.area, x, z) - datum
		for _, b in list do
			if math.abs(b.x - x) + math.abs(b.z - z) < 40 then
				for _, up in heights do
					if inside(b, x, foot + up, z, BODY) then
						return true
					end
				end
			end
		end
		return false
	end
end

-- how far a point is from the line between two
local function away(x: number, z: number, ax: number, az: number, bx: number, bz: number): number
	local dx, dz = bx - ax, bz - az
	local t = math.clamp(((x - ax) * dx + (z - az) * dz) / math.max(dx * dx + dz * dz, 1e-6), 0, 1)
	return math.sqrt((x - ax - t * dx) ^ 2 + (z - az - t * dz) ^ 2)
end

-- every place where something solid of a home can be bumped into, in the world, no further than 8 studs up
local function solid(kind: string, home): { { number } }
	local middle, out = ArenaData.middles[kind], {}
	for _, b in boxes(home) do
		local nx, ny, nz = math.ceil(b.half[1] / 0.6), math.ceil(b.half[2] / 0.6), math.ceil(b.half[3] / 0.6)
		for i = -nx, nx do
			for j = -ny, ny do
				for k = -nz, nz do
					if math.abs(i) < nx and math.abs(j) < ny and math.abs(k) < nz then
						continue
					end
					local p = { i / nx * b.half[1], j / ny * b.half[2], k / nz * b.half[3] }
					local at = {}
					for axis = 0, 2 do
						at[axis + 1] = b.turn[axis * 3 + 1] * p[1]
							+ b.turn[axis * 3 + 2] * p[2]
							+ b.turn[axis * 3 + 3] * p[3]
					end
					local x, y, z = b.x + at[1], b.y + at[2], b.z + at[3]
					local up = y - (height(kind, x, z) - middle[2])
					if up > 0 and up < 8 then
						table.insert(out, { middle[1] + x, middle[3] + z })
					end
				end
			end
		end
	end
	return out
end

return {
	["both boss arenas have a place, and every kit has its data"] = function()
		local kits = {}
		for kind, arena in Arenas.list do
			assert(Bosses[kind], kind)
			assert(Map.hunts[kind] == arena.area, `{kind} does not live in {arena.area}`)
			local area, middle = Map.areas[arena.area], ArenaData.middles[arena.area]
			assert(area.x == middle[1] and area.z == middle[3], `{arena.area} was built somewhere else`)
			for name in arena.kits do
				assert(ArenaData.kits[name], `{name} has no data, run art/arenas/data.py`)
				kits[name] = true
			end
		end
		for kind, field in Map.hunts do
			local home = Arenas.homes[kind]
			assert(Bosses[kind] or home, `{kind} has no home`)
			if home then
				local middle, area = ArenaData.middles[kind], Map.areas[field]
				local ground = GROUND[kind].middle
				assert(ground[1] == middle[1] and ground[2] == middle[3], `{kind} was built somewhere else`)
				local far = math.sqrt((middle[1] - area.x) ^ 2 + (middle[3] - area.z) ^ 2)
				assert(far < area.r + 20, `{kind} lives {math.round(far)} studs from the middle of its field`)
				for name in home.kits do
					assert(ArenaData.kits[name], `{name} has no data, run art/arenas/data.py`)
					kits[name] = true
				end
			end
		end
		for name in TowerGate.kits do
			assert(ArenaData.kits[name], `{name} has no data, run art/arenas/data.py`)
			kits[name] = true
		end
		for name in ArenaData.kits do
			assert(kits[name], `{name} is in no arena`)
		end
	end,
	["an arena is cheap enough for a phone"] = function()
		for kind, arena in Arenas.list do
			local tris, parts, lights = 0, 0, 0
			for name in arena.kits do
				local kit = ArenaData.kits[name]
				tris += kit.tris
				lights += #kit.lights
				for _ in kit.parts do
					parts += 1
				end
				for _, light in kit.lights do
					assert(light[4] <= 14, `{name}: a lamp that reaches {light[4]} studs`)
				end
			end
			assert(tris <= 62000, `{kind}: {tris} triangles`)
			assert(parts <= 60, `{kind}: {parts} draw calls`)
			assert(lights <= 4, `{kind}: {lights} lamps`)
		end
	end,
	["a home is small: 12,000 triangles, ten parts, one lamp"] = function()
		for kind, home in Arenas.homes do
			local tris, parts, lights = 0, 0, 0
			for name in home.kits do
				local kit = ArenaData.kits[name]
				tris += kit.tris
				for _ in kit.parts do
					parts += 1
				end
				for _, light in kit.lights do
					lights += 1
					assert(light[4] <= 14, `{name}: a lamp that reaches {light[4]} studs`)
				end
			end
			assert(tris <= 12000, `{kind}: {tris} triangles`)
			assert(parts <= 10, `{kind}: {parts} parts`)
			assert(lights <= 1, `{kind}: {lights} lamps`)
		end
	end,
	["no enemy meets a home on its way, and no road, quest or herb is under one"] = function()
		for kind, home in Arenas.homes do
			local field = Map.hunts[kind]
			local at = ArenaData.middles[kind]
			local points = solid(kind, home)
			assert(#points > 0, kind)
			local function clear(what: string, room: number, far: (x: number, z: number) -> number)
				for _, p in points do
					local d = far(p[1], p[2])
					assert(
						d >= room,
						`{kind}: something solid at {math.round(p[1] - at[1])}, {math.round(p[2] - at[3])} is {math.round(
							d * 10
						) / 10} studs from {what}`
					)
				end
			end
			for other, spawns in Spawns do
				if Map.hunts[other] ~= field then
					continue
				end
				for i, a in spawns do
					clear(`a spawn of {other}`, 6, function(x, z)
						return away(x, z, a[1], a[3], a[1], a[3])
					end)
					for j = i + 1, #spawns do
						local b = spawns[j]
						clear(`the way of {other}`, Mobs[other].radius + 1, function(x, z)
							return away(x, z, a[1], a[3], b[1], b[3])
						end)
					end
				end
			end
			for _, road in Map.roads do
				for i = 2, #road do
					local a, b = road[i - 1], road[i]
					clear("a road", 8, function(x, z)
						return away(x, z, a[1], a[2], b[1], b[2])
					end)
				end
			end
			for id, npc in Map.npcs do
				clear(id, 20, function(x, z)
					return away(x, z, npc[1], npc[2], npc[1], npc[2])
				end)
			end
			for _, node in Map.nodes do
				clear(node.item, 20, function(x, z)
					return away(x, z, node.x, node.z, node.x, node.z)
				end)
			end
		end
	end,
	["nothing to bump into on the fighting floor"] = function()
		for kind, arena in Arenas.list do
			local edge = Map.areas[arena.area].r * 0.85
			for _, b in boxes(arena) do
				for i = 0, 7 do
					local p = {}
					for axis = 0, 2 do
						local at = 0
						for k = 1, 3 do
							local sign = if bit32.btest(i, 2 ^ (k - 1)) then 1 else -1
							at += b.turn[axis * 3 + k] * b.half[k] * sign
						end
						p[axis + 1] = at
					end
					local x, y, z = b.x + p[1], b.y + p[2], b.z + p[3]
					local up = y - (height(arena.area, x, z) - ArenaData.middles[arena.area][2])
					local far = math.sqrt(x * x + z * z)
					assert(
						far >= edge or up > 14 or up < 0,
						`{kind}: something solid {math.round(far)} studs from the middle at {math.round(x)}, {math.round(
							z
						)}`
					)
				end
			end
		end
	end,
	["every solid is turned by a true rotation"] = function()
		for kind, arena in everything() do
			for _, b in boxes(arena) do
				for i = 0, 2 do
					for j = i, 2 do
						local dot = 0
						for k = 1, 3 do
							dot += b.turn[i * 3 + k] * b.turn[j * 3 + k]
						end
						local want = if i == j then 1 else 0
						assert(math.abs(dot - want) < 0.001, `{kind}: the solid at {b.x}, {b.y}, {b.z} is bent`)
					end
				end
			end
		end
	end,
	["every arena has open ways out, wide enough for two"] = function()
		for kind, arena in Arenas.list do
			local r, blocked = Map.areas[arena.area].r, walls(arena, { 2.2, 4 })
			-- walk outwards from the edge of the floor in every direction, one step a degree
			local open = {}
			for deg = 0, 359 do
				local a, free = math.rad(deg), true
				for far = r * 0.85, r * 1.3, 1.5 do
					if blocked(math.cos(a) * far, math.sin(a) * far) then
						free = false
						break
					end
				end
				open[deg] = free
			end
			local start = 0
			while open[start] do
				start += 1
			end
			local ways, run, wide = 0, 0, {}
			for i = 1, 360 do
				if open[(start + i) % 360] then
					run += 1
				elseif run > 0 then
					local studs = math.rad(run) * r
					if studs >= 6 then
						ways += 1
						table.insert(wide, `{math.round(studs)} at {(start + i - run // 2) % 360}`)
					end
					run = 0
				end
			end
			assert(ways >= 3, `{kind}: only {ways} ways out: {table.concat(wide, ", ")}`)
		end
	end,
	["nobody gets shut in between the pieces of the rim"] = function()
		-- a jump clears about 7 studs; a way out may ask for 5 of them
		local JUMP = 5 + BODY
		for kind, arena in everything() do
			local home = Arenas.homes[kind] ~= nil
			local r = if home then 22 else Map.areas[arena.area].r
			local list = boxes(arena)
			local datum = ArenaData.middles[arena.area][2]
			local step, n = 2, math.ceil(r * 1.35 / 2)
			local wide = 2 * n + 1
			local function stand(x: number, z: number): number
				local foot = height(arena.area, x, z) - datum
				for _, b in list do
					-- the rubble that fills a tower
					if b.drum and b.turn[5] > 0.95 and b.half[1] > 3 and math.abs(b.x - x) + math.abs(b.z - z) < 20 then
						if (b.x - x) ^ 2 + (b.z - z) ^ 2 < b.half[1] ^ 2 then
							foot = math.max(foot, b.y + b.half[2])
						end
					end
				end
				return foot
			end
			-- everywhere one can get to from a cell, over what a jump from it clears
			local function reach(from: number, level: number?): { [number]: boolean }
				local seen, open = { [from] = true }, { from }
				while #open > 0 do
					local at = table.remove(open) :: number
					local i, j = at // wide, at % wide
					for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
						local a, c = i + d[1], j + d[2]
						local key = a * wide + c
						if a < 0 or c < 0 or a >= wide or c >= wide or seen[key] then
							continue
						end
						local x, z = (a - n) * step, (c - n) * step
						local ground = height(arena.area, x, z) - datum
						local up = math.max(ground + 2.2, (level or ground) + JUMP)
						-- under a low stone one walks, over a low one one jumps
						local walk, jump = true, true
						for _, b in list do
							if math.abs(b.x - x) + math.abs(b.z - z) < 40 then
								walk = walk and not inside(b, x, ground + 2.2, z, BODY)
								jump = jump and not inside(b, x, up, z, BODY)
							end
						end
						if walk or jump then
							seen[key] = true
							table.insert(open, key)
						end
					end
				end
				return seen
			end
			-- the side of a home that enemies and players come from
			local open = (if home then OPEN[kind] else { 0, 0 }) :: { number }
			local way = (n + open[1]) * wide + n + open[2]
			local outside = reach(way)
			assert(home or outside[0], `{kind}: no way from the middle to outside`)
			local fine = {}
			for key = 0, wide * wide - 1 do
				local x, z = (key // wide - n) * step, (key % wide - n) * step
				if outside[key] or fine[key] then
					continue
				end
				local level = stand(x, z)
				local solid = false
				for _, b in list do
					if inside(b, x, level + 2.5, z, BODY) then
						solid = true
						break
					end
				end
				if not solid then
					local from = reach(key, level)
					assert(from[way], `{kind}: no way out from {x}, {z}`)
					fine[key] = true
				end
			end
		end
	end,
	["what is hidden stood in the way, and is named once"] = function()
		for kind, arena in Arenas.list do
			local area, seen = Map.areas[arena.area], {}
			for _, h in arena.hidden do
				local key = `{h[1]} {h[2]} {h[3]} {h[4]}`
				assert(not seen[key], `{key} twice`)
				seen[key] = true
				assert(h[1] == "Trees" or h[1] == "Flora", key)
				local far = math.sqrt((h[3] - area.x) ^ 2 + (h[4] - area.z) ^ 2)
				-- the crown of a big tree reaches 30 studs further than its stem
				local most = area.r + (if h[1] == "Trees" then 34 else 16)
				assert(far < most, `{kind}: {key} is {math.round(far)} studs away`)
			end
		end
	end,
	["what is hidden for a home stood in it"] = function()
		for kind, home in Arenas.homes do
			local at = ArenaData.middles[kind]
			for _, h in home.hidden do
				local far = math.sqrt((h[3] - at[1]) ^ 2 + (h[4] - at[3]) ^ 2)
				assert(
					far < 18 and (h[1] == "Trees" or h[1] == "Flora"),
					`{kind}: {h[2]} is {math.round(far)} studs away`
				)
			end
		end
	end,
	["the arenas have a switch, and a kit without an id changes nothing"] = function()
		local init = fs.readFile("src/server/init.server.luau")
		local block = string.match(init, "if Features%.Arenas then\n(.-)\nend")
		assert(block and string.find(block, "ArenaBuild", 1, true), "ArenaBuild must start only with ArenasMode")
		assert(
			(string.find(init, "ArenaBuild", 1, true) :: number) < (string.find(init, "SpawnMarks", 1, true) :: number),
			"the arenas come before the spawn points are judged"
		)
		local build = fs.readFile("src/server/Map/ArenaBuild.luau")
		assert(string.find(build, "if kit.model == 0 then\n\t\treturn nil", 1, true))
	end,
}
