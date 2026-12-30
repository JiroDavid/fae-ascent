--!strict
-- what stands in the way in a fight: only the solid world, never a body, an effect or something one can walk through
local Players = game:GetService("Players")

local Rules = game:GetService("ReplicatedStorage").Shared.Rules
local Footing = require(Rules.Footing)
local Sight = require(Rules.Sight)
local ground = require(script.Parent.Ground)

local Walls = {}

local BODIES = { "Mobs", "Dummies", "Npcs", "Fields", "Performer" }
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true
params.IgnoreWater = true
-- the same with the surface of the water in it
local wetParams = RaycastParams.new()
wetParams.FilterType = Enum.RaycastFilterType.Exclude
wetParams.RespectCanCollide = true
-- what a blow is stopped by: not by the unseen block round the seat of a boss (Rules/BossKeep), it sits in that itself
local blowParams = RaycastParams.new()
blowParams.FilterType = Enum.RaycastFilterType.Exclude
blowParams.RespectCanCollide = true
blowParams.IgnoreWater = true
local fresh = -math.huge

local function solid(): RaycastParams
	-- players come back as new bodies, so the list is made again now and then
	if os.clock() - fresh > 0.25 then
		fresh = os.clock()
		local out: { Instance } = {}
		for _, player in Players:GetPlayers() do
			if player.Character then
				table.insert(out, player.Character)
			end
		end
		for _, name in BODIES do
			local found = workspace:FindFirstChild(name)
			if found then
				table.insert(out, found)
			end
		end
		params.FilterDescendantsInstances = out
		wetParams.FilterDescendantsInstances = out
		local keeps = workspace:FindFirstChild("BossKeeps")
		if keeps then
			table.insert(out, keeps)
		end
		blowParams.FilterDescendantsInstances = out
	end
	return params
end

function Walls.hit(from: Vector3, to: Vector3): RaycastResult?
	solid()
	return workspace:Raycast(from, to - from, blowParams)
end

local function blocked(from: { number }, to: { number }): boolean
	return Walls.hit(Vector3.new(from[1], from[2], from[3]), Vector3.new(to[1], to[2], to[3])) ~= nil
end

-- can a blow get from one place to the other. lift: from is a point on the ground, start this far above it
function Walls.clear(from: Vector3, to: Vector3, lift: number?): boolean
	return Sight.clear(blocked, { from.X, from.Y, from.Z }, { to.X, to.Y, to.Z }, lift)
end

-- how far a body this wide gets along a direction, at most distance
function Walls.room(from: Vector3, way: Vector3, distance: number, radius: number): number
	if distance <= 0 then
		return 0
	end
	-- a cast does not see what it already touches when it starts, so it starts small
	local wide = math.min(radius, 1.5) * 0.8
	local hit = workspace:Spherecast(from, wide, way * distance, solid())
	return if hit then math.max(hit.Distance - (radius - wide), 0) else distance
end

-- a short step of a body: into a wall it slides along it
function Walls.step(from: Vector3, step: Vector3, radius: number): Vector3
	local far = step.Magnitude
	if far < 1e-4 then
		return step
	end
	local hit = workspace:Raycast(from, step.Unit * (far + radius), solid())
	if not hit then
		return step
	end
	local normal = hit.Normal * Vector3.new(1, 0, 1)
	if normal.Magnitude < 0.3 then
		return step
	end
	local out = step - normal.Unit * math.min(step:Dot(normal.Unit), 0)
	-- in a corner there is nowhere to slide to
	if out.Magnitude > 1e-4 and workspace:Raycast(from, out.Unit * (out.Magnitude + radius * 0.8), solid()) then
		return Vector3.zero
	end
	return out
end

-- height of the floor close under a point, nothing when there is none
function Walls.floor(at: Vector3): number?
	local hit = workspace:Raycast(at + Vector3.new(0, 4, 0), Vector3.new(0, -16, 0), solid())
	return hit and hit.Position.Y
end

-- studs of water that still count as dry ground, a wet beach
Walls.SHALLOW = 0.3

-- the floor under a point and how deep the water over it is. Under a pier or a bridge there is water, on it there is none
function Walls.ground(at: Vector3): (number?, number)
	local exclude = solid()
	local hit = workspace:Raycast(at + Vector3.new(0, 4, 0), Vector3.new(0, -16, 0), wetParams)
	if not hit then
		return nil, 0
	end
	if hit.Material ~= Enum.Material.Water then
		return hit.Position.Y, 0
	end
	local bottom = workspace:Raycast(hit.Position, Vector3.new(0, -16, 0), exclude)
	return bottom and bottom.Position.Y, if bottom then hit.Position.Y - bottom.Position.Y else math.huge
end

-- is this point itself in water. A cast that starts under water does not see the surface above it
function Walls.sunk(at: Vector3): boolean
	-- a body can be sent to a place that is none, and ReadVoxels throws there. NaN fails this too
	if not (at.Magnitude < 1e5) then
		return false
	end
	local cell = Vector3.new(at.X // 4, at.Y // 4, at.Z // 4) * 4
	local region = Region3.new(cell, cell + Vector3.new(4, 4, 4))
	local materials, share = workspace.Terrain:ReadVoxels(region, 4)
	return materials[1][1][1] == Enum.Material.Water and share[1][1][1] >= 0.5
end

-- is somebody at this point in water: wading, swimming or under it
function Walls.wet(at: Vector3): boolean
	local _, depth = Walls.ground(at)
	return depth > Walls.SHALLOW or Walls.sunk(at)
end

-- the floor so far along a direction, last: about how high it should be. Where nothing is close under it, it is the
-- ground far below
local function ahead(from: Vector3, way: Vector3, far: number, last: number): (number, number)
	local x, z = from.X + way.X * far, from.Z + way.Z * far
	local y, depth = Walls.ground(Vector3.new(x, last, z))
	return y or ground(x, z), depth
end

-- the floor it stands on now. Over a gap between two planks that is the plank
local function under(from: Vector3): number
	local y = ahead(from, Vector3.zero, 0, from.Y)
	return if from.Y - y > Footing.DOWN then from.Y else y
end

-- how far one gets on foot from a place on the ground along a direction before water, a drop or a step too high (up), at
-- most distance
function Walls.dry(from: Vector3, way: Vector3, distance: number, up: number): number
	return Footing.clear(function(at, last)
		local y, depth = ahead(from, way, at, last)
		return y, depth > Walls.SHALLOW
	end, under(from), distance, up)
end

-- is there a drop or a step too high right in front of a body that goes this way?
function Walls.edge(from: Vector3, way: Vector3, up: number): boolean
	return Footing.edge(function(at)
		return if at == 0 then under(from) else (ahead(from, way, at, from.Y))
	end, up)
end

return Walls
