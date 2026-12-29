--!strict
-- puts an armour on a body: players on the server, the pictures of the bag and the shop on the client. Every piece is one
-- mesh on one body part, so nothing bends and nothing reaches over a joint (art/armour)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ArmourMeshes = require(script.Parent.Data.ArmourMeshes)
local KitDress = require(script.Parent.KitDress)

local ArmourDress = {}

-- the meshes the server left (ArmourAssets), nil before all of them have arrived
local function meshes(): Instance?
	local folder = ReplicatedStorage:FindFirstChild("Meshes")
	local own = folder and folder:FindFirstChild("Armour")
	local count = own and own:GetAttribute("Count")
	return if own and type(count) == "number" and #own:GetChildren() >= count then own else nil
end

-- the colours of the body below it, nil for what has no look yet
function ArmourDress.under(id: string): (Color3?, Color3?)
	local suit = ArmourMeshes.suits[id]
	if not suit or not meshes() then
		return nil, nil
	end
	return KitDress.rgb(suit.shirt), KitDress.rgb(suit.pants)
end

-- says whether anything was put on
function ArmourDress.put(model: Model, folder: Instance, id: string): boolean
	local suit, from = ArmourMeshes.suits[id], meshes()
	if not suit or not from then
		return false
	end
	local placed = false
	for _, piece in suit.pieces do
		local source, limb = from:FindFirstChild(`{id}__{piece.part}`), model:FindFirstChild(piece.part)
		if source and source:IsA("MeshPart") and limb and limb:IsA("BasePart") then
			local middle, ratio = KitDress.restRatio(limb, piece.part)
			local p = source:Clone()
			p.Name = piece.part .. "_Armour"
			p.Size = Vector3.new(piece.size[1], piece.size[2], piece.size[3]) * ratio
			p.CFrame = limb.CFrame * CFrame.new((Vector3.new(piece.at[1], piece.at[2], piece.at[3]) - middle) * ratio)
			p.CastShadow = true
			KitDress.quiet(p)
			KitDress.weld(limb, p)
			p.Parent = folder
			placed = true
		end
	end
	return placed
end

return ArmourDress
