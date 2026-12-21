--!strict
-- Forge watchtowers. Every FTower model in ForgeVibe (DwarfKit: a Slate box foot and shaft with painted course lines,
-- a slab parapet and wedge roof) is rebuilt from the art/forge_tower.py meshes: a block foot with an iron-strapped door,
-- an ashlar shaft with long-and-short quoins, bronze bands and framed glowing slit windows, and a crown of stepped
-- corbels, a crenellated parapet and a hipped pavilion roof over a brazier. The foot keeps its height and takes the
-- old width, the shaft takes the old width and reaches the old shaft top, the crown sits on it scaled with the width.
-- The old Floor footing stays under the foot.
-- The models are kept once in ServerStorage.HomelandOld.ForgeTowersV1; the old size is stored on each model
-- (attributes TowerWidth, TowerTop, TowerPivot) so a rerun rebuilds the meshes.
-- Run from Studio: require(game.ServerScriptService.Server.Map.ForgeTower).build()
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local ForgeTower = {}

ForgeTower.KIT = 126746909970095
ForgeTower.TEX = {
	TowerBase = 127854825116648,
	TowerShaft = 126524410564828,
	TowerCrown = 76737822042296,
}
-- Blender bounding-box centre (x, y, z) of each mesh, from art/out/forge_tower/meta.json
ForgeTower.CENTRES = {
	TowerBase = { 0, -0.3061, 5.7061 },
	TowerShaft = { -0.0007, -0.0003, 42.3 },
	TowerShaftMetal = { 0, 0, 42.225 },
	TowerWindows = { 0, 0, 43.475 },
	TowerCrown = { -0.0032, 0.0013, 76.1448 },
	TowerCrownMetal = { 0, 0, 77.9 },
	TowerFire = { 0, 0, 74.05 },
} :: { [string]: { number } }
local GROUP = {
	TowerBase = "foot",
	TowerShaft = "shaft",
	TowerShaftMetal = "shaft",
	TowerWindows = "shaft",
	TowerCrown = "crown",
	TowerCrownMetal = "crown",
	TowerFire = "crown",
}
local WALL_W = 20.4 -- foot wall width of the mesh
local SHAFT_FOOT = 14.6 -- shaft foot: below it nothing is stretched
local SHAFT_TOP = 70 -- shaft top of the mesh, where the crown starts
local GLOW = Color3.fromRGB(255, 138, 48)
local BRONZE = Color3.fromRGB(122, 82, 50)

local function kit(): { [string]: MeshPart }
	local cached = ServerStorage:FindFirstChild("ForgeTowerKit")
	if not cached then
		local model = InsertService:LoadAsset(ForgeTower.KIT)
		model.Name = "ForgeTowerKit"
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

local function measure(model: Model): (number?, number?)
	local w, t = model:GetAttribute("TowerWidth"), model:GetAttribute("TowerTop")
	if typeof(w) == "number" and typeof(t) == "number" then
		return w, t
	end
	local wall, shaft = model:FindFirstChild("Wall", true), model:FindFirstChild("Shaft", true)
	if not (wall and wall:IsA("BasePart") and shaft and shaft:IsA("BasePart")) then
		return nil, nil
	end
	local top = model:GetPivot():PointToObjectSpace(shaft.Position).Y + shaft.Size.Y / 2
	model:SetAttribute("TowerWidth", wall.Size.X)
	model:SetAttribute("TowerTop", top)
	return wall.Size.X, top
end

function ForgeTower.build(opts: { root: Instance? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local src = kit()
	local holder = ServerStorage:FindFirstChild("HomelandOld") or Instance.new("Folder")
	if not holder.Parent then
		holder.Name = "HomelandOld"
		holder.Parent = ServerStorage
	end
	local backup = holder:FindFirstChild("ForgeTowersV1")
	local fresh = backup == nil
	if not backup then
		backup = Instance.new("Folder")
		backup.Name = "ForgeTowersV1"
		backup.Parent = holder
	end
	local res = { towers = 0, skipped = 0, partsBefore = 0, partsAfter = 0 }
	for _, model in (root :: Instance):GetDescendants() do
		if not (model.Name == "FTower" and model:IsA("Model")) then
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
		local pv = model:GetAttribute("TowerPivot")
		if typeof(pv) ~= "CFrame" then
			pv = model:GetPivot()
			model:SetAttribute("TowerPivot", pv)
		end
		local sw = w / WALL_W
		local sy = (top - SHAFT_FOOT) / (SHAFT_TOP - SHAFT_FOOT)
		for _, d in model:GetDescendants() do
			-- the Floor footing stays: on slopes and ledges it reaches far below the foot
			if d:IsA("BasePart") and d.Name ~= "Floor" then
				res.partsBefore += 1
				d:Destroy()
			end
		end
		local old = model:FindFirstChild("TowerMesh")
		if old then
			old:Destroy()
		end
		local folder = Instance.new("Folder")
		folder.Name = "TowerMesh"
		for name, c in ForgeTower.CENTRES do
			local s = src[name]
			if not s then
				continue
			end
			local p = s:Clone()
			local g = GROUP[name]
			local ky, y, kw = 1, c[3], sw
			if g == "shaft" then
				ky, y = sy, SHAFT_FOOT + (c[3] - SHAFT_FOOT) * sy
			elseif g == "crown" then
				ky, y = sw, top + (c[3] - SHAFT_TOP) * sw
			end
			p.Size = Vector3.new(s.Size.X * kw, s.Size.Y * ky, s.Size.Z * kw)
			p.CFrame = pv * CFrame.new(-c[1] * kw, y, c[2] * kw)
			p.Anchored = true
			p.CanTouch = false
			local tex = ForgeTower.TEX[name]
			if tex then
				p.TextureID = "rbxassetid://" .. tex
				p.Material = Enum.Material.Basalt
				p.Color = Color3.new(1, 1, 1)
				p.CanCollide = true
				p.CanQuery = true
				p.CollisionFidelity = if g == "crown" then Enum.CollisionFidelity.PreciseConvexDecomposition else Enum.CollisionFidelity.Box
			elseif name == "TowerWindows" or name == "TowerFire" then
				p.TextureID = ""
				p.Material = Enum.Material.Neon
				p.Color = GLOW
				p.CanCollide = false
				p.CanQuery = false
				p.CastShadow = false
			else
				p.TextureID = ""
				p.Material = Enum.Material.Metal
				p.Color = BRONZE
				p.CanCollide = false
				p.CanQuery = false
			end
			p.Parent = folder
			res.partsAfter += 1
		end
		folder.Parent = model
		model.PrimaryPart = nil
		model.WorldPivot = pv
		res.towers += 1
	end
	return res
end

-- The FBellTower models are walk-in halls (door, benches, seats, lamps, NPC spots) under a tall shaft and crown. Their
-- ground floor stays; above the ceiling the Slate shaft, painted lines, parapet and wedge roof give way to the same
-- shaft, windows and crown meshes, at the old shaft width and top. The door decor on the shaft face (pediment, rune,
-- sword) stays. Originals in ServerStorage.HomelandOld.ForgeBellTowersV1.
local BELL_UPPER = {
	Band = true, Brazier = true, BrazierGlow = true, Coping = true, Corbel = true, Fascia = true, HipRib = true,
	Merlon = true, Parapet = true, Quoin = true, Roof = true, RoofHatch = true, RoofPost = true, RoofVent = true,
	Shaft = true, Window = true, WindowBar = true, WindowFrame = true,
}
local SHAFT_W = 18.3 -- shaft width of the mesh
local BELL_CEILING = 15.6 -- parts centred above this (pivot space) belong to the upper tower

function ForgeTower.bellTowers(opts: { root: Instance? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local src = kit()
	local holder = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local backup = holder:FindFirstChild("ForgeBellTowersV1")
	local fresh = backup == nil
	if not backup then
		backup = Instance.new("Folder")
		backup.Name = "ForgeBellTowersV1"
		backup.Parent = holder
	end
	local res = { towers = 0, skipped = 0, removed = 0, added = 0 }
	for _, model in (root :: Instance):GetDescendants() do
		if not (model.Name == "FBellTower" and model:IsA("Model")) then
			continue
		end
		local pv = model:GetAttribute("TowerPivot")
		local w, top = model:GetAttribute("TowerWidth"), model:GetAttribute("TowerTop")
		if typeof(pv) ~= "CFrame" or typeof(w) ~= "number" or typeof(top) ~= "number" then
			local shaft = model:FindFirstChild("Shaft", true)
			if not (shaft and shaft:IsA("BasePart")) then
				res.skipped += 1
				continue
			end
			pv = model:GetPivot()
			w = shaft.Size.X
			top = (pv :: CFrame):PointToObjectSpace(shaft.Position).Y + shaft.Size.Y / 2
			model:SetAttribute("TowerPivot", pv)
			model:SetAttribute("TowerWidth", w)
			model:SetAttribute("TowerTop", top)
		end
		if fresh then
			model:Clone().Parent = backup
		end
		local cf = pv :: CFrame
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") and BELL_UPPER[d.Name] and cf:PointToObjectSpace(d.Position).Y > BELL_CEILING then
				d:Destroy()
				res.removed += 1
			end
		end
		local old = model:FindFirstChild("TowerMesh")
		if old then
			old:Destroy()
		end
		local sw = (w :: number) / SHAFT_W
		local sy = ((top :: number) - SHAFT_FOOT) / (SHAFT_TOP - SHAFT_FOOT)
		local folder = Instance.new("Folder")
		folder.Name = "TowerMesh"
		for name, c in ForgeTower.CENTRES do
			local g = GROUP[name]
			local s = src[name]
			if g == "foot" or not s then
				continue
			end
			local p = s:Clone()
			local ky, y = sy, SHAFT_FOOT + (c[3] - SHAFT_FOOT) * sy
			if g == "crown" then
				ky, y = sw, (top :: number) + (c[3] - SHAFT_TOP) * sw
			end
			p.Size = Vector3.new(s.Size.X * sw, s.Size.Y * ky, s.Size.Z * sw)
			p.CFrame = cf * CFrame.new(-c[1] * sw, y, c[2] * sw)
			p.Anchored = true
			p.CanTouch = false
			local tex = ForgeTower.TEX[name]
			if tex then
				p.TextureID = "rbxassetid://" .. tex
				p.Material = Enum.Material.Basalt
				p.Color = Color3.new(1, 1, 1)
				p.CanCollide = true
				p.CanQuery = true
				p.CollisionFidelity = if g == "crown" then Enum.CollisionFidelity.PreciseConvexDecomposition else Enum.CollisionFidelity.Box
			elseif name == "TowerWindows" or name == "TowerFire" then
				p.TextureID = ""
				p.Material = Enum.Material.Neon
				p.Color = GLOW
				p.CanCollide = false
				p.CanQuery = false
				p.CastShadow = false
			else
				p.TextureID = ""
				p.Material = Enum.Material.Metal
				p.Color = BRONZE
				p.CanCollide = false
				p.CanQuery = false
			end
			p.Parent = folder
			res.added += 1
		end
		folder.Parent = model
		res.towers += 1
	end
	return res
end

-- The FGate flanking towers are 19-stud Slate boxes with painted course lines and slits. Their bodies become the
-- watchtower shaft, bands and slit windows, stretched over the old box from its buried foot to its top; the batters, crown,
-- braziers and the sword panels on their faces stay. The two corner towers of the FHall get the same. Originals in
-- ServerStorage.HomelandOld.ForgeGateV1 and ForgeHallV1; each new shaft keeps the old box frame as attributes on its
-- model (GateTower1, GateTower2) for reruns.
function ForgeTower.gate(opts: { root: Instance? }?): { [string]: any }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local src = kit()
	local holder = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local res = { gates = 0, towers = 0, removed = 0 }
	for _, gate in (root :: Instance):GetDescendants() do
		if not ((gate.Name == "FGate" or gate.Name == "FHall") and gate:IsA("Model")) then
			continue
		end
		local keep = if gate.Name == "FGate" then "ForgeGateV1" else "ForgeHallV1"
		if not holder:FindFirstChild(keep) then
			local copy = gate:Clone()
			copy.Name = keep
			copy.Parent = holder
		end
		local boxes: { { cf: CFrame, size: Vector3 } } = {}
		for _, d in gate:GetDescendants() do
			if d.Name == "Tower" and d:IsA("BasePart") then
				table.insert(boxes, { cf = d.CFrame, size = d.Size })
				gate:SetAttribute("GateTower" .. #boxes, d.CFrame)
				gate:SetAttribute("GateTowerSize" .. #boxes, d.Size)
				d:Destroy()
				res.removed += 1
			end
		end
		if #boxes == 0 then
			for k = 1, 2 do
				local cf, size = gate:GetAttribute("GateTower" .. k), gate:GetAttribute("GateTowerSize" .. k)
				if typeof(cf) == "CFrame" and typeof(size) == "Vector3" then
					table.insert(boxes, { cf = cf, size = size })
				end
			end
		end
		for _, b in boxes do
			for _, d in gate:GetDescendants() do
				if (d.Name == "Course" or d.Name == "Slit" or d.Name == "Band") and d:IsA("BasePart") then
					local l = b.cf:PointToObjectSpace(d.Position)
					if math.abs(l.X) < b.size.X / 2 + 0.5 and math.abs(l.Z) < b.size.Z / 2 + 0.5 then
						d:Destroy()
						res.removed += 1
					end
				end
			end
		end
		local old = gate:FindFirstChild("TowerMesh")
		if old then
			old:Destroy()
		end
		local folder = Instance.new("Folder")
		folder.Name = "TowerMesh"
		for _, b in boxes do
			local sw = (b.size.X / 2) / 9.29 -- quoin faces on the old box faces
			local foot = -b.size.Y / 2
			local k = b.size.Y / (SHAFT_TOP - SHAFT_FOOT)
			for _, name in { "TowerShaft", "TowerShaftMetal", "TowerWindows" } do
				local c = ForgeTower.CENTRES[name]
				local s = src[name]
				if not s then
					continue
				end
				local p = s:Clone()
				p.Size = Vector3.new(s.Size.X * sw, s.Size.Y * k, s.Size.Z * sw)
				p.CFrame = b.cf * CFrame.new(-c[1] * sw, foot + (c[3] - SHAFT_FOOT) * k, c[2] * sw)
				p.Anchored = true
				p.CanTouch = false
				if name == "TowerShaft" then
					p.TextureID = "rbxassetid://" .. ForgeTower.TEX.TowerShaft
					p.Material = Enum.Material.Basalt
					p.Color = Color3.new(1, 1, 1)
					p.CanCollide = true
					p.CanQuery = true
					p.CollisionFidelity = Enum.CollisionFidelity.Box
				elseif name == "TowerWindows" then
					p.TextureID = ""
					p.Material = Enum.Material.Neon
					p.Color = GLOW
					p.CanCollide = false
					p.CanQuery = false
					p.CastShadow = false
				else
					p.TextureID = ""
					p.Material = Enum.Material.Metal
					p.Color = BRONZE
					p.CanCollide = false
					p.CanQuery = false
				end
				p.Parent = folder
			end
			res.towers += 1
		end
		folder.Parent = gate
		res.gates += 1
	end
	return res
end

return ForgeTower
