-- Run in Studio after uploading art/out/colmesh_<set>.fbx: set MODEL and ASSET, then the chunks replace the blob collision.
local MODEL, ASSET = workspace.AsterSocial, 125369200275573
local SKIP = { "_Roof", "_Props", "_Glow", "_NPC_", "_Seat_", "_Bed_", "_Stall_", "_Water" }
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
	if p:IsA("MeshPart") and not p:IsDescendantOf(folder) and groups[p.Name:match("^(%a+)_")] then
		local skip = false
		for _, k in SKIP do
			if p.Name:find(k, 1, true) then skip = true end
		end
		if not skip then
			p.CanCollide, p.CanQuery = false, false
		end
	end
end
return n
