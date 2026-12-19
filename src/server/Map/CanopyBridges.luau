--!strict
-- Canopy clusters across Elderwood: giant trees with their winding stairs and ring decks, treehouse pods, rope bridges
-- that sag between the decks with hanging lanterns, and a ground treehouse or two at the stair feet. Built from the same
-- kit pieces as the canopy village under the south cliff, so the craft matches. One cluster joins the old village.
-- ElderVibeBuild.build() runs it; run(root, ElderVibeBuild, { prepare = true }) dresses a built place in place.
-- Everything lands in ElderVibe.CanopyBridges; trees and flora it clears go to ServerStorage.HomelandOld.CanopyBridgesV.
local ServerStorage = game:GetService("ServerStorage")

local CanopyBridges = {}

local UP = Vector3.yAxis
local SCALE = 1.6
local BRIDGE_SEG = 8 * SCALE

type Cluster = {
	name: string,
	trees: { { number } },
	links: { { number } },
	roof: string,
	deck: string,
	house: boolean?,
	join: { number }?,
}

-- world x, z of each giant; links are pairs of tree indices, chains kept nearly straight so each bridge leaves its gap square
local CLUSTERS: { Cluster } = {
	{ name = "RimWood", trees = { { -4890, -220 }, { -4910, -320 }, { -4890, -420 } }, links = { { 1, 2 }, { 2, 3 } }, roof = "neutral", deck = "store", house = true },
	{ name = "ReedCrown", trees = { { -4610, -500 }, { -4690, -540 } }, links = { { 1, 2 } }, roof = "unclaimed", deck = "lookout" },
	{ name = "WaderHollow", trees = { { -4610, 280 }, { -4690, 340 } }, links = { { 1, 2 } }, roof = "magic", deck = "garden", house = true },
	{ name = "RiverSpan", trees = { { -4810, 360 }, { -4890, 520 }, { -4990, 560 } }, links = { { 1, 2 }, { 2, 3 } }, roof = "neutral", deck = "rest" },
	{ name = "FernGate", trees = { { -4930, 960 }, { -5030, 920 }, { -5130, 940 } }, links = { { 1, 2 }, { 2, 3 } }, roof = "unclaimed", deck = "herbal", house = true },
	{ name = "MillWood", trees = { { -5550, 960 }, { -5450, 920 } }, links = { { 1, 2 } }, roof = "neutral", deck = "store" },
	{ name = "WillowCrown", trees = { { -5610, 240 }, { -5690, 280 } }, links = { { 1, 2 } }, roof = "magic", deck = "scholar" },
	{ name = "VillageGate", trees = { { -5792, 356 }, { -5877, 303 } }, links = { { 1, 2 } }, roof = "neutral", deck = "rest", join = { -5690, 420 } },
	{ name = "WestShore", trees = { { -6150, 140 }, { -6050, 200 } }, links = { { 1, 2 } }, roof = "unclaimed", deck = "lookout", house = true },
	{ name = "BrookRoots", trees = { { -6150, -260 }, { -6070, -300 }, { -6010, -380 } }, links = { { 1, 2 }, { 2, 3 } }, roof = "magic", deck = "herbal" },
	{ name = "ElderRise", trees = { { -5750, -340 }, { -5670, -300 } }, links = { { 1, 2 } }, roof = "magic", deck = "scholar" },
	{ name = "TerraceWood", trees = { { -5450, -240 }, { -5510, -320 } }, links = { { 1, 2 } }, roof = "swords", deck = "lookout" },
	{ name = "MossCrown", trees = { { -5510, -840 }, { -5550, -760 }, { -5550, -660 } }, links = { { 1, 2 }, { 2, 3 } }, roof = "neutral", deck = "garden" },
	{ name = "BarleyWood", trees = { { -5130, -740 }, { -5210, -800 } }, links = { { 1, 2 } }, roof = "swords", deck = "store", house = true },
}
CanopyBridges.Clusters = CLUSTERS

-- what each cluster keeps on its decks: small props round the outer rail, never on the bridge gaps, pod or stair head
local DECKS: { [string]: { string } } = {
	store = { "EPBarrel", "EPCrate", "EPBarrel", "EPLogs", "EPCrate", "EPBasket" },
	lookout = { "EPBanner", "EPSword", "EPBarrel", "EPLamp", "EPChest" },
	garden = { "EPPlant", "EPBasket", "EPBowl", "EPPlant", "EPCushion" },
	rest = { "EBench", "EPTea", "EPCushion", "EPCushion", "EPLamp" },
	herbal = { "EPHerbs", "EPFlasks", "EPBasket", "EPBowl", "EPCrate" },
	scholar = { "EPBooks", "EPChest", "EPCushion", "EPLamp", "EPBooks" },
}

local CREAM = Color3.fromRGB(246, 236, 206)
local GOLD_FLOWER = Color3.fromRGB(236, 196, 96)

local terrainOnly = RaycastParams.new()
terrainOnly.FilterType = Enum.RaycastFilterType.Include
terrainOnly.FilterDescendantsInstances = { workspace.Terrain }

local stats = { clusters = 0, trees = 0, decks = 0, pods = 0, houses = 0, bridges = 0, segments = 0, lanterns = 0, props = 0, cleared = 0, joined = 0, warnings = 0, wells = 0, ramps = 0, stairTrims = 0 }
local warnings: { string } = {}

local function warnf(fmt: string, ...: any)
	table.insert(warnings, string.format(fmt, ...))
	stats.warnings += 1
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function face(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end

local function hash01(x: number, z: number, salt: number): number
	local v = math.sin(x * 12.9898 + z * 78.233 + salt * 1.618) * 43758.5453
	return v - math.floor(v)
end

local function ground(x: number, z: number): RaycastResult?
	return workspace:Raycast(Vector3.new(x, 800, z), Vector3.new(0, -1000, 0), terrainOnly)
end

local function folder(parent: Instance, name: string): Folder
	local f = parent:FindFirstChild(name)
	if f and f:IsA("Folder") then
		return f
	end
	local n = Instance.new("Folder")
	n.Name = name
	n.Parent = parent
	return n
end

local function backupFolder(): Folder
	local old = ServerStorage:FindFirstChild("HomelandOld") or Instance.new("Folder")
	old.Name = "HomelandOld"
	old.Parent = ServerStorage
	return folder(old, "CanopyBridgesV")
end

-- trees and ground flora standing where a giant, its stair or a ground treehouse goes are moved to the backup
local function clearAround(root: Instance, at: Vector3, treeR: number, floraR: number)
	local bk = backupFolder()
	for _, fname in { "Trees", "Flora", "Rocks" } do
		local f = root:FindFirstChild(fname)
		if not f then
			continue
		end
		local r = if fname == "Trees" then treeR else floraR
		for _, m in f:GetChildren() do
			if m:IsA("Model") then
				local p = m:GetPivot().Position
				if flat(p - at).Magnitude < r and math.abs(p.Y - at.Y) < 30 then
					m:SetAttribute("CanopyFrom", fname)
					m.Parent = bk
					stats.cleared += 1
				end
			end
		end
	end
end

local function roofTint(model: Instance, colours: { Color3 }, salt: number)
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") and d.Name == "Slate" then
			d.Color = colours[1 + math.floor(salt * #colours) % #colours]
		end
	end
end

-- pink stays in the Melodin quarter: a kit piece's pink flower trim becomes cream and gold here
local function noPink(model: Instance)
	local i = 0
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and (d.Name == "FlowerPink" or d.Name == "Blossom" or d.Name == "Wisteria") then
			i += 1
			d.Color = if i % 2 == 0 then GOLD_FLOWER else CREAM
			local look = d:FindFirstChildOfClass("SurfaceAppearance")
			if look then
				look.Color = d.Color
			end
		end
	end
end

-- the deck's floor colliders run on over the stairwell the mesh leaves open, so the stair's last turn has no headroom;
-- each floor box is cut back to where the plank mesh really is, sampled along its length
local function openWell(deck: Model): number
	local meshes = {}
	for _, n in { "Plank", "Timber" } do
		local m = deck:FindFirstChild(n)
		if m and m:IsA("BasePart") then
			table.insert(meshes, m)
		end
	end
	if #meshes == 0 then
		return 0
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = meshes
	local plankY = deck:GetPivot().Position.Y
	local function solid(p: Vector3): boolean
		local hit = workspace:Raycast(Vector3.new(p.X, plankY + 6, p.Z), Vector3.new(0, -9, 0), params)
		return hit ~= nil
	end
	local cut = 0
	for _, c in deck:GetChildren() do
		if not (c:IsA("BasePart") and c.Name == "Collider") or c.Size.Y > 1.5 or c.CFrame.UpVector.Y < 0.99 or c:GetAttribute("Stairwell") then
			continue
		end
		local long = if c.Size.X >= c.Size.Z then Vector3.xAxis else Vector3.zAxis
		local len = if long == Vector3.xAxis then c.Size.X else c.Size.Z
		local wide = if long == Vector3.xAxis then c.Size.Z else c.Size.X
		local n = math.max(2, math.floor(len / 0.5))
		local ok = {}
		local all = true
		for i = 0, n do
			local t = -len / 2 + len * i / n
			local hit = false
			for _, w in { -0.35, 0, 0.35 } do
				local side = if long == Vector3.xAxis then Vector3.new(0, 0, w * wide) else Vector3.new(w * wide, 0, 0)
				if solid(c.CFrame:PointToWorldSpace(long * t + side)) then
					hit = true
				end
			end
			ok[i] = hit
			all = all and hit
		end
		if all then
			continue
		end
		local bestA, bestB, a = -1, -2, nil
		for i = 0, n + 1 do
			if i <= n and ok[i] then
				a = a or i
			elseif a then
				if i - 1 - a > bestB - bestA then
					bestA, bestB = a, i - 1
				end
				a = nil
			end
		end
		c:SetAttribute("Stairwell", true)
		cut += 1
		if bestB - bestA < 2 then
			c.CanCollide = false
			c.CanQuery = false
			c:SetAttribute("Opened", true)
			continue
		end
		local t0, t1 = -len / 2 + len * bestA / n, -len / 2 + len * bestB / n
		local mid = c.CFrame:PointToWorldSpace(long * ((t0 + t1) / 2))
		c.Size = if long == Vector3.xAxis then Vector3.new(t1 - t0, c.Size.Y, c.Size.Z) else Vector3.new(c.Size.X, c.Size.Y, t1 - t0)
		c.CFrame = c.CFrame.Rotation + mid
	end
	return cut
end

-- trunk colliders poke through the spiral stair's headroom and block climbing; trim them back to the stair's inner edge
local function clearStair(trunk: Model, stair: Model): number
	local centre = trunk:GetPivot().Position
	local cols = {}
	for _, c in trunk:GetChildren() do
		if c:IsA("BasePart") and c.Name == "Collider" and c.CanCollide then
			table.insert(cols, c)
		end
	end
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = cols
	local probe = Instance.new("Part")
	probe.Anchored = true
	local n = 0
	for _, s in stair:GetChildren() do
		if not (s:IsA("BasePart") and s.Name == "Collider" and s.Size.Y < 1) then
			continue
		end
		probe.Size = Vector3.new(s.Size.X * 0.92, 5, s.Size.Z)
		probe.CFrame = s.CFrame * CFrame.new(0, s.Size.Y / 2 + 2.6, 0)
		local out = flat(s.Position - centre).Unit
		local inner = flat(s.Position - centre).Magnitude - s.Size.X / 2
		for _, c in workspace:GetPartsInPart(probe, op) do
			if not (c :: BasePart).CanCollide then
				continue
			end
			local bp = c :: BasePart
			local axis, useX, bestDot = nil :: Vector3?, true, 0
			for _, a in { { bp.CFrame.RightVector, true }, { bp.CFrame.LookVector, false } } do
				local d = math.abs(flat(a[1] :: Vector3):Dot(out))
				if d > bestDot then
					axis, useX, bestDot = a[1] :: Vector3, a[2] :: boolean, d
				end
			end
			n += 1
			bp:SetAttribute("StairCleared", true)
			if bestDot > 0.85 and bp.CFrame.UpVector.Y > 0.95 and axis then
				local dir = if axis:Dot(out) < 0 then -axis else axis
				local half = (if useX then bp.Size.X else bp.Size.Z) / 2
				local mid = flat(bp.Position - centre):Dot(out)
				local lo = mid - half
				local hi = inner + 0.15
				if hi - lo < 0.6 then
					bp.CanCollide = false
					continue
				end
				local newHalf = (hi - lo) / 2
				bp.Size = if useX then Vector3.new(newHalf * 2, bp.Size.Y, bp.Size.Z) else Vector3.new(bp.Size.X, bp.Size.Y, newHalf * 2)
				bp.CFrame += dir * ((lo + newHalf) - mid)
			else
				bp.CanCollide = false
			end
		end
	end
	probe:Destroy()
	return n
end

-- on a slope the stair's first step can sit in the bank or above it; the ground in front of the door is graded to meet it
local function doorRamp(foot: Vector3, centre: Vector3): number
	local out = flat(foot - centre)
	if out.Magnitude < 1 then
		return 0
	end
	out = out.Unit
	local side = Vector3.new(-out.Z, 0, out.X)
	local far = foot + out * 16
	local hit = ground(far.X, far.Z)
	local here = ground(foot.X, foot.Z)
	if not hit or not here or math.abs(here.Position.Y - foot.Y) < 1.5 then
		return 0
	end
	local mat = here.Material
	if mat == Enum.Material.Water then
		return 0
	end
	local terrain = workspace.Terrain
	for d = 0, 16, 2 do
		local t = d / 16
		local y = foot.Y + (hit.Position.Y - foot.Y) * t * t
		for w = -4, 4, 2 do
			local p = foot + out * d + side * w
			local cf = CFrame.lookAt(Vector3.new(p.X, 0, p.Z), Vector3.new(p.X, 0, p.Z) + out)
			terrain:FillBlock(cf + Vector3.new(0, y + 7, 0), Vector3.new(4, 14, 4), Enum.Material.Air)
			terrain:FillBlock(cf + Vector3.new(0, y - 5, 0), Vector3.new(4, 10, 4), mat)
		end
	end
	return math.abs(here.Position.Y - foot.Y)
end

-- a giant's crown must not swallow a roof: house slates are tested against the leaf masses as ellipsoids
local function crownCheck(root: Instance, trunk: Model, label: string)
	local houses = root:FindFirstChild("Houses")
	if not houses then
		return
	end
	local blobs = {}
	for _, d in trunk:GetChildren() do
		if d:IsA("BasePart") and d.Name:sub(1, 6) == "Leaves" then
			table.insert(blobs, { d.Position, d.Size * 0.42 })
		end
	end
	local centre = trunk:GetPivot().Position
	for _, h in houses:GetChildren() do
		if not h:IsA("Model") or flat(h:GetPivot().Position - centre).Magnitude > 130 then
			continue
		end
		for _, s in h:GetDescendants() do
			if s:IsA("BasePart") and s.Name == "Slate" then
				for _, cx in { -0.5, 0.5 } do
					for _, cz in { -0.5, 0.5 } do
						local c = s.CFrame * Vector3.new(cx * s.Size.X, s.Size.Y * 0.5, cz * s.Size.Z)
						for _, b in blobs do
							local q = (c - b[1]) / b[2]
							if q.Magnitude < 1 then
								warnf("%s: crown reaches the roof of %s at %d,%d", label, h.Name, math.floor(c.X), math.floor(c.Z))
								return
							end
						end
					end
				end
			end
		end
	end
end

type Giant = { pos: Vector3, deck: Vector3, gaps: { Vector3 }, used: { boolean }, yaw: number, foot: Vector3, model: Model }

local EVB: any

local function giant(parent: Instance, root: Instance, x: number, z: number, towards: Vector3, cl: Cluster, idx: number): Giant?
	local hit = ground(x, z)
	if not hit or hit.Material == Enum.Material.Water then
		warnf("%s tree %d: no dry ground at %d,%d", cl.name, idx, x, z)
		return nil
	end
	local g = hit.Position
	clearAround(root, g, 40, 26)
	-- the pod sits off the bridge axis; which side it takes varies from tree to tree
	local flip = if hash01(x, z, 3) < 0.5 then 0 else math.pi
	local yaw = face(Vector3.new(towards.Z, 0, -towards.X)) + flip
	local cf = CFrame.new(g - UP * 0.6) * CFrame.Angles(0, yaw, 0)
	local model = Instance.new("Model")
	model.Name = cl.name .. "_Giant" .. idx
	model:SetAttribute("Cluster", cl.name)
	local trunk = EVB.piece("EGiant", cf, 1)
	trunk.Parent = model
	model.Parent = parent
	EVB.fitTrunk(trunk, g)
	local deckAt, foot = g + UP * 64, g
	for _, m in EVB.marksOf("EGiantStair", cf, 1) do
		if m.kind == "Top" then
			deckAt = m.cf.Position
		elseif m.kind == "Door" then
			foot = m.cf.Position
		end
	end
	EVB.piece("EGiantStair", cf, 1).Parent = model
	if doorRamp(foot, g) > 0 then
		stats.ramps += 1
	end
	local dcf = CFrame.new(deckAt) * CFrame.Angles(0, yaw, 0)
	local deck = EVB.piece("EGiantDeck", dcf, 1)
	deck:SetAttribute("Deck", true)
	deck.Parent = model
	stats.wells += openWell(deck)
	local gaps = {}
	local colours = EVB.Roofs[cl.roof] or EVB.Roofs.neutral
	for _, m in EVB.marksOf("EGiantDeck", dcf, 1) do
		if m.kind == "Bridge" then
			table.insert(gaps, m.cf.Position)
		elseif m.kind == "Pod" then
			local pod = EVB.piece("EPod", m.cf, 1)
			roofTint(pod, colours, hash01(x, z, 5))
			pod.Parent = model
			stats.pods += 1
		end
	end
	crownCheck(root, trunk, cl.name .. " tree " .. idx)
	stats.trees += 1
	stats.decks += 1
	return { pos = g, deck = deckAt, gaps = gaps, used = { false, false }, yaw = yaw, foot = foot, model = model }
end

local function nearestGap(gi: Giant, to: Vector3): number
	local best, bi = -math.huge, 1
	for i, gap in gi.gaps do
		local d = flat(gap - gi.deck).Unit:Dot(flat(to - gi.deck).Unit)
		if d > best and not gi.used[i] then
			best, bi = d, i
		end
	end
	return bi
end

local timberLook: { Color3 | Enum.Material | string } = {}

local function plainPart(name: string, size: Vector3, cf: CFrame, parent: Instance)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	p.Size = size
	p.CFrame = cf
	p.Color = (timberLook[1] or Color3.fromRGB(116, 82, 56)) :: Color3
	p.Material = (timberLook[2] or Enum.Material.Wood) :: Enum.Material
	p.MaterialVariant = (timberLook[3] or "") :: string
	p.Parent = parent
end

-- a lantern hung off a bridge post on a short bracket and cord; the lamp's own light stays only on every second one
local function lantern(parent: Instance, post: Vector3, side: Vector3, k: number, lit: boolean)
	local m = Instance.new("Model")
	m.Name = "BridgeLantern"
	local top = post + UP * 4.3 * k
	local tip = top + side * 1.1
	plainPart("Bracket", Vector3.new(0.25, 0.25, 1.3), CFrame.lookAt((top + tip) / 2, tip), m)
	plainPart("Cord", Vector3.new(0.08, 0.5, 0.08), CFrame.new(tip - UP * 0.25), m)
	local lamp = EVB.piece("EPLamp", CFrame.new(tip - UP * 2.3) * CFrame.Angles(0, face(side), 0), 1.1)
	lamp.Parent = m
	if not lit then
		for _, d in lamp:GetDescendants() do
			if d:IsA("PointLight") then
				d:Destroy()
			end
		end
	end
	m.Parent = parent
	stats.lanterns += 1
end

local function ropeBridge(parent: Instance, a: Vector3, b: Vector3, name: string)
	local span = (b - a).Magnitude
	local sag = span * 0.045
	local n = math.max(2, math.ceil(span / BRIDGE_SEG))
	local function at(t: number): Vector3
		return a:Lerp(b, t) - UP * sag * 4 * t * (1 - t)
	end
	local model = Instance.new("Model")
	model.Name = name
	local dir = flat(b - a).Unit
	local side = Vector3.new(-dir.Z, 0, dir.X)
	local every = if span > 120 then 3 else 2
	for i = 0, n - 1 do
		local p, q = at(i / n), at((i + 1) / n)
		local x = (q - p).Unit
		local y = (UP - x * x.Y).Unit
		local k = (q - p).Magnitude / BRIDGE_SEG + 0.02
		local seg = EVB.piece("ERopeBridge", CFrame.fromMatrix((p + q) / 2, x, y), k)
		seg.Parent = model
		stats.segments += 1
		if not timberLook[1] then
			local t = seg:FindFirstChild("Timber")
			if t and t:IsA("BasePart") then
				timberLook = { t.Color, t.Material, t.MaterialVariant }
			end
		end
		if i > 0 and i < n - 1 and i % every == 0 then
			local s = if (i // every) % 2 == 0 then side else -side
			lantern(parent, (p + q) / 2 + x * BRIDGE_SEG * k / 2 + s * 3.5 * k, s, k, (i // every) % 2 == 0)
		end
	end
	for _, e in { { a, dir }, { b, -dir } } do
		local yaw = face(Vector3.new(-e[2].Z, 0, e[2].X))
		EVB.piece("EBridgePost", CFrame.new(e[1] - e[2] * 0.6) * CFrame.Angles(0, yaw, 0), 1).Parent = model
	end
	model:SetAttribute("Span", math.floor(span))
	model.Parent = parent
	stats.bridges += 1
	return model
end

-- nothing of the town may stand within 12 studs under a bridge: no roof, lamp or street at head height
local function underClear(root: Instance, mine: Instance, a: Vector3, b: Vector3, name: string)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mine }
	local worst = math.huge
	for i = 1, 19 do
		local p = a:Lerp(b, i / 20) - UP * ((b - a).Magnitude * 0.045 * 4 * (i / 20) * (1 - i / 20) + 1)
		local hit = workspace:Raycast(p, -UP * 200, params)
		if hit then
			worst = math.min(worst, p.Y - hit.Position.Y)
		end
	end
	if worst < 12 then
		warnf("%s: only %.1f studs under the bridge", name, worst)
	end
	return worst
end

-- a forest tree whose trunk or limbs run through a bridge's walking space goes to the backup; leaves may brush it
local function clearCorridor(root: Instance, bridge: Model)
	local trees = root:FindFirstChild("Trees")
	if not trees then
		return
	end
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = { trees }
	local probe = Instance.new("Part")
	probe.Anchored = true
	local bk = backupFolder()
	for _, seg in bridge:GetChildren() do
		if seg.Name ~= "ERopeBridge" or not seg:IsA("Model") then
			continue
		end
		local cf = seg:GetPivot()
		probe.Size = Vector3.new(BRIDGE_SEG * 1.1, 12, 9)
		probe.CFrame = cf * CFrame.new(0, 1, 0)
		for _, part in workspace:GetPartsInPart(probe, op) do
			if part.Name:sub(1, 4) ~= "Bark" then
				continue
			end
			local m = part:FindFirstAncestorOfClass("Model")
			while m and m.Parent ~= trees do
				m = m:FindFirstAncestorOfClass("Model")
			end
			if m and m.Parent == trees then
				m:SetAttribute("CanopyFrom", "Trees")
				m.Parent = bk
				stats.cleared += 1
			end
		end
	end
	probe:Destroy()
end

local function link(parent: Instance, root: Instance, a: Giant, b: Giant, name: string)
	local ia, ib = nearestGap(a, b.deck), nearestGap(b, a.deck)
	a.used[ia], b.used[ib] = true, true
	local pa, pb = a.gaps[ia], b.gaps[ib]
	local m = ropeBridge(parent, pa, pb, name)
	clearCorridor(root, m)
	m:SetAttribute("Under", math.floor(underClear(root, parent.Parent :: Instance, pa, pb, name)))
	local offA = math.deg(math.acos(math.clamp(flat(pa - a.deck).Unit:Dot(flat(pb - pa).Unit), -1, 1)))
	local offB = math.deg(math.acos(math.clamp(flat(pb - b.deck).Unit:Dot(flat(pa - pb).Unit), -1, 1)))
	m:SetAttribute("OffAxis", math.floor(math.max(offA, offB)))
	if math.max(offA, offB) > 35 then
		warnf("%s leaves a gap %d degrees off its axis", name, math.floor(math.max(offA, offB)))
	end
end

-- an unused gap gets the deck gate the canopy village uses
local function closeGaps(parent: Instance, gi: Giant)
	for i, gap in gi.gaps do
		if not gi.used[i] then
			local out = flat(gap - gi.deck).Unit
			EVB.piece("EDeckGate", CFrame.new(gi.deck) * CFrame.Angles(0, math.atan2(out.Z, -out.X), 0), 1).Parent = gi.model
		end
	end
end

local function solidsNear(root: Instance, mine: Instance, p: Vector3, size: Vector3): boolean
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { workspace.Terrain }
	local skip = {}
	for _, n in { "Trees", "Flora", "Rocks" } do
		local f = root:FindFirstChild(n)
		if f then
			table.insert(skip, f)
		end
	end
	op.FilterDescendantsInstances = { workspace.Terrain, table.unpack(skip) }
	for _, part in workspace:GetPartBoundsInBox(CFrame.new(p), size, op) do
		if part.CanCollide and part:IsDescendantOf(root) then
			return true
		end
	end
	return false
end

-- small props round the deck's outer rail, kept off the bridge gaps, the pod, and anywhere the stair comes through
local function deckProps(gi: Giant, list: { string }, root: Instance)
	local box = Instance.new("Folder")
	box.Name = "Props"
	box.Parent = gi.model
	local podDir = Vector3.zero
	local pod = gi.model:FindFirstChild("EPod")
	if pod and pod:IsA("Model") then
		podDir = flat(pod:GetPivot().Position - gi.deck).Unit
	end
	local stairParts = {}
	local stair = gi.model:FindFirstChild("EGiantStair")
	if stair then
		for _, d in stair:GetDescendants() do
			if d:IsA("BasePart") and d.Name == "Collider" then
				table.insert(stairParts, d)
			end
		end
	end
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = stairParts
	local placed = 0
	for step = 0, 23 do
		if placed >= #list then
			break
		end
		local ang = step / 24 * math.pi * 2 + gi.yaw
		local dir = Vector3.new(math.cos(ang), 0, math.sin(ang))
		local nearGap = false
		for _, gap in gi.gaps do
			if flat(gap - gi.deck).Unit:Dot(dir) > 0.86 then
				nearGap = true
			end
		end
		if nearGap or (podDir.Magnitude > 0 and podDir:Dot(dir) > 0.7) then
			continue
		end
		local p = gi.deck + dir * 19.6
		if #workspace:GetPartBoundsInBox(CFrame.new(p + UP * 3), Vector3.new(7, 7, 7), op) > 0 then
			continue
		end
		local name = list[placed + 1]
		local yaw = face(-dir)
		local prop = EVB.piece(name, CFrame.new(p) * CFrame.Angles(0, yaw, 0), 1)
		noPink(prop)
		prop.Parent = box
		placed += 1
		stats.props += 1
	end
end

-- a lantern beside each stair door and a treehouse at the foot of one tree in some clusters
local function footDress(parent: Instance, root: Instance, gi: Giant, cl: Cluster, idx: number)
	local out = flat(gi.foot - gi.pos)
	if out.Magnitude < 1 then
		return
	end
	out = out.Unit
	local side = Vector3.new(-out.Z, 0, out.X)
	local spot = gi.foot + out * 3 + side * 5
	local hit = ground(spot.X, spot.Z)
	if hit then
		local lamp = EVB.piece("ESStoneLantern", CFrame.new(hit.Position - UP * 0.2) * CFrame.Angles(0, face(out), 0), 1)
		lamp.Parent = gi.model
	end
	if not cl.house or idx ~= 1 then
		return
	end
	-- the ground treehouse stands off the stair foot, its door turned back toward the giant
	for _, ang in { 0, 0.6, -0.6, 1.2, -1.2, 1.8, -1.8, 2.6, -2.6 } do
		local dir = (CFrame.Angles(0, ang, 0) * out).Unit
		local p = gi.pos + dir * 62
		local h = ground(p.X, p.Z)
		if not h or h.Material == Enum.Material.Water or math.abs(h.Position.Y - gi.pos.Y) > 8 then
			continue
		end
		if solidsNear(root, parent, h.Position + UP * 20, Vector3.new(46, 36, 46)) then
			continue
		end
		local ok = true
		for _, s in EVB.Streets and EVB.Districts or {} do
			for _, st in s.streets or {} do
				for i = 1, #st.pts - 1 do
					local a, b = Vector2.new(st.pts[i].X, st.pts[i].Z), Vector2.new(st.pts[i + 1].X, st.pts[i + 1].Z)
					local q = Vector2.new(p.X, p.Z)
					local ab = b - a
					local t = math.clamp((q - a):Dot(ab) / ab:Dot(ab), 0, 1)
					if (a + ab * t - q).Magnitude < st.width / 2 + 26 then
						ok = false
					end
				end
			end
		end
		if not ok then
			continue
		end
		clearAround(root, h.Position, 26, 22)
		local toward = flat(gi.foot - h.Position).Unit
		local house = EVB.piece("ETreeHouse", CFrame.new(h.Position - UP * 0.4) * CFrame.Angles(0, face(toward) + math.pi + 0.77, 0), 1)
		noPink(house)
		roofTint(house, EVB.Roofs[cl.roof] or EVB.Roofs.neutral, hash01(p.X, p.Z, 9))
		house.Name = "ETreeHouse"
		house:SetAttribute("Cluster", cl.name)
		house.Parent = parent
		stats.houses += 1
		return
	end
	warnf("%s: no room for its ground treehouse", cl.name)
end

-- the cluster that reaches the canopy village opens the village deck's gated gap and bridges to it
local function joinOld(parent: Instance, root: Instance, gi: Giant, at: { number }, cl: Cluster)
	local canopy = root:FindFirstChild("Canopy")
	if not canopy then
		return
	end
	local target = Vector3.new(at[1], 0, at[2])
	local deck: Model? = nil
	for _, m in canopy:GetChildren() do
		if m.Name == "EGiantDeck" and m:IsA("Model") and flat(m:GetPivot().Position - target).Magnitude < 12 then
			deck = m
		end
	end
	if not deck then
		warnf("%s: no village deck at %d,%d", cl.name, at[1], at[2])
		return
	end
	local dpos = deck:GetPivot().Position
	local best, bd = nil, -math.huge
	for _, m in EVB.marksOf("EGiantDeck", deck:GetPivot(), 1) do
		if m.kind == "Bridge" then
			local d = flat(m.cf.Position - dpos).Unit:Dot(flat(gi.deck - dpos).Unit)
			if d > bd then
				best, bd = m.cf.Position, d
			end
		end
	end
	if not best then
		return
	end
	local gapDir = flat(best - dpos).Unit
	local bk = backupFolder()
	for _, m in canopy:GetChildren() do
		if m.Name == "EDeckGate" and m:IsA("Model") and flat(m:GetPivot().Position - dpos).Magnitude < 2 then
			local c = m:GetBoundingBox()
			if flat(c.Position - dpos).Unit:Dot(gapDir) > 0.9 then
				m:SetAttribute("CanopyFrom", "Canopy")
				m.Parent = bk
			end
		end
	end
	local i = nearestGap(gi, best)
	gi.used[i] = true
	local name = cl.name .. "_JoinVillage"
	local m = ropeBridge(parent, gi.gaps[i], best, name)
	clearCorridor(root, m)
	m:SetAttribute("Under", math.floor(underClear(root, parent.Parent :: Instance, gi.gaps[i], best, name)))
	stats.joined += 1
end

function CanopyBridges.clear(root: Instance)
	local f = root:FindFirstChild("CanopyBridges")
	if f then
		f:Destroy()
	end
	local bk = ServerStorage:FindFirstChild("HomelandOld")
	local v = bk and bk:FindFirstChild("CanopyBridgesV")
	if v then
		for _, m in v:GetChildren() do
			local from = m:GetAttribute("CanopyFrom")
			local dest = from and root:FindFirstChild(from)
			if dest then
				m.Parent = dest
			end
		end
	end
end

function CanopyBridges.run(root: Instance, ElderVibeBuild: any, opts: any?): { [string]: any }
	local o = opts or {}
	EVB = ElderVibeBuild
	if o.prepare then
		ElderVibeBuild.prepare()
	end
	for k in stats do
		stats[k] = 0
	end
	table.clear(warnings)
	CanopyBridges.clear(root)
	local top = Instance.new("Folder")
	top.Name = "CanopyBridges"
	top.Parent = root
	local canopy = folder(top, "Canopy")
	local bridges = folder(top, "Bridges")
	local houses = folder(top, "Houses")
	for ci, cl in CLUSTERS do
		if o.only and not table.find(o.only, cl.name) then
			continue
		end
		local list: { Giant? } = {}
		local pts = {}
		for i, t in cl.trees do
			pts[i] = Vector3.new(t[1], 0, t[2])
		end
		for i, t in cl.trees do
			local dirs = {}
			for _, l in cl.links do
				if l[1] == i then
					table.insert(dirs, flat(pts[l[2]] - pts[i]).Unit)
				elseif l[2] == i then
					table.insert(dirs, flat(pts[l[1]] - pts[i]).Unit)
				end
			end
			if cl.join and i == 1 then
				table.insert(dirs, flat(Vector3.new(cl.join[1], 0, cl.join[2]) - pts[i]).Unit)
			end
			local towards = if #dirs >= 2 then (dirs[1] - dirs[2]).Unit elseif #dirs == 1 then dirs[1] else Vector3.xAxis
			list[i] = giant(canopy, root, t[1], t[2], towards, cl, i)
			task.wait()
		end
		for li, l in cl.links do
			local a, b = list[l[1]], list[l[2]]
			if a and b then
				link(bridges, root, a, b, string.format("%s_Bridge%d", cl.name, li))
			end
		end
		if cl.join and list[1] then
			joinOld(bridges, root, list[1] :: Giant, cl.join, cl)
		end
		for i, gi in list do
			if gi then
				closeGaps(canopy, gi)
				deckProps(gi, DECKS[cl.deck] or DECKS.store, root)
				footDress(houses, root, gi, cl, i)
			end
		end
		stats.clusters += 1
		task.wait()
	end
	local village = root:FindFirstChild("Canopy")
	for _, d in (if village then village:GetChildren() else {}) do
		if d:IsA("Model") and d.Name == "EGiantDeck" then
			stats.wells += openWell(d)
		end
	end
	for _, d in root:GetDescendants() do
		if d:IsA("Model") and d.Name == "EGiant" and d.Parent then
			local stair = d.Parent:FindFirstChild("EGiantStair") :: Model?
			if d.Parent == village then
				stair = nil
				for _, s in d.Parent:GetChildren() do
					if s.Name == "EGiantStair" and (s :: Model):GetPivot().Position:FuzzyEq(d:GetPivot().Position, 2) then
						stair = s :: Model
					end
				end
			end
			if stair then
				stats.stairTrims += clearStair(d, stair)
			end
		end
	end
	for _, d in top:GetDescendants() do
		if d:IsA("Seat") then
			d:SetAttribute("Elderwood", true)
		end
	end
	local lightReport = ""
	if o.lights ~= false then
		local LightPass = require(script.Parent.LightPass) :: any
		local rules = table.clone(ElderVibeBuild.LightRules)
		rules.sparse = table.clone(rules.sparse)
		rules.sparse.Canopy = 18
		rules.rooms = table.clone(rules.rooms)
		rules.rooms.EPod = 1
		lightReport = LightPass.run(top, rules, "ElderLightsDropped")
	end
	local parts = 0
	for _, d in top:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		end
	end
	return { stats = table.clone(stats), warnings = table.clone(warnings), parts = parts, lights = lightReport }
end

return CanopyBridges
