-- a hand that has a rung stays on it, whatever the speed, and the way over the edge ends on the floor
local Climb = require("../src/shared/Rules/Climb")
local Clips = require("../src/shared/Data/Clips6MoveWater") :: any
local Swim = require("../src/shared/Rules/Swim")

local FIRST = -11.8

-- height of a fist over the root, out of the clip
local function fist(name: string, limb: string, frame: number): number
	local function at(track: string): { number }
		local keys = Clips[name].tracks[track]
		for i = 1, #keys, 8 do
			local next = keys[i + 8]
			if not next or next > frame then
				local x = if next then (frame - keys[i]) / (next - keys[i]) else 0
				local out = {}
				for k = 1, 7 do
					out[k] = (keys[i + k] + ((keys[i + 8 + k] or keys[i + k]) - keys[i + k]) * x)
						/ (if k < 4 then 1000 else 10000)
				end
				return out
			end
		end
		error(track)
	end
	local function turn(q: { number }, v: { number }): { number }
		local x, y, z, w = q[4], q[5], q[6], q[7]
		local a, b, c = 2 * (y * v[3] - z * v[2]), 2 * (z * v[1] - x * v[3]), 2 * (x * v[2] - y * v[1])
		return { v[1] + w * a + y * c - z * b, v[2] + w * b + z * a - x * c, v[3] + w * c + x * b - y * a }
	end
	local torso, arm = at("Torso"), at(limb)
	local p = turn(arm, { 0, -0.8, 0 })
	return torso[2] + turn(torso, { arm[1] + p[1], arm[2] + p[2], arm[3] + p[3] })[2]
end

return {
	["a hand stays on its rung while the body goes past it"] = function()
		local length = Clips.move_climb.length * 60
		for limb, off in { RA = 0, LA = 0.5 } do
			for share = 0.04, 0.4, 0.04 do
				local phase = (share + off) % 1
				-- some height with this phase
				local y = FIRST - Climb.REACH + (3 + phase) * Climb.RUNG * Climb.CYCLE
				assert(math.abs(Climb.phase(y, FIRST, Climb.RUNG) - phase) < 1e-6)
				local rung = (y + fist("move_climb", limb, phase * length) - FIRST) / Climb.RUNG
				assert(math.abs(rung - math.round(rung)) < 0.2, `{limb} {share}: {rung}`)
			end
		end
	end,
	["who rests has both hands on rungs, less than one away"] = function()
		for y = 0, 12, 0.13 do
			local rest = Climb.rest(y, FIRST, Climb.RUNG)
			assert(math.abs(rest - y) <= Climb.RUNG / 2 + 1e-6)
			for _, limb in { "RA", "LA" } do
				for _, name in { "move_climb_hold", "move_climb_hold_l" } do
					local rung = (rest + fist(name, limb, 0) - FIRST) / Climb.RUNG
					assert(math.abs(rung - math.round(rung)) < 0.12, `{name} {limb} {rung}`)
				end
			end
		end
		assert(Climb.right(0) and Climb.right(0.99) and Climb.right(0.75))
		assert(not Climb.right(0.25) and not Climb.right(0.5))
	end,
	["the way over the edge goes up before it goes ahead"] = function()
		local up, on = Climb.over(0)
		assert(up == 0 and on == 0)
		up, on = Climb.over(1)
		assert(up == 1 and on == 1)
		for u = 0, 1, 0.02 do
			local high, ahead = Climb.over(u)
			assert(high >= ahead - 1e-6 and (ahead < 0.05 or high > 0.5), `{u}`)
		end
		assert(math.abs(Clips.move_climb_top.length - Climb.OVER) < 1e-3)
	end,
	["the push that took hold means up until it is let go, after that the camera decides"] = function()
		local latch: Climb.Latch? = { x = 0, y = -1, way = 1 }
		local way
		way, latch = Climb.way(0, -1, latch)
		assert(way == 1 and latch)
		way, latch = Climb.way(0, 0, latch)
		assert(way == 0 and not latch)
		assert(Climb.way(0, -1, latch) == -1 and Climb.way(0, 1, latch) == 1 and Climb.way(1, 0, latch) == 0)
	end,
	["he dives, comes up again and does not flicker between the two"] = function()
		assert(Swim.under(nil, false) and Swim.under(4, false) and not Swim.under(2.8, false) and Swim.under(2.8, true))
		assert(not Swim.under(1, true))
		local yaw, pitch = Swim.heading(0, 10, -10, 1)
		assert(math.abs(yaw) < 1e-6 and math.abs(pitch - math.pi / 4) < 1e-6)
		yaw = Swim.heading(-10, 0, 0, 1)
		assert(math.abs(yaw - math.pi / 2) < 1e-6)
		-- straight down keeps looking ahead
		yaw, pitch = Swim.heading(0, -10, 0, 1)
		assert(yaw == 0 and pitch < -1.5)
		assert(Swim.follow(3, -3, 10, 0.05) > 3)
	end,
}
