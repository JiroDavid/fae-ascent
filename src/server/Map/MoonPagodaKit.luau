--!strict
-- The Moonmere five-storey pagoda from art/moon_pagoda.py (asset 78336862122051): one MeshPart per surface with a
-- real material and the old pagoda's colours. dress(m, cf, base) hides the block pagoda's solid parts as invisible
-- colliders (walls, eaves, balconies, plinth, steps), removes its trim, and lays the meshes over it. Built for base 12
-- and five tiers; other bases scale. Returns the pieces placed (0 if the asset will not load; nothing is changed).
local InsertService = game:GetService("InsertService")

local MoonPagodaKit = {}
MoonPagodaKit.ASSET = 78336862122051

local CENTRES: { [string]: Vector3 } = {
	Pagoda_Timber = Vector3.new(0, 21.025, 0),
	Pagoda_Plaster = Vector3.new(0, 21.025, 0),
	Pagoda_Roof = Vector3.new(0, 25.3607, 0),
	Pagoda_Balcony = Vector3.new(0, 23.2, 0),
	Pagoda_Lacquer = Vector3.new(0, 23.9175, 0),
	Pagoda_Stone = Vector3.new(0, 0.8, 0),
	Pagoda_Metal = Vector3.new(0, 32.539, 0),
	Pagoda_Paper = Vector3.new(0, 20.9198, 0),
	Pagoda_Crystal = Vector3.new(0, 53.4, 0),
}
local LOOK: { [string]: { any } } = {
	Timber = { Enum.Material.Wood, "4E3836" },
	Plaster = { Enum.Material.Plaster, "E2D8C8" },
	Roof = { Enum.Material.Slate, "585484" },
	Balcony = { Enum.Material.WoodPlanks, "7A5A4A" },
	Lacquer = { Enum.Material.Wood, "683458" },
	Stone = { Enum.Material.Brick, "B0AAB6" },
	Metal = { Enum.Material.Metal, "CEAA68" },
	Paper = { Enum.Material.Neon, "ECB67A" },
	Crystal = { Enum.Material.Neon, "B08CFF" },
}
-- block trim the meshes replace outright; everything else stays as an invisible collider
local TRIM = { Lattice = true, Paper = true, Beam = true, Rail = true, Ring = true, Spire = true, Crystal = true, SpireBase = true }

local function load(): { [string]: MeshPart }
	local found = {}
	local ok, model = pcall(function()
		return InsertService:LoadAsset(MoonPagodaKit.ASSET)
	end)
	if ok and model then
		for _, d in model:GetDescendants() do
			if d:IsA("MeshPart") then
				found[d.Name] = d
			end
		end
	end
	return found
end

function MoonPagodaKit.dress(m: Instance, cf: CFrame, base: number): number
	local pieces = load()
	if not pieces.Pagoda_Roof then
		return 0
	end
	local k = base / 12
	for _, d in m:GetChildren() do
		if d:IsA("BasePart") then
			if TRIM[d.Name] then
				d:Destroy()
			else
				d.Transparency = 1
				d.CastShadow = false
				d.Name = "PagodaCollider" .. d.Name
			end
		end
	end
	local n = 0
	for kind, look in LOOK do
		local src = pieces["Pagoda_" .. kind]
		if src then
			local p = src:Clone()
			p.Name = "Pagoda" .. kind
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.TextureID = ""
			p.Material = look[1]
			p.Color = Color3.fromHex(look[2])
			p.CastShadow = look[1] ~= Enum.Material.Neon
			p.Size = src.Size * k
			p.CFrame = cf * CFrame.new(CENTRES["Pagoda_" .. kind] * k)
			p.Parent = m
			n += 1
		end
	end
	return n
end

return MoonPagodaKit
