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

return TreeLod
