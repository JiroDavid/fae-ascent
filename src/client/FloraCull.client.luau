--!strict
-- Graphics Medium and Low: small foliage (Flora, LeafDensity, Greenery, Meadow) and, at Low, trees are hidden past a
-- distance with LocalTransparencyModifier, only on this client. The Elderwood Flora alone is about 2,600 draw calls in a
-- forest view because its 18,000 pieces batch badly. Parts are bucketed into ground cells, so each check is per cell.
-- Nothing is scanned or written until a lower level is first chosen; going back to High shows every cell again.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Rules = require(ReplicatedStorage:WaitForChild("Shared").Rules.Graphics)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local ROOTS = { "ElderVibe", "MoonVibe", "ForgeVibe", "ElderHarbour", "MoonHarbour" }
local CELL = 48
-- a cell that is hidden comes back this much closer than it went, so cells on the edge do not flicker
local SLACK = 10

-- parts and the lights of glowing plants (mushrooms, lanterns), so a hidden plant leaves no pool of light behind
type Cell = { centre: Vector3, parts: { [Instance]: boolean }, hidden: boolean }
type Kind = { cells: { [number]: Cell }, limit: (Rules.Preset) -> number? }

local foliage: Kind = {
	cells = {},
	limit = function(p)
		return p.foliage
	end,
}
local trees: Kind = {
	cells = {},
	limit = function(p)
		return p.trees
	end,
}
local home: { [Instance]: Cell } = {}
-- each hidden light's own Enabled, put back when its cell shows again
local lightWas: { [Light]: boolean } = {}

-- a whole plant or tree goes into one cell, placed by the first piece of it seen, so a canopy never splits from its trunk
local placed: { [Instance]: Vector3 } = {}
local function where(folder: Instance, d: Instance, own: Vector3): Vector3
	local top: Instance = d
	while top.Parent and top.Parent ~= folder do
		top = top.Parent
	end
	local at = placed[top]
	if not at then
		at = own
		placed[top] = at
	end
	return at
end

local function hide(d: Instance, hidden: boolean)
	if d:IsA("BasePart") then
		d.LocalTransparencyModifier = if hidden then 1 else 0
	elseif d:IsA("Light") then
		if hidden and lightWas[d] == nil then
			lightWas[d] = d.Enabled
			d.Enabled = false
		elseif not hidden and lightWas[d] ~= nil then
			d.Enabled = lightWas[d]
			lightWas[d] = nil
		end
	end
end

local function add(kind: Kind, folder: Instance, d: Instance)
	if home[d] then
		return
	end
	local own: Vector3
	if d:IsA("BasePart") then
		own = d.Position
	elseif d:IsA("Light") and d.Parent and d.Parent:IsA("BasePart") then
		own = d.Parent.Position
	elseif d:IsA("Light") and d.Parent and d.Parent:IsA("Attachment") then
		own = d.Parent.WorldPosition
	else
		return
	end
	local p = where(folder, d, own)
	local cx, cz = math.floor(p.X / CELL), math.floor(p.Z / CELL)
	local key = (cx + 32768) * 65536 + (cz + 32768)
	local cell = kind.cells[key]
	if not cell then
		cell = { centre = Vector3.new((cx + 0.5) * CELL, p.Y, (cz + 0.5) * CELL), parts = {}, hidden = false }
		kind.cells[key] = cell
	end
	cell.parts[d] = true
	home[d] = cell
	if cell.hidden then
		hide(d, true)
	end
end

local function watch(kind: Kind, folder: Instance)
	folder.DescendantAdded:Connect(function(d)
		add(kind, folder, d)
	end)
	folder.DescendantRemoving:Connect(function(d)
		local cell = home[d]
		if cell then
			cell.parts[d] = nil
			home[d] = nil
		end
		if d:IsA("Light") then
			lightWas[d] = nil
		end
		if d.Parent == folder then
			placed[d] = nil
		end
	end)
	local seen = 0
	for _, d in folder:GetDescendants() do
		add(kind, folder, d)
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
	for _, name in ROOTS do
		task.spawn(function()
			local root = workspace:WaitForChild(name, 30)
			if not root then
				return
			end
			local function folder(child: Instance)
				if Rules.FOLIAGE[child.Name] then
					task.spawn(watch, foliage, child)
				elseif Rules.TREES[child.Name] then
					task.spawn(watch, trees, child)
				end
			end
			root.ChildAdded:Connect(folder)
			for _, child in root:GetChildren() do
				folder(child)
			end
		end)
	end
end

local function show(cell: Cell, hidden: boolean)
	cell.hidden = hidden
	for d in cell.parts do
		hide(d, hidden)
	end
end

local function sweep(kind: Kind, preset: Rules.Preset, here: Vector3)
	local limit = kind.limit(preset)
	for _, cell in kind.cells do
		local want = false
		if limit then
			local c = cell.centre
			local d = math.sqrt((c.X - here.X) ^ 2 + (c.Z - here.Z) ^ 2)
			want = d > (if cell.hidden then limit - SLACK else limit)
		end
		if want ~= cell.hidden then
			show(cell, want)
		end
	end
end

GraphicsMode.onChanged(function(_, preset)
	if preset.foliage or preset.trees then
		start()
	end
end)
if GraphicsMode.preset.foliage or GraphicsMode.preset.trees then
	start()
end

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	if not started then
		return
	end
	clock += dt
	if clock < 0.3 then
		return
	end
	clock = 0
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local here = camera.CFrame.Position
	local preset = GraphicsMode.preset
	sweep(foliage, preset, here)
	sweep(trees, preset, here)
end)
