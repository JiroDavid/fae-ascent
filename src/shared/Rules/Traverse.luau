--!strict
-- what a body can do with the walls and tops around it: which ledges it can take and how, the flight to a marker, which
-- marker is meant, and what a press of the jump key does. Only numbers, the world is read by src/client/Probe.luau
local Traverse = {}

export type Kind = "step" | "vault" | "mantle" | "hang"
export type Edge = {
	-- studs from the feet to the top
	height: number,
	-- the up part of the wall's and the top's normal
	face: number,
	top: number,
	-- studs of flat top behind the lip
	depth: number,
	-- a body fits standing on top; past: it fits behind a thin wall
	room: boolean,
	past: boolean,
	-- nothing solid over the lip on the way up
	clear: boolean,
	noClimb: boolean,
}

-- the engine walks up anything lower than a step by itself; stairs of 1.5 studs must not turn into vaults
Traverse.STEP, Traverse.VAULT, Traverse.REACH = 1.8, 3.5, 7.5
-- a wall leans at most this much, a top has to be nearly flat
local WALL, FLAT = 0.3, 0.8
-- feet need this much of the top
Traverse.DEPTH = 1

-- how an edge is taken, and why not when it is not. climbing: the stick is held towards the wall
function Traverse.classify(edge: Edge, climbing: boolean): (Kind?, string?)
	if edge.noClimb then
		return nil, "tagged"
	elseif math.abs(edge.face) > WALL then
		return nil, "slope"
	elseif edge.top < FLAT then
		return nil, "steep top"
	elseif edge.height > Traverse.REACH then
		return nil, "too high"
	elseif edge.height < 0.05 then
		return nil, "too low"
	elseif edge.height < Traverse.STEP then
		return "step", nil
	elseif not edge.clear then
		return nil, "blocked"
	end
	local thin = edge.depth < Traverse.DEPTH
	if edge.height <= Traverse.VAULT then
		if thin and not edge.past then
			return nil, "thin"
		elseif not thin and not edge.room then
			return nil, "low roof"
		end
		return "vault", nil
	elseif thin then
		return nil, "thin"
	elseif not edge.room then
		return nil, "low roof"
	end
	return if climbing then "mantle" else "hang", nil
end

export type Arc = { time: number, up: number, along: number, gravity: number }

-- how far away a marker may be, how fast the flight may go
Traverse.FAR, Traverse.NEAR = 28, 4
local FASTEST, HIGHEST = 65, 16
Traverse.SHORT, Traverse.LONG = 0.4, 0.55

-- the flight that lands on a point, flat studs away and dy higher. Nothing when it is out of reach
function Traverse.arc(flat: number, dy: number, gravity: number): Arc?
	local far = math.sqrt(flat * flat + dy * dy)
	if far > Traverse.FAR or far < Traverse.NEAR or dy > HIGHEST then
		return nil
	end
	local share = math.clamp((far - 8) / (Traverse.FAR - 8), 0, 1)
	local time = Traverse.SHORT + (Traverse.LONG - Traverse.SHORT) * share
	local along = flat / time
	if along > FASTEST then
		return nil
	end
	return { time = time, up = dy / time + gravity * time / 2, along = along, gravity = gravity }
end

-- studs along the ground and up after t seconds
function Traverse.at(arc: Arc, t: number): (number, number)
	return arc.along * t, arc.up * t - arc.gravity * t * t / 2
end

-- a marker as it is seen: look and way are how much it lies ahead of the camera and of the stick, -1 to 1
export type Seen = { look: number, way: number, far: number }
local LEAST, BETTER = 0.45, 0.1

function Traverse.score(seen: Seen): number
	-- the middle of the screen counts fully, some 50 degrees off it not at all
	local centre = math.clamp((seen.look - 0.64) / 0.36, 0, 1)
	local near = math.clamp(1 - seen.far / Traverse.FAR, 0, 1)
	return 0.5 * centre + 0.3 * math.clamp(seen.way, 0, 1) + 0.2 * near
end

-- the best of these scores. The one that is chosen already stays until another is clearly better
function Traverse.choose<K>(scores: { [K]: number }, current: K?): K?
	local best: K?, high = nil, LEAST
	for key, score in scores do
		if score > high or (score == high and best == nil) then
			best, high = key, score
		end
	end
	if current ~= nil and best ~= current then
		local now = scores[current]
		if now and now >= LEAST and high < now + BETTER then
			return current
		end
	end
	return best
end

-- where a marker is: an attachment is the point itself, of a part it is the middle of the top
function Traverse.point(perch: any): any
	if perch:IsA("Attachment") then
		return perch.WorldPosition
	elseif perch:IsA("BasePart") then
		return perch.Position + Vector3.new(0, perch.Size.Y / 2, 0)
	end
	return nil
end

-- which of the three poses a flight has: long ones stretch, the others lead with one leg or the other. It follows from
-- where the marker is, so everybody who watches picks the same one
function Traverse.hop(x: number, z: number, far: number): string
	if far > 17 then
		return "hop_far"
	end
	return if math.floor(x / 5) % 2 == math.floor(z / 5) % 2 then "hop" else "hop_l"
end

Traverse.COYOTE, Traverse.BUFFER = 0.1, 0.12

export type Air = {
	grounded: boolean,
	-- seconds since the feet left the ground, and whether a jump did that
	time: number,
	jumped: boolean,
	used: boolean,
	-- seconds until the ground at this speed, huge when it is far
	landing: number,
}

-- what the jump key does: coyote is a normal jump just after running off an edge, buffer keeps the press for the
-- landing. Nothing on the ground, the engine jumps there
function Traverse.press(air: Air): ("coyote" | "double" | "buffer")?
	if air.grounded then
		return nil
	elseif not air.jumped and air.time <= Traverse.COYOTE then
		return "coyote"
	elseif air.landing <= Traverse.BUFFER then
		return "buffer"
	elseif air.used then
		return "buffer"
	elseif air.time > 0.12 then
		return "double"
	end
	return nil
end

-- eases a leftover error away inside a window: 0 before it, 1 from its end on
function Traverse.ease(t: number, from: number, to: number): number
	local x = math.clamp((t - from) / math.max(to - from, 1e-4), 0, 1)
	return x * x * (3 - 2 * x)
end

return Traverse
