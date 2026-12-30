--!strict
-- how the block body tilts with its own weight and where its hips point. Angles in radians, speeds in studs a second
local Lean = {}

-- a spring that is worked out, not stepped, so it is the same at every frame rate. damp below 1 goes past the goal
function Lean.spring(at: number, speed: number, goal: number, quick: number, damp: number, dt: number): (number, number)
	local off, fade = at - goal, math.exp(-damp * quick * dt)
	if damp >= 1 then
		local push = speed + quick * off
		return goal + (off + push * dt) * fade, (speed - quick * push * dt) * fade
	end
	local wave = quick * math.sqrt(1 - damp * damp)
	local push = (speed + damp * quick * off) / wave
	local c, s = math.cos(wave * dt), math.sin(wave * dt)
	return goal + (off * c + push * s) * fade, (speed * c - (damp * speed + quick * off) * s * quick / wave) * fade
end

-- the speed his weight has got used to. It comes after the real one and swings past it, which is what makes him rock back
-- once when he stops
function Lean.remember(old: number, change: number, now: number, dt: number): (number, number)
	return Lean.spring(old, change, now, 8, 0.62, dt)
end

-- the most he tilts: setting off (the sprint is bent forward already), braking, into a curve walking and sprinting
Lean.OFF, Lean.BRAKE, Lean.CURVE, Lean.BANK = math.rad(13), math.rad(17), math.rad(9), math.rad(20)
local SOFT, WALK, SPRINT = 11, 16, 34

-- the tilt for this speed and the remembered one, both along the ground: the way the head goes, its length is the angle
function Lean.target(x: number, z: number, oldX: number, oldZ: number): (number, number)
	local dx, dz = x - oldX, z - oldZ
	local wayX, wayZ = x + oldX, z + oldZ
	local long = math.sqrt(wayX * wayX + wayZ * wayZ)
	if long < 0.01 then
		return 0, 0
	end
	wayX, wayZ = wayX / long, wayZ / long
	local along, aside = dx * wayX + dz * wayZ, dz * wayX - dx * wayZ
	local fast = math.clamp((math.sqrt(x * x + z * z) - WALK) / (SPRINT - WALK), 0, 1)
	along = math.tanh(along / SOFT) * (if along > 0 then Lean.OFF else Lean.BRAKE)
	aside = math.tanh(aside / SOFT) * (Lean.CURVE + (Lean.BANK - Lean.CURVE) * fast)
	return wayX * along - wayZ * aside, wayZ * along + wayX * aside
end

-- where the hips point for this way as seen by the body, left is above 0. Far enough round he goes backwards, and does
-- not change his mind when he goes almost straight to the side
local TO_BACK, TO_FRONT = math.rad(112), math.rad(96)
function Lean.hips(x: number, z: number, back: boolean): (number, boolean)
	local angle = math.atan2(-x, -z)
	back = math.abs(angle) > (if back then TO_FRONT else TO_BACK)
	if back then
		angle -= math.sign(angle) * math.pi
	end
	return angle, back
end

-- a clip bent this far (a sine) towards the front, for a step that goes z: upright to the side, a little back backwards
function Lean.bend(ahead: number, z: number): number
	local back = math.clamp(z, 0, 1)
	local aside = 1 - math.clamp(math.abs(z), 0, 1)
	return ahead * (1 - 0.3 * aside) * (1 - back) + 0.13 * back
end

return Lean
