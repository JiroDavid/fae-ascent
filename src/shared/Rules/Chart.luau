--!strict
-- what the minimap and the map draw: the ground every 8 studs, every tree crown and every roof of the built place.
-- The data comes out of the place through tools/mapchart.luau. Numbers are base 90, one or two characters each:
--   rows    runs from west to east, a letter of GROUND and how many cells follow it
--   trees   x, x, z, z (half studs from the corner of the box), radius, kind
--   houses  x, x, z, z, half of the width, half of the depth, half of the turn in degrees, 1 for a great building
local Aster = require("../Data/MapChart/Aster")
local Elderwood = require("../Data/MapChart/Elderwood")
local Forge = require("../Data/MapChart/Forge")
local Moonmere = require("../Data/MapChart/Moonmere")

local Chart = {}

export type Kind = "sea" | "water" | "grass" | "moss" | "sand" | "rock" | "path" | "lava" | "roof" | "tree" | "blossom"
-- what a crown looks like from above
export type Crown = "leaf" | "conifer" | "blossom" | "ember" | "dead" | "giant"
export type Tree = { x: number, z: number, r: number, crown: Crown }
export type House = { x: number, z: number, w: number, d: number, turn: number, great: boolean }
type Data = {
	x: number,
	z: number,
	width: number,
	rows: { string },
	trees: { string },
	houses: { string },
}
type Bucket = { trees: { Tree }, houses: { House } }
type Island = { name: string, data: Data, cells: buffer?, buckets: { [number]: Bucket }? }

Chart.CELL = 8
local CELL = Chart.CELL
local GROUND: { [string]: Kind } = {
	["~"] = "sea",
	w = "water",
	g = "grass",
	m = "moss",
	s = "sand",
	r = "rock",
	p = "path",
	l = "lava",
}
local CROWNS: { [number]: Crown } =
	{ [0] = "leaf", [1] = "conifer", [2] = "blossom", [3] = "ember", [4] = "dead", [5] = "giant" }
-- no crown and no roof reaches further than one bucket from its middle
local BUCKET = 128
Chart.REACH = 89

-- the names are the ones of WorldMap
local islands: { Island } = {
	{ name = "City of Aster", data = Aster },
	{ name = "Elderwood", data = Elderwood },
	{ name = "The Forge", data = Forge },
	{ name = "Moonmere", data = Moonmere },
}

local function digit(text: string, at: number): number
	local byte = string.byte(text, at)
	return if byte > 92 then byte - 36 else byte - 35
end

local function two(text: string, at: number): number
	return digit(text, at) * 90 + digit(text, at + 1)
end

local function find(x: number, z: number): Island?
	for _, island in islands do
		local data = island.data
		if x >= data.x and x < data.x + data.width * CELL and z >= data.z and z < data.z + #data.rows * CELL then
			return island
		end
	end
	return nil
end

local function cellsOf(island: Island): buffer
	local ready = island.cells
	if ready then
		return ready
	end
	local data = island.data
	local cells = buffer.create(data.width * #data.rows)
	for j, row in data.rows do
		local at = (j - 1) * data.width
		for i = 1, #row, 2 do
			local run = digit(row, i + 1) + 1
			buffer.fill(cells, at, string.byte(row, i), run)
			at += run
		end
	end
	island.cells = cells
	return cells
end

local function keyOf(x: number, z: number): number
	return math.floor(x / BUCKET) * 1000 + math.floor(z / BUCKET)
end

local function bucketsOf(island: Island): { [number]: Bucket }
	local ready = island.buckets
	if ready then
		return ready
	end
	local data = island.data
	local buckets: { [number]: Bucket } = {}
	local function bucket(x: number, z: number): Bucket
		local key = keyOf(x, z)
		local found = buckets[key]
		if not found then
			found = { trees = {}, houses = {} }
			buckets[key] = found
		end
		return found
	end
	for _, line in data.trees do
		for i = 1, #line, 6 do
			local x, z = data.x + two(line, i) / 2, data.z + two(line, i + 2) / 2
			table.insert(
				bucket(x, z).trees,
				{ x = x, z = z, r = digit(line, i + 4), crown = CROWNS[digit(line, i + 5)] }
			)
		end
	end
	for _, line in data.houses do
		for i = 1, #line, 8 do
			local x, z = data.x + two(line, i) / 2, data.z + two(line, i + 2) / 2
			table.insert(bucket(x, z).houses, {
				x = x,
				z = z,
				w = digit(line, i + 4) * 2,
				d = digit(line, i + 5) * 2,
				turn = digit(line, i + 6) * 2,
				great = digit(line, i + 7) == 1,
			})
		end
	end
	island.buckets = buckets
	return buckets
end

function Chart.island(x: number, z: number): string?
	local island = find(x, z)
	return if island then island.name else nil
end

-- the ground that was sampled for an island: its corner and how far it goes
function Chart.box(name: string): { x: number, z: number, w: number, d: number }?
	for _, island in islands do
		if island.name == name then
			local data = island.data
			return { x = data.x, z = data.z, w = data.width * CELL, d = #data.rows * CELL }
		end
	end
	return nil
end

-- the ground itself, under the trees and the roofs
function Chart.ground(x: number, z: number): Kind
	local island = find(x, z)
	if not island then
		return "sea"
	end
	local data = island.data
	local at = math.floor((z - data.z) / CELL) * data.width + math.floor((x - data.x) / CELL)
	return GROUND[string.char(buffer.readu8(cellsOf(island), at))]
end

-- calls back for every bucket that can hold something within `reach` studs
local function around(x: number, z: number, reach: number, visit: (Bucket) -> ())
	local island = find(x, z)
	if not island then
		return
	end
	local buckets = bucketsOf(island)
	local far = reach + Chart.REACH
	for bx = math.floor((x - far) / BUCKET), math.floor((x + far) / BUCKET) do
		for bz = math.floor((z - far) / BUCKET), math.floor((z + far) / BUCKET) do
			local found = buckets[bx * 1000 + bz]
			if found then
				visit(found)
			end
		end
	end
end

-- the crowns and roofs that show in a square, `half` studs from its middle to an edge
function Chart.near(x: number, z: number, half: number): ({ Tree }, { House })
	local trees: { Tree }, houses: { House } = {}, {}
	around(x, z, half, function(bucket)
		for _, tree in bucket.trees do
			if math.abs(tree.x - x) < half + tree.r and math.abs(tree.z - z) < half + tree.r then
				table.insert(trees, tree)
			end
		end
		for _, house in bucket.houses do
			local r = (house.w + house.d) / 2
			if math.abs(house.x - x) < half + r and math.abs(house.z - z) < half + r then
				table.insert(houses, house)
			end
		end
	end)
	return trees, houses
end

local function under(house: House, x: number, z: number): boolean
	local turn = math.rad(house.turn)
	local c, s = math.cos(turn), math.sin(turn)
	local dx, dz = x - house.x, z - house.z
	return math.abs(dx * c + dz * s) < house.w / 2 and math.abs(dz * c - dx * s) < house.d / 2
end

-- what is seen from high above: a roof, a crown or the ground. A giant's crown hides nothing, people live under it
function Chart.kind(x: number, z: number): Kind
	local kind: Kind = Chart.ground(x, z)
	around(x, z, 0, function(bucket)
		if kind == "roof" then
			return
		end
		for _, house in bucket.houses do
			if under(house, x, z) then
				kind = "roof"
				return
			end
		end
		for _, tree in bucket.trees do
			if tree.crown ~= "giant" and (tree.x - x) ^ 2 + (tree.z - z) ^ 2 < tree.r ^ 2 then
				kind = if tree.crown == "blossom" then "blossom" else "tree"
				break
			end
		end
	end)
	return kind
end

return Chart
