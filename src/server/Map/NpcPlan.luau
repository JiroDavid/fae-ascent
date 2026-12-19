--!strict
-- Edit-time planner for the ambient townsfolk. Run in Studio Edit:
--   print(require(game.ServerScriptService.Server.Map.NpcPlan).run())
-- and save the returned source as src/shared/Data/NpcPlaces.luau. It reads the built towns (doors, counters,
-- NpcSpots, seats, anvils, stalls, gates, piers, Aster's *_NPC markers) and walks every route with
-- PathfindingService once, so the client never pathfinds.
local PathfindingService = game:GetService("PathfindingService")

local NpcPlan = {}

local rng = Random.new(1219)
local slots: { string } = {}
local routes: { string } = {}
local counts: { [string]: number } = {}
local doors: { Vector3 } = {}

local downParams = RaycastParams.new()
downParams.IgnoreWater = false
-- the ground is what players stand on: collidable parts, even ones the query flags skip
local standParams = RaycastParams.new()
standParams.RespectCanCollide = true

local function r1(n: number): string
	return string.format("%.2f", n)
end

local function yawOf(dir: Vector3): number
	return math.atan2(-dir.X, -dir.Z)
end

local function floorAt(p: Vector3, up: number?, depth: number?): RaycastResult?
	local from = p + Vector3.new(0, up or 2.5, 0)
	local hit = workspace:Raycast(from, Vector3.new(0, -(depth or 8), 0), standParams)
	return hit
end

local overlap = OverlapParams.new()
overlap.RespectCanCollide = true

local probe = Instance.new("Part")
probe.Anchored, probe.CanCollide, probe.CanQuery, probe.CanTouch = true, false, false, false
probe.Transparency = 1

-- a body-sized box above the floor must be free of collidable parts (exact shapes, not mesh bounds)
local function clear(feet: Vector3, half: number?): boolean
	local w = half or 0.7
	probe.Size = Vector3.new(w * 2, 4.2, w * 2)
	probe.CFrame = CFrame.new(feet + Vector3.new(0, 2.75, 0))
	probe.Parent = workspace
	local parts = workspace:GetPartsInPart(probe, overlap)
	probe.Parent = nil
	return #parts == 0
end

local loose = OverlapParams.new()

-- outdoors also keep out of the big non-collidable meshes (house plinths, porches, stalls): a body standing
-- inside one shows only a head
local function clearStrict(feet: Vector3, half: number?): boolean
	local w = half or 0.6
	probe.Size = Vector3.new(w * 2, 4.2, w * 2)
	probe.CFrame = CFrame.new(feet + Vector3.new(0, 2.6, 0))
	probe.Parent = workspace
	local parts = workspace:GetPartsInPart(probe, loose)
	probe.Parent = nil
	for _, q in parts do
		if q.CanCollide or q.Size.Magnitude > 9 then
			return false
		end
	end
	return true
end

-- a walking body from the knees up: low steps and kerbs do not count
local function clearWalk(feet: Vector3): boolean
	probe.Size = Vector3.new(0.9, 3.6, 0.9)
	probe.CFrame = CFrame.new(feet + Vector3.new(0, 2.9, 0))
	probe.Parent = workspace
	local parts = workspace:GetPartsInPart(probe, loose)
	probe.Parent = nil
	for _, q in parts do
		if q.CanCollide or q.Size.Magnitude > 9 then
			return false
		end
	end
	return true
end

local function nearDoor(p: Vector3, r: number): boolean
	for _, d in doors do
		if (Vector3.new(d.X - p.X, 0, d.Z - p.Z)).Magnitude < r and math.abs(d.Y - p.Y) < 6 then
			return true
		end
	end
	return false
end

local function add(kind: string, home: string, feet: Vector3, yaw: number, tag: string?)
	table.insert(
		slots,
		string.format(
			'\t\t{ "%s", "%s", %s, %s, %s, %s%s },',
			kind,
			home,
			r1(feet.X),
			r1(feet.Y),
			r1(feet.Z),
			string.format("%.3f", yaw),
			if tag then string.format(', "%s"', tag) else ""
		)
	)
	counts[home .. "." .. kind] = (counts[home .. "." .. kind] or 0) + 1
end

local function standAt(marker: Vector3): Vector3?
	local hit = floorAt(marker, 1.5, 6)
	if not hit then
		return nil
	end
	local feet = hit.Position
	if not clear(feet, 0.55) then
		return nil
	end
	return feet
end

local function flat(v: Vector3): Vector3
	local f = Vector3.new(v.X, 0, v.Z)
	return if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
end

local function seatSlot(home: string, seat: BasePart, tag: string?)
	if seat:IsA("Seat") and (seat :: Seat).Occupant then
		return
	end
	local top = seat.Position + seat.CFrame.UpVector * (seat.Size.Y / 2)
	add("sit", home, top, yawOf(flat(seat.CFrame.LookVector)), tag)
end

-- the homeland towns: shops, homes, taverns, smithies
local function town(home: string, root: Folder, tavernTypes: { [string]: boolean })
	local houses = root:FindFirstChild("Houses")
	if not houses then
		return
	end
	for _, h in houses:GetChildren() do
		local door = h:GetAttribute("Door")
		if typeof(door) == "Vector3" then
			table.insert(doors, door)
		end
	end
	for _, h in houses:GetChildren() do
		local door = h:GetAttribute("Door")
		if typeof(door) ~= "Vector3" then
			continue
		end
		local tavern = tavernTypes[h.Name] == true
		for _, c in h:GetChildren() do
			if c.Name == "Counter" and c:IsA("BasePart") then
				-- the marker sits on or at the counter; the keeper stands on the side away from the door
				local cands = {}
				for _, v in { c.CFrame.LookVector, -c.CFrame.LookVector, c.CFrame.RightVector, -c.CFrame.RightVector } do
					for _, d in { 2.2, 3 } do
						table.insert(cands, c.Position + flat(v) * d)
					end
				end
				table.sort(cands, function(a, b)
					return (a - door).Magnitude > (b - door).Magnitude
				end)
				for _, p in cands do
					local hit = floorAt(p, 0.5, 5)
					if hit and hit.Position.Y < c.Position.Y + 0.3 and clear(hit.Position, 0.55) then
						add("keeper", home, hit.Position, yawOf(flat(c.Position - hit.Position)), h.Name)
						break
					end
				end
			end
		end
		local spots = {}
		for _, c in h:GetChildren() do
			if c.Name == "NpcSpot" and c:IsA("BasePart") then
				table.insert(spots, c)
			end
		end
		local want = if tavern then 2 elseif rng:NextNumber() < 0.45 then 1 else 0
		for i = 1, math.min(want, #spots) do
			local s = table.remove(spots, rng:NextInteger(1, #spots)) :: BasePart
			local feet = standAt(s.Position)
			if feet then
				local look = flat(door - feet)
				local turn = rng:NextNumber(-0.9, 0.9)
				add("idle", home, feet, yawOf(look) + turn, "inside")
			end
		end
		local seats = {}
		for _, d in h:GetDescendants() do
			if d:IsA("Seat") then
				table.insert(seats, d)
			end
		end
		local sit = if tavern then math.min(#seats, 4) elseif rng:NextNumber() < 0.35 then 1 else 0
		for _ = 1, math.min(sit, #seats) do
			local s = table.remove(seats, rng:NextInteger(1, #seats)) :: Seat
			seatSlot(home, s, if tavern then "tavern" else "home")
		end
	end
	-- benches and seats outside the houses
	for _, d in root:GetDescendants() do
		if d:IsA("Seat") and not d:FindFirstAncestor("Houses") and rng:NextNumber() < 0.3 then
			seatSlot(home, d, "bench")
		end
	end
end

-- a stand point beside a model: tries the given local offsets, first clear one wins
local function besides(cf: CFrame, offsets: { Vector3 }, avoidDoors: boolean): Vector3?
	for _, o in offsets do
		local p = cf:PointToWorldSpace(o)
		local hit = floorAt(p, 3, 10)
		if hit and hit.Material ~= Enum.Material.Water then
			local feet = hit.Position
			if clearStrict(feet) and not (avoidDoors and nearDoor(feet, 4.5)) then
				return feet
			end
		end
	end
	return nil
end

local function smiths(home: string, root: Instance)
	for _, a in root:GetDescendants() do
		if a.Name == "FAnvil" and a:IsA("Model") and a:GetAttribute("ForgeWork") then
			local cf = a:GetBoundingBox()
			local feet = besides(cf, {
				Vector3.new(0, 0, 3.0),
				Vector3.new(0, 0, -3.0),
				Vector3.new(4.2, 0, 0),
				Vector3.new(-4.2, 0, 0),
			}, true)
			if feet then
				add("smith", home, feet, yawOf(flat(cf.Position - feet)))
			end
		end
	end
end

local function nearestDoorDir(p: Vector3): Vector3
	local best, bd = nil :: Vector3?, math.huge
	for _, d in doors do
		local m = (d - p).Magnitude
		if m < bd then
			best, bd = d, m
		end
	end
	return if best then flat(best - p) else Vector3.new(0, 0, -1)
end

local function stalls(home: string, root: Instance)
	for _, s in root:GetDescendants() do
		if (s.Name == "FStall" or s.Name == "Stall" or s.Name == "EStall") and s:IsA("Model") then
			local cf, size = s:GetBoundingBox()
			local toStreet = nearestDoorDir(cf.Position)
			local back = -toStreet
			local feet: Vector3? = nil
			for _, k in { 0.25, 0.1, 0.4, 0.55 } do
				local p = cf.Position + back * (math.min(size.X, size.Z) * k)
				local hit = floorAt(Vector3.new(p.X, cf.Position.Y - size.Y / 2 + 1, p.Z), 2, 6)
				if hit and clear(hit.Position, 0.6) then
					feet = hit.Position
					break
				end
			end
			if feet then
				add("stall", home, feet, yawOf(toStreet))
			end
		end
	end
end

local function guardsAt(home: string, cf: CFrame, offsets: { Vector3 }, kind: string?)
	for _, o in offsets do
		local p = cf:PointToWorldSpace(o)
		local hit = floorAt(p, 4, 12)
		if hit and hit.Material ~= Enum.Material.Water and clearStrict(hit.Position) then
			local face = flat(cf:VectorToWorldSpace(Vector3.new(0, 0, if o.Z < 0 then -1 else 1)))
			add(kind or "guard", home, hit.Position, yawOf(face))
		end
	end
end

-- pier decks whose edge hangs over water get a fisher sitting on the edge
local function fishers(home: string, piers: Instance, chance: number)
	for _, deck in piers:GetChildren() do
		if deck.Name ~= "Deck" or not deck:IsA("Model") or rng:NextNumber() > chance then
			continue
		end
		local cf, size = deck:GetBoundingBox()
		for _, o in { Vector3.new(size.X / 2, 0, 0), Vector3.new(-size.X / 2, 0, 0), Vector3.new(0, 0, size.Z / 2), Vector3.new(0, 0, -size.Z / 2) } do
			local edge = cf:PointToWorldSpace(o * 0.86)
			local out = flat(cf:VectorToWorldSpace(o))
			local top = floorAt(edge + Vector3.new(0, size.Y, 0), 1, size.Y + 4)
			local below = workspace:Raycast(edge + out * 2 + Vector3.new(0, 1, 0), Vector3.new(0, -20, 0), downParams)
			if
				top
				and top.Instance:IsDescendantOf(deck)
				and below
				and below.Instance:IsA("Terrain")
				and below.Material == Enum.Material.Water
			then
				add("fisher", home, top.Position, yawOf(out))
				break
			end
		end
	end
end

local agent = PathfindingService:CreatePath({
	AgentRadius = 1.6,
	AgentHeight = 5,
	AgentCanJump = false,
	AgentCanClimb = false,
	WaypointSpacing = 3,
	Costs = { Water = math.huge },
})

local function leg(a: Vector3, b: Vector3): { Vector3 }?
	local ok = pcall(function()
		agent:ComputeAsync(a, b)
	end)
	if not ok or agent.Status ~= Enum.PathStatus.Success then
		return nil
	end
	local pts = {}
	for _, w in agent:GetWaypoints() do
		if w.Action == Enum.PathWaypointAction.Jump then
			return nil
		end
		table.insert(pts, w.Position)
	end
	return pts
end

-- keep a point only where the straight line from the last kept one would stray from the walked points
-- (0.35 studs across, 0.6 up or down) or run past 16 studs, so the line stays on the clear path
local function simplify(pts: { Vector3 }): { Vector3 }
	local outp = { pts[1] }
	local i = 1
	while i < #pts do
		local j = i + 1
		while j < #pts do
			local a, b = pts[i], pts[j + 1]
			if (b - a).Magnitude > 16 then
				break
			end
			local ok = true
			for k = i + 1, j do
				local p = pts[k]
				local ab = b - a
				local t = math.clamp((p - a):Dot(ab) / math.max(ab:Dot(ab), 1e-6), 0, 1)
				local q = a + ab * t
				local d = p - q
				if Vector3.new(d.X, 0, d.Z).Magnitude > 0.35 or math.abs(d.Y) > 0.6 then
					ok = false
					break
				end
			end
			if not ok then
				break
			end
			j += 1
		end
		table.insert(outp, pts[j])
		i = j
	end
	return outp
end

local function loop(home: string, anchors: { Vector3 }, legs: number, minD: number, maxD: number, walkers: number, tag: string?)
	if #anchors < 3 then
		return false
	end
	local start = anchors[rng:NextInteger(1, #anchors)]
	local stops = { start }
	local pts: { Vector3 } = { start }
	local stopIdx = { 1 }
	local here = start
	for _ = 1, legs do
		local found = false
		for _ = 1, 14 do
			local nxt = anchors[rng:NextInteger(1, #anchors)]
			local d = (nxt - here).Magnitude
			if d >= minD and d <= maxD then
				local p = leg(here, nxt)
				if p then
					for i = 2, #p do
						table.insert(pts, p[i])
					end
					table.insert(stopIdx, #pts)
					table.insert(stops, nxt)
					here = nxt
					found = true
					break
				end
			end
		end
		if not found then
			break
		end
	end
	if #stops < 3 then
		return false
	end
	local back = leg(here, start)
	if not back then
		return false
	end
	for i = 2, #back do
		table.insert(pts, back[i])
	end
	-- the pathfinder only sees collidable geometry: every 2 studs the body must also clear lamp posts, rails and
	-- house meshes; a blocked point is nudged sideways up to 1.6 studs, and a loop that cannot be is dropped
	local dense: { Vector3 } = { pts[1] }
	for i = 1, #pts - 1 do
		local a, b = pts[i], pts[i + 1]
		local n = math.max(1, math.ceil((b - a).Magnitude / 2))
		for k = 1, n do
			table.insert(dense, a:Lerp(b, k / n))
		end
	end
	for i, p in dense do
		if not clearWalk(p) then
			local nxt = dense[math.min(i + 1, #dense)] - dense[math.max(i - 1, 1)]
			local side = Vector3.new(-nxt.Z, 0, nxt.X)
			side = if side.Magnitude > 0.01 then side.Unit else Vector3.xAxis
			local fixed = false
			for _, o in { 0.8, -0.8, 1.6, -1.6 } do
				local q = p + side * o
				local hit = floorAt(q, 2, 5)
				if hit and math.abs(hit.Position.Y - p.Y) < 1.5 and clearWalk(hit.Position) then
					dense[i] = hit.Position
					fixed = true
					break
				end
			end
			if not fixed then
				counts[home .. ".routeRejected"] = (counts[home .. ".routeRejected"] or 0) + 1
				return false
			end
		end
	end
	pts = dense
	pts = simplify(pts)
	-- stops are re-found after simplifying by nearest point
	local idx = {}
	for _, s in stops do
		local best, bd = 1, math.huge
		for i, p in pts do
			local m = (p - s).Magnitude
			if m < bd then
				best, bd = i, m
			end
		end
		table.insert(idx, best)
	end
	local coords = {}
	for _, p in pts do
		table.insert(coords, string.format("%.1f,%.1f,%.1f", p.X, p.Y, p.Z))
	end
	table.insert(
		routes,
		string.format(
			'\t\t{ home = "%s", walkers = %d,%s stops = { %s }, pts = { %s } },',
			home,
			walkers,
			if tag then string.format(' tag = "%s",', tag) else "",
			table.concat(idx, ", "),
			table.concat(coords, ", ")
		)
	)
	counts[home .. ".route"] = (counts[home .. ".route"] or 0) + 1
	counts[home .. ".walker"] = (counts[home .. ".walker"] or 0) + walkers
	return true
end

local function doorFronts(root: Folder, village: string?): { Vector3 }
	local list = {}
	for _, h in (root:FindFirstChild("Houses") :: Instance):GetChildren() do
		local door, out = h:GetAttribute("Door"), h:GetAttribute("Out")
		if typeof(door) == "Vector3" and typeof(out) == "Vector3" and (not village or h:GetAttribute("Village") == village) then
			local p = door + out * 4.5
			local hit = floorAt(p, 3, 8)
			if hit and hit.Material ~= Enum.Material.Water then
				table.insert(list, hit.Position)
			end
		end
	end
	return list
end

local function villages(root: Folder): { [string]: number }
	local v = {}
	for _, h in (root:FindFirstChild("Houses") :: Instance):GetChildren() do
		local name = h:GetAttribute("Village")
		if type(name) == "string" then
			v[name] = (v[name] or 0) + 1
		end
	end
	return v
end

local function townRoutes(home: string, root: Folder, perHouses: number)
	for village, n in villages(root) do
		local anchors = doorFronts(root, village)
		local want = math.clamp(math.floor(n / perHouses + 0.5), 1, 30)
		local made, tries = 0, 0
		while made < want and tries < want * 5 do
			tries += 1
			if loop(home, anchors, rng:NextInteger(3, 5), 25, 130, rng:NextInteger(3, 4)) then
				made += 1
			end
			task.wait()
		end
	end
end

local ASTER_ROLE: { [string]: string } = {
	Gatehouse = "guard",
	Barracks = "trainee",
	Castle = "guard",
	Smithy = "smith",
	SmithWidow = "smith",
	Armoury = "keeper",
	Swordpolisher = "keeper",
	Scholar = "student",
	SwordAcad = "trainee",
	MagicAcad = "student",
	Records = "keeper",
	Exchange = "keeper",
	Town = "keeper",
}

local function aster()
	local counters: { BasePart } = {}
	local markers: { BasePart } = {}
	local benches: { BasePart } = {}
	for _, m in workspace:GetChildren() do
		if m.Name:sub(1, 5) ~= "Aster" or not m:IsA("Model") then
			continue
		end
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				if d.Name:match("_Counter_%d+$") then
					table.insert(counters, d)
				elseif d.Name:match("_NPC_%d+$") then
					table.insert(markers, d)
				elseif d.Name:match("_Seat_%d+$") then
					table.insert(benches, d)
				end
			end
		end
	end
	for _, mk in markers do
		local prefix = mk.Name:match("^(.-)_NPC_%d+$") or ""
		local key = prefix:match("([%a]+)$") or prefix
		local role = ASTER_ROLE[key] or ASTER_ROLE[prefix:match("^([%a]+)") or ""]
		local near, nd = nil :: BasePart?, 7
		for _, c in counters do
			local m = (c.Position - mk.Position).Magnitude
			if m < nd then
				near, nd = c, m
			end
		end
		if not role then
			role = if near then "keeper" elseif rng:NextNumber() < 0.6 then "idle" else nil
		end
		if not role or (role == "idle" and rng:NextNumber() < 0.35) then
			continue
		end
		local feet = standAt(mk.Position + Vector3.new(0, 0.5, 0))
		if feet then
			local yaw = if near then yawOf(flat(near.Position - feet)) else rng:NextNumber(-math.pi, math.pi)
			add(role, "aster", feet, yaw, prefix)
		end
	end
	for _, b in benches do
		if rng:NextNumber() < 0.25 then
			local top = b.Position + Vector3.new(0, b.Size.Y / 2, 0)
			add("bench", "aster", top, yawOf(flat(b.CFrame.LookVector)), string.format("%.2f", b.Size.X))
		end
	end
	-- streets: open-sky paving sampled on a grid, then looped with the pathfinder
	local anchors = {}
	local up = RaycastParams.new()
	for x = -1100, 900, 22 do
		for z = -420, 420, 22 do
			local hit = workspace:Raycast(Vector3.new(x, 600, z), Vector3.new(0, -800, 0), downParams)
			if hit and not hit.Instance:IsA("Terrain") then
				local n = hit.Instance.Name
				if
					(n:find("Floor") or n:find("Pave") or n:find("Plaza") or n:find("Grounds") or n:find("Road") or n:find("Street"))
					and clear(hit.Position, 1.2)
				then
					local sky = workspace:Raycast(hit.Position + Vector3.new(0, 0.5, 0), Vector3.new(0, 60, 0), up)
					if not sky then
						table.insert(anchors, hit.Position)
					end
				end
			end
		end
		task.wait()
	end
	counts["aster.anchors"] = #anchors
	-- cluster anchors into districts so loops stay local
	local cells: { [string]: { Vector3 } } = {}
	for _, a in anchors do
		local k = math.floor(a.X / 260) .. ":" .. math.floor(a.Z / 260)
		cells[k] = cells[k] or {}
		table.insert(cells[k], a)
	end
	for _, list in cells do
		local want = math.clamp(math.floor(#list / 14 + 0.5), 0, 9)
		local made, tries = 0, 0
		while made < want and tries < want * 5 do
			tries += 1
			if loop("aster", list, rng:NextInteger(3, 5), 30, 150, rng:NextInteger(2, 4)) then
				made += 1
			end
			task.wait()
		end
	end
	-- the barracks yard (fenced, east of the barracks): a trainee at each of the three dummies (Items 71-73,
	-- x 716) and two sparring pairs in the open lane between the dummies and the archery butts (x 730)
	local props = workspace.AsterHighSet:FindFirstChild("Props_Barracks")
	if props then
		for _, n in { 71, 72, 73 } do
			local dummy = props:FindFirstChild("Barracks_Props_Item_" .. n)
			if dummy and dummy:IsA("BasePart") then
				local hit = floorAt(dummy.Position - Vector3.new(3.4, 2, 0), 3, 8)
				if hit then
					add("spar", "aster", hit.Position, yawOf(Vector3.new(1, 0, 0)), "D")
				end
			end
		end
	end
	for _, z in { -203, -217 } do
		local a = floorAt(Vector3.new(720.6, 226, z), 3, 8)
		local b = floorAt(Vector3.new(724.0, 226, z), 3, 8)
		if a and b and clear(a.Position, 0.6) and clear(b.Position, 0.6) then
			add("spar", "aster", a.Position, yawOf(Vector3.new(1, 0, 0)), "A")
			add("spar", "aster", b.Position, yawOf(Vector3.new(-1, 0, 0)), "B")
		end
	end
end

local function gates()
	local f = workspace.ForgeVibe:FindFirstChild("FGate", true)
	if f and f:IsA("Model") then
		guardsAt("forge", f:GetPivot(), {
			Vector3.new(10, 0, -14),
			Vector3.new(-10, 0, -14),
			Vector3.new(10, 0, 14),
			Vector3.new(-10, 0, 14),
		})
	end
	local m = workspace.MoonVibe:FindFirstChild("MGate", true)
	if m and m:IsA("Model") then
		guardsAt("moon", m:GetPivot(), { Vector3.new(7, 0, -4), Vector3.new(-7, 0, 4) }, "keeper")
	end
	for _, g in workspace.ElderVibe:GetDescendants() do
		if g.Name == "EDeckGate" and g:IsA("Model") then
			guardsAt("elder", g:GetPivot(), { Vector3.new(3, 0, 8.5) }, "watcher")
		end
	end
end

local function gardeners(root: Folder, chance: number)
	for _, h in (root:FindFirstChild("Houses") :: Instance):GetChildren() do
		local door, out = h:GetAttribute("Door"), h:GetAttribute("Out")
		if typeof(door) ~= "Vector3" or typeof(out) ~= "Vector3" or rng:NextNumber() > chance then
			continue
		end
		local side = out:Cross(Vector3.yAxis).Unit
		for _, s in { 1, -1 } do
			local p = door + out * 2.2 + side * s * 4.2
			local hit = floorAt(p, 3, 8)
			if hit and hit.Material ~= Enum.Material.Water and clearStrict(hit.Position) and not nearDoor(hit.Position, 3.5) then
				add("gardener", "elder", hit.Position, yawOf(side * s + out * 0.3))
				break
			end
		end
	end
end

function NpcPlan.run(): string
	table.clear(slots)
	table.clear(routes)
	table.clear(counts)
	table.clear(doors)
	local moon, forge, elder = workspace.MoonVibe, workspace.ForgeVibe, workspace.ElderVibe
	town("moon", moon, { MTeahouse = true, MCanal = false })
	town("forge", forge, { FForgeHall = true })
	town("elder", elder, { EHerbHall = true })
	smiths("forge", forge)
	stalls("moon", moon)
	stalls("forge", forge)
	stalls("elder", elder)
	gates()
	fishers("moon", moon.Piers, 0.4)
	local eP = elder:FindFirstChild("Piers")
	if eP then
		fishers("elder", eP, 0.4)
	end
	gardeners(elder, 0.12)
	townRoutes("moon", moon, 7)
	townRoutes("forge", forge, 9)
	townRoutes("elder", elder, 8)
	aster()
	local summary = {}
	for k, v in counts do
		table.insert(summary, k .. "=" .. v)
	end
	table.sort(summary)
	return "-- generated by src/server/Map/NpcPlan.luau in Studio Edit; do not hand edit\n-- "
		.. table.concat(summary, " ")
		.. "\nreturn {\n\tslots = {\n"
		.. table.concat(slots, "\n")
		.. "\n\t},\n\troutes = {\n"
		.. table.concat(routes, "\n")
		.. "\n\t},\n}\n"
end

return NpcPlan
