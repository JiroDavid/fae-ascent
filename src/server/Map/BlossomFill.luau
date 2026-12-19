--!strict
-- Moonmere sakura read as green trees with a few violet clusters: this covers each crown with more of the
-- tree's own blossom clusters, laid on the leaf mesh surface (upper half mostly) so the crown reads as blossom.
local BlossomFill = {}

local PER_TREE = 9
local TRIES = 40

local function hash(p: Vector3): number
	return math.floor(p.X * 7.13 + p.Y * 3.7 + p.Z * 11.31) % 2147483647
end

function BlossomFill.tree(tree: Model): number
	if tree:GetAttribute("BlossomFill") then
		return 0
	end
	local leaves = tree:FindFirstChild("Leaves") :: BasePart?
	local temps: { Model } = {}
	for _, c in tree:GetChildren() do
		if c:IsA("Model") and string.find(c.Name, "FloraBlossom", 1, true) then
			table.insert(temps, c)
		end
	end
	if not leaves or #temps == 0 then
		return 0
	end
	local rng = Random.new(hash(leaves.Position))
	local query = leaves.CanQuery
	leaves.CanQuery = true
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { leaves }
	local centre = leaves.Position
	local reach = math.max(leaves.Size.X, leaves.Size.Y, leaves.Size.Z)
	local added = 0
	for _ = 1, TRIES do
		if added >= PER_TREE then
			break
		end
		local turn = rng:NextNumber(0, math.pi * 2)
		local lift = rng:NextNumber(-0.15, 1)
		local flat = math.sqrt(1 - lift * lift)
		local from = centre + Vector3.new(math.cos(turn) * flat, lift, math.sin(turn) * flat) * reach
		local hit = workspace:Raycast(from, centre - from, rays)
		if hit then
			local copy = temps[rng:NextInteger(1, #temps)]:Clone()
			copy:SetAttribute("BlossomFill", true)
			local up = (hit.Normal + Vector3.new(0, 1.2, 0)).Unit
			local right = up:Cross(Vector3.new(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1)).Unit)
			right = if right.Magnitude < 0.1 then Vector3.xAxis else right.Unit
			copy:ScaleTo(copy:GetScale() * rng:NextNumber(0.75, 1.1))
			copy:PivotTo(CFrame.fromMatrix(hit.Position + hit.Normal * 0.4, right, up, -right:Cross(up)))
			copy.Parent = tree
			added += 1
		end
	end
	leaves.CanQuery = query
	tree:SetAttribute("BlossomFill", true)
	return added
end

function BlossomFill.run(root: Instance): number
	local total, seen = 0, 0
	for _, d in root:GetDescendants() do
		if d:IsA("Model") and d.Name == "Sakura" then
			total += BlossomFill.tree(d)
			seen += 1
			if seen % 20 == 0 then
				task.wait()
			end
		end
	end
	return total
end

return BlossomFill
