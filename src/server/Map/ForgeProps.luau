--!strict
-- Street dressing for the Forge town: small clusters of working props stand against the house fronts, beside street
-- lamps and against walls along the paved streets, quays and squares, the way a busy dwarf town keeps its barrels,
-- crates, coal and anvils outside. Smithies, forge halls and warehouses get the
-- foundry set (anvils, coal, ingots, grindstones, weapon racks), houses near the harbour the quay set, the rest the
-- street set. Every piece is a clone of a prop already in ForgeVibe.Props, so it keeps that prop's meshes and its
-- simple collider, and is its own model in Props (attribute DenseProp) so it can be moved or deleted by hand.
-- Nothing with a light is used. A piece is only kept if it stands on flat dry ground with its back to a building
-- wall, the street in front of it is open, it is 7+ studs from every door and out of every doorway lane, 6+ studs
-- from every townsfolk route and worker, and it touches nothing. Rerunning removes the old dressing first.
-- Run from Studio: require(game.ServerScriptService.Server.Map.ForgeProps).dress()
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ForgeProps = {}

ForgeProps.SEED = 2212
ForgeProps.MAX = 500
ForgeProps.MAX_RACKS = 12
ForgeProps.LAMP_SHARE = 0.6
-- cluster slots along each side of a front (7.5 studs apart from 13.5 out) and the chance each one is used
ForgeProps.SLOTS = 4
ForgeProps.SHARE = 0.55
-- the street pass: grid step, the chance a grid point is tried, and the least distance between two piles
ForgeProps.GRID = 9
ForgeProps.STREET_SHARE = 0.8
ForgeProps.PILE_GAP = 12
local PAVED = {
	[Enum.Material.Cobblestone] = true,
	[Enum.Material.Pavement] = true,
	[Enum.Material.Brick] = true,
	[Enum.Material.Slate] = true,
}
local LAMP_PIECES = { "Barrel", "Crate", "Barrel", "FIngots" }

local SETS: { [string]: { { string } } } = {
	street = {
		{ "Barrel", "Barrel", "Crate" },
		{ "Crate", "Barrel" },
		{ "Barrel", "FTrough" },
		{ "FBench" },
		{ "Crate", "Crate" },
		{ "Barrel" },
		{ "FIngots", "Barrel" },
	},
	smith = {
		{ "FAnvil", "FCoal" },
		{ "FIngots", "Crate" },
		{ "WeaponRack" },
		{ "FGrind", "Barrel" },
		{ "FCoal", "FIngots" },
		{ "FAnvil", "FTrough" },
		{ "Barrel", "FAnvil" },
	},
	quay = {
		{ "Crate", "Crate", "Barrel" },
		{ "FIngots", "Crate" },
		{ "Barrel", "Barrel" },
		{ "FCoal", "Crate" },
		{ "FCart" },
	},
}
local SMITH = { FSmithy = true, FForgeHall = true, FWarehouse = true }
-- which local side of the template stands against a wall (from the props the town builder placed by walls)
local BACK: { [string]: number } = { WeaponRack = 1, FTrough = 1, FAnvil = 1, FBench = -1 }
-- a door keeps 7 studs round it plus a 16-stud lane straight out (10 studs wide plus the piece's half diagonal)
local DOOR_CLEAR = 7
local LANE_HALF = 5
local LANE_LEN = 16
local ROUTE_CLEAR = 6
local QUAY_REACH = 70

type Template = { model: Model, lift: number, size: Vector3 }

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function segDist(p: Vector3, a: Vector3, b: Vector3): number
	local ab, ap = flat(b - a), flat(p - a)
	local len2 = ab:Dot(ab)
	local t = if len2 > 0 then math.clamp(ap:Dot(ab) / len2, 0, 1) else 0
	return (ap - ab * t).Magnitude
end

local function templates(props: Instance): { [string]: Template }
	local out: { [string]: Template } = {}
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	for _, m in props:GetChildren() do
		if not m:IsA("Model") or out[m.Name] or m:GetAttribute("DenseProp") then
			continue
		end
		local lit = false
		for _, d in m:GetDescendants() do
			if d:IsA("Light") then
				lit = true
				break
			end
		end
		if lit then
			continue
		end
		params.FilterDescendantsInstances = { props }
		local pv = m:GetPivot()
		local hit = workspace:Raycast(pv.Position + Vector3.new(0, 6, 0), Vector3.new(0, -14, 0), params)
		-- a template must stand on the ground itself, not on another prop or a step
		if not hit or math.abs(pv.Position.Y - hit.Position.Y) > 1 then
			continue
		end
		local _, size = m:GetBoundingBox()
		out[m.Name] = { model = m, lift = pv.Position.Y - hit.Position.Y, size = size }
	end
	return out
end

function ForgeProps.dress(opts: { root: Instance? }?): { placed: number, tried: number, byName: { [string]: number } }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local props = root:FindFirstChild("Props")
	local houses = root:FindFirstChild("Houses")
	assert(props and houses, "ForgeVibe.Props or Houses missing")
	for _, m in props:GetChildren() do
		if m:GetAttribute("DenseProp") then
			m:Destroy()
		end
	end
	local kit = templates(props)
	local res = { placed = 0, tried = 0, byName = {} :: { [string]: number } }

	local doors: { Vector3 } = {}
	local lanes: { { Vector3 } } = {}
	for _, top in { root, workspace:FindFirstChild("ForgeCity") } do
		if not top then
			continue
		end
		for _, d in top:GetDescendants() do
			local at = d:GetAttribute("Door")
			if typeof(at) == "Vector3" then
				table.insert(doors, at)
				local out = d:GetAttribute("Out")
				if typeof(out) == "Vector3" and out.Magnitude > 0 then
					table.insert(lanes, { at, at + flat(out).Unit * LANE_LEN })
				end
			elseif d:IsA("BasePart") and (d.Name == "DoorRune" or string.find(d.Name, "Door") == 1) then
				table.insert(doors, d.Position)
			end
		end
	end
	local routes: { { Vector3 } } = {}
	local spots: { Vector3 } = {}
	local data = ReplicatedStorage:FindFirstChild("Shared")
	data = data and data:FindFirstChild("Data")
	local folk = data and data:FindFirstChild("NpcTownsfolk")
	if folk and folk:IsA("ModuleScript") then
		for _, t in require(folk) :: any do
			if t.home ~= "forge" then
				continue
			end
			if t.pos then
				table.insert(spots, t.pos)
			end
			local r = t.route
			if r then
				for i = 1, #r - 1 do
					table.insert(
						routes,
						{ Vector3.new(r[i][1], r[i][2], r[i][3]), Vector3.new(r[i + 1][1], r[i + 1][2], r[i + 1][3]) }
					)
				end
			end
		end
	end
	for _, d in workspace:GetDescendants() do
		if d:IsA("Humanoid") and d.Parent and d.Parent:IsA("Model") then
			table.insert(spots, (d.Parent :: Model):GetPivot().Position)
		end
	end
	local posts = root:FindFirstChild("TrainerPosts")
	if posts then
		for _, d in posts:GetDescendants() do
			if d:IsA("BasePart") then
				table.insert(spots, d.Position)
			end
		end
	end
	local quays: { Vector3 } = {}
	for _, name in { "ForgeDock" } do
		local m = workspace:FindFirstChild(name)
		if m and m:IsA("Model") then
			table.insert(quays, m:GetBoundingBox().Position)
		end
	end
	local piers = root:FindFirstChild("Piers")
	if piers then
		for _, m in piers:GetChildren() do
			if m:IsA("Model") and m.Name == "Deck" then
				table.insert(quays, m:GetPivot().Position)
			end
		end
	end

	-- r is the piece's half diagonal, so the clearances hold for its edges, not only its centre
	local function clearOfPeople(p: Vector3, r: number): boolean
		for _, d in doors do
			if (flat(d - p)).Magnitude < DOOR_CLEAR + r and math.abs(d.Y - p.Y) < 14 then
				return false
			end
		end
		for _, l in lanes do
			if segDist(p, l[1], l[2]) < LANE_HALF + r and math.abs(l[1].Y - p.Y) < 14 then
				return false
			end
		end
		for _, s in routes do
			if segDist(p, s[1], s[2]) < ROUTE_CLEAR + r and math.abs(s[1].Y - p.Y) < 14 then
				return false
			end
		end
		for _, s in spots do
			if (flat(s - p)).Magnitude < ROUTE_CLEAR + 2 + r and math.abs(s.Y - p.Y) < 14 then
				return false
			end
		end
		return true
	end

	local everything = RaycastParams.new()
	everything.FilterType = Enum.RaycastFilterType.Exclude
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	local probe = Instance.new("Part")
	probe.Anchored, probe.CanCollide, probe.CanTouch, probe.CanQuery = true, false, false, false
	probe.Name = "ForgePropsProbe"

	-- a piece fits if its footprint is flat dry ground at street level and its box (grown 0.3) touches nothing
	local function fits(m: Model, groundY: number): boolean
		local cf, size = m:GetBoundingBox()
		everything.FilterDescendantsInstances = { m }
		for _, o in { Vector3.new(1, 0, 1), Vector3.new(-1, 0, 1), Vector3.new(1, 0, -1), Vector3.new(-1, 0, -1) } do
			local c = cf * Vector3.new(o.X * size.X * 0.42, 0, o.Z * size.Z * 0.42)
			local hit = workspace:Raycast(Vector3.new(c.X, groundY + 4, c.Z), Vector3.new(0, -9, 0), everything)
			if not hit or math.abs(hit.Position.Y - groundY) > 0.8 then
				return false
			end
			if hit.Material == Enum.Material.Water or hit.Material == Enum.Material.CrackedLava then
				return false
			end
		end
		probe.Size = Vector3.new(size.X + 0.6, math.max(size.Y - 0.6, 0.5), size.Z + 0.6)
		probe.CFrame = cf + Vector3.new(0, 0.3, 0)
		overlap.FilterDescendantsInstances = { m, workspace.Terrain }
		probe.Parent = workspace
		local touching = workspace:GetPartsInPart(probe, overlap)
		probe.Parent = nil
		return #touching == 0
	end

	local list = {}
	for _, h in houses:GetChildren() do
		if
			h:IsA("Model")
			and typeof(h:GetAttribute("Door")) == "Vector3"
			and typeof(h:GetAttribute("Out")) == "Vector3"
		then
			table.insert(list, h)
		end
	end
	table.sort(list, function(a, b)
		local pa, pb = a:GetAttribute("Door") :: Vector3, b:GetAttribute("Door") :: Vector3
		return if pa.X ~= pb.X then pa.X < pb.X else pa.Z < pb.Z
	end)

	local rng = Random.new(ForgeProps.SEED)
	local racks = 0
	for _, h in list do
		if res.placed >= ForgeProps.MAX then
			break
		end
		local door = h:GetAttribute("Door") :: Vector3
		local out = flat(h:GetAttribute("Out") :: Vector3).Unit
		local along = Vector3.new(-out.Z, 0, out.X)
		local set = "street"
		if SMITH[h.Name] then
			set = "smith"
		else
			for _, q in quays do
				if (flat(q - door)).Magnitude < QUAY_REACH then
					set = "quay"
					break
				end
			end
		end
		for _, side in { -1, 1 } do
			for slot = 0, ForgeProps.SLOTS - 1 do
				if rng:NextNumber() > ForgeProps.SHARE then
					continue
				end
				local group = SETS[set][rng:NextInteger(1, #SETS[set])]
				everything.FilterDescendantsInstances = { props }
				-- the house wall at this slot along the front, hit from the street side at knee height
				local s = side * (13.5 + slot * 7.5 + rng:NextNumber(0, 2))
				local wall =
					workspace:Raycast(door + along * s + out * 8 + Vector3.new(0, 2.5, 0), -out * 16, everything)
				if not (wall and wall.Instance:IsDescendantOf(h)) then
					continue
				end
				local normal = flat(wall.Normal)
				if normal.Magnitude < 0.9 or normal.Unit:Dot(out) < 0.85 then
					continue
				end
				normal = normal.Unit
				-- a sloped batter or plinth at the wall foot pushes the row out to stand clear of it
				local face = flat(wall.Position)
				local foot =
					workspace:Raycast(wall.Position + normal * 6 - Vector3.new(0, 1.9, 0), -normal * 8, everything)
				if foot and foot.Instance:IsDescendantOf(h) then
					local ahead = flat(foot.Position - wall.Position):Dot(normal)
					if ahead > 0 then
						face += normal * ahead
					end
				end
				local tangent = Vector3.new(-normal.Z, 0, normal.X)
				-- the cluster grows away from the door
				if tangent:Dot(along) < 0 then
					tangent = -tangent
				end
				local cursor = 0
				for _, name in group do
					if res.placed >= ForgeProps.MAX then
						break
					end
					local t = kit[name]
					if not t or (name == "WeaponRack" and racks >= ForgeProps.MAX_RACKS) then
						continue
					end
					res.tried += 1
					everything.FilterDescendantsInstances = { props }
					local long, deep = t.size.X, t.size.Z
					local centre = face + tangent * side * (cursor + long / 2) + normal * (deep / 2 + 0.5)
					cursor += long + rng:NextNumber(0.6, 1.4)
					local down = workspace:Raycast(
						Vector3.new(centre.X, door.Y + 6, centre.Z),
						Vector3.new(0, -12, 0),
						everything
					)
					if not down or down.Normal.Y < 0.9 or math.abs(down.Position.Y - door.Y) > 4 then
						continue
					end
					local p = down.Position
					if not clearOfPeople(p, Vector2.new(t.size.X, t.size.Z).Magnitude / 2) then
						continue
					end
					-- the street in front must stay open: nothing within 8 studs straight out
					if
						workspace:Raycast(p + normal * (deep / 2 + 0.6) + Vector3.new(0, 2, 0), normal * 8, everything)
					then
						continue
					end
					-- local X runs along the wall; pieces with a back put local +Z (back = 1) or -Z (back = -1) to the wall,
					-- the rest face either way with a slight skew so a row does not look stamped
					local back = BACK[name]
					local look = if back
						then (if back > 0 then normal else -normal)
						elseif rng:NextNumber() < 0.5 then normal
						else -normal
					local skew = if back then 0 else rng:NextNumber(-0.2, 0.2)
					local yaw = CFrame.lookAt(Vector3.zero, look) * CFrame.Angles(0, skew, 0)
					local m = t.model:Clone()
					m:SetAttribute("DenseProp", true)
					m:PivotTo(CFrame.new(p + Vector3.new(0, t.lift, 0)) * yaw)
					m.Parent = props
					if fits(m, p.Y) then
						res.placed += 1
						res.byName[name] = (res.byName[name] or 0) + 1
						if name == "WeaponRack" then
							racks += 1
						end
					else
						m:Destroy()
					end
				end
			end
		end
	end
	-- second pass: a barrel, crate or sack pile beside street lamps that stand at a street edge, kept at the lamp's own
	-- distance from the wall so the street does not narrow
	local lampList = {}
	local lamps = root:FindFirstChild("Lamps")
	if lamps then
		for _, l in lamps:GetChildren() do
			if l:IsA("Model") and l.Name == "FSLamp" then
				table.insert(lampList, l)
			end
		end
	end
	table.sort(lampList, function(a, b)
		local pa, pb = a:GetPivot().Position, b:GetPivot().Position
		return if pa.X ~= pb.X then pa.X < pb.X else pa.Z < pb.Z
	end)
	for _, lamp in lampList do
		if res.placed >= ForgeProps.MAX then
			break
		end
		if rng:NextNumber() > ForgeProps.LAMP_SHARE then
			continue
		end
		local base = lamp:GetPivot().Position
		everything.FilterDescendantsInstances = { props, lamp }
		local best: RaycastResult? = nil
		for i = 0, 15 do
			local a = i / 16 * math.pi * 2
			local hit = workspace:Raycast(
				base + Vector3.new(0, 2.5, 0),
				Vector3.new(math.cos(a), 0, math.sin(a)) * 10,
				everything
			)
			if hit and math.abs(hit.Normal.Y) < 0.3 and (not best or hit.Distance < best.Distance) then
				best = hit
			end
		end
		if not best then
			continue
		end
		local normal = flat(best.Normal).Unit
		local tangent = Vector3.new(-normal.Z, 0, normal.X) * (if rng:NextNumber() < 0.5 then 1 else -1)
		local name = LAMP_PIECES[rng:NextInteger(1, #LAMP_PIECES)]
		local t = kit[name]
		if not t then
			continue
		end
		res.tried += 1
		local centre = flat(base) + tangent * (1.6 + t.size.X / 2 + rng:NextNumber(0.2, 1))
		everything.FilterDescendantsInstances = { props }
		local down = workspace:Raycast(Vector3.new(centre.X, base.Y + 4, centre.Z), Vector3.new(0, -8, 0), everything)
		if not down or down.Normal.Y < 0.9 or math.abs(down.Position.Y - base.Y) > 1.2 then
			continue
		end
		local p = down.Position
		if not clearOfPeople(p, Vector2.new(t.size.X, t.size.Z).Magnitude / 2) then
			continue
		end
		local m = t.model:Clone()
		m:SetAttribute("DenseProp", true)
		m:PivotTo(
			CFrame.new(p + Vector3.new(0, t.lift, 0))
				* CFrame.lookAt(Vector3.zero, normal)
				* CFrame.Angles(0, rng:NextNumber(-0.3, 0.3), 0)
		)
		m.Parent = props
		if fits(m, p.Y) then
			res.placed += 1
			res.byName[name] = (res.byName[name] or 0) + 1
		else
			m:Destroy()
		end
	end
	-- third pass: piles against walls along every paved street, quay and square. A grid is walked over the town; a
	-- paved point with a building, wall or landmark face 2 to 7 studs off gets a pile against that face, one pile per
	-- PILE_GAP studs. The set follows the nearest door's house (foundry or harbour) like the front clusters.
	local mn, mx = Vector3.new(math.huge, 0, math.huge), Vector3.new(-math.huge, 0, -math.huge)
	for _, h in list do
		local d = h:GetAttribute("Door") :: Vector3
		mn = mn:Min(d)
		mx = mx:Max(d)
	end
	local solid: { Instance } = { houses }
	for _, name in { "Walls", "Landmarks", "Carve", "Flanks" } do
		local f = root:FindFirstChild(name)
		if f then
			table.insert(solid, f)
		end
	end
	local function isSolid(inst: Instance): boolean
		for _, f in solid do
			if inst:IsDescendantOf(f) then
				return true
			end
		end
		return false
	end
	local function setAt(g: Vector3): string
		local best, bestD = nil, 45
		for _, h in list do
			local d = (flat((h:GetAttribute("Door") :: Vector3) - g)).Magnitude
			if d < bestD then
				best, bestD = h, d
			end
		end
		if best and SMITH[best.Name] then
			return "smith"
		end
		for _, q in quays do
			if (flat(q - g)).Magnitude < QUAY_REACH then
				return "quay"
			end
		end
		return "street"
	end
	local piles: { Vector3 } = {}
	local sky = RaycastParams.new()
	sky.FilterType = Enum.RaycastFilterType.Exclude
	sky.FilterDescendantsInstances = { props }
	local x = mn.X - 40
	while x <= mx.X + 40 and res.placed < ForgeProps.MAX do
		local z = mn.Z - 40
		while z <= mx.Z + 40 and res.placed < ForgeProps.MAX do
			local jx, jz = x + rng:NextNumber(-2, 2), z + rng:NextNumber(-2, 2)
			z += ForgeProps.GRID
			if rng:NextNumber() > ForgeProps.STREET_SHARE then
				continue
			end
			local down = workspace:Raycast(Vector3.new(jx, 900, jz), Vector3.new(0, -1000, 0), sky)
			if not down or down.Normal.Y < 0.95 or not PAVED[down.Material] then
				continue
			end
			local g = down.Position
			local crowded = false
			for _, q in piles do
				if (flat(q - g)).Magnitude < ForgeProps.PILE_GAP then
					crowded = true
					break
				end
			end
			if crowded then
				continue
			end
			everything.FilterDescendantsInstances = { props }
			local wall: RaycastResult? = nil
			for i = 0, 7 do
				local a = i / 8 * math.pi * 2
				local hit = workspace:Raycast(
					g + Vector3.new(0, 2.5, 0),
					Vector3.new(math.cos(a), 0, math.sin(a)) * 7,
					everything
				)
				if
					hit
					and math.abs(hit.Normal.Y) < 0.2
					and isSolid(hit.Instance)
					and (not wall or hit.Distance < wall.Distance)
				then
					wall = hit
				end
			end
			if not wall or wall.Distance < 2 then
				continue
			end
			local normal = flat(wall.Normal).Unit
			local tangent = Vector3.new(-normal.Z, 0, normal.X) * (if rng:NextNumber() < 0.5 then 1 else -1)
			local set = setAt(g)
			local group = SETS[set][rng:NextInteger(1, #SETS[set])]
			local cursor = rng:NextNumber(-1, 1)
			local any = false
			for _, name in group do
				local t = kit[name]
				if not t or name == "WeaponRack" or res.placed >= ForgeProps.MAX then
					continue
				end
				res.tried += 1
				everything.FilterDescendantsInstances = { props }
				local centre = flat(wall.Position) + tangent * (cursor + t.size.X / 2) + normal * (t.size.Z / 2 + 0.5)
				cursor += t.size.X + rng:NextNumber(0.6, 1.4)
				local foot =
					workspace:Raycast(Vector3.new(centre.X, g.Y + 4, centre.Z), Vector3.new(0, -8, 0), everything)
				if not foot or foot.Normal.Y < 0.9 or math.abs(foot.Position.Y - g.Y) > 1.2 then
					continue
				end
				local p = foot.Position
				if not clearOfPeople(p, Vector2.new(t.size.X, t.size.Z).Magnitude / 2) then
					continue
				end
				if
					workspace:Raycast(p + normal * (t.size.Z / 2 + 0.6) + Vector3.new(0, 2, 0), normal * 8, everything)
				then
					continue
				end
				local back = BACK[name]
				local look = if back
					then (if back > 0 then normal else -normal)
					elseif rng:NextNumber() < 0.5 then normal
					else -normal
				local skew = if back then 0 else rng:NextNumber(-0.2, 0.2)
				local m = t.model:Clone()
				m:SetAttribute("DenseProp", true)
				m:PivotTo(
					CFrame.new(p + Vector3.new(0, t.lift, 0))
						* CFrame.lookAt(Vector3.zero, look)
						* CFrame.Angles(0, skew, 0)
				)
				m.Parent = props
				if fits(m, p.Y) then
					res.placed += 1
					res.byName[name] = (res.byName[name] or 0) + 1
					any = true
				else
					m:Destroy()
				end
			end
			if any then
				table.insert(piles, g)
			end
		end
		x += ForgeProps.GRID
		task.wait()
	end
	probe:Destroy()
	return res
end

return ForgeProps
