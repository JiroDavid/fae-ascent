--!strict
-- clones the skill effect meshes made in Blender; every call returns nil until they have been imported,
-- so the effects fall back to plain parts in a place without them
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FxMeshes = require(script.Parent.Data.FxMeshes)

-- the importer turns every model half way round
local IMPORT_TURN = CFrame.Angles(0, math.pi, 0)

local FxMesh = {}

local folder: Instance? = nil
local function source(name: string): MeshPart?
	if not folder then
		local meshes = ReplicatedStorage:FindFirstChild("Meshes")
		folder = meshes and meshes:FindFirstChild("SkillFx")
	end
	local found = folder and folder:FindFirstChild(name)
	return if found and found:IsA("MeshPart") then found else nil
end

function FxMesh.has(name: string): boolean
	return FxMeshes[name] ~= nil and source(name) ~= nil
end

local function scaled(scale: Vector3 | number): Vector3
	return if type(scale) == "number" then Vector3.one * scale else scale
end

-- where the part goes and how big it is, when the mesh's own origin from Blender sits at cf
function FxMesh.fit(name: string, cf: CFrame, scale: Vector3 | number): (CFrame, Vector3)
	local entry = FxMeshes[name]
	local s = scaled(scale)
	local size = Vector3.new(entry.size[1], entry.size[2], entry.size[3]) * s
	local centre = Vector3.new(entry.centre[1], entry.centre[2], entry.centre[3]) * s
	return cf * CFrame.new(centre) * IMPORT_TURN, size
end

function FxMesh.make(
	name: string,
	cf: CFrame,
	scale: Vector3 | number,
	color: Color3,
	material: Enum.Material?,
	parent: Instance?
): MeshPart?
	local from = source(name)
	if not from or not FxMeshes[name] then
		return nil
	end
	local part = from:Clone()
	local at, size = FxMesh.fit(name, cf, scale)
	part.Size = size
	part.CFrame = at
	-- the pivot is the mesh's own origin, so PivotTo and GetPivot work in Blender's frame
	part.PivotOffset = at:Inverse() * cf
	part.Color = color
	part.Material = material or Enum.Material.Neon
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Parent = parent or workspace
	return part
end

return FxMesh
