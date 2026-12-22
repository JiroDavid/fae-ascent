--!strict
-- Stone quay edge along the Forge shore either side of the pier root. The bank there was a bare slope of asphalt
-- terrain running from the plateau (about y 8.4, the pier deck height) down into the sea at y 0. The waterline is
-- traced every SPAN studs; each piece is a cut-stone block whose face stands on that line and whose body runs back
-- into the plateau, topped with a cobble apron at deck height and a capstone along the edge. The pieces are plain
-- boxes, so each collider is the stone itself. Two flights of water steps run down the face so a swimmer can climb
-- out. Pieces that would touch the pier or any other part are left out, so the pier root keeps its own landing.
-- Rerunning removes the old quay first. Run from Studio: require(game.ServerScriptService.Server.Map.ForgeQuay).build()
local ForgeQuay = {}

ForgeQuay.X = { 1596, 1728 }
ForgeQuay.SEA_Z = -3120
ForgeQuay.SPAN = 6
-- the face stands where the bed reaches this height, so its foot is under water and no beach shows in front
ForgeQuay.FOOT = -1
ForgeQuay.TOP = 8.4
ForgeQuay.BOTTOM = -6
ForgeQuay.MAX_DEPTH = 22
ForgeQuay.STEP_RISE = 1.05
ForgeQuay.STEPS = 9
-- one flight of water steps on each side of the pier, somewhere in each of these x ranges
ForgeQuay.STAIR_SIDES = { { 1596, 1640 }, { 1656, 1728 } }

local BODY = Color3.fromRGB(110, 99, 98)
local COPE = Color3.fromRGB(128, 112, 108)
local PAVE = Color3.fromRGB(132, 118, 110)

local function terrainY(x: number, z: number, params: RaycastParams): number
	local hit = workspace:Raycast(Vector3.new(x, 200, z), Vector3.new(0, -300, 0), params)
	return if hit then hit.Position.Y else -100
end

local function part(name: string, size: Vector3, cf: CFrame, mat: Enum.Material, variant: string, colour: Color3): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.Material = mat
	p.MaterialVariant = variant
	p.Color = colour
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CastShadow = true
	return p
end

function ForgeQuay.build(opts: { root: Instance? }?): { pieces: number, skipped: number, steps: number }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local old = root:FindFirstChild("Quay")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Quay"
	-- in place from the start, so the water steps can see the stones they stand against
	folder.Parent = root

	local ground = RaycastParams.new()
	ground.FilterType = Enum.RaycastFilterType.Include
	ground.FilterDescendantsInstances = { workspace.Terrain }
	ground.IgnoreWater = true

	-- the waterline: walking inland (towards -Z) from the sea, the first point where the bed rises to FOOT
	local line: { Vector3 } = {}
	for x = ForgeQuay.X[1], ForgeQuay.X[2], ForgeQuay.SPAN do
		for z = ForgeQuay.SEA_Z, ForgeQuay.SEA_Z - 140, -1 do
			if terrainY(x, z, ground) >= ForgeQuay.FOOT then
				table.insert(line, Vector3.new(x, 0, z))
				break
			end
		end
	end

	local others = OverlapParams.new()
	others.FilterType = Enum.RaycastFilterType.Exclude
	others.FilterDescendantsInstances = { workspace.Terrain, folder }
	local res = { pieces = 0, skipped = 0, steps = 0 }
	local faces: { { a: Vector3, b: Vector3, n: Vector3 } } = {}
	for i = 1, #line - 1 do
		local a, b = line[i], line[i + 1]
		local t = (b - a).Unit
		local n = Vector3.new(t.Z, 0, -t.X)
		-- n must point inland (the -Z side)
		if n.Z > 0 then
			n = -n
		end
		local mid = (a + b) / 2
		local depth = ForgeQuay.MAX_DEPTH
		for d = 1, ForgeQuay.MAX_DEPTH do
			local q = mid + n * d
			if terrainY(q.X, q.Z, ground) >= ForgeQuay.TOP - 0.4 then
				depth = d + 1.5
				break
			end
		end
		local len = (b - a).Magnitude + 0.6
		-- alternate pieces sit 0.03 higher and 0.04 further out so the overlapping ends never share a face
		local lift = if i % 2 == 0 then 0.03 else 0
		local top = ForgeQuay.TOP + lift
		local h = top - 0.6 - ForgeQuay.BOTTOM
		local basis = CFrame.fromMatrix(Vector3.zero, t, Vector3.yAxis, -n)
		mid -= n * (lift * 4 / 3)
		local centre = mid + n * (depth / 2)
		local body = part(
			"QuayStone",
			Vector3.new(len, h, depth),
			basis + Vector3.new(centre.X, ForgeQuay.BOTTOM + h / 2, centre.Z),
			Enum.Material.Brick,
			"FA_stone",
			BODY
		)
		local pave = part(
			"QuayPave",
			Vector3.new(len, 0.6, depth - 1.4),
			basis + Vector3.new(centre.X, top - 0.3, centre.Z) + n * 0.7,
			Enum.Material.Cobblestone,
			"FA_cobble",
			PAVE
		)
		-- the capstone sits on the block, 0.3 proud of the apron and 0.3 over the face
		local copeAt = mid + n * 0.6
		local cope = part(
			"QuayCope",
			Vector3.new(len, 0.9, 1.8),
			basis + Vector3.new(copeAt.X, top - 0.15, copeAt.Z),
			Enum.Material.Brick,
			"FA_stone",
			COPE
		)
		local clash = false
		for _, p in { body, pave, cope } do
			if #workspace:GetPartBoundsInBox(p.CFrame, p.Size + Vector3.new(0.4, 0, 0.4), others) > 0 then
				clash = true
				break
			end
		end
		if clash then
			res.skipped += 1
			body:Destroy()
			pave:Destroy()
			cope:Destroy()
			continue
		end
		local m = Instance.new("Model")
		m.Name = "QuayPiece"
		body.Parent, pave.Parent, cope.Parent = m, m, m
		m.Parent = folder
		res.pieces += 1
		table.insert(faces, { a = a, b = b, n = n })
	end

	-- water steps: a flight running down the face from the capstone, each step set against the piece of wall
	-- behind it so the flight follows the curve of the quay. On each side of the pier the first start (west to east,
	-- either direction) where every step clears the wall and stands within 1.2 studs of it gets the flight.
	local wallOnly = RaycastParams.new()
	wallOnly.FilterType = Enum.RaycastFilterType.Include
	wallOnly.FilterDescendantsInstances = { folder }
	-- runs of touching wall pieces, so a flight never crosses the gap at the pier
	local runs: { { { a: Vector3, b: Vector3, n: Vector3 } } } = {}
	for _, f in faces do
		local last = runs[#runs]
		if last and last[#last].b == f.a then
			table.insert(last, f)
		else
			table.insert(runs, { f })
		end
	end
	local function at(run: { { a: Vector3, b: Vector3, n: Vector3 } }, d: number): { a: Vector3, b: Vector3, n: Vector3, p: Vector3 }?
		for _, f in run do
			local len = (f.b - f.a).Magnitude
			if d >= 0 and d <= len then
				return { a = f.a, b = f.b, n = f.n, p = f.a + (f.b - f.a).Unit * d }
			end
			d -= len
		end
		return nil
	end
	local function tryFlight(run: { { a: Vector3, b: Vector3, n: Vector3 } }, d0: number, dir: number): Model?
		local flight = Instance.new("Model")
		flight.Name = "QuayWaterSteps"
		local stepCheck = OverlapParams.new()
		stepCheck.FilterType = Enum.RaycastFilterType.Exclude
		stepCheck.FilterDescendantsInstances = { workspace.Terrain, flight }
		for s = 1, ForgeQuay.STEPS do
			local here = at(run, d0 + dir * ((s - 1) * 2.2 + 1.1))
			if not here then
				flight:Destroy()
				return nil
			end
			local t = (here.b - here.a).Unit
			local basis = CFrame.fromMatrix(Vector3.zero, t, Vector3.yAxis, -here.n)
			local top = ForgeQuay.TOP - s * ForgeQuay.STEP_RISE
			local h = top - ForgeQuay.BOTTOM
			local c = here.p - here.n * 2.3
			local step = part(
				"QuayStep",
				Vector3.new(2.2, h, 4.4),
				basis + Vector3.new(c.X, ForgeQuay.BOTTOM + h / 2, c.Z),
				Enum.Material.Brick,
				"FA_stone",
				COPE
			)
			step.Parent = flight
			-- shrunk 0.1 so the face it stands against does not count, but a bend of the wall into it does
			if #workspace:GetPartBoundsInBox(step.CFrame, step.Size - Vector3.new(0.1, 0.1, 0.1), stepCheck) > 0 then
				flight:Destroy()
				return nil
			end
			for _, k in { -0.45, 0.45 } do
				local edge = step.CFrame * Vector3.new(k * 2.2, h / 2 - 0.3, -2.2)
				if not workspace:Raycast(edge, here.n * 1.2, wallOnly) then
					flight:Destroy()
					return nil
				end
			end
		end
		return flight
	end
	for _, side in ForgeQuay.STAIR_SIDES do
		local made: Model? = nil
		for _, run in runs do
			local total = 0
			for _, f in run do
				total += (f.b - f.a).Magnitude
			end
			if made or run[1].a.X < side[1] or run[#run].b.X > side[2] then
				continue
			end
			for d0 = 0, total, 1 do
				for _, dir in { 1, -1 } do
					made = made or tryFlight(run, d0, dir)
				end
				if made then
					break
				end
			end
		end
		if made then
			made.Parent = folder
			res.steps += 1
		end
	end

	return res
end

return ForgeQuay
