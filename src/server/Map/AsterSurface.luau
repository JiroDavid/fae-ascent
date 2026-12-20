--!strict
-- Aster surfaces pass: baked atlas meshes read as flat plastic because every face samples one texel, so a Roblox material
-- never shows through the TextureID. Each structural mesh instead gets its palette tint plus a real material; meshes that
-- mix kinds are hidden and stay as the collider, with art/surface_split.py's per-kind pieces drawn over them.
-- Edit-time only. Originals keep SurfOrig* attributes so revert() puts everything back.
local InsertService = game:GetService("InsertService")

local AsterSurface = {}

local function backup(p: MeshPart)
	if p:GetAttribute("SurfOrigMaterial") == nil then
		p:SetAttribute("SurfOrigMaterial", p.Material.Name)
		p:SetAttribute("SurfOrigVariant", p.MaterialVariant)
		p:SetAttribute("SurfOrigTextureID", p.TextureID)
		p:SetAttribute("SurfOrigColor", p.Color)
		p:SetAttribute("SurfOrigTransparency", p.Transparency)
	end
end

local function style(p: BasePart, e: any)
	p.Material = (Enum.Material :: any)[e.material]
	p.MaterialVariant = e.variant or ""
	p.Color = Color3.fromHex(e.color)
	if p:IsA("MeshPart") then
		p.TextureID = ""
	end
end

local function byName(root: Instance): { [string]: { MeshPart } }
	local t = {}
	for _, d in root:GetDescendants() do
		if d:IsA("MeshPart") and not d:FindFirstAncestor("SurfaceSkin") then
			t[d.Name] = t[d.Name] or {}
			table.insert(t[d.Name], d)
		end
	end
	return t
end

-- append keeps the set's existing SurfaceSkin and adds to it (a building split in a later run, like Rows2Lamp)
function AsterSurface.apply(setName: string, data: any, assetId: number?, append: boolean?): string
	local root = workspace:FindFirstChild(setName)
	assert(root, "no set " .. setName)
	local parts = byName(root)
	local recol, split, pieces, missing = 0, 0, 0, {}
	for name, e in data.recolour do
		for _, p in parts[name] or {} do
			backup(p)
			style(p, e)
			recol += 1
		end
		if not parts[name] then
			table.insert(missing, name)
		end
	end
	if assetId and next(data.split) then
		local kit = {}
		local model = InsertService:LoadAsset(assetId)
		for _, d in model:GetDescendants() do
			if d:IsA("MeshPart") then
				kit[d.Name] = d
			end
		end
		local skin = root:FindFirstChild("SurfaceSkin")
		local folder: Instance
		if append and skin then
			folder = skin
		else
			if skin then
				skin:Destroy()
			end
			folder = Instance.new("Folder")
			folder.Name = "SurfaceSkin"
		end
		for name, rec in data.split do
			for _, p in parts[name] or {} do
				local s = Vector3.new(rec.size[1], rec.size[2], rec.size[3])
				local ratio = Vector3.new(p.Size.X / s.X, p.Size.Y / s.Y, p.Size.Z / s.Z)
				local made = 0
				for _, pe in rec.pieces do
					local src = kit[pe.name]
					if src then
						local q = src:Clone()
						local off = Vector3.new(pe.offset[1], pe.offset[2], pe.offset[3]) * ratio
						q.Size = src.Size * ratio
						q.CFrame = p.CFrame * CFrame.new(off)
						q.Anchored = true
						q.CanCollide = false
						q.CanQuery = false
						q.CanTouch = false
						q.CastShadow = p.CastShadow
						q.DoubleSided = p.DoubleSided
						style(q, pe)
						q:SetAttribute("SurfOf", p.Name)
						q.Parent = folder
						made += 1
						pieces += 1
					else
						table.insert(missing, pe.name)
					end
				end
				if made > 0 then
					backup(p)
					p.Transparency = 1
					split += 1
				end
			end
			if not parts[name] then
				table.insert(missing, name)
			end
		end
		folder.Parent = root
		model:Destroy()
	end
	if not append then
		root:SetAttribute("SurfacePass", assetId or 0)
	end
	return string.format(
		"%s recolour %d split %d pieces %d missing %d %s",
		setName,
		recol,
		split,
		pieces,
		#missing,
		table.concat(missing, ",", 1, math.min(#missing, 8))
	)
end

function AsterSurface.revert(setName: string): string
	local root = workspace:FindFirstChild(setName)
	assert(root, "no set " .. setName)
	local skin = root:FindFirstChild("SurfaceSkin")
	if skin then
		skin:Destroy()
	end
	local n = 0
	for _, d in root:GetDescendants() do
		if d:IsA("MeshPart") and d:GetAttribute("SurfOrigMaterial") ~= nil then
			d.Material = (Enum.Material :: any)[d:GetAttribute("SurfOrigMaterial")]
			d.MaterialVariant = d:GetAttribute("SurfOrigVariant") or ""
			d.TextureID = d:GetAttribute("SurfOrigTextureID") or ""
			d.Color = d:GetAttribute("SurfOrigColor") or d.Color
			d.Transparency = d:GetAttribute("SurfOrigTransparency") or 0
			for _, a in
				{ "SurfOrigMaterial", "SurfOrigVariant", "SurfOrigTextureID", "SurfOrigColor", "SurfOrigTransparency" }
			do
				d:SetAttribute(a, nil)
			end
			n += 1
		end
	end
	root:SetAttribute("SurfacePass", nil)
	return setName .. " reverted " .. n
end

return AsterSurface
