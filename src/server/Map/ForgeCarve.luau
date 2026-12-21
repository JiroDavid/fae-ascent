--!strict
-- Rock-cut stone where the Forge town backs onto the mountain: battered retaining walls behind houses cut into a
-- rising slope, carried along the row and past its ends where the slope continues, with buttresses, stepped
-- terraces on the tall cuts, tunnel mouths with iron gates and hanging chain lamps (glow only, no lights).
-- Parts only; terrain is read, never changed. Run after ForgeDwarfTown: ForgeCarve.run(workspace.ForgeVibe)
local DwarfKit = require(script.Parent.DwarfKit)

local ForgeCarve = {}

local C = DwarfKit.C
local SLATE, ROCK, METAL, NEON = Enum.Material.Slate, Enum.Material.Basalt, Enum.Material.Metal, Enum.Material.Neon
local WALL = Color3.fromRGB(88, 80, 76)
local WALL_DARK = Color3.fromRGB(66, 60, 58)
local MOUTH = Color3.fromRGB(22, 18, 18)
local PAVED: { [Enum.Material]: boolean } = {
	[Enum.Material.Cobblestone] = true,
	[Enum.Material.Pavement] = true,
	[Enum.Material.Brick] = true,
	[Enum.Material.Concrete] = true,
	[Enum.Material.WoodPlanks] = true,
}
local MAX_TUNNELS = 8

-- height of the front wall; cuts taller than 17 step back into a second terrace above it
local function lowerOf(h: number): number
	return if h > 17 then math.max(h * 0.55, 12.5) else h
end

export type Report = {
	walls: number,
	extensions: number,
	tunnels: number,
	lamps: number,
	terraces: number,
	faces: number,
	parts: number,
}

-- top of the ground at (x, z) going up from y0, the material there, or nil when (x, z) is open below y0
local function surface(x: number, z: number, y0: number, y1: number): (number?, Enum.Material?)
	local r = Region3.new(Vector3.new(x - 1, y0, z - 1), Vector3.new(x + 1, y1, z + 1)):ExpandToGrid(4)
	local mats, occ = workspace.Terrain:ReadVoxels(r, 4)
	local base = r.CFrame.Position.Y - r.Size.Y / 2
	local seen: Enum.Material? = nil
	for iy = 1, occ.Size.Y do
		local m = mats[1][iy][1]
		local solid = occ[1][iy][1] > 0.4 and m ~= Enum.Material.Air and m ~= Enum.Material.Water
		if solid then
			seen = m
		elseif seen then
			return base + (iy - 1) * 4, seen
		else
			return nil, nil
		end
	end
	return if seen then y1 else nil, seen
end

local BLOCKERS =
	{ "Houses", "Landmarks", "Stairs", "Stair", "Bridges", "Props", "Lamps", "Walls", "Stalls", "Training" }

local function clear(root: Instance, cf: CFrame, size: Vector3, skip: Instance): boolean
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	local list = {}
	for _, n in BLOCKERS do
		local f = root:FindFirstChild(n)
		if f then
			table.insert(list, f)
		end
	end
	params.FilterDescendantsInstances = list
	for _, p in workspace:GetPartBoundsInBox(cf, size, params) do
		if not p:IsDescendantOf(skip) and p.Transparency < 1 then
			return false
		end
	end
	return true
end

function ForgeCarve.run(root: Instance): Report
	local report: Report = { walls = 0, extensions = 0, tunnels = 0, lamps = 0, terraces = 0, faces = 0, parts = 0 }
	local old = root:FindFirstChild("Carve")
	if old then
		old:Destroy()
	end
	local houses = root:FindFirstChild("Houses")
	if not houses then
		return report
	end
	local folder = Instance.new("Folder")
	folder.Name = "Carve"
	local frame = CFrame.identity
	local into: Instance = folder

	local function part(
		name: string,
		cf: CFrame,
		size: Vector3,
		colour: Color3,
		mat: Enum.Material,
		solid: boolean,
		class: string?
	): BasePart
		local p = Instance.new(class or "Part") :: BasePart
		p.Name = name
		p.Anchored = true
		p.CanTouch = false
		p.CanCollide = solid
		p.CanQuery = solid
		p.Material = mat
		p.Color = colour
		p.Size = size
		p.CFrame = frame * cf
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		if not solid and size.Magnitude < 6 then
			p.CastShadow = false
		end
		p.Parent = into
		report.parts += 1
		return p
	end

	local function at(x: number, y: number, z: number): CFrame
		return CFrame.new(x, y, z)
	end

	-- a lantern hung on a chain from an iron bracket sticking out of the wall face at height y
	local function chainLamp(x: number, y: number, zf: number)
		part("LampBracket", at(x, y, zf + 1), Vector3.new(0.4, 0.4, 2), C.iron, METAL, false)
		part("LampChain", at(x, y - 1.2, zf + 1.8), Vector3.new(0.18, 2.4, 0.18), C.iron, METAL, false)
		part("LampCap", at(x, y - 2.6, zf + 1.8), Vector3.new(1.4, 0.5, 1.4), C.bronze, METAL, false)
		part("LampGlow", at(x, y - 3.5, zf + 1.8), Vector3.new(1, 1.4, 1), C.glow, NEON, false)
		report.lamps += 1
	end

	local function buttress(x: number, h: number, zf: number)
		part("Buttress", at(x, h * 0.42, zf + 0.8), Vector3.new(2.4, h * 0.84, 1.6), WALL_DARK, SLATE, true)
		part(
			"Buttress",
			CFrame.lookAt(Vector3.new(x, h * 0.84 + 0.8, zf + 0.8), Vector3.new(x, h * 0.84 + 0.8, zf + 2)),
			Vector3.new(2.4, 1.6, 1.6),
			WALL_DARK,
			SLATE,
			false,
			"WedgePart"
		)
	end

	-- a rock-cut tunnel mouth: dark recess, stone jambs and a voussoir arch, an iron gate and two chain lamps
	local function tunnel(x: number, zf: number)
		local ow, oh = 8, 8.5
		part("TunnelMouth", at(x, oh / 2, zf + 0.12), Vector3.new(ow, oh, 0.25), MOUTH, ROCK, false)
		for _, s in { -1, 1 } do
			part(
				"TunnelJamb",
				at(x + s * (ow / 2 + 0.8), oh / 2, zf + 0.6),
				Vector3.new(1.6, oh, 1.3),
				C.stoneLight,
				SLATE,
				true
			)
			local a = Vector3.new(x + s * (ow / 2 + 0.8), oh + 0.2, zf + 0.6)
			local b = Vector3.new(x + s * 1.2, oh + 2.6, zf + 0.6)
			local mid = (a + b) / 2
			part(
				"Voussoir",
				CFrame.lookAt(mid, b) * CFrame.Angles(0, math.pi / 2, 0),
				Vector3.new((b - a).Magnitude + 0.8, 1.6, 1.3),
				C.stoneLight,
				SLATE,
				false
			)
		end
		part("Tympanum", at(x, oh + 1.2, zf + 0.3), Vector3.new(ow, 2.4, 0.5), WALL_DARK, SLATE, false)
		part("Keystone", at(x, oh + 2.7, zf + 0.7), Vector3.new(2.4, 2.4, 1.4), C.stone, SLATE, false)
		part("GateRail", at(x, oh - 0.6, zf + 0.5), Vector3.new(ow, 0.4, 0.4), C.iron, METAL, false)
		for i = -1.5, 1.5 do
			part(
				"GateBar",
				at(x + i * 2, (oh - 0.6) / 2, zf + 0.5),
				Vector3.new(0.35, oh - 0.6, 0.35),
				C.iron,
				METAL,
				false
			)
		end
		for _, s in { -1, 1 } do
			chainLamp(x + s * (ow / 2 + 2.6), oh + 1.5, zf)
		end
		report.tunnels += 1
	end

	-- wall run along local x from x0 to x1 with its face at zf, standing h above the floor
	local function wall(x0: number, x1: number, zf: number, h: number)
		local len, xm = x1 - x0, (x0 + x1) / 2
		local lo = lowerOf(h)
		part("RetainingWall", at(xm, lo / 2, zf - 2), Vector3.new(len, lo, 4), WALL, SLATE, true)
		part(
			"WallBatter",
			CFrame.lookAt(
				Vector3.new(xm, math.min(lo * 0.4, 5) / 2, zf + 0.5),
				Vector3.new(xm, math.min(lo * 0.4, 5) / 2, zf + 2)
			),
			Vector3.new(len, math.min(lo * 0.4, 5), 1),
			WALL_DARK,
			SLATE,
			true,
			"WedgePart"
		)
		part("WallCourse", at(xm, lo * 0.55, zf + 0.04), Vector3.new(len, 0.35, 0.1), C.basalt, ROCK, false)
		part("Coping", at(xm, lo + 0.4, zf - 1), Vector3.new(len + 0.2, 0.8, 2.4), C.basalt, ROCK, true)
		if lo < h then
			-- tall cuts step back into a second terrace
			local up = h - lo
			part("RetainingWall", at(xm, lo + 0.8 + up / 2, zf - 5.5), Vector3.new(len, up, 4), WALL, SLATE, true)
			part("Coping", at(xm, h + 0.4, zf - 4.5), Vector3.new(len + 0.2, 0.8, 2.4), C.basalt, ROCK, true)
		end
	end

	local rayParams = RaycastParams.new()
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = { workspace.Terrain }

	-- ground height under a local point, cast from a little above the floor so crater overhangs are skipped;
	-- nil on paved ground, so no terrace ever stands across a street
	local function ground(x: number, z: number): number?
		local p = frame:PointToWorldSpace(Vector3.new(x, 0, z))
		local hit = workspace:Raycast(p + Vector3.new(0, 34, 0), Vector3.new(0, -60, 0), rayParams)
		if hit and hit.Distance > 0.5 and not PAVED[hit.Material] then
			return hit.Position.Y - frame.Y
		end
		return nil
	end

	local function isOpen(x: number, y: number, z: number): boolean
		local p = frame:PointToWorldSpace(Vector3.new(x, y, z))
		local r = Region3.new(p - Vector3.one, p + Vector3.one):ExpandToGrid(4)
		local _, occ = workspace.Terrain:ReadVoxels(r, 4)
		return occ[1][1][1] < 0.3
	end

	-- low stepped terrace walls climbing the slope behind a house: each one's top is flush with the ground at
	-- its back edge and only the drop of the slope in front of it shows
	local function terraces(w: number, zf: number): number
		local made = 0
		for k = 0, 3 do
			local z = zf - 1.5 - k * 5
			local backs, fronts = {}, {}
			for _, u in { -0.4, 0, 0.4 } do
				local b, f = ground(u * w, z - 1.5), ground(u * w, z + 1.5)
				if not (b and f) then
					return made
				end
				table.insert(backs, b)
				table.insert(fronts, f)
			end
			local top = math.min(backs[1], backs[2], backs[3]) + 0.3
			local foot = math.min(fronts[1], fronts[2], fronts[3]) - 1.2
			if top > 30 then
				return made
			end
			if top - math.max(fronts[1], fronts[2], fronts[3]) >= 1.5 then
				local hgt = top - foot
				part("TerraceWall", at(0, foot + hgt / 2, z), Vector3.new(w - 0.4, hgt, 3), WALL, SLATE, true)
				part("Coping", at(0, top + 0.3, z + 0.2), Vector3.new(w, 0.6, 3.6), C.basalt, ROCK, true)
				made += 1
			end
		end
		return made
	end

	for _, m in houses:GetChildren() do
		local cf = m:GetAttribute("DwarfCF")
		local w, d = m:GetAttribute("DwarfW"), m:GetAttribute("DwarfD")
		if typeof(cf) ~= "CFrame" or typeof(w) ~= "number" or typeof(d) ~= "number" then
			continue
		end
		local zf = -d / 2 - 2.6
		local rises = {}
		local paved = false
		for _, u in { -0.4, 0, 0.4 } do
			local p = cf:PointToWorldSpace(Vector3.new(u * w, 0, zf - 2.5))
			local y, mat = surface(p.X, p.Z, cf.Y - 6, cf.Y + 40)
			table.insert(rises, if y then y - cf.Y else -6)
			if mat and PAVED[mat] then
				paved = true
			end
		end
		table.sort(rises)
		if rises[1] < 4 then
			continue
		end
		-- over a street behind, the coping stays flush with the lowest ground; on bare rock it may stand a little proud
		local h = math.min(if paved then rises[1] else rises[2] + 1, 26)
		frame = cf
		into = Instance.new("Model")
		into.Name = "Cut"
		local airs = 0
		for _, u in { -0.4, 0, 0.4 } do
			for _, f in { 0.3, 0.7 } do
				if isOpen(u * w, f * h, zf + 0.8) then
					airs += 1
				end
			end
		end
		local core = airs >= 3
		local x0, x1 = if core then -w / 2 + 0.1 else nil, if core then w / 2 - 0.1 else nil
		for _, s in { -1, 1 } do
			for _, ext in { 14, 9, 5 } do
				local ex = s * (w / 2 + ext / 2)
				local p = cf:PointToWorldSpace(Vector3.new(ex, 0, zf - 2.5))
				local y, mat = surface(p.X, p.Z, cf.Y - 6, cf.Y + 40)
				local box = cf * CFrame.new(ex, h / 2 + 0.5, zf - 0.5)
				if
					y
					and y - cf.Y >= h * 0.6
					and not (mat and PAVED[mat])
					and isOpen(ex, h * 0.4, zf + 1)
					and isOpen(ex, h * 0.75, zf + 1)
					and clear(root, box, Vector3.new(ext, h, 9), m)
				then
					local inner = s * (w / 2 - 0.1)
					local outer = s * (w / 2 + ext)
					if s < 0 then
						x0 = outer
						x1 = x1 or inner
					else
						x1 = outer
						x0 = x0 or inner
					end
					report.extensions += 1
					if ext >= 14 and lowerOf(h) >= 12.5 and report.tunnels < MAX_TUNNELS then
						tunnel(ex, zf)
					else
						buttress(s * (w / 2 + ext * 0.5), h, zf)
						chainLamp(s * (w / 2 + ext - 1.5), math.min(h - 1, 9), zf)
					end
					break
				end
			end
		end
		if x0 and x1 then
			wall(x0, x1, zf, h)
			report.walls += 1
		end
		report.terraces += terraces(w, zf)
		if #into:GetChildren() > 0 then
			into.Parent = folder
		else
			into:Destroy()
		end
		task.wait()
	end
	-- the foot of every steep rock face near the town gets dressed masonry: a revetment set into the face with its
	-- top flush with the rock behind, buttresses on open ground, and a few tunnel mouths and chain lamps
	local keepOut = {}
	for _, n in { "LavaLakeBasin", "Crucible" } do
		local f = root:FindFirstChild(n)
		if f then
			for _, p in f:GetDescendants() do
				if p:IsA("BasePart") then
					table.insert(keepOut, p.Position)
				end
			end
		end
	end
	local function nearKeepOut(p: Vector3): boolean
		for _, q in keepOut do
			if math.abs(q.X - p.X) < 30 and math.abs(q.Z - p.Z) < 30 then
				return true
			end
		end
		return false
	end
	local function worldGround(x: number, z: number, from: number): (number?, Enum.Material?)
		local hit = workspace:Raycast(Vector3.new(x, from, z), Vector3.new(0, -90, 0), rayParams)
		if hit and hit.Distance > 0.5 then
			return hit.Position.Y, hit.Material
		end
		return nil, nil
	end
	-- rock faces found by casting level rays out from each house's back and sides at head height
	local hits: { { p: Vector3, n: Vector3 } } = {}
	for _, m in houses:GetChildren() do
		local cf = m:GetAttribute("DwarfCF")
		local w, d = m:GetAttribute("DwarfW"), m:GetAttribute("DwarfD")
		if typeof(cf) ~= "CFrame" or typeof(w) ~= "number" or typeof(d) ~= "number" then
			continue
		end
		for _, dir in
			{
				Vector3.new(0, 0, -1),
				Vector3.new(1, 0, 0),
				Vector3.new(-1, 0, 0),
				Vector3.new(0.7, 0, -0.7),
				Vector3.new(-0.7, 0, -0.7),
			}
		do
			local o = cf:PointToWorldSpace(dir * Vector3.new(w / 2 + 3, 0, d / 2 + 3) + Vector3.new(0, 4, 0))
			local hit = workspace:Raycast(o, cf:VectorToWorldSpace(dir) * 70, rayParams)
			if hit and math.abs(hit.Normal.Y) < 0.45 and not nearKeepOut(hit.Position) then
				table.insert(
					hits,
					{ p = hit.Position - Vector3.new(0, 4, 0), n = Vector3.new(hit.Normal.X, 0, hit.Normal.Z).Unit }
				)
			end
		end
	end
	local placed: { Vector3 } = {}
	local segments = 0
	for _, hcand in hits do
		if segments >= 40 then
			break
		end
		local near = false
		for _, q in placed do
			if (q - hcand.p).Magnitude < 16 then
				near = true
				break
			end
		end
		if near then
			continue
		end
		-- the face must hold a 12-wide wall: level rays at both ends and up the middle meet rock at about the same depth
		local base = CFrame.lookAt(hcand.p, hcand.p - hcand.n)
		local function depth(x: number, y: number): number?
			local o = base:PointToWorldSpace(Vector3.new(x, y, 6))
			local hit = workspace:Raycast(o, base.LookVector * 14, rayParams)
			return hit and hit.Distance - 6
		end
		local good = true
		local nearest = 1e9
		for _, q in { { -6, 2 }, { 6, 2 }, { 0, 2 }, { 0, 8 } } do
			local dd = depth(q[1], q[2])
			if not dd or math.abs(dd) > 3 then
				good = false
				break
			end
			nearest = math.min(nearest, dd)
		end
		if not good then
			continue
		end
		local h = 8
		for _, y in { 12, 16 } do
			local dd = depth(0, y)
			if dd and math.abs(dd) <= 3 then
				h = y
				nearest = math.min(nearest, dd)
			else
				break
			end
		end
		local foot = worldGround(hcand.p.X + hcand.n.X * 2, hcand.p.Z + hcand.n.Z * 2, hcand.p.Y + 10)
		if not foot or math.abs(foot - hcand.p.Y) > 4 then
			continue
		end
		-- the wall face stands a stud proud of the nearest rock so none of it shows through the masonry
		local face = hcand.p + base.LookVector * (nearest - 1)
		frame = CFrame.lookAt(Vector3.new(face.X, foot, face.Z), Vector3.new(face.X, foot, face.Z) - hcand.n)
		local wid = 12
		local front = frame * CFrame.new(0, 4, 2.4)
		if not clear(root, front, Vector3.new(wid + 4, 7, 4.4), folder) then
			continue
		end
		local roomy = clear(root, frame * CFrame.new(0, 4, 5), Vector3.new(wid + 6, 7, 9), folder)
		table.insert(placed, hcand.p)
		segments += 1
		into = Instance.new("Model")
		into.Name = "RockCut"
		part("Revetment", at(0, h / 2 - 0.5, -2.5), Vector3.new(wid, h + 1, 5), WALL, SLATE, true)
		part("WallCourse", at(0, h * 0.5, 0.04), Vector3.new(wid, 0.35, 0.1), C.basalt, ROCK, false)
		part("Coping", at(0, h + 0.2, -1.6), Vector3.new(wid + 0.6, 0.7, 3.4), C.basalt, ROCK, false)
		for _, sx in { -1, 1 } do
			part("Quoin", at(sx * (wid / 2 + 0.3), h / 2, -0.8), Vector3.new(1.2, h, 1.8), C.stoneLight, SLATE, false)
		end
		if h >= 12 and roomy and report.tunnels < MAX_TUNNELS then
			tunnel(0, 0)
		elseif roomy then
			for _, sx in { -1, 1 } do
				buttress(sx * (wid / 2 - 2), h, 0)
			end
			chainLamp(0, math.min(h - 1, 9), 0)
		else
			chainLamp(0, math.min(h - 1, 9), 0)
		end
		into.Parent = folder
		report.faces += 1
		if segments % 6 == 0 then
			task.wait()
		end
	end
	folder.Parent = root
	ForgeCarve.footings(root)
	return report
end

-- a rock-cut segment stands on one ground probe, so where the ground falls away in front its jambs, quoins and gate
-- hang above it; each upright block is carried down to the lowest terrain under its foot. Rerunning changes nothing.
local FOOTED = { TunnelJamb = true, Quoin = true, TunnelMouth = true, GateBar = true, Revetment = true, Buttress = true }
local terrainOnly = RaycastParams.new()
terrainOnly.FilterType = Enum.RaycastFilterType.Include
terrainOnly.FilterDescendantsInstances = { workspace.Terrain }

function ForgeCarve.footings(root: Instance): number
	local carve = root:FindFirstChild("Carve")
	if not carve then
		return 0
	end
	local fixed = 0
	for _, p in carve:GetDescendants() do
		if not (p:IsA("Part") and FOOTED[p.Name] and math.abs(p.CFrame.UpVector.Y) > 0.99) then
			continue
		end
		local s = p.Size
		local bottom = p.Position - Vector3.new(0, s.Y / 2, 0)
		local deepest = 0
		for _, o in { { 0, 0 }, { 0.45, 0.45 }, { -0.45, -0.45 }, { 0.45, -0.45 }, { -0.45, 0.45 } } do
			local at = bottom + p.CFrame:VectorToWorldSpace(Vector3.new(s.X * o[1], 0, s.Z * o[2]))
			local hit = workspace:Raycast(at + Vector3.new(0, 0.3, 0), Vector3.new(0, -12, 0), terrainOnly)
			if hit then
				deepest = math.max(deepest, hit.Distance - 0.3)
			end
		end
		if deepest > 0.5 then
			local grow = deepest + 0.6
			p.Size = Vector3.new(s.X, s.Y + grow, s.Z)
			p.CFrame = p.CFrame - Vector3.new(0, grow / 2, 0)
			fixed += 1
		end
	end
	return fixed
end

return ForgeCarve
