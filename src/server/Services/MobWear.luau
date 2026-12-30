--!strict
-- what people among the enemies look like. The outfit kit can only be loaded by the server, so it dresses one body of a
-- kind and leaves its pieces in ReplicatedStorage.MobBodies.<kind>; every client hangs copies of them on the blocks of
-- the rig (client/MobBody). The CFrame of a piece is its place on the block that its attribute On names.
-- Lab only for now, like the kinds that need it
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local KitDress = require(ReplicatedStorage.Shared.KitDress)
local NpcRigService = require(script.Parent.NpcRigService)
local SixBody = require(script.Parent.SixBody)
local retry = require(script.Parent.Retry)

local MobWear = {}

local rgb = Color3.fromRGB
type Look = {
	skin: Color3,
	shirt: Color3,
	pants: Color3,
	wear: { string },
	colours: { [string]: Color3 },
	-- colours of its own for one piece
	own: { [string]: { [string]: Color3 } },
	-- a piece cut to this share of its length, from below, so the legs are seen
	cut: { [string]: number },
	-- pieces that belong to rounder limbs and would hang in the air
	drop: { [string]: boolean },
}
local LOOKS: { [string]: Look } = {
	bandit = {
		skin = rgb(186, 146, 116),
		shirt = rgb(100, 86, 71),
		pants = rgb(54, 49, 47),
		wear = {
			"FaceStern",
			"HairSwept",
			"Cowl",
			"Harness",
			"BuckleBelt",
			"TatteredSkirt",
			"Pouches",
			"Bracers",
			"LegWraps",
		},
		colours = {
			C1 = rgb(60, 53, 47),
			C2 = rgb(106, 26, 25),
			C3 = rgb(58, 51, 46),
			Wrap = rgb(116, 103, 87),
			Leather = rgb(96, 66, 44),
			Metal = rgb(92, 91, 92),
			Trim = rgb(98, 84, 62),
			Wood = rgb(74, 56, 42),
			Glow = rgb(98, 84, 62),
			Hair = rgb(44, 34, 28),
			Ink = rgb(24, 20, 20),
			Eye = rgb(96, 74, 52),
			Paper = rgb(214, 204, 190),
			Skin = rgb(186, 146, 116),
			Blush = rgb(170, 122, 98),
		},
		own = { TatteredSkirt = { C1 = rgb(72, 62, 53), C2 = rgb(92, 78, 63) } },
		cut = { TatteredSkirt = 0.5 },
		drop = { Bracers_Metal = true },
	},
}

-- what rides on the six blocks (RIDES in SixBody) on the blocks of the rig
local ON: { [string]: { any } } = {
	UpperTorso = { "UpperTorso", 0.2 },
	LowerTorso = { "UpperTorso", -0.8 },
	Head = { "Head", 0 },
}
for _, side in { "Right", "Left" } do
	ON[side .. "UpperArm"] = { side .. "Arm", 0.3687 }
	ON[side .. "LowerArm"] = { side .. "Arm", -0.2241 }
	ON[side .. "Hand"] = { side .. "Arm", -0.85 }
	ON[side .. "UpperLeg"] = { side .. "Leg", 0.5792 }
	ON[side .. "LowerLeg"] = { side .. "Leg", -0.2009 }
	ON[side .. "Foot"] = { side .. "Leg", -0.85 }
end

-- the six blocks themselves
local BLOCKS: { [string]: string } = {
	Torso = "UpperTorso",
	Head = "Head",
	["Right Arm"] = "RightArm",
	["Left Arm"] = "LeftArm",
	["Right Leg"] = "RightLeg",
	["Left Leg"] = "LeftLeg",
}

local function leave(folder: Folder, part: BasePart, on: string, at: CFrame)
	for _, child in part:GetChildren() do
		-- the head is round by the mesh in it
		if not child:IsA("DataModelMesh") then
			child:Destroy()
		end
	end
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.CFrame = at
	part:SetAttribute("On", on)
	part.Parent = folder
end

-- a cheap sword that has met better ones: the edge is worn away in places and the point has broken off
local function sword(folder: Folder)
	local STEEL, EDGE, IRON, GRIP = rgb(104, 104, 108), rgb(166, 168, 172), rgb(62, 58, 56), rgb(70, 48, 34)
	local M = Enum.Material
	local function piece(size: Vector3, at: CFrame, colour: Color3, material: Enum.Material, wedge: boolean?)
		local part: BasePart = if wedge then Instance.new("WedgePart") else Instance.new("Part")
		part.Name, part.Size, part.Color, part.Material = "Sword", size, colour, material
		part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		leave(folder, part, "Sword", at)
	end
	local function at(y: number, z: number): CFrame
		return CFrame.new(0, y, z)
	end
	-- the handle, its wrapping and what is left of the pommel
	piece(Vector3.new(0.24, 0.26, 1.45), at(0, 0.05), GRIP, M.Leather)
	for i = 0, 3 do
		piece(Vector3.new(0.29, 0.31, 0.12), at(0, 0.5 - i * 0.3) * CFrame.Angles(0.25, 0, 0), IRON, M.Fabric)
	end
	piece(Vector3.new(0.36, 0.38, 0.26), at(0, 0.88), IRON, M.Metal)
	-- the guard is bent
	piece(Vector3.new(0.32, 0.62, 0.2), at(-0.28, -0.74) * CFrame.Angles(0.16, 0, 0), IRON, M.Metal)
	piece(Vector3.new(0.32, 0.6, 0.2), at(0.28, -0.74), IRON, M.Metal)
	-- the back of the blade is whole, the edge (-y) is not
	piece(Vector3.new(0.17, 0.32, 3.25), at(0.1, -2.42), STEEL, M.Metal)
	local z = -0.85
	for _, bit in { { 0.95, 0.24 }, { 0.4, 0.2 }, { 0.85, 0.24 }, { 0.3, 0.18 }, { 0.42, 0.22 } } do
		local long, wide = bit[1], bit[2]
		piece(Vector3.new(0.09, wide, long), at(-0.05 - wide / 2, z - long / 2), EDGE, M.Metal)
		-- the lip of a notch
		piece(
			Vector3.new(0.09, wide * 0.8, 0.12),
			at(-0.05 - wide * 0.4, z - long - 0.06) * CFrame.Angles(0, 0, math.pi),
			EDGE,
			M.Metal,
			true
		)
		z -= long + 0.14
	end
	piece(Vector3.new(0.15, 0.5, 0.55), at(0.01, -4.32) * CFrame.Angles(0, 0, math.pi), STEEL, M.Metal, true)
	-- what draws the ribbon
	local edge = Instance.new("Part")
	edge.Name, edge.Size, edge.Transparency, edge.CastShadow = "Edge", Vector3.new(0.1, 0.3, 3.5), 1, false
	edge:SetAttribute("Hue", rgb(196, 200, 208))
	leave(folder, edge, "Sword", at(-0.1, -2.75))
end

local function build(kind: string, look: Look): Folder?
	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor, desc.TorsoColor = look.skin, look.shirt
	desc.LeftArmColor, desc.RightArmColor = look.shirt, look.shirt
	desc.LeftLegColor, desc.RightLegColor = look.pants, look.pants
	desc.BodyTypeScale, desc.ProportionScale = 0, 0
	local model = retry(`MobWear: {kind}`, function()
		return SixBody.make(desc)
	end) :: Model?
	if not model then
		return nil
	end
	SixBody.show(model, "LeftHand", look.skin)
	SixBody.show(model, "RightHand", look.skin)
	SixBody.show(model, "LowerTorso", look.pants)
	local worn, folder = Instance.new("Folder"), Instance.new("Folder")
	local parts = NpcRigService.kit()
	for _, piece in look.wear do
		local colours = table.clone(look.colours)
		for key, colour in look.own[piece] or {} do
			colours[key] = colour
		end
		KitDress.piece(parts, model, worn, piece, colours)
	end
	for limb, spot in ON do
		local part = model:FindFirstChild(limb)
		if not part or not part:IsA("BasePart") then
			continue
		end
		local on, place = spot[1], CFrame.new(0, spot[2], 0)
		for _, piece in worn:GetChildren() do
			local weld = piece:FindFirstChildOfClass("Weld")
			if piece:IsA("BasePart") and weld and weld.Part0 == part and not look.drop[piece.Name] then
				-- the weave of the engine is as coarse as a body part and flickers when he moves
				if piece.Material == Enum.Material.Fabric then
					piece.Material = Enum.Material.SmoothPlastic
				end
				local at = place * weld.C0
				local share = look.cut[string.match(piece.Name, "^[^_]+") or ""]
				if share then
					local tall = piece.Size.Y
					piece.Size *= Vector3.new(1, share, 1)
					at *= CFrame.new(0, tall * (1 - share) / 2, 0)
				end
				leave(folder, piece, on, at)
			end
		end
		if part.Transparency == 0 and not BLOCKS[limb] then
			leave(folder, part:Clone(), on, place)
		end
	end
	for name, on in BLOCKS do
		local block = model:FindFirstChild(name)
		if block and block:IsA("BasePart") then
			leave(folder, block:Clone(), on, CFrame.identity)
		end
	end
	model:Destroy()
	worn:Destroy()
	sword(folder)
	folder.Name = kind
	folder:SetAttribute("Count", #folder:GetChildren())
	return folder
end

function MobWear.start()
	local all = Instance.new("Folder")
	all.Name = "MobBodies"
	all.Parent = ReplicatedStorage
	for kind, look in LOOKS do
		task.spawn(function()
			local folder = build(kind, look)
			if folder then
				folder.Parent = all
			end
		end)
	end
end

return MobWear
