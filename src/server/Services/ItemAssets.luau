--!strict
-- puts the models of the things in a bag into ReplicatedStorage.Meshes.Items, one MeshPart per item with the one colour
-- map they share. Clients clone them for pictures and for what lies on the ground (ItemModel.prop)
local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemMeshes = require(ReplicatedStorage.Shared.Data.ItemMeshes)

local ItemAssets = {}

function ItemAssets.start()
	if ItemMeshes.MODEL == 0 then
		return
	end
	local ok, model = pcall(function()
		return InsertService:LoadAsset(ItemMeshes.MODEL)
	end)
	if not ok then
		warn("ItemAssets: the models did not load: " .. tostring(model))
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "Items"
	local found = {}
	for _, part in model:GetDescendants() do
		-- the file calls them item_<id>
		local id = string.sub(part.Name, 6)
		local size = ItemMeshes.size[id]
		if part:IsA("MeshPart") and size then
			local copy = part:Clone()
			copy:ClearAllChildren()
			copy.Name = id
			copy.Size = Vector3.new(size[1], size[2], size[3])
			copy.Color = Color3.new(1, 1, 1)
			copy.Material = Enum.Material.SmoothPlastic
			copy.TextureID = `rbxassetid://{ItemMeshes.TEXTURE}`
			copy.Anchored, copy.Massless, copy.CastShadow = true, true, false
			copy.CanCollide, copy.CanTouch, copy.CanQuery = false, false, false
			copy.Parent = folder
			found[id] = true
		end
	end
	model:Destroy()
	for id in ItemMeshes.size do
		if not found[id] then
			warn(`ItemAssets: no mesh for {id}`)
		end
	end
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	if not meshes then
		meshes = Instance.new("Folder")
		meshes.Name = "Meshes"
		meshes.Parent = ReplicatedStorage
	end
	folder.Parent = meshes
end

return ItemAssets
