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
		Streets.piece(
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
		break
	end
	return counts
end

return MoonMountain
