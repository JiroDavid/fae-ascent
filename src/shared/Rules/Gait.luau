--!strict
-- turns a stride and a moment in it into a body pose in the terms of Data/Swings
local Gaits = require("../Data/Gaits")

local Gait = {}
local TAU = math.pi * 2
local FLOOR = -2.92

-- along is 0.5 at the front of a step and -0.5 at the back
local function path(stride: Gaits.Stride, phase: number): (number, number)
	local p = phase % 1
	if p < stride.duty then
		local x = p / stride.duty
		-- the heel comes up before the toes let go
		return 0.5 - x, math.max(0, x - 0.7) / 0.3 * math.min(0.28, stride.lift * 0.5)
	end
	local x = (p - stride.duty) / (1 - stride.duty)
	local smooth = x * x * (3 - 2 * x)
	local heel = math.min(0.28, stride.lift * 0.5) * (1 - x) ^ 2
	return smooth - 0.5, math.sin(math.pi * x ^ 0.75) * stride.lift + heel
end

local function hang(spec: { any }, x: number, y: number, z: number): { any }
	local at = spec[1]
	return { { at[1] + x, at[2] + y, at[3] + z }, spec[2], spec[3] }
end

-- how much of its full length a step has, size is 0 to 1
local function full(size: number): number
	return 0.35 + 0.65 * size
end

-- a foot is down for at least this share of a cycle, and no body makes more cycles a second
local SHORTEST, QUICKEST = 0.2, 4.5
-- the stride and the cycles a second with which the feet stand still on the ground at this speed. Going faster than the
-- stride was drawn for takes a bit of everything: longer as far as the legs reach, quicker, each foot down for less
function Gait.match(s: Gaits.Stride, size: number, speed: number): (Gaits.Stride, number)
	local fast = speed / (s.stride * full(size) * s.rate / s.duty)
	if fast <= 1 then
		return s, s.rate * fast
	end
	local out = table.clone(s)
	out.stride = math.max(s.stride, math.min(s.stride * math.sqrt(fast), 2.4 - s.sink))
	out.duty = math.max(SHORTEST, s.duty / math.sqrt(fast * s.stride / out.stride))
	if not s.paws then
		-- lower hips, or the foot in front would not reach the ground
		local over = math.max(0, out.stride - 2.4 + s.sink)
		out.sink -= (0.15 + 0.15 * over) * math.min(1, (fast - 1) / 0.4)
	end
	return out, math.min(QUICKEST, speed * out.duty / (out.stride * full(size)))
end

-- degrees the hips turn towards where the feet go; walking backwards they turn the other way round
function Gait.heading(x: number, z: number): number
	local angle = math.deg(math.atan2(-x, -z))
	if math.abs(angle) > 100 then
		angle -= math.sign(angle) * 180
	end
	return math.clamp(angle, -65, 65)
end

-- phase counts full cycles, x and z are the way to go as seen by the body, size is 0 to 1 for short and full steps
function Gait.step(s: Gaits.Stride, phase: number, x: number, z: number, size: number): any
	local wave = phase * TAU
	local ahead = -z
	local heading = Gait.heading(x, z)
	local lean = s.lean * (if ahead >= 0 then 0.35 + 0.65 * ahead else 0.35 + 0.6 * ahead) * (0.4 + 0.6 * size)
	local tip = s.lean * x * 0.35 * size
	local bounce = -math.cos(2 * (wave - 0.5)) * s.bob * size
	local late = -math.cos(2 * (wave - 1.3)) * (s.heft or 0) * size
	local side = math.sin(wave + 0.4) * size
	local turn = math.cos(wave) * s.twist * size
	local feet = {}
	for i, sign in { 1, -1 } do
		if s.hover then
			local drift = math.sin(wave + i * 1.4) * 0.1
			feet[i] = { sign * s.width, 0.3 + i * 0.16 - lean * 0.022 + drift, s.hover + i * 0.22 + drift, 0 }
		else
			local offset = if s.paws then (i - 1) * 0.14 else (i - 1) * 0.5
			local along, height = path(s, phase + offset)
			along *= s.stride * full(size)
			feet[i] = { sign * s.width + x * along, z * along, height * (0.4 + 0.6 * size), heading * 0.8 }
		end
	end
	local key: any = {
		t = 0,
		rightFoot = feet[1],
		leftFoot = feet[2],
		grip = s.grip or 0,
	}
	if s.paws then
		-- both ends of the spine take turns, stretched in the air and gathered over the paws
		local flex = math.sin(wave + 0.6)
		key.body = { 0, s.sink + math.sin(wave - 0.6) * s.bob * size, 0, s.lean + flex * 9 * size, heading * 0.9, 0 }
		key.chest = { -flex * 11 * size, 0, 0 }
		local a = math.rad(heading * 0.9)
		for i, name in { "right", "left" } do
			local spec = (s :: any)[name]
			local along, height = path(s, phase + 0.46 + (i - 1) * 0.14)
			along *= s.stride * 0.62 * full(size)
			local px, pz = spec[1][1], -s.paws
			key[name] = {
				{
					px * math.cos(a) + pz * math.sin(a) + x * along,
					spec[1][2] + height * 0.9,
					-px * math.sin(a) + pz * math.cos(a) + z * along,
				},
				{ -math.sin(a), 0.05, -math.cos(a) },
				spec[3],
			}
		end
		return key
	end
	key.body = { side * s.sway, s.sink + bounce, 0, lean, turn + heading * 0.6, tip - side * s.roll }
	key.chest = { s.chest[1], s.chest[2] - turn * 1.6 - heading * 0.5, s.chest[3] + side * s.roll * 0.6 }
	local reach = math.cos(wave)
	local armR, armL = (s.armR or 0) * reach * size, (s.armL or 0) * -reach * size
	local shift, drop = side * s.sway * 0.8, bounce * 0.8 + late
	local strum = if s.strum then math.sin(wave * 2) * s.strum else 0
	key.right = hang(s.right, shift, drop + strum + math.max(0, -armR) * 0.35, armR)
	key.left = hang(s.left, shift, drop + math.max(0, -armL) * 0.35, armL)
	if s.stick then
		local along, height = path(s, phase + 0.5)
		key.right = hang(s.right, shift, height * 0.5, z * along * 1.1 * size)
	end
	if s.drag then
		local aim = s.right[2]
		local down = math.clamp((key.right[1][2] - FLOOR) / s.drag, 0, 0.9)
		local flat = math.sqrt((1 - down * down) / (aim[1] ^ 2 + aim[3] ^ 2))
		key.right[2] = { aim[1] * flat, -down, aim[3] * flat }
	end
	return key
end

-- standing: breathing, and whatever the hands cannot leave alone
function Gait.rest(style: Gaits.Style, now: number): any
	local key = table.clone(style.idle)
	local wave = math.sin(now * 1.9)
	local slow = math.sin(now * 0.7)
	local b, c = key.body, key.chest
	local lift = wave * 0.03 * style.breath
	key.body = { b[1] + slow * 0.04, b[2] + lift, b[3], b[4], b[5] + slow * 1.5, b[6] + slow * 0.8 }
	key.chest = { c[1] + wave * 1.6 * style.breath, c[2], c[3] }
	if style.strum then
		key.body[6] += math.sin(now * 2.6) * 2.5
		key.right = hang(key.right, 0, math.sin(now * 7.8) * style.strum, 0)
	end
	return key
end

return Gait
