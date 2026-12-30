--!strict
-- surfaces of the map: textured variants for the ones that have none, and the wet look while it rains. Client only, the
-- originals are remembered and put back when GraphicsLook is "old" or the rain has dried. Variants that are not in
-- MaterialService yet (see docs/GRAPHICS.md) are skipped
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local MaterialService = game:GetService("MaterialService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Rules = ReplicatedStorage:WaitForChild("Shared").Rules
local Wetness = require(Rules.Wetness)
local Polish = require(Rules.Polish)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local ROOTS = { "Aster", "ForgeVibe", "ForgeDock", "ForgeCity", "Elder", "Moon", "LandFalls" }
local CELL = 64
local WRITES_PER_TICK = 350
local LOOKS_PER_TICK = 2500
local COVER = 60

type Entry = {
	material: Enum.Material,
	variant: string,
	colour: Color3,
	shine: number,
	cell: string,
	open: boolean?,
	stage: number,
	dressed: boolean,
}

local entries: { [BasePart]: Entry } = {}
local cells: { [string]: { [BasePart]: boolean } } = {}
-- what waits to be looked at: parts to dress, and the parts round the camera or still wet
local queue: { BasePart } = {}
local at = 1
local wet = 0

local has: { [string]: boolean } = {}
local function variants()
	table.clear(has)
	for _, v in MaterialService:GetChildren() do
		if v:IsA("MaterialVariant") then
			has[v.Name] = true
		end
	end
end
variants()
MaterialService.ChildAdded:Connect(variants)

local function track(d: Instance)
	if not d:IsA("BasePart") or entries[d] or d:IsA("Terrain") or not d.Anchored or d.Transparency >= 1 then
		return
	end
	-- textured meshes keep their own maps
	if d:IsA("MeshPart") and (d.TextureID ~= "" or d:FindFirstChildOfClass("SurfaceAppearance")) then
		return
	end
	if not Wetness.SURFACES[d.Material.Name] then
		return
	end
	local p = d.Position
	local cell = `{p.X // CELL},{p.Z // CELL}`
	entries[d] = {
		material = d.Material,
		variant = d.MaterialVariant,
		colour = d.Color,
		shine = d.Reflectance,
		cell = cell,
		stage = 0,
		dressed = false,
	}
	cells[cell] = cells[cell] or {}
	cells[cell][d] = true
	table.insert(queue, d)
end

local function forget(d: Instance)
	local e = entries[d :: BasePart]
	if e then
		entries[d :: BasePart] = nil
		local cell = cells[e.cell]
		if cell then
			cell[d :: BasePart] = nil
		end
	end
end

local up = RaycastParams.new()
up.FilterType = Enum.RaycastFilterType.Exclude
up.RespectCanCollide = false

local function open(part: BasePart, e: Entry): boolean
	if e.open == nil then
		up.FilterDescendantsInstances = { part }
		local top = part.Position + Vector3.new(0, part.Size.Y / 2 + 0.3, 0)
		e.open = workspace:Raycast(top, Vector3.new(0, COVER, 0), up) == nil
	end
	return e.open == true
end

-- writes the look a part should have now; true when something changed
local function show(part: BasePart, e: Entry, on: boolean, eye: Vector3, reach: number): boolean
	local stage = 0
	if on and wet > 0 and (part.Position - eye).Magnitude < reach and open(part, e) then
		stage = Wetness.stage(wet)
	end
	local variant = e.variant
	if on then
		local infected = CollectionService:HasTag(part, "Infected")
		local dress = Wetness.dress(e.material.Name, e.variant, part.Name, infected)
		if dress and has[dress] then
			variant = dress
		end
	end
	local dressed = variant ~= e.variant
	if stage >= 0.5 then
		local other = Wetness.wetVariant(variant)
		if other and has[other] then
			variant = other
		end
	end
	if stage == e.stage and part.MaterialVariant == variant then
		return false
	end
	e.stage, e.dressed = stage, dressed
	local surface = Wetness.SURFACES[e.material.Name]
	part.MaterialVariant = variant
	part.Color = Wetness.colour(e.colour, e.material.Name, stage)
	part.Reflectance = e.shine + surface.shine * stage
	return true
end

-- terrain streets are material slots; a slot's tint and variant may be set from a script, per client
local slots: { [number]: { base: Enum.Material, variant: string, colour: Color3 } } = {}
for i = 2, 63 do
	local ok, base, variant, colour = pcall(function()
		return (workspace.Terrain :: any):GetMaterialSlot(i)
	end)
	if ok and typeof(base) == "EnumItem" and Wetness.SURFACES[base.Name] then
		slots[i] = { base = base :: any, variant = variant, colour = colour }
	end
end
local slotStage = 0
local function wetTerrain(stage: number)
	if stage == slotStage then
		return
	end
	slotStage = stage
	for i, s in slots do
		local variant = s.variant
		local other = Wetness.wetVariant(variant)
		if stage >= 0.5 and other and has[other] then
			variant = other
		end
		pcall(function()
			(workspace.Terrain :: any):SetMaterialSlot(i, s.base, variant, Wetness.colour(s.colour, s.base.Name, stage))
		end)
	end
end

local function watch(root: Instance)
	for _, prefix in ROOTS do
		if string.sub(root.Name, 1, #prefix) == prefix then
			root.DescendantAdded:Connect(track)
			root.DescendantRemoving:Connect(forget)
			local seen = 0
			for _, d in root:GetDescendants() do
				track(d)
				seen += 1
				if seen % 3000 == 0 then
					task.wait()
				end
			end
			return
		end
	end
end
workspace.ChildAdded:Connect(watch)
for _, root in workspace:GetChildren() do
	task.spawn(watch, root)
end

local lastStage, lastOn, lastCell = 0, true, ""

-- everything near the camera and everything still wet goes through the queue again
local function requeue(eye: Vector3, reach: number, all: boolean)
	table.clear(queue)
	at = 1
	local span = math.ceil(reach / CELL)
	for part, e in entries do
		if all or e.stage > 0 then
			table.insert(queue, part)
		end
	end
	if all or reach <= 0 then
		return
	end
	for ix = eye.X // CELL - span, eye.X // CELL + span do
		for iz = eye.Z // CELL - span, eye.Z // CELL + span do
			for part in cells[`{ix},{iz}`] or {} do
				if entries[part].stage == 0 then
					table.insert(queue, part)
				end
			end
		end
	end
end

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	local on = Polish.on(workspace:GetAttribute(Polish.ATTRIBUTE))
	local reach = Wetness.REACH[GraphicsMode.level] or 0
	clock += dt
	if clock >= 0.5 then
		wet = Wetness.step(wet, (Lighting:GetAttribute("Rain") or 0) :: number, clock)
		clock = 0
		local stage = if on and reach > 0 then Wetness.stage(wet) else 0
		local cell = `{eye.X // (CELL / 2)},{eye.Z // (CELL / 2)}`
		local changed = on ~= lastOn
		if at > #queue and (changed or stage ~= lastStage or (stage > 0 and cell ~= lastCell)) then
			lastStage, lastOn, lastCell = stage, on, cell
			requeue(eye, reach, changed)
			wetTerrain(stage)
		end
	end
	local writes, looks = 0, 0
	while at <= #queue and writes < WRITES_PER_TICK and looks < LOOKS_PER_TICK do
		local part = queue[at]
		at += 1
		looks += 1
		local e = entries[part]
		if e and show(part, e, on, eye, reach) then
			writes += 1
		end
	end
	-- or it would keep every part that ever streamed in
	if at > #queue and at > 1 then
		table.clear(queue)
		at = 1
	end
end)
