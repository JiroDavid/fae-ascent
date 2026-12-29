--!strict
local Map = require("../Data/MapLayout")
local Ferry = require("./Ferry")

local Route = {}

local nodes: { { number } } = {}
local links: { { number } } = {}

local function gap(ax: number, az: number, bx: number, bz: number): number
	return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2)
end

local function link(a: number, b: number)
	table.insert(links[a], b)
	table.insert(links[b], a)
end

for _, road in Map.roads do
	for i, point in road do
		table.insert(nodes, point)
		table.insert(links, {})
		if i > 1 then
			link(#nodes - 1, #nodes)
		end
	end
end
-- roads that share a point are joined there
for a = 1, #nodes do
	for b = a + 1, #nodes do
		if gap(nodes[a][1], nodes[a][2], nodes[b][1], nodes[b][2]) < 3 then
			link(a, b)
		end
	end
end

local function nearest(x: number, z: number): number
	local best, closest = 1, math.huge
	for i, node in nodes do
		local d = gap(x, z, node[1], node[2])
		if d < closest then
			best, closest = i, d
		end
	end
	return best
end

-- {x, z} points from start to goal, following roads for long trips. Over the sea it ends at the ferry on this side
function Route.find(fx: number, fz: number, tx: number, tz: number): { { number } }
	local here = Ferry.nearest(fx, fz)
	if here ~= Ferry.nearest(tx, tz) then
		tx, tz = here.x, here.z
	end
	local direct = { { fx, fz }, { tx, tz } }
	if gap(fx, fz, tx, tz) < 26 then
		return direct
	end
	local start, goal = nearest(fx, fz), nearest(tx, tz)
	local cost: { [number]: number }, from: { [number]: number } = { [start] = 0 }, {}
	local open: { [number]: boolean } = { [start] = true }
	while next(open) do
		local current, best = 0, math.huge
		for i in open do
			if cost[i] < best then
				current, best = i, cost[i]
			end
		end
		open[current] = nil
		for _, other in links[current] do
			local total = best + gap(nodes[current][1], nodes[current][2], nodes[other][1], nodes[other][2])
			if total < (cost[other] or math.huge) then
				cost[other], from[other], open[other] = total, current, true
			end
		end
	end
	if not cost[goal] then
		return direct
	end
	local path = { goal }
	while from[path[1]] do
		table.insert(path, 1, from[path[1]])
	end
	-- never walk back to a node that is behind you
	local function behind(x: number, z: number, first: number, second: number): boolean
		return gap(x, z, nodes[second][1], nodes[second][2])
			< gap(nodes[first][1], nodes[first][2], nodes[second][1], nodes[second][2])
	end
	while #path > 1 and behind(fx, fz, path[1], path[2]) do
		table.remove(path, 1)
	end
	while #path > 1 and behind(tx, tz, path[#path], path[#path - 1]) do
		table.remove(path)
	end
	local points = { { fx, fz } }
	for _, i in path do
		table.insert(points, nodes[i])
	end
	table.insert(points, { tx, tz })
	return points
end

return Route
