--!strict
-- far tree detail: Elderwood leaf meshes (crowns, LeafDensity fill, vines) beyond the Graphics preset's treeDetail
-- distance from the camera draw at RenderFidelity Performance, nearer ones at Automatic (docs/PERF.md, "Far tree
-- detail"). A game script cannot write RenderFidelity, so a far leaf is drawn by a client-only twin cloned from
-- ReplicatedStorage.TreeLodTemplates (built in Edit by tools/treelod_templates.luau, leaf attribute LodT names its
-- template) and the leaf itself goes Transparency 1; near, the twin goes Transparency 1 again. Transparency, not
-- LocalTransparencyModifier, so FloraCull's hiding still applies to both (the twin sits in the same tree model).
-- Trees are bucketed into ground cells; a cell is only re-measured once the camera has moved far enough to bring it to
-- a threshold, and the writes run in a small slice of each frame.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local TreeLod = require(Shared.Rules.TreeLod)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

-- folders that hold the tree models, as paths under workspace
local FOLDERS = {
	{ "ElderVibe", "Trees" },
	{ "ElderVibe", "Canopy" },
	{ "ElderVibe", "CanopyBridges" },
	{ "ElderHarbour", "Setting", "Trees" },
	{ "ElderHarbour", "Setting", "GrownTrees" },
}
local SWEEP = 0.25
-- seconds of Transparency writes per frame, the clock is read every CHECK writes
local BUDGET = 0.00015
local CHECK = 8
-- a twin clone (with its SurfaceAppearance) costs 0.06-0.25 ms, so at most one every CLONE_EVERY frames
local CLONE_EVERY = 2

local TWIN = "FarLeaf"

type Cell = {
	parts: { MeshPart },
	index: { [MeshPart]: number },
	minX: number,
	minY: number,
	minZ: number,
	maxX: number,
	maxY: number,
	maxZ: number,
	far: boolean,
	recheck: number,
	cursor: number,
	queued: boolean,
}

local cells: { [number]: Cell } = {}
local home: { [MeshPart]: Cell } = {}
local queue: { Cell } = {}
local head, tail = 1, 0
-- camera distance travelled since start; a cell is re-measured once this passes its recheck
local travel = 0
local last: Vector3? = nil
local threshold: number? = nil
local farCells = 0
local frame, lastClone = 0, -math.huge
local templates: Instance? = nil
-- each leaf's template, its far twin once made, and the Transparency it had before it was first hidden
local template: { [MeshPart]: MeshPart } = {}
local twins: { [MeshPart]: MeshPart } = {}
local base: { [MeshPart]: number } = {}

local function enqueue(cell: Cell)
	cell.cursor = 1
	if not cell.queued then
		cell.queued = true
		tail += 1
		queue[tail] = cell
	end
end

local function isLeaf(d: Instance): boolean
	if not d:IsA("MeshPart") or d.CanCollide then
		return false
	end
	local model = d.Parent
	if not (model and model:IsA("Model") and TreeLod.MODELS[model.Name]) then
		return false
	end
	return d.Name == "Vine" or string.sub(d.Name, 1, 6) == "Leaves"
end

local function add(d: Instance)
	if home[d :: any] or not templates or not isLeaf(d) then
		return
	end
	local part = d :: MeshPart
	local name = part:GetAttribute("LodT")
	local t = type(name) == "string" and (templates :: Instance):FindFirstChild(name)
	if not (t and t:IsA("MeshPart")) then
		return
	end
	template[part] = t
	local pivot = (part.Parent :: Model):GetPivot().Position
	local key = TreeLod.key(pivot.X, pivot.Z)
	local cell = cells[key]
	local p, r = part.Position, part.Size.Magnitude / 2
	if not cell then
		cell = {
			parts = {},
			index = {},
			minX = p.X - r,
			minY = p.Y - r,
			minZ = p.Z - r,
			maxX = p.X + r,
			maxY = p.Y + r,
			maxZ = p.Z + r,
			far = false,
			recheck = 0,
			cursor = 1,
			queued = false,
		}
		cells[key] = cell
	else
		cell.minX, cell.maxX = math.min(cell.minX, p.X - r), math.max(cell.maxX, p.X + r)
		cell.minY, cell.maxY = math.min(cell.minY, p.Y - r), math.max(cell.maxY, p.Y + r)
		cell.minZ, cell.maxZ = math.min(cell.minZ, p.Z - r), math.max(cell.maxZ, p.Z + r)
		cell.recheck = travel
	end
	table.insert(cell.parts, part)
	cell.index[part] = #cell.parts
	home[part] = cell
	if cell.far then
		enqueue(cell)
	end
end

local function remove(d: Instance)
	local part = d :: MeshPart
	local cell = home[part]
	if not cell then
		return
	end
	home[part] = nil
	template[part] = nil
	base[part] = nil
	local twin = twins[part]
	if twin then
		twins[part] = nil
		twin:Destroy()
	end
	local i = cell.index[part]
	cell.index[part] = nil
	local n = #cell.parts
	local moved = cell.parts[n]
	cell.parts[n] = nil
	if moved ~= part then
		cell.parts[i] = moved
		cell.index[moved] = i
		cell.cursor = math.min(cell.cursor, i)
	end
end

local function watch(folder: Instance)
	folder.DescendantAdded:Connect(add)
	folder.DescendantRemoving:Connect(remove)
	local seen = 0
	for _, d in folder:GetDescendants() do
		add(d)
		seen += 1
		if seen % 3000 == 0 then
			task.wait()
		end
	end
end

local started = false
local function start()
	if started then
		return
	end
	started = true
	templates = ReplicatedStorage:WaitForChild("TreeLodTemplates", 30)
	if not templates then
		return
	end
	for _, path in FOLDERS do
		task.spawn(function()
			local node: Instance? = workspace
			for _, name in path do
				node = node and node:WaitForChild(name, 60)
			end
			if node then
				watch(node)
			end
		end)
	end
end

-- Studio only: workspace attribute TreeLodOverride (studs, 0 = off) replaces the preset, for A/B captures
local function wanted(): number?
	if RunService:IsStudio() then
		local o = workspace:GetAttribute("TreeLodOverride")
		if type(o) == "number" then
			return if o > 0 then o else nil
		end
	end
	return GraphicsMode.preset.treeDetail
end

local function sweep()
	local t = wanted()
	if t ~= threshold then
		threshold = t
		for _, cell in cells do
			cell.recheck = 0
		end
		travel = 0
	end
	if t and not started then
		task.spawn(start)
	end
	if not started or (t == nil and farCells == 0) then
		return
	end
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local here = camera.CFrame.Position
	if last then
		travel += (here - last :: Vector3).Magnitude
	end
	last = here
	local x, y, z = here.X, here.Y, here.Z
	for _, cell in cells do
		if travel < cell.recheck then
			continue
		end
		local d = TreeLod.boxDistance(cell.minX, cell.minY, cell.minZ, cell.maxX, cell.maxY, cell.maxZ, x, y, z)
		local far = TreeLod.want(d, cell.far, t)
		if far ~= cell.far then
			cell.far = far
			farCells += if far then 1 else -1
			enqueue(cell)
		end
		cell.recheck = travel + TreeLod.margin(d, far, t)
	end
end

local function work()
	if head > tail then
		return
	end
	local stop = os.clock() + BUDGET
	local n = 0
	while head <= tail do
		local cell = queue[head]
		local far = cell.far
		local parts = cell.parts
		local i = cell.cursor
		while i <= #parts do
			local part = parts[i]
			local twin = twins[part]
			local wrote = false
			if far then
				if not twin then
					if frame - lastClone < CLONE_EVERY then
						cell.cursor = i
						return
					end
					lastClone = frame
					local b = part.Transparency
					base[part] = b
					local t = template[part]:Clone()
					t.Name = TWIN
					t.Size = part.Size
					t.CFrame = part.CFrame
					t.CastShadow = part.CastShadow
					t.Transparency = b
					t.Parent = part.Parent
					twins[part] = t
					part.Transparency = 1
					n += CHECK
					wrote = true
				elseif part.Transparency ~= 1 then
					twin.Transparency = base[part]
					part.Transparency = 1
					wrote = true
				end
			elseif twin and twin.Transparency ~= 1 then
				part.Transparency = base[part]
				twin.Transparency = 1
				wrote = true
			end
			i += 1
			if wrote then
				n += 1
				if n >= CHECK then
					n = 0
					if os.clock() > stop then
						cell.cursor = i
						return
					end
				end
			end
		end
		cell.queued = false
		queue[head] = nil
		head += 1
	end
	head, tail = 1, 0
end

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	frame += 1
	clock += dt
	if clock >= SWEEP then
		clock = 0
		sweep()
	end
	work()
end)
