--!strict
-- Elderwood finishing passes run after the sylvan houses (ElderVibeBuild.build calls run()):
-- lakeside(): three more Melodin terrace houses along WillowWalk in Lakeside, copied from the quarter's own terraces
-- (pink cloth, cream and gold stay in this quarter only). Each copy is turned about its door to face the street,
-- set on the ground at the door, the terrain inside its walls is cut down to the floor, a fieldstone plinth fills
-- under it where the bank falls away, and loose flora, trees and rocks inside its walls go to
-- ServerStorage.HomelandOld.LakesideFillCleared. The terrain each copy touched is kept in LakesideFillTerrainV1.
local ServerStorage = game:GetService("ServerStorage")

local ElderDress = {}

local LOOSE = { Flora = true, Rocks = true, LeafDensity = true, Props = true, Trees = true }

-- source type, the source's door (to find it), the new door and the way it faces
local LAKE_SPOTS = {
	{ src = "ETerrace", near = Vector3.new(-5098, 64.5, 214), door = Vector2.new(-5199, 216), out = Vector3.new(0, 0, -1) },
	{ src = "ETerrace", near = Vector3.new(-5136, 62.6, 214), door = Vector2.new(-5303, 225), out = Vector3.new(0, 0, -1) },
	{ src = "ETerrace", near = Vector3.new(-5062, 65.4, 218), door = Vector2.new(-5026, 218), out = Vector3.new(0, 0, -1) },
}

local terrainOnly = RaycastParams.new()
terrainOnly.FilterType = Enum.RaycastFilterType.Include
terrainOnly.FilterDescendantsInstances = { workspace.Terrain }

local function ground(x: number, z: number, from: number): number?
	local hit = workspace:Raycast(Vector3.new(x, from + 30, z), Vector3.new(0, -80, 0), terrainOnly)
	return hit and hit.Position.Y
end

local function folder(name: string): Folder
	local store = ServerStorage:FindFirstChild("HomelandOld") :: Instance
	local f = store:FindFirstChild(name) :: Folder?
	if not f then
		local nf = Instance.new("Folder")
		nf.Name = name
		nf.Parent = store
		f = nf
	end
	return f :: Folder
end

local function sourceHouse(houses: Instance, name: string, near: Vector3): Model?
	local best, dist = nil, 12
	for _, h in houses:GetChildren() do
		local d = h:GetAttribute("Door")
		if h:IsA("Model") and h.Name == name and not h:GetAttribute("LakesideFill") and typeof(d) == "Vector3" then
			local m = (d - near).Magnitude
			if m < dist then
				best, dist = h, m
			end
		end
	end
	return best
end

function ElderDress.lakeside(root: Instance): { [string]: any }
	local houses = root:FindFirstChild("Houses") :: Instance
	local doors = root:FindFirstChild("Doors")
	local res = { placed = 0, skipped = {} :: { string }, cleared = 0 }
	local aside = folder("LakesideFillCleared")
	local terrBack = folder("LakesideFillTerrainV1")
	local index = 0
	for _, d in if doors then doors:GetChildren() else {} do
		index = math.max(index, (d:GetAttribute("Index") or 0) :: number)
	end
	for _, s in LAKE_SPOTS do
		local key = string.format("%d,%d", s.door.X, s.door.Y)
		local done = false
		for _, h in houses:GetChildren() do
			local d = h:GetAttribute("Door")
			if h:GetAttribute("LakesideFill") and typeof(d) == "Vector3" and (Vector2.new(d.X, d.Z) - s.door).Magnitude < 1 then
				done = true
			end
		end
		local src = sourceHouse(houses, s.src, s.near)
		local gy = ground(s.door.X, s.door.Y - 2, s.near.Y + 20)
		if done or not src or not gy then
			table.insert(res.skipped, key .. (if done then " done" else " no source or ground"))
			continue
		end
		local src0 = src :: Model
		local oldPiv, oldDoor, oldOut = src0:GetPivot(), src0:GetAttribute("Door") :: Vector3, src0:GetAttribute("Out") :: Vector3
		local doorY = (gy :: number) + 0.1
		local turn = math.atan2(-s.out.X, -s.out.Z) - math.atan2(-oldOut.X, -oldOut.Z)
		local T = CFrame.new(s.door.X, doorY, s.door.Y) * CFrame.Angles(0, turn, 0) * CFrame.new(-oldDoor)
		local c = src0:Clone()
		c:PivotTo(T * oldPiv)
		local nd, no = T * oldDoor, (T - T.Position) * oldOut
		c:SetAttribute("Door", nd)
		c:SetAttribute("Out", no)
		c:SetAttribute("LakesideFill", true)
		-- anything solid inside the walls other than loose dressing means the spot is taken
		local q = OverlapParams.new()
		q.FilterType = Enum.RaycastFilterType.Exclude
		q.FilterDescendantsInstances = { workspace.Terrain, src0 }
		local loose: { [Instance]: string } = {}
		local solid: string? = nil
		for _, col in c:GetChildren() do
			if col:IsA("BasePart") and col.Name == "Collider" then
				for _, p in workspace:GetPartBoundsInBox(col.CFrame, col.Size - Vector3.new(0.2, 0.2, 0.2), q) do
					if (p.CanCollide or p.Transparency < 1) and p:IsDescendantOf(root) then
						local top: Instance = p
						while top.Parent and top.Parent ~= root and (top.Parent :: Instance).Parent ~= root do
							top = top.Parent :: Instance
						end
						local grp = if top.Parent then (top.Parent :: Instance).Name else "?"
						if LOOSE[grp] then
							loose[top] = grp
						else
							solid = grp .. "." .. top.Name
						end
					end
				end
			end
		end
		if solid then
			c:Destroy()
			table.insert(res.skipped, key .. " blocked by " .. (solid :: string))
			continue
		end
		for m, grp in loose do
			m:SetAttribute("FromGroup", grp)
			m:SetAttribute("ForHouse", key)
			m.Parent = aside
			res.cleared += 1
		end
		local stone = c:FindFirstChild("Stone") :: BasePart
		local rot = stone.CFrame - stone.Position
		local fx, fz = stone.Size.X - 0.4, stone.Size.Z - 0.4
		local bottom = stone.Position.Y - stone.Size.Y / 2
		local lo, hi = math.huge, -math.huge
		for _, a in { -0.5, -0.25, 0, 0.25, 0.5 } do
			for _, b in { -0.5, -0.25, 0, 0.25, 0.5 } do
				local w = stone.CFrame * Vector3.new(a * fx, 0, b * fz)
				local y = ground(w.X, w.Z, doorY + 10)
				if y then
					lo, hi = math.min(lo, y), math.max(hi, y)
				end
			end
		end
		local c0 = Vector3int16.new(math.floor((stone.Position.X - 24) / 4), math.floor((lo - 4) / 4), math.floor((stone.Position.Z - 24) / 4))
		local c1 = Vector3int16.new(math.floor((stone.Position.X + 24) / 4), math.floor((hi + 8) / 4), math.floor((stone.Position.Z + 24) / 4))
		local tr = workspace.Terrain:CopyRegion(Region3int16.new(c0, c1))
		tr.Name = "Lake_" .. key
		tr:SetAttribute("Corner", Vector3.new(c0.X, c0.Y, c0.Z))
		tr.Parent = terrBack
		if hi > doorY - 0.3 then
			workspace.Terrain:FillBlock(CFrame.new(stone.Position.X, doorY + 6, stone.Position.Z) * rot, Vector3.new(fx, 12, fz), Enum.Material.Air)
		end
		if lo < bottom - 0.3 then
			local pl = Instance.new("Part")
			pl.Name = "Plinth"
			pl.Anchored = true
			pl.Material = Enum.Material.Cobblestone
			pl.Color = stone.Color:Lerp(Color3.fromRGB(110, 104, 90), 0.3)
			pl.Size = Vector3.new(fx + 0.2, bottom + 0.4 - (lo - 1.5), fz + 0.2)
			pl.CFrame = CFrame.new(stone.Position.X, (bottom + 0.4 + lo - 1.5) / 2, stone.Position.Z) * rot
			pl.Parent = c
		end
		c.Parent = houses
		if doors then
			index += 1
			local dh = Instance.new("Part")
			dh.Name = c.Name
			dh.Size = Vector3.new(1, 1, 1)
			dh.Transparency = 1
			dh.Anchored = true
			dh.CanCollide = false
			dh.CanQuery = false
			dh.CanTouch = false
			dh.CFrame = CFrame.lookAt(nd, nd + no)
			dh:SetAttribute("Index", index)
			dh:SetAttribute("Street", c:GetAttribute("Street"))
			dh:SetAttribute("LakesideFill", true)
			dh.Parent = doors
		end
		res.placed += 1
	end
	return res
end

-- ground(): bare loam left round house pads is dressed: within 6 studs of a door it becomes the worn cobble path,
-- elsewhere the forest's leafy grass in two shades. Only the top solid voxel of each loam column changes, and each
-- region is copied to HomelandOld.ElderGroundV1 first.
local SOIL = { [38] = true, [36] = true, [47] = true, [56] = true, [29] = true, [25] = true, [30] = true, [60] = true, [14] = true, [12] = true }
local PATH, GRASS, GRASS2 = 35, 37, 28

function ElderDress.ground(root: Instance): { [string]: number }
	local T = workspace.Terrain
	local houses = root:FindFirstChild("Houses") :: Instance
	local back = folder("ElderGroundV1")
	local res = { houses = 0, path = 0, grass = 0 }
	local n = 0
	for _, h in houses:GetChildren() do
		if not h:IsA("Model") then
			continue
		end
		local cf, size = h:GetBoundingBox()
		local lo = cf.Position - Vector3.new(size.X / 2 + 8, size.Y / 2 + 4, size.Z / 2 + 8)
		local hi = cf.Position + Vector3.new(size.X / 2 + 8, -size.Y / 2 + 6, size.Z / 2 + 8)
		local region = Region3.new(lo, hi):ExpandToGrid(4)
		local ch = T:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy", "LiquidOccupancy" }) :: any
		local idx, occ = ch.SolidMaterialIndex, ch.SolidOccupancy
		local door = h:GetAttribute("Door")
		local corner = region.CFrame.Position - region.Size / 2
		local changed = 0
		for x = 1, #idx do
			for z = 1, #idx[1][1] do
				for y = #idx[1], 1, -1 do
					if occ[x][y][z] > 0.2 then
						local m = idx[x][y][z]
						if SOIL[m] then
							local at = corner + Vector3.new(x - 0.5, y - 0.5, z - 0.5) * 4
							local nearDoor = typeof(door) == "Vector3" and (Vector3.new(at.X, 0, at.Z) - Vector3.new(door.X, 0, door.Z)).Magnitude < 6
							local pick = if nearDoor then PATH elseif (x * 7 + z * 13) % 3 == 0 then GRASS2 else GRASS
							idx[x][y][z] = pick
							if y > 1 and occ[x][y - 1][z] > 0.2 and SOIL[idx[x][y - 1][z]] then
								idx[x][y - 1][z] = pick
							end
							changed += 1
							if nearDoor then
								res.path += 1
							else
								res.grass += 1
							end
						end
						break
					end
				end
			end
		end
		if changed > 0 then
			local r16 = Region3int16.new(
				Vector3int16.new(math.floor(corner.X / 4 + 0.5), math.floor(corner.Y / 4 + 0.5), math.floor(corner.Z / 4 + 0.5)),
				Vector3int16.new(math.floor(corner.X / 4 + 0.5) + #idx - 1, math.floor(corner.Y / 4 + 0.5) + #idx[1] - 1, math.floor(corner.Z / 4 + 0.5) + #idx[1][1] - 1)
			)
			local copy = T:CopyRegion(r16)
			copy.Name = string.format("Ground_%d_%d_%d", r16.Min.X, r16.Min.Y, r16.Min.Z)
			copy:SetAttribute("Corner", Vector3.new(r16.Min.X, r16.Min.Y, r16.Min.Z))
			copy.Parent = back
			T:WriteVoxelChannels(region, 4, { SolidMaterialIndex = idx, SolidOccupancy = occ, LiquidOccupancy = ch.LiquidOccupancy })
			res.houses += 1
		end
		n += 1
		if n % 25 == 0 then
			task.wait()
		end
	end
	return res
end

-- verge(): a worn stone edge along the cobble streets. Grass that meets a street (slot 31) at about the same height
-- turns to mossy slate, flagstone or bare rock, mixed by a fixed hash, so the street fades into the grass through
-- textured stone instead of a hard line. Only materials change, never occupancy, so paths, doors and pathfinding stay
-- as they were. The terrain of every tile it touched is kept in ElderVergeV1 first; a rerun finds nothing to change.
local STREET = 31
local VERGE_FROM = { [27] = true, [28] = true, [37] = true, [2] = true, [19] = true, [43] = true, [52] = true, [53] = true }
local VERGE = { 33, 33, 33, 35, 35, 32 }
local VERGE_BOX = { lo = Vector3.new(-6140, -40, -900), hi = Vector3.new(-4580, 320, 960) }

function ElderDress.verge(): { [string]: number }
	local T = workspace.Terrain
	local back = folder("ElderVergeV1")
	local res = { tiles = 0, columns = 0 }
	local TILE = 16
	local lo, hi = VERGE_BOX.lo, VERGE_BOX.hi
	local y0, y1 = math.floor(lo.Y / 4), math.floor(hi.Y / 4)
	local n = 0
	for gx = math.floor(lo.X / 4), math.floor(hi.X / 4), TILE do
		for gz = math.floor(lo.Z / 4), math.floor(hi.Z / 4), TILE do
			-- one voxel of halo all round, so a street just over the tile edge still counts
			local cLo = Vector3.new(gx - 1, y0, gz - 1) * 4
			local cHi = Vector3.new(gx + TILE + 1, y1, gz + TILE + 1) * 4
			local region = Region3.new(cLo, cHi)
			local ch = T:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy", "LiquidOccupancy" }) :: any
			local idx, occ, liq = ch.SolidMaterialIndex, ch.SolidOccupancy, ch.LiquidOccupancy
			local sx, sy, sz = #idx, #idx[1], #idx[1][1]
			local top = table.create(sx * sz, 0)
			for x = 1, sx do
				for z = 1, sz do
					for y = sy, 1, -1 do
						if occ[x][y][z] > 0.2 then
							top[(x - 1) * sz + z] = y
							break
						end
					end
				end
			end
			local changed = 0
			for x = 2, sx - 1 do
				for z = 2, sz - 1 do
					local y = top[(x - 1) * sz + z]
					if y > 0 and VERGE_FROM[idx[x][y][z]] and liq[x][y][z] < 0.05 then
						local near = false
						for dx = -1, 1 do
							for dz = -1, 1 do
								local ny = top[(x - 1 + dx) * sz + z + dz]
								if not near and ny > 0 and math.abs(ny - y) <= 1 and idx[x + dx][ny][z + dz] == STREET then
									near = true
								end
							end
						end
						if near then
							local wx, wz = gx - 1 + x, gz - 1 + z
							local f = math.sin(wx * 12.9898 + wz * 78.233) * 43758.5453
							local pick = VERGE[math.floor((f - math.floor(f)) * #VERGE) + 1]
							idx[x][y][z] = pick
							if y > 1 and occ[x][y - 1][z] > 0.2 and VERGE_FROM[idx[x][y - 1][z]] then
								idx[x][y - 1][z] = pick
							end
							changed += 1
						end
					end
				end
			end
			if changed > 0 then
				local r16 = Region3int16.new(
					Vector3int16.new(gx - 1, y0, gz - 1),
					Vector3int16.new(gx - 1 + sx - 1, y0 + sy - 1, gz - 1 + sz - 1)
				)
				if not back:FindFirstChild(string.format("Verge_%d_%d", gx, gz)) then
					local copy = T:CopyRegion(r16)
					copy.Name = string.format("Verge_%d_%d", gx, gz)
					copy:SetAttribute("Corner", Vector3.new(gx - 1, y0, gz - 1))
					copy.Parent = back
				end
				T:WriteVoxelChannels(region, 4, { SolidMaterialIndex = idx, SolidOccupancy = occ, LiquidOccupancy = liq })
				res.tiles += 1
				res.columns += changed
			end
			n += 1
			if n % 8 == 0 then
				task.wait()
			end
		end
	end
	return res
end

-- props(): benches, planters, herb racks, barrels and crates, stone lanterns and garden beds stood against the house
-- fronts, beside the doors but never in front of one, facing the street, so the street itself stays open. They are
-- copies of pieces already in the town (so they share its look and palette), get the DressAdded attribute and live
-- in ElderVibe.Props. No copy brings a PointLight: lanterns glow only in their own glow meshes, so the night light
-- count stays as it was. A spot is used only when the ground under the piece is level and dry, nothing solid is
-- there, it is clear of every doorway and at least 3 studs off any townsfolk path. clearProps() takes them away.
local PICKS = {
	{ "EBench", 5 },
	{ "EPlanter", 3 },
	{ "ESStoneLantern", 2 },
	{ "EHerbRack", 2 },
	{ "EBarrel", 3 },
	{ "ECrate", 1 },
	{ "EGardenBed", 2 },
}

local SMALL = { "EBarrel", "ECrate", "ESStoneLantern" }

local function weighted(rng: Random): string
	local total = 0
	for _, w in PICKS do
		total += w[2]
	end
	local r = rng:NextNumber() * total
	for _, w in PICKS do
		r -= w[2]
		if r <= 0 then
			return w[1]
		end
	end
	return PICKS[1][1]
end

local function pinkish(c: Color3): boolean
	return c.R > c.G + 0.15 and c.B > c.G
end

local function template(root: Instance, name: string): Model?
	for _, f in { "Props", "Landmarks" } do
		local folderI = root:FindFirstChild(f)
		for _, m in if folderI then folderI:GetChildren() else {} do
			if m:IsA("Model") and m.Name == name and not m:GetAttribute("DressAdded") then
				local ok = true
				for _, d in m:GetDescendants() do
					if d:IsA("BasePart") and pinkish(d.Color) then
						ok = false
						break
					end
				end
				if ok then
					return m
				end
			end
		end
	end
	return nil
end

local function townsfolkPoints(): { Vector3 }
	local out: { Vector3 } = {}
	local ok, list = pcall(function()
		return require(game:GetService("ReplicatedStorage").Shared.Data.NpcTownsfolk) :: any
	end)
	for _, e in if ok then list else {} do
		if e.home == "elder" then
			if e.route then
				for i = 1, #e.route do
					local a, b = e.route[i], e.route[i % #e.route + 1]
					local pa, pb = Vector3.new(a[1], a[2], a[3]), Vector3.new(b[1], b[2], b[3])
					local n = math.max(1, math.ceil((pb - pa).Magnitude))
					for k = 0, n - 1 do
						table.insert(out, pa:Lerp(pb, k / n))
					end
				end
			end
			if e.pos then
				table.insert(out, e.pos)
			end
		end
	end
	return out
end

function ElderDress.clearProps(root: Instance): number
	local n = 0
	local props = root:FindFirstChild("Props")
	for _, m in if props then props:GetChildren() else {} do
		if m:GetAttribute("DressAdded") then
			m:Destroy()
			n += 1
		end
	end
	return n
end

-- the house's street front in its door frame (x along the street, -z toward it): the colliders' x extent
local function frontage(house: Model, frame: CFrame): (number, number)
	local x0, x1 = math.huge, -math.huge
	for _, p in house:GetDescendants() do
		if p:IsA("BasePart") and p.Name == "Collider" then
			for _, sx in { -1, 1 } do
				for _, sz in { -1, 1 } do
					local w = frame:PointToObjectSpace(p.CFrame:PointToWorldSpace(Vector3.new(sx * p.Size.X / 2, 0, sz * p.Size.Z / 2)))
					if w.Z < 4 then
						x0, x1 = math.min(x0, w.X), math.max(x1, w.X)
					end
				end
			end
		end
	end
	return x0, x1
end

function ElderDress.props(root: Instance, opts: { max: number? }?): { [string]: any }
	local props = root:FindFirstChild("Props") :: Instance
	local houses = root:FindFirstChild("Houses") :: Instance
	local res = { placed = 0, tried = 0, why = {} :: { [string]: number }, kinds = {} :: { [string]: number } }
	local function why(r: string)
		res.why[r] = (res.why[r] or 0) + 1
	end
	if ElderDress.clearProps(root) > 0 then
		task.wait()
	end
	local templates: { [string]: Model } = {}
	for _, w in PICKS do
		local t = template(root, w[1])
		if t then
			templates[w[1]] = t
		end
	end
	local doorFrames: { CFrame } = {}
	local list: { Model } = {}
	for _, h in houses:GetChildren() do
		local d, o = h:GetAttribute("Door"), h:GetAttribute("Out")
		if h:IsA("Model") and typeof(d) == "Vector3" and typeof(o) == "Vector3" then
			table.insert(doorFrames, CFrame.lookAt(d, d + Vector3.new(o.X, 0, o.Z).Unit))
			table.insert(list, h)
		end
	end
	table.sort(list, function(a, b)
		local pa, pb = a:GetAttribute("Door") :: Vector3, b:GetAttribute("Door") :: Vector3
		return pa.X + pa.Z * 0.001 < pb.X + pb.Z * 0.001
	end)
	local folk = townsfolkPoints()
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { workspace.Terrain }
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	overlap.FilterDescendantsInstances = { workspace.Terrain }
	-- clear of every doorway (the walk-up in front of a door) and of the townsfolk paths
	local function clear(at: Vector3, r: number): boolean
		for _, f in doorFrames do
			local l = f:PointToObjectSpace(at)
			if math.abs(l.X) < 3.4 + r and l.Z > -9 - r and l.Z < 1.5 + r and math.abs(l.Y) < 10 then
				why("door")
				return false
			end
		end
		for _, q in folk do
			if (Vector3.new(q.X - at.X, 0, q.Z - at.Z)).Magnitude < 3 + r and math.abs(q.Y - at.Y) < 8 then
				why("folk")
				return false
			end
		end
		return true
	end
	-- sets a copy on the ground facing `face`, or returns nil when the ground or the space is wrong
	local function settle(src: Model, at: Vector3, face: Vector3): Model?
		local _, size = src:GetBoundingBox()
		local turn = CFrame.Angles(0, math.atan2(-face.X, -face.Z), 0)
		local lo, hi = math.huge, -math.huge
		for _, sx in { -0.5, 0, 0.5 } do
			for _, sz in { -0.5, 0, 0.5 } do
				local w = at + turn * Vector3.new(sx * size.X, 0, sz * size.Z)
				local hit = workspace:Raycast(w + Vector3.new(0, 10, 0), Vector3.new(0, -22, 0), rays)
				if not hit or hit.Material == Enum.Material.Water then
					why("wet or void")
					return nil
				end
				lo, hi = math.min(lo, hit.Position.Y), math.max(hi, hit.Position.Y)
			end
		end
		if hi - lo > 0.9 then
			why("slope")
			return nil
		end
		local c = src:Clone()
		local cf0, size0 = src:GetBoundingBox()
		-- the copy's bottom centre sits a little into the ground at the lowest corner, its front (-Z) toward `face`
		local rel = src:GetPivot():PointToObjectSpace(cf0.Position - Vector3.new(0, size0.Y / 2, 0))
		c:PivotTo(CFrame.new(at.X, lo - 0.15, at.Z) * turn * CFrame.new(-rel))
		local cf1, size1 = c:GetBoundingBox()
		local box = CFrame.new(cf1.Position + Vector3.new(0, 0.4, 0)) * (cf1 - cf1.Position)
		for _, p in workspace:GetPartBoundsInBox(box, size1 + Vector3.new(0.6, -0.6, 0.6), overlap) do
			if (p.CanCollide or p.Transparency < 1) and not p:IsDescendantOf(c) then
				why("occupied")
				c:Destroy()
				return nil
			end
		end
		return c
	end
	local rng = Random.new(2112)
	local maxN = opts and opts.max or 260
	for i, h in list do
		if res.placed >= maxN then
			break
		end
		local d, o = h:GetAttribute("Door") :: Vector3, h:GetAttribute("Out") :: Vector3
		local frame = CFrame.lookAt(d, d + Vector3.new(o.X, 0, o.Z).Unit)
		local x0, x1 = frontage(h, frame)
		for _, side in { -1, 1 } do
			if rng:NextNumber() > 0.6 then
				continue
			end
			-- the picked piece first, then a small one (barrel, crate or lantern) where the front is too short for it
			local c: Model? = nil
			local kind = weighted(rng)
			for attempt = 1, 2 do
				if attempt == 2 then
					kind = SMALL[rng:NextInteger(1, #SMALL)]
				end
				local src = templates[kind]
				if not src then
					why("no template " .. kind)
					continue
				end
				res.tried += 1
				local _, size = src:GetBoundingBox()
				local inner = 3.6 + size.X / 2
				local outer = (if side < 0 then -x0 else x1) - 2.4 - size.X / 2
				if outer < inner then
					why("narrow")
					continue
				end
				local x = side * rng:NextNumber(inner, outer)
				local at = frame * Vector3.new(x, 0, -(size.Z / 2 + 0.5))
				if not clear(at, math.max(size.X, size.Z) / 2) then
					continue
				end
				c = settle(src, at, frame.LookVector)
				if c then
					break
				end
			end
			if c then
				for _, dd in c:GetDescendants() do
					if dd:IsA("PointLight") or dd:IsA("SpotLight") or dd:IsA("SurfaceLight") then
						dd:Destroy()
					end
				end
				c:SetAttribute("DressAdded", true)
				c:SetAttribute("ForHouse", h.Name)
				c.Parent = props
				res.placed += 1
				res.kinds[kind] = (res.kinds[kind] or 0) + 1
			end
		end
		if i % 15 == 0 then
			task.wait()
		end
	end
	return res
end

-- glowFlora(): small clusters of glow caps (pale bark, mint glow) between the roots of some of the town trees, so
-- the woods between the streets keep a soft spirit light at night. Copies of a light-free ESGlowCaps already in the
-- town, so no PointLight is added and the glow stays in the caps. A spot is used only on dry grass or soil (never on a
-- street, verge or water), clear of anything solid, 3 studs or more off every townsfolk path and 7 off every door.
-- Each copy has the GlowAdded attribute; clearGlow() takes them away and a rerun places the same set again.
local GLOW_SHARE = 0.12
local GLOW_GROUND = { [27] = true, [28] = true, [37] = true, [2] = true, [19] = true, [43] = true, [52] = true, [53] = true, [38] = true, [29] = true, [30] = true }

function ElderDress.clearGlow(root: Instance): number
	local n = 0
	local flora = root:FindFirstChild("Flora")
	for _, m in if flora then flora:GetChildren() else {} do
		if m:GetAttribute("GlowAdded") then
			m:Destroy()
			n += 1
		end
	end
	return n
end

function ElderDress.glowFlora(root: Instance): { [string]: number }
	local res = { placed = 0, trees = 0 }
	local flora = root:FindFirstChild("Flora")
	local trees = root:FindFirstChild("Trees")
	if not flora or not trees then
		return res
	end
	ElderDress.clearGlow(root)
	local src: Model? = nil
	for _, m in flora:GetChildren() do
		if m:IsA("Model") and m.Name == "ESGlowCaps" and not m:FindFirstChildWhichIsA("Light", true) then
			src = m
			break
		end
	end
	if not src then
		return res
	end
	local doors: { Vector3 } = {}
	local houses = root:FindFirstChild("Houses")
	for _, h in if houses then houses:GetChildren() else {} do
		local d = h:GetAttribute("Door")
		if typeof(d) == "Vector3" then
			table.insert(doors, d)
		end
	end
	local folk = townsfolkPoints()
	local T = workspace.Terrain
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = { T }
	rays.IgnoreWater = false
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	overlap.FilterDescendantsInstances = { T }
	overlap.RespectCanCollide = true
	local _, size = src:GetBoundingBox()
	local n = 0
	for _, tree in trees:GetChildren() do
		local at = tree:GetPivot().Position
		local f = math.sin(at.X * 12.9898 + at.Z * 78.233) * 43758.5453
		f -= math.floor(f)
		if not tree:IsA("Model") or f >= GLOW_SHARE then
			continue
		end
		res.trees += 1
		local angle = f / GLOW_SHARE * math.pi * 2
		for k = 0, 2 do
			local a = angle + k * 2.1
			local r = 4.5 + k * 1.3
			local p = Vector3.new(at.X + math.cos(a) * r, at.Y + 12, at.Z + math.sin(a) * r)
			local hit = workspace:Raycast(p, Vector3.new(0, -30, 0), rays)
			if not hit or hit.Material == Enum.Material.Water then
				continue
			end
			local cell = Region3.new(hit.Position - Vector3.new(0, 2, 0), hit.Position + Vector3.new(0, 2, 0)):ExpandToGrid(4)
			local ch = T:ReadVoxelChannels(cell, 4, { "SolidMaterialIndex", "SolidOccupancy" }) :: any
			local idx, occ = ch.SolidMaterialIndex, ch.SolidOccupancy
			local slot = 0
			for y = #idx[1], 1, -1 do
				if occ[1][y][1] > 0.2 then
					slot = idx[1][y][1]
					break
				end
			end
			if not GLOW_GROUND[slot] then
				continue
			end
			local spot = hit.Position
			local near = false
			for _, d in doors do
				if (Vector3.new(d.X, spot.Y, d.Z) - spot).Magnitude < 7 and math.abs(d.Y - spot.Y) < 8 then
					near = true
					break
				end
			end
			for _, q in folk do
				if not near and (Vector3.new(q.X, spot.Y, q.Z) - spot).Magnitude < 3 + size.X / 2 and math.abs(q.Y - spot.Y) < 8 then
					near = true
				end
			end
			if near then
				continue
			end
			local cf = CFrame.new(spot + Vector3.new(0, size.Y / 2 + 0.05, 0)) * CFrame.Angles(0, a * 1.7, 0)
			local inBox = workspace:GetPartBoundsInBox(cf, size * Vector3.new(1, 0.8, 1), overlap)
			local solid = false
			for _, b in inBox do
				if b.CanCollide then
					solid = true
					break
				end
			end
			if solid then
				continue
			end
			local m = src:Clone()
			for _, d in m:GetDescendants() do
				if d:IsA("Light") then
					d:Destroy()
				end
			end
			-- cf is where the bounding box goes; the pivot keeps its offset from the box
			m:PivotTo(cf * src:GetPivot():ToObjectSpace((src:GetBoundingBox())):Inverse())
			m:SetAttribute("GlowAdded", true)
			m.Parent = flora
			res.placed += 1
		end
		n += 1
		if n % 30 == 0 then
			task.wait()
		end
	end
	return res
end

-- rootBridges(): living root footbridges (art/elder_rootbridge.py) over stream gaps that had no crossing, each between
-- two banks of about the same height with a street within a few studs of at least one end. The model is stretched
-- along the span to the gap; the deck gets box colliders that follow its arch. The rails, tendrils and flares do not
-- collide: rail colliders left a deck about 5 wide that the pathfinding grid closed at some turns, and a fall off the
-- low deck only lands in a shallow stream. No light. Each bridge is ElderVibe.Bridges.ERootBridge with the RootBridge attribute;
-- a rerun replaces them.
ElderDress.ROOT_BRIDGE = 98715885594174
-- bank to bank, at the last dry ground on each side
local ROOT_SPANS = {
	{ Vector3.new(-6084, 0, -160), Vector3.new(-6084, 0, -136) },
	{ Vector3.new(-5288, 0, 408), Vector3.new(-5288, 0, 432) },
	{ Vector3.new(-4820, 0, 448), Vector3.new(-4800, 0, 448) },
}
local RB_HALF, RB_RISE = 15, 1.4

local function rbArch(x: number): number
	return math.max(RB_RISE * (1 - (x / 13) ^ 2), -0.6)
end

function ElderDress.rootBridges(root: Instance): { [string]: number }
	local res = { placed = 0, skipped = 0 }
	local bridges = root:FindFirstChild("Bridges")
	if not bridges then
		return res
	end
	for _, m in bridges:GetChildren() do
		if m:GetAttribute("RootBridge") then
			m:Destroy()
		end
	end
	local ok, asset = pcall(function()
		return game:GetService("InsertService"):LoadAsset(ElderDress.ROOT_BRIDGE)
	end)
	if not ok or not asset then
		return res
	end
	local parts: { MeshPart } = {}
	for _, d in asset:GetDescendants() do
		if d:IsA("MeshPart") then
			table.insert(parts, d)
		end
	end
	local LOOK = {
		Root = { Color3.fromRGB(128, 100, 74), Enum.Material.Wood },
		Bark = { Color3.fromRGB(70, 52, 36), Enum.Material.Wood },
		Stone = { Color3.fromRGB(150, 148, 128), Enum.Material.Slate },
		Moss = { Color3.fromRGB(78, 104, 52), Enum.Material.Grass },
	}
	for i, span in ROOT_SPANS do
		local ha = workspace:Raycast(Vector3.new(span[1].X, 400, span[1].Z), Vector3.new(0, -600, 0), terrainOnly)
		local hb = workspace:Raycast(Vector3.new(span[2].X, 400, span[2].Z), Vector3.new(0, -600, 0), terrainOnly)
		local ga, gb = ha and ha.Position.Y, hb and hb.Position.Y
		if not ga or not gb or math.abs(ga - gb) > 3 then
			res.skipped += 1
			continue
		end
		local a, b = Vector3.new(span[1].X, 0, span[1].Z), Vector3.new(span[2].X, 0, span[2].Z)
		local dir = (b - a).Unit
		-- the mean bank height: on a steep bank the deck ends sink into the slope instead of standing proud of it
		local mid = (a + b) / 2 + Vector3.new(0, (ga + gb) / 2, 0)
		local frame = CFrame.fromMatrix(mid, dir, Vector3.yAxis)
		local sx = math.clamp(((b - a).Magnitude + 6) / (2 * RB_HALF), 0.8, 1.25)
		local model = Instance.new("Model")
		model.Name = "ERootBridge"
		model:SetAttribute("RootBridge", i)
		for _, src in parts do
			local mat = string.match(src.Name, "_(%a+)$") :: string
			local look = LOOK[mat]
			local p = src:Clone()
			p.Anchored = true
			p.CanCollide = false
			p.CanTouch = false
			p.CanQuery = false
			p.TextureID = ""
			p.Size = src.Size * Vector3.new(sx, 1, 1)
			p.CFrame = frame * CFrame.new(src.Position * Vector3.new(sx, 1, 1))
			if look then
				p.Color = look[1]
				p.Material = look[2]
			end
			p.Parent = model
		end
		local function box(x0: number, y0: number, x1: number, y1: number, z: number, h: number, w: number)
			local c = Instance.new("Part")
			c.Name = "Collider"
			c.Anchored = true
			c.CanCollide = true
			c.CanTouch = false
			c.Transparency = 1
			c.CastShadow = false
			local dx = (x1 - x0) * sx
			c.Size = Vector3.new(math.sqrt(dx * dx + (y1 - y0) ^ 2) + 0.05, h, w)
			c.CFrame = frame
				* CFrame.new((x0 + x1) / 2 * sx, (y0 + y1) / 2 - h / 2, z)
				* CFrame.Angles(0, 0, math.atan2(y1 - y0, dx))
			c.Parent = model
		end
		-- the walk: the deck top runs 0.15 over the arch the strands follow
		for k = 0, 9 do
			local x0, x1 = -RB_HALF + k * 3, -RB_HALF + (k + 1) * 3
			box(x0, rbArch(x0) + 0.15, x1, rbArch(x1) + 0.15, 0, 0.6, 4.6)
		end
		model.Parent = bridges
		res.placed += 1
	end
	asset:Destroy()
	return res
end

function ElderDress.run(root: Instance): { [string]: any }
	local lake = ElderDress.lakeside(root)
	local groundRes = ElderDress.ground(root)
	local propsRes = ElderDress.props(root)
	local vergeRes = ElderDress.verge()
	local glowRes = ElderDress.glowFlora(root)
	local bridgeRes = ElderDress.rootBridges(root)
	return { lakeside = lake, ground = groundRes, props = propsRes, verge = vergeRes, glow = glowRes, rootBridges = bridgeRes }
end

return ElderDress
