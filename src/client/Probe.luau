--!strict
-- reads the walls, tops and markers around your body. What it finds is judged by Rules/Traverse
local CollectionService = game:GetService("CollectionService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Stand = require(Shared.Rules.Stand)
local Traverse = require(Shared.Rules.Traverse)
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local Probe = {}

local UP = Vector3.yAxis
local FLAT = Vector3.new(1, 0, 1)
-- how high above the feet it feels for a wall: the chest, the knees and over the head
local HEIGHTS = { 3.5, 1.9, 5.6 }
-- a standing body, a little slimmer than it is so a wall it brushes does not count
local BODY = Vector3.new(1.6, 4.6, 1)
local TUCKED = Vector3.new(1.5, 3, 1)

export type Ledge = {
	kind: Traverse.Kind,
	-- on the edge, looking into the wall
	lip: CFrame,
	into: Vector3,
	depth: number,
	-- studs from the middle of the root to the wall
	gap: number,
	part: Instance,
}

-- it names every character there is, so it is kept for a moment
local filter: RaycastParams? = nil
local madeAt = -math.huge
local madeFor: Model? = nil
local function solid(char: Model): RaycastParams
	local now = os.clock()
	if filter and madeFor == char and now - madeAt < 0.5 then
		return filter
	end
	local made = Fx.groundOnly(char)
	filter, madeAt, madeFor = made, now, char
	return made
end

local function overlap(from: RaycastParams): OverlapParams
	local out = OverlapParams.new()
	out.FilterType = from.FilterType
	out.FilterDescendantsInstances = from.FilterDescendantsInstances
	out.RespectCanCollide = true
	return out
end

-- studs from the middle of the root to the soles
function Probe.stand(root: BasePart, hum: Humanoid): number
	return Stand.of(hum, root)
end

local function tagged(part: Instance): boolean
	local at: Instance? = part
	while at and at ~= workspace do
		if at:HasTag("NoClimb") then
			return true
		end
		at = at.Parent
	end
	return false
end

-- a body fits standing on this point
local function room(at: Vector3, face: Vector3, params: RaycastParams): boolean
	local middle = CFrame.lookAlong(at + UP * (BODY.Y / 2 + 0.25), face)
	if #workspace:GetPartBoundsInBox(middle, BODY, overlap(params)) == 0 then
		return true
	end
	-- the box around a big hollow mesh is mostly air, so ask its real shape from below and from above
	local slab = Vector3.new(BODY.X, 0.2, BODY.Z)
	local low, high = CFrame.lookAlong(at + UP * 0.35, face), CFrame.lookAlong(at + UP * (BODY.Y + 0.2), face)
	local down = workspace:Blockcast(high, slab, UP * -(BODY.Y + 0.6), params)
	return workspace:Blockcast(low, slab, UP * (BODY.Y - 0.2), params) == nil
		and down ~= nil
		and down.Position.Y - at.Y < 0.4
end

export type Wall = { at: Vector3, into: Vector3, gap: number, closed: boolean }

-- a wall ahead that is higher and wider than a body: what it touches, the way into it and how far off it is.
-- closed: marked as not to be climbed
function Probe.wall(char: Model, root: BasePart, hum: Humanoid, way: Vector3, reach: number): Wall?
	local params = solid(char)
	local from = root.Position
	local feet = from.Y - Probe.stand(root, hum)
	local first: RaycastResult? = nil
	-- the chest first, most of the time there is nothing and the rest is not asked for
	for _, spot in { { 3.5, 0 }, { 1.9, 0 }, { 5, 0 }, { 3.5, 0.9 }, { 3.5, -0.9 } } do
		local side = way:Cross(UP) * spot[2]
		local hit = workspace:Raycast(Vector3.new(from.X, feet + spot[1], from.Z) + side, way * reach, params)
		if not hit or math.abs(hit.Normal.Y) > 0.25 then
			return nil
		end
		local part = hit.Instance
		if not (part:IsA("Terrain") or (part:IsA("BasePart") and part.Anchored)) then
			return nil
		end
		first = first or hit
	end
	local hit = first :: RaycastResult
	local into = -(hit.Normal * FLAT).Unit
	return {
		at = hit.Position,
		into = into,
		gap = ((hit.Position - from) * FLAT):Dot(into),
		closed = tagged(hit.Instance),
	}
end

-- the edge of the wall ahead and how it may be taken, nothing when it may not. lift: as if it stood this much higher
function Probe.ledge(
	char: Model,
	root: BasePart,
	hum: Humanoid,
	way: Vector3,
	reach: number,
	climbing: boolean,
	lift: number?
): Ledge?
	local params = solid(char)
	local middle = root.Position + UP * (lift or 0)
	local feet = middle.Y - Probe.stand(root, hum)
	for _, height in HEIGHTS do
		local origin = Vector3.new(root.Position.X, feet + height, root.Position.Z)
		local hit = workspace:Spherecast(origin - way * 0.5, 0.6, way * (reach + 0.5), params)
		if not hit then
			continue
		end
		local part = hit.Instance
		if not (part:IsA("Terrain") or (part:IsA("BasePart") and part.Anchored)) then
			continue
		end
		-- a ball that touches a corner gives a slanted normal, a ray just under it the wall's own
		local low = Vector3.new(origin.X, hit.Position.Y - 0.08, origin.Z)
		local wall = workspace:Raycast(low - way * 0.5, way * (reach + 1.5), params) or hit
		local flat = wall.Normal * FLAT
		if flat.Magnitude < 0.1 or -flat.Unit:Dot(way) < 0.6 then
			continue
		end
		local into, edge = -flat.Unit, wall.Position
		local function top(depth: number, from: number, length: number): RaycastResult?
			local at = edge + into * depth
			return workspace:Raycast(Vector3.new(at.X, from, at.Z), UP * -length, params)
		end
		local crown = top(0.2, feet + Traverse.REACH + 0.5, Traverse.REACH + 0.5)
		if not crown then
			continue
		end
		local topY = crown.Position.Y
		local depth = 0.2
		for _, far in { 0.6, 1, 2, 3, 4 } do
			local more = top(far, topY + 1, 1.6)
			if not more or math.abs(more.Position.Y - topY) > 0.5 then
				break
			end
			depth = far
		end
		local lip = Vector3.new(edge.X, topY, edge.Z)
		local rise = topY + BODY.Y / 2 - middle.Y
		local above = CFrame.lookAlong(lip - into + UP * (TUCKED.Y / 2 + 0.4), into)
		local kind = Traverse.classify({
			height = topY - feet,
			face = wall.Normal.Y,
			top = crown.Normal.Y,
			depth = depth,
			room = depth >= Traverse.DEPTH and room(lip + into * math.min(1.2, depth), into, params),
			past = workspace:Blockcast(above, TUCKED, into * (depth + 3.5), params) == nil,
			clear = rise <= 0 or workspace:Blockcast(
				CFrame.lookAlong(middle, into),
				Vector3.new(1.5, 1.6, 0.6),
				UP * rise,
				params
			) == nil,
			noClimb = tagged(part),
		}, climbing)
		if kind then
			return {
				kind = kind,
				lip = CFrame.lookAlong(lip, into),
				into = into,
				depth = depth,
				gap = ((edge - root.Position) * FLAT):Dot(into),
				part = part,
			}
		end
	end
	return nil
end

-- height of the floor close under or above a point, nothing when there is none
function Probe.floor(char: Model, at: Vector3): number?
	local hit = workspace:Raycast(at + UP * 4, UP * -12, solid(char))
	return hit and hit.Position.Y
end

-- a tucked body gets from one place to the other in a straight line, both are the middle of a root
function Probe.free(char: Model, from: Vector3, to: Vector3): boolean
	local way = to - from
	if way.Magnitude < 0.1 then
		return true
	end
	local flat = way * FLAT
	local look = if flat.Magnitude > 0.05 then flat else Vector3.zAxis
	return workspace:Blockcast(CFrame.lookAlong(from, look), TUCKED, way, solid(char)) == nil
end

-- studs until something solid along a line, at most this many
function Probe.room(char: Model, from: Vector3, way: Vector3): number
	local hit = workspace:Raycast(from, way, solid(char))
	return if hit then hit.Distance else way.Magnitude
end

-- seconds until the feet touch something at this speed, huge when that is far off
function Probe.landing(char: Model, root: BasePart, hum: Humanoid): number
	local fall = -root.AssemblyLinearVelocity.Y
	if fall <= 1 then
		return math.huge
	end
	local stand = Probe.stand(root, hum)
	local hit = workspace:Raycast(root.Position, UP * -(stand + fall * 0.3), solid(char))
	return if hit then math.max(0, hit.Distance - stand) / fall else math.huge
end

-- the tagged markers, kept in step with the tag instead of asking for all of them every time
local perches: { [Instance]: boolean } = {}
CollectionService:GetInstanceAddedSignal("Perch"):Connect(function(perch)
	perches[perch] = true
end)
CollectionService:GetInstanceRemovedSignal("Perch"):Connect(function(perch)
	perches[perch] = nil
end)
for _, perch in CollectionService:GetTagged("Perch") do
	perches[perch] = true
end

-- the whole flight of a tucked body is free, the place where it lands too
local function free(arc: Traverse.Arc, from: Vector3, way: Vector3, params: RaycastParams): boolean
	local before = from
	for i = 1, 8 do
		local along, up = Traverse.at(arc, arc.time * i / 8)
		local at = from + way * along + UP * up
		if workspace:Blockcast(CFrame.lookAlong(before, way), TUCKED, at - before, params) then
			return false
		end
		before = at
	end
	return true
end

export type Marker = { perch: Instance, at: Vector3, arc: Traverse.Arc, way: Vector3 }

-- the marker that is meant by a body whose root is (or will be) at from
function Probe.marker(
	char: Model,
	from: Vector3,
	stand: number,
	move: Vector3,
	gravity: number,
	current: Instance?
): Marker?
	local eye = workspace.CurrentCamera.CFrame
	local feet = from - UP * stand
	local scores: { [Instance]: number } = {}
	for perch in perches do
		local at = Traverse.point(perch)
		if not at then
			continue
		end
		local line = at - feet
		if line.Magnitude <= Traverse.FAR and line.Magnitude >= Traverse.NEAR then
			local flat = line * FLAT
			scores[perch] = Traverse.score({
				look = eye.LookVector:Dot((at - eye.Position).Unit),
				way = if move.Magnitude > 0.1 and flat.Magnitude > 0.1 then move.Unit:Dot(flat.Unit) else 0,
				far = line.Magnitude,
			})
		end
	end
	local params = solid(char)
	-- the best one may be behind something, then the next one has its turn
	for _ = 1, 3 do
		local perch = Traverse.choose(scores, current)
		if not perch then
			return nil
		end
		scores[perch] = nil
		local at = Traverse.point(perch) :: Vector3
		local line = (at - feet) * FLAT
		local arc = Traverse.arc(line.Magnitude, at.Y - feet.Y, gravity)
		if not arc or line.Magnitude < 0.5 then
			continue
		end
		local head = from + UP * 1.5
		if not workspace:Raycast(head, at + UP * 1.5 - head, params) and free(arc, from, line.Unit, params) then
			return { perch = perch, at = at, arc = arc, way = line.Unit }
		end
	end
	return nil
end

return Probe
