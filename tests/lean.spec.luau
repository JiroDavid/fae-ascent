local Lean = require("../src/shared/Rules/Lean")

-- runs the tilt along a list of speeds at so many frames a second, returns the lean along x and z over time
local function run(rate: number, seconds: number, speed: (number) -> (number, number))
	local oldX, oldZ = speed(0)
	local x, z, vx, vz, usedX, usedZ = 0, 0, 0, 0, 0, 0
	local out = {}
	for i = 1, math.floor(rate * seconds + 0.5) do
		local nowX, nowZ = speed(i / rate)
		oldX, usedX = Lean.remember(oldX, usedX, nowX, 1 / rate)
		oldZ, usedZ = Lean.remember(oldZ, usedZ, nowZ, 1 / rate)
		local goalX, goalZ = Lean.target(nowX, nowZ, oldX, oldZ)
		x, vx = Lean.spring(x, vx, goalX, 18, 0.7, 1 / rate)
		z, vz = Lean.spring(z, vz, goalZ, 18, 0.7, 1 / rate)
		table.insert(out, { x = x, z = z })
	end
	return out
end

local function range(list, key: string): (number, number)
	local low, high = math.huge, -math.huge
	for _, at in list do
		low, high = math.min(low, at[key]), math.max(high, at[key])
	end
	return math.deg(low), math.deg(high)
end

return {
	["a spring goes past its goal, settles, and does not care about the frame rate"] = function()
		for _, damp in { 0.45, 1 } do
			local ends = {}
			for _, rate in { 20, 60, 240 } do
				local at, speed, most = 0, 0, 0
				for _ = 1, rate * 0.4 do
					at, speed = Lean.spring(at, speed, 1, 13, damp, 1 / rate)
					most = math.max(most, at)
				end
				table.insert(ends, at)
				assert(if damp < 1 then most > 1.05 else most <= 1, `{damp} {rate}: {most}`)
			end
			assert(math.abs(ends[1] - ends[2]) < 1e-6 and math.abs(ends[2] - ends[3]) < 1e-6)
			local at, speed = Lean.spring(3, 40, 1, 13, damp, 5)
			assert(math.abs(at - 1) < 1e-6 and math.abs(speed) < 1e-6)
		end
	end,
	["forward when he sets off, back when he brakes, a little past upright, then still"] = function()
		local off = run(60, 2, function(t)
			return 0, -36 * math.clamp((t - 0.1) / 0.15, 0, 1)
		end)
		local low = range(off, "z")
		assert(low < -6 and low > -16, `sets off {low}`)
		assert(math.abs(math.deg(off[#off].z)) < 0.2)
		local stop = run(60, 2, function(t)
			return 0, -36 * (1 - math.clamp((t - 0.1) / 0.15, 0, 1))
		end)
		local over, back = range(stop, "z")
		assert(back > 7 and back < 21, `brakes {back}`)
		assert(over < -0.3 and over > -5, `goes past {over}`)
		assert(math.abs(math.deg(stop[#stop].z)) < 0.2)
	end,
	["he leans to the inside of a curve, more when he sprints"] = function()
		local function curve(speed: number): number
			local list = run(60, 1, function(t)
				return math.sin(t * 2.5) * speed, -math.cos(t * 2.5) * speed
			end)
			local at = list[#list]
			-- his right as he goes
			return math.deg(at.x * math.cos(2.5) + at.z * math.sin(2.5))
		end
		local walk, sprint = curve(18), curve(36)
		assert(walk > 2 and walk < 9, `walk {walk}`)
		assert(sprint > 2 * walk and sprint < 21, `sprint {sprint}`)
	end,
	["standing, going straight on and a jump in place do not tilt him"] = function()
		for _, speed in { 0, 18, 36 } do
			local x, z = Lean.target(speed, 0, speed, 0)
			assert(x == 0 and z == 0)
		end
	end,
	["the hips point where he goes and never more than a bit past the side"] = function()
		local function at(degrees: number, back: boolean): (number, boolean)
			local a = math.rad(degrees)
			local yaw, is = Lean.hips(-math.sin(a), -math.cos(a), back)
			return math.deg(yaw), is
		end
		for _, case in
			{ { 0, 0, false }, { 90, 90, false }, { -45, -45, false }, { 135, -45, true }, { -135, 45, true } }
		do
			local yaw, back = at(case[1], false)
			assert(math.abs(yaw - case[2]) < 0.01 and back == case[3], `{case[1]} {yaw}`)
		end
		assert(math.abs((at(180, false))) < 0.01)
		assert(select(2, at(104, true)) and not select(2, at(104, false)))
		assert(not select(2, at(90, true)))
	end,
	["a sprint keeps its bend ahead, stands up to the side and leans back backwards"] = function()
		assert(Lean.bend(0.43, -1) == 0.43)
		assert(Lean.bend(0.43, 0) < 0.35 and Lean.bend(0.43, 0) > 0.2)
		assert(math.abs(Lean.bend(0.43, 1) - 0.13) < 1e-9)
	end,
}
