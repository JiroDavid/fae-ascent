--!strict
-- far tree detail (src/client/TreeLod.client.luau): Elderwood leaf meshes beyond a camera distance draw with
-- RenderFidelity Performance, nearer ones with Automatic. Pure numbers here so Lune can test them.
local TreeLod = {}

-- a far cell comes back to full detail at the threshold, a near one only goes far this much beyond it, so a cell on
-- the edge never flips back and forth and no Performance leaf is ever nearer than the threshold
TreeLod.HYSTERESIS = 40
-- ground cell size in studs; trees are placed by their model pivot, so a crown never splits across cells
TreeLod.CELL = 64
-- the tree models whose leaf meshes switch (crowns, LeafDensity fill layers and vines; never trunks)
TreeLod.MODELS = { ETreeA = true, ETreeB = true, ETreeC = true, ETreeD = true, EFir = true, EGiant = true }

function TreeLod.key(x: number, z: number): number
	local cx, cz = math.floor(x / TreeLod.CELL), math.floor(z / TreeLod.CELL)
	return (cx + 32768) * 65536 + (cz + 32768)
end

-- distance from a point to an axis-aligned box (0 inside)
function TreeLod.boxDistance(
	minX: number,
	minY: number,
	minZ: number,
	maxX: number,
	maxY: number,
	maxZ: number,
	x: number,
	y: number,
	z: number
): number
	local dx = math.max(minX - x, 0, x - maxX)
	local dy = math.max(minY - y, 0, y - maxY)
	local dz = math.max(minZ - z, 0, z - maxZ)
	return math.sqrt(dx * dx + dy * dy + dz * dz)
end

-- whether a cell at distance d should be far (Performance); far is its current state, threshold nil keeps all near
function TreeLod.want(d: number, far: boolean, threshold: number?): boolean
	if threshold == nil then
		return false
	end
	if far then
		return d >= threshold
	end
	return d > threshold + TreeLod.HYSTERESIS
end

-- how far the camera can move before a cell at distance d could change state; the sweep skips it until then
function TreeLod.margin(d: number, far: boolean, threshold: number?): number
	if threshold == nil then
		return math.huge
	end
	if far then
		return math.max(0, d - threshold)
	end
	return math.max(0, threshold + TreeLod.HYSTERESIS - d)
end

-- a camera move longer than this in one frame is a spawn or teleport: every cell is re-measured at once
TreeLod.JUMP = 300
-- restoring a near leaf is two property writes, so restores get a far larger slice than twin clones
TreeLod.RESTORE_MAX = 40
TreeLod.RESTORE_TIME = 0.0004

function TreeLod.jumped(moved: number): boolean
	return moved > TreeLod.JUMP
end

-- a cell of trees: leaf bounding box, state, and its place on the work lanes. parts holds the client's leaf meshes
export type Cell = {
	parts: { any },
	index: { [any]: number },
	minX: number,
	minY: number,
	minZ: number,
	maxX: number,
	maxY: number,
	maxZ: number,
	far: boolean,
	-- box distance at the last measure
	dist: number,
	recheck: number,
	cursor: number,
	inNear: boolean,
	inFar: boolean,
}

-- FIFO of cells; head and tail go back to the start once it empties, so the array never grows past its peak
export type Queue = { items: { Cell }, head: number, tail: number }

function TreeLod.newQueue(): Queue
	return { items = {}, head = 1, tail = 0 }
end

function TreeLod.size(q: Queue): number
	return q.tail - q.head + 1
end

local function push(q: Queue, cell: Cell)
	q.tail += 1
	q.items[q.tail] = cell
end

local function pop(q: Queue)
	q.items[q.head] = nil
	q.head += 1
	if q.head > q.tail then
		q.head, q.tail = 1, 0
	end
end

function TreeLod.newCell(minX: number, minY: number, minZ: number, maxX: number, maxY: number, maxZ: number): Cell
	return {
		parts = {},
		index = {},
		minX = minX,
		minY = minY,
		minZ = minZ,
		maxX = maxX,
		maxY = maxY,
		maxZ = maxZ,
		far = false,
		dist = math.huge,
		recheck = 0,
		cursor = 1,
		inNear = false,
		inFar = false,
	}
end

-- a cell whose state changed (or that gained a leaf while far) goes on the lane of its state, every leaf visited again
function TreeLod.enqueue(cell: Cell, near: Queue, far: Queue)
	cell.cursor = 1
	if cell.far then
		if not cell.inFar then
			cell.inFar = true
			push(far, cell)
		end
	elseif not cell.inNear then
		cell.inNear = true
		push(near, cell)
	end
end

-- re-measure a cell from the camera at x, y, z unless the camera travel has not reached its recheck (force ignores
-- that, for a teleport); returns the change in the number of far cells
function TreeLod.evaluate(
	cell: Cell,
	x: number,
	y: number,
	z: number,
	threshold: number?,
	travel: number,
	force: boolean,
	near: Queue,
	far: Queue
): number
	if not force and travel < cell.recheck then
		return 0
	end
	local d = TreeLod.boxDistance(cell.minX, cell.minY, cell.minZ, cell.maxX, cell.maxY, cell.maxZ, x, y, z)
	local want = TreeLod.want(d, cell.far, threshold)
	cell.dist = d
	cell.recheck = travel + TreeLod.margin(d, want, threshold)
	if want == cell.far then
		return 0
	end
	cell.far = want
	TreeLod.enqueue(cell, near, far)
	return if want then 1 else -1
end

local function closer(a: Cell, b: Cell): boolean
	return a.dist < b.dist
end

-- after a teleport the pending restores run nearest first, so the crowns around the player clear in the first frames
function TreeLod.nearestFirst(q: Queue)
	local items, n = q.items, q.tail - q.head + 1
	if n <= 0 then
		return
	end
	if q.head > 1 then
		table.move(items, q.head, q.tail, 1)
		for i = n + 1, q.tail do
			items[i] = nil
		end
		q.head, q.tail = 1, n
	end
	table.sort(items, closer)
end

-- the next cell to work on and whether it is a restore: every pending restore comes before any conversion. An entry
-- whose cell changed state since it was queued is dropped (the cell sits on the other lane too)
function TreeLod.nextCell(near: Queue, far: Queue): (Cell?, boolean)
	while near.head <= near.tail do
		local cell = near.items[near.head]
		if not cell.far then
			return cell, true
		end
		cell.inNear = false
		pop(near)
	end
	while far.head <= far.tail do
		local cell = far.items[far.head]
		if cell.far then
			return cell, false
		end
		cell.inFar = false
		pop(far)
	end
	return nil, false
end

-- the cell nextCell gave is finished
function TreeLod.finish(cell: Cell, restore: boolean, near: Queue, far: Queue)
	if restore then
		cell.inNear = false
		pop(near)
	else
		cell.inFar = false
		pop(far)
	end
end

return TreeLod
