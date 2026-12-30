--!strict
-- builds the two scenes from their data (RedrootSample, WardenSample) at any place: the lab's two scripts and
-- InfectedForest both call it. Meshes come from ServerStorage.RedrootKit and WardenKit (made by the tools/*_studio
-- scripts, which also add the SurfaceAppearances a game script may not), else from the uploaded models, else they are
-- drawn as plain blocks
local CollectionService = game:GetService("CollectionService")
local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Data = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Data")
local Crowns = require(ReplicatedStorage:WaitForChild("Shared").Rules.Crowns)
local Redroot = require(Data:WaitForChild("RedrootSample")) :: any
local Warden = require(Data:WaitForChild("WardenSample")) :: any

export type Options = {
	-- the flat floor parts of the lab. The main map has its terrain instead
	floor: boolean,
	-- leaves away what stands on a spot of the scene's own coordinates
	keep: ((x: number, z: number) -> boolean)?,
}
export type Built = { folder: Folder, drawn: number, missing: number, how: string }

-- blocks standing in for missing meshes
local PLAIN: { [string]: Color3 } = {
	edge = Color3.fromRGB(150, 130, 90),
	crust = Color3.fromRGB(96, 56, 48),
	flesh = Color3.fromRGB(110, 40, 48),
	growth = Color3.fromRGB(140, 47, 58),
	props = Color3.fromRGB(226, 214, 192),
	leaf = Color3.fromRGB(150, 130, 70),
	flags = Color3.fromRGB(160, 152, 136),
	stone = Color3.fromRGB(150, 142, 126),
	gear = Color3.fromRGB(94, 127, 114),
}
-- half width of a trunk at scale 1
local TRUNK: { [string]: number } = { Stump = 3, DeadRed = 2.4, SickTree = 2, ElderA = 3, ElderB = 2.6 }
-- how thick a standing trunk looks, round its axis at scale 1: the camera fades what is in its way (client/CrownFade)
local GIRTH: { [string]: number } = {
	DeadRed = 1.8,
	SickTree = 1.5,
	ElderA = 2.3,
	ElderB = 2,
	FarTree = 1.8,
	FarDead = 1.8,
	Thicket = 1,
	ThicketRed = 0.8,
}
-- nothing smaller than this throws a shadow
local SMALL = 4

local InfectedBuild = {}

local templates: { [string]: BasePart } = {}
local sources: { [string]: string } = {}

local function collect(from: Instance)
	for _, d in from:GetDescendants() do
		if d:IsA("MeshPart") then
			templates[d.Name] = d
		end
	end
end

local function load(kit: string, model: number)
	if sources[kit] then
		return
	end
	sources[kit] = "blocks"
	local stash = ServerStorage:FindFirstChild(kit)
	if stash then
		collect(stash)
		sources[kit] = "stash"
	elseif model ~= 0 then
		local ok, loaded = pcall(function()
			return InsertService:LoadAsset(model)
		end)
		if ok then
			collect(loaded)
			sources[kit] = "model"
		else
			warn(`InfectedBuild: model {model} did not load`)
		end
	end
end

local function still(part: BasePart, solid: boolean)
	part.Anchored = true
	part.CanCollide = solid
	part.CanQuery = solid
	part.CanTouch = false
end
InfectedBuild.still = still

local function hidden(folder: Instance, name: string, at: CFrame, size: Vector3): Part
	local part = Instance.new("Part")
	part.Name, part.Size, part.CFrame = name, size, at
	part.Transparency, part.CastShadow = 1, false
	still(part, false)
	part.Parent = folder
	return part
end

local function v3(row: { number }, from: number): Vector3
	return Vector3.new(row[from], row[from + 1], row[from + 2])
end

local function mesh(info: any, scale: number, bare: (any) -> boolean): BasePart?
	local template = templates[info.name]
	local part: BasePart
	if template then
		part = template:Clone()
	else
		if bare(info) then
			return nil
		end
		part = Instance.new("Part")
		part.Color = PLAIN[info.set] or Color3.fromRGB(info.color[1], info.color[2], info.color[3])
		part.Material = Enum.Material.SmoothPlastic
		part.Transparency = if info.name:find("^Ground") or info.name:find("Floor") then 0 else 0.6
	end
	part.Name = info.name
	part.Size = v3(info.size, 1) * scale
	if template and part:IsA("MeshPart") then
		part.Color = Color3.fromRGB(info.color[1], info.color[2], info.color[3])
		part.Material = (Enum.Material :: any)[info.material]
		if info.variant then
			part.MaterialVariant = info.variant
		end
		part.DoubleSided = info.doubleSided == true
	end
	still(part, false)
	return part
end

-- the run of roots that breaks out of the ground in a fight (client/RootLane): the clients clone it, so it has to lie
-- where they can see it
local SHARED = { VeinRunC_bark_a = true, VeinRunC_growth_a = true }
function InfectedBuild.share()
	if ServerStorage:FindFirstChild("RedrootKit") then
		load("RedrootKit", 0)
	end
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	if not meshes then
		meshes = Instance.new("Folder")
		meshes.Name = "Meshes"
		meshes.Parent = ReplicatedStorage
	end
	if (meshes :: Instance):FindFirstChild("Roots") then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "Roots"
	for _, info in Redroot.pieces.VeinRunC.meshes do
		local part = if SHARED[info.name]
			then mesh(info, 1, function()
				return true
			end)
			else nil
		if part then
			part:SetAttribute("Offset", v3(info.offset, 1))
			part.CastShadow = false
			part.Parent = folder
		end
	end
	folder.Parent = meshes
end

-- small blades and leaves as blocks would only hide the layout
local function bareRedroot(info: any): boolean
	return info.set == "leaf"
		or info.set == "glow"
		or math.max(info.size[1], info.size[3]) < 2.5
		or info.name:find("^Grass") ~= nil
end

local function bareWarden(info: any): boolean
	return info.set == "leaf" or info.set == "glow"
end

local function small(part: BasePart): boolean
	return math.max(part.Size.X, part.Size.Y, part.Size.Z) < SMALL
end

-- a piece of the Warden kit, with the new crowns in place of the old leaf cards once they are uploaded and in the kit
local function wardenMeshes(name: string): { any }
	local crown = Warden.crowns and Warden.crowns.pieces[name]
	if not (crown and templates[crown[1].name]) then
		return Warden.pieces[name]
	end
	local list = {}
	for _, info in Warden.pieces[name] do
		if info.set ~= "leaf" then
			table.insert(list, info)
		end
	end
	for _, info in crown do
		table.insert(list, info)
	end
	return list
end

-- one placed piece. It streams in as a whole, so no half of an arch hangs in the air
local function piece(folder: Instance, name: string): Model
	local model = Instance.new("Model")
	model.Name = name
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model.Parent = folder
	return model
end

local function lights(folder: Instance, origin: CFrame, rows: { { number } }, keep: (number, number) -> boolean)
	for _, row in rows do
		if not keep(row[1], row[3]) then
			continue
		end
		local holder = hidden(folder, "Light", origin * CFrame.new(v3(row, 1)), Vector3.one * 0.2)
		local light = Instance.new("PointLight")
		light.Color = Color3.fromRGB(row[4], row[5], row[6])
		light.Brightness = row[7]
		light.Range = row[8]
		light.Shadows = false
		light.Parent = holder
	end
end

local function look(folder: Instance, at: CFrame, size: Vector3, name: string)
	local part = hidden(folder, "LookPlace", at, size)
	part:SetAttribute("Look", name)
	CollectionService:AddTag(part, "LookPlace")
end

local function everything(): boolean
	return true
end

-- the infected forest: the 60 stud sample in its middle, the forest round it
function InfectedBuild.redroot(origin: CFrame, options: Options): Built
	load("RedrootKit", Redroot.model)
	load("WardenKit", Warden.model)
	local keep = options.keep or everything
	local folder = Instance.new("Folder")
	folder.Name = "Redroot"
	CollectionService:AddTag(folder, Crowns.TAG)
	local drawn, missing = 0, 0

	for _, entry in Redroot.place do
		local name, x, y, z, yaw, scale = entry[1], entry[2], entry[3], entry[4], entry[5], entry[6]
		if not keep(x, z) then
			continue
		end
		local data = Redroot.pieces[name]
		local base = origin * CFrame.new(x, y, z) * CFrame.Angles(0, yaw, 0)
		local model = piece(folder, name)
		for _, info in data.meshes do
			local part = mesh(info, scale, bareRedroot)
			if not part then
				missing += 1
				continue
			end
			part.CFrame = base * CFrame.new(v3(info.offset, 1) * scale)
			part.CastShadow = not (small(part) or name:find("^Grass") or name:find("^Cilia") or data.floor)
			if info.beat then
				CollectionService:AddTag(part, "RedrootBeat")
			end
			if info.hinge then
				part:SetAttribute("Hinge", (base * CFrame.new(v3(info.hinge, 1) * scale)).Position)
				part:SetAttribute("Axis", base:VectorToWorldSpace(v3(info.axis, 1)))
				part:SetAttribute("Opens", info.opens)
			end
			if info.tears then
				part:SetAttribute("Tears", true)
			end
			if info.hinge or info.twitch or info.tears then
				CollectionService:AddTag(part, "RedrootSac")
			end
			part.Parent = model
			drawn += 1
		end
		for i, box in data.solid do
			local size = v3(box, 4) * scale
			local at = base * CFrame.new(v3(box, 1) * scale) * CFrame.Angles(0, box[7], 0)
			local solid = hidden(model, `Solid{i}`, at, size)
			still(solid, true)
			solid:SetAttribute("Wood", true)
		end
	end

	-- layer 1 casts shadows and its trunks are solid, the rest is only there to be seen
	for _, entry in Redroot.forest do
		local kit, name, scale, layer = entry[1], entry[2], entry[7], entry[10]
		if not keep(entry[3], entry[5]) then
			continue
		end
		local base = origin
			* CFrame.new(entry[3], entry[4], entry[5])
			* CFrame.Angles(entry[8], 0, entry[9])
			* CFrame.Angles(0, entry[6], 0)
		local model = piece(folder, name)
		local tall = 0
		for _, info in if kit == "W" then wardenMeshes(name) else Redroot.pieces[name].meshes do
			-- twigs and thread-thin veins are lost beyond the first layer anyway
			if layer > 1 and (info.name:find("twigs") or info.name:find("veins")) then
				continue
			end
			local part = mesh(info, scale, bareRedroot)
			if not part then
				missing += 1
				continue
			end
			part.CFrame = base * CFrame.new(v3(info.offset, 1) * scale)
			if info.name:find("_bark_a$") then
				tall = info.size[2] * scale
			end
			part.CastShadow = layer == 1 and not (small(part) or name:find("^Grass"))
			part.Parent = model
			drawn += 1
		end
		if GIRTH[name] and tall > 0 then
			model:SetAttribute("Girth", GIRTH[name] * scale)
			model:SetAttribute("Foot", base.Position)
			model:SetAttribute("Top", base.Position + base.UpVector * tall)
		end
		if layer == 1 and TRUNK[name] then
			local width = TRUNK[name] * scale
			local trunk =
				hidden(model, "Trunk", origin * CFrame.new(entry[3], 6, entry[5]), Vector3.new(width, 12, width))
			still(trunk, true)
		end
	end

	if options.floor then
		-- one flat floor to walk on: the ground meshes heave a little but never more than half a stud
		local floor = hidden(folder, "Floor", origin * CFrame.new(0, -0.3, 0), Vector3.new(60, 1, 60))
		still(floor, true)
		-- the forest floor under all of it, in the dead grass of the sample's own rim, so the rim's edge is lost in it
		local ground = Instance.new("Part")
		ground.Name = "ForestFloor"
		ground.Size = Vector3.new(Redroot.ground[3], 1, Redroot.ground[4])
		ground.CFrame = origin * CFrame.new(Redroot.ground[1], -0.49, Redroot.ground[2])
		ground.Color = Color3.fromRGB(214, 210, 204)
		ground.Material = Enum.Material.Ground
		ground.MaterialVariant = "FA_redroot_edge"
		still(ground, true)
		ground.Parent = folder
	end

	lights(folder, origin, Redroot.lights, keep)
	for _, row in Redroot.mist do
		local zone = hidden(folder, "Mist", origin * CFrame.new(v3(row, 1)), v3(row, 4))
		CollectionService:AddTag(zone, "InfectedZone")
	end

	-- soft cool shafts from the crown hole: two point-to-point beams each, faint and soft edged
	for _, s in Redroot.shafts do
		local foot = hidden(folder, "Shaft", origin * CFrame.new(v3(s, 4)), Vector3.one * 0.2)
		local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
		top.Parent, bottom.Parent = foot, foot
		top.Position = foot.CFrame:PointToObjectSpace(origin:PointToWorldSpace(v3(s, 1)))
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = top, bottom
		beam.Width0, beam.Width1 = s[7], s[8]
		beam.Texture = "rbxasset://textures/particles/smoke_main.dds"
		beam.TextureMode = Enum.TextureMode.Stretch
		beam.TextureSpeed = 0.02
		beam.FaceCamera = true
		beam.Color = ColorSequence.new(Color3.fromRGB(176, 204, 214))
		beam.LightEmission, beam.LightInfluence = 0.5, 0
		beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.3, 0.86),
			NumberSequenceKeypoint.new(0.8, 0.9),
			NumberSequenceKeypoint.new(1, 1),
		})
		beam.Segments = 8
		beam.Parent = foot
	end

	-- cool mist between the layers (client WardenMood)
	for _, row in Redroot.cool do
		local bank = hidden(folder, "WardenMist", origin * CFrame.new(v3(row, 1)), v3(row, 4))
		bank:SetAttribute("Color", Color3.fromRGB(150, 172, 180))
		CollectionService:AddTag(bank, "WardenMist")
	end

	look(folder, origin * CFrame.new(Redroot.ground[1], 30, Redroot.ground[2]), Vector3.new(190, 90, 204), "Redroot")
	local how = if sources.RedrootKit ~= "blocks" then sources.RedrootKit else "blocks"
	return { folder = folder, drawn = drawn, missing = missing, how = how }
end

-- the Warden's court, its floor top at the origin
function InfectedBuild.warden(origin: CFrame, options: Options): Built
	load("WardenKit", Warden.model)
	local keep = options.keep or everything
	local folder = Instance.new("Folder")
	folder.Name = "Warden"
	CollectionService:AddTag(folder, Crowns.TAG)
	local drawn, missing = 0, 0

	for _, entry in Warden.place do
		local name, x, y, z, yaw, scale = entry[1], entry[2], entry[3], entry[4], entry[5], entry[6]
		if not keep(x, z) then
			continue
		end
		local base = origin * CFrame.new(x, y, z) * CFrame.Angles(0, yaw, 0)
		local model = piece(folder, name)
		for _, info in wardenMeshes(name) do
			local part = mesh(info, scale, bareWarden)
			if not part then
				missing += 1
				continue
			end
			part.CFrame = base * CFrame.new(v3(info.offset, 1) * scale)
			-- the flags lie flat and the far trees are only a backdrop
			part.CastShadow = not (small(part) or name == "Floor" or name:find("^Far") or name:find("^Ground"))
			part.Parent = model
			drawn += 1
		end
	end

	for i, row in Warden.solid do
		if not keep(row[1], row[3]) then
			continue
		end
		local fence = row[9] == 1
		local at = origin * CFrame.new(v3(row, 1)) * CFrame.Angles(0, row[7], 0) * CFrame.Angles(row[8], 0, 0)
		local solid = hidden(folder, if fence then `Fence{i}` else `Solid{i}`, at, v3(row, 4))
		still(solid, true)
		-- a fence only stops a body: the camera and rays go through it
		solid.CanQuery = not fence
	end

	lights(folder, origin, Warden.lights, keep)

	-- invisible holders the client's WardenMood fills with particles
	local function holder(tag: string, row: { number }, size: Vector3)
		if not keep(row[1], row[3]) then
			return
		end
		local part = hidden(folder, tag, origin * CFrame.new(v3(row, 1)), size)
		if tag == "WardenFlame" then
			part:SetAttribute("Size", row[4])
		end
		CollectionService:AddTag(part, tag)
	end
	for _, row in Warden.flames do
		holder("WardenFlame", row, Vector3.new(row[4] * 0.6, 0.2, row[4] * 0.6))
	end
	for _, row in Warden.mist do
		holder("WardenMist", row, v3(row, 4))
	end
	for _, row in Warden.leaves do
		holder("WardenLeaves", row, v3(row, 4))
	end

	look(folder, origin * CFrame.new(0, 25, -10), Vector3.new(150, 90, 210), "Warden")
	return { folder = folder, drawn = drawn, missing = missing, how = sources.WardenKit }
end

-- one piece of the court's kit by itself (Map/CloisterHome). at is the piece's own frame
function InfectedBuild.court(folder: Instance, name: string, at: CFrame, scale: number): (number, number)
	load("WardenKit", Warden.model)
	CollectionService:AddTag(folder, Crowns.TAG)
	local drawn, missing = 0, 0
	local model = piece(folder, name)
	for _, info in wardenMeshes(name) do
		local part = mesh(info, scale, bareWarden)
		if not part then
			missing += 1
			continue
		end
		part.CFrame = at * CFrame.new(v3(info.offset, 1) * scale)
		part.CastShadow = not (small(part) or name == "Floor" or name:find("^Far"))
		part.Parent = model
		drawn += 1
	end
	return drawn, missing
end

-- one piece of the forest kit by itself, for the single roots on the way in
function InfectedBuild.single(folder: Instance, name: string, at: CFrame, scale: number)
	load("RedrootKit", Redroot.model)
	CollectionService:AddTag(folder, Crowns.TAG)
	local data = Redroot.pieces[name]
	if not data then
		return
	end
	local model = piece(folder, name)
	for _, info in data.meshes do
		local part = mesh(info, scale, bareRedroot)
		if part then
			part.CFrame = at * CFrame.new(v3(info.offset, 1) * scale)
			part.CastShadow = false
			part.Parent = model
		end
	end
end

return InfectedBuild
