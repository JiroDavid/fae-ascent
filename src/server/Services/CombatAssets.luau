--!strict
-- puts the combat meshes (skill effects, held weapons, Katana, Oni) into ReplicatedStorage.Meshes, only when combat
-- is on. The main place keeps them in ServerStorage.CombatStash so players without combat never download them;
-- the lab has no stash and builds them from the asset ids in Data/CombatMeshes.
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local CombatMeshes = require(ReplicatedStorage.Shared.Data.CombatMeshes)
local retry = require(script.Parent.Retry)

local CombatAssets = {}

local function child(parent: Instance, name: string, class: string): Instance
	local found = parent:FindFirstChild(name)
	if found then
		return found
	end
	local made = Instance.new(class)
	made.Name = name
	made.Parent = parent
	return made
end

local function build(entry: CombatMeshes.Entry): MeshPart?
	local part = retry(`CombatAssets: mesh {entry.name} ({entry.mesh})`, function()
		return AssetService:CreateMeshPartAsync(Content.fromAssetId(entry.mesh), {
			CollisionFidelity = (Enum.CollisionFidelity :: any)[entry.collision],
		})
	end)
	if not part then
		return nil
	end
	part.Name = entry.name
	part.Size = Vector3.new(entry.size[1], entry.size[2], entry.size[3])
	part.Color = Color3.fromRGB(entry.color[1], entry.color[2], entry.color[3])
	part.Material = (Enum.Material :: any)[entry.material]
	if entry.texture then
		part.TextureID = `rbxassetid://{entry.texture}`
	end
	part.CastShadow = entry.castShadow
	part.Anchored = entry.anchored
	part.Massless = entry.massless
	local solid = entry.solid == true
	part.CanCollide, part.CanTouch, part.CanQuery = solid, solid, solid
	return part
end

-- yields until every mesh is in place, so the services started after it can clone them
function CombatAssets.ensure()
	local meshes = child(ReplicatedStorage, "Meshes", "Folder")
	local stash = ServerStorage:FindFirstChild("CombatStash")
	local missing: { CombatMeshes.Entry } = {}
	for _, entry in CombatMeshes.list do
		local parent = if entry.folder then child(meshes, entry.folder, "Folder") else meshes
		if parent:FindFirstChild(entry.name) then
			continue
		end
		local from = stash and stash:FindFirstChild(entry.folder or entry.name)
		local stored = if from and entry.folder then from:FindFirstChild(entry.name) else from
		if stored then
			stored:Clone().Parent = parent
		else
			table.insert(missing, entry)
		end
	end
	local skillFx = meshes:FindFirstChild("SkillFx")
	if skillFx and skillFx:GetAttribute("V2AssetId") == nil then
		skillFx:SetAttribute("V2AssetId", CombatMeshes.SKILLFX_ASSET)
	end
	if #missing == 0 then
		return
	end
	local left = #missing
	local done = Instance.new("BindableEvent")
	for _, entry in missing do
		task.spawn(function()
			local part = build(entry)
			if part then
				part.Parent = if entry.folder then child(meshes, entry.folder, "Folder") else meshes
			end
			left -= 1
			if left == 0 then
				done:Fire()
			end
		end)
	end
	if left > 0 then
		done.Event:Wait()
	end
	done:Destroy()
end

return CombatAssets
