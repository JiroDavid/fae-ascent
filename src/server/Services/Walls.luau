--!strict
-- what stands in the way in a fight: only the solid world, never a body, an effect or something one can walk through
local Players = game:GetService("Players")

local Sight = require(game:GetService("ReplicatedStorage").Shared.Rules.Sight)

local Walls = {}

local BODIES = { "Mobs", "Dummies", "Npcs", "Fields", "Performer" }
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true
params.IgnoreWater = true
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
	end
	return params
end

function Walls.hit(from: Vector3, to: Vector3): RaycastResult?
	return workspace:Raycast(from, to - from, solid())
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

return Walls
