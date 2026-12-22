--!strict
-- The trees and hedges of Aster, from the Aster tree kit (art/aster_trees.py). They are built the Elderwood way:
-- branching bark meshes with roots, and leaf masses of many alpha cards (SurfaceAppearance) tinted per layer,
-- darker inside and lit on top. Only the trunk collides (one cylinder); leaves, limbs and roots never do.
local InsertService = game:GetService("InsertService")

local Data = require(script.Parent.AsterTreeData) :: any

local AsterTrees = {}
-- kit 4: every leaf clump is a solid lumpy foliage mass (LeafMass) under a fringe of folded cards
AsterTrees.KIT = 104384215264507
-- if kit 4 does not load, kit 3 (folded and crossed leaf cards) with its own data; kit 2 was 112109357914713
AsterTrees.FALLBACK_KIT = 126747551625669
local FallbackData = script.Parent:FindFirstChild("AsterTreeData3")

local TEX = {
	leaves = "rbxassetid://98514387800402",
	leaves_fine = "rbxassetid://85305255509373",
	vine = "rbxassetid://100466183103562",
}

-- leaf layers in the city's greens (CITY_LAWN family, warmer on top, cooler inside); no gold, no pink
local CARDS: { [string]: { any } } = {
	Leaves = { "leaves", Color3.fromRGB(170, 212, 118) },
	LeavesDeep = { "leaves", Color3.fromRGB(116, 162, 94) },
	LeavesSun = { "leaves", Color3.fromRGB(206, 224, 132) },
	LeavesFine = { "leaves_fine", Color3.fromRGB(178, 216, 126) },
	LeavesDark = { "leaves_fine", Color3.fromRGB(112, 152, 96) },
	LeavesSilver = { "leaves_fine", Color3.fromRGB(190, 206, 158) },
	Vine = { "vine", Color3.fromRGB(156, 200, 112) },
}

-- bark from CITY_TIMBER and the limestone greys, tinted lighter than the hex because the bark variant renders dark;
-- the plane tree is pale so it sits with the stone
local BARK: { [string]: Color3 } = {
	BarkLime = Color3.fromHex("A4865F"),
	BarkOak = Color3.fromHex("947452"),
	BarkPlane = Color3.fromHex("ECE4D4"),
	BarkOlive = Color3.fromHex("BCB4A2"),
	BarkDarkA = Color3.fromHex("866444"),
}
local PLAIN: { [string]: { any } } = {
	LeafCore = { Enum.Material.Grass, Color3.fromRGB(74, 104, 60) },
	-- Grass, not LeafyGrass: LeafyGrass shows red-brown patches on a mesh
	LeafMass = { Enum.Material.Grass, Color3.fromRGB(62, 104, 50) },
	Fruit = { Enum.Material.SmoothPlastic, Color3.fromHex("DE8A45") },
}

local kit: { [string]: MeshPart }? = nil
function AsterTrees.loadKit(): { [string]: MeshPart }
	if kit then
		return kit
	end
	local function load(id: number): { [string]: MeshPart }?
		local ok, model = pcall(function()
			return InsertService:LoadAsset(id)
		end)
		if not ok or not model then
			return nil
		end
		local found: { [string]: MeshPart } = {}
		for _, d in model:GetDescendants() do
			if d:IsA("MeshPart") then
				found[d.Name] = d
			end
		end
		return found
	end
	-- the kit only counts if it has every mesh its data lists
	local function complete(found: { [string]: MeshPart }?, data: any): boolean
		if not found then
			return false
		end
		for name, meshes in data.pieces do
			for _, m in meshes do
				if not found[name .. "__" .. m[1]] then
					return false
				end
			end
		end
		return true
	end
	local found = load(AsterTrees.KIT)
	if not complete(found, Data) and FallbackData then
		warn("AsterTrees: kit 4 did not load, using kit 3")
		Data = require(FallbackData) :: any
		found = load(AsterTrees.FALLBACK_KIT)
	end
	assert(found, "AsterTrees: no tree kit loaded")
	kit = found
	return found
end

-- re-tints every leaf card under root to the current CARDS colours
function AsterTrees.retint(root: Instance): number
	local n = 0
	for _, d in root:GetDescendants() do
		if d:IsA("SurfaceAppearance") and d.Parent and d.Parent:IsA("MeshPart") then
			local mat = string.gsub(d.Parent.Name, "^HedgeLeaves_", "")
			local card = CARDS[mat]
			if card then
				d.Color = card[2]
				n += 1
			end
		end
	end
	return n
end

function AsterTrees.has(name: string): boolean
	return Data.pieces[name] ~= nil
end

local function dress(part: MeshPart, mat: string)
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.TextureID = ""
	local card = CARDS[mat]
	if card then
		part.Material = Enum.Material.SmoothPlastic
		part.Color = Color3.new(1, 1, 1)
		part.DoubleSided = true
		-- the inner leaf mass sits inside the outer one, so only the outer cards cast the crown's shadow
		part.CastShadow = mat ~= "Vine" and mat ~= "LeavesDeep"
		local look = Instance.new("SurfaceAppearance")
		look.AlphaMode = Enum.AlphaMode.Transparency
		look.ColorMap = TEX[card[1]]
		look.Color = card[2]
		look.Parent = part
		return
	end
	local bark = BARK[mat]
	if bark then
		part.Material = Enum.Material.Wood
		part.MaterialVariant = "FA_bark"
		part.Color = bark
		return
	end
	local plain = PLAIN[mat]
	part.Material = plain and plain[1] or Enum.Material.SmoothPlastic
	part.Color = plain and plain[2] or Color3.new(1, 1, 1)
	part.CastShadow = mat ~= "LeafCore" and mat ~= "Fruit"
end

-- the trunk as one cylinder: as wide as the low colliders, up to the first limbs
local function trunkSize(name: string): (number, number)
	local w, top = 1.2, 6
	for _, b in Data.colliders[name] or {} do
		local bottom = b[2] - b[5] / 2
		if bottom < 1.5 then
			w = math.max(w, math.max(b[4], b[6]) * 0.92)
		end
		top = math.max(top, math.min(b[2] + b[5] / 2, 9))
	end
	return w, top
end

-- one piece at cf; k scales it evenly, a Vector3 stretches it along its own axes (hedges)
function AsterTrees.place(name: string, cf: CFrame, k: number | Vector3, parent: Instance?, collide: boolean?): Model
	local pieces = AsterTrees.loadKit()
	local data = Data.pieces[name]
	assert(data, "no Aster tree piece " .. name)
	local s: Vector3 = if typeof(k) == "Vector3" then k else Vector3.one * (k :: number)
	local model = Instance.new("Model")
	model.Name = name
	for _, m in data do
		local mat: string = m[1]
		local source = pieces[name .. "__" .. mat]
		assert(source, "missing mesh " .. name .. "__" .. mat)
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = mat
		dress(part, mat)
		part.Size = source.Size * s
		part.CFrame = cf * CFrame.new(Vector3.new(m[2], m[3], m[4]) * s)
		part.Parent = model
	end
	if collide ~= false then
		local w, top = trunkSize(name)
		local c = Instance.new("Part")
		c.Name = "TrunkCollider"
		c.Shape = Enum.PartType.Cylinder
		c.Anchored = true
		c.Transparency = 1
		c.CanTouch = false
		c.CastShadow = false
		c.Size = Vector3.new(top * s.Y, w * s.X, w * s.X)
		c.CFrame = cf * CFrame.new(0, top * s.Y / 2, 0) * CFrame.Angles(0, 0, math.pi / 2)
		c.Parent = model
		model.PrimaryPart = c
	end
	model:SetAttribute("AsterTree", name)
	if parent then
		model.Parent = parent
	end
	return model
end

-- the leaf box of a placed tree (union of its card meshes), for clearance tests
function AsterTrees.crownBox(m: Model): (CFrame?, Vector3?)
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, p in m:GetChildren() do
		if p:IsA("MeshPart") and (CARDS[p.Name] or p.Name == "LeafCore" or p.Name == "LeafMass") then
			local h = p.Size / 2
			lo = lo:Min(p.Position - h)
			hi = hi:Max(p.Position + h)
		end
	end
	if lo.X == math.huge then
		return nil, nil
	end
	return CFrame.new((lo + hi) / 2), hi - lo
end

function AsterTrees.size(name: string): Vector3
	local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, m in Data.pieces[name] do
		local c, h = Vector3.new(m[2], m[3], m[4]), Vector3.new(m[5], m[6], m[7]) / 2
		lo = lo:Min(c - h)
		hi = hi:Max(c + h)
	end
	return hi - lo
end

return AsterTrees
