--!strict
-- turns a look into parts, for the player's hand on the server and for pictures in the bag.
-- everything that is not a weapon is one mesh out of art/items: ItemModel.prop
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemMeshes = require(script.Parent.Data.ItemMeshes)
local Items = require(script.Parent.Data.Items)
local Looks = require(script.Parent.Data.Looks)
local WeaponMeshes = require(script.Parent.Data.WeaponMeshes)
local HeldWeapons = require(script.Parent.Data.HeldWeapons)

local GRIP = CFrame.new(0, -0.05, 0)
-- the importer turns every model half way round
local IMPORT_TURN = CFrame.Angles(0, math.pi, 0)
local GLOWS = { water = true, ember = true }

export type Built = { part: BasePart, offset: CFrame, left: boolean }

local ItemModel = {}

function ItemModel.look(id: string): Looks.Look?
	local item = Items[id]
	return item and item.weaponType and Looks.weapons[item.weaponType]
end

-- the model of a material, a meal, a drink or a story item, nil until the server has put it there (ItemAssets).
-- it looks to -z and is about 2.2 studs long
function ItemModel.prop(id: string): MeshPart?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local folder = meshes and meshes:FindFirstChild("Items")
	local source = folder and ItemMeshes.size[id] and folder:FindFirstChild(id)
	return if source and source:IsA("MeshPart") then source:Clone() else nil
end

local function finish(paint: string): Enum.Material
	if GLOWS[paint] then
		return Enum.Material.Neon
	elseif paint == "grip" then
		return Enum.Material.Fabric
	elseif Looks.PAINT.any[paint] then
		return Enum.Material.SmoothPlastic
	end
	return Enum.Material.Wood
end

-- the handmade wooden models, or nil until every mesh of the weapon has been imported
local function carved(weaponType: string, both: boolean?, lefty: boolean?): { Built }?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local folder = meshes and meshes:FindFirstChild("WoodenWeapons")
	local entries = WeaponMeshes[weaponType]
	if not folder or not entries then
		return nil
	end
	local out: { Built } = {}
	for _, entry in entries do
		local source = folder:FindFirstChild(entry.mesh)
		if not source or not source:IsA("MeshPart") then
			return nil
		end
		for _, left in if both then { false, true } else { lefty == true or entry.left == true } do
			local part = source:Clone()
			part.Anchored = false
			part.Size = Vector3.new(entry.size[1], entry.size[2], entry.size[3])
			part.Material = Enum.Material.SmoothPlastic
			if GLOWS[entry.paint] then
				local paint = Looks.PAINT.any[entry.paint]
				part.TextureID = ""
				part.Color = Color3.fromRGB(paint[1], paint[2], paint[3])
				part.Material = Enum.Material.Neon
			end
			local offset = GRIP * CFrame.new(entry.at[1], entry.at[2], entry.at[3]) * IMPORT_TURN
			table.insert(out, { part = part, offset = offset, left = left })
		end
	end
	return out
end

-- the Blender weapons of art/held_weapons.py with their baked maps, or nil until every mesh is in the place
local function held(weaponType: string, tier: string, both: boolean?, lefty: boolean?): { Built }?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local folder = meshes and meshes:FindFirstChild("HeldWeapons")
	local set = HeldWeapons.types[weaponType]
	local entries = set and set[tier]
	if not folder or not entries or #entries == 0 then
		return nil
	end
	local out: { Built } = {}
	for _, entry in entries do
		local source = folder:FindFirstChild(entry.mesh)
		if not source or not source:IsA("MeshPart") then
			return nil
		end
		for _, left in if both then { false, true } else { lefty == true or entry.left == true } do
			local part = source:Clone()
			part.Anchored = false
			part.Size = Vector3.new(entry.size[1], entry.size[2], entry.size[3])
			if entry.glow then
				part.TextureID = ""
				part.Color = Color3.fromRGB(HeldWeapons.GLOW[1], HeldWeapons.GLOW[2], HeldWeapons.GLOW[3])
				part.Material = Enum.Material.Neon
			else
				part.Color = Color3.new(1, 1, 1)
				part.Material = Enum.Material.SmoothPlastic
				if entry.texture then
					part.TextureID = entry.texture
				end
			end
			table.insert(
				out,
				{ part = part, offset = GRIP * CFrame.new(entry.at[1], entry.at[2], entry.at[3]), left = left }
			)
		end
	end
	return out
end

-- offsets are from the hand that holds the piece; tier overrides the item's own (for previews)
function ItemModel.build(id: string, tierOverride: string?): { Built }
	local item, look = Items[id], ItemModel.look(id)
	local out: { Built } = {}
	if not item or not look then
		return out
	end
	local tier = tierOverride or item.tier or "any"
	if item.weaponType then
		local made = held(item.weaponType, tier, look.both, look.lefty)
		if made then
			return made
		end
	end
	local made = if tier == "wood" and item.weaponType then carved(item.weaponType, look.both, look.lefty) else nil
	if made then
		return made
	end
	-- the training blade has a real model in Jiro's place
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local katana = meshes and meshes:FindFirstChild("Katana")
	if item.weaponType == "blade" and katana and katana:IsA("MeshPart") then
		local part = katana:Clone()
		part.Size = katana.Size * (4.8 / katana.Size.X)
		local offset = GRIP * CFrame.new(0, 0, -1.7) * CFrame.Angles(0, math.rad(-90), 0)
		table.insert(out, { part = part, offset = offset, left = false })
		return out
	end
	for _, hand in if look.both then { false, true } else { false } do
		for _, piece in look.pieces do
			local part = Instance.new("Part")
			part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			local size, at, turn = piece.size, piece.at, piece.turn or { 0, 0, 0 }
			if piece.shape == "Cylinder" then
				part.Shape = Enum.PartType.Cylinder
			elseif piece.shape == "Ball" then
				-- a ball part is always round, a sphere mesh can be flattened
				local mesh = Instance.new("SpecialMesh")
				mesh.MeshType = Enum.MeshType.Sphere
				mesh.Parent = part
			end
			part.Size = Vector3.new(size[1], size[2], size[3])
			local paint = (Looks.PAINT[tier] or Looks.PAINT.any)[piece.paint] or Looks.PAINT.any[piece.paint]
			if not paint then
				paint = Looks.PAINT.wood[piece.paint] or { 160, 160, 160 }
			end
			part.Color = Color3.fromRGB(paint[1], paint[2], paint[3])
			part.Material = finish(piece.paint)
			local offset = GRIP
				* CFrame.new(at[1], at[2], at[3])
				* CFrame.Angles(math.rad(turn[1]), math.rad(turn[2]), math.rad(turn[3]))
			table.insert(out, { part = part, offset = offset, left = hand or look.lefty == true or piece.left == true })
		end
	end
	return out
end

return ItemModel
