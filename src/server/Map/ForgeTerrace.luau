--!strict
-- Forge terrace wall facings. The FWall retaining walls (ForgeVibe.Walls) stretch one 5-stud ashlar mesh (StoneDark)
-- up to 46 studs tall, so their blocks turn into long plain smears. This replaces that mesh with stacked facing panels
-- from art/forge_terrace_kit.py (basalt blocks with ember mortar seams) at their real proportions, only above the
-- ground in front. The coping (Stone) and the invisible Colliders stay, so collision is unchanged.
-- The walls are kept once in ServerStorage.HomelandOld.ForgeWallsV1; the StoneDark frame is stored on each wall
-- (attributes FacingCF, FacingSize) so a rerun rebuilds the panels.
-- Run from Studio: require(game.ServerScriptService.Server.Map.ForgeTerrace).build()
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local ForgeTerrace = {}

ForgeTerrace.KIT = 75327095670428
ForgeTerrace.TEX = {
	TerraceFaceA = 116452677031707,
	TerraceFaceB = 101116218486433,
	TerraceFaceC = 89571850064768,
}
-- Blender bounding-box centre (x, y, z) and height of each panel; pivot at the bottom centre, front plane y = -1.7
ForgeTerrace.PANELS = {
	TerraceFaceA = { c = { 0, -0.1037, 3 }, h = 6 },
	TerraceFaceB = { c = { 0, -0.1288, 3 }, h = 6 },
	TerraceFaceC = { c = { 0, -0.1163, 6 }, h = 12 },
}
local WIDTH = 10.4
local FRONT = 1.7 -- panel front plane in front of its origin

local kit: { [string]: MeshPart } = {}

local function loadKit()
	local cached = ServerStorage:FindFirstChild("ForgeTerraceKit")
	if not cached then
		local model = InsertService:LoadAsset(ForgeTerrace.KIT)
		model.Name = "ForgeTerraceKit"
		model.Parent = ServerStorage
		cached = model
	end
	for _, d in (cached :: Instance):GetDescendants() do
		if d:IsA("MeshPart") then
			kit[d.Name] = d
			local tex = ForgeTerrace.TEX[d.Name]
			if tex then
				d.TextureID = "rbxassetid://" .. tex
			end
			d.Anchored = true
			d.Material = Enum.Material.Basalt
			d.Color = Color3.new(1, 1, 1)
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.CastShadow = true
		end
	end
end

local terrainOnly = RaycastParams.new()
terrainOnly.FilterType = Enum.RaycastFilterType.Include
terrainOnly.FilterDescendantsInstances = { workspace.Terrain }

local function ground(p: Vector3): number?
	local hit = workspace:Raycast(p + Vector3.new(0, 60, 0), Vector3.new(0, -160, 0), terrainOnly)
	return hit and hit.Position.Y
end

local made = { walls = 0, panels = 0, kept = 0, byType = {} :: { [string]: number } }

local function face(wall: Model, rng: Random)
	local old = wall:FindFirstChild("Facing")
	if old then
		old:Destroy()
	end
	local sd = wall:FindFirstChild("StoneDark", true)
	if sd and sd:IsA("BasePart") then
		wall:SetAttribute("FacingCF", sd.CFrame)
		wall:SetAttribute("FacingSize", sd.Size)
	end
	local cf = wall:GetAttribute("FacingCF")
	local size = wall:GetAttribute("FacingSize")
	if typeof(cf) ~= "CFrame" or typeof(size) ~= "Vector3" then
		return
	end
	local look = wall:GetPivot().LookVector
	local rot = CFrame.lookAlong(Vector3.zero, look)
	local top = cf.Position.Y + size.Y / 2
	local bottom = cf.Position.Y - size.Y / 2
	-- lowest ground in front, at the foot and 4 studs out, across the wall's width
	local front = math.huge
	for _, o in { -4, 0, 4 } do
		for _, d in { size.Z / 2 + 0.6, 4 } do
			local y = ground(cf.Position + look * d + cf.RightVector * o)
			if y then
				front = math.min(front, y)
			end
		end
	end
	-- down to the ground even where the old slab stopped short of it (it hung in the air there)
	local lo = if front == math.huge then bottom else math.max(bottom - 14, front - 0.8)
	local h = top - lo
	if h < 1 then
		made.kept += 1
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "Facing"
	local sx = (size.X + 0.1) / WIDTH
	-- origin of the panels: front plane on the old slab's front face
	local base = cf.Position + look * (size.Z / 2 - FRONT)
	local n = math.max(1, math.floor(h / 6 + 0.5))
	local u = h / n
	local z = lo
	local i = 0
	local last = ""
	while i < n do
		local name
		local units = 1
		if n - i >= 2 and rng:NextNumber() < 0.45 then
			name, units = "TerraceFaceC", 2
		else
			name = if rng:NextNumber() < 0.5 then "TerraceFaceA" else "TerraceFaceB"
			if name == last then
				name = if name == "TerraceFaceA" then "TerraceFaceB" else "TerraceFaceA"
			end
		end
		local spec = ForgeTerrace.PANELS[name]
		local src = kit[name]
		if src then
			local k = u * units / spec.h
			local p = src:Clone()
			p.Size = Vector3.new(src.Size.X * sx, src.Size.Y * k, src.Size.Z)
			local origin = Vector3.new(base.X, z, base.Z)
			p.CFrame = CFrame.new(origin) * rot * CFrame.new(-spec.c[1] * sx, spec.c[3] * k, spec.c[2])
			p.Parent = folder
			made.panels += 1
			made.byType[name] = (made.byType[name] or 0) + 1
		end
		z += u * units
		i += units
		last = name
	end
	folder.Parent = wall
	if sd then
		sd:Destroy()
	end
	made.walls += 1
end

function ForgeTerrace.build(opts: { root: Instance? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local walls = root:FindFirstChild("Walls")
	assert(walls, "ForgeVibe.Walls missing")
	made = { walls = 0, panels = 0, kept = 0, byType = {} }
	loadKit()
	local holder = ServerStorage:FindFirstChild("HomelandOld") or Instance.new("Folder")
	if not holder.Parent then
		holder.Name = "HomelandOld"
		holder.Parent = ServerStorage
	end
	if not holder:FindFirstChild("ForgeWallsV1") then
		local copy = (walls :: Instance):Clone()
		copy.Name = "ForgeWallsV1"
		copy.Parent = holder
	end
	local rng = Random.new(91)
	local count = 0
	for _, m in (walls :: Instance):GetChildren() do
		if m.Name == "FWall" and m:IsA("Model") then
			face(m, rng)
			count += 1
			if count % 100 == 0 then
				task.wait()
			end
		end
	end
	return { walls = made.walls, kept = made.kept, panels = made.panels, byType = made.byType }
end

-- the cut retaining walls and revetments of ForgeVibe.Carve are plain Slate boxes: face their open side with the same
-- panels, tiled across the width, front 0.3 proud of the box so the ember seams sit in front of it. The boxes stay as
-- they are (collision and the top surface); the panels go in a "CarveFacing" folder in the box's parent model.
local CARVE = { RetainingWall = true, TerraceWall = true, Revetment = true }
local PROUD = 0.3

function ForgeTerrace.carve(opts: { root: Instance? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local carve = (root :: Instance):FindFirstChild("Carve")
	assert(carve, "ForgeVibe.Carve missing")
	loadKit()
	local res = { boxes = 0, panels = 0, skipped = 0, buried = 0, byType = {} :: { [string]: number } }
	local rng = Random.new(77)
	for _, old in carve:GetDescendants() do
		if old.Name == "CarveFacing" then
			old:Destroy()
		end
	end
	for _, box in carve:GetDescendants() do
		if not (box:IsA("Part") and CARVE[box.Name]) then
			continue
		end
		local cf, size = box.CFrame, box.Size
		-- the thin horizontal axis is the wall's depth; the open face is on the side with the lower ground
		local across = if size.Z <= size.X then cf.LookVector else cf.RightVector
		local depth = if size.Z <= size.X then size.Z else size.X
		local width = if size.Z <= size.X then size.X else size.Z
		local up = cf.UpVector
		local function low(dir: Vector3): number
			local y = ground(cf.Position + dir * (depth / 2 + 3))
			return y or math.huge
		end
		local f = if low(across) <= low(-across) then across else -across
		if math.abs(f.Y) > 0.5 then
			res.skipped += 1
			continue
		end
		local right = f:Cross(up)
		local rot = CFrame.fromMatrix(Vector3.zero, right, up)
		-- reach down to the lowest ground in front where the box stops short of it
		local frontY = math.huge
		for _, o in { -width / 3, 0, width / 3 } do
			for _, d in { depth / 2 + 0.6, 4 } do
				frontY = math.min(frontY, ground(cf.Position + f * d + right * o) or math.huge)
			end
		end
		local ext = if frontY == math.huge then 0 else math.clamp(cf.Position.Y - size.Y / 2 - (frontY - 0.8), 0, 14)
		local h = size.Y + ext
		local cols = math.max(1, math.floor(width / 10.4 + 0.5))
		local pw = width / cols
		local sx = (pw + 0.08) / WIDTH
		local n = math.max(1, math.floor(h / 6 + 0.5))
		local u = h / n
		local folder = Instance.new("Folder")
		folder.Name = "CarveFacing"
		local face0 = cf.Position + f * (depth / 2 + PROUD - FRONT) - up * (size.Y / 2 + ext)
		for c = 1, cols do
			local along = (c - 0.5) * pw - width / 2
			local i, z, last = 0, 0, ""
			while i < n do
				local name, units = "", 1
				if n - i >= 2 and rng:NextNumber() < 0.45 then
					name, units = "TerraceFaceC", 2
				else
					name = if rng:NextNumber() < 0.5 then "TerraceFaceA" else "TerraceFaceB"
					if name == last then
						name = if name == "TerraceFaceA" then "TerraceFaceB" else "TerraceFaceA"
					end
				end
				local spec = ForgeTerrace.PANELS[name]
				local src = kit[name]
				if src then
					local k = u * units / spec.h
					local p = src:Clone()
					p.Size = Vector3.new(src.Size.X * sx, src.Size.Y * k, src.Size.Z)
					local origin = face0 + right * along + up * z
					p.CFrame = CFrame.new(origin) * rot * CFrame.new(-spec.c[1] * sx, spec.c[3] * k, spec.c[2])
					-- a panel wholly under the ground in front is never seen
					local top = p.Position.Y + p.Size.Y / 2
					local seen = false
					for _, o in { -0.4, 0, 0.4 } do
						local y = ground(p.Position + f * (p.Size.Z / 2 + 0.8) + right * (o * p.Size.X))
						if not y or y < top - 0.3 then
							seen = true
						end
					end
					if not seen then
						p:Destroy()
						res.buried += 1
						z += u * units
						i += units
						last = name
						continue
					end
					p.Parent = folder
					res.panels += 1
					res.byType[name] = (res.byType[name] or 0) + 1
				end
				z += u * units
				i += units
				last = name
			end
		end
		folder.Parent = box.Parent
		res.boxes += 1
	end
	return res
end

return ForgeTerrace
