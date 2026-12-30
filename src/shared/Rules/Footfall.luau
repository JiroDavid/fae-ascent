--!strict
-- what a foot does to the ground it comes down on: how loud a step is, what flies up from which ground and how much of
-- it, and how hard a landing is. No engine types, client/Steps and client/StepFx turn it into sounds and particles.
-- Which material is which ground stands in Data/SoundMap, how a ground sounds in Data/SoundLibrary
local Footfall = {}

-- puff: soft dust close over the ground. bits: grains, blades or drops that fall back down
export type Look = {
	-- mixed with the colour of the ground itself, own is the share of that
	color: { number },
	own: number,
	puff: number,
	bits: ("grain" | "blade" | "drop")?,
	many: number,
	-- slower than this nothing flies up, studs a second
	from: number,
	-- how solid the puff is, 0 to 1
	thick: number,
}

local function look(
	color: { number },
	own: number,
	puff: number,
	thick: number,
	from: number,
	bits: any,
	many: number
): Look
	return { color = color, own = own, puff = puff, thick = thick, from = from, bits = bits, many = many }
end

local WALKS, SPRINTS = 8, 27
Footfall.SPRINTS = SPRINTS

Footfall.LOOKS = {
	-- a clean floor: nothing but a breath of dust under a sprint
	stone = look({ 176, 170, 160 }, 0.5, 0.45, 0.16, SPRINTS, nil, 0),
	wood = look({ 170, 152, 128 }, 0.4, 0.4, 0.14, SPRINTS, nil, 0),
	metal = look({ 170, 170, 172 }, 0.2, 0.3, 0.1, SPRINTS, nil, 0),
	cloth = look({ 190, 182, 172 }, 0.4, 0.35, 0.1, SPRINTS, nil, 0),
	ice = look({ 226, 236, 242 }, 0.3, 0.35, 0.16, SPRINTS, "grain", 2),
	gravel = look({ 160, 152, 140 }, 0.6, 0.7, 0.26, WALKS, "grain", 2),
	dirt = look({ 150, 128, 102 }, 0.6, 1, 0.34, WALKS, "grain", 1),
	mud = look({ 104, 84, 66 }, 0.6, 0.3, 0.2, WALKS, "drop", 2),
	sand = look({ 214, 194, 156 }, 0.6, 1.1, 0.4, WALKS, "grain", 3),
	snow = look({ 240, 244, 250 }, 0.2, 1.1, 0.5, WALKS, "grain", 4),
	grass = look({ 150, 146, 112 }, 0.3, 0.5, 0.16, WALKS, "blade", 2),
	leaves = look({ 142, 138, 100 }, 0.4, 0.5, 0.16, WALKS, "blade", 3),
	water = look({ 222, 236, 244 }, 0, 0.6, 0.24, 3, "drop", 5),
} :: { [string]: Look }

function Footfall.look(ground: string): Look
	return Footfall.LOOKS[ground] or Footfall.LOOKS.stone
end

local function share(x: number, from: number, to: number): number
	return math.clamp((x - from) / (to - from), 0, 1)
end

---------------------------------------------------------------- steps

-- slower than this somebody only shifts his weight
Footfall.SLOW = 3
-- a crouch is heard this much, and nothing flies up
local SOFT = 0.35

-- speed in studs a second. Volume of the step, 0 for none
function Footfall.volume(speed: number, soft: boolean): number
	if speed < Footfall.SLOW then
		return 0
	end
	return (0.38 + 0.62 * share(speed, WALKS, 36)) * (if soft then SOFT else 1)
end

-- a hurried foot sounds a little shorter and higher, a careful one lower
function Footfall.pitch(speed: number, soft: boolean): number
	return (0.95 + 0.1 * share(speed, WALKS, 36)) * (if soft then 0.92 else 1)
end

export type Kick = { size: number, puffs: number, bits: number, thick: number }

-- what one step throws up, nothing on clean ground and for careful feet
function Footfall.kick(ground: string, speed: number, soft: boolean): Kick?
	local it = Footfall.look(ground)
	if soft or speed < math.max(it.from, Footfall.SLOW) then
		return nil
	end
	local hurry = share(speed, WALKS, 36)
	return {
		size = it.puff * (0.6 + 0.6 * hurry),
		puffs = if hurry > 0.6 then 2 else 1,
		bits = math.floor(it.many * (0.5 + 0.7 * hurry) + 0.5),
		thick = it.thick * (0.55 + 0.45 * hurry),
	}
end

---------------------------------------------------------------- landings

-- studs a second down: a hop off a step, and a fall off a roof
local SOFTEST, HARDEST = 25, 130
-- from here on the whole body takes it, the same as the clip land_heavy
Footfall.HARD = 70

export type Landing = {
	hard: boolean,
	force: number,
	volume: number,
	pitch: number,
	-- clouds all round him, the size of one, and grains or drops
	puffs: number,
	size: number,
	bits: number,
	thick: number,
	-- for the camera, 0 when it stays still
	trauma: number,
}

-- down: how fast he fell, above 0. long: he was in the air long enough for a hard landing
function Footfall.land(ground: string, down: number, long: boolean): Landing
	local it = Footfall.look(ground)
	local force = share(down, SOFTEST, HARDEST)
	local hard = long and down > Footfall.HARD
	local clean = it.from >= SPRINTS
	return {
		hard = hard,
		force = force,
		volume = if hard then 0.8 + 0.4 * force else 0.45 + 0.55 * force,
		pitch = 1.06 - 0.16 * force,
		puffs = if hard then 8 elseif clean and force < 0.15 then 0 else 5,
		size = (0.5 + 0.5 * it.puff) * (0.8 + 1.7 * force) * (if hard then 1.25 else 1),
		bits = math.floor(it.many * (1 + 3 * force) * (if hard then 1.5 else 1) + 0.5),
		-- even a clean floor has dust in its joints when a body falls on it
		thick = math.max(it.thick, if hard then 0.32 else 0) * (0.7 + 0.3 * force),
		trauma = if hard then 0.2 + 0.25 * force else 0,
	}
end

---------------------------------------------------------------- the moment a foot comes down

-- studs a sole comes up before the next step counts, how near its lowest it is down, and how fast that lowest follows
-- somebody on a slope. The knee of a stiff leg dips low in the middle of its swing, so it may not follow quickly
local LIFT, DOWN, FOLLOW = 0.2, 0.12, 0.12
-- a foot that fell this fast and stops has met something higher, a stair
local FELL, STOPS = 3.5, 0.5

export type Foot = { low: number, up: boolean, last: number, fell: boolean }

function Footfall.foot(): Foot
	return { low = 0, up = false, last = math.huge, fell = false }
end

-- height: the lowest corner of the sole over the ground his root stands on. "down" when the foot is there, "stair" when
-- it stopped above that: only a look at the ground tells whether it stands on something, then call Footfall.set
function Footfall.feel(foot: Foot, height: number, dt: number): ("down" | "stair")?
	local speed = if foot.last == math.huge then 0 else (height - foot.last) / math.max(dt, 1e-4)
	foot.last = height
	foot.low = math.min(foot.low + FOLLOW * dt, height)
	if height > foot.low + LIFT then
		foot.up = true
	end
	if not foot.up then
		return nil
	elseif height < foot.low + DOWN then
		foot.up, foot.fell = false, false
		return "down"
	elseif speed < -FELL then
		foot.fell = true
	elseif foot.fell and speed > -STOPS then
		foot.fell = false
		return "stair"
	end
	return nil
end

-- it stands on something higher: from here on that is the ground
function Footfall.set(foot: Foot)
	foot.up, foot.fell, foot.low = false, false, foot.last
end

-- the lowest corner of a box: the height of its middle, half its size, and how much of each axis points up
function Footfall.sole(y: number, hx: number, hy: number, hz: number, ux: number, uy: number, uz: number): number
	return y - math.abs(ux) * hx - math.abs(uy) * hy - math.abs(uz) * hz
end

return Footfall
