--!nonstrict
-- Studio-only: stamps kit buildings from art/hubkit.py onto terrain, with their collision boxes and a foundation where the ground slopes
local ServerStorage = game:GetService("ServerStorage")

local HubPlace = {}

function HubPlace.new(opts)
	local data = require(script.Parent["HubKit" .. opts.hub:sub(1, 1):upper() .. opts.hub:sub(2)])
	local kit = ServerStorage[opts.hub .. "CityKit"]
	local meshes = {}
	for _, d in kit:GetDescendants() do
		if d:IsA("MeshPart") then
			meshes[(d.Name:gsub("^Hub_%a-_", ""))] = d
		end
	end

	local root = workspace:FindFirstChild(opts.root)
	if root then
		root:Destroy()
	end
	root = Instance.new("Folder")
	root.Name = opts.root
	root.Parent = workspace

	local ground = RaycastParams.new()
	ground.FilterType = Enum.RaycastFilterType.Include
	ground.FilterDescendantsInstances = { workspace.Terrain }

	local self = { root = root, taken = {}, count = 0, skipped = {} }

	-- footprint overlap as rotated rectangles (separating axes)
	local function overlaps(a, b)
		for _, axis in { a.x, a.z, b.x, b.z } do
			local d = math.abs((b.p - a.p):Dot(axis))
			local ra = math.abs(a.x:Dot(axis)) * a.hx + math.abs(a.z:Dot(axis)) * a.hz
			local rb = math.abs(b.x:Dot(axis)) * b.hx + math.abs(b.z:Dot(axis)) * b.hz
			if d > ra + rb then
				return false
			end
		end
		return true
	end

	local function rect(cf, hx, hz)
		return { p = Vector3.new(cf.X, 0, cf.Z), x = cf.RightVector, z = cf.LookVector, hx = hx, hz = hz }
	end

	function self.reserve(cf, hx, hz)
		table.insert(self.taken, rect(cf, hx, hz))
	end

	function self.stamp(name, base, parentName)
		local def = data[name]
		local model = Instance.new("Model")
		model.Name = name
		for _, m in def.meshes do
			local part = meshes[m[1]:gsub("^Hub_%a-_", "")]:Clone()
			part.CFrame = base * CFrame.new(m[2])
			part.Anchored = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			if m[1]:match("_Glow$") then
				part.Material = Enum.Material.Neon
				part.Color = opts.glow
				part.TextureID = ""
				part.CastShadow = false
			end
			part.Parent = model
		end
		for _, c in def.colliders do
			local p = Instance.new("Part")
			p.Name = "Collider"
			p.Anchored = true
			p.Transparency = 1
			p.CastShadow = false
			p.Size = c[2]
			p.CFrame = base * CFrame.new(c[1]) * CFrame.Angles(0, c[3], 0)
			p.Parent = model
		end
		model.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM
		local folder = root:FindFirstChild(parentName or "Buildings")
		if not folder then
			folder = Instance.new("Folder")
			folder.Name = parentName or "Buildings"
			folder.Parent = root
		end
		model.Parent = folder
		self.count += 1
		return model
	end

	-- place with the front toward `face`; returns false if the lot is taken, wet, under rock or too steep
	function self.try(name, pos, face, o)
		o = o or {}
		local def = data[name]
		local flat = Vector3.new(face.X - pos.X, 0, face.Z - pos.Z)
		local cf = CFrame.lookAt(Vector3.new(pos.X, 0, pos.Z), Vector3.new(pos.X, 0, pos.Z) + flat)
		local hx, hz = def.foot.X / 2 + (o.gap or 3), def.foot.Z / 2 + (o.gap or 3)
		local me = rect(cf, hx, hz)
		for _, other in self.taken do
			if overlaps(me, other) then
				return false
			end
		end
		local lo, hi = math.huge, -math.huge
		for _, sx in { -1, 0, 1 } do
			for _, sz in { -1, 0, 1 } do
				local p = cf * Vector3.new(sx * def.foot.X * 0.42, 0, sz * def.foot.Z * 0.42)
				local r = workspace:Raycast(Vector3.new(p.X, o.from or 900, p.Z), Vector3.new(0, -1000, 0), ground)
				if not r or r.Material == Enum.Material.Water or r.Material == Enum.Material.CrackedLava or r.Position.Y < (o.minY or 4) then
					return false
				end
				lo, hi = math.min(lo, r.Position.Y), math.max(hi, r.Position.Y)
			end
		end
		if hi - lo > (o.spread or 10) or hi > (o.maxY or math.huge) then
			return false
		end
		table.insert(self.taken, me)
		local y = hi - 0.4
		local model = self.stamp(name, cf + Vector3.new(0, y, 0), o.folder)
		if hi - lo > 1 then
			local f = Instance.new("Part")
			f.Name = "Foundation"
			f.Anchored = true
			f.Material = opts.foundation or Enum.Material.Slate
			f.Color = opts.foundationColor or Color3.fromRGB(62, 52, 54)
			f.Size = Vector3.new(def.foot.X - 2, hi - lo + 3, def.foot.Z - 2)
			f.CFrame = cf + Vector3.new(0, y - (hi - lo + 3) / 2 + 0.2, 0)
			f.Parent = model
		end
		return true
	end

	return self
end

return HubPlace
