-- run in Edit after uploading what art/out/upload_next.json lists, putting the ids into art/out/weapons/warden/ids.json
-- and running art/weapons/warden_data.py. Makes the finished weapons of a boss's set in
-- ReplicatedStorage.Meshes.SetWeapons, each with its SurfaceAppearance (a game script cannot set one up), then save
-- the place. Running it again rebuilds them. Without a template the game shows the plain weapon of the same tier.
--
-- Paste it in the command bar (it reads Data.SetWeapons of the synced place), or serve the repo first and it reads the
-- file on the disk instead:  python3 -m http.server 8766 --bind 127.0.0.1
local HttpService = game:GetService("HttpService")
local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local URL = "http://localhost:8766/src/shared/Data/SetWeapons.luau"
local GLOW = Color3.fromRGB(255, 60, 60)
local STRENGTH = 0.6

local function data(): (any, string)
	local had = HttpService.HttpEnabled
	local ok, text = pcall(function()
		HttpService.HttpEnabled = true
		return HttpService:GetAsync(URL, true)
	end)
	pcall(function()
		HttpService.HttpEnabled = had
	end)
	if ok then
		local run = loadstring(text)
		if run then
			return run(), "the file over localhost"
		end
	end
	return require(ReplicatedStorage.Shared.Data.SetWeapons:Clone()) :: any, "the module in the place"
end

local function id(n: number): string
	return "rbxassetid://" .. n
end

local function skin(maps: any): SurfaceAppearance
	local look = Instance.new("SurfaceAppearance")
	look.ColorMap, look.NormalMap = id(maps.color), id(maps.normal)
	look.RoughnessMap, look.MetalnessMap = id(maps.roughness), id(maps.metalness)
	if maps.glow and maps.glow ~= 0 then
		local plain = look :: any
		plain.EmissiveMaskContent = Content.fromUri(id(maps.glow))
		plain.EmissiveStrength = STRENGTH
		plain.EmissiveTint = GLOW
	end
	return look
end

local Data, from = data()
assert(Data.model ~= 0, "SetWeapons has no model id yet: nothing built")
for key, maps in Data.maps do
	for name, asset in maps do
		assert(asset ~= 0, `SetWeapons has no id for {name} of sheet {key} yet: nothing built`)
	end
end

local meshes = ReplicatedStorage:FindFirstChild("Meshes") or Instance.new("Folder")
meshes.Name, meshes.Parent = "Meshes", ReplicatedStorage
local folder = meshes:FindFirstChild("SetWeapons") or Instance.new("Folder")
folder.Name, folder.Parent = "SetWeapons", meshes

local loaded = InsertService:LoadAsset(Data.model)
local found: { [string]: MeshPart } = {}
for _, d in loaded:GetDescendants() do
	if d:IsA("MeshPart") then
		found[d.Name] = d
	end
end

local made, lost, off = 0, {}, {}
for _, sets in Data.types do
	for _, rows in sets do
		for _, row in rows do
			local source = found[row.mesh]
			if not source then
				table.insert(lost, row.mesh)
				continue
			end
			local size = Vector3.new(row.size[1], row.size[2], row.size[3])
			-- an importer that turned the axes shows as sizes in another order
			if (source.Size.Unit - size.Unit).Magnitude > 0.03 then
				table.insert(off, `{row.mesh} {source.Size} for {size}`)
			end
			local old = folder:FindFirstChild(row.mesh)
			if old then
				old:Destroy()
			end
			local part = source:Clone()
			part:ClearAllChildren()
			part.Name, part.Size, part.PivotOffset = row.mesh, size, CFrame.identity
			part.TextureID, part.Color, part.Material = "", Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
			part.Anchored, part.Massless = false, true
			part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
			skin(Data.maps[Data.atlas[row.mesh]]).Parent = part
			part.Parent = folder
			made += 1
		end
	end
end
loaded:Destroy()
print(`SetWeapons from {from}: {made} made, missing {table.concat(lost, ", ")}, other shape {table.concat(off, "; ")}`)
