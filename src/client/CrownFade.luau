--!strict
-- crowns, hedges and bushes that lie round the eye or between it and somebody it has to see go away softly
-- (Rules/Crowns). CameraClear steps it. The parts are kept in ground cells, because no ray finds them.
-- Only LocalTransparencyModifier is written: TreeLod swaps by Transparency and TreeSway by CFrame, both go on as they
-- are. FloraCull hides far cells with the same modifier; what it has hidden is left alone, and when it writes to a part
-- that is faded here the part is its own again.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Crowns = require(Shared.Rules.Crowns)

-- the folders in each of these that have trees, hedges or bushes in them
local ROOTS = { "AsterGarden", "AsterSetPieces", "ElderVibe", "MoonVibe", "ForgeVibe", "ElderHarbour", "MoonHarbour" }
local FOLDERS: { [string]: boolean } = {
	Trees = true,
	Tree = true,
	Orchard = true,
	Hedges = true,
	Flora = true,
	LeafDensity = true,
	Mountain = true,
	Meadow = true,
	Greenery = true,
	Shore = true,
	Flanks = true,
	Setting = true,
	GateGreen = true,
}
local CELL = 48
local EVERY = 0.08

type Crown = { part: BasePart, kind: string, reach: number, cells: { number }, tree: Instance? }
type Fade = { now: number, goal: number, til: number, wrote: number }

local crowns: { [BasePart]: Crown } = {}
local cells: { [number]: { [Crown]: boolean } } = {}
-- the trunk and branch meshes of each tree
local woods: { [Instance]: { [BasePart]: boolean } } = {}
local fades: { [BasePart]: Fade } = {}
local kinds: { [string]: { [string]: string } } = {}

local CrownFade = {}

local function key(x: number, z: number): number
	return (math.floor(x / CELL) + 32768) * 65536 + math.floor(z / CELL) + 32768
end

local function kindOf(part: BasePart): string?
	local owner = if part.Parent then part.Parent.Name else ""
	local known = kinds[owner]
	if not known then
		known = {}
		kinds[owner] = known
	end
	local kind = known[part.Name]
	if not kind then
		kind = Crowns.kind(owner, part.Name) or ""
		known[part.Name] = kind
	end
	return if kind == "" then nil else kind
end

local function add(d: Instance)
	if not d:IsA("BasePart") or crowns[d] then
		return
	end
	local size = d.Size
	local kind = kindOf(d)
	if not kind or not Crowns.counts(size.X, size.Y, size.Z, d.CanCollide) then
		return
	end
	local crown: Crown = { part = d, kind = kind, reach = size.Magnitude / 2 + Crowns.EYE, cells = {} }
	crowns[d] = crown
	if kind == "wood" then
		local tree = d.Parent :: Instance
		local list = woods[tree] or {}
		list[d] = true
		woods[tree] = list
		crown.tree = tree
		return
	end
	local cf = d.CFrame
	local r, u, l, at = cf.RightVector * size.X, cf.UpVector * size.Y, cf.LookVector * size.Z, cf.Position
	local wide = (math.abs(r.X) + math.abs(u.X) + math.abs(l.X)) / 2 + Crowns.EYE
	local long = (math.abs(r.Z) + math.abs(u.Z) + math.abs(l.Z)) / 2 + Crowns.EYE
	for x = math.floor((at.X - wide) / CELL), math.floor((at.X + wide) / CELL) do
		for z = math.floor((at.Z - long) / CELL), math.floor((at.Z + long) / CELL) do
			local k = (x + 32768) * 65536 + z + 32768
			local cell = cells[k]
			if not cell then
				cell = {}
				cells[k] = cell
			end
			cell[crown] = true
			table.insert(crown.cells, k)
		end
	end
end

local function remove(d: Instance)
	local crown = crowns[d :: BasePart]
	if not crown then
		return
	end
	crowns[crown.part], fades[crown.part] = nil, nil
	local tree = crown.tree
	local list = tree and woods[tree]
	if tree and list then
		list[crown.part] = nil
		if not next(list) then
			woods[tree] = nil
		end
	end
	for _, k in crown.cells do
		local cell = cells[k]
		if cell then
			cell[crown] = nil
			if not next(cell) then
				cells[k] = nil
			end
		end
	end
end

local function watch(folder: Instance)
	folder.DescendantAdded:Connect(add)
	folder.DescendantRemoving:Connect(remove)
	local began = os.clock()
	for i, d in folder:GetDescendants() do
		-- it may have streamed out while this waited
		if d.Parent then
			add(d)
		end
		if i % 100 == 0 and os.clock() - began > 0.0015 then
			task.wait()
			began = os.clock()
		end
	end
end

local started = false
local function start()
	started = true
	local function root(found: Instance)
		if not table.find(ROOTS, found.Name) then
			return
		end
		local function folder(child: Instance)
			if FOLDERS[child.Name] then
				task.spawn(watch, child)
			end
		end
		found.ChildAdded:Connect(folder)
		for _, child in found:GetChildren() do
			folder(child)
		end
	end
	workspace.ChildAdded:Connect(root)
	for _, child in workspace:GetChildren() do
		root(child)
	end
end

local function want(part: BasePart, goal: number, now: number)
	local f = fades[part]
	if not f then
		if part.LocalTransparencyModifier >= 0.99 then
			return
		end
		f = { now = 0, goal = 0, til = 0, wrote = part.LocalTransparencyModifier }
		fades[part] = f
	end
	if goal >= f.goal or now > f.til then
		f.goal = goal
	end
	f.til = now + Crowns.WAIT
end

-- a ray hit this one on the way to the player. False when it is no part of a tree
function CrownFade.hide(part: BasePart, now: number): boolean
	local crown = crowns[part]
	if crown then
		want(part, Crowns.WOOD, now)
	end
	return crown ~= nil
end

local function measure(eye: Vector3, seen: { Vector3 }, now: number)
	local best: { [BasePart]: number } = {}
	-- how deep in the leaves of each tree
	local deep: { [Instance]: number } = {}
	local function test(at: Vector3, own: boolean)
		local cell = cells[key(at.X, at.Z)]
		if not cell then
			return
		end
		local more = if own then Crowns.EYE else Crowns.SIGHT
		for crown in cell do
			local part = crown.part
			if (part.Position - at).Magnitude > crown.reach then
				continue
			end
			local p, h = part.CFrame:PointToObjectSpace(at), part.Size / 2
			local depth = Crowns.depth(p.X, p.Y, p.Z, h.X + more, h.Y + more, h.Z + more)
			local goal = Crowns.goal(crown.kind, depth, own)
			if goal > (best[part] or 0.01) then
				best[part] = goal
			end
			local tree = part.Parent
			if crown.kind == "leaf" and tree and depth < (deep[tree] or 1) then
				deep[tree] = depth
			end
		end
	end
	test(eye, true)
	for _, point in seen do
		local way = point - eye
		for _, share in Crowns.shares(way.Magnitude) do
			test(eye + way * share, false)
		end
	end
	for tree, depth in deep do
		local goal = Crowns.goal("wood", depth, false)
		for part in if goal > 0.01 then woods[tree] or {} else {} do
			best[part] = goal
		end
	end
	for part, goal in best do
		want(part, goal, now)
	end
end

local since = 0
-- further than this between two frames is a warp or a ferry: what was faded there is put back at once
local JUMP = 60
local last = Vector3.zero
-- once a frame. seen are the points the eye must have a free view of
function CrownFade.step(dt: number, eye: Vector3, seen: { Vector3 })
	if not started then
		start()
	end
	local now = os.clock()
	if (eye - last).Magnitude > JUMP then
		for part in fades do
			part.LocalTransparencyModifier = 0
		end
		table.clear(fades)
		since = EVERY
	end
	last = eye
	since += dt
	if since >= EVERY then
		since = 0
		measure(eye, seen, now)
	end
	for part, f in fades do
		local is = part.LocalTransparencyModifier
		if math.abs(is - f.wrote) > 0.01 then
			-- FloraCull was here
			if is >= 0.99 then
				fades[part] = nil
				continue
			end
			f.wrote = is
		end
		if now > f.til then
			f.goal = 0
		end
		f.now = Crowns.step(f.now, f.goal, dt)
		local shown = Crowns.shown(f.now)
		if math.abs(shown - f.wrote) > 0.002 or (f.now == 0 and f.wrote ~= 0) then
			part.LocalTransparencyModifier = shown
			f.wrote = shown
		end
		if f.now == 0 and f.goal == 0 then
			fades[part] = nil
		end
	end
end

return CrownFade
