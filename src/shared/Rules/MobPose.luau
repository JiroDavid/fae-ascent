--!strict
-- moves a body as a whole: all of it for an enemy without clips, and the jerk of a blow on top of any clip
-- numbers only, MobView turns them into CFrames. +y up, -z ahead; tilt is an axis with its length in radians, so a body
-- can fall in any direction
local Enemy = require("./Enemy")
local Mobs = require("../Data/Mobs")

-- x, y, z: how far from standing. tiltX leans back when more than zero, tiltZ leans left. tall: times the height
export type Pose = { x: number, y: number, z: number, tiltX: number, tiltZ: number, tall: number }

local MobPose = {}

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- there in two frames, swings back past the middle and settles
local function whip(t: number, fade: number, beat: number): number
	return math.min(1, t / 0.035) * math.exp(-fade * t) * math.cos(beat * t)
end

-- 1 on every blow of an attack, on the same moment the server hurts, 0 before the release and long after
function MobPose.blow(attack: Mobs.Attack, t: number): number
	local best, from = 0, attack.release
	local hits = if attack.sweep then { attack.sweep.from + 0.06 } else attack.hits
	for _, hit in hits do
		if t >= from and t <= hit then
			local x = (t - from) / math.max(hit - from, 1e-3)
			best = math.max(best, x * x)
		elseif t > hit then
			best = math.max(best, 1 - smooth((t - hit) / 0.35))
		end
		from = hit + 0.12
	end
	return best
end

local function attackPose(attack: Mobs.Attack, t: number, stand: number): Pose
	local wound = smooth(t / math.max(attack.release * 0.8, 0.05)) * (1 - smooth((t - attack.release) / 0.1))
	local blow = MobPose.blow(attack, t)
	local pose = { x = 0, y = 0, z = 0, tiltX = 0.4 * wound - 0.6 * blow, tiltZ = 0, tall = 1 - 0.22 * wound }
	pose.z = 0.5 * wound - 0.8 * blow
	if attack.style == "leap" and attack.travel then
		-- on the ground again exactly when it lands
		local x = math.clamp((t - attack.travel.from) / (attack.travel.to - attack.travel.from), 0, 1)
		pose.y = 4 * (stand * 0.6 + 2) * x * (1 - x)
		pose.tall += 0.25 * math.sin(math.pi * x)
	elseif attack.style == "charge" and attack.sweep and t > attack.sweep.from and t < attack.sweep.to then
		pose.tiltX = -0.3
		pose.y = 0.5 * math.abs(math.sin(t * 22))
	end
	return pose
end

export type Moment = {
	state: string,
	-- seconds since the state began
	t: number,
	attack: Mobs.Attack?,
	react: string?,
	-- the way the blow pushed, as the body sees it
	wayX: number,
	wayZ: number,
	speed: number,
	-- a running clock and a number of its own, so a group does not breathe in step
	clock: number,
	seed: number,
}

function MobPose.at(m: Moment, stand: number, radius: number): Pose
	local state, t = m.state, m.t
	if m.attack and (state == "telegraph" or state == "strike" or state == "recover") then
		return attackPose(m.attack, t, stand)
	end
	local x, z = m.wayX, m.wayZ
	local function fallen(lie: number, lift: number): Pose
		local lean = 1.5 * lie
		return { x = 0, y = lift + radius * 0.7 * lie, z = 0, tiltX = z * lean, tiltZ = -x * lean, tall = 1 }
	end
	if state == "stagger" then
		local e = if m.react then whip(t, if m.react == "light" then 7 else 4, 6) else 0
		-- held still it sways
		local sway = 0.1 * math.sin(m.clock * 8 + m.seed)
		return {
			x = x * 0.8 * e,
			y = -0.15 * math.abs(e),
			z = z * 0.8 * e,
			tiltX = z * 0.55 * e + (if m.react then 0 else 0.12),
			tiltZ = -x * 0.55 * e + (if m.react then 0 else sway),
			tall = 1 - 0.08 * math.abs(e),
		}
	elseif state == "kneel" then
		local down = smooth(t / 0.2)
		return {
			x = 0,
			y = 0,
			z = 0,
			tiltX = -0.3 * down,
			tiltZ = 0.06 * math.sin(m.clock * 5),
			tall = 1 - 0.3 * down,
		}
	elseif state == "launched" then
		if m.react == "slam" then
			return fallen(smooth(t / Enemy.TIMES.slammed), 0)
		end
		local f = math.clamp(t / Enemy.TIMES.launched, 0, 1)
		return fallen(smooth(f), 4 * 5 * f * (1 - f))
	elseif state == "downed" then
		local bounce = math.sin(math.clamp(t / 0.22, 0, 1) * math.pi) * 0.5
		return fallen(1, bounce)
	elseif state == "rise" then
		return fallen(1 - smooth(t / Enemy.TIMES.rise), 0)
	elseif state == "pinned" then
		return {
			x = 0,
			y = 0.4,
			z = 0,
			tiltX = 0.25,
			tiltZ = 0.03 * math.sin(m.clock * 40),
			tall = 1,
		}
	elseif state == "roar" then
		-- swells up, holds and shakes
		local up = smooth(t / 0.5)
		return {
			x = 0.06 * math.sin(m.clock * 47) * up,
			y = 0,
			z = 0,
			tiltX = 0.22 * up,
			tiltZ = 0.02 * math.sin(m.clock * 41) * up,
			tall = 1 + 0.1 * up,
		}
	elseif state == "dead" then
		return fallen(smooth(t / 0.45), 0)
	end
	if m.speed > 0.4 then
		local hop = math.abs(math.sin(m.clock * (4 + m.speed * 0.4) + m.seed))
		return { x = 0, y = hop * stand * 0.18, z = 0, tiltX = -0.1, tiltZ = 0, tall = 0.94 + hop * 0.1 }
	end
	return { x = 0, y = 0, z = 0, tiltX = 0, tiltZ = 0, tall = 1 + 0.03 * math.sin(m.clock * 3 + m.seed) }
end

-- how hard each kind of blow jerks a body that keeps its stance
local FLINCH = { light = 0.2, heavy = 0.34, launch = 0.42, slam = 0.42 }
MobPose.FLINCH = 0.45

-- the jerk alone, t seconds after the blow touched: how far it leans over, along the way it was pushed
function MobPose.flinch(react: string?, t: number): number
	if t < 0 or t >= MobPose.FLINCH then
		return 0
	end
	local size = (FLINCH :: any)[react or "light"] or FLINCH.light
	return size * whip(t, 7, 10) * (1 - smooth((t - 0.3) / 0.15))
end

-- what a boss does with a blow: chest and head turn away from it and come back, in radians for each of the two. Unlike
-- the jerk it stands for a moment, or on something this heavy nobody would see it
local RECOIL = { light = 3.2, heavy = 5.5, launch = 6, slam = 6 }
function MobPose.recoil(react: string?, t: number): number
	if t < 0 or t >= MobPose.FLINCH then
		return 0
	end
	local degrees = (RECOIL :: any)[react or "light"] or RECOIL.light
	local back = if degrees > RECOIL.light then 0.3 else 0.22
	return math.rad(degrees) * smooth(t / 0.05) * (1 - smooth((t - 0.12) / back))
end

---------------------------------------------------------------- moving like something alive (MobView)

-- a gait plays between these shares of the speed it was drawn for
MobPose.SLOWEST, MobPose.FASTEST = 0.75, 1.3

function MobPose.rate(speed: number, drawn: number): number
	return math.clamp(speed / math.max(drawn, 0.01), MobPose.SLOWEST, MobPose.FASTEST)
end

-- walk or run for a speed, from the speeds the two were drawn for: whichever has to be bent less
function MobPose.gait(speed: number, walk: number, run: number?): "walk" | "run"
	return if run and speed > math.sqrt(walk * run) then "run" else "walk"
end

-- one step of a critically damped spring: where it is and how fast after dt. It gathers speed and brakes, never swings
function MobPose.spring(x: number, v: number, goal: number, w: number, dt: number): (number, number)
	local off = x - goal
	local e = math.exp(-w * dt)
	local temp = (v + w * off) * dt
	return goal + (off + temp) * e, (v - w * temp) * e
end

-- how the whole body leans, radians: roll into a turn (more than 0 leans left, as a turn to the left wants) and pitch
-- (more than 0 is nose up) as it sets off, down as it brakes. radius: a long body tips less or its ends go into the ground
function MobPose.lean(speed: number, spin: number, accel: number, radius: number): (number, number)
	local size = math.min(1, 3 / math.max(radius, 1))
	local roll = math.clamp(speed * spin / 90, -0.17, 0.17) * size
	local pitch = math.clamp(accel * 0.0022, -0.085, 0.085) * size
	return roll, pitch
end

-- how far chest, neck and head together turn after somebody, and which share of that each of the three takes
MobPose.LOOK = { yaw = math.rad(60), pitch = math.rad(22), chest = 0.2, neck = 0.5, head = 0.3 }

return MobPose
