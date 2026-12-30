--!strict
-- a boss that sits before a wall and never turns: nobody may get beside or behind its seat, where none of its blows
-- reach and the lens would stand in the stone. All of the ground behind one line is one solid block. No engine types.
-- The space is that of the boss: it looks toward -z, its middle is 0
local BossKeep = {}

-- front: where the block begins, further forward than any stone of its seat. high: over every jump and glide
export type Closed = { front: number, high: number }
export type Box = { x: number, y: number, z: number, wide: number, tall: number, deep: number }

-- past the edge of the arena, so there is no way round it
local PAST = 6
-- into the floor, so nothing slips under it
local UNDER = 2

function BossKeep.box(closed: Closed, arena: number): Box
	local far = arena + PAST
	return {
		x = 0,
		y = closed.high / 2 - UNDER,
		z = (closed.front + far) / 2,
		wide = far * 2,
		tall = closed.high,
		deep = far - closed.front,
	}
end

-- can somebody whose body is round, with this radius, stand here
function BossKeep.free(box: Box, x: number, z: number, radius: number): boolean
	local dx = math.max(math.abs(x - box.x) - box.wide / 2, 0)
	local dz = math.max(math.abs(z - box.z) - box.deep / 2, 0)
	return dx * dx + dz * dz >= radius * radius
end

-- the seat of a boss who gets up and walks: only its own stones. The size of its mesh, a little less than that so that
-- nobody hangs on a corner
function BossKeep.seat(behind: number, wide: number, tall: number, deep: number): Box
	return { x = 0, y = tall / 2, z = behind, wide = wide * 0.94, tall = tall, deep = deep * 0.94 }
end

return BossKeep
