--!strict
-- The built world, sampled every 16 studs from the saved place: how high the ground is and what covers it.
-- Each island is rows of west-to-east cells. A cell is two characters, base 90: kind * 1240 + (height + 20) * 2.
-- "~" and a count is a run of open sea; "water" is a lake or river above it.
local Aster = require("./WorldGrid/Aster")
local Elderwood = require("./WorldGrid/Elderwood")
local Forge = require("./WorldGrid/Forge")
local Moonmere = require("./WorldGrid/Moonmere")

local WorldMap = {}

export type Kind = "sea" | "grass" | "rock" | "path" | "roof" | "tree" | "water"
type Grid = { x: number, z: number, width: number, rows: { string } }
type Island = { name: string, grid: Grid, cells: buffer? }

WorldMap.CELL = 16
WorldMap.SEA = 0
local CELL = WorldMap.CELL
local KINDS: { Kind } = { "grass", "rock", "path", "roof", "tree", "water" }
local SPAN, FLOOR = 1240, 20
local OPEN = 65535
-- neighbours further apart than this are a cliff or a wall, which must not be smoothed into a slope
local CLIFF = 12

local islands: { Island } = {
	{ name = "City of Aster", grid = Aster },
	{ name = "Elderwood", grid = Elderwood },
	{ name = "The Forge", grid = Forge },
	{ name = "Moonmere", grid = Moonmere },
}

local function digit(byte: number): number
	return if byte > 92 then byte - 36 else byte - 35
end

local function decode(grid: Grid): buffer
	local cells = buffer.create(grid.width * #grid.rows * 2)
	local at = 0
	for _, row in grid.rows do
		for i = 1, #row, 2 do
			local a, b = string.byte(row, i, i + 1)
			if a == 126 then
				for _ = 0, digit(b) do
					buffer.writeu16(cells, at, OPEN)
					at += 2
				end
			else
				buffer.writeu16(cells, at, digit(a) * 90 + digit(b))
				at += 2
			end
		end
	end
	return cells
end

-- the packed cell and its island at column i, row j counted from the cell under x, z
local function find(x: number, z: number): (Island?, number, number)
	for _, island in islands do
		local grid = island.grid
		local i, j = math.round((x - grid.x) / CELL), math.round((z - grid.z) / CELL)
		if i >= 0 and i < grid.width and j >= 0 and j < #grid.rows then
			return island, i, j
		end
	end
	return nil, 0, 0
end

local function cell(island: Island, i: number, j: number): number
	local grid = island.grid
	if i < 0 or i >= grid.width or j < 0 or j >= #grid.rows then
		return OPEN
	end
	local cells = island.cells or decode(grid)
	island.cells = cells
	return buffer.readu16(cells, (j * grid.width + i) * 2)
end

local function heightOf(value: number): number
	return if value == OPEN then WorldMap.SEA else value % SPAN / 2 - FLOOR
end

function WorldMap.kind(x: number, z: number): Kind
	local island, i, j = find(x, z)
	local value = if island then cell(island, i, j) else OPEN
	return if value == OPEN then "sea" else KINDS[value // SPAN + 1]
end

-- the island whose sampled box holds this point, sea around it included
function WorldMap.island(x: number, z: number): string?
	local island = find(x, z)
	return if island then island.name else nil
end

-- the ground (under roofs and trees), or the sea surface
function WorldMap.height(x: number, z: number): number
	local island, i, j = find(x, z)
	if not island then
		return WorldMap.SEA
	end
	local here = heightOf(cell(island, i, j))
	local dx, dz = (x - island.grid.x) / CELL - i, (z - island.grid.z) / CELL - j
	local si, sj = if dx < 0 then -1 else 1, if dz < 0 then -1 else 1
	local function near(a: number, b: number): number
		local h = heightOf(cell(island, a, b))
		return if math.abs(h - here) > CLIFF then here else h
	end
	local tx, tz = math.abs(dx), math.abs(dz)
	local close = here + (near(i + si, j) - here) * tx
	local far = near(i, j + sj)
	far += (near(i + si, j + sj) - far) * tx
	return close + (far - close) * tz
end

return WorldMap
