--!strict
-- puts the models of the things in a bag into ReplicatedStorage.Meshes.Items, one MeshPart per item with the one colour
-- map they share. Clients clone them for pictures and for what lies on the ground (ItemModel.prop)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ActToolMeshes = require(ReplicatedStorage.Shared.Data.ActToolMeshes)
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
	-- tools, vessels and bread for the hands, see client/ActProps
	local tools = {}
	for id, size in ActToolMeshes.size do
		tools["act_" .. id] = size
	end
	MeshAssets.load("ActTools", ActToolMeshes.MODEL, ActToolMeshes.TEXTURE, tools, function(name)
		return string.sub(name, 5)
	end)
end

return ItemAssets
