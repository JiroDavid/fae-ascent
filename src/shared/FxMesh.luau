--!strict
-- clones the skill effect meshes made in Blender; every call returns nil until they have been imported,
-- so the effects fall back to plain parts in a place without them
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FxMeshes = require(script.Parent.Data.FxMeshes)

-- the importer turns every model half way round
local IMPORT_TURN = CFrame.Angles(0, math.pi, 0)

local FxMesh = {}

-- the thin slash of the friend kit was never imported, so asking for one drew nothing at all. The v2 crescent has the
-- same outline and origin and takes its place, pressed to the size of the slash. has() still says no
local STANDIN: { [string]: string } = { fx_slash = "fx2_crescent" }

local folder: Instance? = nil
local function source(name: string): MeshPart?
	if not folder then
		local meshes = ReplicatedStorage:FindFirstChild("Meshes")
		folder = meshes and meshes:FindFirstChild("SkillFx")
	end
	local found = folder and folder:FindFirstChild(name)
	return if found and found:IsA("MeshPart") then found else nil
end

-- a friend-kit name (fx_x) falls back to the v2 stand-in (fx2_x, art/fx_kit_v2.py) when only that one is here
local function resolve(name: string): string
	if FxMeshes[name] and source(name) then
		return name
	end
	local v2 = name:gsub("^fx_", "fx2_")
	return if v2 ~= name and FxMeshes[v2] and source(v2) then v2 else name
end

function FxMesh.has(name: string): boolean
	name = resolve(name)
	return FxMeshes[name] ~= nil and source(name) ~= nil
end

local function scaled(scale: Vector3 | number): Vector3
	return if type(scale) == "number" then Vector3.one * scale else scale
end

-- where the part goes and how big it is, when the mesh's own origin from Blender sits at cf
function FxMesh.fit(name: string, cf: CFrame, scale: Vector3 | number): (CFrame, Vector3)
	local entry = FxMeshes[resolve(name)]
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
	name = resolve(name)
	local from = source(name) or (if STANDIN[name] then source(STANDIN[name]) else nil)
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
