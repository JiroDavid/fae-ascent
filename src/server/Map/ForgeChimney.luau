--!strict
-- Forge foundry chimneys. Every FChimney model in ForgeVibe (landmarks and block chimneys, built by DwarfKit from a
-- Slate box house, a Slate column, metal rings and bars) is rebuilt from the art/forge_chimney.py meshes: a block
-- furnace house with a framed glowing mouth, a tapering ashlar stack with long-and-short quoins, bronze bands and a
-- chevron frieze, a corbelled crown with a glowing flue. The house keeps its height and furnace and takes the old
-- width; the stack takes the old width and reaches the old top. The smoke emitter part ("Chimney") moves to the flue.
-- The models are kept once in ServerStorage.HomelandOld.ForgeChimneysV1; the old size is stored on each model
-- (attributes ChimneyWidth, ChimneyTop, ChimneyPivot) so a rerun rebuilds the meshes.
-- Run from Studio: require(game.ServerScriptService.Server.Map.ForgeChimney).build()
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local ForgeChimney = {}

ForgeChimney.KIT = 120896771876302
ForgeChimney.TEX = {
	ChimneyBase = 91122684050193,
	ChimneyStack = 98809512841392,
	ChimneyMetal = 91691459884323,
}
-- Blender bounding-box centre (x, y, z) of each mesh, from art/out/forge_chimney/meta.json
ForgeChimney.CENTRES = {
	ChimneyBase = { 0, 0, 2.9087 },
	ChimneyStack = { -0.0075, 0.0015, 58.1979 },
	ChimneyMetal = { 0, 0, 73.7 },
	ChimneyMouth = { 0, -9.975, 3.45 },
	ChimneyFlue = { 0, 0, 106.6 },
} :: { [string]: { number } }
local HOUSE = { ChimneyBase = true, ChimneyMouth = true } -- scaled in width only
local WALL_W = 20.4 -- house wall width of the mesh
local PLINTH = 8.5 -- stack foot: below it nothing is stretched
local TOP = 108.35 -- flue top of the mesh
local GLOW = Color3.fromRGB(255, 122, 42)

local function kit(): { [string]: MeshPart }
	local cached = ServerStorage:FindFirstChild("ForgeChimneyKit")
	if not cached then
		local model = InsertService:LoadAsset(ForgeChimney.KIT)
		model.Name = "ForgeChimneyKit"
		model.Parent = ServerStorage
		cached = model
	end
	local out = {}
	for _, d in (cached :: Instance):GetDescendants() do
		if d:IsA("MeshPart") then
			out[d.Name] = d
		end
	end
	return out
end

-- chimneys whose flue stood too close under the leaning caldera wall are capped lower: pivot (x, z) and the new top.
-- The big caldera chimney's 109-stud stack left 39 studs under the overhang; at 79 (its neighbour's height) it has ~68.
ForgeChimney.LOWER = {
	{ at = Vector2.new(2446.28, -5083.3), top = 79, why = "caldera chimney under the crater wall overhang" },
}

local function capped(model: Model, top: number): number
	local p = model:GetPivot().Position
	for _, rule in ForgeChimney.LOWER do
		if (Vector2.new(p.X, p.Z) - rule.at).Magnitude < 2 and top > rule.top then
			model:SetAttribute("ChimneyTop", rule.top)
			return rule.top
		end
	end
	return top
end

local function measure(model: Model): (number?, number?)
	local w, t = model:GetAttribute("ChimneyWidth"), model:GetAttribute("ChimneyTop")
	if typeof(w) == "number" and typeof(t) == "number" then
		return w, capped(model, t)
	end
	local wall = model:FindFirstChild("Wall", true)
	if not (wall and wall:IsA("BasePart")) then
		return nil, nil
	end
	local pv = model:GetPivot()
	local cf, size = model:GetBoundingBox()
	local top = pv:PointToObjectSpace(cf.Position).Y + size.Y / 2
	model:SetAttribute("ChimneyWidth", wall.Size.X)
	model:SetAttribute("ChimneyTop", top)
	return wall.Size.X, capped(model, top)
end

function ForgeChimney.build(opts: { root: Instance? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local src = kit()
	local holder = ServerStorage:FindFirstChild("HomelandOld") or Instance.new("Folder")
	if not holder.Parent then
		holder.Name = "HomelandOld"
		holder.Parent = ServerStorage
	end
	local backup = holder:FindFirstChild("ForgeChimneysV1")
	local fresh = backup == nil
	if not backup then
		backup = Instance.new("Folder")
		backup.Name = "ForgeChimneysV1"
		backup.Parent = holder
	end
	local res = { chimneys = 0, skipped = 0, partsBefore = 0, partsAfter = 0 }
	for _, model in (root :: Instance):GetDescendants() do
		if not (model.Name == "FChimney" and model:IsA("Model")) then
			continue
		end
		local w, top = measure(model)
		if not (w and top) then
			res.skipped += 1
			continue
		end
		if fresh then
			model:Clone().Parent = backup
		end
		local pv = model:GetAttribute("ChimneyPivot")
		if typeof(pv) ~= "CFrame" then
			pv = model:GetPivot()
			model:SetAttribute("ChimneyPivot", pv)
		end
		local sw = w / WALL_W
		local sy = (top - PLINTH) / (TOP - PLINTH)
		local smoke: BasePart? = nil
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				res.partsBefore += 1
				if d.Name == "Chimney" then
					smoke = d
				else
					d:Destroy()
				end
			end
		end
		local old = model:FindFirstChild("ChimneyMesh")
		if old then
			old:Destroy()
		end
		local folder = Instance.new("Folder")
		folder.Name = "ChimneyMesh"
		for name, c in ForgeChimney.CENTRES do
			local s = src[name]
			if not s then
				continue
			end
			local p = s:Clone()
			local ky = if HOUSE[name] then 1 else sy
			local y = if HOUSE[name] then c[3] else PLINTH + (c[3] - PLINTH) * sy
			p.Size = Vector3.new(s.Size.X * sw, s.Size.Y * ky, s.Size.Z * sw)
			p.CFrame = pv * CFrame.new(-c[1] * sw, y, c[2] * sw)
			p.Anchored = true
			p.CanTouch = false
			local tex = ForgeChimney.TEX[name]
			if tex then
				p.TextureID = "rbxassetid://" .. tex
				p.Material = if name == "ChimneyMetal" then Enum.Material.Metal else Enum.Material.Basalt
				p.Color = Color3.new(1, 1, 1)
				local solid = name ~= "ChimneyMetal"
				p.CanCollide = solid
				p.CanQuery = solid
				p.CollisionFidelity = Enum.CollisionFidelity.Box
			else
				p.TextureID = ""
				p.Material = Enum.Material.Neon
				p.Color = GLOW
				p.CanCollide = false
				p.CanQuery = false
				p.CastShadow = false
			end
			p.Parent = folder
			res.partsAfter += 1
		end
		folder.Parent = model
		model.PrimaryPart = nil
		model.WorldPivot = pv
		if smoke then
			smoke.CFrame = pv * CFrame.new(0, PLINTH + (TOP + 0.6 - PLINTH) * sy, 0)
			res.partsAfter += 1
		end
		res.chimneys += 1
	end
	return res
end

-- The FFoundry walk-in halls carry a 6-stud Slate flue on the roof with metal rings and a cap. It becomes the chimney
-- stack, bands and flue glow at that width, from the old flue foot to its rim; the hall itself stays. Originals in
-- ServerStorage.HomelandOld.ForgeFoundryStacksV1; the flue frame is kept as attributes (StackFoot, StackWidth,
-- StackTop) for reruns.
local STACK_W = 12.7 -- stack width of the mesh at its foot
local STACK_PARTS = { Stack = true, StackRing = true, StackCap = true, StackRim = true }
-- flues whose roof spot stands under the leaning caldera wall move to an open part of the same roof: the hall pivot
-- they belong to, and the new foot in that pivot's space
ForgeChimney.STACK_MOVES = {
	{ hall = Vector3.new(2434.291, 257.5, -5020.499), foot = Vector3.new(-6, 17.5, -20) },
} :: { { hall: Vector3, foot: Vector3 } }

function ForgeChimney.foundryStacks(opts: { root: Instance? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local src = kit()
	local holder = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local backup = holder:FindFirstChild("ForgeFoundryStacksV1")
	local fresh = backup == nil
	if not backup then
		backup = Instance.new("Folder")
		backup.Name = "ForgeFoundryStacksV1"
		backup.Parent = holder
	end
	local res = { stacks = 0, removed = 0 }
	for _, model in (root :: Instance):GetDescendants() do
		if not (model.Name == "FFoundry" and model:IsA("Model")) then
			continue
		end
		local foot, w, top = model:GetAttribute("StackFoot"), model:GetAttribute("StackWidth"), model:GetAttribute("StackTop")
		if typeof(foot) ~= "CFrame" or typeof(w) ~= "number" or typeof(top) ~= "number" then
			local stack, rim = nil, nil
			for _, d in model:GetDescendants() do
				if d.Name == "Stack" and d:IsA("BasePart") and d.Material == Enum.Material.Slate then
					stack = d
				elseif d.Name == "StackRim" and d:IsA("BasePart") then
					rim = d
				end
			end
			if not stack then
				continue
			end
			-- the flue part lies along its X axis; stand a frame upright at its foot, turned like the hall
			local h = math.max(stack.Size.X, stack.Size.Y, stack.Size.Z)
			local look = model:GetPivot().LookVector
			local at = stack.Position - Vector3.new(0, h / 2, 0)
			foot = CFrame.lookAlong(at, Vector3.new(look.X, 0, look.Z))
			w = math.min(stack.Size.X, stack.Size.Y, stack.Size.Z)
			top = if rim then (rim :: BasePart).Position.Y + 0.5 - at.Y else h
			model:SetAttribute("StackFoot", foot)
			model:SetAttribute("StackWidth", w)
			model:SetAttribute("StackTop", top)
		end
		if fresh then
			model:Clone().Parent = backup
		end
		local hallPv = model:GetPivot()
		for _, mv in ForgeChimney.STACK_MOVES do
			if (hallPv.Position - mv.hall).Magnitude < 2 then
				foot = CFrame.new(hallPv:PointToWorldSpace(mv.foot)) * (foot :: CFrame).Rotation
				model:SetAttribute("StackFoot", foot)
			end
		end
		local smoke: BasePart? = nil
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") and STACK_PARTS[d.Name] then
				d:Destroy()
				res.removed += 1
			elseif d.Name == "Chimney" and d:IsA("BasePart") then
				smoke = d
			end
		end
		local old = model:FindFirstChild("StackMesh")
		if old then
			old:Destroy()
		end
		local cf = foot :: CFrame
		-- one scale for width and height: the old 6 x 28 flue scaled each way squashed the courses and quoins to
		-- under 60% of their height, so the stack is a little narrower and stands a few studs above the old rim
		local k = math.sqrt((w :: number) / STACK_W * (top :: number) / (TOP - PLINTH))
		local sw, sy = k, k
		local folder = Instance.new("Folder")
		folder.Name = "StackMesh"
		for _, name in { "ChimneyStack", "ChimneyMetal", "ChimneyFlue" } do
			local c = ForgeChimney.CENTRES[name]
			local s = src[name]
			if not s then
				continue
			end
			local p = s:Clone()
			p.Size = Vector3.new(s.Size.X * sw, s.Size.Y * sy, s.Size.Z * sw)
			p.CFrame = cf * CFrame.new(-c[1] * sw, (c[3] - PLINTH) * sy, c[2] * sw)
			p.Anchored = true
			p.CanTouch = false
			local tex = ForgeChimney.TEX[name]
			if tex then
				p.TextureID = "rbxassetid://" .. tex
				p.Material = if name == "ChimneyMetal" then Enum.Material.Metal else Enum.Material.Basalt
				p.Color = Color3.new(1, 1, 1)
				local solid = name == "ChimneyStack"
				p.CanCollide = solid
				p.CanQuery = solid
				p.CollisionFidelity = Enum.CollisionFidelity.Box
			else
				p.TextureID = ""
				p.Material = Enum.Material.Neon
				p.Color = GLOW
				p.CanCollide = false
				p.CanQuery = false
				p.CastShadow = false
			end
			p.Parent = folder
		end
		folder.Parent = model
		if smoke then
			smoke.CFrame = cf * CFrame.new(0, (TOP + 0.6 - PLINTH) * sy, 0)
		end
		res.stacks += 1
	end
	return res
end

return ForgeChimney
