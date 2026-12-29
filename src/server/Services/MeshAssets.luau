--!strict
-- loads one uploaded file of meshes that share one colour map and leaves them in ReplicatedStorage.Meshes.<name>, where
-- the server and every client clone them. The numbers of a mesh, like its size, come from the data its build wrote
local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local TRIES = 3

local MeshAssets = {}

-- sizes: the meshes wanted, by their name in the file. named: what a mesh is called in the folder
function MeshAssets.load(
	name: string,
	asset: number,
	texture: number,
	sizes: { [string]: { number } },
	named: ((string) -> string)?
): Folder?
	if asset == 0 then
		return nil
	end
	local model: Instance? = nil
	for try = 1, TRIES do
		local ok, result = pcall(function()
			return InsertService:LoadAsset(asset)
		end)
		if ok then
			model = result
			break
		end
		warn(`MeshAssets: {name} did not load: {result}`)
		if try < TRIES then
			task.wait(2 * try)
		end
	end
	if not model then
		return nil
	end
	local folder = Instance.new("Folder")
	folder.Name = name
	local found: { [string]: boolean }, count = {}, 0
	for _, part in model:GetDescendants() do
		local size = sizes[part.Name]
		if part:IsA("MeshPart") and size and not found[part.Name] then
			local copy = part:Clone()
			copy:ClearAllChildren()
			copy.Name = if named then named(part.Name) else part.Name
			copy.Size = Vector3.new(size[1], size[2], size[3])
			copy.Color = Color3.new(1, 1, 1)
			copy.Material = Enum.Material.SmoothPlastic
			copy.TextureID = `rbxassetid://{texture}`
			copy.Anchored, copy.Massless, copy.CastShadow = true, true, false
			copy.CanCollide, copy.CanTouch, copy.CanQuery = false, false, false
			copy.Parent = folder
			found[part.Name] = true
			count += 1
		end
	end
	model:Destroy()
	for id in sizes do
		if not found[id] then
			warn(`MeshAssets: {name} has no mesh {id}`)
		end
	end
	folder:SetAttribute("Count", count)
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	if not meshes then
		meshes = Instance.new("Folder")
		meshes.Name = "Meshes"
		meshes.Parent = ReplicatedStorage
	end
	folder.Parent = meshes
	return folder
end

return MeshAssets
