--!strict
-- what a boss leaves on the ground: patches that burst and waves that run out. Where they lie and whom they touch
local Hazard = {}

-- a patch that stays hurts this often, and this much of the burst
Hazard.EVERY, Hazard.LESS = 0.5, 0.3
-- how far the feet have to be off the ground to be over a wave
Hazard.OVER = 1

-- what a patch does to the ground, each with a look of its own in client/MobHazard. arrow: nothing comes out of it
Hazard.GROUNDS = { thorn = true, slag = true, coals = true, silk = true, gold = true, arrow = true }

export type Spot = { x: number, z: number }

local function inside(spot: Spot, middle: Spot, bound: number): Spot
	local dx, dz = spot.x - middle.x, spot.z - middle.z
	local far = math.sqrt(dx * dx + dz * dz)
	return if far <= bound then spot else { x = middle.x + dx / far * bound, z = middle.z + dz / far * bound }
end

-- one patch right under every player, the others round it
function Hazard.under(
	players: { Spot },
	count: number,
	radius: number,
	middle: Spot,
	bound: number,
	roll: () -> number
): { Spot }
	local out: { Spot } = {}
	for _, at in players do
		table.insert(out, inside(at, middle, bound))
		local turn = roll() * 2 * math.pi
		for i = 2, count do
			local a = turn + (i - 1) / (count - 1) * 2 * math.pi
			local spot = { x = at.x + math.cos(a) * radius * 2.2, z = at.z + math.sin(a) * radius * 2.2 }
			table.insert(out, inside(spot, middle, bound))
		end
	end
	return out
end

-- scattered over the arena without touching each other, so there is always a way through
function Hazard.scatter(count: number, radius: number, middle: Spot, bound: number, roll: () -> number): { Spot }
	local out: { Spot } = {}
	for _ = 1, count * 12 do
		if #out >= count then
			break
		end
		local a, far = roll() * 2 * math.pi, math.sqrt(roll()) * math.max(bound - radius, 0)
		local spot = { x = middle.x + math.cos(a) * far, z = middle.z + math.sin(a) * far }
		local free = true
		for _, other in out do
			free = free and (spot.x - other.x) ^ 2 + (spot.z - other.z) ^ 2 > (radius * 2 + 5) ^ 2
		end
		if free then
			table.insert(out, spot)
		end
	end
	return out
end

-- did the front of a wave go over somebody at this distance between two moments, given in seconds since it began?
function Hazard.crossed(speed: number, reach: number, before: number, after: number, distance: number): boolean
	return distance <= reach and distance > speed * before and distance <= speed * after
end

return Hazard
