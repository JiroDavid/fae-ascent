-- a body falls like a rag, stays in one piece, comes to rest on the ground and never in it
local Ragdoll = require("../src/shared/Rules/Ragdoll")

local V = vector.create

-- the same numbers every time, on any machine
type Dice = { NextNumber: (Dice, number, number) -> number }
local function dice(seed: number): Dice
	local state = seed * 7919 % 2147483647
	return {
		NextNumber = function(_, a, b)
			state = state * 48271 % 2147483647
			return a + (b - a) * state / 2147483647
		end,
	}
end

type Box = { at: vector, half: vector }

-- a world of boxes that stand straight, and one plane
local function rays(boxes: { Box }, plane: { point: vector, normal: vector }?): (Ragdoll.Cast, () -> number)
	local count = 0
	return function(from, by)
		count += 1
		local best, point, normal = 1, nil, nil
		if plane then
			local down = vector.dot(by, plane.normal)
			local over = vector.dot(from - plane.point, plane.normal)
			if down < 0 and over >= 0 and over <= -down * best then
				best = over / -down
				point, normal = from + by * best, plane.normal
			end
		end
		for _, box in boxes do
			local enter, leave, side = -math.huge, math.huge, nil
			for _, axis in { "x", "y", "z" } do
				local f, d = (from :: any)[axis] - (box.at :: any)[axis], (by :: any)[axis]
				local h = (box.half :: any)[axis]
				if math.abs(d) < 1e-9 then
					if math.abs(f) > h then
						enter = math.huge
					end
					continue
				end
				local a, b = (-h - f) / d, (h - f) / d
				if a > b then
					a, b = b, a
				end
				if a > enter then
					local s = if d > 0 then -1 else 1
					enter, side =
						a, V(if axis == "x" then s else 0, if axis == "y" then s else 0, if axis == "z" then s else 0)
				end
				leave = math.min(leave, b)
			end
			if side and enter >= 0 and enter <= leave and enter < best then
				best, point, normal = enter, from + by * enter, side
			end
		end
		return point, normal
	end, function()
		return count
	end
end

local FLOOR = { point = V(0, 0, 0), normal = V(0, 1, 0) }
local PLACES = {
	Torso = V(0, 3, 0),
	Head = V(0, 4.5, 0),
	RA = V(1.5, 3, 0),
	LA = V(-1.5, 3, 0),
	RL = V(0.5, 1, 0),
	LL = V(-0.5, 1, 0),
}
local ORDER = { "Torso", "Head", "RA", "LA", "RL", "LL" }

local function body(at: vector, rng: Dice?, wild: number?): Ragdoll.Rag
	local parts = {}
	local function some(size: number): vector
		return if rng then V(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)) * size else V(0, 0, 0)
	end
	local bend = wild or 0
	for _, name in ORDER do
		local r = some(bend)
		local w = math.sqrt(math.max(0, 1 - vector.dot(r, r)))
		local size = math.sqrt(vector.dot(r, r) + w * w)
		table.insert(
			parts,
			Ragdoll.six(name, {
				p = PLACES[name] + at + some(bend * 0.5),
				x = r.x / size,
				y = r.y / size,
				z = r.z / size,
				w = w / size,
			}, some(bend * 60), some(bend * 20))
		)
	end
	table.insert(parts, {
		name = "RW",
		half = V(0.12, 0.35, 2.4),
		mass = 0.5,
		at = { p = V(1.6, 2, -2) + at, x = 0, y = 0, z = 0, w = 1 },
	})
	return Ragdoll.new(parts, V(0, 3, 0) + at)
end

local function run(rag: Ragdoll.Rag, cast: Ragdoll.Cast): number
	local steps = 0
	while not rag.done do
		Ragdoll.step(rag, cast)
		steps += 1
		for _, b in rag.blocks do
			assert(b.p == b.p and vector.magnitude(b.v) <= 90.01 and vector.magnitude(b.w) <= 16.01)
		end
		assert(steps < 700, "it never rests")
	end
	return steps * Ragdoll.STEP
end

local function lowest(rag: Ragdoll.Rag, height: (vector) -> number): number
	local low = math.huge
	for _, b in rag.blocks do
		for _, c in Ragdoll.corners(b) do
			low = math.min(low, c.y - height(c))
		end
	end
	return low
end

local function apart(rag: Ragdoll.Rag): number
	local most = 0
	for _, j in rag.joints do
		local function at(b: any, v: vector): vector
			return b.p + b.X * v.x + b.Y * v.y + b.Z * v.z
		end
		most = math.max(most, vector.magnitude(at(j.a, j.onA) - at(j.b, j.onB)))
	end
	return most
end

local function level(): number
	return 0
end

return {
	["he goes down where he is struck and lies flat within three seconds"] = function()
		local cast = rays({}, FLOOR)
		local rag = body(V(0, 0, 0))
		Ragdoll.push(rag, V(0, 5, 18))
		local time = run(rag, cast)
		assert(time > 0.6 and time <= 3.4, time)
		assert(rag.named.Torso.p.y < 1.3, rag.named.Torso.p.y)
		assert(rag.named.Torso.p.z > 1 and rag.named.Torso.p.z < 15, rag.named.Torso.p.z)
		assert(lowest(rag, level) > -0.08, lowest(rag, level))
		assert(apart(rag) < 0.15, apart(rag))
		assert(rag.named.RW.p.y < 0.6, rag.named.RW.p.y)
	end,
	["nothing is asked and nothing moves once he lies"] = function()
		local cast, count = rays({}, FLOOR)
		local rag = body(V(0, 0, 0))
		run(rag, cast)
		local asked, at = count(), rag.named.Torso.p
		for _ = 1, 60 do
			Ragdoll.step(rag, cast)
		end
		assert(count() == asked and rag.named.Torso.p == at)
	end,
	["any start and any blow: he never sinks in, never comes apart"] = function()
		local cast = rays({}, FLOOR)
		for seed = 1, 60 do
			local rng = dice(seed)
			local rag = body(V(0, rng:NextNumber(0, 6), 0), rng, rng:NextNumber(0, 0.6))
			Ragdoll.push(rag, V(rng:NextNumber(-60, 60), rng:NextNumber(-20, 40), rng:NextNumber(-60, 60)))
			run(rag, cast)
			assert(lowest(rag, level) > -0.12, `{seed} sinks {lowest(rag, level)}`)
			assert(apart(rag) < 0.3, `{seed} apart {apart(rag)}`)
			assert(rag.named.Torso.p.y < 2.2, `{seed} stands {rag.named.Torso.p.y}`)
		end
	end,
	["he does not tremble before he lies still"] = function()
		local cast = rays({}, FLOOR)
		for seed = 1, 20 do
			local rng = dice(seed)
			local rag = body(V(0, 0, 0), rng, 0.3)
			Ragdoll.push(rag, V(rng:NextNumber(-20, 20), 5, rng:NextNumber(-20, 20)))
			local turns, last = 0, 0
			while not rag.done do
				Ragdoll.step(rag, cast)
				if rag.touched > 1.5 then
					local up = rag.named.Torso.p.y - rag.named.Torso.before.p.y
					if up * last < 0 and math.abs(up - last) > 0.02 then
						turns += 1
					end
					last = up
				end
			end
			assert(turns <= 3, `{seed} {turns}`)
		end
	end,
	["down the stairs he goes, step by step"] = function()
		local boxes: { Box } = {}
		for i = 0, 11 do
			table.insert(boxes, { at = V(0, -i * 0.5 - 5, i + 0.5), half = V(6, 5, 0.5) })
		end
		table.insert(boxes, { at = V(0, -5, -10), half = V(6, 5, 10) })
		table.insert(boxes, { at = V(0, -11, 42), half = V(20, 5, 30) })
		local function stairs(c: vector): number
			return if c.z < 0 then 0 elseif c.z < 12 then -math.floor(c.z) * 0.5 else -6
		end
		for seed = 1, 20 do
			local rng = dice(seed)
			local rag = body(V(0, 0, -0.6), rng, 0.2)
			Ragdoll.push(rag, V(rng:NextNumber(-4, 4), 4, 26))
			local cast = rays(boxes)
			run(rag, cast)
			assert(rag.named.Torso.p.z > 1, rag.named.Torso.p.z)
			assert(lowest(rag, stairs) > -0.55, `{seed} {lowest(rag, stairs)}`)
			assert(apart(rag) < 0.3, `{seed} apart {apart(rag)}`)
		end
	end,
	["on a slope he slides a little and stays on it"] = function()
		local normal = vector.normalize(V(0, 1, 0.6))
		local cast = rays({}, { point = V(0, 0, 0), normal = normal })
		local rag = body(V(0, 0.5, 0))
		Ragdoll.push(rag, V(0, 3, 12))
		run(rag, cast)
		assert(rag.named.Torso.p.z > 2 and rag.named.Torso.p.z < 40, rag.named.Torso.p.z)
		for _, b in rag.blocks do
			for _, c in Ragdoll.corners(b) do
				assert(vector.dot(c, normal) > -0.12, `{b.name} {vector.dot(c, normal)}`)
			end
		end
	end,
	["a wall stops him, however hard he is thrown and however thin it is"] = function()
		local wall = { at = V(0, 10, 6), half = V(40, 20, 0.1) }
		for seed = 1, 30 do
			local rng = dice(seed)
			local cast = rays({ wall }, FLOOR)
			local rag = body(V(0, 0, 0), rng, 0.3)
			Ragdoll.push(rag, V(rng:NextNumber(-20, 20), 10, 80))
			run(rag, cast)
			for _, b in rag.blocks do
				assert(b.p.z < 5.95, `{seed} {b.name} {b.p.z}`)
			end
		end
	end,
	["who dies against a wall with his weapon in it is not shot away"] = function()
		local wall = { at = V(0, 10, -1.6), half = V(40, 20, 1) }
		local cast = rays({ wall }, FLOOR)
		local rag = body(V(0, 0, 0))
		run(rag, cast)
		assert(vector.magnitude(rag.named.Torso.p) < 7, vector.magnitude(rag.named.Torso.p))
		assert(rag.named.RW.p.z > -0.65, rag.named.RW.p.z)
	end,
	["a ledge is fine, an abyss is not"] = function()
		for _, deep in { 12, 300 } do
			local boxes = {
				{ at = V(0, -5, -10), half = V(40, 5, 13) },
				{ at = V(0, -deep - 5, 0), half = V(200, 5, 200) },
			}
			local cast = rays(boxes)
			local rag = body(V(0, 0, 0))
			rag.leash = { at = V(0, 0, 0), far = 25 }
			Ragdoll.push(rag, V(0, 5, 45))
			run(rag, cast)
			local torso = rag.named.Torso.p
			assert((torso.y < -5) == (deep == 12), `{deep} {torso}`)
			assert(math.sqrt(torso.x ^ 2 + torso.z ^ 2) < 25.5, torso)
		end
	end,
	["in the water he floats"] = function()
		local cast = rays({}, { point = V(0, -30, 0), normal = V(0, 1, 0) })
		local rag = body(V(0, -2, 0))
		rag.water = 0
		run(rag, cast)
		assert(math.abs(rag.named.Torso.p.y) < 1.5, rag.named.Torso.p.y)
	end,
	["between two steps he is in the middle"] = function()
		local cast = rays({}, FLOOR)
		local rag = body(V(0, 20, 0))
		Ragdoll.step(rag, cast)
		local torso = rag.named.Torso
		local a, m, b = Ragdoll.at(torso, 0), Ragdoll.at(torso, 0.5), Ragdoll.at(torso, 1)
		assert(math.abs(a.p.y + b.p.y - 2 * m.p.y) < 1e-4 and b.p.y == torso.p.y)
	end,
}
