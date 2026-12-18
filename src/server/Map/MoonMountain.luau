--!strict
-- Dresses the mountains that ring Moonmere's lake, thickest round the harbour cove: pine woods in clumps on the slopes,
-- violet blossom on the gentler shoulders, boulders and vines on the steep faces with moss where rock meets wood,
-- slow mist on the flanks, and a mountain shrine on a ledge above the cove with a lantern-lit approach.
-- Called from MoonVibeBuild.build; everything goes into MoonVibe.Mountain.
local MoonMountain = {}

local ROCKS = { "RockA", "RockB", "RockC" }
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

function MoonMountain.build(o: any): { [string]: number }
	local put = o.put
	local rng: Random = o.rng
	local Streets = o.streets
	local centre: Vector3 = o.centre
	local cove: Vector3 = o.cove
	local terrain = workspace.Terrain
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { terrain }
	local near = OverlapParams.new()
	near.FilterType = Enum.RaycastFilterType.Exclude
	near.FilterDescendantsInstances = { terrain }
	local counts = { pines = 0, blossom = 0, rocks = 0, vines = 0, moss = 0, mist = 0, shrine = 0 }
	local taken: { [number]: boolean } = {}

	local function take(p: Vector3, cell: number, salt: number): boolean
		local key = (math.floor(p.X / cell) + 5000) * 20000 + math.floor(p.Z / cell) + 5000 + salt * 400000000
		if taken[key] then
			return false
		end
		taken[key] = true
		return true
	end

	local function clearOf(p: Vector3, r: number): boolean
		if Streets.onStreet(p, r + 4) or Streets.inBox(p, r + 3) or Streets.inZone(p, r + 2) then
			return false
		end
		return #workspace:GetPartBoundsInRadius(p + Vector3.new(0, 3, 0), r, near) == 0
	end

	local bounds: { { Vector3 } } = o.bounds or {}
	local function inTown(p: Vector3): boolean
		for _, b in bounds do
			if p.X > b[1].X - 20 and p.X < b[2].X + 20 and p.Z > b[1].Z - 20 and p.Z < b[2].Z + 20 then
				return true
			end
		end
		return false
	end
	local mossCells: { Vector3 } = {}
	-- in the cove the mid slopes are bare rock: those faces green over too, the steep crags stay stone
	local rockMoss: { Vector3 } = {}
	local ledges: { { any } } = {}
	local done = 0
	for gx = -1500, 1500, 9 do
		for gz = -1500, 1500, 9 do
			local x, z = centre.X + gx + rng:NextNumber(-3, 3), centre.Z + gz + rng:NextNumber(-3, 3)
			local r = math.sqrt(gx * gx + gz * gz)
			if r < 560 or r > 1560 then
				continue
			end
			done += 1
			if done % 1500 == 0 then
				task.wait()
			end
			local hit = workspace:Raycast(Vector3.new(x, 700, z), Vector3.new(0, -800, 0), rays)
			if not hit or hit.Material == Enum.Material.Water or hit.Position.Y < 16 then
				continue
			end
			local p = hit.Position
			if inTown(p) then
				continue
			end
			local ny = hit.Normal.Y
			local dc = (flat(p) - flat(cove)).Magnitude
			-- the cove's mountain gets the full wood; the far ring a thinner one, still never bare
			local density = if dc < 700 then 0.55 elseif dc < 1000 then 0.24 else 0.13
			local wooded = if dc < 700 then 0.4 else 0.52
			local clump = math.noise(x / 85, z / 85, 3.3) + 0.35 * math.noise(x / 30, z / 30, 9.1)
			if ny > 0.6 and p.Y > 40 and p.Y < 140 and dc < 600 and dc > 150 then
				table.insert(ledges, { p, dc })
			end
			if ny > wooded and clump > -0.12 and rng:NextNumber() < density then
				if take(p, 13, 1) and clearOf(p, 4) then
					local roll = rng:NextNumber()
					local lean = flat(hit.Normal)
					local yaw = if lean.Magnitude > 0.05 then math.atan2(-lean.X, -lean.Z) else rng:NextNumber(0, 6.28)
					if roll < 0.12 and ny > 0.75 then
						put(
							"Mountain",
							"Sakura",
							p - Vector3.new(0, 0.6, 0),
							rng:NextNumber(0, 6.28),
							rng:NextNumber(0.9, 1.4)
						)
						counts.blossom += 1
					else
						put(
							"Mountain",
							if ny < 0.72 or roll < 0.4 then "MPineB" else "MPine",
							p - Vector3.new(0, 0.8, 0),
							yaw + rng:NextNumber(-0.4, 0.4),
							rng:NextNumber(0.7, 1.25)
						)
						counts.pines += 1
					end
					if rng:NextNumber() < 0.35 then
						local q = p + Vector3.new(rng:NextNumber(-5, 5), 0, rng:NextNumber(-5, 5))
						local under = workspace:Raycast(q + Vector3.new(0, 20, 0), Vector3.new(0, -40, 0), rays)
						if under then
							put(
								"Mountain",
								({ "BushA", "BushB", "BushB", "FlowersP" })[rng:NextInteger(1, 4)],
								under.Position,
								rng:NextNumber(0, 6.28),
								rng:NextNumber(0.8, 1.3)
							)
						end
					end
				end
			elseif ny <= wooded and ny > 0.18 then
				if rng:NextNumber() < 0.6 * density and take(p, 22, 2) and clearOf(p, 6) then
					local k = rng:NextNumber(1.6, 3.4)
					put(
						"Mountain",
						ROCKS[rng:NextInteger(1, 3)],
						p - Vector3.new(0, 2.6 * k, 0) - flat(hit.Normal) * 2,
						rng:NextNumber(0, 6.28),
						k
					)
					counts.rocks += 1
				elseif rng:NextNumber() < 0.8 * density and take(p, 14, 3) and clearOf(p, 3) then
					local down = -flat(hit.Normal)
					if down.Magnitude > 0.05 then
						put(
							"Mountain",
							if rng:NextNumber() < 0.5 then "VinesA" else "VinesB",
							p + Vector3.new(0, 3, 0) + flat(hit.Normal).Unit * 0.8,
							math.atan2(-down.X, -down.Z) + math.pi / 2,
							rng:NextNumber(1.2, 2.2)
						)
						counts.vines += 1
					end
				end
			end
			-- moss where the cliffs soften into the woods: grass and bare ground on mid slopes turn mossy
			if ny > 0.4 and ny < 0.85 and (clump > 0.1 or (dc < 700 and clump > -0.25)) then
				table.insert(mossCells, Vector3.new(p.X, p.Y, p.Z))
				if dc < 700 then
					table.insert(rockMoss, p)
				end
			end
		end
	end
	for i, p in mossCells do
		local lo = Vector3.new(math.floor(p.X / 4) * 4 - 4, math.floor(p.Y / 4) * 4 - 8, math.floor(p.Z / 4) * 4 - 4)
		local region = Region3.new(lo, lo + Vector3.new(12, 16, 12))
		for _, from in { Enum.Material.Grass, Enum.Material.Ground, Enum.Material.Mud } do
			terrain:ReplaceMaterial(region, 4, from, Enum.Material.LeafyGrass)
		end
		counts.moss += 1
		if i % 300 == 0 then
			task.wait()
		end
	end
	for i, p in rockMoss do
		local lo = Vector3.new(math.floor(p.X / 4) * 4 - 4, math.floor(p.Y / 4) * 4 - 8, math.floor(p.Z / 4) * 4 - 4)
		terrain:ReplaceMaterial(
			Region3.new(lo, lo + Vector3.new(12, 16, 12)),
			4,
			Enum.Material.Rock,
			if i % 3 == 0 then Enum.Material.Grass else Enum.Material.LeafyGrass
		)
		if i % 300 == 0 then
			task.wait()
		end
	end

	-- the cove's walls are near vertical, so a downward scan never touches them: cast outwards from the cove instead and
	-- streak the faces with moss, hang vines and let a few pines grow from rock shelves
	local faces = 0
	for _, origin in { cove, cove + Vector3.new(260, 0, 170), cove + Vector3.new(-200, 0, 120) } do
		for y = 22, 250, 12 do
			for b = 0, 359, 1.5 do
				local a = math.rad(b + rng:NextNumber(-0.6, 0.6))
				local from = Vector3.new(origin.X, y, origin.Z)
				local hit = workspace:Raycast(from, Vector3.new(math.cos(a), 0, math.sin(a)) * 650, rays)
				if not hit or hit.Material == Enum.Material.Water or math.abs(hit.Normal.Y) > 0.45 then
					continue
				end
				faces += 1
				if faces % 400 == 0 then
					task.wait()
				end
				local p, n = hit.Position, flat(hit.Normal)
				if n.Magnitude < 0.1 then
					continue
				end
				n = n.Unit
				local band = math.noise(p.X / 46, p.Y / 16, p.Z / 46)
				if band > 0.12 then
					local lo = Vector3.new(
						math.floor(p.X / 4) * 4 - 4,
						math.floor(p.Y / 4) * 4 - 4,
						math.floor(p.Z / 4) * 4 - 4
					)
					terrain:ReplaceMaterial(
						Region3.new(lo, lo + Vector3.new(12, 8, 12)),
						4,
						Enum.Material.Rock,
						Enum.Material.LeafyGrass
					)
					counts.moss += 1
				elseif band < -0.3 then
					local lo = Vector3.new(
						math.floor(p.X / 4) * 4 - 4,
						math.floor(p.Y / 4) * 4 - 4,
						math.floor(p.Z / 4) * 4 - 4
					)
					terrain:ReplaceMaterial(
						Region3.new(lo, lo + Vector3.new(12, 8, 12)),
						4,
						Enum.Material.Rock,
						Enum.Material.Slate
					)
				end
				local roll = rng:NextNumber()
				if roll < 0.2 and take(p, 10, 4) and clearOf(p, 3) then
					put(
						"Mountain",
						if rng:NextNumber() < 0.5 then "VinesA" else "VinesB",
						p + n * 0.6,
						math.atan2(n.X, n.Z) + math.pi / 2,
						rng:NextNumber(1.6, 2.8)
					)
					counts.vines += 1
				elseif roll < 0.26 and band > -0.1 and take(p, 24, 5) and clearOf(p + n * 4, 4) then
					local k = rng:NextNumber(1.1, 1.6)
					put(
						"Mountain",
						ROCKS[rng:NextInteger(1, 3)],
						p + n * 1.5 - Vector3.new(0, 3 * k, 0),
						rng:NextNumber(0, 6.28),
						k
					)
					put(
						"Mountain",
						"MPineB",
						p + n * 3 + Vector3.new(0, 0.5, 0),
						math.atan2(n.X, n.Z),
						rng:NextNumber(0.6, 0.85)
					)
					counts.rocks += 1
					counts.pines += 1
				end
			end
		end
	end

	-- slow mist lying along the flanks above the cove and round the ring
	local folder: Instance = Streets.group("Mountain")
	for i = 1, 16 do
		local a = rng:NextNumber(0, 6.28)
		local landward = flat(cove - centre).Unit
		local across = Vector3.new(-landward.Z, 0, landward.X)
		local base = if i <= 9
			then cove + landward * rng:NextNumber(60, 420) + across * rng:NextNumber(-300, 300)
			else centre + Vector3.new(math.cos(a), 0, math.sin(a)) * rng:NextNumber(950, 1350)
		local hit = workspace:Raycast(Vector3.new(base.X, 700, base.Z), Vector3.new(0, -800, 0), rays)
		if not hit or hit.Material == Enum.Material.Water or hit.Position.Y < 30 then
			continue
		end
		local veil = Instance.new("Part")
		veil.Name = "Mist"
		veil.Anchored = true
		veil.CanCollide = false
		veil.CanQuery = false
		veil.CanTouch = false
		veil.Transparency = 1
		veil.Size = Vector3.new(90, 4, 90)
		veil.CFrame = CFrame.new(hit.Position + Vector3.new(0, 14, 0))
		local e = Instance.new("ParticleEmitter")
		e.Texture = SMOKE
		e.Rate = 1.2
		e.Lifetime = NumberRange.new(14, 20)
		e.Size = NumberSequence.new(28, 55)
		e.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.3, 0.88),
			NumberSequenceKeypoint.new(1, 1),
		})
		e.Color = ColorSequence.new(Color3.fromRGB(196, 204, 236))
		e.LightInfluence = 0.8
		e.Speed = NumberRange.new(0.4, 1.2)
		e.SpreadAngle = Vector2.new(180, 10)
		e.Rotation = NumberRange.new(0, 360)
		e.RotSpeed = NumberRange.new(-3, 3)
		e.Parent = veil
		veil.Parent = folder
		counts.mist += 1
	end

	-- a mountain shrine on a ledge above the cove: gate, shrine, a lantern-lit approach paved in stone
	table.sort(ledges, function(a, b)
		return a[2] < b[2]
	end)
	for _, l in ledges do
		local p: Vector3 = l[1]
		local toLake = flat(centre - p).Unit
		local ok = true
		for d = -10, 16, 4 do
			for s = -6, 6, 6 do
				local q = p + toLake * d + Vector3.new(-toLake.Z, 0, toLake.X) * s
				local h = workspace:Raycast(Vector3.new(q.X, p.Y + 30, q.Z), Vector3.new(0, -60, 0), rays)
				if
					not h
					or math.abs(h.Position.Y - p.Y) > 7
					or h.Material == Enum.Material.Water
					or Streets.onStreet(h.Position, 8)
					or Streets.inBox(h.Position, 6)
				then
					ok = false
				end
			end
		end
		if not ok then
			continue
		end
		local yaw = math.atan2(toLake.X, toLake.Z)
		local pad = CFrame.new(p) * CFrame.Angles(0, yaw, 0)
		terrain:FillBlock(pad * CFrame.new(0, -9, 3), Vector3.new(26, 18, 40), Enum.Material.Rock)
		terrain:FillBlock(pad * CFrame.new(0, -0.5, 3), Vector3.new(24, 1, 38), Enum.Material.LeafyGrass)
		terrain:FillBlock(pad * CFrame.new(0, -0.5, 3), Vector3.new(7, 1.2, 36), Enum.Material.Cobblestone)
		terrain:FillBlock(pad * CFrame.new(0, 14, 3), Vector3.new(24, 28, 38), Enum.Material.Air)
		local sweep = OverlapParams.new()
		sweep.FilterType = Enum.RaycastFilterType.Include
		sweep.FilterDescendantsInstances = { folder }
		for _, part in workspace:GetPartBoundsInBox(pad * CFrame.new(0, 10, 3), Vector3.new(26, 24, 40), sweep) do
			local m = part:FindFirstAncestorOfClass("Model")
			if m and m.Parent == folder then
				m:Destroy()
			end
		end
		Streets.piece(
			"Mountain",
			"MShrine",
			CFrame.new(p - toLake * 8) * CFrame.Angles(0, yaw + math.pi, 0),
			Vector3.one * 1.1,
			16
		)
		local gate = Streets.piece(
			"Mountain",
			"MGate",
			CFrame.new(p + toLake * 12) * CFrame.Angles(0, yaw + math.pi, 0),
			Vector3.new(1.05, 1, 1),
			0
		)
		for _, s in { -1, 1 } do
			local side = Vector3.new(-toLake.Z, 0, toLake.X) * s * 5.5
			Streets.piece("Mountain", "MToro", CFrame.new(p + side) * CFrame.Angles(0, yaw, 0), Vector3.one, 14)
			Streets.piece(
				"Mountain",
				"MToro",
				CFrame.new(p + side + toLake * 9) * CFrame.Angles(0, yaw, 0),
				Vector3.one,
				0
			)
		end
		Streets.claim(p, 18, "shrine")
		counts.shrine = 1
		local store = game:GetService("ServerStorage")
		local old = store:FindFirstChild("HomelandOld") or Instance.new("Folder")
		old.Name = "HomelandOld"
		old.Parent = store
		local displaced = Instance.new("Folder")
		displaced.Name = "MoonShrinePathDisplaced"
		displaced.Parent = old
		local dressing = { folder }
		for _, name in { "Trees", "Greenery", "Cliffs" } do
			local f = o.root:FindFirstChild(name)
			if f then
				table.insert(dressing, f)
			end
		end
		local cove = workspace:FindFirstChild("MoonHarbour")
		local setting = cove and cove:FindFirstChild("Setting")
		local coveTrees = setting and setting:FindFirstChild("Trees")
		if coveTrees then
			table.insert(dressing, coveTrees)
		end
		local path = MoonMountain.shrinePath({ streets = Streets, gate = gate, displaced = displaced, dressing = dressing })
		counts.path = math.floor(path.length)
		break
	end
	return counts
end

-- the switchback path from the town up to the mountain shrine: stone flights with handrails on the steep legs, ramps
-- between, a retaining wall where the shelf cuts the bank and a rail where it drops away, stone lanterns along it.
-- The legs are laid across the slope below the shrine plateau, on the side that falls to the town.
local SHRINE_PATH = {
	-- { along the gate's facing, across toward the town, height below the gate }
	{ 14, 2, 0.5 },
	{ 8, 22, 10 },
	{ -30, 48, 16 },
	{ -2, 66, 32 },
	{ -34, 84, 38 },
	{ -6, 104, 47 },
	{ -22, 126, 51 },
	{ -20, 140, 0 / 0 },
}

-- the path's control points in the world, from the gate down to the street paving
function MoonMountain.shrinePoints(gate: Model): { Vector3 }
	local terrain = workspace.Terrain
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { terrain }
	local g = gate:GetPivot()
	local along = flat(g.LookVector).Unit
	local across = Vector3.new(-along.Z, 0, along.X)
	local function groundAt(p: Vector3): number
		local h = workspace:Raycast(Vector3.new(p.X, p.Y + 200, p.Z), Vector3.new(0, -500, 0), rays)
		return if h then h.Position.Y else p.Y
	end
	-- the town side is the one with paving below it; the other side of the ridge drops into the cove
	local function paved(dir: Vector3): number
		local n = 0
		for d = 100, 160, 10 do
			for o = -40, 0, 10 do
				local q = g.Position + dir * d + along * o
				local h = workspace:Raycast(Vector3.new(q.X, q.Y + 200, q.Z), Vector3.new(0, -500, 0), rays)
				if h and h.Material == Enum.Material.Cobblestone then
					n += 1
				end
			end
		end
		return n
	end
	local base = g.Position
	if paved(-across) > paved(across) then
		across = -across
	end
	local pts = {}
	for i, w in SHRINE_PATH do
		local q = base + along * w[1] + across * w[2]
		local y = base.Y - w[3]
		local foot = gate:GetAttribute("PathFoot")
		if i == #SHRINE_PATH and typeof(foot) == "Vector3" then
			q, y = foot, foot.Y
		elseif i == #SHRINE_PATH then
			-- finish on the nearest paving of the street below
			local best, bd = q, math.huge
			for dx = -24, 24, 4 do
				for dz = -24, 24, 4 do
					local c = q + Vector3.new(dx, 0, dz)
					local h = workspace:Raycast(Vector3.new(c.X, base.Y + 50, c.Z), Vector3.new(0, -200, 0), rays)
					if h and h.Material == Enum.Material.Cobblestone and (flat(h.Position - q)).Magnitude < bd then
						best, bd = h.Position, (flat(h.Position - q)).Magnitude
					end
				end
			end
			q = best
			y = groundAt(q)
		end
		-- a leg that already lands on the street paving ends the path there, with no hook back along the street
		if i == #SHRINE_PATH - 1 and typeof(gate:GetAttribute("PathFoot")) ~= "Vector3" then
			local h = workspace:Raycast(Vector3.new(q.X, base.Y + 50, q.Z), Vector3.new(0, -200, 0), rays)
			if h and h.Material == Enum.Material.Cobblestone then
				table.insert(pts, h.Position)
				break
			end
		end
		table.insert(pts, Vector3.new(q.X, y, q.Z))
	end
	return pts
end

function MoonMountain.clearCorridor(st: any, Streets: any, dressing: { Instance }, keep: Instance): number
	local moved = 0
	local half = st.width / 2 + 2
	for _, f in dressing do
		for _, m in f:GetDescendants() do
			if not m:IsA("Model") or m:FindFirstAncestorOfClass("Model") then
				continue
			end
			local p = m:GetPivot().Position
			for i = 1, #st.samples, 2 do
				local sm = st.samples[i]
				if (flat(sm.p - p)).Magnitude < half then
					local y = Streets.yAt(st, sm.s)
					if p.Y > y - 8 and p.Y < y + 6 then
						m.Parent = keep
						moved += 1
					end
					break
				end
			end
		end
		task.wait()
	end
	-- a tree's collision hull reaches well past its trunk: anything whose solid parts stand in the walking space goes too
	local solid = OverlapParams.new()
	solid.FilterType = Enum.RaycastFilterType.Include
	solid.FilterDescendantsInstances = dressing
	for i = 1, #st.samples, 2 do
		local sm = st.samples[i]
		local y = Streets.yAt(st, sm.s)
		local box = CFrame.lookAt(Vector3.new(sm.p.X, y + 3.2, sm.p.Z), Vector3.new(sm.p.X, y + 3.2, sm.p.Z) + sm.t)
		for _, part in workspace:GetPartBoundsInBox(box, Vector3.new(st.width - 1, 5, 2.5), solid) do
			if part.CanCollide then
				local m: Instance? = part
				local top: Instance? = nil
				while m and not table.find(dressing, m) do
					if m:IsA("Model") then
						top = m
					end
					m = m.Parent
				end
				if top and top.Parent then
					top.Parent = keep
					moved += 1
				end
			end
		end
		if i % 30 == 0 then
			task.wait()
		end
	end
	return moved
end

-- at the hairpins one leg's edge rail or wall can land across the next leg: those pieces step aside
function MoonMountain.pruneEdges(st: any, Streets: any, folders: { Instance }, keep: Instance): number
	local moved = 0
	local reach = st.width / 2 - 0.4
	for _, f in folders do
		for _, m in f:GetChildren() do
			if not m:IsA("Model") or (m.Name ~= "MRail" and m.Name ~= "WallA" and m.Name ~= "WallB" and m.Name ~= "MToro") then
				continue
			end
			local blocking = false
			for _, part in m:GetDescendants() do
				if part:IsA("BasePart") and part.CanCollide then
					local cf, size = part.CFrame, part.Size
					for i = 1, #st.samples, 1 do
						local sm = st.samples[i]
						local y = Streets.yAt(st, sm.s)
						local lp = cf:PointToObjectSpace(Vector3.new(sm.p.X, y + 2, sm.p.Z))
						local out = Vector3.new(math.max(math.abs(lp.X) - size.X / 2, 0), math.max(math.abs(lp.Y) - size.Y / 2, 0), math.max(math.abs(lp.Z) - size.Z / 2, 0))
						if out.Magnitude < (if m.Name == "MToro" then 1.2 else reach) and math.abs(lp.Y) < size.Y / 2 + 2.5 and y > (st.minY or -math.huge) then
							blocking = true
							break
						end
					end
				end
				if blocking then
					break
				end
			end
			if blocking then
				m.Parent = keep
				moved += 1
			end
		end
		task.wait()
	end
	return moved
end

function MoonMountain.shrinePath(o: any): { [string]: any }
	local Streets = o.streets
	local gate: Model = o.gate
	local pts = MoonMountain.shrinePoints(gate)
	local st = Streets.lay({ name = "ShrinePath", pts = pts, width = 8, lamps = 22, reach = { [1] = 2, [-1] = 2 } })
	Streets.shape(st)
	-- trees, rocks and bushes standing in the corridor step aside: they are kept in ServerStorage, not destroyed
	local moved = MoonMountain.clearCorridor(st, Streets, o.dressing, o.displaced)
	local line = {}
	for i = 1, #st.samples, 4 do
		local sm = st.samples[i]
		table.insert(line, string.format("%.1f,%.1f,%.1f", sm.p.X, Streets.yAt(st, sm.s), sm.p.Z))
	end
	-- a long line is not a valid attribute once the place loads, so it rides on a StringValue
	local pathLine = gate:FindFirstChild("PathLine") or Instance.new("StringValue")
	pathLine.Name = "PathLine";
	(pathLine :: StringValue).Value = table.concat(line, ";")
	pathLine.Parent = gate
	gate:SetAttribute("PathLine", nil)
	gate:SetAttribute("PathFoot", pts[#pts])
	local lo, hi = Vector3.new(math.huge, -24, math.huge), Vector3.new(-math.huge, 160, -math.huge)
	for _, p in pts do
		lo = Vector3.new(math.min(lo.X, p.X - 30), -24, math.min(lo.Z, p.Z - 30))
		hi = Vector3.new(math.max(hi.X, p.X + 30), 160, math.max(hi.Z, p.Z + 30))
	end
	Streets.level(lo, hi)
	Streets.paint(lo, hi)
	Streets.flights(st)
	Streets.edges(st)
	Streets.lamps(st, "MToro")
	local root = gate:FindFirstAncestorWhichIsA("Folder") and gate.Parent and gate.Parent.Parent
	local pruned = 0
	if root then
		local edgeFolders = {}
		for _, name in { "Walls", "Lamps" } do
			for _, f in root:GetChildren() do
				if f.Name == name then
					table.insert(edgeFolders, f)
				end
			end
		end
		st.minY = pts[#pts].Y + 1.5
		pruned = MoonMountain.pruneEdges(st, Streets, edgeFolders, o.displaced)
	end
	return { street = st, moved = moved, pruned = pruned, length = st.length, foot = pts[#pts], top = pts[1] }
end

return MoonMountain
