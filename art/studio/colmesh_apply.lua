-- Only for a mesh that a walk test shows is blocking: build with art/colmesh.py only=<mesh> <set>:<Prefix>, upload, set the four values.
local MODEL, ASSET, BUILDING, MESH = workspace.AsterSocial, 121871042575975, "Inn", "Body_Interior"
local folder = MODEL:FindFirstChild("Colliders") or Instance.new("Folder")
folder.Name = "Colliders"
folder.Parent = MODEL
local loaded = game:GetService("InsertService"):LoadAsset(ASSET)
local inner = loaded:FindFirstChildWhichIsA("Model") or loaded
local groups, n = {}, 0
for _, p in inner:GetChildren() do
	if p:IsA("MeshPart") then
		local b = p.Name:match("^Col_(%a+)_")
		if not groups[b] then
			local old = folder:FindFirstChild(b)
			if old then old:Destroy() end
			groups[b] = Instance.new("Model")
			groups[b].Name = b
			groups[b].Parent = folder
		end
		p.Anchored, p.Transparency, p.CastShadow, p.CanTouch = true, 1, false, false
		p.Parent = groups[b]
		p.CanCollide = true
		-- only takes effect once the part is in the DataModel
		p.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
		n += 1
		if n % 20 == 0 then task.wait() end
	end
end
loaded:Destroy()
for _, p in MODEL:GetDescendants() do
	if p:IsA("MeshPart") and p.Name:find("^" .. BUILDING .. "_" .. MESH) then
		p.CanCollide, p.CanQuery = false, false
	end
end
return n
