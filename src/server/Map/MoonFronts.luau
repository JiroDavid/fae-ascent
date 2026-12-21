--!strict
-- Kyoto street fronts for the Moonmere town houses: curved bamboo inuyarai screens (art/moon_inuyarai.py) along the
-- foot of each house's street wall, either side of the door. Only added, nothing removed: each house gets a
-- KyotoFront folder with one Inuyarai model per 2-stud segment, so a screen can be moved or deleted on its own.
-- A segment is skipped when anything solid or visible is in its box (stairs, lamps, noren, plants), when the ground
-- under it is not level, or when it would come within 3.8 studs of the doorway. Decoration only: no collision.
-- Called from MoonVibeBuild.build and retown after MoonMachiya; also runs alone: require(...Map.MoonFronts).build()
local InsertService = game:GetService("InsertService")

local MoonFronts = {}

MoonFronts.KIT = 118800952526913
-- the kit segment is 2 long and 1.5 tall; at 1.5x it stands about knee to hip high on an avatar, as in Kyoto
local K = 1.5
local SEG = 2 * K
local DOOR_CLEAR = 3.8
-- mesh box centres relative to the segment origin (ground, wall line 1 stud behind, see art/moon_inuyarai.py)
local LOOK = {
	InuSlats = { Vector3.new(0, 0.7, 0.5), Color3.fromRGB(108, 86, 64), Enum.Material.Wood },
	InuTies = { Vector3.new(0, 0.775, 0.475), Color3.fromRGB(36, 32, 40), Enum.Material.Wood },
}

local kit: { [string]: MeshPart } = {}
MoonFronts.lastBlock = {} :: { [string]: number }

local function loadKit(): boolean
	if kit.InuSlats then
		return true
	end
	local ok, asset = pcall(function()
		return InsertService:LoadAsset(MoonFronts.KIT)
	end)
	if not ok or not asset then
		return false
	end
	for _, d in asset:GetDescendants() do
		if d:IsA("MeshPart") then
			kit[d.Name] = d
		end
	end
	return kit.InuSlats ~= nil
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

-- the pivot axis closest to the way the door faces
local function facing(house: Model, door: Vector3): Vector3
	local cf = house:GetBoundingBox()
	local out = flat(door - cf.Position)
	if out.Magnitude < 0.1 then
		return flat(house:GetPivot().LookVector).Unit
	end
	out = out.Unit
	local best, bestDot = out, -2
	for _, a in { cf.LookVector, -cf.LookVector, cf.RightVector, -cf.RightVector } do
		local f = flat(a)
		if f.Magnitude > 0.5 then
			local d = f.Unit:Dot(out)
			if d > bestDot then
				best, bestDot = f.Unit, d
			end
		end
	end
	return best
end

local function halfWidth(house: Model, along: Vector3): number
	local cf, size = house:GetBoundingBox()
	local r = math.abs(cf.RightVector:Dot(along))
	local l = math.abs(cf.LookVector:Dot(along))
	return if r > l then size.X / 2 else size.Z / 2
end

function MoonFronts.build(opts: { root: Instance? }?): { [string]: number }
	local root = (opts and opts.root) or workspace:FindFirstChild("MoonVibe")
	assert(root, "workspace.MoonVibe missing")
	local houses = (root :: Instance):FindFirstChild("Houses")
	assert(houses, "MoonVibe.Houses missing")
	assert(loadKit(), "inuyarai kit did not load")
	local res = { houses = 0, segments = 0, blocked = 0, slope = 0, nowall = 0 }
	local groundParams = RaycastParams.new()
	groundParams.FilterType = Enum.RaycastFilterType.Exclude
	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	local n = 0
	for _, house in (houses :: Instance):GetChildren() do
		local door = house:GetAttribute("Door")
		if not (house:IsA("Model") and typeof(door) == "Vector3") then
			continue
		end
		local old = house:FindFirstChild("KyotoFront")
		if old then
			old:Destroy()
		end
		local out = facing(house, door)
		local along = Vector3.new(-out.Z, 0, out.X)
		local hw = halfWidth(house, along)
		local cf = house:GetBoundingBox()
		local dOff = flat(door - cf.Position):Dot(along)
		local wallParams = RaycastParams.new()
		wallParams.FilterType = Enum.RaycastFilterType.Include
		wallParams.FilterDescendantsInstances = { house }
		-- a machiya (MoonMachiya) marks its doorway and shop benches with FrontKeep boxes; no screen goes inside one
		local keeps: { BasePart } = {}
		for _, d in house:GetDescendants() do
			if d.Name == "FrontKeep" and d:IsA("BasePart") then
				table.insert(keeps, d)
			end
		end
		local folder = Instance.new("Folder")
		folder.Name = "KyotoFront"
		local placed = 0
		local s = -hw + 1.4 + SEG / 2
		while s <= hw - 1.4 - SEG / 2 do
			if math.abs(s - dOff) < DOOR_CLEAR + SEG / 2 then
				s += SEG
				continue
			end
			local base = flat(cf.Position) + along * s + Vector3.new(0, door.Y, 0)
			local wall = workspace:Raycast(base + out * (hw + 8) + Vector3.new(0, 1.2, 0), -out * (hw + 8), wallParams)
			if not wall or flat(wall.Position - base):Dot(out) < 0 then
				res.nowall += 1
				s += SEG
				continue
			end
			local lineAt = flat(wall.Position)
			groundParams.FilterDescendantsInstances = { house }
			local ys = {}
			for _, e in { -SEG / 2 + 0.1, SEG / 2 - 0.1 } do
				local p = lineAt + along * e + out * 0.6 * K
				local g = workspace:Raycast(Vector3.new(p.X, door.Y + 4, p.Z), Vector3.new(0, -9, 0), groundParams)
				table.insert(ys, if g then g.Position.Y else math.huge)
			end
			if ys[1] == math.huge or ys[2] == math.huge or math.abs(ys[1] - ys[2]) > 0.4 or math.abs(ys[1] - door.Y) > 1.6 then
				res.slope += 1
				s += SEG
				continue
			end
			local y = math.max(ys[1], ys[2])
			local origin = Vector3.new(lineAt.X, y, lineAt.Z) + out * K
			local frame = CFrame.lookAt(origin, origin + out)
			overlap.FilterDescendantsInstances = { workspace.Terrain, folder }
			local kept = false
			for _, k in keeps do
				local q = k.CFrame:PointToObjectSpace(frame.Position)
				if math.abs(q.X) < k.Size.X / 2 + SEG / 2 and math.abs(q.Z) < k.Size.Z / 2 + 0.5 then
					kept = true
					break
				end
			end
			if kept then
				res.blocked += 1
				s += SEG
				continue
			end
			local hits = workspace:GetPartBoundsInBox(frame * CFrame.new(0, 0.85 * K, 0.42 * K), Vector3.new(1.9, 1.3, 0.8) * K, overlap)
			local clear = true
			for _, h in hits do
				-- a big merged mesh (a whole house's timber) only gives its bounding box here, so only parts and small
				-- meshes count; the houses' own walls are matched by their box colliders
				local big = h:IsA("MeshPart") and math.max(h.Size.X, h.Size.Y, h.Size.Z) > 8
				if not big and (h.CanCollide or h.Transparency < 1) then
					clear = false
					MoonFronts.lastBlock[h.Name] = (MoonFronts.lastBlock[h.Name] or 0) + 1
					break
				end
			end
			if not clear then
				res.blocked += 1
				s += SEG
				continue
			end
			local seg = Instance.new("Model")
			seg.Name = "Inuyarai"
			for name, spec in LOOK do
				local src = kit[name]
				if src then
					local p = src:Clone()
					p.Anchored = true
					p.CanCollide = false
					p.CanQuery = false
					p.CanTouch = false
					p.TextureID = ""
					p.Color = spec[2]
					p.Material = spec[3]
					p.Size = src.Size * K
					p.CFrame = frame * CFrame.new(spec[1] * K)
					p.Parent = seg
				end
			end
			seg.Parent = folder
			placed += 1
			s += SEG
		end
		if placed > 0 then
			folder.Parent = house
			res.houses += 1
			res.segments += placed
		else
			folder:Destroy()
		end
		n += 1
		if n % 20 == 0 then
			task.wait()
		end
	end
	return res
end

return MoonFronts
