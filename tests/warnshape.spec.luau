local Enemy = require("../src/shared/Rules/Enemy")
local Mobs = require("../src/shared/Data/Mobs")
local WarnShape = require("../src/shared/Rules/WarnShape")

local function inside(loop, x: number, z: number): boolean
	local odd = false
	for i, a in loop do
		local b = loop[i % #loop + 1]
		if (a[2] > z) ~= (b[2] > z) and x < (b[1] - a[1]) * (z - a[2]) / (b[2] - a[2]) + a[1] then
			odd = not odd
		end
	end
	return odd
end

-- how bright a colour is and how far two are apart, as the eye sees it (CIE Lab)
local function lab(c: { number }): { number }
	local v = {}
	for i = 1, 3 do
		local x = c[i] / 255
		v[i] = if x > 0.04045 then ((x + 0.055) / 1.055) ^ 2.4 else x / 12.92
	end
	local function f(t: number): number
		return if t > 0.008856 then t ^ (1 / 3) else 7.787 * t + 16 / 116
	end
	local x = f((0.4124 * v[1] + 0.3576 * v[2] + 0.1805 * v[3]) / 0.9505)
	local y = f(0.2126 * v[1] + 0.7152 * v[2] + 0.0722 * v[3])
	local z = f((0.0193 * v[1] + 0.1192 * v[2] + 0.9505 * v[3]) / 1.089)
	return { 116 * y - 16, 500 * (x - y), 200 * (y - z) }
end

return {
	["what is drawn on the ground is what hurts"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				if attack.sweep or attack.style == "ranged" or attack.zones then
					continue
				end
				for blow = 1, #attack.hits do
					local loops = WarnShape.loops(attack, 0, blow)
					assert(#loops > 0, `{kind} {id} has no line`)
					local one = (attack :: any).strikes and (attack :: any).strikes[blow]
					local shape: any = one and one.shape or attack.shape
					local turn = if attack.shape.kind == "strip"
						then math.rad((attack.shape.turn or 0) * (blow - 1))
						else 0
					local wrong, count = 0, 0
					for x = -56, 56, 1.1 do
						for z = -56, 56, 1.1 do
							local drawn = false
							for _, loop in loops do
								local here = inside(loop, x, z)
								if attack.shape.kind == "ring" then
									drawn = drawn ~= here
								else
									drawn = drawn or here
								end
							end
							local hurts = Enemy.inShape(shape, turn, x, z, 0)
							count += if hurts then 1 else 0
							-- under its own body nobody is safe from a cone, that is not drawn
							wrong += if drawn ~= hurts and x * x + z * z > 2.3 then 1 else 0
						end
					end
					-- round lines are drawn with straight pieces
					assert(wrong <= math.max(count * 0.05, 4), `{kind} {id}: {wrong} of {count} points differ`)
				end
			end
		end
	end,
	["the fill is as big as the line when the blow lands, and hardly there at the start"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				local first = Enemy.firstBlow(attack)
				assert(
					WarnShape.filled(attack, 0) == 0 and WarnShape.filled(attack, first - 1e-6) > 0.999,
					`{kind} {id}`
				)
				for _, face in WarnShape.faces(attack, 8) do
					assert(#WarnShape.pieces(face) == #WarnShape.pieces(WarnShape.grown(face, 0)), `{kind} {id}`)
					for _, piece in WarnShape.pieces(WarnShape.grown(face, 0.3)) do
						assert(#piece.at == 12 and math.min(table.unpack(piece.size)) > 0, `{kind} {id}`)
					end
				end
			end
		end
	end,
	["every part of an interior lies inside of its line"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				-- an opening that hurts nobody is never drawn
				if #attack.hits == 0 and not attack.sweep then
					continue
				end
				local travel = if attack.travel then 10 else 0
				local loops = WarnShape.loops(attack, travel)
				for _, face in WarnShape.faces(attack, travel) do
					for _, piece in WarnShape.pieces(face) do
						local x, z = piece.at[1], piece.at[3]
						local seen = false
						for _, loop in loops do
							-- the middle of a wedge lies on its slanted side, which is the line itself
							seen = seen or inside(loop, x - 0.05, z) or inside(loop, x + 0.05, z)
						end
						assert(seen, `{kind} {id}: {x}, {z}`)
					end
				end
			end
		end
	end,
	["the line stands out on grass, stone and dark ground, by day and at night"] = function()
		local grounds = {
			grass = { 86, 125, 70 },
			stone = { 118, 124, 112 },
			pavement = { 164, 150, 120 },
			dark = { 40, 38, 42 },
			moss = { 52, 70, 48 },
		}
		local rim = lab(WarnShape.RIM)
		for name, ground in grounds do
			for _, light in { 1, 0.45 } do
				local g = lab({ ground[1] * light, ground[2] * light, ground[3] * light })
				local far = math.sqrt((rim[1] - g[1]) ^ 2 + (rim[2] - g[2]) ^ 2 + (rim[3] - g[3]) ^ 2)
				assert(far > 45, `{name}: {far}`)
			end
		end
	end,
}
