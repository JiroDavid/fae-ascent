--!strict
-- Sylvareth, the elven wood: where the giant trees stand, and the decks, bridges and stairs hung in them
local Land = require("./Land")

local Village = {}

Village.x, Village.z, Village.r = -50, 470, 600
Village.DECK_OUTER = 42
Village.STAIR_RADIUS = 47
local LEVELS = { 58, 124 }
-- the giants of art/flora.py in order: how tall each is, and how far its trunk bows at half height
local HEIGHTS = { 310, 270, 345, 250, 300, 225, 235 }
local BOWS = { 0, 0, 0, 21.6, 0, -14.3, 0 }

export type Giant = { x: number, z: number, y: number, scale: number, turn: number, kind: number }
export type Deck = { x: number, z: number, y: number, tree: number, level: number }
export type Link = { a: number, b: number }
-- a spiral of steps up to a deck, from the ground or from the deck below
export type Stair = { deck: number, from: number, arrive: number }
export type Plan = {
	giants: { Giant },
	decks: { Deck },
	links: { Link },
	stairs: { Stair },
	woods: { Giant },
	shrubs: { Giant },
}

export type World = {
	height: (number, number) -> number,
	roadDistance: (number, number) -> number,
	areas: { [string]: { x: number, z: number, r: number } },
}

local function random(seed: number): () -> number
	return function()
		seed = (seed * 16807) % 2147483647
		return seed / 2147483647
	end
end

local function kindOf(rand: () -> number): number
	-- the blossom tree is rare
	return if rand() < 0.04 then 7 else 1 + math.floor(rand() * 6) % 6
end

-- open ground where the elves stand
local GLADES = { { -20, 410 }, { -175, 345 }, { 40, 610 } }

local function clear(world: World, x: number, z: number): boolean
	for _, spot in GLADES do
		if (x - spot[1]) ^ 2 + (z - spot[2]) ^ 2 < 62 ^ 2 then
			return false
		end
	end
	if world.roadDistance(x, z) < 42 or Land.gorgeDistance(x, z) < 270 then
		return false
	end
	if world.height(x, z) < Land.SEA + 3 then
		return false
	end
	for id, area in world.areas do
		if id ~= "town" and id ~= "village" and (x - area.x) ^ 2 + (z - area.z) ^ 2 < (area.r + 55) ^ 2 then
			return false
		end
	end
	for _, offset in { { 0, 0 }, { 130, 0 }, { -130, 0 }, { 0, 130 }, { 0, -130 } } do
		if Land.inTown(x + offset[1], z + offset[2]) then
			return false
		end
	end
	return true
end

local function plant(world: World, rand: () -> number): { Giant }
	local giants: { Giant } = {}
	local function add(x: number, z: number, scale: number)
		table.insert(giants, {
			x = x,
			z = z,
			y = world.height(x, z),
			scale = scale,
			turn = rand() * math.pi * 2,
			kind = kindOf(rand),
		})
	end
	-- the village itself, close enough that the crowns meet
	local row = 0
	for gz = Village.z - Village.r, Village.z + Village.r, 136 do
		row += 1
		for gx = Village.x - Village.r + row % 2 * 76, Village.x + Village.r, 152 do
			local x, z = gx + (rand() - 0.5) * 34, gz + (rand() - 0.5) * 34
			local scale = 0.9 + rand() * 0.25
			if (x - Village.x) ^ 2 + (z - Village.z) ^ 2 < Village.r ^ 2 and clear(world, x, z) then
				add(x, z, scale)
			end
		end
	end
	-- and the rainforest around it
	row = 0
	for gz = -150, 1420, 214 do
		row += 1
		for gx = -2700 + row % 2 * 118, 2300, 236 do
			local x, z = gx + (rand() - 0.5) * 70, gz + (rand() - 0.5) * 70
			local scale = 0.6 + rand() * 0.36
			if (x - Village.x) ^ 2 + (z - Village.z) ^ 2 > (Village.r + 40) ^ 2 and clear(world, x, z) then
				add(x, z, scale)
			end
		end
	end
	return giants
end

-- smaller trees and undergrowth filling the floor between the giants
local function fill(
	world: World,
	rand: () -> number,
	giants: { Giant },
	step: number,
	keep: number,
	kinds: number
): { Giant }
	local list: { Giant } = {}
	local row = 0
	for gz = -150, 1420, step do
		row += 1
		for gx = -2700 + row % 2 * step / 2, 2300, step do
			local x, z = gx + (rand() - 0.5) * step * 0.7, gz + (rand() - 0.5) * step * 0.7
			local turn, scale = rand() * math.pi * 2, 0.75 + rand() * 0.5
			local kind = 1 + math.floor(rand() * kinds) % kinds
			if not clear(world, x, z) then
				continue
			end
			local free = true
			for _, tree in giants do
				if (x - tree.x) ^ 2 + (z - tree.z) ^ 2 < (keep * tree.scale) ^ 2 then
					free = false
					break
				end
			end
			if free then
				table.insert(list, { x = x, z = z, y = world.height(x, z), scale = scale, turn = turn, kind = kind })
			end
		end
	end
	return list
end

local function segmentDistance(px: number, pz: number, ax: number, az: number, bx: number, bz: number): number
	local dx, dz = bx - ax, bz - az
	local t = math.clamp(((px - ax) * dx + (pz - az) * dz) / math.max(dx * dx + dz * dz, 1), 0, 1)
	return math.sqrt((px - ax - dx * t) ^ 2 + (pz - az - dz * t) ^ 2)
end

function Village.plan(world: World): Plan
	local rand = random(91)
	local giants = plant(world, rand)
	local datum = world.height(Village.x, Village.z)
	local decks: { Deck } = {}
	for i, tree in giants do
		if (tree.x - Village.x) ^ 2 + (tree.z - Village.z) ^ 2 > Village.r ^ 2 then
			continue
		end
		for level, lift in LEVELS do
			local y = datum + lift
			local up = y - tree.y
			if up < 30 or up > 150 * tree.scale or (level == 2 and i % 3 == 0) then
				continue
			end
			-- follow a bowed trunk: Blender (b, 0.4b) lands at Roblox (-b, 0.4b)
			local along = math.clamp(up / tree.scale / HEIGHTS[tree.kind], 0, 1)
			local bow = BOWS[tree.kind] * math.sin(along * math.pi) * tree.scale
			local ox, oz = -bow, bow * 0.4
			table.insert(decks, {
				x = tree.x + ox * math.cos(tree.turn) + oz * math.sin(tree.turn),
				z = tree.z - ox * math.sin(tree.turn) + oz * math.cos(tree.turn),
				y = y,
				tree = i,
				level = level,
			})
		end
	end

	local pairs_ = {}
	for a = 1, #decks do
		for b = a + 1, #decks do
			local from, to = decks[a], decks[b]
			local d = math.sqrt((from.x - to.x) ^ 2 + (from.z - to.z) ^ 2)
			if from.level == to.level and d > 92 and d < 225 then
				table.insert(pairs_, { a = a, b = b, d = d })
			end
		end
	end
	table.sort(pairs_, function(p, q)
		return p.d < q.d
	end)

	local links: { Link } = {}
	local degree, root = table.create(#decks, 0), table.create(#decks, 0)
	for i = 1, #decks do
		root[i] = i
	end
	local function find(i: number): number
		while root[i] ~= i do
			root[i] = root[root[i]]
			i = root[i]
		end
		return i
	end
	for _, pair in pairs_ do
		local from, to = decks[pair.a], decks[pair.b]
		if degree[pair.a] >= 3 or degree[pair.b] >= 3 then
			continue
		end
		local blocked = false
		for i, tree in giants do
			if i ~= from.tree and i ~= to.tree and segmentDistance(tree.x, tree.z, from.x, from.z, to.x, to.z) < 34 then
				blocked = true
				break
			end
		end
		if blocked then
			continue
		end
		degree[pair.a] += 1
		degree[pair.b] += 1
		root[find(pair.a)] = find(pair.b)
		table.insert(links, { a = pair.a, b = pair.b })
	end

	local function freeAngle(index: number): number
		local deck = decks[index]
		local best, room = 0, -1
		for k = 0, 11 do
			local angle = k * math.pi / 6
			local nearest = math.pi
			for _, link in links do
				local other = if link.a == index then decks[link.b] elseif link.b == index then decks[link.a] else nil
				if other then
					local to = math.atan2(other.z - deck.z, other.x - deck.x)
					nearest = math.min(nearest, math.abs((angle - to + math.pi) % (math.pi * 2) - math.pi))
				end
			end
			if nearest > room then
				best, room = angle, nearest
			end
		end
		return best
	end

	-- every cluster of bridged decks gets a way up on foot
	local stairs: { Stair } = {}
	local served: { [number]: boolean } = {}
	for level = 1, #LEVELS do
		for i, deck in decks do
			if deck.level ~= level or served[find(i)] then
				continue
			end
			local below: number? = nil
			for j, other in decks do
				if other.tree == deck.tree and other.level < level then
					below = j
				end
			end
			served[find(i)] = true
			local from = if below then decks[below].y else giants[deck.tree].y
			table.insert(stairs, { deck = i, from = from, arrive = freeAngle(i) })
		end
	end
	return {
		giants = giants,
		decks = decks,
		links = links,
		stairs = stairs,
		woods = fill(world, rand, giants, 104, 48, 4),
		shrubs = fill(world, rand, giants, 76, 34, 3),
	}
end

return Village
