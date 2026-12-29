-- pieces that fall: they start where they were, never go under the ground, lie flat and leave the loot free
local Tumble = require("../src/shared/Rules/Tumble")

local function turn(): { number }
	local r = function()
		return math.random() * 2 - 1
	end
	local q = { r(), r(), r(), r() }
	local l = math.sqrt(q[1] ^ 2 + q[2] ^ 2 + q[3] ^ 2 + q[4] ^ 2)
	return { q[1] / l, q[2] / l, q[3] / l, q[4] / l }
end

local function piece(i: number): any
	return {
		at = { math.random() * 8 - 4, math.random() * 16 - 1, math.random() * 8 - 4 },
		turn = turn(),
		half = { 0.1 + math.random() * 4, 0.1 + math.random() * 3.4, 0.1 + math.random() * 3.5 },
		x = math.random() * 24 - 12,
		z = math.random() * 24 - 12,
		from = 0,
		to = math.random() * 3 - 1.5,
		up = { 0, 1, 0 },
		turns = i % 3,
		keeps = (i % 5) * 0.1,
		lift = math.random() * 6,
	}
end

return {
	["it starts where it was, moves without a jump and ends at its place, flat"] = function()
		for i = 1, 300 do
			local s = piece(i)
			local fall = Tumble.new(s)
			local x, y, z, q = Tumble.at(fall, 0)
			assert(math.abs(x - s.at[1]) + math.abs(y - s.at[2]) + math.abs(z - s.at[3]) < 1e-3, "starts elsewhere")
			local same = math.abs(q[1] * s.turn[1] + q[2] * s.turn[2] + q[3] * s.turn[3] + q[4] * s.turn[4])
			assert(same > 0.9999, "starts turned")
			local ox, oy, oz = x, y, z
			for t = 0, fall.time + 0.2, 1 / 240 do
				x, y, z = Tumble.at(fall, t)
				local step = math.sqrt((x - ox) ^ 2 + (y - oy) ^ 2 + (z - oz) ^ 2)
				assert(step < 1, `{step} studs in one step`)
				ox, oy, oz = x, y, z
			end
			assert(math.abs(x - s.x) < 1e-6 and math.abs(z - s.z) < 1e-6)
			local _, _, _, rest = Tumble.at(fall, fall.time + 9)
			local thin = math.min(s.half[1], s.half[2], s.half[3]) * Tumble.FILLS
			assert(math.abs(Tumble.support(rest, s.half) - thin) < 0.02, "it does not lie on its broad side")
			assert(math.abs(y - s.to - thin) < 0.02, "it hangs in the air or sticks in the ground")
			assert(fall.time < 4 and fall.lands <= fall.time)
		end
	end,
	["no corner goes under the ground, except what stuck in it at the start"] = function()
		for i = 1, 200 do
			local s = piece(i)
			s.to, s.at[2] = 0, 9 + math.random() * 6
			local fall = Tumble.new(s)
			for t = 0, fall.time, 0.02 do
				local _, y, _, q = Tumble.at(fall, t)
				assert(y - Tumble.support(q, s.half) > -1e-6)
			end
		end
	end,
	["every bounce is lower than the one before"] = function()
		local s = piece(3)
		s.at, s.half, s.to, s.keeps, s.turns, s.lift = { 0, 14, 0 }, { 1, 1, 1 }, 0, 0.4, 0, 0
		local fall = Tumble.new(s)
		local tops = {}
		for i = 2, 3 do
			local hop, top = fall.hops[i], 0
			for x = 0, 1, 0.05 do
				local _, y = Tumble.at(fall, hop.start + hop.length * x)
				top = math.max(top, y)
			end
			tops[i] = top
		end
		assert(tops[2] < 7 and tops[3] < tops[2])
	end,
	["nothing lies on the loot or on a player"] = function()
		for _ = 1, 60 do
			local discs, free = {}, { { x = 0, z = 0, r = 7 } }
			for _ = 1, 30 do
				table.insert(
					discs,
					{ x = math.random() * 12 - 6, z = math.random() * 12 - 6, r = 0.3 + math.random() * 3 }
				)
			end
			for _ = 1, 3 do
				local a = math.random() * 2 * math.pi
				local far = 6 + math.random() * 4
				table.insert(free, { x = math.cos(a) * far, z = math.sin(a) * far, r = 2 })
			end
			Tumble.spread(discs, free)
			for _, d in discs do
				for _, f in free do
					local far = math.sqrt((d.x - f.x) ^ 2 + (d.z - f.z) ^ 2)
					assert(far > f.r + d.r - 0.3, `{far} of {f.r + d.r}`)
				end
				assert(math.sqrt(d.x ^ 2 + d.z ^ 2) < 34, "thrown out of the fight")
			end
		end
	end,
}
