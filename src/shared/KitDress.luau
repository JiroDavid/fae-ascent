--!strict
-- puts pieces of the outfit kit (art/npc_kit.py) on a body: people of the isles and players on the server, and the
-- pictures of the shop and the bag on the client. The kit is one upload that only the server can load, so it leaves the
-- pieces of the keepsakes in ReplicatedStorage
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Keepsakes = require(script.Parent.Data.Keepsakes)
local KitData = require(script.Parent.Data.NpcKitData) :: any

export type Parts = { [string]: MeshPart }

local FOLDER = "KeepsakeKit"

type MatLook = { mat: Enum.Material, refl: number? }
local MATERIAL: { [string]: MatLook } = {
	C1 = { mat = Enum.Material.Fabric },
	C2 = { mat = Enum.Material.Fabric },
	C3 = { mat = Enum.Material.Fabric },
	Wrap = { mat = Enum.Material.Fabric },
	Fur = { mat = Enum.Material.Fabric },
	Leather = { mat = Enum.Material.Leather },
	Metal = { mat = Enum.Material.Metal },
	Trim = { mat = Enum.Material.Metal, refl = 0.05 },
	Wood = { mat = Enum.Material.Wood },
	Hair = { mat = Enum.Material.SmoothPlastic },
	Skin = { mat = Enum.Material.SmoothPlastic },
	Paper = { mat = Enum.Material.SmoothPlastic },
	Ink = { mat = Enum.Material.SmoothPlastic },
	Eye = { mat = Enum.Material.SmoothPlastic, refl = 0.1 },
	Blush = { mat = Enum.Material.SmoothPlastic },
	Horn = { mat = Enum.Material.SmoothPlastic, refl = 0.04 },
	Coral = { mat = Enum.Material.SmoothPlastic },
	Glow = { mat = Enum.Material.Neon },
}
local FALLBACK: { [string]: Color3 } = {
	C1 = Color3.fromRGB(200, 200, 204),
	C2 = Color3.fromRGB(120, 120, 126),
	C3 = Color3.fromRGB(60, 60, 66),
	Leather = Color3.fromRGB(70, 52, 40),
	Metal = Color3.fromRGB(110, 110, 116),
	Trim = Color3.fromRGB(192, 146, 70),
	Wrap = Color3.fromRGB(226, 222, 214),
	Hair = Color3.fromRGB(60, 44, 34),
	Fur = Color3.fromRGB(236, 228, 212),
	Wood = Color3.fromRGB(87, 72, 58),
	Paper = Color3.fromRGB(240, 236, 226),
	Glow = Color3.fromRGB(255, 214, 120),
	Ink = Color3.fromRGB(28, 24, 28),
	Eye = Color3.fromRGB(60, 70, 90),
	Skin = Color3.fromRGB(230, 200, 170),
	Blush = Color3.fromRGB(236, 150, 140),
	Horn = Color3.fromRGB(58, 44, 40),
	Coral = Color3.fromRGB(96, 150, 226),
}

local KitDress = {}

-- what a material of the kit is made of when nobody gives it a colour
function KitDress.material(mat: string): Enum.Material
	return (MATERIAL[mat] or MATERIAL.C1).mat
end

function KitDress.colour(mat: string): Color3
	return FALLBACK[mat] or Color3.new(1, 1, 1)
end

function KitDress.quiet(p: BasePart)
	p.Anchored = false
	p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
	p.Massless = true
end

function KitDress.weld(to: BasePart, p: BasePart)
	local w = Instance.new("Weld")
	w.Part0, w.Part1 = to, p
	w.C0 = to.CFrame:ToObjectSpace(p.CFrame)
	w.Parent = p
end

-- a point given in Roblox body space of the rest pose, moved onto part P of this (possibly scaled) rig
function KitDress.restRatio(P: BasePart, name: string): (Vector3, Vector3)
	local r = KitData.rest[name]
	local c = Vector3.new(r[1], r[2], r[3])
	local s = Vector3.new(r[4], r[5], r[6])
	-- a block with a mesh in it can be bigger than what is seen of it
	local seen = P:GetAttribute("Seen")
	return c, (if typeof(seen) == "Vector3" then seen else P.Size) / s
end

-- a piece that hangs somewhere else than it was made for: the part, the middle of its first mesh there, and its scale
export type Hang = { part: string, at: Vector3, scale: number }

-- parts: the meshes of the kit by name. Says whether anything was put on
function KitDress.piece(
	parts: Parts,
	model: Model,
	folder: Instance,
	piece: string,
	colours: { [string]: Color3 },
	hang: Hang?
): boolean
	local meshes = KitData.pieces[piece]
	if not meshes then
		warn("KitDress: no kit piece " .. piece)
		return false
	end
	local placed = false
	for _, m in meshes do
		local mat: string, partName: string = m[1], m[2]
		local source = parts[piece .. "__" .. mat .. "__" .. partName]
		local onto = if hang then hang.part else partName
		local P = model:FindFirstChild(onto) :: BasePart?
		if source and P then
			local c, ratio = KitDress.restRatio(P, onto)
			local at, scale = Vector3.new(m[3], m[4], m[5]), 1
			if hang then
				local first = meshes[1]
				scale = hang.scale
				at = hang.at + (at - Vector3.new(first[3], first[4], first[5])) * scale
			end
			local offset = (at - c) * ratio
			local p = source:Clone()
			p:ClearAllChildren()
			p.Name = piece .. "_" .. mat
			p.TextureID = ""
			p.Size = Vector3.new(m[6], m[7], m[8]) * ratio * scale
			p.CFrame = P.CFrame * CFrame.new(offset)
			local look = MATERIAL[mat] or MATERIAL.C1
			p.Material = look.mat
			p.Reflectance = look.refl or 0
			p.Color = colours[mat] or FALLBACK[mat] or Color3.new(1, 1, 1)
			p.CastShadow = mat ~= "Glow" and mat ~= "Ink" and mat ~= "Eye" and mat ~= "Blush" and mat ~= "Paper"
			KitDress.quiet(p)
			KitDress.weld(P, p)
			p.Parent = folder
			placed = true
		end
	end
	return placed
end

local function rgb(c: { number }): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end
KitDress.rgb = rgb

local function palette(from: { [string]: { number } }): { [string]: Color3 }
	local out = {}
	for name, c in from do
		out[name] = rgb(c)
	end
	return out
end

-- the pieces of a bought outfit. Shirt, trousers and skin are up to whoever owns the body
function KitDress.outfit(parts: Parts, model: Model, folder: Instance, id: string): boolean
	return KitDress.wear(parts, model, folder, Keepsakes.outfits[id])
end

function KitDress.wear(parts: Parts, model: Model, folder: Instance, outfit: Keepsakes.Outfit): boolean
	local whole = true
	for _, piece in outfit.wear do
		whole = KitDress.piece(parts, model, folder, piece, palette(outfit.colours)) and whole
	end
	return whole
end

-- out: how much further from the hip a hanging piece is, for a skirt of armour under it
function KitDress.belt(parts: Parts, model: Model, folder: Instance, id: string, out: number?): boolean
	local belt = Keepsakes.belts[id]
	local hang = belt.hang
	return KitDress.piece(
		parts,
		model,
		folder,
		belt.piece,
		palette(belt.colours),
		if hang
			then {
				part = hang.part,
				at = Vector3.new(hang.at[1] + math.sign(hang.at[1]) * (out or 0), hang.at[2], hang.at[3]),
				scale = hang.scale,
			}
			else nil
	)
end

-- server: leaves what the pictures need where every client finds it
function KitDress.publish(parts: Parts)
	if ReplicatedStorage:FindFirstChild(FOLDER) then
		return
	end
	local needed: { [string]: boolean } = {}
	for _, outfit in Keepsakes.outfits do
		for _, piece in outfit.wear do
			needed[piece] = true
		end
	end
	for _, belt in Keepsakes.belts do
		needed[belt.piece] = true
	end
	local folder, count = Instance.new("Folder"), 0
	folder.Name = FOLDER
	for name, part in parts do
		if needed[string.split(name, "__")[1]] then
			local copy = part:Clone()
			copy:ClearAllChildren()
			copy.Parent = folder
			count += 1
		end
	end
	folder:SetAttribute("Count", count)
	folder.Parent = ReplicatedStorage
end

-- client: the pieces that were left there, nil before all of them have arrived
function KitDress.published(): Parts?
	local folder = ReplicatedStorage:FindFirstChild(FOLDER)
	local count = folder and folder:GetAttribute("Count")
	if not folder or type(count) ~= "number" or #folder:GetChildren() < count then
		return nil
	end
	local parts: Parts = {}
	for _, part in folder:GetChildren() do
		if part:IsA("MeshPart") then
			parts[part.Name] = part
		end
	end
	return parts
end

return KitDress
