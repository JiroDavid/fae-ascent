--!strict
-- where a six block one has to stand or sit so that he touches what is really there, and what his arms make of the
-- rest. Pure: server/Services/NpcPlaces finds the things, client/NpcBlocks bends the pose
local NpcFit = {}

-- the height over the floor the clips are drawn for, and the lowest and highest a place may be to be taken at all
type Kind = { drawn: number, low: number, high: number }
NpcFit.KINDS = {
	anvil = { drawn = 2.1, low = 1.2, high = 3.4 },
	counter = { drawn = 2.15, low = 1.6, high = 3.1 },
	rock = { drawn = 1.4, low = 0.7, high = 2.3 },
	seat = { drawn = 1.2, low = 0.7, high = 2.6 },
} :: { [string]: Kind }
-- studs from the post to look for one
NpcFit.SEARCH = { anvil = 14, counter = 9, rock = 8, seat = 9 } :: { [string]: number }

-- from the root to the near edge of a counter
local AT_COUNTER = 1.0

-- what a thing of this name is good for. seat: it is a Seat
function NpcFit.kind(name: string, seat: boolean): string?
	if seat then
		return "seat"
	end
	local lower = string.lower(name)
	if string.find(lower, "relief") or string.find(lower, "yard") or string.find(lower, "sign") then
		return nil
	elseif string.find(lower, "anvil") then
		return "anvil"
	elseif string.find(lower, "counter") then
		return "counter"
	elseif
		string.find(lower, "stool")
		or string.find(lower, "bench")
		or string.find(lower, "crate")
		or string.find(lower, "chair")
	then
		-- a workbench is not sat on, a tall pile of crates is left out by its height
		return if string.find(lower, "workbench") then nil else "seat"
	elseif string.find(lower, "boulder") or string.find(lower, "ore") == 1 or string.find(lower, "rock") then
		return "rock"
	end
	return nil
end

-- the face that is worked on or sat on: the highest of the parts that are big enough to be it
function NpcFit.top(parts: { { top: number, area: number } }): number?
	local most = 0
	for _, p in parts do
		most = math.max(most, p.area)
	end
	local top: number? = nil
	for _, p in parts do
		if p.area >= most * 0.4 and (not top or p.top > top) then
			top = p.top
		end
	end
	return top
end

-- middle: of the face, at its height. axis: along its longer side, flat. long, short: half its sides. look: of a Seat
export type Thing = { kind: string, middle: Vector3, axis: Vector3, long: number, short: number, look: Vector3? }
-- stand: the floor under the root. yaw: of the root. rise: how much higher the face is than the clips are drawn for
export type Spot = { stand: Vector3, yaw: number, rise: number }

local function yawOf(look: Vector3): number
	return math.atan2(-look.X, -look.Z)
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

-- the places he could take, the best first. from: the floor under his post
function NpcFit.spots(thing: Thing, from: Vector3): { Spot }
	local kind = NpcFit.KINDS[thing.kind]
	local height = thing.middle.Y - from.Y
	local out: { Spot } = {}
	if not kind or height < kind.low or height > kind.high then
		return out
	end
	local rise = height - kind.drawn
	local axis = flat(thing.axis).Unit
	local normal = axis:Cross(Vector3.yAxis)
	local toward = flat(from - thing.middle)
	if toward:Dot(normal) < 0 then
		normal = -normal
	end
	local function floor(at: Vector3): Vector3
		return Vector3.new(at.X, from.Y, at.Z)
	end
	if thing.kind == "anvil" or thing.kind == "rock" then
		local at = if thing.kind == "anvil" then Vector3.new(0.45, 0, -1.85) else Vector3.new(0.25, 0, -2)
		-- from his own side first, then square to the thing from either side and either end
		local ways = { if toward.Magnitude > 0.1 then -toward.Unit else -normal, -normal, normal, -axis, axis }
		for _, way in ways do
			local yaw = yawOf(way)
			local stand = floor(thing.middle - CFrame.Angles(0, yaw, 0):VectorToWorldSpace(at))
			table.insert(out, { stand = stand, yaw = yaw, rise = rise })
		end
	elseif thing.kind == "counter" then
		local room = math.max(0, thing.long - 1.2)
		local along = math.clamp(toward:Dot(axis), -room, room)
		for _, side in { 1, -1 } do
			local stand = floor(thing.middle + axis * along + normal * side * (thing.short + AT_COUNTER))
			table.insert(out, { stand = stand, yaw = yawOf(-normal * side), rise = rise })
		end
	else
		-- a seat carries the body whatever its height, so the whole of him goes up or down with it
		local stand = thing.middle - Vector3.yAxis * kind.drawn
		local ways = if thing.look then { flat(thing.look).Unit } else { normal, -normal }
		for _, way in ways do
			table.insert(out, { stand = stand, yaw = yawOf(way), rise = 0 })
		end
	end
	return out
end

-- ------------------------------------------------------------ the pose
local REACH, SHORT, LONG = 1.3, -0.35, 0.7

-- puts the fist (and what it holds, as it was turned) at goal, seen from the torso
local function reach(cf: { [string]: CFrame }, side: number, goal: CFrame)
	local arm, held = if side > 0 then "RA" else "LA", if side > 0 then "RW" else "LW"
	local shoulder = Vector3.new(1.5 * side, 0.5, 0)
	local way = goal.Position - shoulder
	if way.Magnitude < 0.05 then
		return
	end
	local new = way.Unit
	local old = -cf[arm].UpVector
	local axis = old:Cross(new)
	local turn = if axis.Magnitude > 1e-5
		then CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(old:Dot(new), -1, 1)))
		else CFrame.identity
	local slide = math.clamp(way.Magnitude - REACH, SHORT, LONG)
	local block = CFrame.new(shoulder + new * (slide + 0.5)) * turn * cf[arm].Rotation
	cf[arm] = block
	cf[held] = block:ToObjectSpace(CFrame.new(shoulder + new * (slide + REACH)) * goal.Rotation)
end

local function lowest(torso: CFrame, block: CFrame): number
	local world = torso * block
	local low = math.huge
	for x = -0.5, 0.5 do
		for y = -1, 1, 2 do
			for z = -0.5, 0.5 do
				low = math.min(low, (world * Vector3.new(x, y, z)).Y)
			end
		end
	end
	return low
end

-- a copy of the pose for a face that is `rise` higher than drawn. kind: what is touched
function NpcFit.pose(pose: any, kind: string, rise: number): any
	if math.abs(rise) < 0.02 or kind == "seat" then
		return pose
	end
	local cf = table.clone(pose.cf)
	-- far down the arms alone do not get there: he bends his knees, the legs go up into the torso
	local drop = math.min(0, rise + 0.4)
	if drop < 0 then
		local up = cf.Torso:VectorToObjectSpace(Vector3.new(0, -drop, 0))
		cf.RL, cf.LL = cf.RL + up, cf.LL + up
		cf.Torso += Vector3.new(0, drop, 0)
	end
	local rest = rise - drop
	local lift = cf.Torso:VectorToObjectSpace(Vector3.new(0, 1, 0))
	if kind == "counter" then
		-- each arm until its lowest corner is that much higher than it was drawn
		for _, side in { 1, -1 } do
			local arm, held = if side > 0 then "RA" else "LA", if side > 0 then "RW" else "LW"
			local drawn = lowest(pose.cf.Torso, pose.cf[arm])
			local goal = cf[arm] * cf[held]
			for _ = 1, 12 do
				local err = drawn + rise - lowest(cf.Torso, cf[arm])
				goal += lift * err
				reach(cf, side, goal)
			end
		end
	else
		reach(cf, 1, cf.RA * cf.RW + lift * rest)
		if pose.grip > 0.5 then
			reach(cf, -1, cf.LA * cf.LW + lift * rest)
		end
	end
	return { cf = cf, hold = pose.hold, grip = 0, gripAt = pose.gripAt }
end

return NpcFit
