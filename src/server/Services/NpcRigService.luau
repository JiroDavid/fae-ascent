--!strict
-- builds one rig per townsfolk look (NpcCast.looks) and the few hand props, once, into ReplicatedStorage.NpcRigs.
-- The server never runs these folk: NpcLife.client clones, places and animates them near each player.
local Players = game:GetService("Players")
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cast = require(ReplicatedStorage.Shared.Data.NpcCast)

local NpcRigService = {}

local function part(name: string, size: Vector3, colour: Color3, material: string?, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.Color = colour
	p.Material = (Enum.Material :: any)[material or "SmoothPlastic"]
	if shape then
		p.Shape = shape
	end
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, true
	p.Anchored = false
	return p
end

local function attach(model: Model, to: BasePart, p: BasePart, offset: CFrame)
	p.CFrame = to.CFrame * offset
	local w = Instance.new("Weld")
	w.Part0, w.Part1, w.C0 = to, p, offset
	w.Parent = p
	p.Parent = model
end

local function piece(model: Model, kind: string, colour: Color3, material: string?, has: { [string]: boolean })
	local ut = model:FindFirstChild("UpperTorso") :: BasePart
	local lt = model:FindFirstChild("LowerTorso") :: BasePart
	local head = model:FindFirstChild("Head") :: BasePart
	local U, L, H = ut.Size, lt.Size, head.Size
	if kind == "apron" then
		local h = 2.1
		attach(model, lt, part("Apron", Vector3.new(L.X * 0.82, h, 0.12), colour, material), CFrame.new(0, L.Y / 2 - h / 2 + 0.05, -L.Z / 2 - 0.08))
		attach(model, ut, part("Bib", Vector3.new(U.X * 0.6, U.Y * 0.62, 0.1), colour, material), CFrame.new(0, -U.Y * 0.19, -U.Z / 2 - 0.06))
	elseif kind == "belt" then
		attach(model, lt, part("Belt", Vector3.new(L.X + 0.08, 0.3, L.Z + 0.08), colour, material or "Leather"), CFrame.new(0, L.Y / 2 - 0.1, 0))
	elseif kind == "tabard" then
		local h = U.Y + 1.5
		attach(model, ut, part("Tabard", Vector3.new(U.X * 0.6, h, 0.1), colour, material), CFrame.new(0, U.Y / 2 - h / 2, -U.Z / 2 - 0.06))
		attach(model, ut, part("TabardBack", Vector3.new(U.X * 0.6, h, 0.1), colour, material), CFrame.new(0, U.Y / 2 - h / 2, U.Z / 2 + 0.06))
	elseif kind == "trim" then
		if has.tabard then
			local h = U.Y + 1.5
			attach(model, ut, part("Trim", Vector3.new(0.16, h, 0.04), colour, "Metal"), CFrame.new(0, U.Y / 2 - h / 2, -U.Z / 2 - 0.13))
		elseif has.skirt then
			attach(model, lt, part("Trim", Vector3.new(L.X + 0.42, 0.14, L.Z + 0.62), colour, "Fabric"), CFrame.new(0, L.Y / 2 - 1.95, 0))
		end
		attach(model, ut, part("Collar", Vector3.new(U.X * 0.55, 0.14, U.Z + 0.06), colour, "Fabric"), CFrame.new(0, U.Y / 2 - 0.05, 0))
	elseif kind == "pauldrons" then
		for _, side in { "Left", "Right" } do
			local arm = model:FindFirstChild(side .. "UpperArm") :: BasePart
			local s = if side == "Left" then -1 else 1
			attach(model, arm, part("Pauldron", Vector3.new(arm.Size.X + 0.3, 0.38, arm.Size.Z + 0.25), colour, material),
				CFrame.new(s * 0.08, arm.Size.Y / 2 - 0.05, 0) * CFrame.Angles(0, 0, -s * math.rad(12)))
		end
	elseif kind == "helm" then
		attach(model, head, part("Helm", Vector3.new(H.X * 1.12, H.Y * 0.78, H.Z * 1.12), colour, material, Enum.PartType.Ball), CFrame.new(0, H.Y * 0.2, 0.02))
		attach(model, head, part("Brim", Vector3.new(0.12, H.X * 1.45, H.Z * 1.45), colour, material, Enum.PartType.Cylinder),
			CFrame.new(0, H.Y * 0.08, 0) * CFrame.Angles(0, 0, math.rad(90)))
		attach(model, head, part("Nasal", Vector3.new(0.14, 0.5, 0.08), colour, material), CFrame.new(0, H.Y * 0.02, -H.Z * 0.58))
	elseif kind == "cap" then
		attach(model, head, part("Cap", Vector3.new(H.X * 1.06, H.Y * 0.62, H.Z * 1.06), colour, material or "Fabric", Enum.PartType.Ball), CFrame.new(0, H.Y * 0.3, 0.03))
	elseif kind == "hood" then
		attach(model, head, part("Hood", Vector3.new(H.X * 1.2, H.Y * 1.18, H.Z * 1.16), colour, material, Enum.PartType.Ball), CFrame.new(0, H.Y * 0.12, H.Z * 0.12))
		attach(model, ut, part("Mantle", Vector3.new(U.X * 0.95, 0.3, U.Z + 0.22), colour, material), CFrame.new(0, U.Y / 2 - 0.08, 0.02))
	elseif kind == "straw" then
		attach(model, head, part("Brim", Vector3.new(0.1, H.X * 2.3, H.X * 2.3), colour, material, Enum.PartType.Cylinder),
			CFrame.new(0, H.Y * 0.42, 0) * CFrame.Angles(0, 0, math.rad(90)))
		attach(model, head, part("Crown", Vector3.new(H.X * 0.95, H.Y * 0.55, H.X * 0.95), colour, material, Enum.PartType.Ball), CFrame.new(0, H.Y * 0.5, 0))
	elseif kind == "beard" then
		attach(model, head, part("Beard", Vector3.new(H.X * 0.66, 0.62, 0.34), colour, "Fabric"), CFrame.new(0, -H.Y * 0.38, -H.Z * 0.42))
	elseif kind == "gloves" then
		for _, n in { "LeftHand", "RightHand" } do
			local hand = model:FindFirstChild(n) :: BasePart?
			if hand then
				hand.Color = colour
			end
		end
	elseif kind == "sash" then
		attach(model, ut, part("Sash", Vector3.new(0.34, U.Y * 1.35, U.Z + 0.08), colour, material),
			CFrame.new(0, 0, 0) * CFrame.Angles(0, 0, math.rad(38)))
	elseif kind == "scarf" then
		attach(model, ut, part("Scarf", Vector3.new(U.X * 0.62, 0.32, U.Z + 0.14), colour, material), CFrame.new(0, U.Y / 2 - 0.42, 0))
		attach(model, ut, part("ScarfTail", Vector3.new(0.28, 0.8, 0.08), colour, material), CFrame.new(U.X * 0.18, U.Y / 2 - 0.95, -U.Z / 2 - 0.08))
	elseif kind == "cape" then
		local h = U.Y + L.Y + 2.1
		attach(model, ut, part("Cape", Vector3.new(U.X * 0.96, h, 0.1), colour, material),
			CFrame.new(0, U.Y / 2 - h / 2, U.Z / 2 + 0.1) * CFrame.Angles(math.rad(-5), 0, 0))
	elseif kind == "skirt" then
		attach(model, lt, part("Skirt", Vector3.new(L.X + 0.36, 2.1, L.Z + 0.56), colour, material), CFrame.new(0, L.Y / 2 - 1.05, 0))
	elseif kind == "rune" then
		local glow = part("Rune", Vector3.new(0.5, 0.12, 0.05), colour, "Neon")
		attach(model, ut, glow, CFrame.new(0, -U.Y * 0.1, -U.Z / 2 - (if has.tabard then 0.14 else 0.04)))
	elseif kind == "ears" then
		for _, s in { -1, 1 } do
			local ear = Instance.new("WedgePart")
			ear.Name = "Ear"
			ear.Size = Vector3.new(0.16, 0.3, 0.8)
			ear.Color, ear.Material = colour, Enum.Material.SmoothPlastic
			ear.CanCollide, ear.CanQuery, ear.CanTouch, ear.Massless = false, false, false, true
			attach(model, head, ear, CFrame.new(s * H.X * 0.55, H.Y * 0.08, 0.1) * CFrame.Angles(math.rad(18), s * math.rad(58), 0))
		end
	elseif kind == "cat" then
		for _, s in { -1, 1 } do
			local ear = Instance.new("WedgePart")
			ear.Name = "CatEar"
			ear.Size = Vector3.new(0.14, 0.5, 0.42)
			ear.Color, ear.Material = colour, Enum.Material.Fabric
			ear.CanCollide, ear.CanQuery, ear.CanTouch, ear.Massless = false, false, false, true
			attach(model, head, ear, CFrame.new(s * H.X * 0.3, H.Y * 0.62, 0.05) * CFrame.Angles(0, math.rad(90), s * math.rad(-12)))
		end
	end
end

local function buildLook(id: string, look: Cast.Look, folder: Folder)
	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor = look.skin
	desc.TorsoColor = look.shirt
	desc.LeftArmColor = look.sleeve or look.shirt
	desc.RightArmColor = look.sleeve or look.shirt
	desc.LeftLegColor = look.pants
	desc.RightLegColor = look.pants
	-- Roblox's own free Man and Woman bodies and heads (classic face), recoloured per look
	local ids = if look.body == "woman"
		then { 86499666, 86499698, 86499716, 86499753, 86499793, 86498113 }
		else { 86500008, 86500036, 86500054, 86500064, 86500078, 86498048 }
	desc.Torso, desc.LeftArm, desc.RightArm, desc.LeftLeg, desc.RightLeg, desc.Head = table.unpack(ids)
	desc.BodyTypeScale, desc.ProportionScale = 0, 0
	desc.HeightScale = look.height or 1
	desc.WidthScale = look.width or 1
	desc.DepthScale = look.width or 1
	desc.HeadScale = 1
	if look.hair then
		desc.HairAccessory = tostring(look.hair)
	end
	local model: Model? = nil
	for _ = 1, 3 do
		local ok, result = pcall(function()
			return Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R15)
		end)
		if ok then
			model = result
			break
		end
		task.wait(1)
	end
	if not model then
		warn("NpcRig: could not build " .. id)
		return
	end
	local m = model :: Model
	m.Name = id
	for _, d in m:GetDescendants() do
		if d:IsA("Script") or d:IsA("LocalScript") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
		end
	end
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.CollisionGroup = "Npc"
		end
	end
	-- arms in skin colour end in skin-coloured hands; sleeves keep cuffs
	local has: { [string]: boolean } = {}
	for _, p in look.pieces do
		has[p[1]] = true
	end
	for _, p in look.pieces do
		piece(m, p[1], p[2], p[3], has)
	end
	local hum = m:FindFirstChildOfClass("Humanoid") :: Humanoid
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	hum.BreakJointsOnDeath = false
	m.Parent = folder
end

-- a hand prop: an invisible Grip at the hand with every visible part welded to it
local function gripModel(name: string, parts: { BasePart }, grip: CFrame): Model
	local m = Instance.new("Model")
	m.Name = name
	local g = part("Grip", Vector3.new(0.2, 0.2, 0.2), Color3.new(), nil)
	g.Transparency = 1
	g.CFrame = grip
	g.Parent = m
	for _, p in parts do
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, false, true
		local w = Instance.new("Weld")
		w.Part0, w.Part1 = g, p
		w.C0 = grip:ToObjectSpace(p.CFrame)
		w.Parent = p
		p.Parent = m
	end
	m.PrimaryPart = g
	return m
end

-- a kit weapon from the placed racks, scaled to hand size; held at its grip with +Y along the shaft
local function kitWeapon(source: Model, length: number): Model
	local c = source:Clone()
	local _, size = c:GetBoundingBox()
	local long = math.max(size.X, size.Y, size.Z)
	c:ScaleTo(c:GetScale() * length / long)
	local box, bsize = c:GetBoundingBox()
	local at = box.Position
	local parts = {}
	for _, p in c:GetDescendants() do
		if p:IsA("BasePart") then
			table.insert(parts, p)
			if p.Name == "Grip" or p.Name == "Wrap" then
				at = p.Position
			end
		elseif p:IsA("Light") or p:IsA("Script") or p:IsA("ParticleEmitter") then
			p:Destroy()
		end
	end
	-- +Y runs from the grip to the far end of the longest axis, whatever way the rack hung it
	local axis = if bsize.X >= bsize.Y and bsize.X >= bsize.Z then box.XVector
		elseif bsize.Y >= bsize.Z then box.YVector
		else box.ZVector
	local far = math.max(bsize.X, bsize.Y, bsize.Z) / 2
	local up = if (box.Position + axis * far - at).Magnitude >= (box.Position - axis * far - at).Magnitude then axis else -axis
	local side = if math.abs(up:Dot(box.XVector)) < 0.9 then box.XVector else box.ZVector
	side = (side - up * side:Dot(up)).Unit
	return gripModel(source.Name, parts, CFrame.fromMatrix(at, side, up))
end

local function props(folder: Folder)
	local wood, iron = Color3.fromRGB(96, 70, 50), Color3.fromRGB(70, 66, 66)
	local wanted = { WWarhammer = { "forge", "Hammer", 3.4 }, WSpear = { "aster", "Spear", 7.5 }, WPractice = { "aster", "Practice", 3.6 } }
	for _, d in workspace:GetDescendants() do
		local kind = d:IsA("Model") and d:GetAttribute("WeaponKit")
		local w = kind and wanted[kind]
		if w and d:GetAttribute("Faction") == w[1] and not folder:FindFirstChild(w[2]) then
			local m = kitWeapon(d :: Model, w[3])
			m.Name = w[2]
			m.Parent = folder
		end
	end
	do
		local body = part("Mug", Vector3.new(0.8, 0.5, 0.5), wood, "Wood", Enum.PartType.Cylinder)
		body.CFrame = CFrame.new(0, 0.4, 0) * CFrame.Angles(0, 0, math.rad(90))
		local band = part("Band", Vector3.new(0.12, 0.54, 0.54), iron, "Metal", Enum.PartType.Cylinder)
		band.CFrame = CFrame.new(0, 0.55, 0) * CFrame.Angles(0, 0, math.rad(90))
		local froth = part("Froth", Vector3.new(0.05, 0.44, 0.44), Color3.fromRGB(236, 226, 200), "SmoothPlastic", Enum.PartType.Cylinder)
		froth.CFrame = CFrame.new(0, 0.79, 0) * CFrame.Angles(0, 0, math.rad(90))
		gripModel("Mug", { body, band, froth }, CFrame.new(0, 0.4, 0)).Parent = folder
	end
	do
		local pole = part("Pole", Vector3.new(0.1, 7, 0.1), Color3.fromRGB(120, 96, 64), "Wood")
		pole.CFrame = CFrame.new(0, 3, 0)
		local tip = Instance.new("Attachment")
		tip.Name = "Tip"
		tip.Position = Vector3.new(0, 3.5, 0)
		tip.Parent = pole
		gripModel("Rod", { pole }, CFrame.new()).Parent = folder
	end
	do
		local cover = part("Cover", Vector3.new(0.9, 1.2, 0.26), Color3.fromRGB(52, 151, 159), "Leather")
		local pages = part("Pages", Vector3.new(0.82, 1.12, 0.28), Color3.fromRGB(236, 228, 212), "SmoothPlastic")
		cover.CFrame = CFrame.new(0, 0, 0.02)
		pages.CFrame = CFrame.new(0.05, 0, 0.02)
		gripModel("Book", { cover, pages }, CFrame.new(0, 0, 0)).Parent = folder
	end
	do
		local box = part("Crate", Vector3.new(1.7, 1.2, 1.3), Color3.fromRGB(118, 90, 62), "WoodPlanks")
		box.CFrame = CFrame.new(0, 0, 0)
		gripModel("Crate", { box }, CFrame.new()).Parent = folder
	end
	do
		local can = part("Can", Vector3.new(0.9, 0.7, 0.7), Color3.fromRGB(150, 132, 92), "Metal", Enum.PartType.Cylinder)
		can.CFrame = CFrame.new(0, -0.6, 0) * CFrame.Angles(0, 0, math.rad(90))
		local spout = part("Spout", Vector3.new(0.12, 0.12, 0.9), Color3.fromRGB(150, 132, 92), "Metal")
		spout.CFrame = CFrame.new(0, -0.45, -0.6) * CFrame.Angles(math.rad(-30), 0, 0)
		gripModel("Can", { can, spout }, CFrame.new()).Parent = folder
	end
end

function NpcRigService.start()
	-- townsfolk never push or block anyone
	pcall(function()
		PhysicsService:RegisterCollisionGroup("Npc")
	end)
	for _, g in PhysicsService:GetRegisteredCollisionGroups() do
		PhysicsService:CollisionGroupSetCollidable("Npc", g.name, false)
	end
	local root = Instance.new("Folder")
	root.Name = "NpcRigs"
	local looks = Instance.new("Folder")
	looks.Name = "Looks"
	looks.Parent = root
	local propFolder = Instance.new("Folder")
	propFolder.Name = "Props"
	propFolder.Parent = root
	task.spawn(function()
		props(propFolder)
		local pending = 0
		for id, look in Cast.looks do
			pending += 1
			task.spawn(function()
				buildLook(id, look, looks)
				pending -= 1
			end)
		end
		while pending > 0 do
			task.wait(0.2)
		end
		root.Parent = ReplicatedStorage
		root:SetAttribute("Ready", true)
	end)
end

return NpcRigService
