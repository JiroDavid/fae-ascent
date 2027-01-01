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

-- night 31 (tools/night_weapons.py, docs/combat/NIGHT_UPLOAD.md): the mesh ids of the three uploaded night models, as
-- the text of art/out/night_weapons/meshes.json. Needs the repo served, else it is skipped
local function meshIds()
	local had = HttpService.HttpEnabled
	local ok, text = pcall(function()
		HttpService.HttpEnabled = true
		return HttpService:GetAsync("http://localhost:8766/art/out/night_weapons/ids.json", true)
	end)
	pcall(function()
		HttpService.HttpEnabled = had
	end)
	if not ok then
		print("NIGHTMESHES skipped: serve the repo and fill art/out/night_weapons/ids.json")
		return
	end
	local out: { [string]: any } = {}
	for _, name in { "NightBlades.fbx", "NightGreat.fbx", "NightSoft.fbx", "Straight2027.fbx", "Daggers2027.fbx" } do
		local row = HttpService:JSONDecode(text)[name]
		local asset = if type(row) == "table" then row.assetId else row
		if not asset or tonumber(asset) == 0 then
			continue
		end
		local loaded = InsertService:LoadAsset(tonumber(asset) :: number)
		local found: { [string]: any } = {}
		for _, d in loaded:GetDescendants() do
			if d:IsA("MeshPart") then
				found[d.Name] = {
					mesh = tonumber(string.match(d.MeshId, "%d+")),
					size = { d.Size.X, d.Size.Y, d.Size.Z },
				}
			end
		end
		loaded:Destroy()
		out[name] = found
	end
	print("NIGHTMESHES " .. HttpService:JSONEncode(out))
end

meshIds()

local Data, from = data()

local meshes = ReplicatedStorage:FindFirstChild("Meshes") or Instance.new("Folder")
meshes.Name, meshes.Parent = "Meshes", ReplicatedStorage
local folder = meshes:FindFirstChild("SetWeapons") or Instance.new("Folder")
folder.Name, folder.Parent = "SetWeapons", meshes

-- a sheet is ready when it has every id and so has the model its meshes are in
local function ready(key: string): boolean
	if ((Data.models or {})[key] or Data.model) == 0 then
		return false
	end
	for _, asset in Data.maps[key] do
		if asset == 0 then
			return false
		end
	end
	return true
end

local models: { [number]: { [string]: MeshPart } } = {}
local function load(asset: number): { [string]: MeshPart }
	if not models[asset] then
		local loaded = InsertService:LoadAsset(asset)
		local found: { [string]: MeshPart } = {}
		for _, d in loaded:GetDescendants() do
			if d:IsA("MeshPart") then
				found[d.Name] = d
			end
		end
		models[asset] = found
	end
	return models[asset]
end

local rows = {}
for _, group in { Data.types, Data.night or {} } do
	for _, sets in group do
		for _, set in sets do
			table.move(set, 1, #set, #rows + 1, rows)
		end
	end
end
for _, set in Data.sheaths or {} do
	table.move(set, 1, #set, #rows + 1, rows)
end

local made, waiting, lost, off = 0, 0, {}, {}
for _, row in rows do
	local key = Data.atlas[row.mesh]
	if not ready(key) then
		waiting += 1
		continue
	end
	local source = load((Data.models or {})[key] or Data.model)[(string.gsub(row.mesh, "_%a%d%d$", ""))]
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
	skin(Data.maps[key]).Parent = part
	part.Parent = folder
	made += 1
end
print(
	`SetWeapons from {from}: {made} made, {waiting} waiting for ids, missing {table.concat(lost, ", ")}, other shape {table.concat(
		off,
		"; "
	)}`
)
