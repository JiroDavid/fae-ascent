--!strict
-- sets the markers of Data/Perches for the hop and tags what must not be climbed. All of it is made when the server
-- starts, the saved place is not touched
local CollectionService = game:GetService("CollectionService")

local Perches = require(game:GetService("ReplicatedStorage").Shared.Data.Perches)

local UP = Vector3.yAxis
-- how far a roof may have moved before its marker is left out
local SLACK = 0.6

local PerchRoutes = {}

local params = RaycastParams.new()
params.RespectCanCollide = true
params.IgnoreWater = true

-- what is wrong with a point, nothing when a body can stand there
local function problem(at: Vector3, on: string): string?
	local hit = workspace:Raycast(at + UP * 3, UP * -6, params)
	if not hit then
		return "nothing to stand on"
	elseif math.abs(hit.Position.Y - at.Y) > SLACK then
		return `the top is at {math.round(hit.Position.Y * 100) / 100}`
	elseif not hit.Instance:IsDescendantOf(workspace:FindFirstChild(on) or hit.Instance) then
		return `it lies on {hit.Instance.Name}`
	elseif workspace:Raycast(at + UP * 0.4, UP * 6, params) then
		return "no room to stand"
	end
	return nil
end

export type Verdict = { route: string, at: Vector3, problem: string? }

-- it changes nothing, so it can be run in Edit
function PerchRoutes.check(): { Verdict }
	local out: { Verdict } = {}
	for _, route in Perches.routes do
		for _, point in route.points do
			local at = Vector3.new(point.at[1], point.at[2], point.at[3])
			table.insert(out, { route = route.id, at = at, problem = problem(at, point.on) })
		end
	end
	return out
end

-- everything a path of Perches.noClimb means
function PerchRoutes.find(path: string): { Instance }
	local at: { Instance } = { workspace }
	for _, name in string.split(path, ".") do
		local start = string.match(name, "^(.*)%*$")
		local found: { Instance } = {}
		for _, parent in at do
			for _, child in parent:GetChildren() do
				if child.Name == name or (start and string.sub(child.Name, 1, #start) == start) then
					table.insert(found, child)
				end
			end
		end
		at = found
	end
	return at
end

function PerchRoutes.build()
	local folder = Instance.new("Folder")
	folder.Name = "Routes"
	for _, spot in PerchRoutes.check() do
		if spot.problem then
			warn(`PerchRoutes: {spot.route} at {spot.at}: {spot.problem}`)
			continue
		end
		-- an attachment needs a part, and a part of its own streams with the roof it lies on
		local holder = Instance.new("Part")
		holder.Name = spot.route
		holder.Size = Vector3.one * 0.2
		holder.Position = spot.at
		holder.Anchored, holder.Transparency = true, 1
		holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.CastShadow = false, false, false, false
		local perch = Instance.new("Attachment")
		perch.Name = "Perch"
		perch.Parent = holder
		CollectionService:AddTag(perch, "Perch")
		holder.Parent = folder
	end
	folder.Parent = workspace
	for _, path in Perches.noClimb do
		local found = PerchRoutes.find(path)
		if #found == 0 then
			warn(`PerchRoutes: nothing is called {path}`)
		end
		for _, thing in found do
			CollectionService:AddTag(thing, "NoClimb")
		end
	end
end

return PerchRoutes
