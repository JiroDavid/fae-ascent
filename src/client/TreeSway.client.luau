--!strict
-- tree sway: the leaf layers (crowns, LeafDensity fill, vines) of the Elderwood trees nearest the camera lean a fraction
-- of a degree in the wind (src/shared/Rules/TreeSway.luau, docs/PERF.md "Tree sway"). Trunks, colliders and moss never
-- move; every layer of one tree takes the same turn about a point on its trunk at the bottom of the crown, so the
-- crown moves as one piece. Each part's own CFrame is kept from when it was first seen and written back exactly once
-- the tree comes to rest, which it does before it leaves the ring. Only originals move: TreeLod's far twins never, and
-- a tree whose leaves are swapped to twins is left at rest. Graphics preset field sway; workspace attribute
-- TreeSwayOverride (0 = off, any other number = on) overrides it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Sway = require(Shared.Rules.TreeSway)
local TreeLod = require(Shared.Rules.TreeLod)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local FOLDERS = {
	{ "ElderVibe", "Trees" },
	{ "ElderVibe", "Canopy" },
	{ "ElderVibe", "CanopyBridges" },
	{ "ElderHarbour", "Setting", "Trees" },
	{ "ElderHarbour", "Setting", "GrownTrees" },
}
local SWEEP = 0.2
-- the wind blows this way when workspace.GlobalWind is zero (with the rain's lean, towards -X)
local UP = Vector3.new(0, 1, 0)
local CALM = Vector3.new(-1, 0, 0.3).Unit

type Tree = {
	model: Model,
	parts: { MeshPart },
	base: { CFrame },
	index: { [MeshPart]: number },
	x: number,
	z: number,
	key: number,
	-- turning point (on the trunk axis at the bottom of the crown) and the crown's centre and top
	turn: Vector3,
	centre: Vector3,
	bottom: number,
	top: number,
	lean: number,
	seed: number,
	amp: number,
	goal: number,
	dist: number,
	active: boolean,
}

local trees: { [Model]: Tree } = {}
local owner: { [MeshPart]: Tree } = {}
local cells: { [number]: { Tree } } = {}
local active: { Tree } = {}
local near: { Tree } = {}
local moveParts: { BasePart } = {}
local moveCfs: { CFrame } = {}

local windAxis, acrossAxis = CALM, UP:Cross(CALM).Unit
local windSpeed = 0
local clock = 0
local on = false
-- Studio only, for the shadow measurement: workspace attribute TreeSwayShadows = false keeps shadow-casting layers still
local still = false

-- cost counters for the perf captures, published on this script once a second
local spent, frames, statClock = 0, 0, 0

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

local function shape(tree: Tree)
	local bottom, top = math.huge, -math.huge
	local sum, n = Vector3.zero, 0
	for _, part in tree.parts do
		local p, h = part.Position, part.Size.Y / 2
		top = math.max(top, p.Y + h)
		-- vines hang below the crown, so only the leaf layers set where it turns
		if part.Name ~= "Vine" then
			bottom = math.min(bottom, p.Y - h)
			sum += p
			n += 1
		end
	end
	if n == 0 then
		bottom = top
		sum, n = tree.parts[1].Position, 1
	end
	tree.bottom, tree.top = bottom, top
	tree.turn = Vector3.new(tree.x, bottom, tree.z)
	tree.centre = sum / n
	tree.lean = Sway.lean(top - bottom)
end

local function add(d: Instance)
	if owner[d :: any] or not isLeaf(d) then
		return
	end
	local part = d :: MeshPart
	local model = part.Parent :: Model
	local tree = trees[model]
	if not tree then
		local pivot = model:GetPivot().Position
		local key = Sway.key(pivot.X, pivot.Z)
		tree = {
			model = model,
			parts = {},
			base = {},
			index = {},
			x = pivot.X,
			z = pivot.Z,
			key = key,
			turn = pivot,
			centre = pivot,
			bottom = pivot.Y,
			top = pivot.Y,
			lean = 0,
			seed = Sway.hash(pivot.X, pivot.Z),
			amp = 0,
			goal = 0,
			dist = math.huge,
			active = false,
		}
		trees[model] = tree
		local cell = cells[key]
		if not cell then
			cell = {}
			cells[key] = cell
		end
		table.insert(cell, tree)
	end
	local t = tree :: Tree
	table.insert(t.parts, part)
	table.insert(t.base, part.CFrame)
	t.index[part] = #t.parts
	owner[part] = t
	-- a crown still streaming in while it sways keeps its turning point, so nothing jumps
	if t.amp == 0 then
		shape(t)
	end
end

local function drop(tree: Tree)
	trees[tree.model] = nil
	local cell = cells[tree.key]
	if cell then
		local i = table.find(cell, tree)
		if i then
			cell[i] = cell[#cell]
			cell[#cell] = nil
		end
		if #cell == 0 then
			cells[tree.key] = nil
		end
	end
	tree.goal, tree.amp = 0, 0
end

local function remove(d: Instance)
	local part = d :: MeshPart
	local tree = owner[part]
	if not tree then
		return
	end
	owner[part] = nil
	local i = tree.index[part]
	tree.index[part] = nil
	local n = #tree.parts
	local moved, movedBase = tree.parts[n], tree.base[n]
	tree.parts[n], tree.base[n] = nil, nil
	if moved ~= part then
		tree.parts[i], tree.base[i] = moved, movedBase
		tree.index[moved] = i
	end
	if n == 1 then
		drop(tree)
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

local function byDistance(a: Tree, b: Tree): boolean
	return a.dist < b.dist
end

local function sweep()
	on = Sway.enabled(GraphicsMode.preset.sway, workspace:GetAttribute("TreeSwayOverride"))
	still = RunService:IsStudio() and workspace:GetAttribute("TreeSwayShadows") == false
	if on and not started then
		start()
	end
	local wind = workspace.GlobalWind
	local flat = Vector3.new(wind.X, 0, wind.Z)
	windSpeed = wind.Magnitude
	if flat.Magnitude > 0.01 then
		windAxis = flat.Unit
	else
		windAxis = CALM
	end
	acrossAxis = UP:Cross(windAxis).Unit

	for _, tree in active do
		tree.goal = 0
	end
	local camera = workspace.CurrentCamera
	if not on or not camera then
		return
	end
	local eye = camera.CFrame.Position
	table.clear(near)
	local reach = math.ceil(Sway.OUTER / Sway.CELL) + 1
	local cx, cz = math.floor(eye.X / Sway.CELL), math.floor(eye.Z / Sway.CELL)
	for i = cx - reach, cx + reach do
		for j = cz - reach, cz + reach do
			local cell = cells[(i + 32768) * 65536 + (j + 32768)]
			if cell then
				for _, tree in cell do
					local d = (tree.centre - eye).Magnitude
					-- a tree TreeLod has swapped to its far twins stays at rest
					local first = tree.parts[1]
					if d < Sway.OUTER and first and first.Transparency ~= 1 then
						tree.dist = d
						table.insert(near, tree)
					end
				end
			end
		end
	end
	if #near > Sway.BUDGET then
		table.sort(near, byDistance)
	end
	for i = 1, math.min(#near, Sway.BUDGET) do
		local tree = near[i]
		tree.goal = Sway.target(tree.dist)
		if not tree.active then
			tree.active = true
			table.insert(active, tree)
		end
	end
end

local function rest(tree: Tree)
	for i, part in tree.parts do
		table.insert(moveParts, part)
		table.insert(moveCfs, tree.base[i])
	end
end

local function step(dt: number)
	local began = os.clock()
	clock += dt
	local gust = Sway.gust(clock, windSpeed)
	table.clear(moveParts)
	table.clear(moveCfs)
	local i = 1
	while i <= #active do
		local tree = active[i]
		tree.amp = Sway.ease(tree.amp, tree.goal, dt)
		if tree.amp <= 0 then
			-- at rest: every part back on the CFrame it had when first seen, and the tree leaves the list
			rest(tree)
			tree.active = false
			active[i] = active[#active]
			active[#active] = nil
			if trees[tree.model] == tree then
				shape(tree)
			end
			continue
		end
		local along, across = Sway.angles(clock, tree.seed, tree.lean, tree.amp, gust)
		local turn = tree.turn
		local rot = CFrame.new(turn)
			* CFrame.fromAxisAngle(acrossAxis, along)
			* CFrame.fromAxisAngle(windAxis, across)
			* CFrame.new(-turn)
		local base = tree.base
		for k, part in tree.parts do
			table.insert(moveParts, part)
			table.insert(moveCfs, if still and part.CastShadow then base[k] else rot * base[k])
		end
		i += 1
	end
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveCfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
	spent += os.clock() - began
	frames += 1
end

local sweepClock = 0
RunService.PreRender:Connect(function(dt)
	sweepClock += dt
	if sweepClock >= SWEEP then
		sweepClock = 0
		sweep()
	end
	if #active > 0 then
		step(dt)
	end
	statClock += dt
	if statClock >= 1 then
		local parts = 0
		for _, tree in active do
			parts += #tree.parts
		end
		script:SetAttribute("Ms", if frames > 0 then math.round(spent / frames * 1e6) / 1e3 else 0)
		script:SetAttribute("Trees", #active)
		script:SetAttribute("Parts", parts)
		spent, frames, statClock = 0, 0, 0
	end
end)
