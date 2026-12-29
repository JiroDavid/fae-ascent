--!strict
-- puts the models of the things in a bag into ReplicatedStorage.Meshes.Items, one MeshPart per item with the one colour
-- map they share. Clients clone them for pictures and for what lies on the ground (ItemModel.prop)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemMeshes = require(ReplicatedStorage.Shared.Data.ItemMeshes)
local MeshAssets = require(script.Parent.MeshAssets)

local ItemAssets = {}

function ItemAssets.start()
	local sizes = {}
	for id, size in ItemMeshes.size do
		sizes["item_" .. id] = size
	end
	MeshAssets.load("Items", ItemMeshes.MODEL, ItemMeshes.TEXTURE, sizes, function(name)
		return string.sub(name, 6)
	end)
end

return ItemAssets
