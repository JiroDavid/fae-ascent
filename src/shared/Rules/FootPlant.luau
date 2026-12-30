--!strict
-- how the stiff legs of the six block body (client/BodyFeet) find the ground: how much each kind of clip takes part, what
-- a foot does with the height under it, how far the pelvis gives. No engine types. Rules/Footing is about edges
local FootPlant = {}

-- where the clips plant their soles, seen from the root
FootPlant.FLOOR = -3
-- how far a leg slides into the body and out of it, the same as in client/Body6
FootPlant.IN, FootPlant.OUT = -0.75, 0.2
-- a floor higher or lower than this is a wall or a drop, and the foot stays as it is drawn
FootPlant.UP, FootPlant.DOWN = 1.2, -1.5
-- a foot follows the body when it is this far from where it stands, in studs and radians
FootPlant.FAR, FootPlant.TURNED = 0.5, 0.55

local SPRINT, CAST = 0.5, 0.6
-- clips of the movement that are drawn on the ground
local GROUND = { "move_land", "move_sprint_", "move_turn", "move_crouch" }
-- a sole this high still carries, and this high it does not any more
local CARRIES, SWINGS = 0.25, 0.8
local LEAN, LEAN_MOST = 0.5, math.rad(14)

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
FootPlant.smooth = smooth

function FootPlant.share(kind: string, clip: string?, pace: number): number
	if kind == "ground" then
		return 1 - (1 - SPRINT) * math.clamp(pace, 0, 1)
	elseif kind == "cast" then
		return CAST
	elseif kind == "play" and clip then
		for _, name in GROUND do
			if string.sub(clip, 1, #name) == name then
				return 1
			end
		end
	end
	return 0
end

-- 1 for a foot that stands, 0 for one in the air. lift: of its sole in the clip
function FootPlant.carries(lift: number): number
	return 1 - smooth((lift - CARRIES) / (SWINGS - CARRIES))
end

-- what is added under a foot. One that swings stays out of the step ahead, one that lands is all the way on it
function FootPlant.under(height: number?, lift: number): number
	-- asked this way round, a height that is no number is none
	if not height or not (height <= FootPlant.UP and height >= FootPlant.DOWN) then
		return 0
	end
	return math.max(height * FootPlant.carries(lift), math.min(height, height - lift))
end

-- how far the pelvis sinks (less than zero: rises) so that both legs reach. a and b: how far each leg would have to slide,
-- carryA and carryB: whether it stands. The higher foot counts more, or it would go through the floor
function FootPlant.sink(a: number, b: number, carryA: number, carryB: number): number
	local down = math.max(0, a - FootPlant.OUT, b - FootPlant.OUT)
	local most = math.min(a + 1 - carryA, b + 1 - carryB) - FootPlant.IN
	return math.clamp(math.min(down, most), -0.6, 0.95)
end

-- a stiff leg only tilts its sole when the foot goes up the slope: how far along x and z, and how much higher it is there
function FootPlant.tilt(x: number, y: number, z: number): (number, number, number)
	local flat = math.sqrt(x * x + z * z)
	if flat < 0.01 or y < 0.6 then
		return 0, 0, 0
	end
	local far = 2 * math.tan(math.min(math.atan2(flat, y) * LEAN, LEAN_MOST))
	return -x / flat * far, far * flat / y, -z / flat * far
end

-- whether a planted foot has to come along
function FootPlant.steps(off: number, turned: number): boolean
	return off > FootPlant.FAR or math.abs(turned) > FootPlant.TURNED
end

-- seconds of that step; who whirls round takes quick ones
function FootPlant.time(off: number, turned: number): number
	return if off > 2 * FootPlant.FAR or math.abs(turned) > 2 * FootPlant.TURNED then 0.11 else 0.19
end

function FootPlant.approach(x: number, goal: number, rate: number, dt: number): number
	return goal + (x - goal) * math.exp(-rate * dt)
end

-- an angle the short way round
function FootPlant.wrap(angle: number): number
	return (angle + math.pi) % (2 * math.pi) - math.pi
end

return FootPlant
