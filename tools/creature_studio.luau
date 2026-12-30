-- run in Edit after uploading art/out/creatures/<kind>/<kind>.fbx with its maps and putting the ids into
-- src/shared/Data/Creatures.luau. Makes the templates in ReplicatedStorage.Meshes.Mobs, then save the place. Running it
-- again rebuilds them. The colour of a part stays white, or it would tint the maps
local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Data = ReplicatedStorage.Shared.Data
local Creatures = require(Data.Creatures:Clone()) :: any
local meshes = ReplicatedStorage:FindFirstChild("Meshes") or Instance.new("Folder")
meshes.Name, meshes.Parent = "Meshes", ReplicatedStorage
local mobs = meshes:FindFirstChild("Mobs") or Instance.new("Folder")
mobs.Name, mobs.Parent = "Mobs", meshes

local function id(n: number): string
	return if n == 0 then "" else "rbxassetid://" .. n
end

local function skin(maps: any): SurfaceAppearance
	local look = Instance.new("SurfaceAppearance")
	look.ColorMap, look.NormalMap = id(maps.color), id(maps.normal)
	look.RoughnessMap, look.MetalnessMap = id(maps.roughness), id(maps.metalness)
	if maps.glow and maps.glow ~= 0 then
		local plain = look :: any
		plain.EmissiveMaskContent = Content.fromUri(id(maps.glow))
		plain.EmissiveStrength = maps.strength or 2
	end
	return look
end

for kind, creature in Creatures do
	for _, name in if creature.second then creature.second.parts else {} do
		local known = false
		for _, spec in require(Data.MobRigs[kind]:Clone()).parts do
			known = known or spec.name == name
		end
		if not known then
			warn(`{kind}: no part {name} for the second maps`)
		end
	end
	if creature.model == 0 then
		continue
	end
	local rig = require(Data.MobRigs[kind]:Clone()) :: any
	local loaded = InsertService:LoadAsset(creature.model)
	local found: { [string]: MeshPart } = {}
	for _, d in loaded:GetDescendants() do
		if d:IsA("MeshPart") then
			found[d.Name] = d
		end
	end
	local made, lost, off = 0, {}, {}
	local parts = table.clone(rig.parts)
	for name, spec in rig.phase2 or {} do
		table.insert(parts, { name = name, mesh = spec.mesh, size = spec.size })
	end
	for _, spec in parts do
		if not spec.mesh then
			continue
		end
		local source = found[spec.mesh]
		if not source then
			-- a relative of another kind wears that one's mesh
			if not mobs:FindFirstChild(spec.mesh) then
				table.insert(lost, spec.mesh)
			end
			continue
		end
		local size = Vector3.new(spec.size[1], spec.size[2], spec.size[3])
		-- an importer that turned the axes shows as sizes in another order
		if (source.Size.Unit - size.Unit).Magnitude > 0.03 then
			table.insert(off, `{spec.name} {source.Size} for {size}`)
		end
		local old = mobs:FindFirstChild(spec.mesh)
		if old then
			old:Destroy()
		end
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name, part.Size, part.PivotOffset = spec.mesh, size, CFrame.identity
		part.TextureID, part.Color, part.Material = "", Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
		part.Anchored, part.Massless = false, true
		part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
		local second = creature.second
		local maps = if second and table.find(second.parts, spec.name) then second.maps else creature.maps
		skin(maps).Parent = part
		part.Parent = mobs
		made += 1
	end
	loaded:Destroy()
	print(`{kind}: {made} parts, missing {table.concat(lost, ", ")}, other shape {table.concat(off, "; ")}`)
end

-- things that stand beside a creature and are no part of its body. The seat of Aurel (art/mobs/aurel_seat.py)
local PROPS = {
	aurel_Seat = {
		model = 139874249476774,
		size = Vector3.new(3.7192, 6.4118, 2.9107),
		maps = {
			color = 125453110017826,
			normal = 138116043085330,
			roughness = 115568681478828,
			metalness = 86507612750180,
		},
	},
}
for name, prop in PROPS do
	local loaded = InsertService:LoadAsset(prop.model)
	local source = loaded:FindFirstChildWhichIsA("MeshPart", true)
	if not source then
		warn(`{name}: no mesh in the model`)
		continue
	end
	local old = mobs:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local part = source:Clone()
	part:ClearAllChildren()
	part.Name, part.Size, part.PivotOffset = name, prop.size, CFrame.identity
	part.TextureID, part.Color, part.Material = "", Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery = true, false, false, false
	skin(prop.maps).Parent = part
	part.Parent = mobs
	loaded:Destroy()
	print(`{name}: made`)
end
