--!strict
-- Skill training grounds and the quest board along the Forge's processional road, close to the dock and the grand
-- stair so a new arrival sees them from the road. Each ground marks where its trainer stands with a TrainerPost part.
local ForgeTraining = {}

local UP = Vector3.yAxis
local STONE = Color3.fromRGB(110, 99, 98)
local BASALT = Color3.fromRGB(84, 80, 92)
local ASHLAR = Color3.fromRGB(150, 132, 122)
local TIMBER = Color3.fromRGB(120, 86, 66)
local PLANK = Color3.fromRGB(150, 104, 74)
local ROOF = Color3.fromRGB(152, 62, 48)
local PARCHMENT = Color3.fromRGB(214, 190, 150)
local EMBER = Color3.fromRGB(255, 112, 40)
local LAVA_LIGHT = Color3.fromRGB(255, 96, 32)

local api: any
local root: Instance

local ground = 0

-- every training piece remembers the designed floor level it was set out on, for the settle pass
local function tput(name: string, pos: Vector3, yaw: number, size: any): Model
	local m = api.put("Training", name, pos, yaw, size)
	m:SetAttribute("Ground", ground)
	return m
end

local function face(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end

local function group(name: string): Instance
	return api.group(name)
end

-- one solid block, cylinder or wedge on the Forge palette; collision matches its shape
local function block(parent: Instance, name: string, cf: CFrame, size: Vector3, colour: Color3, mat: Enum.Material, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.Size = size
	p.CFrame = cf
	p.Color = colour
	p.Material = mat
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then
		p.Shape = shape
	end
	p.Parent = parent
	return p
end

-- the trainer's dais, the pit and the board stay streamed in, so a new arrival sees each ground from the road
local function model(name: string, folder: string): Model
	local m = Instance.new("Model")
	m.Name = name
	m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	m.Parent = group(folder)
	return m
end

local function post(skill: string, label: string, at: Vector3, look: Vector3)
	local folder = root:FindFirstChild("TrainerPosts") or (function()
		local f = Instance.new("Folder")
		f.Name = "TrainerPosts"
		f.Parent = root
		return f
	end)()
	-- stand on whatever is really underfoot: dais top, flagstones or a voxel surface that rounded up
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain, root }
	local hit = workspace:Raycast(at + UP * 6, -UP * 14, params)
	if hit then
		at = hit.Position
	end
	local p = Instance.new("Part")
	p.Name = "TrainerPost_" .. skill
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Transparency = 1
	p.Size = Vector3.new(2, 1, 2)
	p.CFrame = CFrame.lookAt(at + UP * 0.5, at + UP * 0.5 + Vector3.new(look.X, 0, look.Z))
	p:SetAttribute("Skill", skill)
	p:SetAttribute("Homeland", "Forge")
	p:SetAttribute("Label", label)
	p:SetAttribute("GroundY", at.Y)
	p.Parent = folder
	table.insert(ForgeTraining.posts, p)
end

-- a round stepped dais the trainer stands on; returns its top centre
local function roundDais(name: string, at: Vector3): Vector3
	local m = model(name, "Training")
	m:SetAttribute("Ground", at.Y)
	local turn = CFrame.Angles(0, 0, math.pi / 2)
	block(m, "Step", CFrame.new(at + UP * 0.45) * turn, Vector3.new(1.5, 17, 17), BASALT, Enum.Material.Basalt, Enum.PartType.Cylinder)
	block(m, "Platform", CFrame.new(at + UP * 1.6) * turn, Vector3.new(1.4, 12, 12), STONE, Enum.Material.Slate, Enum.PartType.Cylinder)
	block(m, "Rim", CFrame.new(at + UP * 2.35) * turn, Vector3.new(0.2, 12.4, 12.4), ASHLAR, Enum.Material.Slate, Enum.PartType.Cylinder)
	return at + UP * 2.45
end

local function squareDais(name: string, at: Vector3, yaw: number): Vector3
	local m = model(name, "Training")
	m:SetAttribute("Ground", at.Y)
	local cf = CFrame.new(at) * CFrame.Angles(0, yaw, 0)
	block(m, "Step", cf * CFrame.new(0, 0.6, 0), Vector3.new(16, 1.2, 12), BASALT, Enum.Material.Basalt)
	block(m, "Platform", cf * CFrame.new(0, 1.65, 0.8), Vector3.new(12, 1.0, 8.4), STONE, Enum.Material.Slate)
	block(m, "Kerb", cf * CFrame.new(0, 2.2, 0.8), Vector3.new(12.4, 0.12, 8.8), ASHLAR, Enum.Material.Slate)
	return (cf * CFrame.new(0, 2.25, 0.8)).Position
end

local function ring(c: Vector3, dir: Vector3, radius: number, angle: number): (Vector3, Vector3)
	local side = Vector3.new(-dir.Z, 0, dir.X)
	local q = c + (dir * math.cos(angle) + side * math.sin(angle)) * radius
	return q, (c - q).Unit
end

-- Earthwright yard: a walled flagstone ring where earth binders learn to raise walls; half-raised practice walls in rows
function ForgeTraining.earthYard(c: Vector3, r: number, dir: Vector3)
	ground = c.Y
	local side = Vector3.new(-dir.Z, 0, dir.X)
	local wallR = r - 1.6
	local n = math.max(10, math.floor(2 * math.pi * wallR / 11))
	local len = 2 * math.pi * wallR / n
	for i = 0, n - 1 do
		local a = (i + 0.5) / n * math.pi * 2
		local wrapped = math.atan2(math.sin(a), math.cos(a))
		if math.abs(wrapped) < 0.42 then
			continue
		end
		local q, inward = ring(c, dir, wallR, a)
		tput("FWall", q - UP * 0.4, face(inward), Vector3.new(len / 19.2 * 1.06, 0.42, 0.8))
	end
	-- practice walls: students' half-raised walls in two rows, an aisle up the middle to the dais
	local heights = { 0.28, 0.55, 0.4, 0.78, 0.5, 0.33, 0.66, 0.9 }
	local i = 0
	for _, d in { 7, -2.5 } do
		for _, s in { -15, -7.5, 7.5, 15 } do
			i += 1
			local q = c + dir * d + side * s
			tput("FWall", q - UP * 0.5, face(dir) + (i % 3 - 1) * 0.06, Vector3.new(6.5 / 19.2, heights[i], 0.9))
		end
	end
	for _, e in { { -1, "FBasaltA", 1.1 }, { 1, "FBasaltB", 1.2 } } do
		tput(e[2], c - dir * 9 + side * (e[1] :: number) * (r - 9), (e[1] :: number) * 1.3, e[3])
	end
	tput("FSScree", c - dir * 3 + side * (r - 6), 0.6, 0.9)
	local top = roundDais("EarthDais", c - dir * (r - 8.5))
	tput("FRuneStone", c - dir * (r - 3.2), face(dir), 1.15).ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	for _, s in { -1, 1 } do
		tput("FBrazier", c - dir * (r - 8.5) + side * s * 10, 0, 1.05)
		tput("FBannerM", c + dir * (r + 0.8) + side * s * 8.5, face(dir), 1.05)
	end
	post("Earth", "Earthwright yard: wall raising", top, dir)
end

-- Anvil yard: an open smithing school under a tall chimney, rows of student anvils facing the master's platform
function ForgeTraining.anvilYard(c: Vector3, r: number, dir: Vector3)
	ground = c.Y
	local side = Vector3.new(-dir.Z, 0, dir.X)
	tput("FChimney", c - dir * (r - 6) - side * (r * 0.5), 0, 1.2).ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	tput("FBoiler", c - dir * (r - 14) - side * (r * 0.5), face(side), 1.1)
	local yaw = face(dir)
	local top = squareDais("AnvilDais", c - dir * (r - 9), yaw)
	tput("FAnvil", top + side * 2.2 - UP * 0.05, yaw + math.pi / 2, 1.5)
	tput("FRack", top - dir * 3.4 + side * 3.5 - UP * 0.05, yaw, 1)
	for _, d in { 2, 9 } do
		for _, s in { -13, -6.5, 6.5, 13 } do
			tput("FAnvil", c + dir * d + side * s, yaw + math.pi / 2, 1.3)
		end
	end
	tput("FCoal", c + dir * 5.5 + side * (r - 5), 0, 1)
	tput("FTrough", c - dir * 4 + side * (r - 6), face(side), 1.1)
	tput("FGrind", c + dir * 12 + side * (r - 7), face(-side), 1)
	tput("FIngots", c - dir * 6 - side * (r - 6), 0.4, 1)
	for _, a in { 1.2, 2.0, 2.75, -2.75, -2.0, -1.2 } do
		local q, inward = ring(c, dir, r - 2.2, a)
		if math.abs(a) > 2.5 then
			continue
		end
		tput("FBrazier", q, face(inward), 1.05)
	end
	for _, s in { -1, 1 } do
		tput("FBannerS", c + dir * (r + 0.6) + side * s * 8, face(dir), 1.05)
	end
	post("Smithing", "Anvil yard: forge craft", top, dir)
end

-- Ember circle: a ring of braziers round a glowing fire pit, rune stones at the quarters and a dais at the back
function ForgeTraining.emberCircle(c: Vector3, r: number, dir: Vector3)
	ground = c.Y
	local side = Vector3.new(-dir.Z, 0, dir.X)
	for i = 0, 9 do
		local a = (i + 0.5) / 10 * math.pi * 2
		local wrapped = math.atan2(math.sin(a), math.cos(a))
		if math.abs(wrapped) < 0.4 then
			continue
		end
		local q, inward = ring(c, dir, r - 2.4, a)
		tput("FBrazier", q, face(inward), 1.1)
	end
	local pit = model("EmberPit", "Training")
	local pc = c + dir * 2
	pit:SetAttribute("Ground", pc.Y)
	for i = 0, 11 do
		local a = i / 12 * math.pi * 2
		local q = pc + Vector3.new(math.cos(a), 0, math.sin(a)) * 5.2
		block(pit, "Kerb", CFrame.lookAt(q + UP * 0.55, pc + UP * 0.55), Vector3.new(2.9, 1.1, 1.3), STONE, Enum.Material.Slate)
	end
	local disc = block(pit, "Embers", CFrame.new(pc + UP * 0.25) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(0.3, 9, 9), EMBER, Enum.Material.Neon, Enum.PartType.Cylinder)
	disc.CanCollide = false
	disc.CanQuery = false
	disc.CastShadow = false
	disc.Transparency = 0.15
	api.fire(pc + UP * 0.8, pit, 1.6)
	api.light(pc + UP * 3, pit, LAVA_LIGHT, 26, 2.2)
	for _, a in { 0.785, 2.356, -2.356, -0.785 } do
		local q, inward = ring(c, dir, r * 0.62, a)
		tput("FRuneStone", q, face(inward), 0.95)
	end
	local yaw = face(dir)
	local top = squareDais("EmberDais", c - dir * (r - 7.5), yaw)
	for _, s in { -1, 1 } do
		tput("FBannerM", c - dir * (r - 3) + side * s * 6, yaw, 1.05)
	end
	post("Ember", "Ember circle: fire binding", top, dir)
end

-- the quest board at the landing: a roofed timber board with notices, and the spot for the quest master beside it
function ForgeTraining.questBoard(at: Vector3, look: Vector3)
	ground = at.Y
	local m = model("QuestBoard", "Training")
	m:SetAttribute("Ground", at.Y)
	local cf = CFrame.lookAt(at, at + look)
	local side = cf.RightVector
	-- the Blender board (QuestBoardKit); the block board below stays as the fallback if the asset will not load
	local ok, placed = pcall(function()
		return (require(script.Parent.QuestBoardKit) :: any).place("QBForge", m, cf)
	end)
	if ok and placed > 0 then
		post("QuestBoard", "Quest board at the landing", at + look * 3 + side * 6.5, -side * 0.3 + look)
		return
	end
	for _, s in { -1, 1 } do
		block(m, "Post", cf * CFrame.new(s * 4.4, 4.6, 0), Vector3.new(0.9, 9.2, 0.9), TIMBER, Enum.Material.WoodPlanks)
	end
	block(m, "Board", cf * CFrame.new(0, 5.2, 0), Vector3.new(8, 4.6, 0.45), PLANK, Enum.Material.WoodPlanks)
	block(m, "Frame", cf * CFrame.new(0, 2.75, -0.05), Vector3.new(8.6, 0.35, 0.6), TIMBER, Enum.Material.WoodPlanks)
	block(m, "Roof", cf * CFrame.new(0, 9.5, -0.3) * CFrame.Angles(math.rad(-18), 0, 0), Vector3.new(10.4, 0.45, 3.4), ROOF, Enum.Material.Slate)
	local notes = { { -2.6, 6.2, 0.2 }, { -0.6, 6.4, -0.1 }, { 1.6, 6.1, 0.15 }, { 3.0, 4.6, -0.2 }, { -2.2, 4.2, 0.1 }, { 0.6, 4.5, 0.05 } }
	for i, n in notes do
		local p = block(m, "Notice" .. i, cf * CFrame.new(n[1], n[2], -0.26) * CFrame.Angles(0, 0, n[3]), Vector3.new(1.5, 1.9, 0.06), PARCHMENT, Enum.Material.SmoothPlastic)
		p.CanCollide = false
	end
	post("QuestBoard", "Quest board at the landing", at + look * 3 + side * 6.5, -side * 0.3 + look)
end

-- voxel surfaces land up to a stud off the designed level once the town is levelled, so every training piece and
-- post is moved onto the surface that really rendered under it
function ForgeTraining.settle(): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	local moved = 0
	local list = {}
	for _, name in { "Training", "Props" } do
		local folder = root:FindFirstChild(name)
		if folder then
			for _, m in folder:GetChildren() do
				table.insert(list, m)
			end
		end
	end
	for _, m in list do
		local base = m:GetAttribute("Ground")
		if m:IsA("Model") and typeof(base) == "number" then
			local p = m:GetPivot().Position
			local hit = workspace:Raycast(Vector3.new(p.X, base + 8, p.Z), Vector3.new(0, -16, 0), params)
			if hit and math.abs(hit.Position.Y - base) > 0.2 and math.abs(hit.Position.Y - base) < 4 then
				local dy = hit.Position.Y - base
				m:PivotTo(m:GetPivot() + UP * dy)
				m:SetAttribute("Ground", base + dy)
				local b = m:GetAttribute("Base")
				if typeof(b) == "number" then
					m:SetAttribute("Base", b + dy)
				end
				moved += 1
			end
		end
	end
	-- only the town and the ground count: an NPC already standing on the post must not lift it
	local solid = RaycastParams.new()
	solid.FilterType = Enum.RaycastFilterType.Include
	solid.FilterDescendantsInstances = { workspace.Terrain, root }
	for _, post in ForgeTraining.posts do
		local hit = workspace:Raycast(post.Position + UP * 6, -UP * 14, solid)
		if hit then
			post.CFrame = post.CFrame.Rotation + hit.Position + UP * 0.5
			post:SetAttribute("GroundY", hit.Position.Y)
		end
	end
	return moved
end

function ForgeTraining.begin(a: any)
	api = a
	root = a.root
	ForgeTraining.posts = {}
end

ForgeTraining.posts = {} :: { Part }

return ForgeTraining
