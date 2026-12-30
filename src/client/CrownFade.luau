--!strict
-- crowns, hedges and bushes that lie round the eye or between it and somebody it has to see go away softly
-- (Rules/Crowns). CameraClear steps it. The parts are kept in ground cells, because no ray finds them.
-- Only LocalTransparencyModifier is written: TreeLod swaps by Transparency and TreeSway by CFrame, both go on as they
-- are. FloraCull hides far cells with the same modifier; what it has hidden is left alone, and when it writes to a part
-- that is faded here the part is its own again.
local CollectionService = game:GetService("CollectionService")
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
	Canopy = true,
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

-- what big wood takes up: the axis of a trunk with its girth, or a box. Set by the builders (Map/InfectedBuild), so
-- nothing has to be queryable and an eye inside of it is found as well
type Volume = {
	tree: Instance,
	a: { number }?,
	b: { number }?,
	girth: number,
	box: BasePart?,
	cells: { number },
}
local volumes: { [Instance]: Volume } = {}
local around: { [number]: { [Volume]: boolean } } = {}
-- trees with a trunk: the boxes of their meshes are full of branches and air, only the trunk itself counts
local shaped: { [Instance]: boolean } = {}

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

local function shape(d: Instance)
	if volumes[d] then
		return
	end
	local v: Volume
	local low: Vector3, high: Vector3
	local girth = d:GetAttribute("Girth")
	local foot, top = d:GetAttribute("Foot"), d:GetAttribute("Top")
	if type(girth) == "number" and typeof(foot) == "Vector3" and typeof(top) == "Vector3" then
		v = { tree = d, a = { foot.X, foot.Y, foot.Z }, b = { top.X, top.Y, top.Z }, girth = girth, cells = {} }
		low, high = foot:Min(top), foot:Max(top)
	elseif d:IsA("BasePart") and d:GetAttribute("Wood") and d.Parent then
		v = { tree = d.Parent, girth = 0, box = d, cells = {} }
		local half = d.Size.Magnitude / 2
		low, high = d.Position - Vector3.one * half, d.Position + Vector3.one * half
	else
		return
	end
	volumes[d] = v
	if v.a then
		shaped[v.tree] = true
	end
	local more = v.girth + Crowns.PROBE
	for x = math.floor((low.X - more) / CELL), math.floor((high.X + more) / CELL) do
		for z = math.floor((low.Z - more) / CELL), math.floor((high.Z + more) / CELL) do
			local k = (x + 32768) * 65536 + z + 32768
			local cell = around[k]
			if not cell then
				cell = {}
				around[k] = cell
			end
			cell[v] = true
			table.insert(v.cells, k)
		end
	end
end

local function unshape(d: Instance)
	local v = volumes[d]
	if not v then
		return
	end
	volumes[d] = nil
	if v.a then
		shaped[v.tree] = nil
	end
	for _, k in v.cells do
		local cell = around[k]
		if cell then
			cell[v] = nil
			if not next(cell) then
				around[k] = nil
			end
		end
	end
end

local function add(d: Instance)
	shape(d)
	if not d:IsA("BasePart") or crowns[d] then
		return
	end
	local size = d.Size
	local kind = kindOf(d)
	local bush = d.Parent ~= nil and Crowns.bush(d.Parent.Name)
	if not kind or not Crowns.counts(size.X, size.Y, size.Z, d.CanCollide, bush) then
		return
	end
	local crown: Crown = { part = d, kind = kind, reach = size.Magnitude / 2 + Crowns.EYE, cells = {} }
	crowns[d] = crown
	if kind == "wood" or kind == "thick" then
		local tree = d.Parent :: Instance
		local list = woods[tree] or {}
		list[d] = true
		woods[tree] = list
		crown.tree = tree
		-- city wood is found through its leaves, the thick wood of the kits by itself as well
		if kind == "wood" then
			return
		end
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
	unshape(d)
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

local watched: { [Instance]: boolean } = setmetatable({}, { __mode = "k" }) :: any
local function watch(folder: Instance)
	if watched[folder] then
		return
	end
	watched[folder] = true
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
		if Crowns.whole(found.Name) then
			task.spawn(watch, found)
			return
		end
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
	CollectionService:GetInstanceAddedSignal(Crowns.TAG):Connect(watch)
	for _, folder in CollectionService:GetTagged(Crowns.TAG) do
		task.spawn(watch, folder)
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

-- beside the middle of the body, or a trunk that covers half of him is missed
local SIDE, FEET = 1.4, 2
-- studs between two places looked at along a way, for boxes
local STRIDE = 1.2

local function numbers(v: Vector3): { number }
	return { v.X, v.Y, v.Z }
end

local function inside(part: BasePart, at: Vector3, share: number, more: number): boolean
	local p, h = part.CFrame:PointToObjectSpace(at), part.Size * share / 2
	return Crowns.inBox(p.X, p.Y, p.Z, h.X, h.Y, h.Z, more)
end

-- whether the way from the eye to a place goes through a box; what he leans on, the last stud, does not count
local function through(part: BasePart, eye: Vector3, way: Vector3, far: number, share: number): boolean
	if (part.Position - eye).Magnitude > far + part.Size.Magnitude / 2 then
		return false
	end
	for i = 1, math.floor((far - 1) / STRIDE) do
		if inside(part, eye + way * (i * STRIDE / far), share, 0) then
			return true
		end
	end
	return false
end

-- big wood in front of somebody, beside the lens or round it
local function thick(eye: Vector3, seen: { Vector3 }, best: { [BasePart]: number })
	local right = workspace.CurrentCamera.CFrame.RightVector
	local samples = table.clone(seen)
	table.insert(samples, seen[1] + right * SIDE)
	table.insert(samples, seen[1] - right * SIDE)
	table.insert(samples, seen[1] - Vector3.yAxis * FEET)
	local function fade(tree: Instance, goal: number)
		for part in woods[tree] or {} do
			best[part] = math.max(best[part] or 0, goal)
		end
	end
	local at = numbers(eye)
	local done: { [any]: boolean } = {}
	for _, point in samples do
		local way = point - eye
		local far = way.Magnitude
		if far < 1.5 then
			continue
		end
		local short = numbers(eye + way * ((far - 1) / far))
		for _, place in { eye, eye + way / 2, point } do
			local k = key(place.X, place.Z)
			for v in around[k] or {} do
				local a, b, box = v.a, v.b, v.box
				if a and b then
					if not done[v] and Crowns.gap(at, at, a, b) < v.girth + Crowns.PROBE then
						done[v] = true
						fade(v.tree, Crowns.NEAR)
					elseif Crowns.gap(at, short, a, b) < v.girth then
						fade(v.tree, Crowns.BIG)
					end
				elseif box then
					if not done[v] and inside(box, eye, 1, Crowns.PROBE) then
						done[v] = true
						fade(v.tree, Crowns.NEAR)
					elseif through(box, eye, way, far, 1) then
						fade(v.tree, Crowns.BIG)
					end
				end
			end
			-- planks, roots and arches reach far past any box of their piece
			for crown in cells[k] or {} do
				local part = crown.part
				if crown.kind ~= "thick" or (crown.tree and shaped[crown.tree]) then
					continue
				end
				if not done[part] and inside(part, eye, Crowns.CORE, Crowns.PROBE) then
					done[part] = true
					best[part] = Crowns.NEAR
				elseif through(part, eye, way, far, Crowns.CORE) then
					best[part] = math.max(best[part] or 0, Crowns.BIG)
				end
			end
		end
	end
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
			if crown.kind == "thick" or (part.Position - at).Magnitude > crown.reach then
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
	local view = workspace.CurrentCamera.CFrame
	local ahead = eye + view.LookVector * Crowns.AHEAD
	local aside = view.RightVector * Crowns.ASIDE
	for _, point in { ahead + aside, ahead - aside, ahead + view.UpVector * Crowns.ABOVE, seen[1] + Vector3.yAxis * 2 } do
		local way = point - eye
		for _, share in Crowns.shares(way.Magnitude) do
			test(eye + way * share, false)
		end
		test(point, false)
	end
	for tree, depth in deep do
		local goal = Crowns.goal("wood", depth, false)
		for part in if goal > 0.01 then woods[tree] or {} else {} do
			best[part] = goal
		end
	end
	thick(eye, seen, best)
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
