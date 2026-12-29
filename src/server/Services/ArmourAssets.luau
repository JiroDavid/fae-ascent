--!strict
-- the meshes of the four armours (art/armour), loaded once for the server and left in ReplicatedStorage for the pictures
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ArmourMeshes = require(ReplicatedStorage.Shared.Data.ArmourMeshes)
local MeshAssets = require(script.Parent.MeshAssets)

local ArmourAssets = {}

local started, done = false, false

-- waits until they are there. Whoever comes while they load waits for the same load
function ArmourAssets.ready()
	if not started then
		started = true
		local sizes = {}
		for id, suit in ArmourMeshes.suits do
			for _, piece in suit.pieces do
				sizes[`{id}__{piece.part}`] = piece.size
			end
		end
		pcall(function()
			MeshAssets.load("Armour", ArmourMeshes.MODEL, ArmourMeshes.TEXTURE, sizes)
		end)
		done = true
	end
	while not done do
		task.wait(0.1)
	end
end

return ArmourAssets
